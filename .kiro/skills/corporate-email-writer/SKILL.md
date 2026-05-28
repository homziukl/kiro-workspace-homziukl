---
name: "Corporate Email Writer"
version: "1.0.0"
description: "Pisanie profesjonalnych emaili korporacyjnych: status updates, escalations, announcements, requests, follow-ups"
tags:
  - email
  - corporate
  - communication
  - writing
---

# Corporate Email Writer

## Kiedy używać
- Status update emails (weekly, project milestones)
- Escalation emails (problem → impact → ask)
- Announcement emails (launches, changes, org updates)
- Request emails (resources, approvals, information)
- Follow-up emails (after meetings, after deadlines)
- Thank you / recognition emails
- Difficult conversations (delays, scope changes, bad news)

## Instrukcje

### Email Structure (BLUF — Bottom Line Up Front)
1. **Subject**: [Action Required/FYI/Decision Needed] — konkretny temat
2. **Opening**: BLUF — co chcesz i dlaczego (1-2 zdania)
3. **Context**: background info (tylko tyle ile potrzebne)
4. **Details**: specifics, data, options
5. **Ask**: jasne next steps, kto co robi, deadline
6. **Closing**: availability, follow-up plan

### Subject Line Patterns
- `[Action Required] Approve Q2 budget by Friday`
- `[FYI] Project X launched successfully — key metrics`
- `[Decision Needed] Choose vendor for analytics platform`
- `[Escalation] Payment processing failures — 3% error rate`
- `[Follow-up] Action items from Monday's architecture review`
- `[Update] Sprint 14 status — on track for milestone`

### Email Templates

#### Status Update
```
Subject: [Update] Project X — Week 12 Status

Hi team,

Project X is on track for Q2 launch. Key updates:
- ✅ Backend API complete (100%)
- 🔄 Frontend integration (75%, on track for W14)
- ⚠️ Performance testing delayed 2 days (mitigation: parallel testing)

Next week focus: Frontend completion + start UAT.
Blockers: None.

Best,
[Name]
```

#### Escalation
```
Subject: [Escalation] Critical: Payment processing failures — 3% error rate

Hi [VP Name],

ISSUE: Payment processing error rate spiked to 3% (normal: <0.1%) at 14:00 UTC.
IMPACT: ~$50K/hour in failed transactions, affecting ~500 customers/hour.
ROOT CAUSE: Database connection pool exhaustion after config change at 13:45.
ASK: Approve emergency rollback of config change. ETA to fix: 30 minutes.

I'm available on Slack/phone for immediate discussion.

[Name]
```

#### Request for Approval
```
Subject: [Decision Needed] Approve additional $30K for Q2 infrastructure

Hi [Manager],

I'm requesting approval for $30K additional infrastructure spend in Q2.

WHY: Current capacity supports 10K RPM; we're projecting 15K RPM by June
based on enterprise customer pipeline (3 signed LOIs).

OPTIONS:
A) $30K now — scale proactively, zero downtime risk
B) $15K now + $15K in May — staged approach, some risk in April
C) Do nothing — risk 2-3 outages in May-June peak

RECOMMENDATION: Option A — the cost of one outage ($50K+ in SLA credits)
exceeds the proactive investment.

Can you approve by Wednesday so we can start provisioning?

Thanks,
[Name]
```

#### Bad News / Delay
```
Subject: [Update] Project X — 2-week delay to milestone 3

Hi [Stakeholder],

I want to flag that milestone 3 for Project X will be delayed by 2 weeks
(new date: April 15 → April 29).

CAUSE: Integration with Partner API revealed undocumented rate limits
requiring architecture changes.

IMPACT: Final launch date unchanged — we're compressing UAT phase
and adding 2 engineers to parallel-track the remaining work.

MITIGATION:
- Architecture redesign complete (done)
- Additional engineers onboarded (starting Monday)
- Daily standups with partner team (scheduled)

I'll provide a detailed recovery plan by Friday.

[Name]
```

#### Follow-up After Meeting
```
Subject: [Follow-up] Action items from Architecture Review — March 15

Hi all,

Thanks for the productive discussion. Here's what we agreed:

DECISIONS:
1. Go with microservices approach for payment module
2. Use PostgreSQL (not DynamoDB) for transaction data

ACTION ITEMS:
- @alice: Draft API contracts by March 20
- @bob: Set up CI/CD pipeline by March 22
- @carol: Security review of proposed architecture by March 25

NEXT MEETING: March 22, 10:00 — review API contracts

Let me know if I missed anything.

[Name]
```

### Tone Guidelines
- Professional but human (nie robotic)
- Concise: max 5 paragraphs, each max 3 sentences
- Action-oriented: every email ends with clear next step
- Data-driven: quantify impact where possible
- Respectful of reader's time: BLUF always
- Empathetic for bad news: acknowledge impact, focus on solution
- Confident but not arrogant: "I recommend" not "You should"

### Email Length Guide
| Type | Max Length | Structure |
|------|-----------|-----------|
| FYI/Update | 5-8 sentences | BLUF + bullets |
| Request | 8-12 sentences | BLUF + context + ask |
| Escalation | 5-8 sentences | Issue + impact + ask |
| Decision | 10-15 sentences | BLUF + options + recommendation |
| Bad news | 10-15 sentences | News + cause + mitigation + plan |

### CC/BCC Rules
- **TO**: people who need to act
- **CC**: people who need to be informed (their manager, stakeholders)
- **BCC**: large distribution lists, external parties who shouldn't see other recipients
- Rule: if someone is CC'd on >3 emails in a thread, move them to TO or remove

## Przykłady
See templates above.

## Anty-wzorce
- Wall of text (>10 sentences without breaks)
- Burying the ask (request at the end of long email)
- Passive voice ("It was decided..." → "We decided...")
- CC everyone (only people who need to act or be informed)
- Reply-all unnecessarily
- No subject line context ([FYI] vs [Action Required])
- Emotional language in escalations (stick to facts and impact)
- Vague deadlines ("soon", "ASAP" → specific date)
- No follow-up plan for unanswered emails (follow up after 48h)
- Sending bad news on Friday afternoon (send early in the week)
