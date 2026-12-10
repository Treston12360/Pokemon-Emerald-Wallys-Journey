# Geometry check, batch 01

Home maps: 26_16 BattleFrontier_BattleTowerMultiCorridor. Time 0 s. CONFIRMED = proven by the numbers; SUSPECTED = rule of thumb, needs a look; "visible" = share of usual camera angles from which nothing covers the spot.

| map | check | CONFIRMED | SUSPECTED | INFO |
|---|---|---|---|---|
| 26_16 BattleFrontier_BattleTowerMultiCorridor | crack | 6 | 0 | 0 |
| 26_16 BattleFrontier_BattleTowerMultiCorridor | t_junction | 2 | 0 | 0 |

## Gap-test holes explained from the mesh

- **BattleFrontier_BattleTowerMultiCorridor_00** edge area [0, 0, 1920, 1080] (1299598 px): Large area reaching the picture's edge (1299598 px): the empty space beyond the map or room, seen past its edge. Not analysed (far too big to be a gap; in caves and rooms nothing is built outside the walls).

## Top findings (visible from the camera)

1. CONFIRMED **crack** 26_16 BattleFrontier_BattleTowerMultiCorridor, 17.00, 2.96 (height -0.07), size 0.0098 gap x 1.00 long, visible 0.40, score 18.8. Map tile about 17, 3 (x, row; drawn at x 17.00, z 2.96, height -0.07). Gap of 0.0098 tiles between page0 and models, along 1.00 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Covered from 3 of 5 usual camera angles. Through the gap one sees the other surface itself (it goes on behind the edge, 0.008 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void. 3 findings of this kind in a group here (x 17.0-17.0, z 2.5-4.0); this is the most visible one.
2. CONFIRMED **crack** 26_16 BattleFrontier_BattleTowerMultiCorridor, 0.00, 2.46 (height -0.07), size 0.0098 gap x 0.93 long, visible 0.20, score 14.2. Map tile about 0, 2 (x, row; drawn at x 0.00, z 2.46, height -0.07). Gap of 0.0098 tiles between page0 and models, along 0.93 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Covered from 4 of 5 usual camera angles. Through the gap one sees the other surface itself (it goes on behind the edge, 0.008 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void. 3 findings of this kind in a group here (x 0.0-0.0, z 2.5-4.5); this is the most visible one.
3. CONFIRMED **t_junction** 26_16 BattleFrontier_BattleTowerMultiCorridor, 17.00, 2.00 (height -0.03), size 2.06 long, visible 0.20, score 2.8. Map tile about 17, 2 (x, row; drawn at x 17.00, z 2.00, height -0.03). T-junction between models and models along 2.06 tiles (a corner on the middle of another edge: pixels may blink through now and then). Covered from 4 of 5 usual camera angles. Behind the gap, 0.06 tiles further from the camera, is other page0 geometry (BattleFrontier_BattleTowerMultiCorridor), so the line shows that surface rather than the sky/void.
4. CONFIRMED **t_junction** 26_16 BattleFrontier_BattleTowerMultiCorridor, 0.00, 2.00 (height -0.03), size 2.06 long, visible 0.20, score 2.8. Map tile about 0, 2 (x, row; drawn at x 0.00, z 2.00, height -0.03). T-junction between models and models along 2.06 tiles (a corner on the middle of another edge: pixels may blink through now and then). Covered from 4 of 5 usual camera angles. Behind the gap, 0.06 tiles further from the camera, is other page0 geometry (BattleFrontier_BattleTowerMultiCorridor), so the line shows that surface rather than the sky/void.
