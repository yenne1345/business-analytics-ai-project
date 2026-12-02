"""Script 02: the one approved figure.

Two panels on a shared percentage scale: unadjusted purchase rates by
VisitorType and by Weekend, with 95% Wilson confidence intervals and group
counts in the labels.

Every plotted number is read from results/01_data_and_descriptives.csv, so the
figure cannot disagree with the table.

Writes exactly one result file: results/02_unadjusted_rates.png
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SRC = Path("results/01_data_and_descriptives.csv")
OUT = Path("results/02_unadjusted_rates.png")

VISITOR_ORDER = ["New_Visitor", "Returning_Visitor", "Other"]
WEEKEND_ORDER = ["False", "True"]
WEEKEND_LABELS = {"False": "Weekday", "True": "Weekend"}
COLOR = "#3b6ea5"


def load_rates():
    df = pd.read_csv(SRC)
    rates = df[df["section"].isin(["rate_visitor_type", "rate_weekend"])].copy()

    # The figure must not plot a number the table does not contain.
    assert len(rates) == 5, f"expected 5 rate rows in {SRC}, found {len(rates)}"
    assert rates[["value", "ci_low", "ci_high"]].notna().all().all(), \
        "missing rate or interval in source table"
    assert (rates["ci_low"] <= rates["value"]).all() and \
           (rates["value"] <= rates["ci_high"]).all(), \
        "interval does not bracket its rate in source table"
    assert set(rates[rates["section"] == "rate_visitor_type"]["level"]) == set(VISITOR_ORDER), \
        "visitor-type levels do not match the expected categories"
    assert set(rates[rates["section"] == "rate_weekend"]["level"].astype(str)) == set(WEEKEND_ORDER), \
        "weekend levels do not match the expected categories"

    visitor = (rates[rates["section"] == "rate_visitor_type"]
               .set_index("level").loc[VISITOR_ORDER].reset_index())
    weekend = (rates[rates["section"] == "rate_weekend"]
               .assign(level=lambda d: d["level"].astype(str))
               .set_index("level").loc[WEEKEND_ORDER].reset_index())
    return visitor, weekend


def draw_panel(ax, frame, labels, title, ymax):
    x = np.arange(len(frame))
    rate = frame["value"].to_numpy() * 100
    lower = rate - frame["ci_low"].to_numpy() * 100
    upper = frame["ci_high"].to_numpy() * 100 - rate

    ax.bar(x, rate, width=0.55, color=COLOR, alpha=0.85,
           edgecolor="black", linewidth=0.6, zorder=2)
    ax.errorbar(x, rate, yerr=[lower, upper], fmt="none", ecolor="black",
                elinewidth=1.1, capsize=5, zorder=3)

    for xi, ri, up in zip(x, rate, rate + upper):
        ax.annotate(f"{ri:.1f}%", (xi, up), textcoords="offset points",
                    xytext=(0, 5), ha="center", va="bottom", fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, ymax)
    ax.set_title(title, fontsize=10, loc="left")
    ax.yaxis.grid(True, color="0.85", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    visitor, weekend = load_rates()

    # Shared scale for both panels: 0 to the next multiple of 5% above the
    # highest Wilson upper bound anywhere in the figure.
    highest = max(visitor["ci_high"].max(), weekend["ci_high"].max()) * 100
    ymax = int(np.ceil(highest / 5.0) * 5)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), dpi=300,
                             gridspec_kw={"width_ratios": [3, 2]})

    draw_panel(
        axes[0], visitor,
        [f"{lvl}\n(n = {int(n):,})" for lvl, n in
         zip(visitor["level"], visitor["n"])],
        "By visitor type", ymax,
    )
    draw_panel(
        axes[1], weekend,
        [f"{WEEKEND_LABELS[lvl]}\n(n = {int(n):,})" for lvl, n in
         zip(weekend["level"], weekend["n"])],
        "By session day", ymax,
    )
    axes[0].set_ylabel("Unadjusted purchase rate (%)")

    fig.suptitle("Unadjusted purchase rates with 95% Wilson intervals",
                 fontsize=12, x=0.01, ha="left")
    fig.text(0.01, 0.01,
             "Unadjusted associations only; not causal effects. "
             "Rates and intervals read from results/01_data_and_descriptives.csv.",
             fontsize=8, color="0.3", ha="left")
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))

    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"read {SRC}: 5 rate rows")
    print(f"shared y-axis: 0-{ymax}%")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
