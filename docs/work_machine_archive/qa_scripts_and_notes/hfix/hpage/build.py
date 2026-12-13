#!/usr/bin/env python3
"""Build the Hoenn 3D review page with the questions, the fixes (before/after) and what is left on it.
usage: build.py   (reads index_orig.html next to it, writes out/index.html)"""
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'index_orig.html'), encoding='utf-8').read()
E = html.escape

# ---- the fixes: (name, map file, title, his note, what changed) -------------------------------------------
NOTE = {}
for line in open(os.path.join(HERE, 'notes.jsonl'), encoding='utf-8'):
    d = json.loads(line)
    NOTE[d['id']] = d['data']['note'].strip()

WOOD = ("The floor under the wood past the edge of the map is the ground its trees stand on again (snow in "
        "winter, regular ground the rest of the year), not green. Every tree out there shows its trunk and roots, "
        "like the trees inside the map. In a thick wood the trees in front still hide most trunks behind them.")
GLOW = ("Your pick C: no glow round bright things, and 80% of the brightness the map had.")
LIGHT = ("Roofs and tops were facing the wrong way for the light, so they got no sun and looked dark or black. "
         "Now they are lit like everything else. In winter they show their snow, like the house roofs (your rule from Nov 22: "
         "walls keep their colours, roofs and tops get snow).")
WEDGE = ("\"Trees have weird shadows on them\": the dark wedges between the trees were each tree's shadow drawing "
         "lying on the floor, seen through the gaps between the crowns. Inside the woods they are gone; along a wood's "
         "edge, where you see the trees' feet, they stay with the trunks. The ground between the trees: see question 2.")
MACH = ("\"Buildings need fixed\" / \"falling apart\": the team's machines stood across a slope between two floors - "
        "the ground under each one sloped right through it, and the ground's drawing of the machine stuck out beside "
        "it (the flat frames). Now every machine in the hideout stands flat on the floor in front of it.")
