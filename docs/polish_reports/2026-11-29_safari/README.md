# POL-69: Safari Zone expansion opens with Winona's badge (2026-11-29)

Brennan 20:42: "why is the southeast area of safari zone closed off until after hall of fame, is there something
specific there ?" - answered: Emerald's own post-game lock (construction workers until the Hall of Fame); the area
has Johto/Paldea/Alola Pokémon and hidden Ampharosite/Kangaskhanite (southeast), Houndoominite/Scizorite (northeast).
20:45: "unlock those areas after you beat Winona, not after hall of fame. prioritize and publish".

**Change:** `data/maps/SafariZone_South/scripts.inc` - on entering the Safari Zone's south area, if the player has
Winona's badge (FLAG_BADGE06_GET) the expansion opens exactly as Emerald opens it after the Hall of Fame
(`data/scripts/hall_of_fame.inc`, which still does it too): FLAG_HIDE_SAFARI_ZONE_SOUTH_CONSTRUCTION_WORKERS set (the two
workers blocking the path go), FLAG_HIDE_SAFARI_ZONE_SOUTH_EAST_EXPANSION cleared (the expansion's attendant and
visitors appear). Checked on every entry, so saves that already have the badge get it too. The only way into the
expansion is through the south area.

**Test (Linux build, `safari_badge_script.txt` from the title screen, `state flag` test aid):** badge 0 -> workers
in the path (picture top); badge 1 -> path open, and after entering: 0x2CD = 1, 0x2EB = 0. Pictures:
`POL-69_safari_before_after.png`, `POL-69_safari_closeup.png`.
