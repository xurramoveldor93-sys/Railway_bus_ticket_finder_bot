@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Kodni GitHub'ga yuklash
set "OWNER=xurramoveldor93-sys"
set "REPO=https://github.com/%OWNER%/Railway_bus_ticket_finder_bot"

where git >nul 2>nul
if errorlevel 1 goto nogit

set "NEWREPO="
if not exist ".git" set "NEWREPO=1"
if defined NEWREPO git init -q -b main
if errorlevel 1 goto failed

rem Kompyuterda boshqa GitHub hisobi ham bo'lishi mumkin: bu papka faqat ombor egasining hisobidan foydalanadi
git remote remove origin >nul 2>nul
git remote add origin "https://%OWNER%@github.com/%OWNER%/Railway_bus_ticket_finder_bot.git"
git config user.name "%OWNER%"
git config user.email "%OWNER%@users.noreply.github.com"

rem Token va baza yuklanmasligini tekshiramiz
git check-ignore -q .env
if errorlevel 1 goto unsafe
git check-ignore -q data/bot.db
if errorlevel 1 goto unsafe

rem Serverga birinchi o'tishda kompyuterdagi baza ham ko'chadi: Telegramdagi suhbatingizga qadaladi, server shundan oladi
if not exist ".venv\Scripts\python.exe" goto connect
if not exist "data\bot.db" goto connect
call ornat.bat
if errorlevel 1 goto connect
set PYTHONUTF8=1
echo Kompyuterdagi bazani tekshiryapman...
".venv\Scripts\python.exe" bot.py --nusxa
echo.

:connect
echo GitHub bilan bog'lanyapman...
echo Kirish oynasi ochilsa, aynan %OWNER% hisobiga kiring.
echo.
git fetch -q origin
if errorlevel 1 goto noaccess

rem GitHub'da fayllar bo'lsa, local o'zgarishlarni saqlab, yangilanamiz
git rev-parse -q --verify origin/main >nul 2>nul
if errorlevel 1 goto fresh
if not defined NEWREPO (
    rem Eski repo: local o'zgarishlarni saqlab, pull qilamiz
    git pull -q --rebase origin main
)
for /f "delims=" %%f in ('git ls-files -d') do git checkout -q -- "%%f"
goto add

:fresh
rem Ombor hali bo'sh: oldingi urinishdan qolgan yozuv bo'lsa, qaytadan boshlaymiz
git update-ref -d HEAD >nul 2>nul

:add
git add -A
git grep --cached -q -E "[0-9]{8,}:[A-Za-z0-9_-]{34,}"
if not errorlevel 1 goto unsafe
git diff --cached --quiet
if not errorlevel 1 goto same
echo.
echo Yuklanadigan fayllar:
git --no-pager diff --cached --name-status
echo.
git commit -q -m "Chipta kuzatuvchi bot: yangi versiya"
if errorlevel 1 goto failed
git push -u origin main
if errorlevel 1 goto denied
echo.
echo TAYYOR. Kod GitHub'da: %REPO%
goto end

:same
echo.
echo GitHub'da allaqachon shu versiya turibdi: %REPO%
goto end

:nogit
echo.
echo Git topilmadi. https://git-scm.com/download/win dan o'rnating va shu faylni qayta oching.
goto end

:noaccess
echo.
echo GitHub bilan bog'lanib bo'lmadi. Internetni tekshirib, qayta oching: %REPO%
goto end

:denied
echo.
echo GitHub yuklashga ruxsat bermadi. Ombor %OWNER% hisobiniki.
echo Shu faylni qayta oching va kirish oynasida (brauzerda) aynan %OWNER% hisobiga kiring.
goto end

:unsafe
echo.
echo TO'XTATILDI: token yoki baza yuklanadigan fayllar orasiga tushib qolgan. Hech narsa yuklanmadi.
goto end

:failed
echo.
echo Git xato berdi, yuqoridagi yozuvni Claude'ga ko'rsating.

:end
echo.
pause
