---
inclusion: manual
description: "#readme command: README writing with hero section, quick start, and usage examples"
---

# README Writer

## Activation
User types `#readme` to create or improve a project README.

## Step 1: The One-Liner
Ask the user:
- What does this project do? (explain in one sentence, no jargon)
- Who is it for? (target audience)
- Why should someone use this over alternatives?
- Craft the one-liner: "[Project] is a [type] that [does what] for [whom]"
- This one-liner goes at the very top — it's the first thing people read

## Step 2: Hero Section
Build the top of the README:
- Project name (large heading)
- One-liner description
- Badges: build status, version, license, downloads, coverage
- Optional: screenshot, GIF, or demo link (show, don't tell)
- Optional: key features as 3-5 bullet points (not paragraphs)
- Goal: within 10 seconds, a reader knows what this is and whether they care

## Step 3: Quick Start
Write the fastest path from zero to working:
- Installation: one command (npm install, pip install, cargo add)
- First use: minimal code example that does something useful (5-10 lines)
- Expected output: show what the user should see
- Rule: if quick start takes more than 2 minutes, simplify it
- Test it yourself: clone a fresh repo and follow your own instructions

## Step 4: Usage Examples
Provide 3-5 real-world usage examples:
- Start simple, increase complexity progressively
- Each example: title, code snippet, expected output
- Cover the most common use cases (not edge cases)
- Use realistic data in examples (not "foo", "bar", "test123")
- Link to full API docs or wiki for advanced usage

## Step 5: Badges and Extras
Add supporting sections as needed:
- **Badges**: build, coverage, version, license, downloads (shields.io)
- **Changelog**: link to CHANGELOG.md or GitHub releases
- **Contributing**: link to CONTRIBUTING.md with brief invitation
- **License**: one line stating the license type
- **Acknowledgments**: credit dependencies, inspiration, contributors
- Keep the README focused — link to separate docs for deep dives
