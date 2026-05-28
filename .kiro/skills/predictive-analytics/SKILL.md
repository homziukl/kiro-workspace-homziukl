---
name: "Predictive Analytics"
version: "1.0.0"
description: "Time series forecasting (ARIMA, Prophet), anomaly detection, trend analysis, and confidence intervals"
tags:
  - predictive-analytics
  - forecasting
  - arima
  - prophet
  - anomaly-detection
  - trend-analysis
  - confidence-intervals
  - time-series
---

# Predictive Analytics

## Kiedy używać
Aktywuj ten skill gdy:
- Budujesz forecast (prognozę) na podstawie danych historycznych
- Implementujesz time series analysis (ARIMA, SARIMA, Prophet, ETS)
- Wykrywasz anomalie w strumieniach danych operacyjnych lub finansowych
- Analizujesz trendy i sezonowość w metrykach biznesowych
- Obliczasz confidence intervals dla prognoz
- Pracujesz z danymi CSV/Excel zawierającymi serie czasowe

## Instrukcje

### Time Series Forecasting

#### ARIMA / SARIMA
1. Stationarity check: ADF test (Augmented Dickey-Fuller) — p < 0.05 means stationary
2. Differencing (d): apply until stationary — typically d=1 for trend, D=1 for seasonal
3. ACF/PACF analysis: determine p (AR order) and q (MA order) from plots
4. SARIMA(p,d,q)(P,D,Q,s): add seasonal component — s=7 for weekly, s=12 for monthly, s=52 for yearly
5. Model selection: AIC/BIC — lower is better, balance fit vs complexity
6. Residual diagnostics: Ljung-Box test, residuals should be white noise

#### Facebook Prophet
1. Best for: business time series with strong seasonality and holiday effects
2. Input format: DataFrame with `ds` (date) and `y` (value) columns
3. Seasonality: yearly, weekly, daily — auto-detected, can add custom
4. Changepoints: automatic trend change detection — adjust `changepoint_prior_scale` (0.001-0.5)
5. Holidays: add country holidays or custom events (promotions, peak days)
6. Cross-validation: `cross_validation()` with initial, period, horizon parameters

#### Exponential Smoothing (ETS)
1. Simple: level only — for stationary data without trend or seasonality
2. Holt: level + trend — for data with trend but no seasonality
3. Holt-Winters: level + trend + seasonality — additive or multiplicative
4. Damped trend: prevents unrealistic long-term projections

### Anomaly Detection
1. Statistical methods: Z-score (>3σ), IQR (1.5×IQR), Grubbs test
2. Moving average: compare actual vs rolling mean ± k×rolling_std
3. Isolation Forest: unsupervised, good for multivariate anomalies
4. Prophet anomaly: forecast + uncertainty interval — points outside interval are anomalies
5. CUSUM: cumulative sum control chart — detects sustained shifts
6. Seasonal decomposition: STL decompose → analyze residuals for anomalies

### Trend Analysis
1. Linear regression: simple trend line, R² for fit quality
2. Moving averages: SMA (simple), EMA (exponential) — smooth noise, reveal trend
3. Mann-Kendall test: non-parametric trend significance test
4. Sen's slope: robust trend magnitude estimator (resistant to outliers)
5. Breakpoint detection: PELT, Binary Segmentation — identify trend changes

### Confidence Intervals
1. Parametric: mean ± z×(σ/√n) — assumes normal distribution
2. Bootstrap: resample data → compute statistic → percentile interval
3. Prophet: built-in uncertainty intervals (default 80%) — adjust `interval_width`
4. Prediction intervals: wider than confidence intervals — account for individual prediction uncertainty
5. Fan charts: visualize widening uncertainty over forecast horizon

### Operational Forecasting (FC/Warehouse)
1. Volume forecast: units per day/week — base for labor planning
2. Demand sensing: short-term (1-7 days) using recent actuals + adjustments
3. Peak planning: historical peak ratios × baseline forecast
4. Capacity planning: forecast → required throughput → required headcount/equipment
5. Accuracy metrics: MAPE, WMAPE, bias — track forecast vs actuals weekly

## Przykłady

### Prophet forecast with anomaly detection
```python
from prophet import Prophet
import pandas as pd

# Prepare data
df = pd.read_csv('daily_volume.csv')
df.columns = ['ds', 'y']

# Fit model
model = Prophet(
    yearly_seasonality=True,
    weekly_seasonality=True,
    changepoint_prior_scale=0.05,
    interval_width=0.95
)
model.add_country_holidays(country_name='US')
model.fit(df)

# Forecast 30 days
future = model.make_future_dataframe(periods=30)
forecast = model.predict(future)

# Anomaly detection: points outside prediction interval
merged = df.merge(forecast[['ds', 'yhat_lower', 'yhat_upper']], on='ds')
anomalies = merged[
    (merged['y'] < merged['yhat_lower']) |
    (merged['y'] > merged['yhat_upper'])
]
print(f"Detected {len(anomalies)} anomalies")
```

### ARIMA with confidence intervals
```python
from statsmodels.tsa.arima.model import ARIMA
import numpy as np

# Fit ARIMA(1,1,1)
model = ARIMA(data, order=(1, 1, 1))
results = model.fit()

# Forecast with 95% confidence interval
forecast = results.get_forecast(steps=14)
mean = forecast.predicted_mean
ci = forecast.conf_int(alpha=0.05)

print(f"Next 14 days forecast: {mean.values}")
print(f"95% CI lower: {ci.iloc[:, 0].values}")
print(f"95% CI upper: {ci.iloc[:, 1].values}")
```

### Operational volume forecast accuracy tracking
```python
def calculate_forecast_accuracy(actuals, forecasts):
    """Calculate MAPE, WMAPE, and bias for forecast evaluation."""
    mape = np.mean(np.abs((actuals - forecasts) / actuals)) * 100
    wmape = np.sum(np.abs(actuals - forecasts)) / np.sum(actuals) * 100
    bias = np.mean((forecasts - actuals) / actuals) * 100  # positive = over-forecast
    return {
        'MAPE': round(mape, 2),
        'WMAPE': round(wmape, 2),
        'Bias': round(bias, 2),
        'Direction': 'Over-forecast' if bias > 0 else 'Under-forecast'
    }
```

## Anty-wzorce

1. **Forecasting without stationarity check**: applying ARIMA to non-stationary data — fix: ADF test first, difference if needed
2. **Overfitting to noise**: too many parameters, perfect fit on training data — fix: cross-validation, AIC/BIC selection
3. **Ignoring seasonality**: using simple models on clearly seasonal data — fix: SARIMA or Prophet with seasonality
4. **Point forecasts only**: presenting single number without uncertainty — fix: always include confidence/prediction intervals
5. **Stale models**: using model trained months ago without retraining — fix: retrain weekly/monthly, monitor accuracy
6. **Anomaly alert fatigue**: too many false positives — fix: tune thresholds, use multiple methods, require confirmation
7. **Extrapolating too far**: forecasting 12 months with 6 months of data — fix: forecast horizon ≤ 1/3 of training data
8. **Ignoring external factors**: pure time series without events/holidays — fix: add regressors (Prophet) or intervention analysis
