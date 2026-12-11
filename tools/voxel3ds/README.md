# 3D data (the `voxel/` folder) — how it is made

The PC game's 3D buildings/terrain come from **Emerald 3DS's own generators**
(github.com/ZallaxDev/emerald-3ds, `3ds_port/scripts/`), run against THIS repo's map data.
The output folder `voxel/` (buildings.bin, relief.bin, regions.bin, signposts.bin,
trees.rgba5551, gamma_clouds.bin) is NOT in git (≈45 MB). Every release zip must ship the
current one — on 2026-11-13 a zip went out with an old copy and broke the lighting and furniture.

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

## Kanto's mountains (Project ARIA K7, 2026-12-09, session 019khs4X)
Owner: "let's get those 3D". Emerald 3DS's mountain solver (gen_voxel_relief.py) reads the General tileset's rock
by its colours and its tile numbers. FireRed draws the same pieces again in its own hand, so k7_kanto.patch adds a
FireRed reading (search `WJ (Project ARIA K7): Kanto's mountains` in gen_voxel_relief.py): with env `KANTO_DRAWN`
naming FireRed layouts, each FireRed rock tile is read as its General twin (`frlg_twins`: the General rock tile
drawn most like it, pixel class by pixel class, FireRed's rock colours as the General's - `FRLG_ROCK`; the same
metatile number wins while it is within 10% of the best; hand fixes in `FRLG_TWIN_FIX`), every other tile as its
own (never rock); the solver stands them as it stands Route 116, and the export writes FireRed's own tiles back.
Without `KANTO_DRAWN` nothing changes. Made with (5 min with a warm cache, all of Hoenn is solved too):
    KANTO_DRAWN=$(python3 tools/voxel3ds/kanto_relief_changed.py --drawn) \
    VOXEL_RELIEF_CACHE=DIR python3 scripts/gen_voxel_relief.py --output DONOR
then only Kanto's records are taken (pc_data's Hoenn records come from other runs, see above):
    splice_relief.py pc_data/voxel/relief.bin DONOR OUT $(kanto_relief_changed.py pc_data/voxel/relief.bin DONOR)
Checked with voxel_relief_check.py (Route 116 is the reference: 34 flagged cells of 488 rock).
The open edges of the maps whose border block is FireRed's mountain top (0x71) are filled as Emerald 3DS fills
Route 111's (the border block, 32 px, the whole edge): "edges" in assets/voxel/relief_fixes.json, which the
export applies (owner: the Hoenn way, 2026-12-09).

## Kanto's towns: buildings, fences, mailboxes (Project ARIA K7, 2026-12-09, session 019khs4X)
Owner: "Get all towns done"; "the fences and mailbox are flat when they should be 3d". Every Kanto building
outside is built with Emerald 3DS's own builders, one kind per drawing (`kanto_specs._families` in
k7_kanto.patch); FireRed's fences post by post (voxel_fence.py), its log fences log by log, the fence down a column
as a railing band, Saffron's railings and Fuchsia's walls read column by column (as Lilycove's railings, Petalburg's
hedges). Details and the generator changes: docs/KANTO_TASKS.md K7. Made and spliced with:
    KANTO_ONLY=1 KANTO_INTERIORS=0 python3 scripts/gen_voxel_buildings.py --output DONOR     (35 s)
    git show 8736fbd8b5:pc_data/voxel/buildings.bin > BASE      (buildings.bin from before Kanto's towns)
    python3 tools/voxel3ds/splice_kanto.py BASE DONOR OUT                                    (76 layouts)
Splice into BASE, never into the pc_data file a splice made: `splice_layout` drops a layout's placements but keeps
the models and pages they used, so a second splice leaves the first one's in the file, unused (2026-12-10).
splice_kanto.py stops if the ground variants (a metatile less what a model stands for) pass the game's
`VOXEL_VARIANTS` (voxel_atlas.h; raised 160 -> 320 -> 480 for Kanto, as the generator's `MAX_VARIANTS`: Hoenn has
132, with Kanto's 355 since Route 23's walls stand).
It also takes the donor's deck cells of FireRed layouts (2026-12-10: Nugget Bridge's raised deck lifts whoever
walks on it, `kanto_specs.deck_table`, as Route 110's cycling road does) and keeps the deck table sorted, and the
donor's animated texels of FireRed layouts (2026-12-10: Celadon's fountain jets - the ANIM table's runs, each put
on the page its layout has in OUT and checked against that page's texels; Hoenn's runs kept as they were, checked).
Kanto's relief cells under Nugget Bridge's walkway and Indigo's stairs are set level by hand (the mountains reader
reads the planks as falling ground; the models own those cells). After making relief.bin again:
    python3 tools/voxel3ds/patch_relief_cells.py RELIEF.bin 515 0 X,Y ...   (Route 24: x 10-12, y 17-39)
    python3 tools/voxel3ds/patch_relief_cells.py RELIEF.bin 484 0 X,Y ...   (Cerulean: x 22-24, y 0-3)
    python3 tools/voxel3ds/patch_relief_cells.py RELIEF.bin 490 0 10,15 11,15 12,15 10,19 11,19 12,19  (Indigo)

