---
name: "Crisis Management"
version: "1.0.0"
description: "Crisis identification, war room, communication templates, stakeholder notification, post-crisis review"
tags:
  - crisis
  - war-room
  - incident
  - communication
  - stakeholder-notification
  - post-crisis
  - business-impact
---

# Crisis Management

## Kiedy używać
Aktywuj ten skill gdy:
- Identyfikujesz i klasyfikujesz kryzys biznesowy
- Uruchamiasz war room i crisis response team
- Komunikujesz kryzys do stakeholderów (internal + external)
- Zarządzasz eskalacją i decision-making pod presją
- Prowadzisz post-crisis review i lessons learned
- Aktywujesz crisis mode (`#crisis`)

## Instrukcje

### Crisis Classification
```
┌──────────────────────────────────────────────┐
│         Crisis Severity Levels               │
│                                              │
│  SEV-1 (Critical): business-threatening      │
│    Revenue loss, data breach, safety risk     │
│    Response: immediate, CEO involved          │
│                                              │
│  SEV-2 (Major): significant business impact  │
│    Major service outage, PR incident          │
│    Response: within 1 hour, VP involved       │
│                                              │
│  SEV-3 (Moderate): contained impact          │
│    Partial outage, customer escalation        │
│    Response: within 4 hours, Director level   │
│                                              │
│  SEV-4 (Minor): limited impact               │
│    Minor issue, internal process failure      │
│    Response: next business day                │
└──────────────────────────────────────────────┘
```

### War Room Protocol
1. **Activate**: crisis commander declares war room, sends bridge link
2. **Assemble**: required roles join within 15 minutes (SEV-1) or 1 hour (SEV-2)
3. **Assess**: what happened, what's the impact, what's the blast radius
4. **Act**: immediate containment actions, assign owners
5. **Communicate**: stakeholder updates every 30 min (SEV-1) or 2 hours (SEV-2)
6. **Resolve**: implement fix, verify resolution, stand down war room
7. **Review**: post-crisis review within 48 hours

War room roles:
- **Crisis Commander**: owns the crisis, makes decisions, coordinates
- **Technical Lead**: drives investigation and resolution
- **Communications Lead**: drafts and sends all stakeholder updates
- **Scribe**: documents timeline, decisions, actions in real-time
- **Subject Matter Experts**: called in as needed

### Crisis Communication Templates

```markdown
## Internal Update (every 30 min for SEV-1)
🔴 CRISIS UPDATE — [Title] — [Timestamp]
Severity: SEV-[X] | Commander: [Name]
Status: INVESTIGATING / CONTAINING / RESOLVING / RESOLVED

**What happened**: [1-2 sentences]
**Impact**: [who/what is affected, scope]
**Current actions**: [what we're doing right now]
**Next update**: [time]

## External Customer Communication
Subject: [Service Name] — Service Disruption Update

We are aware of an issue affecting [description of impact].
Our team is actively working to resolve this.

Current status: [investigating/identified/fix deployed/resolved]
Estimated resolution: [time or "we will update within X hours"]

We apologize for the inconvenience and will provide updates
as we have more information.

## Executive Briefing (for CEO/Board)
1. What happened (2 sentences)
2. Business impact (revenue, customers, reputation — quantified)
3. Root cause (known or under investigation)
4. Actions taken (containment + resolution)
5. Customer communication status
6. Estimated resolution timeline
7. Immediate decisions needed from leadership
```

### Stakeholder Notification Matrix
| Stakeholder | SEV-1 | SEV-2 | SEV-3 | Channel |
|------------|-------|-------|-------|---------|
| CEO/Board | Immediate | Within 1h | Daily summary | Phone + email |
| VP/Directors | Immediate | Within 1h | Within 4h | Slack + email |
| All employees | Within 1h | Within 4h | Next day | Email/Slack |
| Affected customers | Within 2h | Within 4h | As needed | Email + status page |
| Media/PR | If public | If public | N/A | PR team only |
| Regulators | If required | If required | N/A | Legal team |

### Decision-Making Under Pressure
- **Bias to action**: 70% confidence is enough to act, don't wait for 100%
- **Reversible decisions**: make fast, adjust later
- **Irreversible decisions**: pause, get second opinion, document rationale
- **Escalate early**: better to over-escalate than under-escalate
- **Single decision-maker**: crisis commander decides, no consensus needed

### Post-Crisis Review
```markdown
## Post-Crisis Review — [Crisis Title] — [Date]
1. Timeline (minute-by-minute for SEV-1)
2. Root cause analysis (5 Whys)
3. Impact assessment (final numbers)
4. What went well (response effectiveness)
5. What went wrong (gaps in process)
6. Action items (prevent recurrence)
   - [ ] [Action] — Owner: [Name] — Due: [Date]
7. Communication effectiveness review
8. Process improvements for next crisis
```

## Przykłady

### Example: Crisis response timeline
```
T+0:00  Alert triggered — monitoring detects anomaly
T+0:05  On-call engineer acknowledges, begins investigation
T+0:15  SEV-1 declared, war room activated
T+0:20  Crisis commander, tech lead, comms lead join bridge
T+0:30  First internal update sent to leadership
T+0:45  Root cause identified — database corruption from bad migration
T+1:00  Containment: traffic routed to read replica
T+1:00  First customer communication sent
T+2:00  Fix deployed — database restored from backup
T+2:30  Service verified healthy, monitoring confirmed
T+3:00  War room stood down, all-clear sent
T+48:00 Post-crisis review conducted
```

## Anty-wzorce

1. **No crisis plan**: figuring it out during the crisis — fix: documented playbook, regular drills
2. **Too many cooks**: everyone joins war room, chaos — fix: defined roles, invite-only bridge
3. **Communication blackout**: no updates for hours — fix: scheduled updates every 30 min (SEV-1)
4. **Blame game**: pointing fingers during crisis — fix: focus on resolution, blameless review after
5. **Under-escalation**: hoping it resolves itself — fix: escalate early, de-escalate if not needed
6. **No scribe**: no documentation during crisis — fix: dedicated scribe from minute one
7. **Skip post-crisis review**: "it's over, move on" — fix: mandatory review within 48 hours
8. **Same crisis twice**: no action items from review — fix: track action items to completion
