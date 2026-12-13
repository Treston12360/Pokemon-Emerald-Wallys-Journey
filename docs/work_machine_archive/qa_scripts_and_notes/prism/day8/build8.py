#!/usr/bin/env python3
"""Prism review day 7: what is left before Prism goes into the main game - his decisions (answers saved with the page)."""
import os, importlib.util, html
E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('b3', '/home/claude/qa/hfix/hpage3/build3.py')
b3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b3)
b3.FIX = os.path.join(HERE, 'out', 'fix')
Q = [
 ("e1", "Elite Four VS screen: which pictures?",
  "<p>You asked for Black/White pictures of Hoenn's Elite Four (Sidney, Phoebe, Glacia, Drake). <b>None exist from Game "
  "Freak:</b> the Hoenn Elite Four aren't in Black/White or Black 2/White 2 at all (they come back only in Omega "
  "Ruby/Alpha Sapphire, which is 3D). I searched for fan-made Black/White-style ones and found none to use. Fan "
  "trainer-sprite projects exist, but none had these four. The options:</p><ul>"
  "<li><b>A</b> - the VS screen keeps the four's GBA pictures (as now).</li>"
  "<li><b>B</b> - the VS screen shows each member's <b>ace Pokemon</b> as its Black/White sprite beside or instead of the "
  "trainer (Sidney's Absol, Phoebe's Dusclops, Glacia's Walrein, Drake's Salamence).</li>"
  "<li><b>C</b> - you find a Black/White-style sprite of the four and send it (I'll credit the artist).</li></ul>",
  [("A", "Keep the GBA pictures"), ("B", "Show their ace Pokemon's Black/White sprites"), ("C", "I'll find and send sprites")]),
 ("e2", "Credit for the four missing pictures you sent",
  "<p>The female Oinkologne shiny front and the Unown F back, back shiny and front shiny you sent at 19:51 are the right "
  "size and style. Where are they from (Pokemon Showdown, Smogon, PokeAPI or another site)? I'll write the source in "
  "CREDITS.md when they go in.</p>",
  [("A", "Pokemon Showdown"), ("B", "Smogon sprite project"), ("C", "Somewhere else (say where)")]),
]
q = ''.join(b3.qblock(i, *x, []) for i, x in enumerate(Q, 1))
done = ''.join(f'<li>{t}</li>' for t in [
 "<b>Victor and Gloria</b> - out of the Outfit Case.",
 "<b>Missing pictures</b> - received: female Oinkologne's shiny front, Unown F's back and shinies (going in next, with before/after).",
 "<b>Your day-7 answers</b> - recorded in the project docs, word for word.",
 "<b>To build next</b> - fishing with the DS frames; Black 2/White 2 look-alikes for the general trainers; the field move pop-up with the Pokemon's Black/White sprite; then the full check."])
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prism review - day 8: two questions</title>
<link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@600&family=Nunito+Sans:wght@400;700&display=swap" rel="stylesheet">
<style>{b3.CSS}</style></head><body>
<header><h1>Prism review - day 8: two questions</h1>
<p>Your day-7 answers are taken: fishing with the DS frames, the Black 2/White 2 look-alikes for other people, the field move pop-up and the Elite Four screen, and the four missing pictures. Two things need your call before I build them. I am working on the rest meanwhile.</p></header>
<div class="band qband" id="questions"><div class="in"><h2>Questions for you</h2>{q}</div></div>
<div class="band"><div class="in"><h2>Done</h2><ul>{done}</ul>
<p>All on the <b>prism</b> branch. It goes into the main game only after your answers and the full check.</p></div></div>
<footer>Project Prism. Answers are saved in this browser and with the page.</footer>
<div id="mk" role="dialog" aria-modal="true" aria-labelledby="mktitle"><div class="bar"><b id="mktitle">Draw red boxes</b>
<button type="button" class="undo">Undo</button><button type="button" class="clear">Clear all</button><button type="button" class="cancel undo">Cancel</button><button type="button" class="done">Save boxes</button></div>
<div id="mkstage"><img id="mkimg" alt="Picture to mark" draggable="false"></div><div id="mklist"></div></div>
<script>{b3.JS.replace("hoenn3-v1","prism8-v1")}{b3.JS_MARKS.replace("hoenn3-marks-v1","prism8-marks-v1")}</script></body></html>"""
open(os.path.join(HERE, 'out', 'index.html'), 'w').write(page); print('ok', len(page))
