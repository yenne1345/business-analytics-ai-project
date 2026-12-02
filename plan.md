# Analysis plan: Online Shoppers Purchasing Intention

## Project and research question

I will use the `jlh/uci-shopper` reupload of the UCI Online Shoppers Purchasing Intention dataset. Each row represents one website session, and `Revenue` indicates whether that session ended in a purchase.

My question is: **Are sessions by returning visitors and weekend sessions associated with purchase after accounting for browsing behaviour during the session?**

I will examine the returning-visitor and weekend associations in the same model. These are observational associations, not causal effects.

## Theory and expectations

I expect sessions classified as `Returning_Visitor` to have a higher purchase rate than sessions classified as `New_Visitor`, possibly because returning visitors are more familiar with the website or its products.

I do not have a directional expectation for weekend sessions. Weekend visitors may have more time to browse, but their reasons for visiting may differ. I will test whether the adjusted association differs from zero and interpret its direction without making a causal claim.

## Unit, outcome and variables

- **Unit of analysis:** one website session per row.
- **Outcome:** `Revenue` (`True` = purchase; `False` = no purchase).
- **Main explanatory variables:** `VisitorType` and `Weekend`.
- **Browsing-behaviour controls:** page counts and durations for administrative, informational and product-related pages, plus `BounceRates` and `ExitRates`.
- **Excluded predictor:** `PageValues`. I will exclude it from the primary model because its relationship to transactions may create outcome leakage. I will not add it without verifying its definition and timing and getting approval. `OperatingSystems`, `Browser`, `Region` and `TrafficType` are also excluded from the primary model. The card provides no code-to-name mapping for them, and the question adjusts for browsing behaviour during the session, not for unlabelled context categories.
- **Calendar variables:** I will not include `Month` or `SpecialDay` in the primary model. I may examine them in a separately reported sensitivity model only after verifying their meaning and coding.

The raw file contains three `VisitorType` values: `Returning_Visitor`, `New_Visitor` and `Other`. I will treat `VisitorType` as categorical, use `New_Visitor` as the reference category, and keep `Other` separate; its meaning is not documented, so I will not interpret it substantively. For `Weekend`, `False` (weekday) will be the reference category.

## Analysis

1. Check the raw file’s row count, columns, types, missing values and category values. Do not modify `data/raw/`. Retain all rows and do not deduplicate. Report every filter, merge or dropped row with the reason and row count before and after.
2. Calculate the overall share of `Revenue=True`.
3. Calculate purchase rates and session counts for each `VisitorType` category and for weekend and weekday sessions. Report 95% confidence intervals for the rates.
4. Fit a logistic regression with `Revenue` as the outcome. Include `VisitorType`, `Weekend` and the prespecified browsing-behaviour controls above. Do not add interactions to the primary model.
5. Report adjusted associations with 95% confidence intervals. Where possible, report adjusted predicted probabilities and probability differences in percentage points. Do not describe odds ratios as percentage-point changes.
6. Compare unadjusted purchase rates with the adjusted results. Explain whether adjustment changes the estimates’ direction, size or uncertainty.
7. If a sensitivity model with `Month` or `SpecialDay` is run, report it separately and explain why those variables were added.

If an analysis choice is not specified here, list it and ask me before proceeding.

## What would challenge my expectations?

My expectation that returning visitors have a higher purchase rate would be challenged if the estimated adjusted association is zero or negative. I will distinguish an estimate that is negative with reasonably precise uncertainty from an imprecise estimate that does not provide clear evidence either way.

For weekend sessions, I have no directional expectation. I will report the direction and uncertainty without treating either result as confirmation of a causal explanation.

## Verification and critic review

- Report the share of `Revenue=True`. If a classifier is used, compare its accuracy with the always-“no purchase” baseline and report metrics beyond accuracy.
- Check that the model uses `New_Visitor` and weekday (`Weekend=False`) as the reference categories.
- Recompute the headline purchase rates and main adjusted result independently of the analysis script, then compare the results.
- Record analysis choices the agent made that are not specified in this plan.
- After the main analysis, use a fresh OpenCode session to audit the code and reported numbers. Check each criticism against the data, code or documentation. Record valid mistakes and how I found them in `mistakes.md`.

## Limits

The data describe observed sessions, not a randomized experiment. The results cannot show that visitor type or weekend timing causes a purchase.

Browsing behaviour and `Revenue` are measured for the same session. Adjusting for browsing behaviour estimates conditional associations, but may also adjust for behaviour that is part of the path to purchase. I will explain this limitation and avoid causal language.

`PageValues` is excluded from the primary model unless its definition and timing are verified and I approve its use.