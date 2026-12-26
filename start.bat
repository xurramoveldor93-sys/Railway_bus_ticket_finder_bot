@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Chipta kuzatuvchi bot
set PYTHONUTF8=1
call ornat.bat
if errorlevel 1 goto end

:run
".venv\Scripts\python.exe" bot.py
if "%errorlevel%"=="0" goto end
if "%errorlevel%"=="3" goto end
echo.
echo Bot to'xtab qoldi, 10 soniyadan keyin qayta ishga tushadi...
timeout /t 10 /nobreak >nul
goto run

:end
echo.
pause
