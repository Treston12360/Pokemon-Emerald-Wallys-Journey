#!/usr/bin/env python3
"""build3.py: Hoenn 3D review, part 3 (Project QA). As part 2 (questions at the top, each with its own pictures; fixes
with before/after, close-up and a comment box), plus Brennan's 2026-12-03 17:19 ask: a red box he can draw on any
picture to point out what needs fixing. Answers -> "answers", fix comments -> "notes", red boxes -> "marks" (one
document per picture: {file, boxes: JSON [[x, y, w, h, note], ...] in 0-1 of the picture})."""
import html, os, json
E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, 'out', 'fix')

def mk(f):
    return f'<button type="button" class="mkbtn" data-file="{E(f)}">Draw a red box</button>'

def pair(n, t, L="Before", R="After"):
    assert os.path.exists(os.path.join(FIX, n + '_before.jpg')), n
    b, a, c = n + '_before.jpg', n + '_after.jpg', n + '_closeup.png'
    return (f'<div class="item" id="fx-{E(n)}"><h4>{E(t)}</h4>'
            f'<div class="cmp" style="--x:50%"><img src="fix/{E(b)}" alt="{E(L)}: {E(t)}" loading="lazy">'
            f'<img class="after" src="fix/{E(a)}" alt="{E(R)}: {E(t)}" loading="lazy">'
            f'<div class="mkov l" data-file="{E(b)}"></div><div class="mkov r" data-file="{E(a)}"></div><div class="sbar"></div>'
            f'<span class="tag l">{E(L)}</span><span class="tag r">{E(R)}</span></div>'
            f'<input type="range" min="0" max="100" value="50" aria-label="Compare {E(t)}">'
            f'<div class="tools"><button type="button" class="mkbtn" data-file="{E(b)}">Red box on {E(L.lower())}</button>'
            f'<button type="button" class="mkbtn" data-file="{E(a)}">Red box on {E(R.lower())}</button></div>'
            f'<details><summary>Close-up ({E(L.lower())} | {E(R.lower())})</summary><div class="mkw"><img src="fix/{E(c)}" alt="close-up" loading="lazy"><div class="mkov" data-file="{E(c)}"></div></div>{mk(c)}</details>'
            f'<div class="links"><a href="fix/{E(b)}">{E(L)} (full size)</a><a href="fix/{E(a)}">{E(R)} (full size)</a></div></div>')

def pic(f, t):
    assert os.path.exists(os.path.join(FIX, f)), f
    return (f'<div class="item"><h4>{E(t)}</h4><div class="mkw"><img src="fix/{E(f)}" alt="{E(t)}" loading="lazy"><div class="mkov" data-file="{E(f)}"></div></div>'
            f'<div class="tools">{mk(f)}</div><div class="links"><a href="fix/{E(f)}">Full size</a></div></div>')

QUESTIONS = [
 ("q15", "Woods: is the second ground layer gone?",
  "<p>The trees are back to the game's own trees. Under them is the real ground only, and between the rows of a wood "
  "the trees now meet, so no strip of ground shows halfway up them (fix 1). These pictures show only that last step. "
  "<b>Before</b> = the original trees with the ground showing between their rows, <b>After</b> = the same trees, "
  "closed up.</p><p>If you still see ground where it shouldn't be, draw a red box on it (button under the picture).</p>",
  [("A", "Yes, it's gone"), ("B", "No, some is still there (I drew red boxes)"), ("C", "Something else (say what in the box)")],
  [pair("rows_Route116", "Route 116", "Ground between rows", "Rows closed"),
   pair("rows_Route103", "Route 103", "Ground between rows", "Rows closed"),
   pair("rows_LittlerootTown", "Littleroot Town", "Ground between rows", "Rows closed")]),
 ("q16", "Abandoned Ship deck: which part is still 2D?",
  "<p>You wrote \"abandoned ship deck is still 2D needs to be 3D.\" In today's build I see the deck as boxes with steps, "
  "so I'm missing what you're seeing. Please draw a red box on the part that's still flat and I'll make it 3D.</p>",
  [("A", "I drew red boxes on it"), ("B", "The whole deck (say how it should look)")],
  [pic("q_abandonedship_deck.jpg", "Abandoned Ship deck, today's build")]),
]

