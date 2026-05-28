---
name: "KPI Anomaly Detector"
version: "1.0.0"
description: "Automated anomaly detection in KPI streams, alerting thresholds, root cause suggestions, and trend deviation analysis"
tags:
  - kpi
  - anomaly-detection
  - alerting
  - root-cause
  - trend-deviation
  - monitoring
  - metrics
---

# KPI Anomaly Detector

## Kiedy używać
Aktywuj ten skill gdy:
- Konfigurujesz automated anomaly detection dla strumieni KPI
- Definiujesz alerting thresholds dla metryk operacyjnych lub biznesowych
- Analizujesz trend deviations i identyfikujesz root causes
- Budujesz monitoring dashboard z automatycznymi alertami
- Chcesz wykryć anomalie w danych WBR/MBR zanim zostaną zaprezentowane
- Projektujesz early warning system dla metryk krytycznych

## Instrukcje

### Anomaly Detection Methods

#### Statistical Thresholds
1. Static thresholds: fixed upper/lower bounds — simple but inflexible
2. Dynamic thresholds: mean ± k×σ (k=2 for warning, k=3 for critical)
3. Percentile-based: alert if value < P5 or > P95 of historical distribution
4. Rate of change: alert if WoW or DoD change exceeds threshold (e.g., >20%)

#### Time Series Anomaly Detection
1. STL decomposition: separate trend, seasonal, residual → anomalies in residuals
2. Moving average envelope: value outside rolling_mean ± k×rolling_std
3. Prophet anomaly: forecast with uncertainty → points outside interval
4. Exponential smoothing: Holt-Winters prediction → deviation from expected
5. CUSUM: cumulative sum of deviations — detects sustained shifts early

#### Machine Learning Methods
1. Isolation Forest: unsupervised, good for multivariate KPIs
2. Local Outlier Factor (LOF): density-based, detects local anomalies
3. Autoencoders: neural network reconstruction error as anomaly score
4. Clustering (DBSCAN): points not belonging to any cluster are anomalies

### Alerting Configuration
1. Severity levels: INFO (awareness), WARNING (investigate), CRITICAL (immediate action)
2. Alert fatigue prevention:
   - Minimum duration: require anomaly to persist for N periods before alerting
   - Cooldown: suppress repeat alerts for X hours after first alert
   - Grouping: combine related anomalies into single alert
3. Escalation: WARNING → 30 min no action → CRITICAL → page on-call
4. Alert channels: dashboard (always), email (WARNING+), Slack/PagerDuty (CRITICAL)
5. Business hours: adjust thresholds for known patterns (weekends, holidays, peak)

### Root Cause Suggestion Framework
1. Temporal correlation: what else changed at the same time?
2. Upstream/downstream: check input metrics if output metric anomalous
3. Segmentation: which segment (site, shift, process path) is driving the anomaly?
4. Historical pattern: has this happened before? What was the cause?
5. External factors: holidays, weather, promotions, system changes
6. Checklist per metric type:
   - Volume anomaly: demand change, system outage, staffing issue
   - Quality anomaly: new process, training gap, equipment issue
   - Productivity anomaly: mix change, system performance, labor quality
   - Safety anomaly: new hazard, seasonal pattern, reporting change

### Trend Deviation Analysis
1. Trend detection: linear regression on rolling window (4-8 weeks)
2. Trend break: significant change in slope — PELT or Bai-Perron test
3. Seasonality deviation: compare to same period last year (YoY)
4. Acceleration/deceleration: second derivative of trend — is change speeding up?
5. Mean reversion: extreme values tend to return to mean — don't over-react to single week

### Dashboard Design for Anomalies
1. Traffic light: green (normal), yellow (warning), red (critical) — at a glance
2. Sparklines: 6-8 week trend with anomaly points highlighted
3. Drill-down: click anomaly → see contributing factors, segments, timeline
4. Annotation: mark known events (deployments, holidays, incidents) on timeline
5. Comparison: overlay current period with prior year, plan, and forecast

## Przykłady

