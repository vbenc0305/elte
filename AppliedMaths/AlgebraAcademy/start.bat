@echo off
setlocal
cd /d "%~dp0"
echo Launching Algebra Academy...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1"
endlocal
