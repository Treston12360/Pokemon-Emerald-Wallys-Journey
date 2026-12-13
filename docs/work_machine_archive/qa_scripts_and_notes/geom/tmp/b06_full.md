# Geometry check: /home/claude/qa/geom/tmp/b06/dump

Maps checked: 4 (41.1 s). CONFIRMED = proven by the numbers; SUSPECTED = needs a human look; INFO = counted, believed harmless. "Score" only estimates how visible a finding is.

## Per map

| map | name | triangles | out_of_bounds | degenerate | crack | t_junction | coplanar | seam_crack | seam_t_junction | seam_coplanar | seam_step | fill_poke | uv_slot | origin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0_31 | Route116 | 22786 | 0 / 0 / 1 | 0 / 0 / 2 | 13 / 0 / 0 | 2862 / 0 / 0 | 486 / 0 / 2 | - | 13 / 0 / 0 | - | 0 / 38 / 0 | 0 / 6 / 0 | 0 / 1 / 0 | 0 / 0 / 1 |
| 0_32 | Route117 | 14418 | - | - | 91 / 0 / 0 | 961 / 0 / 0 | 946 / 0 / 1 | 6 / 0 / 0 | 21 / 0 / 0 | - | - | 0 / 2 / 0 | - | 0 / 0 / 1 |
| 0_33 | Route118 | 19424 | - | 0 / 0 / 1 | 31 / 0 / 0 | 2051 / 0 / 0 | 173 / 0 / 2 | 1 / 0 / 0 | 10 / 0 / 0 | 5 / 0 / 1 | 0 / 82 / 0 | 0 / 10 / 0 | - | - |
| 0_34 | Route119 | 51151 | - | 0 / 0 / 1 | 259 / 0 / 0 | 4918 / 0 / 0 | 1518 / 0 / 2 | - | 15 / 0 / 0 | - | 0 / 33 / 0 | 0 / 13 / 0 | - | 0 / 0 / 1 |

(each cell: CONFIRMED / SUSPECTED / INFO)

Check names: out_of_bounds = corner outside the map; degenerate = zero-area triangle; crack = crack (gap between surfaces); t_junction = T-junction; coplanar = overlap in one plane (z-fight); seam_crack = crack across a map seam; seam_t_junction = T-junction across a map seam; seam_coplanar = overlap across a map seam; seam_step = height step at a map seam; fill_poke = hidden ground fill sticking out; uv_slot = picture spans two atlas tiles; origin = .origin vs map.json connection

## Map seams

| maps | border (world cells) | open edges left on the border (each map) | cracks | T-junctions | open steps | steps closed by a wall | largest open step | overlaps |
|---|---|---|---|---|---|---|---|---|
| MauvilleCity / Route117 | x=60 from 0 to 20 | 34 / 22 | 9 | 18 | 1 | 0 | 0.072 | 0 |
| MauvilleCity / Route118 | x=100 from 0 to 20 | 18 / 10 | 0 | 9 | 0 | 0 | 0.000 | 0 |
| RustboroCity / Route116 | x=-100 from -20 to 0 | 20 / 7 | 0 | 7 | 4 | 0 | 0.072 | 0 |
| Route119 / FortreeCity | x=180 from -140 to -120 | 6 / 12 | 0 | 6 | 0 | 0 | 0.000 | 0 |
| VerdanturfTown / Route116 | z=0 from -20 to 0 | 46 / 48 | 0 | 8 | 67 | 0 | 2.000 | 0 |
| VerdanturfTown / Route117 | x=0 from 0 to 20 | 31 / 13 | 0 | 11 | 4 | 0 | 0.072 | 0 |
| Route118 / Route119 | z=0 from 140 to 180 | 175 / 72 | 0 | 11 | 115 | 1 | 2.928 | 104 |
| Route118 / Route123 | x=180 from 0 to 20 | 97 / 11 | 1 | 10 | 0 | 16 | 0.000 | 0 |

