---
name: "Hackathon Mode"
version: "1.0.0"
description: "Hackathon workflow with timeboxing, scope cutting, demo prep, and maximum output in minimum time"
tags:
  - hackathon
  - timebox
  - speed
  - demo
  - ship
---

# Hackathon Mode

## When to use
Activate when the user is in a hackathon, sprint demo, or any time-constrained building session where shipping something impressive in hours matters more than code quality. Use when someone says "I have 24 hours to build...", "hackathon project", or "need a demo by tomorrow". Also useful for internal innovation days and proof-of-concept sprints.

## Instructions
- First 30 minutes: define the demo moment — what will you show on stage that makes people say "wow"? Work backwards from that
- Scope ruthlessly: pick ONE feature that demonstrates the core idea, cut everything else — you can fake the rest
- Choose the stack you know best, not the one that's "right" — hackathons reward speed of execution, not architectural purity
- Use hardcoded data, mock APIs, and fake backends where the audience won't see — the demo is what matters
- Build the UI first if the project is visual — judges and audiences respond to what they can see
- Use pre-built templates and boilerplates — create-next-app, create-react-app, cookiecutter, Rails generators
- Leverage AI coding assistants aggressively — generate boilerplate, UI components, and utility functions
- Deploy early and deploy often — have a live URL within the first 2 hours, even if it shows "Hello World"
- Create a compelling demo script: problem statement (30s) → solution demo (2-3 min) → impact/vision (30s)
- Record a backup video of your demo in case live demo fails — Murphy's Law applies double at hackathons
- Use tunneling (ngrok, Cloudflare Tunnel) if you need to demo from localhost
- Commit frequently with descriptive messages — you may need to rollback quickly
- If stuck on a bug for more than 15 minutes, work around it — duct tape solutions are fine
- Prepare 3 talking points that explain why your project matters beyond the technology
- Add a catchy project name and logo (use an AI image generator) — branding matters for judging
- Practice the demo at least twice before presenting — timing and flow matter
- Have a "plan B" feature ready in case your main feature breaks during the demo
- Use WebSockets or polling for real-time effects that impress audiences
- Add animations and transitions — they make demos feel polished even when the code isn't
- Keep a "parking lot" list of ideas you cut — mention them as "future work" in the pitch

## Examples
- 24-hour hackathon: "AI meeting summarizer" → Use Whisper API for transcription + GPT for summary, build simple upload UI with Next.js, deploy to Vercel, demo with a pre-recorded meeting
- 4-hour sprint: "Team mood tracker" → Slack bot that asks daily mood (emoji reaction), stores in SQLite, shows chart with Chart.js, deploy to Railway
- Demo day: "Smart expense categorizer" → Upload receipt photo, use GPT-4 Vision to extract data, display in a clean table, hardcode the ML model response for reliability
- Internal innovation day: "Codebase knowledge graph" → Parse git log + file structure, visualize with D3.js force graph, make it interactive, deploy as static site
- Weekend project: "Personal CRM" → Next.js + Supabase, contact list with notes and reminders, import from CSV, deploy to Vercel with auth

## Anti-patterns
- Spending the first 3 hours debating architecture — decide in 15 minutes and start building
- Trying to learn a new framework during the hackathon — use what you already know
- Building a complete backend when a JSON file or hardcoded data would suffice for the demo
- Perfectioning the UI pixel by pixel — "good enough" is the standard, ship it
- Not having a deployable version until the last hour — deploy early, iterate
- Skipping demo preparation — a mediocre project with a great demo beats a great project with a bad demo
- Working alone on everything — divide and conquer, even in a team of two
- Ignoring the judging criteria — build what scores points, not what's technically interesting to you
