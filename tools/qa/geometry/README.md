# Geometry checker (Project QA)

Looks for holes, cracks, flicker and other mistakes in the 3D world **without running the game**: it reads the
3D shapes the game itself builds and checks the numbers. It does not change anything in the game.

Files here:

| file | what it is |
|---|---|
| `geomcheck.py` | the checker |
| `shotpos.py` | finds where a finding is in a game screenshot and cuts out a close-up |
| `test_geomcheck.py` | tests with small made-up shapes (each check must fire on a broken shape and stay quiet on a clean one) |
| `results/` | example output from the first Route 113 run (see "Results" below) |

## 1. Get the shapes out of the game

Run the game with the test aid `WJPC_DUMP_TERRAIN_ALL=<folder>` (see `src/platform/voxel3d/voxel_gl.c`, the map
build). Every map the game builds is written there:

- `<group>_<num>.<page>` - the ground, one file per texture page
- `<group>_<num>.trees` - the tree pass (tree cards **and** the ground squares under tree cells)
- `<group>_<num>.models` - small models (houses, fences, signs...)
- `<group>_<num>.origin` - where the map sat in the world when it was built

`tools/qa/run3d.sh` does this (and also keeps the camera matrix for every screenshot: `shots/NAME.mvp`,
`shots/NAME.origins`).

## 2. Run the checker

```
python3 tools/qa/geometry/geomcheck.py DUMPFOLDER --report report.md --json findings.json
python3 tools/qa/geometry/geomcheck.py DUMPFOLDER --map 0_28 --report r113.md      # one map (Route 113)
```

- `--map G_N ...` only these maps (group_number, e.g. Route 113 = `0_28`). Their connected neighbours in the dump
  are loaded too, so the seams between them are checked.
- `--report` a readable summary (per-map table, seams, patterns, top findings, T-junction table, totals).
- `--json` every finding with all its numbers (for other tools, e.g. `shotpos.py`).
- `--no-coplanar` / `--no-visibility` skip the slowest checks.
- `--origins SHOT.origins` place the maps as they were on one screenshot's frame.

Works on any map dump: towns, routes, caves, underwater, indoor rooms. Maps joined by `map.json` connections are
checked together (seams); maps without connections (rooms, caves) are checked on their own.
Speed on the first dump (2 cores): Route 113 with its neighbours about 15 s; 11 maps (about 350,000 triangles)
about 1-2 minutes.

## 3. What the labels mean

- **CONFIRMED** - the numbers prove it exactly (for example: two edges are 0.0312 tiles apart and nothing joins
  them). It is a fact about the shapes. Whether a player notices it depends on the camera; see "visible" and
  "score".
- **SUSPECTED** - found by a rule of thumb. It may be on purpose. Needs a human look (a screenshot).
- **INFO** - counted but believed harmless (for example: triangles with no area, which draw nothing).

