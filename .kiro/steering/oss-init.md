---
inclusion: manual
description: "#oss-init command: open source project launch with README, LICENSE, CI/CD, and community setup"
---

# Open Source Project Launch

## Activation
User types `#oss-init` to launch a new open source project with all essentials.

## Step 1: Project Foundation
Ask the user:
- Project name? (short, memorable, searchable — check npm/PyPI/crates.io availability)
- One-line description? (what it does in <10 words)
- Primary language? (determines tooling and conventions)
- License? (MIT for maximum adoption, Apache 2.0 for patent protection, GPL for copyleft)
- Create the repository with a clear, descriptive name

## Step 2: README That Sells
Create a README.md with these sections:
- **Hero**: project name, one-liner, badges (build, version, license, downloads)
- **Why**: what problem it solves and why someone should care (2-3 sentences)
- **Quick Start**: install + first working example in <5 lines of code
- **Usage Examples**: 3-5 common use cases with code snippets
- **API Reference**: link to docs or inline for small projects
- **Contributing**: link to CONTRIBUTING.md
- **License**: one line with link to LICENSE file

## Step 3: Community Files
Create essential community files:
- **LICENSE**: full license text matching chosen license
- **CONTRIBUTING.md**: how to contribute (fork, branch, PR, code style, tests)
- **CODE_OF_CONDUCT.md**: Contributor Covenant or similar
- **.github/ISSUE_TEMPLATE/**: bug report and feature request templates
- **.github/PULL_REQUEST_TEMPLATE.md**: PR checklist (tests, docs, changelog)
- **CHANGELOG.md**: Keep a Changelog format, start with v0.1.0

## Step 4: CI/CD and Quality
Set up automated quality gates:
- GitHub Actions workflow: lint, test, build on every PR
- Code coverage reporting (Codecov or Coveralls)
- Automated releases (semantic-release or changesets)
- Dependency updates (Dependabot or Renovate)
- Security scanning (GitHub security advisories)

## Step 5: Badges and Visibility
Add project badges and make it discoverable:
- Build status, coverage, npm/PyPI version, license, downloads
- Add relevant GitHub topics/tags for discoverability
- Write a compelling GitHub description and website URL
- Create a simple docs site (GitHub Pages, Docusaurus, or MkDocs)
- Announce: dev.to, Reddit, Hacker News, Twitter/X, relevant Discord/Slack
