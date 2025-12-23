@echo off
echo ==================================================
echo   Scribe | Speech Summarization App
echo ==================================================
echo.
echo Starting Backend Server...
echo.

cd backend
if not exist "venv" (
    echo Error: Virtual environment 'venv' not found in backend directory.
    echo Please set up the environment first (see README.md).
    pause
    exit /b
)

call venv\Scripts\activate
echo Virtual environment activated.
echo.
echo Launching Application...
echo The UI will be available at http://127.0.0.1:8000
echo.
start http://127.0.0.1:8000
python -m uvicorn main:app --reload

pause
