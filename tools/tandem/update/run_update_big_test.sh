#!/bin/bash
# S3 big-folder test (2026-12-11, v0.12.15): a game whose updater takes at most 4,096 files (as every game up to v0.12.14)
# updates from a Linux server giving out a whole packaged game folder; then starts again and must find itself up to date.
#   OLDEXE=old.exe PKG=build/packages/NAME SRV=WallysJourneyServer-linux tools/tandem/update/run_update_big_test.sh
# OLDEXE: build one with MAX_FILES 4096 in src/platform/tandem_update.c (copy the exe, put the line back). Needs Wine, Xvfb.
# Shows: the files the game got against the folder, the packs compared, the exe compared, both starts' [update] lines.
export PATH=/opt/wine-dl/wine-10.0-amd64-wow64/bin:$PATH WINEPREFIX=/home/claude/wjwork/wpfx WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
T=${TT:-/tmp/up15}; PORT=${PORTX:-27071}; REPO=${REPO:-$(pwd)}; PKG=${PKG:?a packaged game folder}
pkill -f WallysJourneyServer-linux; rm -rf $T; mkdir -p $T/S $T/P
cp -r $PKG $T/S/WallysJourneyServer_game
cp ${OLDEXE:?a game capped at 4096 files} $T/P/WallysJourney.exe; printf 'old readme\n' > $T/P/README.txt
printf 'tandemServer=127.0.0.1:%s\n' $PORT >> $T/P/WallysJourney.cfg
cp -r $REPO/pc_data/voxel $T/P/voxel
printf 'port=%s\ninvite=TEST42\nname=Update test\n' $PORT > $T/S/WallysJourneyServer.cfg
(cd $T/S && exec ${SRV:-$REPO/WallysJourneyServer-linux} > out.log 2>&1) & sleep 3
D=:171; Xvfb $D -screen 0 1920x1080x24 +extension GLX -nolisten tcp >/dev/null 2>&1 & XP=$!; sleep 2
printf 'wait 400\nwinshot f.png\nwait 30\nquit\n' > $T/P/s.txt
(cd $T/P && DISPLAY=$D WJPC_TEST_WINDOW=1 WJPC_WINDOW=1280x720 WJPC_SCRIPT=s.txt WJPC_TEST_PACE=1 timeout 400 wine WallysJourney.exe > out.log 2>&1)
sleep 40   # (the restarted game runs on its own)
pkill -f "WallysJourney.exe"; sleep 2
# second start: should find itself up to date
(cd $T/P && DISPLAY=$D WJPC_TEST_WINDOW=1 WJPC_WINDOW=1280x720 WJPC_SCRIPT=s.txt WJPC_TEST_PACE=1 timeout 200 wine WallysJourney.exe > out2.log 2>&1)
pkill -f "WallysJourney.exe"; kill $XP; pkill -f WallysJourneyServer-linux
echo "--- game folder:"; find $T/P -type f | wc -l; ls $T/P/prism/gen5 | head -3; ls $T/P/prism/gen5 | wc -l; ls $T/P/prism/cries | wc -l
diff <(cd $PKG && find . -type f ! -name build.txt | sort) <(cd $T/P && find . -type f | sort) | head
cmp $PKG/WallysJourney.exe $T/P/WallysJourney.exe && echo "exe = new"
for f in $PKG/prism/gen5/*.pak; do cmp -s $f $T/P/prism/gen5/$(basename $f) || echo "DIFF $f"; done
echo "--- first start:"; grep -a -i "update\|version\|server" $T/P/out.log | head -8
echo "--- second start:"; grep -a -i "update\|version\|newest" $T/P/out2.log | head -5
echo "--- server:"; grep -a "newest\|WARNING" $T/S/WallysJourneyServer.log $T/S/out.log 2>/dev/null | head
