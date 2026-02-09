@echo off
setlocal
cd /d %~dp0\..

REM Interactive menu
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run.ps1"

endlocal
