# Geometry check: /home/claude/qa/run1/dump

Maps checked: 11 (166.7 s). CONFIRMED = proven by the numbers; SUSPECTED = needs a human look; INFO = counted, believed harmless. "Score" only estimates how visible a finding is.

## Per map

| map | name | triangles | out_of_bounds | degenerate | sliver | crack | t_junction | coplanar | seam_crack | seam_t_junction | seam_coplanar | seam_step | fill_poke | uv_slot | uv_stretch | origin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0_12 | LavaridgeTown | 8860 | 0 / 0 / 1 | 0 / 0 / 1 | - | 88 / 0 / 0 | 729 / 0 / 0 | 241 / 0 / 1 | - | 4 / 0 / 0 | 0 / 0 / 1 | - | 0 / 4 / 0 | - | - | - |
| 0_13 | FallarborTown | 8240 | - | 0 / 0 / 1 | 0 / 0 / 1 | 69 / 0 / 0 | 582 / 0 / 0 | 62 / 0 / 2 | - | 8 / 0 / 0 | - | 0 / 2 / 0 | - | - | - | - |
| 0_2 | MauvilleCity | 17030 | - | 0 / 0 / 1 | - | 165 / 0 / 0 | 953 / 0 / 0 | 45 / 0 / 1 | 5 / 0 / 0 | 25 / 0 / 0 | 0 / 0 / 1 | 0 / 17 / 0 | - | - | - | - |
| 0_25 | Route110 | 47278 | - | 0 / 0 / 2 | - | 438 / 0 / 0 | 3771 / 0 / 0 | 1733 / 0 / 2 | - | 16 / 0 / 0 | - | - | - | - | - | 0 / 0 / 1 |
| 0_26 | Route111 | 73876 | - | 0 / 0 / 2 | - | 193 / 0 / 0 | 7719 / 0 / 0 | 2954 / 0 / 1 | 1 / 0 / 0 | 10 / 0 / 0 | 21 / 0 / 2 | 0 / 26 / 0 | 0 / 21 / 0 | - | - | - |
| 0_27 | Route112 | 38047 | 0 / 16 / 1 | 0 / 0 / 2 | - | 448 / 0 / 0 | 3478 / 0 / 0 | 1708 / 0 / 2 | - | 10 / 0 / 0 | - | 0 / 17 / 0 | 0 / 47 / 0 | - | 0 / 20 / 0 | - |
| 0_28 | Route113 | 27249 | - | 0 / 0 / 1 | - | 37 / 0 / 0 | 2176 / 0 / 0 | 1179 / 0 / 1 | - | 4 / 0 / 0 | - | 0 / 4 / 0 | 0 / 18 / 0 | - | - | - |
| 0_29 | Route114 | 47442 | 0 / 51 / 1 | 0 / 0 / 2 | - | 206 / 0 / 0 | 3373 / 0 / 0 | 6909 / 0 / 2 | - | - | - | - | 0 / 51 / 0 | 0 / 1 / 0 | - | - |
| 0_32 | Route117 | 14434 | - | - | - | 90 / 0 / 0 | 968 / 0 / 0 | 946 / 0 / 1 | 2 / 0 / 0 | 2 / 0 / 0 | - | - | 0 / 2 / 0 | - | - | 0 / 0 / 1 |
| 0_33 | Route118 | 18130 | - | 0 / 0 / 1 | - | 29 / 0 / 0 | 2061 / 0 / 0 | 169 / 0 / 2 | - | 19 / 0 / 0 | 5 / 0 / 1 | 0 / 18 / 0 | 0 / 10 / 0 | - | - | 0 / 0 / 1 |
| 0_34 | Route119 | 51223 | - | 0 / 0 / 1 | - | 259 / 0 / 0 | 4905 / 0 / 0 | 1518 / 0 / 2 | - | 5 / 0 / 0 | - | 0 / 29 / 0 | 0 / 14 / 0 | - | - | 0 / 0 / 1 |

(each cell: CONFIRMED / SUSPECTED / INFO)

