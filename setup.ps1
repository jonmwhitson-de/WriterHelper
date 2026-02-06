#Requires -Version 5.1
<#
.SYNOPSIS
    Fiction Studio - Setup and Launch Script for Windows 10/11
.DESCRIPTION
    Clones/updates the repo, builds Docker containers, and launches the application.
.PARAMETER RepoUrl
    Git repository URL (SSH or HTTPS)
.PARAMETER InstallPath
    Where to install Fiction Studio (default: C:\fiction-studio)
.PARAMETER SkipGpuCheck
    Skip GPU verification (use mock AI instead)
.EXAMPLE
    .\setup.ps1 -RepoUrl "git@github.com:user/fiction-studio.git"
    .\setup.ps1 -RepoUrl "https://github.com/user/fiction-studio.git" -InstallPath "D:\fiction-studio"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$RepoUrl,

    [string]$InstallPath = "C:\fiction-studio",

    [switch]$SkipGpuCheck
)

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Fiction Studio - Windows Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check prerequisites
Write-Host "[1/6] Checking prerequisites..." -ForegroundColor Yellow

# Check Docker
try {
    $dockerVersion = docker --version
    Write-Host "  [OK] Docker: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "  [ERROR] Docker not found. Please install Docker Desktop." -ForegroundColor Red
    Write-Host "  Download: https://www.docker.com/products/docker-desktop/" -ForegroundColor Gray
    exit 1
}

# Check if Docker is running
try {
    docker info | Out-Null
    Write-Host "  [OK] Docker is running" -ForegroundColor Green
} catch {
    Write-Host "  [ERROR] Docker is not running. Please start Docker Desktop." -ForegroundColor Red
    exit 1
}

# Check Git
try {
    $gitVersion = git --version
    Write-Host "  [OK] Git: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "  [ERROR] Git not found. Please install Git." -ForegroundColor Red
    Write-Host "  Download: https://git-scm.com/download/win" -ForegroundColor Gray
    exit 1
}

# Check GPU (optional)
if (-not $SkipGpuCheck) {
    Write-Host ""
    Write-Host "[2/6] Checking GPU support..." -ForegroundColor Yellow
    try {
        $gpuTest = docker run --rm --gpus all nvidia/cuda:12.0-base nvidia-smi 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  [OK] NVIDIA GPU detected in Docker" -ForegroundColor Green
            $useGpu = $true
        } else {
            throw "GPU not available"
        }
    } catch {
        Write-Host "  [WARNING] GPU not available in Docker" -ForegroundColor Yellow
        Write-Host "  The app will use mock AI responses for testing." -ForegroundColor Gray
        Write-Host "  To enable GPU, install NVIDIA drivers and configure Docker." -ForegroundColor Gray
        $useGpu = $false
    }
} else {
    Write-Host ""
    Write-Host "[2/6] Skipping GPU check (--SkipGpuCheck)" -ForegroundColor Yellow
    $useGpu = $false
}

# Clone or update repository
Write-Host ""
Write-Host "[3/6] Setting up repository..." -ForegroundColor Yellow

if (Test-Path $InstallPath) {
    Write-Host "  Directory exists, pulling latest changes..." -ForegroundColor Gray
    Push-Location $InstallPath
    try {
        git pull
        Write-Host "  [OK] Repository updated" -ForegroundColor Green
    } catch {
        Write-Host "  [ERROR] Failed to pull. Try deleting $InstallPath and re-run." -ForegroundColor Red
        Pop-Location
        exit 1
    }
    Pop-Location
} else {
    Write-Host "  Cloning repository to $InstallPath..." -ForegroundColor Gray
    try {
        git clone $RepoUrl $InstallPath
        Write-Host "  [OK] Repository cloned" -ForegroundColor Green
    } catch {
        Write-Host "  [ERROR] Failed to clone repository" -ForegroundColor Red
        Write-Host "  Check the URL and your access permissions." -ForegroundColor Gray
        exit 1
    }
}

# Build containers
Write-Host ""
Write-Host "[4/6] Building Docker containers..." -ForegroundColor Yellow
Push-Location $InstallPath

try {
    if ($useGpu) {
        Write-Host "  Building with GPU support (this may take 5-10 minutes)..." -ForegroundColor Gray
        docker-compose build
    } else {
        Write-Host "  Building with mock AI (for testing)..." -ForegroundColor Gray
        docker-compose -f docker-compose.yml -f docker-compose.dev.yml build
    }
    Write-Host "  [OK] Containers built" -ForegroundColor Green
} catch {
    Write-Host "  [ERROR] Build failed" -ForegroundColor Red
    Pop-Location
    exit 1
}

# Start services
Write-Host ""
Write-Host "[5/6] Starting services..." -ForegroundColor Yellow

try {
    if ($useGpu) {
        docker-compose up -d
        Write-Host "  [OK] Services started with GPU (vLLM may take 3-5 min to load model)" -ForegroundColor Green
    } else {
        docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
        Write-Host "  [OK] Services started with mock AI" -ForegroundColor Green
    }
} catch {
    Write-Host "  [ERROR] Failed to start services" -ForegroundColor Red
    Pop-Location
    exit 1
}

# Wait for API
Write-Host ""
Write-Host "[6/6] Waiting for application to be ready..." -ForegroundColor Yellow

$maxAttempts = 60
$attempt = 0
do {
    Start-Sleep -Seconds 5
    $attempt++
    try {
        $health = Invoke-RestMethod -Uri "http://localhost:8000/api/health" -TimeoutSec 5
        if ($health.status -eq "healthy") {
            Write-Host "  [OK] API is ready" -ForegroundColor Green
            break
        }
    } catch {
        Write-Host "  Waiting... ($attempt/$maxAttempts)" -ForegroundColor Gray
    }
} while ($attempt -lt $maxAttempts)

if ($attempt -ge $maxAttempts) {
    Write-Host "  [WARNING] API took longer than expected. Check logs with: docker-compose logs" -ForegroundColor Yellow
}

# Done
Pop-Location

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Fiction Studio is running!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "  API:      http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Commands:" -ForegroundColor Gray
Write-Host "    Stop:    docker-compose down" -ForegroundColor Gray
Write-Host "    Logs:    docker-compose logs -f" -ForegroundColor Gray
Write-Host "    Update:  .\setup.ps1 -RepoUrl '$RepoUrl'" -ForegroundColor Gray
Write-Host ""

# Open browser
$openBrowser = Read-Host "Open in browser? (Y/n)"
if ($openBrowser -ne "n" -and $openBrowser -ne "N") {
    Start-Process "http://localhost:3000"
}
