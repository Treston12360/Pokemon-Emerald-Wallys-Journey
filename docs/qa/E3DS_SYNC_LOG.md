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

## 2027-01-02 - Emerald 3DS 73cd0388a9..add620fa98
- their commits: 29 (3 touch the 3D generator)
- changed upstream, offered to Brennan (ours | theirs; nothing in the game changed): 1 LAYOUT_PETALBURG_CITY, 2 LAYOUT_SLATEPORT_CITY (we edited it by hand: Slateport: harbour curbs raised 3x (raise_models.py)), 3 LAYOUT_MAUVILLE_CITY, 4 LAYOUT_RUSTBORO_CITY, 5 LAYOUT_FORTREE_CITY, 6 LAYOUT_LILYCOVE_CITY, 7 LAYOUT_MOSSDEEP_CITY, 8 LAYOUT_SOOTOPOLIS_CITY, 9 LAYOUT_EVER_GRANDE_CITY, 11 LAYOUT_OLDALE_TOWN, 12 LAYOUT_DEWFORD_TOWN, 13 LAYOUT_LAVARIDGE_TOWN, 14 LAYOUT_FALLARBOR_TOWN, 15 LAYOUT_VERDANTURF_TOWN, 16 LAYOUT_PACIFIDLOG_TOWN, 26 LAYOUT_ROUTE110, 27 LAYOUT_ROUTE111 (we edited it by hand: Route 110: the shared curb models raised 3x; Trainer Hill door), 28 LAYOUT_ROUTE112, 54 LAYOUT_LITTLEROOT_TOWN_BRENDANS_HOUSE_1F, 55 LAYOUT_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F, 56 LAYOUT_LITTLEROOT_TOWN_MAYS_HOUSE_1F, 57 LAYOUT_LITTLEROOT_TOWN_MAYS_HOUSE_2F, 58 LAYOUT_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB, 59 LAYOUT_HOUSE1, 60 LAYOUT_HOUSE2, 61 LAYOUT_POKEMON_CENTER_1F, 62 LAYOUT_POKEMON_CENTER_2F, 63 LAYOUT_MART, 64 LAYOUT_HOUSE3, 65 LAYOUT_DEWFORD_TOWN_GYM, 66 LAYOUT_DEWFORD_TOWN_HALL, 67 LAYOUT_HOUSE4, 68 LAYOUT_LAVARIDGE_TOWN_HERB_SHOP, 69 LAYOUT_LAVARIDGE_TOWN_GYM_1F, 70 LAYOUT_LAVARIDGE_TOWN_GYM_B1F, 71 LAYOUT_LAVARIDGE_TOWN_POKEMON_CENTER_1F, 72 LAYOUT_FALLARBOR_TOWN_LEFTOVER_RSCONTEST_LOBBY, 73 LAYOUT_FALLARBOR_TOWN_LEFTOVER_RSCONTEST_HALL, 74 LAYOUT_LILYCOVE_CITY_HOUSE2, 76 LAYOUT_VERDANTURF_TOWN_WANDAS_HOUSE, 77 LAYOUT_PACIFIDLOG_TOWN_HOUSE1, 78 LAYOUT_PACIFIDLOG_TOWN_HOUSE2, 79 LAYOUT_PETALBURG_CITY_GYM, 80 LAYOUT_HOUSE_WITH_BED, 81 LAYOUT_SLATEPORT_CITY_STERNS_SHIPYARD_1F, 82 LAYOUT_SLATEPORT_CITY_STERNS_SHIPYARD_2F, 85 LAYOUT_SLATEPORT_CITY_POKEMON_FAN_CLUB, 88 LAYOUT_HARBOR, 89 LAYOUT_MAUVILLE_CITY_GYM, 90 LAYOUT_MAUVILLE_CITY_BIKE_SHOP, 91 LAYOUT_MAUVILLE_CITY_GAME_CORNER (we edited it by hand: Game Corner prize machines), 92 LAYOUT_RUSTBORO_CITY_DEVON_CORP_1F, 93 LAYOUT_RUSTBORO_CITY_DEVON_CORP_2F, 94 LAYOUT_RUSTBORO_CITY_GYM, 95 LAYOUT_RUSTBORO_CITY_POKEMON_SCHOOL, 96 LAYOUT_RUSTBORO_CITY_HOUSE, 97 LAYOUT_RUSTBORO_CITY_HOUSE1, 98 LAYOUT_RUSTBORO_CITY_CUTTERS_HOUSE, 99 LAYOUT_FORTREE_CITY_HOUSE1, 100 LAYOUT_FORTREE_CITY_GYM, 101 LAYOUT_FORTREE_CITY_HOUSE2, 102 LAYOUT_ROUTE104_MR_BRINEYS_HOUSE, 103 LAYOUT_LILYCOVE_CITY_LILYCOVE_MUSEUM_1F, 104 LAYOUT_LILYCOVE_CITY_LILYCOVE_MUSEUM_2F, 105 LAYOUT_LILYCOVE_CITY_CONTEST_LOBBY, 106 LAYOUT_LILYCOVE_CITY_CONTEST_HALL, 107 LAYOUT_LILYCOVE_CITY_POKEMON_TRAINER_FAN_CLUB, 108 LAYOUT_MOSSDEEP_CITY_GYM (we edited it by hand: Tate & Liza's gym: 4 hand-added decks), 109 LAYOUT_SOOTOPOLIS_CITY_GYM_1F, 111 LAYOUT_EVER_GRANDE_CITY_SIDNEYS_ROOM, 112 LAYOUT_EVER_GRANDE_CITY_PHOEBES_ROOM, 113 LAYOUT_EVER_GRANDE_CITY_GLACIAS_ROOM, 114 LAYOUT_EVER_GRANDE_CITY_DRAKES_ROOM, 116 LAYOUT_EVER_GRANDE_CITY_SHORT_HALL, 117 LAYOUT_ROUTE104_PRETTY_PETAL_FLOWER_SHOP, 118 LAYOUT_CABLE_CAR_STATION, 119 LAYOUT_ROUTE114_FOSSIL_MANIACS_HOUSE, 121 LAYOUT_ROUTE114_LANETTES_HOUSE, 122 LAYOUT_ROUTE116_TUNNELERS_REST_HOUSE, 123 LAYOUT_ROUTE117_POKEMON_DAY_CARE, 124 LAYOUT_ROUTE121_SAFARI_ZONE_ENTRANCE, 127 LAYOUT_METEOR_FALLS_B1F_1R, 136 LAYOUT_MT_CHIMNEY, 143 LAYOUT_AQUA_HIDEOUT_1F, 144 LAYOUT_AQUA_HIDEOUT_B1F, 145 LAYOUT_AQUA_HIDEOUT_B2F, 162 LAYOUT_CAVE_OF_ORIGIN_B1F, 166 LAYOUT_SHOAL_CAVE_LOW_TIDE_STAIRS_ROOM, 167 LAYOUT_SHOAL_CAVE_LOW_TIDE_LOWER_ROOM, 186 LAYOUT_ABANDONED_SHIP_DECK, 187 LAYOUT_ABANDONED_SHIP_CORRIDORS_1F, 188 LAYOUT_ABANDONED_SHIP_ROOMS_1F, 189 LAYOUT_ABANDONED_SHIP_CORRIDORS_B1F, 190 LAYOUT_ABANDONED_SHIP_ROOMS_B1F, 191 LAYOUT_ABANDONED_SHIP_ROOMS2_B1F, 193 LAYOUT_ABANDONED_SHIP_ROOM_B1F, 194 LAYOUT_ABANDONED_SHIP_ROOMS2_1F, 195 LAYOUT_ABANDONED_SHIP_CAPTAINS_OFFICE, 221 LAYOUT_BATTLE_COLOSSEUM_2P, 222 LAYOUT_TRADE_CENTER, 223 LAYOUT_RECORD_CORNER, 224 LAYOUT_BATTLE_COLOSSEUM_4P, 225 LAYOUT_CONTEST_HALL, 232 LAYOUT_CONTEST_HALL_BEAUTY, 233 LAYOUT_CONTEST_HALL_TOUGH, 234 LAYOUT_CONTEST_HALL_COOL, 235 LAYOUT_CONTEST_HALL_SMART, 236 LAYOUT_CONTEST_HALL_CUTE, 237 LAYOUT_INSIDE_OF_TRUCK, 243 LAYOUT_ROUTE109_SEASHORE_HOUSE, 244 LAYOUT_ROUTE110_TRICK_HOUSE_ENTRANCE, 245 LAYOUT_ROUTE110_TRICK_HOUSE_END, 246 LAYOUT_ROUTE110_TRICK_HOUSE_CORRIDOR, 247 LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE1, 248 LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE2, 249 LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE3, 250 LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE4, 251 LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE5, 252 LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE6, 253 LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE7, 254 LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE8, 256 LAYOUT_ROUTE110_SEASIDE_CYCLING_ROAD_ENTRANCE, 257 LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_1F, 258 LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_2F, 259 LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_3F, 260 LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_4F, 261 LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_5F, 262 LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_ROOFTOP, 264 LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_LOBBY, 265 LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST (we edited it by hand: Battle Frontier West: curbs set to 5 px (lower_frontier_curbs.py)), 266 LAYOUT_BATTLE_ELEVATOR, 267 LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_CORRIDOR, 268 LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_BATTLE_ROOM, 269 LAYOUT_RUSTBORO_CITY_DEVON_CORP_3F, 270 LAYOUT_EVER_GRANDE_CITY_POKEMON_LEAGUE_1F, 271 LAYOUT_ROUTE119_WEATHER_INSTITUTE_1F, 272 LAYOUT_ROUTE119_WEATHER_INSTITUTE_2F, 273 LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_ELEVATOR, 275 LAYOUT_MOSSDEEP_CITY_SPACE_CENTER_1F, 276 LAYOUT_MOSSDEEP_CITY_SPACE_CENTER_2F, 277 LAYOUT_SS_TIDAL_CORRIDOR, 278 LAYOUT_SS_TIDAL_LOWER_DECK, 279 LAYOUT_SS_TIDAL_ROOMS, 285 LAYOUT_VICTORY_ROAD_B1F, 286 LAYOUT_VICTORY_ROAD_B2F, 289 LAYOUT_ABANDONED_SHIP_HIDDEN_FLOOR_CORRIDORS, 294 LAYOUT_RUSTBORO_CITY_FLAT2_1F, 295 LAYOUT_RUSTBORO_CITY_FLAT2_2F, 296 LAYOUT_RUSTBORO_CITY_FLAT2_3F, 297 LAYOUT_SOOTOPOLIS_CITY_LOTAD_AND_SEEDOT_HOUSE, 298 LAYOUT_EVER_GRANDE_CITY_HALL_OF_FAME, 299 LAYOUT_LILYCOVE_CITY_COVE_LILY_MOTEL_1F, 300 LAYOUT_LILYCOVE_CITY_COVE_LILY_MOTEL_2F, 301 LAYOUT_ROUTE124_DIVING_TREASURE_HUNTERS_HOUSE, 305 LAYOUT_MOSSDEEP_CITY_GAME_CORNER_1F, 306 LAYOUT_MOSSDEEP_CITY_GAME_CORNER_B1F, 307 LAYOUT_SOOTOPOLIS_CITY_HOUSE1, 308 LAYOUT_SOOTOPOLIS_CITY_HOUSE2, 309 LAYOUT_SOOTOPOLIS_CITY_HOUSE3, 310 LAYOUT_ABANDONED_SHIP_HIDDEN_FLOOR_ROOMS, 312 LAYOUT_CAVE_OF_ORIGIN_UNUSED_B4F_LAVA, 313 LAYOUT_RUSTBORO_CITY_FLAT1_1F, 314 LAYOUT_RUSTBORO_CITY_FLAT1_2F, 315 LAYOUT_EVER_GRANDE_CITY_HALL4, 316 LAYOUT_AQUA_HIDEOUT_UNUSED_RUBY_MAP1, 317 LAYOUT_AQUA_HIDEOUT_UNUSED_RUBY_MAP2, 318 LAYOUT_AQUA_HIDEOUT_UNUSED_RUBY_MAP3, 321 LAYOUT_SKY_PILLAR_OUTSIDE, 322 LAYOUT_SKY_PILLAR_1F, 323 LAYOUT_SKY_PILLAR_2F, 324 LAYOUT_SKY_PILLAR_3F, 325 LAYOUT_SKY_PILLAR_4F, 327 LAYOUT_MOSSDEEP_CITY_STEVENS_HOUSE, 328 LAYOUT_SHOAL_CAVE_LOW_TIDE_ICE_ROOM, 329 LAYOUT_SAFARI_ZONE_REST_HOUSE, 330 LAYOUT_SKY_PILLAR_5F, 331 LAYOUT_SKY_PILLAR_TOP, 332 LAYOUT_BATTLE_FRONTIER_BATTLE_DOME_LOBBY, 333 LAYOUT_BATTLE_FRONTIER_BATTLE_DOME_CORRIDOR, 334 LAYOUT_BATTLE_FRONTIER_BATTLE_DOME_PRE_BATTLE_ROOM, 336 LAYOUT_MAGMA_HIDEOUT_1F, 337 LAYOUT_MAGMA_HIDEOUT_2F_1R, 338 LAYOUT_MAGMA_HIDEOUT_2F_2R, 339 LAYOUT_MAGMA_HIDEOUT_3F_1R, 340 LAYOUT_MAGMA_HIDEOUT_3F_2R, 341 LAYOUT_MAGMA_HIDEOUT_4F, 342 LAYOUT_BATTLE_FRONTIER_BATTLE_PALACE_LOBBY, 343 LAYOUT_BATTLE_FRONTIER_BATTLE_PALACE_CORRIDOR, 344 LAYOUT_BATTLE_FRONTIER_BATTLE_PALACE_BATTLE_ROOM, 345 LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST (we edited it by hand: Battle Frontier East: own curbs (frontier_curb_east_own) set to 5 px (lower_frontier_curbs.py)), 346 LAYOUT_BATTLE_FRONTIER_BATTLE_FACTORY_LOBBY, 347 LAYOUT_BATTLE_FRONTIER_BATTLE_FACTORY_PRE_BATTLE_ROOM, 348 LAYOUT_BATTLE_FRONTIER_BATTLE_FACTORY_BATTLE_ROOM, 349 LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_LOBBY, 350 LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_CORRIDOR, 351 LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_THREE_PATH_ROOM, 352 LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_ROOM_NORMAL, 353 LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_ROOM_FINAL, 354 LAYOUT_BATTLE_FRONTIER_BATTLE_ARENA_LOBBY, 355 LAYOUT_BATTLE_FRONTIER_BATTLE_ARENA_CORRIDOR, 356 LAYOUT_BATTLE_FRONTIER_BATTLE_ARENA_BATTLE_ROOM, 357 LAYOUT_SOOTOPOLIS_CITY_LEGENDS_BATTLE, 358 LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_ROOM_WILD_MONS, 360 LAYOUT_BATTLE_FRONTIER_BATTLE_PYRAMID_LOBBY, 380 LAYOUT_MAGMA_HIDEOUT_2F_3R, 384 LAYOUT_BATTLE_TENT_LOBBY, 385 LAYOUT_BATTLE_TENT_CORRIDOR, 386 LAYOUT_BATTLE_TENT_BATTLE_ROOM, 387 LAYOUT_VERDANTURF_TOWN_BATTLE_TENT_BATTLE_ROOM, 390 LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_MULTI_PARTNER_ROOM, 391 LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_MULTI_CORRIDOR, 392 LAYOUT_ROUTE111_NO_MIRAGE_TOWER (we edited it by hand: Route 111 (no Mirage Tower): Trainer Hill door; fence corner patch cleared (clear_patch_bark.py)), 393 LAYOUT_UNION_ROOM, 397 LAYOUT_BATTLE_FRONTIER_LOUNGE1, 398 LAYOUT_BATTLE_FRONTIER_EXCHANGE_SERVICE_CORNER, 399 LAYOUT_BATTLE_FRONTIER_RECEPTION_GATE, 400 LAYOUT_ARTISAN_CAVE_B1F, 414 LAYOUT_TRAINER_HILL_ENTRANCE (we edited it by hand: Trainer Hill lobby), 425 LAYOUT_NAVEL_ROCK_LADDER_ROOM1, 427 LAYOUT_NAVEL_ROCK_B1F, 428 LAYOUT_NAVEL_ROCK_FORK, 429 LAYOUT_BATTLE_FRONTIER_LOUNGE2, 430 LAYOUT_BATTLE_FRONTIER_SCOTTS_HOUSE, 432 LAYOUT_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB_WITH_TABLE, 433 LAYOUT_SKY_PILLAR_1F_CLEAN, 434 LAYOUT_SKY_PILLAR_2F_CLEAN, 435 LAYOUT_SKY_PILLAR_3F_CLEAN, 436 LAYOUT_SKY_PILLAR_4F_CLEAN, 437 LAYOUT_SKY_PILLAR_5F_CLEAN, 438 LAYOUT_SKY_PILLAR_TOP_CLEAN, 439 LAYOUT_SOOTOPOLIS_CITY_MYSTERY_EVENTS_HOUSE_1F, 440 LAYOUT_SOOTOPOLIS_CITY_MYSTERY_EVENTS_HOUSE_B1F, 441 LAYOUT_SOOTOPOLIS_CITY_MYSTERY_EVENTS_HOUSE_1F_STAIRS_UNBLOCKED, 449 LAYOUT_POKEMON_CENTER_2F_FRLG, 470 LAYOUT_TRADE_CENTER_FRLG, 471 LAYOUT_RECORD_CORNER_FRLG, 720 LAYOUT_ONE_ISLAND_POKEMON_CENTER_2F
- layouts with no models upstream any more (left as they are): 110

```
f2ccbf0 Sync from private development (2027-01-02)
a2f090c Sync from private development (2027-01-02)
a024a88 Sync from private development (2027-01-02)
```
Note on this run (scheduled task, 2027-01-02): the first two tries stopped, nothing in the game changed.
- 1st try: STOPPED, our patch no longer applied (exit 2). The one conflict: their PLAIN_WALLS/plain_walls() (f2ccbf0)
  and our Frontier flowerbeds + _WJ_DROPPED were both added at the end of voxel_building_specs.py. Both kept, theirs
  first (base blobs fetched with `git cat-file -p` first so `git apply --3way` could merge).
- 2nd try: STOPPED, a model failed its check (exit 3): "ss_tidal_rooms: piece chair_21_5_seat claims no pixel".
  Emerald 3DS now models the S.S. Tidal cabins' chairs itself (ss_tidal_rooms' side_seats, SS_TIDAL_CHAIRS_W/E), on
  the same cells as our SHIP_CHAIRS for LAYOUT_SS_TIDAL_ROOMS (Change 9 part 7), so our pieces were left with no
  pixel. Fixed in our patch: ship_chairs() returns nothing for LAYOUT_SS_TIDAL_ROOMS when SS_TIDAL_CHAIRS_W exists
  (their chairs stand there; at older heads ours are still built). The Abandoned Ship rooms keep ours. No check loosened.
- 3rd try: every model passed --verify (exit 0); the 237 maps above are offered (Project QA - Change 16). The run drew
  only 8 "theirs" pictures (the script's cap) and no "ours": it used the already-ported patch at 73cd0388, where it does
  not apply. The 8 "ours" were drawn afterwards from 73cd0388 with the patch as of 1aff34f47.
- Layout 110 (Sootopolis Gym B1F) has no models upstream any more; it is still listed as offered from Change 15.
