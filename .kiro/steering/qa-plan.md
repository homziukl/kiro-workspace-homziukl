---
trigger: manual
command: "#qa-plan"
description: "Comprehensive test strategy generation — guided walkthrough for building a complete QA plan"
globs: []
---

# QA Plan — Comprehensive Test Strategy

## Activation
User types `#qa-plan` to generate a comprehensive test strategy for their project.

## Step 1: Project Context
Ask the user:
- What type of project? (web app, API, microservices, mobile, library)
- What tech stack? (language, framework, database, infrastructure)
- What's the team size and QA maturity? (no tests, basic, advanced)
- What's the deployment model? (monolith, microservices, serverless)
- Any compliance requirements? (SOC2, HIPAA, PCI-DSS)

## Step 2: Risk Assessment
Guide through risk-based prioritization:
- Identify critical business flows (payment, auth, data processing)
- Score each feature: Probability of Failure × Business Impact
- Classify: Critical / High / Medium / Low risk
- Map testing depth to risk level

## Step 3: Test Pyramid Design
Based on architecture, define the pyramid:
- Unit tests: target coverage %, frameworks, what to test
- Integration tests: scope, test containers, API testing
- E2E tests: critical user journeys, framework (Playwright/Cypress)
- Contract tests: if microservices — Pact or Spring Cloud Contract
- Visual regression: if UI-heavy — Percy, Chromatic, or BackstopJS
- Load tests: if high-traffic — k6, Locust, or JMeter
- Security tests: SAST, DAST, dependency scanning

## Step 4: Quality Gates
Define pipeline gates for each stage:
- Build: lint, type-check, compilation
- Test: coverage threshold, all tests pass, mutation score (critical modules)
- Security: no critical/high vulnerabilities
- Performance: response time baselines, no regression
- Deploy: manual approval for production

## Step 5: Test Data Strategy
Choose approach per environment:
- Local: factories + in-memory DB (fast, isolated)
- CI: factories + test containers (realistic, disposable)
- Staging: anonymized production snapshots (realistic data volume)
- Define data seeding, cleanup, and isolation patterns

## Step 6: Environment Strategy
Map environments to purposes:
- Local → developer testing (unit + integration)
- CI → automated pipeline (full pyramid minus load)
- Staging → pre-production (E2E, load, security)
- Production → smoke tests + monitoring only

## Step 7: Flaky Test Policy
Define management approach:
- Detection: track pass rate over last 30 runs
- Quarantine: move to separate suite, don't block pipeline
- Fix SLA: resolve within 1 sprint or delete
- Prevention: no shared state, no timing dependencies, deterministic data

## Step 8: Generate QA Plan Document
Assemble the complete test strategy:

```markdown
# Test Strategy — [Project Name]

## 1. Overview
- Project type, stack, team, deployment model

## 2. Risk Assessment
- Risk matrix with features scored by probability × impact

## 3. Test Pyramid
- Layer definitions with coverage targets and frameworks

## 4. Quality Gates
- Pipeline stage gates with pass/fail criteria

## 5. Test Data
- Strategy per environment

## 6. Environments
- Environment matrix with purpose and data source

## 7. Tools
- Framework choices with rationale

## 8. Metrics
- Coverage, mutation score, flaky rate, test execution time

## 9. Definition of Done
- QA checklist for every PR/story
```

## Step 9: Review Checklist
- [ ] All critical flows have E2E coverage
- [ ] Test pyramid proportions are healthy (60/30/10)
- [ ] Quality gates defined and enforced in CI
- [ ] Test data strategy avoids shared mutable state
- [ ] Flaky test policy documented
- [ ] Performance baselines established
- [ ] Security scanning integrated
- [ ] Metrics tracked and visible to team
