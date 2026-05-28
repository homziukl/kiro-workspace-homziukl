---
name: "Liquid Glass Design"
version: "1.0.0"
description: "iOS 26 Liquid Glass design system patterns"
tags:
  - ios
  - liquid-glass
  - swiftui
  - design-system
  - apple
---

# Liquid Glass Design

## Kiedy używać
Przy implementacji wzorców wizualnych Liquid Glass z iOS 26. Aktywuj gdy:
- Projektujesz UI z efektami glass morphism w SwiftUI
- Implementujesz blur, transparency i vibrancy layers
- Dostosujesz kolory do adaptive system materials
- Budujesz komponenty zgodne z iOS 26 design language
- Tworzysz custom glass effects zachowujące spójność z systemem

## Instrukcje
1. **Glass material**: używaj `.glassEffect()` modifier w SwiftUI. System automatycznie dostosowuje blur, tint i saturation do kontekstu
2. **Blur layers**: `.ultraThinMaterial`, `.thinMaterial`, `.regularMaterial`, `.thickMaterial`, `.ultraThickMaterial` — od najlżejszego do najcięższego blur
3. **Vibrancy**: `.foregroundStyle(.secondary)` na tekście nad glass — system automatycznie dobiera kontrast. Nie hardcoduj kolorów tekstu
4. **Adaptive colors**: używaj semantic colors (`Color.primary`, `Color.secondary`, `.tint`) zamiast hardcoded hex. Adaptują się do light/dark mode i glass background
5. **Transparency layers**: glass effect działa najlepiej z 1-2 warstwami. Więcej warstw = degradacja czytelności i wydajności
6. **Safe areas**: glass toolbars i tab bars respektują safe areas automatycznie. Nie nadpisuj `safeAreaInset` bez powodu
7. **Contrast**: tekst na glass musi mieć minimum 4.5:1 contrast ratio. Używaj `.foregroundStyle(.primary)` dla kluczowego tekstu
8. **Animation**: glass transitions powinny używać `.spring(duration: 0.35)` — spójne z systemowymi animacjami iOS 26
9. **Performance**: glass effect jest GPU-intensive. Unikaj na listach z > 50 elementów. Używaj `.drawingGroup()` dla złożonych hierarchii
10. **Fallback**: dla iOS < 26 używaj `.background(.ultraThinMaterial)` jako fallback. Sprawdzaj `#available(iOS 26, *)`

## Przykłady

```swift
import SwiftUI

// Glass card component
struct GlassCard: View {
    let title: String
    let subtitle: String

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(title)
                .font(.headline)
                .foregroundStyle(.primary)
            Text(subtitle)
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .padding(20)
        .frame(maxWidth: .infinity, alignment: .leading)
        .glassEffect()
        .clipShape(RoundedRectangle(cornerRadius: 16))
    }
}

// Glass toolbar
struct ContentView: View {
    var body: some View {
        NavigationStack {
            ScrollView {
                // Content
            }
            .toolbar {
                ToolbarItem(placement: .principal) {
                    Text("Dashboard")
                        .font(.headline)
                }
            }
            .toolbarBackground(.hidden, for: .navigationBar)
        }
    }
}

// Adaptive glass with vibrancy
struct StatusBadge: View {
    let status: String
    let color: Color

    var body: some View {
        Text(status)
            .font(.caption.weight(.semibold))
            .foregroundStyle(color)
            .padding(.horizontal, 12)
            .padding(.vertical, 6)
            .background {
                Capsule()
                    .fill(.ultraThinMaterial)
            }
    }
}

// Version-safe glass effect
struct AdaptiveGlassView: View {
    var body: some View {
        VStack {
            Text("Content")
        }
        .padding()
        .background {
            if #available(iOS 26, *) {
                RoundedRectangle(cornerRadius: 16)
                    .glassEffect()
            } else {
                RoundedRectangle(cornerRadius: 16)
                    .fill(.ultraThinMaterial)
            }
        }
    }
}
```

## Anty-wzorce
- Hardcoded kolory na glass background — `Color.white` zamiast `.primary` nie adaptuje się do kontekstu
- Zbyt wiele warstw glass — 3+ warstwy blur = nieczytelny UI i spadek wydajności
- Glass na każdym elemencie — efekt traci znaczenie gdy jest wszędzie. Używaj selektywnie
- Ignorowanie contrast ratio — jasny tekst na jasnym glass jest nieczytelny
- Brak fallback dla starszych iOS — crash na iOS < 26 bez `#available` check
- Nadpisywanie system materials custom blur — traci spójność z resztą systemu
- Animacje glass bez `.spring()` — wygląda niespójnie z systemowymi przejściami
