# Blender and Godot for Wally's Journey: what was tried, what works

Brennan, 2026-12-29: "look into 3D programs Godot and blender for help with 3D". Tried on the game's own data the same day,
with Blender 5.3.1 and Godot 4.8. Both are free; nothing here needs a licence, an account or a change to what players
download.

| | Blender | Godot |
|---|---|---|
| What it is | a program to model things in 3D | a game engine: it runs games made in it |
| For this game | **yes: furniture, machines, pillars, stairs, counters** | **a viewer, no more** |
| Tried | the houses' orange chair, both ways round, in six Rustboro houses: in the game | Littleroot Town opened in it, with sun and shadows |

## Blender: the way for anything that has to be a real object

The models that were wrong most often (chairs, crates, machines, glass cases) were made by standing a drawn tile up or
pulling it out of the floor by a few pixels. That is why a chair was a slab and a tank a box with its front drawn on. In
Blender the object itself is built - seat, back, four legs - and the game's own drawing gives it its colours, so it still
looks like the game.

How it goes in: `tools/voxel3ds/blender/README.md`. In short: model -> `props/NAME.glb` -> `places_*.json` says where ->
`glb_to_game.py`. A model made by hand in Blender goes the same way as one made by script, so either of the two of you can
make one, drop the .glb in the folder and have it placed.

What it does not help with: the ground itself (hills, cliffs, stairs cut into a mountain, the land past a map's edge). The
game builds that from the 2D map and a height for each corner of each square (`relief.bin`); a hill modelled in Blender
would no longer match where people walk.

## Godot: good to look with, not to build with

The game's 3D is its own drawing code, tied to the game's own maps, people and battles. Moving it into Godot means writing
that code again there - months, with everything already approved to be done again - and would fix none of the marks on the
review pages. What it is good for: `map_to_glb.py` writes a map as the game draws it and `godot_viewer/` opens it, to turn it
round and look at it from sides the game's camera never shows. Blender opens the same file.

## Order of the models

From the marks on the Change 13 pages, the ones that need an object built: New Mauville's crates, generator and desks; the
Aqua hideout's machine, tanks, consoles, drawers and glass tables; the museum's cases; Devon's desks and display; the
Trainer Hill, Factory, Palace, Pike and Arena counters and gates; the flower shop's stands; the fan club's couches; the
Tidal's bins and chairs; the house cabinet. Each one is done as the chairs were, with a before and after picture.
