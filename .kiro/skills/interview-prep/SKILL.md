---
name: "Interview Prep"
version: "1.0.0"
description: "System design, behavioral (STAR), coding challenges, LP alignment, mock interviews"
tags:
  - interview
  - system-design
  - behavioral
  - star-method
  - coding-challenge
  - mock-interview
---

# Interview Prep

## Kiedy używać
Aktywuj ten skill gdy:
- Przygotowanie do rozmowy kwalifikacyjnej (technicznej lub behawioralnej)
- Mock interview: system design, behavioral, coding, bar raiser
- Przygotowanie STAR stories pod Leadership Principles
- Ćwiczenie coding challenges z wyjaśnieniem podejścia
- Komenda `#interview` aktywuje mock interview session

## Instrukcje

### Interview Types & Preparation

| Type | Duration | Focus | Preparation |
|------|----------|-------|-------------|
| Behavioral | 45-60 min | STAR stories, LP alignment | 10-15 stories covering all LPs |
| System Design | 45-60 min | Architecture, trade-offs | Practice 10+ designs end-to-end |
| Coding | 45-60 min | Algorithms, data structures | 100+ LeetCode (medium focus) |
| Bar Raiser | 60 min | Deep behavioral + LP | Strongest stories, deep follow-ups |
| Hiring Manager | 45 min | Team fit, motivation, growth | Research team, prepare questions |

### Behavioral Interview (STAR Method)
```
STAR Structure:
  S — Situation: When, where, what was happening (2-3 sentences, 15%)
  T — Task: YOUR specific responsibility (1-2 sentences, 10%)
  A — Action: What YOU did, step by step (4-6 sentences, 60%)
  R — Result: Quantified outcome, business impact (2-3 sentences, 15%)

Key rules:
- Use "I", not "we" — interviewer wants YOUR contribution
- Quantify results: "reduced latency by 40%", "saved $200K/year"
- Show decision-making: "I chose X over Y because..."
- Include learnings: "If I did it again, I would..."
```

### Story Bank — LP Coverage Matrix
```markdown
| Story | Primary LP | Secondary LP | Level | Strength |
|-------|-----------|-------------|-------|----------|
| Migrated auth system | Ownership | Dive Deep | L5 | Strong |
| Resolved team conflict | Earn Trust | Have Backbone | L5 | Strong |
| Built ML pipeline | Invent & Simplify | Think Big | L6 | Moderate |
| Reduced costs 40% | Frugality | Deliver Results | L5 | Strong |
```

Target: 2-3 stories per LP, each demonstrating different situations.

### System Design Interview Framework
```
Step 1: CLARIFY (5 min)
  - Functional requirements: "What should the system do?"
  - Non-functional: scale, latency, availability, consistency
  - Constraints: budget, team size, timeline
  - "Let me confirm: we're building X that handles Y users with Z latency?"

Step 2: ESTIMATE (5 min)
  - Users: DAU, peak QPS
  - Storage: data size × retention period
  - Bandwidth: request size × QPS
  - "At 10M DAU with 10 requests/day, we need ~1K QPS, peaking at 3K"

Step 3: HIGH-LEVEL DESIGN (10 min)
  - Draw major components: clients, LB, API, services, DB, cache
  - Data flow: how does a request travel through the system?
  - "Let me start with the happy path for the core use case"

Step 4: DEEP DIVE (15-20 min)
  - Pick 2-3 components to detail (interviewer may guide)
  - Database schema, API design, caching strategy
  - Trade-offs: "We could use X for consistency or Y for availability"

Step 5: SCALE & OPTIMIZE (5-10 min)
  - Bottlenecks: what breaks at 10x scale?
  - Solutions: sharding, caching, CDN, async processing
  - Monitoring: how do we know it's healthy?
```

### Coding Interview Strategy
```
Step 1: UNDERSTAND (2-3 min)
  - Restate the problem in your own words
  - Ask clarifying questions (edge cases, constraints, input size)
  - Confirm with examples: "For input [1,2,3], output should be 6?"

Step 2: PLAN (3-5 min)
  - Think aloud: "I'm considering two approaches..."
  - State time/space complexity before coding
  - Get interviewer buy-in: "Shall I proceed with approach X?"

Step 3: CODE (15-20 min)
  - Write clean, readable code (not pseudo-code)
  - Use meaningful variable names
  - Talk through your logic as you write

Step 4: TEST (5 min)
  - Walk through with a simple example
  - Test edge cases: empty input, single element, duplicates
  - Fix bugs calmly — debugging is part of the evaluation

Step 5: OPTIMIZE (5 min)
  - "Current solution is O(n²). We can improve to O(n) using a hash map"
  - Discuss trade-offs: time vs space
```

### Common Behavioral Questions by LP
```
Customer Obsession:
  "Tell me about a time you went above and beyond for a customer"
  "Describe a time you had to say no to a customer request"

Ownership:
  "Tell me about a time you took on something outside your role"
  "Describe a time you saw a problem and fixed it without being asked"

Deliver Results:
  "Tell me about a time you had to deliver under a tight deadline"
  "Describe your most significant professional achievement"

Dive Deep:
  "Tell me about a time you had to debug a complex issue"
  "Describe a time when data didn't match your expectations"

Earn Trust:
  "Tell me about a time you received difficult feedback"
  "Describe a time you had to deliver bad news"
```

### Mock Interview Scoring Rubric
| Dimension | 1 (Poor) | 3 (Good) | 5 (Excellent) |
|-----------|----------|----------|---------------|
| Communication | Unclear, rambling | Structured, clear | Concise, compelling |
| Technical depth | Surface level | Solid understanding | Expert with trade-offs |
| Problem solving | Stuck, no progress | Methodical approach | Creative, efficient |
| LP alignment | No evidence | Clear examples | Strong, quantified |
| Self-awareness | Defensive | Acknowledges gaps | Growth mindset |

## Przykłady

### Example: System design — URL shortener
```
Requirements: 100M URLs/month, 10:1 read/write ratio
Estimate: ~40 writes/s, ~400 reads/s, 500 bytes/URL → 50GB/year

Design:
  Client → LB → API Service → Cache (Redis) → DB (DynamoDB)
  
  Write: generate short code (base62 of counter), store mapping
  Read: check cache first, fallback to DB, redirect 301

  Scale: DynamoDB auto-scales, Redis cluster for cache,
         CDN for popular URLs, analytics via Kinesis → S3
```

## Anty-wzorce

1. **No story bank**: improvising STAR stories leads to rambling — prepare 15+ stories in advance
2. **"We" instead of "I"**: interviewer can't assess YOUR contribution — always use first person
3. **Jumping to code**: coding without understanding the problem leads to wrong solutions — clarify first
4. **Silent coding**: interviewer can't evaluate your thinking if you're quiet — think aloud
5. **Memorizing solutions**: interviewers detect memorized answers — understand the WHY behind approaches
6. **No questions for interviewer**: shows lack of interest — prepare 3-5 thoughtful questions
7. **Ignoring trade-offs**: every design decision has trade-offs — always discuss alternatives
8. **Not practicing aloud**: reading solutions is different from explaining them — practice with a person or recording
