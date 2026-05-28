---
name: "Foundation Models On-Device"
version: "1.0.0"
description: "Apple on-device LLM with FoundationModels framework"
tags:
  - apple
  - foundation-models
  - on-device
  - llm
  - swift
  - ai
---

# Foundation Models On-Device

## Kiedy używać
Przy implementacji on-device AI z Apple FoundationModels framework. Aktywuj gdy:
- Integrujesz on-device LLM w aplikacji iOS/macOS
- Wybierasz między on-device a cloud inference
- Optymalizujesz wydajność i zużycie pamięci modelu
- Implementujesz privacy-first AI features
- Konfigurujesz model selection i fallback strategies

## Instrukcje
1. **Import**: `import FoundationModels`. Dostępne od iOS 26, macOS 26. Wymaga Apple Silicon (A17 Pro+ / M1+)
2. **Model session**: `let session = LanguageModelSession()` — tworzy sesję z domyślnym on-device modelem. Sesja zarządza kontekstem konwersacji
3. **Prompting**: `let response = try await session.respond(to: "prompt")` — asynchroniczne generowanie odpowiedzi. Zawsze w `Task {}` lub async context
4. **Streaming**: `for try await partial in session.streamResponse(to: "prompt")` — streaming token-by-token dla lepszego UX
5. **Guided generation**: używaj `@Generable` macro na struct/enum aby wymusić strukturyzowany output (JSON-like). Model generuje dane zgodne z typem Swift
6. **Tool calling**: definiuj `@Tool` functions które model może wywołać. Pozwala modelowi na interakcję z danymi aplikacji
7. **Privacy**: dane NIGDY nie opuszczają urządzenia. Nie loguj promptów ani odpowiedzi do analytics. Nie wysyłaj do crash reporting
8. **Availability check**: `if FoundationModels.isAvailable` — nie wszystkie urządzenia wspierają on-device models. Zawsze miej fallback
9. **Memory management**: model zajmuje ~1-2 GB RAM. Zwalniaj sesję gdy nie jest potrzebna. Nie trzymaj wielu sesji jednocześnie
10. **Performance**: pierwsze wywołanie jest wolniejsze (model loading). Kolejne w tej samej sesji są szybsze. Preload w background gdy wiesz że będzie potrzebny

## Przykłady

```swift
import FoundationModels

// Basic text generation
func generateSummary(text: String) async throws -> String {
    let session = LanguageModelSession()
    let prompt = "Summarize the following text in 2 sentences: \(text)"
    let response = try await session.respond(to: prompt)
    return response.content
}

// Streaming response for UI
struct ChatView: View {
    @State private var response = ""
    @State private var isGenerating = false

    func streamResponse(prompt: String) async {
        let session = LanguageModelSession()
        isGenerating = true
        response = ""

        do {
            for try await partial in session.streamResponse(to: prompt) {
                response = partial.content
            }
        } catch {
            response = "Error: \(error.localizedDescription)"
        }

        isGenerating = false
    }

    var body: some View {
        VStack {
            Text(response)
                .padding()
            if isGenerating {
                ProgressView()
            }
        }
    }
}

// Structured output with @Generable
@Generable
struct RecipeAnalysis {
    var dishName: String
    var difficulty: Difficulty
    var estimatedMinutes: Int
    var ingredients: [String]

    @Generable
    enum Difficulty: String {
        case easy, medium, hard
    }
}

func analyzeRecipe(text: String) async throws -> RecipeAnalysis {
    let session = LanguageModelSession()
    let response: RecipeAnalysis = try await session.respond(
        to: "Analyze this recipe: \(text)",
        generating: RecipeAnalysis.self
    )
    return response
}

// Availability check with fallback
func smartGenerate(prompt: String) async throws -> String {
    if FoundationModels.isAvailable {
        let session = LanguageModelSession()
        let response = try await session.respond(to: prompt)
        return response.content
    } else {
        // Fallback to cloud API or simpler logic
        return "On-device AI not available on this device."
    }
}
```

## Anty-wzorce
- Brak `FoundationModels.isAvailable` check — crash na urządzeniach bez wsparcia (starsze iPhone'y, Intel Mac)
- Trzymanie wielu sesji jednocześnie — każda sesja to ~1-2 GB RAM, szybko wyczerpiesz pamięć
- Wysyłanie promptów/odpowiedzi do analytics — łamie privacy promise Apple i App Store guidelines
- Synchroniczne wywołania — model inference jest async, blokowanie main thread = frozen UI
- Brak streaming dla długich odpowiedzi — użytkownik czeka bez feedbacku
- Ignorowanie error handling — model może odmówić odpowiedzi (content policy), timeout, brak pamięci
- Zbyt długie prompty — on-device model ma mniejszy context window niż cloud models. Bądź zwięzły
