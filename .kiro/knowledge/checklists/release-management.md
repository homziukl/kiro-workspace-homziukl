# Release Management Checklist

## Planning (1 week before)
- [ ] Release scope defined and frozen
- [ ] All stories in release are Done (meet DoD)
- [ ] Release notes drafted
- [ ] Stakeholders informed of release date
- [ ] Rollback plan documented
- [ ] Release owner assigned

## Pre-Release (1-2 days before)
- [ ] All tests passing on release branch
- [ ] Security scan clean (no critical/high)
- [ ] Performance benchmarks within baseline
- [ ] Database migrations tested on staging
- [ ] Configuration changes documented
- [ ] Third-party dependencies verified
- [ ] Release branch created and tagged

## Release Day
- [ ] Final staging verification
- [ ] Deployment window communicated
- [ ] Monitoring dashboards open
- [ ] On-call team aware and available
- [ ] Deploy using standard process
- [ ] Run smoke tests post-deploy
- [ ] Monitor for 30 minutes

## Post-Release
- [ ] Verify all features working in production
- [ ] Release notes published
- [ ] Stakeholders notified of successful release
- [ ] Deployment log updated
- [ ] Metrics baseline updated
- [ ] Retrospective scheduled (if major release)

## Rollback Criteria
- [ ] Error rate exceeds 2x baseline
- [ ] Critical user flow broken
- [ ] Data integrity issue detected
- [ ] Security vulnerability discovered
- [ ] Performance degradation > 50%
