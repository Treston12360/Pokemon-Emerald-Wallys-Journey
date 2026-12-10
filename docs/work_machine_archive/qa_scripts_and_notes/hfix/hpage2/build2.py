#!/usr/bin/env python3
"""build2.py: Hoenn 3D review, part 2 (Project QA). Questions at the top, each with its own pictures; then the
fixes from Brennan's 2026-12-03 13:36 list, each with before/after, a close-up and a comment box.
Answers go to the page's "answers" collection, fix comments to "notes" (both also kept in the browser)."""
import html, os
E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, 'out', 'fix')

def pair(n, t, L="Before", R="After"):
    assert os.path.exists(os.path.join(FIX, n + '_before.jpg')), n
    return (f'<div class="item" id="fx-{E(n)}"><h4>{E(t)}</h4>'
            f'<div class="cmp" style="--x:50%"><img src="fix/{E(n)}_before.jpg" alt="{E(L)}: {E(t)}" loading="lazy">'
            f'<img class="after" src="fix/{E(n)}_after.jpg" alt="{E(R)}: {E(t)}" loading="lazy"><div class="sbar"></div>'
            f'<span class="tag l">{E(L)}</span><span class="tag r">{E(R)}</span></div>'
            f'<input type="range" min="0" max="100" value="50" aria-label="Compare {E(t)}">'
            f'<details><summary>Close-up ({E(L.lower())} | {E(R.lower())})</summary><img src="fix/{E(n)}_closeup.png" alt="close-up" loading="lazy"></details>'
            f'<div class="links"><a href="fix/{E(n)}_before.jpg">{E(L)} (full size)</a><a href="fix/{E(n)}_after.jpg">{E(R)} (full size)</a></div></div>')

def pic(f, t):
    assert os.path.exists(os.path.join(FIX, f)), f
    return (f'<div class="item"><h4>{E(t)}</h4><img src="fix/{E(f)}" alt="{E(t)}" loading="lazy">'
            f'<div class="links"><a href="fix/{E(f)}">Full size</a></div></div>')

