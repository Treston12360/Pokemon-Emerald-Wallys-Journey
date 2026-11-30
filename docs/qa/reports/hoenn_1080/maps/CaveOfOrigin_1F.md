# CaveOfOrigin_1F (warp 24 38)
- SUSPECTED flat area with no texture detail at stop 0: 4608 px, box (1680,576)-(1752,720) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 4032 px, box (1752,720)-(1800,840) in the picture
- SUSPECTED flat area with no texture detail at stop 0: 4032 px, box (1176,240)-(1344,264) in the picture
  (close-up on the test machine: `CaveOfOrigin_1F_00.sus0_flat.jpg`)
  (close-up on the test machine: `CaveOfOrigin_1F_00.sus1_flat.jpg`)
- SUSPECTED flat area with no texture detail at stop 1: 38016 px, box (480,960)-(1512,1032) in the picture
- SUSPECTED flat area with no texture detail at stop 1: 4032 px, box (1584,384)-(1656,504) in the picture
- SUSPECTED flat area with no texture detail at stop 1: 3456 px, box (1152,72)-(1296,96) in the picture
  (close-up on the test machine: `CaveOfOrigin_1F_01.sus0_flat.jpg`)
  (close-up on the test machine: `CaveOfOrigin_1F_01.sus1_flat.jpg`)
- CONFIRMED geometry (crack, page0): Map tile about 1, -1 (x, row; drawn at x 1.12, z 1.48, height 1.50). Gap of 0.0312 tiles between page0 and page0, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Through the gap one sees the other surface itself (it goes on behind the edge, 0.020 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void. 26 findings of this kind in a group here (x 0.4-22.6, z 1.5-1.5); this is the most visible one. at tile 1.12, 1.48 (height 1.50)
- CONFIRMED geometry (t_junction, page0): Map tile about 9, 21 (x, row; drawn at x 9.75, z 22.69, height 1.44). T-junction between page0 and page0 along 1.00 tiles (a corner on the middle of another edge: pixels may blink through now and then). Nothing is behind it within 3 tiles: the sky/clear colour shows through. 906 findings of this kind in a group here (x 0.2-22.8, z 0.9-24.0); this is the most visible one. at tile 9.75, 22.69 (height 1.44)
