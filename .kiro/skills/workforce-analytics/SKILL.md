---
name: "Workforce Analytics"
version: "1.0.0"
description: "Productivity metrics, utilization rates, skill gap analysis, training ROI, and retention modeling"
tags:
  - workforce-analytics
  - productivity
  - utilization
  - skill-gap
  - training-roi
  - retention
  - hr-analytics
  - people-analytics
---

# Workforce Analytics

## Kiedy używać
Aktywuj ten skill gdy:
- Analizujesz produktywność workforce (UPH, CPU, throughput per associate)
- Obliczasz utilization rates i identyfikujesz capacity gaps
- Przeprowadzasz skill gap analysis dla zespołu lub organizacji
- Mierzysz training ROI i effectiveness
- Budujesz retention model i analizujesz attrition patterns
- Przygotowujesz people analytics dashboard dla leadership review

## Instrukcje

### Productivity Metrics
1. UPH (Units Per Hour): units processed / paid hours — primary productivity metric
2. CPU (Cost Per Unit): total labor cost / units processed — efficiency metric
3. Rate: units per associate per hour — individual productivity
4. Indirect time %: non-productive hours (meetings, training, breaks) / total hours
5. Earned hours: standard time × units produced — compare to actual hours
6. Efficiency %: earned hours / actual hours × 100 — target >95%
7. Segmentation: analyze by tenure, shift, process path, department

### Utilization Rates
1. Utilization %: productive hours / available hours × 100
2. Capacity utilization: actual output / maximum possible output × 100
3. Headcount utilization: filled positions / planned positions × 100
4. Overtime ratio: overtime hours / regular hours — target <10%
5. Absenteeism rate: absent days / scheduled days × 100 — track trend
6. Bench time: available but unassigned hours — minimize through cross-training

### Skill Gap Analysis
1. Skill inventory: map current skills per associate (certified processes, proficiency levels)
2. Required skills: define skills needed per role and process path
3. Gap identification: required - current = gap — prioritize by business impact
4. Cross-training matrix: who can work where — identify single points of failure
5. Skill depth: how many people can perform each critical process — target ≥3 per process
6. Development plan: close gaps through training, hiring, or process simplification
7. Certification tracking: expiration dates, renewal requirements, compliance

### Training ROI
1. Training cost: instructor time + materials + associate time + facility + opportunity cost
2. Productivity lift: compare pre-training vs post-training performance (UPH, quality)
3. Time to proficiency: days/weeks from hire to target performance level
4. Learning curve: plot performance over time — identify when associate reaches standard
5. ROI formula: (Productivity Gain × Duration - Training Cost) / Training Cost × 100
6. Retention impact: trained associates stay longer — factor into ROI calculation
7. Quality impact: training reduces errors — quantify defect reduction

### Retention Modeling
1. Attrition rate: separations / average headcount × 100 — monthly and annualized
2. Voluntary vs involuntary: track separately — different root causes and interventions
3. Tenure analysis: attrition by tenure bucket (0-30 days, 30-90, 90-180, 180-365, 1yr+)
4. Cost of turnover: recruiting + training + productivity loss + overtime to cover — typically 50-200% of annual salary
5. Predictive factors: tenure, shift, commute distance, pay rate, manager, engagement score
6. Survival analysis: Kaplan-Meier curves by cohort — when do people leave?
7. Intervention triggers: identify at-risk associates early — engagement dip, attendance pattern
8. Exit interview analysis: categorize reasons, identify systemic issues

### Workforce Dashboard
1. Headcount: actual vs plan, by department/shift/role
2. Productivity: UPH trend, CPU trend, efficiency %
3. Attendance: absenteeism rate, overtime %, schedule adherence
4. Quality: defect rate by associate tenure bucket
5. Retention: attrition rate trend, voluntary/involuntary split
6. Training: certifications current, skill gaps, time to proficiency
7. Engagement: Connections scores, action item completion

## Przykłady

### Productivity analysis by tenure
```python
import pandas as pd

def analyze_productivity_by_tenure(associates_df):
    """Analyze UPH by tenure bucket to identify training effectiveness."""
    tenure_buckets = [0, 30, 90, 180, 365, float('inf')]
    labels = ['0-30d', '31-90d', '91-180d', '181-365d', '1yr+']

    associates_df['tenure_bucket'] = pd.cut(
        associates_df['tenure_days'],
        bins=tenure_buckets,
        labels=labels,
        right=True
    )

    summary = associates_df.groupby('tenure_bucket').agg(
        headcount=('associate_id', 'count'),
        avg_uph=('uph', 'mean'),
        median_uph=('uph', 'median'),
        avg_quality=('defect_rate', 'mean'),
        attrition_rate=('separated', 'mean')
    ).round(2)

    return summary
```

### Skill gap matrix
```
## Skill Gap Matrix — [Department/Site]

| Process Path    | Required | Certified | Gap | Depth | Risk Level |
|-----------------|----------|-----------|-----|-------|------------|
| Inbound Receive | 50       | 45        | 5   | 3.2   | 🟡 Medium  |
| Pick            | 80       | 72        | 8   | 2.8   | 🟡 Medium  |
| Pack Singles    | 40       | 38        | 2   | 4.1   | 🟢 Low     |
| Pack Multi      | 30       | 18        | 12  | 1.5   | 🔴 High    |
| SLAM            | 20       | 20        | 0   | 3.5   | 🟢 Low     |

**Depth** = certified associates / minimum required (target ≥ 3.0)
**Priority:** Pack Multi — immediate cross-training needed
```

### Training ROI calculation
```python
def calculate_training_roi(
    training_cost,
    pre_training_uph,
    post_training_uph,
    hourly_rate,
    hours_per_week,
    weeks_benefit_duration,
    num_associates
):
    """Calculate ROI of a training program based on productivity improvement."""
    uph_improvement = post_training_uph - pre_training_uph
    weekly_units_gained = uph_improvement * hours_per_week * num_associates
    # Value of additional units (saved labor hours × hourly rate)
    hours_saved_weekly = weekly_units_gained / post_training_uph
    weekly_savings = hours_saved_weekly * hourly_rate
    total_benefit = weekly_savings * weeks_benefit_duration
    roi = (total_benefit - training_cost) / training_cost * 100

    return {
        'training_cost': training_cost,
        'uph_improvement': round(uph_improvement, 1),
        'weekly_savings': round(weekly_savings, 2),
        'total_benefit': round(total_benefit, 2),
        'roi_percent': round(roi, 1),
        'payback_weeks': round(training_cost / weekly_savings, 1) if weekly_savings > 0 else None
    }
```

## Anty-wzorce

1. **Averages without segmentation**: "average UPH is 120" without tenure/shift/path breakdown — fix: always segment by meaningful dimensions
2. **Ignoring indirect time**: measuring only direct productivity — fix: track and optimize indirect time allocation
3. **Training without measurement**: investing in training without pre/post comparison — fix: baseline before, measure after, calculate ROI
4. **Headcount-only planning**: "we need 10 more people" without productivity analysis — fix: analyze utilization and efficiency first
5. **Attrition as single number**: "15% attrition" without voluntary/involuntary and tenure split — fix: segment attrition for targeted interventions
6. **Skill gap snapshot**: one-time assessment without tracking — fix: quarterly skill inventory refresh, track progress
7. **Punitive productivity tracking**: using metrics to punish rather than improve — fix: use data for coaching, identify systemic barriers
8. **Missing cost of turnover**: not quantifying attrition impact — fix: calculate full cost including recruiting, training, productivity ramp
