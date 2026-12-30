# How the 3D ground was fixed - what worked, so it is not worked out twice

Notes kept because Brennan asked for them ("annotate a note for future help"). Each one: what it looked like, what was wrong,
what fixed it, where to see it. The hand edits themselves are listed in tools/voxel3ds/README.md.

## A mountain that ends at the map's edge: Route 115's north rock (the model to follow)

Brennan, 2026-12-29, on Route 115's north rock: "no this looks good, annotate a note for future help on the north rock, the
slope and everything there looks perfect."

What makes it look right:
1. **The map's own first row is carried on past the edge** at each square's own height (an *extruded* edge fill, edge byte 0x14:
   `add_relief_edge.py RELIEF 31 N 0x241 ... --extrude`). No plateau at one level, no "step of teeth" between the map and the fill.
2. **A slope that reaches the edge goes on as the same slope in the same drawing**: the ramp column x = 26 has its own fill in its
   own striped tile 0x243, placed ahead of the plain rock's (the first fill that matches a square wins).
3. The rock past the edge is in the rock's own colour and as bright as the rock beside it.
(Commits 990a4748aa and 87cfad6b13.)

## Land past an edge in general
- First try `carry_edge.py RELIEF MAP EDGE [FIRST LAST]`: the edge carried on as the map draws it, row by row. It fits woods,
  cliffs and rivers without a single number set by hand.
- Where the edge goes up and down along its length: `add_relief_edge.py ... GROUND,SOUTH,WEST,EAST --extrude --by-slope`.
- Two maps side by side must have the same heights along their seam. A dark slit there = one side slopes, the other is level to
  its last pixel (Route 115 (39,3..5) against Route 114): `relief_at.py` both sides, give the level one the slope.
- A rock's upright side past the edge is lit like the ground (SeamLit in voxel_mesh_builder.c), else it is a black band.

## A spike, a slanted wall, a wedge on the back of a rock
The rock's back slope must be laid **from row to row**: the north edge of a square = the south edge of the square behind it, its
south edge = the north edge of the square in front. Single squares set by eye give spikes (Route 114 took six tries by eye, one
this way).

## A mountain whose terraces and ridges do not agree with each other
Do not mend squares one by one: `cliff_levels.py` (outdoors) or `cave_levels.py` (caves) works the whole map out from its drawing.
Mt. Pyre outside went from "heights are very wrong" to right in one run; draw the result over the map first and look for numbers
that are not whole levels - a tile read wrongly (`--as`) or a corner the drawing leaves open (`--pin`).

## An island or mountain that is cut off at the map's edge, sky or brown behind it
`add_relief_edge.py ... --extrude --fall --top SEA`: its sides go down into the sea. If the sea itself is missing: look whether the dark
floor under the world lies above it (it goes under the lowest land now), and whether the map's own water has the sea's level.

## A forest past the edge with cut-off trees
Give it one level (`--top GROUND+32 --flat`, the same in every map beside it: a map lifted by a level needs 16 less). Behind a higher rim its floor
runs on level under the rim (WoodEdgeCorner).

## A picture of trees, bushes or long grass on the ground
A face that borrows the drawing of the square beside it must take that square's *bare ground* (TreePlainGround, TreeBareUV), never its picture.
Ground run on under a ledge: `set_relief_cut_ground.py --no-trees`.

## Caves with sloping floors, bridges with ground up under them
`cave_levels.py`: heights worked out from the drawing's cliffs, stairs and bridges together; floors are level, bridges hover.

## A building with the ground's drawing on its roof, or too low
Model it: Blender's kit (tools/voxel3ds/blender, make_props.py), the drawing laid on the shape it shows. Trainer Hill took 30 faces.

## A thin blue or green line across rock, along a rim
The ground laid under the rim is a neighbouring rim's drawing, with its own strip of sea or grass on top: `plain_ground.py relief.bin`.
A few blue points beside a back corner: the side it goes on as is the sea's; the same tool.

## A rock at sea with a hole, a block on it, or a corner missing
Its heights do not agree with its drawing: `cliff_levels.py relief.bin MAP --where 16` (tools/voxel3ds/sea_rock_levels.sh has every sea route).

## Land past a map's edge in the wrong rock, with steps and slits
`carry_edge.py relief.bin MAP EDGE`: the edge itself carried on, a rim as its floor, a corner as its side. Route 111 has two layouts
(27, 392): both.

## A small thing that is a flat card (rocks, pebbles)
A mound of its own drawing: a card (`add_rock_cards.py`), the ground under it (VoxelTree_GroundMetatile), a dome for every stone (MoundStone).

## Black lines, bands and smears behind rims and corners of rock
Look with **his** light settings (gammaLight=1): its sun stands in the south, so everything behind a rock was in the rock's own
shadow - thin on a step, blocks of it along a coast. The land casts nothing under that sun now (voxel_lighting.c, SunInTheSouth);
houses, trees and boulders do. What still showed were layers under the rock seen through a crack: each takes the light of the open
ground beside it (OpenGroundLight, EmitCutGround, the strips of EmitReliefStitch), and the ground behind a rim runs on in the lower
half of its drawing, so that no second rim line lies on it. Test with `CFG=` his cfg as well as the plain one.

## A whole field, or all the water of a map, darker than the rest - only sometimes
It depends on the map before it: a map is placed at the height of the seam it was reached over. Ground that lay as high over its
base as the base lay under the world was tested against the sun twice lowered, and stood in the dark (ObjectAt; Route 114 from
Route 115). To look for such a thing shoot the place after other maps, not only first in a run.

