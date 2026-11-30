# Geometry check: /home/claude/qa/run1/dump

Maps checked: 11 (165.6 s). CONFIRMED = proven by the numbers; SUSPECTED = needs a human look; INFO = counted, believed harmless. "Score" only estimates how visible a finding is.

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
| 2 | crack | ground / models | 0.0098 | 396 | 288 | FallarborTown, LavaridgeTown, MauvilleCity, Route110, Route111, Route112, Route117 | MauvilleCity: 8.25, 0.00, 19.00 |
| 3 | crack | models / models | under 1/256 tile | 179 | 174 | FallarborTown, LavaridgeTown, MauvilleCity, Route110, Route111, Route113, Route114, Route117, Route118, Route119 | FallarborTown: 8.80, 4.19, 19.07 |
| 4 | fill_poke | ground / ground | 0.075 | 4 | 4 | Route111, Route114, Route118 | Route111: -0.11, 4.93, 50.31 |
| 5 | crack | ground / models | 0.0312 | 60 | 58 | MauvilleCity, Route110, Route111, Route112, Route117 | MauvilleCity: 13.00, 0.02, 0.64 |
| 6 | crack | ground / ground | 0.0312 | 679 | 242 | LavaridgeTown, Route111, Route112, Route113, Route114, Route118, Route119 | Route112: 0.12, 5.98, 13.00 |
| 7 | fill_poke | ground / ground | 0.109 | 3 | 3 | Route112, Route119 | Route119: 29.18, 0.94, 92.35 |
| 8 | fill_poke | ground / ground | 0.006 | 41 | 41 | LavaridgeTown, Route111, Route112, Route113, Route114 | LavaridgeTown: 20.07, 4.87, 5.95 |
| 9 | crack | ground / models | 0.0449 | 26 | 25 | Route110, Route111, Route112, Route117 | Route110: 9.75, 0.02, 10.98 |
| 10 | fill_poke | ground / ground | 0.011 | 26 | 26 | Route111, Route112, Route113, Route114, Route119 | Route111: 28.09, 2.94, 99.87 |
| 11 | coplanar | models / models | same plane | 2938 | 15 | FallarborTown, LavaridgeTown, MauvilleCity, Route110, Route111, Route112, Route117 | Route110: 14.08, 2.50, 81.38 |
| 12 | fill_poke | ground / ground | 0.178 | 1 | 1 | LavaridgeTown | LavaridgeTown: 20.05, 4.87, 5.33 |
| 13 | fill_poke | ground / ground | 0.092 | 1 | 1 | Route111 | Route111: -0.11, 4.94, 51.44 |
| 14 | crack | models / tree layer | 0.0098 | 11 | 11 | FallarborTown, Route110 | FallarborTown: 6.00, 2.00, 6.25 |
| 15 | crack | ground / tree layer | 0.0312 | 94 | 60 | LavaridgeTown, Route112, Route118, Route119 | LavaridgeTown: 18.12, 6.00, 5.98 |
| 16 | fill_poke | ground / ground | 0.080 | 8 | 8 | Route112, Route114, Route119 | Route112: 5.05, 4.94, 12.07 |
| 17 | fill_poke | ground / ground | 0.057 | 11 | 11 | Route112, Route114, Route119 | Route112: 20.09, 2.88, 16.28 |
| 18 | crack | models / models | 0.0215 | 186 | 4 | MauvilleCity, Route110 | Route110: 25.00, 0.02, 14.88 |
| 19 | fill_poke | ground / ground | 0.029 | 21 | 21 | LavaridgeTown, Route111, Route112, Route113, Route114, Route119 | LavaridgeTown: 1.09, 4.87, 22.07 |
| 20 | crack | models / models | 0.0156 | 28 | 21 | Route110 | Route110: 23.01, 1.88, 11.38 |
| 21 | crack | ground / ground | 0.0410 | 77 | 6 | Route111, Route112, Route113, Route114, Route119 | Route112: 18.00, 3.95, 17.46 |
| 22 | fill_poke | ground / ground | 0.052 | 7 | 7 | Route112, Route113, Route114, Route117, Route118 | Route112: 5.93, 14.94, 27.16 |
| 23 | coplanar | ground / models | same plane | 65 | 20 | LavaridgeTown, Route110, Route111 | Route111: 33.00, 2.75, 116.00 |
| 24 | crack | models / tree layer | 0.0312 | 4 | 4 | Route110, Route111, Route112 | Route110: 34.00, 0.02, 14.88 |
| 25 | fill_poke | ground / ground | 0.352 | 3 | 3 | Route112, Route113, Route114 | Route112: 16.55, 7.91, 23.09 |
| 26 | crack | models / models | 0.0059 | 13 | 13 | Route110 | Route110: 37.00, 0.19, 53.44 |
| 27 | fill_poke | ground / ground | 0.069 | 4 | 4 | Route112, Route113, Route117, Route118 | Route112: 17.04, 2.37, 55.62 |
| 28 | out_of_bounds | ground / ground | 8.00 | 52 | 52 | Route112, Route114 | Route112: -7.31, 22.03, 31.95 |
| 29 | fill_poke | ground / ground | 0.388 | 2 | 2 | Route112 | Route112: 5.63, 4.92, 12.11 |
| 30 | fill_poke | ground / ground | 0.367 | 2 | 2 | Route112 | Route112: 3.52, 4.91, 11.09 |

