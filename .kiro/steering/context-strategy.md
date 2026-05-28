---
inclusion: always
description: "Token management: lazy loading, compaction, session persistence"
---

# Context Strategy

## File Reading
- Prefer `readCode` over `readFile` (AST-based, handles large files)
- Use selectors (ClassName.methodName) instead of reading entire files
- Group multiple file reads in one `readMultipleFiles` call
- Use `grepSearch` when looking for specific patterns

## Lazy Loading
- Auto steering files load only when edited files match globs
- Skills load on-demand (only name/description at startup)
- Max 10 active MCP servers, max 80 tools

## Compaction
- Summarize long outputs instead of passing raw
- Compact after: research phase, milestone, debugging session
- Do NOT compact mid-implementation (lose variable names, file paths, state)

## Session Persistence
- Save architectural decisions to `.kiro/knowledge/session-context.md`
- Save lessons learned to `.kiro/knowledge/lessons.md`
- Check knowledge/ at session start to recover context
