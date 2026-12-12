# 3D fix patterns - what keeps going wrong, how to find it, how it was fixed

Brennan 2026-12-01 19:54: log every finding "so if something occurs again even in Kanto we can apply what we found and
how to fix it". This file groups the fixes of `docs/qa/REGION_AUDIT_2D3D.md` (one row per finding, with its commit) by
**kind of problem**, so the next map with the same problem - Hoenn or Kanto - starts from the known fix, the known test,
and the known dead ends. Add to it with every fix. Every fix keeps a `WJPC_*_OLD`-style switch to see the old look.

Tools are in `tools/qa/` (tests) and `tools/voxel3ds/` (data fixes); `tools/qa/run3d.sh` runs the game on a script.

| # | Kind of problem (what you see) | How to find it | How it was fixed (rows, files) | Dead ends - don't repeat |
|---|---|---|---|---|
| 1 | **Sky showing through** - blue/magenta slits, pinholes, wedges at map edges, seams, cliff feet | `gapcheck.py` on pictures taken with the test-colour sky (`fxkey 7`), at 1920x1080 **and** 2560x1440; the 279-view angle pass (`verify2`) before every release | A, B, C7, C8, E1, E3: a wall or ground where a map edge stands over the land past it (`EdgeOverBelt`, `EmitSeamSkirt`); relief cells levelled where one cell stood apart from its neighbours; a wall where a flat fill meets a map cell (`voxel_mesh_builder.c`, `WJPC_FLAT_SEA_SIDE_OLD`) | A 1-2 px slit after a fix usually means two pieces meet at different heights - fix the heights, don't add overlaps |
| 2 | **Something 2D that should be 3D** - flat feeders, rails, mountains drawn flat, flat trees | by eye in the review pictures; `drawn_flat.py` (cliff cells with no height data); `stairs3d.py` (flights that are ramps) | C1, C5, C6 (missing relief records), D2 (rails `EmitWalkwayRail`), E2 (feeders `EmitFeeder`: a box read off the drawing, `KeyedBox`), D1 (woods as 3D trees) | A 2x2 metatile copied into `map.bin` stays 2D unless the generator built a model for it - use a placement of the existing model (`skypillar_rocks.py`) |
| 3 | **Trees out of line or cut in half at a map's edge** | `beltline.py` (rows of woods past an edge vs the map's), `treefloor.py` (buried trees) | D5, D5b: `belt_align.py` shifts the woods past an edge **across** the edge only; a cut tree completed by the woods (`WJPC_BELT_MAP_HALF_SMALL`) | Shifting woods **along** an edge made lines of cut trees (Route 121, Petalburg, Rustboro) |
| 4 | **Woods floor / plateau at the wrong height** - trees raised, sunk, a hill of trees | `treefloor.py`, `MAPTREE`/`BELTLEVEL` lines of `WJPC_TREE_DUMP` | D6 (a flat edge fill at the map's level, `route123_north_relief.py`), D7 (woods floor as far south as it is high, `WoodSouthBase`) | - |
| 5 | **Sea at two levels** - black lines along a coast, a floating slab | `seacheck.py` (map sea vs the sea past it, border 0x170) | E1: every point under the map's sea level raised to it (`skypillar_sea_relief.py`) | - |
| 6 | **Land past a map's edge that doesn't match the map** - a wall, blocky steps, sand where the map has forest | (planned check: compare each edge cell with the first cells past it) | **Done 2026-12-11 (E4, Route 115 east, Brennan's "A"): the edge cell's own heights carried on cell by cell in code (EmitR115East) for the mountain - faces and ledges, not a level fill - and the forest as fills with the map's trees in phase; out over the sea only.** Before, OPEN. What the research says (2026-12-01): the first row past an edge must be the edge's own heights; carry the edge's ground (forest, terrace) on past it; coasts curve (distance from the land + gentle noise) | Flat steps a level per band of rows (blocky, didn't follow the sloped rows - rejected 19:35); the field's blend + forest carried on with a wandering coast (thinner past-edge trees, first row out of line, a long ramp - scratched 19:57) |
| 7 | **Straight edges where rock should curve** (land past an edge only - inside maps the 3DS generator's cut shapes round them) | (planned check: square corners/ends on rock past an edge) | **Prototype made again 2026-12-11 (Brennan "make it again and show me"; the first was lost with the old work machine), in polish (94d54bb8):** the rock as one model, rounded-rectangle outline, a rim bevel all round (`EmitSkyPillarRock`, `WJPC_SP_ROCK_OLD`) - shown on Project QA - Change 2 | Flat fills with walls give square corners whatever their heights; per-cell rounding of fills not tried |
| 8 | **People vanishing at map crossings** | videos crossing every edge | D4: a neighbouring map's people drawn while on screen | - |
| 9 | **Wrong colour/texture in a season** (white sign bands in winter) | the winter-night verify pass | D3: the sign band no longer counted as roof | - |

## Rules learned

- Fix the cause in the 3D data or engine; never change `data/maps` (walkability, surfing) to make the 3D look right.
- Check at the player's camera first (the game's widest zoom), then at test angles; a test-angle-only problem is noted, not chased first.
- Before a fix that changes a whole kind of thing, show Brennan a before/after from a test build first (2026-12-01 19:57).
- Run the angle pass (`verify2`) against the last release before publishing: a fix in shared code can move other maps.
