<#
.SYNOPSIS
    Utility script for the Mom workspace.

.DESCRIPTION
    This PowerShell script provides helper functions and automation
    for the Goodman Taylor Streamlit app and data management tasks.

.NOTES
    File Name      : helper.ps1
    Prerequisite   : PowerShell 5.1 or later
    Usage          : .\helper.ps1
#>

# Set strict mode for better error handling
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Project paths
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$AppPath = Join-Path $ProjectRoot "app"
$DataPath = Join-Path $ProjectRoot "data"
$ScriptsPath = Join-Path $ProjectRoot "scripts"

function Start-StreamlitApp {
    <#
    .SYNOPSIS
        Launches the Goodman Taylor Streamlit app.
    #>
    Write-Host "Starting Streamlit app..." -ForegroundColor Green
    python -m streamlit run (Join-Path $AppPath "goodman_taylor_app.py")
}

function Invoke-SecurityScan {
    <#
    .SYNOPSIS
        Runs overarching_security.py to check for schema/PII/secrets issues.
    #>
    Write-Host "Running security scan..." -ForegroundColor Yellow
    python (Join-Path $ProjectRoot "overarching_security.py")
}

function Repair-ClientsCSV {
    <#
    .SYNOPSIS
        Runs repair_clients_csv.py to normalize and backup clients.csv.
    #>
    Write-Host "Repairing clients CSV (backup will be created)..." -ForegroundColor Cyan
    python (Join-Path $ProjectRoot "repair_clients_csv.py")
}

function Install-Dependencies {
    <#
    .SYNOPSIS
        Installs Python dependencies from requirements.txt.
    #>
    Write-Host "Installing dependencies..." -ForegroundColor Magenta
    pip install -r (Join-Path $AppPath "requirements.txt")
}

# Display menu
Write-Host "`n=== Mom Workspace Helper ===" -ForegroundColor Blue
Write-Host "Available commands:"
Write-Host "  Start-StreamlitApp     - Launch the app"
Write-Host "  Invoke-SecurityScan    - Run security checks"
Write-Host "  Repair-ClientsCSV      - Normalize clients.csv"
Write-Host "  Install-Dependencies   - Install Python packages"
Write-Host "`nExample: Start-StreamlitApp`n"