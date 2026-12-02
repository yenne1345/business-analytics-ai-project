"""Script 03: planned logistic regression and adjusted comparisons.

Plan step 4: logistic regression of Revenue on VisitorType, Weekend and the
prespecified browsing-behaviour controls (the six page counts/durations plus
BounceRates and ExitRates). No interactions. No PageValues. The encoded
context fields (OperatingSystems, Browser, Region, TrafficType) and the
calendar fields (Month, SpecialDay) are outside the planned control set.

Plan step 5: adjusted associations with 95% CIs, adjusted predicted
probabilities, and probability differences in percentage points.

Fitting choices (not specified by the plan):
  - the six counts/durations enter as log1p; BounceRates and ExitRates enter
    on their raw scale; nothing is standardized
  - maximum likelihood (statsmodels Logit), Wald 95% CIs
  - adjusted probabilities standardize over the observed 12,330 sessions
  - CIs for probabilities and differences use the delta method
  - if the fit does not converge, stop without writing results

Writes exactly one result file: results/03_model_and_adjusted.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

RAW = Path("data/raw/train-00000-of-00001-3316810f8df41d3a.parquet")
OUT = Path("results/03_model_and_adjusted.csv")

Z = 1.959963984540054
LOG1P_COLS = [
    "Administrative",
    "Administrative_Duration",
    "Informational",
    "Informational_Duration",
    "ProductRelated",
    "ProductRelated_Duration",
]
RAW_SCALE_COLS = ["BounceRates", "ExitRates"]
VISITOR_LEVELS = ["New_Visitor", "Returning_Visitor", "Other"]


def build_design(df):
    """Named design matrix with explicit reference categories.

    Reference levels: VisitorType = New_Visitor, Weekend = False.
    """
    x = pd.DataFrame(index=df.index)
    x["const"] = 1.0
    x["visitor_returning"] = (df["VisitorType"] == "Returning_Visitor").astype(float)
    x["visitor_other"] = (df["VisitorType"] == "Other").astype(float)
    x["weekend"] = df["Weekend"].astype(float)
    for c in LOG1P_COLS:
        x[f"log1p_{c}"] = np.log1p(df[c].astype(float))
    for c in RAW_SCALE_COLS:
        x[c] = df[c].astype(float)
    return x


def set_level(X, col, value):
    """Return a copy of X with one indicator column set to value."""
    X2 = X.copy()
    X2[col] = value
    return X2


def set_visitor(X, level):
    X2 = X.copy()
    X2["visitor_returning"] = 1.0 if level == "Returning_Visitor" else 0.0
    X2["visitor_other"] = 1.0 if level == "Other" else 0.0
    return X2


def quantities(X, params):
    """Five standardized probabilities and three contrasts (proportions)."""
    probs = np.empty((len(X), len(VISITOR_LEVELS) + 2))
    for j, level in enumerate(VISITOR_LEVELS):
        eta = set_visitor(X, level).to_numpy() @ params
        probs[:, j] = 1.0 / (1.0 + np.exp(-eta))
    for j, level in enumerate([0.0, 1.0]):
        eta = set_level(X, "weekend", level).to_numpy() @ params
        probs[:, len(VISITOR_LEVELS) + j] = 1.0 / (1.0 + np.exp(-eta))

    mean_p = probs.mean(axis=0)
    return np.concatenate([
        mean_p,
        [mean_p[1] - mean_p[0],   # Returning vs New
         mean_p[2] - mean_p[0],   # Other vs New
         mean_p[4] - mean_p[3]],  # weekend vs weekday, averaged over observed mix
    ])


def delta_method(X, params, cov):
    est = quantities(X, params)
    h = 1e-6
    jac = np.zeros((len(est), len(params)))
    for i in range(len(params)):
        step = np.zeros_like(params)
        step[i] = h
        jac[:, i] = (quantities(X, params + step) - quantities(X, params - step)) / (2 * h)
    se = np.sqrt(np.einsum("ij,jk,ik->i", jac, cov, jac))
    return est, se


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(RAW)
    print(f"rows={len(df)}; no rows dropped (plan step 1)")

    y = df["Revenue"].astype(int)
    X = build_design(df)
    print("design columns: " + ", ".join(X.columns))
    print("reference levels: VisitorType=New_Visitor, Weekend=False")
    print("excluded from model: PageValues, Month, SpecialDay, "
          "OperatingSystems, Browser, Region, TrafficType")

    assert df["VisitorType"].isin(VISITOR_LEVELS).all()
    assert set(np.unique(df["Weekend"])) == {True, False}

    model = sm.Logit(y, X)
    res = model.fit(disp=0, maxiter=200)

    converged = bool(res.mle_retvals.get("converged", False))
    print(f"converged={converged}; iterations={res.mle_retvals.get('iterations')}")
    if not converged:
        raise SystemExit(
            "STOP: the logistic model did not converge. No results were written. "
            "Ask before changing the method."
        )
    if not np.isfinite(res.params).all():
        raise SystemExit("STOP: non-finite coefficients. No results were written.")

    params = res.params.to_numpy()
    cov = res.cov_params().to_numpy()
    n = len(y)
    events = int(y.sum())
    k = X.shape[1]

    rows = []

    def add(section, term, estimate=np.nan, se=np.nan, ci_low=np.nan, ci_high=np.nan,
            statistic=np.nan, p_value=np.nan, odds_ratio=np.nan,
            or_ci_low=np.nan, or_ci_high=np.nan, units="", note=""):
        rows.append({
            "section": section, "term": term,
            "estimate": estimate, "se": se,
            "ci_low": ci_low, "ci_high": ci_high,
            "statistic": statistic, "p_value": p_value,
            "odds_ratio": odds_ratio, "or_ci_low": or_ci_low,
            "or_ci_high": or_ci_high, "units": units, "note": note,
        })

    # --- Model terms --------------------------------------------------------
    ci = res.conf_int()
    for term in X.columns:
        b = res.params[term]
        se = res.bse[term]
        lo, hi = ci.loc[term]
        is_control = term.startswith("log1p_") or term in RAW_SCALE_COLS
        note = "control; log1p scale" if term.startswith("log1p_") else (
            "control; raw scale" if is_control else "")
        add("coefficient", term, estimate=b, se=se, ci_low=lo, ci_high=hi,
            statistic=res.tvalues[term], p_value=res.pvalues[term],
            odds_ratio=np.exp(b), or_ci_low=np.exp(lo), or_ci_high=np.exp(hi),
            units="log_odds" if not note.startswith("control") else "log_odds_per_unit",
            note=note)

    print("\nkey terms (odds ratios, Wald 95% CI):")
    for term in ["visitor_returning", "visitor_other", "weekend"]:
        print(f"  {term}: OR={np.exp(res.params[term]):.3f} "
              f"({np.exp(ci.loc[term, 0]):.3f}-{np.exp(ci.loc[term, 1]):.3f}), "
              f"p={res.pvalues[term]:.4g}")

    # --- Reference levels, recorded in the file ------------------------------
    add("reference", "VisitorType", note="reference = New_Visitor")
    add("reference", "Weekend", note="reference = False (weekday)")

    # --- Fit diagnostics -----------------------------------------------------
    llf, llnull = res.llf, res.llnull
    fitted = res.predict(X)
    cond = float(np.linalg.cond(X.to_numpy()))
    add("fit", "n_sessions", estimate=n, units="count")
    add("fit", "n_purchases", estimate=events, units="count")
    add("fit", "n_parameters", estimate=k, units="count")
    add("fit", "events_per_parameter", estimate=events / k, units="ratio")
    add("fit", "converged", estimate=float(converged), units="bool")
    add("fit", "log_likelihood", estimate=llf, units="log_lik")
    add("fit", "aic", estimate=res.aic, units="aic")
    add("fit", "mcfadden_pseudo_r2", estimate=1 - llf / llnull, units="ratio")
    add("fit", "design_condition_number", estimate=cond, units="ratio")
    add("fit", "min_fitted_probability", estimate=float(fitted.min()), units="proportion")
    add("fit", "max_fitted_probability", estimate=float(fitted.max()), units="proportion")
    add("fit", "n_fitted_probability_gt_0.999", estimate=int((fitted > 0.999).sum()),
        units="count", note="separation screen")

    print(f"\nlog-likelihood={llf:.2f}, AIC={res.aic:.2f}, "
          f"pseudo-R2={1 - llf / llnull:.4f}, condition number={cond:.1f}")
    print(f"fitted probability range: {fitted.min():.5f} to {fitted.max():.5f}")

    # --- Adjusted probabilities and contrasts --------------------------------
    est, se = delta_method(X, params, cov)
    labels = [
        ("adjusted_probability", "VisitorType=New_Visitor", "proportion"),
        ("adjusted_probability", "VisitorType=Returning_Visitor", "proportion"),
        ("adjusted_probability", "VisitorType=Other", "proportion"),
        ("adjusted_probability", "Weekend=False (weekday)", "proportion"),
        ("adjusted_probability", "Weekend=True (weekend)", "proportion"),
        ("contrast", "Returning_Visitor_minus_New_Visitor", "percentage_points"),
        ("contrast", "Other_minus_New_Visitor", "percentage_points"),
        ("contrast", "Weekend_minus_Weekday", "percentage_points"),
    ]

    print("\nadjusted probabilities (standardized over observed sessions):")
    for i, (section, term, units) in enumerate(labels):
        scale = 100.0 if units == "percentage_points" else 1.0
        point = est[i] * scale
        lo = (est[i] - Z * se[i]) * scale
        hi = (est[i] + Z * se[i]) * scale
        add(section, term, estimate=point, se=se[i] * scale, ci_low=lo, ci_high=hi,
            units=units,
            note=("delta-method 95% CI; standardized over the observed sessions"
                  if units == "proportion" else
                  "delta-method 95% CI; percentage-point difference"))
        print(f"  {term}: {point:.2f}{'%' if units == 'percentage_points' else ''} "
              f"(95% CI {lo:.2f} to {hi:.2f})")

    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(f"\nwrote {OUT} ({len(out)} rows)")


if __name__ == "__main__":
    main()
