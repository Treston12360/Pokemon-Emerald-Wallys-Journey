# Project QA tools (Brennan, 2026-11-29)

Automated 3D inspection of the real game. Plan and audit: `docs/qa/`. Progress: `docs/qa/PROGRESS.md`.
These programs only read the game's own test output (test scripts, `winshot`, `WJPC_DUMP_TERRAIN_ALL`,
`WJPC_DUMP_MVP`); they change nothing in the game.

- `map_info.py MAP [--grid]` - a map's warp numbers, size, neighbours, doors, people, passable tiles (game data).
- `plan_presets.py OUT [--maps A,B] [--batch N]` - camera stops for every Hoenn map + test-script batches.
- `run3d.sh EXE OUT BODY [WxH]` - one run of the Windows game under Wine + Xvfb, 3D on; pictures, camera matrix per
  picture, mesh dump. Needs Wine (`/opt/wine-dl/...`), a prefix, Brennan's save/cfg (`QA_SAVE`, `QA_CFG`; tandem
  lines are stripped). Put `wait 120`+ after each winshot.
- `run_all.sh EXE PLAN RESULTS [WxH]` - every batch in turn; restartable; `touch RESULTS/STOP` stops after a batch.
- `gapcheck.py SHOTS OUT.json` - holes (magenta enclosed by the scene) in the F7 gap pictures, full size, close-ups.
- `geometry/` - exact mesh checks (see its README).

