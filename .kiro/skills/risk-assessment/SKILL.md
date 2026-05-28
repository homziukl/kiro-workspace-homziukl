---
name: "Risk Assessment"
version: "1.0.0"
description: "Ocena ryzyka: risk matrix, mitigation strategies, risk register, FMEA, Monte Carlo simulation, decision trees"
tags:
  - risk
  - assessment
  - corporate
  - fmea
  - decision
---

# Risk Assessment

## Kiedy używać
- Project risk assessment przed rozpoczęciem projektu
- Operational risk analysis dla procesów produkcyjnych
- Technology risk evaluation (vendor, architecture, security)
- Business continuity planning
- Change management risk assessment
- Investment/launch decision support
- Compliance risk mapping (SOC2, GDPR, ISO)

## Instrukcje

### Risk Assessment Framework

#### 1. Risk Identification
- **Brainstorming**: zespołowe sesje identyfikacji ryzyk
- **Checklist**: przegląd typowych kategorii ryzyk
- **Historical**: analiza past incidents i lessons learned
- **PESTLE**: Political, Economic, Social, Technological, Legal, Environmental
- **Categories**: Technical, Operational, Financial, Legal, Reputational, Strategic

#### 2. Risk Matrix (Probability × Impact)
```
Impact →    Negligible  Minor    Moderate   Major    Critical
            (1)         (2)      (3)        (4)      (5)
Probability
Almost      
Certain (5)  5-Med      10-High  15-High   20-Crit  25-Crit
Likely (4)   4-Low      8-Med    12-High   16-Crit  20-Crit
Possible (3) 3-Low      6-Med    9-Med     12-High  15-High
Unlikely (2) 2-Low      4-Low    6-Med     8-Med    10-High
Rare (1)     1-Low      2-Low    3-Low     4-Low    5-Med
```

Risk Score = Probability × Impact
- 1-4: Low (accept/monitor)
- 5-9: Medium (mitigate)
- 10-15: High (mitigate urgently)
- 16-25: Critical (immediate action required)

#### 3. Risk Register
| ID | Risk | Category | Prob | Impact | Score | Mitigation | Owner | Status |
|----|------|----------|------|--------|-------|-----------|-------|--------|
| R1 | Vendor lock-in | Technical | 3 | 4 | 12-High | Multi-cloud strategy | @cto | Open |
| R2 | Key person dependency | Operational | 4 | 3 | 12-High | Cross-training plan | @mgr | In Progress |
| R3 | Data breach | Security | 2 | 5 | 10-High | Encryption + audit | @ciso | Open |
| R4 | Budget overrun | Financial | 3 | 3 | 9-Med | Monthly tracking | @pm | Monitoring |

#### 4. FMEA (Failure Mode and Effects Analysis)
| Component | Failure Mode | Effect | Severity (1-10) | Occurrence (1-10) | Detection (1-10) | RPN | Action |
|-----------|-------------|--------|-----------------|-------------------|------------------|-----|--------|
| Database | Connection pool exhaustion | Service outage | 9 | 3 | 5 | 135 | Auto-scaling + alerts |
| Auth | Token expiry not handled | User lockout | 6 | 4 | 3 | 72 | Refresh token rotation |
| API | Rate limit exceeded | Degraded service | 5 | 6 | 2 | 60 | Backoff + queue |

RPN (Risk Priority Number) = Severity × Occurrence × Detection
- RPN > 100: High priority, immediate action
- RPN 50-100: Medium priority, plan mitigation
- RPN < 50: Low priority, monitor

#### 5. Decision Trees
```
Launch new feature?
├── Yes (60% confidence)
│   ├── Success (70%): +$500K revenue
│   │   Expected: 0.7 × $500K = $350K
│   └── Failure (30%): -$100K cost
│       Expected: 0.3 × (-$100K) = -$30K
│   Net Expected Value: $350K - $30K = $320K
└── No (40% confidence)
    └── Status quo: $0
    
Decision: Launch (EV = $320K × 0.6 = $192K > $0)
```

#### 6. Monte Carlo Simulation Approach
```python
import numpy as np

# Project duration estimation
n_simulations = 10000
results = []

for _ in range(n_simulations):
    task_a = np.random.triangular(5, 7, 12)   # min, most likely, max days
    task_b = np.random.triangular(3, 5, 10)
    task_c = np.random.triangular(8, 10, 20)
    total = task_a + task_b + task_c
    results.append(total)

p50 = np.percentile(results, 50)
p80 = np.percentile(results, 80)
p95 = np.percentile(results, 95)
print(f"P50: {p50:.0f} days, P80: {p80:.0f} days, P95: {p95:.0f} days")
# Use P80 for planning, P95 for worst-case commitments
```

### Risk Response Strategies
- **Avoid**: eliminate the risk by changing approach
- **Mitigate**: reduce probability or impact
- **Transfer**: shift risk to third party (insurance, outsourcing)
- **Accept**: acknowledge and monitor (for low-score risks)
- **Exploit**: for positive risks (opportunities), maximize probability

### Risk Monitoring
- Review risk register weekly/monthly (depending on project phase)
- Update probability and impact as new information emerges
- Track mitigation action progress
- Escalate risks that cross threshold (e.g., Medium → High)
- Close risks that are no longer relevant
- Add new risks as they are identified

### Risk Communication
- **Executive**: top 5 risks with mitigation status, budget impact
- **Team**: full risk register, action items, escalation paths
- **Stakeholders**: risks relevant to their area, what they need to do
- Use traffic lights: 🟢 mitigated, 🟡 in progress, 🔴 unmitigated

## Przykłady
See Risk Register and FMEA tables above.

## Anty-wzorce
- Risk register created once and never updated (stale risks)
- All risks rated "Medium" (lack of differentiation)
- No owner assigned to risks (accountability gap)
- Mitigation without timeline (when will it be done?)
- Ignoring low-probability, high-impact risks (black swans)
- Risk assessment as checkbox exercise (no real analysis)
- Confusing risk with issue (risk = might happen, issue = already happened)
- No escalation path for critical risks
