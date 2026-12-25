@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Avto-bronni sinash
set PYTHONUTF8=1
call ornat.bat
if errorlevel 1 goto end
".venv\Scripts\python.exe" check.py --bron

:end
echo.
pause
