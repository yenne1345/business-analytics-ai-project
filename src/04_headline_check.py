"""Script 04: code-path cross-check of the headline result.

This is a CROSS-CHECK, not a fully independent verification. It re-reads the
raw file through a different I/O path (pyarrow instead of pandas), recounts the
descriptive numbers with plain numpy, rebuilds the design matrix from scratch,
and refits the same specification with statsmodels GLM/Binomial (iteratively
reweighted least squares) instead of Logit (Newton-Raphson). No logistic
regression algorithm is hand-coded.

Because both fits come from statsmodels, this checks the design matrix, the
standardization arithmetic, the aggregation and the file handling. It does not
check statsmodels itself.

Writes exactly one result file: results/04_headline_check.csv
Exits non-zero if any check fails.
"""

from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import statsmodels.api as sm
from scipy.special import expit

RAW = Path("data/raw/train-00000-of-00001-3316810f8df41d3a.parquet")
TABLE_01 = Path("results/01_data_and_descriptives.csv")
TABLE_03 = Path("results/03_model_and_adjusted.csv")
OUT = Path("results/04_headline_check.csv")

TOL_COEF = 1e-6
TOL_SE = 1e-6
TOL_RATE = 1e-9
TOL_PP = 1e-6

LOG1P_COLS = [
    "Administrative",
    "Administrative_Duration",
    "Informational",
    "Informational_Duration",
    "ProductRelated",
    "ProductRelated_Duration",
]
RAW_SCALE_COLS = ["BounceRates", "ExitRates"]


def read_csv_simple(path):
    """Read a CSV into a list of dicts without pandas."""
    import csv

    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def lookup(rows, section, term, column):
    """Find a value by section and term/item label (01 uses item, 03 uses term)."""
    for r in rows:
        if r["section"] == section and r.get("term", r.get("item")) == term:
            return float(r[column])
    raise KeyError(f"{section}/{term} not found")


