#!/bin/bash
# Project Tandem, online from the menus: the server program (Wine) and two games (A, B) that use the pause menu's
# Online entry - accounts, Host (A) / Join (B) with a code, the host's clock. Scripts: $TT/sA.txt and $TT/sB.txt
# (make_online_scripts.py). The server gives the code AAAAA (WJPC_TANDEM_TEST_CODE) so B's script can type it.
# Usage: TT=/tmp/ol [W3D=0|1] [TO=secs] [ONLY_A=1] tools/tandem/online/run_online.sh
export PATH=/opt/wine-dl/wine-10.0-amd64-wow64/bin:$PATH WINEPREFIX=/home/claude/wjwork/wpfx WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
REPO=$(cd "$(dirname "$0")/../../.." && pwd)
TT=${TT:-/tmp/ol}; W3D=${W3D:-0}; TO=${TO:-900}; PORT=27061
EXE=$TT/WallysJourney.exe; SRV=$TT/WallysJourneyServer.exe
mkdir -p $TT; cp $REPO/WallysJourney.exe $EXE; cp $REPO/WallysJourneyServer.exe $SRV
wineserver -k 2>/dev/null; wineserver -f -p 2>/dev/null & WS=$!; sleep 1
D=:177; Xvfb $D -screen 0 1920x1080x24 +extension GLX -nolisten tcp >/dev/null 2>&1 & XP=$!; sleep 2
rm -rf $TT/S; mkdir -p $TT/S; printf 'port=%s\ninvite=TEST42\nname=Test server\n' $PORT > $TT/S/WallysJourneyServer.cfg
(cd $TT/S && WJPC_TANDEM_TEST_CODE=AAAAA exec wine $SRV > out.log 2>&1) & sleep 4
for p in A B; do rm -rf $TT/$p; mkdir -p $TT/$p/f; ln -s /home/claude/wjwork/cx/voxel $TT/$p/voxel
    cp /home/claude/wjwork/cx/bren9.sav $TT/$p/WallysJourney.sav
    sed "s/world3d=1/world3d=$W3D/" /home/claude/wjwork/cx/bren7.cfg > $TT/$p/WallysJourney.cfg
    printf 'tandemServer=127.0.0.1:%s\n' $PORT >> $TT/$p/WallysJourney.cfg; cp $TT/s$p.txt $TT/$p/s.txt; done
run() { (cd $TT/$1 && env ${TZ_A:+$([ $1 = A ] && echo TZ=$TZ_A)} DISPLAY=$D WJPC_TEST_WINDOW=1 WJPC_TEST_WINDOW_NOBATTLE=1 WJPC_WINDOW=1280x720 WJPC_SCRIPT=s.txt \
    WJPC_3D=$W3D WJPC_TEST_NO_BATTLES=1 WJPC_TEST_PACE=1 WJPC_TANDEM_DEBUG=1 timeout $TO wine $EXE > out.log 2>&1); }
run A & HA=$!
[ -z "$ONLY_A" ] && { sleep 3; run B & HB=$!; }
wait $HA; [ -n "$HB" ] && wait $HB
pkill -f WallysJourneyServer.exe; sleep 1; kill $XP $WS 2>/dev/null; wineserver -k 2>/dev/null
for p in A B; do for f in $TT/$p/f/*.png; do [ -f "$f" ] || continue; case $f in *.p.png) continue;; esac
    ffmpeg -loglevel error -y -f ppm_pipe -i $f ${f%.*}.p.png 2>/dev/null && rm -f $f; done; echo "== $p"; ls $TT/$p/f | tr '\n' ' '; echo; done
