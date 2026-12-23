#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1

if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD=python
else
    echo ""
    echo "[BŁĄD] Nie znaleziono Pythona."
    echo "Zainstaluj Python 3.10 lub nowszy: https://www.python.org/downloads/"
    echo "Na Ubuntu/Debian: sudo apt install python3 python3-venv"
    echo "Na macOS: brew install python"
    exit 1
fi

if ! "$PYTHON_CMD" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"; then
    echo "[BŁĄD] Wymagany jest Python 3.10 lub nowszy. Zainstalowana wersja:"
    "$PYTHON_CMD" --version
    exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
    echo "Tworzę środowisko wirtualne .venv ..."
    if ! "$PYTHON_CMD" -m venv .venv; then
        echo "[BŁĄD] Nie udało się utworzyć środowiska .venv."
        echo "Na Ubuntu/Debian doinstaluj pakiet: sudo apt install python3-venv"
        rm -rf .venv
        exit 1
    fi
fi

echo "Instaluję zależności ..."
if ! .venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt; then
    echo "[BŁĄD] Nie udało się zainstalować zależności. Sprawdź połączenie z internetem."
    exit 1
fi

echo "Uruchamiam aplikację ..."
exec .venv/bin/python app.py
