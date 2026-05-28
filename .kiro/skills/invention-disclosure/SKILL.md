---
name: "Invention Disclosure"
version: "1.0.0"
description: "Patent and invention disclosure writing with prior art research, claims drafting, technical description, and innovation documentation"
tags:
  - patent
  - invention
  - disclosure
  - innovation
  - ip
---

# Invention Disclosure

## When to use
Activate when someone has invented something novel — a new algorithm, system architecture, process, or method — and wants to document it for patent consideration. Use when you hear "I think this is patentable", "invention disclosure", "prior art", or "patent filing". Also useful when documenting innovative approaches for internal recognition or IP portfolio building.

## Instructions
- Start by asking "What problem does your invention solve that existing solutions don't?" — the answer frames the entire disclosure
- Identify the inventive step: what is genuinely novel? Compare against the current state of the art explicitly
- Conduct prior art research: search Google Patents, USPTO, EPO, academic papers (Google Scholar), and existing products — document what you find
- For each prior art reference, note: what it does, what it doesn't do, and how your invention differs
- Write the problem statement in terms of technical limitations of existing approaches — be specific about what fails or is inefficient
- Describe the invention using the structure: Problem → Prior Art Limitations → Inventive Solution → Technical Implementation → Advantages
- Include at least one detailed technical diagram: system architecture, flowchart, data flow, or sequence diagram
- Write claims in the format: "A method/system/apparatus for [doing X] comprising: [step 1], [step 2], [step 3]..."
- Draft both independent claims (broad) and dependent claims (specific embodiments) — aim for 3-5 independent claims
- Describe at least 2-3 alternative embodiments — "In another embodiment, the system could..." — this broadens patent coverage
- Quantify the improvement: "reduces latency by 40%", "requires 60% less storage", "handles 10x more concurrent users"
- Include concrete examples with specific data, configurations, or scenarios that demonstrate the invention working
- Document the invention date, all inventors (anyone who contributed to the inventive concept), and the disclosure date
- Use precise technical language but avoid unnecessary jargon — a patent examiner should understand it
- Describe the invention at multiple levels of abstraction: high-level concept, system design, and implementation details
- Include edge cases and failure modes — how does the invention handle unusual inputs or error conditions?
- Reference specific technologies, protocols, or standards where applicable (e.g., "using HTTP/2 multiplexing" or "leveraging B-tree indexing")
- Write a one-paragraph abstract (150-250 words) that captures the essence of the invention for quick review

## Examples
- "I invented a new caching algorithm that adapts to access patterns" → Document: problem (static cache policies waste memory), prior art (LRU, LFU, ARC), invention (ML-based adaptive eviction), claims (method for dynamically adjusting cache eviction policy based on real-time access pattern classification), diagrams (system architecture, decision flow)
- "Our team built a novel way to detect anomalies in distributed systems" → Document: problem (existing monitoring misses correlated failures), prior art (threshold alerts, statistical methods), invention (graph-based correlation of metrics across services), implementation details, performance comparison
- "I created a method for zero-downtime database migrations" → Document: problem (schema changes cause downtime), prior art (blue-green, shadow tables), invention (incremental schema transformation with automatic query rewriting), step-by-step process, rollback mechanism
- "We have a new approach to federated learning that preserves privacy better" → Document: problem (gradient leakage in FL), prior art (differential privacy, secure aggregation), invention (novel noise injection at specific training phases), mathematical formulation, experimental results
- "I built a system that automatically generates API documentation from runtime traffic" → Document: problem (docs drift from implementation), prior art (OpenAPI generators, Swagger), invention (traffic analysis + schema inference + change detection), architecture diagram, accuracy metrics

## Anti-patterns
- Describing the invention too vaguely — "it uses AI to make things better" is not patentable, specifics are required
- Skipping prior art research — if your invention already exists, the patent will be rejected and you've wasted everyone's time
- Listing only one inventor when multiple people contributed to the inventive concept — all contributors must be named
- Writing implementation-only descriptions without explaining the underlying principle — patents protect concepts, not just code
- Publicly disclosing the invention (blog post, conference talk, open source) before filing — this can destroy patentability in many jurisdictions
- Confusing "we built it" with "it's novel" — implementation alone isn't inventive if the approach is obvious to someone skilled in the field
- Writing claims that are too narrow (only cover your exact implementation) or too broad (cover existing prior art)
- Omitting alternative embodiments — this limits the patent's defensive value and makes it easier to design around
