"""AI-assisted supplementary check; run from the project root:

Reads raw data and saved coefficients; never imports/runs analyst scripts.
Reconstructs the model-based information matrix and uses analytic gradients
instead of script 03's finite differences. Does NOT independently refit the
model or establish model validity. Treats observed covariates as fixed, as 03
does. No randomness, filters, merges or row drops. No language-model calls.
Writes only results/05_adjusted_interval_check.csv (overwrites on rerun).
Authoring model: ChatGPT Codex; exact model version unavailable in this UI.
Keep the authoring conversation alongside this script for provenance.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit

Z = 1.959963984540054
LOG = ["Administrative", "Administrative_Duration", "Informational",
       "Informational_Duration", "ProductRelated", "ProductRelated_Duration"]
NAMES = ["const", "visitor_returning", "visitor_other", "weekend"] + [
    "log1p_" + c for c in LOG] + ["BounceRates", "ExitRates"]


def calculate(df, saved):
    """Return check rows; fail explicitly on invalid input or missing terms."""
    if len(df) == 0 or df.isna().any().any():
        raise ValueError("Empty data or missing values; stop without dropping rows.")
    if not df.VisitorType.isin(["New_Visitor", "Returning_Visitor", "Other"]).all():
        raise ValueError("Unexpected visitor category.")
    if str(df.Weekend.dtype) != "bool" or not df.Revenue.isin([0, 1]).all():
        raise ValueError("Unexpected Weekend or Revenue coding.")
    if (df[LOG + ["BounceRates", "ExitRates"]] < 0).any().any():
        raise ValueError("Negative browsing measure; stop for review.")
    coef = saved[saved.section == "coefficient"].set_index("term")
    if len(coef) != len(NAMES) or set(coef.index) != set(NAMES):
        raise ValueError("Saved coefficient set differs from intended model.")
    beta = coef.loc[NAMES, "estimate"].to_numpy(float)
    x = np.column_stack([np.ones(len(df)),
                         (df.VisitorType == "Returning_Visitor").astype(float),
                         (df.VisitorType == "Other").astype(float),
                         df.Weekend.astype(float),
                         np.log1p(df[LOG].to_numpy(float)),
                         df[["BounceRates", "ExitRates"]].to_numpy(float)])
    if not np.isfinite(x).all() or not np.isfinite(beta).all():
        raise ValueError("Non-finite model inputs.")
    p = expit(x @ beta)
    # Inverse Fisher information for ordinary, unpenalized logistic regression.
    cov = np.linalg.inv(x.T @ ((p * (1 - p))[:, None] * x))
    output = []

    def compare(label, field, reported, checked, tolerance=1e-6):
        difference = abs(float(reported) - float(checked))
        passed = np.isfinite(difference) and difference <= tolerance
        output.append(dict(quantity=label, field=field, reported=reported,
                           checked=checked, absolute_difference=difference,
                           tolerance=tolerance, status="pass" if passed else "FAIL"))

    for name, se in zip(NAMES, np.sqrt(np.diag(cov))):
        compare(name, "coefficient_se", coef.loc[name, "se"], se)
    fit = saved[saved.section == "fit"].set_index("term")
    compare("n_sessions", "estimate", fit.loc["n_sessions", "estimate"], len(df), 0)
    compare("n_purchases", "estimate", fit.loc["n_purchases", "estimate"], df.Revenue.sum(), 0)

    labels = ["VisitorType=New_Visitor", "VisitorType=Returning_Visitor",
              "VisitorType=Other", "Weekend=False (weekday)", "Weekend=True (weekend)"]
    estimates, gradients = [], []
    for j in range(5):
        scenario = x.copy()
        if j < 3:
            scenario[:, 1] = float(j == 1)
            scenario[:, 2] = float(j == 2)
        else:
            scenario[:, 3] = float(j == 4)
        predicted = expit(scenario @ beta)
        estimates.append(predicted.mean())
        # d mean(sigmoid(X beta)) / d beta = mean(p (1-p) X).
        gradients.append((predicted * (1 - predicted)) @ scenario / len(df))
    for label, a, b in [("Returning_Visitor_minus_New_Visitor", 1, 0),
                        ("Other_minus_New_Visitor", 2, 0),
                        ("Weekend_minus_Weekday", 4, 3)]:
        labels.append(label)
        estimates.append(100 * (estimates[a] - estimates[b]))
        gradients.append(100 * (gradients[a] - gradients[b]))
    for label, estimate, gradient in zip(labels, estimates, gradients):
        row = saved[saved.term == label]
        if len(row) != 1:
            raise ValueError("Missing or duplicate saved quantity: " + label)
        se = np.sqrt(gradient @ cov @ gradient)
        for field, value in [("estimate", estimate), ("se", se),
                             ("ci_low", estimate - Z * se),
                             ("ci_high", estimate + Z * se)]:
            compare(label, field, row.iloc[0][field], value)
    return pd.DataFrame(output)


def main():
    raw = Path("data/raw/train-00000-of-00001-3316810f8df41d3a.parquet")
    df = pd.read_parquet(raw)
    print(f"Read {len(df)} rows; retained {len(df)}; no filters, merges or drops.")
    checks = calculate(df, pd.read_csv("results/03_model_and_adjusted.csv"))
    out = Path("results/05_adjusted_interval_check.csv")
    out.parent.mkdir(exist_ok=True)
    checks.to_csv(out, index=False)
    failed = checks[checks.status != "pass"]
    print(f"{len(checks) - len(failed)}/{len(checks)} passed. Saved {out}")
    if len(failed):
        print(failed.to_string(index=False))
        raise SystemExit("Check failed: investigate; do not change the analysis to force agreement.")
    print("Agreement verifies these calculations, not the model assumptions or causal validity.")


if __name__ == "__main__":
    main()