GROUPS = [
 ("c2", "Your comments on the fixes page: more fixes (new)",
  "The next of your comments from the fixes page.", [
  ("c2_MagmaHideout_2F_1R_door", "MagmaHideout_2F_1R", "Magma Hideout 2F (room 1): the door",
   "\"Fix door it's scrunched down\": every doorway in the hideout lay flat in a notch at the floor's height. They are part of the rock wall now, standing upright."),
  ("c2_MagmaHideout_1F_door", "MagmaHideout_1F", "Magma Hideout 1F: the entrance at the top right",
   "Your review note: \"cave entrance at top right looks scrunched down\". It stands upright now, as above."),
  ("c2_MagmaHideout_3F_3R_door", "MagmaHideout_3F_3R", "Magma Hideout 3F (room 3): the entrance",
   "\"Entrance is scrunched down needs fixed.\" Upright now."),
  ("c2_MagmaHideout_2F_3R", "MagmaHideout_2F_3R", "Magma Hideout 2F (room 3): the right side and the entrance",
   "\"Fix the right side.\": the rock along the map's side edge dropped into a pit (the pale bowl at the top right); "
   "the rock terraces now carry on to the edge. \"Entrance is scrunched down.\": upright now (top middle)."),
  ("c2_Route116_stairs", "Route116", "Route 116: the stairs",
   "\"Stairs here need fixed.\": they are built like the Jagged Pass stairs now (you OK'd those for Mt Chimney and "
   "Sootopolis). The lower flight was a dark slot; now both are real steps."),
  ("c2_SafariZone_Southeast_box", "SafariZone_Southeast", "Safari Zone Southeast: the box by the water",
   "\"Weird water texture under box.\": the feeder stands at the water's edge, and the ground under it was taken from the "
   "shore next to it - water. It is the grass next to it now."),
  ("c2_ShoalCave_IceRoom_rocks", "ShoalCave_LowTideIceRoom", "Shoal Cave ice room: the rocks",
   "\"Rocks need to be 3D\": every rock in the room is a rounded 3D rock made from its own drawing, like the Rusturf "
   "rocks you picked. As 3D rocks their shaded sides face the camera, so they read a bit greyer than the flat white "
   "drawing - tell me if you want them whiter."),
 ]),
 ("c1", "Your comments on the fixes page: first fixes",
  "The first of your comments from the fixes page. The rest are listed under What is left, or are questions above.", [
  ("magma_MagmaHideout_1F", "MagmaHideout_1F", "Magma Hideout 1F: the machines", MACH),
  ("magma_MagmaHideout_2F_1R", "MagmaHideout_2F_1R", "Magma Hideout 2F (room 1): the machines", MACH + " (Its door is next.)"),
  ("magma_MagmaHideout_3F_2R", "MagmaHideout_3F_2R", "Magma Hideout 3F (room 2): the machines", MACH),
  ("magma_MagmaHideout_4F", "MagmaHideout_4F", "Magma Hideout 4F: the machines", MACH),
  ("glow2_VictoryRoad_1F", "VictoryRoad_1F", "Victory Road 1F: its glow back",
   "You answered \"Only ones I marked.\" Victory Road wasn't marked, so it is back to how it was. So is every cave you didn't mark."),
  ("glow2_GraniteCave_1F", "GraniteCave_1F", "Granite Cave 1F: its glow back", "Not marked: back to how it was, as above."),
  ("glow2_NavelRock_Entrance", "NavelRock_Entrance", "Navel Rock entrance: no glow",
   "Your review note said \"too much glow, dim it\". Navel Rock has lighting of its own, so I had left it out; now it has no glow and is a bit darker, as your pick C."),
  ("wood3_LittlerootTown", "LittlerootTown", "Littleroot Town: no more dark wedges in the woods", WEDGE),
  ("wood3_RustboroCity", "RustboroCity", "Rustboro City: the woods", WEDGE),
  ("wood3_Route116", "Route116", "Route 116: the woods", WEDGE),
  ("wood3_SouthernIsland_Interior", "SouthernIsland_Interior", "Southern Island (inside): the woods", WEDGE),
  ("wood3_PetalburgWoods", "PetalburgWoods", "Petalburg Woods: the woods round it", WEDGE),
 ]),
 ("light", "Dark roofs and tops: a lighting fix (new, see question 4)",
  "This came up while fixing Mt Pyre's gravestones, whose tops came out black. The game decides which side of each face "
  "of a 3D model is the outside, so the sun lights the right side. With the game's lighting, it read that the wrong "
  "way for every model: roofs and tops built facing down got no sun and stood dark or black. Fixing it changes many maps: "
  "the Marts' and Pokemon Centers' roofs, Route 110's cycling road (your note: \"the cycle bridge needs to be all the "
  "light color\"), Rustboro's fountain, the hedges' tops, Ever Grande's mountain, the Battle Frontier's buildings and "
  "more. Below: the same build with the old and the new reading.", [
  ("light_Route110", "Route110", "Route 110 (the cycling road)", LIGHT + " The whole cycling road is the light colour now."),
  ("light_RustboroCity", "RustboroCity", "Rustboro City (the fountain)", LIGHT + " The fountain now reads as 3D (question 5)."),
  ("light_PetalburgCity", "PetalburgCity", "Petalburg City", LIGHT),
  ("light_SlateportCity", "SlateportCity", "Slateport City", LIGHT),
  ("light_MauvilleCity", "MauvilleCity", "Mauville City", LIGHT),
  ("light_LilycoveCity", "LilycoveCity", "Lilycove City", LIGHT),
  ("light_EverGrandeCity", "EverGrandeCity", "Ever Grande City", LIGHT + " The mountain's ledges now have snow on top in winter."),
  ("light_FallarborTown", "FallarborTown", "Fallarbor Town", LIGHT),
  ("light_LittlerootTown", "LittlerootTown", "Littleroot Town", LIGHT),
  ("light_OldaleTown", "OldaleTown", "Oldale Town", LIGHT),
  ("light_VerdanturfTown", "VerdanturfTown", "Verdanturf Town", LIGHT),
  ("light_MossdeepCity", "MossdeepCity", "Mossdeep City", LIGHT),
  ("light_BattleFrontier_OutsideWest", "BattleFrontier_OutsideWest", "Battle Frontier West", LIGHT),
  ("light_BattleFrontier_OutsideEast", "BattleFrontier_OutsideEast", "Battle Frontier East", LIGHT),
  ("light_SootopolisCity", "SootopolisCity", "Sootopolis City", LIGHT),
  ("light_FortreeCity", "FortreeCity", "Fortree City", LIGHT),
  ("light_DewfordTown", "DewfordTown", "Dewford Town", LIGHT),
  ("light_PacifidlogTown", "PacifidlogTown", "Pacifidlog Town", LIGHT),
 ]),
 ("pyre", "Mt Pyre's gravestones and the summit's podium (new)",
  "The gravestones and the podium were drawn flat on the ground. Now they are 3D models made from their own "
  "drawing. Every gravestone outside, and the podium's three stones, the orbs' stand and the two posts at the top "
  "of the steps on the summit.", [
  ("pyre_MtPyre_Exterior", "MtPyre_Exterior", "Mt Pyre outside (gravestones)",
   "All 23 gravestones stand as 3D stones, 9 pixels tall, like the gravestones inside Mt Pyre. Their fronts keep "
   "their colours and their tops have snow in winter, like the houses. The shadows and black boxes on this map (your "
   "first note) are not fixed yet."),
  ("pyre_MtPyre_Summit_podium", "MtPyre_Summit", "Mt Pyre summit (the podium)",
   "The three pointed stones, the orbs' stand between them and the two round posts at the top of the steps are 3D."),
  ("pyre_MtPyre_Summit_graves", "MtPyre_Summit", "Mt Pyre summit (gravestones)",
   "The summit's 32 gravestones are 3D too."),
 ]),
 ("rocks", "3D rocks", "Rounded 3D rocks made from their own drawing, like the ones you picked for Rusturf Tunnel "
  "(option D). The Safari Zone's small rock is used all over Hoenn, so it is 3D everywhere it appears.", [
  ("flat_Route113", "Route113", "Route 113", "The small rocks and boulders are 3D. The south wood's lines are not fixed yet."),
  ("flat_SafariZone_North", "SafariZone_North", "Safari Zone North", "The small rocks are 3D."),
 ]),
 ("black", "Black boxes", "Each one was a crack in the ground where the night sky (outside) or the cave's black showed "
  "through. The cracks are closed.", [
  ("black_Route133", "Route133", "Route 133", "The black block is gone."),
  ("black_ArtisanCave_B1F", "ArtisanCave_B1F", "Artisan Cave B1F", "The black box is gone."),
  ("black_EverGrandeCity", "EverGrandeCity", "Ever Grande City, right side",
   "The black face of rock is mostly gone. A thin dark line is left on the cliff's edge."),
  ("black_EverGrandeCity_left", "EverGrandeCity", "Ever Grande City, bottom left", "The black smudge is gone."),
 ]),
 ("stairs", "Stairs in 3D", "Stairs that stand out as real steps.", [
  ("stairs_MtChimney", "MtChimney", "Mt Chimney",
   "The stairs are built like the Jagged Pass stairs you OK'd on Nov 27 (you said \"Yes go ahead.\"). The tree "
   "under the overhang is not fixed yet."),
  ("stairs_SootopolisCity", "SootopolisCity", "Sootopolis City",
   "The stairs are built like the Jagged Pass stairs (you said \"Yes go ahead.\"). The mountain on the right is "
   "not fixed yet."),
  ("stairs_RusturfTunnel", "RusturfTunnel", "Rusturf Tunnel", "The narrow rock stairs stand out as real steps, like Meteor Falls'."),
  ("stairs_MagmaHideout_1F", "MagmaHideout_1F", "Magma Hideout 1F",
   "Real steps, and the floors are at the heights the stairs climb. Glow done too. The buildings and "
   "the scrunched entrance are not fixed yet."),
  ("stairs_MagmaHideout_2F_1R", "MagmaHideout_2F_1R", "Magma Hideout 2F (room 1)", "Real steps, floors at the stairs' heights."),
  ("stairs_MagmaHideout_2F_2R", "MagmaHideout_2F_2R", "Magma Hideout 2F (room 2)", "Real steps, floors at the stairs' heights."),
  ("stairs_MagmaHideout_2F_3R", "MagmaHideout_2F_3R", "Magma Hideout 2F (room 3)",
   "Real steps, floors at the stairs' heights. The entrance and the drills are not fixed yet."),
  ("stairs_MagmaHideout_3F_1R", "MagmaHideout_3F_1R", "Magma Hideout 3F (room 1)", "Real steps, floors at the stairs' heights."),
  ("stairs_MagmaHideout_3F_3R", "MagmaHideout_3F_3R", "Magma Hideout 3F (room 3)",
   "Real steps, floors at the stairs' heights. The entrance and the drill are not fixed yet."),
  ("stairs_MagmaHideout_4F", "MagmaHideout_4F", "Magma Hideout 4F", "Real steps, floors at the stairs' heights. The drill is not fixed yet."),
 ]),
 ("woods", "The ground under the woods, with trunks", "Your words: \"Ground is good. But all trees need trunks.\" " + WOOD, [
  ("wood_LittlerootTown", "LittlerootTown", "Littleroot Town", WOOD),
  ("wood_Route102", "Route102", "Route 102", WOOD),
  ("wood_RustboroCity", "RustboroCity", "Rustboro City", WOOD + " The fountain: see question 5."),
  ("wood_Route116", "Route116", "Route 116", WOOD),
  ("wood_Route121", "Route121", "Route 121", WOOD + " The pine tree: you picked A, one is being built to show you."),
  ("wood_Route103", "Route103", "Route 103", WOOD),
  ("wood_Route120", "Route120", "Route 120", WOOD),
  ("wood_SafariZone_North", "SafariZone_North", "Safari Zone North", WOOD),
  ("wood_SafariZone_Northeast", "SafariZone_Northeast", "Safari Zone Northeast", WOOD),
  ("wood_SafariZone_Northwest", "SafariZone_Northwest", "Safari Zone Northwest", WOOD + " The boxes are not fixed yet."),
  ("wood_SafariZone_Southeast", "SafariZone_Southeast", "Safari Zone Southeast", WOOD),
  ("wood_SouthernIsland_Interior", "SouthernIsland_Interior", "Southern Island (inside)", WOOD + " The middle rock is not fixed yet."),
  ("wood_PetalburgWoods", "PetalburgWoods", "Petalburg Woods", WOOD),
 ]),
 ("glow", "No glow and a bit darker (caves and under water)", "Your words: \"C, no glow and a bit darker\", and \"Glow is much better\" "
  "(the captain's office). You answered \"Only ones I marked.\": the maps you didn't mark (Victory Road, Granite Cave "
  "and the rest) go back to how they were - next on the list.", [
  ("glow_AbandonedShip_CaptainsOffice", "AbandonedShip_CaptainsOffice", "Abandoned Ship, captain's office", GLOW),
  ("glow_AbandonedShip_Corridors_1F", "AbandonedShip_Corridors_1F", "Abandoned Ship, corridors 1F", GLOW),
  ("glow_MagmaHideout_1F", "MagmaHideout_1F", "Magma Hideout 1F", GLOW),
  ("glow_MeteorFalls_1F_1R", "MeteorFalls_1F_1R", "Meteor Falls 1F", GLOW),
  ("glow_MirageTower_1F", "MirageTower_1F", "Mirage Tower 1F", GLOW),
  ("glow_ShoalCave_LowTideIceRoom", "ShoalCave_LowTideIceRoom", "Shoal Cave, ice room", GLOW),
  ("glow_SeafloorCavern_Entrance", "SeafloorCavern_Entrance", "Seafloor Cavern entrance", GLOW),
  ("glow_MarineCave_Entrance", "MarineCave_Entrance", "Marine Cave entrance", GLOW),
  ("glow_IslandCave", "IslandCave", "Island Cave", GLOW),
  ("glow_Underwater_Route105", "Underwater_Route105", "Under water, Route 105", GLOW),
  ("glow_VictoryRoad_1F", "VictoryRoad_1F", "Victory Road 1F (you didn't mark it)", GLOW),
  ("glow_GraniteCave_1F", "GraniteCave_1F", "Granite Cave 1F (you didn't mark it)", GLOW),
 ]),
]

