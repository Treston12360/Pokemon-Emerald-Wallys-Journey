#!/usr/bin/env python3
"""build4.py: Hoenn 3D review, part 4 (Project QA) - every part 3 red box and comment answered; the red-box tool kept
(build3's CSS and scripts, its "marks" collection). Pictures: hpage4/out/fix (scripts/qa_pairs.py)."""
import os, importlib.util, html
E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('b3', os.path.join(HERE, '..', 'hpage3', 'build3.py'))
b3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b3)   # (rebuilds part 3's page as it was)
b3.FIX = os.path.join(HERE, 'out', 'fix')
pair, pic = b3.pair, b3.pic
J = lambda *p: ''.join(p)

QUESTIONS = [
 ("q17", "Mossdeep's trees as solid trees: keep them?",
  "<p>You said about the Secret Base tree and Mossdeep's trees: \"Option A, yes show me one first.\" This is the first "
  "look at Mossdeep. Its own trees (on the grass and in the shallow water) are now solid round trees like the Secret "
  "Base tree, with the same trunk and roots. <b>Before</b> = the flat trees, <b>After</b> = solid. Draw a red box "
  "on anything that's off.</p>",
  [("A", "Keep them solid like this"), ("B", "Go back to the flat trees"), ("C", "Solid, but change something (say what or draw a box)")],
  [pair("moss_MossdeepCity", "Mossdeep City", "Flat trees", "Solid trees")]),
 ("q18", "Route 121's pier corner and Safari Zone north: what should change?",
  "<p>Three of your boxes I couldn't pin down from the picture, so I'd rather ask than guess wrong again: Route 121 "
  "\"these corners need fixed\" (the pier's corner by the water), and Safari Zone north \"fix this imperfection\" (the "
  "raised slab by the boulder) and \"tree is not like the others\". These are today's pictures. Please draw a red "
  "box on exactly what's wrong and say what it should look like (for example: \"the step should be flat\", \"the "
  "tree is cut by the cliff\").</p>",
  [("A", "I drew red boxes with notes")],
  [pic("now_route121_corner.png", "Route 121: the pier's corner (today)"),
   pic("now_safarin_slab.png", "Safari Zone north: the slab by the boulder (today)"),
   pic("now_safarin_tree.png", "Safari Zone north: the tree by the cliff (today)")]),
]

TREES = ["LittlerootTown", "Route116", "Route103", "PetalburgWoods", "SafariZone_Southeast", "SouthernIsland_Interior",
         "Route121", "SafariZone_North", "SafariZone_Northwest"]
