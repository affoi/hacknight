# SecureCommute AI - Complete System Startup Script

Write-Host "`n╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     SecureCommute AI - Integrated System Startup          ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

Write-Host "Starting backend server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; uvicorn app:app --reload"

Start-Sleep -Seconds 3

Write-Host "`n✓ Backend server started at http://localhost:8000" -ForegroundColor Green
Write-Host "✓ Swagger docs available at http://localhost:8000/docs" -ForegroundColor Green

Write-Sleep -Seconds 2

Write-Host "`nOpening frontend..." -ForegroundColor Yellow
Start-Process "frontend.html"

Write-Host "`n╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║                  System Ready!                             ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

Write-Host "Backend API: http://localhost:8000" -ForegroundColor Green
Write-Host "Swagger Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host "Frontend: frontend.html (opened in browser)" -ForegroundColor Green
Write-Host "Elasticsearch Status: http://localhost:8000/elasticsearch/status" -ForegroundColor Green

Write-Host "`nPress any key to stop the system..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
