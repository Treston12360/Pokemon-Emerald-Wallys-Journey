#!/bin/sh
# Build the complete Windows game folder + zip (Project Deluxe / ARIA / Polish all use this).
# Owner rule (2026-11-13): every build sent to Treston or Brennan is the WHOLE game folder - exe, DLLs,
# voxel/ data, README, launchers - so they only drop in their own settings file (WallysJourney.cfg) and
# save (WallysJourney.sav). Never send a .gba, never send the exe alone.
#   usage: tools/pc/make_package.sh NAME [OUTDIR]     (run from the repo root, after make -f Makefile.pc WIN=1)
set -e
NAME=${1:?name, e.g. WallysJourney-2026-11-13}
OUT=${2:-build/packages}
DEPS=build/pc-deps/SDL2/i686-w64-mingw32/bin
D="$OUT/$NAME"
[ -f WallysJourney.exe ] || { echo "no WallysJourney.exe: run make -f Makefile.pc WIN=1 first"; exit 1; }
rm -rf "$D" "$OUT/$NAME.zip"; mkdir -p "$D"
cp WallysJourney.exe "$D/"; i686-w64-mingw32-strip "$D/WallysJourney.exe"
# Project Tandem: the server program, when it is built (docs/TANDEM_HOWTO.md)
if [ -f WallysJourneyServer.exe ]; then cp WallysJourneyServer.exe "$D/"; i686-w64-mingw32-strip "$D/WallysJourneyServer.exe"; fi
# ... and for a Linux cloud computer, with its setup script (docs/TANDEM_HOWTO.md "A free cloud computer")
if [ -f WallysJourneyServer-linux ]; then
    mkdir -p "$D/cloud-server/src/server/linux_sdl"
    cp WallysJourneyServer-linux tools/tandem/cloud/setup-server.sh tools/tandem/cloud/update-from-github.sh "$D/cloud-server/"; strip "$D/cloud-server/WallysJourneyServer-linux" 2>/dev/null || true
    # (the server's source, for ARM cloud computers: setup-server.sh builds it there, with this build's id)
    cp src/platform/tandem_net.c src/platform/tandem_net.h build/pc-win32/gen/tandem_build.h "$D/cloud-server/src/"
    cp src/platform/server/tandem_server.c "$D/cloud-server/src/server/"
    cp src/platform/server/linux_sdl/SDL.h "$D/cloud-server/src/server/linux_sdl/"
fi
# (the LLVM_MINGW=1 build links SDL2 into the exe: no DLLs to copy then; the gcc build needs them next to it)
DLLS=""
if [ -f "$DEPS/SDL2.dll" ]; then cp "$DEPS/SDL2.dll" "$DEPS/SDL2_image.dll" "$D/"; DLLS="SDL2.dll SDL2_image.dll"; fi
cp -r pc_data/voxel "$D/voxel"        # the 3D data (regenerate with tools/voxel3ds/README.md, then copy here)
cp -r pc_data/music "$D/music"        # ENG-MP3: MP3 songs (music/MUS_NAME.mp3) + how-to README
cp -r pc_data/sounds "$D/sounds"      # POL-64: recorded rain and thunder (sounds/rain.mp3 ...) + README
# Project Prism: Pokemon Showdown's Black/White battle sprites (Options > Pokemon Sprites: Black-White), made by
# tools/prism/bw_fetch.sh; without them that option shows the game's own sprites
# (its 7,200 PNGs go into a few pack files, tools/prism/gen5_pack.py: the updater of games already out takes 4,096 files)
if [ -f build/prism/gen5/index.txt ]; then
    mkdir -p "$D/prism" && cp -rL build/prism/gen5 "$D/prism/gen5"
    python3 -I tools/prism/gen5_pack.py "$D/prism/gen5"
fi
# Project Prism P4: Pokemon Showdown's cries for the same option, made by tools/prism/cries_fetch.sh
if [ -d build/prism/cries ]; then mkdir -p "$D/prism" && cp -rL build/prism/cries "$D/prism/cries"; fi
printf '@echo off\r\ncd /d "%%~dp0"\r\nset WJPC_3D=1\r\nstart "" WallysJourney.exe\r\n' > "$D/Play in 3D.bat"
cat > "$D/README.txt" <<'R'
Pokemon Emerald: Wally's Journey (Windows)

WallysJourney.exe = the game. 3D World, 3D Battles and Gamma Lighting are in Options > Settings > Video.
"Play in 3D.bat" = start straight in 3D.
Keep the voxel folder next to the exe (it is the 3D world).
music folder = optional MP3 songs that replace the game's music (see music/README.txt).
sounds folder = recorded rain and thunder (see sounds/README.txt).
Your files: copy your WallysJourney.cfg (settings) and WallysJourney.sav (save) into this folder.
Old GBA .sav files import: name it WallysJourney.sav and put it next to the exe.
R
# Project Tandem S3: which build this is (the server gives this folder out; games compare files, this names it)
sed -n 's/^#define TANDEM_BUILD "\(.*\)"/\1/p' build/pc-win32/gen/tandem_build.h > "$D/build.txt"
# Games up to v0.12.14 update only from a list of at most 4,096 files (src/platform/tandem_update.c then; they can't be
# changed now) - a bigger folder would leave every player on their old version (v0.12.14, 2026-12-11)
NFILES=$(find "$D" -type f | wc -l)
[ "$NFILES" -lt 4096 ] || { echo "the game folder has $NFILES files - games up to v0.12.14 can't update past 4,095"; exit 1; }
(cd "$OUT" && zip -qr "$NAME.zip" "$NAME")
for f in WallysJourney.exe $DLLS voxel/buildings.bin voxel/relief.bin voxel/regions.bin \
         voxel/signposts.bin voxel/trees.rgba5551 voxel/gamma_clouds.bin README.txt music/README.txt sounds/README.txt; do
    [ -e "$D/$f" ] || { echo "MISSING $f"; exit 1; }
done
echo "$OUT/$NAME.zip"
