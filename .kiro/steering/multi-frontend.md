---
inclusion: manual
description: "Frontend multi-service orchestration: components, state, E2E"
---

# Multi-Frontend — frontend multi-service orchestration

## Workflow
1. Zidentyfikuj komponenty frontendowe: UI components, state, API integration, routing
2. Dla każdego komponentu przypisz odpowiedniego agenta
3. Zdefiniuj component interfaces (props, events, shared state)
4. Implementuj komponenty równolegle
5. Visual regression testing — porównaj screenshoty
6. E2E testing — sprawdź pełne user flows
7. Performance budgets — sprawdź bundle size, LCP, INP

## Typowe scenariusze
- Nowa strona z wieloma komponentami + state management + API calls
- Design system update wpływający na wiele stron
- Responsive redesign (mobile + tablet + desktop)
- Accessibility audit i naprawy
