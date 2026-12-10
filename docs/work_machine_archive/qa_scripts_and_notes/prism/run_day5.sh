#!/bin/bash
# run_day5.sh LANE_PREFIX SUFFIX EXE PDIR TEST... : go_b.sh one test at a time, keeping only shots b03 b13 b17
cd /home/claude/qa/prism
pfx=$1; suf=$2; exe=$3; pdir=$4; shift 4
for t in "$@"; do
  PDIR=$pdir ./go_b.sh $pfx $suf $exe $t
  o=${t}_$suf; find $o/shots -name 'b*.png' ! -name b03.png ! -name b13.png ! -name b17.png -delete 2>/dev/null
done