WOODS = ["LittlerootTown", "Route102", "Route103", "Route116", "Route120", "Route121", "RustboroCity",
         "SafariZone_North", "SafariZone_Northeast", "SafariZone_Northwest", "SafariZone_Southeast",
         "SouthernIsland_Interior", "PetalburgWoods"]
NICE = {"LittlerootTown": "Littleroot Town", "RustboroCity": "Rustboro City", "PetalburgWoods": "Petalburg Woods",
        "SouthernIsland_Interior": "Southern Island", "SafariZone_North": "Safari Zone north",
        "SafariZone_Northeast": "Safari Zone northeast", "SafariZone_Northwest": "Safari Zone northwest",
        "SafariZone_Southeast": "Safari Zone southeast", "OldaleTown": "Oldale Town", "PetalburgCity": "Petalburg City",
        "SlateportCity": "Slateport City", "LilycoveCity": "Lilycove City"}
nice = lambda m: NICE.get(m, m.replace("Route", "Route "))
SIGNS = json.load(open(os.path.join(HERE, 'signs.json'))) if os.path.exists(os.path.join(HERE, 'signs.json')) else []

FIXES = [
 ("woods", "Woods: the game's own trees and trunks, no second ground layer",
  "<p><b>You wrote:</b> \"all trees trunks needs to revert back to the original, the second ground layer in the "
  "forest is the main fix here.\" On question 1: \"the trees that did not have trunks need the games original trunks "
  "with them.\" On Route 116: \"second ground layer needs removed, keep old tree trunks\".</p><p><b>Done:</b></p><ul>"
  "<li><b>Trees and trunks back to the original:</b> the trunk boxes are gone and every tree is the game's own "
  "drawing again, at its old height.</li>"
  "<li><b>The game's own trunk under every tree:</b> the trees past the map's edge that had lost theirs have the "
  "drawn trunk back. Along the front of a wood you see them, as in 2D.</li>"
  "<li><b>No second ground layer:</b> inside a wood, the trees that have another tree behind them are drawn 15% "
  "bigger, standing where they stood. The rows now meet, so the strips of ground halfway up the trees are gone. "
  "Trees on their own (in towns, single rows) are their normal size.</li></ul>"
  "<p><b>Before</b> = the build you reviewed first (strips of ground between the rows), <b>After</b> = today's build. "
  "If anything's still wrong, draw a red box on it.</p>",
  [pair("edge_Route116", "Route 116: the trunks along the wood's front, close up")] + [pair("wood_" + m, nice(m)) for m in WOODS]),
 ("signs", "Signs: no longer too dark",
  "<p><b>You wrote:</b> \"the shadows for all the signs around the region look way to dark like overly shadowed.\"</p>"
  "<p><b>Found:</b> each sign picks up its light from one spot, and that spot was inside the sign's own board. The "
  "board blocks the sun, so every sign in the region was lit as if it stood in deep shade.</p>"
  "<p><b>Done:</b> the light is now taken just above the sign, so a sign is lit like the ground around it. A sign in a "
  "building's or a tree's shadow is still darker, as it should be. Lamps work the same way.</p>",
  [pair("sign_" + m, nice(m)) for m in SIGNS]),
 ("pine", "Secret Base tree: its trunk shows",
  "<p><b>You wrote:</b> \"the trunk of the secret base tree doesnt look like its there at all, use the original secret "
  "base tree for reference.\"</p><p><b>Done:</b> the solid tree now stands on the trunk from the original tree's "
  "drawing (its brown trunk and roots), 0.6 tiles tall, with the leaves on top the same size as before. Before, the "
  "leaves came down to a point and hid the trunk under them.</p>",
  [pair("pine_Route121", "Route 121, close up", "Before (no trunk)", "After")]),
]

