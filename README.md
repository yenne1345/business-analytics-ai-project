# Online Shopping Purchase Intentions: Analysis and AI Error Review

Individual AI project · 20595 Business Analytics

This project examines online-shopping sessions using an AI analyst and a separate AI critic in OpenCode. Alongside the statistical analysis, it records where the AI went wrong, how I evaluated the criticisms, and what was checked afterwards.

## Research question

**Are sessions by returning visitors and weekend sessions associated with purchase after accounting for browsing behaviour during the session?**

The analysis uses the `jlh/uci-shopper` reupload of the UCI Online Shoppers Purchasing Intention dataset. Each row represents a website session. `Revenue` records whether the session ended in a purchase.

The results describe associations, not causal effects. The aim is to study adjusted associations, rather than evaluate a purchase-prediction classifier.

## How I carried out the project

I used a critic pair to examine how AI performs an analysis and reviews its own kind of work. The analyst and critic used separate OpenCode sessions with the same model. I reviewed the choices, approved changes and decided which criticisms were supported.

### 1. Prepare the instructions and plan

I started `AGENTS.md` with the assignment's starter rules, then added project-specific rules on raw data, approvals, reporting and leakage. These standing instructions complemented OpenCode's own system prompt; my user prompts supplied tasks, approvals and requests for changes. I developed `plan.md` with AI help and asked the OpenCode agent to inspect the actual data and review whether changes were needed. I approved the methods before implementation; some approvals remain in the conversation rather than the plan.

### 2. Build the data dictionary

I used the dataset card and linked documentation, with AI help to check claims and organize column definitions in `data/README.md`. Unverified meanings, units and code mappings remained marked as unknown. This was part of context engineering: giving the agent relevant source material instead of relying on column names alone.

### 3. Analyst session: run and explain the analysis

I reviewed the analyst's workflow and approved the work step by step. OpenCode acted as the harness, carrying out the model's tool calls to read files, run Python and save outputs. It saved scripts `01`–`04` in `src/` and their tables, figure and checks in `results/`. It checked the data, calculated purchase rates, fitted the agreed model, cross-checked headline results and drafted `results/interpretation.md`. The raw data remained unchanged.

### 4. Critic session: audit the analysis

In a fresh session, the critic reviewed the instructions, code, saved results, figure and interpretation. It saved the original audit in `results/critic_audit.md`. This was a static review: it did not run the analysis or reproduce the model from raw data.

### 5. Evaluate findings and approve corrections

I accepted supported criticisms and asked the analyst to propose fixes before approving them. I rejected concerns about unauthorized methods and a figure because my earlier messages had approved them. The analyst reported unchanged numerical outputs after the requested reruns. The original audit was kept unchanged as a record of the initial findings.

### 6. Document errors and check the intervals

In `mistakes.md`, I record accepted and rejected findings, corrections and my evaluation of the critic's own verification claims. I also ran the AI-assisted script `src/05_check_adjusted_intervals.py` locally to address a gap in the original checks. Its comparisons are saved in `results/05_adjusted_interval_check.csv`; they support the interval calculations without independently verifying the whole model.

### 7. Reflect on the experience

In `reflection.md`, I connect the experience to prompt engineering, context engineering and the OpenCode harness. Clear instructions helped, but did not guarantee correct interpretation. Both the analyst's conclusions and the critic's confidence needed evidence and human judgment.

## Where to start

| What to read | Location |
|---|---|
| Research question, expectations and analysis plan | [plan.md](plan.md) |
| Standing instructions for the AI | [AGENTS.md](AGENTS.md) |
| Dataset source, column meanings and data rules | [data/README.md](data/README.md) |
| Analysis and interpretation | [results/interpretation.md](results/interpretation.md) |
| Figure of unadjusted purchase rates | [results/02_unadjusted_rates.png](results/02_unadjusted_rates.png) |
| Original critic review | [results/critic_audit.md](results/critic_audit.md) |
| My evaluation of errors, corrections and verification | [mistakes.md](mistakes.md) |
| One-page reflection | [reflection.md](reflection.md) |

The original critic audit describes the initial analysis. Read it alongside `mistakes.md`, which explains which findings I accepted, which I rejected, and what changed.

## Main analysis choices

