---
name: "Reverse Engineering"
version: "1.0.0"
description: "Analyzing existing tools and projects: how it works, architecture extraction, pattern recognition, what to copy, what to improve, and competitive analysis for tools"
tags:
  - reverse-engineering
  - analysis
  - architecture
  - patterns
  - learning
---

# Reverse Engineering

## When to use
Activate when someone wants to understand how an existing tool, library, product, or system works — either to learn from it, build something similar, integrate with it, or improve upon it. Use when you hear "how does X work?", "I want to build something like Y", "what patterns does Z use?", "competitive analysis", or "let me understand this codebase". Also useful for evaluating open source libraries before adopting them and for learning architecture patterns from production systems.

## Instructions
- Start with the user-facing behavior: use the tool as a user first — what does it do? What's the workflow? What's the experience? Document the observable behavior before looking at internals
- Map the public API surface: endpoints, CLI commands, configuration options, input/output formats — this reveals the design decisions and mental model of the creators
- Analyze the project structure: directory layout, module boundaries, dependency graph — this reveals the architecture without reading a single line of code
- Read the README, docs, and CHANGELOG first — the creators already documented their design decisions, trade-offs, and evolution
- Identify the core abstraction: every well-designed system has one central concept that everything else revolves around — find it (e.g., React's component, Git's commit, Docker's container)
- Trace a single request end-to-end: from user input to final output, follow the code path through every layer — this reveals the actual architecture, not the documented one
- Analyze the dependency tree: what libraries does it use? Why those specific ones? What do they reveal about the technical challenges? (e.g., using a specific parser library reveals parsing is a core challenge)
- Study the test suite: tests reveal intended behavior, edge cases the authors worried about, and the boundaries of the system — often more informative than documentation
- Look at the git history: when was the project started? How has it evolved? What were the major refactors? What patterns were abandoned? `git log --oneline --graph` tells a story
- Identify patterns worth copying: naming conventions, error handling approach, configuration management, plugin architecture, testing strategy — steal the good ideas
- Identify patterns to improve: what are users complaining about? (check GitHub Issues, Reddit, Stack Overflow) What's missing? Where is the documentation lacking?
- Analyze performance characteristics: how does it handle scale? What are the bottlenecks? Use profiling tools, benchmarks, or load tests to understand limits
- Map the extension points: how do users customize or extend the tool? Plugins, middleware, hooks, configuration — this reveals the flexibility of the architecture
- Compare with alternatives: create a feature matrix comparing 3-5 similar tools across dimensions that matter to your use case (performance, DX, ecosystem, maintenance, license)
- Document your findings in a structured format: Overview, Architecture, Key Patterns, Strengths, Weaknesses, Lessons Learned — this becomes a reference for your own design decisions
- Look for the "why" behind unusual decisions: if something seems weird, there's usually a reason — check git blame, PR discussions, or design docs for context

## Examples
- "How does Next.js handle routing?" → Analyze: file-system based routing in app/ directory, React Server Components for server-side rendering, middleware.ts for request interception, layout.tsx for nested layouts. Pattern: convention over configuration. Lesson: file-system routing eliminates boilerplate but limits flexibility
- "I want to build a CLI tool like the Vercel CLI" → Analyze: uses Commander.js for argument parsing, chalk for colors, ora for spinners, conf for config storage. Architecture: commands/ directory with one file per command, shared utils for API calls. Pattern worth copying: progressive disclosure (simple by default, --verbose for details)
- "What makes SQLite so reliable?" → Analyze: extensive test suite (100% branch coverage), WAL mode for concurrent reads, single-file database, zero-configuration. Key pattern: "testing is more important than the code itself" — their test suite is 600x larger than the source code
- "Evaluate Prisma vs Drizzle for our project" → Feature matrix: type safety (both strong), query builder (Prisma: abstracted, Drizzle: SQL-like), migrations (Prisma: managed, Drizzle: manual), performance (Drizzle: closer to raw SQL), bundle size (Drizzle: smaller). Decision: Drizzle for performance-critical APIs, Prisma for rapid development
- "How does this legacy codebase work?" → Start with entry point (main.py, index.ts), trace the startup sequence, map the module dependency graph, identify the data flow, document the implicit conventions, create an architecture diagram that doesn't exist yet

## Anti-patterns
- Copying code without understanding why it was written that way — you'll copy the bugs and workarounds along with the good parts
- Analyzing only the latest version without understanding the evolution — the git history reveals why decisions were made and what was tried before
- Focusing only on the code and ignoring the ecosystem (docs, community, issues, PRs) — the community around a tool is as important as the code
- Reverse engineering to create a clone without adding value — if you can't improve on the original, contribute to it instead
- Spending weeks analyzing when a few hours would give you 80% of the understanding — diminishing returns apply to analysis too
- Ignoring license terms when studying open source code — understanding how something works is fine, but copying code requires license compliance
- Assuming the architecture you see is intentional — many codebases evolved organically and contain accidental complexity that shouldn't be replicated
- Only looking at successful projects — failed projects and abandoned approaches teach you what NOT to do, which is equally valuable