The same goes for wrong **colours** (orange grass on one visit, gold on the next): a map's palettes were read out of a ring of
twelve that the next new tile set could overwrite (Voxel_ResolvePalettes). Anything handed out as a pointer into a small ring is
a suspect when a fault comes and goes with the way one came.

## Railings, gates, posts drawn on the ground
Blender's kit again (palace_rail, palace_gate): 1 px up the picture is 1 px high for what stands at the front; the ground under them
plain through kArea in voxel_mesh_builder.c (areas, also under models).

## Black lines in the middle of a slope
One square among sloping ones has no height of its own (a flower patch, a sign, a path): it stands level, and its four sides show
as steps. `relief_at.py LAYOUT x0 y0 x1 y1` shows a hole there; `add_relief_cells.py` gives it a height, `set_relief_cell.py` the
slope between its neighbours' edges.

## Ground showing through a tree at the foot of a terrace
A small tree of the wood past an edge leans with the ground; right before land that is a level higher the ground's edge cuts through
its crown. There it stands upright now (voxel_tree.c, BeltCliffBehind).

## A wood on a slope between a town and another map's mountain
Carry the mountain's own edge on behind the wood (`add_relief_edge.py --extrude --reach N`, falling to the ground at its end with
`--fall`) and keep the wood on the town's level. Squares that lie nearer to a second map go with it unless kClaim (voxel_world.c)
says otherwise.

## A front that "caves in"
A drawing that folds (walls running back to a pillar and forward again, drawn 2:1) painted on a flat wall. Let every column of it down
by as much as the fold sets it back, so that frames and window tops run level, and put it on walls that do fold (make_props.py, tower()).

## A whole batch of pictures black
One room's script holds the game (the Battle Tower's partner room waits for a challenge): every later stop of that run is black. That
is what happened to twelve "after" pictures of Change 13. `w.sh` names black pictures now; such a stop goes alone, with its flag set.

## Furniture in a room that looks flat, or like a card
First `list_models.py LAYOUT`: is there a model at all? Some cabinets were only painted on the wall. Then build it with the kit: compartments
and doors set back, drawers and knobs standing out, a lid that laps over, 10 px deep. If the piece is drawn in more rooms, let a script
find them (furniture_places.py) - he sees the same cabinet in the next house.

## Lines and dark patches on a room's floor
The drawing's own contact shadows and outlines beside walls and furniture, laid flat; or the ground metatile of a wall's model showing
between its patches (green lines: mats under a stone floor). `"lay"` in a places file puts the plain floor over them. A painted shadow
that is a metatile of its own along the walls is drawn as the light one (voxel_mesh_builder.c, 0x224, 0x221, 0x320, 0x323).

## Something of the drawing painted on the wall behind (a second cabinet, a second window)
`"hang"` a plain piece of the same wall over it.

## Find out who draws it before changing anything
`tools/qa/whatis.py` for the map, square and height under a pixel; `tools/qa/cell_faces.py` for every face drawn for one square; `WJPC_QUAD_TRACE` + `tools/qa/who_draws.sh` for the line of code.

**A person stands beside his square** ("he looks a little to far to the right still"): a card between cliffs is moved towards the camera so
the rock stays behind it (voxel_entities.c CardPush); it has to come along the line to the camera's eye (sEye), and as much smaller as it
is nearer, or it slides off its square the further it is from the middle of the picture.
**A machine or a house shows its own foot once more on the ground**: the ground carried on behind a raised rim (EmitReliefStitch) or the
square under a model took the square's own drawing; the model's floor (`ground` of its placement) has to be a square the map is drawn with.
**A summit drawn with the land far below it** (Navel Rock): the drawing shows the lower terraces small and dark round the rock; as relief they
stand up as steep strips of the same height. One model with each drawn terrace at its own depth, in the map's own squares, and the space sky round it.
**A piece of furniture wavy, skirted or doubled inside a room**: the room stands twice - once as models, once by the old raised-room pass
(voxel_mesh_builder.c RaisedBlockCell). That pass leaves squares with a model alone now; WJPC_RAISED_ROOMS_TWICE=1 shows the old picture.
**Odd dark squares on a carpet beside walls and desks**: models bring their own flat floor pieces, with the painted shadow of the square they were
cut from. `list_models.py LAYOUT --faces` ("looks (0 -1 0)" at 0.03) finds them; `"without"` with a seventh number 1 takes them out.
**The ground under a new model has gone flat** (a sunk pool, a slope): a model levels the relief of every square it covers. Make the model
only as big as what stands (the Palace's hall: the three rows with the wall, not the room).
**A door that opens** is two models with `"when"`, and the two must not start at the same square: the second would take the first one's place.
**A wood or a town in a pit with its cliffs round it like a wall** (Faraway Island): the generated heights had stopped at the edge of what they knew
as ground. Give cave_levels.py's solver the map's own cliff tiles and pin the sea; when no floor comes out off a whole level, the drawing agrees.
**One rock standing out of a right slope** (Ever Grande beside the falls): lay that piece alone again from its drawing, `relay_region.py`, the
squares round it held; the old cut records of those squares go with it.
**Loose dark bars, slits and saw teeth past a mountain map's edges** (Mt. Chimney): carry its sides on as the map draws them,
`add_relief_edge.py ... --extrude --by-slope --no-corner` (level rock, face south, side west, side east) with a flat fill behind; dark
patches repeating every square are light, not shape (AcrossEdge).
