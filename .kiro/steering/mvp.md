---
inclusion: manual
description: "#mvp command: guided MVP building from idea to deployed prototype"
---

# MVP Builder

## Activation
User types `#mvp` to start guided MVP building from idea to deployed prototype.

## Step 1: Clarify Value Proposition
Ask the user:
- What problem are you solving? (one sentence)
- Who is the target user? (specific persona, not "everyone")
- What is the core value you deliver? (the one thing that matters)
- How is this different from existing solutions?
- Write a one-liner: "[Product] helps [user] do [thing] by [how]"

## Step 2: Select Stack
Based on the idea, recommend a minimal stack:
- Frontend: what's the simplest UI? (CLI, web app, mobile, API-only)
- Backend: what's the simplest server? (serverless, Express, FastAPI, none)
- Database: what's the simplest storage? (SQLite, JSON file, Postgres, none)
- Hosting: what's the fastest to deploy? (Vercel, Railway, Fly.io, GitHub Pages)
- Rule: pick technologies the user already knows — learning is not the goal

## Step 3: Scaffold the Project
- Create project structure with minimal boilerplate
- Set up version control (git init, .gitignore)
- Add a README with the one-liner and quick start
- Install only essential dependencies — resist adding "nice to haves"
- Get "hello world" running and deployed within 30 minutes

## Step 4: Build the Core Feature
- Identify the ONE feature that proves the value proposition
- Build only that feature — nothing else (no auth, no settings, no admin)
- Use hardcoded data where possible, real integrations only where essential
- Make it work end-to-end: user can experience the core value
- Timebox: 2-4 hours maximum for first working version

## Step 5: Deploy
- Deploy to a public URL (not localhost)
- Set up automatic deploys from main branch
- Add basic error tracking (Sentry free tier or console logging)
- Verify the deployed version works end-to-end
- Share the URL — if you can't share it, it's not an MVP

## Step 6: Share and Collect Feedback
- Share with 3-5 target users (not friends — actual potential users)
- Ask: "What did you expect to happen?" and "What confused you?"
- Track: did they complete the core action? Where did they drop off?
- Decide: iterate, pivot, or kill based on feedback
- Document learnings for next iteration
