#!/bin/sh
# Project Prism: get Pokemon Showdown's Black/White sprites (smogon/sprites, src/sprites/gen5, at a pinned commit)
# and turn them into the files the game reads (build/prism/gen5: frame strips + index.txt, tools/prism/bw_pack.py).
# tools/pc/make_package.sh copies build/prism/gen5 into the game folder as prism/gen5 when it is there.
# Not in git: 147 MB of GIFs + 13 MB of PNGs as they come, 85 MB once packed (about 175 MB with the animations below).
#   usage: tools/prism/bw_fetch.sh        (from the repo root; needs git and Python 3 with Pillow)
set -e
COMMIT=685f60c81d955d056fc018e51292fa069cddbb19   # smogon/sprites, 2026-11-25 (the one Prism was built and checked with)
SRC=build/prism/smogon
OUT=build/prism/gen5
mkdir -p build/prism
if [ ! -d "$SRC/.git" ]; then
    git clone -q --filter=blob:none --no-checkout https://github.com/smogon/sprites.git "$SRC"
    (cd "$SRC" && git sparse-checkout set --no-cone /src/sprites/gen5/)
fi
(cd "$SRC" && git fetch -q origin "$COMMIT" 2>/dev/null || true; git checkout -q "$COMMIT")
rm -rf "$OUT"
python3 -I tools/prism/bw_pack.py "$SRC/src/sprites/gen5" "$OUT"
# P5: the Black-White trainer battle pictures (in git: pc_data/prism/trainers, made by tools/prism/trainer_picks.py from
# sources that are not all on the internet) go in the same folder; their index lines are merged in, kept sorted
cp pc_data/prism/trainers/t~*.png "$OUT"/
# and the Pokemon pictures Showdown has none for (in git: pc_data/prism/pokemon, made by tools/prism/missing_fill.py
# from PokeAPI's files, Brennan's Gen 9 Pack and his Shadow Lugia sheet)
cp pc_data/prism/pokemon/sx~*.png "$OUT"/
# and the shiny pictures Showdown has the same as the normal one, in their shiny colours (in git: pc_data/prism/shiny,
# made by tools/prism/shiny_fill.py - Brennan 2026-12-10, day-46 answer 2 "A"); same names and frames, so no index lines
cp pc_data/prism/shiny/*.png "$OUT"/
# and the player outfits' battle back pictures (in git: pc_data/prism/backs, made by tools/prism/outfit_backs.py)
cp pc_data/prism/backs/p~*.png "$OUT"/
cat "$OUT/index.txt" pc_data/prism/trainers/index.txt pc_data/prism/pokemon/index.txt pc_data/prism/backs/index.txt \
    | LC_ALL=C sort -u > "$OUT/index.new" && mv "$OUT/index.new" "$OUT/index.txt"
# and the real backs (Gen 9 Pack) where Showdown's back is only its front flipped (in git: pc_data/prism/gen9backs, made
# by tools/prism/gen9_backs.py - Brennan 2026-12-10, day-47 review: they "look to be facing the camera"); still
# pictures, so their index lines take the place of Showdown's
cp pc_data/prism/gen9backs/*.png "$OUT"/
python3 -I tools/prism/index_override.py "$OUT/index.txt" pc_data/prism/gen9backs/index.txt
# and the Black-White style animations of every later Pokemon and form (Brennan 2026-12-10, day-51 answer "A": "Black-White
# style for all Gen 6-9 (matches Gen 1-5)"): PokeAPI/sprites' black-white/animated GIFs (front, back, shiny, female; the
# Smogon sprite project's work) for each still picture in pc_data/prism/ani_map.txt (made by tools/prism/ani_map.py);
# they take the place of the stills, Gen 9 Pack backs included. Not in git: about 90 MB more once packed.
ANI_COMMIT=d7b009d97244ac1454f6ef44ed808ad5b9f8edab   # PokeAPI/sprites, 2026-12-04
ANI=build/prism/pokeapi
if [ ! -d "$ANI/.git" ]; then
    git clone -q --filter=blob:none --no-checkout https://github.com/PokeAPI/sprites.git "$ANI"
    (cd "$ANI" && git sparse-checkout set --no-cone /sprites/pokemon/versions/generation-v/black-white/animated/)
fi
(cd "$ANI" && git fetch -q origin "$ANI_COMMIT" 2>/dev/null || true; git checkout -q "$ANI_COMMIT")
python3 -I tools/prism/ani_fill.py "$ANI/sprites/pokemon/versions/generation-v/black-white/animated" \
    pc_data/prism/ani_map.txt "$OUT"
echo "$OUT ($(ls "$OUT" | wc -l) files)"
