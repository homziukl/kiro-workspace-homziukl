---
trigger: manual
command: "#legal-check"
description: "Compliance review workflow — GDPR, CCPA, license compatibility, contract review, policy generation"
globs: []
---

# Legal & Compliance Check

## Activation
User types `#legal-check` to start a compliance review workflow.

## Step 1: Scope Selection
Ask the user what type of compliance check they need:
1. **License audit** → scan dependencies for OSS license compatibility
2. **Privacy compliance** → GDPR/CCPA assessment of data processing
3. **Contract review** → analyze a contract for risks and recommendations
4. **Policy generation** → create privacy policy, ToS, cookie policy
5. **Security assessment** → OWASP-based vulnerability check
6. **Supply chain** → SBOM generation and dependency vulnerability scan

## Step 2: Context Gathering
For each check type:
- **License audit**: project language, package manager, target license (MIT, Apache, proprietary)
- **Privacy compliance**: jurisdiction (EU, California, global), data types collected, third-party services
- **Contract review**: contract type (NDA, SaaS, vendor), your role (buyer/seller), key concerns
- **Policy generation**: business type, jurisdiction, data collected, third-party services
- **Security assessment**: application type (web, API, mobile), tech stack, deployment model
- **Supply chain**: CI/CD platform, artifact registry, current security measures

## Step 3: Execute Check
Run the appropriate analysis:
- License: scan dependencies, generate compatibility report, flag issues
- Privacy: map data flows, identify gaps, generate compliance checklist
- Contract: review clauses, identify risks, provide recommendations
- Policy: generate document based on actual data practices
- Security: run OWASP checklist, identify vulnerabilities, prioritize fixes
- Supply chain: generate SBOM, scan for CVEs, assess SLSA level

## Step 4: Report
Generate a structured report with:
- Executive summary (1-2 sentences)
- Findings table (issue, severity, recommendation)
- Action items with priority and owner
- References to relevant regulations or standards

## Step 5: Remediation
For each finding, provide:
- Specific fix (code change, config, policy update)
- Timeline recommendation (immediate, this sprint, this quarter)
- Verification method (how to confirm the fix works)
