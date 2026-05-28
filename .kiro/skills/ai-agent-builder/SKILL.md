---
name: "AI Agent Builder"
version: "1.0.0"
description: "Multi-agent architectures, tool use, memory systems, planning algorithms, and agent evaluation"
tags:
  - ai-agents
  - multi-agent
  - tool-use
  - memory-systems
  - planning
  - agent-evaluation
---

# AI Agent Builder

## Kiedy używać
Aktywuj ten skill gdy:
- Projektujesz AI agent system (single-agent lub multi-agent)
- Implementujesz tool use / function calling w agencie
- Budujesz memory system (short-term, long-term, episodic)
- Konfigurujesz planning i reasoning algorithms
- Ewaluujesz agent performance i reliability
- Integrujesz agenty z external systems (APIs, databases, file systems)

## Instrukcje

### Agent Architecture Patterns
1. ReAct (Reason + Act): model myśli → wybiera action → obserwuje result → powtarza
2. Plan-and-Execute: model tworzy plan → wykonuje kroki → replanuje jeśli potrzeba
3. Reflexion: agent reflektuje nad błędami → poprawia strategię → retry
4. Multi-agent: specjalistyczne agenty współpracują — orchestrator deleguje tasks
5. Hierarchical: manager agent → worker agents → sub-tasks
6. Debate: multiple agents dyskutują → consensus → final answer
7. Single-agent first: zacznij od jednego agenta, dodawaj complexity gdy potrzeba

### Tool Use
1. Tool definition: name, description, parameters (JSON Schema) — jasny kontrakt
2. Tool selection: model wybiera tool na podstawie opisu — dobry opis = dobry wybór
3. Parameter validation: waliduj arguments PRZED execution (Pydantic/Zod)
4. Error handling: tool failure → return error message → let agent retry/adapt
5. Sandboxing: execute tools w isolated environment — security first
6. Tool composition: agent może łączyć multiple tools w jednym reasoning step
7. Human-in-the-loop: dla high-risk actions wymagaj human approval
8. Tool catalog: centralne repozytorium tools z documentation i examples

### Memory Systems
1. Short-term (working memory): conversation history, current context — in-context window
2. Long-term (semantic memory): vector store z past interactions, knowledge base
3. Episodic memory: konkretne past experiences z outcomes — "last time I did X, result was Y"
4. Procedural memory: learned procedures, successful strategies — reusable patterns
5. Memory retrieval: embedding similarity search, recency weighting, importance scoring
6. Memory consolidation: summarize old memories, merge similar, prune irrelevant
7. Shared memory: multi-agent systems share knowledge base — avoid redundant work
8. Memory limits: set max memory size, implement eviction policy (LRU, importance-based)

### Planning Algorithms
1. Chain-of-Thought planning: model generuje plan step-by-step w natural language
2. Task decomposition: rozbij complex goal na sub-goals → sub-tasks → actions
3. Backtracking: jeśli step fails, wróć do previous state i spróbuj alternative
4. Monte Carlo Tree Search: explore multiple plans, evaluate outcomes, select best
5. Iterative refinement: initial plan → execute → observe → refine plan → repeat
6. Constraint satisfaction: plan musi spełniać constraints (budget, time, resources)
7. Replanning triggers: unexpected result, new information, constraint violation
8. Plan validation: verify plan feasibility before execution — catch impossible plans early

### Agent Evaluation
1. Task completion rate: % tasks successfully completed — primary metric
2. Efficiency: steps to completion, tokens used, time elapsed — measure overhead
3. Reliability: consistency across runs — same input should give similar quality output
4. Error recovery: jak agent radzi sobie z failures — graceful degradation
5. Safety: czy agent respektuje boundaries — no harmful actions, no data leaks
6. Benchmark suites: SWE-bench (coding), WebArena (web), GAIA (general) — standardized eval
7. Human evaluation: expert review of agent decisions — gold standard
8. Regression testing: test suite z known-good scenarios — catch regressions

### Multi-Agent Coordination
1. Orchestrator pattern: central agent routes tasks do specialists
2. Communication protocol: structured messages (role, content, metadata)
3. Conflict resolution: when agents disagree — voting, priority, escalation to human
4. State management: shared state store, event sourcing, eventual consistency
5. Deadlock prevention: timeout na agent responses, circuit breaker pattern
6. Observability: log all agent interactions, trace request flow, measure latencies
7. Scaling: add/remove agents dynamically, load balancing across agents

## Przykłady

### ReAct agent loop
```python
class ReActAgent:
    def __init__(self, llm, tools: dict[str, Callable]):
        self.llm = llm
        self.tools = tools

    async def run(self, task: str, max_steps: int = 10) -> str:
        history = [{"role": "user", "content": task}]

        for step in range(max_steps):
            response = await self.llm.complete(history, tools=self.tool_schemas)

            if response.tool_calls:
                for call in response.tool_calls:
                    result = await self.execute_tool(call)
                    history.append({"role": "tool", "content": result})
            else:
                return response.content  # final answer

        return "Max steps reached without resolution"

    async def execute_tool(self, call) -> str:
        tool = self.tools.get(call.name)
        if not tool:
            return f"Error: unknown tool '{call.name}'"
        try:
            return await tool(**call.arguments)
        except Exception as e:
            return f"Error executing {call.name}: {e}"
```

### Memory-augmented agent
```python
class MemoryAgent:
    def __init__(self, llm, vector_store):
        self.llm = llm
        self.memory = vector_store

    async def respond(self, query: str) -> str:
        # Retrieve relevant memories
        memories = await self.memory.search(query, k=5)
        memory_context = "\n".join(m.content for m in memories)

        # Generate response with memory context
        response = await self.llm.complete([
            {"role": "system", "content": f"Relevant context:\n{memory_context}"},
            {"role": "user", "content": query},
        ])

        # Store interaction as new memory
        await self.memory.add(f"Q: {query}\nA: {response.content}")
        return response.content
```

### Multi-agent orchestrator
```python
class Orchestrator:
    def __init__(self, agents: dict[str, Agent], router_llm):
        self.agents = agents
        self.router = router_llm

    async def handle(self, task: str) -> str:
        # Route to specialist
        routing = await self.router.complete([
            {"role": "system", "content": f"Available agents: {list(self.agents.keys())}"},
            {"role": "user", "content": f"Which agent should handle: {task}"},
        ])
        agent_name = routing.content.strip()
        agent = self.agents.get(agent_name)

        if not agent:
            return f"No agent found for: {agent_name}"

        return await agent.run(task)
```

## Anty-wzorce

1. **Infinite loops**: agent powtarza te same actions — fix: max steps, loop detection, backtracking
2. **Brak tool validation**: agent wywołuje tool z invalid args — fix: Pydantic validation, error messages
3. **Over-engineering**: multi-agent system dla prostego task — fix: start single-agent, add complexity when needed
4. **Brak observability**: "co agent robił?" — fix: log every step, trace tool calls, measure metrics
5. **Unbounded memory**: memory rośnie bez limitu — fix: eviction policy, summarization, max size
6. **No human-in-the-loop**: agent wykonuje destructive actions bez approval — fix: confirmation for high-risk ops
7. **Tight coupling**: agents zależą od internal state innych agentów — fix: message-based communication
8. **Brak evaluation**: "agent chyba działa" — fix: benchmark suite, regression tests, human eval
