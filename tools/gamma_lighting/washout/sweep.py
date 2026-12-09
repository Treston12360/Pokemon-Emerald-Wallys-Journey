# Gamma Lighting wash-out sweep (DLX-29): renders the 2D view (384x216 map pixels, as the game's field picture)
# around a spot on each map, runs it through the game's own 2D lighting code (src/platform/gamma2d.c, built
# natively as ./g2d - see README), and prints how much contrast survives (5th..95th percentile of brightness,
# lit / plain). Input: a JSON list of [MAP_ID, group, num, x, y, MAP_TYPE_*] (the 3D audit list format).
# usage (repo root): python3 -I tools/gamma_lighting/washout/sweep.py maps.json OUTDIR
import json, glob, os, subprocess, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import viewrender as V
from PIL import Image
R=V.R
maps=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out, exist_ok=True)
idx={}
for f in glob.glob(R+'data/maps/*/map.json'):
    try: idx[json.load(open(f))['id']]=os.path.basename(os.path.dirname(f))
    except Exception: pass
def lum(im):
    L=sorted(0.2126*r+0.7152*g+0.0722*b for (r,g,b) in im.getdata()); n=len(L)
    return L[n//20], L[n//2], L[n*19//20]
res=[]
for i,(mid,g,n,x,y,typ) in enumerate(maps):
    if typ not in ('MAP_TYPE_UNDERGROUND','MAP_TYPE_ROUTE','MAP_TYPE_TOWN','MAP_TYPE_CITY'): continue  # indoors: no Gamma in 2D
    room = 3 if typ=='MAP_TYPE_UNDERGROUND' else 0   # Granite Cave / Dewford gym are Hoenn (rooms 1, 2)
    o=V.render(idx[mid],x,y); raw=f'{out}/a{i:03d}.raw'; V.save_raw(o,raw)
    plain=V.to_img(o,384,216); plain.save(raw[:-4]+'_plain.png')
    subprocess.run([HERE+'/g2d',raw,'384','216',str(room),raw[:-4]+'.ppm'],check=True,cwd=R)
    lit=Image.open(raw[:-4]+'.ppm').convert('RGB'); lit.save(raw[:-4]+'_gamma.png'); os.remove(raw[:-4]+'.ppm'); os.remove(raw)
    p=lum(plain); q=lum(lit); c=(q[2]-q[0])/max(1,p[2]-p[0])
    res.append([i,mid,typ,p,q,c]); print('%3d %-46s contrast kept %.2f'%(i,mid,c), flush=True)
json.dump(res,open(out+'/res.json','w'))
