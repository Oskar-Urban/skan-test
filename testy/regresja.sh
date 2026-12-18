#!/usr/bin/env bash
# Pełny zestaw testów. Najpierw: ./testy/zbuduj_nagrania.sh oraz serwer w katalogu głównym repozytorium:
#   python3 -m http.server 8765
# Oczekiwane wyniki są w testy/README.md.
set -uo pipefail
T="$(dirname "$0")"; N="$T/nagrania"
python3 "$T/klasyfikacja.py"
for x in "seq 12.5 400" "seq2 12.5 1000" "zone 12.5 1000" "zone2 12.5 1000" "multi 10.5 1000" \
         "alt 5 400" "pepsi 4 1000" "label 4 1000" "tar 11 1000" "unk 7.5 1000"; do
  set -- $x
  python3 "$T/skaner_na_zywo.py" "$N/$1.y4m" wasm "$2" "$3"
done
python3 "$T/skaner_na_zywo.py" "$N/zone2.y4m" js 12.5 1000
python3 "$T/tryb_zdjecia.py"
