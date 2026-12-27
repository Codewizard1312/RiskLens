# RiskLens — Statistics & Machine Learning Concepts Explained

## 1. Welch's Two-Sample t-Test & Cohen's d
- **Easy English:** Checks whether two group averages (e.g., credit scores of defaulted vs non-defaulted loans) differ more than random chance — *without* assuming equal variance or equal sample size.
- **Why Cohen's d matters:** With 47,000 rows, tiny trivial differences give `p < 0.001`. **Cohen's d** measures the *practical effect size* (`0.2` small, `0.5` medium, `0.8+` large!).

## 2. Chi-Square Test of Independence & Cramér's V
- Checks if two categorical variables (e.g., `Loan Product` vs `Default`, `New Device` vs `Fraud`) are independent. Cramér's V scales strength cleanly from `0` (none) to `1` (perfect).

## 3. Wilson 95% Confidence Interval
- Standard normal CIs can go negative on rare events (like `1.73%` fraud). **Wilson score intervals** stay strictly inside `[0%, 100%]` and remain accurate at low proportions.

## 4. Chronological Split & Target Leakage
- **Leakage:** Accidentally feeding future outcomes (like `days_past_due` or `net_loss`) to predict `is_default`. Gives fake 0.99 AUC in notebooks and fails completely in production!
- **Chronological Split:** Train on **2023–2024**, test on unseen **2025** — mirrors real bank deployment.

## 5. Why PR-AUC Beats Accuracy on Imbalanced Data
- On `1.73%` fraud, predicting "Not Fraud" for every transaction gives **98.27% accuracy** and **0% value**! **PR-AUC** focuses exclusively on Precision vs Recall of the rare fraud class. Our XGBoost model achieved **PR-AUC `0.8864`** vs Dummy `0.0176`!

## 6. Probability Calibration (Platt Scaling & Brier Score)
- Using `scale_pos_weight` boosts recall but **distorts predicted probabilities** (raw XGBoost predicted 0.50+ for borrowers with ~8% true default risk, Brier = `0.1824`!).
- **Platt Scaling** fits a logistic calibration layer on the model's logits, dropping Brier score by **73.5%** (`0.1824 → 0.0483`) so `ECL = PD × LGD × EAD` is financially accurate!

## 7. Exact TreeSHAP (`pred_contribs=True`)
- Assigns every feature an exact fair share (game-theoretic Shapley value) explaining why an individual loan's risk score is higher or lower than average.
- **Crucial Trap We Caught:** Average SHAP *among defaulted loans* for `credit_score_at_orig` is `+0.671` because defaulters had **low** credit scores that pushed risk **up**! Always pair SHAP magnitude with a scatter/correlation check.

## 8. Disparate Impact Ratio (Fairness Audit)
- Ratio of the lowest group's adverse flag rate to the highest group's rate. Below **`0.80`** (EEOC four-fifths rule) flags potential disparate impact requiring legal/governance review.
- In RiskLens: `gender` = **`0.951` (PASS)** | `age_band` = **`0.488` (FLAGGED)**!