def main():
    checks = []

    def add(name, source_file, source_value, check_value, tol, note=""):
        diff = abs(float(source_value) - float(check_value))
        checks.append({
            "check": name,
            "source_file": source_file,
            "source_value": float(source_value),
            "check_value": float(check_value),
            "abs_diff": diff,
            "tolerance": tol,
            "status": "pass" if diff <= tol else "FAIL",
            "note": note,
        })

    # --- Independent read: pyarrow only, no pandas -------------------------
    tbl = pq.read_table(RAW)
    n = tbl.num_rows
    revenue = tbl.column("Revenue").to_numpy(zero_copy_only=False).astype(int)
    weekend = tbl.column("Weekend").to_numpy(zero_copy_only=False).astype(bool)
    visitor = np.array(tbl.column("VisitorType").to_pylist(), dtype=object)

    t01 = read_csv_simple(TABLE_01)
    t03 = read_csv_simple(TABLE_03)

    # --- Headline descriptive numbers --------------------------------------
    src_rows = next(float(r["value"]) for r in t01
                    if r["section"] == "shape" and r["item"] == "n_rows")
    add("n_rows", str(TABLE_01), src_rows, n, 0, "row count")

    share_src = lookup(t01, "descriptive", "revenue_true_share", "value")
    add("revenue_true_share", str(TABLE_01), share_src, revenue.mean(), TOL_RATE,
        f"purchases={int(revenue.sum())}")

    for level in ["Returning_Visitor", "New_Visitor", "Other"]:
        src_n = next(float(r["n"]) for r in t01
                     if r["section"] == "category" and r["item"] == "visitor_type_count"
                     and r["level"] == level)
        add(f"count_VisitorType={level}", str(TABLE_01), src_n,
            float((visitor == level).sum()), 0, "session count")

    for level, mask in [("False", ~weekend), ("True", weekend)]:
        src_n = next(float(r["n"]) for r in t01
                     if r["section"] == "category" and r["item"] == "weekend_count"
                     and r["level"] == level)
        add(f"count_Weekend={level}", str(TABLE_01), src_n, float(mask.sum()), 0,
            "session count")

    # --- Rates --------------------------------------------------------------
    for level in ["Returning_Visitor", "New_Visitor", "Other"]:
        mask = visitor == level
        src = next(float(r["value"]) for r in t01
                   if r["section"] == "rate_visitor_type" and r["level"] == level)
        add(f"rate_VisitorType={level}", str(TABLE_01), src,
            float(revenue[mask].mean()), TOL_RATE, "unadjusted rate")

    for level, mask in [("False", ~weekend), ("True", weekend)]:
        src = next(float(r["value"]) for r in t01
                   if r["section"] == "rate_weekend" and r["level"] == level)
        add(f"rate_Weekend={level}", str(TABLE_01), src,
            float(revenue[mask].mean()), TOL_RATE, "unadjusted rate")

    # --- Independently rebuild the design matrix ---------------------------
    X = np.column_stack([
        np.ones(n),
        (visitor == "Returning_Visitor").astype(float),
        (visitor == "Other").astype(float),
        weekend.astype(float),
        *[np.log1p(tbl.column(c).to_numpy(zero_copy_only=False).astype(float))
          for c in LOG1P_COLS],
        *[tbl.column(c).to_numpy(zero_copy_only=False).astype(float)
          for c in RAW_SCALE_COLS],
    ])
    names = (["const", "visitor_returning", "visitor_other", "weekend"]
             + [f"log1p_{c}" for c in LOG1P_COLS] + RAW_SCALE_COLS)

    res = sm.GLM(revenue, X, family=sm.families.Binomial()).fit()
    params = res.params
    print(f"GLM/Binomial converged: {bool(getattr(res, 'converged', True))}; "
          f"iterations={getattr(res, 'fit_history', {}).get('iteration', 'n/a')}")
    if not np.isfinite(params).all():
        raise SystemExit("STOP: cross-check fit produced non-finite coefficients.")

    # --- Compare coefficients and SEs with script 03 -----------------------
    for i, name in enumerate(names):
        add(f"coef_{name}", str(TABLE_03),
            lookup(t03, "coefficient", name, "estimate"), params[i], TOL_COEF,
            "log-odds")
        add(f"se_{name}", str(TABLE_03),
            lookup(t03, "coefficient", name, "se"), res.bse[i], TOL_SE,
            "standard error")

    # --- Headline odds ratios ----------------------------------------------
    for term, idx in [("visitor_returning", 1), ("weekend", 3)]:
        se = res.bse[idx]
        add(f"OR_{term}", str(TABLE_03),
            lookup(t03, "coefficient", term, "odds_ratio"),
            float(np.exp(params[idx])), TOL_COEF, "headline adjusted odds ratio")
        add(f"OR_CI_low_{term}", str(TABLE_03),
            lookup(t03, "coefficient", term, "or_ci_low"),
            float(np.exp(params[idx] - 1.959963984540054 * se)), TOL_COEF,
            "Wald 95% lower bound")
        add(f"OR_CI_high_{term}", str(TABLE_03),
            lookup(t03, "coefficient", term, "or_ci_high"),
            float(np.exp(params[idx] + 1.959963984540054 * se)), TOL_COEF,
            "Wald 95% upper bound")

    # --- Recompute the standardized probabilities and contrasts -------------
    def mean_prob(visitor_shift=None, weekend_shift=None):
        Xm = X.copy()
        if visitor_shift is not None:
            Xm[:, 1] = 1.0 if visitor_shift == "Returning_Visitor" else 0.0
            Xm[:, 2] = 1.0 if visitor_shift == "Other" else 0.0
        if weekend_shift is not None:
            Xm[:, 3] = weekend_shift
        return float(expit(Xm @ params).mean())

    p_new = mean_prob(visitor_shift="New_Visitor")
    p_ret = mean_prob(visitor_shift="Returning_Visitor")
    p_oth = mean_prob(visitor_shift="Other")
    p_wd = mean_prob(weekend_shift=0.0)
    p_we = mean_prob(weekend_shift=1.0)

    for term, value in [
        ("VisitorType=New_Visitor", p_new),
        ("VisitorType=Returning_Visitor", p_ret),
        ("VisitorType=Other", p_oth),
        ("Weekend=False (weekday)", p_wd),
        ("Weekend=True (weekend)", p_we),
    ]:
        add(f"adj_prob_{term}", str(TABLE_03),
            lookup(t03, "adjusted_probability", term, "estimate"), value, TOL_PP,
            "proportion")

    add("contrast_Returning_minus_New", str(TABLE_03),
        lookup(t03, "contrast", "Returning_Visitor_minus_New_Visitor", "estimate"),
        (p_ret - p_new) * 100, TOL_PP, "percentage points (headline)")
    add("contrast_Other_minus_New", str(TABLE_03),
        lookup(t03, "contrast", "Other_minus_New_Visitor", "estimate"),
        (p_oth - p_new) * 100, TOL_PP, "percentage points")
    add("contrast_Weekend_minus_Weekday", str(TABLE_03),
        lookup(t03, "contrast", "Weekend_minus_Weekday", "estimate"),
        (p_we - p_wd) * 100, TOL_PP, "percentage points")

    # --- Plan-compliance checks --------------------------------------------
    forbidden = [r for r in t03 if r["section"] == "coefficient"
                 and ("PageValues" in r["term"] or "Month" in r["term"]
                      or "SpecialDay" in r["term"] or "OperatingSystems" in r["term"]
                      or "Browser" in r["term"] or "Region" in r["term"]
                      or "TrafficType" in r["term"])]
    checks.append({
        "check": "no_unplanned_predictors",
        "source_file": str(TABLE_03),
        "source_value": float(len(forbidden)),
        "check_value": 0.0,
        "abs_diff": float(len(forbidden)),
        "tolerance": 0.0,
        "status": "pass" if not forbidden else "FAIL",
        "note": "no PageValues, Month, SpecialDay or encoded identifiers in the model",
    })

    # --- Write and report ---------------------------------------------------
    import pandas as pd

    out = pd.DataFrame(checks)
    out.to_csv(OUT, index=False)
    failures = out[out["status"] == "FAIL"]
    print(f"\nchecks: {len(out)} | passed: {(out['status'] == 'pass').sum()} | "
          f"failed: {len(failures)}")
    print(f"wrote {OUT}")
    if len(failures):
        print(failures.to_string(index=False))
        raise SystemExit("STOP: cross-check failures. Report before proceeding.")


if __name__ == "__main__":
    main()
