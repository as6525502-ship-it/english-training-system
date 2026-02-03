@echo off
chcp 437 >nul
cls

echo ==========================================
echo   English Training System
echo ==========================================
echo.

REM Check Python
echo [CHECK] Checking Python environment...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python 3.8+ from:
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

for /f "tokens=2" %%V in ('python --version 2^>^&1') do set PYTHON_VERSION=%%V
echo [OK] Python version: %PYTHON_VERSION%
echo.

REM Create directories
echo [CHECK] Creating directories...
if not exist audio mkdir audio
if not exist uploads mkdir uploads
if not exist data mkdir data
if not exist logs mkdir logs
echo [OK] Directories created
echo.

REM Install dependencies
echo [CHECK] Checking dependencies...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Some dependencies may not be installed
    echo Please run: pip install -r requirements.txt
) else (
    echo [OK] Dependencies installed
)
echo.

REM Start backend service
echo [START] Starting backend service (port 8000)...
cd backend
start /B python -m uvicorn main:app --host 0.0.0.0 --port 8000 > ..\logs\backend.log 2>&1
cd ..
echo [OK] Backend service started
timeout /t 3 /nobreak >nul

REM Start frontend service
echo.
echo [START] Starting frontend service (port 8501)...
start /B streamlit run frontend/app.py --server.port 8501 --server.address 0.0.0.0 > logs\frontend.log 2>&1
echo [OK] Frontend service started
timeout /t 5 /nobreak >nul

REM Verify services
echo.
echo [CHECK] Verifying services...
python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/')" 2>nul
if errorlevel 1 (
    echo [ERROR] Backend API: Not responding
) else (
    echo [OK] Backend API: http://localhost:8000 (Running)
)

python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/')" 2>nul
if errorlevel 1 (
    echo [ERROR] Frontend: Not responding yet
) else (
    echo [OK] Frontend: http://localhost:8501 (Running)
)

echo.
echo ==========================================
echo   SUCCESS! System Started!
echo ==========================================
echo.
echo [INFO] Open your browser and visit:
echo   http://localhost:8501
echo.
echo [INFO] Log files:
echo   - Backend: logs\backend.log
echo   - Frontend: logs\frontend.log
echo.
echo [INFO] To stop: Close this window or end Python processes in Task Manager
echo.
echo ==========================================

REM Open browser
start http://localhost:8501

pause
