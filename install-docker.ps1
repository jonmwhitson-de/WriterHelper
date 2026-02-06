#Requires -RunAsAdministrator
<#
.SYNOPSIS
    Installs Docker Desktop and prerequisites for Windows 10/11
.DESCRIPTION
    Automates installation of WSL2 and Docker Desktop with GPU support
#>

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Docker Desktop Installation" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if already installed
$dockerPath = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
if (Test-Path $dockerPath) {
    Write-Host "[OK] Docker Desktop is already installed" -ForegroundColor Green
    Write-Host "Starting Docker Desktop..." -ForegroundColor Gray
    Start-Process $dockerPath
    Write-Host ""
    Write-Host "Wait for Docker to fully start (whale icon stops animating)," -ForegroundColor Yellow
    Write-Host "then run:" -ForegroundColor Yellow
    Write-Host '  .\setup.ps1 -RepoUrl "https://github.com/jonmwhitson-de/WriterHelper.git"' -ForegroundColor Cyan
    exit 0
}

# Step 1: Enable WSL
Write-Host "[1/5] Enabling WSL..." -ForegroundColor Yellow
$wslFeature = Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux
if ($wslFeature.State -ne "Enabled") {
    Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux -NoRestart | Out-Null
    Write-Host "  [OK] WSL enabled" -ForegroundColor Green
    $needsRestart = $true
} else {
    Write-Host "  [OK] WSL already enabled" -ForegroundColor Green
}

# Step 2: Enable Virtual Machine Platform
Write-Host "[2/5] Enabling Virtual Machine Platform..." -ForegroundColor Yellow
$vmFeature = Get-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform
if ($vmFeature.State -ne "Enabled") {
    Enable-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform -NoRestart | Out-Null
    Write-Host "  [OK] Virtual Machine Platform enabled" -ForegroundColor Green
    $needsRestart = $true
} else {
    Write-Host "  [OK] Virtual Machine Platform already enabled" -ForegroundColor Green
}

# Check if restart needed for WSL
if ($needsRestart) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host "  RESTART REQUIRED" -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Windows features were enabled that require a restart." -ForegroundColor Yellow
    Write-Host "After restarting, run this script again to continue." -ForegroundColor Yellow
    Write-Host ""
    $restart = Read-Host "Restart now? (Y/n)"
    if ($restart -ne "n" -and $restart -ne "N") {
        Restart-Computer -Force
    }
    exit 0
}

# Step 3: Update WSL
Write-Host "[3/5] Updating WSL to version 2..." -ForegroundColor Yellow
try {
    wsl --set-default-version 2 2>&1 | Out-Null
    wsl --update 2>&1 | Out-Null
    Write-Host "  [OK] WSL2 configured" -ForegroundColor Green
} catch {
    Write-Host "  [WARNING] WSL update had issues, continuing..." -ForegroundColor Yellow
}

# Step 4: Download Docker Desktop
Write-Host "[4/5] Downloading Docker Desktop..." -ForegroundColor Yellow
$installerUrl = "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe"
$installerPath = "$env:TEMP\DockerDesktopInstaller.exe"

try {
    # Use BITS for faster download with progress
    Start-BitsTransfer -Source $installerUrl -Destination $installerPath -DisplayName "Docker Desktop"
    Write-Host "  [OK] Download complete" -ForegroundColor Green
} catch {
    # Fallback to Invoke-WebRequest
    Write-Host "  Downloading (this may take a few minutes)..." -ForegroundColor Gray
    Invoke-WebRequest -Uri $installerUrl -OutFile $installerPath -UseBasicParsing
    Write-Host "  [OK] Download complete" -ForegroundColor Green
}

# Step 5: Install Docker Desktop
Write-Host "[5/5] Installing Docker Desktop..." -ForegroundColor Yellow
Write-Host "  This will take 2-5 minutes. Please wait..." -ForegroundColor Gray

$installArgs = "install", "--quiet", "--accept-license", "--backend=wsl-2"
Start-Process -FilePath $installerPath -ArgumentList $installArgs -Wait -NoNewWindow

# Verify installation
if (Test-Path $dockerPath) {
    Write-Host "  [OK] Docker Desktop installed" -ForegroundColor Green
} else {
    Write-Host "  [ERROR] Installation may have failed. Try installing manually." -ForegroundColor Red
    exit 1
}

# Clean up
Remove-Item $installerPath -Force -ErrorAction SilentlyContinue

# Start Docker Desktop
Write-Host ""
Write-Host "Starting Docker Desktop..." -ForegroundColor Yellow
Start-Process $dockerPath

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Docker Desktop is starting. Please:" -ForegroundColor Yellow
Write-Host "  1. Wait for the whale icon in system tray to stop animating" -ForegroundColor Gray
Write-Host "  2. If prompted, log out and back in (or restart)" -ForegroundColor Gray
Write-Host ""
Write-Host "Then run:" -ForegroundColor Yellow
Write-Host '  .\setup.ps1 -RepoUrl "https://github.com/jonmwhitson-de/WriterHelper.git"' -ForegroundColor Cyan
Write-Host ""

# Offer to wait
$wait = Read-Host "Wait for Docker to be ready and auto-run setup? (Y/n)"
if ($wait -ne "n" -and $wait -ne "N") {
    Write-Host ""
    Write-Host "Waiting for Docker to start (this may take 1-2 minutes)..." -ForegroundColor Yellow

    $maxAttempts = 30
    $attempt = 0
    do {
        Start-Sleep -Seconds 10
        $attempt++
        try {
            docker info 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0) {
                Write-Host "[OK] Docker is ready!" -ForegroundColor Green
                Write-Host ""
                Write-Host "Running setup script..." -ForegroundColor Yellow
                & ".\setup.ps1" -RepoUrl "https://github.com/jonmwhitson-de/WriterHelper.git"
                exit 0
            }
        } catch {
            Write-Host "  Still waiting... ($attempt/$maxAttempts)" -ForegroundColor Gray
        }
    } while ($attempt -lt $maxAttempts)

    Write-Host ""
    Write-Host "[WARNING] Docker took too long to start." -ForegroundColor Yellow
    Write-Host "You may need to restart your computer, then run:" -ForegroundColor Yellow
    Write-Host '  .\setup.ps1 -RepoUrl "https://github.com/jonmwhitson-de/WriterHelper.git"' -ForegroundColor Cyan
}
