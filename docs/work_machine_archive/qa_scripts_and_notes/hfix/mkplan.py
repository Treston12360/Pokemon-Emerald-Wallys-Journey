import sys, glob, re
# mkplan.py OUT MAP... : one plain _game.png shot per map, warps taken from the 2D/3D plan
blocks={}
for f in sorted(glob.glob('/home/claude/qa/plan_2d3d/batch*.txt')):
    L=open(f).read().split('\n')
    for i,l in enumerate(L):
        m=re.match(r'winshot shots/(.+)_game\.png',l)
        if m:
            w=[x for x in L[max(0,i-8):i] if x.startswith('warp')][-1]
            blocks.setdefault(m.group(1),w)
out=[]
for m in sys.argv[2:]:
    w=blocks[m]
    out+=[w,"waitfor free 1500","wait 240","qastill 1","fxkey 5","wait 20","winshot shots/%s_game.png"%m,"wait 30","fxkey 5","qastill 0","wait 10"]
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
