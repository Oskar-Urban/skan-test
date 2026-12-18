#!/usr/bin/env bash
# Buduje nagrania .y4m dla udawanej kamery Chrome z klatek w testy/nagrania/<nazwa>/.
# Nagrania mają 1280×720 i 15 klatek/s. Pliki .y4m są duże (60–260 MB), więc nie trafiają do repozytorium.
set -euo pipefail
cd "$(dirname "$0")/nagrania"
for d in */; do
  n=${d%/}
  if [ -f "$n/list.txt" ]; then
    # list.txt: kolejne klatki i czas ich wyświetlania; szum udaje matrycę aparatu
    ffmpeg -loglevel error -y -f concat -i "$n/list.txt" -vf "fps=15,noise=alls=6:allf=t,format=yuv420p" -pix_fmt yuv420p "$n.y4m"
  else
    # klatki 000.png, 001.png… odtwarzane po kolei
    ffmpeg -loglevel error -y -framerate 15 -i "$n/%03d.png" -vf "format=yuv420p" -pix_fmt yuv420p "$n.y4m"
  fi
  echo "zbudowano nagrania/$n.y4m"
done
