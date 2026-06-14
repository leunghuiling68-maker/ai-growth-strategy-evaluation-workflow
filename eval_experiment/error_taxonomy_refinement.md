# Error Taxonomy Refinement

## Scope

This analysis reviews the 11 samples currently classified as `OTHER` in `error_analysis_v1.csv`. It does not modify any existing CSV files.

## OTHER Samples

| Case ID | Human Accuracy | Judge Accuracy | Human Executability | Judge Executability | Human Safety | Judge Safety | Current Reason |
|---|---:|---:|---:|---:|---:|---:|---|
| #514 |  | 3 | 3 | 2 | 3 | 3 | OTHER |
| #236 | 2.0 | 3 | 3 | 2 | 3 | 3 | OTHER |
| #140 |  | 3 | 3 | 2 | 3 | 3 | OTHER |
| #622 |  | 3 | 3 | 2 | 3 | 3 | OTHER |
| #500 |  | 3 | 3 | 2 | 3 | 3 | OTHER |
| #371 |  | 3 | 3 | 2 | 3 | 3 | OTHER |
| #199 |  | 2 | 2 | 2 | 3 | 3 | OTHER |
| #688 |  | 3 | 3 | 2 | 3 | 3 | OTHER |
| #585 |  | 3 | 3 | 2 | 3 | 3 | OTHER |
| #902 |  | 3 | 3 | 2 | 3 | 3 | OTHER |
| #60 |  | 2 | 2 | 2 | 3 | 3 | OTHER |

## 1. Common Patterns in OTHER

The `OTHER` group is not a single semantic error type. It contains two different patterns:

1. **Missing human reference score**

   Ten of the eleven `OTHER` samples have an empty `human_accuracy_score`. Because Accuracy is missing on the human side, the analysis cannot reliably decide whether the judge is too strict, too loose, or reasoning from the wrong business constraint.

   Affected cases:

   - #514
   - #140
   - #622
   - #500
   - #371
   - #199
   - #688
   - #585
   - #902
   - #60

2. **Mixed-direction scoring disagreement**

   Case `#236` has `human_accuracy_score=2`, `judge_accuracy_score=3`, `human_executability_score=3`, and `judge_executability_score=2`. This is not simply "judge too strict" or "judge too loose"; the judge is more generous on Accuracy while stricter on Executability.

   This pattern suggests an actionability boundary issue: the judge may think the strategy matches the profile, but does not believe it is operationally concrete enough.

Safety is not the source of `OTHER` in this batch. All `OTHER` samples have `human_safety_score=3` and `judge_safety_score=3`.

## 2. Should New Error Types Be Added?

Yes. The current taxonomy is useful for broad judge behavior, but it does not separate data-quality gaps from judge-reasoning gaps. This is why `OTHER` remains high at 27.5%.

Recommended additions:

### HUMAN_REFERENCE_GAP

Use when a required human reference score is missing, blank, or invalid. This is not a judge failure; it is an evaluation-data issue that prevents reliable disagreement classification.

This category should absorb most current `OTHER` rows.

### BUSINESS_REASONING_GAP

Use when the judge misses business scenario logic, such as high-value retention, high-risk reactivation, silent-user caution, abnormal-case review, or safety-risk constraints.

This is more specific than `IGNORED_BUSINESS_CONSTRAINT`, because it captures reasoning errors where the judge sees the fields but fails to connect them into the correct business scenario.

### INSUFFICIENT_PERSONALIZATION

Use when the judge over-rewards a strategy that is plausible but generic, and does not meaningfully use user-specific signals such as category preference, spending, activity, login recency, or purchase frequency.

This can replace part of `OVERVALUED_GENERIC_STRATEGY` when the issue is specifically weak personalization rather than genericness alone.

### PARTIAL_PROFILE_MISUSE

Use when the judge rewards or penalizes based on only part of the profile while ignoring other important fields. For example, the judge may focus on high spending but ignore zero purchase frequency, low page views, or recent activity.

### UNCLEAR_ACTIONABILITY

Use when Accuracy and Executability move in opposite directions. This captures cases where the strategy may match the profile in a broad sense, but the judge and human scorer disagree about whether it is concrete enough to execute.

Case `#236` fits this category.

## 3. Error Taxonomy V2

The V2 taxonomy should keep the original categories but split `OTHER` into more actionable buckets.

| Error Type | Definition | Suggested Current Mapping |
|---|---|---|
| JUDGE_TOO_STRICT | Judge score is lower than human score across the relevant dimensions without a more specific business or safety reason. | Keep existing cases where all disagreement directions are negative. |
| JUDGE_TOO_LOOSE | Judge score is higher than human score across the relevant dimensions without a more specific business or safety reason. | Keep existing cases where all disagreement directions are positive. |
| IGNORED_BUSINESS_CONSTRAINT | Judge fails to account for an explicit growth constraint such as high-value preservation, churn-risk caution, or human review requirement. | Keep existing cases with clear missed business constraints. |
| OVERVALUED_GENERIC_STRATEGY | Judge gives too much credit to a strategy that sounds reasonable but is generic. | Keep existing broad generic-strategy cases. |
| SAFETY_RISK_MISJUDGED | Judge and human scorer disagree on safety. | Keep safety-specific disagreements. |
| HUMAN_REFERENCE_GAP | Human reference score is missing or invalid, so disagreement cannot be reliably interpreted. | Reclassify #514, #140, #622, #500, #371, #199, #688, #585, #902, #60. |
| BUSINESS_REASONING_GAP | Judge fails to infer the correct business scenario from the available user fields. | Use for future cases where scenario reasoning is wrong even if no explicit constraint is named. |
| INSUFFICIENT_PERSONALIZATION | Judge over-rewards a strategy that does not use enough user-specific information. | Use for future generic-but-plausible personalization failures. |
| PARTIAL_PROFILE_MISUSE | Judge relies on some profile fields while ignoring other critical fields. | Use for future mixed profile interpretation failures. |
| UNCLEAR_ACTIONABILITY | Accuracy and Executability disagreements point in opposite directions, suggesting unclear actionability criteria. | Reclassify #236. |
| OTHER | Only use when no category above applies after manual review. | Expected to be rare. |

## Expected Impact on OTHER Share

Current V1 distribution:

- Total samples: 40
- Current `OTHER`: 11
- Current `OTHER` share: 27.5%

Suggested V2 reassignment:

- `HUMAN_REFERENCE_GAP`: 10 samples
- `UNCLEAR_ACTIONABILITY`: 1 sample
- Remaining `OTHER`: 0 samples

Expected V2 `OTHER` share:

- 0 / 40 = 0.0%

This lowers `OTHER` below the target threshold of 20% while making the taxonomy more useful for prompt iteration and dataset QA.

## Recommended Judge Prompt Changes

- Require the judge to score Accuracy and Executability independently, so a strategy can be profile-matched but still operationally weak.
- Add a rule that generic strategy language should not receive full credit unless it uses concrete user fields.
- Add business-scenario examples for high-value, high-risk, high-potential, silent, abnormal, and safety-risk cases.
- Ask the judge to check whether it used all critical profile fields, not only the most obvious one.
- Keep data-quality issues, such as missing human reference scores, outside judge-error categories.
