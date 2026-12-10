# Geometry check, batch 06

Home maps: 26_21 BattleFrontier_BattleDomeBattleRoom. Time 0 s. CONFIRMED = proven by the numbers; SUSPECTED = rule of thumb, needs a look; "visible" = share of usual camera angles from which nothing covers the spot.

| map | check | CONFIRMED | SUSPECTED | INFO |
|---|---|---|---|---|
| 26_21 BattleFrontier_BattleDomeBattleRoom | crack | 12 | 0 | 0 |
| 26_21 BattleFrontier_BattleDomeBattleRoom | t_junction | 2 | 0 | 0 |

## Gap-test holes explained from the mesh

- **BattleFrontier_BattleDomeBattleRoom_00** hole [1100, 347, 1101, 348] (1 px): Nothing is drawn here in the mesh either: 4 of the 4 pixels in the box are empty (sky/clear colour), as the gap test found. Crop: `/home/claude/qa/geom/frontier/crops/b06_BattleFrontier_BattleDomeBattleRoom_00_hole_1100_347.png`
- **BattleFrontier_BattleDomeBattleRoom_00** edge area [0, 0, 1920, 1080] (834729 px): Large area reaching the picture's edge (834729 px): the empty space beyond the map or room, seen past its edge. Not analysed (far too big to be a gap; in caves and rooms nothing is built outside the walls).

## Top findings (visible from the camera)

1. CONFIRMED **crack** 26_21 BattleFrontier_BattleDomeBattleRoom, 20.00, 4.46 (height -0.07), size 0.0098 gap x 0.93 long, visible 0.20, score 14.2. Map tile about 20, 4 (x, row; drawn at x 20.00, z 4.46, height -0.07). Gap of 0.0098 tiles between page0 and models, along 0.93 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Covered from 4 of 5 usual camera angles. Through the gap one sees the other surface itself (it goes on behind the edge, 0.008 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void. 6 findings of this kind in a group here (x 20.0-20.0, z 4.5-9.0); this is the most visible one.
2. CONFIRMED **crack** 26_21 BattleFrontier_BattleDomeBattleRoom, 0.00, 4.46 (height -0.07), size 0.0098 gap x 0.93 long, visible 0.20, score 14.2. Map tile about 0, 4 (x, row; drawn at x 0.00, z 4.46, height -0.07). Gap of 0.0098 tiles between page0 and models, along 0.93 tiles: the two surfaces meet but their edges are not joined, so a line of background 2.0 px wide at 4K (1.0 at 1080p) at normal zoom. Covered from 4 of 5 usual camera angles. Through the gap one sees the other surface itself (it goes on behind the edge, 0.008 tiles further), so it shows as a thin line of that surface's picture, not of the sky/void. 6 findings of this kind in a group here (x 0.0-0.0, z 4.5-9.5); this is the most visible one.
3. CONFIRMED **t_junction** 26_21 BattleFrontier_BattleDomeBattleRoom, 20.00, 4.00 (height -0.03), size 1.06 long, visible 0.20, score 2.8. Map tile about 20, 4 (x, row; drawn at x 20.00, z 4.00, height -0.03). T-junction between models and models along 1.06 tiles (a corner on the middle of another edge: pixels may blink through now and then). Covered from 4 of 5 usual camera angles. Behind the gap, 0.06 tiles further from the camera, is other page0 geometry (BattleFrontier_BattleDomeBattleRoom), so the line shows that surface rather than the sky/void.
4. CONFIRMED **t_junction** 26_21 BattleFrontier_BattleDomeBattleRoom, 0.00, 4.00 (height -0.03), size 1.06 long, visible 0.20, score 2.8. Map tile about 0, 4 (x, row; drawn at x 0.00, z 4.00, height -0.03). T-junction between models and models along 1.06 tiles (a corner on the middle of another edge: pixels may blink through now and then). Covered from 4 of 5 usual camera angles. Behind the gap, 0.06 tiles further from the camera, is other page0 geometry (BattleFrontier_BattleDomeBattleRoom), so the line shows that surface rather than the sky/void.
