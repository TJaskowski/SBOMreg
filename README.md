# Rejestr komponentów oprogramowania (SBOM) i podatności

Prosta aplikacja webowa w Pythonie, która tworzy wykaz komponentów oprogramowania (SBOM, ang. *Software Bill of Materials*) dla projektu i sprawdza, czy użyte biblioteki mają znane podatności (CVE).

## Funkcje

Stan obecny (etap 1): szkielet aplikacji i strona startowa.

Planowane funkcje:

- rejestr projektów zapisany w bazie SQLite,
- wczytywanie plików `requirements.txt` oraz `package-lock.json` (wersje 2 i 3),
- generowanie SBOM w formacie CycloneDX JSON z identyfikatorami purl,
- sprawdzanie podatności w bazie OSV.dev,
- statusy i notatki dla podatności,
- raport PDF.

## Wymagania

- Python 3.10 lub nowszy ([python.org/downloads](https://www.python.org/downloads/))
- połączenie z internetem przy pierwszym uruchomieniu (instalacja zależności) oraz przy sprawdzaniu podatności
- przeglądarka internetowa

## Instalacja i uruchomienie

Nie trzeba niczego konfigurować. Skrypt startowy sam tworzy środowisko wirtualne `.venv`, instaluje zależności i uruchamia aplikację. Przeglądarka otworzy się automatycznie pod adresem http://127.0.0.1:5000/.

**Windows:** kliknij dwukrotnie plik `start.bat`.

**Linux / macOS:** w terminalu, w folderze projektu:

```bash
./start.sh
```

Aby zatrzymać aplikację, naciśnij `Ctrl+C` w oknie terminala.

## Ustawienia opcjonalne

Ustawienia podaje się w zmiennych środowiskowych lub w pliku `.env`. Wzór znajduje się w pliku `.env.example`.

| Zmienna | Znaczenie | Domyślnie |
|---|---|---|
| `SBOM_PORT` | port aplikacji | `5000` |
| `SBOM_SECRET_KEY` | klucz sesji i ochrony CSRF | losowany przy starcie |
| `SBOM_NO_BROWSER` | `1` wyłącza otwieranie przeglądarki | brak |

## Bezpieczeństwo

- Serwer nasłuchuje tylko na adresie `127.0.0.1`, więc jest dostępny wyłącznie z tego komputera.
- Tryb debug jest wyłączony.
- Formularze są chronione przed atakami CSRF.
- W kodzie nie ma haseł ani kluczy.

## Autor

[DO UZUPEŁNIENIA: imię i nazwisko autora]

## Licencja

Licencja MIT zostanie dodana w etapie 8.
