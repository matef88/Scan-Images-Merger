@echo off
REM =============================================================================
REM Scan Image Merger - Executable Builder
REM =============================================================================
REM This script creates a standalone Windows executable using PyInstaller.
REM The output will be placed in the 'dist\ScanMerger' folder.
REM =============================================================================

TITLE Building Scan Image Merger Executable...

cd /d "%~dp0"

echo ========================================================
echo   Scan Image Merger - Build Executable
echo ========================================================
echo.

REM Detect Python environment
set "PYTHON_CMD=python"
if exist ".venv\Scripts\python.exe" (
    set "PYTHON_CMD=.venv\Scripts\python.exe"
    echo [INFO] Using virtual environment: .venv
) else (
    echo [INFO] Using system Python
)

echo.
echo ========================================================
echo [STEP 1/4] Installing/Verifying Requirements...
echo ========================================================
echo.

"%PYTHON_CMD%" -m pip install -r requirements.txt
"%PYTHON_CMD%" -m pip install pyinstaller

echo.
echo ========================================================
echo [STEP 2/4] Cleaning previous builds...
echo ========================================================
echo.

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.spec del /q *.spec

echo [INFO] Previous builds cleaned.
echo.
echo ========================================================
echo [STEP 3/4] Building Executable with PyInstaller...
echo ========================================================
echo.
echo [INFO] This may take a few minutes...
echo.

REM Build options:
REM --onedir        : Create a directory with executable (faster startup)
REM --windowed      : No console window (GUI application)
REM --name          : Output folder/executable name
REM --collect-all   : Include all package files for customtkinter/tkinterdnd2

"%PYTHON_CMD%" -m PyInstaller --noconfirm ^
    --onedir ^
    --windowed ^
    --name "ScanMerger" ^
    --icon "NONE" ^
    --collect-all customtkinter ^
    --collect-all tkinterdnd2 ^
    run.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    echo   BUILD FAILED!
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    echo.
    echo Please check the error messages above.
    echo.
    echo Common fixes:
    echo   1. Ensure all dependencies are installed:
    echo      pip install -r requirements.txt
    echo.
    echo   2. If 'customtkinter' is missing:
    echo      pip install customtkinter packaging tkinterdnd2
    echo.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo ========================================================
echo [STEP 4/4] Build Complete!
echo ========================================================
echo.
echo   Output location: dist\ScanMerger\ScanMerger.exe
echo.
echo   You can now:
echo     - Run the executable directly
echo     - Copy the 'ScanMerger' folder to another computer
echo     - Create a ZIP archive for distribution
echo.
echo ========================================================
echo.

REM Open output folder
start "" "dist\ScanMerger"

echo [INFO] Opening output folder...
pause