ANSWERED = [
 ("Woods: crowns bigger?", "C: \"all the trunks need to revert back to the original thats not what i had asked. the trees that did not have trunks need the games original trunks with them.\"", "Done: fix 1."),
 ("Magma Hideout 3F room 2", "\"the building on the right, left side of that building needs fixed.\"", "Found the piece (see \"What is left\"). Fixing it next."),
 ("Sky Pillar's top", "A (back part one level up, real wall and steps, show first)", "Building it next. You'll see a before/after first."),
 ("Granite Cave", "A (make the sandy slope 3D, leave the ladders)", "Next."),
 ("Rustboro's fountain", "\"good, fountain looks much better\"", "Kept."),
 ("Secret Base tree", "\"looks good other than the trunk...\"", "Done: fix 3."),
 ("Stairs", "\"abandoned ship deck is still 2D needs to be 3D.\"", "Question 2: please box the part."),
]

LEFT = [
 ("Magma Hideout 3F room 2", "Found: a slanted copy of the machine's side lies against the rock on its left (red box in the picture below). Fixing it next."),
 ("Sky Pillar's top", "Back part one level up with a real wall and steps. You'll see a before/after first, as you asked."),
 ("Granite Cave B1F", "The sandy slope made 3D, ladders left as they are."),
 ("Abandoned Ship deck", "Waiting for your red boxes (question 2)."),
 ("Route 103's ridge", "A dirt ridge along the north side of the water."),
 ("Mossdeep's trees", "Solid trees like the Secret Base tree, shown to you first."),
 ("Victor and Gloria running", "Moving the question to the Project Prism review page."),
]
LEFT_PICS = [pic("found_magma3f2r.jpg", "Magma Hideout 3F room 2: the piece left of the right-hand machine (red box)"),
             pic("found_magma3f2r_closeup.png", "The same, close up")]

def qblock(i, qid, title, text, choices, pics):
    ch = ''.join(f'<label class="opt"><input type="radio" name="{qid}" value="{E(k)}"> <b>{E(k)}</b> - {E(l)}</label>' for k, l in choices)
    return (f'<article class="q" id="{qid}"><h3>Question {i}. {E(title)}</h3>{text}<div class="pics">{"".join(pics)}</div>'
            f'<fieldset><legend>Your answer</legend>{ch}<textarea data-q="{qid}" placeholder="Anything to add, or your answer in your own words"></textarea>'
            f'<small class="state" data-q="{qid}"></small></fieldset></article>')

def fblock(i, fid, title, text, pics):
    return (f'<section class="fix" id="fix-{fid}"><h3>Fix {i}. {E(title)}</h3>{text}<div class="pics">{"".join(pics)}</div>'
            f'<fieldset><legend>Your comment on this fix</legend><textarea data-n="{fid}" placeholder="Good? Anything still wrong? Say which picture, or draw a red box on it."></textarea>'
            f'<small class="state" data-n="{fid}"></small></fieldset></section>')

