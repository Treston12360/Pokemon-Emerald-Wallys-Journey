#!/bin/bash
# Project QA: run the real game (Windows exe under Wine, software OpenGL on a headless X screen) with a test-script
# BODY, 3D on, at WxH. Uses only test aids already in the game: WJPC_SCRIPT, winshot, WJPC_DUMP_TERRAIN_ALL (every
# loaded map's built 3D mesh), WJPC_DUMP_MVP (the camera matrix, rewritten every frame).
#
# usage: run3d.sh EXE OUTDIR BODY [WxH] [ENV=value ...]
#   BODY lines run after the save is continued (warp G N X Y / wait F / winshot shots/NAME.png / press KEYS N ...).
#   Put `wait 120` or more after each winshot: the camera does not move while the player stands still, so the
#   watcher below copies the camera matrix for that picture (shots/NAME.mvp, NAME.origins) during the wait.
# Settings: QA_SAVE, QA_CFG (tandem lines are always stripped), QA_VOXEL (pc_data/voxel), QA_TIMEOUT (s, 3000).
# Pictures are PPM (6 MB at 1080p) despite .png: they are converted to real PNG as soon as each appears.
set -u
EXE=$(readlink -f "$1"); OUT=$2; BODY=$(readlink -f "$3"); SIZE=${4:-1920x1080}; shift 3; [ $# -gt 0 ] && shift
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
SAVE=${QA_SAVE:-/home/claude/wjwork/cx/bren.sav}; CFG=${QA_CFG:-/home/claude/wjwork/cx/bren.cfg}
VOX=${QA_VOXEL:-$REPO/pc_data/voxel}
rm -rf "$OUT"; mkdir -p "$OUT/shots" "$OUT/dump"; cd "$OUT"
cp "$EXE" WallysJourney.exe; ln -s "$VOX" voxel; [ -n "$QA_PRISM" ] && ln -s "$QA_PRISM" prism
cp "$SAVE" WallysJourney.sav; grep -vi '^tandem' "$CFG" > WallysJourney.cfg
{ printf 'wait 200\npress A 3\nwait 120\npress A 3\nwait 120\npress A 3\nwait 200\npress A 3\nwait 300\npress A 3\nwait 560\n'
  cat "$BODY"; printf 'wait 60\nquit\n'; } > script.txt
export PATH=/opt/wine-dl/wine-10.0-amd64-wow64/bin:$PATH WINEPREFIX=${QA_WINEPREFIX:-/home/claude/wjwork/wpfx} \
       WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
wineserver -k 2>/dev/null
# watcher: a new picture -> copy the camera matrix of that moment (NAME.mvp, NAME.mvp.origins: where each map is drawn,
# NAME.belt: the far ground ring's mesh, hard-linked while unchanged), then convert the PPM to PNG
( while :; do
    for p in shots/*.png; do
      [ -e "$p" ] || continue; b=${p%.png}
      if [ ! -e "$b.mvp" ]; then cp mvp.bin "$b.mvp" 2>/dev/null; cp mvp.bin.origins "$b.mvp.origins" 2>/dev/null; cp mvp.bin.belt "$b.mvp.belt" 2>/dev/null
        case $b in *.gap) ;; *) [ -e trees.bin ] && cp trees.bin "$b.trees"   # (WJPC_DUMP_BELT_TREES=trees.bin: treefloor.py --last)
          [ -e belt.bin ] && { cmp -s belt.bin last.belt || { rm -f last.belt; cp belt.bin last.belt; }; ln -f last.belt "$b.belt" 2>/dev/null || cp belt.bin "$b.belt"; } ;; esac; continue; fi
      [ -e "$b.conv" ] && continue
      sz1=$(stat -c %s "$p"); sleep 0.5; [ "$sz1" = "$(stat -c %s "$p")" ] || continue
      if head -c2 "$p" | grep -q P6; then ffmpeg -loglevel error -y -f ppm_pipe -i "$p" "$b.tmp.png" && mv "$b.tmp.png" "$p"; fi
      touch "$b.conv"
    done; [ -e done.flag ] && break; sleep 0.2
  done
  # last pass after the game has quit
  for p in shots/*.png; do b=${p%.png}; [ -e "$b.conv" ] && continue
    if head -c2 "$p" | grep -q P6; then ffmpeg -loglevel error -y -f ppm_pipe -i "$p" "$b.tmp.png" && mv "$b.tmp.png" "$p"; fi; touch "$b.conv"; done
  rm -f shots/*.conv shots/*.gap.mvp*; rm -f last.belt ) &
WATCH=$!
T0=$(date +%s); timeout -s KILL ${QA_TIMEOUT:-3000} xvfb-run -a -s "-screen 0 ${SIZE}x24 +extension GLX" \
  env WJPC_TEST_WINDOW=1 WJPC_WINDOW=$SIZE WJPC_SCRIPT=script.txt WJPC_3D=1 WJPC_NO_UPDATE=1 WJPC_TEST_NO_BATTLES=1 \
      WJPC_RTC_EPOCH=${QA_EPOCH:-1795957200} WJPC_DUMP_TERRAIN_ALL=dump WJPC_DUMP_MVP=mvp.bin WJPC_DUMP_BELT=belt.bin "$@" \
  wine WallysJourney.exe > out.log 2>&1
echo "exit $? after $(( $(date +%s) - T0 )) s" >> out.log
wineserver -k 2>/dev/null; sleep 4; touch done.flag; wait $WATCH
rm -f WallysJourney.exe voxel
ls shots | grep -c png
