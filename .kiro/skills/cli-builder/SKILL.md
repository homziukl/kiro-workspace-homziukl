---
name: "CLI Builder"
version: "1.0.0"
description: "Commander.js, Click/Typer, Cobra, clap, prompts, progress bars, colored output, shell completion"
tags:
  - cli
  - commander
  - click
  - cobra
  - clap
  - terminal
  - shell-completion
---

# CLI Builder

## Kiedy używać
Aktywuj ten skill gdy:
- Budowanie CLI tool (Node.js, Python, Go, Rust)
- Wybór framework: Commander.js vs Click/Typer vs Cobra vs clap
- Implementacja interactive prompts, progress bars, colored output
- Shell completion (bash, zsh, fish)
- Pliki `**/cli/**`, `**/commands/**`, `**/cmd/**` aktywują ten skill

## Instrukcje

### Framework Selection
| Language | Framework | Strengths |
|----------|-----------|-----------|
| Node.js | Commander.js | Simple, popular, good for small-medium CLIs |
| Node.js | oclif | Enterprise CLIs, plugins, auto-docs |
| Python | Click | Decorators, composable, well-documented |
| Python | Typer | Type hints → CLI args, modern, auto-complete |
| Go | Cobra | Standard for Go CLIs (kubectl, gh, docker) |
| Rust | clap | Derive macros, fast, compile-time validation |

### Commander.js (Node.js)
```typescript
import { Command } from 'commander';
import chalk from 'chalk';
import ora from 'ora';

const program = new Command();

program
  .name('myctl')
  .description('My CLI tool')
  .version('1.0.0');

program
  .command('deploy')
  .description('Deploy application')
  .argument('<environment>', 'target environment')
  .option('-t, --tag <tag>', 'image tag', 'latest')
  .option('--dry-run', 'simulate deployment')
  .action(async (environment, options) => {
    const spinner = ora(`Deploying to ${environment}...`).start();
    try {
      await deploy(environment, options.tag, options.dryRun);
      spinner.succeed(chalk.green(`Deployed to ${environment}`));
    } catch (error) {
      spinner.fail(chalk.red(`Deploy failed: ${error.message}`));
      process.exit(1);
    }
  });

program.parse();
```

### Typer (Python)
```python
import typer
from rich.console import Console
from rich.progress import track

app = typer.Typer(help="My CLI tool")
console = Console()

@app.command()
def deploy(
    environment: str = typer.Argument(..., help="Target environment"),
    tag: str = typer.Option("latest", "--tag", "-t", help="Image tag"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Simulate deployment"),
):
    """Deploy application to target environment."""
    if dry_run:
        console.print(f"[yellow]DRY RUN:[/] Would deploy {tag} to {environment}")
        return
    
    with console.status(f"Deploying to {environment}..."):
        result = run_deploy(environment, tag)
    
    console.print(f"[green]✓[/] Deployed {tag} to {environment}")

@app.command()
def status(environment: str = typer.Argument(...)):
    """Check deployment status."""
    info = get_status(environment)
    console.print_json(data=info)

if __name__ == "__main__":
    app()
```

### Cobra (Go)
```go
package cmd

import (
    "fmt"
    "github.com/spf13/cobra"
)

var tag string
var dryRun bool

var deployCmd = &cobra.Command{
    Use:   "deploy [environment]",
    Short: "Deploy application",
    Args:  cobra.ExactArgs(1),
    RunE: func(cmd *cobra.Command, args []string) error {
        env := args[0]
        if dryRun {
            fmt.Printf("DRY RUN: Would deploy %s to %s\n", tag, env)
            return nil
        }
        return runDeploy(env, tag)
    },
}

func init() {
    rootCmd.AddCommand(deployCmd)
    deployCmd.Flags().StringVarP(&tag, "tag", "t", "latest", "Image tag")
    deployCmd.Flags().BoolVar(&dryRun, "dry-run", false, "Simulate deployment")
}
```

### UX Best Practices
```
1. HELP TEXT: every command and option has a description
2. EXIT CODES: 0 = success, 1 = error, 2 = usage error
3. COLORS: green = success, yellow = warning, red = error (respect NO_COLOR env)
4. PROGRESS: spinner for short ops, progress bar for long ops
5. CONFIRMATION: destructive actions require --yes or interactive confirm
6. QUIET MODE: --quiet flag suppresses non-essential output
7. JSON OUTPUT: --json flag for machine-readable output (piping)
8. VERBOSE: -v / --verbose for debug information
```

### Shell Completion
```bash
# Cobra (Go) — built-in
myctl completion bash > /etc/bash_completion.d/myctl
myctl completion zsh > "${fpath[1]}/_myctl"

# Click (Python)
eval "$(_MYCTL_COMPLETE=bash_source myctl)"

# Commander.js — use tabtab or omelette
```

## Przykłady

### Example: CLI project structure (Node.js)
```
myctl/
├── src/
│   ├── commands/
│   │   ├── deploy.ts
│   │   ├── status.ts
│   │   └── config.ts
│   ├── utils/
│   │   ├── logger.ts
│   │   └── config.ts
│   └── index.ts
├── package.json        # "bin": { "myctl": "./dist/index.js" }
├── tsconfig.json
└── README.md
```

## Anty-wzorce

1. **No help text**: users can't discover features — every command and option needs description
2. **Silent failures**: command fails with no output — always print error message and exit with non-zero code
3. **No confirmation for destructive ops**: `delete --all` without confirmation — require `--yes` or interactive prompt
4. **Ignoring NO_COLOR**: colors break piping and accessibility — respect `NO_COLOR` environment variable
5. **No machine-readable output**: can't pipe to jq or other tools — provide `--json` flag
6. **Hardcoded paths**: `~/.myctl/config` without override — support `--config` flag and env var
7. **No version command**: users can't report which version they're using — always include `--version`
8. **Inconsistent naming**: mix of `get-status`, `getStatus`, `status_get` — pick one convention (kebab-case recommended)
