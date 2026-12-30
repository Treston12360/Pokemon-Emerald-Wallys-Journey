#!/bin/bash
# who_draws.sh EXE RUN: every "QUADTRACE rva .." line of a test's log with the source lines that laid the face
# (Project QA Change 14). Run the test with WJPC_QUAD_TRACE="x_z" (cells from the map's corner, as whatis.py's "at"), or
# "x_z_ylo_yhi" for a height range in cells; WJPC_WALL_TRACE and WJPC_TRI_TRACE lines are read too.
EXE=$1; LOG=$2
BASE=$(llvm-readobj --file-headers "$EXE" | awk '/ImageBase/{print $2}')
grep -E "(QUAD|WALL|TRI)TRACE rva" "$LOG" | sort | uniq -c | while read -r n k r a rest; do
  printf '%s x %s %s\n' "$n" "$k" "$rest"
  llvm-symbolizer --obj="$EXE" --functions --inlines $(printf '0x%x' $((0x$a + BASE - 1))) | paste - - | sed 's#/home/[^ ]*/src/platform/voxel3d/##; s/^/      /' | grep -v '^ *$' | head -4
done
