#!/bin/bash
# Project Tandem S3 (Brennan 2026-11-28: the game updates itself; new versions come from GitHub Releases through the
# server). Run on the cloud computer by the wallys-update timer (setup-server.sh installs it; every 5 minutes):
# when the repo's latest Release is new, its game zip is fetched; the server is built from the zip's cloud-server
# folder (the same build as the game) and the game the server gives out (WallysJourneyServer_game) is swapped in;
# the server restarts. Games then update themselves from it when they start (src/platform/tandem_update.c).
# Nothing changes if anything goes wrong; the version before stays in WallysJourneyServer_game.old.
#   sudo bash update-from-github.sh        (by hand: check now)
set -u
REPO=${REPO:-Treston12360/Pokemon-Emerald-Wallys-Journey}
DIR=/opt/wallys-server
log() { echo "update-from-github: $*"; }
J=$(curl -fsSL --max-time 30 "https://api.github.com/repos/$REPO/releases/latest") || { log "GitHub didn't answer"; exit 0; }
TAG=$(printf '%s' "$J" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tag_name",""))' 2>/dev/null)
URL=$(printf '%s' "$J" | python3 -c 'import json,sys
a=[x for x in json.load(sys.stdin).get("assets",[]) if x["name"].lower().endswith(".zip")]
print(a[0]["browser_download_url"] if a else "")' 2>/dev/null)
[ -n "$TAG" ] && [ -n "$URL" ] || { log "no release with a zip yet"; exit 0; }
[ "$(cat "$DIR/release.txt" 2>/dev/null)" = "$TAG" ] && exit 0
log "new release $TAG - fetching $URL"
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
curl -fsSL --max-time 1800 -o "$W/game.zip" "$URL" || { log "the download failed"; exit 1; }
unzip -q "$W/game.zip" -d "$W/x" || { log "the zip didn't open"; exit 1; }
EXE=$(find "$W/x" -maxdepth 3 -name WallysJourney.exe | head -1)
[ -n "$EXE" ] || { log "no WallysJourney.exe in the zip"; exit 1; }
G=$(dirname "$EXE")
[ -f "$G/build.txt" ] || { log "no build.txt in the zip (made by tools/pc/make_package.sh)"; exit 1; }
CS="$G/cloud-server"
[ -f "$CS/src/server/tandem_server.c" ] || { log "no cloud-server/src in the zip"; exit 1; }
gcc -O2 -pthread -I"$CS/src/server/linux_sdl" -I"$CS/src" "$CS/src/server/tandem_server.c" "$CS/src/tandem_net.c" \
    -o "$W/WallysJourneyServer-linux" || { log "the server didn't build"; exit 1; }
# this script and its timer as the release has them (so a change to them needs no one at the server): the script for
# the next time, the timer's interval at once (Brennan 2026-11-28 19:46: 5 minutes, was 15)
if [ -f "$CS/update-from-github.sh" ] && ! cmp -s "$CS/update-from-github.sh" /usr/local/bin/wallys-update-from-github; then
    install -m 755 "$CS/update-from-github.sh" /usr/local/bin/wallys-update-from-github
    log "this update script replaced by the release's"
fi
EVERY=$(sed -n 's/^OnUnitActiveSec=//p' "$CS/setup-server.sh" 2>/dev/null | head -1)
if [ -n "$EVERY" ] && [ -f /etc/systemd/system/wallys-update.timer ] \
   && ! grep -q "^OnUnitActiveSec=$EVERY\$" /etc/systemd/system/wallys-update.timer; then
    sed -i "s/^OnUnitActiveSec=.*/OnUnitActiveSec=$EVERY/; s/every [0-9]* minutes/every ${EVERY%min} minutes/" /etc/systemd/system/wallys-update.timer
    systemctl daemon-reload && systemctl restart wallys-update.timer
    log "now looking for new releases every $EVERY"
fi
# (the game it gives out: without the server's own files)
rm -rf "$CS" "$G/WallysJourneyServer.exe"
systemctl stop wallys-server
rm -rf "$DIR/WallysJourneyServer_game.old"
[ -d "$DIR/WallysJourneyServer_game" ] && mv "$DIR/WallysJourneyServer_game" "$DIR/WallysJourneyServer_game.old"
mv "$G" "$DIR/WallysJourneyServer_game"
install -m 755 "$W/WallysJourneyServer-linux" "$DIR/WallysJourneyServer-linux"
echo "$TAG" > "$DIR/release.txt"
chown -R wallys:wallys "$DIR"
systemctl start wallys-server
log "now giving out $TAG (build $(cat "$DIR/WallysJourneyServer_game/build.txt"))"