nice = b3.nice
FIXES = [
 ("trees", "Trees: all one size, no doubled ground, no odd shadows",
  "<p><b>You wrote:</b> \"lots of fixes, all trees need to be same size, check for bad shadows, doubled ground (could be "
  "the behind tree having a ground layer that makes it look like its raised ground)\"; asked which size: \"All original "
  "size\". Your boxes: \"ground floor is doubled still\", \"the white line in the middle of the tree line\", \"need "
  "these shadows gone, look weird\", \"shadows are still there\", \"trees not same size\", \"wrong trees\", \"leaves "
  "and not ground showing\".</p><p><b>Done:</b></p><ul>"
  "<li><b>One size:</b> every big tree is its original size again, in the woods and on its own.</li>"
  "<li><b>The doubled ground:</b> you were right. For the trees past the map's edge, only the lower half of the "
  "drawn trunk and shadow was laid. That left a half circle out in front, with a white band of ground between it and the "
  "crown, which looked like a second, raised ground. The trees along a wood's front now have their whole drawn trunk "
  "and shadow under the crown, the same as the trees on the map itself.</li>"
  "<li><b>Odd shadows:</b> inside a wood, the drawn trunks and shadow rings showed only as dark specks where two "
  "crowns part. The trees inside a wood now stand on plain ground. Only the front row shows trunks, as in 2D.</li>"
  "<li><b>Wrong trees:</b> where a wood's edge cut a big tree in half (Southern Island), its pieces stood as small "
  "trees. They stand as whole big trees now.</li>"
  "<li><b>Petalburg Woods:</b> with the trees their original size, the gap between the columns shows the ground "
  "(your answer \"Ground, not leaves\").</li></ul>"
  "<p><b>Before</b> = the part 3 pictures you marked, <b>After</b> = today's build.</p>",
  [pair("front_Route116", "Route 116: the wood's front, close up (the white band)"),
   pair("front_Route103", "Route 103: the wood's front by the lake")] + [pair("wood_" + m, nice(m)) for m in TREES]),
 ("stairs", "Stairs: no dark band",
  "<p><b>You wrote:</b> \"fix shadow on all stairs in the area\" (Route 121, Safari Zone north and northwest).</p>"
  "<p><b>Found:</b> those stairs were cut back into their ledge. Their lowest step showed as a tall dark face, the "
  "steps' drawing stretched down the cut.</p><p><b>Done:</b> every outdoor flight now stands out over the floor in "
  "front, like the Jagged Pass, Route 116 and Safari Zone southwest stairs you OK'd. Steps are lit like the ground "
  "around them. The caves (Victory Road and the rest) are as you asked for them before.</p>",
  [pair("stairs_Route121", "Route 121"), pair("stairs_SafariZone_North", "Safari Zone north"),
   pair("stairs_SafariZone_Northwest", "Safari Zone northwest")]),
 ("pine", "Secret Base tree: a natural trunk",
  "<p><b>You wrote:</b> \"unless you have another tree trunk idea for it that has a wider lower base to look more "
  "natural\", \"pine tree needs to look more natural like box 2 tree trunk\".</p><p><b>Done:</b> the trunk is "
  "slimmer and its roots spread out at the foot, like the big tree's trunk you pointed to.</p>",
  [pair("pine_Route121", "Route 121, close up")]),
 ("deck", "Abandoned Ship deck: real levels and upright walls",
  "<p><b>You wrote:</b> \"not 3D, needs to be\", \"everything is angled, its not 3D.\"; asked: \"Straight upright "
  "walls\".</p><p><b>Done:</b> the deck now has real levels. The hull stands three tiles over the water, the cabins' "
  "roofs two tiles over the deck, and the bridge two more on top. The hull's side, the cabins' fronts with their doors "
  "and windows, and the bridge's front are upright walls. The two stairways are real steps, and the rails, posts and "
  "stacks stand on their own levels.</p>",
  [pair("deck_AbandonedShip_Deck", "Abandoned Ship deck")]),
 ("magma", "Magma Hideout 3F room 2",
  "<p><b>You wrote:</b> \"looks like everything is leaning towards the middle this needs fixed, check the heights in "
  "here\", and on the piece by the right-hand machine \"needs fixed\".</p><p><b>Found:</b> the machines along the "
  "back stood at three different heights, some on sloping ground. The right-hand machine stood on a raised shelf with "
  "a sloping strip beside it.</p><p><b>Done:</b> the back row of machines stands level, and the right-hand machine "
  "stands on the floor. The sloping piece is gone.</p>",
  [pair("magma_MagmaHideout_3F_2R", "Magma Hideout 3F room 2")]),
 ("sky", "Sky Pillar's top: a real wall and steps",
  "<p><b>Your answer:</b> A (the back part a level up, a real wall and steps).</p><p><b>Done:</b> the back floor "
  "(Rayquaza's) is one level up, the wall across the middle stands upright, its stairs are real steps, and the door "
  "is in the wall on the lower floor.</p>",
  [pair("sky_SkyPillar_Top", "Sky Pillar's top")]),
 ("granite", "Granite Cave B1F: the sandy slope in 3D",
  "<p><b>Your answer:</b> A (the sandy slope 3D, ladders left).</p><p><b>Done:</b> the slope was the only way between "
  "two floors at the same height. Now the north part (where the ladders from B2F come up) is a level higher, and the "
  "slope runs down from it to the south floor. The ladders are as they were. (Dark because Flash isn't used.)</p>",
  [pair("granite_GraniteCave_B1F", "Granite Cave B1F")]),
 ("ridge", "Route 103: the bank along the north water line",
  "<p><b>You wrote:</b> \"needs ridgeline, see box 3 for example\" (box 3 = the lake's own bank).</p>"
  "<p><b>Done:</b> the lake's top row is drawn with the lake's own north bank and its corners. It's the brown edge "
  "from your box 3, along the north shore where the lake meets the wood.</p>",
  [pair("ridge_Route103", "Route 103, the north shore")]),
]

