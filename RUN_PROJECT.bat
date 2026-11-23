@echo off
title SalesFlow AI — N8N CRM & Sales Automation Platform (IIT Jammu Capstone '26)
color 0B
echo ======================================================================
echo    Starting SalesFlow AI — N8N CRM & Sales Automation Platform
echo    IIT Jammu Summer School 2026 Capstone Project (Assignment 4)
echo ======================================================================
echo.
echo [1/2] Checking Python environment...
python -c "import gradio, fastapi, uvicorn; print('   Environment verified: OK')"
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Missing dependencies. Run: pip install -r requirements.txt
    pause
    exit /b 1
)
echo.
echo [2/2] Launching Gradio Web App and FastAPI Backend...
echo.
echo   * Web Dashboard : http://localhost:7860
echo   * API Docs      : http://localhost:8000/docs
echo.
echo Starting application and launching browser...
start /b cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:7860"
python launch.py --both
pause
