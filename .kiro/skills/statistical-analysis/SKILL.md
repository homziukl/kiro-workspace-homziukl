---
name: "Statistical Analysis"
version: "1.0.0"
description: "Analiza statystyczna: hypothesis testing, regression, A/B testing, confidence intervals, Six Sigma"
tags:
  - statistics
  - analysis
  - hypothesis-testing
  - six-sigma
  - corporate
---

# Statistical Analysis

## Kiedy używać
- A/B testing (czy zmiana ma statystycznie istotny efekt)
- Process capability analysis (Six Sigma)
- Regression analysis (co wpływa na wynik)
- Forecasting z confidence intervals
- Quality control (control charts, SPC)
- Sample size planning for experiments
- Causal inference from observational data

## Instrukcje

### Hypothesis Testing Framework
1. H0 (null hypothesis): "Nie ma różnicy" / "Zmiana nie ma efektu"
2. H1 (alternative hypothesis): "Jest różnica" / "Zmiana ma efekt"
3. Wybierz significance level: α = 0.05 (standard), 0.01 (conservative), 0.10 (exploratory)
4. Wybierz test statystyczny (patrz tabela poniżej)
5. Oblicz p-value
6. Jeśli p < α: odrzuć H0 (statystycznie istotne)
7. Oblicz effect size — statistical significance ≠ practical significance
8. Report confidence interval, nie tylko p-value

### Test Selection Guide
| Scenario | Test | Assumptions |
|----------|------|-------------|
| 2 groups, continuous, normal | t-test (independent) | Normal distribution, equal variance |
| 2 groups, continuous, non-normal | Mann-Whitney U | Ordinal or continuous |
| 2 groups, paired | Paired t-test | Normal differences |
| 3+ groups, continuous | ANOVA | Normal, equal variance |
| 3+ groups, non-normal | Kruskal-Wallis | Ordinal or continuous |
| 2 categorical variables | Chi-square | Expected count ≥5 |
| Proportion comparison | Z-test for proportions | n×p ≥ 10 |
| Correlation | Pearson (linear) / Spearman (monotonic) | Depends on type |

### A/B Testing
- **Sample size**: use power analysis before starting
  - MDE (Minimum Detectable Effect): smallest meaningful difference
  - Power: 80% (standard), 90% (conservative)
  - Formula: n ≈ 16σ²/δ² per group (for 80% power, α=0.05)
- **Duration**: min. 1 full business cycle (typically 1-2 weeks)
- **Randomization**: ensure proper random assignment, check for bias
- **Metrics**: primary (conversion) + guardrail (revenue, latency, error rate)
- **Segmentation**: check results per segment (mobile/desktop, new/returning, region)
- **Multiple testing**: Bonferroni correction if testing multiple hypotheses
- **Peeking**: don't check results daily — pre-commit to sample size and duration

### Effect Size Interpretation (Cohen's d)
| d | Interpretation | Example |
|---|---------------|---------|
| 0.2 | Small | Barely noticeable difference |
| 0.5 | Medium | Noticeable, potentially meaningful |
| 0.8 | Large | Obvious, practically significant |

### Six Sigma Metrics
- DPMO (Defects Per Million Opportunities)
- Sigma Level: 1σ=691K DPMO, 2σ=308K, 3σ=66.8K, 4σ=6.2K, 5σ=233, 6σ=3.4
- Cp: process capability = (USL - LSL) / 6σ (potential capability)
- Cpk: min(USL - μ, μ - LSL) / 3σ (actual capability, accounts for centering)
- Target: Cp ≥ 1.33, Cpk ≥ 1.33 (4σ minimum for most processes)

### Control Charts (SPC)
- **X-bar chart**: track process mean over time
- **R chart**: track process range (variability)
- **p chart**: track proportion defective
- **c chart**: track count of defects per unit
- UCL = μ + 3σ, LCL = μ - 3σ (3-sigma limits)
- Out-of-control signals: point beyond limits, 7+ consecutive points on one side, trend of 6+

### Regression Analysis
- **Simple linear**: y = β₀ + β₁x + ε (one predictor)
- **Multiple linear**: y = β₀ + β₁x₁ + β₂x₂ + ... + ε
- **Logistic**: P(y=1) = 1/(1 + e^(-z)) for binary outcomes
- **R²**: proportion of variance explained (>0.7 = good fit for prediction)
- **Adjusted R²**: penalizes for number of predictors
- **Diagnostics**: residuals normality (Q-Q plot), homoscedasticity, multicollinearity (VIF < 5)
- **Interpretation**: β₁ = "for 1 unit increase in x₁, y changes by β₁ units, holding others constant"

### Forecasting Methods
| Method | Best For | Complexity |
|--------|----------|-----------|
| Moving Average | Stable data, no trend | Low |
| Exponential Smoothing | Recent data more important | Low |
| Linear Regression | Clear linear trend | Medium |
| ARIMA | Complex time series | High |
| Prophet (Facebook) | Business time series with seasonality | Medium |

### Confidence Intervals
- 95% CI: "We are 95% confident the true value lies between X and Y"
- CI width = precision of estimate (narrower = more precise)
- Wider CI → need more data or less variability
- Always report CI alongside point estimates

## Przykłady
```python
from scipy import stats
import numpy as np

# A/B test — two independent groups
control = [4.2, 3.8, 4.5, 4.1, 3.9, 4.0, 4.3, 3.7, 4.4, 4.1]
treatment = [4.8, 4.5, 5.1, 4.7, 4.6, 4.9, 5.0, 4.4, 4.8, 4.7]

t_stat, p_value = stats.ttest_ind(control, treatment)
effect_size = (np.mean(treatment) - np.mean(control)) / np.sqrt(
    (np.std(control)**2 + np.std(treatment)**2) / 2
)

print(f"t-statistic: {t_stat:.3f}")
print(f"p-value: {p_value:.4f} {'✅ Significant' if p_value < 0.05 else '❌ Not significant'}")
print(f"Effect size (Cohen's d): {effect_size:.2f}")
print(f"Mean difference: {np.mean(treatment) - np.mean(control):.2f}")
```

```python
# Process Capability (Six Sigma)
data = np.random.normal(loc=50, scale=2, size=1000)
USL, LSL = 56, 44  # specification limits
mean, std = np.mean(data), np.std(data)

Cp = (USL - LSL) / (6 * std)
Cpk = min((USL - mean) / (3 * std), (mean - LSL) / (3 * std))
sigma_level = min((USL - mean) / std, (mean - LSL) / std)

print(f"Cp: {Cp:.2f}, Cpk: {Cpk:.2f}, Sigma Level: {sigma_level:.1f}σ")
```

## Anty-wzorce
- p-hacking: testowanie wielu hipotez aż coś wyjdzie istotne
- Ignorowanie effect size: statystycznie istotne ≠ praktycznie ważne
- A/B test bez wystarczającej sample size (underpowered test)
- Brak control group w eksperymencie
- Correlation ≠ causation — zawsze rozważ confounders
- Peeking at results: sprawdzanie wyników przed osiągnięciem sample size
- Multiple comparisons bez korekcji (Bonferroni, FDR)
- Extrapolation: predicting beyond range of observed data
- Survivorship bias: analyzing only successful cases
- Simpson's paradox: trend reverses when data is aggregated vs segmented
