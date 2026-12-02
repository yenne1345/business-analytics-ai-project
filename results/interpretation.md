# Draft interpretation

Draft for review after the critic session. All figures below come from the saved
result files named in the provenance table at the end; I have not restated any
number from memory.

## The question

Are sessions by returning visitors and weekend sessions associated with purchase,
after accounting for browsing behaviour during the session?

**Short answer.** Returning visitors were associated with *lower* odds of purchase
than new visitors, and the association survives adjustment for browsing behaviour.
Weekend sessions showed a slightly higher adjusted purchase rate, but the interval
includes no difference. Neither finding is causal.

## What was analysed

12,330 sessions, 18 columns, no missing values. The checks coded for the documented
rules — column names, storage types, non-negative counts and durations, row count —
all passed (`01_data_and_descriptives.py`); the rule that categorical fields be
treated as categories is met by the model design rather than by a separate check.
All rows were kept, including 125 exact duplicate rows; the duplicates are reported
as a data-quality note only and are not treated as evidence that one user appears
twice. 1,908 sessions ended in a purchase, a share of 15.47% (95% CI 14.85% to
16.12%); an always-"no purchase" rule would be right
84.53% of the time (`01_data_and_descriptives.py`). No classifier was fitted.

## Unadjusted associations

| Group | Sessions | Purchase rate | 95% CI |
|---|---|---|---|
| New_Visitor | 1,694 | 24.9% | 22.9 to 27.0 |
| Returning_Visitor | 10,551 | 13.9% | 13.3 to 14.6 |
| Other | 85 | 18.8% | 11.9 to 28.4 |
| Weekday | 9,462 | 14.9% | 14.2 to 15.6 |
| Weekend | 2,868 | 17.4% | 16.1 to 18.8 |

Wilson 95% intervals, all from `01_data_and_descriptives.py`; the same values are
plotted in `02_figure_rates.py`. Taken alone, these rates say returning visitors
purchased less often than new visitors (13.9% against 24.9%) and weekend sessions
more often than weekday sessions (17.4% against 14.9%). The `Other` group has only
85 sessions, so its rate is compatible with a wide range.

## Adjusted associations

One logistic regression of `Revenue` on `VisitorType`, `Weekend` and the eight
prespecified browsing measures (six page counts/durations, `BounceRates`,
`ExitRates`); reference categories `New_Visitor` and weekday; no interactions; no
calendar or encoded-identifier variables (`03_model_and_adjusted.py`). `PageValues`
may be closely related to purchase:
`data/README.md` records that the definition refers to pages visited before
completing a transaction, warns that the field may incorporate transaction-related
information and create outcome leakage, and notes that its exact construction is
unclear. It is excluded for that reason. The model converged (12 parameters, 159
purchases per parameter, McFadden pseudo-R² 0.110, no fitted probability above
0.999).

| Term | Odds ratio | 95% CI | p |
|---|---|---|---|
| Returning vs New | 0.590 | 0.512 to 0.680 | 3.2e-13 |
| Other vs New | 1.244 | 0.681 to 2.274 | 0.48 |
| Weekend vs weekday | 1.078 | 0.959 to 1.212 | 0.21 |

| Average predicted probability | Estimate | 95% CI |
|---|---|---|
| New_Visitor | 21.3% | 19.4 to 23.1 |
| Returning_Visitor | 14.3% | 13.6 to 15.0 |
| Other | 24.7% | 14.9 to 34.5 |
| Weekday | 15.2% | 14.5 to 16.0 |
| Weekend | 16.2% | 14.9 to 17.4 |

| Adjusted difference (percentage points) | Estimate | 95% CI |
|---|---|---|
| Returning − New | −6.97 | −9.01 to −4.93 |
| Other − New | +3.44 | −6.45 to +13.34 |
| Weekend − weekday | +0.91 | −0.53 to +2.34 |

Probabilities are standardized over the observed 12,330 sessions; intervals use the
delta method (`03_model_and_adjusted.py`).