"Open edges left on the border": ground edges on the shared line that do not meet the other map corner for corner. Most are explained by the other columns.

## Patterns (the same kind of finding repeated; INFO and T-junctions left out)

| # | check | between | size | places | of those seen from some usual camera angle | maps | example (map: x, y, z) |
|---|---|---|---|---|---|---|---|
| 1 | coplanar | ground / ground | same plane | 2219 | 79 | Route116, Route117, Route118, Route119 | Route119: 17.58, 8.00, 32.92 |
| 2 | crack | ground / models | 0.0098 | 65 | 65 | Route117 | Route117: 32.25, 0.00, 6.00 |
| 3 | crack | models / models | under 1/256 tile | 43 | 43 | Route116, Route117, Route118, Route119 | Route117: 53.87, 2.12, 5.68 |
| 4 | fill_poke | ground / ground | over 0.1 sq. tiles | 4 | 4 | Route118, Route119 | Route119: 29.18, 0.94, 92.35 |
| 5 | crack | ground / ground | 0.0312 | 201 | 70 | Route118, Route119 | Route118: 9.12, 3.00, 2.98 |
| 6 | fill_poke | ground / ground | 0.01-0.1 sq. tiles | 24 | 24 | Route116, Route117, Route118, Route119 | Route116: 95.05, 2.88, 3.00 |
| 7 | crack | ground / models | 0.0449 | 7 | 7 | Route117 | Route117: 1.50, 0.02, 13.98 |
| 8 | crack | ground / models | 0.0312 | 7 | 7 | Route117 | Route117: 9.00, 0.02, 7.88 |
| 9 | seam_crack | ground / models | 0.0312 | 7 | 7 | MauvilleCity, Route117 | Route117: 60.00, 0.02, 0.64 |
| 10 | crack | ground / models | 0.0293 | 2 | 2 | Route119 | Route119: 3.43, 6.00, 38.99 |
| 11 | crack | ground / tree layer | 0.0312 | 42 | 14 | Route118, Route119 | Route119: 18.12, 0.98, 85.00 |
| 12 | crack | ground / ground | 0.0410 | 10 | 1 | Route119 | Route119: 10.00, 0.95, 85.21 |
| 13 | fill_poke | ground / ground | under 0.01 sq. tiles | 3 | 3 | Route116, Route119 | Route116: 73.89, 0.94, 20.02 |
| 14 | seam_step | ground / ground | 0.707 | 15 | 3 | Route116, VerdanturfTown | Route116: 91.25, 2.00, 22.00 |
| 15 | seam_step | ground / ground | 0.605 | 20 | 3 | Route116, VerdanturfTown | Route116: 91.25, 1.93, 21.93 |
| 16 | crack | ground / ground | 0.0293 | 2 | 2 | Route118 | Route118: 20.62, 0.31, 0.30 |
| 17 | seam_step | ground / ground | 0.102 | 16 | 6 | Route116, Route118, Route119 | Route116: 89.50, 1.93, 21.93 |
| 18 | seam_crack | ground / tree layer | 0.0312 | 1 | 1 | Route118 | Route118: 80.00, -0.02, 5.50 |
| 19 | crack | ground / ground | 0.0430 | 1 | 1 | Route118 | Route118: 70.00, 0.13, 8.24 |
| 20 | seam_crack | models / tree layer | 0.0312 | 1 | 1 | MauvilleCity | MauvilleCity: 0.00, 0.02, 15.02 |
| 21 | seam_step | ground / tree layer | 0.072 | 6 | 5 | MauvilleCity, RustboroCity, VerdanturfTown | RustboroCity: 40.00, -0.07, 17.18 |
| 22 | seam_step | ground / ground | 0.530 | 3 | 1 | Route116, Route119 | Route119: 2.62, 2.62, 142.62 |
| 23 | coplanar | models / models | same plane | 904 | 0 | Route117 | Route117: 14.80, 0.32, 3.81 |
| 24 | seam_step | ground / ground | 0.177 | 3 | 1 | Route116, Route119 | Route119: 2.88, 2.88, 142.88 |
| 25 | seam_step | ground / ground | 0.510 | 2 | 1 | Route118, Route119 | Route118: 61.62, 0.00, 0.00 |
| 26 | seam_step | ground / ground | 0.456 | 1 | 1 | Route119 | Route119: 2.25, 2.25, 142.25 |
| 27 | seam_crack | models / models | 0.0215 | 1 | 1 | MauvilleCity | MauvilleCity: 0.00, 0.02, 6.02 |
| 28 | seam_step | ground / ground | 0.306 | 2 | 1 | Route118, Route119 | Route118: 61.38, 0.00, 0.00 |
| 29 | crack | ground / ground | 0.0098 | 14 | 0 | Route116, Route119 | Route119: 9.00, 7.93, 13.68 |
| 30 | seam_coplanar | ground / ground | same plane | 5 | 0 | Route118 | Route118: 42.00, 0.87, 0.87 |

