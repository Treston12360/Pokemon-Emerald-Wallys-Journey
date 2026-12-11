# Project QA Phase 9 - 2D-to-3D consistency audit of Hoenn (Brennan 2026-11-30 06:16)

Status: **in progress** (started 2026-11-30 06:50). This file is updated as findings are confirmed.

## How the region is inspected
- **Every Hoenn map, game camera** (1,227 stops at the game's widest zoom; 1920x1080 and 2560x1440; deep Route 113
  at all three Options camera angles) - from the overnight passes.
- **Multiple angles and heights** with the new test camera (`qacam`): one stop near the middle of each of the 180
  outdoor, cave and underwater maps, five views each - the game's view, from the east, from the north, from the
  west (30 degrees up, 14 tiles away) and a low view (14 degrees). The world is held still (`qastill`) and the depth
  blur is off for these pictures, so textures can be judged crisp. Folder: `/home/claude/qa/res2d3d/`.
- **Exact checks on the built mesh** (`tools/qa/flatcheck.py`, every map): tilted tree cards buried in or floating
  over the ground, model pieces floating or buried, triangles drawn twice.
- **The texture each spot uses** (`atlas` + mesh dump), to tell which art a suspicious spot is drawn with.

## Classes (Brennan's)
1. Incorrectly used 2D asset
2. Missing or incorrect 3D geometry
3. Unnecessary, misplaced or defective 3D mesh
4. Background or texture rendering problem
5. Layering, clipping or ground-intersection problem

## Design facts (Brennan 2026-11-30: keep as the reference does for now)
Later task (Brennan): show examples of what a real 3D tree could look like. Fix scope: player-visible first (the
three Options camera angles); issues only seen from test angles are listed separately.

