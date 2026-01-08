@echo off
echo Starting Smart Photo Organizer...
py -3.12 -m uvicorn app.main:app --reload --port 8080
pause