# ---- questions: (id, title, text, choices, pictures) -------------------------------------------------------------
QUESTIONS = [
 ("q11", "Woods: keep the crowns as they are, or a little bigger?",
  "<p>The woods now have one ground (the real ground, snow in winter) and every tree has a trunk (the fixes below). "
  "Where trees stand in rows, you now see the ground between the rows, with the trunks standing on it. That is what "
  "you asked for. If you want the woods to look thicker, I can draw each crown 15% bigger, so the rows close up and "
  "less ground shows between them. The trunks and the one ground stay the same either way.</p>"
  "<p><b>Before</b> = the fix as it is now (crowns their normal size), <b>After</b> = crowns 15% bigger.</p>",
  [("A", "Keep the crowns their normal size (Before)"),
   ("B", "Make the crowns 15% bigger (After)"),
   ("C", "Something else (say what in the box)")],
  [pair("crown_Route103", "Route 103", "Normal crowns", "15% bigger"),
   pair("crown_Route116", "Route 116", "Normal crowns", "15% bigger"),
   pair("crown_LittlerootTown", "Littleroot Town", "Normal crowns", "15% bigger")]),
 ("q12", "Magma Hideout 3F room 2: what's wrong on the left side?",
  "<p>You wrote \"Building still needs fixed on left side.\" I'm not sure which part you mean, so I don't want to guess. "
  "This is the room in today's build. Is it box 1 (the two yellow machines and the drills under them), box 2 (the rock "
  "wall down the left side) or box 3 (the back wall)? Please also say what looks wrong (for example: cut off, "
  "floating, sunk into the floor, a gap).</p>",
  [("1", "Box 1: the yellow machines and drills"),
   ("2", "Box 2: the rock wall on the left"),
   ("3", "Box 3: the back wall"),
   ("O", "Something else (say where in the box)")],
  [pic("q_magma3f2r.jpg", "Magma Hideout 3F room 2, today's build, boxes 1 to 3")]),
 ("q13", "Sky Pillar's top: make the wall and its stairs 3D?",
  "<p>On Sky Pillar's top floor the wall across the middle (box 2) and its stairs (box 1) are flat: they're only "
  "painted on the floor. To make them 3D, the back part (where Rayquaza is) has to stand one level higher than the "
  "front part, so the wall becomes a real wall and the stairs real steps up to it. The door in the wall stays where "
  "it is, on the lower front floor. That changes how the whole top floor looks, so I'm asking before I build it. "
  "If you pick A, I'll show you a before/after before it goes in.</p>",
  [("A", "Yes: back part one level up, real wall and steps (show me first)"),
   ("B", "No, leave Sky Pillar's top flat")],
  [pic("q_skypillar.jpg", "Sky Pillar top, today's build: box 1 the stairs, box 2 the wall")]),
 ("q14", "Granite Cave B1F and B2F: which of these are the stairs you mean?",
  "<p>These are the last stairs and ladders I could find that are flat. In the 2D game, box 1 on B1F is a sandy "
  "slope down a ledge, and the ladders (box 2 on B1F, box 1 on B2F) go down holes to the floor below. A slope can be "
  "made into a real 3D slope or steps. The ladders are holes in the floor, so they are flat in the 2D game too. "
  "(The cave is dark in these pictures because Flash isn't used.)</p>",
  [("A", "Make the sandy slope (B1F box 1) 3D, leave the ladders"),
   ("B", "Make the slope and the ladders 3D (say how the ladders should look)"),
   ("C", "Leave Granite Cave as it is")],
  [pic("q_granite_b1f.jpg", "Granite Cave B1F, today's build: box 1 the sandy slope, box 2 two ladders"),
   pic("q_granite_b2f.jpg", "Granite Cave B2F, today's build: box 1 the ladder")]),
]

# ---- the fixes: (id, title, text, [pairs]) ----------------------------------------------------------------------
WOODS = ["LittlerootTown", "Route102", "Route103", "Route116", "Route120", "Route121", "RustboroCity",
         "SafariZone_North", "SafariZone_Northeast", "SafariZone_Northwest", "SafariZone_Southeast",
         "SouthernIsland_Interior", "PetalburgWoods"]
NICE = {"LittlerootTown": "Littleroot Town", "RustboroCity": "Rustboro City", "PetalburgWoods": "Petalburg Woods",
        "SouthernIsland_Interior": "Southern Island", "SafariZone_North": "Safari Zone north",
        "SafariZone_Northeast": "Safari Zone northeast", "SafariZone_Northwest": "Safari Zone northwest",
        "SafariZone_Southeast": "Safari Zone southeast"}
