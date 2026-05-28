---
trigger: manual
command: "#onboard"
description: "Role-specific onboarding plan — 30/60/90 day plan, buddy system, first-week checklist"
globs: []
---

# Onboarding Plan

## Activation
User types `#onboard` to generate a role-specific onboarding plan.

## Step 1: New Hire Context
Ask the user:
- What role? (engineer, PM, manager, designer, etc.)
- What level? (junior, mid, senior, lead, manager)
- Which team?
- Start date?
- Any special context? (remote, different timezone, internal transfer)

## Step 2: Pre-Day 1 Checklist
Generate manager preparation checklist:
- Equipment and accounts setup
- Buddy assignment
- Welcome message
- First week calendar
- 30/60/90 plan draft
- Team introduction plan

## Step 3: 30/60/90 Day Plan
Generate role-specific plan:

### Days 1-30: Learn
- Role-specific onboarding tasks
- Key people to meet (1:1 list)
- Documentation and systems to learn
- First small deliverable
- Milestone: can explain team mission and processes

### Days 31-60: Contribute
- Independent task delivery
- Cross-functional relationship building
- Code reviews / process participation
- Improvement opportunity identification
- Milestone: delivering at ~70% velocity

### Days 61-90: Own
- Own a feature/area/process end-to-end
- Lead a small initiative
- Contribute to team rituals (on-call, reviews)
- Document tribal knowledge
- Milestone: fully productive and autonomous

## Step 4: Buddy Assignment
Recommend buddy criteria and responsibilities:
- Same team, similar role, 6+ months tenure
- Daily check-in (week 1), weekly (weeks 2-12)
- Cultural guide, technical navigator, safe space

## Step 5: Generate Plan
Output complete onboarding package:
- Pre-Day 1 checklist for manager
- First week schedule (day by day)
- 30/60/90 plan with milestones
- Buddy assignment brief
- Day 30 feedback survey template
