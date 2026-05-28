---
name: "Prompt Engineering"
version: "1.0.0"
description: "Prompt engineering techniques and patterns including Anthropic best practices"
tags:
  - prompts
  - ai
  - llm
  - engineering
---

# Prompt Engineering

## Kiedy używać
- Projektowanie promptów dla LLM (Claude, GPT, Gemini)
- Optymalizacja jakości odpowiedzi AI
- Tworzenie system promptów dla agentów
- Budowanie chain-of-thought reasoning

## Instrukcje
### Techniki
1. Chain-of-Thought (CoT): "Myśl krok po kroku..."
2. Few-Shot: podaj 2-3 przykłady input → output
3. Role Prompting: "Jesteś ekspertem w..."
4. Structured Output: "Odpowiedz w formacie JSON/XML"
5. Self-Consistency: generuj wiele odpowiedzi, wybierz najczęstszą
6. Tree-of-Thought: rozważ wiele ścieżek rozumowania

### Anthropic Best Practices
- Używaj XML tags do strukturyzacji: `<context>`, `<instructions>`, `<examples>`
- Podaj kontekst PRZED instrukcjami
- Bądź konkretny: "Napisz 3 bullet points" nie "Napisz krótko"
- Używaj "positive instructions" (co robić) zamiast "negative" (czego nie robić)
- Prefill assistant response dla kontroli formatu

## Przykłady
```xml
<context>
Jesteś senior Python developer z 10 lat doświadczenia.
</context>

<instructions>
Przeanalizuj poniższy kod i zaproponuj 3 konkretne ulepszenia.
Dla każdego ulepszenia podaj: problem, rozwiązanie, przykład kodu.
</instructions>

<code>
{user_code}
</code>
```

## Anty-wzorce
- Zbyt ogólne instrukcje ("Napisz coś dobrego")
- Brak przykładów dla złożonych zadań
- Mieszanie wielu zadań w jednym prompcie
- Ignorowanie system prompt (najważniejszy kontekst)
