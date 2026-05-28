---
name: "ML Pipeline"
version: "1.0.0"
description: "Data preprocessing, feature engineering, model training, hyperparameter tuning, and evaluation metrics"
tags:
  - machine-learning
  - data-pipeline
  - feature-engineering
  - model-training
  - hyperparameter-tuning
  - evaluation
---

# ML Pipeline

## Kiedy używać
Aktywuj ten skill gdy:
- Budujesz pipeline przetwarzania danych (ETL dla ML)
- Projektujesz feature engineering — transformacje, encoding, scaling
- Trenujesz modele ML (scikit-learn, PyTorch, TensorFlow, XGBoost)
- Konfigurujesz hyperparameter tuning (Optuna, Ray Tune, grid/random search)
- Definiujesz metryki ewaluacji i walidację modelu
- Pracujesz z notebookami Jupyter (`*.ipynb`) lub plikami w `model/**`, `ml/**`

## Instrukcje

### Data Preprocessing
1. Data validation: sprawdź schema, typy, zakresy, missing values przed przetwarzaniem
2. Missing values: analiza wzorca (MCAR/MAR/MNAR) → imputation (mean/median/KNN) lub usunięcie
3. Outlier detection: IQR, Z-score, Isolation Forest — dokumentuj decyzje o usunięciu/zachowaniu
4. Data splitting: train/val/test (70/15/15 lub 80/10/10), stratified dla imbalanced datasets
5. Temporal data: split chronologicznie, nigdy losowo — zapobiega data leakage
6. Reproducibility: ustaw `random_state`/`seed` wszędzie, pin wersje bibliotek

### Feature Engineering
1. Numerical: StandardScaler (normal dist), MinMaxScaler (bounded), RobustScaler (outliers)
2. Categorical: OneHotEncoding (low cardinality), TargetEncoding (high cardinality), OrdinalEncoding
3. Text: TF-IDF, word embeddings (Word2Vec, FastText), sentence embeddings (SBERT)
4. Temporal: day_of_week, hour, is_weekend, rolling averages, lag features, seasonal decomposition
5. Feature selection: correlation matrix, mutual information, recursive feature elimination (RFE)
6. Feature stores: Feast, Tecton — centralizuj feature definitions, zapewnij consistency train/serve
7. Fit transformers na train set, apply na val/test — nigdy nie fituj na pełnym datasecie

### Model Training
1. Start z baseline: LogisticRegression, RandomForest, XGBoost — przed deep learning
2. Cross-validation: StratifiedKFold (classification), KFold (regression), TimeSeriesSplit (temporal)
3. Class imbalance: SMOTE, class_weight, focal loss, undersampling — wybierz per problem
4. Training loop (PyTorch): DataLoader → forward → loss → backward → optimizer.step() → scheduler
5. Mixed precision: `torch.cuda.amp` — 2x speedup, mniejsze zużycie VRAM
6. Gradient accumulation: symuluj większy batch size na mniejszym GPU
7. Early stopping: monitoruj val loss, patience 5-10 epochs, restore best weights
8. Checkpointing: zapisuj model co N epochs, zachowaj optimizer state dla resume

### Hyperparameter Tuning
1. Optuna: Bayesian optimization, pruning, multi-objective — preferowany framework
2. Search space: log-uniform dla learning rate, categorical dla architecture choices
3. Pruning: MedianPruner — terminuj słabe trials wcześnie, oszczędź compute
4. Budget: ustal max trials (50-200) i max time, nie szukaj w nieskończoność
5. Najważniejsze hyperparameters: learning rate > batch size > architecture > regularization
6. Reproducibility: loguj pełną konfigurację każdego trial z seed

### Evaluation Metrics
1. Classification: accuracy (balanced only), precision/recall/F1, AUC-ROC, AUC-PR (imbalanced)
2. Regression: MSE, RMSE, MAE, R², MAPE — wybierz per business context
3. Ranking: NDCG, MAP, MRR — dla recommendation/search
4. NLP: BLEU, ROUGE, BERTScore — dla generacji tekstu
5. Confusion matrix: zawsze analizuj per-class performance, nie tylko aggregate
6. Business metrics: konwertuj ML metrics na business impact (revenue, cost savings)
7. Statistical significance: bootstrap confidence intervals, paired t-test dla porównań modeli

## Przykłady

### Kompletny pipeline z scikit-learn
```python
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score

# Define preprocessing
preprocessor = ColumnTransformer([
    ('num', StandardScaler(), numerical_cols),
    ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_cols),
])

# Build pipeline
pipeline = Pipeline([
    ('preprocess', preprocessor),
    ('model', GradientBoostingClassifier(random_state=42)),
])

# Evaluate with cross-validation
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(pipeline, X_train, y_train, cv=cv, scoring='f1_weighted')
print(f"F1: {scores.mean():.4f} ± {scores.std():.4f}")
```

### Hyperparameter tuning z Optuna
```python
import optuna

def objective(trial):
    params = {
        'learning_rate': trial.suggest_float('lr', 1e-4, 1e-1, log=True),
        'max_depth': trial.suggest_int('max_depth', 3, 10),
        'n_estimators': trial.suggest_int('n_estimators', 100, 1000, step=100),
        'subsample': trial.suggest_float('subsample', 0.6, 1.0),
    }
    model = XGBClassifier(**params, random_state=42, use_label_encoder=False)
    score = cross_val_score(model, X_train, y_train, cv=cv, scoring='f1_weighted')
    return score.mean()

study = optuna.create_study(direction='maximize', pruner=optuna.pruners.MedianPruner())
study.optimize(objective, n_trials=100, timeout=3600)
```

## Anty-wzorce

1. **Data leakage**: fitowanie scaler/encoder na pełnym datasecie (train+test) — fix: fit only on train
2. **Brak baseline**: od razu deep learning bez prostego modelu — fix: zacznij od LogReg/XGBoost
3. **Overfitting na val set**: wielokrotne tuning na tym samym val set — fix: nested CV lub holdout test
4. **Ignorowanie class imbalance**: accuracy 95% gdy 95% to klasa dominująca — fix: F1, AUC-PR
5. **Brak reproducibility**: brak seed, brak wersjonowania danych — fix: seed everywhere, DVC/MLflow
6. **Feature engineering po split**: tworzenie features z informacją z test set — fix: pipeline z fit/transform
7. **Metryki bez kontekstu biznesowego**: optymalizacja F1 gdy business potrzebuje recall — fix: align metrics
8. **Brak monitoringu**: deploy i zapomnienie — fix: drift detection, scheduled retraining
