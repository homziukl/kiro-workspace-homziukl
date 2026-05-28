---
trigger: manual
command: "#cli-init"
description: "Scaffold CLI tool project per language — Node.js, Python, Go, Rust"
globs: []
---

# CLI Tool Scaffolding

## Activation
User types `#cli-init` to scaffold a new CLI tool project.

## Step 1: Language Selection
Ask the user:
- Which language? (Node.js, Python, Go, Rust)
- CLI name? (kebab-case, e.g., `my-tool`)
- Description? (one sentence)

## Step 2: Feature Selection
Ask which features to include:
- [ ] Subcommands (deploy, status, config)
- [ ] Interactive prompts (inquirer/survey)
- [ ] Progress bars and spinners
- [ ] Colored output
- [ ] JSON output mode (--json)
- [ ] Shell completion (bash/zsh/fish)
- [ ] Configuration file support (~/.mytool/config)
- [ ] Verbose/quiet modes

## Step 3: Generate Project
Based on language, scaffold:
- **Node.js**: Commander.js + chalk + ora, TypeScript, tsup build
- **Python**: Typer + rich, pyproject.toml, entry point
- **Go**: Cobra + viper, go.mod, cmd/ structure
- **Rust**: clap (derive), Cargo.toml, src/main.rs + src/commands/

## Step 4: Verify
- Build the project
- Run `--help` to verify
- Run `--version` to verify
- Test one subcommand
