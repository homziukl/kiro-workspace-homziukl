---
name: "Idea Validator"
version: "1.0.0"
description: "Validate ideas before building with market fit analysis, feasibility checks, effort estimation, and Lean Startup methodology"
tags:
  - validation
  - lean-startup
  - feasibility
  - market-fit
---

# Idea Validator

## When to use
Activate when someone has an idea for a product, feature, tool, or project and wants to validate it before investing significant time building. Use when you hear "I have an idea for...", "should I build...", "is this worth pursuing?", or "how do I know if people want this?". Essential before any MVP effort to avoid building something nobody needs.

## Instructions
- Start with the Problem Interview: "Who has this problem? How painful is it? How are they solving it today?" — if there's no clear answer, the idea needs more research
- Apply the Mom Test: ask questions that even your mom can't lie about — "When was the last time you had this problem?" not "Would you use this?"
- Identify the target user with specificity — "senior engineers at mid-size SaaS companies" not "developers"
- Assess market size using TAM/SAM/SOM framework — even a rough estimate reveals if the opportunity is worth pursuing
- Check for existing solutions: search Product Hunt, GitHub, Google, Reddit — if nothing exists, ask why (maybe the problem isn't real)
- If competitors exist, identify your unfair advantage: speed, price, UX, integration, niche focus, or distribution
- Apply the Build-Measure-Learn loop: define the riskiest assumption first, then design the smallest experiment to test it
- Design a Minimum Viable Experiment (MVE) before building an MVP — landing page, survey, concierge service, Wizard of Oz, or smoke test
- Estimate effort using T-shirt sizing: S (days), M (weeks), L (months), XL (quarters) — if it's XL, break it down or pivot
- Calculate the "cost of delay" — what happens if you wait 3 months? If nothing, it's not urgent enough
- Use the ICE scoring framework: Impact (1-10) × Confidence (1-10) × Ease (1-10) to compare multiple ideas
- Define success criteria BEFORE building: "If X people sign up in Y days, we continue. Otherwise, we pivot."
- Talk to at least 5 potential users before writing a single line of code — pattern-match their responses
- Check technical feasibility: are the APIs, data sources, and infrastructure available? Any regulatory blockers?
- Assess your team's capability: do you have the skills to build this, or will you spend 80% of time learning?
- Write a one-page brief: Problem, Solution, Target User, Unfair Advantage, Key Metric, Riskiest Assumption, First Experiment
- Set a kill criteria: "If we don't see [signal] by [date], we stop and move on"
- Consider the "regret minimization framework" — will you regret NOT trying this in 5 years?

## Examples
- "I want to build an AI code reviewer" → Check: GitHub Copilot, CodeRabbit, Sourcery exist. What's different? → Niche: focus on security-only reviews for regulated industries → MVE: offer manual code reviews to 10 companies, track if they'd pay
- "Should I build a Slack bot for standup meetings?" → Check: Geekbot, Standuply exist with thousands of users → Differentiation needed → MVE: run standups manually in Slack for 2 weeks, measure if the format you propose is better
- "I have an idea for a personal finance app" → Market is saturated (Mint, YNAB, Copilot) → Unless you have a specific niche (freelancers, crypto, specific country) → MVE: spreadsheet template shared with 50 people, track usage
- "Let's build an internal tool for tracking OKRs" → Check: do people actually update OKRs? → Talk to 5 managers → If they don't update existing tools, a new tool won't help → Pivot to: automated OKR tracking from existing data sources
- "I want to create a marketplace for freelance designers" → Two-sided marketplace = hard → MVE: manually match 10 clients with 10 designers via a Google Form, measure satisfaction and repeat usage

## Anti-patterns
- Building for 3 months before talking to a single potential user — validate the problem first
- Asking "Would you use this?" instead of "How do you solve this problem today?" — the first question gets polite lies
- Assuming your personal pain point is universal — you are not your user, validate with others
- Ignoring existing solutions because "mine will be better" — if 5 competitors exist and none succeeded, ask why
- Over-researching without ever building — analysis paralysis kills more ideas than bad execution
- Skipping the kill criteria — without a clear "stop" signal, zombie projects consume resources forever
- Validating with friends and family instead of actual target users — they'll tell you what you want to hear
- Confusing "interesting" with "valuable" — people find many things interesting but pay for few
