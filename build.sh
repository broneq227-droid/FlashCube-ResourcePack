#!/usr/bin/env bash
# Pakuje pack/ do FlashCubePack.zip (stala kolejnosc i daty -> stale SHA-1) i wypisuje SHA-1
# do wpisania w server.properties (resource-pack-sha1).
set -euo pipefail
python3 "$(dirname "$0")/tools/models.py" >&2
cd "$(dirname "$0")/pack"
rm -f ../FlashCubePack.zip
find . -type f | LC_ALL=C sort | sed 's|^\./||' | TZ=UTC xargs touch -t 198002010000
find . -type f | LC_ALL=C sort | sed 's|^\./||' | TZ=UTC zip -X -q -9 ../FlashCubePack.zip -@
sha1sum ../FlashCubePack.zip | cut -d' ' -f1
