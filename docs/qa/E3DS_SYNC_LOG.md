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

## 2026-12-30 - first two tries stopped; our patch ported (nothing in the game changed)
- 1st try: STOPPED, our generator patch no longer applied (exit 2). The one conflict: their submarine (b21d184) and our
  Battle Frontier flowerbeds (Change 13) were both added at the end of voxel_building_specs.py. Both kept, theirs
  first. (Also: the sync's clone is --filter=blob:none, so `git apply --3way` lacked the patch's base blobs and fell
  back to a plain apply; fetching them with `git cat-file -p BLOB` let the 3-way merge run.)
- 2nd try: STOPPED (exit 3), not a failed check: the generator crashed (StopIteration in LayoutArt) on their new
  spec for LAYOUT_ABANDONED_SHIP_FLOODED_HOLD, a map of their own (their pokeemerald patch 0099, the Old Sea Map)
  that our game does not have. Fixed in our patch: at the end of voxel_building_specs.py, specs whose layout is not
  in our layouts.json are left out (_WJ_DROPPED: only abandoned_ship_flooded_hold). No check loosened.
- 3rd try: every model passed --verify (exit 0); the 19 maps below are offered. The "ours" pictures are drawn from
  3410f9312f with the patch as it was before this port (the ported one no longer applies there).

## 2026-12-30 - Emerald 3DS 3410f9312f..8d93486520
- their commits: 56 (17 touch the 3D generator)
- changed upstream, offered to Brennan (ours | theirs; nothing in the game changed): 51 LAYOUT_UNDERWATER_ROUTE126, 109 LAYOUT_SOOTOPOLIS_CITY_GYM_1F, 110 LAYOUT_SOOTOPOLIS_CITY_GYM_B1F, 127 LAYOUT_METEOR_FALLS_B1F_1R, 146 LAYOUT_UNDERWATER_SEAFLOOR_CAVERN, 162 LAYOUT_CAVE_OF_ORIGIN_B1F, 166 LAYOUT_SHOAL_CAVE_LOW_TIDE_STAIRS_ROOM, 167 LAYOUT_SHOAL_CAVE_LOW_TIDE_LOWER_ROOM, 285 LAYOUT_VICTORY_ROAD_B1F, 286 LAYOUT_VICTORY_ROAD_B2F, 312 LAYOUT_CAVE_OF_ORIGIN_UNUSED_B4F_LAVA, 321 LAYOUT_SKY_PILLAR_OUTSIDE, 328 LAYOUT_SHOAL_CAVE_LOW_TIDE_ICE_ROOM, 331 LAYOUT_SKY_PILLAR_TOP, 400 LAYOUT_ARTISAN_CAVE_B1F, 425 LAYOUT_NAVEL_ROCK_LADDER_ROOM1, 427 LAYOUT_NAVEL_ROCK_B1F, 428 LAYOUT_NAVEL_ROCK_FORK, 438 LAYOUT_SKY_PILLAR_TOP_CLEAN

```
9e766de Merge pull request #356 from luksgrin/voxel/underwater-terrain
8f74d40 Merge pull request #350 from luksgrin/voxel/sootopolis-gym
8e4d3af Merge pull request #344 from luksgrin/voxel/cave-of-origin-ladder
5537c2b Merge pull request #348 from luksgrin/voxel/underwater-models
40bb269 Voxel: a model for the rock lying on the sea floor's plateaus
153b962 Voxel: leave Route 105's sea floor flat, by a list in relief_fixes.json
1d0ef09 Voxel: count the sea floor's levels from the pieces its tiles draw
cb64f0d Voxel: Sootopolis gym's walls lean with its tiers; the sides' bands
463baf7 Voxel: a room's piece can lean with the relief
86e3f45 Voxel: stand the caves' ladders against their face
a5772d2 Voxel: the Sky Pillar top's stairs stand as steps
ff1de92 voxel_engine_view: the belt past the map's edges (--belt)
7a064b7 Voxel: relief for the sea floor the player dives to
c0e6c58 Voxel: the Sky Pillar's top, its rubble and its first-visit twin
285078a Voxel: the Sky Pillar's door follows the game, shut or open
27e604f voxel_engine_view: the belt past the map's edges (--belt)
b21d184 Model Team Aqua's submarine; stand the Flooded Hold's wall
```