## Pictures for Brennan: the whole area loaded (Brennan 2026-12-11 16:56 / 17:02)
"make sure youre loading the full map so that all pictures are accurate on how the area looks with the background and
all" - on this machine (software drawing under Wine) the 3D surroundings take far longer to build than on his PC, so
a picture 2 seconds after a warp shows sky where the next routes, forest and sea belong. Every picture for him:
`WJPC_BELT_FULL_ON_WARP=1 WJPC_BUILD_THREAD_OFF=1 WJPC_3D_BUILD_MS=100000` (the belt and the neighbouring maps built
at once), at 1920x1080, the game's own zoom. The order the neighbouring maps are built in varies from run to run
(Oldale's Route 102: 50 s in one run, 100 s in the next), so take a picture every `wait 1500` after the warp and use
the first one `skycheck.py` puts at 0% sky.

## Test-only script commands added to the game (Brennan OK 2026-11-30, off in normal play)
- `qacam YAW PITCH DIST [DX DY DZ]` / `qacam off` - turn the 3D camera round the point the game looks at (yaw 0 =
  the game's view from the south, 90 from the east, 180 from the north, 270 from the west; pitch in degrees;
  DIST in tiles, 0 = the game's own). The game's camera itself is untouched. Parts of the world outside the
  game's own view may not be built yet (only the loaded maps and the far ring are drawn).
- `mvp FILE` - the last drawn frame's camera (FILE, FILE.origins, FILE.cam): exact for a `winshot` on that frame.
- `qastill 1|0` - hold weather, animated tiles (water, flowers) and cloud shadows still. People and the falling
  leaves still move (measured on Route 113: 3,272 pixels changed over 37 frames held still, 1,990,608 without).
- `timing start` / `timing stop FILE LABEL` - frames made, time per frame (mean, middle, worst 1%, worst) and the
  3D world's share, appended to FILE with the map. In a test run frames are made as fast as they can be; on this
  machine (software drawing) the numbers only compare builds here.
- `atlas DIR` - the shown maps' terrain texture pages (DIR/atlasA_pP.ppm, 512x256, see-through = magenta) and
  DIR/atlas_index.txt (which map uses which). A face in a mesh dump `<g>_<n>.<page>` with texture coordinates u, v
  shows texel (u*512, v*256) of atlasA_p<page>. Trees and models use their own textures (not written).

## Checks added 2026-11-30 (Brennan's Mt Pyre report: "Ensure your testing finds these")
- `drawn_flat.py [RELIEF.bin]` - outdoor maps whose drawn cliffs (General mountain faces) have no height in 3D (a
  mountain left a flat 2D drawing). Found Route 122 (no height data at all) and Safari Zone Southeast (to look at).
- `bgcheck.py [RELIEF.bin]` - water shown past a map's edges (3D edge fills, else the border block) that is not the
  sea of the world round it (connected neighbours; door-reached islands followed through their warps). Found Mt Pyre
  outside and summit (reflective 0x0A1 vs Route 122's 0x170).
- `flicker.py SHOTS_DIR [--min 20] [--out DIR]` - z-fighting / surfaces swapping as the camera moves: groups of four
  pictures NAME_f0..f3 taken with `qacam` at offsets A, A+e, A, A+e (qastill 1); reports areas that change and come
  back with the camera (moving leaves and people do not come back, 1-px edge shimmer is opened away).
- `stairs3d.py RUN_DIR...` - every flight the game laid (run with WJPC_STAIRS_DUMP=1 and the mesh dump) is real
  steps: treads at 2+ heights and upright risers, not one flat slab or a ramp with steps painted on.
- `foldcheck.py PICTURES... [--min 300]` - dark boxes from ground folded back over itself (a drop toward the camera
  steeper than 16 px a row shows its unlit underside). Compare before/after on the same view (sea rocks and doorways
  give a fixed baseline). Found the 11:49 Route 122 mountain's 6 "pillars" (Brennan 12:59).
- People popping in and out at map edges (Brennan 2026-11-30 videos): run with `WJPC_GHOST_LOG=1` while walking across a
  connection (e.g. Mauville <-> Route 117, `warp 0 2 3 9` then `press LEFT 16` steps): stderr `GHOSTS n (was m) skipped
  k map G:N` - how many neighbouring-map people are drawn. A crossing that drops the count to ~0, or any skipped, is a
  pop. Mauville -> Route 117: before the fix 9 -> 0, after 40 -> 20 (the rest are Route 117's own, now real).
- `treefloor.py belt.bin trees.bin` - woods' trees buried under the woods' floor (the flat 2D tree hillsides, Brennan
  2026-11-30 21:53). Run with `WJPC_DUMP_BELT_TREES=trees.bin` (run3d.sh already dumps belt.bin). Route 123: 166 buried
  (worst 1.1 tiles) before, 34 (worst 0.35) after.
  Region sweep: add `WJPC_DUMP_BELT_TREES=trees.bin` to a run3d.sh run that takes a picture at each place (run3d.sh keeps
  NAME.belt + NAME.trees at each picture), then `treefloor.py --shots OUT/shots` (each picture's last belt assembly).
- `stretchcheck.py PICTURES` - experimental: stretched drawings by block anisotropy; did not separate the Route 123
  hillside (diagonal stretch) - use treefloor.py.
- `beltline.py OUT.log...` - the woods past a map out of line with the map's own trees (Brennan 2026-12-01: "continue to the right ... all in a line"; 08:37: "Keep how you fixed that incase there are others like this"): from a run with `WJPC_TREE_DUMP=1` (the game logs WARP / MAPRECT / MAPTREE / BELTTREE / BELTLEVEL), per place warped to, every belt tree cell beside a map's tree cell whose two halves do not make one tree (OUT-OF-LINE) or that the belt drew as a cut small tree (CUT), grouped by map edge. `BELTLINE_SHOW=n` (>40) lists cells. Fix: `tools/voxel3ds/belt_align.py` (README there, "Woods past a map out of line").
- `seacheck.py [RELIEF.bin]` - a map whose border is the sea with its own sea along its edges at more than one level (QA E1, Sky Pillar: a dark wall along the map's edge where the step shows - a wall, so the gap test misses it). Static, no game run; connected edges and steps up to 4 px left out. Finds Sky Pillar in the old relief.bin, 0 now.

## Checks added 2026-12-30 (Project QA - Change 14)
- `WJPC_TEST_LIFT=n` (pixels, 16 = a level): every map the player comes to stands that high in the world. In the game a map's level depends on the way
  taken to it. Shoot the same stops with 0 and with 48 and compare: a picture that differs has something laid at the world's zero.
  `compare_levels.py DIRA DIRB` lists the places that differ, `flicker.py RUNA/shots RUNB/shots [NAME...]` which faces lie in one plane there
  (stripes, dashes and saw teeth that come and go), with the map's square and both meshes.
- `WJPC_FLOOR_DUMP=X_Y`: the corners of the wood's floor the trees round that square past the edge stand on; `WJPC_FIELD_TRACE=X_Y`: what made the height
  of the land past the edges at that corner.
- **Holes in caves**: `fxkey 7` in the script (what is not drawn is magenta), then count magenta that touches no edge of the picture. Meteor Falls' crystals are
  purple and count too. All 234 cave stops on 2026-12-30: only slits of 1 to 4 pixels left, most at the very foot of the picture.
- `WJPC_LIGHT_TRACE=X,Z[,FAR]`: for the ground points round (X, Z) (the current map's squares, a square at height h standing h further south) what stops the
  sun: the square, whether relief, deck, tree, sign or model.
- `whatis.py` also reads the trees past the maps' edges when the run had `WJPC_DUMP_BELT_TREES=trees.bin`.
- `c14_build_review.py OUTDIR [PART...]` builds the Change 14 review pages from docs/qa/change13_answers and docs/qa/change14_review.json with
  `review_page/template.html` (slider, red boxes, notes saved with the page).
- **Two orders** of the same stops: a map keeps its mesh from one stop to the next, so shoot all stops once in their order and once shuffled
  (`mk.py`-style scripts with `warp`), and compare. `WJPC_3D_NOSPRITES=1 WJPC_SEE_OFF=1` leaves the people and the see-through out, so that what still
  differs is ground, trees or buildings. `WJPC_EDGES_KEPT=1` shows the old way (a map's edges kept as they were laid before its neighbour came).
- `WJPC_SCRIPT_REALTIME=1` with `press RIGHT 480` in the script walks as in the game (maps built on the second thread) and writes
  WallysJourney_stalls.txt: for changes that make more maps to build.
- Last full run (2026-12-30, Change 14's code before its last touches): all 502 outdoor stops once in their order at level 0 and once shuffled at level 48,
  people left out. In 11 the camera was still gliding from the stop before (not to be compared this way; the same when shot in one order, with an earlier
  build). Of the other 491, what differs: Jagged Pass (it stands alone in the game, no map lifts it), a person's reflection on Route 120, Route 119's south
  log bridge (changed between the two runs) and spots of 9 to 121 pixels in 14 places (two faces in one plane: a post of Route 104's bridge and a plank's end,
  a flower bed in the Battle Frontier's east). After it came: walls beside ledges in caves (EmitLedgeSide), the trees under the rock by Route 117, Route 119's river: checked
  with the 64 stops round Route 117 and all 234 cave stops, not with the whole run.
- The last runs before the review (2026-12-30, evening), at level 0, people left out: all 502 outdoor stops against the morning's code (after the shadow fix only light
  moved, but for the spots named in docs/qa/FIX_PATTERNS.md) and against 298 of them with the last review's build; all 502 in his light; all 724 inside stops with the
  last review's build and with the new one, every one of the 285 that differed looked at. What came after it (the backs of buildings on a rim, the trees on the ground, 112
  grounds behind rims): all 502 outdoor stops once more, 56 spots differ, all looked at; then two corners and five squares by the Battle Pike, with the five stops that
  show them. Which maps a rule for models on slopes touches can be worked out from relief.bin and buildings.bin without the game.
- `WJPC_BELT_TILES=1`: every tile the land past the maps' edges is drawn with, once a map (`BELTTILE carried layout 30 tile 241`: a square carried on from
  the edge; `field`, `wood`, `under a tree`; `side of 2xx` / `Side of 0xx`: the rock on such a square's upright side). Needs a picture at each place (with
  WJPC_QA_FAST the land is only laid for a picture). Drawn on one sheet (metatile_art.py) they show a tree's crown on the rock or a bridge's planks for a cliff at once.
- Before a review, put every picture beside the one he marked and look at the whole of it, not at his box alone, and compare all outdoor stops with the
  last review's build (people and shadows off, `WJPC_TEST_LIFT=0`), and all inside places too: on 2026-12-30 sixteen flaws that Change 14 itself had made
  or left were found that way the day the review was to go out (red-brown planks along Route 115's plateau, a crown on the rock by Route 117, a dark line
  beside Route 120's ledge, Sky Pillar's top flat again, a wall in the middle of Mt. Pyre's wide stairs, the Battle Tower's mat cut off ...).
- **Only light, or more?** After a change to the shadows nearly every picture differs. A change of light multiplies red, green and blue alike: compare
  log(new / old) of the three colours and keep the spots where they part by more than 0.22 - of 3300 differing spots 582 were left, and of those only 60
  were not trees in the shade.
- `WJPC_3D_SKIP=n` leaves parts of the world out: 1 the ground, 2 the trees, 4 the buildings and models, 8 the land past the edges. All outdoor stops with 14
  show what is still drawn on the ground under the 3D trees and houses.
- `WJPC_FLAT_TREE_DUMP=1` lists every square whose ground is drawn with a tree in it; `flat_trees.py out.log... -o sheet.png` draws each kind once with the
  places that use it.
- `WJPC_SEE_SETTLE=1` with pictures (`WJPC_WINSHOT_SETTLE`): waits until everyone found behind something shows through in full. In a script the picture
  has to be a good second after the warp and well before the next one (`wait 200` before, `wait 100` after), or the fade of the next warp darkens it.
  Look at the pair with and without (`WJPC_SEE_OFF=1`) before it goes into a review: on 2026-12-30 two of four showed nobody, the picture was taken before the
  game had asked who is hidden (frames in which maps are laid are not drawn with WJPC_QA_FAST; SeeBusy waits for five drawn ones now).
- The Battle Tower's partner room (BattleFrontier_BattleTowerMultiPartnerRoom) runs a scene by itself that holds up every stop after it: the pictures of
  24 places came out black in Change 13. In a script put it last, with `state flag 0x152 1` before and `... 0` after it. After every picture run look for
  black and dark pictures before anything else.
