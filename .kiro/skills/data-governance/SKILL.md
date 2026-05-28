---
name: "Data Governance"
version: "1.0.0"
description: "Data classification, retention policies, data lineage, data quality, MDM, privacy impact"
tags:
  - data-governance
  - data-classification
  - data-quality
  - data-lineage
  - mdm
  - retention
  - privacy
---

# Data Governance

## Kiedy używać
Aktywuj ten skill gdy:
- Definiujesz data classification scheme (public, internal, confidential, restricted)
- Tworzysz data retention i deletion policies
- Mapujesz data lineage (skąd dane pochodzą, jak się transformują, gdzie trafiają)
- Wdrażasz data quality framework (accuracy, completeness, timeliness, consistency)
- Projektujesz Master Data Management (MDM) strategy
- Przeprowadzasz Data Protection Impact Assessment (DPIA)
- Budujesz data catalog lub metadata management

## Instrukcje

### Data Governance Framework
```
┌──────────────────────────────────────────────────┐
│           Data Governance Pillars                │
│                                                  │
│  1. Data Quality — accurate, complete, timely    │
│  2. Data Security — classification, access, DLP  │
│  3. Data Privacy — consent, DPIA, retention      │
│  4. Data Architecture — lineage, catalog, MDM    │
│  5. Data Lifecycle — create, store, use, archive │
│                                                  │
│  Roles: Data Owner → Data Steward → Data User    │
│  Governance body: Data Council (quarterly)        │
└──────────────────────────────────────────────────┘
```

### Data Classification

| Level | Label | Examples | Handling |
|-------|-------|----------|----------|
| 1 | Public | Marketing materials, blog posts | No restrictions |
| 2 | Internal | Org charts, internal wikis, meeting notes | Internal access only |
| 3 | Confidential | Financial reports, contracts, source code | Need-to-know, encrypted |
| 4 | Restricted | PII, PHI, payment data, trade secrets | Strict access, DLP, audit trail |

Classification rules:
1. **Default to higher**: when uncertain, classify at higher level
2. **Data owner decides**: business owner assigns classification, not IT
3. **Label everything**: every dataset, table, column, file has a classification
4. **Inheritance**: derived data inherits the highest classification of its sources
5. **Reclassification**: review annually or when business context changes

### Data Retention Policy
```markdown
## Retention Schedule Template
| Data Category | Classification | Retention Period | Legal Basis | Disposal Method | Owner |
|--------------|---------------|-----------------|-------------|----------------|-------|
| Customer PII | Restricted | 3 years post-contract | GDPR Art. 5(1)(e) | Secure delete + certificate | Privacy Officer |
| Financial records | Confidential | 7 years | SOX, tax law | Archive then destroy | Finance |
| Application logs | Internal | 90 days | Operational need | Auto-purge | Platform team |
| Marketing analytics | Internal | 2 years | Legitimate interest | Anonymize | Marketing |
| Employee records | Restricted | 7 years post-employment | Labor law | Secure destroy | HR |
```

Retention implementation:
- Automated lifecycle policies (S3 lifecycle, database TTL, log rotation)
- Legal hold capability — suspend deletion for litigation
- Disposal verification — certificate of destruction for restricted data
- Annual review of retention schedule with legal and compliance

### Data Lineage
```
Source Systems → Ingestion → Transformation → Storage → Consumption
     ↓              ↓            ↓              ↓          ↓
  CRM, ERP      ETL/ELT     dbt models     Data Lake   Dashboards
  APIs, Files   Kafka/SQS   Spark jobs     Warehouse   ML models
                                                        Reports

Lineage metadata per dataset:
- Source: where does this data come from?
- Transformations: what business logic is applied?
- Dependencies: what upstream datasets does it depend on?
- Consumers: who/what uses this data?
- SLA: freshness requirement (real-time, hourly, daily)
- Quality checks: what validations are applied?
```

### Data Quality Framework
Six dimensions of data quality:
1. **Accuracy**: does the data reflect reality? (validation against source)
2. **Completeness**: are all required fields populated? (null rate < threshold)
3. **Timeliness**: is the data fresh enough? (SLA compliance)
4. **Consistency**: same data, same value across systems? (cross-system reconciliation)
5. **Uniqueness**: no unintended duplicates? (deduplication checks)
6. **Validity**: does data conform to business rules? (format, range, referential integrity)

