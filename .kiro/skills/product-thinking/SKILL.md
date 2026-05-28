---
name: "Product Thinking"
version: "1.0.0"
description: "Product mindset: user personas, user stories, feature prioritization (RICE, ICE), roadmap, Jobs-to-be-Done, and outcome-driven innovation for internal tools"
tags:
  - product
  - personas
  - roadmap
  - prioritization
  - jtbd
---

# Product Thinking

## When to use
Activate when someone needs to think about their project as a product — whether it's a customer-facing application, an internal tool, a developer platform, or an open source library. Use when you hear "what should we build next?", "how do I prioritize features?", "who is this for?", "user stories", "roadmap", or "Jobs-to-be-Done". Essential for anyone building something that other people will use, even if those people are teammates.

## Instructions
- Start with the user, not the technology: "Who will use this? What are they trying to accomplish? What frustrates them today?" — write it down before touching code
- Create user personas with specificity: name, role, goals, frustrations, technical skill level, and the context in which they use your product — "Senior engineer at a 50-person startup who deploys 10 times a day" not "developer"
- Apply Jobs-to-be-Done (JTBD) framework: "When [situation], I want to [motivation], so I can [expected outcome]" — this reveals the real need behind feature requests
- Write user stories in the standard format: "As a [persona], I want [action], so that [benefit]" — every story must have acceptance criteria that define "done"
- Prioritize features using RICE scoring: Reach (how many users) × Impact (how much value, 0.25-3) × Confidence (how sure, 0-100%) ÷ Effort (person-weeks) — stack rank by score
- Alternatively use ICE scoring for faster prioritization: Impact (1-10) × Confidence (1-10) × Ease (1-10) — simpler but less rigorous than RICE
- Build a roadmap with three horizons: Now (this sprint/month, committed), Next (next quarter, planned), Later (future, exploratory) — avoid committing to specific dates for Later items
- Apply the Kano Model to categorize features: Must-have (expected, causes dissatisfaction if missing), Performance (more is better, linear satisfaction), Delighter (unexpected, creates excitement)
- Measure outcomes, not outputs: "reduced onboarding time from 3 days to 4 hours" matters more than "shipped 15 features this quarter"
- Define success metrics for every feature BEFORE building: what number will change if this feature works? How will you measure it?
- Use the "5 Whys of Feature Requests": when someone asks for a feature, ask why 5 times to uncover the real need — often the solution is different from the request
- For internal tools: treat your colleagues as customers — interview them, observe their workflows, measure their pain points, and iterate based on feedback
- Apply the 80/20 rule: 80% of user value comes from 20% of features — identify and perfect that 20% before expanding scope
- Create a feedback loop: ship → measure → learn → iterate — the roadmap should change based on what you learn from real usage
- Say "no" to features that don't align with the product vision — a focused product that does 3 things well beats a bloated product that does 30 things poorly
- Map the user journey end-to-end: awareness → onboarding → first value → habit → advocacy — identify where users drop off and fix those points first
- Use outcome-driven innovation: list all the jobs users are trying to do, measure how important each job is and how satisfied users are with current solutions, then target high-importance + low-satisfaction jobs

## Examples
- "I'm building an internal dashboard, what features should I prioritize?" → Interview 5 users, identify top 3 JTBD, score candidate features with RICE, build the highest-scoring feature first, measure adoption after 1 week
- "We have 50 feature requests in our backlog" → Categorize using Kano Model (must-have vs nice-to-have), score with RICE, cut anything below the effort threshold, create a Now/Next/Later roadmap, communicate to stakeholders
- "How do I write good user stories for our API?" → "As a backend developer integrating payments, I want to test webhook delivery locally, so that I can verify my error handling without deploying to staging." Acceptance criteria: CLI command to trigger test webhooks, configurable payload, response logging
- "Nobody uses the internal tool I built" → Map the user journey: is onboarding too complex? Is the first-value moment too far away? Interview 3 non-users: what stopped them? Simplify the critical path to first value
- "Should we build feature X or feature Y?" → Define success metrics for each. Score with RICE. Consider: which one teaches us more about our users? Which one is reversible if wrong? Build the one with higher learning value if scores are close

## Anti-patterns
- Building features because a loud stakeholder demanded them without validating with actual users — the loudest voice isn't always the most representative
- Prioritizing by gut feeling instead of a framework — RICE/ICE exist to remove bias from prioritization decisions
- Shipping features without measuring their impact — if you don't measure, you can't learn, and you'll keep building the wrong things
- Creating a roadmap and treating it as a contract — roadmaps are living documents that should change as you learn
- Confusing "users asked for it" with "users need it" — users describe solutions, not problems. Your job is to understand the underlying need
- Building for edge cases before the core experience works — perfect the happy path first, then handle exceptions
- Ignoring internal tools because "they're not products" — internal tools with bad UX waste hundreds of hours across the organization
- Planning 12 months of features in detail — the further out you plan, the more wrong you'll be. Plan in detail for 1-2 sprints, directionally for the quarter
