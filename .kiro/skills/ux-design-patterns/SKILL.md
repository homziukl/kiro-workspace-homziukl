---
name: "UX Design Patterns"
version: "1.0.0"
description: "User research, wireframing, prototyping, Nielsen heuristics, information architecture, user flows"
tags:
  - ux
  - design
  - user-research
  - wireframing
  - prototyping
  - heuristics
---

# UX Design Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie nowych interfejsów użytkownika lub przeprojektowanie istniejących
- Przeprowadzanie user research (wywiady, ankiety, testy użyteczności)
- Tworzenie wireframe'ów, prototypów, user flows
- Ocena użyteczności interfejsu (heuristic evaluation)
- Projektowanie information architecture (IA) — nawigacja, taksonomia, labeling
- Mapowanie user journey i identyfikacja pain points
- Definiowanie person i scenariuszy użycia

## Instrukcje

### Nielsen's 10 Usability Heuristics

1. **Visibility of system status** — informuj użytkownika co się dzieje (loading, progress, success/error)
2. **Match between system and real world** — używaj języka użytkownika, nie technicznego żargonu
3. **User control and freedom** — undo, redo, cancel, back — zawsze daj wyjście awaryjne
4. **Consistency and standards** — te same akcje = te same wzorce w całej aplikacji
5. **Error prevention** — lepiej zapobiegać niż leczyć (confirmation dialogs, input constraints)
6. **Recognition rather than recall** — pokazuj opcje zamiast wymagać zapamiętywania
7. **Flexibility and efficiency** — shortcuts dla zaawansowanych, prosty flow dla nowych
8. **Aesthetic and minimalist design** — każdy element musi mieć cel, usuwaj szum
9. **Help users recognize, diagnose, recover from errors** — jasne komunikaty błędów z sugestią naprawy
10. **Help and documentation** — dostępna pomoc kontekstowa, searchable, task-oriented

### User Research Methods

#### Discovery Research (before design)
- **User interviews**: 5-8 uczestników, open-ended questions, listen more than talk
- **Contextual inquiry**: obserwacja użytkowników w ich naturalnym środowisku
- **Surveys**: quantitative data, 10-15 pytań max, mix of closed/open questions
- **Competitive analysis**: co robią konkurenci, jakie wzorce działają

#### Evaluative Research (during/after design)
- **Usability testing**: 5 uczestników wykrywa ~85% problemów (Nielsen/Landauer)
- **A/B testing**: quantitative comparison of two variants
- **Card sorting**: open (users create categories) or closed (users sort into given categories)
- **Tree testing**: validate IA without visual design influence

### Information Architecture

#### IA Components
- **Organization**: jak grupujesz treści (alphabetical, chronological, topical, audience-based)
- **Labeling**: jak nazywasz kategorie i linki (user language, not internal jargon)
- **Navigation**: jak użytkownik porusza się po systemie (global, local, contextual, breadcrumbs)
- **Search**: jak użytkownik znajduje treści (search bar, filters, facets, autocomplete)

#### Navigation Patterns
```
Global nav:     [Home] [Products] [About] [Contact]     ← persistent, max 7±2 items
Local nav:      Products > Category > Subcategory        ← breadcrumbs for deep hierarchies
Contextual:     "Related articles", "You may also like"  ← in-content links
Utility:        [Login] [Cart] [Settings] [Help]         ← functional, top-right corner
```

### User Flows

#### Flow Diagram Elements
- **Entry point**: where the user starts (landing page, email link, search result)
- **Decision point**: where the user makes a choice (diamond shape)
- **Action**: what the user does (rectangle)
- **System response**: what the system does (rounded rectangle)
- **Exit point**: where the user leaves (success, error, abandon)

#### Happy Path Design
1. Define the primary goal (e.g., "complete purchase")
2. Map the minimum steps to achieve it
3. Remove unnecessary steps — every click is a potential drop-off
4. Add error recovery paths at each decision point
5. Validate with real users — does the flow match their mental model?

### Wireframing Best Practices

- **Low-fidelity first**: paper sketches or grayscale boxes — focus on layout, not visuals
- **Content-first**: real content (or realistic placeholder) drives layout decisions
- **Annotate**: explain interactions, states, edge cases in notes
- **Mobile-first**: design for smallest screen, then scale up
- **Iterate fast**: 3-5 variations before committing to one direction

### Prototyping Levels
| Level | Fidelity | Tools | Use Case |
|-------|----------|-------|----------|
| Paper | Low | Paper, whiteboard | Early exploration, team workshops |
| Wireframe | Low-Mid | Figma, Balsamiq | Layout validation, IA testing |
| Interactive | Mid | Figma, Axure | Usability testing, stakeholder review |
| High-fidelity | High | Figma, Framer | Developer handoff, final validation |

### Personas Template
```
Name: [Realistic name]
Role: [Job title or life role]
Age: [Range, e.g., 28-35]
Goals: [What they want to achieve with your product]
Frustrations: [Current pain points]
Tech comfort: [Beginner / Intermediate / Advanced]
Quote: ["A sentence that captures their mindset"]
Scenario: [Typical usage context — when, where, why]
```

## Przykłady

### Example: E-commerce checkout flow optimization
Problem: 68% cart abandonment rate.
Research: usability testing revealed 3 issues:
1. Users confused by "Continue" button (goes to shipping, not payment)
2. No guest checkout — forced account creation
3. Shipping cost surprise at final step

Solutions applied:
1. Renamed button to "Continue to Shipping" with progress indicator
2. Added guest checkout with optional account creation post-purchase
3. Showed estimated shipping cost on product page and cart
Result: abandonment dropped to 41% (−27pp).

### Example: Heuristic evaluation of a dashboard
Evaluated against Nielsen's 10 heuristics:
- ❌ Visibility: no loading indicators on data widgets
- ❌ Error prevention: delete action has no confirmation
- ✅ Consistency: all buttons follow the same style
- ❌ Recognition: filter options hidden behind "Advanced" toggle
- ✅ Flexibility: keyboard shortcuts for power users
Priority fixes: add loading states, add delete confirmation, surface common filters.

## Anty-wzorce

1. **Designing for yourself**: you are not the user — validate assumptions with research
2. **Skipping low-fidelity**: jumping to high-fidelity wastes time on wrong layouts
3. **Feature creep in wireframes**: wireframes show structure, not every feature
4. **Ignoring edge cases**: empty states, error states, loading states are part of UX
5. **Dark patterns**: trick users into actions they didn't intend (hidden costs, confusing opt-outs)
6. **Infinite scroll without orientation**: users lose their place — add "back to top", position indicator
7. **Modal overuse**: modals interrupt flow — use inline expansion or new page for complex tasks
8. **Assuming users read**: they scan — use headings, bullet points, visual hierarchy