### Kanto's caves (by hand, `kanto_cave_levels.py`)
Owner 2026-12-10: caves "By hand" - heights typed into the reference's `assets/voxel/relief_fixes.json` as Emerald
3DS typed Meteor Falls' and Rusturf Tunnel's, not read by the mountain reader. `kanto_cave_levels.py` reads a room
(roles per tileset, typed by hand in its `ROLES`; corrections per room in its `HAND`) and writes its entry:
    cd 3ds_port && PYTHONPATH=scripts python3 ../../pokemon-emerald-wallys-journey/tools/voxel3ds/kanto_cave_levels.py LAYOUT_ID
        (prints the room's roles, levels, faces that disagree, the heights along its edges)
        ... LAYOUT_ID --overlay OUT.png        (the drawing tinted by height, to check by eye)
        ... LAYOUT_ID --write assets/voxel/relief_fixes.json
Then `gen_voxel_relief.py --layouts A,B,... --output DONOR` and `splice_relief.py pc_data/voxel/relief.bin DONOR OUT
<their layout indices>` (voxel_relief_fixes.layout_index), the patch_relief_cells lines above again, and the
fixes file into k7_kanto.patch. The model, the roles and every fill rule are in the script's docstring (side
strips slope 16 px across the cell with the reference's corners, 2026-12-10). In pc_data since 2026-12-10: 88 rooms
in one gen_voxel_relief.py --layouts run, spliced with their 88 indices (only cave layouts: Nugget Bridge's and
Indigo's patched cells are not touched); check with `kanto_relief_changed.py pc_data/voxel/relief.bin OUT`.
Check one kind: `KANTO_ONLY=1 KANTO_INTERIORS=0 gen_voxel_buildings.py --only kanto_gym --verify --preview DIR`
(every kind must print `exact: wrong=0 missing=0 extra=0  texel density: 0 bad`; with no `--only` the run also
fails on Hoenn's room allowances it did not build and on the box fallbacks, which are never exact - `--preview`
with no `--only` draws previews of every one of the ~900 models: leave it off for the whole run).
The Pokemon Tower is drawn on two maps: its foot on Lavender, its top rows on Route 10. Its model is judged on
Lavender's drawing by `--verify`, and on Route 10's by
    python3 tools/voxel3ds/tower_top_check.py PATH/TO/3ds_port/scripts [OUT.png]   (exit 0: wrong=0 missing=0 extra=0)
Indigo Plateau's stairs cross the seam into Route 23 (two models, one a map): Route 23's walls reach back over the
seam, drawn in Indigo's last 11 rows; `--verify` judges each part on its own map, and Route 23's part over the
seam is judged on Indigo's drawing by
    python3 tools/voxel3ds/stairs_seam_check.py PATH/TO/3ds_port/scripts [OUT.png]   (exit 0: wrong=0 missing=0 extra=0)

## Kanto's signs (Project ARIA K7, 2026-12-09, session 019khs4X)
signposts.bin's Kanto records were made when layouts.json numbered Kanto's layouts otherwise (signs on the wrong
maps). Kanto's records are made again and only they are swapped:
    cd 3ds_port/scripts && python3 -c "import gen_voxel_sign_masks as g; g.OUT = 'DONOR'; g.main()"
    python3 tools/voxel3ds/splice_signs_kanto.py pc_data/voxel/signposts.bin DONOR OUT   (Hoenn byte for byte)
Whoever renumbers layouts (a new layout before Kanto's in layouts.json) must run it again.
