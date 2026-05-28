---
name: "Knowledge Base Builder"
version: "1.0.0"
description: "Budowanie bazy wiedzy: article structure, categorization taxonomy, search optimization, FAQ creation, troubleshooting guides, wiki organization"
tags:
  - knowledge-base
  - wiki
  - documentation
  - corporate
  - self-service
---

# Knowledge Base Builder

## Kiedy używać
- Building internal knowledge base / wiki
- Creating customer-facing help center
- FAQ creation and maintenance
- Troubleshooting guide development
- Onboarding knowledge repository
- Process documentation library
- Technical reference documentation

## Instrukcje

### Knowledge Base Architecture
```
Knowledge Base
├── Getting Started
│   ├── Quick Start Guide
│   ├── Installation
│   └── First Steps
├── How-To Guides
│   ├── [Task-based articles]
│   └── [Step-by-step tutorials]
├── Reference
│   ├── API Documentation
│   ├── Configuration Options
│   └── Glossary
├── Troubleshooting
│   ├── Common Issues
│   ├── Error Messages
│   └── FAQ
├── Architecture
│   ├── System Overview
│   ├── Design Decisions (ADRs)
│   └── Data Flow
└── Operations
    ├── Runbooks
    ├── SOPs
    └── Incident Response
```

### Article Structure (Divio Documentation System)
| Type | Purpose | Structure | Example |
|------|---------|-----------|---------|
| Tutorial | Learning-oriented | Step-by-step, hands-on | "Build your first API" |
| How-To | Task-oriented | Steps to achieve goal | "How to deploy to production" |
| Reference | Information-oriented | Dry, accurate, complete | "API endpoint reference" |
| Explanation | Understanding-oriented | Discursive, context | "Why we use microservices" |

### Article Template
```markdown
# [Article Title]
Last updated: [Date] | Author: [Name] | Category: [Category]
Tags: [tag1, tag2, tag3]

## Overview
[1-2 sentences: what this article covers and who it's for]

## Prerequisites
- [What you need before starting]

## [Main Content]
### Step 1: [Action]
[Instructions with code examples, screenshots]

### Step 2: [Action]
[Instructions]

## Common Issues
| Problem | Solution |
|---------|----------|
| [Issue 1] | [Fix] |

## Related Articles
- [Link to related article 1]
- [Link to related article 2]

## Feedback
Was this article helpful? [Yes] [No] [Suggest improvement]
```

### Categorization Taxonomy
- **Max 3 levels deep**: Category → Subcategory → Article
- **MECE**: Mutually Exclusive, Collectively Exhaustive
- **User-centric**: organize by task/goal, not by internal structure
- **Consistent naming**: use same pattern (verb-first for how-to, noun-first for reference)

Example taxonomy:
```
Account Management
├── Create Account
├── Update Profile
├── Reset Password
├── Delete Account
└── Billing & Payments

Integration
├── API Authentication
├── Webhooks
├── SDKs
│   ├── Python SDK
│   ├── Node.js SDK
│   └── Java SDK
└── Third-Party Integrations
```

### Search Optimization
- **Title**: include key terms users would search for
- **Description**: 1-2 sentence summary with keywords
- **Tags**: 3-5 relevant tags per article
- **Synonyms**: include alternative terms ("delete" = "remove" = "cancel")
- **Error messages**: include exact error text (users copy-paste errors)
- **Headers**: use descriptive H2/H3 (search indexes headers)

### FAQ Creation
```markdown
# Frequently Asked Questions: [Topic]

## General
### Q: [Question as user would ask it]
A: [Clear, concise answer — max 3 sentences]
[Link to detailed article if needed]

### Q: [Question]
A: [Answer]

## Troubleshooting
### Q: I'm getting error "[exact error message]"
A: This usually means [explanation].
**Fix:** [Step-by-step solution]
```

### Troubleshooting Guide Template
```markdown
# Troubleshooting: [System/Feature Name]

## Quick Diagnostics
| Symptom | Likely Cause | Quick Fix |
|---------|-------------|-----------|
| [Symptom 1] | [Cause] | [1-line fix] |
| [Symptom 2] | [Cause] | [1-line fix] |

## Detailed Troubleshooting

### Issue: [Problem Description]
**Symptoms:** [What the user sees]
**Cause:** [Why it happens]
**Solution:**
1. [Step 1]
2. [Step 2]
3. [Verify fix]

**If still not resolved:** [Escalation path]
```

### Knowledge Base Maintenance
| Activity | Frequency | Owner |
|----------|-----------|-------|
| Review article accuracy | Quarterly | Article author |
| Update screenshots | After UI changes | Product team |
| Archive outdated articles | Monthly | KB admin |
| Analyze search queries | Monthly | KB admin |
| Review feedback/ratings | Weekly | KB admin |
| Add new articles for common tickets | Weekly | Support team |

### Metrics for Knowledge Base Health
| Metric | Target | Measurement |
|--------|--------|-------------|
| Article coverage | >90% of support topics | Topics with articles / total topics |
| Search success rate | >80% | Searches with clicks / total searches |
| Article helpfulness | >70% positive | Thumbs up / total votes |
| Time to find answer | <3 min | Analytics tracking |
| Ticket deflection | >30% | KB views before ticket / total tickets |
| Freshness | <6 months avg age | Last updated date tracking |

### Content Governance
- **Ownership**: every article has an owner (person or team)
- **Review cycle**: mandatory review every 6 months
- **Approval**: new articles reviewed by SME before publishing
- **Style guide**: consistent formatting, tone, terminology
- **Templates**: use standard templates for each article type
- **Versioning**: track changes, maintain revision history
- **Archival**: clear policy for retiring outdated content

## Przykłady
See templates above.

## Anty-wzorce
- No search functionality (users can't find articles)
- Outdated content (worse than no content — misleading)
- No ownership (nobody maintains articles)
- Duplicate articles (conflicting information)
- Internal jargon without explanation (users don't know your acronyms)
- Too deep hierarchy (>3 levels = hard to navigate)
- No feedback mechanism (can't improve without user input)
- Writing for experts only (new users need beginner content too)
- No troubleshooting section (most common reason users visit KB)
- Ignoring search analytics (users tell you what's missing by searching for it)