Check names: out_of_bounds = corner outside the map; degenerate = zero-area triangle; sliver = needle/sliver triangle; crack = crack (gap between surfaces); t_junction = T-junction; coplanar = overlap in one plane (z-fight); seam_crack = crack across a map seam; seam_t_junction = T-junction across a map seam; seam_coplanar = overlap across a map seam; seam_step = height step at a map seam; fill_poke = hidden ground fill sticking out; uv_slot = picture spans two atlas tiles; uv_stretch = stretched texture; origin = .origin vs map.json connection

## Map seams

| maps | border (world cells) | open edges left on the border (each map) | cracks | T-junctions | open steps | steps closed by a wall | largest open step | overlaps |
|---|---|---|---|---|---|---|---|---|
| MauvilleCity / Route111 | z=140 from 100 to 140 | 16 / 28 | 1 | 14 | 0 | 0 | 0.000 | 6 |
| MauvilleCity / Route110 | z=160 from 100 to 140 | 68 / 28 | 4 | 24 | 10 | 0 | 0.072 | 0 |
| MauvilleCity / Route117 | x=100 from 140 to 160 | 9 / 2 | 3 | 3 | 5 | 0 | 0.072 | 0 |
| MauvilleCity / Route118 | x=140 from 140 to 160 | 42 / 26 | 0 | 22 | 2 | 0 | 0.072 | 0 |
| LavaridgeTown / Route112 | x=60 from 60 to 80 | 48 / 94 | 0 | 7 | 1 | 9 | 0.072 | 15 |
| FallarborTown / Route114 | x=-20 from 0 to 20 | 13 / 17 | 0 | 8 | 2 | 0 | 0.500 | 0 |
| FallarborTown / Route113 | x=0 from 0 to 20 | 11 / 7 | 0 | 4 | 1 | 0 | 1.000 | 0 |
| Route111 / Route113 | x=100 from 0 to 20 | 8 / 13 | 0 | 6 | 0 | 0 | 0.000 | 94 |
| Route111 / Route112 | x=100 from 20 to 80 | 48 / 27 | 0 | 7 | 42 | 0 | 2.000 | 149 |
| Route112 / Route113 | z=20 from 60 to 100 | 2 / 33 | 0 | 2 | 3 | 0 | 0.072 | 0 |
| Route118 / Route119 | z=140 from 180 to 220 | 48 / 68 | 0 | 6 | 47 | 2 | 1.000 | 104 |

"Open edges left on the border": ground edges on the shared line that do not meet the other map corner for corner. Most are explained by the other columns.

## Patterns (the same kind of finding repeated; INFO and T-junctions left out)

