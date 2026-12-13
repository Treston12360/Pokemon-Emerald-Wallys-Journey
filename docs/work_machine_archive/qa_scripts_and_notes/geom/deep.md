## The gap-test holes you asked about: what the 3D shapes show

How this was checked: every triangle the game drew on that picture's frame (the maps at their places on that frame,
plus the far ground ring, "the belt") was projected with the picture's own camera and filled in pixel by pixel, the
way the graphics card does it (tree pictures with their see-through parts). Where nothing at all is drawn, the sky
shows. In every case below, the shapes leave exactly the spot open that the gap test found, so these are
**CONFIRMED** from the numbers. Tile numbers are the map's own tiles (x across, row down). "Height" is in tiles
(1 = one tile high). The game draws everything "as far south as it is high", so a point at height 1 sits one row
further south on screen.

### Route 116 (0_31) north side: the long sky-blue diagonal stripe (Route116_00, Route116_03, batch 06)
- **It is not Route 116's own edge.** It is **Route 115's east edge** (Route 115 = map 0_30; its east edge is the
  line between its tiles x 39 and 40), running north from the corner where Route 115 meets Route 116. On these
  pictures that line is world x = 0, rows -28 to -1 of Route 116 (Route 115 rows 52 to 79).
- Along those 28 rows Route 115's edge tiles are tree tiles whose ground lies at height 0. East of the edge there is
  no map, so the belt is drawn there: sea at height -1.
