# SalesFlow AI — N8N CRM & Sales Automation Platform (IIT Jammu Capstone '26)
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   Starting SalesFlow AI — N8N CRM & Sales Automation Platform" -ForegroundColor Cyan
Write-Host "   IIT Jammu Summer School 2026 Capstone Project (Assignment 4)" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/2] Verifying Python environment..." -ForegroundColor Yellow
try {
    python -c "import gradio, fastapi, uvicorn; print('   Environment verified: OK')"
} catch {
    Write-Host "[ERROR] Missing dependencies. Run: pip install -r requirements.txt" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "[2/2] Launching Gradio Web App and FastAPI Backend..." -ForegroundColor Green
Write-Host "   * Web Dashboard : http://localhost:7860" -ForegroundColor Green
Write-Host "   * API Docs      : http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""

Start-Job -ScriptBlock { Start-Sleep -Seconds 3; Start-Process "http://localhost:7860" } | Out-Null
python launch.py --both
