@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Saytlarni tekshirish
set PYTHONUTF8=1
call ornat.bat
if errorlevel 1 goto end
".venv\Scripts\python.exe" check.py %*

:end
echo.
pause
