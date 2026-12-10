#!/bin/bash
# wait up to 570 s for a new finished batch, then run post checks and summarise new holes
R=/home/claude/qa/res1080
before=$(ls -d $R/batch*/finished 2>/dev/null | wc -l)
start=$(date +%s)
while [ $(( $(date +%s) - start )) -lt 570 ]; do
  now=$(ls -d $R/batch*/finished 2>/dev/null | wc -l); [ "$now" -gt "$before" ] && break; sleep 15; done
/home/claude/wj-qa/tools/qa/post_all.sh $R > /dev/null 2>&1
date +%T; tail -2 $R/progress.log | grep -v start
for b in $R/batch*/; do
  [ -e $b/post.done ] || continue; [ -e $b/seen ] && continue; touch $b/seen
  python3 - $b <<'PY'
import json,sys,os
b=sys.argv[1]; g=json.load(open(b+'gaps.json'))
t=json.load(open(b+'holes_traced.json')) if os.path.exists(b+'holes_traced.json') else {}
p=json.load(open(b+'pictures.json')) if os.path.exists(b+'pictures.json') else {}
for k,v in sorted(g.items()):
    big=[e for e in v.get('edge_areas',[]) if 200<=e[0]<60000]
    if v.get('hole_count') or big:
        near=[(r['hole'][0],[n[:3] for n in r['near'][:2]]) for r in t.get(k,[])]
        print(os.path.basename(b[:-1]),k,'holes',v['hole_count'],v['hole_px'],'edge',[e[0] for e in big][:2],near[:3])
s=[k for k,v in p.items() if v.get('blown') or v.get('black') or v.get('flat_areas')]
if s: print(os.path.basename(b[:-1]),'picture suspicions:',' '.join(s))
PY
done
grep -h "timed out" $R/batch*/out.log | wc -l
