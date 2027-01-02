# Blender models in the game, and the game's maps in Blender or Godot

Brennan, 2026-12-29: "look into 3D programs Godot and blender for help with 3D". What each can do for this game, what was
tried and what was not worth it: `docs/qa/BLENDER_GODOT.md`. This folder is the part that works.

**A new piece of furniture, a machine, a pillar (Blender -> the game)**

1. Make it. Two ways, both end in `props/NAME.glb`:
   - in Blender by hand: 1 unit = 1 tile (16 pixels), Y up in the .glb (Blender's own exporter does that), the model's
     north-west corner at the origin, picture textures with "Closest" filtering;
   - or in a few lines of `make_props.py` with the kit (`wjkit.py`): boxes, prisms, lathed and round shapes in the game's
     pixels, their colours and drawings cut from the game's own 2D tiles. Run `python make_props.py [NAME]` with Blender's
     Python (`pip install bpy`, 5.3 here).
2. Look at it without the game: `preview.py OUT.png NAME... --floor MAP:METATILE` (Blender draws it).
3. Say where it stands: a list in `places_*.json` (map, square, prop; `"drop"` names the old model it takes the place of).
4. `glb_to_game.py places_X.json` puts it into `pc_data/voxel/buildings.bin`: the picture packed into the map's page, the
   faces lit as the game's other models are, the old model out, its floor kept. `placed.json` is the list of what has been
   put in; whoever regenerates `buildings.bin` runs every `places_*.json` again.

**A map of the game (the game -> Blender or Godot)**

`map_to_glb.py RUN_DIR GROUP_NUM OUT.glb` writes a whole map as the game draws it - ground, trees, buildings, each with its
own picture - from a test run that dumped its meshes (`WJPC_DUMP_TERRAIN_ALL=dump`, `atlas shots` in the test script). Open
it in Blender (File > Import > glTF) or with `godot --path godot_viewer -- FILE.glb` (left button turns, wheel zooms, right
button moves, L the sun; `--shot OUT.png` for a picture) to look round it, measure, or model a new piece beside what stands
there. It is one way: the ground
itself is not modelled in Blender but in `relief.bin` (heights) with the tools one folder up.

A new part for an old model: `"onto"` sets the prop on the model that starts at a cell, and `"without"` first takes that model's
own faces out of the boxes given (`tower_front`: the Battle Tower's front, folded as it is drawn, in place of the flat wall the
folds were painted on). To make such a part again start from the `buildings.bin` before it. `tower_front_straight` is the same
drawing on a straight front, made to be looked at beside it (docs/WALLY_JOURNEY_OWNER_REQUIREMENTS.md, the Tower's lobby).

**Rooms** (Project QA - Change 14). `props_houses.py`: the houses' cabinet, shelves, chests, tables; `furniture_places.py` looks through
all 38 rooms with the houses' tiles for them and writes `places_furniture.json` (`--base` the buildings.bin from before, for the old
models that go). `props_rooms.py`: pieces of single rooms, their places by hand in `places_rooms.json`. Besides models a place can hold
- `"lay"`: a piece of floor over what is there (a painted shadow, a line), `"hang"`: a piece of wall, `"move"`: an old model shifted.
- `"without"` and no `"prop"`: some of an old model's own faces only taken out.
- `"under"`: another floor under single squares, for every model that has them. The old walls have the room's floor under all of their
  squares, also on the black outside: a white line or spot wherever it looks out beside their own black (New Mauville). A floor patch lies
  0.01 over the ground, and past its edge the ground looks out as a hair: `"under"` puts the map's own drawing there.
The kit has `Prop.face()` for a front with openings (compartments, doors set back) and `books()` for what stands in them.
`props_newmauville.py` + `newmauville_places.py` -> `places_newmauville.json`: New Mauville's boxes, tables, consoles, generators, the
reactor, barriers and missing walls; the script finds where each is drawn (`find_pieces.py`: the drawn squares, the old models in them, the
squares outside the rooms). The other big inside maps go the same way.
`props_facility.py` + `facility_places.py` -> `places_facility.json`: the furniture of the Facility tile set (Aqua Hideout), its walls plain
again where things were painted on them (`"paint"`: an old model's picture taken from its page, painted, put back in a place of its own),
solid low walls in place of the railings that run north-south, the walls carried on to their end posts.
The Abandoned Ship's deck and Stern's Shipyard are drawn with the same tiles and got the same pieces (boards lie as stacks of planks, the low walls raised).
`props_ship.py` + `ship_places.py` -> `places_ship.json`: the InsideShip tile set (the Abandoned Ship's hidden rooms, the S.S. Tidal's rooms and lower
deck): the desk as one piece with its chair, the round bin wherever one is drawn, the lower deck's iron stairs up through the east wall.
`magma_places.py` -> `places_magma.json`: the Magma Hideout's machines (Emerald 3DS's models) without the flat floor picture they brought -
on the 4F it showed another drill -, the room's own floor under them.
`props_navel.py` -> `places_navel.json`: Navel Rock's summit as one model, the pale rock with its two upper terraces and eight steps, and the
green mountain under it: the map's own squares at their own depth (TIERS: a terrace a row of drawn cliff, read off the map's columns), carried on past the map's
edges to the west, the south and - mirrored - the east. `cave_corner.py`: the corner squares' shape, as cave_levels.py lays them.
`props_halls.py` -> `places_halls.json` (by hand): the big rooms with single things wrong - Devon's three floors, the Oceanic Museum, the
Fan Club, the flower shop, Mt. Pyre's stairs, the Battle Palace's hall (`../palace_pool_relief.py` lowers its water), Factory, Arena, Trainer
Hill's lobby, Game Corners, Mauville's gym, Lavaridge's spring, Faraway Island's sign and the missing square of its pier.
`trick_places.py BUILDINGS.bin` -> `places_trick.json`: the Trick House's puzzles - their low walls' tops, which were left lying on the floor
behind them, the paper door upright in a frame, shut and open (`"when"`), side walls where a script changes the squares beside.
All of `places_rooms.json`, `places_furniture.json`, `places_newmauville.json`, `places_facility.json`, `places_ship.json`, `places_magma.json`,
`places_navel.json`, `places_halls.json`, `places_trick.json` was put in in one go, on the `buildings.bin` of commit e47d350b5f: whoever changes
one of them starts from that file and `placed.json` again and runs them all, in this order:
`glb_to_game.py places_rooms.json places_furniture.json places_newmauville.json places_facility.json places_ship.json places_magma.json places_navel.json places_halls.json places_trick.json`.
Model numbers in `"drop"` and `"onto"` are those of that `buildings.bin`.
Newer keys (all in the head of glb_to_game.py): `"deck"` - who stands on a square stands so many pixels up (the shop's lady on her stool);
`"drop"` alone - a model taken away, the squares the map's own drawing again; `"without"` with a seventh number 1 - an old model's own floor pieces
too (Devon's dark squares on the carpet were the walls' floor with a painted shadow); `"hang"` with a seventh number - how bright.
`"patch"` with `"onto"` - the floor under single squares of an old model, each a whole square of the metatile, its ground and other pieces kept: the
Battle Tower's mat runs up to the door, its upper row had gone with the old flat wall it was painted on (places_outdoors.json).
Mt. Pyre 4F's stairs are three squares wide: `pyre_stair_cheeks_wide` (props_halls.py stair_cheeks) has the wall at their real edge.
`list_models.py LAYOUT [x0 y0 x1 y1] [--faces]` (one folder up) says what stands in a room and what it is made of.

What stands on the ground outdoors besides furniture: `trainer_hill` (Route 111), `chimney_machine` (Mt. Chimney), `palace_gate` and four
`palace_rail_*` (the Battle Palace). The squares they stand on are drawn plain by `ground` in the places file, by its `floors`, or -
where the season and the shadows matter - by kArea in `voxel_mesh_builder.c`.
