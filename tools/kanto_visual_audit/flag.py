import json,os
from PIL import Image, ImageStat
HERE=os.path.dirname(os.path.abspath(__file__))
maps=json.load(open(os.path.join(HERE,'audit_maps.json')))
bad=[]
prev=None
for i,m in enumerate(maps):
    p='audit3d/a%03d.png'%i
    if not os.path.exists(p): bad.append((i,'missing')); prev=None; continue
    im=Image.open(p).convert('RGB').resize((64,36))
    st=ImageStat.Stat(im); mean=sum(st.mean)/3
    why=None
    if mean<12: why='black'
    elif mean>200: why='white'
    else:
        # mostly-white background (transition fog)
        px=list(im.getdata()); wh=sum(1 for r,g,b in px if r>200 and g>200 and b>200)
        if wh>0.35*len(px): why='whitish'
    if prev is not None and why is None:
        d=sum(abs(a-b) for pa,pb in zip(im.getdata(),prev.getdata()) for a,b in zip(pa,pb))/(64*36*3)
        if d<6: why='same-as-prev'
    if why: bad.append((i,why))
    prev=im
print(len(bad)); print(bad)
json.dump(bad,open('flagged.json','w'))
