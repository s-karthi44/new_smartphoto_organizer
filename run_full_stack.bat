@echo off
echo Starting Smart Photo Organizer (Full Stack)...

cd /d "%~dp0"

start "Backend API" cmd /c "py -3.12 -m uvicorn app.main:app --reload --port 8080"
start "Frontend UI" cmd /c "cd frontend && npm run dev"

echo Services started!
echo Backend: http://127.0.0.1:8080
echo Frontend: http://localhost:5173
echo.
echo Opening Frontend in Browser...
timeout /t 5 >nul
start http://localhost:5173
pause
