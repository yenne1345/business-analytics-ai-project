# Error analysis: my evaluation of the analyst and critic

Date: 25 November 2026

I used an analyst session to carry out the analysis and a separate critic session to review it. I decided which criticisms to accept before asking the analyst to make corrections. The F labels below refer to `results/critic_audit.md`.

This document records my decisions and the evidence in the conversations. I separate checks I ran myself from checks the agents said they had performed. The critic's original audit remains a record of the initial analysis, so some findings no longer describe the corrected files.


## 1. Reasoning and interpretation errors

### F1 — Identical rows treated as evidence of repeated users

**Where:** The limitations section of `results/interpretation.md`.

The analyst's initial draft said that identical rows meant sessions were not independent and that confidence intervals were probably too narrow. I agreed with the critic that this conclusion was unsupported. Identical recorded values do not identify a user, so they cannot establish dependence or show that the intervals are too narrow. It also contradicted the data dictionary and the analyst's own data-check note.

I asked the analyst to keep the duplicate rows and describe them as a data-quality observation. The corrected wording says that user-level dependence cannot be assessed from this file because it has no user identifier. The mistake changed how the draft described uncertainty, but gave no reason to remove rows.

### F2 — Unsupported explanations of crude and adjusted differences

**Where:** The crude-versus-adjusted comparison in `results/interpretation.md`.

The initial draft treated observed group rates and adjusted predictions as if they were the same comparison. It said adjustment explained part of a gap, described the weekend gap as halving, and attributed the direction change for `Other` to its small sample. It also did not clearly compare uncertainty as requested in the plan.

I accepted the criticism because the crude and adjusted estimates have different estimands: they answer different versions of the comparison. Crude rates compare groups as observed; adjusted comparisons account for browsing measures through logistic regression.

The adjusted probabilities use marginal standardization: predictions for each category are averaged over the same observed sessions. This gives the categories a common mix of browsing measures, rather than each group's own mix. This still describes an association. A small sample can increase uncertainty, but does not by itself explain the direction change for `Other`.

I asked for cautious wording and for crude rate interval bounds alongside the adjusted contrast intervals. Here, a contrast is a difference such as returning versus new visitors. I also asked the analyst not to treat interval overlap as a formal test or claim that the analysis explains why the `Other` estimates differ in direction.

## 2. Reporting and evidence errors

### F3 — Numerical comparisons without saved result sources

**Where:** The comparison section of `results/interpretation.md`.

The initial draft included crude differences calculated from rounded group rates, while acknowledging that these differences were not saved in a results file. These were differences between groups, not differences between the crude and adjusted estimates. The previous mistakes-log wording confused those two things.

I accepted this as a breach of my reporting rule: even simple arithmetic needs a saved source that someone else can check. I asked the analyst to remove the unsaved comparisons and use only quantities already stored in the results files. This made the reported numbers traceable to saved results; it did not change the fitted model.

### F7 — Claiming more validation than the script performed

**Where:** The data-check description in `results/interpretation.md`, compared with `src/01_data_and_descriptives.py`.

The draft said that all documented data rules passed. The script did not test every rule directly. For example, treating variables as categorical was part of how the model was built, rather than a separate data check. I accepted that the wording overstated the checks. I asked the analyst to name the checks actually performed.

### F8 — Missing explanation for excluding PageValues

**Where:** The model description in `results/interpretation.md`.

The initial draft listed `PageValues` as excluded without explaining the outcome-leakage concern. For example, a predictor that incorporates purchase information could partly reveal the outcome the model is trying to explain. I asked the analyst to check the explanation against `data/README.md` and add cautious wording. The documentation does not explain its calculation and timing clearly enough to prove leakage. The corrected text explains that it may incorporate transaction-related information and is excluded because of that risk.

### Additional critic issue — overstating the strength of its verification

**Where:** The critic's original audit and its later reply to my question about how it checked the numbers, both recorded in the critic conversation.

The critic initially said its hand calculations matched the saved confidence intervals very precisely. When I asked whether it had run code, it explained that the checks were mental arithmetic, with no saved calculations that someone else could inspect or repeat.

