@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run python setup_dish.py in this folder first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -B open_dish.py
if errorlevel 1 pause