```python
# Data quality check example (Great Expectations style)
quality_checks = {
    "customer_table": {
        "completeness": {"email": "not_null", "name": "not_null"},
        "validity": {"email": "matches_regex('^[\\w.-]+@[\\w.-]+$')"},
        "uniqueness": {"customer_id": "unique"},
        "timeliness": {"updated_at": "within_last('24 hours')"},
        "accuracy": {"country_code": "in_set(ISO_3166_CODES)"},
    }
}
# Alert if any check fails; block pipeline if critical check fails
```

### Master Data Management (MDM)
```
MDM Styles:
- Registry: no data movement, central index pointing to source systems
- Consolidation: copy to central hub for reporting, sources remain authoritative
- Coexistence: central hub + sources sync bidirectionally
- Transaction: central hub is the single source of truth (golden record)

Golden Record Resolution:
1. Define survivorship rules per attribute (most recent, most complete, source priority)
2. Match & merge: fuzzy matching on name, address, email → merge into single record
3. Stewardship: data steward resolves conflicts that rules can't handle
4. Distribution: publish golden record back to consuming systems
```

### Data Protection Impact Assessment (DPIA)
```markdown
## DPIA Template
1. **Description**: what processing is planned? What data? What purpose?
2. **Necessity**: is this processing necessary and proportionate?
3. **Risks to individuals**: unauthorized access, data loss, discrimination, profiling
4. **Risk assessment**: likelihood × severity for each risk
5. **Mitigation measures**: encryption, access controls, anonymization, consent
6. **Residual risk**: risk level after mitigation — acceptable?
7. **DPO consultation**: Data Protection Officer review and sign-off
8. **Decision**: proceed, proceed with conditions, or do not proceed
```

## Przykłady

### Example: Data governance maturity assessment
```
| Dimension | Level 1 (Ad-hoc) | Level 2 (Managed) | Level 3 (Defined) | Level 4 (Measured) | Level 5 (Optimized) |
|-----------|------------------|-------------------|-------------------|--------------------|--------------------|
| Classification | No scheme | Partial | All data classified | Automated tagging | Continuous review |
| Quality | No checks | Manual spot checks | Automated checks | Quality dashboards | Predictive quality |
| Lineage | Unknown | Documented manually | Tool-based | Impact analysis | Real-time lineage |
| Retention | No policy | Basic policy | Automated lifecycle | Compliance verified | Continuous optimization |
| MDM | Silos | Identified masters | Registry in place | Golden records | Real-time sync |
```

### Example: Data catalog entry
```yaml
dataset:
  name: customer_orders
  description: "All customer orders with line items and payment status"
  owner: commerce-team
  steward: jane.doe@company.com
  classification: confidential
  pii_columns: [customer_email, shipping_address, phone]
  freshness_sla: "updated every 4 hours"
  quality_score: 94.2%
  lineage:
    sources: [orders_api, payment_gateway, crm_export]
    transformations: [dbt_model_orders_enriched]
    consumers: [finance_dashboard, ml_churn_model, weekly_report]
  retention: "3 years, then anonymize"
  tags: [commerce, revenue, pii]
```

## Anty-wzorce

1. **Shadow data**: dane kopiowane do spreadsheetów/local drives poza governance — fix: data catalog + DLP
2. **Classification theater**: labels assigned but no enforcement — fix: automated DLP based on classification
3. **Quality after the fact**: checking quality only when problems appear — fix: quality gates in pipelines
4. **No data owner**: "everyone owns it" = no one owns it — fix: assign named business owner per dataset
5. **Retention ignorance**: keeping everything forever "just in case" — fix: enforce retention with automated deletion
6. **Lineage gaps**: transformations undocumented — fix: tool-based lineage (dbt, Apache Atlas, DataHub)
7. **MDM without governance**: golden record without stewardship process — fix: data steward + conflict resolution
8. **DPIA skipped**: new processing without impact assessment — fix: DPIA as mandatory gate in project lifecycle
