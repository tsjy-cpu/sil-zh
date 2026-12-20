#!/bin/sh
set -e

SRC=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$SRC"

MSG="${1:-sil-zh: update}"
git add -A
if git diff --cached --quiet; then
    echo "No changes to commit."
    exit 0
fi
git commit -m "$MSG"
git push origin HEAD