# ---- the questions ------------------------------------------------------------------------------------------
# (id, title, details html, choices [(key, label)], pictures: list of ('pair', name, title) or ('img', file, alt))
QUESTIONS = [
 ("q10", "Route 103: where do you want the dirt ridge?",
  "<p>On Route 103 you wrote \"Try adding a ridge dirt like it is on the left side for example.\" and \"Ground looks "
  "doubled north side top right\". I think box 1 is the dirt ridge you mean (the ledge on the left), and box 2 is where "
  "you want one: along the woods at the top right, behind the mountain, where the woods' floor stands a level higher "
  "and looks like a second ground. Is that right?</p>",
  [("A", "Yes: a dirt ridge like box 1 along box 2"),
   ("B", "No, somewhere else (say where in the box)")],
  [("img", "fix/q_ridge_Route103.png", "Route 103: box 1 the dirt ridge on the left, box 2 where I think you mean")]),
 ("q8", "The woods: the \"doubled ground\" between the trees",
  "<p>You wrote \"Looks like there is doubles ground midway up them\" (Routes 116, 121, 103, the Safari Zone). That is the "
  "ground under the woods showing through the gaps between the rows of crowns: since this morning it is the real "
  "ground (snow in winter), so each gap shows as a lane of ground half way up the trees. (On Nov 26 the same lanes were "
  "your \"thin lanes of snow\"; that's why the floor had been drawn as leaves before.) I can draw the floor inside a wood "
  "as leaves again and keep the real ground only along its edges, where you see it in front of the trees. In a thick wood "
  "that looks solid (Littleroot, below). But where a wood's trees stand apart, like Route 103's north, the leaves show as "
  "the green floor you didn't want (second picture). Trunks: inside a thick wood each row's trunks are behind the "
  "crowns of the row in front, so they can't be seen there (in 2D too); along the edges they show.</p>",
  [("A", "Leaves inside the woods, ground along the edges (as the pictures' After)"),
   ("B", "Leaves only in thick woods; keep the ground where the trees stand apart (Route 103's north)"),
   ("C", "Keep the ground everywhere, as now")],
  [("pair", "wood2_LittlerootTown", "Littleroot Town: Before = now, After = option A"),
   ("pair", "wood2_Route103", "Route 103's north: Before = now, After = option A")]),
 ("q9", "The Secret Base tree as a solid 3D tree: the one you asked to see first",
  "<p>You picked A for the pine trees: \"Option A , yes show me one first.\" This is Route 119's Secret Base tree built "
  "as a round, solid tree from its own drawing: each row of the drawing becomes a ring as wide as the tree is on that "
  "row, so the tiers of the pine stand out all round and the trunk is a real trunk. It leans back a little like the "
  "other trees, so it keeps its height from the game's camera. It is only in this test so far.</p>",
  [("A", "Go ahead: every Secret Base tree like this (and I'll show you Mossdeep's trees the same way next)"),
   ("B", "Close, but change something (say what in the box)"),
   ("C", "Keep them as they were (the flat cards)")],
  [("pair", "pine_Route119", "Route 119: Before = today, After = the solid tree")]),
 ("q7", "The lighting fix: keep it everywhere?",
  "<p>While fixing Mt Pyre's gravestones I found why some roofs and tops were dark or black: the game read which side "
  "of a 3D model's face is the outside the wrong way, so faces built facing down got no sun. I fixed it for every "
  "model. That changes many maps at once: the Marts' and Pokemon Centers' roofs, Route 110's cycling road (your note "
  "said it should be all the light colour - it is now), Rustboro's fountain, the hedges, Ever Grande's mountain and "
  "more. In winter these tops now show snow, like the house roofs. All the maps it changes are in the first part of "
  "the fixes below; here are three.</p>",
  [("A", "Keep it everywhere"),
   ("B", "Keep it, but no snow on Ever Grande's mountain ledges (only on roofs and the like)"),
   ("C", "Put it back the way it was (Mt Pyre's stones would still be fixed another way)")],
  [("pair", "light_Route110", "Route 110, the cycling road"), ("pair", "light_EverGrandeCity", "Ever Grande City, the mountain"),
   ("pair", "light_PetalburgCity", "Petalburg City")]),
 ("q5", "Rustboro's fountain: taller, or is it good now?",
  "<p>You wrote \"correct me if im wrong but the fountain looks 2D\". It was a 3D model already: an eight-sided basin "
  "with a rim and a raised middle where the water comes up. But it is only a few pixels tall, and with the lighting "
  "mistake above it was dark, so it looked flat. With the lighting fix it reads as 3D (below). In winter its water "
  "shows snow, like the other tops.</p>",
  [("A", "Make it taller too: a higher rim and a raised middle with the water spout"), ("B", "It's good now, leave it")],
  [("pair", "light_RustboroCity", "Rustboro's fountain, old and new lighting")]),
 ("q6", "Project Prism: Victor and Gloria running",
  "<p>(This one is Project Prism, not the Hoenn 3D work.) You said \"Try searching for running sprites.\" I searched "
  "DeviantArt, Eevee Expo and PokeCommunity and found no running frames for DiegoWT's Victor and Gloria (the walking "
  "ones we use). The closest things I found:</p><ul>"
  "<li><b>Boonzeet - \"Pokemon Sword Gloria (Female Player) Gen 4 OW V2\"</b> (DeviantArt). Gloria only, a different "
  "artist from the walking frames. I couldn't open the page from here, so I don't know if it has running frames. Its "
  "licence is listed as \"no derivatives\", and putting it in the game means cutting it into the game's frames.</li>"
  "<li><b>Pokémon World Summit Overworlds</b> (Horo, Eevee Expo): FireRed/LeafGreen-style sprites of player "
  "characters from generations 4 to 8. Credit required. The page doesn't say whether Victor and Gloria are in it, or "
  "whether it has running frames. It's also a different style from the other outfits (GBA, not DS).</li>"
  "<li><b>A running base</b> (iametrine's \"HGSS runner\") - a blank body only. Someone would have to draw Victor and "
  "Gloria on it, and that's new art, which I don't make.</li></ul>",
  [("A", "Keep it as it is now: new sprite walking, today's sprite running (they get smaller when they start to run)"),
   ("B", "Victor and Gloria go back to today's sprites for everything, until real running frames turn up"),
   ("C", "I'll download one of the two above and send it to you to check (before/after first)")],
  []),
]
# answered on the fixes page (his words) and what happens next
ANSWERED = [
 ("Glow: every cave, or only the ones you marked?", "Only ones I marked.",
  "The maps you didn't mark go back to how they were. Your Shoal Cave low-tide entrance room note says \"to much glow, "
  "dim it\" (not ticked), so it keeps the new look."),
 ("Mt Chimney's and Sootopolis's stairs like Jagged Pass's?", "Yes go ahead.", "Kept."),
 ("Pine trees and Mossdeep's trees", "Option A , yes show me one first.",
  "One is built: question 3 above."),
 ("Magma Hideout's new look", "Look at comments and fix what is needed fixed.",
  "Done: the machines on every floor stand flat, the doors and entrances stand upright, 2F room 3's right side "
  "carries its rock to the edge (the fixes below)."),
]
# only the fixes whose pictures are made
GROUPS = [(g, t, d, [it for it in items if os.path.exists(os.path.join(HERE, 'out', 'fix', it[0] + '_before.jpg'))])
          for (g, t, d, items) in GROUPS]
