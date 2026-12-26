@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
cd /d "%~dp0"
title Kodni GitHub'ga yuklash

set "OWNER=xurramoveldor93-sys"
set "REPO=Railway_bus_ticket_finder_bot"
set "URL=https://github.com/%OWNER%/%REPO%.git"

where git >nul 2>nul
if errorlevel 1 goto nogit

rem ---- .gitignore bo'lmasa, xavfsizlik uchun yaratamiz ----
if not exist ".gitignore" goto makeignore
goto checkignore

:makeignore
echo # Maxfiy fayllar - GitHubga yuklanmaydi> .gitignore
echo .env>> .gitignore
echo .env.local>> .gitignore
echo data/bot.db>> .gitignore
echo data/*.db>> .gitignore
echo data/*.db-journal>> .gitignore
echo data/*.db-wal>> .gitignore
echo __pycache__/>> .gitignore
echo *.pyc>> .gitignore
echo .venv/>> .gitignore
echo venv/>> .gitignore
echo .idea/>> .gitignore
echo .vscode/>> .gitignore
echo *.log>> .gitignore
echo *.tmp>> .gitignore
echo chrome-profile/>> .gitignore
echo .DS_Store>> .gitignore
echo Thumbs.db>> .gitignore
echo [OK] .gitignore yaratildi.

:checkignore
git check-ignore -q .env
if errorlevel 1 goto unsafe_env
git check-ignore -q data/bot.db
if errorlevel 1 goto unsafe_db

rem ---- Git omborini sozlash ----
if not exist ".git" goto init
git remote set-url origin "%URL%" >nul 2>nul
goto config

:init
git init -q -b main
if errorlevel 1 goto failed
git remote add origin "%URL%"

:config
git config user.name "%OWNER%"
git config user.email "%OWNER%@users.noreply.github.com"

rem ---- Bazani serverga ko'chirish (birinchi o'tishda) ----
if not exist ".venv\Scripts\python.exe" goto fetch
if not exist "data\bot.db" goto fetch
call ornat.bat
if errorlevel 1 goto fetch
set PYTHONUTF8=1
echo Kompyuterdagi bazani tekshiryapman...
".venv\Scripts\python.exe" bot.py --nusxa
echo.

:fetch
echo GitHub bilan bog'lanyapman...
echo Kirish oynasi ochilsa, aynan %OWNER% hisobiga kiring.
echo.
git fetch -q origin
if errorlevel 1 goto noaccess

git rev-parse -q --verify origin/main >nul 2>nul
if errorlevel 1 goto fresh
git reset -q origin/main
if exist ".git\ORIG_HEAD" goto add
for /f "delims=" %%f in ('git ls-files -d') do git checkout -q -- "%%f"
goto add

:fresh
git update-ref -d HEAD >nul 2>nul

:add
git add -A

rem ---- Haqiqiy maxfiy kalitlarni skan qilish (Telegram/GitHub/Render) ----
set "LEAK="
git grep --cached -q -E "[0-9]{8,}:[A-Za-z0-9_-]{34,}"
if not errorlevel 1 set "LEAK=Telegram token"
git grep --cached -q -E "gh[pousr]_[A-Za-z0-9]{36,}"
if not errorlevel 1 set "LEAK=!LEAK! GitHub token"
git grep --cached -q -E "github_pat_[A-Za-z0-9_]{40,}"
if not errorlevel 1 set "LEAK=!LEAK! GitHub PAT"
git grep --cached -q -E "rnd_[A-Za-z0-9]{32,}"
if not errorlevel 1 set "LEAK=!LEAK! Render key"

if not defined LEAK goto show
echo.
echo DIQQAT: yuklanadigan fayllar orasida maxfiy kalitga o'xshash matn topildi: !LEAK!
echo Bu .env.example dagi namunaviy token bo'lishi mumkin - tekshirib ko'ring.
echo Qaysi fayl ekanini bilish uchun: git grep -n "[0-9]{8,}:"
echo.
set /p GO="Yana davom etamizmi? Haqiqiy token bo'lsa, JAVOB BERMANGL. (y/N): "
if /i not "!GO!"=="y" goto aborted

:show
git diff --cached --quiet
if not errorlevel 1 goto same
echo.
echo Yuklanadigan fayllar:
git --no-pager diff --cached --name-status
echo.
set /p OK="Yuklashni tasdiqlaysizmi? (Y/n): "
if /i "!OK!"=="n" goto aborted
echo.
git commit -q -m "chore: human.py, Dockerfile, render.yaml, booking.py, sites.py yangilandi"
if errorlevel 1 goto failed
git push -u origin main
if errorlevel 1 goto denied
echo.
echo TAYYOR. Kod GitHub'da: https://github.com/%OWNER%/%REPO%
goto end

:same
echo.
echo GitHub'da allaqachon shu versiya turibdi: https://github.com/%OWNER%/%REPO%
goto end

:nogit
echo.
echo Git topilmadi. git-scm.com/download/win dan o'rnating va shu faylni qayta oching.
goto end

:noaccess
echo.
echo GitHub bilan bog'lanib bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.
goto end

:denied
echo.
echo GitHub yuklashga ruxsat bermadi. Ombor %OWNER% hisobiniki.
echo Shu faylni qayta oching va kirish oynasida aynan %OWNER% hisobiga kiring.
echo Agar token so'rasa: GitHub - Settings - Developer settings - Personal access tokens.
goto end

:unsafe_env
echo.
echo TO'XTATILDI: .env fayli .gitignore ro'yxatiga kirmagan. Haqiqiy token yuklanib ketadi.
goto end

:unsafe_db
echo.
echo TO'XTATILDI: data/bot.db .gitignore ro'yxatiga kirmagan. Yo'lovchi ma'lumotlari yuklanib ketadi.
goto end

:aborted
echo.
echo Bekor qilindi. Hech narsa yuklanmadi.
goto end

:failed
echo.
echo Git xato berdi, yuqoridagi yozuvni ko'rsating.

:end
echo.
pause