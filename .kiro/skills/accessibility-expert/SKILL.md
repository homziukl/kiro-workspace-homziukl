---
name: "Accessibility Expert"
version: "1.0.0"
description: "WCAG 2.1 AA/AAA, ARIA patterns, screen reader testing, keyboard navigation, color contrast, focus management"
tags:
  - accessibility
  - a11y
  - wcag
  - aria
  - screen-reader
  - keyboard-navigation
---

# Accessibility Expert

## Kiedy używać
Aktywuj ten skill gdy:
- Audyt dostępności interfejsu (accessibility audit)
- Implementacja ARIA patterns dla custom widgets
- Testowanie z screen readerami (NVDA, VoiceOver, JAWS)
- Naprawianie problemów z nawigacją klawiaturą
- Sprawdzanie kontrastu kolorów i czytelności
- Zarządzanie focusem w modalach, dropdownach, SPA navigation
- Tworzenie formularzy z walidacją dostępną dla AT (assistive technology)

## Instrukcje

### WCAG 2.1 Levels

| Level | Requirement | Example |
|-------|-------------|---------|
| A (minimum) | Basic accessibility | Alt text on images, keyboard operable |
| AA (standard) | Recommended for most sites | 4.5:1 contrast, resize to 200%, captions |
| AAA (enhanced) | Highest standard | 7:1 contrast, sign language, extended audio |

Target AA as minimum. AAA for government, healthcare, education.

### Color Contrast Requirements
```
Normal text (<18px or <14px bold):  4.5:1 ratio (AA)  |  7:1 ratio (AAA)
Large text  (≥18px or ≥14px bold):  3:1 ratio (AA)    |  4.5:1 ratio (AAA)
UI components and graphics:         3:1 ratio (AA)
```

Tools: WebAIM Contrast Checker, axe DevTools, Lighthouse.

### Semantic HTML First
```html
<!-- ❌ Bad: div soup -->
<div class="nav">
  <div class="nav-item" onclick="navigate()">Home</div>
</div>

<!-- ✅ Good: semantic elements -->
<nav aria-label="Main navigation">
  <a href="/">Home</a>
</nav>
```

Semantic elements provide built-in accessibility:
- `<button>` — focusable, activatable with Enter/Space
- `<a href>` — focusable, activatable with Enter, announced as link
- `<nav>`, `<main>`, `<aside>`, `<footer>` — landmark regions
- `<h1>`-`<h6>` — heading hierarchy for screen reader navigation
- `<label for="id">` — associates label with form control

### ARIA Patterns for Custom Widgets

#### Modal Dialog
```html
<div role="dialog" aria-modal="true" aria-labelledby="dialog-title">
  <h2 id="dialog-title">Confirm deletion</h2>
  <p>This action cannot be undone.</p>
  <button>Cancel</button>
  <button>Delete</button>
</div>
```
Focus management: trap focus inside modal, return focus to trigger on close.

#### Tabs
```html
<div role="tablist" aria-label="Settings">
  <button role="tab" aria-selected="true" aria-controls="panel-1" id="tab-1">General</button>
  <button role="tab" aria-selected="false" aria-controls="panel-2" id="tab-2">Security</button>
</div>
<div role="tabpanel" id="panel-1" aria-labelledby="tab-1">...</div>
```
Keyboard: Arrow keys to switch tabs, Tab to enter panel content.

#### Combobox (Autocomplete)
```html
<label for="search">Search</label>
<input id="search" role="combobox" aria-expanded="true" aria-controls="listbox-1"
       aria-activedescendant="option-2" autocomplete="off" />
<ul id="listbox-1" role="listbox">
  <li id="option-1" role="option">Apple</li>
  <li id="option-2" role="option" aria-selected="true">Banana</li>
</ul>
```

### Keyboard Navigation Requirements

| Widget | Keys |
|--------|------|
| Button | Enter, Space to activate |
| Link | Enter to follow |
| Tabs | Arrow Left/Right to switch, Tab to enter panel |
| Menu | Arrow Up/Down to navigate, Enter to select, Escape to close |
| Modal | Tab/Shift+Tab to cycle, Escape to close |
| Tree | Arrow Up/Down to navigate, Arrow Right to expand, Arrow Left to collapse |

### Focus Management
```javascript
// Trap focus in modal
function trapFocus(element) {
  const focusable = element.querySelectorAll(
    'a[href], button:not([disabled]), input:not([disabled]), select, textarea, [tabindex]:not([tabindex="-1"])'
  );
  const first = focusable[0];
  const last = focusable[focusable.length - 1];

  element.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  });
  first.focus();
}
```

### Screen Reader Testing Checklist
- [ ] All images have meaningful alt text (or `alt=""` for decorative)
- [ ] Headings form a logical hierarchy (no skipped levels)
- [ ] Landmark regions are labeled (`<nav aria-label="Main">`)
- [ ] Form inputs have associated labels
- [ ] Error messages are announced (aria-live or aria-describedby)
- [ ] Dynamic content updates are announced (aria-live="polite")
- [ ] Custom widgets follow WAI-ARIA Authoring Practices

## Przykłady

### Example: Accessible form with validation
```html
<form novalidate>
  <div>
    <label for="email">Email address</label>
    <input id="email" type="email" aria-required="true"
           aria-invalid="true" aria-describedby="email-error" />
    <p id="email-error" role="alert">Please enter a valid email address.</p>
  </div>
</form>
```

### Example: Skip navigation link
```html
<a href="#main-content" class="sr-only focus:not-sr-only">
  Skip to main content
</a>
<!-- ... header, nav ... -->
<main id="main-content">...</main>
```

## Anty-wzorce

1. **ARIA overuse**: don't add ARIA to elements that already have semantics (`<button role="button">`)
2. **Disabled focus styles**: `outline: none` without replacement — users can't see where they are
3. **Mouse-only interactions**: hover tooltips, drag-only — always provide keyboard alternative
4. **Color as only indicator**: red text for errors — add icon, text label, or pattern too
5. **Auto-playing media**: unexpected audio/video — provide pause/stop controls
6. **Placeholder as label**: placeholders disappear on focus — always use visible `<label>`
7. **Infinite scroll without keyboard access**: provide "Load more" button alternative
8. **Missing live regions**: dynamic content changes invisible to screen readers — use `aria-live`