nice = lambda m: NICE.get(m, m.replace("Route", "Route "))
FIXES = [
 ("woods", "Woods: one ground, trees with trunks, no weird shadows",
  "<p><b>You wrote:</b> \"Doubles ground in woods and trees need trunks.\" On Route 103: \"There is double ground "
  "this needs to be removed and only be the ground and the trees having trunks.\" On Littleroot: \"It needs to be "
  "ground underneath with the trees having trunks removing the weird shadows.\"</p>"
  "<p><b>Done:</b></p><ul>"
  "<li><b>One ground:</b> the second ground drawn half way up the trees is gone. Under every tree there is now only "
  "the real ground of the map (snow in winter), the same as round the woods.</li>"
  "<li><b>Trunks:</b> every big tree now stands on its own trunk. The crown sits a little higher and the trunk runs up "
  "behind the leaves, so there's no gap between them. The bark is the stump's own brown from the game's tree "
  "drawing, made lighter. Inside a thick wood the crowns of the row in front hide the trunks behind them (as in "
  "2D); along the edges you see them.</li>"
  "<li><b>No weird shadows:</b> the dark wedges came from the trees' drawn shadow lying on that second ground. With "
  "the second ground gone they're gone too.</li></ul>"
  "<p>Question 1 above asks if you want the crowns a little bigger. Pictures: <b>Before</b> = the build you "
  "reviewed, <b>After</b> = today's build.</p>",
  [pair("trunk_Route103", "Route 103: the trunks, close up")] + [pair("wood_" + m, nice(m)) for m in WOODS]),
 ("stairs", "Stairs that weren't 3D",
  "<p><b>You wrote:</b> \"Stairs that aren't 3D\", and on Route 116: \"One stair is still not 3D\".</p>"
  "<p><b>Done:</b></p><ul>"
  "<li><b>Route 116:</b> both flights on the ledges stand out as real steps now. The lower one was still flat, and "
  "the other was a dark slot cut into the ledge.</li>"
  "<li><b>Safari Zone southwest:</b> the stairs up to the pond were a dark slot cut into the ledge. They're real steps "
  "now, like Jagged Pass's.</li>"
  "<li><b>Abandoned Ship deck:</b> both flights are already 3D steps in today's build (third picture). If you meant "
  "something else on the deck, say so in the box.</li></ul>"
  "<p>Sky Pillar's top and Granite Cave are questions 3 and 4 above.</p>",
  [pair("stairs_Route116", "Route 116"), pair("stairs_SafariZone_Southwest", "Safari Zone southwest"),
   pic("now_abandonedship_deck.jpg", "Abandoned Ship deck, today's build")]),
 ("fountain", "Rustboro's fountain: taller",
  "<p><b>Your answer:</b> A, \"Make it taller too\".</p>"
  "<p><b>Done:</b> the fountain is 1.8 times as tall: a higher rim, a raised middle and the water spout standing up "
  "out of it. Its shape is the same model as before, only stretched upward. One thing to look at in the close-up: "
  "the outside of the rim shows small saw-teeth along its bottom edge. Tell me if that bothers you and I'll smooth "
  "it.</p>",
  [pair("fountain_RustboroCity", "Rustboro City")]),
 ("pine", "The Secret Base tree as a solid tree, everywhere",
  "<p><b>Your answer:</b> A, \"every Secret Base tree like this\".</p>"
  "<p><b>Done:</b> every Secret Base tree (Routes 118, 119, 121 and the others) is now the round, solid tree you "
  "OK'd, not the two flat cards. Route 121 below. Mossdeep's trees are next.</p>",
  [pair("pine_Route121", "Route 121")]),
]

ANSWERED = [
 ("Route 103: where do you want the dirt ridge?", "B - Along the north water side.",
  "Not built yet: it's next (see \"What is left\")."),
 ("The woods: the doubled ground", "C, and your comments: one ground, trunks, no weird shadows", "Done: the first fix below."),
 ("The Secret Base tree as a solid tree", "A", "Done: every Secret Base tree (fix 4)."),
 ("The lighting fix: keep it everywhere?", "A", "Kept."),
 ("Rustboro's fountain", "A (taller)", "Done (fix 3)."),
 ("Project Prism: Victor and Gloria running", "C - \"This needs to be in project Prism review not project QA review.\"",
  "Moving it to the Project Prism review page, with the options there."),
]

LEFT = [
 ("Route 103's ridge", "A dirt ridge along the north side of the water, where you marked it. Next."),
 ("Mossdeep's trees", "Built as solid trees the same way as the Secret Base tree, then shown to you first."),
 ("Magma Hideout 3F room 2", "Waiting for your answer to question 2."),
 ("Sky Pillar top and Granite Cave", "Waiting for your answers to questions 3 and 4."),
 ("Victor and Gloria running", "Moving the question to the Project Prism review page."),
]