Every finding has: the map, the layer (`page0`... ground, `trees`, `models`), the triangle number in that file,
the position in **map cells** (x east, z south; y is the height in tiles - note the game draws ground "as far south
as it is high", so on screen the map row is z minus y), a size, a score and a plain explanation.

**visible** (0 to 1): the checker shoots 5 rays from the spot towards where the game camera can be (straight
at it, the top, bottom and both sides of the picture, at the default 40 degree tilt and 35 degree view). It is the
share of rays that nothing solid blocks. 0 = hidden under other ground or a model from every usual angle.
**behind**: for gaps, a ray away from the camera tells what you would see *through* the gap (another surface, or
nothing = the sky / black void).
**score**: a rough "how likely to be noticed" number used only to sort the list. Not a measurement.

## 4. The checks

| check | what it looks for | label |
|---|---|---|
| `bad_number` | a corner that is not a number (NaN, infinity) - the GPU may draw a spike or nothing | CONFIRMED |
| `out_of_bounds` | a corner far outside the map (over 64 cells: CONFIRMED broken vertex; 4-64: SUSPECTED; up to 4: INFO, normal for edge pieces) | see left |
| `degenerate` | triangles with no area (corners on top of each other or on one line). They draw nothing | INFO |
| `sliver` | needle-thin triangles. Inside a closed surface: harmless (INFO). With an open edge: may show as a broken flickering line (SUSPECTED) | see left |
| `crack` | two surfaces whose edges run side by side less than 0.05 tile apart without being joined, facing each other (not overlapping). The gap shows what is behind | CONFIRMED |
| `t_junction` | a corner of one surface sits on the middle of another surface's edge. No gap in the numbers, but GPUs can let single pixels blink through. Very common, small risk - listed apart in the report | CONFIRMED |
| `coplanar` | two triangles in exactly the same plane (any direction, not just flat ground) that overlap and look different (picture or shade): z-fighting flicker. Parallel surfaces closer than 1/32 tile are measured against the 24-bit depth buffer: if they stay apart up to 45 tiles from the camera they are only counted (INFO) | CONFIRMED / SUSPECTED (tree cards, near pairs) / INFO |
| `fill_poke` | the "run-on" ground the builder lays a little *under* a terrace's cells (`EmitRunOn`) showing above the ground next to it - flat grass over a slope, e.g. a green wedge inside rock | SUSPECTED |
| `seam_crack`, `seam_t_junction`, `seam_coplanar` | the same checks across the border of two connected maps | as above |
| `seam_step` | at a map border, one map's ground edge with the other map's nearest ground edge far away (more than 0.05 tile), and no wall found between them at three points: a slit | SUSPECTED |
| `uv_range` | texture coordinates off the atlas page: smeared edge pixels | CONFIRMED |
| `uv_slot` | a ground triangle taking its picture from two neighbouring 16x16 atlas tiles | SUSPECTED |
| `uv_stretch` | a picture stretched or squashed 6 times more than the map's usual | SUSPECTED |
| `origin` | a map's `.origin` file is not where its `map.json` connection puts it (usually the dump's maps were built while different maps were the centre; seams are checked at the connection's place) | INFO |

Not checked, and why:
- **Faces turned the wrong way**: the 3D world is drawn with back-face culling off (`voxel_gl.c` turns
  `GL_CULL_FACE` off for every 3D pass and never on), so a face's winding does not change what is seen.
- Tree **cards** are left out of the crack checks (they are flat cut-outs with open edges by design); the ground
  squares the tree pass lays are treated as ground.
- Ground fills without a pad on any side are the same size as ordinary ground squares and cannot be told apart,
  so `fill_poke` only sees padded ones.

## 5. Things learned from the game's code (so the numbers can be trusted)

- Positions are rounded to 1/512 tile before they are drawn (`QuantisePos`, `voxel_gl.c`) and the dump is written
  after that, so corners meant to meet are identical: welding is exact, nothing is guessed with a tolerance.
- Depth buffer: 24 bits, near plane 0.5, far 400 (`Perspective(..., 0.5f, 400.0f)`), depth test `GL_LEQUAL`.
- Camera: 35 degree view, default tilt 40 degrees, about 17 tiles from the player at 100% zoom.
- On purpose, the builder makes some 1/32-tile (half a texture pixel) offsets: rock laid "half a pixel over" flat
  ground (`EmitReliefSpan`), a map's north edge wall stood 1/32 behind the edge against z-fighting
  (`EdgeOverBelt`). Cracks of exactly 1/32 say so in their text; they still need a screenshot to judge.
- Run-on ground fills (`EmitGroundRunOn`/`EmitRunOn`) lie under terraces and overlap each other by design (a hair
  apart by parity, or exactly in one plane). Almost all exact overlaps found on Route 113 are these and are hidden
  under the ground (visible 0).

## 6. Find a finding in a screenshot

```
python3 tools/qa/geometry/shotpos.py findings.json SHOTS/r113_x50 --top 20
python3 tools/qa/geometry/shotpos.py findings.json SHOTS/r113_x50 --crop crops/ --size 200 --mark
python3 tools/qa/geometry/shotpos.py --point 0_28 43.5 2.9 12.1 SHOTS/r113_x50
```

Uses the camera matrix saved with the picture (`.mvp`, `.origins`), the same way as `tools/pc/gapscan/pick.py`.
Pixels are given in the saved picture's size. Crops are full resolution (never shrunk); `--mark` puts four small
ticks round the spot without covering it. Findings hidden from every usual angle are left out unless `--hidden`.

## 7. Tests

```
python3 tools/qa/geometry/test_geomcheck.py
```

38 tests with tiny made-up maps: a clean welded grid, a box, a tree card, a wall on finer ground and a decal must
give no findings; a NaN, a far corner, slivers, a gap, a corner gap at a cliff, T-junctions (flat and upright),
overlaps (flat, upright, across texture pages), a near-parallel slope pair, seam gaps/steps/T-junctions/overlaps,
a wrong `.origin`, an off-page texture and a poking-out fill must each be found; a crack under a roof must be
"hidden"; a gap over a floor must report that floor behind it; the screenshot projection is checked with a
known matrix.

## 8. Results

`results/r113.md` (+ `r113.json`): Route 113 from the first QA run (`/home/claude/qa/run1`, 2026-11-29).
`results/run1_all.md`: all 11 maps of that dump.

## 9. Batch tools (Project QA overnight run, 2026-11-29/30)

| file | what it is |
|---|---|
| `qabatch.py` | per-batch loop: `qabatch.py loop --order 00-33 [--holes-need-v3 14,15,16]` checks each finished batch of `/home/claude/qa/res1080` once (again when its `finished` file is newer than the result), writes `/home/claude/qa/geom/batchNN.json/.md` and `SUMMARY.md`. `qabatch.py summary` only rebuilds the summary (it reads `deep.md`, `patterns.md`, `hole_notes.json`, `info_maps.txt`, `problems.txt` from the same folder). Edge areas of 20,000 px or more are listed, not analysed (the space beyond a map or room). |
| `holecheck.py` | explains one gap-test hole from the mesh (rasterises every drawn triangle with the picture's camera). |
| `holedeep.py` | close look at the holes of one picture: `holedeep.py NN NAME [--box x0 y0 x1 y1] [--cells MAP x0 x1 z0 z1] [--line MAP x/z VALUE LO HI]` prints the hole's outline (open edges), the triangles in a tile range, and what stands in a wall line (0 triangles = nothing closes it). |
| `holelist.py` | `holelist.py NN ...` prints the analysed holes of batch results, short form. |
| `emptycells.py` | `emptycells.py NN ... --json OUT` lists map tiles with nothing drawn over them at all (missing ground). Tree cards are not counted (only the tree-cell ground). |
| `qamulti.py` | `qamulti.py RES PLAN WORKDIR OUTSTEM`: runs the per-batch check over a results folder of small re-run batches (e.g. the Battle Frontier rooms, one room per game run) and merges them into one flat result (`frontier.json`/`.md`); `qabatch.py summary` includes `frontier.json`, labelled "frontier". |
| `beltkeep.py` | keeps hard links of every picture's belt mesh while a run goes (`run_all.sh` deletes the belts of pictures without holes), for the deep inspection. |
| `deepcheck.py` | the deep inspection of one map (`tools/qa/deep_map.sh`: 3 camera angles x 2 sizes): `loop` checks each results folder once (holes from the mesh, every checker finding looked for in every picture), `report` writes `auto.md`, `poi` cuts close-ups of chosen spots from every folder. |
| `fillshow.py` | which picture pixels show a run-on ground fill (fill_poke, the "green wedge") as the front surface: close-ups as drawn and with those pixels outlined. |
| `cmp1440.py` | the 2560x1440 pass against the 1920x1080 pass, stop by stop: new / gone openings, new ones explained from the mesh and checked at the 1080 camera; writes `/home/claude/qa/geom/res1440.md`. |
| `beltrecheck.py` | redoes the hole explanations that involve the belt with the belt rounded as the game draws it. |

## 10. Facts found 2026-11-30 (so the numbers can be trusted)

- **The belt dump is not rounded.** `voxel_gl.c` writes `WJPC_DUMP_BELT` before `MeshSetQuantised` rounds the belt
  to 1/512 tile for drawing (the map dumps are written after rounding). `holecheck.py` now rounds the belt the same
  way (`BELT_QUANTISE`); the 63 earlier belt holes were re-checked with it: no verdict changed.
- **Pictures are drawn at 3840x2160 in both gap-test passes** (Brennan's settings) and saved at 1920x1080 or
  2560x1440 (the `.mvp` render size). A 1080 picture's pixel is 2 x 2 drawn samples (`holecheck.Raster` uses
  exactly those points); a 1440 pixel is 1.5 x 1.5.
- A finer check that wants to include the game's own sample points must use an odd multiple of them (3x: the
  points (k + 0.5) / 3s include (j + 0.5) / s); 8x does not contain them.
- `WJPC_EDGE_DUMP` lines from `EdgeOverBelt` give **world** tiles; one log holds several map builds in a row (see
  deep.md, Route 116 / Route 115 east edge, for how to tell them apart).

