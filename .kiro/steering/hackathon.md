---
inclusion: manual
description: "#hackathon command: hackathon mode activation with timeboxed building and demo prep"
---

# Hackathon Mode

## Activation
User types `#hackathon` to activate hackathon mode — maximum output in minimum time.

## Step 1: Define the Demo Moment
Ask the user:
- What will you SHOW at the end? (not describe — show)
- What is the "wow moment" that makes judges/audience react?
- How long is the demo? (typically 3-5 minutes)
- Write one sentence: "We will demo [action] that shows [impact]"
- Everything you build serves this demo moment — nothing else

## Step 2: Scope Cut Ruthlessly
- List everything you COULD build
- Cross out everything that isn't visible in the demo
- Cross out everything that can be faked (hardcoded data, mock APIs)
- What remains is your build list — if it's more than 3 items, cut more
- Rule: if in doubt, cut it. You can always add later, you can't add time

## Step 3: Timebox the Build
Break remaining time into blocks:
- **10% Setup**: scaffold project, deploy pipeline, get "hello world" live
- **60% Core Build**: the one feature that IS the demo
- **15% Polish**: make the demo path look good (only the demo path)
- **15% Demo Prep**: script, practice, backup plan
- Set alarms for each block — when time's up, move on regardless

## Step 4: Build Fast
- Use templates, boilerplate, and generators — don't write from scratch
- Copy-paste from docs, not memory — speed over elegance
- No tests, no error handling, no edge cases — demo path only
- Commit every 15 minutes — small working increments
- If stuck for >10 minutes: simplify, fake it, or skip it

## Step 5: Deploy Early and Often
- Deploy after setup (even if it's just a landing page)
- Deploy after each major feature — never demo from localhost
- Have a fallback: screenshots, video recording, or slides if live demo fails
- Test the demo on the actual device/screen you'll present on

## Step 6: Prepare the Demo Script
Write a tight script:
- **Hook** (15 sec): state the problem in one sentence
- **Solution** (30 sec): explain your approach
- **Live Demo** (2-3 min): walk through the wow moment
- **Impact** (30 sec): why this matters, what's next
- Practice twice. Time it. Cut anything over the limit.
- Prepare for "what if it breaks" — have a backup flow ready
