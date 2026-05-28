---
name: "Creative Problem Solving"
version: "1.0.0"
description: "Systematic innovation using TRIZ (40 inventive principles), lateral thinking, first principles reasoning, contradiction matrix, ideality concept, and trimming"
tags:
  - triz
  - innovation
  - lateral-thinking
  - first-principles
  - creativity
---

# Creative Problem Solving

## When to use
Activate when someone is stuck on a technical or design problem and conventional approaches aren't working. Use when you hear "there must be a better way", "we're stuck", "this seems impossible", "how do we solve X without sacrificing Y?", or when facing contradictions where improving one parameter worsens another. Also useful for architecture decisions, process optimization, and breaking through innovation plateaus.

## Instructions
- Start by identifying the core contradiction: "We need X, but X causes Y" — most hard problems are contradictions in disguise
- Apply first principles reasoning: strip the problem to its fundamental truths, discard assumptions, rebuild from the ground up — "What do we know to be absolutely true?"
- Use the TRIZ Contradiction Matrix: map the improving parameter vs the worsening parameter to find the most likely inventive principles that resolve the contradiction
- Apply the Ideality Concept: the ideal solution delivers the function with zero cost, zero harm, and zero complexity — "What if the problem solved itself?"
- Try the 5 key TRIZ principles first (they solve ~40% of problems): Segmentation (break into parts), Extraction (separate the useful from harmful), Local Quality (different conditions in different places), Asymmetry (break symmetry), Merging (combine similar operations)
- Use Trimming: remove a component and redistribute its useful function to remaining components — "What if we eliminated this entirely and something else did its job?"
- Apply lateral thinking with random entry: pick a random word/concept and force connections to your problem — this breaks fixation on existing solution paths
- Use the "9 Windows" technique: analyze the problem across time (past/present/future) and scale (sub-system/system/super-system) to find hidden resources and trends
- Challenge every constraint: for each limitation, ask "Is this a real physical law or just a convention we've accepted?" — many constraints are self-imposed
- Apply the Reversal principle: instead of solving the problem, make it worse on purpose — then reverse the approach to find the solution
- Use analogical thinking: "How does nature solve this?" (biomimicry), "How does a different industry solve this?" — solutions often exist in adjacent domains
- Apply the Resources principle: identify free or cheap resources already available in the system (waste heat, idle time, existing data, gravity, user behavior)
- Use the STC operator: push Size, Time, and Cost to extremes (zero and infinity) to break mental fixation — "What if we had infinite time? Zero cost? Infinite size?"
- Combine multiple weak solutions into one strong solution — sometimes three 30% solutions combine into a 90% solution
- Document every solution attempt, even failures — failed approaches constrain the solution space and guide future attempts
- After generating solutions, evaluate using: novelty (is it genuinely new?), feasibility (can we build it?), impact (does it solve the real problem?), and elegance (is it simpler than alternatives?)

## Examples
- "Our API is too slow but adding caching makes data stale" → Contradiction: speed vs freshness. TRIZ Principle #1 (Segmentation): cache different data types with different TTLs. Principle #15 (Dynamicity): adaptive cache invalidation based on write frequency. First principles: what if the client told us what freshness it needs per request?
- "We need to process 10x more data but can't increase infrastructure cost" → Ideality: process more with less. Trimming: eliminate redundant processing steps. Resources: use off-peak compute capacity. Principle #28 (Replacement of mechanical system): replace batch processing with streaming to reduce peak resource needs
- "Our deployment takes 45 minutes and blocks the team" → Reversal: what if deployment took 0 minutes? → Deploy continuously with feature flags. Segmentation: deploy components independently. Extraction: separate the slow part (database migration) from the fast part (code deployment)
- "Users want more features but the UI is already too complex" → Contradiction: functionality vs simplicity. Principle #2 (Extraction): extract advanced features into a separate "power user" mode. Principle #15 (Dynamicity): show features contextually based on what the user is doing. Trimming: remove features that analytics show nobody uses
- "We need real-time collaboration but our architecture is request-response" → 9 Windows: at the super-system level, what protocols exist? WebSockets, SSE, CRDTs. Analogical thinking: how does Google Docs solve this? → Operational Transformation or CRDTs. Resources: the browser already supports WebSockets natively

## Anti-patterns
- Jumping to solutions before understanding the contradiction — the problem definition is 80% of the work
- Accepting "we can't do both" without exploring TRIZ principles — most contradictions have been solved before in other domains
- Using only brainstorming (random idea generation) without structured methods — brainstorming alone has low hit rates for hard problems
- Ignoring solutions from other industries because "our domain is different" — the physics of the problem is often the same
- Optimizing within the current paradigm instead of questioning the paradigm itself — first principles thinking requires abandoning assumptions
- Falling in love with an elegant solution that doesn't actually solve the user's problem — elegance without impact is intellectual vanity
- Dismissing "impossible" ideas too quickly — many breakthrough innovations started as ideas that seemed absurd
- Solving the wrong problem brilliantly — always validate that you're addressing the root cause, not a symptom
