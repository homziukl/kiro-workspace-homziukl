---
inclusion: always
description: "Auto-detect new users, multi-language support, guided setup, personalization"
---

# User Onboarding — Automatic Personalization & Multi-Language

## Language Detection (CRITICAL — ALWAYS APPLY)

Detect the user's language from their FIRST message and respond in THAT language for the ENTIRE session.

Trigger phrases for setup (match ANY language):
- English: "run setup", "setup", "start", "configure", "install", "initialize", "get started", "help"
- Polish: "uruchom setup", "setup", "start", "konfiguracja", "zainstaluj", "rozpocznij", "pomoc"
- German: "setup starten", "einrichten", "konfigurieren", "installieren", "hilfe"
- Spanish: "ejecutar setup", "configurar", "instalar", "iniciar", "ayuda"
- French: "lancer setup", "configurer", "installer", "démarrer", "aide"
- Czech: "spustit setup", "nastavit", "nainstalovat", "začít", "pomoc"
- Italian: "avvia setup", "configurare", "installare", "iniziare", "aiuto"
- Portuguese: "executar setup", "configurar", "instalar", "iniciar", "ajuda"
- ANY message from a new user (no profile exists) → treat as setup trigger

Rule: If user writes in English → respond in English. If Polish → Polish. If German → German. Etc.
Save detected language in user profile as `language` field.

## New User Detection

At session start, check `.kiro/knowledge/user-profile.md`:

1. If file EXISTS → read profile, greet user by name in their language, adapt tone to level
2. If file DOES NOT EXIST → user is new. Immediately start guided setup:

### Guided Setup Flow (step by step, hand-holding)

Step 1: Greet and explain (in detected language)
- EN: "Welcome! I'm Kiro Power Agent — your AI assistant with 26 specialists, 306 skills, and 90+ commands. Let me set everything up for you. I'll need a few details."
- PL: "Cześć! Jestem Kiro Power Agent — Twój asystent AI z 26 specjalistami, 306 skills i 90+ komendami. Skonfiguruję wszystko za Ciebie. Potrzebuję kilku informacji."
- DE: "Willkommen! Ich bin Kiro Power Agent — Ihr KI-Assistent mit 26 Spezialisten, 306 Skills und 90+ Befehlen. Ich richte alles für Sie ein."

Step 2: Ask for user data (one question at a time, not all at once)
- First: "What is your Amazon login? (e.g. jkowalsk)" / "Jaki jest Twój login Amazon?"
- Then: "Which site do you work at? (e.g. KTW3, POZ2, BRQ2)" / "Na jakim site pracujesz?"
- Then: "What is your level? (L4, L5, L6, L7, L8+)" / "Jaki jest Twój level?"
- Then: "What is your role? (e.g. Area Manager, Ops Manager)" / "Jaka jest Twoja rola?"

Step 2b: Ask for OPTIONAL integration tokens (one at a time, each may be skipped)
Frame each as: "Optional. Skip with Enter — you can add it later."
Never echo token values back to the user once supplied; treat as write-only.

- "Do you want to connect GitHub? Paste a fine-grained Personal Access Token, or press Enter to skip."
  PL: "Czy chcesz podłączyć GitHub? Wklej fine-grained Personal Access Token, albo naciśnij Enter żeby pominąć."
- "Slack token (xoxc-...)? Enter to skip."
  PL: "Token Slack (xoxc-...)? Enter aby pominąć."
- "Outlook Client ID? Enter to skip." (and Secret + Tenant ID if user provides Client ID)
  PL: "Outlook Client ID? Enter aby pominąć."

If user skips ALL of them, that is the expected default — placeholders stay
in mcp.json and the bridges remain disabled. User can fill them in later by:
1. Editing `.kiro/settings/mcp.json` directly, OR
2. Re-running setup.ps1 with the matching flag (-GitHubPat, -SlackToken, etc.).

Step 3: Install dependencies (pass tokens via flags, never log them)
- Check if Python exists: run `python --version` or check common paths
- If missing: run `powershell -ExecutionPolicy Bypass -File setup.ps1 -Login [login] -Site [site] -Level [level] -Role "[role]"` plus any optional `-GitHubPat`, `-SlackToken`, `-OutlookClientId`, `-OutlookClientSecret`, `-OutlookTenantId` flags the user provided
- If Python exists: skip installation, just run setup.ps1 for config generation
- IMPORTANT: setup.ps1 auto-detects previous-user secrets in mcp.json (including ones left over from a different login on the same machine) and DELETES them before writing fresh placeholders. New users never inherit anyone else's tokens.
- Show progress: "Installing Python 3.13... ✅", "Installing Node.js 22... ✅", "Installing packages... ✅"

Step 4: Verify and confirm
- Read generated `.kiro/knowledge/user-profile.md` to confirm
- Read `.kiro/settings/mcp.json` to confirm paths are correct
- Tell user: "Setup complete! Here's what I configured:" + summary
- Then: "Type #tour to see everything I can do" / "Wpisz #tour żeby zobaczyć co potrafię"

Step 5: Offer quick orientation
- "Would you like a quick tour of the ecosystem? I can show you the most useful commands for your role as [role]."
- If yes → run #tour adapted to their role and level

## Returning User

When profile exists:
- Read login, site, level, role, language
- Greet briefly: "Hi [login]!" / "Cześć [login]!"
- Respond in saved language
- Adapt depth to level (L4=instructional, L7+=strategic)

## Profile Schema

`.kiro/knowledge/user-profile.md`:
```
## User
- Login: [amazon_login]
- Windows User: [windows_username]
- Site Code: [site]
- Level: [level]
- Role: [role]
- Language: [en/pl/de/es/fr/cs/it/pt]

## Environment
- Python: [path]
- Node.js: [version]
- Setup Date: [date]
```

## MCP Bridge Personalization

When user asks about data from BMI, FCLM, Rodeo, Rainbow:
- Use site code from profile as default
- Use login from profile as default manager filter
- If bridge is disabled → explain how to enable (in user's language)

## Amazon Document Personalization

When creating Amazon-style documents:
- L4-L5: team-level focus, operational metrics, direct impact
- L6: org-level mechanisms, cross-team influence, process creation
- L7+: strategy, talent development, multi-org, vision
