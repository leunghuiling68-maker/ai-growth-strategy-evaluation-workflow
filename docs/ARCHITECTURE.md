# AI Growth Strategy Evaluation Workflow

This document describes the current project architecture based on the implemented files in this repository.

## System Flow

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

## Main Layers

### Data Layer

The project uses CSV files as the primary data source for user-level features and offline evaluation datasets.

Key files include:

- `user_personalized_features.csv`
- `eval_dataset_v1.csv`
- `eval_dataset_with_strategy_v1.csv`
- `eval_experiment/eval_dataset_human_scored_v1.csv`
- `eval_experiment/eval_dataset_with_judge_scores_v1.csv`

### Churn Prediction Layer

The churn prediction layer is implemented in the main project code and supports user risk identification. The final reported churn model metrics are:

- AUC = 0.90
- Recall = 0.81

### Strategy Generation Layer

The offline strategy generation script is `eval_experiment/strategy_generation.py`. It reads `eval_dataset_v1.csv`, builds `user_profile_text`, generates `strategy_text`, and writes `eval_dataset_with_strategy_v1.csv`.

### Memory Layer

The project includes a memory layer through `memory_system.py` and the Memory & Evaluation tab. The memory layer is used for storing and looking up user-related context in the application flow.

### Evaluation Layer

There are two evaluation-related paths in the repository:

1. `evaluation_pipeline.py` provides an application-facing evaluation pipeline with judge prompt construction, JSON parsing, retry, fallback result handling, and SQLite logging.
2. `eval_experiment/` contains the offline AI Growth Strategy Evaluation Workflow, including the 40-case benchmark, human labels, judge scores, agreement analysis, dataset QA, and error taxonomy.

### Judge Layer

The current judge workflow uses DeepSeek as an LLM-as-a-Judge. The offline judge script is `eval_experiment/run_judge_eval.py`, which reads human-scored cases and writes judge score columns.

The application-facing pipeline includes:

- JSON structured output
- Schema validation
- One retry on invalid or unavailable output
- Fallback result
- Evaluation logging

### Analysis Layer

The analysis layer compares human and judge scores across:

- Accuracy
- Executability
- Safety

Final agreement metrics:

- Accuracy Agreement = 70.0%
- Executability Agreement = 47.5%
- Safety Agreement = 100.0%
- Overall Agreement = 72.5%

## Boundaries

The current implementation does not include RAG, vector databases, or Multi-Agent orchestration. The documented workflow is based on CSV data, generated strategy text, human scoring, LLM judge scoring, and agreement analysis.
