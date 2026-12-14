#!/usr/bin/env python3
"""Set every Battle Frontier curb model to one height: lower_frontier_curbs.py IN.bin OUT.bin TARGET_PX

Brennan 2026-12-14 09:25: "The curbs looked way to tall in the frontier they need to be lowered, all the curbs in this
area need fixed". The Frontier's curbs stood 8-10 px (raised 3x like Slateport's; the General's row 10 px). Each curb
model of the two Frontier maps - East 5112-5145, West 5039-5085 (every Frontier model 0.5-0.6 tile tall; the 6-7 px
flower beds and steps are not curbs) - is scaled so its top is TARGET px; cells marked 255 stay 255.
Made (2026-12-14): lower_frontier_curbs.py pc_data/voxel/buildings.bin OUT 5   (5 px; Emerald 3DS's own curb is 3 px,
and it leaves the Frontier's flat - Change 12 shows him flat / 3 / 5 / 9 to pick).
The ids are this file's as of 2026-12-14: after a splice of layout 345 or 265, list them again first.
"""
import sys,struct
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse,write,u16,u32
src,dst,T=sys.argv[1],sys.argv[2],float(sys.argv[3])
f=parse(src)
ids=list(range(5112,5146))+list(range(5039,5086))
users={}
for p in f['places']:
    mi=u16(f['pms'][u16(p,2)],0)
    if mi in ids: users.setdefault(mi,set()).add(u16(p,0))
for mi in ids:
    assert users.get(mi,set())<= {345,265}, (mi,users.get(mi))
    m=f['models'][mi]; first,count,hts=u32(m,4),u32(m,8)&0x7FFFFFFF,u32(m,12)
    hh=[h for h in f['heights'][hts:hts+m[0]*m[1]] if h<255]
    top=max(hh); k=T/top
    for i in range(first,first+count):
        v=f['verts'][i]; struct.pack_into('<f',v,4,struct.unpack_from('<f',v,4)[0]*k)
    for i in range(hts,hts+m[0]*m[1]):
        if f['heights'][i]<255: f['heights'][i]=int(round(f['heights'][i]*k))
print(len(ids),'models ->',T,'px;',write(f,dst),'bytes')
