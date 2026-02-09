@echo off
setlocal
cd /d %~dp0\..

REM One command: brings up Airflow + Observability
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0up-all.ps1"

endlocal
