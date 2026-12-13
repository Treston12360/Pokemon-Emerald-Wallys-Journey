import json,sys,os
from PIL import Image, ImageChops
base='/home/claude/qa/verify2'
worse=[];diffs=[];tot=[0,0,0,0]
for b in sys.argv[1:]:
  o=json.load(open(f'{base}/old_{b}/gaps.json')); n=json.load(open(f'{base}/new_{b}/gaps.json'))
  for k in n:
    if k not in o: continue
    tot[0]+=o[k]['hole_count'];tot[1]+=o[k]['hole_px'];tot[2]+=n[k]['hole_count'];tot[3]+=n[k]['hole_px']
    if n[k]['hole_px']>o[k]['hole_px']+20: worse.append((b,k,o[k]['hole_px'],n[k]['hole_px'],n[k]['holes'][:2]))
  for f in sorted(os.listdir(f'{base}/new_{b}/shots')):
    if not f.endswith('.png') or f.endswith('.gap.png'): continue
    of=f'{base}/old_{b}/shots/{f}'
    if not os.path.exists(of): continue
    a=Image.open(of).convert('L').resize((480,270)); c=Image.open(f'{base}/new_{b}/shots/{f}').convert('L').resize((480,270))
    d=ImageChops.difference(a,c).point(lambda v:255 if v>30 else 0)
    frac=d.histogram()[255]/(480*270)
    diffs.append((frac,b,f))
print('holes old %d (%d px) new %d (%d px)'%tuple(tot))
print('worse:',len(worse))
for w in worse: print(' ',w)
diffs.sort(reverse=True)
print('shots changed >2%:',sum(1 for d in diffs if d[0]>0.02),'of',len(diffs))
for d in diffs[:25]: print('  %.3f %s %s'%d)
