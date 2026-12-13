#!/bin/bash
cd /home/claude/qa/angles
for a in 1 2; do for h in 0 1; do o=a${a}_h$h; [ -e $o/finished ] && continue; rm -rf $o
  QA_CFG=/home/claude/qa/cam$a.cfg QA_WINEPREFIX=/home/claude/wjwork/wpfx_adhoc QA_TIMEOUT=3000 timeout 3100 /home/claude/wj-qa/tools/qa/run3d.sh /home/claude/qa/verify2/new1211.exe /home/claude/qa/angles/$o /home/claude/qa/angles$h.txt 1920x1080 >/dev/null 2>&1
  rm -rf $o/dump $o/belt.bin $o/last.belt $o/shots/*.belt $o/shots/*.mvp*
  python3 /home/claude/wj-qa/tools/qa/gapcheck.py $o/shots $o/gaps.json > $o/gap.txt 2>&1
  python3 - $o <<'P'
import json,sys,os
o=sys.argv[1]; g=json.load(open(o+'/gaps.json'))
for k,v in g.items():
  if v['hole_count']==0:
    for f in (f'{o}/shots/{k}.png', f'{o}/shots/{k}.gap.png'):
      if os.path.exists(f): os.remove(f)
P
  touch $o/finished; done; done
touch ALLDONE
