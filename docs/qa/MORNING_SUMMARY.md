# Project QA - what happened overnight (for Brennan)

Branch `qa` (from `polish` v0.12.6). **No game code was changed**: everything below comes from running the real
game (the Windows .exe, 3D on) with its existing test switches, and from separate tools in `tools/qa/`.

## Done
1. **Phase 1 audit** - `docs/qa/PHASE1_AUDIT.md`: what testing exists, what is missing per phase, honest limits.
2. **Implementation plan for your review** - `docs/qa/IMPLEMENTATION_PLAN.md`: 5 small test-only game additions
   proposed (a test camera that can turn, an exact camera dump, a "hold everything still" switch, frame timing per
   map, a texture/light lookup). **Not done** - waiting for your OK. Questions at its end.
3. **Every Hoenn map inspected at 1920x1080**: 503 maps (all cities, towns, routes, caves, underwater, indoors,
   Safari Zone, Battle Frontier, secret bases), 1,227 camera stops at the game's widest zoom, each with a normal
   picture and a gap-test picture (F7: magenta wherever nothing is drawn) and the exact 3D mesh.
   Report: `docs/qa/reports/hoenn_1080/README.md` (largest holes per map with close-ups, every map, one page per map).
4. **Mesh explanation of the holes** (the helper): `docs/qa/geometry/patterns.md`, `deep.md`, `SUMMARY.md`.
5. **Deep Route 113 inspection** (your final goal): 38 stops (every 10 tiles across, 5 down) x your two gap-test
   sizes (1920x1080, 2560x1440) x all three Options camera angles (Top 40, Angled 32, Low 26 degrees) = 228
   pictures plus gap pictures. Enclosed holes on Route 113 are few and small: the biggest is in the far ring south
   of the route near Route 112 (player at tile 63, 15): 353 px at 1080, 658 px at 1440, Top angle; smaller ones
   (up to ~100-150 px) round the same place at the other angles, and small ones at the Route 112 seam (Route 112
   tile 0, rows 8-12). The two green wedges the geometry check found inside the rock (tiles ~39.6 and ~43.6, row
   12) show from every angle at both sizes. **Route 113's own ground has no hole in any of the 228 pictures**; the
   holes seen from it are just south of it - on Route 112's west edge (no wall over a stretch of rows, pattern A)
   and in the far ring (steps and slopes that don't meet, pattern D). Full write-up: `docs/qa/geometry/route113_deep.md`. At the Low angle the far ground visibly ends against
   the sky at the top of the picture (the edge of the world) - SUSPECTED, for you to judge.
6. **Whole Hoenn gap test again at 2560x1440**: running (results added when finished).

## Regression testing is exact here
The same run 5 hours apart gave byte-identical pictures (29 stops). Comparing a new build with approved reference
pictures can be pixel-exact on this machine: any change is real. (References are only saved when you approve them.)

## The main findings (CONFIRMED: really there, from the pictures and the mesh numbers)
The holes come from a few patterns - fixing one pattern in the 3D builder should fix all of its holes:
- **A. Map edge over the far background ring with no wall** - sky shows through. Biggest: Route 115's east edge
  (the long stripe seen from Route 116, 28 rows with no wall), Route 114 east edge, Ever Grande west edge (one tile),
  Route 132 south edge, Mt Pyre summit south edge, Route 120 edges, Safari Zone Northwest north edge.
- **B. Height step at the seam between two maps with no face** - Route 127/128 (a long sky line at a cliff top,
  the biggest single hole: 3,236 px), Route 124/126, Mossdeep/Route 127.
- **C. Raised ground with no back face** - Mossdeep tiles 48-51, rows 3-7 (seen from Route 125), Safari Zone South.
- **D. Gaps inside the far ring** - Petalburg south-west coast, Route 115 north, Route 113 south/east.
- **E. Missing side faces at cliffs and steps** - Ever Grande sea cliff, Artisan Cave B1F ramp side (1,471 px),
  Mt Pyre summit, Route 117 rock mound, Route 118 tree step (a thin sky crack next to a boulder).
- **F. Ground missing under the top row of trees** - Route 104 (next to Rustboro), Petalburg Woods, Southern Island.
- Small repeated cracks: the same 9 pinholes on the west wall of the shared small-house interior (most towns'
  houses), Petalburg Gym, Mt Pyre floors, Battle Tent battle rooms.
- Surfaces drawn on top of each other (flicker): Verdanturf / Route 116 seam, Mossdeep near tile 64 row 14,
  Lilycove Department Store 2F/4F.

## SUSPECTED (for you to judge from the pictures)
- Light blown out: every wall top in the Abandoned Ship cabins glows white; a white building face at the Battle
  Frontier (west); Battle Tent battle rooms.
- Slateport market tent roofs look flat (no texture detail).
- Design questions: Mossdeep Gym tile 25, row 24 has no floor (a black square next to the player); the dark space
  between the S.S. Tidal cabins (black on the original too).

## Could not be checked
- Two Battle Frontier rooms hang when warped into without a challenge (Battle Tower multi-battle partner room,
  Battle Pike normal room). Players only reach them inside a challenge.
- `warp` cannot reach rows past 127 (Route 111/119 are 140 rows); those rows are seen from row 127.
- Performance: this machine draws 3D in software (no graphics card), so frame rates here mean nothing for your PC
  (plan item A4 would let you run it on yours).

## Pictures
Full-size pictures of the top finds (each spot in a red box) are sent separately in the chat.