def qblock(i, qid, title, text, choices, pics):
    ch = ''.join(f'<label class="opt"><input type="radio" name="{qid}" value="{E(k)}"> <b>{E(k)}</b> - {E(l)}</label>'
                 for k, l in choices)
    return (f'<article class="q" id="{qid}"><h3>Question {i}. {E(title)}</h3>{text}<div class="pics">{"".join(pics)}</div>'
            f'<fieldset><legend>Your answer</legend>{ch}<textarea data-q="{qid}" placeholder="Anything to add, or your answer in your own words"></textarea>'
            f'<small class="state" data-q="{qid}"></small></fieldset></article>')

def fblock(i, fid, title, text, pics):
    return (f'<section class="fix" id="fix-{fid}"><h3>Fix {i}. {E(title)}</h3>{text}<div class="pics">{"".join(pics)}</div>'
            f'<fieldset><legend>Your comment on this fix</legend><textarea data-n="{fid}" placeholder="Good? Anything still wrong? Say which picture."></textarea>'
            f'<small class="state" data-n="{fid}"></small></fieldset></section>')

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#f6f8f6,#0d1712);--card:light-dark(#fff,#15231c);--ink:light-dark(#10201a,#e6f2ec);--mute:light-dark(#55665e,#93a89d);--em:#0f8a57;--em2:light-dark(#0b6b44,#3fcf8e);--red:light-dark(#b8241e,#ff7a73);--line:light-dark(#dbe5df,#24372d);--q:light-dark(#fff6cc,#2b2610)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Nunito Sans",system-ui,sans-serif;overflow-x:clip}
header{background:var(--em);color:#fff;padding:clamp(24px,4vw,48px) max(5vw,16px) 22px}
h1{font:600 clamp(30px,5vw,48px)/1.05 "Pixelify Sans",system-ui,sans-serif;margin:0 0 10px;text-wrap:balance}
header p{margin:0;max-width:75ch}
nav{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);display:flex;gap:6px;overflow-x:auto;padding:8px max(5vw,16px)}
nav a{flex:none;color:var(--em2);font-weight:700;text-decoration:none;padding:8px 12px;border-radius:8px}
nav a:hover,nav a:focus-visible{background:var(--line)}
.band{padding:24px max(5vw,16px) 12px}.band>.in{max-width:1500px;margin:0 auto}
.qband{background:var(--q)}
h2{font:600 28px/1.1 "Pixelify Sans",sans-serif;margin:8px 0 14px;color:var(--em2)}
h3{font:600 23px/1.15 "Pixelify Sans",sans-serif;margin:0 0 8px;color:var(--em2)}
h4{font-size:17px;margin:0 0 4px}
p,li{max-width:85ch}
[id]{scroll-margin-top:64px}
.q,.fix{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:0 0 20px}
fieldset{border:2px solid var(--em);border-radius:10px;margin:14px 0 0;padding:10px 12px;display:flex;flex-direction:column;gap:6px}
legend{font-weight:700;padding:0 6px}
.opt{display:flex;gap:8px;align-items:flex-start;min-height:44px;padding:8px 4px;cursor:pointer}
.opt input{width:22px;height:22px;flex:none;margin-top:2px;accent-color:var(--em)}
textarea{font:16px "Nunito Sans",sans-serif;min-height:76px;border-radius:8px;border:1px solid var(--line);padding:8px;background:var(--bg);color:var(--ink)}
.state{color:var(--mute)}
.pics{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,560px),1fr));gap:18px;margin-top:10px}
.item{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:12px}
.item>img{display:block;width:100%;height:auto;border-radius:6px}
details img{display:block;width:100%;height:auto;border-radius:6px}
.cmp{position:relative;margin:8px 0 4px;overflow:hidden;border-radius:6px}
.cmp img{display:block;width:100%;height:auto}
.cmp .after{position:absolute;inset:0;clip-path:inset(0 0 0 var(--x,50%))}
.cmp .sbar{position:absolute;top:0;bottom:0;left:var(--x,50%);width:2px;background:#ffd84a;box-shadow:0 0 0 1px #101418}
.cmp .tag{position:absolute;top:8px;font:700 13px "Nunito Sans",sans-serif;background:#101418;color:#fff;padding:2px 8px;border-radius:4px}
.cmp .l{left:8px}.cmp .r{right:8px}
input[type=range]{width:100%;height:44px;accent-color:#e0a800}
.links{display:flex;gap:16px;flex-wrap:wrap;font-size:14px}.links a{color:var(--em2)}
summary{cursor:pointer;font-weight:700;min-height:44px;display:flex;align-items:center}
table{border-collapse:collapse;width:100%;max-width:1100px;font-size:15px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
footer{padding:24px max(5vw,16px);color:var(--mute);font-size:14px}
@media(max-width:600px){thead{display:none}tr{display:grid;padding-block:10px}td{border:0;padding:3px 0}}
"""

JS = r"""
for(const r of document.querySelectorAll('.item input[type=range]')){const c=r.previousElementSibling;r.addEventListener('input',()=>c.style.setProperty('--x',r.value+'%'))}
let db=null;
const KEY='hoenn2-v1';let st={answers:{},notes:{}};try{st=Object.assign(st,JSON.parse(localStorage.getItem(KEY)||'{}'))}catch(e){}
const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};
const said=(attr,id,t)=>{const s=document.querySelector('.state['+attr+'="'+id+'"]');if(s)s.textContent=t};
const QIDS=[...document.querySelectorAll('.q')].map(a=>a.id),NIDS=[...document.querySelectorAll('textarea[data-n]')].map(t=>t.dataset.n);
const paintQ=q=>{const a=st.answers[q]||{};document.querySelectorAll('input[name="'+q+'"]').forEach(r=>r.checked=r.value===a.choice);const t=document.querySelector('textarea[data-q="'+q+'"]');if(t&&document.activeElement!==t)t.value=a.note||''};
const paintN=n=>{const t=document.querySelector('textarea[data-n="'+n+'"]');if(t&&document.activeElement!==t)t.value=(st.notes[n]||{}).note||''};
QIDS.forEach(q=>{paintQ(q);if(st.answers[q])said('data-q',q,'Saved in this browser')});
NIDS.forEach(n=>{paintN(n);if(st.notes[n])said('data-n',n,'Saved in this browser')});
const busy={},again={},timers={};
async function push(col,id){const attr=col==='answers'?'data-q':'data-n';if(!db){said(attr,id,'Saved in this browser');return}
 const k=col+id;if(busy[k]){again[k]=true;return}busy[k]=true;
 try{do{again[k]=false;const v=st[col][id];const ref=db.collection(col).doc(id);if(v)await ref.set(col==='answers'?{choice:String(v.choice||''),note:String(v.note||'')}:{note:String(v.note||'')});else await ref.delete()}while(again[k]);said(attr,id,'Saved with the page - Claude can read it')}
 catch(e){said(attr,id,'Saved in this browser only (the page could not save it)')}finally{busy[k]=false}}
const soon=(col,id)=>{clearTimeout(timers[col+id]);timers[col+id]=setTimeout(()=>push(col,id),700)};
const updQ=q=>{const r=document.querySelector('input[name="'+q+'"]:checked'),t=document.querySelector('textarea[data-q="'+q+'"]');const a={choice:r?r.value:'',note:t?t.value:''};if(!a.choice&&!a.note)delete st.answers[q];else st.answers[q]=a;keep();soon('answers',q)};
const updN=n=>{const t=document.querySelector('textarea[data-n="'+n+'"]');if(!t.value)delete st.notes[n];else st.notes[n]={note:t.value};keep();soon('notes',n)};
QIDS.forEach(q=>{document.querySelectorAll('input[name="'+q+'"]').forEach(r=>r.addEventListener('change',()=>updQ(q)));const t=document.querySelector('textarea[data-q="'+q+'"]');if(t)t.addEventListener('input',()=>updQ(q))});
NIDS.forEach(n=>document.querySelector('textarea[data-n="'+n+'"]').addEventListener('input',()=>updN(n)));
(async()=>{if(!window.claude||!window.claude.use)return;
 try{db=await window.claude.use('db');if(!db)return;
  for(const [col,ids,paint,attr] of [['answers',QIDS,paintQ,'data-q'],['notes',NIDS,paintN,'data-n']]){
   const snap=await db.collection(col).get();const remote={};
   snap.docs.forEach(d=>{if(d.exists){const v=d.data()||{};remote[d.id]=col==='answers'?{choice:typeof v.choice==='string'?v.choice:'',note:typeof v.note==='string'?v.note:''}:{note:typeof v.note==='string'?v.note:''}}});
   const up=ids.filter(i=>st[col][i]&&!remote[i]);for(const i in remote)if(ids.includes(i))st[col][i]=remote[i];keep();
   ids.forEach(i=>{paint(i);if(st[col][i])said(attr,i,'Saved with the page - Claude can read it')});for(const i of up)await push(col,i)}
 }catch(e){}})();
"""

q = ''.join(qblock(i, *x) for i, x in enumerate(QUESTIONS, 1))
f = ''.join(fblock(i, *x) for i, x in enumerate(FIXES, 1))
ans = ''.join(f'<tr><td>{E(a)}</td><td><b>{E(b)}</b></td><td>{E(c)}</td></tr>' for a, b, c in ANSWERED)
left = ''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td></tr>' for a, b in LEFT)
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hoenn 3D review, part 2</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@600&family=Nunito+Sans:wght@400;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><h1>Hoenn 3D review, part 2</h1>
<p>The fixes from your list: the doubled ground and trunks in the woods, the stairs that weren't 3D, and Rustboro's fountain. Your answers from the first review are in too. <b>Start with the {len(QUESTIONS)} questions at the top</b>. Each one has its own pictures, and you can answer right on the page. Below them, every fix has a before/after (drag the yellow line), a close-up and a box for your comments. Everything you write is saved with the page, where Claude reads it.</p></header>
<nav><a href="#questions">Questions ({len(QUESTIONS)})</a>{''.join(f'<a href="#fix-{x[0]}">{E(x[1].split(":")[0])}</a>' for x in FIXES)}<a href="#answered">Your answers</a><a href="#left">What is left</a></nav>
<div class="band qband" id="questions"><div class="in"><h2>Questions for you</h2>{q}</div></div>
<div class="band" id="fixes"><div class="in"><h2>Fixes: before and after</h2>
<p>Pictures: winter evening, 1920x1080, the game's own camera at its widest zoom. <b>Before</b> = the build you reviewed last time (or the step just before the fix), <b>After</b> = today's build. Gap test (holes) on every changed map at 1920x1080 and 2560x1440: __GAPS__. All on the <b>qa</b> branch only.</p>{f}</div></div>
<div class="band" id="answered"><div class="in"><h2>Your answers from the first review</h2>
<table><thead><tr><th>Question</th><th>Your answer</th><th>What happened</th></tr></thead><tbody>{ans}</tbody></table></div></div>
<div class="band" id="left"><div class="in"><h2>What is left</h2>
<table><thead><tr><th>What</th><th>Status</th></tr></thead><tbody>{left}</tbody></table></div></div>
<footer>Project QA, qa branch. Pictures are full size: open "full size" to see every pixel. Answers and comments are saved in this browser and with the page.</footer>
<script>{JS}</script></body></html>"""
page = page.replace('__GAPS__', open(os.path.join(HERE, 'gaps.txt')).read().strip() if os.path.exists(os.path.join(HERE, 'gaps.txt')) else 'running')
open(os.path.join(HERE, 'out', 'index.html'), 'w', encoding='utf-8').write(page)
print('ok', len(page), 'bytes;', len(QUESTIONS), 'questions;', len(FIXES), 'fixes')
