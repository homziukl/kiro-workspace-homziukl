---
name: "Ecosystem Builder"
version: "1.0.0"
description: "Building AI ecosystems like Kiro Power Agent: skills, agents, hooks, steering files, and meta-skill for creating new ecosystem components"
tags:
  - ecosystem
  - meta
  - skills
  - agents
  - kiro
---

# Ecosystem Builder

## When to use
Activate when someone wants to build, extend, or maintain an AI agent ecosystem — a collection of skills, agents, steering files, hooks, and knowledge bases that work together as a coherent system. Use when you hear "I want to create a new skill", "add an agent", "build an ecosystem like this one", "how do I extend the system?", or when designing meta-architectures for AI-assisted workflows. This is the skill for building the tools that build things.

## Instructions
- Start by mapping the ecosystem's domain: what problem space does it cover? Who are the users? What workflows does it support?
- Design the skill taxonomy first: group skills into domains (e.g., Engineering, Management, Content, Operations) — each domain should have 10-30 skills
- Every skill MUST follow the standard SKILL.md format: frontmatter (name, version, description, tags), then sections: When to use, Instructions (10-20 bullets), Examples (3-5), Anti-patterns (5-8)
- Create agents as orchestrators that combine multiple skills for complex workflows — an agent should activate 3-8 skills depending on the task
- Agent YAML files define: name, description, tools (skills to activate), system prompt (personality and behavior), and delegation rules
- Design steering files as always-on guidance that loads automatically based on context — file patterns, project type, or user role
- Build hooks for automation: file-change triggers (lint on save), prompt-submit triggers (pre-flight checks), and manual triggers (user commands)
- Create a skill-activation-map that maps file patterns and context keywords to relevant skills — this is the routing layer of the ecosystem
- Maintain an index file that catalogs all components: skills (with descriptions and tags), agents (with capabilities), steering files (with activation rules)
- Use knowledge files (.kiro/knowledge/) for persistent state: user profiles, session context, lessons learned, and project-specific data
- Follow the Holistic Integration Protocol when adding any new component: update skill-activation-map → update index → ensure SKILL.md is complete → connect to agents → log in lessons
- Design for composability: skills should be independent units that agents can mix and match — avoid tight coupling between skills
- Version all components (semver in frontmatter) — this enables tracking changes and rolling back if a skill update causes issues
- Test new skills by activating them in isolation first, then testing them as part of agent workflows
- Create meta-commands (#tour, #help, #status) that help users discover and navigate the ecosystem
- Document the ecosystem architecture: how components connect, how routing works, how to add new components
- Plan for growth: design the taxonomy so new skills slot into existing domains without restructuring
- Use tags consistently across skills — tags power discovery and activation, so maintain a controlled vocabulary

## Examples
- "I want to add a new skill for database optimization" → Create `.kiro/skills/database-optimization/SKILL.md` with standard format, add to skill-activation-map (trigger on `*.sql`, `migrations/**`), connect to `database-reviewer` agent, update index
- "Build an agent for security reviews" → Create `.kiro/agents/security-reviewer.yaml`, configure it to activate: security-review, penetration-testing, supply-chain-security, license-checker skills, define system prompt with security-first personality
- "I want file-change hooks that auto-lint" → Create hook: eventType=fileEdited, filePatterns="*.ts,*.tsx", hookAction=runCommand, command="npx eslint --fix {file}"
- "Design an ecosystem for a data engineering team" → Domains: Data Pipeline (ETL, streaming, quality), Infrastructure (Airflow, Spark, dbt), Governance (lineage, catalog, privacy), Monitoring (data quality alerts, SLA tracking). Create 15-20 skills, 3-4 agents, 5 steering files
- "Extend the ecosystem with a new domain for legal/compliance" → Create skills: contract-reviewer, gdpr-compliance, license-checker, policy-generator. Create agent: legal-advisor. Add steering: compliance-check. Update activation map with legal-related file patterns and keywords

## Anti-patterns
- Creating skills that are too broad ("do everything") or too narrow ("only works for one specific case") — aim for focused but reusable
- Building agents that activate 20+ skills — this overloads context and reduces quality. Keep it to 3-8 skills per agent
- Skipping the skill-activation-map update — without routing, new skills are invisible to the system
- Writing skills without the Anti-patterns section — knowing what NOT to do is as valuable as knowing what to do
- Creating duplicate skills with overlapping responsibilities — check the index before creating new skills
- Hardcoding user-specific information in skills — use knowledge files and user profiles for personalization
- Building a complex ecosystem without documentation — if you can't explain how it works, nobody else can extend it
- Ignoring the feedback loop — track which skills are activated, which are never used, and prune or improve accordingly