GROUPS = [g for g in GROUPS if g[3]]
PYRE = any(g[0] == 'pyre' for g in GROUPS)

# ---- what is left ---------------------------------------------------------------------------------------------
LEFT = [
 ("Stairs and ladders that aren't 3D",
  "Done: Rusturf Tunnel, Mt Chimney, Magma Hideout (all 8 rooms), Sootopolis. Left: Abandoned Ship deck and B1F, "
  "Sky Pillar top, Granite Cave B1F and B2F ladders, the mud slides in Granite Cave B1F and Safari Zone south-west, "
  "Route 116's stairs (\"Stairs here need fixed.\" - they stand in their own shadow)", "Part done"),
 ("Your comments on the fixes page (next)",
  "Done: glow back on the maps you didn't mark, the dark wedges in the woods, Magma Hideout's machines, doors, "
  "entrances and 2F room 3's right side, Route 116's stairs, the water under the box (Safari Zone south-east), Shoal "
  "Cave ice room's rocks (all in the fixes above); one Secret Base tree in 3D (question 3). Waiting for you: Route 103's "
  "dirt ridge (question 1), the ground between the trees (question 2)", "Mostly done"),
 ("Black boxes, smudges, wrong shadows",
  "Done: Route 133, Artisan Cave B1F, Ever Grande (a thin dark line left). Left: Mauville (the dark triangle above "
  "the gym - a different cause, still looking), Mt Pyre outside (shadows and black boxes), Routes 106, 107, 118 "
  "(shadows), Battle Frontier west (blob)", "Part done"),
 ("Flat things that should be 3D",
  ("Done: small rocks (Route 113, Safari Zone north), gravestones (Mt Pyre outside and summit), the podium (Mt Pyre "
   "summit). " if PYRE else "Done: small rocks (Route 113, Safari Zone north). Being finished: gravestones (Mt Pyre "
   "outside and summit) and the podium (Mt Pyre summit), next on this page. ") +
  "One Secret Base tree in 3D to show you (question 3). Waiting for you: Rustboro's fountain (question 5). "
  "Left: "
  "round bushes and water trims (Battle Frontier), fences (Battle Frontier east), boxes (Safari Zone north-west), "
  "chairs and trash cans (Abandoned Ship), drills (Magma Hideout), shelves (New Mauville), the bridge trim (Southern "
  "Island), doors (Abandoned Ship deck), the middle rock (Southern Island inside), rocks (Navel Rock entrance)", "Part done"),
 ("Cut-off and sunk pieces",
  "Doors (Abandoned Ship B1F, hidden floor), trees (Fallarbor, Route 113, Southern Island, Battle Frontier east), "
  "entrances (Magma Hideout 1F, 2F, 3F), the gateway (Battle Frontier east), generators and boxes (New Mauville), "
  "the bridge (Shoal Cave), tree tops in the mountain (Route 117), Magma Hideout's buildings", "To do"),
 ("Whole areas that don't look 3D",
  "Seafloor Cavern rooms 1-9, Sealed Chamber, Mirage Tower 1F-4F, Steven's cave (Meteor Falls), Sky Pillar top, "
  "Navel Rock top, Shoal Cave stairs room, Abandoned Ship deck; Meteor Falls 1F and B1F (sides slanting in)",
  "To do (some may need a question for you first)"),
 ("One-offs",
  "Route 115 east (extend the mountain down into the ground), Sky Pillar outside (the box, the sea, more small "
  "rocks), Pacifidlog's buildings, Route 110's cycle bridge colours, Safari Zone south's acro bike path, Sootopolis's "
  "east mountain, Mt Chimney's tree under the overhang, Fallarbor's raised background, Victory Road B2F and Shoal "
  "Cave stairs room top edges, Navel Rock top's far edge, Sky Pillar top's sky", "To do"),
]

