@echo off
setlocal
cd /d "%~dp0"
set "CHRONOS_PY=%LOCALAPPDATA%\CreepyCrawlers\bolt-venv\Scripts\python.exe"
if not exist "%CHRONOS_PY%" set "CHRONOS_PY=python"
if "%~1"=="" (
  "%CHRONOS_PY%" -B -m pandora.bolt_console --chorus
) else (
  "%CHRONOS_PY%" -B -m pandora.bolt_console %*
)
exit /b %errorlevel%
