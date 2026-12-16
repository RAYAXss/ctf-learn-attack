@echo off
REM Lance CHRONOS (http://127.0.0.1:8000) et l'intranet VulnCorp (http://127.0.0.1:5000) dans cette fenêtre.
chcp 65001 >nul
title CHRONOS
cd /d "%~dp0"
set PY=%~dp0ctfd\.venv\Scripts\python.exe

if not exist "%PY%" (
  echo Environnement Python absent. Lance setup.bat une premiere fois, ou voir README.md.
  pause
  exit /b 1
)

"%PY%" run.py
pause
