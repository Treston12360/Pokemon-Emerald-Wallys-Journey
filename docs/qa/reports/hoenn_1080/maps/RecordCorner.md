# RecordCorner (warp 25 26)
- **CONFIRMED hole** at stop 0 (player at tile 10,3): 3 spot(s), 8 pixels where nothing was drawn (sky/void shows through). Largest: 3px at (1370,486), 3px at (1368,496), 2px at (1369,491)
  (close-up on the test machine: `RecordCorner_00.hole0.jpg`)
  (close-up on the test machine: `RecordCorner_00.hole1.jpg`)
  (close-up on the test machine: `RecordCorner_00.hole2.jpg`)
- SUSPECTED flat area with no texture detail at stop 0: 9792 px, box (1272,552)-(1368,840) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 8640 px, box (480,552)-(576,816) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 2880 px, box (1416,816)-(1464,888) in the picture
  (close-up on the test machine: `RecordCorner_00.sus0_flat.jpg`)
  (close-up on the test machine: `RecordCorner_00.sus1_flat.jpg`)
- CONFIRMED geometry (gap_hole, -): Gap test hole in RecordCorner_00 (3 px at [1370, 486, 1371, 489]). Nothing is drawn here in the mesh either: 8 of the 8 pixels in the box are empty (sky/clear colour), as the gap test found. It is bordered by 25_26.models (model, cells 12,2, height 0.62). at tile 17.14, 2.04 (height 0.12)
- CONFIRMED geometry (gap_hole, -): Gap test hole in RecordCorner_00 (3 px at [1368, 496, 1369, 499]). Nothing is drawn here in the mesh either: 8 of the 8 pixels in the box are empty (sky/clear colour), as the gap test found. It is bordered by 25_26.models (model, cells 12,2 16,2, height 0.03/0.62). at tile 17.11, 2.04 (height 0.07)
- CONFIRMED geometry (gap_hole, -): Gap test hole in RecordCorner_00 (2 px at [1369, 491, 1370, 493]). Nothing is drawn here in the mesh either: 6 of the 6 pixels in the box are empty (sky/clear colour), as the gap test found. It is bordered by 25_26.models (model, cells 12,2 16,2, height 0.03/0.62). at tile 17.12, 2.05 (height 0.08)
- CONFIRMED geometry (t_junction, models): Map tile about 13, 4 (x, row; drawn at x 13.00, z 4.94, height 0.44). T-junction between models and models along 0.94 tiles (a corner on the middle of another edge: pixels may blink through now and then). Behind the gap, 0.63 tiles further from the camera, is other models geometry (RecordCorner), so the line shows that surface rather than the sky/void. 142 findings of this kind in a group here (x 7.0-13.0, z 4.2-7.0); this is the most visible one. at tile 13.00, 4.94 (height 0.44)
