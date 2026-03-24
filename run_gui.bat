@echo off
REM =============================================================================
REM Scan Image Merger - GUI Launcher
REM =============================================================================
REM Double-click this file to launch the application.
REM Requires Python 3.8+ and dependencies installed.
REM =============================================================================

TITLE Scan Image Merger

cd /d "%~dp0"

echo ========================================================
echo   Scan Image Merger - Starting Application
echo ========================================================
echo.

REM Detect Python environment
if exist ".venv\Scripts\python.exe" (
    set "PY_CMD=.venv\Scripts\python.exe"
    echo [INFO] Using virtual environment: .venv
) else (
    set "PY_CMD=python"
    echo [INFO] Using system Python
)

echo.
echo [INFO] Launching GUI...
echo.

REM First run attempt
"%PY_CMD%" run.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo [INFO] Application closed successfully.
    goto :EOF
)

REM If failed, try to install dependencies
echo.
echo ========================================================
echo [WARNING] Application failed to start.
echo [INFO] Attempting to install dependencies...
echo ========================================================
echo.

"%PY_CMD%" -m pip install -r requirements.txt

echo.
echo [INFO] Retrying application launch...
"%PY_CMD%" run.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ========================================================
    echo [ERROR] Application exited with error code: %ERRORLEVEL%
    echo ========================================================
    echo.
    echo Please check the error message above and ensure all
    echo dependencies are correctly installed.
    echo.
    pause
)
