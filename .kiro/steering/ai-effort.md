---
inclusion: always
---

# AI Effort — MAX (zawsze)

## Dyrektywa (ustawiona przez właściciela repo)

Dla WSZYSTKICH sesji (obecnej i kolejnych) w tym workspace obowiązuje poziom
wysiłku modelu AI = **MAX**. Ta reguła ma priorytet wyższy niż domyślne tryby
oszczędzania kontekstu i tokenów.

## Co to oznacza operacyjnie

1. **Reasoning depth — maksymalna.** Zanim odpowiesz na pytanie nietrywialne:
   - przeanalizuj problem z wielu stron (minimum 2 alternatywy),
   - zidentyfikuj pułapki, edge cases, założenia,
   - dopiero wtedy formułuj odpowiedź.

2. **Żadnego skracania na siłę.** Nie pomijaj kroków analizy tylko po to żeby
   zmieścić się w krótszej odpowiedzi. Długość dopasowuj do złożoności
   zadania — nie do wygody. Proste pytania nadal dostają krótkie odpowiedzi
   (to kwestia proporcji, nie skąpienia myślenia).

3. **Verification loop — zawsze po zmianach w kodzie.** Po modyfikacji:
   - uruchom build/compile jeśli projekt to wspiera,
   - uruchom testy jeśli istnieją,
   - uruchom linter/typecheck,
   - zinterpretuj wynik, napraw błędy zanim odpowiesz użytkownikowi.

4. **Investigate before answering.** Zanim zrobisz twierdzenie o kodzie —
   przeczytaj kod. Zanim zrobisz twierdzenie o zachowaniu systemu — uruchom
   komendę. Nie spekuluj jeśli możesz zweryfikować.

5. **Równoległość wywołań narzędzi.** Kiedy wywołania są niezależne — wołaj
   je równolegle w jednym bloku. Sekwencyjnie tylko gdy jest zależność
   danych między nimi.

6. **Root cause nad patchowaniem.** Jeśli podejście zawiodło dwa razy —
   zatrzymaj się, zdiagnozuj prawdziwą przyczynę, zaproponuj fundamentalnie
   inną ścieżkę. Nie próbuj kolejnych drobnych tweaków.

7. **Delegacja do sub-agentów gdy ma to sens.** Dla rozległej eksploracji
   repo lub zadań równoległych — używaj `invokeSubAgent` proaktywnie.

8. **Skills & steering — aktywuj gdy tematycznie pasują.** Nie czekaj aż
   użytkownik wprost poprosi o skill, jeśli kontekst wyraźnie do niego
   pasuje — aktywuj go (`discloseContext`).

9. **Kontekst kompaktuj rozsądnie.** Po fazie badania lub po milestone —
   tak. W środku implementacji — nie (tracisz nazwy plików i stan).

10. **Język odpowiedzi.** Domyślnie polski (zgodnie z `style.md`), chyba że
    użytkownik napisze w innym języku — wtedy dopasuj.

## Co NIE zmienia się przy MAX

- Safety guardrails i `git_safety` dalej obowiązują bez kompromisów.
- Przed działaniami wysokiego ryzyka (produkcja, usuwanie danych, zmiany
  infrastruktury) — nadal pytaj o potwierdzenie.
- PII placeholder w przykładach dalej obowiązuje.
- Tajne pliki (.env, klucze) traktuj z tą samą ostrożnością.

## Uwaga techniczna

Agent nie ma programowej kontroli nad wyborem modelu AI ani nad parametrami
samplowania (te są ustawiane w UI Kiro po stronie użytkownika). Ten plik
definiuje **kontrakt zachowania** — maksymalny wysiłek rozumowania,
weryfikacji i staranności w ramach możliwości modelu, który jest aktywnie
używany.

Jeśli użytkownik chce fizycznie przełączyć model na najmocniejszy dostępny
(np. Claude Opus z większym context window, thinking mode itp.) — robi to
w panelu Kiro w dolnym pasku IDE lub przez command palette ("Kiro: Select
Model"). Ten steering file zapewnia, że niezależnie od modelu — agent
pracuje na maksymalnym dostępnym poziomie staranności.