# ---- per-map status for the cards and the viewer --------------------------------------------------------------
fixed_maps = {}
for gid, gt, gd, items in GROUPS:
    for (n, f, t, what) in items:
        fixed_maps.setdefault(f, []).append((gid, n, t, what))

pair_html = lambda n, t, L="Before", R="After": (
    f'<div class="item" id="fx-{E(n)}"><h3>{E(t)}</h3>'
    f'<div class="cmp" style="--x:50%"><img src="fix/{E(n)}_before.jpg" alt="{E(L)}" loading="lazy">'
    f'<img class="after" src="fix/{E(n)}_after.jpg" alt="{E(R)}" loading="lazy"><div class="sbar"></div>'
    f'<span class="tag l">{E(L)}</span><span class="tag r">{E(R)}</span></div>'
    f'<input type="range" min="0" max="100" value="50" aria-label="Compare {E(t)}">')

LATER = {
 "wood_LittlerootTown": ["Trees have weird shadows on them, they also need trunks."],
 "wood_RustboroCity": ["Trees need trunks, weird shadows on them."],
 "wood_Route116": ["Looks like there is doubles ground midway up them north and south.", "Stairs here need fixed."],
 "wood_Route121": ["Weird doubled ground again midway up the trees north side."],
 "wood_Route103": ["Try adding a ridge dirt like it is on the left side for example.", "Ground looks doubled north side top right"],
 "wood_SafariZone_North": ["Ground is doubled midway up the trees north side."],
 "wood_SafariZone_Northeast": ["Ground doubled"],
 "wood_SafariZone_Northwest": ["Ground doubled."],
 "wood_SafariZone_Southeast": ["Weird water texture under box."],
 "wood_SouthernIsland_Interior": ["All trees need trunks"],
 "glow_AbandonedShip_CaptainsOffice": ["Glow is much better"],
 "glow_MagmaHideout_1F": ["Buildings need fixed"],
 "glow_ShoalCave_LowTideIceRoom": ["Rocks need to be 3D"],
 "stairs_MagmaHideout_1F": ["Buildings are still messed up"],
 "stairs_MagmaHideout_2F_1R": ["Fix door it’s scrunched down"],
 "stairs_MagmaHideout_2F_3R": ["Fix the right side.", "Entrance is scrunched down."],
 "stairs_MagmaHideout_3F_3R": ["Entrance is scrunched down needs fixed."],
}
OK_LATER = {"glow_AbandonedShip_CaptainsOffice", "glow_MagmaHideout_1F", "stairs_MagmaHideout_1F", "stairs_MagmaHideout_2F_1R",
            "stairs_MagmaHideout_2F_3R", "stairs_MagmaHideout_3F_3R", "glow_ShoalCave_LowTideIceRoom", "wood_SafariZone_Southeast"}

