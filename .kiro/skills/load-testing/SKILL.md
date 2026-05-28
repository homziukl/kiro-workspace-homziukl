---
name: "Load Testing"
version: "1.0.0"
description: "k6, Locust, JMeter, scenario design, performance baselines, bottleneck identification"
tags:
  - load-testing
  - k6
  - locust
  - jmeter
  - performance
  - stress-testing
  - benchmarking
---

# Load Testing

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie scenariuszy obciążeniowych (load, stress, spike, soak)
- Konfiguracja k6, Locust lub JMeter
- Ustalanie performance baselines i SLO
- Identyfikacja bottleneck'ów pod obciążeniem
- Testowanie skalowalności przed launch'em lub migracją
- Analiza wyników i raportowanie (p50, p95, p99, error rate)
- Komenda `#qa-plan` aktywuje ten skill w kontekście strategii testowania

## Instrukcje

### Test Types
| Type | Goal | Pattern |
|------|------|---------|
| Load | Verify system handles expected traffic | Ramp to target VUs, hold steady |
| Stress | Find breaking point | Ramp beyond expected load until failure |
| Spike | Test sudden traffic bursts | Jump to high VUs instantly, then drop |
| Soak | Detect memory leaks, degradation | Moderate load for extended period (hours) |
| Breakpoint | Find max capacity | Gradually increase until SLO breach |

### k6 (JavaScript, developer-friendly)
```bash
# Install
brew install k6  # macOS
# or: docker run --rm -i grafana/k6 run - <script.js
```

```javascript
// load-test.js — basic load test
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '2m', target: 50 },   // ramp up to 50 VUs
    { duration: '5m', target: 50 },   // hold at 50 VUs
    { duration: '2m', target: 100 },  // ramp to 100 VUs
    { duration: '5m', target: 100 },  // hold at 100 VUs
    { duration: '2m', target: 0 },    // ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<500', 'p(99)<1000'],  // 95th < 500ms
    http_req_failed: ['rate<0.01'],                    // <1% errors
    http_reqs: ['rate>100'],                           // >100 RPS
  },
};

export default function () {
  const res = http.get('https://api.example.com/products');
  check(res, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
    'body has products': (r) => JSON.parse(r.body).length > 0,
  });
  sleep(1);  // think time between requests
}
```

```javascript
// k6 — stress test with spike
export const options = {
  scenarios: {
    spike: {
      executor: 'ramping-arrival-rate',
      startRate: 10,
      timeUnit: '1s',
      preAllocatedVUs: 500,
      stages: [
        { duration: '1m', target: 10 },   // warm up
        { duration: '10s', target: 500 },  // spike!
        { duration: '2m', target: 500 },   // hold spike
        { duration: '10s', target: 10 },   // recover
        { duration: '2m', target: 10 },    // verify recovery
      ],
    },
  },
};
```

### Locust (Python, distributed)
```python
# locustfile.py
from locust import HttpUser, task, between

class WebUser(HttpUser):
    wait_time = between(1, 3)  # think time 1-3 seconds

    @task(3)  # weight: 3x more likely than other tasks
    def browse_products(self):
        self.client.get("/products", name="/products")

    @task(1)
    def view_product(self):
        product_id = random.randint(1, 100)
        self.client.get(f"/products/{product_id}", name="/products/[id]")

    @task(1)
    def place_order(self):
        self.client.post("/orders", json={
            "product_id": 42, "quantity": 1
        }, name="/orders")

    def on_start(self):
        # Login once per user
        self.client.post("/login", json={"user": "test", "pass": "test"})
```

```bash
locust -f locustfile.py --host=https://api.example.com
# Web UI at http://localhost:8089 — set users and spawn rate
# Headless: locust --headless -u 100 -r 10 --run-time 5m
```

### Key Metrics to Track
```
Response Time:  p50 (median), p95, p99, max
Throughput:     requests/second (RPS)
Error Rate:     % of failed requests
Concurrency:    virtual users (VUs) active
Saturation:     CPU, memory, DB connections, thread pool
```

### Performance Baselines
Establish baselines BEFORE changes, then compare:
```javascript
// k6 thresholds as baselines
thresholds: {
  'http_req_duration{name:GET /products}': ['p(95)<200'],
  'http_req_duration{name:POST /orders}': ['p(95)<500'],
  'http_req_failed': ['rate<0.005'],  // <0.5% error rate
}
```

### Bottleneck Identification
When performance degrades under load, check in order:
1. **Application**: CPU-bound? Thread pool exhausted? Memory leak?
2. **Database**: Slow queries? Connection pool full? Lock contention?
3. **Network**: Bandwidth saturated? DNS resolution slow?
4. **Infrastructure**: Pod limits? Node capacity? Disk I/O?

### CI/CD Integration
```yaml
# GitHub Actions — performance gate
- name: Run load test
  run: k6 run --out json=results.json load-test.js
- name: Check thresholds
  run: |
    if k6 run --quiet load-test.js; then
      echo "Performance OK"
    else
      echo "Performance regression detected"
      exit 1
    fi
```

## Przykłady

### Example: E-commerce load test scenario
```javascript
// Realistic user journey with weighted scenarios
export const options = {
  scenarios: {
    browsers: {
      executor: 'constant-vus', vus: 80, duration: '10m',
      exec: 'browseProducts',  // 80% of traffic
    },
    buyers: {
      executor: 'constant-vus', vus: 15, duration: '10m',
      exec: 'purchaseFlow',    // 15% of traffic
    },
    admins: {
      executor: 'constant-vus', vus: 5, duration: '10m',
      exec: 'adminDashboard',  // 5% of traffic
    },
  },
};
```

### Example: Soak test for memory leak detection
```javascript
export const options = {
  stages: [
    { duration: '5m', target: 50 },
    { duration: '4h', target: 50 },  // hold for 4 hours
    { duration: '5m', target: 0 },
  ],
};
// Monitor: response time should stay flat. If p95 creeps up → memory leak.
```

### Example: Database connection pool saturation
Under 200 VUs, response time jumps from 50ms to 5000ms.
Root cause: connection pool max=20, each request holds connection for 50ms.
Fix: increase pool to 50, add connection timeout, optimize slow queries.

## Anty-wzorce

1. **Testing from same network as server**: test from external location to include real network latency
2. **No think time**: real users pause between actions — `sleep(1-3s)` between requests
3. **Hardcoded test data**: all VUs hitting same product ID creates unrealistic cache hits — randomize
4. **Ignoring ramp-up**: jumping to 1000 VUs instantly overwhelms connection pools — ramp gradually
5. **Testing only happy path**: include error scenarios (404, 500, timeouts) in load tests
6. **No baseline comparison**: absolute numbers mean nothing — compare against established baselines
7. **Running against production without warning**: load tests can cause outages — use staging or coordinate
8. **Ignoring p99**: average response time hides tail latency — always check p95 and p99
