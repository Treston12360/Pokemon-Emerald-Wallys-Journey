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
**A fix that is good in the test and "still not fixed" in the game**: the world stands each map as high as the seams on the way to it ask
(voxel_world.c: Route 115 at the world's zero from Rustboro, three levels up from the north), so anything laid at the world's zero, or
looked up a few rows round a point, is right on one way and wrong on the other (the forest past Route 115's east edge: whole trees or cut
ones; a house with its shadow, or a piece of it). Test every change past an edge at both: `WJPC_TEST_LIFT=0` and `=48` must give the same
picture (tools/qa/compare_levels.py; the count of the last full run is in tools/qa/README.md).
**A line along a wood's edge, dark or light** (Littleroot, Route 101): two grounds that meet with their light taken at different points. The
land past the edge takes it at the very points the map's squares do (EmitEdgeLit), the trees' own ground squares over it too.
**A strip of ground standing up through a tree's crown** on the seam of two maps: one half leans back, the other stands steep
(voxel_tree.c, both halves ask both maps now).
**Dark stars, blots and pieces on the ground beside rocks, in his light only**: the corner's mean face baked into the ground next to it. The
Gamma light works faces out by itself, so only cast shadows are baked there (voxel_lighting.c PieceFaces).
**Dark patches on the water by a bridge, a band with a hard edge that reads as raised water**: the deck's shadow in pieces. Decks throw none
(DeckShadows). `WJPC_LIGHT_TRACE=X,Z` says what stops the sun for a point.
A dark band the map itself draws on the water south of a bridge stands apart from the lifted deck. Dark ground under the deck closes the gap from the south, but
shows as a dark strip north of the bridge to someone who stands there: draw the band as the plain river (kArtSwap, Route 119).
**An upright dark square in a slope of rock** (Route 112): the drawing jumps two or three levels between two squares. Let the squares beside
it come down as slopes (`set_relief_cell.py`), not a wall.
**Stripes, dashes, saw teeth or a "weird line" that are there one time and gone the next, or crawl as the camera moves**: two faces in one plane,
the graphics card takes either, pixel by pixel. `tools/qa/flicker.py` on two runs at different levels names both faces and the square. Which ones
there were: a back wall in the plane of its own front (EmitNorthFace, a ridge without thickness: Mt. Pyre's summit), a map's edge wall and the
land's own wall past it (EdgeOverBelt), the end of a slope or a flight lying on the next square's ground (LevelPieceOff), two fills under one rim
(half a pixel each: now 1/2 and 5/8). Move one a tenth to a quarter of a pixel, the one that belongs behind; never both.
**Dark strips and holes on the left side of every boulder**: a face that reads its picture exactly between two columns (`edge_columns.py`).
**A grey block or a line beside a flag, a card with bits of something else on it**: its picture reaches into the next one on the page (`crop_card.py`).
**A black triangle in an inside corner over a drop** (the Frontier's quay): every wall here leans as many rows north as it is high; beside a back
that stands upright its foot stops short of the corner (NorthFaceCorners).
**A height that changes with the way you came though nothing lies at zero**: a rule with a fixed number of levels in it ("higher than 3") has to count
from the ground there (BeltBase), not from the world's zero.
**An edge that is right in every test picture and wrong when he walks there** (Route 116 above Verdanturf's cave: a pale band with a wall in it):
a map was built once and kept, so its edge stayed as it was laid before the next map came into reach. A test that warps to one place never
sees it. A map is built again when the maps beside it change (voxel_gl.c BesideSignature; WJPC_EDGES_KEPT=1 old). Test every change at an
edge in two orders of stops as well as at two levels (tools/qa/README.md, "two orders").
**A dark post or thin wedge standing in a wood at a map's edge** (Route 112 seen from Route 113; two in the Safari Zone's ground): the edge's wall went
up to the level worked out for the wood's square, which near a high mountain is the mountain's. It goes to the wood's floor where that is laid
(EmitSeamSkirt topH; WJPC_EDGE_WALL_SQUARE_LEVEL=1 old).
**Something he had called good has changed again** (trees back on Route 115's north, "the tree should not be there"): a new rule took a branch before the old
one was asked. After every round compare the stops of his last review with their old pictures, also those he had not marked.
**Loose dark blots on level ground or water beside a rock** (Route 120's pond, Mossdeep's shore): the tips of the shadows of trees and houses whose other
half the rock hides. The land throws no shadow and its slopes show none, so what stands behind it, or half a level and more over the point,
throws none past it either (voxel_lighting.c LandHidesShadows; WJPC_SHADOWS_THROUGH_LAND=1 old).
**Dark splinters of sea or grass beside a rock's back corner**: a square laid with heights but without a cut record: the ground in its drawing goes up the
slope with the rock. Give it the record its twin has elsewhere (`list_relief_cuts.py`, `set_relief_cut.py`).
**A floor laid over a line shows as a patch, its pattern a pixel off**: take the line's own strip out of the model instead (`drop_model_tris.py`,
`clear_texels.py`); in rooms the map's floor lies right under every model.
**A dark polygon on a post or a wall's end**: two pieces in one plane (`same_plane.py`).
**One square of a rock's step black among lit ones** (Route 111's north): an upright wall that runs aslant had its light worked out as if seen from
behind, by a rounding error (voxel_lighting.c LightFace; WJPC_UPRIGHT_FLIP=1 old).
**A straight lane of grass to the horizon through a wood past a map's north edge**: `carry_edge.py` carries each column on by itself. Lay the wood in one
piece, half a tree off the map's own row, and leave the odd square beside a rock or a fence (Route 121).
**Slivers of grass in the corner of a ledge** (Route 120): the ground run on behind a ledge went past the place where the square's own ground comes down
to it, and a strip was laid for a step that is only a point (voxel_mesh_builder.c EmitReliefStitch; WJPC_STITCH_PAST_SLOPE=1 old).
**A brown corner on a lawn over a terrace** (Ever Grande): the ground run on under a cut square was the one of a neighbour a level higher or lower. Not a
neighbour whose foot lies a level over this one (WJPC_RUNON_TERRACE=1 old).
**A dark triangle beside a rock's cut corner**: the wall at the side of a face was also laid where the cut leaves no rock on that side
(NorthFaceCorners; WJPC_NCORNER_CUT=1 old).
**A pale sliver between a rock and a flight of stairs that looks like a gap** (Route 114): the flight's side wears the rock next to it, there a corner
with a light rim. Give it a piece of rock without a rim (EmitFlightSides).
**A test picture without something the game does draw** (the see-through, a room after a fade): the picture was taken too early, not the game at
fault. Look at it in motion before changing the game (WJPC_SEE_SETTLE=1, `wait 60` after a warp).
**A dark upright square with a tip of grass at a hill's back corner** (Route 117): the corner square ends a level over the ground because a tree stands beside
it. Let its slope run down to the ground (`set_relief_cell.py`), also a slope twice as steep as the others.
**Plants or loose things that lie elsewhere on the next visit** (the sea floor): scattered by the world's squares, which start anew where you come in. By the
map's own squares (`x - inst->originX`).
**Blots of grass or rock on the foot of a building's side wall, other blots at the next step** (Lilycove's department store): the ground's own upright side
stands in the wall's plane. All models are drawn a hair nearer now (voxel_gl.c, glPolygonOffset; WJPC_MODELS_NO_OFFSET=1 old), so between a model and
the ground the model always wins. Two pieces of the ground, or two of one model, still have to be parted by hand (`flicker.py`).
**A wood whose leaves shimmer along the lines between its crowns as you walk**: the crowns reach over their neighbours in one plane. Each is turned a hair
now, so that the right one lies over the left one (EmitCrownCard; WJPC_CROWNS_IN_PLANE=1 old). Same for any row of cards that overlap.
**Dark bars across a cliff's face in a map's first row** (Route 127): the wall down to the lower map north of it, in the face's own plane. Not laid where the
square's own face falls a level there (EmitSeamSkirt).
**Something that is only wrong when you come from the next map** (a dark strip across Route 119's river, coming up from Route 118): a map is laid while you
are still far away, and the land past its edges is not known as it will be: a neighbour not there yet, or its tiles not at hand (a wood
for a river's end). Both are in BesideSignature (voxel_gl.c): what a map's edge depends on belongs there, then it is laid again when that changes.
To find such places: shoot a place once coming from the map beside it and once from far away.
**A shard of floor or a dark triangle beside stairs, where two cliff faces meet** (Meteor Falls 1F): the square of the corner is one leaning plane. A corner
that lies in is the higher of its two faces at every point (`max`), one that stands out the lower (`min`): change14_corners.py has both as functions.
**Blocks of darker grass behind a ledge** (Route 120): the ledge's top goes up and down by 2 px from point to point, and a slope up to it faces away from the
sun. Its top level, its back upright (the north or west edge at the top's height): nothing of it is seen from the south.
**A black slit or triangle in the foot of a wall inside a cave, by a ledge seen from behind** (the way out of Meteor Falls): the ground beside the wall steps up,
and the two squares' walls end each at its own ground. EmitLedgeSide closes it (WJPC_LEDGE_SIDE_DUMP=1 lists them). Test all caves at once with F7 on (what
is not drawn is magenta) and count magenta that the scene encloses.
**One tree with a flat top before a rock wall past the edge** (Route 117): even upright its crown ran into the wall. It stands half a square forward
(voxel_tree.c, WJPC_BELT_TREE_FORWARD_OFF=1 old). `whatis.py` names the trees past the edges too, with WJPC_DUMP_BELT_TREES=trees.bin.
**One flat picture of a tree on the rock past an edge** (north of Route 117): the square carried on from the map's edge wore the edge's raw tile, and the 2D
game paints a tree's crown over that rock. It is drawn as the map draws its own such squares now (CarriedArt; WJPC_CARRIED_CROWNS=1 old). A run
over all outdoor places with WJPC_BELT_TILES=1 names every tile used past the edges; look at them on one sheet.
**A thin dark line on the grass along a ledge** (Route 120, Route 118): the low upright side of the ledge's lip, lit as a wall. In the light of the grass above and
below it now (LedgeLipSide; WJPC_LEDGE_LIP_DARK=1 old).
**A striped red-brown band in steps along an edge of the olive plateau** (Route 115): two faults at once. Route 114's plateau carried on to the south lay over the mountain
that Route 115 carries on to the east by itself (EmitR115East): no carried squares there now. And the upright side of a carried square wore the wall its map's cut
records name most often - for Route 114 its log bridge's planks. Fallarbor's olive rock is walled in 0x264, its orange rock in 0x269 now (EmitExtrudedSides).
**A block of shadow in front of a door, or a hole in a house's shadow, on a map that lies high** (Lavaridge's gym; the houses of Mossdeep, Route 112's woods): the sun's
march asked "is there a house or a tree three rows on?" and guessed the row from the height it stood at. It now knows which squares' trees and houses are really
drawn across a row (`Drawn`, voxel_lighting.c; WJPC_LIGHT_GUESS_ROWS=1 old). Many shadows on raised maps moved with it: they fall beside what casts them now.
**A map that was in steps is flat again** (Sky Pillar's mended top): a tool that adds a map's first heights must raise the file's count of maps, or the next tool
cuts the last map off (cave_levels.py did not). After every edit of relief.bin compare the number of maps, not only the squares you meant.
**A drawing on the floor that goes with a wall taken away** (the Battle Tower's mat and emblem): in the 2D art the first row of the floor hangs on the wall's foot.
glb_to_game.py's "patch" lays such squares whole.
**A piece of grass in the middle of a wall behind a signpost** (Ever Grande): a wall's front was read from the picture by its greys, and the sign has them too.
gen_hedges.py takes a front only on hedge squares.
**A strip of rock out over the water behind a building on a rim** (the Battle Palace, Mossdeep's houses from Route 125): two faults. Beside a cut corner the skirt went
down to the corner's foot although the rock reaches the building's square at its full height (WJPC_SKIRT_CORNER_FOOT=1 old). And the building's own back leaned
as many rows north as it is high; now it stands upright like any back (WJPC_MODEL_BACK_LEANS=1 old).
**A paved platform in steps behind a big building** (the Battle Factory): the 2D roof reaches three rows over the sea, and the quay was laid under all of the drawing.
The quay ends where the walls beside it end; the squares behind are sea in height (relief.bin) and in drawing (AreaArt).
**Trees still lying on the ground** ("There are still 2D trees on the ground"): three kinds. A trunk's square the tree code does not know (Route 110 beside the Cycling
Road, the four at the Battle Palace's gate): add it in SmallTrunkGround. A crown's upper rows drawn over a rim or the sea, seen from the next map (Mossdeep's
big tree) or over a ledge's end (Route 112): kArtSwap. And a rim's cut record that names a tree's, a grave's or a lamp's square as the ground behind it, thin bright
flecks along the rim (Route 114, 105 records in all): set_relief_cut_ground.py. To find them all: `tools/qa/flat_trees.py`, and all outdoor stops once with
WJPC_3D_SKIP=14 (no trees, no buildings, no land past the edges) looked at on sheets.
