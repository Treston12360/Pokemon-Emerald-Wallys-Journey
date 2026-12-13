# Route 113 - complete 3D inspection (deep run, 2026-11-30)

**What was looked at.** Route 113 (map 0_28, 100 tiles across, 20 rows) with 38 stops: every 10 tiles across and
every 5 rows down (rows 2-17), each stop photographed at both of Brennan's gap-test sizes (1920x1080 and
2560x1440) and all three Options camera angles (Top 40, Angled 32, Low 26 degrees): **6 x 38 = 228 pictures**,
each with the gap test (the game clears to magenta: anything not drawn shows) and with the 3D shapes the game built
for that frame. Every gap-test opening was explained from those shapes with the picture's own camera, and every
checker finding on Route 113 and its seams (with Fallarbor, Route 111 and Route 112) was looked for in every
picture. Results folder: `/home/claude/qa/deep_route113/`; tables made by the tools: `route113/auto.md`;
close-ups: `crops/route113/`. "Tile, row" are Route 113's own (row 0 = north edge); the game draws ground "as far
south as it is high", so a spot at height h on row r is drawn at z = r + h.

## The short answer

- **Route 113's own ground has no hole.** None of the 228 pictures shows an opening inside Route 113 itself (tiles
  0-99, rows 0-19).
- **All the holes are just south of it**, in the far ground ring (the "belt") south of Route 113's tiles 51-60, and
  on **Route 112's west edge** where Route 112 begins under Route 113's tile 60. They are seen from the stops on
  rows 12-17 between tiles 52 and 74 (pictures Route113_25, _26, _34, _35, _36, _37), looking south.
- **The two green wedges (tiles ~39.6 and ~43.6) are real and show from every angle at both sizes.**
- Everything else the checker listed on Route 113 does **not** show in any picture (details below).

## Holes (CONFIRMED: the drawn shapes are empty exactly there)

