# Contributing — jak rozszerzać Kiro Power Agent

## Dodawanie nowego steering file

1. Utwórz plik `.kiro/steering/nazwa.md`
2. Dodaj frontmatter YAML:
```yaml
---
inclusion: always | auto | manual
globs:          # tylko dla auto
  - "**/*.ext"
---
```
3. Napisz treść w Markdown
4. Zaktualizuj `.kiro/steering/index.md`

## Dodawanie nowego agenta

1. Utwórz plik `.kiro/agents/nazwa.yaml`
2. Format:
```yaml
name: "agent-name"
description: "Opis specjalizacji"
tools:
  - file_read
  - file_write
  - search
  - terminal
system_prompt: |
  System prompt agenta...
```
3. Zaktualizuj `.kiro/steering/rules-common.md` (sekcja Agents)

## Dodawanie nowego skilla

1. Utwórz katalog `.kiro/skills/nazwa-skilla/`
2. Utwórz plik `SKILL.md`:
```markdown
---
name: "Skill Name"
version: "1.0.0"
description: "Opis"
tags:
  - tag1
---

# Skill Name

## Kiedy używać
...

## Instrukcje
...

## Przykłady
...

## Anty-wzorce
...
```
3. Zaktualizuj `.kiro/steering/skill-activation-map.md`

## Dodawanie nowego hooka

1. Utwórz plik `.kiro/hooks/nazwa.json`
2. Format:
```json
{
  "name": "Hook Name",
  "version": "1.0.0",
  "description": "Opis + instrukcja instalacji wymaganych narzędzi",
  "when": {
    "type": "fileEdited|fileCreated|preToolUse|postToolUse|postTaskExecution",
    "patterns": ["*.ts"],
    "toolTypes": ["write"]
  },
  "then": {
    "type": "runCommand|askAgent",
    "command": "command",
    "prompt": "prompt"
  }
}
```

## Konwencje
- Nazwy plików: kebab-case (np. `my-new-skill`)
- Język: polski z angielskimi terminami technicznymi
- Każdy komponent musi być samowystarczalny (brak cross-dependencies)
- Skills: zawsze 4 sekcje (Kiedy używać, Instrukcje, Przykłady, Anty-wzorce)
- Hooks: zawsze opis z instrukcją instalacji wymaganych narzędzi