| # | check | between | size | places | of those seen from some usual camera angle | maps | example (map: x, y, z) |
|---|---|---|---|---|---|---|---|
| 1 | coplanar | ground / ground | same plane | 14416 | 4873 | FallarborTown, LavaridgeTown, MauvilleCity, Route110, Route111, Route112, Route113, Route114, Route117, Route118, Route119 | Route114: 14.67, 5.00, 12.08 |
| 2 | fill_poke | ground / ground | 0.01-0.1 sq. tiles | 102 | 102 | LavaridgeTown, Route111, Route112, Route113, Route114, Route117, Route118, Route119 | Route111: -0.11, 4.94, 51.44 |
| 3 | fill_poke | ground / ground | over 0.1 sq. tiles | 23 | 23 | LavaridgeTown, Route112, Route113, Route114, Route118, Route119 | LavaridgeTown: 20.05, 4.87, 5.33 |
| 4 | crack | ground / models | 0.0098 | 396 | 288 | FallarborTown, LavaridgeTown, MauvilleCity, Route110, Route111, Route112, Route117 | MauvilleCity: 8.25, 0.00, 19.00 |
| 5 | crack | models / models | under 1/256 tile | 179 | 174 | FallarborTown, LavaridgeTown, MauvilleCity, Route110, Route111, Route113, Route114, Route117, Route118, Route119 | FallarborTown: 8.80, 4.19, 19.07 |
| 6 | crack | ground / models | 0.0312 | 60 | 58 | MauvilleCity, Route110, Route111, Route112, Route117 | MauvilleCity: 13.00, 0.02, 0.64 |
| 7 | crack | ground / ground | 0.0312 | 679 | 242 | LavaridgeTown, Route111, Route112, Route113, Route114, Route118, Route119 | Route112: 0.12, 5.98, 13.00 |
| 8 | crack | ground / models | 0.0449 | 26 | 25 | Route110, Route111, Route112, Route117 | Route110: 9.75, 0.02, 10.98 |
| 9 | coplanar | models / models | same plane | 2938 | 15 | FallarborTown, LavaridgeTown, MauvilleCity, Route110, Route111, Route112, Route117 | Route110: 14.08, 2.50, 81.38 |
| 10 | crack | models / tree layer | 0.0098 | 11 | 11 | FallarborTown, Route110 | FallarborTown: 6.00, 2.00, 6.25 |
| 11 | crack | ground / tree layer | 0.0312 | 94 | 60 | LavaridgeTown, Route112, Route118, Route119 | LavaridgeTown: 18.12, 6.00, 5.98 |
| 12 | crack | models / models | 0.0215 | 186 | 4 | MauvilleCity, Route110 | Route110: 25.00, 0.02, 14.88 |
| 13 | crack | models / models | 0.0156 | 28 | 21 | Route110 | Route110: 23.01, 1.88, 11.38 |
| 14 | crack | ground / ground | 0.0410 | 77 | 6 | Route111, Route112, Route113, Route114, Route119 | Route112: 18.00, 3.95, 17.46 |
| 15 | coplanar | ground / models | same plane | 65 | 20 | LavaridgeTown, Route110, Route111 | Route111: 33.00, 2.75, 116.00 |
| 16 | crack | models / tree layer | 0.0312 | 4 | 4 | Route110, Route111, Route112 | Route110: 34.00, 0.02, 14.88 |
| 17 | crack | models / models | 0.0059 | 13 | 13 | Route110 | Route110: 37.00, 0.19, 53.44 |
| 18 | out_of_bounds | ground / ground | 8.00 | 52 | 52 | Route112, Route114 | Route112: -7.31, 22.03, 31.95 |
| 19 | crack | ground / models | 0.0293 | 2 | 2 | Route119 | Route119: 3.43, 6.00, 38.99 |
| 20 | coplanar | ground / tree layer | same plane | 45 | 45 | FallarborTown, Route114 | FallarborTown: 5.15, 2.00, 8.92 |
| 21 | fill_poke | ground / ground | under 0.01 sq. tiles | 42 | 42 | LavaridgeTown, Route111, Route112, Route113, Route114, Route119 | LavaridgeTown: 20.07, 4.87, 5.95 |
| 22 | seam_crack | ground / models | 0.0449 | 2 | 2 | MauvilleCity | MauvilleCity: 11.94, 0.02, 20.02 |
| 23 | seam_crack | models / models | 0.0371 | 2 | 2 | MauvilleCity | MauvilleCity: 11.94, 0.02, 20.02 |
| 24 | seam_crack | models / tree layer | 0.0312 | 2 | 2 | Route117 | Route117: 60.00, 0.02, 13.02 |
| 25 | out_of_bounds | ground / ground | 6.96 | 2 | 2 | Route112 | Route112: -6.26, 21.77, 32.21 |
| 26 | out_of_bounds | ground / ground | 5.92 | 2 | 2 | Route112 | Route112: -5.22, 21.51, 32.47 |
| 27 | out_of_bounds | ground / ground | 4.88 | 2 | 2 | Route112 | Route112: -4.18, 21.25, 32.73 |
| 28 | crack | ground / models | 0.0078 | 4 | 3 | FallarborTown, Route112 | FallarborTown: 6.00, 2.00, 8.19 |
| 29 | out_of_bounds | ground / ground | 8.01 | 1 | 1 | Route112 | Route112: -7.66, 22.18, 31.88 |
| 30 | out_of_bounds | ground / ground | 7.99 | 1 | 1 | Route112 | Route112: -7.30, 22.09, 31.93 |

