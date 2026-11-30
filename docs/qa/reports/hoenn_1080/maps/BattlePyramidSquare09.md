# BattlePyramidSquare09 (warp 25 52)
- **CONFIRMED hole** at stop 0 (player at tile 4,4): 1 spot(s), 1 pixels where nothing was drawn (sky/void shows through). Largest: 1px at (1098,321)
  (close-up on the test machine: `BattlePyramidSquare09_00.hole0.jpg`)
- SUSPECTED flat area with no texture detail at stop 0: 9216 px, box (840,600)-(984,744) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 8064 px, box (1104,552)-(1224,696) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 7488 px, box (576,552)-(744,696) in the picture
  (close-up on the test machine: `BattlePyramidSquare09_00.sus0_flat.jpg`)
  (close-up on the test machine: `BattlePyramidSquare09_00.sus1_flat.jpg`)
- CONFIRMED geometry (gap_hole, -): Gap test hole in BattlePyramidSquare09_00 (1 px at [1098, 321, 1099, 322]). Nothing is drawn here in the mesh either: 4 of the 4 pixels in the box are empty (sky/clear colour), as the gap test found. at tile 0.00, 0.00 (height 0.00)
