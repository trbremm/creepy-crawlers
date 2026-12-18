@echo off
setlocal
pushd "%~dp0" || exit /b 1
python -B -S -m thiago.practice
if errorlevel 1 pause
popd
