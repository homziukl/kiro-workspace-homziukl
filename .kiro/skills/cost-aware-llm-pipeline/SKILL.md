---
name: "Cost-Aware LLM Pipeline"
version: "1.0.0"
description: "LLM cost optimization, model routing, budget tracking, token counting, batch processing"
tags:
  - llm
  - cost-optimization
  - model-routing
  - token-counting
  - batch-processing
---

# Cost-Aware LLM Pipeline

## Kiedy używać
Przy budowaniu pipeline'ów z LLM. Aktywuj ten skill gdy:
- Optymalizujesz koszty wywołań LLM
- Implementujesz model routing (tani model → drogi model)
- Śledzisz budżet i zużycie tokenów
- Konfigurujesz batch processing dla wielu requestów
- Projektujesz fallback strategy między modelami

## Instrukcje
1. **Model routing**: tani model (GPT-3.5/Haiku) dla prostych zadań, drogi (GPT-4/Opus) dla złożonych
2. **Complexity classification**: oceń złożoność zadania PRZED wysłaniem do LLM — routing na podstawie wyniku
3. **Token counting**: licz tokeny input + output, trackuj koszty per request i per user
4. **Budget limits**: ustaw daily/monthly budget, alert na 80%, hard stop na 100%
5. **Caching**: cache responses dla identycznych promptów (content hash → response)
6. **Batch processing**: grupuj wiele requestów w jeden batch (niższy koszt per token)
7. **Prompt optimization**: krótsze prompty = mniej tokenów = niższy koszt, ale zachowaj jakość
8. **Fallback chain**: model A (tani) → jeśli confidence < threshold → model B (drogi)
9. **Streaming**: streaming responses dla lepszego UX, ale licz tokeny po zakończeniu
10. **Monitoring**: dashboard z kosztami per model, per endpoint, per user, trend over time

## Przykłady

```typescript
// Model routing based on complexity
interface ModelConfig {
  name: string;
  costPer1kTokens: number;
  maxTokens: number;
}

const MODELS: Record<string, ModelConfig> = {
  cheap: { name: 'gpt-3.5-turbo', costPer1kTokens: 0.0005, maxTokens: 4096 },
  expensive: { name: 'gpt-4', costPer1kTokens: 0.03, maxTokens: 8192 },
};

function selectModel(task: string): ModelConfig {
  const complexityIndicators = ['analyze', 'architect', 'security', 'refactor'];
  const isComplex = complexityIndicators.some(i => task.toLowerCase().includes(i));
  return isComplex ? MODELS.expensive : MODELS.cheap;
}
```

```typescript
// Budget tracking
class BudgetTracker {
  private spent: number = 0;
  private readonly dailyLimit: number;

  constructor(dailyLimit: number) {
    this.dailyLimit = dailyLimit;
  }

  canSpend(estimatedCost: number): boolean {
    return this.spent + estimatedCost <= this.dailyLimit;
  }

  record(inputTokens: number, outputTokens: number, model: ModelConfig): void {
    const cost = ((inputTokens + outputTokens) / 1000) * model.costPer1kTokens;
    this.spent += cost;
    if (this.spent > this.dailyLimit * 0.8) {
      console.warn(`Budget warning: ${(this.spent / this.dailyLimit * 100).toFixed(1)}% used`);
    }
  }
}
```

```typescript
// Fallback chain
async function queryWithFallback(prompt: string): Promise<string> {
  const cheapResult = await query(MODELS.cheap, prompt);
  if (cheapResult.confidence > 0.8) return cheapResult.text;

  // Low confidence — escalate to expensive model
  return (await query(MODELS.expensive, prompt)).text;
}
```

## Anty-wzorce
- Drogi model dla wszystkich zadań (niepotrzebne koszty)
- Brak token counting (nie wiadomo ile kosztuje)
- Brak budget limits (niespodziewane rachunki)
- Brak cache dla powtarzalnych promptów (płacisz za to samo wielokrotnie)
- Długie prompty z niepotrzebnym kontekstem (więcej tokenów = wyższy koszt)
- Brak fallback strategy (jeden model down = cały pipeline down)
