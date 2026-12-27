@echo off
TITLE AEGISNET - Zero-Day Federated IDS Project Demo
COLOR 0B
cls
echo ===============================================================================
echo      AEGISNET: Zero-Day Federated Intrusion Detection Matrix (CORE v2.4)
echo               College Demonstration and Project Defense Launcher
echo ===============================================================================
echo.
echo [*] Locating Python Environment with FastAPI & PyTorch...
set "PY_CMD=python"
if exist "%LOCALAPPDATA%\Python\bin\python.exe" (
    "%LOCALAPPDATA%\Python\bin\python.exe" -c "import torch, fastapi, uvicorn" >nul 2>nul
    if %ERRORLEVEL% EQU 0 (
        set "PY_CMD=%LOCALAPPDATA%\Python\bin\python.exe"
    )
)
"%PY_CMD%" --version >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python was not found in your PATH!
    echo Please install Python 3.10+ and run: pip install -r requirements.txt
    pause
    exit /b
)

echo [*] Using Python: %PY_CMD%
echo [*] Launching 1-Click Interactive Defense Console...
"%PY_CMD%" run_demo.py
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to run demo. Please check your dependencies: pip install -r requirements.txt
    pause
)
