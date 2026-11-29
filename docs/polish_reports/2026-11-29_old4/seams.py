import sys, numpy as np
from PIL import Image
def seams(path, minrun=24, ratio=0.85):
    a=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    L=a.mean(axis=2)
    out=[]
    # horizontal 1-px dark lines: L[y] much darker than L[y-1] and L[y+1], which are alike and not dark
    up=L[:-2,:]; mid=L[1:-1,:]; dn=L[2:,:]
    hmask=(mid<ratio*np.minimum(up,dn))&(np.abs(up-dn)<0.04*np.maximum(up,dn))&(np.minimum(up,dn)>40)
    # vertical
    lf=L[:,:-2]; md=L[:,1:-1]; rt=L[:,2:]
    vmask=(md<ratio*np.minimum(lf,rt))&(np.abs(lf-rt)<0.04*np.maximum(lf,rt))&(np.minimum(lf,rt)>40)
    def runs(mask, axis):
        res=[]
        m=mask if axis==0 else mask.T
        for i in range(m.shape[0]):
            row=m[i]; 
            if row.sum()<minrun: continue
            d=np.diff(np.concatenate(([0],row.astype(np.int8),[0])))
            st=np.where(d==1)[0]; en=np.where(d==-1)[0]
            for s,e in zip(st,en):
                if e-s>=minrun: res.append((i+1,s,e-s))
        return res
    return runs(hmask,0), runs(vmask,1)
for p in sys.argv[1:]:
    h,v=seams(p)
    print(p.split('/')[-1], 'H', len(h), sum(r[2] for r in h), 'V', len(v), sum(r[2] for r in v), h[:4], v[:4])
