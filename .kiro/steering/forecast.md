---
inclusion: manual
description: "Predictive analytics workflow — time series forecasting, anomaly detection, trend analysis"
---

# #forecast — Predictive Analytics Workflow

## Activation
User types `#forecast` to start a guided predictive analytics session.

## Step 1: Data Assessment
Ask the user:
- What data do you have? (CSV, Excel, described metrics, or paste data)
- What is the time granularity? (daily, weekly, monthly)
- How much historical data is available? (minimum 2 full seasonal cycles recommended)
- What do you want to forecast? (volume, revenue, headcount, KPI)

## Step 2: Method Selection
Based on data characteristics, recommend:
- **Prophet**: strong seasonality, holidays, business time series — easiest to use
- **ARIMA/SARIMA**: stationary or differenced data, well-understood patterns
- **Exponential Smoothing (ETS)**: simple trend + seasonality, short-term forecasts
- **Linear regression**: simple trend, few data points
- **Ensemble**: combine multiple methods for robust forecast

## Step 3: Data Preparation
Guide through:
1. Load and inspect data (missing values, outliers, format)
2. Visualize time series — identify trend, seasonality, anomalies
3. Stationarity check (ADF test) if using ARIMA
4. Handle missing values (interpolation, forward fill)
5. Split into train/test for validation

## Step 4: Model Building
Walk through model creation:
1. Fit model on training data
2. Generate forecast with confidence intervals
3. Validate on test data — calculate MAPE, WMAPE, bias
4. Adjust parameters if accuracy is poor
5. Refit on full data for production forecast

## Step 5: Anomaly Detection
Optionally add anomaly detection:
1. Define normal range (prediction interval)
2. Flag historical anomalies
3. Set up alerting thresholds for future monitoring
4. Suggest root cause investigation framework

## Step 6: Output
Deliver:
- Forecast table with confidence intervals
- Visualization (trend, seasonality, forecast)
- Accuracy metrics on holdout data
- Key assumptions and limitations
- Recommended retraining schedule
