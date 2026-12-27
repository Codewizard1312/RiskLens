"""
RiskLens — Automated Final Structural, Data, Security & Portability Validator
"""
from __future__ import annotations
import json, re, subprocess, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
SM = ROOT / "dashboards" / "powerbi" / "RiskLens.SemanticModel" / "definition"
RPT = ROOT / "dashboards" / "powerbi" / "RiskLens.Report"
OUT = ROOT / "automation" / "validation_checklist.json"

def main() -> int:
    results = []
    def check(name: str, ok: bool, detail: str):
        results.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")

    print("=== RISKLENS FINAL VALIDATION RUNNER ===")
    # 1. File sizes (GitHub 100 MB limit check, excluding gitignored sqlite/backups)
    big = []
    for p in ROOT.rglob("*"):
        if not p.is_file(): continue
        sp = str(p.relative_to(ROOT)).replace("\\", "/")
        if any(skip in sp for skip in ("_backup_", ".git/", ".pytest_cache/", "__pycache__/", ".pbi/cache.abf", "risklens.sqlite")):
            continue
        if p.stat().st_size > 50 * 1024 * 1024:
            big.append((sp, round(p.stat().st_size / 1e6, 2)))
    check("github_file_size_under_50MB", len(big) == 0, f"files>50MB: {big}")

    # 2. Secret scan (basic token/password patterns in tracked code/docs)
    secret_pat = re.compile(r"(ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{32,}|-----BEGIN (RSA|OPENSSH|EC) PRIVATE KEY-----)")
    leaks = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in (".py",".ps1",".sql",".md",".json",".tmdl",".dax",".pq",".yml",".yaml",".txt",".env"):
            continue
        sp = str(p.relative_to(ROOT)).replace("\\", "/")
        if any(skip in sp for skip in ("_backup_", ".git/", ".pytest_cache/")):
            continue
        if secret_pat.search(p.read_text(encoding="utf-8", errors="ignore")):
            leaks.append(sp)
    check("secret_scan_clean", len(leaks) == 0, f"potential secrets: {leaks}")

    # 3. TMDL tables, measures, zero ambiguity
    tcols, tags, dup_tags = {}, set(), 0
    for tf in (SM / "tables").glob("*.tmdl"):
        txt = tf.read_text(encoding="utf-8")
        tcols[tf.stem] = {a or b for a, b in re.findall(r"^\tcolumn\s+(?:'([^']+)'|(\S+))", txt, re.M)}
        for tg in re.findall(r"^\s*lineageTag:\s+(\S+)", txt, re.M):
            if tg in tags: dup_tags += 1
            tags.add(tg)
    mtxt = (SM / "tables" / "_Measures.tmdl").read_text(encoding="utf-8")
    n_meas = len(re.findall(r"^\tmeasure\s+", mtxt, re.M))
    check("tmdl_tables_and_measures", len(tcols) >= 23 and n_meas >= 85 and dup_tags == 0,
          f"tables={len(tcols)}, measures={n_meas}, dup_lineageTags={dup_tags}")

    rels, cur = [], {}
    for ln in (SM / "relationships.tmdl").read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if s.startswith("relationship "):
            if cur: rels.append(cur)
            cur = {"isActive": True, "cross": "oneDirection"}
        elif s.startswith("fromColumn:"): cur["fromT"], cur["fromC"] = s.split(":",1)[1].strip().split(".")
        elif s.startswith("toColumn:"): cur["toT"], cur["toC"] = s.split(":",1)[1].strip().split(".")
        elif s.startswith("isActive:"): cur["isActive"] = s.split(":",1)[1].strip().lower() != "false"
        elif s.startswith("crossFilteringBehavior:"): cur["cross"] = s.split(":",1)[1].strip()
    if cur: rels.append(cur)
    adj = defaultdict(list)
    for r in rels:
        if r["isActive"]:
            adj[r["toT"]].append(r["fromT"])
            if r["cross"] == "bothDirections": adj[r["fromT"]].append(r["toT"])
    ambig = 0
    tn = sorted(tcols)
    for src in tn:
        for dst in tn:
            if src == dst: continue
            st, cnt = [(src, {src})], 0
            while st and cnt < 2:
                node, vis = st.pop()
                for nxt in adj[node]:
                    if nxt == dst: cnt += 1
                    elif nxt not in vis: st.append((nxt, vis | {nxt}))
            if cnt > 1: ambig += 1
    check("zero_ambiguous_relationships", ambig == 0, f"rels={len(rels)}, ambig={ambig}")

    # 4. PBIR JSON parse & resources
    bad_json = 0
    for jf in RPT.rglob("*.json"):
        try: json.loads(jf.read_text(encoding="utf-8"))
        except Exception: bad_json += 1
    rj = json.loads((RPT / "definition/report.json").read_text(encoding="utf-8"))
    missing_res = []
    for rp in rj.get("resourcePackages", []):
        for it in rp["items"]:
            if not (RPT / "StaticResources" / rp["type"] / it["path"]).exists():
                missing_res.append(it["path"])
    check("pbir_json_and_resources", bad_json == 0 and len(missing_res) == 0,
          f"bad_json={bad_json}, missing_resources={missing_res}")

    # 5. Python syntax check on all scripts
    bad_py = []
    for pyf in list((ROOT / "scripts").glob("*.py")) + list((ROOT / "automation").glob("*.py")):
        r = subprocess.run([sys.executable, "-m", "py_compile", str(pyf)], capture_output=True)
        if r.returncode != 0: bad_py.append(pyf.name)
    check("python_syntax_all_scripts", len(bad_py) == 0, f"syntax_errors={bad_py}")

    # 6. Portability note (DataFolderPath parameter)
    exp = (SM / "expressions.tmdl").read_text(encoding="utf-8")
    check("datafolderpath_parameterized", "IsParameterQuery=true" in exp, "Single configurable DataFolderPath parameter present")

    passed = sum(1 for x in results if x["status"] == "PASS")
    OUT.write_text(json.dumps({"passed": passed, "total": len(results), "checks": results}, indent=2), encoding="utf-8")
    print(f"Summary: {passed}/{len(results)} PASSED -> saved {OUT.relative_to(ROOT)}")
    return 0 if passed == len(results) else 1

if __name__ == "__main__":
    raise SystemExit(main())
