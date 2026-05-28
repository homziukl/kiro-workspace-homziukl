---
name: "OSS Project Launcher"
version: "1.0.0"
description: "Open source project launch with README, LICENSE, CONTRIBUTING, CI/CD, docs, community building, issue/PR templates, and code of conduct"
tags:
  - open-source
  - github
  - community
  - launch
  - oss
---

# OSS Project Launcher

## When to use
Activate when someone wants to open-source a project, launch a new open source repository, or improve an existing project's community readiness. Use when you hear "I want to open source this", "GitHub project setup", "how do I get contributors?", or "make this repo public". Also useful for internal projects that follow open-source best practices for documentation and contribution workflows.

## Instructions
- Start with the README — it's the front door of your project. Structure: what it does (1 sentence), why it exists, quick start (under 5 minutes), installation, usage examples, contributing link, license
- Choose the right license based on your goals: MIT (maximum adoption), Apache 2.0 (patent protection), GPL (copyleft/share-alike), or check with your legal team for corporate projects
- Create a CONTRIBUTING.md with: how to set up the dev environment, coding standards, how to submit issues, how to submit PRs, code review process, and communication channels
- Add a CODE_OF_CONDUCT.md — use the Contributor Covenant as a starting point, customize if needed
- Set up issue templates: bug report (steps to reproduce, expected vs actual, environment), feature request (problem, proposed solution, alternatives), and question/discussion
- Set up PR templates: what changed, why, how to test, checklist (tests pass, docs updated, changelog entry)
- Configure CI/CD with GitHub Actions: lint, test, build on every PR — add status badges to README
- Add a CHANGELOG.md following Keep a Changelog format — or use conventional commits with auto-generation
- Create a `.github/FUNDING.yml` if you want to accept sponsorships (GitHub Sponsors, Open Collective, Ko-fi)
- Write documentation beyond the README: getting started guide, API reference, architecture overview, FAQ
- Add badges to README: build status, coverage, npm/PyPI version, license, downloads — they signal project health
- Set up semantic versioning (semver) and a release process — tag releases, write release notes, publish to package registries
- Create a SECURITY.md with responsible disclosure instructions — how to report vulnerabilities privately
- Configure branch protection: require PR reviews, require CI to pass, prevent force pushes to main
- Add a `.gitignore` appropriate for your language/framework — use gitignore.io as a starting point
- Set up automated dependency updates with Dependabot or Renovate
- Create a project roadmap (GitHub Projects, ROADMAP.md, or milestones) so contributors know where to help
- Add "good first issue" and "help wanted" labels to issues that are suitable for new contributors
- Write a blog post or announcement for launch — share on Hacker News, Reddit, Twitter/X, Dev.to, relevant Discord/Slack communities

## Examples
- "I want to open source our internal CLI tool" → Create README with install/usage, add MIT license, CONTRIBUTING.md with dev setup, GitHub Actions for tests, publish to npm/PyPI, announce on relevant communities
- "Setting up a new Python library on GitHub" → pyproject.toml with metadata, src layout, pytest + tox in CI, ReadTheDocs integration, PyPI publishing workflow, issue/PR templates, pre-commit hooks
- "Making our React component library public" → Storybook for docs, npm publishing workflow, CONTRIBUTING with component creation guide, visual regression tests in CI, semantic-release for versioning
- "I built a useful VS Code extension and want to share it" → README with screenshots/GIFs, marketplace publishing workflow, CONTRIBUTING with extension development guide, issue templates for bugs and feature requests
- "Open sourcing a Terraform module" → README with usage examples and input/output tables, examples/ directory with complete configurations, automated testing with Terratest, semantic versioning, Terraform Registry publishing

## Anti-patterns
- Publishing without a README or with a one-line README — first impressions matter, people will leave immediately
- Choosing no license — without a license, the code is technically "all rights reserved" and nobody can legally use it
- Open sourcing without cleaning up secrets, internal references, or hardcoded paths — audit the entire codebase first
- Not responding to issues or PRs for weeks — this kills community trust faster than anything
- Having no CI — if contributors can't verify their changes pass tests, they won't contribute
- Writing CONTRIBUTING.md that says "just submit a PR" — new contributors need specific guidance on setup, standards, and process
- Ignoring accessibility in documentation — READMEs should have alt text for images, proper heading hierarchy, and clear language
- Launching without any issues labeled "good first issue" — new contributors need an entry point
