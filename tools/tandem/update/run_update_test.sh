#!/bin/bash
# Usage (repo root, after make -f Makefile.pc WIN=1 and make -f Makefile.pc WallysJourneyServer-linux):
#   tools/tandem/update/run_update_test.sh            - README changed + a new file: fetched, old kept in old-version
#   NEWEXE=other.exe tools/tandem/update/run_update_test.sh - the running exe replaced (WallysJourney.old.exe)
# Needs Wine and Xvfb, the test save and settings in /home/claude/wjwork/cx (tools/tandem/t5/README.md).
# S3 test: Linux server with a "newest game" folder; one Windows game (Wine) starts, updates, starts again.
export PATH=/opt/wine-dl/wine-10.0-amd64-wow64/bin:$PATH WINEPREFIX=/home/claude/wjwork/wpfx WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
T=${TT:-/tmp/up}; PORT=27071; REPO=${REPO:-$(pwd)}
pkill -f srv-linux; rm -rf $T/S $T/P; mkdir -p $T/S/WallysJourneyServer_game/voxel $T/P
cp $REPO/WallysJourney.exe $T/P/; printf 'old readme\n' > $T/P/README.txt
cp /home/claude/wjwork/cx/bren9.sav $T/P/WallysJourney.sav; sed "s/world3d=1/world3d=0/" /home/claude/wjwork/cx/bren7.cfg > $T/P/WallysJourney.cfg
printf 'tandemServer=127.0.0.1:%s\n' $PORT >> $T/P/WallysJourney.cfg
ln -s /home/claude/wjwork/cx/voxel $T/P/voxel
# the newest game: ${NEWEXE:-the same exe}, a new README, a new file in a folder
cp ${NEWEXE:-$REPO/WallysJourney.exe} $T/S/WallysJourneyServer_game/WallysJourney.exe
printf 'new readme\n' > $T/S/WallysJourneyServer_game/README.txt
mkdir -p $T/S/WallysJourneyServer_game/music; printf 'music readme\n' > $T/S/WallysJourneyServer_game/music/README.txt
echo test-new-build > $T/S/WallysJourneyServer_game/build.txt
printf 'port=%s\ninvite=TEST42\nname=Update test\n' $PORT > $T/S/WallysJourneyServer.cfg
(cd $T/S && exec ${SRV:-$REPO/WallysJourneyServer-linux} > out.log 2>&1) & sleep 1
D=:171; Xvfb $D -screen 0 1920x1080x24 +extension GLX -nolisten tcp >/dev/null 2>&1 & XP=$!; sleep 2
printf 'wait 400\nwinshot f.png\nwait 30\nquit\n' > $T/P/s.txt
(cd $T/P && DISPLAY=$D WJPC_TEST_WINDOW=1 WJPC_WINDOW=1280x720 WJPC_SCRIPT=s.txt WJPC_TEST_PACE=1 timeout 300 wine WallysJourney.exe > out.log 2>&1)
sleep 20   # (the restarted game runs on its own)
pkill -f "WallysJourney.exe"; kill $XP; pkill -f srv-linux
ls -la $T/P $T/P/old-version 2>/dev/null; cat $T/P/README.txt; cat $T/P/music/README.txt; grep -a "update" $T/P/out.log | head; grep -a "newest\|update" $T/S/WallysJourneyServer.log | head