## Top findings (most visible first; INFO and T-junctions left out; one line per group)

Findings of the same kind close together (within 1.6 tiles of each other, chained) are listed once, with the size of the group. x/z are the map's own cells (x east, z south; on ground drawn with depth, z is pushed south by the height y), y is the height in tiles. "visible" is the share of 5 usual camera angles from which nothing solid hides the spot.

1. **SUSPECTED** `fill_poke` LavaridgeTown page0, triangle 2398 - at x 20.05, y 4.87, z 5.33 - 0.178 sq. tiles seen, up to 0.867 above the ground under it - visible 1.0 - score 75 (a group of 2 like it from x 20.0 to 20.1, z 5.3 to 6.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.178 sq. tiles of it is seen from the camera and has other ground up to 0.867 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
2. **SUSPECTED** `fill_poke` Route111 page0, triangle 20015 - at x -0.11, y 4.94, z 51.44 - 0.092 sq. tiles seen, up to 0.043 above the ground under it - visible 1.0 - score 75 (a group of 4 like it from x -0.1 to -0.1, z 49.8 to 51.4)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.092 sq. tiles of it is seen from the camera and has other ground up to 0.043 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
3. **SUSPECTED** `fill_poke` Route119 page0, triangle 23666 - at x 29.18, y 0.94, z 92.35 - 0.109 sq. tiles seen, up to 0.438 above the ground under it - visible 0.86 - score 68 (a group of 4 like it from x 29.2 to 30.0, z 92.0 to 92.3)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.109 sq. tiles of it is seen from the camera and has other ground up to 0.438 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
4. **CONFIRMED** `crack` Route119 models, triangle 36 - at x 3.43, y 6.00, z 38.99 - 0.0293 gap x 0.65 long - visible 1.0 - score 50  
   Gap of 0.0293 tiles between models and page0, along 0.65 tiles: the two surfaces meet but their edges are not joined, so a line of background 5.9 px wide at 4K (3.0 at 1080p) at normal zoom. A tree card stands in front from 1 angle(s) (see-through in places). Behind the gap, 0.11 tiles further from the camera, is other page0 geometry (Route119), so the line shows that surface rather than the sky/void.
5. **CONFIRMED** `crack` MauvilleCity page0, triangle 577 - at x 13.00, y 0.02, z 0.64 - 0.0312 gap x 1.75 long - visible 1.0 - score 49 (a group of 7 like it from x 12.0 to 13.0, z 0.6 to 5.0)  
   Gap of 0.0312 tiles between page0 and models, along 1.75 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Behind the gap, 0.02 tiles further from the camera, is other page0 geometry (MauvilleCity), so the line shows that surface rather than the sky/void.
6. **CONFIRMED** `crack` MauvilleCity page0, triangle 2175 - at x 26.00, y 0.02, z 5.64 - 0.0312 gap x 1.72 long - visible 1.0 - score 49 (a group of 2 like it from x 25.0 to 26.0, z 5.6 to 6.0)  
   Gap of 0.0312 tiles between page0 and models, along 1.72 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Behind the gap, 0.01 tiles further from the camera, is other models geometry (MauvilleCity), so the line shows that surface rather than the sky/void.
7. **CONFIRMED** `crack` MauvilleCity page0, triangle 6643 - at x 25.00, y 0.02, z 18.89 - 0.0312 gap x 1.22 long - visible 1.0 - score 49 (a group of 2 like it from x 24.0 to 25.0, z 18.9 to 19.0)  
   Gap of 0.0312 tiles between page0 and models, along 1.22 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.02 tiles further from the camera, is other page0 geometry (MauvilleCity), so the line shows that surface rather than the sky/void.
8. **CONFIRMED** `crack` Route110 page0, triangle 1744 - at x 9.75, y 0.02, z 10.98 - 0.0442 gap x 1.50 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 1.50 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route110), so the line shows that surface rather than the sky/void.
9. **CONFIRMED** `crack` Route110 page0, triangle 2986 - at x 33.50, y 0.02, z 14.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 2 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route110), so the line shows that surface rather than the sky/void.
10. **CONFIRMED** `crack` Route110 page0, triangle 24532 - at x 23.50, y 0.02, z 96.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49 (a group of 3 like it from x 23.5 to 25.5, z 97.0 to 97.0)  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 2 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route110), so the line shows that surface rather than the sky/void.
11. **CONFIRMED** `crack` Route110 page0, triangle 18493 - at x 11.44, y 0.02, z 76.02 - 0.0442 gap x 1.12 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 1.12 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route110), so the line shows that surface rather than the sky/void.
12. **CONFIRMED** `crack` Route110 page0, triangle 24031 - at x 35.00, y 0.02, z 92.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between page0 and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. A tree card stands in front from 4 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route110), so the line shows that surface rather than the sky/void.
13. **CONFIRMED** `crack` Route110 page0, triangle 24651 - at x 26.00, y 0.02, z 96.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between page0 and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route110), so the line shows that surface rather than the sky/void.
14. **CONFIRMED** `crack` Route110 trees, triangle 1183 - at x 34.00, y 0.02, z 14.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between trees and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route110), so the line shows that surface rather than the sky/void.
15. **CONFIRMED** `crack` Route111 page0, triangle 51816 - at x 10.50, y 2.02, z 116.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 3 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route111), so the line shows that surface rather than the sky/void.
16. **CONFIRMED** `crack` Route111 page0, triangle 63856 - at x 12.00, y 0.02, z 138.02 - 0.0312 gap x 1.03 long - visible 1.0 - score 49 (a group of 4 like it from x 12.0 to 13.0, z 137.9 to 139.0)  
   Gap of 0.0312 tiles between page0 and models, along 1.03 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route111), so the line shows that surface rather than the sky/void.
