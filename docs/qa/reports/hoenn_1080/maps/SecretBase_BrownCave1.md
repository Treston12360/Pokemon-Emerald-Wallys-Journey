# SecretBase_BrownCave1 (warp 25 1)
- **CONFIRMED hole** at stop 0 (player at tile 5,4): 2 spot(s), 2 pixels where nothing was drawn (sky/void shows through). Largest: 1px at (1392,590), 1px at (1383,559)
  (close-up on the test machine: `SecretBase_BrownCave1_00.hole0.jpg`)
  (close-up on the test machine: `SecretBase_BrownCave1_00.hole1.jpg`)
- SUSPECTED flat area with no texture detail at stop 0: 1728 px, box (1368,768)-(1416,816) in the picture
  (close-up on the test machine: `SecretBase_BrownCave1_00.sus0_flat.jpg`)
- CONFIRMED geometry (gap_hole, -): Gap test hole in SecretBase_BrownCave1_00 (1 px at [1392, 590, 1393, 591]). Nothing is drawn here in the mesh either: 4 of the 4 pixels in the box are empty (sky/clear colour), as the gap test found. It is bordered by 25_1.page0 (ground, cells 10,4 10,5, height 0). at tile 11.11, 4.93 (height 0.04)
- CONFIRMED geometry (gap_hole, -): Gap test hole in SecretBase_BrownCave1_00 (1 px at [1383, 559, 1384, 560]). Nothing is drawn here in the mesh either: 4 of the 4 pixels in the box are empty (sky/clear colour), as the gap test found. It is bordered by 25_1.page0 (ground, cells 10,4, height 0). at tile 11.11, 4.32 (height 0.04)
