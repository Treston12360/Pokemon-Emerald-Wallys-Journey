import os, json
from PIL import Image
Q='/home/claude/qa/prism/'; P=Q+'day5/page/'
def save_pair(name, B, A, box, extra=None):
    B.save(P+name+'_before.png'); A.save(P+name+'_after.png')
    W,H=B.size; bx=(int(W*box[0]),int(H*box[1]),int(W*box[2]),int(H*box[3]))
    tiles=[B.crop(bx),A.crop(bx)]+[e.crop(bx) for e in (extra or [])]
    c=Image.new('RGB',(sum(t.width for t in tiles)+20*(len(tiles)-1),tiles[0].height),(30,30,30)); x=0
    for t in tiles: c.paste(t,(x,0)); x+=t.width+20
    c.save(P+name+'_closeup.png')
done=[]
for who in ['calem','lucas','serena','ethan','brendan','may','red','nate','rosa','hilbert','hilda','lyra','dawn','elio','selene','victor','gloria']:
    b=Q+'back_%s_d5b/shots/'%who; a=Q+'back_%s_d5a/shots/'%who
    if who=='gloria': b=Q+'back_gloria_after/shots/'
    if not all(os.path.exists(p) for p in (b+'b03.png',a+'b03.png',a+'b13.png',a+'b17.png')): continue
    if os.path.exists(P+'back_%s_closeup.png'%who): done.append(who); continue
    o=lambda p: Image.open(p).convert('RGB')
    save_pair('back_'+who, o(b+'b03.png'), o(a+'b03.png'), (0.0,0.2,0.5,0.75), [o(a+'b13.png'), o(a+'b17.png')])
    done.append(who)
print(' '.join(done))
