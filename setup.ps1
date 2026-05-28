# ============================================================================
# Kiro Power Agent — Automated Setup Script
# Usage: Agent runs this automatically, or user runs: powershell -ExecutionPolicy Bypass -File setup.ps1
# ============================================================================

param(
    [string]$Login = "",
    [string]$Site = "",
    [string]$Level = "",
    [string]$Role = ""
)

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "  _  ___           ____                          " -ForegroundColor Cyan
Write-Host " | |/ (_)_ __ ___|  _ \ _____      _____ _ __   " -ForegroundColor Cyan
Write-Host " | ' /| | '__/ _ \ |_) / _ \ \ /\ / / _ \ '__|  " -ForegroundColor Cyan
Write-Host " | . \| | | | (_) |  __/ (_) \ V  V /  __/ |     " -ForegroundColor Cyan
Write-Host " |_|\_\_|_|  \___/|_|   \___/ \_/\_/ \___|_|     " -ForegroundColor Cyan
Write-Host ""
Write-Host "  A G E N T   v 2 . 0" -ForegroundColor Yellow
Write-Host "  Analyze * Create * Build * Connect * Deliver" -ForegroundColor DarkGray
Write-Host ""
Write-Host "  26 Agents | 306 Skills | 90+ Commands" -ForegroundColor DarkGray
Write-Host ""
Write-Host "  Created by Lukasz Dzieciaszek (homziukl) @ KTW3" -ForegroundColor DarkCyan
Write-Host ""
Write-Host "  ================================================" -ForegroundColor Cyan
Write-Host ""

# --------------------------------------------------------------------------
# Step 1: Detect current user
# --------------------------------------------------------------------------
$windowsUser = $env:USERNAME
$userHome = $env:USERPROFILE
Write-Host "[1/9] Detected user: $windowsUser" -ForegroundColor Green
Write-Host "       Home: $userHome"

# --------------------------------------------------------------------------
# Step 2: Gather user info (from args or interactive)
# --------------------------------------------------------------------------
Write-Host ""
Write-Host "[2/9] User configuration" -ForegroundColor Yellow

# Args are declared at the top of the script via param() block.
# This step uses them; if any are empty, prompt interactively.

if (-not $Login) { $Login = Read-Host "  Your Amazon login (e.g. jkowalsk)" }
if (-not $Login) { $Login = $windowsUser }

if (-not $Site) { $Site = Read-Host "  Your site code (e.g. KTW3, POZ2, BRQ2)" }
if (-not $Site) { $Site = "KTW3" }

if (-not $Level) { $Level = Read-Host "  Your level (e.g. L4, L5, L6, L7)" }
if (-not $Level) { $Level = "L5" }

if (-not $Role) { $Role = Read-Host "  Your role (e.g. Area Manager, Ops Manager)" }
if (-not $Role) { $Role = "Operations Manager" }

Write-Host "  Login: $Login | Site: $Site | Level: $Level | Role: $Role" -ForegroundColor Green

# --------------------------------------------------------------------------
# Step 3: Check and install Python 3.14
# --------------------------------------------------------------------------
Write-Host ""
Write-Host "[3/9] Checking Python..." -ForegroundColor Yellow

$pythonPath = $null
$pythonCandidates = @(
    "$userHome\AppData\Local\Programs\Python\Python314\python.exe",
    "$userHome\AppData\Local\Programs\Python\Python313\python.exe",
    "$userHome\AppData\Local\Programs\Python\Python312\python.exe",
    "$userHome\AppData\Local\Programs\Python\Python311\python.exe"
)

foreach ($candidate in $pythonCandidates) {
    if (Test-Path $candidate) {
        $pythonPath = $candidate
        break
    }
}

if (-not $pythonPath) {
    try {
        $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
        if ($pythonCmd) { $pythonPath = $pythonCmd.Source }
    } catch {}
}

