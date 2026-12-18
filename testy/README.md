# Testy skanera

Testy strony `index.html` bez telefonu: Chrome z udawaną kamerą odtwarza nagrania kodów, a skrypty czytają raport strony. Wyniki poniżej pochodzą z wersji 2026-12-18f.

## Przygotowanie

- **Python i przeglądarka:** Python 3 z Playwright (`pip install playwright`, potem `playwright install chromium`).
- **ffmpeg:** potrzebny do zbudowania nagrań.
- **Nagrania:** `./testy/zbuduj_nagrania.sh` tworzy `testy/nagrania/*.y4m` z klatek. Pliki mają 60–260 MB, więc nie są w repozytorium.
- **Serwer:** w katalogu głównym repozytorium `python3 -m http.server 8765`.
- **Inny adres lub przeglądarka:** zmienne `ADRES` (adres strony) i `CHROME` (ścieżka do Chrome).

## Uruchamianie

- **Pełny zestaw:** `./testy/regresja.sh` (kilka minut).
- **Pojedyncze nagranie:** `python3 testy/skaner_na_zywo.py testy/nagrania/seq.y4m wasm 12.5 400`. Argumenty: nagranie, silnik (`wasm`, `js`, `native`), czas w sekundach, szerokość okna w px i opcjonalnie strefa blokady (`screen` albo `frame`).
- **Klasyfikacja:** `python3 testy/klasyfikacja.py` sprawdza 13 przygotowanych układów kodów.
- **Tryb zdjęcia:** `python3 testy/tryb_zdjecia.py` czyta zdjęcia prawdziwych opakowań.

## Nagrania i oczekiwane wyniki (silnik wasm)

| Nagranie | Okno | Co zawiera | Oczekiwany wynik |
|---|---|---|---|
| seq | 400 px | małe kody z arkusza po kolei (230 px) | 5 odczytów: mleko, chleb, QR K7M2QX9A, mleko 2. i 3. szt. |
| seq2 | 1000 px | to samo, kody 300 px | 5 odczytów, jak wyżej |
| zone | 1000 px | kod przy krawędzi ramki, drugi kod obok | 3 odczyty: mleko, masło, mleko 2. szt.; kilka klatek blokady |
| zone2 | 1000 px | drugi kod produktu widoczny poza ramką | 2 odczyty: mleko, masło; ok. 50 klatek blokady (chleb + mleko) |
| multi | 1000 px | dwa kody naraz, potem QR i EAN razem | 2 odczyty: chleb, masło; ok. 50 klatek blokady (chleb + mleko) |
| alt | 400 px | kod wody przeplatany z mlekiem | 1 odczyt: mleko |
| pepsi | 1000 px | zdjęcie opakowania Lay's: EAN i QR z linkiem | 1 odczyt: 5900259143914, QR pominięty |
| label | 1000 px | etykieta sklepu z DataMatrix | 1 odczyt: Tarallucci przez DataMatrix 2230112968693 |
| tar | 1000 px | etykieta, kod producenta, oba naraz | 3 sztuki Tarallucci (DataMatrix, EAN, EAN) |
| unk | 1000 px | kod spoza katalogu 4006381333931 i mleko | 2× „nieznany kod, nie dodano”, 1 odczyt: mleko |

Z silnikiem js nagranie zone2 daje 3 odczyty: mleko, masło i mleko 2. szt.

Tryb zdjęcia, silnik wasm:

| Zdjęcie | Odczyt |
|---|---|
| real0 | Lay's 5900259143914 |
| real1 | Tarallucci przez etykietę 2230112968693 |
| real2 | Ketone-IQ 0850632006686 |
| real3 | książka 9788366671898 |
| real4 | Tarallucci przez kod producenta 8076809572828 |

Silnik js nie czyta wytartej etykiety (real1), a na zdjęciu real2 widzi dwa kody.

Czasy w raportach mogą się różnić o kilkadziesiąt milisekund. Liczba i kolejność odczytów powinny się zgadzać.

## Pliki

- `nagrania/<nazwa>/`: klatki PNG 1280×720 i `list.txt` z czasem wyświetlania każdej klatki. Nagranie `alt` to kolejne klatki 000–074.
- `zdjecia/`: zdjęcia opakowań z 18.12.2026, bez metadanych.
- `zbuduj_nagrania.sh`: buduje nagrania (15 klatek/s, lekki szum udający matrycę aparatu).
- `skaner_na_zywo.py`, `klasyfikacja.py`, `tryb_zdjecia.py`, `regresja.sh`: testy.
