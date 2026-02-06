@echo off
title Fiction Studio
echo.
echo ========================================
echo   Fiction Studio - Local AI Writing
echo ========================================
echo.

:: Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running!
    echo Please start Docker Desktop and try again.
    echo.
    pause
    exit /b 1
)

:: Check for NVIDIA GPU
docker run --rm --gpus all nvidia/cuda:12.0-base nvidia-smi >nul 2>&1
if errorlevel 1 (
    echo [WARNING] GPU not detected in Docker.
    echo Make sure NVIDIA drivers and Docker GPU support are configured.
    echo See WINDOWS_SETUP.md for instructions.
    echo.
    echo Press any key to continue anyway (will use mock AI)...
    pause >nul
    docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
) else (
    echo [OK] GPU detected - Starting with local AI model
    echo.
    echo First startup may take 5-10 minutes to download the AI model.
    echo.
    docker-compose up -d
)

echo.
echo ========================================
echo Starting services...
echo ========================================
echo.

:: Wait for services
echo Waiting for API to be ready...
:wait_api
timeout /t 5 /nobreak >nul
curl -s http://localhost:8000/api/health >nul 2>&1
if errorlevel 1 goto wait_api
echo [OK] API is ready

echo Waiting for frontend to be ready...
:wait_web
timeout /t 3 /nobreak >nul
curl -s http://localhost:3000 >nul 2>&1
if errorlevel 1 goto wait_web
echo [OK] Frontend is ready

echo.
echo ========================================
echo   Fiction Studio is running!
echo ========================================
echo.
echo   Frontend: http://localhost:3000
echo   API:      http://localhost:8000
echo.
echo   Press any key to open in browser...
pause >nul

start http://localhost:3000

echo.
echo To stop: Run 'stop.bat' or 'docker-compose down'
echo.
pause