- **Nothing closes the 1-tile drop between them.** Route 115's ground stops at the edge at height 0; the belt's
  ground starts at the same x at height -1 (and, because it is lower, one row further north). No wall at all stands
  in that line for those 28 rows (0 triangles in the map's ground, tree and model files; 0 in the belt). Further
  north (Route 115 rows 6 to 51) the edge does have its wall down to the belt (EdgeOverBelt's cliff), so it is only
  this stretch.
- **Size:** a slit 1 tile high and 1 row deep, about **1.41 tiles** across (measured between the two open edges:
  1.414 tiles at three points; 1.118 where the map edge's half-tile corner is nearest).
- Mesh check: drawing the whole Route116_00 frame from the dump (one sample every 4 pixels) leaves nothing open on
  screen except this stripe and a row of small dots along the belt's coast further right (the small holes below).
  Two of those dots (about pixel 908,120 and 1008,68) are not in the gap test's list; belt trees are not in the
  dump, so they may cover them in the game (not verified).
- Why no wall (from the code, **not verified by running**): the map's edge wall over the belt is made by
  `EdgeOverBelt` (`voxel_mesh_builder.c`), called for every edge tile. It returns *without printing anything* only
  if `WJPC_EDGE_OPEN` is set, or the tile has no relief cell (`grid == NULL`), or (south side only)
  `WJPC_EDGE_SOUTH_OLD`. Every other reason to skip prints a line with `WJPC_EDGE_DUMP=1` (EDGESKIP / EDGEBELT).
  So one game run with `WJPC_EDGE_DUMP=1` standing near the Route 115/116 corner tells which: no line at all for
  Route 115 x 39, rows 52-79 means these flat tree tiles have no relief cell and the wall is never tried.
  Crops: `crops/b06_Route116_00_edge_area_329_0.png`, `crops/b06_Route116_03_edge_area_376_0.png`.
- **Now checked with a game run (2026-11-30, `/home/claude/qa/edgedump/out.log`, `WJPC_EDGE_DUMP=1`, standing on
  Route 115): Route 115's east edge at x 39, rows 51-79, has no relief cell (`grid == NULL`), so `EdgeOverBelt`
  returns before it tries any wall.** How the log lines were tied to Route 115 (from the code, no guessing about
  which map a line is): the numbers in the EDGE lines are **world** tiles (`EmitSeamSkirt` compares them with
  `inst->originX/originY`). The log holds several map builds one after another; each prints its edge tiles chunk
  by chunk (8 x 8 tiles, every chunk of the map is built). Two builds sit at world origin (0, 0): the first (log
  lines 20-737) runs down to row 139, so it is a 140-row map, Route 111 (its x 39 lines, e.g. `EDGELAND 39 52 d3
  ... beltTop 4.00`, are Route 111's east edge, not Route 115's); the second (lines 1606-1955) is 40 wide with its
  north row at y 0 and its west edge printed for rows 8-79, i.e. Route 115 (its dump `.origin` is 0 0; Rustboro's
  west edge follows from row 80 on). In that second build the east edge x 39 prints lines only for rows 40-50.
  Rows 0-39 print nothing because Route 114 (built at 40, -40) stands beside them (a seam, no edge wall wanted).
  **Rows 51-79 print nothing although nothing stands east of them** (Route 116 starts at row 80) and the same
  chunks print the west edge's rows: `EdgeOverBelt` was called there and returned silently. Its only silent
  returns are `WJPC_EDGE_OPEN` (not set: the run built walls elsewhere), south side with `WJPC_EDGE_SOUTH_OLD` (this
  is the east side) and **`grid == NULL`**: `VoxelRelief_Cell` found no relief cell for those tiles. So the wall is
  never tried; it is not a wall that is built too low or in the wrong place. This matches the stripe (the
  pictures show it for rows 52-79; the log says row 51 has no relief cell either; whether row 51 shows a gap in
  a picture was not checked).
- The **4 small dots** on each of the same pictures (along a diagonal, a few pixels each) are a different thing:
  small openings **inside the belt itself** north of Route 116 (belt tiles x 5-12, rows -4 to -11, where the belt's
  sea at height -1 steps up to land at height 0 along a diagonal coast). There the belt's sloped pieces and its
  upright step faces cross instead of meeting (one sloped piece runs through the plane of a step face), leaving
  small wedge-shaped holes: 0.32-0.67 tiles across where the line of sight passes, seen as 3-13 pixel dots.
  Crops: `crops/b06_Route116_00_hole_*.png`, `crops/b06_Route116_03_hole_*.png`.

### Route 118 (0_33), tiles 33-34, rows 6-7: the thin sky-blue crack between a tree and a boulder (Route118_01, Route118_04, batch 06)
- Tile 33, row 6 is a tree tile. Its ground (laid by the tree pass) stands at **height 0.375** (6/16 of a tile).
- Tile 34, row 6, just east of it, is plain ground at **height 0** (ground page 1).
- Between them, along the line x = 34 for the length of the tree tile's ground, there is a **0.375-tile step with no
  side face**: 0 triangles stand in that line between rows 5 and 9. The low "run-on" ground under the terrace
  (height -0.07 / -0.13) also stops at x = 33.875-34, so nothing is behind the step and the sky shows.
- **Size:** 0.375 tiles high (6 texture pixels), about 1 tile long. Crops: `crops/b06_Route118_01_hole_684_509.png`,
  `crops/b06_Route118_04_hole_707_397.png`.

### Route 117 (0_32), tiles 33-36, rows 0-2: the small holes (Route117_02, Route117_03, batch 06)
- This is the rock mound at the map's **north edge**, tiles 33-35, rows 0-2. Its top is at height 2 (tile 34) and
  its two side slopes come down only to **height 1**: the west slope ends along x = 33, the east slope along
  x = 36, both still 1 tile above the ground.
- Under and behind those slope ends lie the ground at height 0 (tree tile 32, row 0; the low run-on ground at
  -0.07) and, past the north edge, the belt at height 0. **No side face closes the 1-tile opening** under the slope
  ends (0 triangles in the lines x = 33 and x = 36 near these rows).
- What the pictures show of it: a thin horizontal sky line right behind the mound (Route117_02: 63 px, at x = 33,
  where the slope end meets the belt's and the tree tile's edges at the map's north edge) and a single pixel at
  x = 36 (Route117_03). **Size:** the opening under each slope end is 1 tile high; the sky line seen is 1-3 pixels
  thick.
  Crops: `crops/b06_Route117_02_hole_1644_238.png`, `crops/b06_Route117_03_hole_618_219.png`.
- The second hole on Route117_02 (2 px, far left of the picture) is in Verdanturf (0_14): an opening between two
  model pieces at Verdanturf tiles 14-15, rows 1-2 (height 1.6-2.1); their nearest open edges are 0.92 tiles
  apart.

### Route 114 (0_29) east edge, tiles 38-39 (drawn at z 27-30): the big sky wedge (Route114_03 771 px, Route114_05 117 px, batch 05)
(Positions: x across, z down the map as drawn, height in tiles. The map row is z minus the height, so the
height-3 ground drawn at z 29-30 is map row 26, and the height-2 ground drawn at z 27-28 is row 25.)
- Along Route 114's east edge (the line x = 40) the map's ground is at **height 2** from z 27 to z 29 (the tree
  tile 39 row 25, then a strip of plain ground) and then jumps to **height 3** at z = 29 (tile 39, row 26).
- East of the edge there is no map, so the belt is drawn. The belt takes its edge heights from the map's corners,
  so its edge runs in **one straight slope from (z 27, height 2) to (z 29, height 3)** (belt triangle 12057 on
  Route114_03, 8473 on Route114_05). For those 2 tiles the belt's edge is up to 1 tile **above** the map's edge.
- Nothing closes the space between them: **0 triangles stand in the line x = 40** anywhere along Route 114 on
  these pictures (no edge wall, in the map's files or the belt). The height-3 ground's north edge (x 38-40, z 29)
  has no step face under it either (0 triangles in the line z = 29 for x 37-41).
- So the camera looks **under the belt's raised edge into the empty space beneath the belt**: the sky colour.
  **Size:** a triangle in the line x = 40, 2 tiles long and 1 tile high (corners at z 27 height 2, z 29 height 2,
  z 29 height 3). The open edges that outline it (drawn mesh, exact): belt (40, 2, 27) -> (40, 3, 29); tree-cell
  ground (40, 2, 27) -> (40, 2, 28); ground (39, 3, 29) -> (40, 3, 29). **CONFIRMED** (the rasterised mesh is
  empty on 765 of the 1935 box pixels, exactly the wedge).
  Crops: `crops/b05_Route114_03_hole_1823_720.png`, `crops/b05_Route114_05_hole_1611_324.png`.

### Route 114 (0_29) west edge, x 0, rows 14-23 (Route114_02, Route114_04, Route114_05, batch 05)
- Route 114's west edge does have walls down to height 0 over most of its length (x = 0: z 15-22, 23-28, 29-39,
  40-50, 8 to 16 triangles per quarter tile). **There is no wall at z 22-23 and z 28-29** and none north of z 15.
- **Route114_02, 2 px at picture 187,548:** exactly at the missing piece z 22-23. The map's ground there (height
  2, open edge (0, 2, 22) -> (0, 2, 22.5)) and the belt's edge (height 2.58) do not meet; nearest open edges
  0.293 tiles apart (150/512), the opening across the line of sight 0.97 tiles. **CONFIRMED** (mesh empty there).
- **Route114_02, 5 px at picture 268,258:** at z = 15, heights 4-5: the map's cliff face across x 0-1 (z = 15,
  heights 4-7) ends at x = 0 with an open side (edges (0, 4, 15) -> (0, 5, 15)); the map's edge wall pieces in that
  spot (39 triangles at x = 0, z = 15, heights 0-5) have **no area at all** (both corners at the same z), so they
  draw nothing. The belt there climbs from height 3.5 (x = -1) to 7 (x = 0) and its own upright pieces at x = 0
  stop at z 15.01. Opening seen just west of x = 0 at height 4.2. **CONFIRMED** empty in the mesh; exact width not
  measured (only one side has an open edge near the line of sight).
- **Route114_04 (9 px) and Route114_05 (3 px), top left:** inside the belt west of the map, belt cells x -2..-1,
  z 13.5-14.5. The belt has an upright step face along z = 13.5 (x -3 to 0) whose top stops at **height 3**, but the
  belt ground behind it at x = -1 is at **height 3.5**: a 0.5-tile slit between the face's top and the ground
  (open edges (-1, 3, 14.5) and (-1, 3.5, 14.5), exactly 0.500 tiles apart). **CONFIRMED.**

### Ever Grande City (0_8), the sea cliff at tile x 27, drawn at z 66-70 (EverGrandeCity_10 161 px, EverGrandeCity_11 30 px, batch 01)
- The cliff here is 8 tiles high. Its front face stands in the line z = 68 (x 26-27, heights 0-8; at x 27-28 it
  is cut in a staircase of triangles). Its slanted corner pieces start at **x = 27** (x 27-27.5) and rise from
  (27, 4, 68) one tile up for every tile south, to (27, 6.5, 70.5).
- In the side line **x = 27**, between height 4 and height 7, the front face's side edge (x 27, z 68) and the
  corner pieces' west edge (from (27, 4.25, 68.25) up to (27, 5.25, 69.25) and on) are joined only at their lowest
  corner (27, 4, 68). **Nothing fills the wedge between them**: the only triangles in the line x = 27 are at
  heights 7-8. The low "run-on" ground under the terrace (height 3.87 and 4.88) also stops at x = 27.
- **Size:** a wedge in the line x = 27 that opens from a point at height 4 to about 1 tile wide at height 5 and 3
  tiles wide at height 7. The gap test's two boxes are the parts seen past the cliff on each picture: nearest open
  edges 1.315 tiles apart (EverGrandeCity_10) and 0.25 tiles apart at (27, 4.25, 68-68.25) (EverGrandeCity_11).
  **CONFIRMED** (mesh empty on 166/240 and 32/56 box pixels).
  Crops: `crops/b01_EverGrandeCity_10_hole_1572_246.png`, `crops/b01_EverGrandeCity_11_hole_1083_246.png`.

### Route 104 (0_19) north end, tiles 38-39, row 0: a missing ground tile at the Rustboro seam (Route104_01 91 px, Route104_03 16 px, Route104_05 1 px, batch 02)
- **Route 104 tiles 38 and 39 in row 0 (x 38-40, z 0-1) have no ground at all**: no triangle of Route 104 in any
  layer (ground pages, tree pass, models) has its centre there. Tile 37 row 0 has its tree-cell ground (height 0),
  and tiles 38-39 have theirs from row 1 on. Rustboro City (0_3, north of the seam) ends at z = 0 (its tree-cell
  ground edge (38, 0, 0) -> (39, 0, 0) is open), and the belt starts at x = 40.
- So there is a **2 x 1 tile hole in the ground** right at the seam, partly hidden by the tree cards of row 0-1.
  Through it nothing is drawn (below the ground there is nothing), so the sky colour shows between the trees.
- Route104_01 (91 px): seen between the tree card at tile 38 row 1 (height 0.76-1.62) and Rustboro's ground edge;
  1.74 tiles apart. Route104_03 (16 px) and Route104_05 (1 px): the same hole seen between tree cards of tiles 37
  rows 2-4. **CONFIRMED** (mesh empty in all three boxes; the missing ground is exact: 0 triangles).
  Crops: `crops/b02_Route104_01_hole_1556_347.png`, `crops/b02_Route104_03_hole_1442_111.png`.

### Petalburg City (0_0), stop 1, lower left: holes inside the belt's coastline (PetalburgCity_01 210 + 123 + 2 px, batch 00)
- South-west of Petalburg (belt cells x 1-5, z 30-35) the belt has a **diagonal coastline**: land at height 0 to
  the north-east, sea at height -1 to the south-west, stepping one tile per row.
- Each step is built from: the land tile (height 0), a step face down to the sea in the line x = k (sheared: from
  (k, -1, z) to (k, 0, z+1)), a face down along its south side, and a **corner piece whose middle corner is at
  half height (-0.5)**, e.g. (4, -0.5, 32.5).
- At each step the land tile's east side is left open in a **triangle 1 tile high and 1 tile long** in the line
  x = k: between the land's edge (k, 0, z) -> (k, 0, z+1), the next step face's sloping edge, and the corner
  piece, which only reaches height -0.5 there. Measured: open edges 0.612 tiles apart at (4, 0, 33) / (4.25, -0.5,
  32.75) (210 px hole, x = 4) and 0.707 tiles at (2, 0, 31) / (2, -0.5, 30.5) (123 px hole, x = 2); the 2 px
  hole is the next step (x 4, z 34). The holes repeat every step along this coast; the two big ones are the steps
  nearest the camera. **CONFIRMED** (mesh empty on 523/600 and 154/176 box pixels).
  Crops: `crops/b00_PetalburgCity_01_hole_179_991.png`, `crops/b00_PetalburgCity_01_hole_126_890.png`.

### Route 115 (0_30), belt north of the map at x 16, z -4 to 1 (Route115_00 five holes 1-14 px, Route115_02 6 + 1 px, batch 05)
- Here the belt climbs steeply (height 1 to 8) as **thin terraces** between x 16 and x 17. Two neighbouring belt
  strips cut the same climb into steps of **different widths: 1/6 tile** (edges at x 16.167, 16.333, 16.5) **and
  1/7 tile** (edges at x 16.143, 16.286). Their edges do not meet: at height 2, z -2 the two step edges are
  **0.024 tiles apart (12/512 tile)** - a hair crack, seen as 1-2 px dots (three of the Route115_00 holes and the
  6 px Route115_02 hole: 0.022 tiles).
- The rest of the climb up to height 8 is filled with long fan triangles from the corner (16, 1, -4); several have
  no area at all (two corners the same). Next to that corner, a wedge opens between two fan pieces that only touch
  at (16, 1, -4) (14 px hole) and at (16, 1, -3) (1 px on Route115_02); one hole (2 px) is 0.977 tiles between a
  1/7-step face at x 16.143 and the corner fan. **CONFIRMED** (mesh empty in every box).
  Crop: `crops/b05_Route115_00_hole_981_256.png`.

### Mossdeep City (0_6) south edge at the Route 127 seam, tile 3, drawn at z 41-42 (MossdeepCity_06 36 px, batch 01)
- Mossdeep's ground at tiles 3-4 next to its south edge is a **diagonal ramp** from height 2 (x 3) down to height 1
  (x 4). Its south end is a slanted line: (3, 2, 42) -> (3.5, 1.5, 41.5) -> (4, 1, 41) (it ends as far north as it
  is low).
- Route 127 (0_42), south of the seam, closes its side with a **straight face in the line z = 42** whose bottom is
  the same diagonal heights: (3, 2, 42) down to (4, 1, 42).
- The ramp's end and that face only meet at the corner (3, 2, 42). Between them a **triangle is left open**:
  corners (3, 2, 42), (4, 1, 41), (4, 1, 42) - 1 tile across at x = 4, 0.5 tiles at x = 3.5 (e.g. (3.5, 1.5,
  41.5) to (3.5, 1.5, 42) at the same height). Area 0.71 square tiles. **CONFIRMED** (mesh empty on 41/76 box
  pixels, bordered by exactly these two maps' ground).
  Crop: `crops/b01_MossdeepCity_06_hole_146_863.png`.

### Route 120 (0_35) east edge x 40, drawn at z 85-90, and west edge x 0, z 46-49 (Route120_11 96 px, Route120_04 14 px, batch 07)
- **Same pattern as Route 114's east edge.** On the east edge the map's ground climbs in small steps (height 9.16,
  9.36, 9.64, then 10 from z 87, 11 further south) and has short edge walls only from height 9 up to each step
  (x = 40, z 83-86). The belt's edge goes in **straight slopes from corner to corner**: (40, 9, 85) -> (40, 10, 87)
  -> (40, 11, 89). Where the belt's edge runs above the map's edge (z 87-89: belt rising to 11 while the map is at
  10) the camera looks under the belt; **no wall stands in the line x = 40 south of z 86**. Open edges: map ground
  (39.5, 10, 87) -> (40, 10, 87), belt (40, 9, 85) -> (40, 10, 87), wall top (40, 9.64, 86). Seen past a tree card
  at tiles 37-38. **CONFIRMED** (mesh empty on 97/169 box pixels).
- West edge (Route120_04, 14 px): **0 triangles in the line x = 0 from z 40 to 55**; the belt's edge slopes from
  (0, 9, 46) to (0, 11, 49) next to the map's trees at height 11.4-11.9. **CONFIRMED** empty in the mesh.
- Route120_05 (10 px, right edge): inside the belt east of the map (belt cells 48-50, z 29-30, height 8.5-9): a belt
  slope row whose north edge is off the tile grid (z 28.94-28.97, a little different per tile) leaves the sky open
  next to it. Mesh empty there (**CONFIRMED** opening); the piece it should meet was not traced (not measured).
  Crops: `crops/b07_Route120_11_hole_1748_482.png`, `crops/b07_Route120_04_hole_112_650.png`.

### Smaller ones (batches 00, 05)
- **Route 113 (0_28), Route113_04 (14 px line):** inside the belt east of the map (belt cells 58-59, z 22-23, height
  2). Two belt pieces meant to share a corner have it at **2.002 and 2.000** (corners (58, 2.002, 23.002) and
  (58, 2, 23.002); also (59, 2.001, 23.001)). The game rounds the belt to 1/512 tile when it draws it, and these
  two still land **exactly 1/512 tile apart** after rounding (re-checked with the rounding, see the note on the
  belt dump below), leaving a hairline crack along z 23. **CONFIRMED** (mesh empty on 14 of 30 box pixels).
- **Mauville City (0_2), MauvilleCity_02 (3 px, top left):** inside the belt north-west of the map (belt cells -13..-12,
  z -11..-10, height 0.8-1.3): two belt slope pieces touch only at the corner (-12, 1.17, -10.1) and open into a
  thin wedge, 0.21 tiles across the line of sight. **CONFIRMED** empty.
- **Route 112 (0_27), Route112_01 (2 px, at the picture's left border):** inside the map near tiles 14-16, drawn at
  z 21-24, heights 6-9 (a cliff top): open edges of the low run-on ground at x = 16 (height 8.93/8.94) and the
  cliff top (16-17, 9, 24). Mesh empty (**CONFIRMED**), but only 2 px at the very edge of the picture; not traced
  further.
- **Not found in the mesh (covered in the dump, not verified):** MauvilleCity_00 (3 px) and MauvilleCity_02 (1 px),
  VerdanturfTown_01 (6 + 4 px), Route111_08 (1 px), Route112_00 (17 px edge area at the picture's bottom edge),
  Route112_04 (4 + 1 px). The dumped ground/belt covers these pixels even at 64 samples a pixel. They may be belt
  trees (not dumped), objects, or the dump and the picture being from different moments. They need a look at the
  pictures by eye.

### Route 124 (0_39) / Route 126 (0_41) seam: steps up with no face (Route124_16 366 px, Route124_17 635 + 358 + 16 px, Route124_15 12 + 4 px, batch 08)
(Positions in Route 124's tiles; the seam is the line z = 80, Route 126 starts south of it.)
- Along the seam, Route 126's first row is **1 tile higher** than Route 124's last row in several places:
  at tiles 49-50 Route 124 is at height 0 (its ground ends at z = 80) and Route 126 is at height 1 (drawn from
  z = 81, because it is 1 high); at tiles 76-78 Route 124 is at height 2 and Route 126 at height 3.
- **Nothing closes the step**: 0 triangles stand in the lines z = 80 and z = 81 (x 47-52) and z = 80-82 (x 75-79).
  At tile 49 even the low run-on ground under Route 126's first row is missing (it lies at x 48-49 and 50-51 only),
  so between z 80 and 81 the camera looks straight through to the empty space under the maps.
- **Size:** a slot 1 tile high and 1 tile deep along the seam; nearest open edges **1.436 tiles** apart
  ((48.75, 1, 81) / (49, 0, 80) on Route124_16; (77, 2, 82) / (76.75, 3, 83) on Route124_17) and 1.5 tiles at
  (50, 0, 80) / (50.5, 1, 81). The small Route124_15 holes (tiles 4-5) and the 16 px one (tile 71-72) are where a
  sloped corner of one map touches the other map's edge at a single point and opens into a thin wedge (0.15-0.26
  tiles across). **CONFIRMED** (mesh empty on 362/441, 630/768, 359/432 box pixels).
  Crops: `crops/b08_Route124_17_hole_1798_866.png`, `crops/b08_Route124_16_hole_1536_849.png`,
  `crops/b08_Route124_17_hole_37_849.png`.

### Mossdeep City (0_6) north part, tiles 48-51, rows 3-7 (Route125_08 1300 px, Route125_07 2155 px edge area, batch 08)
(Positions in Mossdeep's own tiles. Seen from Route 125, so Mossdeep is at the bottom of the pictures, close to
the camera.)
- Tiles 48-51 have ground **4 tiles high**, top drawn at z 7-8 (map row 3). Its east and west sides have walls
  (lines x = 48 and x = 52, from height 0 at z 3 up to height 4 at z 7).
- **Its north side has no face at all**: from the top's north edge (48-52, height 4, z 7) down to the ground in
  front of it (height 0, z 3) there is not a single triangle, and the ground under the raised part is not drawn
  either (only the low run-on ground at height -0.07 to -0.09 reaches to z 4-5 at x < 49.1 and x > 50.9).
- At the bottom of the picture the camera looks down more steeply than 45 degrees, so this north side (which
  leans back at 45 degrees as drawn) faces the camera: you look straight into the empty space under the raised
  ground. **Size:** 4 tiles wide (x 48-52), 4 tiles high. Open edges outlining it: top (51.5-52, 4, 7), side wall
  (52, 0, 3) -> (52, 4, 7) and (48, 0, 3) -> (48, 4, 7). **CONFIRMED** (mesh empty on 1247 of 2158 box pixels;
  the 2155 px edge area on Route125_07 is the same spot cut by the picture's bottom edge).
  Crops: `crops/b08_Route125_08_hole_36_1038.png`, `crops/b08_Route125_07_edge_area_1616_1057.png`.

### Route 127 (0_42) / Route 128 (0_43) seam: 7-tile step with no face (Route127_17 3236 + 545 + 13 px, Route127_16 532 + 188 px, batch 09)
(Positions in Route 127's tiles; the seam is the line z = 80, Route 128 starts south of it.)
- **Same as the Route 124 / 126 seam.** Route 128's first row is **1 tile higher** than Route 127's last row:
  tiles 55-62 Route 127 at height 0, Route 128 at height 1 (drawn from z = 81); tiles 49-51 Route 127 at height 1,
  Route 128 at height 2 (drawn from z = 82).
- Route 128 builds a face down to the lower map only at the ends of its raised strip (small triangle faces at
  x 54-55 and x 62-63 in the line z = 81). **From x 55 to x 62 (7 tiles) nothing stands in the lines z = 80 or
  z = 81**, and nothing at x 48-53 in z = 80 / 82. Route 128's ground edge (55-63, height 1, z 81) is open all
  along.
- **Size:** a slot 1 tile high, 1 tile deep and **7 tiles long** (the 3236 px strip on Route127_17); nearest
  open edges 1.312 tiles apart at (55.5, 0, 80) / (55.5, 0.928, 80.928). At tiles 49-51: 1.414-1.436 tiles
  ((50, 1, 81) / (50, 2, 82)). The 13 px hole is where Route 128's ramp end (x 54-55) slopes down: 0.25 tiles
  between its face and the low ground. The 188 px edge area: the same seam step at x 55, cut by the picture's right
  edge, plus a 0.094-tile slit between Route 127's ground at 0 and its run-on ground at -0.094 (x 55.125).
  **CONFIRMED** (mesh empty on 3234 of 3663 box pixels).
  Crops: `crops/b09_Route127_17_hole_397_849.png`, `crops/b09_Route127_17_hole_42_857.png`,
  `crops/b09_Route127_16_hole_1622_857.png`.

### Ever Grande City (0_8) west edge, tile 0, drawn at z 28-29 (Route128_03, 1620 px edge area at the top of the picture, batch 10)
- Ever Grande's west edge (the line x = 0) stands over the belt here (Route 128 ends further north), and it has a
  tall edge wall from height -1 up to 4-5 at every z from 20 to 40 (40-48 triangles per tile) **except z 28-29:
  0 triangles there**. The walls on both sides end with open sides at z = 28 and z = 29 (edges (0, -1..4, 28) and
  (0, -1..4, 29)).
- So a **slot 1 tile wide and 5 tiles high** is open in the wall; the belt behind it is at height 0 and the
  ground on top is at 2-4, so the camera sees the sky through it. Also 47 wall pieces at z 26 have no area at all
  (harmless, they draw nothing; the other 40 there do draw).
- **Size:** nearest open edges exactly **1.000 tile** apart at three heights (0, 2 and 4). **CONFIRMED** (mesh
  empty; the slot is cut by the picture's top edge, so the gap test counted it as an edge area).
  Crop: `crops/b10_Route128_03_edge_area_1500_0.png`.

### Route 132 (0_47) south edge, tiles 67-68, z 39-40 (Route132_08 825 px, batch 11)
- Route 132's last row here is sea at **height -1** (its ground ends at z = 39); past the south edge the belt is
  at **height 0** from z = 40. The map's own face from -1 up to 0 at the edge (line z = 40) exists only for
  x 66-67 (8 triangles); **from x 67 to the rock slopes at x 69 nothing stands in the lines z = 39 or z = 40**.
- **Size:** a slot about 2 tiles wide, 1 tile high and 1 deep; nearest open edges 1.414 tiles apart ((67, -1, 39)
  / (67, 0, 40)). Pattern A (south edge, map lower than the belt). **CONFIRMED** (mesh empty on 851/1071 box px).
  Crop: `crops/b11_Route132_08_hole_1109_841.png`.

### Route 133 (0_48) coast corners inside the map, tiles 52-55, rows 25-30 (Route133_05 237 px, Route133_07 110 px, Route133_08 94 px, batch 11)
- Here Route 133's land (height 0) meets its sea (height -1) along a stepped diagonal, built from small slanted
  corner pieces and faces. At three corners the pieces **touch at a single point and open into a wedge**:
  at (52, 0, 30) (Route133_05: between the land tile's north edge (52-53, 0, 30) and the corner face in the line
  x = 52 from (52, -1, 29) to (52, 0, 30); opening 0.98 tiles across the line of sight), at (53, 0, 27)
  (Route133_08, 0.20 tiles) and at tiles 54-55, z 27-28 (Route133_07: 1.145 tiles between (54.75, -0.25, 27.75) and
  (55.3, -1.09, 27.2)). Same kind of mistake as the belt's coastline steps (pattern D), but inside the map.
  **CONFIRMED** (mesh empty in all three boxes); the exact missing piece was not traced.
  Crops: `crops/b11_Route133_05_hole_146_988.png`, `crops/b11_Route133_07_hole_1639_423.png`.

### Victory Road 1F (24_43), rounded rock at tiles 12-15, drawn at z 18-22 (VictoryRoad_1F_05 41 px, VictoryRoad_1F_04 17 px, batch 17)
- In the real picture these show as **small black notches** in the rock face (caves clear to black).
- The rock here is built from many small sloped pieces. At x = 15 the side of one sloped piece is open from
  (15, 1.9, 20.9) up to (15, 3, 21.75), and the next pieces to the east only start at x 15.25-15.75; the low ground
  edge at height 1.3-1.7 (z 19.3-19.7, x 14-15) is open too. Nearest open edges **1.535 tiles** apart (1F_05)
  and **1.313 tiles** at tile 13, z 18.9-19.5 (1F_04). **CONFIRMED** empty in the mesh; the exact missing piece
  was not traced (the rock has too many small pieces to name one).
  Crops: `crops/b17_VictoryRoad_1F_05_hole_375_87.png`, `crops/b17_VictoryRoad_1F_04_hole_873_46.png`.

### Caves and rooms: areas at the picture's edges (batches 17-18, INFO)
- In caves and buildings nothing is built beyond the outer walls, so where the camera sees past a room's north
  wall (top of the picture) or past its side, the clear colour shows. The gap test lists these as edge areas
  (Victory Road 1F/B1F/B2F 702-14513 px at the top edge, New Mauville Inside 16387 px; 40+ screen-sized ones of
  20,000 px or more in Seafloor Cavern, Cave of Origin, Shoal Cave, Victory Road). The mesh is empty there because
  there is no map there - **this is not a crack**; whether the black/void look past a cave's top wall is wanted is
  a design question, not a geometry mistake. Areas of 20,000 px or more are listed but not analysed.
- Tiny ones at the bottom/right edge (Shoal Cave 2 px and 26 px) are the same: empty space past the room's edge.

### Petalburg Woods (24_11) north edge, row 0, tiles 12-13 and 16-17: no ground under the top of the trees (PetalburgWoods_01 697 + 57 px, PetalburgWoods_03 271 px, PetalburgWoods_00 103 + 39 + 27 px, PetalburgWoods_02 49 + 14 px, batch 15 re-run)
- **Same as Route 104 tiles 38-39 row 0.** Row 0 (z 0-1, the map's first row) has ground at tiles 10-11 and 18-19
  (tree pass) and 14-15 (ground page), but **tiles 12-13 and 16-17 have no ground triangle at all**. These are
  the top row of 2 x 2 trees whose tree cards stand at row 1 (tree cards at tiles 12-13 and 16-17, row 1); the
  ground under them starts at row 1. Nothing stands in the line z = 0 either (0 triangles, x 10-20), and the belt
  north of the map is flat at height 0 and ends at z = 0.
- So you look between the tree cards straight down through a **2 x 1 tile hole in the ground** (twice). Open
  edges: belt (13, 0, 0) -> (14, 0, 0); Woods ground (14, 0, 0) -> (14, 0, 1); tree-cell ground (13, 0, 1) ->
  (14, 0, 1). **CONFIRMED** (mesh empty on 743 of 984 box pixels on PetalburgWoods_01; 420 of 420 on _03).
- **Pattern F** now has two maps: Route 104 (tiles 38-39) and Petalburg Woods (12-13, 16-17), both at row 0 under
  the top half of a tree. Worth checking every map whose row 0 has trees.
  Crops: `crops/b15_PetalburgWoods_01_hole_127_348.png`, `crops/b15_PetalburgWoods_03_hole_316_70.png`.

### Mt Chimney (24_12) east edge, tiles 38-39, drawn at z 45-48 (MtChimney_05 105 px, batch 15 re-run)
- Mt Chimney's ground at its east edge (x 40) slopes from height -1 (z 46) to -2 (z 45); the belt past the edge
  is at **height -2**. The map's sloped edge piece ((40, -2, 45) -> (39, -1, 46)) is open and **0 triangles stand in
  the line x = 40 from z 40 to 50**: the space under the slope is open to the side. Pattern A. **CONFIRMED** (mesh
  empty on 116 of 255 box pixels). Crop: `crops/b15_MtChimney_05_hole_1648_844.png`.

### Mt Pyre 1F-6F (24_15-24_20): the same tiny model cracks on every floor (1-6 px each, 27 holes, batch 15 re-run)
- At the same spots on each floor (tiles 10-13, rows 1-12, heights 0.0-1.3, and tile 0-6, rows 2-6) the pieces of a
  repeated model do not meet: gaps of **0.062 tiles (1/16 tile)** between pieces at heights 0.6-1.3 (e.g. Mt Pyre 2F
  tiles 10-12 row 2), and sub-pixel slits at heights 0.0-0.35 (tile 12, rows 2-12). Each shows as 1-6 single pixels.
  **CONFIRMED** empty in the mesh at every one. Low priority (pattern H), but fixing the one model fixes all six
  floors.

### Mt Pyre Summit (24_22) south edge and stepped rock at tile 19 (MtPyre_Summit_04 1461 px, _05 674 + 124 px, _02 106 px, _03 84 px, batch 16 re-run)
- **South edge (pattern A, like Route 132):** the map's last row is at **height -5** (ground drawn at z 31-32,
  tiles 0-3 and tile 49), and the belt past the south edge is **higher, at -4**, starting at z 33. Between the
  map's edge (x 0-4, height -5, z 32: open) and the belt's edge (height -4, z 33: open) nothing closes the step,
  so you look into the space under the belt. **Size:** a slot 1 tile high and 1 deep along at least tiles 0-3
  (1461 px on Summit_04) and at tile 49 (674 px on Summit_05). **CONFIRMED** (mesh empty on 1896 of 7562 box px).
- **Stepped rock at tile 19, drawn z 14.5-15.5, heights -0.5 to 1 (pattern E):** four small corner pieces of a
  stepped slope meet around (19.5, 0.25, 15.25) without touching: edges (19.25, 0.25, 15.25) -> (19.5, 0, 15),
  (20, 0, 15) -> (19.75, 0.25, 15.25), (19.75, 0.25, 15.25) -> (19.5, 0.5, 15.5) and (19, 0.5, 15.5) ->
  (19.25, 0.25, 15.25) are all open: a **diamond-shaped opening about 0.5 tiles across**. Seen from three stops
  (84-124 px). The small ones at tiles 26-27 rows 14-15 (1-13 px) are the same kind of corner wedge (0.15-0.25
  tiles). **CONFIRMED** empty in the mesh.
  Crops: `crops/b16_MtPyre_Summit_04_hole_150_791.png`, `crops/b16_MtPyre_Summit_05_hole_361_176.png`.
- Not found in the mesh (covered in the dump; not verified): Aqua Hideout 1F/B1F/B2F (1-77 px; the 77 px one on
  B2F is over a model), Mt Pyre Summit 158 / 8 / 4 px. Mt Pyre Exterior edge areas at the top right (2480 and
  12715 px) are empty in the mesh: the space beyond the map's north-east corner.

### Artisan Cave B1F (24_99), west side of a raised ramp at x 17, drawn at z 25-29 (ArtisanCave_B1F_03 1471 px, batch 20)
- A raised part of the cave (top at height 3 for z 25-27, a ramp from height 1.94 up to 2.5 along z 25-28.75) ends
  on its west side at **x = 17**: all its pieces have open edges in that line, e.g. top (17, 3, 25) -> (17, 3, 27),
  ramp (17, 1.94, 24.94) -> (17, 3, 25.75) and (17, 2.06, 25.56) ... (17, 2.5, 28.75). West of it the floor is at
  height 0.93 (run-on ground, open edge at x = 16).
- **0 triangles stand in the line x = 17 from z 24 to 29**: the side of the raised part is simply not built, an
  opening about 1-2 tiles high and 4 tiles long (pattern E). Seen at the picture's left edge (it reaches the
  edge). **CONFIRMED** (mesh empty on 1983 of 8946 box pixels).
  Crop: `crops/b20_ArtisanCave_B1F_03_hole_189_673.png`.

### Safari Zone South (26_3), raised tile 24, row 3 (SafariZone_South_00 190 px, SafariZone_South_02 187 + 6 px, batch 21)
- Tile 24 (x 24-25) has ground at **height 1** drawn at z 4-5 (map row 3). Its **north side** (line z = 4, x 24-25)
  and its **east side** (line x = 25, z 4-5) have **no face at all**: 0 triangles in the line z = 4 (x 22-27) and in
  x = 25 (z 1-6). In front of it the ground is at height 0 (and the run-on ground at -0.07), whose edges at x = 25
  are open too. Open edges: (24, 1, 4) -> (25, 1, 4), (25, 1, 4) -> (25, 1, 5), (24.5, 0, 3) -> (25, 0, 3).
- So a 1-tile-high opening shows beside and behind the raised tile (pattern C/E). **CONFIRMED** (mesh empty on 216
  of 242 box pixels). The 1-3 px dots at tile 23 rows 1-3 are a corner wedge next to it.
  Crop: `crops/b21_SafariZone_South_00_hole_1373_423.png`.

### Safari Zone Northwest (26_0) north edge, tiles 19-21 (SafariZone_Northwest_02 463 px, _03 471 px, batch 21)
- On the map's first row (drawn at z 4-5, height 4-5) the map's ground has a **notch**: corner pieces at tiles
  20-21 slope down from (21, 5, 5) to (20, 4, 4). The belt's edge along the map's north edge goes in straight lines
  between the map's corners, (19, 5, 5) -> (20, 5, 4) -> (21, 5, 5), i.e. it does **not** follow the notch.
- Between the notch's open edges ((20, 4, 4) -> (20.5, 4.5, 4.5) -> (21, 5, 5), and (20, 4..5, 5)) and the belt's
  edge nothing is built, so you see through under the belt (pattern A). **CONFIRMED** (mesh empty on 546/1200 and
  561/1200 box pixels). Crop: `crops/b21_SafariZone_Northwest_02_hole_1106_14.png`.

### Southern Island Interior (26_10), row 0 under the trees: missing ground again (SouthernIsland_Interior_00 131 + 124 + 80 + 60 px, _01 27 + 20 + 15 + 12 px, batch 22)
- **Pattern F, third map.** The empty-tile scan finds 7 tiles in row 0 with nothing drawn over them: **tiles 0-1,
  4-5, 22-23 and 26**. They are the top row of the trees whose cards stand at row 1 (tree cards at tiles 1-2, 5-6,
  21-22, 25-26); the belt north of the map is flat at height 0. Every hole on these pictures sits exactly there,
  seen between the tree cards. **CONFIRMED** (mesh empty in each box; 0 triangles over those tiles).
  Crops: `crops/b22_SouthernIsland_Interior_00_hole_619_348.png`, `crops/b22_SouthernIsland_Interior_00_hole_1329_348.png`.
- Southern Island Exterior (1-5 px each, tiles 5-7 row 14 and 19-22 row 15-16): thin slits between a tree card's
  foot and the ground beside it, heights 3.2-3.9. Low priority. Battle Frontier Outside West (37-38 px, tiles 23 and
  30, rows 37-42): ground pieces at very different heights (-3.1 / 0 and -2.1 / -1.3) with open edges between
  them; **CONFIRMED** empty, not traced further. Safari Zone Southeast (9-19 px, belt cells 42-49, z 4-5): small
  wedges inside the belt (pattern D).

### Rooms in batch 24 (Battle Frontier rooms, Trainer Hill): dotted 1-2 px lines (low priority)
- Trainer Hill 1F-4F (26_61-26_64): the **same spots on every floor**: a row of single pixels along tile 14, rows
  8-15 (height 0-0.4, the floor's edge next to a step) and 1-2 px at tile 6, rows 1-4 (heights 0.3-2, the edge of a
  stair). Battle Frontier Scott's House (26_46): a dotted line along the model at tile 0, rows 4-7 (heights 0-1.3).
  Ranking Hall and Reception Gate: single pixels at tiles 0, 8, 20-21, 31-32 row 3-4.
- In each the rasterised mesh leaves the pixel empty (**CONFIRMED**), as a hairline between two edges that do not
  quite meet. Each shows as single pixels that come and go. Fixing the shared piece (the Trainer Hill floor edge
  and stair, the Scott's House model) would fix all floors at once.

### Town buildings (batches 25-26): only pixel-sized ones
- Fallarbor Battle Tent Battle Room (5_3), 35 px at the model on tile 10, row 8 (height 1.33): an opening along the
  model's edge, **CONFIRMED** empty in the mesh, not traced further. Everything else in these rooms is 1-7 px dots
  along model and floor edges (46 in batch 26). Oldale Town House 1 and Safari Zone Rest House show the same
  9 single-pixel dots at the same picture spot (tile 0, row 6 model); the mesh covers those, so they are not
  explained (not verified).

### Houses (batches 25-27): the same dotted line on the left wall in many houses
- Petalburg House 1 and 2, Wally's House, Mauville House 1 and 2, Slateport House, the Name Rater's House (9 single
  pixels each, at the same picture spot) and Oldale House 1 / Safari Zone Rest House (same spot): a model at
  **tile 0, rows 5-6** (the room's left wall, heights 0.67-1.33) has its **top edge open along x = 0, height 2,
  z 5-7**, with nothing beyond it (the space outside the room). Along that edge the rasterised mesh leaves single
  pixels empty (Petalburg House 1: **CONFIRMED**, 2 of 4 samples empty per pixel); in Oldale House 1 and the Rest
  House the mesh covers them (not verified there). A thin dotted line of the clear colour along the top of the left
  wall, in every house built from this layout.
- Battle Tent battle rooms (Fallarbor 5_3 and Slateport 9_4): the same 35 px opening at the model on tile 10,
  row 8 (height 1.33) in both: one shared model. **CONFIRMED** empty in the mesh.
- Petalburg Gym (8_1): 333-339 px areas at the picture's top edge along models at tiles 0-7 (heights 0.6-1.1), one
  per room of the gym; 67 dots in all. The edge areas are the space past the gym's rooms (rooms, INFO).

### Mossdeep Gym (14_0), tile 25, row 24: one floor tile with nothing drawn (MossdeepCity_Gym_02 643 px, batch 29)
- Tile 25 row 24 (x 25-26, z 24-25; the room's last column) has **no triangle at all**: not the floor (height 0),
  not the run-on ground (-0.07, which stops at z 23.93 and starts again at z 24.93). Its neighbours have floor at
  height 0 on three sides: tile 24 row 24, tile 25 rows 23 and 25 (their edges toward it are open: (25, 0, 24) ->
  (25, 0, 25), (25, 0, 25) -> (26, 0, 25), (26, 0, 24) -> (25, 0, 24)).
- So the gym floor has a **1 x 1 tile hole** at the room's east side, seen as a 643 px patch of the clear colour.
  **CONFIRMED** (mesh empty on 813 of 897 box pixels). Not verified: whether that map tile is meant to be a wall
  or void tile (the room's outer void around it is also empty: 616 empty tiles in the gym's 26 x 36 grid, almost
  all along the walls). Worth a look in the map's layout.
  Crop: `crops/b29_MossdeepCity_Gym_02_hole_1528_291.png`.
- The other Mossdeep Gym holes (37 px at tiles 9-10 rows 1-5, 21 px at tile 6 rows 27-29) are openings along
  models at heights 0-1.5 (**CONFIRMED** empty, not traced). Lilycove and Mossdeep houses repeat the 9-dot left
  wall line (see "Houses").

### Special rooms (batches 30-33), INFO
- **S.S. Tidal rooms (25_43)**: large enclosed "holes" (1000-11,500 px) between the cabins. The cabins share one
  map with empty tiles between them; the mesh is empty there because nothing is built between cabins (the same as
  the black space around any room). Not a crack; whether that space should look black or be walled off is a
  design question (not verified against the original game).
- Trade Center (31 px at tiles 10-11 row 7), Battle Pyramid squares (up to 6 px), Trick House puzzles, Secret Bases
  and Contest Halls: small openings along models, **CONFIRMED** empty in the mesh, not traced.

### Battle Frontier rooms re-run (26_15-26_38, one room per game run; results `frontier.json` / `frontier.md`)
- **22 of the 24 rooms checked** (geometry and gap-test holes). Two could not be: **Battle Tower Multi Partner
  Room** (26_15: the picture is black and the room is not in the mesh dump) and **Battle Pike Room Normal** (26_37:
  no picture at all, not in the dump). Both hang without a challenge running; not verified.
- **Holes in the pictures: only pixel-sized ones.** Battle Tower Multi Battle Room (26_17), 10 px at the room's
  front right, beside the model on **tile 10, row 8 (height 1.33)**: the same opening as in the Battle Tent battle
  rooms of Fallarbor and Slateport (35 px there, same tile and height), so **one shared model** leaves it open in
  at least three rooms. **CONFIRMED** empty in the mesh. Crop: `frontier/crops/b02_BattleFrontier_BattleTowerMultiBattleRoom_00_hole_1393_787.png`.
  Battle Dome Battle Room (26_21): 1 px, CONFIRMED empty, not traced.
- **Battle Pyramid Floor (26_26), 6 holes of 1-15 px: not holes in the world.** They sit inside a person's sprite
  (gaps in the sprite's own picture, black showing through between its pixels), not in the 3D ground; the mesh is
  "empty" there only because people are not part of the mesh dump. INFO. Without a challenge the room builds only
  one 8 x 8 square of floor and the rest is black (the floor squares are put together when a challenge starts);
  that is how the room is meant to look outside a challenge as far as the mesh shows (not verified in a challenge).
- **Large black areas round every room** (edge areas of 90,000 to 1,440,000 px): the space outside the room, as in
  every other room (INFO). Battle Pyramid Top: the black above and at the corners is the space past the map; the
  orange sky picture inside the map is drawn.
- **Checker (no picture needed):** per room 2-7 visible CONFIRMED groups, all small: model-on-model overlaps of
  0.1-0.4 square tiles (z-fighting) along walls and counters (Battle Arena Lobby tile 16 row 10, Battle Tower Multi
  Battle Room tiles 0 and 10 rows 2 and 8, Pike Three Path Room, Pike Room Final, Pike Lobby, Factory Lobby) and
  1/64-1/23 tile cracks between the floor and models at the floor's height (Battle Arena Corridor tiles 3, 13-15
  rows 5-9, Pyramid Lobby tile 14 row 10). The two close-ups made (Arena Corridor, Pyramid Lobby) show nothing
  open by eye: another surface lies right behind those cracks. Low priority. No SUSPECTED findings.

### Extra stops at row 127 of Route 111 and Route 119 (res1080_extra, 4 pictures)
- The plan's warp coordinates only reach row 127, so the far south of Route 111 (0_26) and Route 119 (0_34) got
  4 extra stops at row 127 (tiles 15 and 24 of each). **No hole and no opening at the picture edges on any of the
  4 pictures** (gap test version 3); the pictures show the normal ground, trees, water and buildings. The two maps'
  geometry was already checked in full in batches 04 and 06 (the checker reads every tile, not just the stops).
  Not verified by picture: the last rows of both maps (both are 140 rows long; standing at row 127 the camera shows
  only about 4-5 rows further south, so roughly rows 132-139 are in no picture). The checker covers those rows.

### Note on the belt dump (tool accuracy, checked 2026-11-30)
- The game writes the belt (far ground ring) dump **before** it rounds the belt's corners to 1/512 tile for drawing
  (`voxel_gl.c`: `WJPC_DUMP_BELT` writes the vertices, then `MeshSetQuantised` rounds the copy it uploads). The
  maps' own dumps are written after rounding. The hole checker now rounds the belt the same way before drawing it
  (`holecheck.py`, `BELT_QUANTISE`). All 63 earlier holes whose explanation involves the belt (77 checked spots,
  batches 00-22) were redone with the rounding: **no verdict changed** and no measured gap moved by more than
  0.003 tile (the Route 113 hairline reads 0.0020 instead of 0.0013 tile: exactly 1/512). Details:
  `belt_recheck.md`.

### Route 113 complete inspection (deep run: 228 pictures, 3 camera angles x 2 sizes) - full report `route113_deep.md`
- **No hole in Route 113's own ground** from any picture. All openings are just south of it: **Route 112's west
  edge** below Route 113's tile 60 (no wall where Route 112's ground and the belt beside it differ by up to 1 tile:
  up to 827 px at 1440 / 464 px at 1080 at the Top angle, and 457 px at Angled where the gap test's version-3
  filter dropped it; pattern A), and **the belt south of tiles 51-60** (a
  smooth belt slope meeting belt steps with a triangle open, up to 658 px; dotted hairlines 1/512 and 0.02 tile wide
  along the rock steps, up to 155 px; pattern D). The earlier Route 113 hairline (belt corner 1/512 off) is one of
  them and shows at Top and Angled, both sizes.
- **Both green wedges (fill_poke, tiles ~39.6 and ~43.6, map row ~9) show from all three camera angles at both
  sizes** (up to 2,441 px at 1440), confirmed pixel by pixel from the shapes with each picture's own camera.
- Not seen in any picture: the Fallarbor seam step, the Route 112 seam slits (behind trees), the hairline model
  cracks at tiles 32-35, the 1/32 cracks, T-junctions; z-fighting cannot be judged from stills. At the Low angle
  the sky above the horizon and the far ring's end are visible (expected, INFO).

