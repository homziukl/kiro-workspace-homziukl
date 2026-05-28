---
inclusion: auto
description: "ML development best practices, notebook conventions, experiment tracking"
globs: "*.ipynb, model/**, ml/**"
---

# ML Development — Auto-loaded Steering

Automatycznie ładowany przy edycji plików `*.ipynb`, `model/**`, `ml/**`.

## Kluczowe zasady
- Data first: waliduj dane przed trenowaniem — schema, distributions, missing values
- Reproducibility: seed everywhere, pin versions, version datasets (DVC), log experiments (MLflow/W&B)
- Start simple: baseline model (LogReg/XGBoost) przed deep learning
- Evaluation: align ML metrics z business metrics, cross-validation, holdout test set
- Feature engineering: fit on train, transform on val/test — nigdy data leakage
- Monitoring: drift detection w produkcji, scheduled retraining, automated alerts

## Notebook Conventions
- Cell order: imports → config → data loading → EDA → preprocessing → training → evaluation
- Markdown cells: opisuj CO robisz i DLACZEGO przed każdą sekcją kodu
- No hardcoded paths: użyj `pathlib.Path` i config variables
- Clean outputs: clear all outputs przed commit (nbstripout)
- Parametrize: użyj Papermill dla parametrized notebooks w pipeline
- Max cell length: 20-30 lines — rozbij długie cells

## Experiment Tracking
- Log KAŻDY run: hyperparameters, metrics, artifacts, git commit, environment
- Naming: `{project}/{experiment_type}/{run_description}`
- Compare: taguj runs, używaj MLflow/W&B comparison UI
- Artifacts: zapisuj model checkpoints, evaluation reports, confusion matrices

## Powiązane skills
- `ml-pipeline` — data preprocessing, feature engineering, model training
- `llm-integration` — API integration z LLM providers
- `rag-patterns` — retrieval-augmented generation
- `fine-tuning-guide` — LoRA, QLoRA, dataset preparation
- `mlops-patterns` — versioning, drift monitoring, CI/CD for ML

## Checklist przed commit
1. Dane: walidacja schema, brak data leakage, reproducible split
2. Model: baseline comparison, cross-validation, holdout evaluation
3. Experiment: logged w MLflow/W&B, hyperparameters recorded
4. Notebook: clean outputs, markdown descriptions, no hardcoded paths
5. Code: type hints, docstrings, modular functions (nie wszystko w notebook)
