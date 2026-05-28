---
trigger: manual
command: "#incident"
description: "Incident response workflow — triage, investigate, mitigate, communicate, postmortem"
globs: []
---

# Incident Response Workflow

## Activation
User types `#incident` to start structured incident response.

## Step 1: Triage
Ask the user:
- What is happening? (symptoms, error messages, alerts)
- When did it start? (timestamp, correlated events)
- What is the impact? (users affected, revenue impact, data risk)
- Severity: SEV1 (service down) / SEV2 (degraded) / SEV3 (minor) / SEV4 (cosmetic)

## Step 2: Assign Roles
- Incident Commander (IC): owns the incident, coordinates
- Technical Lead: drives investigation and fix
- Communications Lead: updates stakeholders and status page
- Scribe: documents timeline in real-time

## Step 3: Investigate
- Check recent deployments (last 24h)
- Check dependency health (external services, databases)
- Check infrastructure (CPU, memory, disk, network)
- Check error logs and traces
- Identify the blast radius (what's affected, what's not)

## Step 4: Mitigate
Priority: stop the bleeding first, fix root cause later
- Rollback last deployment
- Scale up resources
- Enable circuit breakers
- Failover to backup
- Block malicious traffic

## Step 5: Communicate
Template:
```
🔴 INCIDENT — [Title]
Severity: SEV[X] | IC: [Name]
Status: INVESTIGATING / MITIGATING / RESOLVED
Impact: [Description]
Next update: [Time]
```

## Step 6: Resolve and Verify
- Confirm metrics returned to normal
- Update status page to "Resolved"
- Notify stakeholders of resolution

## Step 7: Postmortem (within 48h)
Generate postmortem template with:
- Timeline, root cause, impact
- What went well, what went wrong
- Action items with owners and deadlines
