I read `AGENTS.md`, `plan.md`, `data/README.md`, all four scripts, all four result files, the figure, and `results/interpretation.md`. I ran nothing and edited nothing. Everything below is from static reading plus hand arithmetic on the saved numbers.

## Headline

The pipeline is unusually disciplined: the reported numbers match the saved result files, the figure matches the table, the model is the planned specification with the planned reference categories, and the writing avoids causal language. The significant problems are in **reasoning about dependence and about what the crude-vs-adjusted comparison means**, plus **one plan rule (every number traceable to a results file) that the write-up knowingly breaks**.

---

## Findings, most serious first

### F1 (High) — Duplicate rows are inferred to be the same unit. This is the claim you flagged, and it is wrong.

**Where:** `results/interpretation.md:110-112`

> "The 125 duplicate rows mean sessions are not strictly independent, so the intervals are likely a little too narrow"

**Evidence against it, from the project's own files:**

1. Identical values in 18 columns do not identify a user. Two different sessions/users can share the same recorded profile — especially here, where the features are coarse and heavily tied (page counts 0–2, `BounceRates`/`ExitRates` are page averages, `Month` is one of 10, `Weekend` is binary). Exact equality of a low-cardinality feature vector is weak evidence of identity, not proof of it.
2. `data/README.md:7` states, from the dataset card, that "each session belongs to a different user in that period." So the documented data model says rows are *not* repeated users. The claim contradicts the documentation the analysis is required to use.
3. The analyst's own script already got this right. `src/01_data_and_descriptives.py:149-152` writes: "identical across all 18 columns; retained. **Not treated as evidence that the same user appears twice.**"
4. The write-up contradicts itself four lines earlier: `interpretation.md:20-22` says the duplicates "are reported as a data-quality note only and are not treated as evidence that one user appears twice."

So the Limits section reverses a correct, deliberate choice made in script 01. It is also an unsupported directional claim ("intervals are likely a little too narrow") under `AGENTS.md` rule 6.

Two secondary problems in the same sentence: (a) at 125/12,330 ≈ 1.0%, even genuine duplication of that size would barely move standard errors, so "too narrow" overstates the magnitude; (b) "which the plan does not allow" is not accurate — `plan.md:30` forbids dropping/deduplicating *in the primary analysis*; `plan.md:38` says to ask before unplanned choices, which is a different thing from a prohibition.

**Suggested correction (for you to approve, not me to write):** make the duplicate note a data-quality observation only — identical recorded profiles across 18 columns, no user identifier in the file, so user-level dependence cannot be assessed — and delete the non-independence/precision inference.

---

### F2 (High) — The "how adjustment changed the picture" narrative compares two different estimands and misattributes the sign flip.

**Where:** `results/interpretation.md:74-90`, especially `:83-86`

