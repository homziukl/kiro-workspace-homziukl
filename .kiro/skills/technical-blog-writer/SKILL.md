---
name: "Technical Blog Writer"
version: "1.0.0"
description: "Tutorial structure, code samples, progressive complexity, developer audience targeting"
tags:
  - blog
  - technical-writing
  - tutorial
  - content
  - developer
---

# Technical Blog Writer

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik pisze artykuł techniczny lub tutorial na blog
- Potrzebna jest struktura artykułu z code samples i progressive complexity
- Tworzenie dokumentacji w formie artykułu (how-to, guide, deep-dive)
- Pisanie porównań technologii (X vs Y)
- Tworzenie case study lub postmortem w formie artykułu

## Instrukcje

### Article Types and Structures

#### Tutorial ("How to X")
```
1. Introduction — what we're building, why it matters, prerequisites
2. Setup — tools, dependencies, project structure
3. Step-by-step implementation — each step with code + explanation
4. Testing — verify it works
5. Common issues — troubleshooting section
6. Next steps — how to extend, related topics
```

#### Deep-Dive ("Understanding X")
```
1. Hook — why this topic matters, common misconceptions
2. Fundamentals — core concepts explained simply
3. How it works — internals, architecture, flow diagrams
4. Practical implications — what this means for your code
5. Advanced patterns — edge cases, optimization, trade-offs
6. Conclusion — key takeaways, further reading
```

#### Comparison ("X vs Y")
```
1. Context — when would you choose between X and Y?
2. Overview — brief intro to both technologies
3. Comparison table — features, performance, ecosystem, learning curve
4. Use cases — when to use X, when to use Y, when either works
5. Migration — switching from one to the other
6. Verdict — opinionated recommendation with reasoning
```

### Code Sample Best Practices
- Every code sample must be **runnable** — no pseudo-code in tutorials
- Show the **complete** file for the first example, then diffs for subsequent changes
- Use syntax highlighting with language annotation (```typescript, ```python)
- Add comments explaining the "why", not the "what"
- Progressive complexity: simple example first, then add features incrementally
- Include both the code AND the expected output

```typescript
// ✅ Good: complete, runnable, commented
import express from 'express';

const app = express();

// Parse JSON request bodies — needed for POST/PUT endpoints
app.use(express.json());

// Health check endpoint — useful for monitoring and load balancers
app.get('/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

app.listen(3000, () => {
  console.log('Server running on http://localhost:3000');
});

// Output: Server running on http://localhost:3000
// GET /health → { "status": "ok", "timestamp": "2024-01-15T10:30:00.000Z" }
```

### Progressive Complexity Pattern
1. **Minimal example**: simplest possible version that works (10-20 lines)
2. **Add one feature**: error handling, validation, or configuration
3. **Production-ready**: logging, testing, environment variables, edge cases
4. **Advanced**: performance optimization, scaling, monitoring

### Writing for Developers
- Assume technical competence but not domain expertise
- Define acronyms on first use: "SPA (Single Page Application)"
- Link to official docs for deep dives on tangential topics
- Use "we" to create collaborative tone: "Let's add error handling"
- Be opinionated — developers prefer "use X because Y" over "you could use X or Y or Z"
- Include a TL;DR at the top for experienced developers who want the quick answer

### Article Quality Checklist
- [ ] Clear title with primary keyword
- [ ] TL;DR or summary at the top
- [ ] Prerequisites listed (language version, tools, knowledge)
- [ ] All code samples are runnable and tested
- [ ] Progressive complexity (simple → advanced)
- [ ] Diagrams or visuals for complex concepts
- [ ] Common pitfalls / troubleshooting section
- [ ] Links to source code (GitHub repo)
- [ ] Further reading / related articles

## Przykłady

### Example: Tutorial article opening
```markdown
# Building a REST API with Express and TypeScript

**TL;DR**: We'll build a type-safe REST API with Express, TypeScript,
and Zod validation. Full source code on [GitHub](link).

## Prerequisites
- Node.js 18+ installed
- Basic TypeScript knowledge
- Familiarity with REST concepts

## What We're Building
A task management API with CRUD operations, input validation,
and error handling. By the end, you'll have a production-ready
API structure you can extend for any project.
```

## Anty-wzorce

1. **No runnable code**: showing snippets that can't be copy-pasted and run
2. **Missing prerequisites**: assuming readers have specific tools installed
3. **Giant code blocks**: 100+ lines without explanation — break into smaller pieces
4. **No output shown**: showing code without expected results
5. **Outdated examples**: using deprecated APIs or old syntax
6. **No error handling**: tutorials that only show the happy path
7. **"Just use X"**: recommending tools without explaining why or showing alternatives
