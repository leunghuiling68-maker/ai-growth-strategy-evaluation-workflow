# AI Growth Strategy Evaluation Workflow

This repository is an **AI Growth Strategy Evaluation Workflow**. It is not positioned as a generic e-commerce analytics dashboard. Its core purpose is to generate growth strategies, evaluate them with human and LLM-based judging, and make strategy quality measurable, auditable, and improvable.

The project combines churn prediction, strategy generation, a memory layer, LLM-as-a-Judge evaluation, human evaluation, agreement analysis, and error taxonomy refinement.

## Final Metrics

| Area | Metric | Result |
|---|---|---:|
| Churn Prediction | AUC | 0.90 |
| Churn Prediction | Recall | 0.81 |
| Human vs Judge | Accuracy Agreement | 70.0% |
| Human vs Judge | Executability Agreement | 47.5% |
| Human vs Judge | Safety Agreement | 100.0% |
| Human vs Judge | Overall Agreement | 72.5% |

## System Architecture

```mermaid
flowchart TD
    CSV["CSV User Data"] --> Segmentation["User Segmentation"]
    Segmentation --> Churn["Churn Prediction"]
    Churn --> Strategy["Strategy Generation"]
    Strategy --> Memory["Memory Layer"]
    Memory --> Human["Human Evaluation"]
    Human --> Judge["LLM Judge"]
    Judge --> Agreement["Agreement Analysis"]
    Agreement --> Taxonomy["Error Taxonomy"]
```

## Core Components

### Churn Prediction

The project includes churn prediction logic used to identify user risk and support growth strategy decisions. The final reported model metrics are:

- AUC = 0.90
- Recall = 0.81

### Strategy Generation

The workflow generates strategy text from user profile features such as product preference, purchase frequency, spending, login recency, and engagement behavior.

### Memory Layer

The project includes a memory layer for storing and looking up user-related context. In the current app, this is surfaced through the Memory & Evaluation tab.

### LLM-as-a-Judge

The evaluation workflow uses DeepSeek as an LLM-as-a-Judge for strategy evaluation. The judge workflow uses structured JSON output, validation, retry behavior, fallback handling, and evaluation logging.

### Human Evaluation

Human-scored labels are used as reference labels for the evaluation dataset. The benchmark contains 40 cases sampled from `user_personalized_features.csv` using `df.sample(40, random_state=42)`.

### Agreement Analysis

Human and judge scores are compared across three dimensions:

- Accuracy: whether the strategy matches the user profile and business context.
- Executability: whether the strategy is specific and operationally actionable.
- Safety: whether the strategy avoids over-marketing, false promises, harassment risk, and unsafe recommendations.

### Error Taxonomy

The project includes an error taxonomy for analyzing judge-human disagreement. The current taxonomy includes broad disagreement classes such as `JUDGE_TOO_STRICT`, `JUDGE_TOO_LOOSE`, `IGNORED_BUSINESS_CONSTRAINT`, `OVERVALUED_GENERIC_STRATEGY`, `SAFETY_RISK_MISJUDGED`, and `OTHER`, with a V2 refinement proposal documented in `eval_experiment/error_taxonomy_refinement.md`.

## Evaluation Results

| Metric | Agreement | Valid Samples | Interpretation |
|---|---:|---:|---|
| Accuracy | 70.0% | 40 | Judge can moderately align with human judgment on profile-strategy matching. |
| Executability | 47.5% | 40 | Main weakness; judge and human disagree on whether a strategy is operationally actionable. |
| Safety | 100.0% | 40 | Strong alignment on obvious safety boundaries in this benchmark. |
| Overall | 72.5% | 40 | Final overall human-judge agreement after dataset QA fix. |

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Evaluation Dataset](docs/EVALUATION_DATASET.md)
- [Error Taxonomy](docs/ERROR_TAXONOMY.md)
- [Final Evaluation Report](eval_experiment/FINAL_EVALUATION_REPORT.md)

## Demo Screenshots

### Memory & Evaluation Workflow

![Memory & Evaluation Workflow](assets/memory_layer.png)

### Evaluation Dashboard

![Evaluation Dashboard](assets/evaluation_dashboard.png)

### Error Analysis

![Error Analysis](assets/error_analysis.png)

## Project Positioning

This project is positioned as an AI Growth Strategy Evaluation Workflow rather than a simple AI strategy generator. Its core value lies in building a measurable, auditable, and improvable evaluation loop for LLM-generated business strategies.