if (-not $pythonPath) {
    Write-Host "  Python not found. Installing Python 3.14..." -ForegroundColor Red
    
    # Try winget first (fastest, no admin needed)
    $wingetAvailable = $false
    try { $null = Get-Command winget -ErrorAction SilentlyContinue; $wingetAvailable = $true } catch {}
    
    if ($wingetAvailable) {
        Write-Host "  Installing via winget..."
        winget install Python.Python.3.14 --accept-package-agreements --accept-source-agreements --silent 2>&1 | Out-Null
    } else {
        # Fallback: direct download
        Write-Host "  Downloading Python 3.14 installer..."
        $pythonInstaller = "$env:TEMP\python-3.14.0-amd64.exe"
        Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.14.0/python-3.14.0-amd64.exe" -OutFile $pythonInstaller
        Write-Host "  Installing Python (this may take a few minutes)..."
        Start-Process -FilePath $pythonInstaller -ArgumentList "/quiet", "InstallAllUsers=0", "PrependPath=1", "Include_pip=1" -Wait
        Remove-Item $pythonInstaller -ErrorAction SilentlyContinue
    }
    
    # Refresh PATH
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
    
    foreach ($candidate in $pythonCandidates) {
        if (Test-Path $candidate) { $pythonPath = $candidate; break }
    }
    
    if (-not $pythonPath) {
        try { $pythonCmd = Get-Command python -ErrorAction SilentlyContinue; if ($pythonCmd) { $pythonPath = $pythonCmd.Source } } catch {}
    }
    
    if (-not $pythonPath) {
        Write-Host "  ERROR: Python installation failed. Install manually: https://www.python.org/downloads/" -ForegroundColor Red
        exit 1
    }
    Write-Host "  Python installed: $pythonPath" -ForegroundColor Green
} else {
    $pyVersion = & $pythonPath --version 2>&1
    Write-Host "  Python found: $pythonPath ($pyVersion)" -ForegroundColor Green
}

# --------------------------------------------------------------------------
# Step 4: Check and install Node.js (latest LTS)
# --------------------------------------------------------------------------
Write-Host ""
Write-Host "[4/9] Checking Node.js..." -ForegroundColor Yellow

$nodeInstalled = $false
try {
    $nodeVersion = & node --version 2>&1
    Write-Host "  Node.js found: $nodeVersion" -ForegroundColor Green
    $nodeInstalled = $true
} catch {}

if (-not $nodeInstalled) {
    Write-Host "  Node.js not found. Installing latest LTS..." -ForegroundColor Red
    
    $wingetAvailable = $false
    try { $null = Get-Command winget -ErrorAction SilentlyContinue; $wingetAvailable = $true } catch {}
    
    if ($wingetAvailable) {
        Write-Host "  Installing via winget..."
        winget install OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements --silent 2>&1 | Out-Null
    } else {
        Write-Host "  Downloading Node.js 22 LTS..."
        $nodeInstaller = "$env:TEMP\node-lts-x64.msi"
        Invoke-WebRequest -Uri "https://nodejs.org/dist/v22.16.0/node-v22.16.0-x64.msi" -OutFile $nodeInstaller
        Write-Host "  Installing Node.js..."
        Start-Process -FilePath msiexec.exe -ArgumentList "/i", $nodeInstaller, "/quiet", "/norestart" -Wait
        Remove-Item $nodeInstaller -ErrorAction SilentlyContinue
    }
    
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
    
    try {
        $nodeVersion = & node --version 2>&1
        Write-Host "  Node.js installed: $nodeVersion" -ForegroundColor Green
    } catch {
        Write-Host "  WARNING: Node.js installed but requires terminal restart to detect" -ForegroundColor Yellow
    }
}

# --------------------------------------------------------------------------
# Step 5: Install Python packages
# --------------------------------------------------------------------------
Write-Host ""
Write-Host "[5/9] Installing Python packages..." -ForegroundColor Yellow

$pipPackages = @("httpx", "browser-cookie3", "mcp", "playwright", "pyyaml", "hypothesis", "beautifulsoup4", "lxml")
foreach ($pkg in $pipPackages) {
    Write-Host "  Installing $pkg..."
    # Use *>$null to suppress all streams (incl. benign pip warnings on stderr)
    # so they don't trip $ErrorActionPreference = 'Stop'
    & $pythonPath -m pip install $pkg --quiet --disable-pip-version-check *>$null
}

Write-Host "  Installing Playwright browsers (Firefox)..."
& $pythonPath -m playwright install firefox *>$null

Write-Host "  All packages installed" -ForegroundColor Green

# --------------------------------------------------------------------------
# Step 6: Generate personalized mcp.json
# --------------------------------------------------------------------------
Write-Host ""
Write-Host "[6/9] Generating personalized MCP configuration..." -ForegroundColor Yellow

$pyPathEscaped = $pythonPath -replace '\\','\\\\'

