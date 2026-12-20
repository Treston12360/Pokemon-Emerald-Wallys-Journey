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

## 2026-12-20 - a12f183570154c0e48db99839bec311075ca9a8e..3410f9312fe57c31ab19fa50d80a9c114f85a17e: STOPPED, a model failed its check against its drawing
Nothing was changed. The generator's report is in the run's output.

Cause found the same day, on our side (their 20 commits touch no file of the 3D generator):
- our patch's Change 13 pieces (4a6a186b0, 9253086c6; 2026-12-15/16) had never been through the checks: Rustboro's two
  houses (desk, sofa, cabinets running through the wall, and stood again in other rooms), the Abandoned Ship's hidden
  floor chairs, and the six Battle Frontier flowerbeds (rounded corners, drawn at 45 degrees);
- fixed in the patch, no check loosened: every model passes (0 px off in those rooms, 0 lint failures);
- built from a12f183570 and from 3410f9312f with the fixed patch, buildings.bin is byte for byte the same: Emerald 3DS
  changed no model;
- the game's models (pc_data/voxel/buildings.bin) were not touched.

## 2026-12-20 - Emerald 3DS a12f183570..3410f9312f
- their commits: 20 (0 touch the 3D generator)
- changed upstream, offered to Brennan (ours | theirs; nothing in the game changed): none