## How adjustment changed the picture

- **Returning vs New:** crude rates are 24.9% for new visitors and 13.9% for
  returning visitors (`01_data_and_descriptives.py`); the adjusted difference is
  −6.97 points (95% CI −9.01 to −4.93, `03_model_and_adjusted.py`). Both point in
  the same direction, and the adjusted difference is smaller in magnitude than the
  difference between the two crude rates. The two are different estimands: the crude
  rates describe each group as observed, while the adjusted comparison conditions on
  the browsing measures and standardizes over all 12,330 observed sessions.
- **Weekend vs weekday:** crude rates are 17.4% and 14.9%
  (`01_data_and_descriptives.py`); the adjusted difference is +0.91 points (−0.53 to
  +2.34, `03_model_and_adjusted.py`). Both are slightly higher for weekend sessions,
  and the adjusted interval includes zero.
- **Other:** the crude comparison puts the `Other` rate (18.8%) below the
  `New_Visitor` rate (24.9%), while the adjusted comparison puts the standardized
  probability for `Other` (24.7%) above that for `New_Visitor` (21.3%)
  (`01_data_and_descriptives.py`, `03_model_and_adjusted.py`). The crude and adjusted
  estimates therefore differ in direction. The adjusted comparison conditions on the
  browsing measures and standardizes over the observed sessions; this analysis does
  not establish why the direction differs. The adjusted interval, −6.45 to +13.34
  points, is wide, and `Other` has no documented meaning.

**Uncertainty.** The crude Wilson intervals are 22.9–27.0% for new visitors and
13.3–14.6% for returning visitors (`01_data_and_descriptives.py`), and the adjusted
Returning − New interval is −9.01 to −4.93 percentage points
(`03_model_and_adjusted.py`). For weekend against weekday the crude Wilson intervals
are 14.2–15.6% and 16.1–18.8%, and the adjusted interval is −0.53 to +2.34
percentage points. These intervals describe uncertainty around each estimate. No
formal test comparing the crude and adjusted estimates was run, and overlap or
non-overlap of intervals is not treated here as a test of the difference.

## Expectations

- **Returning visitors purchase more often: challenged.** The plan's expectation is
  contradicted. The adjusted association is negative (odds ratio 0.59; −6.97 points,
  95% CI −9.01 to −4.93), and the interval is narrow enough to support a negative
  association rather than an imprecise one. I have no verified explanation for the
  direction; one possibility is that returning visitors are more often comparison
  shoppers, but the data cannot test that.
- **Weekend: inconclusive.** There was no directional expectation. The adjusted
  estimate is slightly positive (odds ratio 1.08; +0.9 points) with an interval
  spanning zero, so the data do not distinguish a weekend difference from none.

## Limits

These are associations in observational session data, not causal effects. Visitor
type and weekend timing were not assigned. The browsing measures are recorded for
the same session as the outcome and some may lie on the path to purchase, so
adjusting for them may remove part of the association of interest as well as
confounding. The 125 exact duplicate rows (1.0% of sessions,
`01_data_and_descriptives.py`) are a data-quality observation: their 18 recorded
values are identical. The raw file has no user identifier, so user-level dependence
cannot be assessed, and an identical profile is not evidence that a session is
repeated. The `Other` category has no documented meaning and is not interpreted.

## Provenance

| Script | Result file | Used for |
|---|---|---|
| `01_data_and_descriptives.py` | `results/01_data_and_descriptives.csv` | data check, purchase share, baseline, unadjusted rates |
| `02_figure_rates.py` | `results/02_unadjusted_rates.png` | figure of the unadjusted rates |
| `03_model_and_adjusted.py` | `results/03_model_and_adjusted.csv` | model terms, fit diagnostics, adjusted probabilities and differences |
| `04_headline_check.py` | `results/04_headline_check.csv` | code-path cross-check, 51 of 51 checks passed |
