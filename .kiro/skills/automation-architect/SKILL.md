---
name: "Automation Architect"
version: "1.0.0"
description: "Designing automation: identify repetitive processes, ROI of automation, n8n workflows, Zapier patterns, custom scripts, and browser automation"
tags:
  - automation
  - workflow
  - efficiency
  - roi
  - process
---

# Automation Architect

## When to use
Activate when someone wants to automate repetitive tasks, build workflow automations, or evaluate whether a process is worth automating. Use when you hear "I do this manually every day", "can we automate this?", "I'm spending hours on repetitive work", "n8n workflow", "Zapier", or "browser automation". Also useful for designing CI/CD pipelines, scheduled jobs, data processing pipelines, and notification systems.

## Instructions
- Start by identifying the candidate process: "What do you do repeatedly that feels like a waste of your time?" — list all steps, frequency, and time spent
- Calculate the ROI of automation: (time_saved_per_occurrence × frequency × hourly_cost) vs (build_time × hourly_cost + maintenance_cost) — use the XKCD "Is It Worth the Time?" chart as a sanity check
- Apply the "Rule of Three": if you've done something manually 3 times, it's time to automate. If you'll do it 3 more times, it's overdue
- Map the process before automating: input → steps → decision points → output → error handling — you can't automate what you don't understand
- Choose the right automation tool based on complexity: simple (cron + shell script), medium (n8n, Zapier, Make), complex (custom code + queue + scheduler)
- For n8n workflows: design with error handling nodes, use credentials store for secrets, add webhook triggers for real-time events, use the HTTP Request node for API integrations
- For Zapier/Make: use multi-step Zaps, add filters to avoid unnecessary triggers, use Paths for conditional logic, leverage built-in app integrations before custom webhooks
- For browser automation: use Playwright over Selenium (faster, more reliable), implement retry logic for flaky selectors, use page.waitForSelector() instead of arbitrary delays
- For custom scripts: use a task runner (Make, Just, Task) to organize scripts, add logging, implement idempotency (safe to run twice), and handle partial failures gracefully
- Design for failure: every automation should have error notifications (email, Slack, PagerDuty), retry logic with exponential backoff, and a manual fallback procedure
- Implement observability: log every automation run with timestamp, duration, success/failure, and items processed — you need to know when automations silently break
- Use environment variables for all configuration — never hardcode URLs, credentials, or thresholds in automation scripts
- Schedule automations during off-peak hours when possible — reduce contention with interactive users and batch operations efficiently
- Build automations incrementally: automate the most painful step first, verify it works, then add the next step — don't try to automate the entire process at once
- Document every automation: what it does, when it runs, what triggers it, what to do when it fails, and who owns it — undocumented automations become time bombs
- Review automations quarterly: are they still needed? Are they still working correctly? Can they be simplified or consolidated?
- Consider the human-in-the-loop pattern: automate 90% of the work but require human approval for critical decisions (e.g., auto-generate the report, but require manual review before sending)

## Examples
- "I manually copy data from a spreadsheet to our database every Monday" → n8n workflow: Google Sheets trigger (on change) → Transform node (map columns) → Database node (upsert rows) → Slack notification (success/failure). ROI: 2 hours/week saved, 15 minutes to build
- "I check 5 dashboards every morning for anomalies" → Custom script: fetch metrics from each dashboard API, compare against thresholds, send Slack summary with only anomalies. Schedule with cron at 7am. ROI: 30 min/day saved
- "I need to onboard new team members with 15 manual steps" → Zapier: HR system trigger (new hire) → Create accounts (Google, Slack, GitHub) → Send welcome email with checklist → Schedule 1:1 meetings → Notify manager. ROI: 3 hours per hire saved
- "I scrape competitor pricing weekly from 10 websites" → Playwright script: navigate to each site, extract prices, save to CSV, compare with last week, email diff report. Run weekly via GitHub Actions. ROI: 4 hours/week saved, 2 hours to build
- "Our deploy process has 8 manual steps" → GitHub Actions workflow: run tests → build Docker image → push to registry → deploy to staging → run smoke tests → wait for approval → deploy to production → notify team. ROI: eliminates human error + saves 1 hour per deploy

## Anti-patterns
- Automating a process you don't fully understand — you'll automate the bugs and workarounds too
- Building complex automation for a task you do once a month for 5 minutes — the ROI doesn't justify it
- Not adding error handling — silent failures are worse than manual processes because nobody notices until it's too late
- Hardcoding credentials in automation scripts — use secrets managers, environment variables, or credential stores
- Automating without logging — when it breaks (and it will), you need to know what happened and when
- Building a Rube Goldberg machine when a simple cron job would suffice — match tool complexity to problem complexity
- Not documenting the automation — when you leave the team, nobody will know what it does or how to fix it
- Automating a broken process — fix the process first, then automate the fixed version
