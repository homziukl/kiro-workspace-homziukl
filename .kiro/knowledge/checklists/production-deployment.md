# Production Deployment Checklist

## Pre-Deployment
- [ ] All tests passing (unit, integration, E2E)
- [ ] Code reviewed and approved
- [ ] No critical/high security vulnerabilities
- [ ] Database migrations tested on staging
- [ ] Feature flags configured (if applicable)
- [ ] Rollback plan documented
- [ ] Monitoring dashboards ready
- [ ] Stakeholders notified of deployment window

## Deployment
- [ ] Backup database before migration
- [ ] Deploy to staging and verify
- [ ] Run smoke tests on staging
- [ ] Deploy to production (canary/blue-green)
- [ ] Monitor error rates during rollout
- [ ] Verify health checks passing
- [ ] Run production smoke tests

## Post-Deployment
- [ ] Monitor metrics for 15-30 minutes
- [ ] Check error logs for anomalies
- [ ] Verify key user flows working
- [ ] Update deployment log / changelog
- [ ] Notify team of successful deployment
- [ ] Close deployment ticket
- [ ] Remove old feature flags (if applicable)

## Rollback Triggers
- [ ] Error rate > 1% (or 2x baseline)
- [ ] P95 latency > 2x baseline
- [ ] Health check failures
- [ ] Critical user flow broken