ANSWERED = [
 ("Woods: second ground layer gone?", "B (still there; red boxes)", "Fix 1: found it (the half-laid trunk shadows) and fixed."),
 ("Abandoned Ship deck", "A (red boxes) / \"Straight upright walls\"", "Fix 4."),
 ("Signs", "\"all good here.\"", "Kept."),
 ("Secret Base tree", "\"looks fine here, unless you have another tree trunk idea ... wider lower base\"", "Fix 3."),
 ("Bigger trees", "\"i do prefer the bigger set of trees\" / asked: \"All original size\"", "All original size (fix 1)."),
 ("Victor and Gloria running", "C (on part 1)", "On the Prism review page now, waiting for the file you download."),
]
LEFT = [
 ("Route 121 pier corner, Safari Zone north slab and tree", "Question 2: I need your red boxes on exactly what's wrong."),
 ("Mossdeep's trees", "Question 1: keep them solid?"),
 ("Victor and Gloria running", "Waiting for the file you send (Prism review page)."),
]

q = ''.join(b3.qblock(i, *x) for i, x in enumerate(QUESTIONS, 1))
f = ''.join(b3.fblock(i, *x) for i, x in enumerate(FIXES, 1))
ans = ''.join(f'<tr><td>{E(a)}</td><td><b>{E(b)}</b></td><td>{E(c)}</td></tr>' for a, b, c in ANSWERED)
left = ''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td></tr>' for a, b in LEFT)
JS = b3.JS.replace("hoenn3-v1", "hoenn4-v1")
JSM = b3.JS_MARKS.replace("hoenn3-marks-v1", "hoenn4-marks-v1")
gaps = open(os.path.join(HERE, 'gaps.txt')).read().strip() if os.path.exists(os.path.join(HERE, 'gaps.txt')) else 'running'
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hoenn 3D review, part 4</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@600&family=Nunito+Sans:wght@400;700&display=swap" rel="stylesheet">
<style>{b3.CSS}</style></head><body>
<header><h1>Hoenn 3D review, part 4</h1>
<p>Every red box and comment from part 3 is handled below, and so are the open items from part 3's "not done yet" list: Magma Hideout, the Abandoned Ship deck, Sky Pillar's top, Granite Cave, Route 103's bank and Mossdeep's trees. The red-box tool is still here: press "Draw a red box" under any picture. There are 2 questions at the top. One is the Mossdeep first look you asked for. The other covers three boxes I couldn't pin down.</p></header>
<nav><a href="#questions">Questions ({len(QUESTIONS)})</a>{''.join(f'<a href="#fix-{x[0]}">{E(x[1].split(":")[0])}</a>' for x in FIXES)}<a href="#answered">Your answers</a><a href="#left">Open</a></nav>
<div class="band qband" id="questions"><div class="in"><h2>Questions for you</h2>{q}</div></div>
<div class="band" id="fixes"><div class="in"><h2>Fixes: before and after</h2>
<p>Pictures: winter evening, 1920x1080, the game's own camera at its widest zoom. Drag the yellow line to compare. Gap test (holes) on every changed map at 1920x1080 and 2560x1440: {E(gaps)}. All on the <b>qa</b> branch only.</p>{f}</div></div>
<div class="band" id="answered"><div class="in"><h2>Your answers from part 3</h2>
<table><thead><tr><th>Question</th><th>Your answer</th><th>What happened</th></tr></thead><tbody>{ans}</tbody></table></div></div>
<div class="band" id="left"><div class="in"><h2>Still open (waiting on you)</h2>
<table><thead><tr><th>What</th><th>Status</th></tr></thead><tbody>{left}</tbody></table></div></div>
<footer>Project QA, qa branch. Answers, comments and red boxes are saved in this browser and with the page.</footer>
<div id="mk" role="dialog" aria-modal="true" aria-labelledby="mktitle"><div class="bar"><b id="mktitle">Draw red boxes</b>
<button type="button" class="undo">Undo</button><button type="button" class="clear">Clear all</button><button type="button" class="cancel undo">Cancel</button><button type="button" class="done">Save boxes</button></div>
<div id="mkstage"><img id="mkimg" alt="Picture to mark" draggable="false"></div><div id="mklist"></div></div>
<script>{JS}{JSM}</script></body></html>"""
open(os.path.join(HERE, 'out', 'index.html'), 'w', encoding='utf-8').write(page)
print('ok', len(page), 'bytes;', len(QUESTIONS), 'questions;', len(FIXES), 'fixes')