import importlib.util
spec = importlib.util.spec_from_file_location('b2', os.path.join(HERE, '..', 'hpage2', 'build2.py'))
b2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b2)   # (rebuilds part 2's page as it was: harmless)
CSS = b2.CSS + """
.tools{display:flex;gap:8px;flex-wrap:wrap;margin:6px 0}
.mkbtn{font:700 14px "Nunito Sans",sans-serif;min-height:44px;padding:8px 14px;border-radius:8px;border:2px solid #d62020;background:var(--card);color:light-dark(#a01010,#ff8080);cursor:pointer}
.mkbtn:hover,.mkbtn:focus-visible{background:light-dark(#ffe9e9,#3a1414)}
.mkw{position:relative}.mkw>img{display:block;width:100%;height:auto;border-radius:6px}
.mkov{position:absolute;inset:0;pointer-events:none}
.cmp .mkov.l{clip-path:inset(0 calc(100% - var(--x,50%)) 0 0)}.cmp .mkov.r{clip-path:inset(0 0 0 var(--x,50%))}
.rbox{position:absolute;border:3px solid #ff2020;box-shadow:0 0 0 1px #000;border-radius:2px}
.rbox span{position:absolute;left:-3px;top:-24px;background:#ff2020;color:#fff;font:700 13px "Nunito Sans",sans-serif;padding:1px 6px;border-radius:3px;white-space:nowrap}
#mk{position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.86);display:none;flex-direction:column;align-items:center;gap:10px;padding:12px;overflow:auto}
#mk.on{display:flex}
#mk .bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;color:#fff;max-width:1400px;width:100%}
#mk .bar b{flex:1 1 260px}
#mk button{font:700 15px "Nunito Sans",sans-serif;min-height:44px;padding:8px 16px;border-radius:8px;border:0;cursor:pointer}
#mk .done{background:#0f8a57;color:#fff}#mk .undo,#mk .clear{background:#eee;color:#111}
#mkstage{position:relative;touch-action:none;cursor:crosshair;max-width:min(1400px,96vw);user-select:none}
#mkstage img{display:block;max-width:min(1400px,96vw);max-height:72vh;width:auto;height:auto}
#mklist{width:100%;max-width:1400px;display:flex;flex-direction:column;gap:6px;color:#fff}
#mklist label{display:flex;gap:8px;align-items:center}
#mklist input{flex:1;font:15px "Nunito Sans",sans-serif;padding:8px;border-radius:6px;border:0;min-height:40px}
#mklist button{background:#d62020;color:#fff}
"""