## Top findings (most visible first; INFO and T-junctions left out; one line per group)

Findings of the same kind close together (within 1.6 tiles of each other, chained) are listed once, with the size of the group. x/z are the map's own cells (x east, z south; on ground drawn with depth, z is pushed south by the height y), y is the height in tiles. "visible" is the share of 5 usual camera angles from which nothing solid hides the spot.

1. **SUSPECTED** `fill_poke` Route119 page0, triangle 23678 - at x 29.18, y 0.94, z 92.35 - 0.109 sq. tiles seen, up to 0.438 above the ground under it - visible 0.86 - score 68 (a group of 4 like it from x 29.2 to 30.0, z 92.0 to 92.3)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.109 sq. tiles of it is seen from the camera and has other ground up to 0.438 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
2. **CONFIRMED** `crack` Route119 models, triangle 36 - at x 3.43, y 6.00, z 38.99 - 0.0293 gap x 0.65 long - visible 1.0 - score 50  
   Gap of 0.0293 tiles between models and page0, along 0.65 tiles: the two surfaces meet but their edges are not joined, so a line of background 5.9 px wide at 4K (3.0 at 1080p) at normal zoom. A tree card stands in front from 1 angle(s) (see-through in places). Behind the gap, 0.11 tiles further from the camera, is other page0 geometry (Route119), so the line shows that surface rather than the sky/void.
3. **CONFIRMED** `crack` Route117 page0, triangle 4222 - at x 1.50, y 0.02, z 13.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
4. **CONFIRMED** `crack` Route117 page0, triangle 4224 - at x 6.50, y 0.02, z 13.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
5. **CONFIRMED** `crack` Route117 page0, triangle 6668 - at x 8.50, y 0.02, z 17.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 2 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
6. **CONFIRMED** `crack` Route117 page0, triangle 6686 - at x 11.50, y 0.02, z 17.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49 (a group of 4 like it from x 11.5 to 14.5, z 18.0 to 18.0)  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
7. **CONFIRMED** `crack` Route117 page0, triangle 709 - at x 9.00, y 0.02, z 7.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between page0 and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
8. **CONFIRMED** `crack` Route117 page0, triangle 4165 - at x 2.00, y 0.02, z 13.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between page0 and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
9. **CONFIRMED** `crack` Route117 page0, triangle 4505 - at x 11.00, y 0.02, z 13.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between page0 and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. A tree card stands in front from 3 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
10. **CONFIRMED** `crack` Route117 page0, triangle 2192 - at x 32.25, y 0.00, z 6.00 - 0.0098 gap x 1.00 long - visible 1.0 - score 49 (a group of 22 like it from x 31.2 to 46.2, z 5.0 to 6.0)  
   Gap of 0.0098 tiles between page0 and models, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Behind the gap, 0.01 tiles further from the camera, is other page0 geometry (Route117), so the line shows that surface rather than the sky/void.
