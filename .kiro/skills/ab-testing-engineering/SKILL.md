---
name: "A/B Testing Engineering"
version: "1.0.0"
description: "Experiment design, statistical significance, sample size, implementation patterns, guardrail metrics"
tags:
  - ab-testing
  - experiments
  - statistical-significance
  - sample-size
  - guardrail-metrics
---

# A/B Testing Engineering

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie eksperymentów A/B (web, mobile, backend)
- Obliczanie sample size i statistical significance
- Implementacja experiment assignment i tracking
- Definiowanie guardrail metrics (metryki ochronne)
- Analiza wyników eksperymentu i podejmowanie decyzji

## Instrukcje

### Experiment Design Checklist
```markdown
1. HYPOTHESIS: "Changing X will improve Y by Z%"
2. PRIMARY METRIC: one metric that defines success (e.g., conversion rate)
3. GUARDRAIL METRICS: metrics that must NOT degrade (e.g., latency, error rate)
4. SAMPLE SIZE: calculated based on MDE, baseline, significance level
5. DURATION: enough time for sample size + full business cycle (min 1 week)
6. SEGMENTS: who is included/excluded (new users, geo, platform)
7. ASSIGNMENT: how users are split (random, hash-based, sticky)
```

### Sample Size Calculation
```python
import math

def sample_size_per_variant(
    baseline_rate: float,    # e.g., 0.05 (5% conversion)
    mde: float,              # minimum detectable effect, e.g., 0.1 (10% relative)
    alpha: float = 0.05,     # significance level (false positive rate)
    power: float = 0.80,     # statistical power (1 - false negative rate)
) -> int:
    """Calculate required sample size per variant for a two-proportion z-test."""
    p1 = baseline_rate
    p2 = baseline_rate * (1 + mde)
    z_alpha = 1.96   # for alpha=0.05 (two-tailed)
    z_beta = 0.84    # for power=0.80
    
    p_avg = (p1 + p2) / 2
    n = ((z_alpha * math.sqrt(2 * p_avg * (1 - p_avg)) +
          z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2) / (p2 - p1) ** 2
    return math.ceil(n)

# Example: 5% baseline conversion, detect 10% relative lift
n = sample_size_per_variant(0.05, 0.10)  # ~31,000 per variant
```

### Experiment Assignment
```typescript
import crypto from 'crypto';

function assignVariant(userId: string, experimentId: string, variants: string[]): string {
  // Deterministic hash-based assignment (sticky — same user always gets same variant)
  const hash = crypto.createHash('md5')
    .update(`${experimentId}:${userId}`)
    .digest('hex');
  const bucket = parseInt(hash.substring(0, 8), 16) % 100;
  
  // 50/50 split for 2 variants
  const variantIndex = Math.floor(bucket / (100 / variants.length));
  return variants[Math.min(variantIndex, variants.length - 1)];
}

// Usage
const variant = assignVariant('user-123', 'checkout-redesign', ['control', 'treatment']);
```

### Guardrail Metrics
```
Primary metric: what you're trying to improve
  e.g., conversion rate, revenue per user

Guardrail metrics: what must NOT get worse
  e.g., page load time, error rate, bounce rate, customer complaints

Decision matrix:
  Primary ↑, Guardrails OK  → SHIP IT
  Primary ↑, Guardrails ↓   → INVESTIGATE (is the trade-off worth it?)
  Primary →, Guardrails OK   → NO SHIP (no benefit)
  Primary ↓, Guardrails OK   → NO SHIP (negative result)
  Primary ↓, Guardrails ↓   → KILL IT immediately
```

### Results Analysis
```python
from scipy import stats

def analyze_experiment(control_conversions, control_total, treatment_conversions, treatment_total):
    control_rate = control_conversions / control_total
    treatment_rate = treatment_conversions / treatment_total
    lift = (treatment_rate - control_rate) / control_rate
    
    # Two-proportion z-test
    stat, p_value = stats.proportions_ztest(
        [treatment_conversions, control_conversions],
        [treatment_total, control_total],
        alternative='two-sided'
    )
    
    significant = p_value < 0.05
    
    return {
        'control_rate': f"{control_rate:.4%}",
        'treatment_rate': f"{treatment_rate:.4%}",
        'relative_lift': f"{lift:.2%}",
        'p_value': f"{p_value:.4f}",
        'significant': significant,
        'recommendation': 'SHIP' if significant and lift > 0 else 'NO SHIP',
    }
```

### Event Tracking
```typescript
// Track experiment exposure (when user sees the variant)
analytics.track('experiment_exposure', {
  experiment_id: 'checkout-redesign',
  variant: 'treatment',
  user_id: userId,
  timestamp: new Date().toISOString(),
});

// Track conversion event
analytics.track('purchase_completed', {
  experiment_id: 'checkout-redesign',
  variant: 'treatment',
  user_id: userId,
  revenue: 99.99,
});
```

## Przykłady

### Example: Experiment lifecycle
```
Week 0: Design experiment, calculate sample size (62K users needed)
Week 1: Deploy with 50/50 split, monitor guardrails daily
Week 2: Check sample size progress (30K reached)
Week 3: Sample size reached, run statistical analysis
Week 4: Results significant (p=0.02, +8% conversion) → SHIP
Week 5: Ramp to 100%, remove experiment code, document learnings
```

## Anty-wzorce

1. **Peeking at results early**: checking significance daily inflates false positives — wait for full sample size
2. **No guardrail metrics**: improving conversion while degrading performance — always monitor guardrails
3. **Too small sample size**: underpowered test can't detect real effects — calculate sample size upfront
4. **Running too long**: novelty effect fades, external factors change — set max duration (4-6 weeks)
5. **Multiple primary metrics**: can't optimize for everything — pick ONE primary metric
6. **Non-sticky assignment**: user sees different variants on different visits — use hash-based sticky assignment
7. **No segmentation analysis**: overall result hides segment differences — check by platform, geo, user type
8. **Shipping insignificant results**: p=0.15 is not significant — don't ship based on "directionally positive"
