# 3D data (the `voxel/` folder) — how it is made

The PC game's 3D buildings/terrain come from **Emerald 3DS's own generators**
(github.com/ZallaxDev/emerald-3ds, `3ds_port/scripts/`), run against THIS repo's map data.
The output folder `voxel/` (buildings.bin, relief.bin, regions.bin, signposts.bin,
trees.rgba5551, gamma_clouds.bin) is NOT in git (≈45 MB). Every release zip must ship the
current one — on 2026-11-13 a zip went out with an old copy and broke the lighting and furniture.

## The newer generator (2026-12-13, Project QA - better models)
Emerald 3DS's `dev` branch is 1,089 commits past the copy the old setup used (main bcae4b7, 2026-10-30): a rewritten
Pokemon League, Ever Grande's gates (archways), faster checks, a Blender mesh pipeline (meshes.bin - our game does not
read that). Used for the models made 2026-12-13:
1. `git worktree add ../e3ds-dev 9157075c370e0d7e09e868bbb8e3206ac279b46b` (origin/dev), and in it symlink this repo's
   `data graphics include src tools` in place of its own (move theirs aside).
2. `patch -p1 < tools/voxel3ds/wj_dev_2026-12-13.patch` (from e3ds-dev): our layout-reader fixes (FireRed split at
   640, skip what their reader cannot compose), the Devon roof statue, the clean Abandoned Ship.
3. Make the `.4bpp` of the tilesets' animation frames (gitignored): `tools/gbagfx/gbagfx X.png X.4bpp` for every
   `data/tilesets/**/anim/**/*.png`.
4. `cd 3ds_port && python3 scripts/gen_voxel_buildings.py --output DONOR.bin` (~25 min, both cores);
   `--only NAME --preview DIR` shows one model from 5 angles plus its exactness diff (NAME is a prefix).
