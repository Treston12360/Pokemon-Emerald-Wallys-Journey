from PIL import Image
Q='/home/claude/qa/prism/'; P=Q+'day6/page/'
o=lambda p: Image.open(p).convert('RGB')
def save_pair(name, B, A, box, extra=None, scale=1):
    B.save(P+name+'_before.png'); A.save(P+name+'_after.png')
    W,H=B.size; bx=(int(W*box[0]),int(H*box[1]),int(W*box[2]),int(H*box[3]))
    tiles=[t.crop(bx) for t in [B,A]+(extra or [])]
    if scale!=1: tiles=[t.resize((t.width*scale,t.height*scale),Image.NEAREST) for t in tiles]
    c=Image.new('RGB',(sum(t.width for t in tiles)+20*(len(tiles)-1),tiles[0].height),(30,30,30)); x=0
    for t in tiles: c.paste(t,(x,0)); x+=t.width+20
    c.save(P+name+'_closeup.png')
for who in ['nate','rosa','hilbert','hilda','red','calem']:
    b=Q+'back_%s_d5a/shots/'%who; a=Q+'back_%s_d6/shots/'%who
    save_pair('back_'+who, o(b+'b03.png'), o(a+'b03.png'), (0.0,0.2,0.5,0.75), [o(a+'b13.png'), o(a+'b17.png')])
for who in ['nate','hilbert','calem']:
    b=Q+'ow_%s_owr3/shots/'%who; a=Q+'ow_%s_ow6/shots/'%who
    save_pair('ow_'+who, o(b+'o1_stand.png'), o(a+'o1_stand.png'), (0.44,0.36,0.56,0.6),
              [o(a+'o3_faceW.png'), o(a+'o4_run.png'), o(a+'o5_faceN.png')], scale=3)
print('ok')
