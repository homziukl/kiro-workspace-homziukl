---
inclusion: manual
description: "#automate command: automation design with ROI calculation and incremental building"
---

# Automation Design

## Activation
User types `#automate` to design and build an automation for a repetitive process.

## Step 1: Identify the Process
Ask the user:
- What process do you want to automate? (describe step by step)
- How often do you do it? (daily, weekly, monthly, on-demand)
- How long does it take each time? (minutes/hours)
- What triggers it? (schedule, event, manual action)
- Who does it today? (you, your team, multiple people)

## Step 2: Calculate ROI
Before building, verify it's worth automating:
- Time spent per occurrence × frequency per year = annual time cost
- Estimated build time for automation
- Break-even: build time ÷ time saved per occurrence = occurrences to break even
- Rule of thumb: if break-even is >1 year, reconsider (or simplify the automation)
- Factor in: error reduction, consistency, scalability, knowledge preservation
- xkcd 1205: "Is it worth the time?" — be honest

## Step 3: Map the Steps
Document the process in detail:
- List every step from trigger to completion
- For each step: input, action, output, decision points
- Identify which steps are deterministic (always the same) vs judgment calls
- Mark steps that interact with external systems (APIs, databases, files, email)
- Identify error scenarios: what can go wrong at each step?

## Step 4: Choose the Right Tool
Match complexity to tool:
- **Simple scripts**: bash/PowerShell/Python for file operations, data transforms
- **Scheduled tasks**: cron, Windows Task Scheduler, GitHub Actions
- **Workflow automation**: n8n, Zapier, Make for multi-step with APIs
- **Browser automation**: Playwright, Puppeteer for web interactions
- **Custom service**: when nothing off-the-shelf fits
- Rule: use the simplest tool that works — don't over-engineer

## Step 5: Build Incrementally
Don't automate everything at once:
- **v1**: automate the most repetitive/error-prone step only
- **v2**: add the next step, connect them
- **v3**: add error handling and notifications
- **v4**: add logging and monitoring
- Test each version with real data before adding more
- Keep a manual fallback — automation should assist, not trap you

## Step 6: Add Monitoring
Ensure the automation stays healthy:
- Log every run: start time, end time, success/failure, items processed
- Alert on failure: email, Slack, or dashboard notification
- Track metrics: run frequency, success rate, time saved
- Review monthly: is it still working? Still needed? Can it be improved?
- Document: write a runbook so someone else can maintain it
