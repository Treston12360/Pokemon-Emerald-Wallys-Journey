## How to read the differences (notes)

- **Both passes draw the 3D world at the same size.** Every camera file of both passes (1,222 at 1080, all at 1440
  so far) says the frame was drawn at **3840 x 2160** and then saved at 1920 x 1080 or 2560 x 1440 (Brennan's
  settings: resolution 4, antialias 4). So the game samples the 3D shapes at exactly the same points in both
  passes: with the same camera (identical camera matrices in every pair checked), an opening is in both drawn
  frames or in neither. What changes is how the 3840 x 2160 frame is shrunk into the saved picture: at 1080 each
  saved pixel mixes 2 x 2 drawn samples, at 1440 about 1.5 x 1.5. A hairline one drawn sample wide is a quarter of a
  pixel at 1080 and nearly half a pixel at 1440, so **thin cracks can show more strongly at 1440**.
- "New at 1440": each one is checked against the 1080 camera at the game's own sample points (the line under it):
  so far every new one was open in the 1080 frame too, i.e. present at 1080 but not counted by the 1080 gap test.
- "Gone at 1440": each one (5 px or more) is checked against the 1440 frame at the game's own sample points (the
  1440 belt where it was kept, else the 1080 picture's belt, which is the same mesh with the same camera, map
  places and belt shift). **So far every gone opening that the 1080 pass explained as open in the shapes is still
  open in the 1440 frame**: the hole is in the 1440 picture too, and the 1440 gap test did not count it. Where the
  picture was kept this was checked by eye (Route124_17: the same sky-blue slot at both sizes,
  `crops/res1440/cmp_Route124_17_1440_2240_1040.png` and `..._1080_1680_780.png`).
- **The 1440 gap test misses real holes, including big ones over the sea.** Batch 09: the Route 127 / Route 128
  seam step (3,236 + 545 px at 1080, the second-biggest hole of the whole 1080 pass) is not in the 1440 gap test at
  all - the 1440 picture was not even kept - although the 1440 frame is open on 12,118 of 13,821 drawn samples
  there. Batch 08: the Route 124 / Route 126 seam step (635 px at 1080) likewise (open on 2,322 of 2,921 samples;
  the other step on the same picture was counted, 621 px). **Why was not verified** (the 1440 gap pictures are
  deleted after reading). The 1080 results of batches 00-13 come from gap test version 2; the 1440 pass uses
  version 3, which adds a filter that drops an opening when it shows little more of the clear colour than the
  ring of pixels round it (meant for fogged cave walls). That filter is the likely cause here too, but for these
  two sea seams it is not proven (their gap pictures are gone). **On the deep Route 113 run it is shown**
  (`tools/qa/geometry/gapfilter_probe.py` re-runs the gap test's own steps on the kept gap picture Route113_35, Top
  angle, 1080): the sky-blue slivers of the belt south of Route 113 (about 790 sky-coloured pixels, plainly visible
  in the picture) are found by the void mask, but each is thin, so the 3-pixel ring round it is itself partly
  sky-coloured (antialiasing and shrinking blend the edges): ring 0.28-0.34 against 0.33-0.39 inside, and the filter
  drops every one of them (17 areas in 3 boxes). (Read from the kept JPEG gap picture, so the numbers can differ a
  little from the live run.) Consequence: **a 1440 "no hole" is not proof of no hole**, and the same may hold for the 1080
  batches 14-33 (version 3) and the deep Route 113 run (version 3).
- Holes of 1-4 px come and go with the pixel grid; only 5 px or more are listed one by one.

## New openings explained by hand

- **batch 02, Route104_08 (8 pieces of one line, 7-58 px, 1440 only):** a 1-2 px line along both long edges of a
  sand strip in the belt's sea west of Route 104 (belt tiles -11 to 0, row 39 of Route 104). The strip is at height 0
  and the sea round it at -1; the 1-tile step between them has no face (open edges 1.414 tiles apart, e.g. (0, 0,
  40) and (0, -1, 39)), and the camera sees it almost edge-on, so it is only a thin line of sky. The shapes are open
  there at the 1080 camera's own sample points too (every sample): it was in the 1080 picture as well, not counted
  there. Pattern D (belt coast step). Close-up: `crops/res1440/b02_Route104_08_hole_405_131.png`; the gap test's own
  close-up `/home/claude/qa/res1440/batch02/shots/Route104_08.hole0.png`.
- **batch 06:** the Route 116 / Route 115 stripe matches (7,282 px at 1080, 11,968 px at 1440 on Route116_00), as
  do Route 117's and Route 118's holes. New at 1440: two 15 px lines on Route117_00 at Route 117's north edge, tile
  33, row 0 - the same rock mound whose slope ends 1 tile above the ground (pattern E, deep.md "Route 117"); open in
  the shapes at the 1080 camera's sample points too.
- (Tool note: a 2560 x 1440 picture is 1.5 drawn samples per pixel each way; the hole explanations at 1440 sample
  once per pixel and then 8 x 8 where that finds nothing, so "sub-pixel" there means thinner than a 1440 pixel.)
- **batch 17 / 20 (caves, gap test version 3 in both passes):** Victory Road 1F's rock notches (41 + 17 px at 1080)
  are open in the 1440 frame too but not counted at 1440. Artisan Cave B1F's unbuilt ramp side (1,471 px at 1080)
  is open in the 1440 frame (7,803 drawn samples) but at 1440 it joins the big empty area that reaches the
  picture's edge (595,749 px: the space past the cave), so the gap test files it as "space past the room", not as a
  hole. Both are real and unchanged (deep.md).
- **batch 19:** Sky Pillar Outside, 37 px new at 1440: the shapes cover that spot (it is not in the map or belt
  mesh); not explained (an object or tree not in the dump?), not verified.
- **batch 22:** Battle Frontier Outside West, 53 px new at 1440 (picture _08, top edge): the same ground pieces at
  very different heights at tile 23, rows 35-43 that the 1080 pass found (37-38 px there; deep.md "Southern Island
  Interior" section); open in the 1080 frame too.