5. Spliced into pc_data/voxel/buildings.bin (splice_buildings.py now reads the newer span table and carries a page's
   animated texels - Rustboro's fountain jet):
   - `--layout OURS DONOR OUT 9` (Ever Grande whole: the League, the gates, the bushes)
   - `--layout OURS DONOR OUT 4` (Rustboro whole: the Devon building with its roof statue), then again
     `scale_model_height.py OUT 4 27 38 1.8` (the fountain, as on 2026-12-03)
   - `OURS DONOR OUT 24 27 3 --replace` (Route 108's ship)
- relief.bin: Route 104's plank bridge raised 8 px with a ramp at each end, its sides the planks' wood:
  `route104_bridge_relief.py pc_data/voxel/relief.bin 8`.

## Keeping up with Emerald 3DS (2026-12-13)
Brennan 2026-12-13: "we need to put in something that keeps a checkup on whenever Emerald 3DS makes updates and those
updates gets pushed to our game anytime they do update it". `tools/voxel3ds/e3ds_sync.py` does it, and a daily
scheduled task runs it (`--commit --previews DIR`). It fetches Emerald 3DS's dev branch; when the head moved, it builds
the whole buildings.bin from our maps with their new generator plus `wj_dev_2026-12-13.patch`, every model checked
against its drawing, and splices into pc_data/voxel/buildings.bin each map whose models changed (fingerprints in
`e3ds_sync.json`). Maps we edited by hand (its PROTECTED list: Slateport/Route 110/Route 123 curbs, the Weather
Institute, Route 121's railing, the Game Corner, Tate & Liza's decks, Trainer Hill) are held and listed for a look;
Rustboro's fountain is raised again after a splice (POST). Every run is logged in `docs/qa/E3DS_SYNC_LOG.md`.
It stops and changes nothing when our patch no longer applies (exit 2) or a model fails its check (exit 3).
Not covered yet: relief.bin and the other voxel files (too many hand splices to take blind).
First run 2026-12-13: their 24 new commits (9157075..8667c92) changed no model.

**Ours or theirs: his pick (2026-12-14).** Brennan 2026-12-14 09:25: "If the Emerald 3DS changes a model I want to see
ours and I want to see theirs so I can choose which looks better ... I want to look at their models and consider using
them." Since then a changed map no longer goes into the game by itself: the sync OFFERS it (`e3ds_sync.json`
"offered": the head, its fingerprint, whether we edited it by hand) and draws it both ways into `--previews DIR`
(`LID_ours.png` - the generator as last synced with our patch; `LID_theirs.png` - their new generator), and the
scheduled task puts the two side by side on a "Project QA - Change N" page with a choice per map. His pick is applied
with `e3ds_sync.py --apply LID[,LID] --commit` (theirs: regenerated at the offered head, spliced, POST steps redone)
or `--keep-ours LID[,LID] --commit` (the offer is dropped; it comes back only if they change it again). `--auto` is
the old way (splice at once). For maps we edited by hand, "ours" in the generator's picture is without the hand
edits (the raised curbs and so on); the page says so.

**When you change our patch (2026-12-15).** Regenerate it with the path limit - `git diff HEAD -- 3ds_port/scripts` - or
it picks up deletions of their tools/ (linked to ours in the worktree) and no longer applies. Then build a whole
donor with it at the synced head and record it: `e3ds_sync.py --baseline DONOR.bin --head SYNCED_HEAD`. Otherwise the
next sync offers our own changes as if they were theirs.
The donor must come from a run **with `--verify`** that exits 0 (`--output` alone checks nothing): the changes of
2026-12-15/16 were recorded without it, and the next sync (2026-12-20) stopped on them (exit 3). What was wrong, and
the rule for each: furniture drawn deeper than the floor before a wall needs `against=32`, or its top runs through the
wall; furniture modelled for one room only goes in `room_own([...])`, or the generator stands it in every room that
draws the same cells; a chair's seat ends at row 13 as in `ship_chairs`; a block's plan is its drawn outline
(`planter_bed`: 45-degree corners, not a rounded plan).
The game's own Rustboro House 1/2, hidden floor rooms and Frontier flowerbeds were NOT respliced: pc_data still has the
2026-12-15/16 versions, which differ slightly from what the patch now builds. Resplicing them is Brennan's choice.

**Their own new maps (2026-12-30).** Emerald 3DS adds maps of its own through its pokeemerald patches (0099: the
Old Sea Map's Flooded Hold, Engine Room, Engine Room Upper). Our game does not have them, and the generator reads our
maps, so our patch drops every spec whose layout is not in our layouts.json (end of voxel_building_specs.py,
`_WJ_DROPPED`); before that the generator crashed (StopIteration in LayoutArt, logged as exit 3). If Brennan wants
those maps, that is a new feature (maps, scripts, warps), not a sync.
The sync's clone is `--filter=blob:none`: when the patch does not apply, run `git cat-file -p BLOB` in
~/e3ds-sync/emerald-3ds for each `index BLOB..` line of the patch so `git apply --3way` can merge, before porting by hand.

## Setup (what session 019khs4X used)
1. Clone emerald-3ds; copy this repo's `data/ graphics/ include/ src/ tools/` next to its
   `3ds_port/` (so the scripts read OUR maps).
2. Apply `our_changes.patch` here (`patch -p1` from the emerald-3ds root):
   - Lavaridge gym exterior spec (DLX-1), WJ layout reader fixes (skip layouts it can't read),
   - `PLAIN_FURNITURE` + `dewford_hall()` (DLX-28, **WIP, not yet generated or checked**).
3. `cd 3ds_port && python3 scripts/gen_voxel_buildings.py --verify --output romfs/voxel/buildings.bin`
   (≈6 min). Preview one room: `--only dewford_town_hall --preview OUTDIR`.
4. relief/regions/trees: the other `gen_voxel_*.py` the same way (see 3ds_port/full.mk rules).
5. `gamma_clouds.bin` is Gamma's cloud texture (docs/GAMMA_LIGHTING_VALUES.md) — copy from the
   last release zip.

## Route 119 relief (POL-36, 2026-11-15, session 014PwRDj)
relief.bin generated against OUR tree (2026-11-14, in git as pc_data/voxel) lifted Route 119's ground into
tall walls (bridges in pieces, Weather Institute flat, terrain "shooting up into the sky"). The relief.bin made
by Emerald 3DS's builder from a vanilla Emerald ROM (2026-11-12) draws Route 119 right. Only 5 layouts differ
between the two: Lilycove, Route 106, 119, 120, 121. Route 106's map is changed in WJ (keep ours); the other four
maps are byte-for-byte vanilla, so their records were spliced in from the vanilla-built file with
`tools/voxel3ds/splice_relief.py OURS DONOR OUT 35 36 37 6` (round-trip checked: with no layouts it rewrites
OURS byte-for-byte). **Whoever regenerates relief.bin from our tree must re-run that splice** until the
generator is fixed for these maps (likely cause: WJ's Fortree/General tileset art and metatile layers differ
from vanilla - pokeemerald-expansion lighting - and the generator reads the drawing).

## Weather Institute exterior (POL-36, 2026-11-15, session 014PwRDj)
Emerald 3DS has no model for the Weather Institute on Route 119 (drawn flat on the ground). Spec + model:
`tools/voxel3ds/weather_institute_spec.py` (paste into voxel_building_specs.py as it says). A whole buildings.bin
made from this session's 3ds_port does NOT match pc_data's (53 models fewer), so only this placement was moved in:
`tools/voxel3ds/splice_buildings.py OURS DONOR OUT 35 1 26` (DONOR = a buildings.bin generated with the spec).
The renderer binds one page per map, so the tool replaces Route 119's page with the donor's (same drawings, checked
texel by texel, plus the Institute's) and moves the page's other models to their new place; round trip checked.
Whoever regenerates buildings.bin must add the spec first.

## Trainer Hill (POL-5, 2026-11-16, session 014PwRDj)
Spec changes in `tools/voxel3ds/trainer_hill_spec.py` (a door model on Route 111 - Brennan's save runs the
Route111_NoMirageTower layout 392, so the model is placed on 27 and 392 - and the lobby room: back wall 20 tall on
row 132 instead of 16 on 128, the healing machine as a box on the counter). Spliced into pc_data/voxel/buildings.bin:
`splice_buildings.py OURS DONOR OUT 27 30 112`, again for 392, then `splice_buildings.py --layout ... 414` (the
whole room: every piece, a page of its own). relief.bin: `patch_relief_cells.py relief.bin 27 0 30,113 31,113
32,113` and the same for 392 (the model's foot cells; their relief lifted the model 8 px - a light line at its foot).

## Game Corner prize machines (POL-9, 2026-11-16, session 014PwRDj)
Spec change in `tools/voxel3ds/game_corner_spec.py` (the three "plant" cards and the purple machine painted on
the wall become one box, as the arcade cabinets beside them). Spliced: `splice_buildings.py --layout
pc_data/voxel/buildings.bin DONOR OUT 91` (DONOR = a full gen_voxel_buildings.py --output with the spec).

## Route 121 railing corner (Q10, 2026-11-20, session 014PwRDj)
Brennan 12:27: "one of the fences knocked over, this needs to be upright" (Route 121, cell 73,4, metatile 0x341 of
gTileset_Lilycove: a railing piece with the post that turns down the column). The spec "railing_lilycove" in
`3ds_port/scripts/voxel_building_specs.py` lacked 0x341, so the cell was drawn flat. Change (make it in any regenerated
spec): `"tiles": {0x249, 0x250, 0x251, 0x252, 0x258, 0x25A, 0x341}`. Generated a full donor
(`gen_voxel_buildings.py --output DONOR`, 6 min) and spliced Route 121 whole: `splice_buildings.py --layout
pc_data/voxel/buildings.bin DONOR OUT 37`. Checked first that the donor's Route 121 differs from ours only in the railing
blocks (7 of ours -> 3 donor 4x4 blocks at 64,4 / 68,4 / 72,4; the other 49 placements at the same places).

## Fortree palms bigger (Q4, 2026-11-20, session 014PwRDj) - APPLIED
Brennan (POL-52, 2026-11-19): Fortree's palms "taller, larger ... so they rise above the surrounding regular trees";
Q4 answer 2026-11-20: "flat cutouts of the original art, leaning like the trees". Change in
`3ds_port/scripts/voxel_fortree.py` `palm()`: the card (PALM_TILT, the drawing projected) is emitted as
`ScaledProjPoly`, grown `PALM_SCALE` times (env `WJ_PALM_SCALE`, default 1.5) about the trunk's foot (W/2, 0, H), each
corner keeping the unscaled texel (u = x, v = z - y). Donor generated in full; Fortree (layout 5) spliced whole
(`splice_buildings.py --layout ... 5`; donor's Fortree has the same 66 placements as ours).

## Route 122 relief (2026-11-20, session 014PwRDj) - IN TEST
Brennan 12:30: "work on route 122 and slateport". Route 122 (Mt Pyre's island seen from the route) was left flat:
gen_voxel_relief.py's DRAWN_EXCLUDED has "route122" ("a massif of one band tile: counted a level a band it spikes").
Patch: `drawn_ok()` and the candidates list accept `VOXEL_DRAWN_OK=group,group`. Run:
`VOXEL_DRAWN_OK=route122 VOXEL_SPREAD_OK=route122 python3 scripts/gen_voxel_relief.py --layouts LAYOUT_ROUTE122
--output X.bin` (about 6 min), then `splice_relief.py pc_data/voxel/relief.bin X.bin OUT.bin 38`.

## Route 119/120 shrubs and taller short palms (2026-11-20, session 014PwRDj) - APPLIED
Brennan 16:11 (shrubs picture) / 16:23 (short palms "raise the 3 ... the trunk ... still hides behind the forest
trees"). In `3ds_port/scripts`: `voxel_fortree.shrub(layout)` (the Fortree shrub 281-283 over 270-272 as one leaning
card of its upper layer, grass pixels clear) with one spec per shrub (`wj_shrub_*`, 5 on Route 120, 4 on Route 119;
Route 119's two wider ones done too as wj_shrub4_*, voxel_fortree.shrub(layout, 4), spliced --layout 35 2026-11-20 19:3x); `palm(..., extra_trunk=1)` for fortree_palm_short (one more trunk
cell, 0x273's lower layer, foot kept on the rect's last row). Full donor; spliced `--layout` 5, 35, 36.

## Fiery Path in 3D (2026-11-22, session 014PwRDj) - IN TEST
Brennan: Fiery Path "into full 3D cave walls, raised ledges and 3D boulders". Emerald 3DS has no 3D Fiery Path and its
drawn-relief solver does not know the cave's tiles (Lavaridge 0x268-0x313), so the cells are made by
`tools/voxel3ds/fiery_path_relief.py pc_data/voxel/relief.bin` (needs 3ds_port/scripts for voxel_relief_fixes; replaces
layout 293's cells, sets its belt to 32 px and its drawn flag). **Re-run it after regenerating relief.bin.** Options:
--face (px a cell of face, 16), --belt (32), --boulder (10).

## 3ds_port script changes (3ds_port/ is not in git) - 2026-11-22, session 014PwRDj
`tools/voxel3ds/wj_2026-11-22.patch` is every change this session's 3ds_port/scripts has over Emerald 3DS's (diff -u
against a fresh clone): VOXEL_DRAWN_OK / VOXEL_SPREAD_OK (Route 122, 2026-11-20), VOXEL_DRAWN_EXTRA (tried for Fiery
Path; not used in the end), and the sea stack without its corner tile (voxel_props.py, B7 Route 104 slivers - needed by
whoever regenerates buildings.bin). Apply with `patch -p0` in 3ds_port/scripts.

## trees.rgba5551 (Polish cards; 256x256 since 2026-11-26)
`pc_data/voxel/trees.rgba5551` (in git) carries cards Polish added after the generator's output: add_tree_cards.py,
add_rock_cards.py, add_seaweed_cards.py, add_mauville_flower_card.py, add_lavaridge_tree_cards.py and add_trunk_decal_card.py (QA 2026-12-03: the belt trees' trunks at 224,0) (each one's
docstring says where its cards go). Since N77 (2026-11-26) the texture is **256x256** (voxel_tree.h
VOXEL_TREE_TEXTURE_DIM; the game reads it at that size). The generator writes 128x128: whoever regenerates it must grow
it first - `grow_trees_texture.py IN_128 OUT_256` (old pixels keep their x, y) - and put the Polish cards back.
Checked 2026-11-26: the 128x128 file before N77, grown, plus add_lavaridge_tree_cards.py = the committed file, byte for
byte. Easiest: keep the file from git.

## Route 118 relief hand edits (N82, 2026-11-27, session 014PwRDj)
Brennan 2026-11-26 22:09 (Route 118's red boxes 2 and 3, the grass edges by the shore trees) and 2026-11-27 02:54
("A: Round the corners so the brown edge curves the way the 2D map draws it"). Layout 34 in `pc_data/voxel/relief.bin`
- **whoever regenerates relief.bin must make them again** (or keep layout 34 from git: `splice_relief.py`):
- box 2, the jog's outer corner: `set_relief_cell.py relief.bin 34 20,2 6,6,6,4,0,6,6,6,4,0,6,6,6,4,0,4,4,4,2,0,0,0,0,0,0`;
- box 2, the inner corner (the strip had stood on to x 20 under the brown band there - a dark crack across it):
  `set_relief_cell.py relief.bin 34 19,2 0,0,0,0,0,0,6,6,6,6,0,6,6,6,6,0,6,6,4,4,0,6,6,4,0`;
- box 2, the strip's end sloping down round its corner (it ended in a 6 px wall at y 4):
  `set_relief_cell.py relief.bin 34 19,3 6,6,6,4,0,6,6,6,4,0,6,6,6,4,0,4,4,4,2,0,0,0,0,0,0`;
- box 3, the same at its strip's end (a 4-6 px wall at y 2):
  `set_relief_cell.py relief.bin 34 29,1 0,4,6,6,6,0,4,6,6,6,0,4,6,6,6,0,2,4,4,4,0,0,0,0,0`.
(Heights in px from each cell's north-west corner, row by row; profile across a lip 6 / 4 / 0 px at a quarter cell
apart, a corner point by its distance to the grass's corner.)
The lake, river and mountain north of Route 118 are code, not relief (voxel_world.c VoxelWorld_R118North,
voxel_mesh_builder.c R118FieldJitter/R118FieldRate); `r118_north_proto.py [OUT.png]` draws their parts as a cell map
with the same maths, to try a new shape before changing the C (keep its KEYS in step).

## Jagged Pass relief hand edits (N79, 2026-11-27, session 014PwRDj)
Brennan 2026-11-26 22:59 (Jagged Pass holes and seams). Layout 292 in `pc_data/voxel/relief.bin`, all made with the
tools here - **whoever regenerates relief.bin must make them again** (or keep layout 292 from git: `splice_relief.py`):
- the upper-left pocket: `patch_relief_cells.py relief.bin 292 80 0,7 0,8 1,8 2,8 3,8 4,8 0,9 1,9 2,9 3,9 4,9`
  (the pit's cells raised to the ground round them, 80 px);
- the ridge ends by the tall grass (hips): `set_relief_cell.py relief.bin 292 12,23 32,32,32,32,32,28,28,28,28,32,24,24,24,28,32,20,20,24,28,32,16,20,24,28,32`,
  `... 13,23 32,32,32,32,32,32,28,28,28,28,32,28,24,24,24,32,28,24,20,20,32,28,24,20,16`, `... 7,23
  32,32,32,28,24,32,28,28,28,24,32,28,24,24,24,32,28,24,20,20,32,28,24,20,16` (its east edge no higher than 8,23 beside
  it, 24 px: it stood over it, open to the east), then `drop_relief_cuts.py relief.bin 292 12,23 13,23 7,23` (their cut
  records drew the old faces);
- the mound beside the cobbles: `set_relief_cell.py ... 15,16 56,56,56,60,64,54,54,56,60,64,52,52,56,60,64,50,52,56,60,64,48,52,56,60,64`,
  `... 17,16 64,60,56,56,56,64,60,56,54,54,64,60,56,52,52,64,60,56,52,50,64,60,56,52,48`, then
  `drop_relief_cuts.py relief.bin 292 15,16 17,16`, then the ground run on under them as under the peak (16,16):
  `set_relief_cut.py relief.bin 292 15,16 none 56 0x271 none 0` and the same for `17,16` (a slit at their north
  edges otherwise);
- the ledges' faces: `set_relief_cut_wall.py relief.bin 292 0x07C 0x274` (56 records: the General's grey cliff -> the
  map's own red cliff);
- the far-right triangle: `set_relief_cell.py ... 29,16 32,28,24,20,16,28,24,20,16,12,24,20,16,12,8,20,16,12,8,4,16,12,8,4,0`
  (one slope plane meeting 29,17's edge);
- the bottom-right tear: `set_relief_cell.py ... 22,28` with `8,10,12,14,16` on each of its 5 rows (the rock rises from
  the ground at 8 px, as 22,29 does).

## Route 122's Mt Pyre island (2026-11-30, session 014PwRDj, Project QA)
Brennan 09:52/11:07: Mt Pyre seen from Route 122 was a flat drawing ("This is 2D needs to be 3D"). The generator
excludes route122 on purpose; forced (VOXEL_DRAWN_OK, plus a guard in voxel_terraces.py _lay_rough for a field ringed
only by sea) it gave a jagged massif with pits - not used. `route122_relief.py pc_data/voxel/relief.bin` writes layout
38 from the drawing instead (see its header). NOTE for whoever runs the generator: it needs the tilesets' `tiles.4bpp`
and `palettes/*.gbapal` (made by the build; `tools/gbagfx/gbagfx tiles.png tiles.4bpp`, `NN.pal NN.gbapal`) - without
them it reads blank art and lays every drawn map flat, with no error.
Same day, Mt Pyre outside/summit edge fills (layouts 302/303, all four edges) changed 0x0A1 -> 0x170, tops kept
(-256 / -64): `add_relief_edge.py relief.bin 302 N 0x170 --top -256` etc. Regenerating relief.bin must redo both.
Later the same day (Brennan's summit picture): summit (303) edge fills' top -64 -> -80 px, level with its lowest edge
rock (`add_relief_edge.py relief.bin 303 S 0x170 --top -80`, all four edges).

## Safari Zone Southeast relief (QA C6, 2026-12-01, session 014PwRDj)
relief.bin had no record for layout 395 (cliffs, stairs, waterfall ledge flat in 3D; tools/qa/drawn_flat.py found it).
`tools/voxel3ds/safari_se_relief.py pc_data/voxel/relief.bin GENERATED.bin` splices the generator's record in and adds
east edge fills: the woods past the edge in the map's own tree columns (one cell over where the map ends on
half a tree) and, rows 16-39, level with the map's low south half (Brennan 2026-12-01 07:03, QA D5). GENERATED.bin: `cd 3ds_port && python3 scripts/gen_voxel_relief.py --layouts
LAYOUT_SAFARI_ZONE_SOUTHEAST --output GENERATED.bin` (about 4 min). **Re-run it after regenerating relief.bin.**

## Woods past a map out of line with its trees (QA D5, Brennan 2026-12-01 07:03 / 08:37 "Keep how you fixed that")
The standing method (first used on Safari Zone Southeast's east edge):
1. Find: a test run with `WJPC_TREE_DUMP=1` over the maps (tools/qa/run3d.sh), then `tools/qa/beltline.py out.log`.
2. Line up: `tools/voxel3ds/belt_align.py pc_data/voxel/relief.bin --fix-all` (or one edge: `... LAYOUT_DIR EDGE --write`)
   - edge fills that shift the border block ACROSS the edge so the woods continue the map's tree rows/columns (it
   reproduces Safari SE's hand fills). It never shifts the woods ALONG an edge: that always leaves a seam of half
   trees running out through the woods (tried 2026-12-01 - Route 121, Petalburg, Rustboro each got a line of cut trees).
   `--scan` lists what is left: trees cut by an edge whose woods are a row/column off along it (none can meet them).
3. Height: if the woods past the edge stand at the wrong level beside the map (a map with a low half, like Safari SE),
   give the fills a flat top level with the map, as far south as its edge cell - a per-map script (safari_se_relief.py).
4. Game side, already for every map: a tree the map's edge cuts is drawn whole (voxel_tree.c, WJPC_BELT_MAP_HALF_SMALL
   =1 old) and the woods past the maps cast light and shade like the map's (voxel_lighting.c, WJPC_BELT_CAST_REACH=0 old).
5. Check: `--scan` again (0 fixable), pictures before/after at the game's camera of each map changed.
**Edge fills live in relief.bin: whoever regenerates it must re-run safari_se_relief.py and route123_north_relief.py
(QA D6: the woods north of Route 123 level with it), skypillar_sea_relief.py (QA E1: one sea level round Sky Pillar),
route115_east_relief.py (QA E4, 2026-12-11: Route 115's forest carried on past its east edge, its trees in line, and the
land under its carried-on mountain - the mountain itself is drawn by voxel_mesh_builder.c EmitR115East), then
belt_align.py --fix-all.**
Run 2026-12-01 (--fix-all): Petalburg Woods N, Safari Zone Northeast E, Southern Island (inside) E and N - pictures
checked. Left by the rule (a row off along the edge): Southern Island W 21-23, E 0-2, S 0,3-4,21-22,25-26.

## Project QA relief hand edits (2026-12-03, Brennan's Hoenn 3D review "black boxes")
Whoever regenerates relief.bin must make these again (set_relief_cell.py, or keep the layouts from git):
- Route 133 (49), "bottom right has a black block": the two small rocks in the shallows east of the bottom rock -
  (52,29) (53,27) (53,28) (53,29) (54,28) (54,29) (54,30) (55,30) were dipped to -16 between their halves (a V
  under each rock; its side faces drew the sea's see-through texels: the night sky through them) - all 25 at 0.
- Ever Grande City (9), "bottom left ... a black smudge of rock, on right side of lower mountain a black face of
  rock": the cliff feet that went 16 px under the sea (-192 against the sea's -176) - (1,56) (2,56) (2,57) (2,58)
  (39,50)-(39,55) - every point clamped to -176.
- Artisan Cave B1F (400), "black box middle right": the plateau's south edge (27..30,19) at 48 met the next row's
  north edge (27..30,20) at 42-46 - a slit of the cave's black; row 0 of (27..30,20) set to 48.

- 2026-12-03 (Brennan's fixes-page comments, Magma Hideout "Buildings need fixed" / "falling apart"): the ground under
  every machine laid flat at the floor in front of it, 1F's two at the lower floor -
  `python3 tools/voxel3ds/flatten_model_floors.py pc_data/voxel/relief.bin pc_data/voxel/buildings.bin 336 337 338 339
  340 341 379 380 --at=336:31,26:0 --at=336:28,30:0` (re-run after cave_relief.py remakes these rooms).
- 2026-12-03 (his comments: Magma Hideout "Fix door it's scrunched down", "Entrance is scrunched down", 2F room 3 "Fix
  the right side."): `python3 tools/voxel3ds/cave_relief.py pc_data/voxel/relief.bin 336 337 338 339 340 341 379 380
  --edge-floor` (doorways now part of the rock face, the side edges at the terraces' height), then the
  flatten_model_floors.py line above.

## Project QA Change 9 hand edits (2026-12-12) - whoever regenerates these files must make them again
- trees.rgba5551: `add_mossdeep_tree_cards.py` (Mossdeep's 3x3 crown at 48,192 - was 0,128, where the qa branch's plain
  ground and bark cards are - its 2x2 crown at 96,128, their trunk rows at 48,160 / 128,160) and `add_prop_cards.py`
  (props stood as mounds: Slateport 0x243, Lilycove 0x2A2/0x240, Ever Grande 0x23B/0x233/0x234, Mossdeep 0x300 - slots
  listed in the script).
- buildings.bin: `raise_models.py pc_data/voxel/buildings.bin 2 3 0x245,0x24D,0x255,0x25D,0x2FF,0x2FE,0x23C,0x234,0x2CF`
  (Slateport's harbour curbs 3x as tall, and the same shared models on Route 110 / Route 123).
- relief.bin: the qa branch's layouts (9, 49, 133, 186, 331, 336-341, 379, 380, 400) spliced into polish's with
  `splice_relief.py` (it now counts layouts added from the donor in the header).
- relief.bin: Route 106's north edge (layout 22) is open sea - `add_relief_edge.py pc_data/voxel/relief.bin 22 N 0x170`
  (Brennan 2026-12-12, Route106_01/02: "all of this should be Sea"; its east edge was made sea on 2026-11-22).

## Project QA Change 11 hand edits (2026-12-14, Change 9 parts 3-7) - whoever regenerates these files must make them again

Relief (pc_data/voxel/relief.bin):
- Meteor Falls 1F 2R, B1F 1R, B1F 2R, Steven's cave and Artisan Cave B1F (126 127 128 431 400):
  `PYTHONPATH=<emerald-3ds>/3ds_port/scripts python3 cave_relief.py relief.bin 126 127 128 431 400 --flat-tops`.
  --flat-tops (new): the rock's tops lie flat at the nearest face's top (they were smoothed toward the belt and each
  other - "all of this looks sloped in", "all caved in"), a rock cell beside the floor (west, east, diagonal) drops in its
  last quarter, the west/east edges keep the rock's height and the north edge lies at it too (no belt spikes at the
  corners). The south edge still comes down. Meteor Falls 1F 1R (125) is Emerald 3DS's hand relief: --flat-tops broke
  its back wall - not applied (question 6 on the Change 11 page).
Buildings (pc_data/voxel/buildings.bin):
- The Abandoned Ship's rooms (187-191 193-195 289 310) and the S.S. Tidal's (279) spliced from Emerald 3DS's newer
  generator with our patch (wj_dev_2026-12-13.patch, ship_chairs: the cabins' chairs as Littleroot's kitchen chairs):
  `splice_buildings.py --layout OURS DONOR OUT LID` for each. splice_buildings.py --layout now carries the donor's
  conditions on the layout's placements (the scripted doors' columns, one per state).
- (later, Change 11 overnight) Steven's cave (431) rerun with two-level rock: `cave_relief.py relief.bin 431 --face 32
  --flat-tops`.
- Artisan Cave B1F (400), its two one-cell corridors (x18 rows 23-29, x25 rows 26-33) were missing - level 0, black
  slits: `add_relief_cells.py relief.bin 400 48 18 18 23 29`, `... 400 48 25 25 26 33`; `patch_relief_cells.py relief.bin
  400 64 17,22..17,30 18,22 18,30 19,23..19,29 24,25..24,33 25,25 26,26..26,33` (the rock ribs beside them) and
  `patch_relief_cells.py relief.bin 400 48 19,30 24,34 25,34 26,34` (the old slit's ramps). Run AFTER cave_relief.py.
- (Buildings, later) Route 110's last 3 px curbs (models 660 661 673 674 679 680 681) raised 3x, as Slateport's;
  Mt. Pyre's gravestones (models 4698-4701, 4703-4704) raised 2x (18 px) - vertex heights and per-cell height bytes,
  inline (raise_models.py picks by footprint and would take the bridge models too; the model numbers are for the
  buildings.bin of 2026-12-14).
- (Buildings, later) The Battle Frontier's curbs (layouts 345 and 265): Emerald 3DS specs "frontier_curb" (East, the curb
  row only - more overflowed its 512x512 page) and "frontier_curb_west" (West, every curb piece), our patch
  wj_dev_2026-12-13.patch; generated whole, `splice_buildings.py --layout` 345 then 265, then the 35 curb models (5014-5016,
  5054-5085 in the buildings.bin of 2026-12-14) raised 3x (vertex heights and per-cell height bytes) as the other curbs.
Trees texture (pc_data/voxel/trees.rgba5551):
- `add_prop_cards.py trees.rgba5551 7`: the Battle Frontier east's round bush (0x202) card at (160,240).
- `add_fortree_bush_card.py trees.rgba5551`: Fortree's big round bush (3x2) card at (208,208), 48x32.

## Project QA Change 13 hand edits (2026-12-14/15, Change 12 boxes) - whoever regenerates these files must make them again
- relief.bin: `fill_relief_slits.py pc_data/voxel/relief.bin pc_data/voxel/relief.bin --min 12` (every layout): 225
  lattice points in edge trenches raised (Artisan Cave B1F's black wedges, Mt Pyre's outside and summit, Southern
  Island, Shoal/Seafloor rooms 340/341/379, layout 127).
- buildings.bin: `drop_placements.py ... 16 4286` (Pacifidlog's old huts; the new ones are built in code).
- signposts.bin: `drop_signposts.py` (four curb ends/corners taken for posts).
- relief.bin: `smooth_relief_region.py pc_data/voxel/relief.bin 9 6 9 38 43` (Ever Grande: the flower patch on the west
  slope, "Weird height raised here" - Change 12 EverGrandeCity_04); `set_relief_cell.py ... 400 35,26 ...` (Artisan
  Cave B1F: the corner notch of (35,26) raised to 64).
- relief.bin: `evergrande_west_steps.py pc_data/voxel/relief.bin` (Ever Grande's west cliff in rough steps, his q3 pick
  B): the west 4 columns of every row over the sea laid as terraces down to the sea (-176 px), each with a cut record
  (ground 0x071 down to the sea, wall 0x073, sides 0x04FF); their tops drawn as 0x071 (voxel_mesh_builder.c TileUV).
- relief.bin (Route 104, layout 20, Change 12 Route104_01 "Water should not be raised"): the pier's south edge cells
  (24..31,17: its front drawn dark over the water) at 8 px for their top three lattice rows and 0 below; its north
  edge (26..29,15: a strip of sea over the planks) at 0 for the top lattice row. `set_relief_cell.py` each.

- 2026-12-15 (Project QA Change 13, Abandoned Ship hidden floor desks, "split in two, one whole desk"):
  `scale_model_height.py pc_data/voxel/buildings.bin 310 X Y 1.2` for (22,2) (40,2) (40,10), then
  `match_desk_halves.py pc_data/voxel/buildings.bin` - the west halves (models 4884-4886) now 0.75 high, front at
  z 2.0, top/front read from the east half's (4877) drawing rows. See the script's docstring.
- 2026-12-15 (Project QA Change 13, Battle Factory lobby "this is too raised"): the counter's end piece (layout 346,
  model 2170 at 16,6) stood 1.125 tall beside the counter's 0.625: `scale_model_height.py pc_data/voxel/buildings.bin
  346 16 6 0.5556`.
- **New Mauville's props remodelled (layout 185, Brennan's 35 "bad 3D model" boxes).** Spec change in
  `tools/voxel3ds/new_mauville_spec.py` (copied into 3ds_port/scripts/voxel_building_specs.py): props group by
  their own kind only (a shelf beside a tank machine, the computers beside the generator had been one box of the
  tallest one's height) and their sides are their casing (`side="plain"`, not a 4 px stretch of the front: the
  stripes); the desk is a desk 13 px tall in front of the wall with its crate a box on it; the generator a turned
  dome (`round="lathe"`) on a 2 px plate; the tank machine its console, cabinet, coil and tank; every crate (and red
  part, and the bench's seat) its own box found by its colours. Generated with `gen_voxel_buildings.py --only
  new_mauville_inside --output DONOR` (MAX_TEXTURE (512, 1024)), spliced with `splice_buildings.py --layout OURS
  DONOR OUT 185`. NM_BOX_PROPS=1 / NM_OLD_PROP_SIDES=1 in the generator: as before.
- **Aqua Hideout props (layouts 143-145, Brennan's "needs to be 3D" / "3D" / "fix model" boxes).** See
  `tools/voxel3ds/aqua_hideout_spec.py`: the orange containers are low boxes (each 8 px column, cut after its
  vents), the computers along the walls, stools, bins, chairs, glass cases, TV table, sofa and boat model each their
  own box (side "plain"), the tanks' sides their casing. Generated whole and spliced `--layout` 143, 144, 145.
- **Battle Frontier pots and bench (layouts 264, 354, 355, 390; Brennan "pots need to be 3D", "needs to be 3D").**
  In 3ds_port/scripts/voxel_building_specs.py: frontier_arena_lobby() gains pot_stage (112,47,128,64 h10) and the
  east shelf's planter_e1/e2 (h6) and pot_e3/e4 (h8) standing on it (base 16), before shelf_e; arena_corridor() a
  pot_w (0,47,16,64 h10); frontier_tower_lobby() the orange bench (384,64,400,112 h8, side plain), found again in
  the multi-battle partner room. WJ_ARENA_FLAT_POTS=1 / WJ_TOWER_FLAT_BENCH=1: as before. Generated whole, spliced
  `--layout` 264, 354, 355, 390.
- **S.S. Tidal lower deck bins (layout 278, Brennan "trashcans need to be 3D").** The lower deck's pieces gain three
  turned bins (round="lathe", 10 px, at (2,32), (146,32), (2,192), 12x15). WJ_TIDAL_FLAT_BINS=1: as before.
  Spliced `--layout` 278.
- **Cable Car Station benches (layout 118, Brennan "chairs should be 3D").** cable_car_station() gains the two
  green benches by the west wall, each a seat 8 px tall ((0,119,16,151), (0,152,16,184), side plain).
  WJ_CABLE_FLAT_BENCHES=1: as before. Spliced `--layout` 118.
- **Mirage Tower rocks (Brennan "rocks should be 3D").** add_rock_cards.py gains the Mirage Tower tileset's boulder
  0x202 at (128,80) and rock cluster 0x203 at (144,80); run `PYTHONPATH=<3ds_port/scripts> add_rock_cards.py
  pc_data/voxel/trees.rgba5551 --only-new`. voxel_tree.c stands them as rock mounds on the sand 0x211.
- **Cave rocks (Shoal Cave, Victory Road).** add_rock_cards.py: the Cave tileset's dark rock 0x205 at (160,80) (its own
  colours, bottom layer) and Shoal Cave's pale stones 0x35B at (176,80) (top layer); rock mounds on the sand 0x211.

- 2026-12-15 (Change 13, engine only, no data): Route 106's south wood (Dewford's own small trees 0x23A/0x243 past the
  map's edge) - its floor is the sand 0x124 instead of the trees' green drawing (BeltTreeGround in
  voxel_mesh_builder.c). WJPC_DEWFORD_BELT_TREE_ART=1: as before.
- 2026-12-15 (Change 13, engine only): the woods past Routes 113/114's and Fallarbor's edges (Fallarbor's own ash and
  soil trees) - their floor is the wood's plain ground (VoxelTree_OwnWoodGround: ash 0x218, soil 0x279) instead of the
  trees' own drawing (BeltTreeGround). WJPC_OWN_BELT_TREE_ART=1: as before.
- 2026-12-15 (Change 13, hand edit to the generator's specs + splice): Stern's Shipyard 1F's desk computers
  (voxel_building_specs.py shipyard_1f: monitor_n/m/s, (1, y, 16, y+8) for y 72/120/168, h8, base 10, leave the
  floor less its dark 62627b, side "plain", placed before the desks; SHIPYARD_FLAT_MONITORS=1: as before). Found
  again in Shipyard 2F and Aqua Hideout B1F. Full generation, then splice_buildings.py --layout for 81, 144, 82.
- 2026-12-15 (Change 13, generator spec + splice): Weather Institute 1F's partition posts (institute_1f:
  partition_post_w/e) without their walls= (they stood up north of the post's top as grey spikes), side "plain";
  INSTITUTE_OLD_POSTS=1: as before. Full generation, splice_buildings.py --layout ... 271.
- 2026-12-15 (Change 13, generator spec + splice): Lilycove Trainer Fan Club's partitions (trainer_fan_club:
  partition_w/e) without their end walls= (a thin slanted grey plane at each end); FAN_CLUB_OLD_ENDS=1: as before.
  Full generation, splice_buildings.py --layout ... 107.
- 2026-12-15 (Change 13): Fortree's 4-wide bush (2D7/2DF/2DF/2E7 over 270-272) - its 64x32 card at (128,96) in
  trees.rgba5551 (add_fortree_wide_bush_card.py, run with PYTHONPATH=<3ds_port/scripts>), stood as a mound
  (voxel_tree.c EmitBushMound); its old leaning models dropped from buildings.bin with drop_placements.py:
  35 4242, 35 4243, 36 4231, 36 4233, 36 4234.
- 2026-12-15 (Change 13, generator spec + splice): Trainer Hill entrance's stools (trainer_hill_entrance:
  benches_w (16,237,64,256), benches_e (240,237,288,256), h12, leave the floor's yellow) - their cushions are drawn
  from row 237, past their cells; TRAINER_HILL_OLD_STOOLS=1: as before. Full generation, splice ... 414.
  Note: the splices since 6e8c894c8f start from pc_data's buildings.bin, so the wide-bush model drops stay.
- 2026-12-15 (Change 13, generator spec + splice): Slateport Fan Club's corner plants (slateport_fan_club:
  plant_sw/se from row 147, not 150 - their leaves' top rows lay on the floor); SLATEPORT_FAN_OLD_PLANTS=1: as
  before. Full generation, splice ... 85.
- 2026-12-15 (Change 13, relief hand edit): Route 114's plank bridge (layout 30, x19-22 rows 21-33) raised 8 px
  with a ramp at each end - tools/voxel3ds/route114_bridge_relief.py pc_data/voxel/relief.bin 8.
- 2026-12-15 (Change 13, generator spec + splice): the Weather Institute's exterior is Emerald 3DS's own model
  (weather_institute(art) from its dev branch, copied into our specs as weather_institute_e3ds; its radome solid
  left out - from the PC's camera its far side showed streaked; WJ_WI_RADOMES=1 adds it, WJ_OLD_WI=1 our POL-36
  model). Full generation, splice ... 35 (Route 119's old bush models, already replaced by mounds, are not in it).
- 2026-12-15 (Change 13, relief): Faraway Island's entrance (layout 402) had no relief (the game types it as a room):
  generated by the 3DS relief generator as a drawn map -
  `VOXEL_DRAWN_EXTRA=LAYOUT_FARAWAY_ISLAND_ENTRANCE python3 gen_voxel_relief.py --layouts LAYOUT_FARAWAY_ISLAND_ENTRANCE --output X.bin`
  (117 regions, 37 terraces, -28..64 px, 684 cells), then `splice_relief.py pc_data/voxel/relief.bin X.bin OUT 402`.
- 2026-12-15 (Change 13, buildings): Birth Island's and Navel Rock's ferry terminal (layouts 404, 421; Dewford
  metatiles 0x352-0x377) had no model and lay flat on the sea. New `ferry_terminal()` (ferry_terminal_spec.py here):
  the hall a lean-to SectionPrism (front wall 25 px on row 79, roof rising back to 32 px at z 40), four steel
  trestles as 16x14 PlanPrism boxes 12 px tall. Full generation, then
  `splice_buildings.py --layout pc_data/voxel/buildings.bin DONOR OUT 404`, then the same for 421 (one layout per call).
- 2026-12-15 (Change 13, buildings): the island harbour room (layout 405, Birth Island's and Navel Rock's) had no
  room model - the engine's own walls left its pillar bases flat on the floor and the south railing's top rail
  lying on the sea. New interior spec `island_harbor()` (island_harbor_spec.py here), the Harbor's kit: pillars,
  railings (through, the floor and sea seen between the bars), the back wall. Full generation, then
  `splice_buildings.py --layout pc_data/voxel/buildings.bin DONOR OUT 405`.
- 2026-12-15 (Change 13, engine table): the Battle Frontier's flower planters (General 0x005-0x007, layouts 265 and
  345) raised as boxes 6 px tall - gen_hedges.py now also writes them into voxel_hedges_table.h (PLANTER_*; rise
  PLANTER_RISE=6, env override when regenerating): `python3 tools/voxel3ds/gen_hedges.py pc_data/voxel/buildings.bin
  src/platform/voxel3d/voxel_hedges_table.h`. WJPC_HEDGES_OFF=1 lays them (and Ever Grande's hedges) flat.
- 2026-12-15 (Change 13, buildings): Safari Zone entrance chairs (layout 124: safari_entrance() gains chair_w_back/seat
  and chair_e48/e64_back/seat, 9 px backs and 5 px seats as the houses' chairs; SAFARI_ENTRANCE_OLD_CHAIRS=1 as
  before) and the Weather Institute 1F bed (layout 271: institute_1f() "machine" h17 -> pillow / bed_head / bed as
  house_with_bed, 16 rows up; INSTITUTE_OLD_BED=1 as before). Full generation, splice 124 and 271 (one per call).
- 2026-12-15 (Change 13, buildings): Sootopolis House2's bookcase (layout 308): PLAIN_FURNITURE gains
  "LAYOUT_SOOTOPOLIS_CITY_HOUSE2": [piece("bookcase", [(16, 11, 48, 39)], 21, leave=("d5d5ac",), back=32)].
  Full generation, splice 308.
- 2026-12-15 (Change 13, engine table): Slateport market's price board (0x366 at 10,36) stands as a box 9 px tall -
  gen_hedges.py MANUAL_BOXES writes it into voxel_hedges_table.h (Slateport's models are hand-edited, so it is not
  a generator splice).
- 2026-12-15 (Change 13, buildings): the Battle Tower's lamps are round columns (tower_lamp_spec.py: tower_lamp_plan,
  a 16-gon 12 x 8 px under the drawn top; WJ_TOWER_BOX_LAMPS=1 the boxes). Spliced 268 (battle room), 267 and 391
  (corridors, the lamps found again) and 399 (reception gate, found again), one per call; positions unchanged.
- 2026-12-15 (Change 13, buildings): the Battle Pike's and Battle Palace's glass terminals (cards before) stand as a
  screen block on a post (frontier_terminal_spec.py; WJ_FLAT_TERMINALS=1 the cards). Spliced 349 and 342.
- 2026-12-15 (Change 13, buildings): the Battle Factory lobby's two bins round (frontier_factory_lobby bin_15/bin_17
  plan=round_plan(cx, 187, 6.5, 4.0), round_plan in frontier_terminal_spec.py; WJ_FACTORY_BOX_BINS=1 the boxes).
  Spliced 346.
- 2026-12-15 (Change 13, buildings): the Cove Lily Motel 1F's stairs up stand as 3 real steps in the doorway's recess
  (alcove_steps_spec.py; rise 3, tread 2, back to the recess's back row 13). Spliced 299.
- 2026-12-15 (Change 13, buildings): Devon Corp 2F/3F stair doorways recessed their full drawn width (26 px, under
  the lintel to row 11) instead of one cell (devon_doors_spec.py). Spliced 93 and 269.
- 2026-12-15 (Change 13, buildings): Slateport's Oceanic Museum 1F (layout 86, no models before): its own room
  (oceanic_museum_spec.py) - back wall, glass tanks, round cases as cylinders, glass cases, U counters. Spliced 86
  (0 -> 12 placements). (The 2F's round cases find the 1F's again; 2F not spliced.)
- 2026-12-15 (Change 13, buildings): the Exchange Service Corner (layout 398, only the Tower bench before): its own
  room (exchange_corner_spec.py) - U counter one height, the two sofas (back + seat), the terminal, walls. Spliced
  398 (1 -> 10 placements).
- Project QA - Change 13 (Brennan, Change 12 Pretty Petal flower shop "desk needs fixed", "pillars need fixed"):
  layout 117 re-spliced from `gen_voxel_buildings.py --only flower_shop_room` with the counter modelled whole (plan
  prism, its east end on the slant), the shelf west of it, and the back wall's three pillars standing out of it
  (excerpt `flower_shop_spec.py`).
- Project QA - Change 13 (Brennan, Change 12 Battle Frontier Mart "corner needs fixed" x2): LAYOUT_MART (63, every
  Poke Mart) re-spliced from a full generator run with the back corners on the drawn chamfer, 32 tall as the wall
  (excerpt `mart_corners_spec.py`). Note: `--only` leaves out pieces a room reuses from other rooms' specs (the Mart's
  donor lacked one placement); splice from a full run for such rooms.
- relief.bin (Route 132, layout 48, Change 13 - Brennan's Change 12 Route132_02 "edges need fixed"): the rock in the
  sea at the map's north edge (62..65, 0) stood its top full height to the edge, so the edge's wall down to the sea
  rose there in two triangles (the side slopes' ends) - "ears" out past the rock - with notches of sea along its top.
  Its north row now rounds down to the sea as its south row does (each cell its row 2 cell mirrored north-south):
  `set_relief_cell.py pc_data/voxel/relief.bin 48 62,0 0,0,0,0,0,0,4,4,4,4,0,4,8,8,8,0,4,8,12,12,0,4,8,12,16`,
  `... 48 63,0 0,0,0,0,0,4,4,4,4,4,8,8,8,8,8,12,12,12,12,12,16,16,16,16,16`, the same for 64,0, and
  `... 48 65,0 0,0,0,0,0,4,4,4,4,0,8,8,8,4,0,12,12,8,4,0,16,12,8,4,0`.
- Project QA - Change 13 (Brennan, Change 12 Dewford Center 2F "black spot"): LAYOUT_POKEMON_CENTER_2F (62) re-spliced
  from a full generator run, the counter's stretch behind the first terminal from x 62 (excerpt
  `center_2f_counter_spec.py`).
- Project QA - Change 13: the sofa (Dewford Hall, the Fan Club, Rustboro House1, Sootopolis House3 - layouts 66, 107, 97,
  309) is a seat on short legs with its back standing on it, not a 12 px box; the Contest Lobby's counter flaps (layout
  105) stand shut as counter while the map draws them shut (`when=`). Full generator run, then splice each layout
  (excerpt `sofa_flaps_spec.py`).
- relief.bin (Route 126, layout 42, Change 13 - Brennan's Change 12 Route126_03 "raised water height needs fixed"): a
  stray relief cell on open water (20,18; metatile 0x216, water) sloped 16 -> 0 with nothing round it, its west side a
  thin rock spike standing out of the sea. Flattened to 0:
  `set_relief_cell.py pc_data/voxel/relief.bin 42 20,18 0,0,0,...` (25 zeros).
- relief.bin (Route 129, layout 45, Change 13 - Brennan's Change 12 Route129_03 "raised water here"): the sea between two
  rocks (22,28; a water metatile) sloped 16 -> 0 across the cell, a raised tilted sheet of water. Flattened to the
  sea's 0: `set_relief_cell.py pc_data/voxel/relief.bin 45 22,28 0,0,...` (25 zeros).
- relief.bin (Route 119, layout 35, Change 13 - Brennan's Change 12 Route119_12 "water raised height not correct",
  "support not in right spot"): two bridge cells over the river (23,94 and 23,95; bridge metatiles 0x0f1, 0x0f9) stood
  at 16 px, a raised block of river under the bridge with its last span up on it. Flattened to the river's 0:
  `set_relief_cell.py pc_data/voxel/relief.bin 35 23,94 0,...` and `... 35 23,95 0,...` (25 zeros each).
- relief.bin (Route 124, layout 40, Change 13 - Brennan's Change 12 Route124_05 "spike needs fixed"): the east rock's
  north-west cell (54,18) lay flat at 32 against the west rock's slope down to 16 - a 16 px crease standing up between
  the two rocks. Its west side now rises from 16 as the cell below it does:
  `set_relief_cell.py pc_data/voxel/relief.bin 40 54,18 16,20,24,28,32` (that row five times).
- relief.bin (Route 133, layout 49, Change 13 - Brennan's Change 12 Route133_06 "raised rocks wrong heights it seems"):
  the rock's back rim (6,10 and 7,10; 0x0be, 0x15f - the rim tiles that lie at the rock's 16 elsewhere) stood at 32, a
  ledge a level up along the rock's back with a dark slanted face under it. Lowered to the rock's 16:
  `set_relief_cell.py pc_data/voxel/relief.bin 49 6,10 16,...` and `... 49 7,10 16,...` (25 values of 16 each).
- relief.bin (Route 118, layout 34, Change 13 - Brennan's Change 12 Route118_02 "ground under tree needs lowered
  height"): two cells on the map's east edge (79,5 and 79,6; grass and a tree) stood at 32, a block two levels up under
  a tree among the wood. Lowered to the ground's 0: `set_relief_cell.py pc_data/voxel/relief.bin 34 79,5 0,...` and
  `... 34 79,6 0,...` (25 zeros each).
- relief.bin (Route 120, layout 36, Change 13 - Brennan's Change 12 Route120_04 "weird ground lines"): below the wood
  west of the ponds, the tree row (8-13,42) stood at 80 and the grass pocket in front of it (8-12,43) at 96, and the
  pocket's west end (8-9,43) met the plateau (8-9,44) at 112: two 16-high steps that the original game does not draw
  (no ledge art there), each showing as a thin rock-coloured line across the grass. The tree row now stands with the
  pocket at 96 and the pocket's west end ramps 96 to 112 into the plateau:
  `set_relief_cell.py pc_data/voxel/relief.bin 36 X,42 96,...` for X 8-13 (25 values of 96), and
  `... 36 8,43 96x5,100x5,104x5,108x5,112x5` and the same for 9,43.
- relief.bin (Route 120, layout 36, Change 13 - Brennan's Change 12 Route120_08 "needs fixed"): the lake's south-east
  corner (30,77; 0x098, the water's corner against the rocks) sloped 48 to 64 west to east while the lake round it lies
  at 32: a thin rock wedge pointing out over the water with a dark square of water under it. It now lies with the lake
  at 32, the rocks east of it (31,77) rising from it as the lake's rim does: `set_relief_cell.py pc_data/voxel/relief.bin
  36 30,77 32,...` (25 values of 32).
- buildings.bin (Abandoned Ship deck, layout 186, Change 13 - Brennan's Change 12 AbandonedShip_Deck_00 boxes 0 and 2
  "looks like floor floating", box 1 "missing wall"): the post at (7,4) (model 2983, the shipyard's pilaster with
  another top) and the post at (14,6) (model 1702, found again) each carried a strip of the deck's floor across their
  middles; the side rail's lower piece at (3,4) (model 1729, found again) stood out of line with the upper one (1684)
  with a kink and a gap between them. All three dropped; the map's own drawing stands there (the posts' fronts on the
  cabins' fronts, the rail on the deck's edge): `drop_placements.py pc_data/voxel/buildings.bin
  pc_data/voxel/buildings.bin 186 2983`, `... 186 1702 14 6`, `... 186 1729 3 4` (drop_placements.py now takes an
  optional X Y: only the placement at that cell).
- buildings.bin (Abandoned Ship hidden floor rooms, layout 310, Change 13 - Brennan's Change 12
  AbandonedShip_HiddenFloorRooms_00 box 0 "not correct"): the chairs facing east (0x267 at 2,10 / 33,10 / 37,2;
  model 4881, found again) stood skewed, legs slanting. The spec (ship_hidden_rooms) now builds each as a kitchen chair
  of its own (house_chair: back 2-6, seat 6-14); the room spliced whole from the generator as synced (Emerald 3DS
  a12f1835 + wj_dev patch + that spec change): `splice_buildings.py --layout pc_data/voxel/buildings.bin DONOR OUT 310`.
  The east side rail likewise (Change 12 box 3, "missing wall"): its found piece (14,0; model 1684) stood out of line
  with the drawing below it, a kink. Dropped: `drop_placements.py ... 186 1684 14 0`.
- buildings.bin (Mt Chimney, layout 136, Change 13 - Brennan's Change 12 MtChimney_01 box 0 "needs to be 3D"): Team
  Magma's machine by the crater (14,5-6) was its flat drawing on the rock. A new spec, chimney_machine (PlatePrism, a box
  12 high, front rows 20-32, its glass top rows 8-20 laid back over 12), generated with the synced generator (Emerald
  3DS a12f1835 + wj_dev patch + the spec) and spliced as one placement: `splice_buildings.py
  pc_data/voxel/buildings.bin DONOR OUT 136 14 5`.
- buildings.bin (Magma Hideout 3F 2R, layout 340, Change 13 - Brennan's Change 12 MagmaHideout_3F_2R_00 boxes 2-4,
  "weird machine overlap", "should be 3D"): the long control desk (10,6, 7x3), the console and two tanks before it,
  the drills by the west wall and in the second row, and the domed machines on the east side were flat or found again
  out of place. MAGMA_MACHINES["3F_2R"] now names them (desk 18 high, console 24, tanks 30, drills and domes 16); the
  three domes along the north wall stay found again (made the room's own, they hid the Magma grunt standing before
  them). The room spliced from the synced generator: `splice_buildings.py --layout ... 340`.
- tools/voxel3ds/splice_merge.py (new, Change 13): copies the donor's placements at one cell of a layout into ours,
  their drawing (and their ground patches' pixels) added at the foot of OUR layout's page - nothing else of that
  layout moves. For when pc_data's room or town was made by an older generator than the donor (splice_buildings.py
  needs the two pages to agree texel for texel, and --layout brings every model of the layout as today's generator
  makes it). `splice_merge.py OURS DONOR OUT LAYOUT X Y [--replace]`.
- buildings.bin (Lilycove, layout 6, Change 13 - Brennan's Change 12 LilycoveCity_08 box 0 "Needs fixed and 3D
  reflect off of what original game shows"): the beacon on the point (61,33-34: drum, post, gallery, lamp) stood as
  two flat drawings a step apart. Emerald 3DS's generator (as synced, a12f1835) builds it whole, turned (spec
  lilycove_beacon, ProjLathe); that one placement merged in: `splice_merge.py pc_data/voxel/buildings.bin DONOR OUT 6
  61 33`.
- buildings.bin (Aqua Hideout 1F and B2F, layouts 143 and 145, Change 13 - Brennan's Change 12 AquaHideout_1F_00 box 4
  "needs to be 3D, fix", AquaHideout_1F_01 boxes 0-3 "fix model"): the tanks with their pipes and control panel stood
  as 2x2 blocks 20 high from their cell's top, the tank's dome - drawn from 13 px into the row above - left flat on
  the floor behind. The spec (aqua_hideout, block_tank) now takes the whole drawing, 22 high; each tank's old
  placement dropped and the new one merged in (drop_placements.py ... 143 5426 2 16, then splice_merge.py ... 143 2
  15; likewise 5427 24,19 / 5428 2,23 / 5429 24,24 on 1F and 5565 17,7 / 5566 21,8 / 5567 25,8 / 5568 28,8 on B2F,
  each new placement a row higher).
- relief.bin (Route 134, layout 50, Change 13 - Brennan's Change 12 Route134_08 box 0 "need fixed"): the rock ridge
  running south-west in the shallows (cells 60-70, rows 9-15) lies at 16, but five of its cells stood at 32
  (63,11 / 64,11 / 61,13 and the slopes 64,12 / 61,14 falling from 32) with two slopes beside them falling from 32
  (65,12 / 62,14): bumps a level up with a dark notch between them and squares of the shallows showing at their
  feet. Set to the ridge's 16: `set_relief_cell.py pc_data/voxel/relief.bin 50 X,Y 16,...` for the five, and
  `16,12,8,4,0` x5 (falling east) for 65,12 and 62,14.
- relief.bin (Route 133, layout 49, Change 13 - Brennan's Change 12 Route133_07 "missing texture"): where the rock's
  two-row slope (14,10-11: 32 to 16 to 0) meets its one-row slope (15,10: 32 to 0) the cells' shared edges stood
  apart, a triangle of wall with no drawing (dark). The two cells blended (bilinear: 14,10 corners 32/32/16/0, 14,11
  corners 16/0/0/0): `set_relief_cell.py pc_data/voxel/relief.bin 49 14,10 32,32,32,32,32,28,28,26,24,24,24,22,20,18,16,20,16,14,12,8,16,12,8,4,0` and
  `... 49 14,11 16,12,8,4,0,12,8,6,4,0,8,6,4,2,0,4,4,2,0,0,0,0,0,0,0`.
- buildings.bin (Rustboro house 1, layout 97, Change 13 - Brennan's Change 12 RustboroCity_House1_00 box 0 "needs
  fixed"): the white desk by the back wall (1-2,1-2) stood as an upright white panel - the plain room's two-cell back
  wall took its top as the wall's own drawing. The room now has its own spec (rustboro_city_house1, out of
  PLAIN_ROOMS): the desk 9 high, its drawers the front and its white top laid back, and the sofa (9-10,1-2) its own
  piece, both standing before the wall. Merged in with splice_merge.py: the wall (0,0, --replace), the desk (1,1)
  and the sofa (9,1); the sofa found again at (9,2) (model 6154) dropped.
- buildings.bin (Rustboro house, layout 96 - Rustboro's second house, Change 13 - Brennan's Change 12
  RustboroCity_House2_00 box 0 "needs fixed"): the green cabinet, the white desk and the glass cabinet along the back
  wall were the plain room's wall drawing, flat. Own spec rustboro_city_house (out of PLAIN_ROOMS): cabinet 13 high,
  desk 9, glass cabinet 22, each before the wall. Merged with splice_merge.py: (0,0) --replace (the wall and the
  bookshelf found again, both from the donor), (6,1), (2,1), (10,0).
- buildings.bin (Aqua Hideout 1F, B1F, B2F, layouts 143-145, Change 13 - Brennan's Change 12 "fix entrance",
  "entrances need fixed" (AquaHideout_1F_00 9, AquaHideout_B1F_00 0/7/8, AquaHideout_B2F_00 5)): each doorway in a
  wall (a cell of floor between two wall cells with the wall above it - all warps) stood as a notch cut down to the
  floor, its sides and dark inside askew. aqua_hideout() now runs the wall across it, the door drawn on its face
  (AQUA_DOOR_NOTCH=1: as before); with it the tanks' whole drawing (block_tank, AQUA_TANK_CELL=1: as before). Both in
  tools/voxel3ds/aqua_hideout_spec.py. Generated whole with the generator these rooms were made with (the one with
  the *_spec.py excerpts, not the synced Emerald 3DS tree, whose partitions are taller) and spliced --layout 143, 144,
  145 (replacing the tank merges above).
- relief.bin (Route 118, layout 34, Change 13 - Brennan's Change 12 Route118_00 box 6 "weird height on dirt edge
  here"): the dirt edge east of the small rock at (28-30,3-5): its cell (31,3)
  (0x085, the dirt edge) stood at 16, a block a level up, while the edge's next cell (31,4) lies at 0. Lowered to 0:
  `set_relief_cell.py pc_data/voxel/relief.bin 34 31,3 0,...` (25 zeros).
- buildings.bin (Route 121, layout 37, Change 13 - Brennan's Change 12 Route121_00 box 1 "corner needs to be 3D like
  the rest of the edge"): the landing's curb frame stood raised along its sides but its foot's corners (0x065 / 0x067,
  the frame's foot - not in the "curb" component's tiles) lay flat. The "curb" component (voxel_building_specs.py, in
  the generator these models were made with) now takes 0x065-0x067 too; only Route 121's two landing pieces were
  swapped: `splice_merge.py ... 37 28 16 --replace` and `... 37 32 16 --replace` (other maps' curbs untouched here -
  the curb models elsewhere are gone, gen_curbs.py raises those).
- 2026-12-16 Safari Zone South (relief layout 241): the sunken pen's north-east corner was wrong. The fence blocks at (25,3),(25,4) had made the east wall flat 16, the corner ramp sat at (22,2), and (24,5)/(25,5) formed a stray wedge. Fixed: (22..24,2) north ramp 16->0, (25,2) NE corner 16-4*min(r,4-c), (25,3..5) east ramp 0->16 (4*c), (24,5) flat 0. Set with set_relief_cell.py.
- 2026-12-16 Artisan Cave B1F (relief layout 400): the dark sand ridge at x 4-6 is 16 px high its whole length, but rows 18-28 had taken the terraces' heights from the east (64, 48, 32), a tall wall bending the ridge. Rows 18-28 of x 4, 5, 6 set to the ridge's own cells (copied from row 17). set_relief_cell.py.
- 2026-12-16 Battle Frontier Outside West/East (relief layouts 265, 345): the ledge under the fence's last post (west map x 55 / east map x 0-2, row 15) now holds its top a half cell before dropping: profile 32,32,28,22,16 down the cell on (55,15), (0,15), (1,15); corners (54,15) min(16+4c, p) and (2,15) max(16+4c, p). East map rock fold: (30,7) bilinear 16/16/0/16 and (30,8) bilinear 0/16/0/0, so the cliff at x 30 meets x 29 and x 31 without the little 16 px shelf and its dark side wall.
- 2026-12-16 Battle Frontier flowerbeds (layouts 265 West, 345 East): each bed is now one rounded block 6 px high (planter_bed in the patched spec, PlanPrism over its drawing; PLANTER_BEDS lists West (7,40) 2x4, (14,40) 2x4, (17,45) 5x3, (31,45) 10x3, East (15,34) 5x6, (18,43) 9x3). Made with the synced tree (`--only frontier_planter_bed`), the component pieces dropped (drop_placements.py: West 5028 @8,40, 5031 @20,45, 5033 @32,45 @36,45, 5034 @40,45; East 5095-5097, 5099-5103) and the beds merged at each top-left cell with splice_merge.py --replace (and the duplicate copy the generator lays on the two equal 2x4 beds dropped).
- 2026-12-16 Meteor Falls 1F 1R (relief layout 125, CUTS cells): the cut cells of the cliff columns (metatiles 0x22A, 0x216: x 15-18 rows 26-34, and (1,34), (4,14), (5,14)) had ground 0x201, so each cut laid a light floor triangle on the dark rock. Their ground set to 0xFFFF (rock), by a short script over the CUTS block (cell record +8).
- 2026-12-16 Meteor Falls Steven's Cave (relief layout 431): the corridor's end (18..20,2, wall-top metatile 0x231) was a ramp 32->0 down to Steven's cell (19,3), so he stood over a dark slope. Set flat 32 (the end wall stands right behind him).
- 2026-12-16 Route 105 (relief layout 21): edge fill E rows 0-8, trees 0x1D4/1D5/1DC/1DD, top 16, flat (add_relief_edge.py). The belt past Route 105's wooded east edge (rows 0-7) was the map's border sea, and where it met Petalburg's tree border the sea stood in a diagonal stair of water squares at two levels.
- 2026-12-16 Route 104 (relief layout 20): edge fill W rows 38-39 sea 0x170 (add_relief_edge.py; the existing fill covered rows 40-79). Rows 38-39 of the west edge are the shore and the sand under the sea, but the belt there was the border's woods at land level: a strip of tree ground stood out over the sea with a dark hole at its end.
- 2026-12-16 Route 113 (relief layout 29): (99,1), (99,2) flat 48 (were ramps 48->32 toward Route 111). Their tile (0x075) is the ledge's grass edge; on the ramp it showed as a green square on the dirt, with a tree from the row above standing in the air over it.
- 2026-12-16 Route 127 (relief layout 43): (71,36), (72,36) flat 0 (were a pit dipping to -16 at their shared corner under the sea rock 0x17D/0x17E): the rock showed a dark crease where the pit's slope came through.
- 2026-12-16 Route 118 (relief layout 34): edge fills S x 58-79: the shore's dirt ledge 0x087 one cell out (reach 1, top 0) and the sand shore 0x12C the next (reach 2, top 0), then the border's sea. The forest ran into the sea past the map's south edge; the shore's dirt edge west of it (x 49-57) now carries on along it.
- 2026-12-16 Mt Pyre summit (relief layout 303): rows 13-14 of x 29-31 were the same slope twice (32->20, then a 12 px step up and 32->20 again), a dark shelf line across the rock face. Now one slope over the two rows: row 13 32,30,28,28,26 and row 14 26,24,22,22,20 (down to row 15's 20); the corner cells' touching columns (28: east, 32: west) set to the same.
- 2026-12-16 Victory Road B2F (relief layout 286): the two water rocks (General 0x150/151/158/159 and 0x15A/15B, cells 22-23 x 12-13 and 23-24 x 14-15) were A-frame ridges up to 64 px across both cells. Each is now a round mound over the 2x2's middle point: 48 + 16*sin(pi/2*(1-d/0.6)) px (d in cells, 0 past 0.6), so the rock stands up and its ripples stay at the water.
- 2026-12-16 Mt Pyre exterior (relief layout 302): (11,0) its west column's top two points were 0 (the rest of the ridge's west column 16): a spike/notch at the map's north edge; set to the ridge's own rows 16,20,24,28,32. (13,0) its top row dipped 32,28,24,28,32: flat 32.
- 2026-12-16 Meteor Falls B1F 1R (relief layout 127, CUTS cells): the north rim of the rock shelf (23..25,26) stood 16 px over the floor north of it with no cliff wall, so the relief stitch drew a strip up from the floor in the shelf's light edge pixels - a pale spike poking out over the water at the shelf's NW corner. Each rim cell gets a no-variant cut record (the ground behind the rim runs on under it): `set_relief_cut.py relief.bin 127 X,26 none 32 0x170 none 0` for X = 23, 24, 25 (a cut record also turns the stitch off there).
- 2026-12-16 Route 116 / Verdanturf (relief layouts 32 and 15): the Mart's and the Pokemon Center's roof models reach their back eaves a little past Verdanturf's north edge, under the ground there (Route 116 row 19 flat 32, Verdanturf row 0 a slope 32->16): the ground covered the roofs' back corners. The ground behind them is lowered: Route 116 (91..97,19) rows 32,30,28,26,24 north to south, (90,19) blending from 32 on its west column to that on its east, (98,19) each point the lower of its own and that; Verdanturf (11..17,0) rows 24,22,20,18,16, (10,0) blending from its old 32,28,24,20,16 on the west to that on the east, (18,0) each point the lower of its own and that. Applied by a short script with set_relief_cell.py.
- 2026-12-16 Route 111 (relief layouts 392, the map after Mirage Tower falls - the one Brennan's save shows - and 27): (5,136), the east end of the lower ridge (0x07A), tapers down to the grass on its east side as well as its south: each point -16 - 4*max(row, column) px (was -16..-32 down its rows, level across). Its east edge stood a level over (6,136), and the cliff wall closing that step was drawn in the rock's dark outline colour - a dark notch at the ridge's end.
- 2026-12-16 Route 111 (layout 392, buildings.bin): the log fence's corner placement at (20,137) had a piece of the corner log's bark in its ground patch for cell (0,0) - a dark square flat on the grass. Its non-grass texels are cleared: `clear_patch_bark.py buildings.bin buildings.bin 392 20 137` (30 texels; layout 392 is PROTECTED in e3ds_sync, so a sync does not undo it).
- 2026-12-16 buildings.bin (Aqua Hideout 1F/B1F/B2F, layouts 143-145, and Stern's Shipyard 1F/2F, 81-82 - Brennan's Change 12 AquaHideout_B2F_00 boxes 7 and 8, AquaHideout_B1F_00 boxes 1, 6 and 10, AquaHideout_B1F_01 box 3, AquaHideout_1F_01 box 9): in aqua_hideout() (tools/voxel3ds/aqua_hideout_spec.py) a wall whose cell north is floor reaches back over the 4 px lip its drawing has there (AQUA_NO_LIP=1: as before) - the white line on the floor north of the walls with a strip of floor between; B2F's first row has no notch at 30-32 (the back wall's top was a '.' run, the east wall's side showing in it); B1F's big generator (29-32, 6-11) is its own body (24) and hatch (6, its top running back to the body's front) where the shipyard's submarine capsule and nose found again left a strip of floor between them (AQUA_GENERATOR_FLAT=1); B1F's wall at column 7 ends in its own cap and face, as tall as the other walls, where the shipyard's pillar found again stood as a free post (AQUA_WALL_END_POST=1); 1F's dock flight (13-14, 12) is two real steps (alcove_steps, 4 px rise, 3 tread; AQUA_DOCK_STEPS_FLAT=1); the shipyard's robot (also in the Aqua Hideout B1F) has its arm's lavender for its sides, not its front's edge columns pulled across (SHIPYARD_ROBOT_SIDES=1). Generated whole with the *_spec.py generator and spliced --layout 81, 82, 143, 144, 145.
- 2026-12-16 (Change 13, buildings, Change 12 NewMauville_Inside_05 box 3 "L-shaped white line and dots"): New
  Mauville (layout 185), the thin wall at (29.5, 27-29), placement (29,25), model 5345: its flat strip over the black
  west half of cells (29,27)-(29,28) (y 1/32) took texture coordinates running over other models' texels on page
  373, and its edges let the light floor drawn under the wall show (the line and the dots). Dropping the strip showed
  that floor whole, so the strip stays, painted from one black texel and grown 0.03 west and south:
  `python3 tools/voxel3ds/drop_model_tris.py IN OUT 185 29 25 29 27 29.5 29.1 --fill=4.5,50.5` (new tool).
  The generator's fix (new_mauville_inside's block pieces: a half that is all black should give no floor) is still
  to be made there.
- 2026-12-16 (Change 13, buildings, Change 12 MagmaHideout_2F_1R_00 box 0 "weird rock here"): the Magma Hideout
  machines' models (3096 the capsule, 3097 the console under a dish; layouts 337, and found again in 336 and 341)
  stand one cell deep on their drawing's last row; the rows behind them were flat strips 1/64 over the floor with
  gaps between, textured from texels their page shares with the machines' side pictures - a pale striped slab
  behind the machines. New tool `paint_patch_floor.py`: those strips closed to the cell lines and textured from 16
  new rows at the bottom of page 218 painted with the floor tile 0x308 (tools/voxel3ds/data/magma_floor_308.png):
  `paint_patch_floor.py IN OUT 337 16 16 tools/voxel3ds/data/magma_floor_308.png 0 2`, then the same with `337 14 16`.
  The generator's fix (the machines' pieces leaving no floor strips behind them) is still to be made there.
- 2026-12-16 (Change 13, buildings, Change 12 BattleFrontier_OutsideWest_03 box 3 "needs to be 3D stairs"): the
  Battle Pike's flight up into the mouth (drawing columns 31-48, rows 168-207) stood drawn on the head's nearly
  upright front. In `battle_pike()` (tools/voxel3ds/battle_pike_spec.py, the generator's excerpt) ten steps 2 px
  high and 2 deep stand on columns 32-48 (PlanPrisms, projected as drawn: identical from the game's view, real steps
  from any other), and over those columns the head is cut down to the line through the steps' inner corners from
  z 186 forward. PIKE_FLAT_STAIRS=1: as before. Built `gen_voxel_buildings.py --only battle_pike`, then
  `splice_merge.py pc_data/voxel/buildings.bin X.bin OUT 265 40 17 --replace` (layout 265's page grows to 1240
  rows: splice_merge.py and the engine's TakePage now take pages up to 4096 rows - the 3DS's 1024 is no PC limit).
- 2026-12-16 Sky Pillar top (relief layout 438, LAYOUT_SKY_PILLAR_TOP_CLEAN - the top after Rayquaza's visit, which
  Brennan's save shows; Change 12 SkyPillar_Top_00 "the wall and stairs and entrance doesn't look 3D"): it had no
  relief at all, its wall across the middle and the pillar's outer wall flat on the floor. It takes the relief of
  LAYOUT_SKY_PILLAR_TOP (331, the same map with the floor's cracks): `copy_relief_layout.py relief.bin OUT 331 438`
  (new tool: the records renumbered and spliced with splice_relief.py).
- 2026-12-16 Route 104 west edge (relief layout 20; Change 12 Route104_06 box 0 "Try continuing the rock from the east
  moving to the west"; Brennan 2026-12-16 20:31 "make the engine wide change if it will fix the problem"): the edge
  fill over rows 38-39 (the sea) became four records: rows 32-36 the woods' tile 0x0c7 flat at level 0
  (`add_relief_edge.py ... W 0x0c7 32 36 --top 0 --flat`), and rows 37 (0x016, the grass under the trees), 38 (0x079,
  the rock face) and 39 (0x12c, the sand along the shore) with the new `--extrude` (edge byte 0x10): those cells stand
  as the map's own edge cell on that row carried out west (its heights and depth along the edge, the fill's drawing).
  The sea from row 40 on is the old fill. Engine: VoxelEdgeFill.extrude (voxel_relief.c), drawn in
  VoxelMesh_EmitBorder; WJPC_EXTRUDE_OFF=1 draws the field as before.
- 2026-12-16 Safari Zone Southwest west edge (relief layout 240; Change 12 SafariZone_Southwest_00 box 0, the green
  wedge past the edge under the cliff): it had no edge fills (the border's woods on the field). Rows 0-1 (0x001),
  2 (0x07c, the cliff) and 3 (0x1ef/0x1ee, its foot) are extruded: `add_relief_edge.py ... 240 W 0x001 0 0 --extrude`
  (and row 1), `... 0x07c 2 2 --extrude`, `... 0x1ef,0x1ee,0x1ef,0x1ee 3 3 --extrude --inset 1` - row 3's column 0
  is the ledge's end cap (0x074), so its shape is taken from column 1 (new `--inset N`: the extrude fill's top field,
  hasTop clear). Rows 4 on stay the border's woods.
- 2026-12-16 Route 119 west edge (relief layout 35; Change 12 Route119_16 box 0 "trees height wrong and cut off": the
  river runs off the map's west edge at rows 112-113 and past it the belt had woods at the water's level, a tall
  tree pushed south): rows 110-119 are extruded with `--inset 1` (column 0 is where the map's relief closes the
  river's end): 110 0x017, 111 0x079 (the north bank's face), 112-113 0x206 (the river), 114 0x207 (its south bank),
  115-119 0x0c7 (the woods: drawn on their trees' ground, the 3D trees on it).
- 2026-12-16 Route 119 north edge (layout 35; Change 12 Route119_00 box 2 "the river needs to continue north with
  the ridges alongside"): columns 12-18 extruded north from row 0 - 12-14 0x017 (the west ridge), 15 0x17c, 16-17
  0x206 (the river), 18 0x17a (the east bank): `add_relief_edge.py ... 35 N 0x206 16 16 --extrude` etc.
- 2026-12-16 Safari Zone Northeast east edge (layout 394; Change 12 SafariZone_Northeast_03 box 0 "ground slope needs
  trees down it"): beside the mountain (rows 0-20) the woods' column next to the map was right halves of trees whose
  left halves are the map's rock - left out, their drawing flat on the bare slope. Rows 0-20 now extrude the map's
  edge column with the woods' tiles in the other phase (left halves at column 40):
  `add_relief_edge.py ... 394 E 0x1dc,0x1dd,0x1d4,0x1d5 0 20 --extrude` (rows shifted one too, so the mountain's
  steps fall inside a tree and no ground strip shows between two rows of trees - NE_05 box 1; placed before the
  whole-edge woods fill;
  add_relief_edge.py now inserts a new fill before an overlapping one of the same edge).
- 2026-12-17 every underwater map on the Underwater tileset (layouts 51 52 53 130 146 274 282 283 406 410 411 412;
  Change 12 Underwater_Route125_02 box 0, Brennan: "this sloped darkness of rock needs to be the background throughout
  all the underwater, make it go around the main rock"): past every edge the border's purple rock (0x213) is replaced
  by the dark trench, 0x256 (Route 125's east trench): `add_relief_edge.py ... LID N|E|S|W 0x256` for each.
  Not the Abandoned Ship's underwater rooms (InsideShip tileset).
- 2026-12-17 Route 126 (layout 42) cell 79,0 (Change 12 Route127_00 box 0 "weird edge here"): the raised rock's
  north-east corner sloped 48 -> 32 px east while the cell south of it stood at 48, a triangle hole between them
  showed Route 124 through it as a dark notch. Set flat at 48 like the rock's other row-0 cells:
  `set_relief_cell.py ... 42 79,0 48,48,...` (25 x 48).
- 2026-12-17 Ever Grande City (layout 9) beside the waterfall (Change 12 EverGrandeCity_08 box 0 "Jagged edges and
  missing rock"): the cliff cells at columns 27-29, rows 61-67 had heights that did not follow one slope (column 28 32
  px over its neighbours, row 63 tilted sideways), each with its own dark cut walls. Re-laid as one smooth surface:
  `smooth_relief_region.py ... 9 27 29 61 67` (21 cells, 19 cut records' walls dropped). Rows 68-69 too (tried)
  half-buried the flower patch at the foot.
- 2026-12-17 Ever Grande City (layout 9) west side, Brennan 11:37: "left side mountain needs to be sloped not blocked
  ... match how the front left is sloping downwards" (replaces his Change 12 q3 "B" rough steps): columns 0-3, rows
  1-55 re-laid as one smooth slope down to the map's west edge, `smooth_relief_region.py ... 9 0 3 1 55` (220 cells;
  the steps' 219 cut records lose their walls). smooth_relief_region.py now reads a cell with no relief of its own
  as flat on the base (the sea) instead of failing.
- 2026-12-17 Ever Grande City (layout 9) at the waterfall's right foot (Brennan 12:xx: "The rock in the water has a
  spike off of it on the bottom right of it. And then the rocks in the top part of the circle is deformed"): the
  cliff-foot rock cells smoothed, `smooth_relief_region.py ... 9 27 30 68 69` and `... 9 29 30 70 70` (not the sea
  cells under the rock in the water - smoothing those lifted them and its skirts made a striped line); the rock
  below it (27..29,72) gets its north edge sloped into the sea (lattice row 0 at -176, row 1 half way) instead of a
  16 px wall that the rock-in-the-water's skirt met as a thin spike.
- 2026-12-17 Route 126 (layout 42) west of Route 124's cove (Brennan, Route124_15 after picture, circled: the rock at
  the cove's west corner stepped into the sea as a sawtooth): `smooth_relief_region.py ... 42 6 8 1 4` (the ridge and
  shore cells east of it, rows 1-4; row 0 left - smoothing it opened water panels; columns 7-8 only left the steps).
- 2026-12-17 Meteor Falls 1F 1R (layout 125; Change 12 MeteorFalls_1F_1R_00 box 0 "need fixed"): the cut records of
  the ledge's north row at (17,17) and (18,17) had the rock-in-the-water's bottom tiles (0x158, 0x159) as their
  ground - run on at the ledge's foot it showed as a band of rock pixels; set to the sea (0x170) as the rest of that
  row. (With the engine's model skirts now left out against a ledge a level up.)
- 2026-12-17 Meteor Falls 1F 1R (layout 125) ledge corner (18,17), Brennan's pick "B: flat like the ledge" (the dark
  wedge): `set_relief_cell.py ... 125 18,17` all 16; its cut record's sides byte cleared (its north side's corner
  stood up past the ledge's edge as a dark speck).
- 2026-12-17 Mt Chimney (layout 136) cell 15,6 beside Team Magma's machine (Change 12 MtChimney_01 box 1 "height on rock
  is not good"): its cut record's shape (variant 0x6e) and west side drew a face foreshortened across four levels -
  a thin blue-gray striped slab. Its cut variant dropped (0xFFFF, byte 12 255), sides cleared, and its north edge
  sloped down to the floor north of it (lattice row 0 at 112, row 1 half way) instead of a 64 px wall there.
- 2026-12-17 Mt. Chimney (layout 136), Brennan 18:06 "the whole walkway should be hovering above the lava": the walkway to the meteorite machine (rows 6-7, x 10..14 - row 7 is walkable, keep its height) is a thin deck over the lava: `set_relief_cut.py relief.bin 136 X,Y none 112 0x2bd 0x274 0x0800` for (10..14,6) and (11..14,7). The rock under and beside it is lava: 25 x 112 (`set_relief_cell.py`) and `set_relief_cut.py relief.bin 136 X,Y none 112 0x2bd 0x2bd 0x1000` (FACE_TOP: drawn as lava) for (15,6), (15,7), (11..14,5), (11..15,8). The tip east of the machine and the lava under the walkway are drawn by EmitChimneyDeck (voxel_mesh_builder.c).
- 2026-12-17 19:00 Mt. Chimney (layout 136), Brennan's red boxes round the walkway: the shelf behind it (11..14,5) back up to the walkway's height (25 x 176), drawn in the walkway's rock: `set_relief_cut.py relief.bin 136 X,5 none 112 0x2bd 0x27f 0x14FF` (X = 11..13; BLOCK_WALLS|FACE_TOP), `... 14,5 none 112 0x2bd 0x27f 0x1000` (its east end is EmitChimneyDeck's upright face). The walkway's landing (10,7), (10,8): walls down to the lava beside them - `set_relief_cut.py relief.bin 136 10,7 none 112 0x2bd 0x274 0x04FF`, the same for 10,8.
- 2026-12-17 19:24 Mt. Chimney: the walkway's top cells (10..13,6) and the shelf behind it (11..14,5) drawn in 0x271 (FACE_TOP; 0x27F's edge row read the lava beside it in the atlas): `set_relief_cut.py relief.bin 136 X,6 none 112 0x2bd 0x271 0x1800`, `... X,5 none 112 0x2bd 0x271 0x14FF` (14,5: `0x1000`).
- 2026-12-17 20:57 Route 115 (layout 31), Brennan: north side "use the blue box for reference" (the striped slope west of the map's north ledges): the north edge fills are extruded (edge byte 0x14: the map's row 0 carried north, no step of teeth to a plateau), and a ranged fill x 16..20 in the slope's own tile 0x243 put first (`add_relief_edge.py relief.bin 31 N 0x243 16 20 --extrude`, then moved ahead of the whole-edge fills). The sand corner (0,0) drawn as the sea: `set_relief_cut.py relief.bin 31 0,0 none -16 0x170 0x170 0x1000`.
- 2026-12-17 20:57 Route 114 (layout 30), "remove the weird corner next to the rock": (6,69) laid flat at the rock's ground (25 x 64, `set_relief_cut.py relief.bin 30 6,69 none 64 0x241 none 0`); the ledge's end (5,69) walled: `set_relief_cut.py relief.bin 30 5,69 none 64 0x245 0x245 0x04FF`.
- 2026-12-17 21:13 Route 115 (layout 31), "this one spot needs the same textures": the ramp column x=26 north of the map carried its own cliff texture on with a ranged, extruded N fill, placed ahead of the 0x241 fills (first match wins): `add_relief_edge.py relief.bin 31 N 0x243 26 26 --extrude`, then the record moved to sit after the 0x243 x16-20 fill.
- 2026-12-17 21:13 Route 114 (layout 30), "just some tidying" at the ledge end by the rock: row 69 laid the same as rows 70-71 below it, so the ledge's slope runs straight on down to the rock's ground with no pit or notch (this replaces the 20:57 corner edit): (5,69) 25 x 96, `none 80 0x245 none 0`; (6,69) 96->80 west to east, `none 64 0x241 none 0`; (7,69) 80->64, `none 64 0x241 none 0` (new cell and cut record).

## Project QA Change 14 hand edits (2026-12-29) - whoever regenerates these files must make them again

Reading aids written for it: `relief_at.py MAP x0 y0 x1 y1 [--mt]` (the ground heights of any map as a grid, or one cell's
25 points), `list_relief_cuts.py MAP [x0 y0 x1 y1]`, `list_relief_edges.py RELIEF.bin LAYOUT`, `props/room.py` (a map's 2D
drawing with its cells and models numbered), `tools/qa/whatis.py RUN/shots/NAME px,py` (which map, cell, height, mesh and
picture a pixel of a test picture is), `tools/qa/marks_list.py` (his red boxes as one list).

relief.bin:
- `add_relief_edge.py relief.bin 36 S 0x0A1 34 37 --top 32` and `36 S 0x071 38 39 --extrude`: Route 120's south-east pond
  goes on past the map's edge at its own height (it stood a level higher, a black line between, and from Route 121 there was
  nothing at all), a strip of rock between it and the sea ("black line still there needs to be water", "make this area rock").
- `set_relief_cut_wall.py relief.bin 28 0x069 0x271`: Route 112's cleared tree tops over the pink rock lay on the General's
  brown rock ("there is a faint tree on the ground behind all the trees around here").
- `set_relief_cut_ground.py relief.bin --no-trees`: on 16 maps the ground run on under a ledge's rim was a tree's own tile
  (trunk, crown, shadow ring) - a flat strip of 2D trees in front of the 3D ones; grass (or water) now. And
  `28 0x069 0x271 0x071 0x271` where no brown rock is within a cell or two (176 cells).
- `set_relief_cut_wall.py relief.bin 28 0x272 0x274 13,12 15,14` and `28 0x07C 0x274 0,34 1,34 0,38 1,38 2,38 3,38 4,35
  4,38 5,38 6,38 7,38`: Route 112's upright steps in the pink rock wore a slope's drawing (black streaks) or the brown
  rock's cliff; the pink rock's own cliff now.
- `add_relief_edge.py relief.bin 8 W|E|N|S 0x2D9,0x2E1,0x2D8,0x2DA --extrude --by-slope` (new: the drawing by how the
  carried-out square lies - level, falling south, west, east): Sootopolis's crater goes on past its four edges as the map
  draws it ("the color of the upright step needs to be the same color and texture of the surrounding, also needs to be
  slanted like the surrounding").
buildings.bin:
- `drop_placements.py buildings.bin buildings.bin 2 27`, `9 4710`, `9 4711`, `9 4712`: the old bush models doubled under the
  round bushes.
- `plain_patches.py buildings.bin buildings.bin 27 6 109 17 139 392 6 109 17 139 136 13 31 28 40 26 25 13 25 14 --ground 0x001
  26 25 15 25 19`: the squares of ground some fences and a bridge pillar carried showed pieces of trees, rock and flowers
  (Route 110 "part of a 2D tree still remains here", Route 111 "what is under the steps, should just be normal ground").

**What stands past the maps' edges** is now kept as a list, `edge_fills.json` (`edge_fills.py dump` / `apply`): after a new
relief.bin, `apply` puts every hand-made fill back. New way to make them, and the one to try first: **`carry_edge.py RELIEF
MAP EDGE [FIRST LAST]`** carries the edge on past the map row by row as the map draws it - a wood as the same wood at the same
level, a cliff as the same cliff, a river as the river. That is what made the Safari Zone's east side, Routes 105, 113, 114,
116 and 119 fit ("floating tree needs to be gone", "needs to be a rock wall like the left continuing over", "continue the red
sloped rock to the north", "make this section continue from right to left the rock wall"). A rock whose edge steps up and down
along it: `add_relief_edge.py ... GROUND,SOUTH,WEST,EAST --extrude --by-slope` (Route 116's mountain). A wood set on its own
level instead (`--top`) stands two levels under the number given: trees on ground 48 px up take `--top 80`.

**Caves**: `cave_levels.py RELIEF LAYOUT` works out a cave's heights from its drawing - every drawn cliff face, stair,
waterfall and bridge says how much higher one side is than the other, and the least-squares answer to all of them is written
as level floors one level apart, with the ground going on level under the bridges. `cave_levels_all.sh` runs it on the sixteen
caves it was used for (Victory Road, Shoal, Artisan, Granite Cave). Brennan: "shouldnt be like this underneath the bridges they
should be hovering over the ground not the ground sloped up into the bottom of it". The planks themselves are drawn by
voxel_mesh_builder.c (EmitCaveBridgeCell). Not run on the caves drawn with other tiles (Seafloor Cavern, Cave of Origin,
Marine/Terra Cave, Sealed Chamber) nor on Meteor Falls.
- Route 113's corner by Route 111, cells (99,1) and (99,2): the slope down to Route 111 again (48 44 40 36 32 a row).
- `set_relief_cut_ground.py relief.bin 35 16,44 0x190` (and 16,45 16,46 16,33; 20,33 0x192): Route 119's river under its
  bank and its bridge keeps the shore's dark band ("the water blocks here look raised").
- Route 118: cells (33,6) and (50,16) flat 0 (`set_relief_cell.py relief.bin 34 33,6 <25 x 0>`, the same 50,16); its south shore
  comes out past the edge as beside it: `add_relief_edge.py relief.bin 34 S 0x123 56 56 --reach 1 --top 0`, `S 0x12B 56 56 --reach 2
  --top 0`, `S 0x2BB 57 57 --reach 1 --top 0`, `S 0x12C 57 57 --reach 2 --top 0` ("this edge needs to come out to complete it").
- Route 121's north edge carried on (`carry_edge.py relief.bin Route121 N` 0-25, 27-34, 40-41, 44-79; 0x001 extruded at 26, 39,
  42-43; `0x1D5,0x1D4,0x1E5,0x1E4` at 35-38: "make this area rock", "should be level ground with a stump under the tree").
- Route 120: rows 8..13,42 back to 80 and (8,43) (9,43) back to 96 - the raised trees of 2026-12-15 taken back ("they shouldnt
  have raised, revert them back"); (30,77) `32,32,32,32,32,36,36,38,40,40,40,42,44,46,48,44,48,50,52,56,48,52,56,60,64` with
  `set_relief_cut.py relief.bin 36 30,77 none 32 0x0A1 0x073 0x100F`, (31,77) `none 32 0x0BA 0x07C 0x040F` (the lake's
  corner); the E fill 20-79 out, `0x0C7 0-76`, `0x001 77`, `0x0C7 78-83` extruded in; the ground 0x208 of four cuts is 0x001.
- `palace_pool_relief.py relief.bin`: the Battle Palace's hall, its water 8 px down between banks ("all of this area should be 3D").
- `magma_ridge_relief.py relief.bin` after cave_levels.py on the Magma Hideout's 4F: the ridge east of the lava by hand, its drawing contradicts
  itself (four cliffs up, three down, and the ground in the south runs onto its top).
- `faraway_relief.py relief.bin`: Faraway Island's shore worked out from its drawing with cave_levels.py's solver (its own tiles: 07C, 0A9
  south faces, 073 / 075 west / east, 07B 07D 089 074 corners). Every drawn cliff one level: the wood is the top, five over the sea - by the
  stairs, by the cliffs south of it and by the five cliffs side by side in the west alike, not one floor off a whole level. It had lain at the
  sea's level inside a wall of rock ("needs fixed here", "needs to be 3D" on the flat stairs). The whole stands a level lower than drawn,
  as before, for the pier lies on the water. The generator's cut records of the old heights are out.
- Route 114, the rock's back slope by the bridge (row 69, x 4-7): **a back slope is laid from row to row** - its north edge takes
  the south edge of the row behind (96/80/64/64/64), its south edge the north edge of the row in front (96,96,96 -> 80,80 -> 64) -
  with cuts `none 64 0x241 0x241 0x1000`. That replaces every edit of 2026-12-17 to these cells ("remove spike/slanted wall").
  Heights must be even there: set_relief_cell.py prints "set x y" for each cell it wrote and nothing if it refused.
  The plateau west of the map: the old W fills 8-9, 10-15, 20-36, 36-79 out, `W 0x241 20 79 --extrude --scatter` in.
- Route 119's east edge, all extruded: 0x0C7 20-32, 0x07C 33, 0x0A9 34, 0x091 35, 0x0C7 36-39, 0x07C 40, 0x091 41, 0x0C7 42-74, 0x07C 75,
  0x0A9 76, 0x091 77, 0x0C7 78-102, 0x091 103, 0x0C7 104-139.
- Route 104: `route104_bridge_relief.py relief.bin 12` (rewritten): the dock's deck hovers 12 px over the lake, a two-row ramp at
  each end, the squares in front of it at the water's level ("the bridge needs to be hovering over the water, no water cells
  should be up with the bridge, ramps on either end ... rope and posts"). Its planks, beams, posts and ropes are drawn by
  voxel_mesh_builder.c (`kPlankBridges`, `kPosts`: Routes 104 and 114).
- Route 115 (39,3) (39,4): the terrace's end slopes down (112..96 west to east) like Route 114's edge beside it, and (39,5) is its
  corner: they were level to the map's last pixel - a dark slit a level deep along the seam.
buildings.bin:
- `blender/glb_to_game.py blender/places_outdoors.json`: Trainer Hill (Route 111, both layouts) is a tall building made in Blender
  (blender/make_props.py trainer_hill), its roof cut to the drawing's outline ("there is rock all the way up to where the roof is
  ... should be a tall building").

**Which code lays a face** (new): run a test with `WJPC_QUAD_TRACE=x_z` (or `x_z_ylo_yhi`; the cell place whatis.py gives as "at"),
then `tools/qa/who_draws.sh EXE RUN/out.log`: the function and line of every face over that point. It settles in one run what
guessing with WJPC_SKIP_EMIT did not.

**A mountain's heights from its drawing: `cliff_levels.py`** (new; cave_levels.py's way, for the General's cliffs). Every rock
square says how much higher one side is than the other; all of them at once give every height. Mt. Pyre outside had its two
upper terraces a level apart, ridges two levels high that are drawn one, a pit on the east side ("heights are very wrong on
this section"). Used, in this order (it also moves the feet of the map's cut records):
`cliff_levels.py relief.bin MtPyre_Exterior --anchor 10,18 --as 22,35,078 --as 0,0,073 --as 1,0,073 --as 9,0,073 --as 11,0,073 --as 13,0,070 --as 31,0,075 --as 37,0,075 --pin 33,3,-16 --pin 33,4,-16 --pin 34,4,-16 --pin 34,5,-16 --pin 35,5,-16 --pin 34,6,-16 --pin 35,6,-16 --pin 33,0,-32 --pin 33,1,-32 --pin 34,1,-32 --pin 34,2,-32 --pin 35,2,-32 --pin 35,3,-32 --pin 36,3,-32 --pin 36,4,-32 --pin 35,0,-48 --pin 36,0,-48 --pin 36,1,-48 --pin 37,2,-48 --feet --out relief.bin`
(--as: the top row's corner squares read as plain slopes, a boulder's foot as the cliff's corner it stands for; --pin: rock
nobody stands on, north-east corner.) Then `set_relief_cut_ground.py relief.bin 302 22,8 0x001` and `31,19 0x001` (a gravestone's
picture ran on under the rock: "needs removed under rock").

**The side of an island or a mountain past the map's edge** (new, `add_relief_edge.py ... GROUND,SOUTH,WEST,EAST --extrude --fall --top PX`,
edge byte 0x40): the land goes down a level a square from the map's edge to PX, the sea's level, as the map's own slopes and faces.
With the sea itself as the next fill (`0x170 --top PX`).
- Mt. Pyre outside (302): sea at -272 all round, sides falling west, east and north (`0x071,0x0A9,0x073,0x075`). The dark floor under
  the world (voxel_gl.c DrawUnderlay) lay above that sea and hid it: "weird background shouldnt be brown".
- Mt. Pyre's summit (303): sea at -64 (the map's own water; -80 left a step, the thin line over the sea), sides falling west, east, south;
  (49,36) no lower than -64.
- Southern Island (290): its west side falls to the sea, rows 0-12 (`0x071,0x07C,0x073,0x075 ... --top 0`): "the upside down triangles need removed".
- Safari Zone, the wood north of its three north maps on one level: `239 N 0x1D4,0x1D5,0x1DC,0x1DD --top 96 --flat`, `238 N ... 12 39 --top 96
  --flat`, `394 N ... --top 80 --flat` (that map stands a level higher), and rock carried on at 394 N: 0x071 32-33, 0x073 34, 0x071 35-39
  ("the forest should be the same height").
- Safari Zone South-west (240) W: `0x071 3 3 --extrude`, `0x079 4 4 --extrude` (the cliff's lower step goes on past the edge).
- Safari Zone South (241): (17,7) (17,8) and (25,3) (25,4) are plain slopes again (16..0, 0..16 west to east), their cut records dropped;
  the bike rail's ends are bars at the bank's height now (EmitRailCell), and who rides on a rail stands on its bar ("this needs raised up").
- `set_relief_cell.py relief.bin 27 33,111 <25 x 32>` (and 392): the ledge in front of Trainer Hill level to its end.

**The rocks of the sea routes** (P5 marks: "blue line persists needs fixed", "this one needs fixed on its height", "its like cut off some
of the corner of the rock like its missing"): `sea_rock_levels.sh relief.bin` = `cliff_levels.py` over Routes 124, 125, 127-130,
132-134 with `--where 16` (only squares a level and more off their drawing, and those round them; edges shared with another map
stay). Mt. Pyre's command above also takes `--feet` now. Route 126 (Sootopolis's white cliffs) and Route 131 are not for it: there
the drawing contradicts itself. By hand:
- Route 126 (42), west of Route 124's cove, as drawn again - "the after does not look good, looks to curved, the little section in the
  before needs fixed not the whole rock" (Change 13 had smoothed it): `set_relief_cell.py` (6,0..3) five rows of 48,44,40,36,32;
  (7,1..3) 32,28,24,20,16; (8,2..3) 16,12,8,4,0; `set_relief_cut.py` (6,1..4) (5,0) (5,1) (7,2..4) none 0 0x170 none 0, (7,1) and (8,2)
  320 0 0x170 none 0x0100. The little section was the engine's fill between the two maps (EmitSeamSkirt): a cliff's foot runs on
  as the sea there now, not as its face laid flat.
- Route 132 (48), south-west rock's last row: (69,38) as (70,37), (70,38) (70,39) level 16, (69,39) 0,4,8,12,16; cut records of (69,39)
  (70,38) (70,39) none 0 0x170 none 0. Route 131 (47): (13,36) (13..15,37) sea at 0 (they lay sunk a level under it), the feet of row 38
  and 39 beside them 0. What those squares are drawn as: kArtSwap (voxel_mesh_builder.c). So is the lower half of the reef on
  Mossdeep City's first row, whose upper half is Route 125's last.

**The ground under a rim is the floor behind it: `plain_ground.py relief.bin`** (new; run it after anything that makes cut records
anew). Where the terrace behind a rim is one square deep, the generator had laid that square's own drawing - a rim with the sea, or
the grass, along its top - under the rim in front: thin blue lines across the rocks of Routes 124, 125, 127-130, green ones on Route
119, Ever Grande City, Route 112. And the side a back corner goes on as (`wall`) is of the corner's own kind: the sea's side under a
corner over rock left blue points. About 780 records.

**Rock carried on past a map as rock** (`carry_edge.py`: kSouth, kWest, kEast): a rim goes on as its floor, a corner as its side.
`carry_edge.py relief.bin Route112 S`, `... LavaridgeTown S`, `... Route111 W 80 139 --period 1` and the same for 392 (Route 111 without
the Mirage Tower - every fill of Route 111 is needed for both): the mountain between Routes 111 and 112, which was Lavaridge's red
rock with steps and dark slits past the edges.

**Sky Pillar's top** (331, and 438 once the floors are mended; "needs to be 3D" five times, "the stairs are too far up and you cant go
around the top of them to go to rayquaza"): every rock is a mound of its own stones now (voxel_tree.c, MoundStone: a dome for the
big one and one for each small one; cards (192,80) and (208,80), `add_rock_cards.py trees.rgba5551 --only-new`), on the tower's inner
floors too. The 99 of them that stood as cards 2 px deep are out of signposts.bin (`drop_signposts.py signposts.bin signposts.bin
331:X:Y ... 438:X:Y ...`, every record of the two layouts). The stairs come down in front of the wall (voxel_relief.c: recess 0,
24 px out, the three floor rows before them drawn that much shorter).

**Mt. Chimney (136), round Team Magma's machine** ("fix coloration and weird rock", "weird lines"):
- `set_relief_cell.py` (11..14,5): 176 to 160, 160 to 144, 144 to 128, 128 to 112, west to east, as the row above; `set_relief_cut.py`
  (11,5) none 144 0x272 none 0, (12,5) none 128 0x272 none 0, (13,5) none 112 0x272 none 0, (14,5) none 112 0x2BD none 0. (14,5) is
  drawn as the slope beside it, 0x31C (kArtSwap): its own drawing has the machine's meteorite on it.
- `set_relief_cell.py` (13,11) and (15,12): five rows of 176,168,160,152,144; cuts 274 144 0x271 none 0x0100. (16,10): 110 112 0x2BD
  none 0x0100.
- the machine is a model (`tools/voxel3ds/blender`, chimney_machine), as are the Battle Palace's gate and railings (palace_*).

**Ever Grande City (9), the west side** ("Still black lines here"; the heights below are 5x5 lattices, 16 px a level; `sw(b)` = the
lattice of a south-west corner, 078: b + 0,4,8,12,16 / 0,4,8,12,12 / 0,4,8,8,8 / 0,4,4,4,4 / 0 0 0 0 0; `csw(t)` = that of an inner
one, 089: t - 0 0 0 0 0 / 4,4,4,4,0 / 8,8,8,4,0 / 12,12,8,4,0 / 16,12,8,4,0):
- the flower patch on the slope, (7,40)..(8,40) had no height of its own among sloping squares, so the ground stood in steps there:
  `add_relief_cells.py relief.bin 9 -16 8 8 40 40`; (8,40) -12,-12,-10,-8,-6 / -14,-12,-10,-8,-6 / -16,-14,-12,-10,-8 /
  -18,-16,-14,-12,-10 / -20,-18,-16,-14,-12, cut none -34 0x071 none 0; (7,37) -16,-12,-10,-6,-4 / -16,-12,-8,-6,-4 /
  -16,-12,-8,-6,-2 / -16,-10,-6,-4,-2 / -12,-8,-4,-2,-2; (6,37) four rows of -32,-28,-24,-20,-16, the last -32,-28,-24,-20,-12;
  (6,38) -32,-28,-24,-20,-12 / -30,-26,-22,-18,-10 / -28,-24,-22,-18,-12 / -26,-24,-20,-18,-14 / -24,-22,-20,-18,-16; (7,38)
  -12,-8,-4,-2,-2 / -10,-8,-6,-4,-2 / -12,-10,-8,-6,-4 / -14,-12,-10,-8,-6 / -16,-14,-12,-10,-8. Drawn as rock or grass: kArtSwap.
- the corner by the League's stairs, north-west, as drawn (a block of flowers stood up out of it, a wedge hung beside it): (6,5)
  sw(0), (7,5) csw(16), (7,6) sw(0), (6,6) csw(0), (6,7) sw(-16), (5,5) csw(0), (5,6) sw(-16), (5,7) flat -16, (5,8) csw(-16), (4,6)
  csw(-16), (4,8) sw(-32), (4,7) five rows of -32,-28,-24,-20,-16; (3,5) four rows of -48,-40,-32,-24,-16, the last -46,-40,-32,-24,-16;
  (3,6) -46,-40,-32,-24,-16 / -46,-42,-34,-28,-20 / -48,-42,-36,-30,-24 / -48,-44,-38,-34,-28 / -48,-44,-40,-36,-32; (3,7)
  -48,-44,-40,-36,-32 / -50,-46,-40,-36,-32 / -50,-46,-42,-36,-32 / -52,-48,-42,-38,-32 / -52,-48,-42,-38,-32; (3,8) -52,-48,-42,-38,-32 /
  -54,-50,-44,-38,-32 / -56,-50,-44,-38,-32 / -58,-52,-44,-38,-32 / -58,-52,-44,-38,-32. Cuts, all 0x071 none 0 unless said: (5,5)
  none -32; (5,6) 9 -16 0x001 none 0x0100; (5,7) none -32 0x001; (5,8) (4,6) (4,7) (4,8) none -48; (6,5) (7,5) (7,6) none -16; (6,6)
  none -32.

**The woods west of Verdanturf Town** ("Give me both 1 & 2 to see which one's best", "maybe lower the slope even with the ground, and
remove the 2D trees on the ground beneath the trees"): the floor of the wood climbed three levels to Route 116's rock. Now (1) the
rock comes down behind the wood and the wood stands on the town's level:
`add_relief_edge.py relief.bin 15 W 0x07C 0 0 --extrude --reach 5`, `... 15 W 0x071 1 1 --extrude --reach 5`, `... 15 W 0x07C 2 3 --extrude
--reach 5`, `... 15 W 0x0C6 0 19 --top 32 --flat`; `... 32 S 0x071,0x07C,0x073,0x075 74 74 --extrude --fall --top 0 --reach 2`, the same
`73 73 ... --reach 1`, `... 32 S 0x0C6 72 79 --top 32 --flat`. Which map those squares go with: kClaim in voxel_world.c. (2), the slope
kept and the trees packed closer, is only there to be looked at: `WJPC_NO_BELT_CLAIMS=1 WJPC_PACK_SLOPE_WOODS=1` with a relief.bin without
the seven fills above (`add_relief_edge.py ... --remove`).

**The houses' raised floors** ("whole flooring needs to be 3D", Dewford's first house): `raised_floors.py relief.bin` gives the eight rooms
with a floor of mats a height of 6 px; layouts 64, 67, 74, 102, 119, 122, 244, 299 have records of their own in relief.bin now.
- Abandoned Ship's deck, cells (14,6) rows 112 108 104 100 96 and (14,7) rows 96 92 88 84 80 (`set_relief_cell.py relief.bin 186
  14,6 ...`): the pillar's two cells fall 16 px over a row each, so it stands upright ("pillar looks crooked").
- **The Magma Hideout** (layouts 336-341, 379, 380): `cave_levels.py` knows the Lavaridge set's red cave rock now (TILES; a map's own tile
  set decides which sets it reads) and the machines on it: a machine stands on its last row of squares, the rows behind it are a cliff's
  face or floor as the squares beside it say, as far back as its body reaches. Before, the 4F's cliffs climbed to 72 px on two rows and
  leant out over the drills under them ("top of machine is gone"; two drills were not to be seen at all), its corners stood out as spikes
  ("this needs fixed"), the pools of lava came out as pink steps. The curtain down a map's edge (EdgeOverBelt) is left out round these caves
  as round the Cave set's.
- **Navel Rock's summit** (layout 423; "the main rock formation does not look 3D, the background sky needs to be the nebula sky like sky
  pillar. stairs need to revert back"): `navel_top_relief.py relief.bin` writes its heights: the floor level 0, the top two levels up, the
  steps between them (x 11-13, rows 13-16) where the model's steps are. The rock itself is a model (blender/props_navel.py); of the map only the
  lower floor is drawn (voxel_mesh_builder.c SpaceCell), and the sky is Sky Pillar's (VoxelMesh_SkyPillarSpace).
- **Ever Grande City (9), the rock beside the waterfall and the west foot** (seen in the round of pictures, not marked): the generated heights
  left a pillar at (11,57), the faces beside the falls 16-130 px too high, and four steps of the old west foot sticking out to sea.
  `relay_region.py relief.bin EverGrandeCity 8,56,14,71`, `... 10,44,10,44`, `... 0,55,5,60` (new tool: cliff_levels.py's rules for a
  small region alone, the squares round it held). EmitEverGrandePatch (voxel_mesh_builder.c), a strip for the hole that was in (14,63),
  is only laid while that square has its old cut record.
- **Sootopolis (8)**: (2,15) `112 112 112 112 112 / 108 .. / 104 .. / 100 .. / 96 ..` and the cuts of (2,14) (2,15) (3,15) dropped (a face
  turned sideways among straight ones, red rock in its slots); (56,48), a drawn corner, `16 16 16 24 48 / 16 16 22 36 48 / 16 20 30 40 48 /
  16 26 34 42 48 / 32 36 40 44 48`, cut dropped (a red spike stood on it).
- **Mt. Chimney (136) past its edges** (loose dark bars either side, two dark slits in the south): its terraces go on as the map draws them.
  `add_relief_edge.py relief.bin 136 W 0x271,0x274,0x270,0x272 0 46 --extrude --by-slope --no-corner`, the same for E, `... S .. 0 39 ..`, and the
  plateau behind the crater `... 136 N 0x271 --top 224 --flat`. New: `--no-corner` (edge byte 0x80), the squares beside the map's own rows
  alone; past the corner the land comes down to them (CarriedPoint, voxel_mesh_builder.c). The south's scattered ash trees stand on it.
- **Light on slopes at a map's edge**: a slope's facing is taken from the squares round it; across a map's edge none was known and it
  counted as the bottom of the world, so the outer quarter of every map's edge squares, and every square carried on past one, was lit
  wrongly - a saw of dark patches along carried cliffs. AcrossEdge (voxel_mesh_builder.c); WJPC_EDGE_FACES_OLD=1 as before.
- **Route 103 (19)**: the notch in the cliff's back (a dark arch in front of the woods): (47,0) and (48,0) five rows 48 44 40 36 32, (49,0) `48 48 48 48 48 /
  44 46 46 48 48 / 40 42 44 46 48 / 36 40 42 46 48 / 32 36 40 44 48`; the first two drawn as rock face (kArtSwap). The wall in front of a wood behind a
  map's north edge is left out where the wood's floor comes down to the edge by itself (EmitSeamSkirt).
- **Route 105 / Petalburg's south**: the woods south of Petalburg City go with Route 105's first rows (kClaim, voxel_world.c), one straight coast.
- **A wood on a cliff over the sea** (Route 103's woods where Route 110's sea cuts across them, black squares between them): WoodOverSea.
- **Route 107 (23)**: (30,16) as (31,17), the corner it is drawn as.
- **Route 115 (31)**: the side face (0x243) north of columns 16-20 and 26 also within the first five rows, before the plateau's fills with a
  reach: `add_relief_edge.py relief.bin 31 N 0x243 16 20 --extrude --reach 5`, `... 26 26 ...`. (Fills with a reach go before those without.)
- **Route 116's woods past its east edge**: trees stood a level inside their hill (VoxelMesh_BorderLevel, the rule for the forest east of Route 115
  was asked before the square carried out).
- **All boulders and 145 other models (213 models, 2499 placements)**: low upright sides read their picture exactly on the line between two of its columns,
  the rock's last and the clear one beside it: dark strips and holes on the left of every boulder, changing with the camera. `edge_columns.py
  pc_data/voxel/buildings.bin` (new tool) moves them half a pixel in. Run it again after taking models from the donor (a second run finds nothing).
- **Rocks in the sea whose back row lies on it (Routes 124, 125, 127)**: their back corners (33B/172 and 33D/174) had been laid with heights but without
  the cut of their twins: the sea of their drawing lay on the rock's slope, dark splinters beside it in his light. The twins' records:
  `set_relief_cut.py pc_data/voxel/relief.bin 40 63,1 208 0 0x170 none 0x100` (67,1: 210; 69,4: 318; 71,4: 320); layout 41: 54,1 / 42,4 / 11,11: 318,
  56,1 / 45,4 / 13,11: 320; layout 43: 70,34: 318, 72,34 and 11,57: 320, 9,57: 318 on 0x213.
- **Aqua Hideout B2F (145)**: a dark polygon on the side of the post at 24,21: the end of the wall that runs into it lay in the same plane.
  `drop_model_tris.py ... 145 24 21 23.98 23.0 24.02 24.05 -0.1 1.45`. `same_plane.py` (new) lists such pairs in all maps; the ones left
  in its list are furniture against a wall (never seen) and pieces of one look.
- **Lines on a floor beside a wall (Lilycove's Trainer Fan Club 107, Dewford Hall 66, the house with the bed 80)**: the pieces of floor laid over them had
  their planks a pixel off. Taken out again, and the models' own strips with the line or the shadow with them: the map's floor lies right
  under. places_rooms.json has the boxes ("without"); done with `drop_model_tris.py IN OUT 107 0 6 2.92 6.0 3.01 9.1 0.02 0.034`, `107 9 6 8.99 6.0 9.08
  9.1 0.02 0.034`, `66 13 4 12.98 4.4 13.08 7.1 0.02 0.034`, `80 0 3 -0.01 3.0 2.01 5.1 0.01 0.034`, `80 0 2 -0.01 3.0 1.01 8.1 0.01 0.034`, the laid pieces
  with height 0.035 to 0.05. The rest of two lines is in a picture: `clear_texels.py` (new) `107 0,6 16,51,17,64` and `66 13,4 0,40,1,53`.
- **The islands' harbour (405), its floor**: the south railing stood on a strip of the dock's green floor, and dark squares of the wall's shade lay
  by the two bends of the railings: the generator gives one floor to all models of a room. `set_model_floor.py pc_data/voxel/buildings.bin 405 0,12 170`
  (the sea, as drawn), `... 405 X,Y 3A0` for 0,4 11,4 5,5 9,5 (new tool: the floor under the models that start at a cell).
- **Route 121's north wood (37)**: carried on column by column it had straight lanes of grass to the horizon (columns 26, 39 and 42-43), where Change 13
  had one closed wood, which Brennan had left unmarked. `add_relief_edge.py pc_data/voxel/relief.bin 37 N 0x001 6 6 --extrude`, `... 0x1D5,0x1D4,0x1DD,0x1DC
  7 42 --extrude`, `... 0x001 43 43 --extrude`: the trees half a tree off the map's own row, the one square left over beside each rock.
- **Fences along a cliff's edge (Route 121, Lilycove)**: their feet, sunk a pixel into the ground, stuck out of the rock's face as dark teeth.
  `clip_feet.py pc_data/voxel/buildings.bin 37 6` (new tool; a second run finds nothing). Run it again after taking models from the donor.
- **A room's cut-off front corners** (398, the Battle Frontier's exchange corner; no data, voxel_mesh_builder.c RoomCornerFloor): black in the 2D map, holes beside the 3D
  side walls that run on to the front. The floor goes on there. Rooms with one such square a side (Colosseum, Trade Center, Record Corner, Union Room, Battle Tent
  lobby) keep it: a dark corner under the wall, no hole.
- **`change14_corners.py pc_data/voxel/relief.bin`** (new, 2026-12-30; run last, a second run changes nothing): what a last look over the review's own
  pictures still found, all in one tool with its reasons in the file. Meteor Falls 1F's rock corners (shards of floor and dark triangles beside the stairs and
  the crystals), the corners of the Magma Hideout 4F's lava pool, cyan specks behind Mt. Pyre's summit, Route 119's south log bridge (the banks go on under
  it; the shadow the map draws on the river there is plain water now, kArtSwap in voxel_mesh_builder.c), Route 120's two ledges by the long grass (blocks of dark grass behind them),
  the round east end of the ledge before Trainer Hill (Route 111, two layouts) and the last square of Route 118's ledge by the shore (a stub over the ledge that goes
  on past the edge). Route 120's log bridge has the same strip of light water before its shadow; he saw it and left it unmarked, so it stays.
- **Route 117's hill (33), its two back corners** ("2D tree still there"): (33,0) and (35,0) ended 16 px over the ground beside the trees, a dark upright side
  and a tip of grass in front of it. They come down to the ground now: `set_relief_cell.py pc_data/voxel/relief.bin 33 33,0` with 0,8,16,24,32 on every
  row, `35,0` with 32,24,16,8,0. Drawn as a rock's side that stands on grass (EdgeSlopeRock, voxel_mesh_builder.c).
- **Route 116's east edge (32)** ("ground leaves should not be here"): the wood stood on the ledge north of (99,10) and under it to the south, and its
  floor came down between the two as a bare slope of grass beside the rock. Now the ledge ends beside the map with the rock's own foot and corner, and the
  whole wood stands below it. Out: the extruded fill E 0-19. In, in this order (R = pc_data/voxel/relief.bin): `add_relief_edge.py R 32 E
  0x071,0x079,0x070,0x072 0 9 --extrude --by-slope --fall --top 0 --reach 1`, `... E 0x07A 10 10 --extrude --fall --top 0 --reach 1` (the corner),
  `... E 0x001 11 11 --extrude --reach 1`, `... E 0x1D5,0x1D4,0x1DD,0x1DC 0 9 --top 32 --flat`, the same `10 11`, `... E 0x1D4,0x1D5,0x1DC,0x1DD 12 19
  --extrude`. (General 070 072 078 079 07A are a rock's sides and corners standing on grass, 0A0 0A2 0A8 0A9 0AA the same over water.)
- **The islands' harbour (405)**: a dark blue strip over the hall, the only colour in the black round the room: the wall's top.
  `drop_faces.py pc_data/voxel/buildings.bin 405 0,0 2.0` (new tool: a model's level faces at a height out).
- **Battle Frontier's flags (345, east half; both models)**: each flag's card showed its neighbours on the page too - a white and a dark line beside
  the pole, a grey block on the curb, a green dash at the foot (only where the map stood raised). `crop_card.py pc_data/voxel/buildings.bin 345 23,60
  20 31 2` and `... 345 40,2 20 31 2` (new tool: a card's picture cut to its own).
- **Route 112 (28), (14..15,11..12) and (16..17,13..14)**: two and three levels fell between two squares there, two dark upright squares in the slope
  (Brennan's box "all these spikes needs fixed."). `set_relief_cell.py pc_data/voxel/relief.bin 28 14,Y` with 128,120,112,104,96 on every row,
  `15,Y` 96,88,80,72,64 (Y 11, 12); `16,Y` 112,108,104,100,96 and `17,Y` 96,92,88,84,80 (Y 13, 14): they come down as slopes.
- **Route 112 (28), (0..3,35)**: these four squares behind the trees had no height (a pit five levels deep; the land north of Lavaridge came down to it in
  a dark bulge): the face 80 76 72 68 64 like (4,35) beside them, put in with cave_levels.py's `write()` (new squares; set_relief_cell.py only changes
  squares that have heights). Under the trees on red rock the red rock (voxel_tree.c, 0x211 / 0x20B).
- **Caves' front edges**: Meteor Falls and Navel Rock end at their front rim (two pale triangles hung down at the corners), and a floor carried on under a
  rim stops where the rim hides it (Navel Rock's shafts showed their ladder once more below) - EmitSeamSkirt, EmitReliefStitch.
- **Mossdeep City (7) from the north**: what lies far below a building's square on a rim runs on under it (ModelFlatSkirts: black hole behind a house), its
  sides are rock, and behind the Space Center lies the sea (kArea).
- **Sky Pillar's top (438, the mended one)** had lost its heights when the Battle Palace's hall got its first ones: `cave_levels.py` did not raise the file's count of
  maps (fixed). `copy_relief_layout.py pc_data/voxel/relief.bin OUT 331 438` from the broken top, which kept them.
- **Ever Grande's hedges**: `gen_hedges.py` reads a wall's front on hedge squares only (a signpost before one has the same greys), stands 0x273 too (a run's end on the
  wall across it), and a box covers the pixel column a neighbour left out. After it: copy the table to src/platform/voxel3d/voxel_hedges_table.h.
- **Route 112 (28), the notch at (14..15,11..12)**: squares drawn as level rock come down twice as steeply as the faces beside them - those faces' drawing (kArtSwap); the
  row below stays as drawn (tried, a dark strip).
- **Route 120's pond (36)** keeps the brown line of its south bank: the rule that takes the line off a terrace's rim does not apply under a pond (PondWater).
- **The Battle Factory's quay (265)** ran on under all of the building's drawing, three rows out over the sea. `set_relief_flat.py pc_data/voxel/relief.bin 265
  9,30,13,30:-48 5,31,17,31:-48 4,32,18,32:-48`, `drop_relief_cuts.py ... 265` for the same squares; drawn as the sea in AreaArt (voxel_mesh_builder.c).
- **What lies behind a rim is a floor, not a tree, a grave, a lamp or a tower**: 105 cut records named one (`ground`), bright flecks along the rims.
  `set_relief_cut_ground.py pc_data/voxel/relief.bin 345 0x369 0x001`, `265 0x149 0x001`, `6 0x240 0x19E`, `7 0x2FB 0x170 0x391 0x170 0x396 0x170`, `136 0x2C4 0x271 0x2C5
  0x271`, `302 0x325 0x001`, `303 0x324 0x001 0x325 0x001`, `22 0x243 0x124`, `29 0x20A 0x218`, `30 0x31C 0x279` (and 34,27 35,27), `37 0x026 0x001`; on Route 111 (27 and 392) `5,12 5,13 6,121
  13,122 13,123` 0x001, `21,92 21,93` 0x071, `21,96 21,97` 0x121, `0x3C0 0x109 0x3F7 0x109`.
- **The Battle Pike's island (265)**: patches of sea between its fence and the trees: five squares with a crown over the grass named the sea as the ground under them (`265 37,18 0x001`,
  38,17 39,17 40,18 46,18 with set_relief_cut_ground.py); water runs on a quarter of a pixel under its foot, over the grass. The two rock corners of the quay beside it are
  whole rock now (kArtSwap; a drawing put there must be one the map itself uses, or the square is a hole).
