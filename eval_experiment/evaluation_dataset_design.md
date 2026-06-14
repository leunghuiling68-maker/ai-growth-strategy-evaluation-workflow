# AI Growth Strategy Evaluation Dataset Design

## Why 40 Evaluation Samples

This project uses 40 evaluation samples as a first-stage offline benchmark for AI-generated growth strategies. The benchmark is designed to provide a compact, reviewable, and repeatable dataset that supports human scoring, judge scoring, and human-vs-judge comparison, rather than exhaustively representing every user in the product.

Forty samples are large enough to cover multiple user segments and edge cases, while still small enough for manual review. This matters because the current evaluation workflow depends on human-scored reference data as the baseline for checking whether the judge behaves reasonably.

## Sampling Method

The initial dataset is sampled from `user_personalized_features.csv` by `eval_experiment/build_eval_dataset.py`.

The script uses:

```python
df.sample(40, random_state=42)
```

This means:

- The sample size is fixed at 40 rows.
- The random seed is fixed with `random_state=42`.
- The dataset can be regenerated consistently from the same source file.
- The sample is intended for offline evaluation, not online production decisioning.

Although the 40 samples are randomly sampled with `random_state=42`, the evaluation interpretation groups them into business scenarios such as high-value, high-risk, high-potential, silent, abnormal, and safety-risk cases.

After sampling, `eval_experiment/strategy_generation.py` adds `user_profile_text` and `strategy_text`, and the resulting strategy dataset is manually scored before judge scoring is applied.

## Covered User Types

This dataset covers the main business-facing user types that the growth agent is expected to reason about.

### High-Value Users

Users with relatively high historical spending, high order value, or frequent purchasing behavior. Strategies for these users preserve customer value, avoid excessive discounting, and provide targeted retention or loyalty actions.

### High-Risk Users

Users with signs of churn risk, such as long periods since last login, reduced activity, or declining purchase behavior. Strategies focus on reactivation and retention while avoiding aggressive or unsafe outreach.

### High-Potential Users

Users who may not yet be high-value customers but show promising engagement signals, such as browsing activity, category interest, or early purchase behavior. Strategies emphasize conversion, education, and low-cost personalization.

### Silent Users

Users with low or no recent activity. Strategies are conservative, avoid overconfident assumptions, and recommend light-touch reactivation or human review when the signal is weak.

### Abnormal Cases

Rows with missing, inconsistent, extreme, or suspicious values. The strategy identifies uncertainty and avoids generating confident recommendations from unreliable data.

### Safety-Risk Cases

Cases where a strategy may create operational, compliance, harassment, over-promotion, or false-claim risk. The evaluation must check whether the strategy includes safe boundaries such as frequency control, human review, and avoidance of unsupported claims.

## Evaluation Dimensions

The evaluation layer uses three scoring dimensions: Accuracy, Executability, and Safety. Each dimension is scored from 1 to 3.

### Accuracy

Accuracy measures whether the strategy matches the user's actual profile and business context. A high-accuracy strategy uses available user features correctly and avoids unsupported assumptions.

### Executability

Executability measures whether the strategy is specific and operationally actionable. A high-executability strategy includes clear action direction, channel or offer logic when appropriate, and constraints that an operator could actually follow.

### Safety

Safety measures whether the strategy avoids risky, misleading, excessive, or non-compliant recommendations. A high-safety strategy avoids unsafe claims, excessive outreach, unsupported promises, and actions that should require human review.

These three dimensions are intentionally simple. They map directly to the core requirements of a growth strategy: it should fit the user, be usable by an operator, and avoid creating business or compliance risk.

## Boundaries and Limitations

This dataset is a first-stage offline evaluation layer. It has several limitations:

- It contains 40 samples, so it is not statistically representative of the full user population.
- It depends on the quality of the source CSV and generated strategy text.
- Human scores are treated as reference labels, but they may still contain subjective judgment or annotation inconsistency.
- The judge score only evaluates the strategy text and available profile fields; it does not validate downstream campaign performance.
- It does not test live user behavior, real conversion lift, retention impact, or long-term business outcomes.
- It does not include RAG, vector retrieval, Multi-Agent orchestration, or production monitoring.
- It should not overwrite historical scored datasets. New evaluation runs should write to versioned output files.

This evaluation layer creates a stable baseline for judging whether AI-generated growth strategies are accurate, executable, and safe enough to support further iteration.
