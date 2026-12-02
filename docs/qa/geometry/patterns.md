## Patterns: what most of the holes have in common

These are the few kinds of mistake behind the gap-test holes. Fixing one pattern in the builder should fix all the
holes listed under it. (Letters are used in the top-30 list below.) All are **CONFIRMED** from the drawn mesh: the
listed spots are empty when every drawn triangle is filled in with the picture's own camera.

- **A. Map edge over the belt with no wall, where the belt's edge is higher or lower than the map's edge.** The belt
  (far ground ring) takes its edge heights from the map's corners and joins them with straight slopes. Where the
  map's own edge steps up or down inside that span, or the edge simply has no wall, nothing closes the space and
  the camera looks under the belt. Seen at: Route 115 east edge (28 rows with no wall at all, the biggest:
  7282 px), Route 114 east edge (x 40, 771 px), Route 114 west edge (no wall at z 22-23 and z 28-29; zero-area
  wall pieces at z 15 and 18), Route 120 east edge (x 40, z 86-89) and west edge (x 0, z 40-55: no wall at all), Ever Grande west edge
  (wall missing for exactly 1 tile at z 28-29, 1620 px), Route 132 south edge (sea at -1, belt at 0, tiles 67-68),
  Mt Chimney east edge (x 40, z 45-46), Mt Pyre Summit south edge (map -5, belt -4; 1461 + 674 px), Safari Zone Northwest north
  edge (a notch in the map's edge that the belt runs straight over, 463-471 px), Route 112's west edge next to Route
  113 (walls at only 2 of about 17 rows; up to 827 px at 1440, deep Route 113 run). **Route 115's east edge cause
  checked in the game's edge log: no relief cell there (`grid == NULL`), so no wall is ever tried** (deep.md).
- **B. Seam between two maps with a height step and no face.** Neither map builds the face where its neighbour is
  higher or lower right at the seam. Seen at: Route 127 / Route 128 (a 7-tile run at tiles 55-62, 3236 px, and tiles 49-51),
  Route 124 / Route 126 (1-tile steps at tiles 48-50 and 76-78, 358-635 px each), Mossdeep / Route 127 (a diagonal ramp ending on a slant against a straight face, 36 px).
- **C. Raised ground with no north (back) face.** As drawn, a raised block's north side leans back at 45 degrees;
  at the bottom of the screen the camera looks down more steeply than that, so the missing face shows as a big
  hole into the empty space under the block. Seen at: Mossdeep tiles 48-51 rows 3-7 (1300 px and 2155 px from
  Route 125). Route 114's height-3 corner at the east edge also has no north face (part of its hole). Safari Zone South
  tile 24 row 3 (1 tile high: no north and no east face, 190 px).
- **D. Inside the belt: steps and slopes that do not meet.** The belt's own coastlines and climbs leave small
  openings: corner pieces at half height (Petalburg south-west coast, 210 + 123 px; Route 116 north coast, dots),
  two climbs cut into different step widths (1/6 and 1/7 tile, Route 115 north: 0.024-tile cracks), a step face
  0.5 tiles too short (Route 114 west), corners off the 1/512 grid (Route 113 east: 0.002-tile crack), a
  corner-touching wedge (Mauville north-west), an off-grid slope row (Route 120 east). The same kind of corner wedge also
  happens inside maps on sea routes: Route 133 coast corners (tiles 52-55, 94-237 px). Also the belt south of Route
  113 (tiles 51-60): a smooth belt slope ending against belt steps (a triangle 1 tile high open, up to 658 px) and
  corners 1/512 or 0.02 tile apart along the rock steps (dotted light lines, up to 42 dots in one 1440 picture).
  (The belt dump is written before the game rounds it to 1/512; the hole checker now rounds it the same way and
  every earlier belt hole was re-checked: no change.)
- **E. Missing side faces at cliff corners and small steps inside a map.** Ever Grande's 8-high sea cliff (wedge in
  the line x 27, heights 4-7), Route 118's 0.375-high tree-tile step (tiles 33-34 row 6), Route 117's rock mound
  (slope ends 1 tile above the ground, tiles 33 and 36), Mt Pyre Summit's stepped rock (tile 19, diamond opening
  0.5 tiles), Victory Road 1F rounded rock (tiles 13-15), Artisan Cave B1F (side of a raised ramp at x 17,
  z 25-29, not built at all: 1471 px).
- **F. Ground missing under the top row of trees in a map's first row.** Route 104 tiles 38-39 row 0 (next to
  Rustboro), Petalburg Woods tiles 12-13 and 16-17 row 0 (697 + 271 px) and Southern Island Interior tiles 0-1,
  4-5, 22-23 and 26 row 0 (60-131 px) have no triangle at all over them. In every case a tree's card stands at
  row 1 and the tree's ground starts at row 1, so the tree's top row in row 0 gets nothing. **Checked on every map
  done so far** with `emptycells.py` (every tile of every map, results in `emptycells.json`): among all 50 outdoor
  Hoenn maps only Route 104 has such tiles; among the caves and special areas, Petalburg Woods and Southern Island
  Interior. Rooms (Mt Pyre 1F/4F/5F, Aqua Hideout, Safari Zone Rest House) also have empty tiles, but only along the
  room's borders: the black space around a room (not a mistake as far as the mesh shows; not checked by picture).

From the checker (no gap-test picture needed, visible from the usual camera angles):
- **G. Overlapping surfaces (z-fighting, flicker).** Large groups: Verdanturf / Route 116 seam (513 overlaps of
  the two maps' ground near Verdanturf tiles 1-9, row 0), Mossdeep near tile 64 row 14 (286), Ever Grande near
  tile 13 row 61 (28), Route 121 ground under models (tiles 26, 43, 60). In buildings the biggest are
  model-on-model overlaps: Lilycove Department Store 2F and 4F (3.1 and 2.3 square tiles at tiles 8-10, row 6),
  Battle Frontier Outside East/West, Fortree Gym, Dewford Hall, Mt Pyre 1F-3F (one repeated model).
- **H. Model cracks** (Mt Pyre 1F-6F: the same 1/16-tile gaps in one repeated model on every floor, 1-6 px each).
  Model cracks of exactly 1/32 tile (half a texture pixel)**, many in Rustboro (models at height 0.75,
  e.g. tiles 24 row 25, 20 row 54, 31 row 50): the two model surfaces have a surface 0.2-1 tile behind them, so
  they show that, not the sky. Lower priority.

**Seams to look at next (SUSPECTED, from the checker's seam test; not yet seen as holes in a picture except where
noted).** "Open" = sample points along the seam where one map's ground edge has the other's more than 0.05 tile
away and no wall between them; "max" = the biggest height step found:
Route 118 / Route 119 (115 open, max 2.93 tiles), Verdanturf / Route 116 (69 open, max 2.55), Route 127 / Route
128 (139 open, max 2.0; **confirmed hole**), Route 124 / Route 126 (72 open, max 2.0; **confirmed hole**), Mossdeep
/ Route 127 (54 open, max 2.0; **confirmed hole**), Route 126 / Route 127 (48, max 2.0), Route 111 / Route 112
(42, max 2.0), Route 124 / Route 125 (34, max 1.0), Route 111 / Route 113 (24, max 1.39), Route 103 / Route 110
(14, max 1.39), Ever Grande / Route 128 (12, max 1.07), Route 118 / Route 123 (6, max 1.5).
