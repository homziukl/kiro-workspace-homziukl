---
name: "Supply Chain Security"
version: "1.0.0"
description: "SBOM generation, dependency vulnerability scanning, provenance verification, SLSA framework"
tags:
  - supply-chain
  - sbom
  - dependencies
  - security
  - slsa
  - provenance
---

# Supply Chain Security

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik chce zabezpieczyć łańcuch dostaw oprogramowania
- Potrzebna jest generacja SBOM (Software Bill of Materials)
- Skanowanie zależności pod kątem znanych podatności (CVE)
- Weryfikacja provenance (pochodzenia) artefaktów
- Implementacja SLSA framework w pipeline CI/CD

## Instrukcje

### SBOM (Software Bill of Materials)
SBOM to lista wszystkich komponentów w oprogramowaniu — jak lista składników na opakowaniu.

#### Generation Tools
```bash
# Syft (universal, recommended)
syft . -o spdx-json > sbom.spdx.json
syft . -o cyclonedx-json > sbom.cdx.json

# Node.js specific
npx @cyclonedx/cyclonedx-npm --output-file sbom.cdx.json

# Python specific
pip install cyclonedx-bom
cyclonedx-py environment -o sbom.cdx.json

# Go specific
cyclonedx-gomod mod -json -output sbom.cdx.json
```

#### SBOM Formats
- **SPDX** (ISO standard): widely adopted, good for compliance
- **CycloneDX** (OWASP): security-focused, supports VEX
- Both are acceptable — choose based on your ecosystem

### Dependency Vulnerability Scanning
```bash
# GitHub (built-in)
# Enable Dependabot alerts in repository settings

# Snyk
snyk test              # Check for vulnerabilities
snyk monitor           # Continuous monitoring

# Trivy (free, comprehensive)
trivy fs .             # Scan filesystem
trivy image myapp:latest  # Scan container image

# npm audit
npm audit              # Check Node.js dependencies
npm audit fix          # Auto-fix where possible

# pip-audit (Python)
pip-audit              # Check Python dependencies

# govulncheck (Go)
govulncheck ./...      # Check Go dependencies
```

### SLSA Framework (Supply-chain Levels for Software Artifacts)
```
Level 0: No guarantees
Level 1: Build process documented, provenance generated
Level 2: Hosted build service, signed provenance
Level 3: Hardened build platform, non-falsifiable provenance
Level 4: Two-person review, hermetic builds (aspirational)
```

#### SLSA Implementation Steps
1. **Level 1**: Generate provenance with build metadata
   - Use GitHub Actions with `actions/attest-build-provenance`
   - Document build process in CI/CD config
2. **Level 2**: Use hosted CI/CD (GitHub Actions, Cloud Build)
   - Sign provenance with Sigstore/cosign
   - Verify signatures before deployment
3. **Level 3**: Harden build environment
   - Ephemeral build environments (no persistent state)
   - Pin all dependencies (lockfiles, hash verification)
   - Isolated builds (no network access during build)

### Dependency Pinning Best Practices
```json
// package.json — pin exact versions
"dependencies": {
  "express": "4.18.2",        // ✅ Exact version
  "lodash": "^4.17.21"        // ⚠️ Range — could get unexpected update
}
```
```
# requirements.txt — pin with hashes
flask==3.0.0 --hash=sha256:abc123...
requests==2.31.0 --hash=sha256:def456...
```
- Always use lockfiles (package-lock.json, poetry.lock, go.sum)
- Verify lockfile integrity in CI (npm ci, not npm install)
- Review dependency updates before merging (Dependabot PRs)

### Supply Chain Attack Vectors
1. **Typosquatting**: `lodash` vs `1odash` — verify package names carefully
2. **Dependency confusion**: private package name published to public registry
3. **Compromised maintainer**: legitimate package gets malicious update
4. **Build system compromise**: CI/CD pipeline injected with malicious steps
5. **Abandoned packages**: unmaintained packages with known vulnerabilities

### Mitigation Strategies
- Pin dependencies to exact versions with hash verification
- Use private registry mirrors (Artifactory, Nexus, GitHub Packages)
- Enable automated vulnerability scanning in CI/CD
- Review new dependencies before adding (check maintainers, activity, security)
- Monitor for new CVEs with Dependabot/Snyk/Trivy
- Sign and verify artifacts (cosign, Sigstore)

## Przykłady

### Example: CI/CD pipeline with supply chain security
```yaml
# .github/workflows/secure-build.yml
jobs:
  build:
    steps:
      - uses: actions/checkout@v4
      - name: Install with lockfile verification
        run: npm ci  # Fails if lockfile doesn't match
      - name: Vulnerability scan
        run: npm audit --audit-level=high
      - name: Generate SBOM
        run: npx @cyclonedx/cyclonedx-npm --output-file sbom.cdx.json
      - name: Container scan
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'fs'
          severity: 'CRITICAL,HIGH'
```

## Anty-wzorce

1. **No lockfile**: using `npm install` in CI instead of `npm ci` — non-deterministic builds
2. **Ignoring audit warnings**: `npm audit` shows 50 vulnerabilities and nobody acts
3. **No SBOM**: can't answer "do we use log4j?" during an incident
4. **Trusting all packages**: adding dependencies without reviewing maintainers or code
5. **Stale dependencies**: never updating — accumulating known vulnerabilities
6. **No provenance**: can't verify that the deployed artifact matches the source code
