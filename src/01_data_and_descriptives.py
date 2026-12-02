"""Script 01: data check and descriptive table.

Plan step 1: check row count, columns, types, missing values, category values.
Plan step 2: overall share of Revenue=True.
Plan step 3: purchase rates and session counts by VisitorType and by Weekend,
with 95% Wilson confidence intervals.

Data are read from data/raw/ and never modified. No rows are dropped.
Writes exactly one result file: results/01_data_and_descriptives.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/raw/train-00000-of-00001-3316810f8df41d3a.parquet")
OUT = Path("results/01_data_and_descriptives.csv")

EXPECTED_COLUMNS = [
    "Administrative",
    "Administrative_Duration",
    "Informational",
    "Informational_Duration",
    "ProductRelated",
    "ProductRelated_Duration",
    "BounceRates",
    "ExitRates",
    "PageValues",
    "SpecialDay",
    "Month",
    "OperatingSystems",
    "Browser",
    "Region",
    "TrafficType",
    "VisitorType",
    "Weekend",
    "Revenue",
]

PAGE_COUNTS = ["Administrative", "Informational", "ProductRelated"]
DURATIONS = [
    "Administrative_Duration",
    "Informational_Duration",
    "ProductRelated_Duration",
]

# Columns excluded from the primary model by the plan.
EXCLUDED_FROM_MODEL = ["PageValues", "Month", "SpecialDay",
                       "OperatingSystems", "Browser", "Region", "TrafficType"]


def wilson_ci(k, n, z=1.959963984540054):
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def row(section, item, level="", n=np.nan, n_events=np.nan,
        value=np.nan, ci_low=np.nan, ci_high=np.nan, note=""):
    return {
        "section": section,
        "item": item,
        "level": level,
        "n": n,
        "n_events": n_events,
        "value": value,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "note": note,
    }


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)

    # --- Read raw file (read-only) -----------------------------------------
    df = pd.read_parquet(RAW)
    rows = []
    checks = []  # (name, passed, note)

    rows.append(row("shape", "n_rows", value=len(df)))
    rows.append(row("shape", "n_columns", value=df.shape[1]))
    print(f"rows={len(df)} columns={df.shape[1]}")
    print(f"raw file (unmodified): {RAW}")

    # --- Schema and missingness --------------------------------------------
    for col in df.columns:
        rows.append(row(
            "schema", "column", level=col,
            n=int(df[col].notna().sum()),
            value=int(df[col].isna().sum()),
            note=f"dtype={df[col].dtype}; value=missing count",
        ))
    missing_total = int(df.isna().sum().sum())
    print(f"missing values in file: {missing_total}")
    checks.append(("no_missing_values", missing_total == 0,
                   f"{missing_total} missing cells"))

    # --- Checkable data rules (data/README.md) -----------------------------
    checks.append(("rule1_columns",
                   list(df.columns) == EXPECTED_COLUMNS,
                   f"{len(df.columns)} columns; exact match to data/README.md: "
                   f"{list(df.columns) == EXPECTED_COLUMNS}"))
    checks.append(("rule2_revenue_int01",
                   pd.api.types.is_integer_dtype(df["Revenue"])
                   and set(df["Revenue"].unique()) <= {0, 1},
                   f"dtype={df['Revenue'].dtype}; values={sorted(df['Revenue'].unique())}"))
    checks.append(("rule2_weekend_bool",
                   pd.api.types.is_bool_dtype(df["Weekend"]),
                   f"dtype={df['Weekend'].dtype}"))
    counts_ok = all(pd.api.types.is_integer_dtype(df[c]) and df[c].min() >= 0
                    for c in PAGE_COUNTS)
    checks.append(("rule3_page_counts_nonneg_int", counts_ok,
                   "dtypes and minima: "
                   + "; ".join(f"{c}={df[c].dtype}, min={df[c].min()}"
                               for c in PAGE_COUNTS)))
    durs_ok = all(df[c].min() >= 0 for c in DURATIONS)
    checks.append(("rule4_durations_nonneg", durs_ok,
                   "; ".join(f"{c}: min={df[c].min()}" for c in DURATIONS)
                   + " (units undocumented in the card)"))
    checks.append(("rule6_row_count_12330", len(df) == 12330,
                   f"{len(df)} rows; dataset card reports 12,330"))

    for name, passed, note in checks:
        rows.append(row("rule", name, level="pass" if passed else "FAIL", note=note))
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {note}")

    # --- Category values ----------------------------------------------------
    visit_counts = df["VisitorType"].value_counts()
    for level, count in visit_counts.items():
        rows.append(row("category", "visitor_type_count", level=level, n=int(count)))
    weekend_counts = df["Weekend"].value_counts()
    for level, count in weekend_counts.items():
        rows.append(row("category", "weekend_count", level=str(level), n=int(count)))
    rows.append(row("category", "month_categories",
                    value=int(df["Month"].nunique()),
                    note=", ".join(sorted(df["Month"].unique()))))
    print(f"VisitorType counts: {visit_counts.to_dict()}")
    print(f"Weekend counts: {weekend_counts.to_dict()}")

    # --- Exact duplicate rows (reported, never removed) --------------------
    dup_count = int(df.duplicated(keep="first").sum())
    rows.append(row("duplicates", "exact_duplicate_rows", n=dup_count,
                    value=dup_count / len(df),
                    note="identical across all 18 columns; retained. Not treated "
                         "as evidence that the same user appears twice."))
    print(f"exact duplicate rows (all 18 columns): {dup_count} (retained)")

    # --- Row count after every filter/merge/drop ---------------------------
    rows.append(row("drop", "rows_dropped", n=len(df), value=0,
                    note=f"before={len(df)}, after={len(df)}, dropped=0; "
                         "reason: plan step 1 requires retaining all rows, no "
                         "filters, merges or deduplication applied"))
    print(f"rows before={len(df)} | after={len(df)} | dropped=0 "
          "(no filters, merges or deduplication)")

    # --- Descriptive outcome -------------------------------------------------
    y = df["Revenue"].astype(bool)
    n = len(y)
    k = int(y.sum())
    lo, hi = wilson_ci(k, n)
    rows.append(row("descriptive", "revenue_true_share", n=n, n_events=k,
                    value=k / n, ci_low=lo, ci_high=hi,
                    note="Wilson 95% CI; outcome Revenue=True (mapped from 1)"))
    rows.append(row("descriptive", "always_no_purchase_accuracy", n=n, n_events=k,
                    value=1 - k / n,
                    note="baseline share predicted correctly by always "
                         "predicting no purchase"))
    print(f"Revenue=True: {k}/{n} = {k/n:.4f} (95% CI {lo:.4f}-{hi:.4f})")
    print(f"always-no-purchase accuracy: {1 - k/n:.4f}")

    # --- Rates by VisitorType and by Weekend --------------------------------
    for level, sub in df.groupby("VisitorType", observed=True, sort=False):
        nn = len(sub)
        kk = int(sub["Revenue"].sum())
        lo, hi = wilson_ci(kk, nn)
        rows.append(row("rate_visitor_type", "purchase_rate", level=level,
                        n=nn, n_events=kk, value=kk / nn, ci_low=lo, ci_high=hi,
                        note="unadjusted association; Wilson 95% CI"))
        print(f"VisitorType={level}: {kk}/{nn} = {kk/nn:.4f} "
              f"(95% CI {lo:.4f}-{hi:.4f})")

    for level, sub in df.groupby("Weekend", observed=True, sort=False):
        nn = len(sub)
        kk = int(sub["Revenue"].sum())
        lo, hi = wilson_ci(kk, nn)
        rows.append(row("rate_weekend", "purchase_rate", level=str(level),
                        n=nn, n_events=kk, value=kk / nn, ci_low=lo, ci_high=hi,
                        note="unadjusted association; Wilson 95% CI"))
        print(f"Weekend={level}: {kk}/{nn} = {kk/nn:.4f} "
              f"(95% CI {lo:.4f}-{hi:.4f})")

    # --- Save one table, only if every coded check passed --------------------
    failed = [name for name, ok, _ in checks if not ok]
    if failed:
        raise SystemExit(
            f"STOP: rule checks failed: {failed}. Nothing was written by this run. "
            f"Any {OUT} already on disk comes from an earlier run and must not be "
            "treated as a result of this failed run. Ask before proceeding."
        )

    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(f"\nwrote {OUT} ({len(out)} rows)")


if __name__ == "__main__":
    main()
