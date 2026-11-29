#!/bin/bash
# As run_t6.sh, but with two Linux builds of the game (make -f Makefile.pc MUSL=1 -> wallys-journey) and no Wine or
# window: SDL's dummy video and sound. Pictures: the game's own 240x160 frame ("winshot" in the scripts is turned into
# "shot", .ppm, then made .png here, 3x). For machines with no Wine (2026-11-28: the test machine was replaced).
#   SA=A.txt SB=B.txt SAV=save CFG=cfg [GAME=path] [TO=seconds] [LAG=ms] [NOPACE_B=1] [KEEP_B=1] [EXTRA="VAR=1 .."] [EXTRA_B="VAR=1 .." (B only)] ./run_t6_linux.sh
GAME=${GAME:-$(cd "$(dirname "$0")/../../.." && pwd)/wallys-journey}; TT=${TT:-/tmp/tt}; TO=${TO:-1100}
for p in A B; do rm -rf $TT/$p; mkdir -p $TT/$p/f; cp "$SAV" $TT/$p/WallysJourney.sav
  sed 's/world3d=1/world3d=0/;s/battle3d=1/battle3d=0/;/^tandemKey=/d' "$CFG" > $TT/$p/WallysJourney.cfg; done
sed -E 's/^winshot (.*)\.png/shot \1.ppm/' "$SA" > $TT/A/s.txt
sed -E 's/^winshot (.*)\.png/shot \1.ppm/' "$SB" > $TT/B/s.txt
ENVS="SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy WJPC_SCRIPT=s.txt WJPC_3D=0 WJPC_TEST_NO_BATTLES=1 WJPC_TEST_PACE=1 WJPC_TANDEM_DEBUG=1 WJPC_NO_UPDATE=1 $EXTRA"   # (EXTRA="VAR=1 ...": more test aids for both)
(cd $TT/A && env $ENVS WJPC_TANDEM_HOST=27016 WJPC_TANDEM_NAME=Brennan timeout -s KILL $TO "$GAME" > out.log 2>&1) & HA=$!
sleep 3
JOINPORT=27016; LP=
if [ -n "$LAG" ]; then python3 $(dirname "$0")/../lag/lag_proxy.py 27017 127.0.0.1:27016 $LAG & LP=$!; JOINPORT=27017; sleep 1; fi
ENVS_B="$ENVS $EXTRA_B"; [ -n "$NOPACE_B" ] && ENVS_B="${ENVS/ WJPC_TEST_PACE=1/}"   # (NOPACE_B=1: B as fast as it goes)
(cd $TT/B && env $ENVS_B WJPC_TANDEM_JOIN=127.0.0.1:$JOINPORT WJPC_TANDEM_NAME=Friend timeout -s KILL $TO "$GAME" > out.log 2>&1) & HB=$!
wait $HA; echo "A exit $?"
# (B, still running, is the game left for a look - e.g. gdb -p - when KEEP_B=1; else stopped with A)
if [ -z "$KEEP_B" ]; then sleep 2; for q in $(pgrep -x "$(basename "$GAME")"); do [ "$(readlink /proc/$q/cwd)" = "$TT/B" ] && kill -9 $q; done; wait $HB; echo "B exit $?"; fi
kill $LP 2>/dev/null
for p in A B; do for f in $TT/$p/f/*.ppm; do [ -f "$f" ] || continue; convert "$f" -scale 300% "${f%.ppm}.png" && rm -f "$f"; done
  echo "== $p"; ls $TT/$p/f | tr '\n' ' '; echo; done