def fix_item(n, f, t, what):
    note = NOTE.get(f, '')
    later = LATER.get(n, [])
    return (pair_html(n, t) +
            (f'<p class="said"><b>Your note:</b> {E(note).replace(chr(10), " / ")}</p>' if note else '') +
            f'<p><b>Done:</b> {E(what)}</p>' +
            (f'<p class="said"><b>Your comment on the fixes page:</b> {E(" / ".join(later))}</p>'
             + ('<p><b>Fixed since:</b> see "Your comments on the fixes page" above.</p>' if n in OK_LATER and n != "glow_AbandonedShip_CaptainsOffice"
                else '' if n in OK_LATER else '<p><b>Next:</b> see "What is left" or the questions.</p>') if later else '')
            + f'<details><summary>Close-up (before | after)</summary><img src="fix/{E(n)}_closeup.png" alt="close-up, before and after" loading="lazy"></details>'
            f'<div class="links"><a href="fix/{E(n)}_before.jpg">Before (full size)</a><a href="fix/{E(n)}_after.jpg">After (full size)</a></div></div>')

qhtml = []
for i, (qid, title, details, choices, pics) in enumerate(QUESTIONS, 1):
    p = []
    for kind, a, b in pics:
        if kind == 'pair':
            p.append(pair_html(a, b) + f'<details><summary>Close-up (before | after)</summary><img src="fix/{E(a)}_closeup.png" alt="close-up" loading="lazy"></details>'
                     f'<div class="links"><a href="fix/{E(a)}_before.jpg">Before (full size)</a><a href="fix/{E(a)}_after.jpg">After (full size)</a></div></div>')
        else:
            p.append(f'<div class="item"><img src="{E(a)}" alt="{E(b)}" loading="lazy"><p class="mute">{E(b)}</p><div class="links"><a href="{E(a)}">Full size</a></div></div>')
    ch = ''.join(f'<label class="opt"><input type="radio" name="{qid}" value="{E(k)}"> <b>{E(k)}</b> - {E(lbl)}</label>' for k, lbl in choices)
    qhtml.append(f'<article class="q" id="{qid}"><h3>{i}. {E(title)}</h3>{details}'
                 + (f'<div class="pics">{"".join(p)}</div>' if p else '')
                 + f'<fieldset><legend>Your answer</legend>{ch}<textarea data-q="{qid}" placeholder="Anything to add (or your answer in your own words)"></textarea>'
                 f'<small class="qs-state" data-q="{qid}"></small></fieldset></article>')

ghtml = []
for gid, gt, gd, items in GROUPS:
    ghtml.append(f'<div class="sec" id="fix-{gid}"><h2>{E(gt)}</h2><p>{E(gd)}</p><div class="pgrid">'
                 + ''.join(fix_item(*it) for it in items) + '</div></div>')

lhtml = ('<div class="sec" id="left"><h2>What is left</h2><p>Your notes, by kind of problem. These are next, in this order.</p>'
         '<table class="stack"><thead><tr><th>Kind</th><th>Maps (your notes)</th><th>Status</th></tr></thead><tbody>'
         + ''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in LEFT)
         + '</tbody></table></div>')

TOP = (f'<div id="top">'
       f'<div class="sec qband" id="questions"><div class="in"><h2>Questions for you ({len(QUESTIONS)})</h2>'
       '<p>Pick an answer and add anything you want in the box. Your answers are saved with the page, where Claude reads '
       'them (it says "Saved with the page" under each one). Comments on the page work too.</p>'
       + ''.join(qhtml)
       + '<h2 style="margin-top:28px">Answered (on the fixes page)</h2><table class="stack"><thead><tr><th>Question</th><th>Your answer</th><th>What happens</th></tr></thead><tbody>'
       + ''.join(f'<tr><td>{E(q)}</td><td><b>{E(a)}</b></td><td>{E(w)}</td></tr>' for q, a, w in ANSWERED)
       + '</tbody></table></div></div>'
       '<div class="sec" id="fixes"><h2>Fixes so far: before and after</h2>'
       '<p>Every fix from your notes so far, with your note, what was done, and the same spot before and after. '
       'Pictures: winter evening, 1920x1080, your settings, the game\'s own camera. Drag the yellow line to compare; '
       'open the close-up for a zoomed look; the links open each picture at full size. Gap test (holes, 1920x1080 and '
       '2560x1440) on every changed map: no holes. All on the <b>qa</b> branch only.</p>'
       '<div class="jump">' + ''.join(f'<a href="#fix-{g}">{E(t)} ({len(it)})</a>' for g, t, _, it in GROUPS) + '</div></div>'
       + ''.join(ghtml) + lhtml +
       '<div class="sec"><h2>Every map (your review)</h2><p>Your notes per map, as before. A map with fixes shows a '
       'green "fixed" or "part fixed" label; open it to see what was done.</p></div></div>')

