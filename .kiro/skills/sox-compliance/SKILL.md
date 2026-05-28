---
name: "SOX Compliance"
version: "1.0.0"
description: "SOX IT controls, audit trail, access control docs, change management, evidence collection"
tags:
  - sox
  - compliance
  - audit
  - it-controls
  - sarbanes-oxley
  - evidence-collection
  - change-management
---

# SOX Compliance

## Kiedy używać
Aktywuj ten skill gdy:
- Przygotowujesz IT General Controls (ITGC) dla audytu SOX
- Dokumentujesz access control policies i user access reviews
- Tworzysz change management procedures dla SOX-regulated systems
- Zbierasz evidence (dowody) na potrzeby audytu wewnętrznego lub zewnętrznego
- Projektujesz audit trail i logging requirements
- Oceniasz SOX readiness nowego systemu lub aplikacji
- Przygotowujesz się do rozmowy z audytorem (`#compliance-check`)

## Instrukcje

### SOX IT General Controls (ITGC) Framework
```
┌──────────────────────────────────────────────────┐
│              SOX ITGC Categories                 │
│                                                  │
│  1. Access to Programs & Data (logical access)   │
│  2. Program Changes (change management)          │
│  3. Program Development (SDLC controls)          │
│  4. Computer Operations (job scheduling, backup) │
│                                                  │
│  Each control: Design → Implementation → OE      │
│  (Operating Effectiveness over audit period)      │
└──────────────────────────────────────────────────┘
```

### Access Controls

Key controls to document:
1. **User provisioning**: formal request → manager approval → IT implementation → confirmation
2. **User access reviews (UAR)**: quarterly review of all users with access to SOX-relevant systems
3. **Privileged access**: separate admin accounts, MFA required, session logging
4. **Termination process**: access revoked within 24h of termination, automated if possible
5. **Segregation of Duties (SoD)**: no single person can initiate + approve transactions
6. **Service accounts**: documented owner, password rotation, restricted permissions

```markdown
## User Access Review Template
| User | Role | System | Access Level | Last Login | Manager Approval | Action |
|------|------|--------|-------------|-----------|-----------------|--------|
| jsmith | Developer | ERP | Read/Write | 2024-01-15 | ✅ Approved | Retain |
| jdoe | Former employee | ERP | Admin | 2023-06-01 | ❌ N/A | REVOKE |
```

### Change Management Controls
1. **Change request**: documented ticket with business justification
2. **Impact assessment**: risk analysis, affected systems, rollback plan
3. **Approval chain**: developer ≠ approver ≠ deployer (separation of duties)
4. **Testing evidence**: test plan, test results, sign-off before production
5. **Deployment log**: who deployed, when, what changed, verification
6. **Emergency changes**: post-hoc approval within 48h, documented justification

```
Change Management Flow (SOX-compliant):
Request → Impact Assessment → Dev/Test → QA Sign-off → CAB Approval → Deploy → Verify → Close
   ↓                                                                              ↓
 Ticket ID                                                                   Evidence Package
```

### Evidence Collection
For each control, maintain evidence package:
- **Policy document**: approved policy with version, owner, review date
- **Procedure document**: step-by-step how the control operates
- **Population**: complete list of items subject to the control (all changes, all users, etc.)
- **Sample**: auditor-selected sample for testing (typically 25-40 items per control)
- **Evidence artifacts**: screenshots, logs, approval emails, system reports
- **Exceptions**: documented deviations with remediation and management response

### Audit Trail Requirements
```json
{
  "audit_log_fields": {
    "timestamp": "ISO 8601 with timezone",
    "user_id": "authenticated user performing action",
    "action": "CREATE | READ | UPDATE | DELETE | APPROVE | REJECT",
    "resource": "affected system/record/table",
    "resource_id": "specific record identifier",
    "old_value": "previous state (for updates)",
    "new_value": "new state (for updates)",
    "source_ip": "originating IP address",
    "session_id": "user session identifier",
    "result": "SUCCESS | FAILURE | DENIED"
  },
  "retention": "7 years minimum (SOX requirement)",
  "immutability": "append-only, no modification or deletion",
  "access": "read-only for auditors, no admin delete capability"
}
```

### SOX Readiness Assessment
```markdown
## SOX Readiness Checklist — [System Name]
- [ ] All financially significant transactions logged with full audit trail
- [ ] User access reviews completed quarterly with evidence
- [ ] Privileged access limited and monitored (PAM solution)
- [ ] Change management process enforced with separation of duties
- [ ] Backup and recovery tested quarterly with documented results
- [ ] Incident response procedure documented and tested
- [ ] Third-party SOC 2 reports reviewed for outsourced services
- [ ] Control owner assigned for each ITGC control
- [ ] Evidence repository organized and accessible for auditors
- [ ] Management testing completed before external audit
```

### Control Testing (Management Testing)
1. **Design effectiveness**: does the control address the risk? (walkthrough)
2. **Implementation**: is the control actually in place? (inspect evidence)
3. **Operating effectiveness**: has the control operated consistently? (sample testing)
4. **Frequency**: match testing to control frequency (daily control → test 25+ samples)
5. **Deficiency classification**: deficiency → significant deficiency → material weakness
6. **Remediation**: documented plan with owner, timeline, and verification

## Przykłady

### Example: ITGC Control Matrix
```
| Control ID | Category | Control Description | Frequency | Owner | Evidence |
|-----------|----------|-------------------|-----------|-------|----------|
| AC-01 | Access | New user provisioning requires manager approval | Per event | IT Security | Ticket + approval email |
| AC-02 | Access | Quarterly user access review | Quarterly | App Owner | UAR report + sign-off |
| AC-03 | Access | Terminated user access revoked within 24h | Per event | HR/IT | Termination checklist |
| CM-01 | Change | All changes require CAB approval | Per event | Change Mgr | CAB minutes + ticket |
| CM-02 | Change | Separation of duties: dev ≠ deployer | Per event | Release Mgr | Deployment log |
| CO-01 | Operations | Daily backup completed and verified | Daily | DBA | Backup log report |
| CO-02 | Operations | DR test completed successfully | Annual | IT Director | DR test report |
```

### Example: Evidence package structure
```
/sox-evidence/
  /FY2024/
    /Q1/
      /AC-01-user-provisioning/
        policy-v2.3.pdf
        procedure-v1.5.pdf
        population-all-new-users-Q1.xlsx
        sample-25-users/
          user-001-ticket.pdf
          user-001-approval.png
          ...
      /CM-01-change-approval/
        ...
```

## Anty-wzorce

1. **Retroactive approvals**: approval po fakcie bez emergency change process — auditor red flag
2. **Shared accounts**: generic admin accounts bez individual accountability — fix: named accounts + PAM
3. **Missing population**: nie masz pełnej listy zmian/userów — auditor nie może wybrać sample
4. **Stale access**: users z dostępem po zmianie roli/odejściu — fix: automated deprovisioning + quarterly UAR
5. **No audit trail**: system bez logów lub z edytowalnymi logami — fix: immutable, centralized logging
6. **Control owner vacuum**: nikt nie jest odpowiedzialny za control — fix: assign named owner + backup
7. **Evidence gaps**: brak dowodów za część okresu audytowego — material weakness risk
8. **Over-reliance on manual controls**: manual review zamiast automated enforcement — fix: automate where possible
