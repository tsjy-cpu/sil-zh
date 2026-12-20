#!/bin/sh
set -e

SRC=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
OUT="${1:-$HOME/sil-zh}"

cd "$SRC"

cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j"$(nproc 2>/dev/null || echo 1)"

rm -rf "$OUT"
mkdir -p "$OUT"
cp -r lib "$OUT/lib"
cp build/sil "$OUT/sil"
chmod +x "$OUT/sil"

# 中文数据覆盖原版 edit
cp -r zh/data/lib/edit/. "$OUT/lib/edit/"
rm -f "$OUT/lib/data/"*.raw

echo "Installed Sil-Q Chinese to $OUT"
echo "Run: cd $OUT && ./sil"
