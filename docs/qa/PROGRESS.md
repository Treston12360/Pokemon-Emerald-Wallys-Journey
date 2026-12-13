# Project QA - overnight progress log (newest at the bottom)

- 21:2x Brennan's answers recorded (Prism paused while he sleeps, Hoenn only, branch `qa` from `polish`).
- 21:31 "im going to bed"; 21:33 scope: every Hoenn map (cities, routes, caves, underwater, indoors).
- 21:3x Prism background-copy fix committed and pushed on `prism` (2bc39267) before pausing Prism.
- 21:3x Phase 1 audit (`PHASE1_AUDIT.md`) and plan (`IMPLEMENTATION_PLAN.md`) written. No game code changed.
- 21:39 Full Hoenn pass started at 1920x1080: 503 maps, 1,227 camera stops, 34 batches of about 5 minutes.
  Batch 0 (cities): every player position matched the plan; 2 pictures with holes (Petalburg City stop 1: a sky-blue
  sliver where a cliff meets the beach, lower left - in the far background ring, not in a map's own mesh; Mauville
  stop 0: 1 pixel). Runner now also saves the background ring's mesh so such holes can be traced to a tile.
- 22:13 Batches 0-5 done (cities, towns, Routes 101-115): 0 player positions off plan, 0 timeouts. Holes so far:
  Petalburg stop 1 (85 px sliver, lower left; far ring area, to re-run with the ring mesh saved), Mauville 0 and
  Mossdeep 6 (1 px / 11 px), Route 114 stops 2-3 (1-2 px pinholes **where the map's west and east edges meet the far
  background ring**, traced to tiles x=0 and x=40). Picture checks: Slateport market tent roofs flat/untextured
  (SUSPECTED), Mossdeep and Ever Grande a few flat areas (to look at).
- 22:20 **Gap test fixed.** The magenta of the F7 test comes out about (255, 35, 255) after the game's haze; the
  first check wanted green < 30 and missed most of it (it saw only the 2 px core of a large sky-coloured wedge on
  Route 114). Fixed, and magenta that runs off the picture edge is now reported too (SUSPECTED outdoors). Batches
  0-5 are being redone. First results with the fix (batch 6):
  - Route 116 (warp 0 31), north edge: a long diagonal sky-coloured stripe from the top of the picture down into
    the trees, where the map meets the sea north of it (stops 0 and 3). Very visible.
  - Route 118 (warp 0 33), tiles 33-34, 7: a thin sky-blue crack between a tree and a boulder (seen from 2 stops).
  - Route 117 (warp 0 32), tiles 33-35, 2-3: small holes (63 px).
- 23:20 Batches 0-9 done (cities, towns, Routes 101-127 so far); every player position as planned, no timeouts.
  Helper's mesh explanation of Route 116's stripe: it is **Route 115's east edge** (tiles x 39-40, rows 52-79) where
  the map's ground (height 0) meets the far background sea (height -1) with **no wall between them for 28 rows** -
  a slit about 1.4 tiles wide (further north the edge wall is there). Details: `/home/claude/qa/geom/deep.md`.
  New visible holes: Route 114 east edge tiles 38-39, row 29 (771 px wedge); Ever Grande City cliff by the sea
  tiles 27, rows 68-70; Route 124 north edge rows 1-3 (up to 635 px); Mossdeep City tiles 52, rows 5-6 (1,300 px,
  sky under a building wall by the water, seen from Route 125); **Route 127 tiles 49-60, rows 2-5: a long
  sky-coloured line where the sea meets a cliff top** (3,236 px).
- 23:50 Caves: the game darkens cave pictures towards the edges, magenta included, so the void beyond a cave wall
  looked enclosed and was counted as holes (false alarms in Granite Cave, Meteor Falls, Rusturf Tunnel). Gap test
  now follows magenta by hue and only counts regions holding a pixel that can only be the test's magenta. Batch 14
  (first caves) will be re-run at the end. Underwater maps (batches 12-13) draw in 3D with seaweed; no holes.
- 00:1x **Gap test v3.** Caves showed many false holes: fog blends cave walls towards the clear colour, so with F7
  the walls turn magenta-ish, and the empty space beyond walls got split into "holes". Now each pixel is judged by
  comparing the normal and the F7 picture of the same frame (where nothing is drawn, only the clear colour
  changes), and a hole must show clearly more of the clear colour than the scene round it. Tested on 8 known
  cases: all 4 real outdoor holes kept (Route 114 east-edge wedge 700 px, Route 118 crack, Ever Grande cliff,
  Petalburg Woods), all 4 cave false alarms gone. Batches 14-16 (caves; 16 was also cut short by a test run that
  shared the Wine prefix - test runs now use their own prefix) will be re-run.
- 00:18 Batches 17-19 (Cave of Origin, Seafloor Cavern, Shoal Cave, Victory Road, Abandoned Ship, New Mauville,
  sealed chamber, island caves) done with gap test v3: no false cave holes; Victory Road 1F two small holes.
  SUSPECTED lighting: in the Abandoned Ship cabins every wall top glows bright white (light blown out along the
  edges). Cave batches 14-16 re-running now.
