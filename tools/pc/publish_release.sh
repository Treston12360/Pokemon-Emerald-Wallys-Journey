#!/bin/sh
# Project Tandem: publish a release from this machine with only a git push (Brennan 2026-11-28 19:39). Pushes a branch
# release/TAG holding the zip, release.json, notes.md and the workflow tools/pc/release/publish-release.yml; GitHub
# Actions makes the release (tag TAG on the commit the zip was built from) and deletes the branch.
#   usage: tools/pc/publish_release.sh TAG ZIP NOTES_FILE     (after make + tools/pc/make_package.sh; run from the repo root)
# The zip's build.txt names its build (the first 12 of a commit): that commit must already be pushed.
set -e
TAG=${1:?tag, e.g. v0.12.1}; ZIP=${2:?the zip}; NOTES=${3:?a notes file}
BUILD=$(unzip -p "$ZIP" '*/build.txt' | head -1 | tr -d '\r\n')
case "$BUILD" in *-dirty|"") echo "the zip's build is '$BUILD' - build from a clean, pushed commit"; exit 1;; esac
TARGET=$(git rev-parse --verify "$BUILD^{commit}")
git branch -r --contains "$TARGET" | grep -q . || { echo "commit $TARGET isn't pushed yet"; exit 1; }
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
printf '{"tag": "%s", "title": "Wally'"'"'s Journey %s", "target": "%s"}\n' "$TAG" "$TAG" "$TARGET" > "$TMP/release.json"
WF=$(git hash-object -w tools/pc/release/publish-release.yml)
WFT=$(printf '100644 blob %s\tpublish-release.yml\n' "$WF" | git mktree)
GHT=$(printf '040000 tree %s\tworkflows\n' "$WFT" | git mktree)
ROOT=$( { printf '040000 tree %s\t.github\n' "$GHT"
          printf '100644 blob %s\t%s\n' "$(git hash-object -w "$ZIP")" "$(basename "$ZIP")"
          printf '100644 blob %s\tnotes.md\n' "$(git hash-object -w "$NOTES")"
          printf '100644 blob %s\trelease.json\n' "$(git hash-object -w "$TMP/release.json")"; } | git mktree)
C=$(printf 'Release %s (build %s) - published by GitHub Actions, then this branch is deleted\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_014PwRDjXGcLJqqHGfgN6Bdc\n' "$TAG" "$BUILD" | git commit-tree "$ROOT")
git push origin "$C:refs/heads/release/$TAG"
echo "pushed release/$TAG ($C) - the release appears in a minute: gh api repos/OWNER/REPO/releases/tags/$TAG"