### Statistical anomaly detection
```python
import numpy as np
from scipy import stats

def detect_anomalies(values, method='zscore', threshold=3.0):
    """Detect anomalies in a KPI time series."""
    values = np.array(values)

    if method == 'zscore':
        z_scores = np.abs(stats.zscore(values))
        anomalies = z_scores > threshold
    elif method == 'iqr':
        q1, q3 = np.percentile(values, [25, 75])
        iqr = q3 - q1
        anomalies = (values < q1 - 1.5 * iqr) | (values > q3 + 1.5 * iqr)
    elif method == 'rolling':
        window = min(7, len(values) // 2)
        rolling_mean = np.convolve(values, np.ones(window)/window, mode='valid')
        rolling_std = np.array([values[max(0,i-window):i].std()
                                for i in range(window, len(values)+1)])
        padded_mean = np.pad(rolling_mean, (window-1, 0), mode='edge')
        padded_std = np.pad(rolling_std, (window-1, 0), mode='edge')
        anomalies = np.abs(values - padded_mean) > threshold * padded_std

    indices = np.where(anomalies)[0]
    return [{'index': int(i), 'value': float(values[i]), 'method': method}
            for i in indices]
```

### Alert configuration template
```yaml
# KPI Alert Configuration
kpi_alerts:
  - metric: "DPMO"
    warning_threshold: 1.5x_plan  # 50% above plan
    critical_threshold: 2.0x_plan  # 100% above plan
    min_duration: 2  # consecutive periods
    cooldown_hours: 4
    channels: [dashboard, email]
    escalation: "Quality Manager → Ops Manager → Site Lead"

  - metric: "UPH"
    warning_threshold: -10%_wow  # 10% drop week-over-week
    critical_threshold: -20%_wow
    min_duration: 1
    cooldown_hours: 2
    channels: [dashboard, email, slack]
    escalation: "Shift Lead → Area Manager → Ops Manager"

  - metric: "TRIR"
    warning_threshold: any_increase
    critical_threshold: 2x_trailing_avg
    min_duration: 1
    cooldown_hours: 0  # always alert on safety
    channels: [dashboard, email, slack, pagerduty]
    escalation: "Safety Manager → Site Lead → Regional Safety"
```

### Root cause suggestion engine
```python
def suggest_root_causes(metric_name, anomaly_type, context):
    """Suggest potential root causes based on metric type and anomaly pattern."""
    suggestions = {
        ('volume', 'drop'): [
            "Check upstream demand forecast vs actuals",
            "Verify no system outages or receiving delays",
            "Check staffing levels vs plan",
            "Review weather or external disruptions"
        ],
        ('quality', 'spike'): [
            "Check for new associates or training gaps",
            "Review recent process changes or SOP updates",
            "Inspect equipment calibration and maintenance logs",
            "Analyze by process path — which path is driving the spike?"
        ],
        ('productivity', 'drop'): [
            "Check product mix changes (heavy/bulky vs small)",
            "Review system performance (scanner latency, WMS issues)",
            "Analyze labor mix (new hires vs tenured)",
            "Check for indirect time increases (meetings, training)"
        ],
    }
    return suggestions.get((metric_name, anomaly_type), [
        "Investigate temporal correlation with other metrics",
        "Segment by site/shift/process path",
        "Check for external factors (holidays, weather, events)"
    ])
```

## Anty-wzorce

1. **Alert on every fluctuation**: no minimum duration or cooldown — fix: require persistence, add cooldown periods
2. **Static thresholds on seasonal data**: same threshold year-round — fix: seasonal adjustment or dynamic thresholds
3. **No root cause framework**: detecting anomaly but not investigating — fix: automated root cause checklist per metric type
4. **Ignoring counter-metrics**: celebrating UPH improvement without checking quality — fix: always check related counter-metrics
5. **Over-reliance on ML**: complex models when simple statistics suffice — fix: start with Z-score/IQR, add complexity only if needed
6. **Missing context annotations**: anomaly without noting known events — fix: annotate holidays, deployments, incidents on timeline
7. **Threshold set-and-forget**: never updating thresholds as business changes — fix: quarterly threshold review
8. **Single method detection**: using only one anomaly detection approach — fix: ensemble methods, require 2+ methods to agree
