---
name: "MLOps Patterns"
version: "1.0.0"
description: "Model versioning (MLflow, W&B), A/B testing of models, monitoring for drift, and CI/CD for ML"
tags:
  - mlops
  - mlflow
  - wandb
  - model-versioning
  - drift-monitoring
  - cicd-ml
---

# MLOps Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Konfigurujesz experiment tracking (MLflow, Weights & Biases)
- Wersjonujesz modele i datasety
- Projektujesz A/B testing pipeline dla modeli ML
- Implementujesz monitoring driftu (data drift, concept drift)
- Budujesz CI/CD pipeline dla ML (training, evaluation, deployment)
- Zarządzasz model registry i deployment lifecycle

## Instrukcje

### Experiment Tracking
1. MLflow: open-source, self-hosted, tracking + registry + serving — dobry default
2. W&B (Weights & Biases): managed, rich UI, sweeps, artifacts — lepszy UX, ale SaaS
3. Log everything: hyperparameters, metrics, artifacts, code version, environment
4. Naming convention: `{project}/{experiment}/{run}` — consistent, searchable
5. Comparison: tag runs z metadata (model_type, dataset_version, feature_set)
6. Reproducibility: log git commit, pip freeze, random seeds, data hash
7. Artifacts: zapisuj model checkpoints, datasets, evaluation reports jako artifacts

### Model Versioning
1. Model Registry: MLflow Model Registry lub W&B Model Registry — centralne źródło prawdy
2. Lifecycle stages: None → Staging → Production → Archived
3. Semantic versioning: `v{major}.{minor}.{patch}` — major = architecture change, minor = retrain
4. Dataset versioning: DVC (Data Version Control) lub W&B Artifacts — wersjonuj dane obok modelu
5. Lineage tracking: model → training run → dataset → preprocessing code — pełna traceability
6. Model card: każda wersja ma dokumentację (metrics, limitations, intended use, biases)
7. Immutable artifacts: nigdy nie nadpisuj — nowa wersja = nowy artifact

### A/B Testing Models
1. Traffic splitting: 90/10 start, gradually shift jeśli new model wygrywa
2. Metrics: business metrics (conversion, revenue) + ML metrics (accuracy, latency)
3. Statistical significance: minimum sample size, p-value < 0.05, confidence intervals
4. Duration: minimum 1-2 tygodnie — uwzględnij weekly patterns
5. Guardrails: automatic rollback jeśli error rate > threshold lub latency > SLA
6. Shadow mode: new model przetwarza real traffic ale nie wpływa na users — safe testing
7. Multi-armed bandit: dynamiczny traffic allocation — szybsza konwergencja niż fixed split

### Drift Monitoring
1. Data drift: rozkład input features zmienia się vs training data — Kolmogorov-Smirnov, PSI
2. Concept drift: relacja input→output zmienia się — monitoruj prediction distribution
3. Feature drift: individual feature distributions — alertuj gdy PSI > 0.2
4. Performance drift: model metrics degradują na real data — porównuj z baseline
5. Detection tools: Evidently AI, NannyML, Alibi Detect — automated drift reports
6. Alerting: Slack/PagerDuty gdy drift detected, include affected features i severity
7. Remediation: retrain na fresh data, update feature engineering, investigate root cause
8. Scheduled retraining: weekly/monthly retrain jako baseline, drift-triggered jako reactive

### CI/CD for ML
1. Code CI: linting, type checking, unit tests — standard software CI
2. Data validation: Great Expectations / Pandera — schema, distributions, freshness
3. Training pipeline: triggered by code change OR data change OR schedule
4. Evaluation gate: model musi przejść minimum metrics threshold przed promotion
5. Model validation: compare new model vs current production na holdout set
6. Staging deployment: deploy do staging, run integration tests, smoke tests
7. Production deployment: canary/blue-green, automated rollback, monitoring
8. Pipeline orchestration: Airflow, Prefect, Dagster, Kubeflow Pipelines

## Przykłady

### MLflow experiment tracking
```python
import mlflow

mlflow.set_experiment("customer-churn-prediction")

with mlflow.start_run(run_name="xgboost-v2"):
    mlflow.log_params({
        "model_type": "xgboost",
        "max_depth": 6,
        "learning_rate": 0.1,
        "n_estimators": 500,
        "dataset_version": "v2.3",
    })

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    mlflow.log_metrics({
        "accuracy": accuracy_score(y_test, predictions),
        "f1": f1_score(y_test, predictions),
        "auc_roc": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
    })

    mlflow.sklearn.log_model(model, "model", registered_model_name="churn-predictor")
```

### Drift detection z Evidently
```python
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset, TargetDriftPreset

drift_report = Report(metrics=[
    DataDriftPreset(),
    TargetDriftPreset(),
])

drift_report.run(reference_data=training_data, current_data=production_data)
result = drift_report.as_dict()

if result["metrics"][0]["result"]["dataset_drift"]:
    alert_team(f"Data drift detected: {result['metrics'][0]['result']['drift_share']:.1%} features drifted")
```

### CI/CD pipeline (GitHub Actions)
```yaml
# .github/workflows/ml-pipeline.yml
name: ML Pipeline
on:
  push:
    paths: ['ml/**', 'data/**']
  schedule:
    - cron: '0 2 * * 1'  # weekly retrain

jobs:
  validate-data:
    runs-on: ubuntu-latest
    steps:
      - run: python ml/validate_data.py

  train:
    needs: validate-data
    runs-on: [self-hosted, gpu]
    steps:
      - run: python ml/train.py --experiment ci-${{ github.sha }}

  evaluate:
    needs: train
    steps:
      - run: python ml/evaluate.py --compare production
      - run: python ml/check_threshold.py --min-f1 0.85
```

## Anty-wzorce

1. **Brak experiment tracking**: "który run dał najlepsze wyniki?" — fix: MLflow/W&B od dnia 1
2. **Nadpisywanie modeli**: nowa wersja nadpisuje starą — fix: immutable artifacts, versioning
3. **Brak data versioning**: model v2 ale na jakich danych? — fix: DVC, dataset hashing
4. **Manual deployment**: "skopiuj model na serwer" — fix: automated CI/CD pipeline
5. **Brak drift monitoring**: model degraduje w ciszy — fix: Evidently, scheduled drift checks
6. **A/B test za krótki**: 2 dni to za mało — fix: minimum 1-2 tygodnie, statistical significance
7. **Brak rollback plan**: nowy model jest gorszy ale nie ma jak wrócić — fix: keep previous version, automated rollback
8. **Monolithic pipeline**: jeden skrypt robi wszystko — fix: modular steps, orchestrator (Airflow/Prefect)
