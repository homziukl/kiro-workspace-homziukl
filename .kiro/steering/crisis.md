---
trigger: manual
command: "#crisis"
description: "Crisis management mode activation — war room setup, communication templates, stakeholder notification"
globs: []
---

# Crisis Mode

## Activation
User types `#crisis` to activate crisis management mode.

## Step 1: Triage
Ask the user immediately:
- What is happening? (symptoms, impact)
- When did it start?
- Severity: SEV-1 (business-threatening) / SEV-2 (major) / SEV-3 (moderate)?
- Who is currently involved?

## Step 2: War Room Setup
Based on severity:
- Assign roles: Crisis Commander, Technical Lead, Communications Lead, Scribe
- Set up communication bridge (video call link)
- Establish update cadence: SEV-1 every 30 min, SEV-2 every 2 hours
- Create shared document for real-time timeline

## Step 3: Immediate Actions
Guide through first response:
- Assess blast radius (what's affected, what's not)
- Containment: stop the bleeding (rollback, failover, block traffic)
- Preserve evidence (logs, screenshots, metrics)
- Identify subject matter experts needed

## Step 4: Communication
Generate communication templates:
- Internal update (leadership, all-hands)
- External communication (customers, status page)
- Executive briefing (CEO/board if SEV-1)
- Stakeholder notification matrix (who, when, how)

## Step 5: Resolution & Stand-Down
Guide through resolution:
- Verify fix is working (metrics back to normal)
- Update all stakeholders: "resolved"
- Stand down war room
- Schedule post-crisis review (within 48 hours)

## Step 6: Post-Crisis Review
Generate review template:
- Timeline reconstruction
- Root cause analysis (5 Whys)
- What went well / what went wrong
- Action items to prevent recurrence
- Communication effectiveness review
