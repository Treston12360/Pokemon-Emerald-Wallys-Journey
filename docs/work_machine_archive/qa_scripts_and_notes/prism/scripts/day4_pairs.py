import os, sys
from PIL import Image
Q='/home/claude/qa/prism/'; P=Q+'day4/page/'
def save_pair(name, B, A, box, extra=None):
    B.save(P+name+'_before.png'); A.save(P+name+'_after.png')
    W,H=B.size; bx=(int(W*box[0]),int(H*box[1]),int(W*box[2]),int(H*box[3]))
    tiles=[B.crop(bx),A.crop(bx)]+[e.crop(bx) for e in (extra or [])]
    c=Image.new('RGB',(sum(t.width for t in tiles)+20*(len(tiles)-1),tiles[0].height),(30,30,30)); x=0
    for t in tiles: c.paste(t,(x,0)); x+=t.width+20
    c.save(P+name+'_closeup.png')
def ok(p): return os.path.exists(p)
for t in ['sisbro','swimf']:
    b=Q+'%s_before/shots/%s_b.png'%(t,t); a=Q+'%s_after/shots/%s_b.png'%(t,t)
    if ok(b) and ok(a): save_pair('tr_'+t, Image.open(b).convert('RGB'), Image.open(a).convert('RGB'), (0.5,0.0,1.0,0.65))
for who,tagb,taga in [('hilda','before','after'),('ethan','before','after'),('brendan','before','after'),('calem','before','after'),('may','before','after'),('selene','before','after'),('lucas','before','after'),('elio','beforenow','afternow'),('victor','beforenow','afternow')]:
    b=Q+'back_%s_%s/shots/'%(who,tagb); a=Q+'back_%s_%s/shots/'%(who,taga)
    if not (ok(b+'b03.png') and ok(a+'b17.png')): continue
    save_pair('back_'+who, Image.open(b+'b03.png').convert('RGB'), Image.open(a+'b03.png').convert('RGB'), (0.0,0.2,0.5,0.75),
              [Image.open(a+'b13.png').convert('RGB'), Image.open(a+'b17.png').convert('RGB')])
    print('pair', who)
