# Contributing to Kiro Power Agent

Built by one, improved by all.

## How to Contribute

### Add a New Skill

1. Create folder: `.kiro/skills/your-skill-name/`
2. Create `SKILL.md` with this format:

```markdown
---
name: "Your Skill Name"
version: "1.0.0"
description: "One sentence description"
tags:
  - tag1
  - tag2
---

# Your Skill Name

## When to use
[When should this skill be activated]

## Instructions
[Patterns, procedures, best practices]

## Examples
[Concrete usage examples]

## Anti-patterns
[What to avoid]
```

3. Update `.kiro/steering/skill-activation-map.md` with file pattern mapping
4. Update `.kiro/steering/index.md` with the new entry
5. Share with homziukl@amazon.com

### Add a New Command

1. Create `.kiro/steering/your-command.md` with:

```yaml
---
inclusion: manual
description: "What this command does"
---
```

2. Add the workflow steps in the file body
3. Update `index.md`

### Add a New MCP Bridge

1. Type `#create-bridge` in Kiro — the agent guides you through everything
2. Share the bridge code with homziukl@amazon.com

### Report Issues

- Missing skill for your domain? Let me know
- Command not working as expected? Describe what happened
- Have a better approach? Share it

## Contact

Łukasz Dzieciaszek (homziukl) — KTW3
homziukl@amazon.com
