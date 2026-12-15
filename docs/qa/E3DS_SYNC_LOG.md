# Emerald 3DS sync log

Each run of tools/voxel3ds/e3ds_sync.py (daily scheduled task).

## 2026-12-13 - Emerald 3DS 9157075c37..8667c92ee2
- their commits: 24 (0 touch the 3D generator)
- models updated in the game: none
- changed upstream but held for a look (we edited them by hand): none

## 2026-12-15 - 8667c92ee254b0e193171986e0a61695e2ebd4d4..a12f183570154c0e48db99839bec311075ca9a8e: STOPPED, our generator patch no longer applies
Their new commits:
```
a12f183 2026-12-14 Tests: check the encounter tables without docs/ in the bootstrap tree
10d76f8 2026-12-14 Locales: fix the French, German and Japanese release builds
```

Cause found the same day, both on our side (Emerald 3DS's 2 commits touch only tests and translations):
- our patch file had picked up 460 deletions of Emerald 3DS's own tools/ files (since 32c9726f7); stripped back to our
  six 3ds_port/scripts files, unchanged, and it applies cleanly;
- the build then stopped on Route 110 (exit 3): a fresh checkout has no tiles.4bpp / .gbapal, and the generator takes
  a missing one for an empty drawing. e3ds_sync.py now makes them, and sets WJ_PAGE_ROWS=1024 for our Frontier curbs.

## 2026-12-15 - Emerald 3DS 8667c92ee2..a12f183570 (run again after the fix)
- their commits: 2 (0 touch the 3D generator)
- every model passed its check; buildings.bin built from their old and new versions with our patch is byte for byte the same
- changed upstream, offered to Brennan: none; nothing in the game changed
- fingerprints recorded afresh: 9 layouts (188 190 191 193 194 265 279 310 345 - ship chairs, Battle Frontier curbs)
  differed from the 2026-12-13 record through our own patch changes of 2026-12-14, not theirs
