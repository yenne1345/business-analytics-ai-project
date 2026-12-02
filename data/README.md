# Data dictionary and data model

## Dataset overview

This project uses the `jlh/uci-shopper` reupload of the UCI Online Shoppers Purchasing Intention Dataset. Each row is one online-shopping session. The Hugging Face dataset card reports 12,330 sessions: 1,908 sessions ended in a purchase (`Revenue=True`) and 10,422 did not (`Revenue=False`). Thus, the purchase share is 15.5% and an always-`False` prediction has 84.5% accuracy on the full dataset. These are dataset-card figures; recalculate them from the local raw file before reporting results.

The card says the data cover a one-year period and that each session belongs to a different user in that period. It is a session-level observational dataset, not a randomized experiment. `Revenue` is the outcome for this project.

**Source and version:** [Hugging Face dataset card](https://huggingface.co/datasets/jlh/uci-shopper/blob/43b926e68ec6e91d3d5d10b446937020117667e3/README.md), linked [UCI dataset page](https://archive-beta.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset). The attached card identifies the license as CC BY 4.0. The card’s metadata gives the expected data types and total row count; check the local raw file for its actual schema and values before analysis.

## Column meanings

The Hugging Face card provides column names and storage types but does not define every field or its units. Definitions below reflect the original dataset description linked by the card where it provides them. Where a code mapping or unit is not documented in the card, it is explicitly marked unknown. Do not infer code meanings from numeric values alone.

| Column | Type in card | Meaning and units / encoding | Notes for analysis |
|---|---|---|---|
| `Administrative` | integer | Number of administrative-type pages visited during the session. | Page count; should be a nonnegative integer. |
| `Administrative_Duration` | float | Total time spent on administrative-type pages during the session. | The attached card does not state the unit; the original dataset description should be consulted before labeling the unit. |
| `Informational` | integer | Number of informational-type pages visited during the session. | Page count; should be a nonnegative integer. |
| `Informational_Duration` | float | Total time spent on informational-type pages during the session. | The attached card does not state the unit; the original dataset description should be consulted before labeling the unit. |
| `ProductRelated` | integer | Number of product-related pages visited during the session. | Page count; should be a nonnegative integer. |
| `ProductRelated_Duration` | float | Total time spent on product-related pages during the session. | The attached card does not state the unit; the original dataset description should be consulted before labeling the unit. |
| `BounceRates` | float | Average bounce-rate measure for pages visited in the session. | The card does not define the calculation or displayed scale. Do not convert to a percentage without checking the source definition and raw values. |
| `ExitRates` | float | Average exit-rate measure for pages visited in the session. | The card does not define the calculation or displayed scale. Do not convert to a percentage without checking the source definition and raw values. |
| `PageValues` | float | The original UCI description defines Page Value as the average value for a web page that a user visited before completing an e-commerce transaction. | The exact calculation and how it is populated for non-purchase sessions are not clear from the card. **Exclude from predictors in the primary analysis:** it may incorporate transaction-related information and create outcome leakage. Do not use it without verifying its construction and getting approval. |
| `SpecialDay` | float | A measure of how close the session date is to a special shopping day. | The card does not specify the exact scale or mapping. Consult the original description before interpreting values. |
| `Month` | string | Month in which the session occurred. | Categorical calendar variable, not a numeric quantity. Verify the observed categories in the raw file. |
| `OperatingSystems` | integer | Encoded operating-system category. | Numeric codes are category identifiers, not a continuous scale. The card does not provide a code-to-name mapping. |
| `Browser` | integer | Encoded browser category. | Numeric codes are category identifiers, not a continuous scale. The card does not provide a code-to-name mapping. |
| `Region` | integer | Encoded region category. | Numeric codes are category identifiers, not a continuous scale. The card does not provide a code-to-name mapping. |
| `TrafficType` | integer | Encoded traffic-source or traffic-type category. | Numeric codes are category identifiers, not a continuous scale. The card does not provide a code-to-name mapping. |
| `VisitorType` | string | Visitor classification for the session. | Verified in the full 12,330-row raw file: `Returning_Visitor` (10,551), `New_Visitor` (1,694), and `Other` (85). There are no missing values. `Other` is an observed category, but its meaning is not defined in the available documentation. Treat all three as categories; do not recode `Other` as missing or collapse categories without an explicit, documented reason. |
| `Weekend` | boolean | Whether the session occurred on a weekend. | Expected values are `True` and `False`; verify in the raw file. |
| `Revenue` | integer | Whether the session ended in a purchase: `0` = no purchase, `1` = purchase. | Outcome variable. Map `0`/`1` to `False`/`True` explicitly. |

### Meaning and timing cautions

- The Hugging Face card is authoritative for the reupload’s schema and its reported dataset summary. It is not a complete column glossary. The original UCI description is linked above; check it before assigning units or detailed meanings not stated here.
- A full-file check found exactly three `VisitorType` strings: `Returning_Visitor`, `New_Visitor`, and `Other`; no values are missing, and no spelling, case, or whitespace variants were found. `Other` occurs in only 85 sessions, so any estimate for it may be imprecise. Its substantive meaning remains unknown; do not invent one.
- The integer values in `OperatingSystems`, `Browser`, `Region`, and `TrafficType` are identifiers. Do not treat a higher code as a larger or better value, and do not invent labels for the codes.
- `PageValues` is a potential leakage feature. Its relationship to a transaction must be established before it is considered as a predictor. It is excluded from the primary analysis by project instruction.
- Browsing measures and `Revenue` describe the same session. Adjusting for browsing behavior estimates conditional associations; it does not establish that visitor type or weekend timing causes purchases. Some browsing measures may be part of the path to purchase.

## Data model: entities, relations and rules

### Entities

- **Session:** one row in the dataset; the unit of analysis.
- **Visitor classification:** the category recorded in `VisitorType` for that session.
- **Browsing activity:** page counts, time measures, bounce rate, exit rate and page value recorded for that session.
- **Session context:** calendar fields (`Month`, `Weekend`, `SpecialDay`) and coded context fields (`OperatingSystems`, `Browser`, `Region`, `TrafficType`).
- **Purchase outcome:** the value of `Revenue` for that session.

### Relations

- Each row represents one session.
- Each session has one recorded visitor classification, browsing-activity profile, session context and purchase outcome.
- `Revenue` is the outcome being analyzed. The other columns are candidate explanatory variables or descriptive context; they are not automatically valid predictors.

### Checkable data rules

Check these rules against the raw file and report violations rather than silently correcting them:

1. The file should contain the 18 columns listed in the dictionary, with storage types compatible with those in the dataset card.
2. `Revenue` should be stored as `int64` with `0` = no purchase and `1` = purchase; `Weekend` should contain only boolean values.
3. Page counts (`Administrative`, `Informational`, `ProductRelated`) should be nonnegative integers.
4. Duration fields should be nonnegative. Their units must be verified before the units are reported.
5. `VisitorType`, `Month`, and the encoded identifier fields should be treated as categorical variables, even when their storage type is numeric.
6. The raw file should have 12,330 rows if it is the dataset-card version described above. If the count differs, investigate and document the difference before analysis.

The `VisitorType` counts and missingness above come from a full-file inspection reported for this project. They describe the input data, not an analysis result. Recheck them if the raw file is replaced or changed.

## Questions the analysis should answer

1. How many sessions are in the local raw file, and what share have `Revenue=True`?
2. What are the purchase rates and session counts for every observed `VisitorType` category?
3. What are the purchase rates and session counts for weekend and weekday sessions?
4. After accounting for the prespecified browsing measures, what associations do `VisitorType` and `Weekend` have with `Revenue`?
5. Does the adjusted result change when relevant, verified calendar context is included, and what limitations remain because this is observational session data?

## Source notes

- Dataset card and schema: [jlh/uci-shopper README at the pinned revision](https://huggingface.co/datasets/jlh/uci-shopper/blob/43b926e68ec6e91d3d5d10b446937020117667e3/README.md).
- Original dataset documentation: [UCI Online Shoppers Purchasing Intention Dataset](https://archive-beta.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset).
- The definitions above should be revised only when verified against the original documentation or raw data. Any unresolved unit, scale, or code mapping must remain labeled unknown rather than guessed.
