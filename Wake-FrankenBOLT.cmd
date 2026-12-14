@echo off
cd /d "%~dp0"
set "NURSERY_PY=python"
if exist "%LOCALAPPDATA%\CreepyCrawlers\bolt-venv\Scripts\python.exe" set "NURSERY_PY=%LOCALAPPDATA%\CreepyCrawlers\bolt-venv\Scripts\python.exe"
"%NURSERY_PY%" -m nursery wake %*
if errorlevel 1 pause
