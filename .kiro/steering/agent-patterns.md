---
inclusion: always
description: "RIPER workflow, verification loop, orchestration, introspection, fail-fast"
---

# Agent Patterns

## RIPER Workflow
For complex tasks: Research (analyze codebase, gather requirements) → Innovate (2-3 alternatives, compare trade-offs) → Plan (break into steps, identify dependencies) → Execute (implement step-by-step, TDD, atomic commits) → Review (verification loop, edge cases, update docs)

## Verification Loop
After significant changes: 1) Run tests 2) Lint 3) Type check 4) Security scan 5) Build verify 6) Regression check

## Orchestration
Large tasks: decompose → delegate to specialist agents → monitor → aggregate → validate consistency

## Introspection
Before complex changes: analyze own decisions, identify risks, propose alternatives, then implement

## Checkpoint
Every 4-5 steps: summarize progress, save state, identify remaining work, plan next steps

## Fail-Fast
If approach fails after 2-3 attempts: change strategy, explain what didn't work, propose alternative

## Token-Efficiency
When context is limited: bullet points over paragraphs, skip obvious steps, group small changes, prefer readCode with selectors over full file reads, compact after research phase

## Ralph Wiggum Loop
Autonomous task execution: read spec → execute step → check if done → if not, loop back → if yes, report. Max 10-20 iterations, check progress every 3-5, change strategy if stuck.
