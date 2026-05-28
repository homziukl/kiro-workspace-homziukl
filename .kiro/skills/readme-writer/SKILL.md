---
name: "README Writer"
version: "1.0.0"
description: "Technical writing for creators: README that sells, changelog, release notes, show-don't-tell documentation, GIF/screenshot integration, and badges"
tags:
  - readme
  - documentation
  - marketing
  - developer-experience
---

# README Writer

## When to use
Activate when someone needs to write or improve a README, changelog, release notes, or any developer-facing documentation that needs to both inform and attract users. Use when you hear "my README sucks", "how do I document this project?", "nobody understands what my tool does", or "I need release notes". Essential for open source launches, internal tool adoption, and developer experience improvement.

## Instructions
- Open with a one-liner that answers "What does this do?" — not the technology, the outcome. "Automatically detect and fix accessibility issues in your React components" beats "A React AST parser with WCAG rule engine"
- Add a hero section: project name, one-line description, key badges (build status, version, license, downloads), and a screenshot or GIF showing the tool in action
- Include a "Quick Start" section that gets someone from zero to working in under 5 minutes — copy-paste commands, no ambiguity
- Structure the README in order of user need: What → Why → Quick Start → Installation → Usage → Configuration → API Reference → Contributing → License
- Show, don't tell: use GIFs for CLI tools (record with asciinema or vhs), screenshots for UIs, code snippets for libraries — visual proof beats written claims
- Write installation instructions for every supported platform and package manager — don't assume everyone uses npm or pip
- Include real-world usage examples, not just API signatures — show the tool solving an actual problem with realistic data
- Add a "Why this tool?" section that honestly compares with alternatives — developers respect transparency and it saves them research time
- Use badges strategically: build status, test coverage, latest version, license, and download count signal project health at a glance
- Write a CHANGELOG.md following Keep a Changelog format: group changes by Added, Changed, Deprecated, Removed, Fixed, Security — one entry per version
- For release notes: lead with the most impactful change, include migration instructions for breaking changes, link to relevant issues/PRs
- Use consistent formatting: code blocks with language hints, proper heading hierarchy (h1 for title only, h2 for sections, h3 for subsections)
- Add a table of contents for READMEs longer than 3 screens — use markdown links or a TOC generator
- Include troubleshooting / FAQ section for common issues — this reduces support burden dramatically
- Write for scanning: use bold for key terms, bullet points for lists, tables for comparisons — developers don't read, they scan
- Add alt text to all images and ensure the README is accessible when read by screen readers
- Include a "Prerequisites" section listing required tools, versions, and system requirements before installation steps
- End with clear links: contributing guide, code of conduct, license, and how to get help (issues, discussions, Discord/Slack)

## Examples
- CLI tool README: "# fast-lint\n\nLint your entire monorepo in under 2 seconds. ⚡\n\n![demo](demo.gif)\n\n```bash\nnpm install -g fast-lint\nfast-lint .\n```\n\n## Why fast-lint?\n| | fast-lint | ESLint | Biome |\n|---|---|---|---|\n| Speed (10k files) | 1.8s | 45s | 3.2s |"
- Library README: Start with a code example showing the library solving a real problem in 5 lines, then explain what happened, then show installation
- Release notes: "## v2.0.0 — Breaking Changes\n\n### ⚠️ Migration Required\nThe `config.format` option now defaults to `json` instead of `yaml`. Update your config files or explicitly set `format: 'yaml'`.\n\n### ✨ New Features\n- Added streaming support for large files (#234)\n- New `--watch` mode for development (#256)"
- Internal tool README: Focus on "How to get access", "How to set up locally", "Who to contact for help" — internal users need different information than open source users
- Changelog entry: "## [1.3.0] - 2025-01-15\n### Added\n- Support for PostgreSQL 16 features (#89)\n### Fixed\n- Connection pool leak under high concurrency (#92)\n### Security\n- Updated dependency X to patch CVE-2025-1234"

## Anti-patterns
- Starting the README with installation instructions — nobody installs something they don't understand yet
- Writing "TODO: add documentation" and leaving it for months — write minimal docs now, improve later
- Using only text when a screenshot or GIF would explain it in 2 seconds — visual documentation is dramatically more effective
- Assuming the reader knows your project's context — write for someone who just found your repo via Google
- Listing every API method without showing a single real-world example — reference docs without tutorials are useless for onboarding
- Using badges that are broken or show failing builds — broken badges signal an unmaintained project
- Writing changelogs that say "various bug fixes and improvements" — be specific, users need to know what changed
- Forgetting to update the README when the API changes — stale documentation is worse than no documentation because it actively misleads