17. **CONFIRMED** `crack` Route112 page0, triangle 20348 - at x 24.50, y 5.02, z 35.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49 (a group of 2 like it from x 24.5 to 25.5, z 36.0 to 36.0)  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route112), so the line shows that surface rather than the sky/void.
18. **CONFIRMED** `crack` Route112 page0, triangle 28940 - at x 19.50, y 2.02, z 55.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49 (a group of 6 like it from x 18.5 to 23.5, z 56.0 to 56.0)  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route112), so the line shows that surface rather than the sky/void.
19. **CONFIRMED** `crack` Route112 page0, triangle 20281 - at x 26.00, y 5.02, z 35.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between page0 and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route112), so the line shows that surface rather than the sky/void.
20. **CONFIRMED** `crack` Route112 page0, triangle 29497 - at x 24.00, y 2.02, z 55.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between page0 and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route112), so the line shows that surface rather than the sky/void.
21. **CONFIRMED** `crack` Route112 trees, triangle 2109 - at x 30.00, y 5.02, z 35.88 - 0.0312 gap x 1.19 long - visible 1.0 - score 49  
   Gap of 0.0312 tiles between trees and models, along 1.19 tiles: the two surfaces meet but their edges are not joined, so a line of background 6.3 px wide at 4K (3.1 at 1080p) at normal zoom. The gap is exactly 1/32 tile (half a texture pixel): the mesh builder makes offsets of this size on purpose in places (voxel_mesh_builder.c: EmitReliefSpan lays rock over flat ground "half a pixel over it"; EdgeOverBelt stands a north edge's wall 1/32 behind the edge against z-fighting). If this is one of those, it is intended; a screenshot shows whether a line is seen. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route112), so the line shows that surface rather than the sky/void.
22. **CONFIRMED** `crack` Route117 page0, triangle 4274 - at x 1.50, y 0.02, z 13.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
23. **CONFIRMED** `crack` Route117 page0, triangle 4276 - at x 6.50, y 0.02, z 13.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
24. **CONFIRMED** `crack` Route117 page0, triangle 6720 - at x 8.50, y 0.02, z 17.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 2 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.
25. **CONFIRMED** `crack` Route117 page0, triangle 6738 - at x 11.50, y 0.02, z 17.98 - 0.0442 gap x 2.00 long - visible 1.0 - score 49 (a group of 4 like it from x 11.5 to 14.5, z 18.0 to 18.0)  
   Gap of 0.0442 tiles between page0 and models, along 2.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 8.9 px wide at 4K (4.5 at 1080p) at normal zoom. A tree card stands in front from 5 angle(s) (see-through in places). Behind the gap, 0.01 tiles further from the camera, is other models geometry (Route117), so the line shows that surface rather than the sky/void.

## T-junctions (listed apart: many, each a small risk)

A T-junction is a corner of one surface sitting on the middle of another surface's edge. There is no gap in the numbers, but the GPU rounds the long edge and the two short ones differently, so a pixel of whatever is behind can blink through now and then (most noticeable where the sky or the black void is behind). They come mostly from ground drawn in big squares next to ground drawn in small ones.

| map | T-junctions | seen from at least one usual camera angle | of those: nothing behind (sky/void shows) |
|---|---|---|---|
| FallarborTown | 590 | 358 | 25 |
| LavaridgeTown | 733 | 459 | 40 |
| MauvilleCity | 978 | 497 | 56 |
| Route110 | 3787 | 2316 | 324 |
| Route111 | 7729 | 5259 | 153 |
| Route112 | 3488 | 2658 | 336 |
| Route113 | 2180 | 1537 | 154 |
| Route114 | 3373 | 2149 | 104 |
| Route117 | 970 | 568 | 112 |
| Route118 | 2080 | 1509 | 122 |
| Route119 | 4910 | 3758 | 902 |

Longest fully visible ones with nothing behind:

- MauvilleCity models triangle 5908 at x 5.25, y 2.38, z 11.00, 7.00 tiles long (with 0_2 models triangle 5910)
- MauvilleCity models triangle 136 at x 5.25, y 1.94, z 1.12, 6.00 tiles long (with 0_2 models triangle 138)
- LavaridgeTown models triangle 1516 at x 2.25, y 5.94, z 15.12, 6.00 tiles long (with 0_12 models triangle 1518)
- Route110 models triangle 1634 at x 14.28, y 3.00, z 13.00, 5.88 tiles long (with 0_25 models triangle 1636)
- Route110 models triangle 14006 at x 15.28, y 3.00, z 85.00, 5.88 tiles long (with 0_25 models triangle 14008)

## Totals over all checked maps

| check | CONFIRMED | SUSPECTED | INFO | of those hidden from the camera |
|---|---|---|---|---|
| coplanar (overlap in one plane (z-fight)) | 17464 | 0 | 17 | 12511 |
| crack (crack (gap between surfaces)) | 2022 | 0 | 0 | 1107 |
| degenerate (zero-area triangle) | 0 | 0 | 14 | 0 |
| fill_poke (hidden ground fill sticking out) | 0 | 167 | 0 | 0 |
| origin (.origin vs map.json connection) | 0 | 0 | 4 | 0 |
| out_of_bounds (corner outside the map) | 0 | 67 | 3 | 0 |
| seam_coplanar (overlap across a map seam) | 26 | 0 | 5 | 26 |
| seam_crack (crack across a map seam) | 8 | 0 | 0 | 0 |
| seam_step (height step at a map seam) | 0 | 113 | 0 | 78 |
| seam_t_junction (T-junction across a map seam) | 103 | 0 | 0 | 38 |
| sliver (needle/sliver triangle) | 0 | 0 | 1 | 0 |
| t_junction (T-junction) | 30715 | 0 | 0 | 9712 |
| uv_slot (picture spans two atlas tiles) | 0 | 1 | 0 | 0 |
| uv_stretch (stretched texture) | 0 | 20 | 0 | 0 |
