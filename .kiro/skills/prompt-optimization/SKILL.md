---
name: "Prompt Optimization"
version: "1.0.0"
description: "Chain-of-thought, few-shot learning, prompt chaining, evaluation frameworks, and automated prompt testing"
tags:
  - prompt-engineering
  - chain-of-thought
  - few-shot
  - prompt-chaining
  - evaluation
  - automated-testing
---

# Prompt Optimization

## Kiedy używać
Aktywuj ten skill gdy:
- Projektujesz lub optymalizujesz prompty dla LLM
- Implementujesz chain-of-thought reasoning
- Konfigurujesz few-shot learning z przykładami
- Budujesz prompt chaining pipeline (multi-step reasoning)
- Tworzysz evaluation framework dla promptów
- Automatyzujesz testowanie i porównywanie promptów

## Instrukcje

### Prompt Design Principles
1. Be specific: jasne instrukcje, oczekiwany format output, constraints
2. Role assignment: "You are a {role}" — ustala kontekst i styl odpowiedzi
3. Output format: definiuj strukturę (JSON, markdown, lista) — zmniejsza parsing errors
4. Constraints: "Do NOT...", "ALWAYS..." — explicit boundaries
5. Examples: 2-5 examples w prompt — model uczy się pattern z examples
6. Iterative refinement: testuj → mierz → poprawiaj → powtarzaj
7. Shorter is better: krótsze prompty = niższy koszt + niższa latencja, mierz impact

### Chain-of-Thought (CoT)
1. Zero-shot CoT: dodaj "Let's think step by step" — 10-40% improvement na reasoning tasks
2. Few-shot CoT: pokaż examples z reasoning steps — lepsze niż zero-shot
3. Self-consistency: generuj N odpowiedzi, wybierz majority vote — drogie ale dokładne
4. Tree of Thought: explore multiple reasoning paths, backtrack — dla complex problems
5. Structured CoT: "Step 1: ..., Step 2: ..., Therefore: ..." — wymuszaj format
6. Kiedy NIE: proste tasks (classification, extraction) nie potrzebują CoT — dodaje latency
7. Verification step: "Now verify your answer" — model sprawdza własne reasoning

### Few-Shot Learning
1. Example selection: wybierz diverse, representative examples — nie tylko easy cases
2. Example count: 2-5 examples optimal — więcej = diminishing returns + token cost
3. Example format: consistent format (input → output) — model uczy się pattern
4. Dynamic few-shot: wybierz examples podobne do current query (embedding similarity)
5. Negative examples: pokaż co NIE robić — szczególnie dla edge cases
6. Order matters: umieść najważniejsze examples na początku i końcu (recency/primacy)
7. Label balance: równa liczba examples per category — zapobiega bias

### Prompt Chaining
1. Decomposition: rozbij complex task na simple steps — każdy step = osobny prompt
2. Pipeline: step1 output → step2 input → ... → final output
3. Validation gates: waliduj output każdego stepu przed przekazaniem dalej
4. Error handling: jeśli step fails, retry z modified prompt lub fallback
5. Parallel chains: niezależne steps mogą być wykonane równolegle — niższa latencja
6. Context management: przekazuj tylko relevantne info między steps — nie cały context
7. Caching: cache intermediate results — avoid re-computation

### Evaluation Frameworks
1. Metrics: accuracy, relevance, coherence, faithfulness, toxicity — per use case
2. LLM-as-judge: użyj silniejszego modelu do oceny output słabszego — cost-effective
3. Human evaluation: gold standard, ale drogie — użyj dla final validation
4. A/B testing: compare prompts na real traffic — statistical significance
5. Regression testing: test suite z expected outputs — catch regressions
6. Benchmark datasets: domain-specific eval sets z ground truth
7. Multi-dimensional: mierz quality + cost + latency — nie tylko quality

### Automated Prompt Testing
1. Test suite: zbiór (input, expected_output) pairs — minimum 50-100 cases
2. Assertion types: exact match, contains, regex, semantic similarity, LLM-judge
3. CI integration: run prompt tests w CI pipeline — catch regressions before deploy
4. Prompt versioning: git-track prompts, tag versions, compare metrics across versions
5. DSPy: programmatic prompt optimization — automatic few-shot selection, CoT generation
6. Promptfoo: open-source prompt testing framework — assertions, comparisons, reports
7. Cost tracking: measure tokens per test run, set budget limits

## Przykłady

### Chain-of-thought z structured output
```python
SYSTEM_PROMPT = """You are a code review assistant.

For each code snippet, analyze it step by step:
1. Identify the purpose of the code
2. Check for potential bugs or issues
3. Evaluate performance implications
4. Suggest improvements

Output your analysis as JSON:
{
  "purpose": "...",
  "issues": [{"severity": "high|medium|low", "description": "...", "fix": "..."}],
  "performance": "...",
  "suggestions": ["..."]
}"""
```

### Dynamic few-shot selection
```python
from sentence_transformers import SentenceTransformer

encoder = SentenceTransformer("all-MiniLM-L6-v2")
example_embeddings = encoder.encode([ex["input"] for ex in examples])

def select_examples(query: str, k: int = 3) -> list[dict]:
    query_emb = encoder.encode(query)
    similarities = cosine_similarity([query_emb], example_embeddings)[0]
    top_k = similarities.argsort()[-k:][::-1]
    return [examples[i] for i in top_k]

# Build prompt with dynamic examples
selected = select_examples(user_query)
prompt = format_few_shot_prompt(selected, user_query)
```

### Automated testing z Promptfoo
```yaml
# promptfoo.yaml
prompts:
  - id: v1
    raw: "Classify the sentiment: {{text}}"
  - id: v2
    raw: "Analyze the sentiment of the following text. Respond with: positive, negative, or neutral.\n\nText: {{text}}"

providers:
  - openai:gpt-4o-mini

tests:
  - vars: { text: "This product is amazing!" }
    assert:
      - type: contains
        value: "positive"
  - vars: { text: "Terrible experience, never again." }
    assert:
      - type: contains
        value: "negative"
```

## Anty-wzorce

1. **Vague prompts**: "analyze this" bez kontekstu — fix: specific instructions, expected format
2. **Too many examples**: 20 few-shot examples → token waste — fix: 2-5 diverse examples
3. **CoT everywhere**: chain-of-thought na prostych tasks — fix: CoT tylko dla reasoning tasks
4. **No evaluation**: "prompt wydaje się OK" — fix: quantitative metrics, test suite
5. **Prompt w kodzie**: hardcoded prompts w application code — fix: external files, versioning
6. **Ignoring cost**: optymalizacja quality bez uwzględnienia cost — fix: measure cost per quality unit
7. **One-shot optimization**: napisz prompt raz i zapomnij — fix: iterative refinement, A/B testing
8. **Brak error handling w chains**: jeden step fails = cały pipeline fails — fix: retry, fallback, validation gates