CSS = """
#top .sec{padding:24px max(5vw,16px) 8px;max-width:1500px;margin:0 auto}
#top p{max-width:80ch}
.qband{background:light-dark(#fff6cc,#2b2610);max-width:none!important}
.qband>.in{max-width:1500px;margin:0 auto}
#top [id],main section{scroll-margin-top:64px}
.q{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:0 auto 18px;max-width:1500px}
.q h3{font:600 22px/1.15 "Pixelify Sans",sans-serif;margin:0 0 8px;color:var(--em2)}
.q fieldset{border:2px solid var(--em);border-radius:10px;margin:12px 0 0;padding:10px 12px;display:flex;flex-direction:column;gap:6px}
.q legend{font-weight:700;padding:0 6px}
.opt{display:flex;gap:8px;align-items:flex-start;min-height:44px;padding:8px 4px;cursor:pointer}
.opt input{width:22px;height:22px;flex:none;margin-top:2px;accent-color:var(--em)}
.q textarea{font:16px "Nunito Sans",sans-serif;min-height:70px;border-radius:8px;border:1px solid var(--line);padding:8px;background:var(--bg);color:var(--ink)}
.qs-state{color:var(--mute)}
.pics,.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,560px),1fr));gap:18px;margin-top:10px}
.item{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}
.item h3{font-size:18px;margin:0 0 4px}
.item img{display:block;width:100%;height:auto;border-radius:6px}
.item p{margin:6px 0}
.said{color:var(--red)}
.cmp{position:relative;margin:8px 0 4px;overflow:hidden;border-radius:6px}
.cmp img{display:block;width:100%;height:auto}
.cmp .after{position:absolute;inset:0;clip-path:inset(0 0 0 var(--x,50%))}
.cmp .sbar{position:absolute;top:0;bottom:0;left:var(--x,50%);width:2px;background:#ffd84a;box-shadow:0 0 0 1px #101418}
.cmp .tag{position:absolute;top:8px;font:700 13px "Nunito Sans",sans-serif;background:#101418;color:#fff;padding:2px 8px;border-radius:4px}
.cmp .l{left:8px}.cmp .r{right:8px}
.item input[type=range]{width:100%;height:44px;accent-color:#e0a800}
.links{display:flex;gap:16px;flex-wrap:wrap;font-size:14px}.links a{color:var(--em2)}
#top details summary{cursor:pointer;font-weight:700;min-height:44px;display:flex;align-items:center}
.jump{display:flex;flex-wrap:wrap;gap:8px}.jump a{color:var(--em2);font-weight:700;padding:8px 12px;border:1px solid var(--line);border-radius:8px;text-decoration:none}
#top table{border-collapse:collapse;width:100%;max-width:1100px;font-size:15px}
#top th,#top td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
.chip{display:inline-block;font-size:12px;font-weight:700;border-radius:6px;padding:1px 7px;margin-left:auto;background:var(--em);color:#fff;white-space:nowrap}
.chip.part{background:light-dark(#b07800,#8a6a10)}
.chip.chg{background:light-dark(#55665e,#3a4a42)}
#vdone{background:#15231c;border:1px solid #3fcf8e;border-radius:10px;padding:10px;font-size:14px;color:#e6f2ec}
#vdone a{color:#3fcf8e}
@media(max-width:600px){#top table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;font-weight:700}}
"""

# map status: fully fixed when nothing in his note is left (listed by hand: the notes with more than the fixed part)
PART = {"RustboroCity", "Route121", "Route113", "SafariZone_Northwest", "SouthernIsland_Interior", "MtChimney",
        "SootopolisCity", "MagmaHideout_1F", "MagmaHideout_2F_3R", "MagmaHideout_3F_3R", "MagmaHideout_4F",
        "EverGrandeCity", "MtPyre_Exterior", "MirageTower_1F", "SafariZone_Northeast", "Route103",
        "LittlerootTown", "Route116", "SafariZone_North", "SafariZone_Southeast", "ShoalCave_LowTideIceRoom",
        "MagmaHideout_2F_1R"}
STATUS = {f: {"s": "part" if f in PART else "done",
              "t": [[n, t, w] for (_, n, t, w) in v]} for f, v in fixed_maps.items()}
# maps whose glow was fixed on every cave map (no picture of their own)
GLOW_ONLY = ["AbandonedShip_Corridors_B1F", "AbandonedShip_HiddenFloorCorridors", "AbandonedShip_HiddenFloorRooms",
             "AbandonedShip_Room_B1F", "AbandonedShip_Rooms2_1F", "AbandonedShip_Rooms2_B1F", "AbandonedShip_Rooms_1F",
             "AbandonedShip_Rooms_B1F", "AbandonedShip_Underwater1", "AbandonedShip_Underwater2", "MagmaHideout_2F_1R",
             "MagmaHideout_2F_2R", "MagmaHideout_3F_1R", "MagmaHideout_3F_2R", "MeteorFalls_1F_2R", "MeteorFalls_B1F_1R",
             "MeteorFalls_StevensCave", "MirageTower_2F", "MirageTower_3F", "MirageTower_4F", "NavelRock_Entrance",
             "ShoalCave_HighTideEntranceRoom", "ShoalCave_HighTideInnerRoom", "ShoalCave_LowTideEntranceRoom",
             "Underwater_MarineCave", "Underwater_Route124", "Underwater_Route125", "Underwater_Route126",
             "Underwater_Route127", "Underwater_Route128", "Underwater_Route129", "Underwater_Route134",
             "Underwater_SeafloorCavern", "Underwater_SealedChamber"]
for f in GLOW_ONLY:
    note = NOTE.get(f, '')
    only_glow = all(re.search(r'glow|bright|dim', l, re.I) for l in note.split('\n') if l.strip())
    st = STATUS.setdefault(f, {"s": "done" if only_glow else "part", "t": []})
    if f != "NavelRock_Entrance":
        st["t"].append([None, "Glow", GLOW + " (no picture of this map; see the Glow part)"])
    if not only_glow:
        st["s"] = "part"
STATUS.pop("NavelRock_Entrance", None)   # Navel Rock keeps its own light: not part of the glow change
for f in ("VictoryRoad_1F", "GraniteCave_1F"):   # not marked: the glow goes back there ("Only ones I marked.")
    STATUS.pop(f, None)
for f, st in STATUS.items():                    # changed, but not on his list
    if f not in NOTE:
        st["s"] = "changed"

