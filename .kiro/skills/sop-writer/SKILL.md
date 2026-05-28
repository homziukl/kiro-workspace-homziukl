---
name: "SOP Writer"
version: "1.0.0"
description: "Standard Operating Procedures: step-by-step instructions, decision trees, checklists, version control, approval workflow, training materials"
tags:
  - sop
  - procedures
  - operations
  - corporate
  - compliance
---

# SOP Writer

## Kiedy używać
- Dokumentowanie powtarzalnych procesów operacyjnych
- Onboarding procedures dla nowych pracowników
- Compliance-required documentation (ISO, SOC2, FDA)
- Incident response procedures
- Maintenance and operational checklists
- Training materials creation
- Process standardization across teams/locations

## Instrukcje

### SOP Document Structure
```markdown
# SOP-[NNN]: [Procedure Title]
Version: [N.N] | Effective Date: [Date]
Author: [Name] | Approved by: [Name, Role]
Review Date: [Next review date]
Classification: [Public/Internal/Confidential]

## 1. Purpose
[Why this SOP exists — 1-2 sentences]

## 2. Scope
[Who this applies to, what processes/systems it covers]

## 3. Definitions
| Term | Definition |
|------|-----------|
| [Term 1] | [Clear definition] |

## 4. Responsibilities
| Role | Responsibility |
|------|---------------|
| [Role 1] | [What they do in this process] |

## 5. Prerequisites
- [ ] [Access/permission needed]
- [ ] [Tool/system available]
- [ ] [Training completed]

## 6. Procedure
### Step 1: [Action Name]
[Detailed instruction]
- Expected result: [What should happen]
- If error: [What to do]

### Step 2: [Action Name]
[Detailed instruction]

### Step 3: Verification
[How to confirm procedure was successful]

## 7. Decision Tree
[For procedures with conditional paths]

## 8. Troubleshooting
| Problem | Possible Cause | Solution |
|---------|---------------|----------|
| [Problem 1] | [Cause] | [Fix] |

## 9. References
- [Related SOP links]
- [External standards]

## 10. Revision History
| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | [Date] | [Name] | Initial release |
| 1.1 | [Date] | [Name] | Updated step 3 |
```

### Writing Guidelines for SOPs
- **Imperative mood**: "Click the button" not "The button should be clicked"
- **One action per step**: don't combine multiple actions
- **Numbered steps**: always use sequential numbering
- **Visual aids**: include screenshots, diagrams where helpful
- **Expected results**: after each step, state what should happen
- **Error handling**: for each step, what if it fails?
- **Specific**: "Enter 192.168.1.1" not "Enter the IP address"
- **Testable**: someone unfamiliar should be able to follow and succeed

### Decision Tree Format
```
Start: [Trigger condition]
│
├── Is [condition A]?
│   ├── YES → [Action 1] → Go to Step X
│   └── NO ↓
│
├── Is [condition B]?
│   ├── YES → [Action 2] → Go to Step Y
│   └── NO ↓
│
└── Default → [Escalate to supervisor]
```

```mermaid
graph TD
    A[Start: Alert Received] --> B{Severity?}
    B -->|Critical| C[Page on-call immediately]
    B -->|High| D[Notify team lead within 1h]
    B -->|Medium| E[Create ticket, next business day]
    B -->|Low| F[Add to backlog]
    C --> G[Start incident response SOP-042]
    D --> H[Assess and assign]
```

### Checklist Format
```markdown
## Pre-Deployment Checklist — SOP-015

Date: _______ | Operator: _______ | Reviewer: _______

### Pre-Checks
- [ ] All tests passed in staging
- [ ] Database backup completed at: _______
- [ ] Rollback procedure reviewed
- [ ] On-call engineer confirmed: _______

### Deployment
- [ ] Step 1: Deploy database migration
  - Migration name: _______
  - Completed at: _______
- [ ] Step 2: Deploy application
  - Version: _______
  - Completed at: _______
- [ ] Step 3: Smoke test
  - All endpoints responding: Yes / No
  - Error rate normal: Yes / No

### Post-Deployment
- [ ] Monitor for 30 minutes
- [ ] Confirm metrics normal
- [ ] Update deployment log
- [ ] Notify stakeholders

Signature: _______ Date: _______
```

### SOP Lifecycle Management
1. **Draft**: author writes initial version
2. **Review**: subject matter experts review for accuracy
3. **Approve**: manager/compliance officer approves
4. **Publish**: distribute to relevant teams, add to SOP registry
5. **Train**: ensure all affected personnel are trained
6. **Execute**: follow SOP in operations
7. **Review**: scheduled review (annually or after incidents)
8. **Revise**: update based on feedback, incidents, process changes
9. **Retire**: archive when process is discontinued

### SOP Registry
| SOP ID | Title | Version | Owner | Review Date | Status |
|--------|-------|---------|-------|-------------|--------|
| SOP-001 | Incident Response | 3.2 | @ops | 2026-06-01 | Active |
| SOP-002 | Deployment | 2.1 | @devops | 2026-03-15 | Active |
| SOP-003 | Data Backup | 1.5 | @dba | 2026-04-01 | Under Review |

### Training Materials from SOPs
- **Quick Reference Card**: 1-page summary of key steps (laminated, at workstation)
- **Video walkthrough**: screen recording of procedure execution
- **Quiz**: 5-10 questions to verify understanding
- **Hands-on exercise**: supervised practice in test environment
- **Certification**: formal sign-off that person can execute independently

## Przykłady
See templates above.

## Anty-wzorce
- SOP too long (>10 pages — break into sub-procedures)
- Vague instructions ("configure the system appropriately")
- No version control (which version is current?)
- No review date (SOPs become stale)
- Written by someone who doesn't do the work (inaccurate)
- No error handling (what if step 3 fails?)
- No training plan (SOP exists but nobody knows about it)
- Overly complex for simple tasks (1-page checklist > 10-page SOP)
- No decision tree for conditional processes (ambiguity)
- Missing screenshots for UI-based procedures
