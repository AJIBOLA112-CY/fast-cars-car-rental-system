# FAST CARS - Start both servers
# Double-click this file or run it in PowerShell to start the project.

$root = "c:\Users\USER\Downloads\FAST_CARS_updated\FAST_CARS"
$py   = "$root\backend\.venv\Scripts\python.exe"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  FAST CARS - Starting servers..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Start Django backend in a new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\backend'; Write-Host 'BACKEND running on http://127.0.0.1:8001' -ForegroundColor Green; & '$py' manage.py runserver 8001"

Start-Sleep -Seconds 1

# Start frontend server in a new window  
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\frontend'; Write-Host 'FRONTEND running on http://127.0.0.1:5501' -ForegroundColor Green; & '$py' serve.py"

Start-Sleep -Seconds 2

Write-Host "Both servers started in separate windows." -ForegroundColor Green
Write-Host ""
Write-Host "Frontend:  http://127.0.0.1:5501/" -ForegroundColor Yellow
Write-Host "Backend:   http://127.0.0.1:8001/" -ForegroundColor Yellow
Write-Host "Admin:     http://127.0.0.1:8001/admin/" -ForegroundColor Yellow
Write-Host ""
Write-Host "Login: jl0869538@gmail.com / Fastcars#2026" -ForegroundColor White
Write-Host "Admin: fastcars_admin / Admin#2026" -ForegroundColor White
Write-Host ""
Write-Host "To stop: close the two server windows." -ForegroundColor Gray