- **Trees are tilted flat cards** (`voxel_tree.c`: flat trunks and tilted crowns, |normal.y| 0.5-0.7 in the mesh):
  that is how Emerald 3DS (the project's 3D reference) builds them, and from the game's camera (always facing
  north) they read as solid. From the east, west or north they are flat (pictures in the multi-angle pass). Real
  3D trees would be a new feature beyond the reference - a question for Brennan, not a fix made on my own.
- **Signposts are flat standing cards** (seen edge-on from the side).
- **Building side walls are plain** (Route 116 and Route 118 houses: detailed fronts, flat green sides without
  texture detail) - to be listed per building from the multi-angle pass.

## Findings
| # | Map | Location (tiles) | Class | What | Cause | Fix | Verified |
|---|---|---|---|---|---|---|---|
| A | Route 115 (seen from Route 116) | east edge x 39, rows 51-79 | 2 Missing 3D geometry | sky stripe: no wall between the map's edge and the far ground | edge tiles with no relief cell skipped the wall silently (`EdgeOverBelt`) | wall built for such tiles (commit c03417df) | yes - stop 0/3 before/after; whole-Hoenn pass running |
| B | Route 127 / Route 128 | seam, tiles 55-61 | 2 Missing 3D geometry | sky line at the foot of the cliff | at a seam where the southern map is a level higher, nothing filled the row between the edges | our ground runs on to the foot of the step (commit 74231f9c) | yes - stop 17 before/after; whole-Hoenn pass running |

| A2 | Route 115 (seen from Route 116) | east edge x 39, rows 51-79 | 2 Missing 3D geometry (follow-up) | fix A's upright wall made the ground look far above the water (Brennan 08:11) | a plain route edge over the sea needs a shore, not a cliff | sand beach slope (General 0x124) on route west/east edges over the sea (commit cc276067) | yes - Route 116 stops 0/3, no holes; Brennan "It looks good" |
| C1 | Route 122 | Mt Pyre's island, x 6-35, rows 7-32 | 2 Missing 3D geometry | the mountain lay flat on the sea, a 2D drawing (Brennan 09:52 "Mt pyre looked to be still 2D", 11:07 "This is 2D needs to be 3D") | Route 122 had no height data at all: Emerald 3DS's generator leaves it out on purpose (DRAWN_EXCLUDED "route122"); forced through the generator it came out a jagged massif with pits and a chasm at the door (tried, not used) | heights read off the island's own drawing, column by column from the sea: each drawn cliff cell one 16 px level, tops at the level reached, a level lower behind a back rim (tools/voxel3ds/route122_relief.py; relief.bin layout 38) | yes - before/after Top + Low pictures, gap test 0 holes; new test drawn_flat.py now flags it (before: 186 of 186 cliff cells flat; after: gone). Reworked 3 times on Brennan's word (11:33 too tall/smoothed, 11:49 uneven west side, 12:59 pillars): final v7 = even rings all round, peak 108 px, no folds (foldcheck.py); "Much better" 13:10 |
| C2 | Mt Pyre outside, Mt Pyre summit | everything past the map edges | 4 Background / texture | bright cyan "reflective" sea with clouds in it, unlike Route 122's sea round the island (Brennan 11:07 "The cyan sea doesn't look real. Have it the same as the outside sea") | border block and 3D edge fills were General 0x0A1 (reflective water) | 0x170 (Route 122's sea) in the border blocks (2D) and relief.bin edge fills of layouts 302/303 (3D) | yes - 2D and 3D before/after; new test bgcheck.py flags both before, none after |
| C3 | Route 123 east, where you land from the water | path | 5 Layering / clipping (reported) | "2D trees flickering through the ground on the pathway" (Brennan) | not reproduced: flicker test (4 camera angles x 4 heights, frozen frames) finds only 1-px grass/path edge shimmer and falling leaves | - | waiting for Brennan's screenshot / camera angle |
| C4 | Mt Pyre outside | stairs | 2 Missing 3D geometry (reported "Some stairs not 3D") | checked every flight: all six are real steps (stairs3d.py STEPS); the one-row flight at x 14-15 row 38 is 2 steps of 8 px and reads as a slab from above | - | - | asked which stairs he meant if still seen |

| C5 | Southern Island (outside) | flights x 15-16 row 18 and x 24-25 row 13 | 2 Missing 3D geometry | found by the new stairs3d.py over all 180 outdoor/cave maps (56 flights checked, 54 real steps): x 15-16 is a ramp with steps painted on, x 24-25 one flat slab | row 13: one flat row above it, the landing never cut back - no room, laid upright (recess 0); row 18: a 32 px climb in one row, 4 steps on a lattice of 5 points - every other point taken, no upright risers | voxel_relief.c: Southern Island laid as Victory Road's (at most two rows in, the rest out over the flat ground in front, drawn shorter; WJPC_SI_STAIRS_OLD=1 old) and its flight sides closed piece by piece as VR's (voxel_mesh_builder.c); a flight gets only as many steps as its lattice shows (WJPC_STAIRS_LATTICE_OLD=1 old - of the 123 flights logged region-wide it changes this one only) | yes - stairs3d: all three Southern Island flights STEPS; gap test (4 stops x 4 views, 1080 and 1440): none worse from the game's camera (one side test-angle view +1 small hole, not seen in play) |
| C6 | Safari Zone Southeast | 45 drawn cliff cells | 2 Missing 3D geometry | found by drawn_flat.py: no height data for this map at all - cliffs, stairs and the waterfall's ledge lay flat | relief.bin had no record for layout 395, though Emerald 3DS's generator solves it (group safari_zone_north, passes its checks): left out when relief.bin was made | tools/voxel3ds/safari_se_relief.py: the generator's record spliced in + east edge fills (the woods past the edge level with the map and in its tree columns, D5) instead of a painted slope with a gap under it | yes - drawn_flat: 0 flat; gap test (7 stops x 4 views, 1920x1080 and 2560x1440) holes 92->62 / 132->85, none worse from the game's camera (4 test-angle views gain 1-3 small holes, not seen in play); seams with Safari South and Northeast checked in pictures |

| C7 | Mt Pyre summit | south-west shore, x 0-4 row 36 (sea edge) | 5 Layering / clipping | a line of sky between the rock and the sea (Brennan 11:33 marked picture, bottom-left) - hidden before by the cyan sea | the sea past the edges stood at -64 px, the rock on the map's edge at -80 px: the rock sat under the water level with no wall up to it | summit edge fills (303, all 4 edges) at -80 px, level with the lowest edge rock | yes - gap test: 757-px edge line gone (12 holes/173 px -> 8/157 px) |
| C8 | Mt Pyre summit | north-east corner x 40-44 rows 11-18; stair sides x 26-27 row 14 | 5 Layering / clipping + 3 defective mesh | 1 hole of ~150 px in a jumbled corner of crumpled rock faces, 6 slivers of 1-5 px by the stairs (Brennan 11:33 marks) | the corner's height data (Emerald 3DS generator) zig-zags cell to cell (ramps one way beside drops the other), the stair slivers are where a flight's side meets a sloped neighbour | Brennan 14:04 marked 8 spots: tools/voxel3ds/summit_relief.py rebuilds the rock in 5 regions (351 cells, 241 cuts dropped) with Route 122's rules; walkable cells untouched; in-map 0x0A1 sea -> 0x170 | yes - gap test 0 holes in Top and Low views (before 8 holes/157 px), foldcheck dark patches 8 -> 2 (the 2 left are floor-block sides at the top edge), before/after of each spot. 15:13 follow-up (corner block, ridge-end nub, L-corner crease, cyan sea-edge tiles) fixed: 0 holes, 0 dark patches |

| D1 | Woods past the maps, region-wide (found: Route 123 north/south, Route 122 west - Brennan 21:53 pictures 1, 3, 4) | woods' hillsides | 1 Incorrectly used 2D asset + 5 Layering | a flat stretched 2D tree picture on the hillside, tree tops poking through it (his 09:52 "2D trees ... flickering through the ground") | a belt wood's floor (EmitFieldCell, painted with the crowns' drawing) climbs to the field's height at the wood's edge; its trees kept their own level, buried under it | a belt tree stands on the highest floor corner under it (VoxelMesh_WoodFloorMean, voxel_tree.c); new check treefloor.py | yes - Route 123: 166 buried trees (worst 1.1 tiles) -> 34 (worst 0.35); pictures same build with WJPC_BELT_TREE_UNDER_FLOOR=1; gap test 0 holes |
| D2 | Route 110, 122, 123, Slateport walkways | the rails (General 045/047) | 2 Missing 3D geometry | barrier flat on the ground ("make the barrier ... 3D") | the rail was the ground drawing with a 3 px strip | EmitWalkwayRail: 8 px low wall, the drawing on top, sides, front at a run's end | yes - Route 123 pictures, gap test clean |
| D3 | Every Pokemon Center / Mart in winter | the front sign band | 4 Texture | white instead of red / blue ("The front of the building of these two were white") | the 45-degree band counted as a roof and took the B6 roof snow | faces at 45 degrees are walls (as drawn); roofs keep their snow | yes - Mauville, Lilycove, Petalburg same build: only Centers / Marts change |
| D4 | Every map edge in 3D (videos: Route 117 / Mauville, Route 123 / 118) | people | 5 Layering (visibility) | people disappearing / reappearing at map crossings | a neighbouring map's people were drawn only inside the 2D canvas, the map's own load 42-44 tiles out | neighbours drawn over the same box; test aid WJPC_GHOST_LOG | yes - Mauville -> Route 117: neighbours 9 -> 0 before, 40 -> 20 after, none skipped |
| D5 | Safari Zone Southeast's east edge (Brennan 2026-12-01 07:03 marked picture); found the same way on Safari Northeast's east edge and the Safari woods west/north (beltline.py) | the woods past the map | 1 Incorrectly used 2D asset + 5 Layering | the woods past the edge a cell out of line with the map's own trees, the first column cut trees drawn small, and a bright flat mat beside the map's shaded woods ("Make the trees on the left of the seam continue to the right ... all in a line") | (1) the border block is phased from the map's corner, the map's trees end on half a tree; (2) the low south half's woods stood as far south as the belt's floor, not the map's edge (2 rows off); (3) only map cells cast light and shade, so the belt's crowns were all lit | (1) edge fills one cell over where the map ends on a half tree (tools/voxel3ds/safari_se_relief.py) and the belt draws a tree's half beside the map's other half (voxel_tree.c, WJPC_BELT_MAP_HALF_SMALL=1 old); (2) flat fills level with the map, as far south as its edge cell; (3) belt trees within 24 cells of a map cast as a map's trees do (voxel_lighting.c, WJPC_BELT_CAST_REACH=0 old) | yes - beltline.py: SE east edge 22 cells out of line -> 0; gap test (28 views x 2 sizes) none worse from the game's camera; 10 stops round the region before/after (woods past the maps shaded like the maps', no other change); frame time unchanged, belt pieces 24% slower to build (time-sliced) | 
| D5b | Region sweep for D5 (Brennan 08:37 "Keep how you fixed that incase there are others like this") | woods past every outdoor map's edges | as D5 | belt_align.py --scan over every outdoor map: 12 edges had woods out of line with the map's trees | the border block phased from the map's corner | belt_align.py --fix-all: Petalburg Woods N, Safari NE E, Southern Island E and N lined up (across the edge only - along it leaves a line of cut trees: tried on Route 121, Petalburg, Rustboro, worse, not kept) | yes - --scan 0 fixable; before/after pictures of each (Southern Island's diagonal strip of small trees gone, Petalburg Woods' sky specks at the path's end closed); left: Southern Island's few trees a row off along its edges |
| D7 | Woods past every map whose base is not 0 - found on Route 123 reached from Route 121 (the way a player walks it: Route 123 six levels up, the lift Hoenn's loop asks) | the woods' floor | 5 Layering + 1 2D asset | Route 123's south rows under a flat stretched picture of tree crowns, people and an item standing on it, the trees sunk (Brennan 09:52 "2D trees flickering through the ground ... south of Mt Pyre", 21:53 "all the south of route 123") - the D1 fix covered only base 0 | the wood's floor took its corners' heights over their map's base but their way south without it (everything else stands as far south as its whole height: VoxelBuilder_StretchZ) - the floor stood base-many rows north of its trees | the base in the way south too (voxel_mesh_builder.c WoodSouthBase; WJPC_WOOD_FLOOR_SOUTH_OLD=1 old) | yes - treefloor from Route 121: 169 buried (worst 2.35 tiles) -> 34 (0.35, out of sight); belt mesh before/after identical but for the shift; pictures |
| D6 | Route 123 north, x 60-99 (Brennan 14:52 marked picture: "the trees are raised higher than the rest. This needs to be horizontal and level like the others") | woods past the north edge | 2 Missing/incorrect 3D geometry | the woods climbed a hill (a level every 2 rows, ~5 levels by row -12) where those west of x 68 lie flat | the belt's field rises behind a map, here pulled up towards Route 122's mountain | flat edge fill at the map's level (tools/voxel3ds/route123_north_relief.py; relief.bin) | yes - pictures before/after from Route 121; gap test 4 stops x 3 views at 1080/1440: no change (the same 4 small pre-existing holes); treefloor 34 -> 7 (row -15, off screen) |
| E1 | Sky Pillar (outside) - found by the Options camera-angle pass, seen at the game's own angle too | the island's east and south sea, the bottom row's rock strip | 5 Layering | a black line down the map's east side and along its south, a slab of rock floating at the south-east corner | the map's sea at -16 px on its west but -32/-48 px east and south, the sea past the edges one level - the step's side a dark wall; the rock strip (175/17b/174) up to 0 px with nothing round it | tools/voxel3ds/skypillar_sea_relief.py: one sea level (-16 px) all round, the strip a flat shelf at it | yes - gap test game view 2 holes -> 0 (1080 and 1440), side test views 52 -> 13 holes; pictures |
| E2 | Safari Zone, all 13 Pokeblock feeders (Brennan 2026-12-01 18:11 marked picture: "these should be 3D") | Lilycove 310 + its legs on 318/319 | 1 Incorrectly used 2D asset | the feeder painted flat on the ground | no 3D model for it (the generator's signposts take posts open on three sides; the feeder is a box) | voxel_mesh_builder.c EmitFeeder: a box on two legs read off the drawing (top rows 0-10, front 11-17, legs 18-22), both cells laid with the ground round it (WJPC_FEEDER_FLAT=1 old) | yes - pictures at the game camera and a side view (Safari NW, SW in the pond) |
| E3 | Sky Pillar (outside) (Brennan 2026-11-30 18:11 and 2026-12-01 18:50 marked pictures) | its sea rocks, south path, south-east rock, north-west rim | 2 Missing geometry / 5 Layering | too few sea rocks, all on the west ("spread out more of the rocks where the arrows point"); the path and the rock cut off at the map's edge ("continue the pathway", "continue the dirt edged ... down to the end of the walkway", "keep its curved on the edges and straighten out to look like one big rock"); dark wedges and a pinhole in the north-west rim | the map's 7 rocks only; the path and the rock ended at the map's edge (the sea past it); the rim's relief cells sank under or stood apart from the ones round them ((5,5) (6,9) (7,8) (7,9) (9,12)) | skypillar_rocks.py: 7 more sea rocks as buildings.bin placements (map.bin unchanged: surfing unchanged) at NW, N, NE in the map and E/ESE past its east edge - voxel_building.c draws a placement past a map's east/south edge with the edge's chunk, at the map's own sea (WJPC_BELT_PLACEMENTS_OFF=1 old). skypillar_sea_relief.py: the path runs on with its dirt edges (fills 192 / 124 / 190); the rock keeps its curved corners (row 22, Sky Pillar copies of the cut curves closing to the side) and runs on at 0 px, its south end rounded (reach 7/9/10/9/7); rim cells evened. voxel_mesh_builder.c: a flat fill's side by the belt's sea keeps its own top (the sea-side wall closes it) and its wall is the map's cliff face all along; where it meets a map cell's rock, the wedge closed (WJPC_FLAT_SEA_SIDE_OLD=1 old) | yes - game camera + side views, gap 1920x1080 and 2560x1440: the rim pinhole gone; left: a slit of under 70 px at the rock's north-west corner where the map's curve meets it |
| E4 | Route 115 east edge, south of Route 114 (Brennan 2026-11-30 18:11, the picture labelled Route 114 - it was Route 115, warp 0 30 25 46) | the land past its east edge rows 40-79 | 2 Missing geometry / 1 2D trees | Route 114's mountain one sheer seven-level wall down to the sea, flat trees on top, the forest cut at the edge | no edge fill: Route 115's border is the sea | OPEN - two tries rejected by Brennan, both taken out (relief.bin as live): (1) flat steps a level per band of rows (05ff9874) - 19:35 "all wrong, the trees are cut off, the mountain is over the trees below and it is blocky"; (2) test build only: the field's blend over rows 40-49 + the forest carried on past the edge to a wandering coast - 19:57 "Scratch it" (the past-edge trees a thinner kind, their first row out of line, the mountain a long ramp with Route 114's woods down it) 2026-12-11: asked Brennan what it should look like (Project QA - Change 1, question 3) | - |
| E5 | Battle Frontier, Battle Pyramid top (Brennan 2026-12-04 on the Prism day-19 review: "i dont think the battle frontier pyramid is 3D? - add this in Project QA for a fix needing to be looked at.") | BattleFrontier_BattlePyramidTop (warp 26 27 17 9; picture: Prism review day 19, brandon_before/after.png) | to classify | the pyramid's steps and top look flat (2D) at the game camera | not looked at yet | OPEN - logged only, not investigated (Prism session; Prism is about sprites, so the look is left for a Project QA pass) | - | -- **Looked at 2026-12-11 (Project QA - Change 1, question 1):** the pyramid is 3D (every step stands, the stairs climb it); the sunset sky is drawn into the map's tiles, so in 3D it lies flat behind the pyramid like ground, with black above. Asked Brennan whether to stand it up as a backdrop.
| E6 | S.S. Anne (Kanto) (Brennan 2026-12-07 on the Prism day-22 review, a red box over the whole kitchen picture: "we need to make sure the S.S. Anne is 3D, add this to QA to check for this") | SSAnne_Kitchen and the rest of the ship (warp 35 10 8 7; picture: Prism review day 22, kitchen_after.png) | to classify | the kitchen looked flat at the game camera in the Prism picture | not looked at yet (Kanto 3D data is Project ARIA's: pc_data/voxel/, tools/voxel3ds/) | OPEN - logged only, not investigated (Prism session) | - | -- **Looked at 2026-12-11 (Project QA - Change 1, question 2):** the kitchen is flat (tables/counters painted, a thin wall strip), the corridors and deck partly raised, the outside ship flat on the water; Hoenn's S.S. Tidal and Pokemon Centers are 3D. Kanto 3D is Project ARIA's (K7, paused) - nothing changed; asked Brennan how to handle it.

(more rows as they are confirmed)

## Checked and not visible to players (INFO)
- Tree cards buried in or floating over the ground (flatcheck.py): the largest cases (Rustboro, Mossdeep, Battle
  Frontier east, Routes 118/119, Fallarbor) were found in the game-view pictures with each picture's camera: all
  hidden inside forest canopy, under flat ground or over water where nothing is drawn.
- "Tree art laid flat" (treeflat.py: a metatile that is a 3D tree in one cell and flat in another, 161 cases):
  the 8 largest groups (Route 116 rows 19, Mauville row 19, Route 123, Safari Zone North, Route 119, Battle
  Frontier east) show no flat painted tree in the game's view - the cells are under the canopy of the tree in
  front (trees span two rows), plain grass, or sea. Matching by metatile number alone cannot tell these apart, so
  the check is a pointer only; the Angled/Low picture review decides.

## Mesh checks, all maps (flatcheck.py, release build) - reviewed 2026-12-01 (see the final report)
- Triangles drawn twice (exact): 47 maps; largest Mt Pyre outside 1,452, Petalburg Gym 1,140, Fortree City 1,000,
  Route 112 520, Mauville Gym 292, Ever Grande City 161.
- Tree cards whose base is far under the ground: Route 112 (tile 2, row 37, 14 tiles), Meteor Falls 1F (tile 29,
  rows 18-32) - to be looked at.
- "Floating" model pieces: ~2,000, mostly parts of one building that do not share corners (a limit of the check) and
  Fortree's houses in the trees (on purpose); only the ones that look wrong in pictures will be listed.

## Final report - Project QA complete (2026-12-01, Brennan 16:45 "finish the rest of the QA list so QA can be completed")

**What was checked, region-wide (all 180 outdoor maps and caves of Hoenn):**
- Sky holes (gap test, fxkey 7): the game's own camera at 1920x1080 and 2560x1440, plus test-camera side views
  (plan_angles, 279 views, winter night): 0 holes in v0.12.9, v0.12.10 and v0.12.11.
- The two other Options camera angles (cameraAngle 1 and 2), every outdoor map and cave, 1920x1080: Sky Pillar
  outside (E1, fixed - seen at the game's angle too) and the small slivers listed below.
- 2D left in 3D: drawn_flat.py (cliffs with no height: Safari Zone Southeast, fixed C6 - 0 left), stairs3d.py
  (stairs that are slabs or slopes: Southern Island, fixed C5 - every flight in the region STEPS), treeflat.py.
- Woods past the maps: treefloor.py region sweep (buried trees: only ones hidden in rock or past the screen left -
  none in the game camera's view), beltline.py / belt_align.py (woods out of line with a map's trees: D5/D5b),
  the woods' floor and lift (D7), flicker.py, bgcheck.py (backgrounds that don't match the sea), seacheck.py (a sea
  map's edge sea at two levels: E1), foldcheck.py.
- Winter colours (D3), walkway rails (D2), people popping in and out (D4).

**Fixed in this project** (rows above): A2, C1-C8, D1-D7, D5b, E1 - published in v0.12.9, v0.12.10, v0.12.11; E1
(Sky Pillar) in v0.12.12.

**Reviewed, not visible to players - left as they are:**
- Triangles drawn twice (47 maps): identical copies, nothing flickers - only wasted drawing.
- Tree cards deep under the ground (Route 112 west, Meteor Falls 1F): inside the woods / past the cave's edge in
  the game camera's view (pictures 2026-12-01); the black past a cave's edge is the cave's void, as designed.
- treefloor.py's remaining finds: trees inside a mountain's rock past a map's edge, or 15+ rows past the screen.
- "Floating" pieces: parts of one building that do not share corners, and Fortree's tree houses (on purpose).

**Left - small, only at the two other Options camera angles (not at the default angle), for Brennan to decide:**
| Map | Angle | Size | What |
|---|---|---|---|
| Safari Zone Northwest (from 23,19) | 1 and 2 | 160-278 px | a notch of sky at the north cliff's top edge, top of the screen |
| Route 113 (from the 2nd stop) | 2 | 264 px | a 1-2 px line of sky under a ledge's edge, top-left of the screen |
| Meteor Falls 1F (from 1st stop) | 2 | 236 px | a sliver of the cave's void between slope pieces |
| Victory Road 1F (from 30,22) | 1 and 2 | 78-133 px | two black slits along ledge tops, far left of the screen |
| Route 118, Verdanturf, Route 101, Ever Grande, Safari (2), a cave | 1 or 2 | 1-77 px | slivers of a few pixels |
Each is under 0.02 % of the screen. Route 112 / Lavaridge: a faint flat strip at the north end of the woods by the
seam, no sky through it (game camera, 2026-12-01).

**Tests kept for the future** (tools/qa/README.md): run3d.sh + gapcheck.py, plan_angles, drawn_flat.py,
stairs3d.py, treefloor.py (--shots for sweeps), beltline.py, seacheck.py, flicker.py, bgcheck.py, foldcheck.py; fixes
kept as scripts (tools/voxel3ds/README.md - re-run after regenerating relief.bin).

