"""
RiskLens - Phase 2: Reproducible Enterprise Banking Data Generator
Generates a cohesive, statistically calibrated synthetic banking star schema
(~595,000 rows total) inspired by statistical benchmarks from:
  - Home Credit Default Risk (DTI, employment tenure, demographic risk mechanics)
  - Lending Club (APR bands, terms, credit score grades, vintages, recoveries)
  - PaySim (Cash-Out/Transfer fraud velocity & amount anomalies)
NO unrelated public datasets are artificially joined. Seed = 42.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
RNG = np.random.default_rng(SEED)
ROOT = Path(__file__).resolve().parents[1]
PROC_DIR = ROOT / "data" / "processed"
REF_DIR = ROOT / "data" / "reference"
RAW_DIR = ROOT / "data" / "raw"
for d in (PROC_DIR, REF_DIR, RAW_DIR):
    d.mkdir(parents=True, exist_ok=True)
START_DATE = pd.Timestamp("2023-01-01")
END_DATE = pd.Timestamp("2025-12-31")

def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))

def credit_band(score: np.ndarray) -> np.ndarray:
    return np.where(score >= 760, "Super Prime (760+)",
           np.where(score >= 700, "Prime (700-759)",
           np.where(score >= 640, "Near-Prime (640-699)",
           np.where(score >= 580, "Subprime (580-639)", "Deep Subprime (<580)"))))

def build_dim_date() -> pd.DataFrame:
    dates = pd.date_range(START_DATE, END_DATE, freq="D")
    df = pd.DataFrame({"full_date": dates})
    df["date_key"] = df["full_date"].dt.strftime("%Y%m%d").astype(int)
    df["year"] = df["full_date"].dt.year
    df["quarter"] = df["full_date"].dt.quarter
    df["quarter_label"] = "Q" + df["quarter"].astype(str) + " " + df["year"].astype(str)
    df["year_quarter_sort"] = df["year"] * 10 + df["quarter"]
    df["month_num"] = df["full_date"].dt.month
    df["month_name"] = df["full_date"].dt.strftime("%B")
    df["month_short"] = df["full_date"].dt.strftime("%b")
    df["year_month"] = df["full_date"].dt.strftime("%Y-%m")
    df["month_year_label"] = df["full_date"].dt.strftime("%b %Y")
    df["year_month_sort"] = df["year"] * 100 + df["month_num"]
    df["week_of_year"] = df["full_date"].dt.isocalendar().week.astype(int)
    df["day_of_month"] = df["full_date"].dt.day
    df["day_of_week_num"] = df["full_date"].dt.dayofweek + 1
    df["day_of_week_name"] = df["full_date"].dt.strftime("%A")
    df["is_weekend"] = (df["day_of_week_num"] >= 6).astype(int)
    df["is_month_end"] = df["full_date"].dt.is_month_end.astype(int)
    df["is_quarter_end"] = df["full_date"].dt.is_quarter_end.astype(int)
    df["fiscal_year"] = df["year"]
    df["fiscal_quarter"] = "FY" + df["year"].astype(str) + "-Q" + df["quarter"].astype(str)
    df["full_date"] = df["full_date"].dt.strftime("%Y-%m-%d")
    return df

def build_dim_geography() -> pd.DataFrame:
    metros = [
        ("New York","NY","Northeast",40.7128,-74.0060,"Metro-Tier 1",92000,4.1,0.96),
        ("Boston","MA","Northeast",42.3601,-71.0589,"Metro-Tier 1",98000,3.2,0.85),
        ("Newark","NJ","Northeast",40.7357,-74.1724,"Metro-Tier 2",68000,5.1,1.12),
        ("Buffalo","NY","Northeast",42.8864,-78.8784,"Metro-Tier 2",58000,4.7,1.08),
        ("Hartford","CT","Northeast",41.7658,-72.6734,"Metro-Tier 2",79000,3.9,0.94),
        ("Providence","RI","Northeast",41.8240,-71.4128,"Metro-Tier 2",71000,4.3,1.01),
        ("Albany","NY","Northeast",42.6526,-73.7562,"Metro-Tier 3",69000,3.8,0.95),
        ("Syracuse","NY","Northeast",43.0481,-76.1474,"Metro-Tier 3",57000,4.6,1.07),
        ("Portland","ME","Northeast",43.6591,-70.2568,"Metro-Tier 3",73000,3.3,0.88),
        ("Worcester","MA","Northeast",42.2626,-71.8023,"Metro-Tier 3",72000,4.0,0.97),
        ("Philadelphia","PA","Mid-Atlantic",39.9526,-75.1652,"Metro-Tier 1",74000,4.8,1.09),
        ("Washington","DC","Mid-Atlantic",38.9072,-77.0369,"Metro-Tier 1",108000,3.6,0.86),
        ("Baltimore","MD","Mid-Atlantic",39.2904,-76.6122,"Metro-Tier 2",78000,4.9,1.11),
        ("Pittsburgh","PA","Mid-Atlantic",40.4406,-79.9959,"Metro-Tier 2",67000,4.1,0.99),
        ("Richmond","VA","Mid-Atlantic",37.5407,-77.4360,"Metro-Tier 2",74000,3.7,0.95),
        ("Virginia Beach","VA","Mid-Atlantic",36.8529,-75.9780,"Metro-Tier 2",76000,3.8,0.93),
        ("Wilmington","DE","Mid-Atlantic",39.7447,-75.5484,"Metro-Tier 3",75000,4.2,1.00),
        ("Harrisburg","PA","Mid-Atlantic",40.2732,-76.8867,"Metro-Tier 3",66000,4.0,0.97),
        ("Arlington","VA","Mid-Atlantic",38.8816,-77.0910,"Metro-Tier 2",122000,2.8,0.78),
        ("Allentown","PA","Mid-Atlantic",40.6084,-75.4902,"Metro-Tier 3",65000,4.4,1.03),
        ("Atlanta","GA","Southeast",33.7490,-84.3880,"Metro-Tier 1",76000,4.3,1.05),
        ("Miami","FL","Southeast",25.7617,-80.1918,"Metro-Tier 1",69000,4.5,1.16),
        ("Charlotte","NC","Southeast",35.2271,-80.8431,"Metro-Tier 1",78000,3.5,0.92),
        ("Tampa","FL","Southeast",27.9506,-82.4572,"Metro-Tier 2",70000,3.9,1.04),
        ("Orlando","FL","Southeast",28.5383,-81.3792,"Metro-Tier 2",67000,4.2,1.08),
        ("Nashville","TN","Southeast",36.1627,-86.7816,"Metro-Tier 2",75000,3.4,0.93),
        ("Raleigh","NC","Southeast",35.7796,-78.6382,"Metro-Tier 2",85000,3.1,0.87),
        ("Jacksonville","FL","Southeast",30.3322,-81.6557,"Metro-Tier 2",68000,4.1,1.03),
        ("Charleston","SC","Southeast",32.7765,-79.9311,"Metro-Tier 3",73000,3.6,0.96),
        ("Birmingham","AL","Southeast",33.5186,-86.8104,"Metro-Tier 3",58000,4.8,1.13),
        ("Chicago","IL","Midwest",41.8781,-87.6298,"Metro-Tier 1",78000,4.9,1.08),
        ("Minneapolis","MN","Midwest",44.9778,-93.2650,"Metro-Tier 1",86000,3.3,0.86),
        ("Detroit","MI","Midwest",42.3314,-83.0458,"Metro-Tier 2",62000,5.4,1.19),
        ("Columbus","OH","Midwest",39.9612,-82.9988,"Metro-Tier 2",71000,3.7,0.95),
        ("Indianapolis","IN","Midwest",39.7684,-86.1581,"Metro-Tier 2",66000,3.9,0.98),
        ("Cleveland","OH","Midwest",41.4993,-81.6944,"Metro-Tier 2",59000,5.0,1.14),
        ("Kansas City","MO","Midwest",39.0997,-94.5786,"Metro-Tier 2",68000,3.8,0.96),
        ("Milwaukee","WI","Midwest",43.0389,-87.9065,"Metro-Tier 2",65000,4.3,1.03),
        ("Cincinnati","OH","Midwest",39.1031,-84.5120,"Metro-Tier 2",67000,4.0,0.99),
        ("Omaha","NE","Midwest",41.2565,-95.9345,"Metro-Tier 3",72000,2.9,0.88),
        ("Dallas","TX","Southwest",32.7767,-96.7970,"Metro-Tier 1",79000,3.8,0.99),
        ("Houston","TX","Southwest",29.7604,-95.3698,"Metro-Tier 1",74000,4.6,1.10),
        ("Austin","TX","Southwest",30.2672,-97.7431,"Metro-Tier 1",89000,3.2,0.88),
        ("Phoenix","AZ","Southwest",33.4484,-112.0740,"Metro-Tier 1",74000,4.1,1.04),
        ("San Antonio","TX","Southwest",29.4241,-98.4936,"Metro-Tier 2",64000,4.4,1.07),
        ("Tucson","AZ","Southwest",32.2226,-110.9747,"Metro-Tier 3",61000,4.7,1.12),
        ("Albuquerque","NM","Southwest",35.0844,-106.6504,"Metro-Tier 3",62000,4.9,1.14),
        ("Oklahoma City","OK","Southwest",35.4676,-97.5164,"Metro-Tier 2",65000,3.9,1.01),
        ("El Paso","TX","Southwest",31.7619,-106.4850,"Metro-Tier 3",55000,5.2,1.17),
        ("Fort Worth","TX","Southwest",32.7555,-97.3308,"Metro-Tier 2",75000,3.9,1.00),
        ("San Francisco","CA","West",37.7749,-122.4194,"Metro-Tier 1",128000,3.7,0.89),
        ("Los Angeles","CA","West",34.0522,-118.2437,"Metro-Tier 1",84000,5.1,1.13),
        ("Seattle","WA","West",47.6062,-122.3321,"Metro-Tier 1",109000,3.5,0.86),
        ("Denver","CO","West",39.7392,-104.9903,"Metro-Tier 1",91000,3.4,0.89),
        ("San Diego","CA","West",32.7157,-117.1611,"Metro-Tier 1",96000,3.9,0.94),
        ("Portland","OR","West",45.5152,-122.6784,"Metro-Tier 2",83000,4.2,0.99),
        ("Las Vegas","NV","West",36.1699,-115.1398,"Metro-Tier 2",67000,5.3,1.18),
        ("Salt Lake City","UT","West",40.7608,-111.8910,"Metro-Tier 2",82000,2.9,0.85),
        ("Sacramento","CA","West",38.5816,-121.4944,"Metro-Tier 2",80000,4.5,1.03),
        ("Boise","ID","West",43.6150,-116.2023,"Metro-Tier 3",74000,3.2,0.90),
    ]
    return pd.DataFrame([
        {"geo_key": i, "city": c, "state": s, "country": "United States", "region": r,
         "latitude": lat, "longitude": lon, "population_tier": t,
         "median_household_income": inc, "unemployment_rate_pct": u, "region_risk_index": ri}
        for i, (c, s, r, lat, lon, t, inc, u, ri) in enumerate(metros, 1)
    ])

def build_dim_branch(dim_geo: pd.DataFrame) -> pd.DataFrame:
    mgrs = ["Elena Vance","Marcus Sterling","Priya Nair","David Chen","Sarah Jenkins","Robert Alvarez",
            "Hannah Brooks","Daniel Okafor","Claire Bennett","Michael Patel","Olivia Foster","James Kowalski",
            "Sophia Kim","Ethan Morales","Rachel Hughes","Kevin Murphy","Maya Sharma","Thomas Reed","Lauren Diaz","Benjamin Cole"]
    rows = []
    for i, row in dim_geo.iterrows():
        if row["population_tier"] == "Metro-Tier 1":
            tier = str(RNG.choice(["Flagship","Regional Hub"], p=[0.45,0.55]))
            staff, op, dig = int(RNG.integers(32,62)), int(RNG.integers(1_800_000,3_600_000)), round(float(RNG.uniform(72,91)),1)
        elif row["population_tier"] == "Metro-Tier 2":
            tier = str(RNG.choice(["Regional Hub","Urban"], p=[0.30,0.70]))
            staff, op, dig = int(RNG.integers(18,36)), int(RNG.integers(950_000,1_900_000)), round(float(RNG.uniform(62,84)),1)
        else:
            tier = str(RNG.choice(["Suburban","Rural"], p=[0.65,0.35]))
            staff, op, dig = int(RNG.integers(9,20)), int(RNG.integers(520_000,1_050_000)), round(float(RNG.uniform(50,74)),1)
        rows.append({
            "branch_id": f"BR-{i+1:03d}", "branch_name": f"{row['city']} {tier} Branch",
            "geo_key": int(row["geo_key"]), "region": row["region"], "state": row["state"], "city": row["city"],
            "branch_tier": tier, "opening_year": int(RNG.integers(1998,2022)), "staff_count": staff,
            "digital_adoption_pct": dig, "annual_operating_cost": op,
            "branch_manager": mgrs[i % len(mgrs)], "branch_status": "Active"
        })
    return pd.DataFrame(rows)

def build_dim_loan_product() -> pd.DataFrame:
    cols = ["product_id","product_name","product_category","min_apr","max_apr","min_amount","max_amount",
            "max_term_months","is_collateralized","base_lgd","servicing_cost_bps","risk_weight_factor"]
    data = [
        ("PRD-MTG","Mortgage","Secured",0.056,0.078,120000,750000,360,1,0.24,55,0.50),
        ("PRD-AUT","Auto Loan","Secured",0.062,0.119,10000,75000,72,1,0.38,70,0.75),
        ("PRD-PER","Personal Loan","Unsecured",0.089,0.225,3000,50000,60,0,0.68,115,1.00),
        ("PRD-SMB","Small Business Loan","Hybrid",0.075,0.165,20000,350000,120,1,0.48,95,1.00),
        ("PRD-EDU","Education Loan","Unsecured",0.058,0.112,5000,120000,120,0,0.52,65,0.75),
        ("PRD-CRD","Credit Line","Revolving",0.135,0.269,2000,40000,36,0,0.74,140,1.00),
    ]
    return pd.DataFrame(data, columns=cols)

def build_dim_macro_scenario() -> pd.DataFrame:
    return pd.DataFrame([
        {"scenario_id":"SCN-BASE","scenario_name":"Base Case","pd_multiplier":1.00,"lgd_delta":0.00,"rate_shock_bps":0,"unemployment_delta_pp":0.0,"recovery_multiplier":1.00,"fraud_multiplier":1.00,"description":"Stable baseline macro trajectory."},
        {"scenario_id":"SCN-BEN","scenario_name":"Benign Expansion","pd_multiplier":0.80,"lgd_delta":-0.04,"rate_shock_bps":-75,"unemployment_delta_pp":-0.7,"recovery_multiplier":1.12,"fraud_multiplier":0.92,"description":"Falling inflation, lower rates, strong labor market."},
        {"scenario_id":"SCN-MILD","scenario_name":"Mild Recession","pd_multiplier":1.35,"lgd_delta":0.06,"rate_shock_bps":50,"unemployment_delta_pp":1.5,"recovery_multiplier":0.85,"fraud_multiplier":1.18,"description":"Moderate slowdown with higher consumer delinquency."},
        {"scenario_id":"SCN-SEV","scenario_name":"Severe Recession","pd_multiplier":2.15,"lgd_delta":0.14,"rate_shock_bps":125,"unemployment_delta_pp":3.8,"recovery_multiplier":0.65,"fraud_multiplier":1.42,"description":"CCAR-style severe credit cycle downturn."},
        {"scenario_id":"SCN-RATE","scenario_name":"Interest Rate Shock","pd_multiplier":1.55,"lgd_delta":0.05,"rate_shock_bps":250,"unemployment_delta_pp":0.9,"recovery_multiplier":0.90,"fraud_multiplier":1.12,"description":"Rapid +250 bps tightening stressing debt service."},
    ])

def build_dim_customer(n: int, dim_branch: pd.DataFrame, dim_geo: pd.DataFrame) -> pd.DataFrame:
    tier_w = dim_branch["branch_tier"].map({"Flagship":2.0,"Regional Hub":1.6,"Urban":1.15,"Suburban":0.85,"Rural":0.55}).to_numpy()
    tier_w = tier_w / tier_w.sum()
    b_idx = RNG.choice(len(dim_branch), size=n, p=tier_w)
    branch_ids = dim_branch["branch_id"].to_numpy()[b_idx]
    geo_keys = dim_branch["geo_key"].to_numpy()[b_idx]
    geo_l = dim_geo.set_index("geo_key")
    med_inc = geo_l.loc[geo_keys, "median_household_income"].to_numpy()
    reg_risk = geo_l.loc[geo_keys, "region_risk_index"].to_numpy()

    ages = np.clip(RNG.normal(41.5, 12.8, size=n), 21, 76).astype(int)
    age_band = np.where(ages<30,"21-29",np.where(ages<40,"30-39",np.where(ages<50,"40-49",np.where(ages<60,"50-59","60+"))))
    gender = RNG.choice(["Female","Male","Non-Binary/Other"], size=n, p=[0.485,0.495,0.020])
    education = RNG.choice(["High School","Associate","Bachelor's","Master's","Doctorate"], size=n, p=[0.20,0.16,0.40,0.19,0.05])
    emp_status = RNG.choice(["Salaried","Self-Employed","Business Owner","Contract","Retired","Student"], size=n, p=[0.58,0.14,0.09,0.08,0.07,0.04])
    emp_years = np.where(emp_status=="Student", RNG.integers(0,3,size=n),
                np.where(emp_status=="Retired", np.clip(ages-25,5,45),
                         np.clip(RNG.exponential(7.2,size=n), 0, np.maximum(1, ages-18)))).round(1)
    edu_m = pd.Series(education).map({"High School":0.72,"Associate":0.86,"Bachelor's":1.08,"Master's":1.32,"Doctorate":1.48}).to_numpy()
    emp_m = pd.Series(emp_status).map({"Salaried":1.05,"Self-Employed":0.98,"Business Owner":1.35,"Contract":0.88,"Retired":0.68,"Student":0.42}).to_numpy()
    annual_income = np.clip(med_inc * edu_m * emp_m * RNG.lognormal(0.0,0.36,size=n), 18000, 520000).round(-2)
    income_tier = np.where(annual_income>=150000,"High ($150k+)",np.where(annual_income>=95000,"Upper-Mid ($95k-$149k)",np.where(annual_income>=55000,"Middle ($55k-$94k)","Entry (<$55k)")))
    housing = RNG.choice(["Own w/ Mortgage","Own Free & Clear","Rent","Family/Other"], size=n, p=[0.38,0.16,0.39,0.07])
    marital = RNG.choice(["Married","Single","Divorced","Widowed"], size=n, p=[0.50,0.34,0.12,0.04])
    dependents = np.clip(RNG.poisson(np.where(marital=="Married",1.35,0.45)), 0, 5)
    latent = (655 + 42*np.log(annual_income/70000.0) + 0.65*(ages-40) + 2.8*np.minimum(emp_years,15)
              + np.where(housing=="Own Free & Clear",26,np.where(housing=="Own w/ Mortgage",14,-12))
              - 38*(reg_risk-1.0) + RNG.normal(0,52,size=n))
    init_score = np.clip(np.round(latent), 440, 845).astype(int)
    curr_score = np.clip(np.round(init_score + RNG.normal(3.5,22.0,size=n)), 430, 850).astype(int)
    base_dti = np.clip(0.24 - 0.0005*(curr_score-660) + RNG.normal(0,0.09,size=n), 0.04, 0.56)
    existing_debt = np.round((annual_income/12.0)*base_dti, 2)
    acct_bal = np.clip(annual_income*RNG.uniform(0.06,0.48,size=n)*np.where(curr_score>720,1.35,0.85), 400, 380000).round(2)
    segment = np.where(emp_status=="Business Owner","Small Business",
              np.where((annual_income>=140000)&(curr_score>=730),"Prime Wealth",
              np.where((annual_income>=85000)&(curr_score>=680),"Mass Affluent",
              np.where(curr_score>=630,"Core Retail","Emerging"))))
    acq_ch = RNG.choice(["Branch Walk-In","Digital App","Web Portal","Referral","Partner"], size=n, p=[0.24,0.34,0.22,0.12,0.08])
    is_dig = np.where(np.isin(acq_ch,["Digital App","Web Portal"]), 1, RNG.choice([0,1],size=n,p=[0.42,0.58]))
    tenure_days = RNG.integers(365, 3200, size=n)
    onboard_dt = pd.to_datetime("2025-12-31") - pd.to_timedelta(tenure_days, unit="D")
    return pd.DataFrame({
        "customer_id": [f"CUST-{i:06d}" for i in range(1, n+1)],
        "home_branch_id": branch_ids, "geo_key": geo_keys.astype(int),
        "age": ages, "age_band": age_band, "gender": gender,
        "education_level": education, "employment_status": emp_status, "employment_years": emp_years,
        "annual_income": annual_income, "income_tier": income_tier,
        "housing_status": housing, "marital_status": marital, "dependents": dependents,
        "customer_segment": segment, "acquisition_channel": acq_ch,
        "tenure_months": (tenure_days//30).astype(int),
        "initial_credit_score": init_score, "current_credit_score": curr_score,
        "credit_score_band": credit_band(curr_score),
        "existing_monthly_debt": existing_debt, "account_balance": acct_bal,
        "is_digital_user": is_dig.astype(int), "onboarding_date": onboard_dt.strftime("%Y-%m-%d"),
        "data_origin": "SYNTHETIC_BENCHMARK_V1",
    })

def build_credit_score_history(dim_cust: pd.DataFrame) -> pd.DataFrame:
    n = len(dim_cust)
    s23 = dim_cust["initial_credit_score"].to_numpy()
    s24 = np.clip(np.round(s23 + RNG.normal(2.0,26.0,size=n)), 420, 850).astype(int)
    s25 = dim_cust["current_credit_score"].to_numpy()
    def rtier(sc):
        return np.where(sc>=740,"Low Risk",np.where(sc>=670,"Moderate Risk",np.where(sc>=600,"Elevated Risk","High Risk")))
    frames = []
    for yr, dk, sc, prev in [(2023,20231231,s23,s23),(2024,20241231,s24,s23),(2025,20251231,s25,s24)]:
        frames.append(pd.DataFrame({
            "snapshot_id": [f"CS-{yr}-{i:06d}" for i in range(1,n+1)],
            "customer_id": dim_cust["customer_id"].to_numpy(), "date_key": dk, "snapshot_year": yr,
            "credit_score": sc, "prior_credit_score": prev, "score_change": sc-prev,
            "credit_score_band": credit_band(sc), "prior_risk_tier": rtier(prev), "current_risk_tier": rtier(sc),
            "migration_direction": np.where(sc-prev>=15,"Upgraded",np.where(sc-prev<=-15,"Downgraded","Stable")),
        }))
    return pd.concat(frames, ignore_index=True)

def build_applications_and_loans(n_apps: int, dim_cust: pd.DataFrame, dim_prod: pd.DataFrame, dim_geo: pd.DataFrame):
    c_idx = RNG.integers(0, len(dim_cust), size=n_apps)
    cust_ids = dim_cust["customer_id"].to_numpy()[c_idx]
    branch_ids = dim_cust["home_branch_id"].to_numpy()[c_idx]
    geo_keys = dim_cust["geo_key"].to_numpy()[c_idx]
    incomes = dim_cust["annual_income"].to_numpy()[c_idx]
    scores = np.clip(dim_cust["current_credit_score"].to_numpy()[c_idx] + RNG.integers(-18,19,size=n_apps), 430, 850)
    exist_debt = dim_cust["existing_monthly_debt"].to_numpy()[c_idx]
    emp_years = dim_cust["employment_years"].to_numpy()[c_idx]
    reg_risk = dim_geo.set_index("geo_key").loc[geo_keys, "region_risk_index"].to_numpy()

    all_dates = pd.date_range(START_DATE, END_DATE, freq="D")
    y_wt = np.where(all_dates.year==2023,0.88,np.where(all_dates.year==2024,1.00,1.16))
    m_wt = np.asarray(1.0 + 0.14*np.sin((all_dates.month-3)*2*np.pi/12.0))
    dp = np.asarray(y_wt*m_wt, dtype=float); dp = dp / dp.sum()
    app_dates = pd.to_datetime(RNG.choice(all_dates, size=n_apps, p=dp))

    p_idx = RNG.choice(len(dim_prod), size=n_apps, p=[0.22,0.21,0.27,0.11,0.09,0.10])
    p_ids = dim_prod["product_id"].to_numpy()[p_idx]
    p_names = dim_prod["product_name"].to_numpy()[p_idx]
    min_apr = dim_prod["min_apr"].to_numpy()[p_idx]
    max_apr = dim_prod["max_apr"].to_numpy()[p_idx]
    min_amt = dim_prod["min_amount"].to_numpy()[p_idx]
    max_amt = dim_prod["max_amount"].to_numpy()[p_idx]
    is_coll = dim_prod["is_collateralized"].to_numpy()[p_idx]
    base_lgd = dim_prod["base_lgd"].to_numpy()[p_idx]
    serv_bps = dim_prod["servicing_cost_bps"].to_numpy()[p_idx]

    inc_r = np.where(p_names=="Mortgage", RNG.uniform(2.2,4.1,size=n_apps),
            np.where(p_names=="Small Business Loan", RNG.uniform(0.6,2.0,size=n_apps),
            np.where(p_names=="Auto Loan", RNG.uniform(0.22,0.55,size=n_apps),
            np.where(p_names=="Education Loan", RNG.uniform(0.25,0.85,size=n_apps),
                     RNG.uniform(0.10,0.38,size=n_apps)))))
    req_amt = np.clip(np.round(incomes*inc_r, -2), min_amt, max_amt)
    term_m = np.where(p_names=="Mortgage", RNG.choice([180,240,360],size=n_apps,p=[0.18,0.17,0.65]),
             np.where(p_names=="Auto Loan", RNG.choice([36,48,60,72],size=n_apps,p=[0.15,0.25,0.40,0.20]),
             np.where(p_names=="Small Business Loan", RNG.choice([36,60,84,120],size=n_apps),
             np.where(p_names=="Education Loan", RNG.choice([60,84,120],size=n_apps),
             np.where(p_names=="Credit Line", RNG.choice([12,24,36],size=n_apps),
                      RNG.choice([24,36,48,60],size=n_apps,p=[0.20,0.35,0.25,0.20]))))))
    s_norm = np.clip((800-scores)/280.0, 0.0, 1.0)
    macro_r = np.where(app_dates.year==2023,0.004,np.where(app_dates.year==2024,0.007,0.001))
    apr = np.round(np.clip(min_apr + (max_apr-min_apr)*(0.78*s_norm + 0.22*RNG.random(n_apps)) + macro_r, min_apr, max_apr+0.015), 4)
    mr = apr/12.0
    m_pmt = req_amt*(mr*(1+mr)**term_m)/((1+mr)**term_m - 1)
    dti = np.round(np.clip((exist_debt+m_pmt)/(incomes/12.0), 0.05, 1.15), 4)
    ltv = np.round(np.where(p_names=="Mortgage", np.clip(RNG.normal(0.76,0.14,size=n_apps),0.35,1.05),
                   np.where(p_names=="Auto Loan", np.clip(RNG.normal(0.84,0.14,size=n_apps),0.40,1.15),
                   np.where(p_names=="Small Business Loan", np.clip(RNG.normal(0.68,0.18,size=n_apps),0.30,1.10), 0.0))), 4)
    coll_val = np.where(is_coll==1, np.round(req_amt/np.maximum(ltv,0.25), 2), 0.0)

    uw_logit = (1.15 + 0.018*(scores-650) - 4.6*(dti-0.38) - 2.2*np.maximum(ltv-0.85,0)
                + 0.045*np.minimum(emp_years,12) - 0.65*(reg_risk-1.0)
                - 0.25*(p_names=="Small Business Loan").astype(float) + RNG.normal(0,0.55,size=n_apps))
    approved = (uw_logit > 0.0) & (scores >= 510) & (dti <= 0.72)
    rej = np.full(n_apps, "Not Applicable", dtype=object)
    rm = ~approved
    rej[rm] = np.where(scores[rm]<580,"Low Credit Score",
              np.where(dti[rm]>0.48,"High DTI Ratio",
              np.where(ltv[rm]>0.93,"Excessive LTV",
              np.where(incomes[rm]<36000,"Insufficient Income","Policy / Thin Credit File"))))
    app_amt = np.where(approved, np.round(req_amt*np.where(dti>0.45,RNG.uniform(0.78,0.95,size=n_apps),1.0), -2), 0.0)
    uw_tier = np.where(scores>=740,"Tier 1 - Auto Approve",np.where(scores>=670,"Tier 2 - Standard",np.where(scores>=610,"Tier 3 - Manual Review","Tier 4 - High Scrutiny")))
    app_ch = RNG.choice(["Online Web","Mobile App","Branch","Broker/Partner"], size=n_apps, p=[0.33,0.29,0.27,0.11])

    apps_df = pd.DataFrame({
        "application_id": [f"APP-{i:06d}" for i in range(1,n_apps+1)],
        "customer_id": cust_ids, "branch_id": branch_ids, "geo_key": geo_keys.astype(int),
        "product_id": p_ids, "application_date_key": app_dates.strftime("%Y%m%d").astype(int),
        "application_date": app_dates.strftime("%Y-%m-%d"), "channel": app_ch,
        "requested_amount": req_amt, "approved_amount": app_amt,
        "credit_score_at_app": scores.astype(int), "dti_ratio": dti, "ltv_ratio": ltv,
        "interest_rate_offered": apr, "term_months": term_m.astype(int),
        "underwriting_tier": uw_tier, "decision": np.where(approved,"Approved","Rejected"),
        "is_approved": approved.astype(int), "rejection_reason": rej,
    })

    idx = np.where(approved)[0]
    m = len(idx)
    orig_dt = pd.to_datetime(np.minimum(app_dates[idx] + pd.to_timedelta(RNG.integers(2,16,size=m), unit="D"), END_DATE))
    lp, lapr, lt = app_amt[idx], apr[idx], term_m[idx]
    ls, ldti, lltv, lcoll = scores[idx], dti[idx], ltv[idx], coll_val[idx]
    lrr, lemp, lblgd, lsbps, lpn = reg_risk[idx], emp_years[idx], base_lgd[idx], serv_bps[idx], p_names[idx]
    mob = np.clip(((END_DATE-orig_dt).days/30.4375).astype(int), 0, 36)
    p_shift = pd.Series(lpn).map({"Mortgage":-0.68,"Auto Loan":-0.18,"Education Loan":-0.25,"Personal Loan":0.42,"Small Business Loan":0.34,"Credit Line":0.56}).to_numpy()
    y_shift = np.where(orig_dt.year==2023,-0.05,np.where(orig_dt.year==2024,0.22,-0.08))
    seas = np.where(mob<3,-0.75,np.where(mob<9,-0.15,0.25))
    pd_est = np.round(np.clip(sigmoid(-2.70 - 0.0155*(ls-670) + 3.60*(ldti-0.36) + 1.35*np.maximum(lltv-0.80,0) - 0.032*np.minimum(lemp,12) + 1.05*(lrr-1.0) + p_shift + y_shift + seas), 0.004, 0.65), 5)
    is_def = (RNG.random(m) < pd_est).astype(int)
    payoff_p = np.clip((mob/np.maximum(lt,12))*0.58, 0.0, 0.72) * (1-is_def)
    is_po = ((is_def==0) & (RNG.random(m)<payoff_p)).astype(int)
    act_nd = (is_def==0) & (is_po==0)
    dd = RNG.random(m)
    dpd = np.zeros(m, dtype=int)
    dpd = np.where(is_def==1, RNG.integers(120,270,size=m), dpd)
    dpd = np.where(act_nd & (dd<pd_est*0.42), RNG.integers(90,120,size=m), dpd)
    dpd = np.where(act_nd & (dpd==0) & (dd<pd_est*0.85), RNG.integers(60,90,size=m), dpd)
    dpd = np.where(act_nd & (dpd==0) & (dd<pd_est*1.45), RNG.integers(30,60,size=m), dpd)
    dpd = np.where(act_nd & (dpd==0) & (dd<pd_est*2.10), RNG.integers(1,30,size=m), dpd)
    dbucket = np.where(dpd==0,"Current (0 DPD)",np.where(dpd<30,"1-29 DPD",np.where(dpd<60,"30-59 DPD",np.where(dpd<90,"60-89 DPD",np.where(dpd<120,"90-119 DPD","120+ DPD")))))
    lstat = np.where(is_def==1,"Default",np.where(is_po==1,"Paid Off",np.where(dpd>=120,"Delinquent 120+",np.where(dpd>=90,"Delinquent 90-119",np.where(dpd>=60,"Delinquent 60-89",np.where(dpd>=30,"Delinquent 30-59","Current"))))))
    is_npl = ((dpd>=90)|(is_def==1)).astype(int)
    prog = np.clip(mob/np.maximum(lt,12), 0.02, 0.96)
    p_paid = np.minimum(np.where(is_po==1,lp,np.where(is_def==1,np.round(lp*prog*RNG.uniform(0.18,0.62,size=m),2),np.round(lp*prog*RNG.uniform(0.65,1.05,size=m),2))), lp)
    out_bal = np.round(np.maximum(lp-p_paid, 0.0), 2)
    avg_b = (lp+out_bal)/2.0
    int_paid = np.round(avg_b*lapr*(np.maximum(mob,1)/12.0)*np.where(is_def==1,0.55,0.96), 2)
    serv_c = np.round(avg_b*(lsbps/10000.0)*(np.maximum(mob,1)/12.0), 2)
    lgd = np.round(np.clip(lblgd + RNG.normal(0,0.055,size=m) + 0.08*np.maximum(lltv-0.85,0), 0.12, 0.92), 4)
    ead = np.where(is_po==1, 0.0, np.round(out_bal*np.where(lpn=="Credit Line",1.15,1.0), 2))
    ecl = np.round(pd_est*lgd*ead, 2)
    gco = np.where(is_def==1, np.round(ead*RNG.uniform(0.75,1.0,size=m), 2), 0.0)
    rec = np.where(is_def==1, np.round(gco*np.clip(1.0-lgd+RNG.normal(0,0.08,size=m),0.04,0.88), 2), 0.0)
    net_loss = np.round(gco-rec, 2)
    rap = np.round(int_paid - serv_c - net_loss - np.where(is_def==1,0.0,ecl*0.5), 2)
    rtier = np.where(pd_est<0.03,"Low Risk",np.where(pd_est<0.07,"Moderate Risk",np.where(pd_est<0.14,"Elevated Risk",np.where(pd_est<0.25,"High Risk","Critical Risk"))))
    mat_dt = [(d + pd.DateOffset(months=int(t))).strftime("%Y-%m-%d") for d, t in zip(orig_dt, lt)]

    loans_df = pd.DataFrame({
        "loan_id": [f"LN-{i:06d}" for i in range(1,m+1)],
        "application_id": apps_df["application_id"].to_numpy()[idx],
        "customer_id": apps_df["customer_id"].to_numpy()[idx],
        "branch_id": apps_df["branch_id"].to_numpy()[idx],
        "geo_key": apps_df["geo_key"].to_numpy()[idx],
        "product_id": apps_df["product_id"].to_numpy()[idx],
        "origination_date_key": orig_dt.strftime("%Y%m%d").astype(int),
        "origination_date": orig_dt.strftime("%Y-%m-%d"), "maturity_date": mat_dt,
        "vintage_year": orig_dt.year,
        "vintage_quarter": "Q"+orig_dt.quarter.astype(str)+" "+orig_dt.year.astype(str),
        "months_on_book": mob, "loan_amount": lp, "collateral_value": lcoll,
        "interest_rate": lapr, "term_months": lt, "credit_score_at_orig": ls.astype(int),
        "dti_ratio": ldti, "ltv_ratio": lltv, "principal_paid": p_paid,
        "outstanding_balance": out_bal, "interest_paid": int_paid, "servicing_cost": serv_c,
        "days_past_due": dpd, "delinquency_bucket": dbucket, "loan_status": lstat,
        "is_npl": is_npl, "is_default": is_def, "is_paid_off": is_po,
        "pd_estimate": pd_est, "lgd_estimate": lgd, "ead_amount": ead,
        "expected_credit_loss": ecl, "gross_charge_off": gco, "recovery_amount": rec,
        "net_loss": net_loss, "risk_adjusted_profit": rap, "risk_tier": rtier,
    })
    return apps_df, loans_df

def build_repayments(loans_df: pd.DataFrame) -> pd.DataFrame:
    n_loans = len(loans_df)
    k_arr = np.clip(np.minimum(loans_df["months_on_book"].to_numpy()+1, 5), 1, 5)
    r_idx = np.repeat(np.arange(n_loans), k_arr)
    tot = len(r_idx)
    seq = np.concatenate([np.arange(1, k+1) for k in k_arr])
    k_rep = np.repeat(k_arr, k_arr)

    orig_dt = pd.to_datetime(loans_df["origination_date"].to_numpy()[r_idx])
    mob = np.maximum(loans_df["months_on_book"].to_numpy()[r_idx], 1)
    prin = loans_df["loan_amount"].to_numpy()[r_idx]
    apr = loans_df["interest_rate"].to_numpy()[r_idx]
    term = loans_df["term_months"].to_numpy()[r_idx]
    is_def = loans_df["is_default"].to_numpy()[r_idx]
    l_dpd = loans_df["days_past_due"].to_numpy()[r_idx]
    rec_a = loans_df["recovery_amount"].to_numpy()[r_idx]

    m_off = np.maximum(1, np.round(mob*seq/k_rep).astype(int))
    due_dt = pd.to_datetime(np.minimum(orig_dt + pd.to_timedelta(m_off*30, unit="D"), END_DATE))
    mr = apr/12.0
    sched = np.round(prin*(mr*(1+mr)**term)/((1+mr)**term-1), 2)
    int_c = np.round(sched*np.clip(0.55-0.25*(seq/k_rep), 0.12, 0.72), 2)
    prin_c = np.round(np.maximum(sched-int_c, 0.0), 2)

    is_last = (seq == k_rep)
    u = RNG.random(tot)
    p_dpd = np.zeros(tot, dtype=int)
    p_dpd = np.where((is_def==1)&is_last, l_dpd, p_dpd)
    p_dpd = np.where((is_def==1)&(~is_last)&(u<0.48), RNG.integers(30,125,size=tot), p_dpd)
    p_dpd = np.where((is_def==0)&is_last&(l_dpd>0), l_dpd, p_dpd)
    p_dpd = np.where((is_def==0)&(p_dpd==0)&(u<0.085), RNG.integers(5,45,size=tot), p_dpd)

    paid_r = np.where(p_dpd>=120, np.where(u<0.30,0.25,0.0),
             np.where(p_dpd>=60, RNG.uniform(0.0,0.65,size=tot),
             np.where(p_dpd>=30, RNG.uniform(0.45,0.95,size=tot), 1.0)))
    amt_p = np.round(sched*paid_r, 2)
    rec_ev = ((is_def==1)&is_last&(rec_a>0)).astype(int)
    amt_p = np.where(rec_ev==1, np.round(np.maximum(amt_p, rec_a*0.25), 2), amt_p)
    late_f = np.where(p_dpd>=15, np.round(np.minimum(sched*0.05, 75.0), 2), 0.0)
    p_stat = np.where(rec_ev==1,"Recovery",np.where(amt_p==0,"Missed",np.where(p_dpd>=30,"Late (30+ DPD)",np.where(p_dpd>0,"Late (1-29 DPD)","On-Time"))))
    pm = RNG.choice(["Auto-Debit ACH","Online Portal","Mobile App","Branch Cash/Check","Wire"], size=tot, p=[0.46,0.24,0.19,0.08,0.03])
    pay_dt = pd.to_datetime(due_dt + pd.to_timedelta(np.minimum(p_dpd,150), unit="D"))
    return pd.DataFrame({
        "repayment_id": [f"REP-{i:07d}" for i in range(1,tot+1)],
        "loan_id": loans_df["loan_id"].to_numpy()[r_idx],
        "customer_id": loans_df["customer_id"].to_numpy()[r_idx],
        "branch_id": loans_df["branch_id"].to_numpy()[r_idx],
        "installment_number": seq, "due_date_key": due_dt.strftime("%Y%m%d").astype(int),
        "due_date": due_dt.strftime("%Y-%m-%d"),
        "payment_date": np.where(amt_p>0, pay_dt.strftime("%Y-%m-%d"), due_dt.strftime("%Y-%m-%d")),
        "scheduled_amount": sched, "principal_component": prin_c, "interest_component": int_c,
        "amount_paid": amt_p, "late_fee": late_f, "days_past_due": p_dpd,
        "payment_status": p_stat, "payment_method": pm,
        "is_late": (p_dpd>0).astype(int), "is_missed": (amt_p==0).astype(int), "is_recovery_event": rec_ev,
    })

def build_transactions_and_fraud(n_tx: int, dim_cust: pd.DataFrame):
    c_idx = RNG.integers(0, len(dim_cust), size=n_tx)
    cid = dim_cust["customer_id"].to_numpy()[c_idx]
    bid = dim_cust["home_branch_id"].to_numpy()[c_idx]
    cbal = dim_cust["account_balance"].to_numpy()[c_idx]
    cinc = dim_cust["annual_income"].to_numpy()[c_idx]
    cscore = dim_cust["current_credit_score"].to_numpy()[c_idx]

    all_dates = pd.date_range(START_DATE, END_DATE, freq="D")
    y_wt = np.where(all_dates.year==2023,0.90,np.where(all_dates.year==2024,1.00,1.12))
    m_wt = np.where(np.isin(all_dates.month,[11,12]),1.18,1.0)
    dp = np.asarray(y_wt*m_wt, dtype=float); dp = dp / dp.sum()
    tx_dt = pd.to_datetime(RNG.choice(all_dates, size=n_tx, p=dp))
    tx_hr = RNG.choice(np.arange(24), size=n_tx, p=[
        0.012,0.008,0.006,0.005,0.006,0.012,0.025,0.042,0.062,0.072,0.075,0.076,
        0.072,0.070,0.068,0.068,0.065,0.060,0.052,0.045,0.036,0.028,0.020,0.015
    ])
    tx_t = RNG.choice(["Purchase","Transfer","Payment","Cash-Out","Deposit","ATM Withdrawal","Wire Transfer"], size=n_tx, p=[0.34,0.18,0.16,0.08,0.11,0.08,0.05])
    ch = np.where(tx_t=="ATM Withdrawal","ATM",
         np.where(tx_t=="Purchase",RNG.choice(["POS Card","Online Web","Mobile App"],size=n_tx,p=[0.56,0.25,0.19]),
         np.where(tx_t=="Wire Transfer",RNG.choice(["Online Web","Branch","API/ACH"],size=n_tx,p=[0.42,0.34,0.24]),
                  RNG.choice(["Mobile App","Online Web","Branch","API/ACH"],size=n_tx,p=[0.42,0.28,0.18,0.12]))))
    merch = np.where(tx_t=="Purchase", RNG.choice(["Groceries","Retail","Travel","Electronics","Dining","Fuel","Healthcare","Luxury Goods"],size=n_tx,p=[0.24,0.20,0.10,0.10,0.16,0.08,0.07,0.05]), "Banking/Internal")
    base_a = np.where(tx_t=="Wire Transfer",RNG.lognormal(7.3,0.85,size=n_tx),
             np.where(tx_t=="Deposit",RNG.lognormal(6.9,0.72,size=n_tx),
             np.where(tx_t=="Cash-Out",RNG.lognormal(5.7,0.78,size=n_tx),
             np.where(tx_t=="Transfer",RNG.lognormal(5.9,0.82,size=n_tx),RNG.lognormal(4.6,0.85,size=n_tx)))))
    tx_amt = np.clip(np.round(base_a*np.clip(cinc/75000.0,0.55,2.6), 2), 8.0, 48000.0)
    is_intl = (RNG.random(n_tx) < np.where(tx_t=="Wire Transfer",0.22,np.where(tx_t=="Purchase",0.055,0.03))).astype(int)
    is_newd = (RNG.random(n_tx) < 0.065).astype(int)
    geo_d = np.round(np.where(is_intl==1, RNG.uniform(800,9500,size=n_tx), np.where(RNG.random(n_tx)<0.08, RNG.uniform(120,1200,size=n_tx), RNG.exponential(18,size=n_tx))), 1)
    vel = np.clip(RNG.poisson(1.8,size=n_tx)+1, 1, 20)
    typ_a = np.maximum(cinc/260.0, 85.0)
    a_ratio = np.round(np.clip(tx_amt/typ_a, 0.05, 45.0), 2)
    off_hr = ((tx_hr>=0)&(tx_hr<=4)).astype(int)
    hr_type = np.isin(tx_t, ["Cash-Out","Wire Transfer","Transfer"]).astype(int)
    f_logit = -5.65 + 1.35*hr_type + 1.45*is_newd + 1.15*is_intl + 0.95*off_hr + 0.16*np.minimum(vel-2,10) + 0.24*np.minimum(a_ratio-1.5,10) + 0.00028*np.minimum(geo_d,4500) - 0.003*(cscore-650)
    is_f = (RNG.random(n_tx) < sigmoid(f_logit)).astype(int)
    fm = is_f == 1
    tx_amt[fm] = np.clip(np.round(tx_amt[fm]*RNG.uniform(1.6,4.2,size=fm.sum()), 2), 180.0, 75000.0)
    a_ratio[fm] = np.clip(np.round(tx_amt[fm]/typ_a[fm], 2), 0.5, 60.0)
    vel[fm] = np.clip(vel[fm]+RNG.integers(2,8,size=fm.sum()), 2, 25)
    bal_bef = np.round(np.maximum(cbal*RNG.uniform(0.55,1.35,size=n_tx), tx_amt*0.2+50), 2)
    bal_aft = np.where(tx_t=="Deposit", np.round(bal_bef+tx_amt,2), np.round(np.maximum(bal_bef-tx_amt,0.0),2))
    ftyp = np.full(n_tx, "Legitimate", dtype=object)
    ftyp[fm] = np.where((is_newd[fm]==1)&(tx_t[fm]=="Transfer"),"Account Takeover",
               np.where(tx_t[fm]=="Cash-Out","Rapid Cash-Out",
               np.where(tx_t[fm]=="Wire Transfer","BEC / Wire Fraud",
               np.where(is_intl[fm]==1,"Cross-Border Anomaly","Card-Not-Present / Velocity"))))
    mm = RNG.integers(0,60,size=n_tx)
    ss = RNG.integers(0,60,size=n_tx)
    tx_ts = tx_dt.strftime("%Y-%m-%d") + " " + pd.Series(tx_hr).astype(str).str.zfill(2).to_numpy() + ":" + pd.Series(mm).astype(str).str.zfill(2).to_numpy() + ":" + pd.Series(ss).astype(str).str.zfill(2).to_numpy()
    tx_df = pd.DataFrame({
        "transaction_id": [f"TX-{i:07d}" for i in range(1,n_tx+1)],
        "customer_id": cid, "branch_id": bid, "date_key": tx_dt.strftime("%Y%m%d").astype(int),
        "transaction_date": tx_dt.strftime("%Y-%m-%d"), "transaction_timestamp": tx_ts,
        "transaction_hour": tx_hr.astype(int), "transaction_type": tx_t, "channel": ch,
        "merchant_category": merch, "amount": tx_amt, "balance_before": bal_bef, "balance_after": bal_aft,
        "is_international": is_intl, "is_new_device": is_newd, "geo_distance_km": geo_d,
        "velocity_24h": vel, "amount_vs_avg_ratio": a_ratio, "is_fraud": is_f, "fraud_typology": ftyp,
    })

    r_score = np.clip(18*is_newd + 16*is_intl + 14*off_hr + 22*(vel>=6).astype(int) + 20*(a_ratio>=4.5).astype(int) + 15*(geo_d>=500).astype(int) + 12*np.isin(tx_t,["Wire Transfer","Cash-Out"]).astype(int) + np.round(RNG.normal(0,6,size=n_tx),1), 0, 100)
    amask = (r_score>=42) | ((is_f==1)&(RNG.random(n_tx)<0.45))
    ai = np.where(amask)[0]
    k = len(ai)
    af, aamt, asc = is_f[ai], tx_amt[ai], r_score[ai]
    sev = np.where(asc>=70,"Critical",np.where(asc>=52,"High","Medium"))
    astat = np.where(af==1, RNG.choice(["Confirmed Fraud","Under Review"],size=k,p=[0.92,0.08]), RNG.choice(["False Positive - Cleared","Under Review"],size=k,p=[0.91,0.09]))
    closs = np.where(astat=="Confirmed Fraud", np.round(aamt*RNG.uniform(0.55,1.0,size=k),2), 0.0)
    recf = np.where(astat=="Confirmed Fraud", np.round(closs*RNG.uniform(0.05,0.48,size=k),2), 0.0)
    alerts_df = pd.DataFrame({
        "alert_id": [f"ALT-{i:06d}" for i in range(1,k+1)],
        "transaction_id": tx_df["transaction_id"].to_numpy()[ai],
        "customer_id": cid[ai], "branch_id": bid[ai],
        "date_key": tx_df["date_key"].to_numpy()[ai], "alert_date": tx_df["transaction_date"].to_numpy()[ai],
        "rule_risk_score": np.round(asc,1), "severity": sev,
        "alert_reason": np.where(is_newd[ai]==1,"New Device + High Risk Tx",np.where(vel[ai]>=6,"Velocity Spike (24h)",np.where(is_intl[ai]==1,"Cross-Border / Geo Jump","Abnormal Amount Spike"))),
        "alert_status": astat, "is_confirmed_fraud": (astat=="Confirmed Fraud").astype(int),
        "confirmed_fraud_loss": closs, "recovered_fraud_amount": recf,
        "net_fraud_loss": np.round(closs-recf,2),
        "resolution_hours": np.round(np.where(sev=="Critical",RNG.uniform(0.5,8.0,size=k),RNG.uniform(2.0,48.0,size=k)),1),
    })
    return tx_df, alerts_df

def write_data_dictionary(tables: dict[str, pd.DataFrame]) -> None:
    desc = {
        "dim_date": "Calendar date dimension (2023-2025) for Time Intelligence.",
        "dim_geography": "60 US metro markets across 6 regions with lat/lon & macro risk index.",
        "dim_branch": "60 bank branches with tier, staff, digital adoption & operating cost.",
        "dim_loan_product": "6 banking loan products with APR bands, collateral flag & base LGD.",
        "dim_macro_scenario": "5 macroeconomic stress-testing scenarios.",
        "dim_customer": "28,000 synthetic banking customers (SYNTHETIC_BENCHMARK_V1).",
        "fact_credit_score_history": "84,000 annual credit score snapshots (2023-2025) for risk migration.",
        "fact_loan_applications": "55,000 loan applications (2023-2025) with underwriting outcomes.",
        "fact_loans": "Approved loans with PD, LGD, EAD, ECL, DPD, recovery & risk-adjusted profit.",
        "fact_repayments": "Scheduled/actual loan repayments linked to loans & customers.",
        "fact_transactions": "220,000 banking transactions with PaySim-inspired fraud anomalies.",
        "fact_fraud_alerts": "Rule-engine fraud alerts with TP/FP outcomes, losses & recoveries.",
    }
    rows = []
    for tname, df in tables.items():
        for col in df.columns:
            role = "PK" if (col == df.columns[0] and (col.endswith("_id") or col.endswith("_key"))) else ("FK" if (col.endswith("_id") or col.endswith("_key")) else "Attribute/Metric")
            rows.append({
                "table_name": tname, "table_description": desc.get(tname,""), "row_count": len(df),
                "column_name": col, "data_type": str(df[col].dtype), "column_role": role,
                "null_count": int(df[col].isna().sum()), "distinct_count": int(df[col].nunique(dropna=True)),
                "sample_value": str(df[col].dropna().iloc[0])[:60] if df[col].notna().any() else "",
            })
    pd.DataFrame(rows).to_csv(REF_DIR / "data_dictionary.csv", index=False)

def main():
    print("=" * 68)
    print("RiskLens Synthetic Star-Schema Generator (seed=42)")
    print("=" * 68)
    dim_date = build_dim_date()
    dim_geo = build_dim_geography()
    dim_branch = build_dim_branch(dim_geo)
    dim_product = build_dim_loan_product()
    dim_macro = build_dim_macro_scenario()
    dim_customer = build_dim_customer(28_000, dim_branch, dim_geo)
    fact_cs = build_credit_score_history(dim_customer)
    fact_apps, fact_loans = build_applications_and_loans(55_000, dim_customer, dim_product, dim_geo)
    fact_rep = build_repayments(fact_loans)
    fact_tx, fact_alerts = build_transactions_and_fraud(220_000, dim_customer)

    tables = {
        "dim_date": dim_date, "dim_geography": dim_geo, "dim_branch": dim_branch,
        "dim_loan_product": dim_product, "dim_macro_scenario": dim_macro, "dim_customer": dim_customer,
        "fact_credit_score_history": fact_cs, "fact_loan_applications": fact_apps, "fact_loans": fact_loans,
        "fact_repayments": fact_rep, "fact_transactions": fact_tx, "fact_fraud_alerts": fact_alerts,
    }
    total_rows, total_mb, manifest = 0, 0.0, {}
    for name, df in tables.items():
        p = PROC_DIR / f"{name}.csv"
        df.to_csv(p, index=False)
        mb = p.stat().st_size / (1024*1024)
        total_rows += len(df); total_mb += mb
        manifest[name] = {"rows": len(df), "cols": len(df.columns), "size_mb": round(mb,2)}
        print(f"  [OK] {name:<28s} {len(df):>8,} rows | {len(df.columns):>2} cols | {mb:>6.2f} MB")
    write_data_dictionary(tables)
    lineage = {
        "dataset_id": "RiskLens_Synthetic_Core_v1", "data_origin": "SYNTHETIC_BENCHMARK_V1", "seed": SEED,
        "historical_window": "2023-01-01 to 2025-12-31", "total_rows": total_rows, "total_size_mb": round(total_mb,2),
        "public_benchmarks_referenced_statistically": [
            {"name":"Home Credit Default Risk","usage":"Statistical reference for DTI/tenure/score risk mechanics. NO rows joined."},
            {"name":"Lending Club Loan Data","usage":"Statistical reference for APR bands, terms, vintages & LGD. NO rows joined."},
            {"name":"PaySim Financial Dataset","license":"CC BY-SA 4.0","usage":"Statistical reference for transfer/cash-out fraud velocity & anomalies. NO rows joined."},
        ],
        "tables": manifest,
        "summary_rates": {
            "approval_rate": round(float(fact_apps["is_approved"].mean()), 4),
            "default_rate": round(float(fact_loans["is_default"].mean()), 4),
            "npl_ratio_count": round(float(fact_loans["is_npl"].mean()), 4),
            "npl_ratio_balance": round(float(fact_loans.loc[fact_loans["is_npl"]==1,"outstanding_balance"].sum()/fact_loans["outstanding_balance"].sum()), 4),
            "tx_fraud_rate": round(float(fact_tx["is_fraud"].mean()), 4),
            "alert_count": int(len(fact_alerts)),
            "confirmed_fraud_loss": round(float(fact_alerts["confirmed_fraud_loss"].sum()), 2),
            "total_loan_portfolio": round(float(fact_loans["loan_amount"].sum()), 2),
            "total_outstanding": round(float(fact_loans["outstanding_balance"].sum()), 2),
            "total_ecl": round(float(fact_loans["expected_credit_loss"].sum()), 2),
        }
    }
    (REF_DIR / "dataset_sources_and_lineage.json").write_text(json.dumps(lineage, indent=2), encoding="utf-8")
    (RAW_DIR / "SYNTHETIC_DATA_README.md").write_text("# Raw Data Lineage Notice\n\nAll datasets in `../processed/` are deterministically generated by `../../scripts/01_generate_risklens_data.py` (`seed=42`, `SYNTHETIC_BENCHMARK_V1`). No unrelated public datasets were artificially joined.\n", encoding="utf-8")
    print("-" * 68)
    print(f"TOTAL: {total_rows:,} rows | {total_mb:.2f} MB across {len(tables)} tables")
    print("Key Rates:", json.dumps(lineage["summary_rates"], indent=2))

if __name__ == "__main__":
    main()
