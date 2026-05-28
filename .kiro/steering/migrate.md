---
trigger: manual
command: "#migrate"
description: "Migration plan generation — risk assessment, steps, rollback, testing, timeline"
globs: []
---

# Migration Planning Workflow

## Activation
User types `#migrate` to generate a structured migration plan.

## Step 1: Migration Scope
Ask the user:
- What are you migrating? (framework, database, cloud, language, architecture)
- From what → to what? (e.g., Express → Fastify, MySQL → PostgreSQL)
- How large is the codebase? (files, services, data volume)
- What is the timeline constraint?

## Step 2: Risk Assessment
For each risk category:
- **Data loss**: backup strategy, verification method
- **Downtime**: acceptable window, zero-downtime requirement
- **Performance**: baseline metrics, regression threshold
- **Compatibility**: breaking changes, API contracts
- **Rollback**: can we go back? How quickly?

## Step 3: Migration Strategy
Recommend approach based on scope:
- Small (< 1 week): direct migration with rollback plan
- Medium (1-4 weeks): strangler fig with feature flags
- Large (> 1 month): parallel run with gradual cutover

## Step 4: Generate Plan
Create phased migration plan:
- Phase 1: Preparation (setup, dual-write, backfill)
- Phase 2: Migration (gradual traffic shift)
- Phase 3: Verification (parallel run, data comparison)
- Phase 4: Cutover (switch traffic, monitor)
- Phase 5: Cleanup (remove old system, update docs)

## Step 5: Rollback Plan
For each phase, define:
- Rollback trigger (error rate, latency, data mismatch)
- Rollback procedure (step-by-step)
- Rollback verification (how to confirm rollback succeeded)
- Communication plan (who to notify)
