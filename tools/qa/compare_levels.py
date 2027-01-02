#!/usr/bin/env python3
"""compare_levels.py DIRA DIRB [N]: the same places in two folders of pictures (PNG or JPG), the N (60) that differ most.

For the test at two levels (README, WJPC_TEST_LIFT): blocks of 32x32 pixels in which more than an eighth of the pixels differ by more than
45, joined to areas. A first version blurred the pictures and looked at big areas only: it let two trees 20 pixels lower, striped walls and
dashes before stairs pass. What is left when all is well: people who had walked on, someone just turning visible behind a tree."""
import cv2,glob,os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
A,B=sys.argv[1],sys.argv[2]
def one(f):
    g=B+'/'+os.path.basename(f)[:-4]; g=g+'.jpg' if os.path.exists(g+'.jpg') else g+'.png'
    if not os.path.exists(g): return None
    x=cv2.imread(f).astype(np.int16); y=cv2.imread(g).astype(np.int16)
    d=(np.abs(x-y).max(2)>45).astype(np.float32)
    b=cv2.resize(d,(60,34),interpolation=cv2.INTER_AREA)>0.125
    n,l,s,c=cv2.connectedComponentsWithStats(b.astype(np.uint8))
    comp=sorted([(int(s[i,4]),[int(v)*32 for v in s[i,:4]]) for i in range(1,n)],reverse=True)
    return (sum(k[0] for k in comp),os.path.basename(f)[:-4],comp[:4])
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex: out=[o for o in ex.map(one,sorted(glob.glob(A+'/*.*g')),chunksize=8) if o]
    out.sort(reverse=True)
    print(len(out),'compared;',sum(1 for o in out if o[0]>0),'differ;',sum(1 for o in out if o[0]>4),'in more than 4 blocks')
    for o in out[:int(sys.argv[3]) if len(sys.argv)>3 else 60]:
        if o[0]: print(o)