- Keep all raw rows, including exact duplicate rows. Identical profiles are not treated as proof of repeated users.
- Treat `VisitorType` as categorical, with `New_Visitor` as the reference. Keep `Other` separate without inventing a meaning for it. Use weekdays (`Weekend=False`) as the day reference.
- Use the administrative, informational and product-related page counts and durations as `log1p` controls. This transformation retains zeros and compresses large values. Keep `BounceRates` and `ExitRates` on their raw scales.
- Exclude `PageValues` because it may contain transaction-related information and create outcome leakage. Its exact construction and timing remain unclear.
- Exclude `OperatingSystems`, `Browser`, `Region` and `TrafficType` from the primary model. Defer the calendar sensitivity model with `Month` and `SpecialDay`. Include no interactions.
- Use Wilson intervals for observed rates and Wald intervals for model coefficients and odds ratios. Average adjusted predictions over the observed sessions, using delta-method intervals for probabilities and contrasts.

The adjusted contrasts are returning versus new visitors, `Other` versus new visitors, and weekend versus weekday. Odds ratios and percentage-point differences are reported separately.

## Understanding the analysis

The analysis first describes observed purchase rates, then uses logistic regression to compare visitor types and session days while accounting for browsing behaviour. Logistic regression suits the binary outcome: purchase or no purchase.

The model reports odds ratios and adjusted probabilities. An odds ratio below one indicates lower purchase odds relative to the reference group; it is not a percentage-point change. Adjusted probabilities average model predictions over the same observed sessions, keeping the other predictors as observed. Differences between these averages are reported in percentage points.

Wilson intervals describe uncertainty in observed rates. The model uses Wald intervals for coefficients and odds ratios, and the delta method for adjusted probabilities and differences. These intervals depend on the statistical assumptions; an interval for a difference that includes zero does not establish that the groups are identical.

Observed group rates and adjusted comparisons answer different versions of the question. A change after adjustment does not by itself explain why groups differ. Browsing behaviour and purchases are measured in the same session, so adjustment does not establish causality.

## Main results

- Returning visitors had a lower adjusted purchase probability than new visitors: a difference of −6.97 percentage points (95% CI −9.01 to −4.93), challenging my original expectation.
- The adjusted weekend difference was small and inconclusive: +0.91 percentage points (95% CI −0.53 to +2.34).
- The estimate for `Other` was imprecise, and its undocumented meaning prevents a substantive interpretation.

These are observational associations, not causal effects. Source: [results/03_model_and_adjusted.csv](results/03_model_and_adjusted.csv), produced by `src/03_model_and_adjusted.py`. See [results/interpretation.md](results/interpretation.md) for the full analysis.

## AI use and verification

The analysis used an OpenCode analyst session and a fresh critic session. The analyst export records DeepSeek V4.1 Flash Free. Conversation exports record the prompts, approvals, responses and model details; their final repository locations should be added here once confirmed. The supplementary interval-check script was prepared with ChatGPT assistance and run locally by me.

- Script 04 rebuilds the design and refits through a different code path, but shares statsmodels with the main model. It is not a fully independent verification of that package.
- Script 05 checks adjusted standard errors and intervals using analytic rather than numerical derivatives. It uses saved coefficients and does not refit the model.
- The critic reviewed files without executing the analysis. Its findings needed checking against the code, documentation and approval history.

See [mistakes.md](mistakes.md) for accepted and rejected criticisms, corrections and remaining limits. Agreement between checks supports the calculations, but does not prove the model assumptions or causal claims.

## What I learned

- **Working code does not guarantee a sound interpretation.** The analyst produced results that agreed across the recorded checks, but still made unsupported claims about duplicate rows and differences between crude and adjusted estimates.
- **Detailed prompts help, but still need follow-up.** The instructions and data dictionary guided the work, yet the agent included numerical comparisons without saved sources. I still needed to review its choices and explanations.
- **The critic also needs evidence.** A fresh session found useful problems, but questioned choices I had already approved and overstated the strength of its hand checks. I needed to evaluate its findings rather than accept them automatically.
- **Different checks answer different questions.** Reading code, rerunning an analysis and checking a calculation through another method provide different evidence. None alone proves that the model or every conclusion is correct.

Next time, I would keep approvals in one place for both sessions and plan checks of the interpretation alongside checks of the numbers. The fuller account is in [reflection.md](reflection.md).

## Applying the workflow to other business analyses