11. **CONFIRMED** `crack` Route117 page0, triangle 571 - at x 8.00, y 0.00, z 5.25 - 0.0098 gap x 1.00 long - visible 1.0 - score 49 (a group of 3 like it from x 8.0 to 8.2, z 5.2 to 7.0)  
   Gap of 0.0098 tiles between page0 and models, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Behind the gap, 0.01 tiles further from the camera, is other page0 geometry (Route117), so the line shows that surface rather than the sky/void.
12. **CONFIRMED** `crack` Route117 page0, triangle 4661 - at x 9.00, y 0.00, z 15.75 - 0.0098 gap x 1.00 long - visible 1.0 - score 49 (a group of 10 like it from x 9.0 to 16.0, z 15.2 to 17.0)  
   Gap of 0.0098 tiles between page0 and models, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. A tree card stands in front from 1 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other page0 geometry (Route117), so the line shows that surface rather than the sky/void.
13. **CONFIRMED** `crack` Route117 models, triangle 2542 - at x 53.87, y 2.12, z 5.68 - 0.0017 gap x 0.79 long - visible 1.0 - score 47  
   Gap of 0.0017 tiles between models and models, along 0.79 tiles: the two surfaces meet but their edges are not joined, so thinner than a pixel at 4K: shows as sparkles that come and go. Nothing is behind it within 3 tiles: the sky/clear colour shows through.
14. **CONFIRMED** `crack` Route117 models, triangle 2538 - at x 50.13, y 2.12, z 5.68 - 0.0017 gap x 0.79 long - visible 1.0 - score 47  
   Gap of 0.0017 tiles between models and models, along 0.79 tiles: the two surfaces meet but their edges are not joined, so thinner than a pixel at 4K: shows as sparkles that come and go. Nothing is behind it within 3 tiles: the sky/clear colour shows through.
15. **CONFIRMED** `crack` Route119 models, triangle 470 - at x 35.87, y 2.12, z 109.68 - 0.0017 gap x 0.79 long - visible 1.0 - score 47  
   Gap of 0.0017 tiles between models and models, along 0.79 tiles: the two surfaces meet but their edges are not joined, so thinner than a pixel at 4K: shows as sparkles that come and go. Nothing is behind it within 3 tiles: the sky/clear colour shows through.
16. **CONFIRMED** `crack` Route119 models, triangle 466 - at x 32.13, y 2.12, z 109.68 - 0.0017 gap x 0.79 long - visible 1.0 - score 47  
   Gap of 0.0017 tiles between models and models, along 0.79 tiles: the two surfaces meet but their edges are not joined, so thinner than a pixel at 4K: shows as sparkles that come and go. Nothing is behind it within 3 tiles: the sky/clear colour shows through.
17. **CONFIRMED** `coplanar` Route119 page0, triangle 6153 - at x 17.58, y 8.00, z 32.92 - 0.031 sq. tiles, same plane - visible 1.0 - score 45 (a group of 32 like it from x 17.1 to 17.9, z 32.1 to 32.9)  
   Two triangles in exactly the same plane overlap by 0.031 sq. tiles (page0 and page0) with different pictures: z-fighting - the two pictures flicker through each other as the camera moves.
18. **CONFIRMED** `crack` Route118 models, triangle 300 - at x 3.82, y 2.39, z 17.47 - 0.0012 gap x 0.89 long - visible 1.0 - score 44  
   Gap of 0.0012 tiles between models and models, along 0.89 tiles: the two surfaces meet but their edges are not joined, so thinner than a pixel at 4K: shows as sparkles that come and go. Nothing is behind it within 3 tiles: the sky/clear colour shows through.
