@echo off
title Process Pulse Dashboard
echo ===================================================
echo   Process Pulse - Live Process Activity & Insights
echo ===================================================
echo.
echo Starting backend server on http://localhost:5050 ...
start http://localhost:5050
python app.py
pause
