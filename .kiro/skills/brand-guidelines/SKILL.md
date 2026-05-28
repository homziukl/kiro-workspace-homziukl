---
name: "Brand Guidelines"
version: "1.0.0"
description: "Brand consistency: colors, typography, spacing, visual identity, design tokens"
tags:
  - branding
  - design
  - guidelines
  - identity
---

# Brand Guidelines

## Kiedy używać
- Tworzenie brand guidelines dla nowego projektu/firmy
- Definiowanie design tokens (colors, spacing, typography)
- Zapewnienie spójności wizualnej across platforms
- Audyt istniejącego branding pod kątem consistency
- Tworzenie brand assets (logo usage, color palette, templates)

## Instrukcje
1. **Brand identity fundamentals:**
   - **Mission:** dlaczego firma istnieje (1 zdanie)
   - **Vision:** dokąd zmierza (1 zdanie)
   - **Values:** 3-5 core values
   - **Personality:** jeśli marka byłaby osobą — jaka? (3-5 adjectives)
   - **Voice & tone:** jak marka mówi (formal/casual, serious/playful)
2. **Color palette:**
   - Primary: 1-2 kolory (logo, CTA, key elements)
   - Secondary: 2-3 kolory (supporting elements)
   - Neutral: gray scale (text, backgrounds, borders)
   - Semantic: success (green), warning (orange), error (red), info (blue)
   - Accessibility: min 4.5:1 contrast ratio (WCAG AA)
   - Dark mode variants dla każdego koloru
3. **Typography:**
   - Heading font: 1 font (bold, distinctive)
   - Body font: 1 font (readable, neutral)
   - Monospace: 1 font (code, technical content)
   - Scale: modular scale (1.25 ratio: 12, 15, 19, 24, 30, 37, 47)
   - Line height: 1.5 body, 1.2 headings
   - Max width: 65-75 characters per line
4. **Spacing system:**
   - Base unit: 4px lub 8px
   - Scale: 4, 8, 12, 16, 24, 32, 48, 64, 96
   - Consistent padding/margin across components
   - Vertical rhythm: spacing between sections
5. **Logo usage:**
   - Primary logo (full color)
   - Monochrome variants (black, white)
   - Minimum size (legibility)
   - Clear space (minimum padding around logo)
   - Don'ts: stretch, rotate, change colors, add effects
6. **Design tokens (code):**
   - CSS custom properties lub design token files
   - Single source of truth for all platforms
   - Semantic naming: `--color-primary` nie `--blue-500`

## Przykłady
```css
/* Design Tokens — CSS Custom Properties */
:root {
  /* Colors — Primary */
  --color-primary-50: #eff6ff;
  --color-primary-100: #dbeafe;
  --color-primary-500: #3b82f6;
  --color-primary-600: #2563eb;
  --color-primary-700: #1d4ed8;
  --color-primary-900: #1e3a5f;

  /* Colors — Semantic */
  --color-success: #22c55e;
  --color-warning: #f59e0b;
  --color-error: #ef4444;
  --color-info: #3b82f6;

  /* Colors — Neutral */
  --color-text-primary: #111827;
  --color-text-secondary: #6b7280;
  --color-bg-primary: #ffffff;
  --color-bg-secondary: #f9fafb;
  --color-border: #e5e7eb;

  /* Typography */
  --font-heading: 'Inter', sans-serif;
  --font-body: 'Inter', sans-serif;
  --font-mono: 'JetBrains Mono', monospace;

  /* Font sizes (modular scale 1.25) */
  --text-xs: 0.75rem;    /* 12px */
  --text-sm: 0.875rem;   /* 14px */
  --text-base: 1rem;     /* 16px */
  --text-lg: 1.125rem;   /* 18px */
  --text-xl: 1.25rem;    /* 20px */
  --text-2xl: 1.5rem;    /* 24px */
  --text-3xl: 1.875rem;  /* 30px */
  --text-4xl: 2.25rem;   /* 36px */

  /* Spacing (8px base) */
  --space-1: 0.25rem;  /* 4px */
  --space-2: 0.5rem;   /* 8px */
  --space-3: 0.75rem;  /* 12px */
  --space-4: 1rem;     /* 16px */
  --space-6: 1.5rem;   /* 24px */
  --space-8: 2rem;     /* 32px */
  --space-12: 3rem;    /* 48px */
  --space-16: 4rem;    /* 64px */

  /* Border radius */
  --radius-sm: 0.25rem;
  --radius-md: 0.5rem;
  --radius-lg: 1rem;
  --radius-full: 9999px;

  /* Shadows */
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px rgba(0, 0, 0, 0.1);
  --shadow-lg: 0 10px 15px rgba(0, 0, 0, 0.1);
}

/* Dark mode */
[data-theme="dark"] {
  --color-text-primary: #f9fafb;
  --color-text-secondary: #9ca3af;
  --color-bg-primary: #111827;
  --color-bg-secondary: #1f2937;
  --color-border: #374151;
}
```

```markdown
## Brand Guidelines Document Structure

### 1. Brand Story
- Mission, Vision, Values
- Brand personality (5 adjectives)
- Target audience

### 2. Logo
- Primary logo + variants
- Minimum size: 32px height
- Clear space: 1x logo height on all sides
- Usage don'ts (with visual examples)

### 3. Color Palette
- Primary, Secondary, Neutral, Semantic
- HEX, RGB, HSL values
- Accessibility contrast ratios
- Dark mode variants

### 4. Typography
- Font families + fallbacks
- Size scale + line heights
- Usage rules (when to use which size)

### 5. Spacing & Layout
- Grid system (12-column)
- Spacing scale
- Breakpoints (mobile, tablet, desktop)

### 6. Components
- Buttons, inputs, cards, modals
- States: default, hover, active, disabled, focus
- Consistent across all platforms
```

## Anty-wzorce
- Zbyt wiele kolorów — max 5-6 (primary + secondary + neutrals + semantic)
- Brak dark mode — w 2024 to must-have
- Inconsistent spacing — "na oko" zamiast systemu
- Logo bez clear space rules — logo wciśnięte w róg wygląda źle
- Brak accessibility check — kolory mogą być nieczytelne
- Guidelines bez code implementation — design tokens muszą być w kodzie
