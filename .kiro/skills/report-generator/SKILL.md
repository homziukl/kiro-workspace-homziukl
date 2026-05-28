---
name: "Report Generator"
version: "1.0.0"
description: "Generowanie raportów korporacyjnych: weekly reports, monthly reviews, quarterly summaries, annual reports"
tags:
  - reports
  - corporate
  - wbr
  - documentation
  - amazon
---

# Report Generator

## Kiedy używać
- Weekly Business Review (WBR) reports
- Monthly Business Review (MBR) reports
- Quarterly Business Review (QBR) summaries
- Annual reports i year-in-review
- Project status reports
- Incident reports i postmortems
- Board meeting preparation materials

## Instrukcje

### Report Types & Templates

#### Weekly Report (WBR)
```markdown
# WBR — [Team/Org] — Week [N], [Year]

## Executive Summary
[3-5 sentences: key wins, misses, and focus for next week]

## KPI Scorecard
| KPI | Target | Actual | WoW | Status |
|-----|--------|--------|-----|--------|

## Highlights
- [Achievement 1 with metric]
- [Achievement 2 with metric]

## Misses & Root Causes
| Miss | Impact | Root Cause | Mitigation |
|------|--------|-----------|------------|

## Action Items
| # | Action | Owner | Due | Status |
|---|--------|-------|-----|--------|

## Next Week Focus
1. [Priority 1]
2. [Priority 2]
3. [Priority 3]
```

#### Monthly Report (MBR)
```markdown
# MBR — [Team/Org] — [Month] [Year]

## Executive Summary
[Narrative: 1 page, data-driven, customer-first]

## Monthly KPIs
| KPI | Target | Actual | MoM | YoY | Status |
|-----|--------|--------|-----|-----|--------|

## Trend Analysis
[Charts: top 5 KPIs with 12-month trend]

## Deep Dives
### [Red KPI 1]
- Root cause analysis (5 Whys)
- Corrective actions taken
- Expected resolution timeline

## Resource Utilization
| Resource | Budget | Actual | Variance |
|----------|--------|--------|----------|

## Risks & Mitigations
| Risk | Probability | Impact | Mitigation | Owner |
|------|------------|--------|------------|-------|

## Next Month Priorities
[Numbered list with owners and success criteria]
```

#### Quarterly Report (QBR)
```markdown
# QBR — [Team/Org] — Q[N] [Year]

## Quarter in Review
[2-page narrative: achievements, challenges, learnings]

## OKR Progress
| Objective | Key Result | Target | Actual | Status |
|-----------|-----------|--------|--------|--------|

## Financial Summary
| Category | Budget | Actual | Variance | Notes |
|----------|--------|--------|----------|-------|

## Headcount & Hiring
| Role | Plan | Actual | Pipeline | Notes |
|------|------|--------|----------|-------|

## Key Initiatives Status
| Initiative | Phase | Progress | Risk | Owner |
|-----------|-------|----------|------|-------|

## Customer Impact
[Metrics: NPS, CSAT, support tickets, feature adoption]

## Next Quarter Plan
[Strategic priorities with resource allocation]
```

### Report Generation Workflow
1. **Collect**: gather data from all sources (dashboards, tickets, surveys)
2. **Analyze**: identify trends, anomalies, root causes
3. **Synthesize**: extract key insights and recommendations
4. **Draft**: write narrative sections (answer-first, data-backed)
5. **Visualize**: create charts and tables for key metrics
6. **Review**: peer review for accuracy and completeness
7. **Distribute**: send to stakeholders with clear action items

### Output Formats
- **Markdown**: for internal wikis, Confluence, GitHub
- **HTML**: for email-friendly formatted reports
- **DOCX**: for formal distribution, board materials
- **PDF**: for archival, print-ready versions
- **Slides**: for presentation-style summaries

### Writing Guidelines (Amazon Style)
- Start with customer impact, not internal metrics
- Every claim must be backed by data
- Use specific numbers, not vague qualifiers ("improved significantly" → "improved 23%")
- Root cause analysis for every miss (5 Whys)
- Forward-looking: what will we do differently
- Action items with owners and deadlines — no orphan actions
- Narrative sections in full sentences, not bullet points

### Automation Patterns
```python
# Report data collection template
report_data = {
    'period': 'Week 12, 2026',
    'team': 'Operations',
    'kpis': collect_kpis(start_date, end_date),
    'incidents': get_incidents(start_date, end_date),
    'action_items': get_action_items(status='open'),
    'highlights': get_completed_milestones(start_date, end_date),
}

# Generate markdown report
report = generate_report(template='wbr', data=report_data)
```

## Przykłady
See templates above for WBR, MBR, and QBR formats.

## Anty-wzorce
- Report bez executive summary (reader must dig for key points)
- Data without interpretation (tables without narrative)
- Missing comparisons (no WoW, MoM, YoY context)
- No action items for misses (identifying problems without solutions)
- Stale action items (carrying over same items week after week without progress)
- Inconsistent format (changing template every week confuses readers)
- Too long (WBR >2 pages, MBR >5 pages, QBR >10 pages)
- Vanity metrics only (showing what looks good, hiding problems)