19. **CONFIRMED** `seam_crack` Route117 page0, triangle 3610 - at x 60.00, y 0.02, z 0.64 - 0.0312 gap x 1.72 long - visible 0.8 - score 42 (a group of 5 like it from x 60.0 to 60.0, z 0.6 to 4.0)  
   Gap of 0.0312 tiles between Route117 (page0) and MauvilleCity (models), along 1.72 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Covered from 1 of 5 usual camera angles. Behind the gap, 0.01 tiles further from the camera, is other models geometry (MauvilleCity), so the line shows that surface rather than the sky/void.
20. **CONFIRMED** `crack` Route117 page0, triangle 425 - at x 15.00, y 0.02, z 3.75 - 0.0312 gap x 1.44 long - visible 0.8 - score 42  
   Gap of 0.0312 tiles between page0 and models, along 1.44 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Covered from 1 of 5 usual camera angles. Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
21. **CONFIRMED** `crack` Route117 page0, triangle 6889 - at x 17.00, y 0.02, z 17.50 - 0.0312 gap x 1.94 long - visible 0.8 - score 42  
   Gap of 0.0312 tiles between page0 and models, along 1.94 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Covered from 1 of 5 usual camera angles. A tree card stands in front from 4 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
22. **SUSPECTED** `fill_poke` Route118 page0, triangle 660 - at x 8.60, y 0.88, z 0.84 - 0.213 sq. tiles seen, up to 0.875 above the ground under it - visible 0.33 - score 42 (a group of 4 like it from x 7.9 to 9.0, z 0.8 to 2.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.213 sq. tiles of it is seen from the camera and has other ground up to 0.875 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
23. **SUSPECTED** `fill_poke` Route118 page0, triangle 672 - at x 11.64, y 0.87, z 0.86 - 0.230 sq. tiles seen, up to 0.867 above the ground under it - visible 0.33 - score 42 (a group of 3 like it from x 10.9 to 11.6, z 0.9 to 2.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.230 sq. tiles of it is seen from the camera and has other ground up to 0.867 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
24. **SUSPECTED** `fill_poke` Route116 page0, triangle 5626 - at x 95.05, y 2.88, z 3.00 - 0.080 sq. tiles seen, up to 0.947 above the ground under it - visible 0.33 - score 40  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.080 sq. tiles of it is seen from the camera and has other ground up to 0.947 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
25. **SUSPECTED** `fill_poke` Route119 page0, triangle 31345 - at x 12.05, y 0.88, z 138.00 - 0.080 sq. tiles seen, up to 0.906 above the ground under it - visible 0.33 - score 40  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.080 sq. tiles of it is seen from the camera and has other ground up to 0.906 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
26. **CONFIRMED** `crack` Route117 models, triangle 1704 - at x 32.00, y 0.00, z 1.12 - 0.0098 gap x 0.50 long - visible 1.0 - score 39 (a group of 2 like it from x 32.0 to 32.0, z 1.1 to 1.6)  
   Gap of 0.0098 tiles between models and page0, along 0.50 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Behind the gap, 0.01 tiles further from the camera, is other page0 geometry (Route117), so the line shows that surface rather than the sky/void.
27. **SUSPECTED** `fill_poke` Route116 page0, triangle 1595 - at x 42.93, y 0.87, z 1.02 - 0.069 sq. tiles seen, up to 0.939 above the ground under it - visible 0.33 - score 38 (a group of 2 like it from x 42.9 to 43.0, z 0.8 to 1.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.069 sq. tiles of it is seen from the camera and has other ground up to 0.939 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
28. **SUSPECTED** `fill_poke` Route117 page0, triangle 1445 - at x 33.93, y 0.88, z 1.02 - 0.069 sq. tiles seen, up to 0.947 above the ground under it - visible 0.33 - score 38 (a group of 2 like it from x 33.9 to 34.7, z 0.8 to 1.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.069 sq. tiles of it is seen from the camera and has other ground up to 0.947 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
29. **SUSPECTED** `fill_poke` Route118 page0, triangle 3589 - at x 40.93, y 0.87, z 0.99 - 0.063 sq. tiles seen, up to 0.867 above the ground under it - visible 0.33 - score 36 (a group of 2 like it from x 40.9 to 41.0, z 0.8 to 1.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.063 sq. tiles of it is seen from the camera and has other ground up to 0.867 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
30. **CONFIRMED** `seam_crack` Route117 page0, triangle 3804 - at x 60.00, y 0.02, z 6.02 - 0.0312 gap x 1.75 long - visible 0.6 - score 35  
   Gap of 0.0312 tiles between Route117 (page0) and MauvilleCity (models), along 1.75 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Covered from 2 of 5 usual camera angles. Behind the gap, 0.01 tiles further from the camera, is other models geometry (MauvilleCity), so the line shows that surface rather than the sky/void.
31. **SUSPECTED** `fill_poke` Route119 page0, triangle 7956 - at x 5.85, y 5.94, z 44.07 - 0.057 sq. tiles seen, up to 0.010 above the ground under it - visible 0.33 - score 35  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.057 sq. tiles of it is seen from the camera and has other ground up to 0.010 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
32. **SUSPECTED** `fill_poke` Route119 page0, triangle 20059 - at x 20.09, y 0.87, z 85.27 - 0.057 sq. tiles seen, up to 0.016 above the ground under it - visible 0.33 - score 35  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.057 sq. tiles of it is seen from the camera and has other ground up to 0.016 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
33. **SUSPECTED** `fill_poke` Route119 page0, triangle 20932 - at x 24.89, y 0.87, z 85.29 - 0.057 sq. tiles seen, up to 0.035 above the ground under it - visible 0.33 - score 35  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.057 sq. tiles of it is seen from the camera and has other ground up to 0.035 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
34. **CONFIRMED** `crack` Route118 page0, triangle 666 - at x 9.12, y 3.00, z 2.98 - 0.0312 gap x 1.00 long - visible 1.0 - score 33 (a group of 2 like it from x 9.1 to 10.1, z 3.0 to 3.0)  
   Gap of 0.0312 tiles between page0 and page0, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Through the gap one sees the other surface itself (it goes on behind the edge, 0.020 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void.
35. **CONFIRMED** `crack` Route118 page0, triangle 3594 - at x 42.12, y 3.00, z 2.98 - 0.0312 gap x 1.00 long - visible 1.0 - score 33  
   Gap of 0.0312 tiles between page0 and page0, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Through the gap one sees the other surface itself (it goes on behind the edge, 0.020 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void.
36. **CONFIRMED** `crack` Route117 page0, triangle 580 - at x 14.00, y 0.00, z 5.25 - 0.0098 gap x 1.00 long - visible 1.0 - score 32 (a group of 3 like it from x 13.2 to 14.0, z 5.2 to 7.0)  
   Gap of 0.0098 tiles between page0 and models, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. A tree card stands in front from 1 angle(s) (see-through in places). Through the gap one sees the other surface itself (it goes on behind the edge, 0.008 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void.
37. **SUSPECTED** `fill_poke` Route118 page0, triangle 3593 - at x 41.93, y 1.88, z 2.06 - 0.046 sq. tiles seen, up to 0.947 above the ground under it - visible 0.33 - score 32  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.046 sq. tiles of it is seen from the camera and has other ground up to 0.947 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
38. **CONFIRMED** `crack` Route116 models, triangle 242 - at x 36.16, y 2.16, z 8.57 - 0.0011 gap x 0.64 long - visible 1.0 - score 30 (a group of 3 like it from x 36.0 to 36.2, z 8.6 to 9.1)  
   Gap of 0.0011 tiles between models and models, along 0.64 tiles: the two surfaces meet but their edges are not joined, so thinner than a pixel at 4K: shows as sparkles that come and go. Nothing is behind it within 3 tiles: the sky/clear colour shows through.
39. **CONFIRMED** `crack` Route116 models, triangle 246 - at x 40.84, y 2.16, z 6.43 - 0.0011 gap x 0.64 long - visible 1.0 - score 30 (a group of 3 like it from x 40.8 to 41.0, z 5.9 to 6.4)  
   Gap of 0.0011 tiles between models and models, along 0.64 tiles: the two surfaces meet but their edges are not joined, so thinner than a pixel at 4K: shows as sparkles that come and go. Nothing is behind it within 3 tiles: the sky/clear colour shows through.
40. **CONFIRMED** `crack` Route116 models, triangle 243 - at x 36.16, y 2.16, z 6.43 - 0.0011 gap x 0.64 long - visible 1.0 - score 30 (a group of 3 like it from x 36.0 to 36.2, z 5.9 to 6.4)  
   Gap of 0.0011 tiles between models and models, along 0.64 tiles: the two surfaces meet but their edges are not joined, so thinner than a pixel at 4K: shows as sparkles that come and go. Nothing is behind it within 3 tiles: the sky/clear colour shows through.

## T-junctions (listed apart: many, each a small risk)

A T-junction is a corner of one surface sitting on the middle of another surface's edge. There is no gap in the numbers, but the GPU rounds the long edge and the two short ones differently, so a pixel of whatever is behind can blink through now and then (most noticeable where the sky or the black void is behind). They come mostly from ground drawn in big squares next to ground drawn in small ones.

| map | T-junctions | seen from at least one usual camera angle | of those: nothing behind (sky/void shows) |
|---|---|---|---|
| MauvilleCity | 7 | 7 | 5 |
| Route116 | 2875 | 2128 | 291 |
| Route117 | 982 | 577 | 119 |
| Route118 | 2061 | 1492 | 115 |
| Route119 | 4933 | 3777 | 913 |
| Route123 | 10 | 9 | 7 |
| VerdanturfTown | 4 | 3 | 0 |

Longest fully visible ones with nothing behind:

- Route119 models triangle 97 at x 4.62, y 9.19, z 35.50, 5.00 tiles long (with 0_34 models triangle 64)
- Route116 page0 triangle 1588 at x 41.38, y 0.38, z 0.38, 1.73 tiles long (with 0_31 page0 triangle 1554)
- Route116 page0 triangle 6174 at x 96.12, y 2.88, z 2.88, 1.73 tiles long (with 0_31 page0 triangle 6134)
- Route116 page0 triangle 4776 at x 83.12, y 4.12, z 4.12, 1.30 tiles long (with 0_31 page0 triangle 4762)
- Route116 page0 triangle 4772 at x 81.38, y 4.62, z 4.62, 1.30 tiles long (with 0_31 page0 triangle 4748)

## Totals over all checked maps

| check | CONFIRMED | SUSPECTED | INFO | of those hidden from the camera |
|---|---|---|---|---|
| coplanar (overlap in one plane (z-fight)) | 3123 | 0 | 7 | 3044 |
| crack (crack (gap between surfaces)) | 394 | 0 | 0 | 182 |
| degenerate (zero-area triangle) | 0 | 0 | 4 | 0 |
| fill_poke (hidden ground fill sticking out) | 0 | 31 | 0 | 0 |
| origin (.origin vs map.json connection) | 0 | 0 | 7 | 0 |
| out_of_bounds (corner outside the map) | 0 | 0 | 1 | 0 |
| seam_coplanar (overlap across a map seam) | 5 | 0 | 1 | 5 |
| seam_crack (crack across a map seam) | 10 | 0 | 0 | 0 |
| seam_step (height step at a map seam) | 0 | 191 | 0 | 168 |
| seam_t_junction (T-junction across a map seam) | 80 | 0 | 0 | 20 |
| t_junction (T-junction) | 10792 | 0 | 0 | 2859 |
| uv_slot (picture spans two atlas tiles) | 0 | 1 | 0 | 0 |
