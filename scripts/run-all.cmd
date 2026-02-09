@echo off
setlocal
cd /d %~dp0\..

REM One command: up everything + run real DataAPP pipeline
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-all.ps1"

endlocal