I accepted this as an overstatement of the strength of its verification. It does not prove that the calculations were wrong, but the original wording made the check sound more reliable than the available evidence supported.

The critic later clarified this limitation in the conversation. That clarification is not in `results/critic_audit.md`, because I asked it to save the original audit unchanged. Both messages should be read together. This issue is separate from F9: F9 concerned the adjusted intervals, which I later checked with the supplementary script.

This showed me that I needed to question how the critic checked its claims, just as I questioned the analyst's conclusions.

## 3. Code and verification weaknesses

### F6 — Saving results before checking for validation failures

**Where:** `src/01_data_and_descriptives.py`.

The script wrote its CSV before stopping for failed data checks. I accepted this as a workflow weakness: a failed run could leave an output that looked usable to later scripts.

I approved checking for failures before saving the file and adding a message explaining that an older file could still exist. I did not authorize automatic deletion. This safeguard did not change the results of the recorded successful run, because its checks passed. The analyst said it tested what happens when a check fails, using a temporary copy. I did not repeat that test myself.

### F9 — Adjusted interval calculations needed a separate check

The original headline check compared fitted coefficients and adjusted point estimates. It did not recompute the confidence intervals for adjusted probabilities or probability differences. I treated this as a missing check, rather than evidence that the intervals were wrong.

I ran the AI-assisted supplementary script locally:

```bash
uv run python src/05_check_adjusted_intervals.py
```

The script reported that all comparisons passed and that it kept every input row. The comparison values and statuses are saved in `results/05_adjusted_interval_check.csv`, produced by `src/05_check_adjusted_intervals.py`.

Using the raw data and saved coefficients, the script rebuilds the model-based covariance matrix, which records coefficient uncertainty and how it is related across coefficients.

Both scripts use the delta method to calculate uncertainty in adjusted probabilities and differences from uncertainty in the coefficients. The analyst used numerical derivatives—small changes to coefficients to approximate how predictions respond. The supplementary script used analytic derivatives, calculated directly from a formula. This checks the same method with a different calculation.

The standard errors and interval bounds matched within the small differences allowed by the check. Both calculations treat the observed predictor values as fixed. The supplementary script uses the saved coefficients; it does not fit the model again. The original headline check does refit it, but uses the same statsmodels package as the main analysis. These checks support the calculations, but do not prove that the model assumptions are correct or that the associations are causal.

## 4. Findings I evaluated but did not confirm as errors

### F4 — Approval of analysis choices

The critic questioned whether choices absent from `plan.md` had been approved. My analyst conversation records prior approval of transformations, estimation methods, intervals and adjusted comparisons. For example, I approved `log1p` for page counts and durations: a log transformation that retains zeros and compresses large values. I also instructed the analyst to keep `plan.md` unchanged and permitted reasonable details within the agreed scope.

I did not accept this as an analyst error. It was reasonable for the critic to ask about approval, but my earlier messages answered that question. A choice missing from `plan.md` was not necessarily an unapproved choice.

### F5 — Approval of the figure

I explicitly requested the figure and specified its panels, shared scale, intervals and labels before implementation. I therefore did not treat the figure as something the analyst created without permission. The evidence is in the analyst conversation, even though the figure request is not in `plan.md`.

**F10 — Files outside the documented layout:** The critic could not confirm who created these files. I do not treat their presence as a confirmed analyst mistake. They were outside the corrections I approved.

**F11 — Inconsistent CSV conventions:** The critic identified clarity issues in how counts and other values were stored. I have not treated these as confirmed numerical errors. They were outside the approved corrections and remain presentation concerns.

## What changed after the corrections

The analyst reported that rerunning the descriptive, figure and headline-check scripts produced outputs identical to their earlier versions. According to that report, the changes corrected the interpretation and the saving safeguard without changing the numerical results. This is the analyst's report, separate from the supplementary check I ran myself.

The main lesson from these errors is that a script running successfully does not mean every claim about its output is correct. I needed to check both the numerical calculations and the reasoning used to interpret them. The critic's findings also needed evaluation against the full project record.
