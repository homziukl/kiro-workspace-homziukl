---
name: "Design System Builder"
version: "1.0.0"
description: "Component library, design tokens, theming, documentation, versioning, Storybook"
tags:
  - design-system
  - component-library
  - design-tokens
  - storybook
  - theming
  - ui-kit
---

# Design System Builder

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzenie lub rozbudowa design systemu / component library
- Definiowanie design tokens (kolory, spacing, typography, shadows)
- Konfiguracja theming (light/dark mode, brand themes)
- Setup Storybook lub innego narzędzia do dokumentacji komponentów
- Wersjonowanie komponentów i zarządzanie breaking changes
- Praca z plikami `*.css`, `*.scss`, `*.styled.*`, `tailwind.config.*`
- Tworzenie shared UI packages w monorepo

## Instrukcje

### Design Tokens

Design tokens to single source of truth dla wartości wizualnych:
```json
{
  "color": {
    "primary": { "50": "#eff6ff", "500": "#3b82f6", "900": "#1e3a5f" },
    "semantic": {
      "success": "{color.green.500}",
      "error": "{color.red.500}",
      "warning": "{color.amber.500}"
    }
  },
  "spacing": {
    "xs": "4px", "sm": "8px", "md": "16px", "lg": "24px", "xl": "32px"
  },
  "typography": {
    "fontFamily": { "sans": "Inter, system-ui, sans-serif", "mono": "JetBrains Mono, monospace" },
    "fontSize": { "sm": "0.875rem", "base": "1rem", "lg": "1.125rem", "xl": "1.25rem" }
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.05)",
    "md": "0 4px 6px rgba(0,0,0,0.1)",
    "lg": "0 10px 15px rgba(0,0,0,0.1)"
  },
  "borderRadius": { "sm": "4px", "md": "8px", "lg": "12px", "full": "9999px" }
}
```

### Token Transformation Pipeline
```
Design Tokens (JSON/YAML)
  → Style Dictionary / Tokens Studio
    → CSS Custom Properties (web)
    → Tailwind theme config (Tailwind projects)
    → Swift/Kotlin constants (mobile)
    → Figma variables (design)
```

### Component API Design

#### Props Interface Pattern
```typescript
interface ButtonProps {
  variant: 'primary' | 'secondary' | 'ghost' | 'danger';
  size: 'sm' | 'md' | 'lg';
  disabled?: boolean;
  loading?: boolean;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  children: React.ReactNode;
  onClick?: () => void;
}
```

Rules:
- Use union types for constrained values (variant, size)
- Optional props have sensible defaults
- Compose with native HTML attributes (`...rest` spread)
- Separate visual props from behavioral props

### Component Composition Patterns

#### Compound Components
```tsx
<Select>
  <Select.Trigger>Choose option</Select.Trigger>
  <Select.Content>
    <Select.Item value="a">Option A</Select.Item>
    <Select.Item value="b">Option B</Select.Item>
  </Select.Content>
</Select>
```

#### Slot Pattern (headless)
```tsx
<Dialog>
  <Dialog.Trigger asChild>
    <Button>Open</Button>
  </Dialog.Trigger>
  <Dialog.Content>
    <Dialog.Title>Confirm</Dialog.Title>
    <Dialog.Description>Are you sure?</Dialog.Description>
  </Dialog.Content>
</Dialog>
```

### Storybook Setup

#### Story Structure
```typescript
// Button.stories.tsx
import type { Meta, StoryObj } from '@storybook/react';
import { Button } from './Button';

const meta: Meta<typeof Button> = {
  title: 'Components/Button',
  component: Button,
  argTypes: {
    variant: { control: 'select', options: ['primary', 'secondary', 'ghost'] },
    size: { control: 'radio', options: ['sm', 'md', 'lg'] },
  },
};
export default meta;

type Story = StoryObj<typeof Button>;

export const Primary: Story = { args: { variant: 'primary', children: 'Click me' } };
export const Loading: Story = { args: { variant: 'primary', loading: true, children: 'Saving...' } };
```

### Versioning Strategy
- **Patch** (1.0.x): bug fixes, no API changes
- **Minor** (1.x.0): new components, new props (backward compatible)
- **Major** (x.0.0): breaking changes (renamed props, removed components)
- Use changesets for automated versioning in monorepo
- Deprecation warnings before removal (minimum 1 minor version)

### Theming Architecture
```css
/* Base tokens */
:root {
  --color-primary: #3b82f6;
  --color-bg: #ffffff;
  --color-text: #1a1a1a;
  --radius-md: 8px;
}

/* Dark theme override */
[data-theme="dark"] {
  --color-primary: #60a5fa;
  --color-bg: #0f172a;
  --color-text: #f1f5f9;
}
```

## Przykłady

### Example: Design system folder structure
```
packages/ui/
├── src/
│   ├── tokens/
│   │   ├── colors.json
│   │   ├── spacing.json
│   │   └── typography.json
│   ├── components/
│   │   ├── Button/
│   │   │   ├── Button.tsx
│   │   │   ├── Button.test.tsx
│   │   │   ├── Button.stories.tsx
│   │   │   └── index.ts
│   │   └── index.ts          # barrel export
│   ├── hooks/
│   └── utils/
├── .storybook/
├── package.json
└── tsconfig.json
```

### Example: Token-driven component
```tsx
const Button = ({ variant = 'primary', size = 'md', children, ...props }) => (
  <button
    className={clsx(
      'inline-flex items-center font-medium rounded-md transition-colors',
      variants[variant],
      sizes[size],
    )}
    {...props}
  >
    {children}
  </button>
);
```

## Anty-wzorce

1. **Hardcoded values**: use tokens, not raw `#3b82f6` or `16px` in components
2. **Inconsistent naming**: `btn-primary` vs `button--primary` — pick one convention
3. **No documentation**: undocumented components get misused or duplicated
4. **Premature abstraction**: don't build a component until you need it in 2+ places
5. **God components**: 500-line component with 30 props — decompose into smaller pieces
6. **No visual regression tests**: CSS changes break things silently — use Chromatic/Percy
7. **Tight coupling to framework**: tokens should be framework-agnostic (JSON → any platform)
8. **Skipping accessibility**: every component needs keyboard support and ARIA from day one
