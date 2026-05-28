---
trigger: manual
command: "#tech-debt"
description: "Codebase scan for technical debt with prioritized remediation plan"
globs: []
---

# Technical Debt Scan Workflow

## Activation
User types `#tech-debt` to scan codebase for technical debt.

## Step 1: Scope
Ask the user:
- Which project/repository?
- Which language(s)?
- Any known pain points?
- Priority: security, performance, maintainability, or all?

## Step 2: Automated Scan
Run applicable checks:
- Linter warnings and errors count
- Test coverage percentage
- Outdated dependencies (major versions behind)
- TODO/FIXME/HACK comment count
- Cyclomatic complexity hotspots
- Circular dependencies
- Dead code detection
- Security vulnerabilities (npm audit, pip-audit)

## Step 3: Manual Assessment
Guide through qualitative review:
- Architecture: coupling, cohesion, clear boundaries?
- Error handling: consistent, comprehensive?
- Logging/monitoring: sufficient observability?
- Documentation: README, API docs, architecture docs current?
- Testing: unit, integration, E2E coverage adequate?

## Step 4: Prioritize
Score each debt item:
- Impact (1-5): how much does it slow development or risk outages?
- Frequency (1-5): how often is it encountered?
- Effort (1-5): how much work to fix?
- Priority = (Impact × Frequency) / Effort

## Step 5: Generate Report
Create prioritized debt register:
- Critical items (fix this sprint)
- High priority (fix this quarter)
- Medium priority (plan for next quarter)
- Low priority (boy scout rule)
- Recommended allocation: 20% of sprint capacity for debt
