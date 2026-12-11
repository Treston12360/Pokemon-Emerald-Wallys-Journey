#!/bin/sh
# Project Prism P4 (Brennan 2026-11-29: "Showdown's for all"): get PokeAPI/cries "latest" (Pokemon Showdown's cries,
# .ogg, DS quality) at a pinned commit and keep the ones the game uses (src/platform/prism_cry_names.h, made by
# tools/prism/cry_names.py) in build/prism/cries/<PokeAPI id>.ogg. tools/pc/make_package.sh copies that folder into
# the game folder as prism/cries when it is there. Not in git (25 MB).
#   usage: tools/prism/cries_fetch.sh        (from the repo root; needs git)
set -e
COMMIT=b3a9044bb839b5e3152aaa536c7b463a0fcf0140   # PokeAPI/cries, 2026-10-12 (the one Prism was built and checked with)
SRC=build/prism/cries_src
OUT=build/prism/cries
mkdir -p build/prism
if [ ! -d "$SRC/.git" ]; then
    git clone -q --filter=blob:none --no-checkout https://github.com/PokeAPI/cries.git "$SRC"
    (cd "$SRC" && git sparse-checkout set --no-cone /cries/pokemon/latest/)
fi
(cd "$SRC" && git fetch -q origin "$COMMIT" 2>/dev/null || true; git checkout -q "$COMMIT")
rm -rf "$OUT"
mkdir -p "$OUT"
for id in $(sed -n 's/.*\] = \([0-9]*\),.*/\1/p' src/platform/prism_cry_names.h | sort -un); do
    cp "$SRC/cries/pokemon/latest/$id.ogg" "$OUT/"
done
echo "$OUT ($(ls "$OUT" | wc -l) files)"
