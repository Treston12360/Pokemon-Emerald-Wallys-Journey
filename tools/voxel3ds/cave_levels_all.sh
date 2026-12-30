#!/bin/bash
# The caves whose heights are worked out from their own drawing (cave_levels.py), run again on RELIEF.bin (default: the
# game's). For after relief.bin was made anew: hand edits of these maps' cells are lost, the drawing decides.
cd "$(dirname "$0")/../.." && R=${1:-pc_data/voxel/relief.bin}
for m in VictoryRoad_1F VictoryRoad_B1F VictoryRoad_B2F ShoalCave_LowTideEntranceRoom ShoalCave_LowTideInnerRoom \
 ShoalCave_LowTideStairsRoom ShoalCave_LowTideLowerRoom ShoalCave_HighTideEntranceRoom ShoalCave_HighTideInnerRoom \
 ShoalCave_LowTideIceRoom ArtisanCave_B1F ArtisanCave_1F GraniteCave_1F GraniteCave_B1F GraniteCave_B2F GraniteCave_StevensRoom \
 MagmaHideout_1F MagmaHideout_2F_1R MagmaHideout_2F_2R MagmaHideout_2F_3R MagmaHideout_3F_1R MagmaHideout_3F_2R MagmaHideout_3F_3R MagmaHideout_4F; do
  python3 tools/voxel3ds/cave_levels.py "$R" $m --out "$R" | tail -1 | sed "s/^/$m: /" || exit 1
done
python3 tools/voxel3ds/magma_ridge_relief.py "$R"   # (4F: the drawing contradicts itself east of the lava)
