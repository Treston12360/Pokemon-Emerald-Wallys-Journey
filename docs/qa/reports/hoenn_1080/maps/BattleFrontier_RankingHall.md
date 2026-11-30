# BattleFrontier_RankingHall (warp 26 40)
- **CONFIRMED hole** at stop 0 (player at tile 13,7): 1 spot(s), 1 pixels where nothing was drawn (sky/void shows through). Largest: 1px at (1369,432)
  (close-up on the test machine: `BattleFrontier_RankingHall_00.hole0.jpg`)
- SUSPECTED flat area with no texture detail at stop 0: 16128 px, box (528,384)-(864,432) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 10944 px, box (1008,528)-(1272,576) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 7488 px, box (1464,336)-(1776,360) in the picture
  (close-up on the test machine: `BattleFrontier_RankingHall_00.sus0_flat.jpg`)
  (close-up on the test machine: `BattleFrontier_RankingHall_00.sus1_flat.jpg`)
- **CONFIRMED hole** at stop 1 (player at tile 39,7): 1 spot(s), 1 pixels where nothing was drawn (sky/void shows through). Largest: 1px at (550,432)
  (close-up on the test machine: `BattleFrontier_RankingHall_01.hole0.jpg`)
- SUSPECTED flat area with no texture detail at stop 1: 16128 px, box (1056,384)-(1392,432) in the picture
- SUSPECTED flat area with no texture detail at stop 1: 10944 px, box (648,528)-(912,576) in the picture
- SUSPECTED flat area with no texture detail at stop 1: 7488 px, box (144,336)-(456,360) in the picture
  (close-up on the test machine: `BattleFrontier_RankingHall_01.sus0_flat.jpg`)
  (close-up on the test machine: `BattleFrontier_RankingHall_01.sus1_flat.jpg`)
- CONFIRMED geometry (gap_hole, 26_40.page0 / 26_40.page0): Gap test hole in BattleFrontier_RankingHall_00 (1 px at [1369, 432, 1370, 433]). Nothing is drawn here in the mesh either: 4 of the 4 pixels in the box are empty (sky/clear colour), as the gap test found. It is bordered by 26_40.page0 (ground, cells 20,4 21,3 21,4, height -0.07/0). The gap is inside map 26_40, between its ground and its ground: 26_40.page0 cell 21,3 (ground, triangle 277) and 26_40.page0 cell 20,4 (ground, triangle 300). Their nearest open edges are 0.102 tiles apart (52/512 tile; height difference 0.072), at [21.0, -0.072, 3.928] and [21.0, 0.0, 4.0] (home-map cells x, height, z); across the line of sight through the hole the opening is 0.419 tiles (6.7 texture pixels). at tile 21.00, 3.93 (height -0.07)
- CONFIRMED geometry (gap_hole, 26_40.page0 / 26_40.page0): Gap test hole in BattleFrontier_RankingHall_01 (1 px at [550, 432, 551, 433]). Nothing is drawn here in the mesh either: 4 of the 4 pixels in the box are empty (sky/clear colour), as the gap test found. It is bordered by 26_40.page0 (ground, cells 31,3 31,4 32,4, height -0.07/0). The gap is inside map 26_40, between its ground and its ground: 26_40.page0 cell 31,3 (ground, triangle 494) and 26_40.page0 cell 32,4 (ground, triangle 646). Their nearest open edges are 0.102 tiles apart (52/512 tile; height difference 0.072), at [32.0, -0.072, 3.928] and [32.0, 0.0, 4.0] (home-map cells x, height, z); across the line of sight through the hole the opening is 0.447 tiles (7.1 texture pixels). at tile 32.00, 3.93 (height -0.07)
