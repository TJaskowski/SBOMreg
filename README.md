# Rejestr komponentów oprogramowania (SBOM) i podatności

Prosta aplikacja webowa w Pythonie, która tworzy wykaz komponentów oprogramowania (SBOM, ang. *Software Bill of Materials*) dla projektu i sprawdza, czy użyte biblioteki mają znane podatności (CVE).

## Funkcje

Gotowe:

- rejestr projektów zapisany w bazie SQLite: dodawanie, lista i usuwanie projektów,
- wczytywanie plików `requirements.txt` oraz `package-lock.json` (wersje 2 i 3) z oznaczeniem komponentów bez dokładnej wersji.

Planowane funkcje:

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

Dane zapisują się w pliku `instance/sbomreg.db`, który powstaje przy pierwszym uruchomieniu. Aby zacząć od zera, zamknij aplikację i usuń ten plik.

## Obsługiwane pliki

| Plik | Ekosystem | Komponent można sprawdzić, gdy |
|---|---|---|
| `requirements.txt` | PyPI (Python) | wersja jest podana dokładnie, np. `flask==3.1.3` |
| `package-lock.json` w wersji 2 lub 3 | npm (Node.js) | wersja ma postać `1.2.3`, a nie np. odnośnika git |

Komponenty z zakresem wersji (np. `django>=3.2`) lub bez wersji są oznaczane jako niemożliwe do sprawdzenia. Opcje typu `-r` lub `-e` są pomijane z ostrzeżeniem. Przykładowe pliki znajdują się w folderze `sample_data/`.

## Ustawienia opcjonalne

Ustawienia podaje się w zmiennych środowiskowych lub w pliku `.env`. Wzór znajduje się w pliku `.env.example`.

| Zmienna | Znaczenie | Domyślnie |
|---|---|---|
| `SBOM_PORT` | port aplikacji | `5000` |
| `SBOM_SECRET_KEY` | klucz sesji i ochrony CSRF | losowany przy starcie |
| `SBOM_NO_BROWSER` | `1` wyłącza otwieranie przeglądarki | brak |
| `SBOM_DATABASE` | ścieżka do pliku bazy danych | `instance/sbomreg.db` |

## Bezpieczeństwo

- Serwer nasłuchuje tylko na adresie `127.0.0.1`, więc jest dostępny wyłącznie z tego komputera.
- Tryb debug jest wyłączony.
- Formularze są chronione przed atakami CSRF.
- Zapytania SQL używają parametrów, co chroni przed atakami SQL injection.
- W kodzie nie ma haseł ani kluczy.

## Autor

[DO UZUPEŁNIENIA: imię i nazwisko autora]

## Licencja

Licencja MIT zostanie dodana w etapie 8.
