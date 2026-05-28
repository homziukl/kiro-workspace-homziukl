---
name: "Migration Patterns"
version: "1.0.0"
description: "Framework migration, DB migration, cloud migration, language migration, monolith→microservices, strangler fig, parallel run, feature flag migration"
tags:
  - migration
  - strangler-fig
  - database-migration
  - cloud-migration
  - monolith-to-microservices
  - parallel-run
---

# Migration Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Migracja framework (React→Next.js, Express→Fastify, Django→FastAPI)
- Migracja bazy danych (MySQL→PostgreSQL, monolith DB→per-service DBs)
- Migracja cloud (on-prem→AWS, AWS→GCP, single→multi-cloud)
- Migracja języka (JavaScript→TypeScript, Python 2→3, Java→Kotlin)
- Monolith→microservices decomposition
- Komenda `#migrate` aktywuje migration planning workflow

## Instrukcje

### Strangler Fig Pattern
```
Phase 1: Identify boundary
  Old System ←── ALL traffic

Phase 2: Build new component alongside old
  Old System ←── most traffic
  New System ←── some traffic (via proxy/router)

Phase 3: Gradually shift traffic
  Old System ←── decreasing traffic
  New System ←── increasing traffic

Phase 4: Complete migration
  New System ←── ALL traffic
  Old System ←── decommission
```

Implementation:
```typescript
// Router/proxy that directs traffic based on migration state
async function routeRequest(req: Request): Promise<Response> {
  const migrationState = await getMigrationState(req.path);
  
  switch (migrationState) {
    case 'old': return forwardToLegacy(req);
    case 'new': return forwardToNew(req);
    case 'parallel': return parallelRun(req);  // both, compare results
    default: return forwardToLegacy(req);       // safe default
  }
}
```

### Parallel Run Pattern
```
Both old and new systems process the same request:
  1. Send request to BOTH systems
  2. Return response from OLD system (safe)
  3. Compare responses asynchronously
  4. Log discrepancies for investigation
  5. When discrepancy rate → 0%, switch to new system

Use for: critical paths where correctness must be verified
```

### Database Migration Strategies
```
1. EXPAND-CONTRACT (zero-downtime schema migration):
   Step 1: EXPAND — add new column/table (backward compatible)
   Step 2: MIGRATE — backfill data, dual-write
   Step 3: CONTRACT — remove old column/table, update reads

2. DUAL-WRITE:
   Write to both old and new DB simultaneously
   Read from old DB (source of truth)
   Verify new DB data matches
   Switch reads to new DB
   Stop writing to old DB

3. CDC (Change Data Capture):
   Old DB → CDC stream (Debezium) → New DB
   Real-time replication without application changes
   Verify consistency, then cut over
```

### Migration Planning Template
```markdown
## Migration Plan — [What] → [What]

### Scope
- What is being migrated?
- What is NOT being migrated (out of scope)?
- How many users/services affected?

### Risk Assessment
| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Data loss | Low | Critical | Backup + parallel run |
| Downtime | Medium | High | Blue-green deployment |
| Performance regression | Medium | Medium | Load testing before cutover |

### Phases
| Phase | Duration | Description | Rollback Plan |
|-------|----------|-------------|---------------|
| 1. Prepare | 2 weeks | Set up new system, dual-write | N/A |
| 2. Migrate | 1 week | Backfill data, verify | Revert to old system |
| 3. Cutover | 1 day | Switch traffic | Feature flag rollback |
| 4. Cleanup | 1 week | Remove old system | N/A |

### Success Criteria
- [ ] Zero data loss verified
- [ ] Performance within 10% of baseline
- [ ] Error rate < 0.1%
- [ ] All integration tests passing
- [ ] Rollback tested and documented
```

### Feature Flag Migration
```typescript
// Use feature flags to control migration per-user/per-endpoint
if (await flags.isEnabled('use-new-payment-service', { userId })) {
  return await newPaymentService.process(order);
} else {
  return await legacyPaymentService.process(order);
}

// Gradual rollout: 1% → 5% → 25% → 50% → 100%
// Monitor error rate at each step
// Instant rollback: set flag to 0%
```

### Monolith → Microservices
```
Step 1: Identify bounded contexts (DDD)
Step 2: Extract shared database into per-service DBs
Step 3: Strangler fig: route one endpoint at a time to new service
Step 4: Replace synchronous calls with async events
Step 5: Repeat for each bounded context

Order of extraction (by risk):
  1. Stateless, read-heavy services (low risk)
  2. New features (no legacy baggage)
  3. High-change-frequency modules (most benefit)
  4. Core business logic (highest risk — last)
```

## Przykłady

### Example: JavaScript → TypeScript migration
```
Phase 1: Setup (1 day)
  - Add tsconfig.json with allowJs: true, strict: false
  - Rename entry point to .ts
  
Phase 2: Gradual conversion (ongoing)
  - Rename .js → .ts one file at a time
  - Add types incrementally (start with `any`, refine later)
  - Fix type errors as they appear

Phase 3: Strictness (after all files converted)
  - Enable strict: true
  - Replace all `any` with proper types
  - Add type-only imports
```

## Anty-wzorce

1. **Big bang migration**: rewrite everything at once → high risk of failure — use strangler fig, migrate incrementally
2. **No rollback plan**: migration fails, can't go back — always have tested rollback procedure
3. **Skipping parallel run**: new system has bugs discovered in production — run both systems, compare results
4. **Migrating data without verification**: data corruption goes unnoticed — verify row counts, checksums, spot checks
5. **No feature flags**: can't control rollout speed — use flags for instant rollback capability
6. **Ignoring performance testing**: new system is slower under load — load test before cutover
7. **Migrating everything at once**: too much scope, too much risk — prioritize by business value and risk
8. **No communication plan**: users surprised by changes — communicate timeline, impact, and support plan
