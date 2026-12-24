@echo off
rem start.bat va tekshir.bat shu faylni chaqiradi. Kutubxonalar bir marta o'rnatiladi.
if exist ".venv\tayyor.txt" exit /b 0
echo Birinchi marta o'rnatilyapti, 1-2 daqiqa kuting...
set "PY=py -3"
where py >nul 2>nul
if errorlevel 1 set "PY=python"
%PY% --version >nul 2>nul
if errorlevel 1 goto nopython
%PY% -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto failed
echo ok> ".venv\tayyor.txt"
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
