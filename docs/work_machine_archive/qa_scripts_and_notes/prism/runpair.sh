#!/bin/bash
# runpair.sh TEST OLD_EXE NEW_EXE : Prism on, the old and the new build, one after another (spare prefix)
cd /home/claude/qa/prism
t=$1
CFG=/home/claude/qa/prism/b2d.cfg ./runm.sh $t $2 1; mv ${t}_p1 ${t}_old
CFG=/home/claude/qa/prism/b2d.cfg ./runm.sh $t $3 1; mv ${t}_p1 ${t}_new