JS_MARKS = r"""
const MKKEY='hoenn3-marks-v1';let marks={};try{marks=JSON.parse(localStorage.getItem(MKKEY)||'{}')}catch(e){}
const mkSave=()=>{try{localStorage.setItem(MKKEY,JSON.stringify(marks))}catch(e){}};
const docId=f=>f.replace(/[^A-Za-z0-9_-]/g,'_');
function paintMarks(f){const bx=marks[f]||[];document.querySelectorAll('.mkov[data-file="'+CSS.escape(f)+'"]').forEach(ov=>{ov.innerHTML='';bx.forEach((b,i)=>{const d=document.createElement('div');d.className='rbox';d.style.left=(b[0]*100)+'%';d.style.top=(b[1]*100)+'%';d.style.width=(b[2]*100)+'%';d.style.height=(b[3]*100)+'%';const s=document.createElement('span');s.textContent=(i+1)+(b[4]?': '+b[4]:'');d.appendChild(s);ov.appendChild(d)})});
 document.querySelectorAll('.mkbtn[data-file="'+CSS.escape(f)+'"]').forEach(btn=>{const n=bx.length;btn.dataset.n=n;if(!btn.dataset.label)btn.dataset.label=btn.textContent;btn.textContent=btn.dataset.label+(n?' ('+n+' drawn)':'')})}
const allFiles=[...new Set([...document.querySelectorAll('.mkov')].map(o=>o.dataset.file))];
allFiles.forEach(paintMarks);
const mkBusy={},mkAgain={};
async function pushMarks(f){if(!window.__db)return;const k=f;if(mkBusy[k]){mkAgain[k]=true;return}mkBusy[k]=true;
 try{do{mkAgain[k]=false;const ref=window.__db.collection('marks').doc(docId(f));const bx=marks[f]||[];if(bx.length)await ref.set({file:f,boxes:JSON.stringify(bx)});else await ref.delete()}while(mkAgain[k])}catch(e){}finally{mkBusy[k]=false}}
const ov=document.getElementById('mk'),stage=document.getElementById('mkstage'),mimg=document.getElementById('mkimg'),list=document.getElementById('mklist'),title=document.getElementById('mktitle');
let cur=null,work=[],drag=null,back=null;
function drawWork(){stage.querySelectorAll('.rbox').forEach(e=>e.remove());work.forEach((b,i)=>{const d=document.createElement('div');d.className='rbox';d.style.left=(b[0]*100)+'%';d.style.top=(b[1]*100)+'%';d.style.width=(b[2]*100)+'%';d.style.height=(b[3]*100)+'%';const s=document.createElement('span');s.textContent=String(i+1);d.appendChild(s);stage.appendChild(d)});
 list.innerHTML='';work.forEach((b,i)=>{const l=document.createElement('label');l.innerHTML='<b>Box '+(i+1)+'</b>';const inp=document.createElement('input');inp.placeholder='What is wrong here? (optional)';inp.value=b[4]||'';inp.addEventListener('input',()=>{b[4]=inp.value});const del=document.createElement('button');del.type='button';del.textContent='Remove';del.addEventListener('click',()=>{work.splice(i,1);drawWork()});l.append(inp,del);list.appendChild(l)});
 if(!work.length){const p=document.createElement('p');p.textContent='Press and drag on the picture to draw a red box. Draw as many as you need.';list.appendChild(p)}}
function openMk(f,btn){cur=f;back=btn;work=JSON.parse(JSON.stringify(marks[f]||[]));mimg.src='fix/'+f;title.textContent='Draw red boxes on: '+f.replace(/_/g,' ').replace(/\.(jpg|png)$/,'');ov.classList.add('on');document.body.style.overflow='hidden';drawWork();ov.querySelector('.done').focus()}
function closeMk(save){if(save&&cur){work=work.filter(b=>b[2]>0.004&&b[3]>0.004);if(work.length)marks[cur]=work;else delete marks[cur];mkSave();paintMarks(cur);pushMarks(cur)}ov.classList.remove('on');document.body.style.overflow='';cur=null;if(back)back.focus()}
document.addEventListener('click',e=>{const b=e.target.closest('.mkbtn');if(b)openMk(b.dataset.file,b)});
ov.querySelector('.done').addEventListener('click',()=>closeMk(true));
ov.querySelector('.cancel').addEventListener('click',()=>closeMk(false));
ov.querySelector('.undo').addEventListener('click',()=>{work.pop();drawWork()});
ov.querySelector('.clear').addEventListener('click',()=>{work=[];drawWork()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&ov.classList.contains('on'))closeMk(false)});
const pt=e=>{const r=mimg.getBoundingClientRect();return[Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)),Math.min(1,Math.max(0,(e.clientY-r.top)/r.height))]};
stage.addEventListener('pointerdown',e=>{if(e.target.closest('.rbox span'))return;e.preventDefault();stage.setPointerCapture(e.pointerId);const p=pt(e);drag={x:p[0],y:p[1],b:[p[0],p[1],0,0,'']};work.push(drag.b);drawWork()});
stage.addEventListener('pointermove',e=>{if(!drag)return;const p=pt(e);drag.b[0]=Math.min(drag.x,p[0]);drag.b[1]=Math.min(drag.y,p[1]);drag.b[2]=Math.abs(p[0]-drag.x);drag.b[3]=Math.abs(p[1]-drag.y);const last=stage.querySelectorAll('.rbox');const d=last[last.length-1];if(d){d.style.left=(drag.b[0]*100)+'%';d.style.top=(drag.b[1]*100)+'%';d.style.width=(drag.b[2]*100)+'%';d.style.height=(drag.b[3]*100)+'%'}});
const endDrag=()=>{if(!drag)return;if(drag.b[2]<0.004||drag.b[3]<0.004)work.pop();drag=null;drawWork()};
stage.addEventListener('pointerup',endDrag);stage.addEventListener('pointercancel',endDrag);
window.__marksLoad=async db=>{try{const snap=await db.collection('marks').get();const remote={};snap.docs.forEach(d=>{if(!d.exists)return;const v=d.data()||{};if(typeof v.file!=='string'||typeof v.boxes!=='string')return;try{const bx=JSON.parse(v.boxes);if(Array.isArray(bx))remote[v.file]=bx.filter(b=>Array.isArray(b)&&b.length>=4).map(b=>[+b[0]||0,+b[1]||0,+b[2]||0,+b[3]||0,typeof b[4]==='string'?b[4]:''])}catch(e){}});
 const up=Object.keys(marks).filter(f=>!remote[f]);Object.assign(marks,remote);mkSave();allFiles.forEach(paintMarks);for(const f of up)await pushMarks(f)}catch(e){}};
"""
JS = b2.JS.replace("const KEY='hoenn2-v1'", "const KEY='hoenn3-v1'").replace(
    "try{db=await window.claude.use('db');if(!db)return;",
    "try{db=await window.claude.use('db');if(!db)return;window.__db=db;window.__marksLoad(db);")
