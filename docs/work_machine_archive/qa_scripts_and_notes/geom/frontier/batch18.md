# Geometry check, batch 18

Home maps: 26_33 BattleFrontier_BattleFactoryBattleRoom. Time 0 s. CONFIRMED = proven by the numbers; SUSPECTED = rule of thumb, needs a look; "visible" = share of usual camera angles from which nothing covers the spot.

| map | check | CONFIRMED | SUSPECTED | INFO |
|---|---|---|---|---|
| 26_33 BattleFrontier_BattleFactoryBattleRoom | crack | 16 | 0 | 0 |
| 26_33 BattleFrontier_BattleFactoryBattleRoom | t_junction | 2 | 0 | 0 |

## Gap-test holes explained from the mesh

- **BattleFrontier_BattleFactoryBattleRoom_00** edge area [0, 0, 1920, 1080] (806257 px): Large area reaching the picture's edge (806257 px): the empty space beyond the map or room, seen past its edge. Not analysed (far too big to be a gap; in caves and rooms nothing is built outside the walls).

## Top findings (visible from the camera)

1. CONFIRMED **crack** 26_33 BattleFrontier_BattleFactoryBattleRoom, 13.00, 4.46 (height -0.07), size 0.0098 gap x 0.93 long, visible 0.20, score 14.2. Map tile about 13, 4 (x, row; drawn at x 13.00, z 4.46, height -0.07). Gap of 0.0098 tiles between page0 and models, along 0.93 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Covered from 4 of 5 usual camera angles. Through the gap one sees the other surface itself (it goes on behind the edge, 0.008 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void. 8 findings of this kind in a group here (x 13.0-13.0, z 4.5-11.0); this is the most visible one.
2. CONFIRMED **crack** 26_33 BattleFrontier_BattleFactoryBattleRoom, 0.00, 4.46 (height -0.07), size 0.0098 gap x 0.93 long, visible 0.20, score 14.2. Map tile about 0, 4 (x, row; drawn at x 0.00, z 4.46, height -0.07). Gap of 0.0098 tiles between page0 and models, along 0.93 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Covered from 4 of 5 usual camera angles. Through the gap one sees the other surface itself (it goes on behind the edge, 0.008 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void. 8 findings of this kind in a group here (x 0.0-0.0, z 4.5-11.5); this is the most visible one.
3. CONFIRMED **t_junction** 26_33 BattleFrontier_BattleFactoryBattleRoom, 13.00, 4.00 (height -0.03), size 4.06 long, visible 0.20, score 2.8. Map tile about 13, 4 (x, row; drawn at x 13.00, z 4.00, height -0.03). T-junction between models and models along 4.06 tiles (a corner on the middle of another edge: pixels may blink through now and then). Covered from 4 of 5 usual camera angles. Behind the gap, 0.06 tiles further from the camera, is other page0 geometry (BattleFrontier_BattleFactoryBattleRoom), so the line shows that surface rather than the sky/void.
4. CONFIRMED **t_junction** 26_33 BattleFrontier_BattleFactoryBattleRoom, 0.00, 4.00 (height -0.03), size 4.06 long, visible 0.20, score 2.8. Map tile about 0, 4 (x, row; drawn at x 0.00, z 4.00, height -0.03). T-junction between models and models along 4.06 tiles (a corner on the middle of another edge: pixels may blink through now and then). Covered from 4 of 5 usual camera angles. Behind the gap, 0.06 tiles further from the camera, is other page0 geometry (BattleFrontier_BattleFactoryBattleRoom), so the line shows that surface rather than the sky/void.
