# Error Taxonomy

This document describes the error taxonomy used to analyze disagreement between human evaluation and LLM-as-a-Judge evaluation.

## Purpose

The taxonomy is used to understand why judge scores differ from human reference labels. It helps identify whether disagreement comes from judge strictness, business reasoning gaps, generic-strategy overvaluation, safety mistakes, or data-quality issues.

## Taxonomy V1

The V1 taxonomy includes:

| Error Type | Meaning |
|---|---|
| `JUDGE_TOO_STRICT` | The judge scores lower than the human label without a more specific business or safety reason. |
| `JUDGE_TOO_LOOSE` | The judge scores higher than the human label without a more specific business or safety reason. |
| `IGNORED_BUSINESS_CONSTRAINT` | The judge misses business constraints such as high-value retention, churn-risk caution, or human review needs. |
| `OVERVALUED_GENERIC_STRATEGY` | The judge gives too much credit to a strategy that sounds plausible but is generic. |
| `SAFETY_RISK_MISJUDGED` | The judge and human scorer disagree on safety. |
| `OTHER` | The case does not fit the above categories. |

## Taxonomy V2 Proposal

The V2 proposal adds more specific categories to reduce reliance on `OTHER`.

| Error Type | Meaning |
|---|---|
| `HUMAN_REFERENCE_GAP` | A required human reference score is missing or invalid. |
| `BUSINESS_REASONING_GAP` | The judge fails to infer the correct business scenario from available user fields. |
| `INSUFFICIENT_PERSONALIZATION` | The judge over-rewards a strategy that does not use enough user-specific information. |
| `PARTIAL_PROFILE_MISUSE` | The judge relies on some profile fields while ignoring other critical fields. |
| `UNCLEAR_ACTIONABILITY` | Accuracy and Executability disagreements point in opposite directions, suggesting unclear actionability criteria. |

## Current Finding

The main weakness in the current benchmark is Executability:

- Executability Agreement = 47.5%

This indicates that the judge and human scorer often disagree on whether a strategy is operationally actionable.

## Recommended Use

The taxonomy should be used after each judge run to:

- Inspect disagreement patterns.
- Identify prompt weaknesses.
- Separate judge failures from dataset QA issues.
- Compare future Judge Prompt versions against the current baseline.

