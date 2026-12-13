import sys
import numpy as np
from PIL import Image, ImageDraw
d=sys.argv[1]; names=sys.argv[3].split(','); tiles=[]
for n in names:
    a=np.array(Image.open('%s/p~%s.png'%(d,n)).convert('RGBA')); L=np.array(Image.open('%s/p~%s-l.png'%(d,n)))//80
    op=a[...,3]>=128
    cols,cnt=np.unique(a[op][:,:3],axis=0,return_counts=True)
    w=min(a.shape[1],300); rows=[]
    for k in range(4):
        m=op&(L==k); im=np.full(a.shape[:2]+(3,),235,np.uint8); im[m]=a[...,:3][m]; im[op&~m]=(180,180,180)
        rows.append(Image.fromarray(im[:, :w]))
    t=Image.new('RGB',(w*4+30, a.shape[0]+16+((len(cols)+9)//10)*30),(255,255,255)); dr=ImageDraw.Draw(t)
    for k,r in enumerate(rows): t.paste(r,(k*(w+10),16)); dr.text((k*(w+10)+2,2),n+' layer %d'%k,fill=(0,0,0))
    for i,(c,ct) in enumerate(zip(cols,cnt)):
        lay=int(np.bincount(L[op&np.all(a[...,:3]==c,-1)]).argmax())
        x=(i%10)*60; y=a.shape[0]+18+(i//10)*30
        dr.rectangle((x,y,x+20,y+14),fill=tuple(int(v) for v in c)); dr.text((x,y+15),'%02x%02x%02x %d'%(*c,lay),fill=(0,0,0))
    tiles.append(t.resize((t.width*2,t.height*2),Image.NEAREST))
W=max(t.width for t in tiles); c=Image.new('RGB',(W,sum(t.height for t in tiles)),(255,255,255)); y=0
for t in tiles: c.paste(t,(0,y)); y+=t.height
c.save(sys.argv[2]); print(c.size)
