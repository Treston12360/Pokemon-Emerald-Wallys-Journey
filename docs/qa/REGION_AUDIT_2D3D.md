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

## Mesh checks, all maps (flatcheck.py, release build) - to be reviewed
- Triangles drawn twice (exact): 47 maps; largest Mt Pyre outside 1,452, Petalburg Gym 1,140, Fortree City 1,000,
  Route 112 520, Mauville Gym 292, Ever Grande City 161.
- Tree cards whose base is far under the ground: Route 112 (tile 2, row 37, 14 tiles), Meteor Falls 1F (tile 29,
  rows 18-32) - to be looked at.
- "Floating" model pieces: ~2,000, mostly parts of one building that do not share corners (a limit of the check) and
  Fortree's houses in the trees (on purpose); only the ones that look wrong in pictures will be listed.