- 00:53 Batches 14-16 re-run cleanly, 20-22 done (Magma/Aqua hideouts, Mirage Tower, Artisan Cave, Safari Zone,
  Southern Island, Battle Frontier west). New holes: Artisan Cave B1F tiles 16-17, row 28 (1,471 px); Mt Pyre
  summit tiles 19, row 15 and the far ring south of it (up to 1,461 px); Mt Pyre 2F-6F small holes at the same
  model column (x 12) on every floor; Petalburg Woods between trees tiles 13-14, row 1 (~700 px); Safari Zone
  Northwest tiles 19-20, rows 4-5 (463 px) and South tiles 24-25, row 4 (190 px); Southern Island inside, tree
  tiles at rows 1-2. Helper's mesh explanations group the holes into patterns (map edge with no wall down to the
  far ring; height steps at seams between maps with no face; raised ground with no back face; steps inside the
  far ring that do not meet; missing side faces at cliff corners; a missing ground tile) - see geom/patterns.md.
- `warp` takes x and y as s8 (`SetWarpDestination` in src/overworld.c), so rows past 127 (Route 111, Route 119:
  140 rows) cannot be warped to; those stops are now planned at row 127 (the picture still shows ~12 rows south)
  and run after the main pass.
- 01:30 Batches 23-27 done. Battle Frontier rooms: warping into one of them without a challenge running hung the
  game (black screen) and every later stop of batch 23 stayed outside, so the 24 Frontier rooms were re-run one per
  game run: 22 reached (some rooms' own scripts walk the player a few tiles - still the right room), 2 hang with
  no challenge and cannot be inspected by warp alone: Battle Tower multi-battle partner room (black screen),
  Battle Pike normal room (game stops before the first picture). Players only reach these inside a challenge.
- Pattern in small house interiors (Oldale, Fallarbor, Verdanturf, Mauville, Petalburg, Slateport houses, Wally's
  house, Scott's house...): exactly 9 one-pixel pinholes on the west wall model at rows 5-6 - the shared house
  room, so one fix covers them all. Petalburg Gym: the same small holes at x 9 in every room (rows 7, 20, 33 ...).
  Battle Tent battle rooms (Fallarbor, Slateport): one 35 px hole at the model x 10, row 8.
- 01:57 **Full Hoenn pass at 1920x1080 finished**: 503 maps, 1,227 stops (plus the 24 Battle Frontier rooms one
  per run). Report: `docs/qa/reports/hoenn_1080/README.md` (largest holes per map with close-ups, all maps table,
  one page per map in `maps/`). Mesh explanations and patterns from the helper: `docs/qa/geometry/` (patterns.md:
  A map edge over the far ring with no wall; B height step at a seam between maps with no face; C raised ground
  with no back face; D gaps inside the far ring; E missing side faces at cliffs/steps; F ground tiles missing;
  plus overlapping surfaces that flicker and repeated small model cracks). Design questions for Brennan: Mossdeep
  Gym tile 25, row 24 has no floor tile (black square next to the player); the dark space between the S.S. Tidal
  cabins (black on the original too).
- 01:58 Overnight queue running: Route 111/119 row-127 stops, then the deep Route 113 inspection (stops every 10
  tiles across / 5 down, at 1920x1080 and 2560x1440, all three camera angles), then the whole Hoenn gap test again
  at 2560x1440. Helper checks each as it finishes.
- 02:56 Deep Route 113 inspection done (6 runs: 2 sizes x 3 camera angles, 38 stops each). Enclosed holes are few
  and small; biggest in the far ring south of the route near Route 112 (658 px at 1440, Top angle). At the Angled
  and Low angles the sky shows above the horizon at the top of the picture (expected, not counted); at Low the far
  ground visibly ends against the sky. 2560x1440 Hoenn gap pass started.
- 02:4x Disk: deleted my own old scratch test folders in /tmp from the Polish and Prism work (results long
  delivered) - 14 GB free.
- 03:50 **Phase 5 finding: the game renders exactly the same every run here.** Batch 2 (Pacifidlog, Routes
  101-104, Verdanturf; 29 stops) was run again 5 hours later with the same build: every picture is byte-identical
  (same fixed clock, same script timing, software drawing). So a visual regression test can be exact - any changed
  pixel is a real change, nothing to mask (falling leaves, water and people repeat exactly). This holds on this
  test machine; a graphics card can differ by a pixel here and there.
- 2026-12-02 22:49 Brennan: whenever he says to work on Project QA, first go over the Hoenn 3D review and make the
  changes he marked, with before/after pictures in a review page. Written down in `HOENN_3D_REVIEW.md`.
- 2026-12-03 05:3x The Hoenn 3D review's notes were only in Brennan's browser (local storage), so they could not be
  read overnight. The page now saves marks and notes with the page (artifact database `notes`) and uploads the
  browser's notes the next time he opens it. No fixes made from it yet. Still open from the audit: E4 (Route 115
  east edge, two tries rejected) and the small slivers at the two other camera angles (REGION_AUDIT_2D3D.md).
