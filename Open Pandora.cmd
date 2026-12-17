@echo off
cd /d "%~dp0"
python -m pandora
if errorlevel 1 pause
