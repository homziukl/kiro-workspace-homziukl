---
name: "MVP Builder"
version: "1.0.0"
description: "Rapid prototyping from idea to working MVP with stack selection, scaffolding, and minimum viable features"
tags:
  - mvp
  - prototype
  - rapid
  - scaffolding
  - ship
---

# MVP Builder

## When to use
Activate when the user wants to go from an idea to a working prototype as fast as possible. Use this skill when someone says "I want to build...", "let's prototype...", or needs to validate a concept with working software. Also useful when selecting a tech stack for a new project or scaffolding a greenfield application.

## Instructions
- Start by clarifying the core value proposition in one sentence — "What is the ONE thing this product does for the user?"
- Identify the single most important user flow (the "happy path") and build only that first
- Select the tech stack based on speed-to-ship, not perfection — prefer frameworks with batteries included (Next.js, Rails, Django, Laravel)
- Use a monolith architecture for MVPs — microservices are premature optimization at this stage
- Scaffold the project with the framework's CLI generator to get boilerplate out of the way instantly
- Use an ORM and managed database (Supabase, PlanetScale, Neon) to avoid infrastructure yak-shaving
- Implement authentication with a third-party provider (Clerk, Auth0, Supabase Auth) — never build auth from scratch for an MVP
- Use component libraries (shadcn/ui, Radix, Material UI) instead of custom CSS — ship ugly but functional
- Deploy to a platform with zero-config deployment (Vercel, Railway, Fly.io, Render) from day one
- Set up CI/CD immediately — even a simple GitHub Actions workflow that runs tests and deploys on push to main
- Write only critical-path tests: one happy-path E2E test and unit tests for business logic with edge cases
- Use feature flags (environment variables are fine for MVP) to hide incomplete features rather than branching
- Track one metric that proves or disproves your hypothesis — instrument it from day one
- Timebox the entire MVP to 1-2 weeks maximum — if it takes longer, the scope is too big
- Create a simple README with setup instructions so others can run it — this is your first documentation
- Use seed data or fixtures to make the demo compelling without requiring real user data
- Prefer server-side rendering for initial load speed and SEO — optimize later if needed
- Keep the database schema minimal — 3-5 tables maximum for a true MVP
- Use environment variables for all configuration — no hardcoded values, even in prototypes
- Plan for throwaway: write code that's easy to delete, not code that's perfect

## Examples
- "I want to build a tool that tracks daily habits" → Scaffold Next.js + Supabase, create habits table, build single-page CRUD with streak counter, deploy to Vercel, share link
- "Let's prototype a team standup bot for Slack" → Use Slack Bolt SDK, create /standup command, store responses in SQLite, deploy to Railway, install in test workspace
- "I need an internal dashboard for our metrics" → Scaffold with Retool or Next.js + Tremor, connect to existing database read-only, deploy behind VPN, share with team
- "Build me a landing page with waitlist" → Next.js + Tailwind + Resend for emails, single page with form, store emails in Supabase, deploy to Vercel in under 2 hours
- "I want to validate if people would pay for AI-powered code reviews" → Build a simple form that accepts GitHub PR URLs, call OpenAI API to generate review, display results, track conversion to "would you pay $X/month?"

## Anti-patterns
- Building a microservices architecture for an MVP — you don't have the traffic or team to justify it
- Spending more than 2 hours on authentication — use a managed provider
- Writing comprehensive test suites before validating the idea — you might throw the whole thing away
- Designing a perfect database schema with all future tables — start with 3-5 tables, migrate later
- Building a custom design system — use an existing component library
- Optimizing for scale before you have 10 users — premature optimization is the root of all evil
- Spending days on CI/CD pipeline configuration — a simple deploy-on-push workflow is enough
- Building admin panels before the core product works — use direct database access or a tool like Retool
