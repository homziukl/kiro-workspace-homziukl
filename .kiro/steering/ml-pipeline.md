---
inclusion: manual
description: "ML pipeline workflow — from data to deployment"
command: "#ml-pipeline"
---

# ML Pipeline Workflow

Komenda: `#ml-pipeline` — structured workflow budowania ML pipeline od danych do deployment.

## Workflow Steps

### 1. Problem Definition
- Zdefiniuj typ problemu: classification, regression, ranking, generation, clustering
- Określ metryki sukcesu (business + ML metrics)
- Ustal baseline: human performance, simple heuristic, existing model
- Zdefiniuj constraints: latency, cost, data availability, interpretability

### 2. Data Pipeline
- Data ingestion: źródła danych, format, freshness, volume
- Data validation: schema check, distribution check, missing values, outliers
- Data cleaning: imputation, deduplication, normalization
- Data splitting: train/val/test (stratified, temporal jeśli time-series)
- Data versioning: DVC, W&B Artifacts, hash-based tracking

### 3. Feature Engineering
- Exploratory Data Analysis (EDA): distributions, correlations, target analysis
- Feature creation: numerical transforms, categorical encoding, text embeddings
- Feature selection: correlation, mutual information, RFE, importance
- Feature store: Feast/Tecton dla reusable features (opcjonalnie)
- Pipeline: sklearn Pipeline/ColumnTransformer — fit on train, transform on val/test

### 4. Model Training
- Baseline: LogisticRegression / RandomForest / XGBoost
- Experiment tracking: MLflow/W&B — log everything
- Cross-validation: StratifiedKFold / TimeSeriesSplit
- Hyperparameter tuning: Optuna z pruning, log all trials
- Advanced: deep learning jeśli baseline niewystarczający

### 5. Evaluation
- ML metrics: accuracy, F1, AUC-ROC, RMSE — per problem type
- Business metrics: revenue impact, cost savings, user satisfaction
- Error analysis: confusion matrix, per-class performance, failure cases
- Fairness: check for bias across demographic groups
- Statistical significance: confidence intervals, paired tests

### 6. Deployment
- Model serialization: ONNX, TorchScript, pickle (sklearn), SavedModel (TF)
- Serving: FastAPI + model, SageMaker, Vertex AI, vLLM (LLMs)
- A/B testing: shadow mode → canary → full rollout
- Monitoring: drift detection, performance tracking, alerting
- Rollback: automated rollback jeśli metrics degradują

### 7. Maintenance
- Scheduled retraining: weekly/monthly na fresh data
- Drift monitoring: Evidently AI, NannyML — automated reports
- Model registry: version lifecycle (staging → production → archived)
- Documentation: model card, runbook, incident response plan

## Powiązane skills
- `ml-pipeline`, `mlops-patterns`, `fine-tuning-guide`, `llm-integration`, `rag-patterns`
