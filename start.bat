@echo off
chcp 65001 >nul
setlocal
set "PYTHONUTF8=1"
cd /d "%~dp0"

set "PYTHON_CMD="
py -3 -c "import sys" >nul 2>&1 && set "PYTHON_CMD=py -3"
if not defined PYTHON_CMD (
    python -c "import sys" >nul 2>&1 && set "PYTHON_CMD=python"
)
if not defined PYTHON_CMD (
    echo.
    echo [BLAD] Nie znaleziono Pythona.
    echo Zainstaluj Python 3.10 lub nowszy ze strony https://www.python.org/downloads/
    echo Podczas instalacji zaznacz opcje "Add python.exe to PATH".
    echo.
    pause
    exit /b 1
)

%PYTHON_CMD% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo.
    echo [BLAD] Wymagany jest Python 3.10 lub nowszy. Zainstalowana wersja:
    %PYTHON_CMD% --version
    echo Pobierz nowsza wersje ze strony https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Tworze srodowisko wirtualne .venv ...
    %PYTHON_CMD% -m venv .venv
    if errorlevel 1 (
        echo [BLAD] Nie udalo sie utworzyc srodowiska .venv.
        pause
        exit /b 1
    )
)

echo Instaluje zaleznosci ...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
    echo [BLAD] Nie udalo sie zainstalowac zaleznosci. Sprawdz polaczenie z internetem.
    pause
    exit /b 1
)

echo Uruchamiam aplikacje ...
".venv\Scripts\python.exe" app.py
pause
