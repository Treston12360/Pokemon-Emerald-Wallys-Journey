#!/usr/bin/env python3
"""Prism review day 7: what is left before Prism goes into the main game - his decisions (answers saved with the page)."""
import os, importlib.util, html
E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('b3', '/home/claude/qa/hfix/hpage3/build3.py')
b3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b3)
b3.FIX = os.path.join(HERE, 'out', 'fix')
Q = [
 ("p1", "Fishing: keep today's fishing sprite for the new outfits?",
  "<p>Every new outfit (Nate, Rosa, Hilbert, Hilda, Elio, Selene, Lucas, Dawn, Calem, Serena) walks and runs with its new "
  "sprite. Fishing still shows the game's own fishing sprite, because the DS fishing frames are taller than a game "
  "sprite (the rod sticks out above it). To use them, the game's fishing sprite has to be made taller first, which is "
  "engine work.</p>",
  [("A", "Keep today's fishing sprite (Prism can go in without it)"), ("B", "Do the engine work so the new outfits fish with their DS frames")]),
 ("p2", "The other people in the overworld: leave them as they are?",
  "<p>The game's ~175 other people (hikers, youngsters, nurses, Wally, Team Aqua and Magma, the leaders and so on) still "
  "use today's sprites. Black 2/White 2 versions exist for some general ones (hiker, youngster, policeman, sailor, "
  "scientist, nurse, Steven, old man, gentleman). Hoenn's own characters have no Black/White version, so they would stay "
  "as they are either way.</p>",
  [("A", "Leave all the other people as they are"), ("B", "Use the Black 2/White 2 look-alikes where one exists (the rest stay)")]),
 ("p3", "Two overworld screens: do them or skip them?",
  "<p>The field move pop-up (the Pokemon shown when you use Cut, Surf and so on) and the Elite Four VS picture are "
  "drawn over the overworld and still use today's pictures. Changing them is more engine work.</p>",
  [("A", "Skip them (leave as they are)"), ("B", "Do them")]),
 ("p4", "Three missing pictures: OK to show the game's own?",
  "<p>No Black/White picture could be found for female Oinkologne's shiny front, or for Unown F's back and shinies. "
  "Those show the game's own sprite instead.</p>",
  [("A", "That's fine, leave them"), ("B", "I'll send pictures for them")]),
]
q = ''.join(b3.qblock(i, *x, []) for i, x in enumerate(Q, 1))
done = ''.join(f'<li>{t}</li>' for t in [
 "<b>Victor and Gloria</b> - out of the Outfit Case, as you said (\"just get rid of victor and gloria\").",
 "<b>Battle back pictures</b> - every outfit in the Outfit Case has one. Only Calem changes colour.",
 "<b>Overworld outfits</b> - 10 new sets (Nate, Rosa, Hilbert, Hilda, Elio, Selene, Lucas, Dawn, Calem, Serena), all walking and running, most biking and surfing too. Ethan, Lyra, Brendan, May and Red keep today's.",
 "<b>Pokemon sprites and cries</b> - Black/White sprites in battle and the menus, and Showdown's cries, with the Pokemon Sprites option."])
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prism review - day 7: last decisions</title>
<link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@600&family=Nunito+Sans:wght@400;700&display=swap" rel="stylesheet">
<style>{b3.CSS}</style></head><body>
<header><h1>Prism review - day 7: last decisions</h1>
<p>Everything you commented on is done. Before Prism goes into the main game there are four open items in the "What is left" list. I need your call on each (questions below), and then I'll do the full check: every Pokemon in battle, menus, summary and Pokedex, 3D battles, 1080p, 1440p and 4K, and the packaged game. If you answer A to all four, Prism is finished after that check.</p></header>
<div class="band qband" id="questions"><div class="in"><h2>Questions for you</h2>{q}</div></div>
<div class="band"><div class="in"><h2>Done</h2><ul>{done}</ul>
<p>All on the <b>prism</b> branch. It goes into the main game only after your answers and the full check.</p></div></div>
<footer>Project Prism. Answers are saved in this browser and with the page.</footer>
<div id="mk" role="dialog" aria-modal="true" aria-labelledby="mktitle"><div class="bar"><b id="mktitle">Draw red boxes</b>
<button type="button" class="undo">Undo</button><button type="button" class="clear">Clear all</button><button type="button" class="cancel undo">Cancel</button><button type="button" class="done">Save boxes</button></div>
<div id="mkstage"><img id="mkimg" alt="Picture to mark" draggable="false"></div><div id="mklist"></div></div>
<script>{b3.JS.replace("hoenn3-v1","prism7-v1")}{b3.JS_MARKS.replace("hoenn3-marks-v1","prism7-marks-v1")}</script></body></html>"""
open(os.path.join(HERE, 'out', 'index.html'), 'w').write(page); print('ok', len(page))
