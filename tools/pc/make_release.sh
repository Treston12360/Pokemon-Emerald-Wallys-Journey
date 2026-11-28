#!/bin/sh
# Project Tandem S3 (Brennan 2026-11-28: "(b) The server downloads it from GitHub. That means a 'Release' gets made on
# Treston's repo for each new version."): build the whole game folder (with the cloud server's source) and publish it
# as a GitHub Release. The cloud server picks it up within 15 minutes (tools/tandem/cloud/update-from-github.sh) and
# every game updates itself from the server when it starts (src/platform/tandem_update.c).
#   usage: tools/pc/make_release.sh TAG ["notes"]     e.g. tools/pc/make_release.sh v2026.11.28 "Online menu"
# Needs: the Windows build tools (docs/PROJECT_PC_PORT.md), gcc for the Linux server, and gh signed in to GitHub with
# permission to make releases on the repo.
set -e
TAG=${1:?a tag, e.g. v2026.11.28}
NOTES=${2:-"Wally's Journey $TAG"}
make -f Makefile.pc WIN=1 LLVM_MINGW=1 SDL_DIR=${SDL_DIR:-/opt/xtc/i686-mingw}
make -f Makefile.pc WallysJourneyServer-linux
tools/pc/make_package.sh "WallysJourney-$TAG"
gh release create "$TAG" "build/packages/WallysJourney-$TAG.zip" --title "Wally's Journey $TAG" --notes "$NOTES"
