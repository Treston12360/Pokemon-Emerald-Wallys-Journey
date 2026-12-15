import sys, json
sys.path.insert(0,'/home/claude/e3ds-dev/3ds_port/scripts')
import voxel_building as vb
import numpy as np
SEA=None
lays=json.load(open(vb.ROOT+'/data/layouts/layouts.json'))['layouts']
done=set(); out={}
for lid in ('LAYOUT_ROUTE124','LAYOUT_ROUTE126','LAYOUT_ROUTE127','LAYOUT_ROUTE128','LAYOUT_ROUTE129','LAYOUT_ROUTE130','LAYOUT_ROUTE131','LAYOUT_ROUTE132','LAYOUT_ROUTE133','LAYOUT_ROUTE134','LAYOUT_ROUTE125','LAYOUT_ROUTE105','LAYOUT_ROUTE106','LAYOUT_ROUTE107','LAYOUT_ROUTE108','LAYOUT_ROUTE109','LAYOUT_ROUTE110','LAYOUT_MOSSDEEP_CITY','LAYOUT_EVER_GRANDE_CITY','LAYOUT_ROUTE119','LAYOUT_ROUTE120','LAYOUT_ROUTE104','LAYOUT_ROUTE118'):
    L=vb.LayoutArt(lid)
    sea=np.array(L.cell_image(0x170).convert('RGB')).reshape(-1,3)
    seacols={tuple(c) for c in sea}
    used=sorted({L.metatile(x,y) for y in range(L.h) for x in range(L.w)})
    imgs={m:np.array(L.cell_image(m).convert('RGB')) for m in used}
    cand=list(range(0,512))+used
    cimg={m:np.array(L.cell_image(m).convert('RGB')) for m in set(cand)}
    for m in used:
        a=imgs[m]
        top=[tuple(c) for c in a[:2].reshape(-1,3)]
        nsea=sum(c in seacols for c in top)
        if nsea<8: continue
        below=a[3:]
        if sum(tuple(c) in seacols for c in below.reshape(-1,3))>20: continue  # mostly rock below
        best=None
        for m2,b in cimg.items():
            if m2==m: continue
            if sum(tuple(c) in seacols for c in b[:2].reshape(-1,3))>0: continue
            d=(np.abs(b[2:].astype(int)-a[2:].astype(int)).sum(2)>0).sum()
            if best is None or d<best[0]: best=(d,m2)
        key=(L.secondary,m)
        if key not in out: out[key]=best; print(lid,L.secondary,hex(m),'sea top px',nsea,'->',hex(best[1]),'diff',best[0])
