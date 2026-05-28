---
trigger: manual
command: "#perf-audit"
description: "Comprehensive performance audit — frontend, backend, database optimization"
globs: []
---

# Performance Audit Workflow

## Activation
User types `#perf-audit` to run a comprehensive performance audit.

## Step 1: Scope
Ask the user:
- What type of application? (web app, API, mobile, full-stack)
- Which layer to focus on? (frontend, backend, database, all)
- Any known performance issues?
- Current baseline metrics (if available)?

## Step 2: Frontend Audit
If applicable:
- Core Web Vitals: LCP, FID/INP, CLS
- Bundle size analysis (webpack-bundle-analyzer, source-map-explorer)
- Image optimization (format, compression, lazy loading)
- JavaScript execution time (long tasks)
- Network waterfall (critical path, render-blocking resources)
- Caching headers (Cache-Control, ETag)

## Step 3: Backend Audit
If applicable:
- Response time percentiles (p50, p95, p99)
- Throughput (requests/second)
- Error rate under load
- Memory usage and leaks
- Connection pooling (DB, HTTP clients)
- N+1 query detection
- Caching effectiveness (hit ratio)

## Step 4: Database Audit
If applicable:
- Slow query log analysis (queries > 100ms)
- Missing indexes (EXPLAIN ANALYZE)
- Table sizes and bloat
- Connection pool utilization
- Query patterns (N+1, full table scans)
- Replication lag (if applicable)

## Step 5: Generate Report
Create performance audit report:
- Executive summary with key findings
- Current baseline metrics
- Critical issues (fix immediately)
- Optimization opportunities (prioritized by impact)
- Recommended architecture changes
- Before/after targets for each optimization
- Action items with estimated effort
