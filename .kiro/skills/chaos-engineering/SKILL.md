---
name: "Chaos Engineering"
version: "1.0.0"
description: "Failure injection, steady-state hypothesis, blast radius control, Chaos Monkey, Litmus, Gremlin"
tags:
  - chaos
  - resilience
  - testing
  - failure
  - sre
  - reliability
---

# Chaos Engineering

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik chce przetestować odporność systemu na awarie
- Planowanie chaos experiments (game days)
- Konfiguracja narzędzi chaos engineering (Litmus, Gremlin, Chaos Monkey)
- Definiowanie steady-state hypothesis przed eksperymentem
- Analiza wyników eksperymentów i planowanie poprawek

## Instrukcje

### Chaos Engineering Principles
1. **Build a hypothesis around steady state**: define what "normal" looks like (metrics)
2. **Vary real-world events**: simulate realistic failures (network, disk, CPU, dependencies)
3. **Run experiments in production**: staging doesn't catch production-specific issues
4. **Automate experiments**: make them repeatable and part of CI/CD
5. **Minimize blast radius**: start small, expand gradually

### Experiment Design Template
```markdown
## Chaos Experiment: [Name]

### Hypothesis
"When [failure condition], the system will [expected behavior]
and [SLO metric] will remain within [threshold]."

Example: "When the payment service is unavailable for 60 seconds,
the checkout flow will show a retry message and error rate
will stay below 1%."

### Steady State
- Metric: [what to measure] = [current baseline value]
- SLO: [threshold that must not be breached]
- Dashboard: [link to monitoring dashboard]

### Experiment
- Type: [network latency / pod kill / CPU stress / dependency failure]
- Target: [specific service, pod, or infrastructure component]
- Duration: [how long the failure lasts]
- Blast radius: [what's affected — single pod, AZ, region]

### Abort Conditions
Stop the experiment immediately if:
- Error rate exceeds [X]%
- Latency p99 exceeds [X]ms
- Customer-facing impact detected
- On-call engineer requests abort

### Expected Outcome
- [ ] Circuit breaker activates within [X] seconds
- [ ] Retry mechanism handles transient failures
- [ ] Graceful degradation (partial functionality maintained)
- [ ] Alert fires within [X] minutes
- [ ] Auto-recovery within [X] minutes

### Actual Outcome
[Fill after experiment]

### Action Items
[Improvements identified from the experiment]
```

### Common Chaos Experiments
```
1. Pod Kill — kill random pods, verify auto-restart and load balancing
   kubectl delete pod <pod-name> -n production

2. Network Latency — add 500ms latency to service calls
   tc qdisc add dev eth0 root netem delay 500ms

3. CPU Stress — consume CPU to test autoscaling
   stress-ng --cpu 4 --timeout 300s

4. Dependency Failure — block traffic to external service
   iptables -A OUTPUT -d <dependency-ip> -j DROP

5. Disk Fill — fill disk to test graceful handling
   fallocate -l 10G /tmp/fill-disk

6. AZ Failure — simulate availability zone outage
   (drain all nodes in one AZ)
```

### Tools
- **Litmus** (CNCF): Kubernetes-native, ChaosHub with pre-built experiments
- **Gremlin**: SaaS platform, enterprise features, safety controls
- **Chaos Monkey** (Netflix): random instance termination in AWS
- **Toxiproxy** (Shopify): TCP proxy for simulating network conditions
- **chaos-mesh** (PingCAP): Kubernetes chaos with dashboard

### Game Day Planning
```
Before:
- [ ] Define experiments and hypotheses
- [ ] Ensure monitoring and alerting is working
- [ ] Brief all participants on roles and abort conditions
- [ ] Notify stakeholders (not customers)
- [ ] Have rollback plan ready

During:
- [ ] Run experiments one at a time
- [ ] Monitor dashboards in real-time
- [ ] Document observations as they happen
- [ ] Abort if abort conditions are met

After:
- [ ] Review all experiment results
- [ ] Document findings and surprises
- [ ] Create action items for improvements
- [ ] Share learnings with broader team
- [ ] Schedule next game day
```

## Przykłady

### Example: Litmus experiment (pod kill)
```yaml
apiVersion: litmuschaos.io/v1alpha1
kind: ChaosEngine
metadata:
  name: pod-kill-experiment
spec:
  appinfo:
    appns: production
    applabel: app=payment-service
  chaosServiceAccount: litmus-admin
  experiments:
    - name: pod-delete
      spec:
        components:
          env:
            - name: TOTAL_CHAOS_DURATION
              value: '60'
            - name: CHAOS_INTERVAL
              value: '10'
            - name: FORCE
              value: 'true'
```

## Anty-wzorce

1. **Chaos without monitoring**: running experiments without observability — you won't see the impact
2. **No hypothesis**: "let's break stuff and see what happens" — always define expected behavior
3. **Starting in production**: begin in staging, graduate to production with small blast radius
4. **No abort conditions**: experiments must have clear stop criteria
5. **Chaos without buy-in**: surprise chaos experiments cause organizational chaos — communicate first
6. **One-time experiments**: chaos engineering is continuous — automate and repeat regularly
