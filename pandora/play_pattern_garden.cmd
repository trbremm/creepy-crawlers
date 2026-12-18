@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
python -B -m pandora.escher_patterns --play
if errorlevel 1 pause
