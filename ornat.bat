@echo off
rem Boshqa .bat fayllar shuni chaqiradi. Kutubxonalar bir marta, keyin faqat requirements.txt o'zgarganda o'rnatiladi.
if not exist ".venv\tayyor.txt" goto install
fc /b requirements.txt ".venv\tayyor.txt" >nul 2>nul
if not errorlevel 1 exit /b 0

:install
echo Kutubxonalar o'rnatilyapti, 1-2 daqiqa kuting...
if exist ".venv\Scripts\python.exe" goto pip
set "PY=py -3"
where py >nul 2>nul
if errorlevel 1 set "PY=python"
%PY% --version >nul 2>nul
if errorlevel 1 goto nopython
%PY% -m venv .venv
if errorlevel 1 goto failed

:pip
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto failed
copy /y requirements.txt ".venv\tayyor.txt" >nul
exit /b 0

:nopython
echo.
echo Python topilmadi. https://www.python.org/downloads/ dan o'rnating
echo va o'rnatishda "Add python.exe to PATH" katagini belgilang.
exit /b 1

:failed
echo.
echo O'rnatib bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.
exit /b 1
