@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
python -B -m pandora.early_rings --play
if errorlevel 1 pause
