---
trigger: manual
command: "#compliance-check"
description: "Compliance assessment per framework — SOX, ISO 27001, GDPR, SOC 2, PCI-DSS"
globs: []
---

# Compliance Check

## Activation
User types `#compliance-check` to run a structured compliance assessment.

## Step 1: Framework Selection
Ask the user which compliance framework to assess:
1. **SOX** — Sarbanes-Oxley IT General Controls
2. **ISO 27001** — Information Security Management System
3. **GDPR** — General Data Protection Regulation
4. **SOC 2** — Service Organization Controls (Trust Services Criteria)
5. **PCI-DSS** — Payment Card Industry Data Security Standard
6. **Multiple** — cross-framework assessment

## Step 2: Scope Definition
For the selected framework:
- Which systems/applications are in scope?
- Which business processes are covered?
- Which teams/departments are involved?
- What is the assessment purpose? (certification, internal audit, gap analysis, pre-audit)
- What is the timeline? (audit date, certification deadline)

## Step 3: Control Assessment
For each control area in the selected framework:
- **Control exists?** (Yes / No / Partial)
- **Evidence available?** (documented, tested, gaps)
- **Operating effectively?** (consistent operation over audit period)
- **Owner assigned?** (named individual responsible)

Generate framework-specific checklist:
- SOX → ITGC controls (access, change, operations, development)
- ISO 27001 → Clauses 4-10 + Annex A controls
- GDPR → Articles 5-49 (processing principles, rights, transfers)
- SOC 2 → Trust Services Criteria (security, availability, processing integrity, confidentiality, privacy)
- PCI-DSS → 12 requirements across 6 goals

## Step 4: Gap Analysis
For each gap identified:
- **Gap description**: what is missing or insufficient?
- **Risk level**: Critical / High / Medium / Low
- **Remediation**: specific action to close the gap
- **Effort**: estimated time and resources
- **Owner**: who will fix it?
- **Deadline**: when must it be resolved?

## Step 5: Generate Report
Assemble compliance assessment report:
- Executive summary (overall readiness score)
- Framework-specific findings table
- Gap analysis with prioritized remediation plan
- Evidence inventory (what exists, what's missing)
- Timeline to audit readiness
- Resource requirements for remediation

## Step 6: Remediation Tracking
Set up tracking for gap closure:
- Weekly status updates on critical/high gaps
- Evidence collection checklist per control
- Pre-audit dry run recommendation
- Escalation triggers for at-risk items