Review page for Brennan: "Project QA - Change 15 - Emerald 3DS models" (https://claude.ai/artifact/U1bGU3zRhgANYutGRjnxaP;
named 15 because "Change 14" is already his request of 2026-12-29). Picks go in its db collection "picks".
Notes on the offer: layouts 162, 166, 167, 285, 286, 312, 321, 328, 400: the game's buildings.bin records already
differed from the generator's last-synced output before this run (unchanged since at least 2026-12-16; cause not
found), so the "ours" picture is not exactly the game, and "--apply" replaces the game's models there. 51, 127, 146,
331, 425, 427, 428, 438: the game has no models there yet. 321, 400, 428: ours and theirs draw pixel for pixel the
same in the --town view.

Brennan 2026-12-30, on the Change 15 page: "The ours and theirs pictures look exactly the same. I feel like this is
incorrect." What was found: the pairs differ by 0-7% of pixels (Sky Pillar top 7%, Sootopolis Gym 1F 3%, most under
1%, 321/400/428 none), because the sync's "ours" is NOT the game: both pictures are Emerald 3DS's generator (+ our
patch) on our maps, at the synced head and at the new head, drawn by its --town preview (building models on flat
ground). The game's own edits (Change 13/14 fixes, Blender furniture, relief splices) and all terrain are in neither;
relief.bin is not synced at all, and most of their 2026-12-20..29 work was terrain (relief_fixes.json +669 lines,
gen_voxel_relief.py, voxel_terraces.py). The page's "Ours (in the game now)" label was wrong; relabelled
"Before/After: their generator" with a correction note, and picks put on hold. Rendering our pc_data/voxel with
their voxel_engine_view.py does not give the game either (walls missing as magenta: our files and renderer have
moved on from theirs). A true comparison needs the game itself run both ways (tools/qa/run3d.sh, QA_VOXEL).

## 2026-12-31 - Emerald 3DS 8d93486520..41f03dbebe
- their commits: 2 (1 touch the 3D generator)
- changed upstream, offered to Brennan (ours | theirs; nothing in the game changed): none

```
57b7176 Sync from private development (2026-12-30)
```

## 2027-01-01 - Emerald 3DS 41f03dbebe..73cd0388a9
- their commits: 80 (10 touch the 3D generator)
- changed upstream, offered to Brennan (ours | theirs; nothing in the game changed): none

```
6be9d6c Sync from private development (2027-01-01)
e4a3040 Sync from private development (2027-01-01)
b534c98 Sync from private development (2026-12-31)
716e067 Merge pull request #372 from mkrieger95/chore/ci-refinements
aee1b42 Clarify interpretation of CI profiling across shared runners
20d5ae1 Optimize room spec expansion and furniture matching
a128159 Parallelize independent voxel model and terrain assembly
8b17afd Clarify interpretation of overlapping CI profiler timings
f946e97 Optimize deterministic voxel model preparation and terrain scans
e976d8a Expose detailed CI profiles and reuse voxel proof masks
```
Note on this run (scheduled task, 2027-01-01): the first try stopped (exit 2): their commits a128159/20d5ae1 moved
the body of build_models' per-spec loop into a new function `_build_model_spec(spec, layouts)`, so our patch's
hunk (the try/except IndexError around `layout.building_art` that skips FireRed/RS layouts their reader can't
compose) no longer matched. Ported by hand: the same try/except now sits in `_build_model_spec`, with `return models`
(the empty list) in place of the loop's `continue`. The merge base blob 018a398 had to be fetched first
(`git cat-file -p 018a3983905f46300299d2c9ec1463e0aa55317b` in ~/e3ds-sync/emerald-3ds) for `git apply --3way`.
The rerun then built every model with `--verify` and passed; nothing changed in the game and nothing was offered.
The committed wj_dev_2026-12-13.patch is the ported one. Change 15's offer (19 layouts) is unchanged: no picks yet.
