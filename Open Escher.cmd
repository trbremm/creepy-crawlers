@echo off
cd /d "%~dp0"
python -m pandora.escher_hive
if errorlevel 1 pause
