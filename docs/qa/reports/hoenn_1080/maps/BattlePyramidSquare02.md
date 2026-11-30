# BattlePyramidSquare02 (warp 25 45)
- **CONFIRMED hole** at stop 0 (player at tile 4,4): 2 spot(s), 4 pixels where nothing was drawn (sky/void shows through). Largest: 2px at (797,339), 2px at (789,344)
  (close-up on the test machine: `BattlePyramidSquare02_00.hole0.jpg`)
  (close-up on the test machine: `BattlePyramidSquare02_00.hole1.jpg`)
- SUSPECTED flat area with no texture detail at stop 0: 9792 px, box (576,504)-(672,744) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 3456 px, box (1200,720)-(1272,768) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 3456 px, box (1104,720)-(1176,768) in the picture
  (close-up on the test machine: `BattlePyramidSquare02_00.sus0_flat.jpg`)
  (close-up on the test machine: `BattlePyramidSquare02_00.sus1_flat.jpg`)
- CONFIRMED geometry (gap_hole, -): Gap test hole in BattlePyramidSquare02_00 (2 px at [797, 339, 798, 341]). Nothing is drawn here in the mesh either: 6 of the 6 pixels in the box are empty (sky/clear colour), as the gap test found. at tile 0.00, 0.00 (height 0.00)
- CONFIRMED geometry (gap_hole, -): Gap test hole in BattlePyramidSquare02_00 (2 px at [789, 344, 790, 346]). Nothing is drawn here in the mesh either: 6 of the 6 pixels in the box are empty (sky/clear colour), as the gap test found. at tile 0.00, 0.00 (height 0.00)
