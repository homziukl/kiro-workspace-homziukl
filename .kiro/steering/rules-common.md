---
inclusion: always
description: "Core rules: immutability, file organization, error handling, holistic integration"
---

# Core Rules

## Code Principles
- Immutability: create new objects, never mutate existing
- Small files: 200-400 lines typical, 800 max, organize by feature/domain
- Error handling: handle explicitly at every level, never swallow silently
- Input validation: validate at boundaries (Zod/Pydantic/Joi), fail fast, never trust external data

## Agent Delegation
When task matches a specialist domain, delegate to the appropriate agent:
planner (planning), architect (design), tdd-guide (testing), code-reviewer (quality), security-reviewer (security), build-error-resolver (build errors), refactor-cleaner (cleanup), doc-updater (docs), database-reviewer (DB), devops-engineer (DevOps), e2e-runner (E2E), go-reviewer (Go), go-build-resolver (Go build), python-reviewer (Python), ml-engineer (AI/ML), ai-architect (AI architecture), operations-analyst (FC operations), amazon-leadership-advisor (Amazon management L4-L8+), rust-reviewer (Rust), frontend-specialist (frontend/UX), sre-engineer (SRE/infrastructure), legal-advisor (legal/compliance), financial-analyst (finance/budgeting), project-manager (project management), kaizen-specialist (Lean/Kaizen/Six Sigma), guided-mentor (step-by-step mentoring), innovator (rapid prototyping/MVP/hackathon/invention/creator)

## Holistic Integration Protocol
When adding ANY new component to the ecosystem:
1. Update `skill-activation-map.md` with file pattern → skill mapping
2. Update `index.md` with new entry
3. Ensure new skill has complete SKILL.md (name, version, description, tags, 4 sections)
4. Connect to relevant agents if applicable
5. Log in `knowledge/lessons.md`