| # | where | biggest | seen at (camera angle / size) | cause (pattern) |
|---|---|---|---|---|
| 1 | Route 112's west edge, 7-8 rows into Route 112 (below Route 113's tile 60), height about 5-6 | 827 px (Top, 1440), 464 px (Top, 1080); 457 / 278 sky px at Angled | Top 40 and Angled 32, both sizes (picture Route113_35; at Angled found only by the drawing check below) | **A**: map edge over the belt, no wall |
| 2 | belt, 5 rows south of Route 113's tiles 54-55, height 2-3 | 658 px (Top, 1440), 353 px (Top, 1080) | Top 40 and Angled 32, both sizes; not Low | **D**: belt slope meets belt steps |
| 3 | belt, 4-6 rows south of tiles 55-58, height 2 (a dotted line along the rock's stepped edge) | 155 px (Angled, 1440); 38 px at Low 1080; many 1-6 px dots | all three angles, both sizes | **D**: belt pieces 0.02 tile apart |
| 4 | belt, 3 rows south of tiles 58-59, height 2 (the hairline already found in the 1080 pass) | 71 px (Top, 1440), 59 px (Top, 1080) | Top and Angled, both sizes; not Low | **D**: belt corners 1/512 tile apart |
| 5 | Route 112's west edge, 6 rows into Route 112, height 2-3 | 22 px (Top, 1440), 13 px (Top, 1080) | Top 40 only, both sizes | **A** |
| 6 | belt, 6-8 rows south of tiles 51-54, height 4-5 | 14 px (Top, 1440), 6 px (Top, 1080) | Top 40 only | **D** |

1. **Route 112's west edge (the biggest).** Route 112 starts under Route 113's tiles 60-99. Its west edge (its tile
   0) stands over the belt. Going south from the Route 113 corner, the map's ground and the belt beside it are at
   different heights almost everywhere (map 1.97 / belt 3 at drawn rows 27-28; map 3.97 / belt 4-5 at 30-31; map
   5.97 / belt 5 then 6-9 at 33-43), but Route 112 has an edge wall only at two single rows (drawn rows 29 and 32)
   in that stretch. Where the map is higher than the belt you look down the side of the map into the space under
   it; where the belt is higher you look under the belt. On the pictures it is a sky-blue wedge right at the bottom
   edge beside a dark slot. **Size:** the open side is 0.9-1 tile high (map 5.9 against belt 5) and several rows
   long; nearest open edges 0.07 tiles apart at the top, 0.87 tiles across where the camera looks through.
   Close-ups: `crops/route113/poi/H1_r112_west_2560x1440_angle0_Route113_35.png`,
   `crops/route113/1920x1080_angle0/b00_Route113_35_edge_area_1545_1042.png`. Same kind as Route 114's and Route
   120's edges (pattern A). Not checked: how this edge looks from Route 112's own stops further south (the 1080
   pass's Route 112 pictures did not show it; a Route 112 deep run would).
2. **Belt south of tiles 54-55.** The belt here is a rocky slope built partly as a smooth slope and partly as
   1-tile steps. At the line x = 55 the smooth slope's edge rises from height 2.03 to 3.02 over two rows while the
   step beside it stays flat at height 2: a triangle about 1 tile high and 2 rows long is left open (0 triangles
   close it). Seen as sky-blue slivers along the stepped rock edge. Close-ups:
   `crops/route113/poi/H2_belt_step_2560x1440_angle0_Route113_35.png`,
   `crops/route113/1920x1080_angle0/b00_Route113_36_hole_393_918.png`.
3. **and 4. Hairlines along the belt's rock steps.** Neighbouring belt pieces have corners that should be the same
   but are not: at hole 4 (3 rows south of tile 58) they differ by exactly **1/512 tile** after the game rounds
   them (height 2.002 against 2.000): this is the off-grid belt corner from the 1080 pass. At hole 3 (tiles 55-56)
   they are **0.020-0.023 tile** apart (10-12/512; e.g. z 26.014 against 26.023). Together they show as a **dotted
   light line along the edge of the rock steps**: one 1440 picture (Route113_26, Top) has 42 dots along it. Close-ups:
   `crops/route113/H3H4_belt_hairlines_2560x1440_angle0_Route113_26_380_1120.png` and the 1080 one beside it.
5. **and 6.** Smaller openings of the same two kinds (Route 112's edge with the belt 1.13 tiles higher at 6 rows in;
   belt pieces 0.17 tiles apart further south).

## Holes the gap test did not count (found by drawing every frame from the shapes)

The gap test (version 3) drops thin openings whose surroundings are partly sky-coloured (see `res1440.md`, notes),
so every one of the 228 frames was also drawn from the 3D shapes with its own camera (one sample per 4 x 4 pixels;
`tools/qa/geometry/meshholes.py`, results `route113/meshholes.json`) and every enclosed empty area was compared
with the gap test and with the picture's own colours. **All of them lie in the same two places as holes 1-6**
(nothing new inside Route 113):
- **Hole 1 is also visible at the Angled camera** (Route113_35: 278 sky-blue pixels at 1080, 457 at 1440). The gap
  test found it (463 px in its void mask at 1440) and then its version-3 filter dropped it (inside 0.41 against
  0.35 in the ring round it). Close-up: `crops/route113/meshonly_H1_Route113_35_2560x1440_angle1.png`.
- **More of holes 2 and 6 at the Top camera**: on Route113_35 three slivers along the belt's rock steps south of
  tiles 51-55 show about 790 sky-blue pixels at 1080 (256 at 1440) that the filter dropped (17 small areas, inside
  0.33-0.39 against 0.28-0.34 in the ring). Close-up with the areas boxed:
  `crops/route113/meshonly_Route113_35_1080_angle0.png`.
- At the Low camera a few more slivers of 16-83 sky pixels in the same belt steps (Route113_25, _26, _34).
- The other enclosed empty areas (12-25 per folder) show no sky in the picture: belt trees (not in the mesh dump)
  stand in front of them in the game.
So holes 1, 2 and 6 are bigger and seen from more angles than the gap test alone says; the list of places and
causes does not change. Openings thinner than about 4 pixels can still be missed by this coarse drawing.

**Seen only at the Low angle (INFO, not holes):** at Low 26 the camera sees the horizon. The top of every Low
picture shows open sky above the far ground (96 areas at 1080, 101 at 1440, up to 48,000 px): that is the sky,
not a gap; the edge of the world (where the far ring stops) is visible against it. A few dots of 1-23 px just
under the horizon (belt rows 20 and 54 north of the map) are sky seen between distant tree crowns over a ridge
(close-up: `crops/route113/angle2_Route113_31_horizon_400_0.png`). Nothing to fix there as far as the shapes show.

## The earlier findings, one by one

| earlier finding | seen in the pictures? | from which angles / sizes |
|---|---|---|
| **Green wedge at tile ~39.6** (fill_poke: run-on ground poking up inside the rock, drawn z 12.1, map row ~9, height 2.9) | **YES** | all 3 angles, both sizes: 15 of 15 pictures where it is in view at Top, 11 of 12 at Angled, 10 of 11 at Low; up to 1,022 px at 1080 and 1,714 px at 1440 |
| **Green wedge at tile ~43.6** (same, drawn z 12.1, map row ~9) | **YES** | all 3 angles, both sizes: 13 of 13 at Top, 11 of 12 at Angled, 6-7 of 10-11 at Low; up to 1,453 px at 1080 and 2,441 px at 1440 |
| **Belt corner off the 1/512 grid** (hairline south of tiles 58-59) | **YES** (hole 4; hole 3 next to it is the same kind, 0.02 tile) | hole 4: Top and Angled at both sizes, not Low; hole 3: all three angles, both sizes |
| Route 111 seam (24 open steps in the 1080 pass, SUSPECTED) | **no** | in this run's mesh (Route 113 the map you stand on) the checker finds **0 open steps** at that seam; the 1080 pass's batch 05 mesh gave 24 (max 1.39 tiles). The two dumps' edges there differ; why was not traced. The 94 overlapping ground pieces at the seam are rated hidden from every usual angle in both |
| Fallarbor seam: a 1-tile step with no wall at row ~1-2 (SUSPECTED) | **no** | in view on 8 pictures per angle, no opening found and nothing seen in the close-ups; the checker rates it hidden from every usual angle |
| Route 112 seam slits (0.10 tile, tiles 75 and 99, south edge) | **no** | tree cards cover the spot in every picture (5 and 2 pictures per angle) |
| Hairline cracks between model pieces at tiles 32-35, rows 1-3 (the building's roof edge; 0.0013-0.0016 tile) | **no** | in view on 15-17 pictures per angle, no gap-test dot there; too thin to show at these sizes |
| 1/32-tile cracks at tiles 40 and 86 (rock laid "half a pixel over" flat ground, by design) | **no** | in view on 0-4 pictures per angle; nothing visible in the close-ups |
| Overlapping ground at tile 43, row 9 (z-fighting, 125 small overlaps under the rock) | **not judged** | in view on 5 pictures (Top only); z-fighting flickers only while the camera moves, a still picture cannot show it; the green wedge covers the same spot |
| T-junctions (2,176; and 12 at the seams) | **no** | no gap-test dot at any of them |

Close-ups of the wedges, each shown twice (left: as the game drew it; right: the pixels where the run-on ground is
the front surface, outlined in magenta, found by drawing the 3D shapes with the picture's own camera):
`crops/route113/fill/fill_W1_*.png` and `fill_W2_*.png` (one per angle and size; e.g.
`fill_W2_2560x1440_angle0_Route113_03.png`, `fill_W1_2560x1440_angle2_Route113_13.png`). Plain close-ups of every
spot above from every angle and size: `crops/route113/poi/`.

## What could not be verified

- Moving-camera effects (z-fighting flicker, single pixels that blink at T-junctions): stills only.
- Belt trees are not in the mesh dump; where a hole sits behind a belt tree the game picture is the judge (all
  holes above are in the pictures themselves).
- Route 112's west edge was only seen from Route 113's stops; its full length (south of drawn row 44) and how it
  looks when Route 112 is the map you stand on were not inspected.
- The checker's own numbers (counts of overlaps, T-junctions) come from the frame where Route 113 is the centre
  map; maps built as neighbours can have slightly different edges (see the Route 111 seam line above).