$mcpContent = @{
    mcpServers = [ordered]@{
        github = @{
            command = "$userHome\.github-mcp-server\github-mcp-server.exe"
            args = @("stdio")
            env = @{ GITHUB_PERSONAL_ACCESS_TOKEN = "`${env:GITHUB_PERSONAL_ACCESS_TOKEN}" }
            disabled = $true
            autoApprove = @()
        }
        filesystem = @{
            command = "npx"
            args = @("-y", "@modelcontextprotocol/server-filesystem", ".")
            disabled = $true
            autoApprove = @()
        }
        memory = @{
            command = "npx"
            args = @("-y", "@modelcontextprotocol/server-memory")
            disabled = $true
            autoApprove = @()
        }
        "sequential-thinking" = @{
            command = "npx"
            args = @("-y", "@modelcontextprotocol/server-sequential-thinking")
            disabled = $true
            autoApprove = @()
        }
        rodeo = @{
            command = $pythonPath
            args = @("mcp-bridges/rodeo/mcp_bridge_rodeo.py")
            env = @{ RODEO_BASE_URL = "https://rodeo-dub.amazon.com"; RODEO_SITE_CODE = $Site; RODEO_COOKIE = "auto" }
            disabled = $true
            autoApprove = @()
        }
        fclm = @{
            command = $pythonPath
            args = @("mcp-bridges/fclm/mcp_bridge_fclm.py")
            env = @{ FCLM_BASE_URL = "https://fclm-portal.amazon.com"; IID_BASE_URL = "https://is-it-down.amazon.com"; FCLM_SITE_CODE = $Site; FCLM_COOKIE = "auto"; PYTHONDONTWRITEBYTECODE = "1"; FCLM_VERSION = "3" }
            disabled = $true
            autoApprove = @()
        }
        rainbow = @{
            command = $pythonPath
            args = @("mcp-bridges/rainbow/mcp_bridge_rainbow.py")
            env = @{ RAINBOW_BASE_URL = "https://flow-sortation-eu.amazon.com"; RAINBOW_SITE_CODE = $Site; RAINBOW_COOKIE = "auto"; PYTHONDONTWRITEBYTECODE = "1" }
            disabled = $true
            autoApprove = @()
        }
        quicksuite = @{
            command = $pythonPath
            args = @("mcp-bridges/quicksuite/mcp_bridge_quicksuite_v2.py")
            env = @{ QUICKSUITE_BASE_URL = "https://us-east-1.quicksight.aws.amazon.com"; QUICKSUITE_ACCOUNT = "amazonbi"; QUICKSUITE_ACCOUNT_ID = "764946308314"; QUICKSUITE_COOKIE = "auto"; QUICKSUITE_TIMEOUT = "120"; PYTHONDONTWRITEBYTECODE = "1" }
            disabled = $true
            autoApprove = @()
        }
        engage = @{
            command = $pythonPath
            args = @("mcp-bridges/engage/mcp_bridge_engage.py")
            env = @{ ENGAGE_GRAPHQL_URL = "https://api.eu.engage.amazon.dev/graphql/access"; ENGAGE_JWT_TOKEN = "auto"; ENGAGE_TOKEN_REFRESH = "45"; PYTHONDONTWRITEBYTECODE = "1" }
            disabled = $true
            autoApprove = @()
        }
        policy = @{
            command = $pythonPath
            args = @("mcp-bridges/policy/mcp_bridge_policy.py")
            env = @{ POLICY_GRAPHQL_URL = "https://rknphatu5rb4vm4h5vmqwe4vba.appsync-api.us-east-1.amazonaws.com/graphql"; POLICY_JWT_TOKEN = "auto"; POLICY_TOKEN_REFRESH = "45"; PYTHONDONTWRITEBYTECODE = "1" }
            disabled = $true
            autoApprove = @()
        }
        bmi = @{
            command = $pythonPath
            args = @("mcp-bridges/bmi/mcp_bridge_bmi.py")
            env = @{ BMI_BASE_URL = "https://bmi.amazon.com"; BMI_COOKIE = "auto"; PYTHONDONTWRITEBYTECODE = "1" }
            disabled = $true
            autoApprove = @("bmi_bmi_dashboard", "bmi_bmi_all_idle_types", "bmi_bmi_discover", "bmi_bmi_session_log", "bmi_bmi_raw")
        }
        "slack-bridge" = @{
            command = $pythonPath
            args = @("mcp-bridges/slack/mcp_bridge_slack.py")
            env = @{ SLACK_COOKIE = "auto"; SLACK_TOKEN = "REPLACE_WITH_YOUR_SLACK_TOKEN"; SLACK_API_BASE = "https://amazon.enterprise.slack.com/api"; SLACK_WORKSPACE = "amazon"; PYTHONDONTWRITEBYTECODE = "1" }
            disabled = $true
            autoApprove = @()
        }
        "outlook-bridge" = @{
            command = $pythonPath
            args = @("mcp-bridges/outlook/mcp_bridge_outlook.py")
            env = @{ OUTLOOK_CLIENT_ID = "REPLACE_WITH_YOUR_CLIENT_ID"; OUTLOOK_CLIENT_SECRET = "REPLACE_WITH_YOUR_CLIENT_SECRET"; OUTLOOK_TENANT_ID = "REPLACE_WITH_YOUR_TENANT_ID"; OUTLOOK_SENDER_EMAIL = "$Login@amazon.com"; PYTHONDONTWRITEBYTECODE = "1" }
            disabled = $true
            autoApprove = @()
        }
    }
}

