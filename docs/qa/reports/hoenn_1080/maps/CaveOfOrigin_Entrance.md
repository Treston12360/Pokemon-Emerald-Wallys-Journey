# CaveOfOrigin_Entrance (warp 24 37)
- SUSPECTED flat area with no texture detail at stop 0: 9792 px, box (1536,504)-(1632,816) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 9792 px, box (792,240)-(1200,264) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 2304 px, box (1632,816)-(1656,912) in the picture
  (close-up on the test machine: `CaveOfOrigin_Entrance_00.sus0_flat.jpg`)
  (close-up on the test machine: `CaveOfOrigin_Entrance_00.sus1_flat.jpg`)
- SUSPECTED flat area with no texture detail at stop 1: 16128 px, box (648,960)-(1320,984) in the picture
- SUSPECTED flat area with no texture detail at stop 1: 5760 px, box (1464,312)-(1536,504) in the picture
- SUSPECTED flat area with no texture detail at stop 1: 2304 px, box (1536,504)-(1560,600) in the picture
  (close-up on the test machine: `CaveOfOrigin_Entrance_01.sus0_flat.jpg`)
  (close-up on the test machine: `CaveOfOrigin_Entrance_01.sus1_flat.jpg`)
- CONFIRMED geometry (crack, page0): Map tile about 1, -1 (x, row; drawn at x 1.12, z 1.48, height 1.50). Gap of 0.0312 tiles between page0 and page0, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Through the gap one sees the other surface itself (it goes on behind the edge, 0.020 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void. 21 findings of this kind in a group here (x 0.4-18.6, z 1.5-1.5); this is the most visible one. at tile 1.12, 1.48 (height 1.50)
- CONFIRMED geometry (t_junction, page0): Map tile about 7, 5 (x, row; drawn at x 7.75, z 6.00, height 1.00). T-junction between page0 and page0 along 1.00 tiles (a corner on the middle of another edge: pixels may blink through now and then). Behind the gap, 1.67 tiles further from the camera, is other page0 geometry (CaveOfOrigin_Entrance), so the line shows that surface rather than the sky/void. 708 findings of this kind in a group here (x 0.5-18.5, z 0.9-25.2); this is the most visible one. at tile 7.75, 6.00 (height 1.00)