assert "window.__marksLoad(db)" in JS

q = ''.join(qblock(i, *x) for i, x in enumerate(QUESTIONS, 1))
f = ''.join(fblock(i, *x) for i, x in enumerate(FIXES, 1))
ans = ''.join(f'<tr><td>{E(a)}</td><td><b>{E(b)}</b></td><td>{E(c)}</td></tr>' for a, b, c in ANSWERED)
left = ''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td></tr>' for a, b in LEFT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hoenn 3D review, part 3</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@600&family=Nunito+Sans:wght@400;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><h1>Hoenn 3D review, part 3</h1>
<p>Your part 2 comments: the trees and trunks back to the game's own, the second ground layer in the woods gone, the signs no longer too dark, and the Secret Base tree's trunk. <b>New: you can draw a red box on any picture.</b> Press "Draw a red box" (or "Red box on before / after") under a picture, then drag on it. You can add a note to each box. The boxes are saved with the page, and I'll see them. Start with the {len(QUESTIONS)} questions at the top.</p></header>
<nav><a href="#questions">Questions ({len(QUESTIONS)})</a>{''.join(f'<a href="#fix-{x[0]}">{E(x[1].split(":")[0])}</a>' for x in FIXES)}<a href="#answered">Your answers</a><a href="#left">What is left</a></nav>
<div class="band qband" id="questions"><div class="in"><h2>Questions for you</h2>{q}</div></div>
<div class="band" id="fixes"><div class="in"><h2>Fixes: before and after</h2>
<p>Pictures: winter evening, 1920x1080, the game's own camera at its widest zoom. Drag the yellow line to compare. Gap test (holes) on every changed map at 1920x1080 and 2560x1440: __GAPS__. All on the <b>qa</b> branch only.</p>{f}</div></div>
<div class="band" id="answered"><div class="in"><h2>Your answers from part 2</h2>
<table><thead><tr><th>Question</th><th>Your answer</th><th>What happened</th></tr></thead><tbody>{ans}</tbody></table></div></div>
<div class="band" id="left"><div class="in"><h2>What is left</h2>
<table><thead><tr><th>What</th><th>Status</th></tr></thead><tbody>{left}</tbody></table><div class="pics">{''.join(LEFT_PICS)}</div></div></div>
<footer>Project QA, qa branch. Pictures are full size: open "full size" to see every pixel. Answers, comments and red boxes are saved in this browser and with the page.</footer>
<div id="mk" role="dialog" aria-modal="true" aria-labelledby="mktitle"><div class="bar"><b id="mktitle">Draw red boxes</b>
<button type="button" class="undo">Undo</button><button type="button" class="clear">Clear all</button><button type="button" class="cancel undo">Cancel</button><button type="button" class="done">Save boxes</button></div>
<div id="mkstage"><img id="mkimg" alt="Picture to mark" draggable="false"></div><div id="mklist"></div></div>
<script>{JS}{JS_MARKS}</script></body></html>"""
page = page.replace('__GAPS__', open(os.path.join(HERE, 'gaps.txt')).read().strip() if os.path.exists(os.path.join(HERE, 'gaps.txt')) else 'running')
open(os.path.join(HERE, 'out', 'index.html'), 'w', encoding='utf-8').write(page)
print('ok', len(page), 'bytes;', len(QUESTIONS), 'questions;', len(FIXES), 'fixes')