The analyst–critic workflow could be adapted to other business questions. Its reusable steps are to define the question and data rules, approve an analysis plan, have the analyst produce traceable code and results, ask a separate critic to review the work, and use human judgment to accept or reject criticisms before approving revisions. Numerical verification remains a separate task: a written critique does not reproduce the analysis.

For example, a customer-churn analysis would require a clear churn definition, checks for information recorded after the prediction date, and suitable validation if the aim is prediction. A sales-forecasting analysis would require time-ordered evaluation and checks for seasonality and future-information leakage. The roles could remain the same, while the data dictionary, methods, evaluation criteria and critic instructions would change with the business question.

This project demonstrates the workflow on one purchase-intentions dataset; it does not establish that the workflow improves accuracy across business tasks. A useful extension would apply it to a second problem and record which criticisms were supported, which errors remained, and how much human review was needed. Keeping approvals and numerical sources in a shared record would also help the critic distinguish genuine problems from choices already agreed with the analyst.

## Repository structure

| Path | Contents |
|---|---|
| `README.md` | This guide to the project. |
| `AGENTS.md` | Rules for the AI, including preserving raw data and tracing reported numbers to saved results. |
| `plan.md` | The research question, theory, variables, planned analysis and limits. |
| `data/README.md` | Data dictionary, source references and checks. This is separate from the root README. |
| `data/raw/` | The original Parquet dataset, read by the scripts and never edited. |
| `data/derived/` | Reserved for data created from the raw file. The current scripts do not require intermediate datasets. |
| `src/` | Numbered Python scripts, run in the order shown below. |
| `results/` | Saved tables, figure, interpretation, critic audit and verification results. |
| `mistakes.md` | Error analysis in my own evaluation: reasoning, reporting, code and verification issues. |
| `reflection.md` | What I learned about directing AI, evaluating its claims and checking its work. |
| `pyproject.toml` and `uv.lock` | Python project configuration and dependency information. |

## Scripts and outputs

Run the scripts from the repository root, not from inside `src/`.

| Order | Script | Output | Purpose |
|---|---|---|---|
| 01 | `src/01_data_and_descriptives.py` | `results/01_data_and_descriptives.csv` | Checks the data and saves purchase counts, the purchase share, the always-no-purchase baseline, and group rates with Wilson confidence intervals. |
| 02 | `src/02_figure_rates.py` | `results/02_unadjusted_rates.png` | Plots visitor-type and weekday/weekend rates from the descriptive CSV, using a shared percentage scale. |
| 03 | `src/03_model_and_adjusted.py` | `results/03_model_and_adjusted.csv` | Fits the logistic model and saves coefficients, odds ratios, fit summaries, adjusted probabilities and percentage-point differences with confidence intervals. |
| 04 | `src/04_headline_check.py` | `results/04_headline_check.csv` | Recounts the data, rebuilds the model and compares headline results through a separate code path. |
| 05 | `src/05_check_adjusted_intervals.py` | `results/05_adjusted_interval_check.csv` | Checks the adjusted standard errors and confidence intervals using analytic derivatives. |

`results/interpretation.md` explains the saved analysis results. `results/critic_audit.md` is a written review, not an output generated by an analysis script.

## How to reproduce the analysis

Use the Python environment described by `pyproject.toml` and `uv.lock`, managed with `uv`. The scripts use pandas, NumPy, PyArrow, statsmodels, SciPy and Matplotlib. No hosted language-model calls are needed to run them.

The scripts expect this exact input path:

```text
data/raw/train-00000-of-00001-3316810f8df41d3a.parquet
```

See `data/README.md` for the pinned dataset source and documentation. If the raw file is not included in a downloaded copy of the repository, obtain the matching Parquet file from that source and place it at the path above. Do not replace it with a different dataset version without checking and documenting the differences.

From the repository root:

```bash
uv sync --locked
uv run python src/01_data_and_descriptives.py
uv run python src/02_figure_rates.py
uv run python src/03_model_and_adjusted.py
uv run python src/04_headline_check.py
uv run python src/05_check_adjusted_intervals.py
```

Run each command only after the previous command succeeds. Stop and investigate failed data checks, model non-convergence or failed comparisons. Rerunning a script overwrites its corresponding generated output. An older output may remain after a failed run, so its presence alone does not show that the latest run succeeded.
