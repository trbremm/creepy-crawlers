@echo off
setlocal
cd /d "%~dp0.."
set PANDORA_GROWTH=0
python -B -S -m pandora conversation
if errorlevel 1 pause
