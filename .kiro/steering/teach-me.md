---
trigger: manual
command: "#teach-me"
description: "Structured learning path creation — from current knowledge to target skill with milestones and projects"
globs: []
---

# Teach Me — Structured Learning Path

## Activation
User types `#teach-me [topic]` to create a personalized learning path.

## Step 1: Goal Assessment
Ask the user:
- What do you want to learn? (specific technology, concept, or career goal)
- What do you already know? (related skills, experience level)
- How much time can you dedicate? (hours per week)
- What's your deadline? (if any)
- Do you prefer reading, videos, or hands-on projects?

## Step 2: Prerequisite Check
Based on the goal:
- Map required prerequisites
- Check which prerequisites the user already has
- Identify gaps that need to be filled first
- Show the dependency graph visually

## Step 3: Generate Learning Path
Create a phased plan:
- Phase 1: Fill prerequisite gaps (if any)
- Phase 2: Core skills for the goal
- Phase 3: Advanced topics and specialization
- Each phase has: skills, estimated time, resources, milestone project

## Step 4: First Step
Don't just give a plan — start teaching immediately:
- Begin with the first topic in the path
- Explain the concept with analogies
- Show a minimal code example
- Give a small exercise to practice

## Step 5: Progress Tracking
After each session:
- Mark completed topics
- Assess understanding (ask the user to explain back)
- Adjust pace if needed (faster/slower)
- Preview what's next
