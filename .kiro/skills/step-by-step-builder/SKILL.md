---
name: "Step-by-Step Builder"
version: "1.0.0"
description: "Project scaffolding walkthroughs, tool installation, configuration tutorials, and 'from zero to working app' guides"
tags:
  - scaffolding
  - setup
  - tutorial
  - beginner
  - walkthrough
  - installation
  - configuration
---

# Step-by-Step Builder

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik chce stworzyć nowy projekt od zera ("from zero to working")
- Potrzebna jest instalacja narzędzi (Node.js, Python, Docker, etc.)
- Konfiguracja środowiska deweloperskiego (IDE, linter, formatter, git hooks)
- Scaffolding projektu z wybranym frameworkiem (Next.js, Django, Spring Boot, etc.)
- Użytkownik pyta "jak zacząć?" lub "jak skonfigurować X?"
- Migracja z jednego narzędzia/frameworka na inny

## Instrukcje

### Zasada "From Zero to Working"
Każdy walkthrough musi doprowadzić użytkownika od pustego katalogu do działającej aplikacji.
Nigdy nie zakładaj, że coś jest już zainstalowane — zawsze sprawdź i zainstaluj jeśli brakuje.

### Struktura walkthrough
1. **Prerequisites check** — sprawdź wersje wymaganych narzędzi
2. **Installation** — zainstaluj brakujące narzędzia z dokładnymi komendami
3. **Project creation** — scaffolding z wybranym narzędziem (create-next-app, django-admin, etc.)
4. **Configuration** — pliki konfiguracyjne z wyjaśnieniem każdej opcji
5. **First run** — uruchom projekt i zweryfikuj że działa
6. **Development setup** — linter, formatter, git hooks, IDE settings
7. **Next steps** — co dalej? (routing, database, auth, deployment)

### Prerequisites Check Pattern
```bash
# Always check before installing
node --version    # Expected: v18+ for modern projects
npm --version     # Expected: v9+
git --version     # Expected: v2.30+
python --version  # Expected: v3.10+ for modern Python
```
If missing, provide OS-specific installation instructions (macOS/brew, Windows/winget, Linux/apt).

### Project Scaffolding Templates

#### Frontend (React/Next.js)
```bash
npx create-next-app@latest my-app --typescript --tailwind --eslint --app --src-dir
cd my-app
npm install          # Install dependencies
npm run dev          # Verify it works → http://localhost:3000
```

#### Backend (Python/FastAPI)
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install fastapi uvicorn
# Create main.py with minimal endpoint
uvicorn main:app --reload  # Verify → http://localhost:8000/docs
```

#### Backend (Node/Express)
```bash
mkdir my-api && cd my-api
npm init -y
npm install express typescript @types/express ts-node nodemon
npx tsc --init
# Create src/index.ts with minimal server
npm run dev  # Verify → http://localhost:3000
```

#### Full-Stack (Docker Compose)
```yaml
# docker-compose.yml — explain each service
services:
  frontend:
    build: ./frontend
    ports: ["3000:3000"]
  backend:
    build: ./backend
    ports: ["8000:8000"]
  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: dev_password
```

### Configuration Explanation Pattern
For every config file, explain each option:
```javascript
// next.config.js
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,    // Catches common React mistakes in development
  swcMinify: true,          // Uses SWC compiler for faster builds (vs Terser)
  images: {
    domains: ['example.com'], // Whitelist external image domains for next/image
  },
};
```

### Development Environment Setup
1. **ESLint** — code quality rules, catch bugs early
2. **Prettier** — consistent formatting, no style debates
3. **Husky + lint-staged** — pre-commit hooks, enforce quality
4. **EditorConfig** — consistent settings across IDEs
5. **.gitignore** — never commit node_modules, .env, build artifacts
6. **TypeScript** — strict mode from day one, catch type errors

### Error Recovery
When a step fails:
1. Show the exact error message and explain what it means
2. Provide the most common fix for that error
3. If fix doesn't work, provide alternative approach
4. Never skip a failed step — resolve before moving on

### Progressive Complexity
- **Level 1**: Minimal setup, default configs, "just make it work"
- **Level 2**: Custom configs, linting, testing setup, environment variables
- **Level 3**: CI/CD, Docker, monitoring, production-ready configuration

## Przykłady

### Example: "I want to build a REST API with Node.js"
```
Step 1: Check prerequisites
  → node --version (need v18+)
  → npm --version (need v9+)

Step 2: Create project
  → mkdir my-api && cd my-api
  → npm init -y
  → npm install express cors helmet dotenv
  → npm install -D typescript @types/express @types/node ts-node nodemon

Step 3: Configure TypeScript
  → npx tsc --init (explain strict, outDir, rootDir)

Step 4: Create minimal server
  → src/index.ts with health check endpoint

Step 5: Verify
  → npm run dev → GET http://localhost:3000/health → { status: "ok" }

Step 6: Dev tools
  → ESLint + Prettier + .gitignore + .env.example
```

## Anty-wzorce

1. **Skipping prerequisites**: assuming tools are installed — always check first
2. **Wall of commands**: dumping 20 commands without explanation — explain each step
3. **Config without context**: copying config files without explaining what each option does
4. **Happy path only**: not preparing for common errors (port in use, permission denied, version mismatch)
5. **Too much at once**: setting up everything (auth, DB, CI/CD, monitoring) before the app even runs
6. **Outdated instructions**: using deprecated APIs or old package versions — always use latest stable
7. **Platform assumptions**: assuming macOS/Linux — always provide Windows alternatives
