@echo off
setlocal
cd /d "%~dp0.."
python -B -S -m pandora speech
if errorlevel 1 pause
