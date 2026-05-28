---
trigger: manual
command: "#sprint"
description: "Sprint ceremony preparation — planning, review, retro, daily standup, action items"
globs: []
---

# Sprint Ceremony Preparation

## Activation
User types `#sprint` to prepare for sprint ceremonies.

## Step 1: Ceremony Selection
Ask the user which ceremony to prepare:
1. **Sprint Planning** — scope, capacity, commitment
2. **Daily Standup** — sync, blockers, flow
3. **Sprint Review** — demo, feedback, backlog update
4. **Sprint Retrospective** — inspect, adapt, improve
5. **Backlog Refinement** — estimate, clarify, decompose

## Step 2: Sprint Planning Preparation
If Sprint Planning selected:
- Calculate team capacity (available days × focus factor)
- Review velocity (last 3-6 sprints: low/avg/high)
- Ensure top backlog items are refined with acceptance criteria
- Identify sprint goal candidate (one clear objective)
- Pre-identify dependencies and risks
- Output: sprint planning agenda with capacity and candidate stories

## Step 3: Sprint Review Preparation
If Sprint Review selected:
- List completed stories (meeting Definition of Done)
- Prepare demo script: what to show, who demos, order
- Calculate: committed vs completed, sprint goal achieved?
- Prepare feedback questions for stakeholders
- Output: review agenda with demo plan and metrics

## Step 4: Retrospective Preparation
If Retrospective selected:
- Choose retro format (Start/Stop/Continue, 4Ls, Sailboat, Mad/Sad/Glad)
- Review previous retro action items — completed or not?
- Prepare safety check (anonymous 1-5)
- Gather sprint data: velocity, bugs, blockers, cycle time
- Output: retro agenda with format, data, and previous actions

## Step 5: Action Items
After any ceremony:
- Capture action items with owner and deadline
- Max 3 improvement actions per retro
- Track in sprint backlog or dedicated action board
- Review at next ceremony — accountability loop