$mcpJsonPath = ".kiro\settings\mcp.json"
$mcpContent | ConvertTo-Json -Depth 5 | Out-File -FilePath $mcpJsonPath -Encoding utf8
Write-Host "  MCP config saved: $mcpJsonPath" -ForegroundColor Green

# --------------------------------------------------------------------------
# Step 7: Save user profile
# --------------------------------------------------------------------------
Write-Host ""
Write-Host "[7/9] Saving user profile..." -ForegroundColor Yellow

$profileContent = @"
# User Profile — Kiro Power Agent
# Generated by setup.ps1 on $(Get-Date -Format "yyyy-MM-dd HH:mm")

## User
- Login: $Login
- Windows User: $windowsUser
- Site Code: $Site
- Level: $Level
- Role: $Role

## Environment
- Python: $pythonPath
- Node.js: $(try { node --version 2>&1 } catch { "pending restart" })
- OS: Windows $([System.Environment]::OSVersion.Version)
- Setup Date: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
"@

$profileDir = ".kiro\knowledge"
if (-not (Test-Path $profileDir)) { New-Item -ItemType Directory -Path $profileDir -Force | Out-Null }
$profileContent | Out-File -FilePath "$profileDir\user-profile.md" -Encoding utf8
Write-Host "  User profile saved" -ForegroundColor Green

# --------------------------------------------------------------------------
# Step 8: Verify installation
# --------------------------------------------------------------------------
Write-Host ""
Write-Host "[8/9] Verifying installation..." -ForegroundColor Yellow

$checks = @()
$checks += @{ Name = "Python"; OK = (Test-Path $pythonPath) }
$checks += @{ Name = "pip"; OK = $( try { & $pythonPath -m pip --version 2>&1; $true } catch { $false }) }
$checks += @{ Name = "httpx"; OK = $( try { & $pythonPath -c "import httpx" 2>&1; $true } catch { $false }) }
$checks += @{ Name = "mcp"; OK = $( try { & $pythonPath -c "import mcp" 2>&1; $true } catch { $false }) }
$checks += @{ Name = "playwright"; OK = $( try { & $pythonPath -c "import playwright" 2>&1; $true } catch { $false }) }
$checks += @{ Name = "MCP config"; OK = (Test-Path $mcpJsonPath) }
$checks += @{ Name = "User profile"; OK = (Test-Path "$profileDir\user-profile.md") }

$allOK = $true
foreach ($check in $checks) {
    if ($check.OK) {
        Write-Host "  [OK] $($check.Name)" -ForegroundColor Green
    } else {
        Write-Host "  [FAIL] $($check.Name)" -ForegroundColor Red
        $allOK = $false
    }
}

# --------------------------------------------------------------------------
# Step 9: Done
# --------------------------------------------------------------------------
Write-Host ""
if ($allOK) {
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "  Setup Complete! All checks passed." -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
} else {
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host "  Setup Complete with warnings." -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "  User: $Login ($Level $Role @ $Site)" -ForegroundColor White
Write-Host "  Python: $pythonPath" -ForegroundColor White
Write-Host ""
Write-Host "  Ekosystem jest gotowy do uzycia w Kiro IDE." -ForegroundColor Cyan
Write-Host "  Otwórz ten folder w Kiro i napisz w czacie:" -ForegroundColor Cyan
Write-Host ""
Write-Host "    #tour" -ForegroundColor Yellow
Write-Host ""
Write-Host "  MCP Bridges sa domyslnie wylaczone." -ForegroundColor White
Write-Host "  Aby wlaczyc bridge, zmien 'disabled: true' na 'disabled: false'" -ForegroundColor White
Write-Host "  w pliku .kiro/settings/mcp.json" -ForegroundColor White
Write-Host ""
