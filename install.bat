@echo off
REM Quick Start Script for SmartSITE on Windows

echo.
echo ╔═════════════════════════════════════════════════════════════╗
echo ║         SmartSITE - Quick Start & Installation             ║
echo ║    Construction Site Safety Intelligence System v1.0        ║
echo ╚═════════════════════════════════════════════════════════════╝
echo.

REM Check if venv exists
if exist "..\object detection\Scripts\python.exe" (
    echo ✓ Virtual environment found
) else (
    echo ❌ Virtual environment not found at: ..\object detection\
    echo Please run setup_venv.bat first
    exit /b 1
)

echo.
echo 📦 Installing Dependencies...
echo.
call ..\object detection\Scripts\python -m pip install --upgrade pip setuptools wheel
if errorlevel 1 (
    echo ❌ Failed to upgrade pip
    exit /b 1
)

echo.
echo Installing required packages...
call ..\object detection\Scripts\pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Failed to install requirements
    echo Please check requirements.txt for compatibility issues
    exit /b 1
)

echo.
echo ╔═════════════════════════════════════════════════════════════╗
echo ║            ✅ Setup Complete!                              ║
echo ║                                                             ║
echo ║  To run SmartSITE use:                                      ║
echo ║    Demo mode:                                               ║
echo ║      call ..\object detection\Scripts\activate.bat          ║
echo ║      python main.py --demo                                  ║
echo ║                                                             ║
echo ║    Process video:                                           ║
echo ║      call ..\object detection\Scripts\activate.bat          ║
echo ║      python main.py --video path/to/video.mp4               ║
echo ║                                                             ║
echo ║    Launch Dashboard:                                        ║
echo ║      call ..\object detection\Scripts\activate.bat          ║
echo ║      python src/dashboard/app.py                            ║
echo ║      Then visit: http://localhost:5000                      ║
echo ║                                                             ║
echo ║  Next Steps:                                                ║
echo ║    1. Place construction site videos in data\raw\           ║
echo ║    2. Run: python main.py --video data\raw\site.mp4         ║
echo ║    3. Check results in data\processed\                      ║
echo ║    4. Monitor with dashboard at localhost:5000              ║
echo ║                                                             ║
echo ╚═════════════════════════════════════════════════════════════╝
echo.

pause