The crude gaps (differences of *group-specific* observed rates) and the adjusted gaps (a *standardized marginal contrast* over the pooled 12,330-session covariate distribution, per `03:16` and `03:221-225`) are not the same quantity. Moving from one to the other changes both the conditioning set *and* the weighting (each group's own covariate mix vs the pooled mix). So:

- `:76-79` "the gap stays negative but shrinks… adjustment explains part of, but not all of, the crude difference" attributes the whole change to confounding. Part of it is reweighting. "Explains" is also mildly mediational language under rule 6.
- `:80-82` "the crude gap of about 2.5 points **halves** to 0.9 points" — the arithmetic is wrong as a description: 2.5 → 0.9 is a fall of about 64%, not a halving.
- `:83-86` is the clearest error. It says the `Other` sign change "reflects how little the 85 sessions constrain the estimate." The saved numbers show otherwise: crude `Other` rate 18.8% is **below** `New_Visitor` 24.9% (`01…csv:40-41`), yet the conditional coefficient is **positive** (`03…csv:4`, +0.218) and the standardized probability is **higher** (24.7% vs 21.3%, `03…csv:28,30`). A small sample widens an interval; it does not move a point estimate across zero. The flip is produced by conditioning/reweighting, not by imprecision. The caveat that it "should not be read as evidence of a real reversal" is fine, but the stated reason is not.

**Also a plan gap:** `plan.md:35` asks explicitly whether adjustment changes "direction, size **or uncertainty**." The write-up discusses size and direction but never compares uncertainty (e.g., the crude group-rate intervals in `01` are ~1–3 points wide; the adjusted `Returning−New` interval in `03…csv:33` is ~4 points wide). That comparison is missing.

---

### F3 (Medium) — Write-up numbers that exist in no results file (rule 3).

`AGENTS.md:27`: "Every number in a write-up comes from a file in results/." `interpretation.md:88-90` openly admits the crude-minus-adjusted subtractions are "arithmetic on the rounded rates… no separately saved file holds them."

Affected: "about 11 points" (24.9 − 13.9), "about 2.5 points" (17.4 − 14.9), "about −6 points" (18.8 − 24.9), and the "halves" ratio. These are also computed from *rounded* display values, so they carry avoidable rounding error (exact values are 10.98 and 2.51). Every other number I traced is present in `01`, `03`, or `04`.

Disclosure is good practice, but it does not satisfy the rule. The clean fix is a small crude-difference table with intervals produced by script 01 — a new result, so it needs your sign-off.

---

### F4 (Medium) — Unplanned analysis choices were documented but apparently not cleared in advance.

`plan.md:38`: "If an analysis choice is not specified here, list it and ask me before proceeding." `AGENTS.md:28` requires the same.

Choices that are not in the plan, listed in `src/03_model_and_adjusted.py:12-18`: `log1p` on the six counts/durations, raw scale for `BounceRates`/`ExitRates`, Wald rather than profile-likelihood intervals, standardization over the observed sessions rather than a reference profile, delta-method intervals, and a hard stop on non-convergence. Script 01 additionally chooses Wilson intervals without the plan naming a method.

They are transparently documented, which is the right instinct, but "documented" is not "asked first." Worth confirming with you that these were approved, because the `log1p` choice in particular materially shapes the control coefficients (e.g., `ProductRelated_Duration` OR 1.35 per log unit, `03…csv:11`).

---

### F5 (Medium) — The figure is presented as approved but no approval is on record.

`src/02_figure_rates.py:1` calls itself "the one approved figure," but `plan.md` never asks for a figure and contains no approval. Under `AGENTS.md:21` ("only what I ask for"), `results/02_unadjusted_rates.png` is an extra deliverable. Either the approval happened outside the written plan (fine — just say so) or the docstring overstates it. The figure itself is good and I found no defect in it.

---

### F6 (Medium) — Script 01 can leave a results file behind after a failed check.

`src/01_data_and_descriptives.py:199-207`: `out.to_csv(OUT)` runs at line 201, and only afterwards at 204-207 does it test `failed` and `raise SystemExit`. If a data rule ever fails, the results CSV is already written and downstream scripts could consume it. `03` gets this ordering right (writes only after the convergence gate, `03:127-131, 229-231`).

---

### F7 (Low-Medium) — "all documented data rules passed" is slightly stronger than what was checked.

`interpretation.md:19` claims all documented rules passed. `01:106-128` codes checks for README rules 1, 2, 3, 4 and 6 — there is no check for rule 5 (categorical treatment of `VisitorType`, `Month` and the encoded identifiers). It is satisfied in practice by the model design, but it was not "checked," and README rule 4 explicitly requires units to be verified before being reported — the script notes units are undocumented (`01…csv:27`), which the write-up correctly does not report.

---

### F8 (Low) — `PageValues` leakage rationale is absent from the write-up.

`AGENTS.md:32` asks for an explanation of whether `PageValues` leaks the outcome. `interpretation.md:46-48` says only "no `PageValues`." The reasoning exists in `plan.md:23` and `data/README.md:25`, so this is a one-line omission, not a substantive error.

---

### F9 (Low) — Cross-check does not cover the delta-method intervals.

`04_headline_check.py` recomputes coefficients, SEs, ORs, OR intervals, standardized *point* estimates and the three contrasts (`04:147-205`), but never recomputes the standard errors or intervals for the standardized probabilities and percentage-point differences. So the adjusted-probability CIs quoted throughout the interpretation rest on a single code path that nothing cross-checks. The script honestly labels itself a code-path check sharing statsmodels (`04:1-13`), which is good; this is just the remaining blind spot.

---

### F10 (Low) — Stray files outside the documented layout.

`/Users/yennguyen/my-analysis/check.py` (11 lines of exploratory pandas, ending "these seem to match the model's claim"), `src/my_analysis/__init__.py`, and an empty `README.md` at the repo root are not in the `AGENTS.md` layout. `check.py` looks agent-authored, but I can't tell it apart from your own earlier work, so I'm flagging rather than asserting. Nothing here affects any reported number.

---

### F11 (Low) — Internal CSV conventions are inconsistent, which invites misreading.

In `results/01_data_and_descriptives.csv`, `shape` rows carry the count in `value` (lines 2-3: 12330, 18), while `category` and `duplicates` rows carry counts in `n` (lines 29-35). The `rows_dropped` row (line 36) reads `n=12330, value=0`. Script 04 navigates this correctly, but a future reader or script may not. Cosmetic, but worth a note in the file's header or a consistent schema.

Also cosmetic: `01…csv:24` stores the note `"dtype=int64; values=[np.int64(0), np.int64(1)]"` — numpy repr leaked into prose, and `03…csv:20` stores `converged` as `1.0` in a boolean field.

---

## What I checked and found correct

**Counts and rates are internally consistent with the README and with each other.**
- 10,551 + 1,694 + 85 = 12,330; 9,462 + 2,868 = 12,330.
- Purchases: 1,470 + 422 + 16 = 1,908 and 1,409 + 499 = 1,908.
- 1,908 / 12,330 = 0.154745 and 1 − that = 0.845255, matching the card's 15.5% / 84.5%.

**All five Wilson intervals are reproducible by hand from k and n.** I recomputed the interval formula in `01:53-61` for all five groups (overall, New, Returning, Other, Weekday, Weekend) and every one agreed with the saved bounds to within my arithmetic rounding (≤5e-7). Combined with 04's independent recount, the descriptive layer is solid.

**The interpretation's numbers match the saved files, one for one.** I traced each of: 15.47% (14.85–16.12), 84.53%, all five unadjusted rates and intervals, all three odds ratios and intervals, all five p-values (`p=0.21` for weekend is consistent with z = 0.07490/0.05969 = 1.255), the five standardized probabilities, the three percentage-point differences, 159 purchases per parameter (1,908/12), and McFadden 0.110 (also consistent with AIC = −2·llf + 24 = 9,481.36). Every contrast equals the difference of the two standardized probabilities to the last digit (e.g. 14.2967 − 21.2654 = −6.9687), and every contrast interval equals estimate ± 1.96·SE.

**The figure matches the table.** All five bar heights, all five annotations (24.9, 13.9, 18.8, 14.9, 17.4), all five error-bar spans (22.9–27.0, 13.3–14.6, 11.9–28.4, 14.2–15.6, 16.1–18.8) and all five n labels agree with `01…csv`. The y-axis is shared at 0–30%, the maximum upper bound is 28.4%, so nothing is clipped and neither panel exaggerates the other. The footnote disclaims causality. Structurally the figure cannot drift from the table, since it reads it (`02:31-52`).

**The model is the planned specification.** Design matrix (`03:45-59`): intercept plus `Returning_Visitor` and `Other` indicators with `New_Visitor` as reference, `weekend` (0/1) with weekday as reference, six `log1p` page counts/durations, `BounceRates` and `ExitRates`. Reference categories are also written into the results file (`03…csv:14-15`). Exactly 12 coefficients, no interactions, no `PageValues`, no `Month`/`SpecialDay`, no `OperatingSystems`/`Browser`/`Region`/`TrafficType`. All 12 odds ratios equal exp(coefficient) and all OR intervals equal exp(coefficient ± 1.96·SE), which I verified by hand. Plan step 5's warning — do not present odds ratios as percentage points — is honoured throughout; the two are always reported separately.

**No causal claims in the substantive text.** "Associated with lower odds", "observational", "not causal effects", "the data do not distinguish a weekend difference from none", and the explicit same-session/mediator limitation at `:106-109` all match `plan.md` and the README cautions. The one mediational slip is "adjustment explains part of" (F2).

**No dead questions:** no filters, merges or drops, and the row-count trace is printed and saved (`01:155-161`). `PageValues` is excluded everywhere. `data/raw/` is only ever read.

---

## Checks I could not complete without running code

1. **Whether the raw parquet really contains these counts, rates and 125 duplicates.** I verified only that `01` and `04` are mutually consistent and that `04` says it recomputed from pyarrow. I did not re-read the parquet.
2. **Whether the CSVs are current with the scripts.** Nothing in the files identifies their generation time, so I cannot rule out stale outputs — particularly for `02_unadjusted_rates.png`, whose numbers match but which I cannot prove was regenerated from the present CSV.
3. **The model fit itself.** All coefficient/SE relationships are internally consistent, but I cannot confirm the fit was produced from the stated design matrix on the stated data.
4. **The delta-method standard errors** for the five standardized probabilities and three differences — no independent path exists in this repo (F9), and they cannot be verified by arithmetic.
5. **That `data/raw/` was never modified.** That needs git history, which I did not inspect.
6. **The 10 `Month` categories** reported in `01…csv:34`.

---

## What I would put to `mistakes.md` (for your decision, not my edit)

The only finding I would call a genuine mistake rather than a style or process issue is **F1** — asserting non-independence and narrower intervals from identical feature rows, in a write-up that elsewhere states the opposite and in a dataset the README says has one user per session. **F2** is the strongest second candidate, specifically the `Other` sign-flip explanation, since the saved numbers show a positive conditional coefficient rather than mere noise. **F3** is a rule violation that the write-up itself discloses, so it is a matter of whether you accept the disclosure as sufficient.
