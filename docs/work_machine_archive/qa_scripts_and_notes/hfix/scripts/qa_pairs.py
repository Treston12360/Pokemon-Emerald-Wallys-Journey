#!/usr/bin/env python3
"""qa_pairs.py SPEC.json OUTDIR: before/after pairs for a QA review page.
SPEC: [{"name","before","after","box":[x0,y0,x1,y1] (pixels, optional), "zoom": n (optional)}]
Writes OUTDIR/<name>_before.jpg, _after.jpg (full size, quality 92) and _closeup.png (before | after crop, zoomed)."""
import json, sys, os
from PIL import Image
spec=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out, exist_ok=True)
for s in spec:
    B=Image.open(s['before']).convert('RGB'); A=Image.open(s['after']).convert('RGB')
    B.save(f"{out}/{s['name']}_before.jpg", quality=92); A.save(f"{out}/{s['name']}_after.jpg", quality=92)
    box=s.get('box') or [0,0,B.width,B.height]; z=s.get('zoom',1)
    tiles=[t.crop(tuple(box)) for t in (B,A)]
    if z!=1: tiles=[t.resize((t.width*z,t.height*z),Image.NEAREST) for t in tiles]
    c=Image.new('RGB',(tiles[0].width*2+20,tiles[0].height),(30,30,30)); c.paste(tiles[0],(0,0)); c.paste(tiles[1],(tiles[0].width+20,0))
    c.save(f"{out}/{s['name']}_closeup.png")
print(len(spec),'pairs')
