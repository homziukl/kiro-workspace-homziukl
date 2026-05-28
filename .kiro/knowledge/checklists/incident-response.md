# Incident Response Checklist

## Detection & Triage (0-5 min)
- [ ] Confirm the incident is real (not false alarm)
- [ ] Assess severity: SEV-1 (down) / SEV-2 (degraded) / SEV-3 (minor)
- [ ] Identify blast radius (what's affected, what's not)
- [ ] Assign Incident Commander (IC)
- [ ] Create incident channel (Slack/Teams)

## Communication (5-15 min)
- [ ] Post initial status update (internal)
- [ ] Update status page (external, if customer-facing)
- [ ] Notify on-call engineers
- [ ] Notify management (SEV-1: VP+, SEV-2: Director+)
- [ ] Set update cadence (SEV-1: 30min, SEV-2: 2h)

## Investigation (parallel)
- [ ] Check recent deployments (last 24h)
- [ ] Check dependency health (external services, DB)
- [ ] Check infrastructure (CPU, memory, disk, network)
- [ ] Review error logs and traces
- [ ] Identify timeline of events

## Mitigation (stop the bleeding)
- [ ] Rollback last deployment (if suspected cause)
- [ ] Scale up resources (if capacity issue)
- [ ] Enable circuit breakers (if dependency issue)
- [ ] Failover to backup (if primary down)
- [ ] Block malicious traffic (if attack)

## Resolution
- [ ] Confirm metrics returned to normal
- [ ] Verify key user flows working
- [ ] Update status page to "Resolved"
- [ ] Notify all stakeholders of resolution
- [ ] Stand down incident channel

## Post-Incident (within 48h)
- [ ] Write postmortem (use postmortem template)
- [ ] Conduct blameless review meeting
- [ ] Create action items with owners and deadlines
- [ ] Update runbooks based on learnings
- [ ] Share learnings with broader team