## Top findings (most visible first; INFO and T-junctions left out; one line per group)

Findings of the same kind in the same map cell are listed once ("+N more here"). x/z are the map's own cells (x east, z south; on ground drawn with depth, z is pushed south by the height y), y is the height in tiles. "visible" is the share of 5 usual camera angles from which nothing solid hides the spot.

1. **SUSPECTED** `fill_poke` LavaridgeTown page0, triangle 2398 - at x 20.05, y 4.87, z 5.33 - 0.178 sq. tiles seen, up to 0.867 above the ground under it - visible 1.0 - score 100 (a group of 2 like it from x 20.0 to 20.1, z 5.3 to 6.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.178 sq. tiles of it is seen from the camera and has other ground up to 0.867 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
2. **SUSPECTED** `fill_poke` Route111 page0, triangle 20015 - at x -0.11, y 4.94, z 51.44 - 0.092 sq. tiles seen, up to 0.043 above the ground under it - visible 1.0 - score 100 (a group of 4 like it from x -0.1 to -0.1, z 49.8 to 51.4)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.092 sq. tiles of it is seen from the camera and has other ground up to 0.043 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
3. **SUSPECTED** `fill_poke` Route119 page0, triangle 23666 - at x 29.18, y 0.94, z 92.35 - 0.109 sq. tiles seen, up to 0.438 above the ground under it - visible 0.86 - score 90 (a group of 4 like it from x 29.2 to 30.0, z 92.0 to 92.3)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.109 sq. tiles of it is seen from the camera and has other ground up to 0.438 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
4. **SUSPECTED** `fill_poke` Route113 page0, triangle 10551 - at x 39.60, y 2.91, z 12.10 - 0.270 sq. tiles seen, up to 0.941 above the ground under it - visible 0.39 - score 57 (a group of 6 like it from x 39.3 to 40.1, z 11.8 to 13.2)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.270 sq. tiles of it is seen from the camera and has other ground up to 0.941 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
5. **SUSPECTED** `fill_poke` Route112 page0, triangle 650 - at x 5.63, y 4.92, z 12.11 - 0.388 sq. tiles seen, up to 0.953 above the ground under it - visible 0.33 - score 53 (a group of 4 like it from x 5.0 to 5.6, z 11.8 to 12.3)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.388 sq. tiles of it is seen from the camera and has other ground up to 0.953 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
6. **SUSPECTED** `fill_poke` Route112 page0, triangle 652 - at x 3.52, y 4.91, z 11.09 - 0.367 sq. tiles seen, up to 0.945 above the ground under it - visible 0.33 - score 53 (a group of 2 like it from x 3.0 to 3.5, z 11.1 to 11.2)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.367 sq. tiles of it is seen from the camera and has other ground up to 0.945 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
7. **SUSPECTED** `fill_poke` Route112 page0, triangle 2232 - at x 10.63, y 4.92, z 13.11 - 0.388 sq. tiles seen, up to 0.953 above the ground under it - visible 0.33 - score 53 (a group of 6 like it from x 10.0 to 11.6, z 12.8 to 13.3)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.388 sq. tiles of it is seen from the camera and has other ground up to 0.953 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
8. **SUSPECTED** `fill_poke` Route112 page0, triangle 2234 - at x 8.52, y 4.91, z 12.09 - 0.367 sq. tiles seen, up to 0.945 above the ground under it - visible 0.33 - score 53 (a group of 2 like it from x 8.0 to 8.5, z 12.1 to 12.2)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.367 sq. tiles of it is seen from the camera and has other ground up to 0.945 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
9. **SUSPECTED** `fill_poke` Route112 page0, triangle 9212 - at x 16.55, y 7.91, z 23.09 - 0.352 sq. tiles seen, up to 0.945 above the ground under it - visible 0.33 - score 53 (a group of 2 like it from x 16.1 to 16.5, z 23.1 to 23.2)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.352 sq. tiles of it is seen from the camera and has other ground up to 0.945 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
10. **SUSPECTED** `fill_poke` Route112 page0, triangle 9358 - at x 20.53, y 5.91, z 21.09 - 0.362 sq. tiles seen, up to 0.969 above the ground under it - visible 0.33 - score 53 (a group of 3 like it from x 19.1 to 20.5, z 21.1 to 21.2)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.362 sq. tiles of it is seen from the camera and has other ground up to 0.969 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
11. **SUSPECTED** `fill_poke` Route113 page0, triangle 10691 - at x 43.58, y 2.91, z 12.08 - 0.352 sq. tiles seen, up to 0.938 above the ground under it - visible 0.33 - score 53 (a group of 4 like it from x 43.1 to 44.1, z 12.1 to 12.8)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.352 sq. tiles of it is seen from the camera and has other ground up to 0.938 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
12. **SUSPECTED** `fill_poke` Route114 page0, triangle 11268 - at x 5.05, y 4.87, z 42.19 - 0.138 sq. tiles seen, up to 0.898 above the ground under it - visible 0.33 - score 53  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.138 sq. tiles of it is seen from the camera and has other ground up to 0.898 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
13. **SUSPECTED** `fill_poke` Route114 page0, triangle 19472 - at x 33.53, y 2.91, z 50.08 - 0.336 sq. tiles seen, up to 0.945 above the ground under it - visible 0.33 - score 53 (a group of 2 like it from x 32.9 to 33.5, z 50.1 to 50.1)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.336 sq. tiles of it is seen from the camera and has other ground up to 0.945 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
14. **SUSPECTED** `fill_poke` Route114 page0, triangle 21080 - at x 5.58, y 4.91, z 60.07 - 0.352 sq. tiles seen, up to 0.938 above the ground under it - visible 0.33 - score 53 (a group of 2 like it from x 5.1 to 5.6, z 60.1 to 60.2)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.352 sq. tiles of it is seen from the camera and has other ground up to 0.938 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
15. **SUSPECTED** `fill_poke` Route114 page0, triangle 29414 - at x 21.52, y 3.92, z 67.10 - 0.305 sq. tiles seen, up to 0.977 above the ground under it - visible 0.33 - score 53 (a group of 6 like it from x 21.0 to 22.9, z 66.8 to 67.8)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.305 sq. tiles of it is seen from the camera and has other ground up to 0.977 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
16. **SUSPECTED** `fill_poke` Route118 page0, triangle 658 - at x 8.60, y 0.88, z 0.84 - 0.213 sq. tiles seen, up to 0.875 above the ground under it - visible 0.33 - score 53 (a group of 4 like it from x 7.9 to 9.0, z 0.8 to 2.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.213 sq. tiles of it is seen from the camera and has other ground up to 0.875 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
17. **SUSPECTED** `fill_poke` Route118 page0, triangle 670 - at x 11.64, y 0.87, z 0.86 - 0.230 sq. tiles seen, up to 0.867 above the ground under it - visible 0.33 - score 53 (a group of 3 like it from x 10.9 to 11.6, z 0.9 to 2.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.230 sq. tiles of it is seen from the camera and has other ground up to 0.867 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
18. **SUSPECTED** `fill_poke` Route114 page0, triangle 25464 - at x 8.05, y 4.87, z 61.02 - 0.086 sq. tiles seen, up to 0.898 above the ground under it - visible 0.33 - score 53 (a group of 2 like it from x 8.0 to 9.0, z 61.0 to 62.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.086 sq. tiles of it is seen from the camera and has other ground up to 0.898 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
19. **SUSPECTED** `fill_poke` Route112 page0, triangle 2056 - at x 14.05, y 2.87, z 9.00 - 0.080 sq. tiles seen, up to 0.898 above the ground under it - visible 0.33 - score 51  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.080 sq. tiles of it is seen from the camera and has other ground up to 0.898 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
20. **SUSPECTED** `fill_poke` Route112 page0, triangle 9970 - at x 26.05, y 2.88, z 18.00 - 0.080 sq. tiles seen, up to 0.906 above the ground under it - visible 0.33 - score 51  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.080 sq. tiles of it is seen from the camera and has other ground up to 0.906 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
21. **SUSPECTED** `fill_poke` Route112 page0, triangle 14710 - at x 28.05, y 2.87, z 19.00 - 0.080 sq. tiles seen, up to 0.898 above the ground under it - visible 0.33 - score 51 (a group of 2 like it from x 28.0 to 29.0, z 19.0 to 19.1)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.080 sq. tiles of it is seen from the camera and has other ground up to 0.898 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
22. **SUSPECTED** `fill_poke` Route114 page0, triangle 42152 - at x 25.05, y 4.87, z 80.00 - 0.080 sq. tiles seen, up to 0.898 above the ground under it - visible 0.33 - score 51  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.080 sq. tiles of it is seen from the camera and has other ground up to 0.898 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
23. **SUSPECTED** `fill_poke` Route119 page0, triangle 31333 - at x 12.05, y 0.88, z 138.00 - 0.080 sq. tiles seen, up to 0.906 above the ground under it - visible 0.33 - score 51  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.080 sq. tiles of it is seen from the camera and has other ground up to 0.906 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).
24. **CONFIRMED** `crack` Route119 models, triangle 36 - at x 3.43, y 6.00, z 38.99 - 0.0293 gap x 0.65 long - visible 1.0 - score 50  
   Gap of 0.0293 tiles between models and page0, along 0.65 tiles: the two surfaces meet but their edges are not joined, so a line of background 5.9 px wide at 4K (3.0 at 1080p) at normal zoom. A tree card stands in front from 1 angle(s) (see-through in places). Behind the gap, 0.11 tiles further from the camera, is other page0 geometry (Route119), so the line shows that surface rather than the sky/void.
25. **SUSPECTED** `fill_poke` Route114 page0, triangle 22779 - at x 30.93, y 2.87, z 51.03 - 0.075 sq. tiles seen, up to 0.898 above the ground under it - visible 0.33 - score 50 (a group of 2 like it from x 30.9 to 31.0, z 50.8 to 51.0)  
   A ground fill (the flat ground the builder runs on under a terrace's cells, EmitRunOn) sticks out: about 0.075 sq. tiles of it is seen from the camera and has other ground up to 0.898 tiles below it, so flat ground art shows over a slope or lower floor (typically a wedge of grass inside rock).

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
