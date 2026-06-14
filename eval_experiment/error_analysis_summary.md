# Error Analysis Summary v1

## 1. Total Samples

40

## 2. Consistent Samples

10

## 3. Inconsistent Samples

30

## 4. Error Type Distribution

| Error Type | Count | Share |
|---|---:|---:|
| JUDGE_TOO_STRICT | 10 | 25.0% |
| JUDGE_TOO_LOOSE | 0 | 0.0% |
| IGNORED_BUSINESS_CONSTRAINT | 4 | 10.0% |
| OVERVALUED_GENERIC_STRATEGY | 5 | 12.5% |
| SAFETY_RISK_MISJUDGED | 0 | 0.0% |
| OTHER | 11 | 27.5% |

## 5. Judge Prompt Improvement Suggestions

- Clarify that executability should be judged against concrete operational details, including target segment, channel, offer logic, timing, frequency control, and human review constraints.
- Add examples that distinguish a generally reasonable strategy from a strategy that is truly specific to the user's value, churn risk, activity level, and product preference.
- Instruct the judge not to over-reward generic strategies that sound plausible but do not use the available user profile fields.
- Tell the judge to preserve business constraints for high-value, high-risk, silent, abnormal, and safety-risk cases, especially when campaigns require conservative outreach or human review.
- Require the judge to apply strictness consistently across Accuracy, Executability, and Safety before producing the final JSON score.
- Add explicit handling for missing human reference scores in analysis workflows; these rows should be reviewed separately instead of treated as normal score disagreements.
