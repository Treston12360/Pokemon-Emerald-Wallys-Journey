import sys, colorsys
import numpy as np
from PIL import Image, ImageDraw
src, outp = sys.argv[1], sys.argv[2]
names = sys.argv[3].split(',')
tiles=[]
for n in names:
    a=np.array(Image.open('%s/p~%s.png'%(src,n)).convert('RGBA')); m=a[...,3]>=128
    cols,cnt=np.unique(a[m][:,:3],axis=0,return_counts=True)
    order=sorted(range(len(cols)),key=lambda i:(colorsys.rgb_to_hsv(*(cols[i]/255))[0]*360//20, -sum(cols[i])))
    im=Image.fromarray(a); im2=Image.new('RGBA',im.size,(120,200,160,255)); im2.alpha_composite(im)
    w=min(im2.width, 400); im2=im2.crop((0,0,w,im2.height)).resize((w*2,im2.height*2),Image.NEAREST)
    sw=Image.new('RGB',(max(im2.width,40*12),im2.height+((len(cols)+11)//12)*34+16),(255,255,255)); sw.paste(im2,(0,16))
    d=ImageDraw.Draw(sw); d.text((2,2),n,fill=(0,0,0))
    for k,i in enumerate(order):
        x=(k%12)*40; y=im2.height+18+(k//12)*34
        d.rectangle((x,y,x+30,y+20),fill=tuple(int(v) for v in cols[i])); d.text((x,y+21),'%02x%02x%02x'%tuple(cols[i]),fill=(0,0,0))
    tiles.append(sw)
H=sum(t.height for t in tiles); W=max(t.width for t in tiles); c=Image.new('RGB',(W,H),(255,255,255)); y=0
for t in tiles: c.paste(t,(0,y)); y+=t.height
c.save(outp); print(c.size)
