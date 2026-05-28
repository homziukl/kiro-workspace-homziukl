---
name: "CSS Architecture"
version: "1.0.0"
description: "BEM, CSS Modules, Tailwind, CSS-in-JS, custom properties, performance"
tags:
  - css
  - scss
  - tailwind
  - css-modules
  - css-in-js
  - bem
---

# CSS Architecture

## Kiedy używać
Aktywuj ten skill gdy:
- Wybór strategii stylowania dla projektu (BEM, Modules, Tailwind, CSS-in-JS)
- Praca z plikami `*.css`, `*.scss`, `*.styled.*`, `tailwind.config.*`
- Organizacja CSS w dużym projekcie — naming, file structure, specificity
- Optymalizacja CSS performance (critical CSS, purging, code splitting)
- Migracja między podejściami do stylowania
- Definiowanie CSS custom properties (design tokens w CSS)

## Instrukcje

### Methodology Comparison

| Approach | Scoping | Bundle | DX | Best For |
|----------|---------|--------|-----|----------|
| BEM | Convention | Global CSS | Simple | Traditional projects, teams |
| CSS Modules | Automatic | Per-component | Good | React/Vue component projects |
| Tailwind | Utility classes | Purged | Fast | Rapid prototyping, design systems |
| CSS-in-JS | Runtime/build | Per-component | TypeScript | Dynamic styles, theming |
| Vanilla Extract | Build-time | Per-component | TypeScript | Type-safe, zero-runtime |

### BEM (Block Element Modifier)
```css
/* Block */
.card { }

/* Element (part of block) */
.card__title { }
.card__image { }
.card__body { }

/* Modifier (variation) */
.card--featured { }
.card--compact { }
.card__title--large { }
```

Rules: one block per file, elements belong to block (not nested blocks), max 2 levels.

### CSS Modules
```tsx
// Button.module.css
.button { padding: 0.5rem 1rem; border-radius: 4px; }
.primary { background: var(--color-primary); color: white; }
.large { padding: 0.75rem 1.5rem; font-size: 1.125rem; }

// Button.tsx
import styles from './Button.module.css';
const Button = ({ variant, size, children }) => (
  <button className={clsx(styles.button, styles[variant], styles[size])}>
    {children}
  </button>
);
```

Benefits: automatic scoping (hashed class names), no naming collisions, tree-shakeable.

### Tailwind CSS
```html
<button class="inline-flex items-center px-4 py-2 bg-blue-600 text-white
               font-medium rounded-md hover:bg-blue-700 focus:outline-none
               focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
               transition-colors disabled:opacity-50 disabled:cursor-not-allowed">
  Save changes
</button>
```

Tailwind config for design tokens:
```javascript
// tailwind.config.js
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: { 50: '#eff6ff', 500: '#3b82f6', 700: '#1d4ed8' },
        danger: { 500: '#ef4444', 700: '#b91c1c' },
      },
      spacing: { '18': '4.5rem', '88': '22rem' },
      fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] },
    },
  },
  plugins: [require('@tailwindcss/forms'), require('@tailwindcss/typography')],
};
```

### CSS-in-JS (styled-components / Emotion)
```tsx
const Button = styled.button<{ variant: 'primary' | 'secondary' }>`
  padding: ${({ theme }) => `${theme.spacing.sm} ${theme.spacing.md}`};
  border-radius: ${({ theme }) => theme.radius.md};
  background: ${({ variant, theme }) =>
    variant === 'primary' ? theme.colors.primary : 'transparent'};
  color: ${({ variant, theme }) =>
    variant === 'primary' ? 'white' : theme.colors.primary};
  &:hover { opacity: 0.9; }
`;
```

### CSS Custom Properties (Variables)
```css
:root {
  /* Primitive tokens */
  --blue-500: #3b82f6;
  --gray-100: #f3f4f6;

  /* Semantic tokens */
  --color-primary: var(--blue-500);
  --color-bg: #ffffff;
  --color-text: #1a1a1a;
  --color-border: var(--gray-100);

  /* Component tokens */
  --button-bg: var(--color-primary);
  --button-radius: 8px;
  --button-padding: 0.5rem 1rem;
}

[data-theme="dark"] {
  --color-bg: #0f172a;
  --color-text: #f1f5f9;
  --color-border: #334155;
}
```

Three-tier token system: primitive → semantic → component.

### CSS Performance

#### Critical CSS
Extract above-the-fold CSS and inline it:
```html
<head>
  <style>/* Critical CSS inlined here */</style>
  <link rel="preload" href="styles.css" as="style" onload="this.rel='stylesheet'" />
</head>
```

#### Specificity Management
```
0,0,0,1  — element selector (p, div)
0,0,1,0  — class selector (.card)
0,1,0,0  — ID selector (#header)
1,0,0,0  — inline style
```
Keep specificity flat: prefer classes, avoid IDs, never use `!important` (except utilities).

#### Selector Performance
```css
/* ❌ Slow: universal, deep nesting */
.sidebar > div > ul > li > a { }

/* ✅ Fast: single class */
.sidebar-link { }
```

## Przykłady

### Example: CSS file organization (ITCSS)
```
styles/
├── 01-settings/     # Variables, tokens (no CSS output)
├── 02-tools/        # Mixins, functions (no CSS output)
├── 03-generic/      # Reset, normalize, box-sizing
├── 04-elements/     # Bare HTML elements (h1, a, input)
├── 05-objects/       # Layout patterns (grid, container)
├── 06-components/   # UI components (card, button, modal)
├── 07-utilities/    # Overrides (!important allowed here only)
└── main.scss        # Import all layers in order
```

### Example: Tailwind component extraction
```css
/* When utility classes get repetitive, extract to @apply */
@layer components {
  .btn { @apply inline-flex items-center px-4 py-2 font-medium rounded-md transition-colors; }
  .btn-primary { @apply btn bg-blue-600 text-white hover:bg-blue-700; }
  .btn-secondary { @apply btn bg-gray-100 text-gray-900 hover:bg-gray-200; }
}
```

## Anty-wzorce

1. **Deep nesting**: `.sidebar .nav .list .item .link` — max 3 levels, prefer flat classes
2. **!important abuse**: signals specificity war — fix the root cause instead
3. **Inline styles for layout**: use classes — inline styles can't be responsive or themed
4. **Mixing methodologies**: BEM + Tailwind + CSS-in-JS in one project — pick one primary approach
5. **No purging unused CSS**: ship only what you use — configure PurgeCSS or Tailwind's content config
6. **Magic numbers**: `margin-top: 37px` — use spacing tokens from design system
7. **Duplicated values**: same color in 20 places — use CSS custom properties or tokens
8. **No dark mode support**: design for both themes from the start using semantic tokens