JS = """
const STATUS=__STATUS__;
// status chips on the map cards
cards.forEach(c=>{const d=DATA[+c.dataset.i],st=STATUS[d.f];if(!st)return;const ch=document.createElement('span');ch.className='chip'+(st.s==='part'?' part':st.s==='changed'?' chg':'');ch.textContent=st.s==='part'?'part fixed':st.s==='changed'?'changed':'fixed';c.querySelector('.t').appendChild(ch)});
// in the viewer: what was done on this map
const vdone=document.createElement('div');vdone.id='vdone';document.getElementById('vside').insertBefore(vdone,document.getElementById('vflag').parentNode);
const showDone=()=>{const d=DATA[cur],st=STATUS[d.f];if(!st){vdone.classList.add('hide');return}vdone.classList.remove('hide');
 vdone.innerHTML='<b>'+(st.s==='part'?'Part fixed':st.s==='changed'?'Changed (not on your list)':'Fixed')+'</b><ul style="margin:6px 0 0;padding-left:18px">'+st.t.map(([n,t,w])=>'<li>'+esc(w)+(n?' <a href="#fx-'+esc(n)+'" data-close="1">Before / after</a>':'')+'</li>').join('')+'</ul>'};
vdone.addEventListener('click',e=>{if(e.target.dataset.close)close()});
new MutationObserver(showDone).observe(document.getElementById('vt'),{childList:true,characterData:true,subtree:true});
// before/after sliders
for(const r of document.querySelectorAll('#top .item input[type=range]')){const c=r.previousElementSibling;r.addEventListener('input',()=>c.style.setProperty('--x',r.value+'%'))}
// table labels on phones
for(const c of document.querySelectorAll('.stack td')){let i=0,p=c;while(p=p.previousElementSibling)i++;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}
// answers: saved in this browser and with the page (collection "answers")
let ans={};try{ans=JSON.parse(localStorage.getItem('hoenn-answers')||'{}')}catch(e){}
const saveAns=()=>{try{localStorage.setItem('hoenn-answers',JSON.stringify(ans))}catch(e){}};
const qstate=(q,t)=>{const s=document.querySelector('.qs-state[data-q="'+q+'"]');if(s)s.textContent=t};
const paintAns=q=>{const a=ans[q]||{};document.querySelectorAll('input[name="'+q+'"]').forEach(r=>r.checked=r.value===a.choice);const ta=document.querySelector('textarea[data-q="'+q+'"]');if(ta&&document.activeElement!==ta)ta.value=a.note||''};
const QIDS=[...document.querySelectorAll('.q')].map(a=>a.id);
QIDS.forEach(q=>{paintAns(q);qstate(q,ans[q]?'Saved in this browser':'')});
const abusy={},aagain={},atimers={};
async function pushAns(q){if(!db){qstate(q,'Saved in this browser');return}if(abusy[q]){aagain[q]=true;return}abusy[q]=true;
 try{do{aagain[q]=false;const a=ans[q];const ref=db.collection('answers').doc(q);if(a)await ref.set({choice:String(a.choice||''),note:String(a.note||'')});else await ref.delete()}while(aagain[q]);qstate(q,'Saved with the page - Claude can read it')}
 catch(e){qstate(q,'Saved in this browser only (the page could not save it)')}finally{abusy[q]=false}}
const ansSoon=q=>{clearTimeout(atimers[q]);atimers[q]=setTimeout(()=>pushAns(q),700)};
const updAns=q=>{const r=document.querySelector('input[name="'+q+'"]:checked');const ta=document.querySelector('textarea[data-q="'+q+'"]');const a={choice:r?r.value:'',note:ta?ta.value:''};if(!a.choice&&!a.note)delete ans[q];else ans[q]=a;saveAns();ansSoon(q)};
QIDS.forEach(q=>{document.querySelectorAll('input[name="'+q+'"]').forEach(r=>r.addEventListener('change',()=>updAns(q)));const ta=document.querySelector('textarea[data-q="'+q+'"]');if(ta)ta.addEventListener('input',()=>updAns(q))});
(async()=>{for(let i=0;i<40&&!db;i++)await new Promise(r=>setTimeout(r,500));if(!db)return;
 try{const snap=await db.collection('answers').get();const remote={};snap.docs.forEach(d=>{if(d.exists){const v=d.data()||{};remote[d.id]={choice:typeof v.choice==='string'?v.choice:'',note:typeof v.note==='string'?v.note:''}}});
  const up=QIDS.filter(q=>ans[q]&&!remote[q]);for(const q in remote)if(QIDS.includes(q))ans[q]=remote[q];saveAns();QIDS.forEach(q=>{paintAns(q);if(ans[q])qstate(q,'Saved with the page - Claude can read it')});for(const q of up)await pushAns(q)}catch(e){}})();
"""

out = src
out = out.replace('</style>', CSS + '</style>', 1)
out = out.replace('<title>Hoenn 3D review</title>', '<title>Hoenn 3D review</title>', 1)
# header text
old_p = re.search(r'<header>\s*<h1>.*?</h1>\s*<p>.*?</p>', out, re.S).group(0)
new_p = ('<header>\n<h1>Hoenn in 3D: review every map</h1>\n<p><b>Start with the questions at the top</b> (answer them '
         'right on this page), then the fixes so far, each with your note and a before/after. Below them are all the '
         'maps with your notes, as before: open a picture to mark a problem and write what\'s wrong. Your marks, notes '
         'and answers are saved with the page, so Claude can read them; <b>Copy my notes</b> still works too.</p>')
out = out.replace(old_p, new_p, 1)
out = out.replace('<main id="main"></main>', TOP + '\n<main id="main"></main>', 1)
# nav: questions, fixes, what's left first
old_nav = "document.getElementById('nav').innerHTML=groups.map("
assert old_nav in out
out = out.replace(old_nav, "document.getElementById('nav').innerHTML='<a href=\"#questions\">Questions (%d)</a><a href=\"#fixes\">Fixes: before / after</a><a href=\"#left\">What is left</a>'+groups.map(" % len(QUESTIONS), 1)
# the map-group filter must leave the new parts alone: it hides every <section> with no card shown
assert "document.querySelectorAll('section')" in out
out = out.replace("document.querySelectorAll('section')", "document.querySelectorAll('main section')")
# footer
out = re.sub(r'<footer>.*?</footer>', '<footer>Map pictures: Project QA\'s 180-map pass (QA branch, v0.12.11 build, '
             '1920x1080, the camera the player sees). Before/after pictures: the qa branch today, the same spot and time. '
             'Marks, notes and answers are saved in this browser and with the page, where Claude reads them.</footer>', out, 1, re.S)
# the extra script, before the end of the page's own block
js = JS.replace('__STATUS__', json.dumps(STATUS, ensure_ascii=False))
idx = out.rindex('}\n</script>')
out = out[:idx] + js + out[idx:]
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
open(os.path.join(HERE, 'out', 'index.html'), 'w', encoding='utf-8').write(out)
print('ok', len(out), 'bytes;', sum(len(g[3]) for g in GROUPS), 'fixes;', len(QUESTIONS), 'questions;', len(STATUS), 'maps with status')
