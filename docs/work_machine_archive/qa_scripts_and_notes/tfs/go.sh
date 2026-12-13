#!/bin/bash
cd /home/claude/qa/tfs; EXE=${EXE:-/home/claude/qa/sweep.exe}
lane() { p=$1; shift; for c in "$@"; do
  rm -rf out$c; QA_WINEPREFIX=$p QA_TIMEOUT=2400 timeout 2500 /home/claude/wj-qa/tools/qa/run3d.sh $EXE /home/claude/qa/tfs/out$c c$c.txt 1920x1080 WJPC_DUMP_BELT_TREES=trees.bin WJPC_BELT_BUDGET_MS=200 >/dev/null 2>&1
  python3 /home/claude/wj-qa/tools/qa/treefloor.py --shots out$c/shots > res$c.txt 2>&1
  rm -rf out$c/dump out$c/trees.bin out$c/belt.bin out$c/shots/*.trees out$c/shots/*.belt out$c/last.belt; done; }
lane /home/claude/wjwork/wpfx_adhoc 0 1 2 3 4 5
wait; touch ALLDONE
