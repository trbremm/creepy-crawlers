@echo off
cd /d "%~dp0"
python -m escher.rehearsal --play
if errorlevel 1 pause
