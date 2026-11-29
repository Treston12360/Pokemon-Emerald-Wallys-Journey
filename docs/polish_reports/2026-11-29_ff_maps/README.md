# Fast forward across maps: sky where the woods should be (POL-66, Brennan 2026-11-29)

Brennan 01:29: "when fast forwarding the map ahead pauses for a second then loads not quick enough, it throws you like it
skips forward then back ... the map youre going to snaps into place". His video (Mauville -> Route 117 -> Verdanturf at
fast forward) showed sky west of Verdanturf for ~1.5 s, then the woods appearing at once.

Cause: the belt (the woods/sea drawn outside the maps, voxel_gl.c Belt*) was thrown away at every crossing and shown
again only when all ~200 pieces were rebuilt (1 ms of pieces a frame); at fast forward the player reached the next map
first, so the belt drawn stayed the one from two maps back. Fix: pieces kept across crossings in their own frame
(sBeltFrameX/Z), made old and rebuilt nearest first, the belt put together every few frames from new and old pieces.
Also: a crossing into a map not drawn yet keeps the camera (was a jump). Env switches for the old behaviour:
WJPC_BELT_FLUSH_ON_CROSS=1, WJPC_CROSS_SHOWN_ONLY=1.

Test (Wine, 3D, 1920x1080): `ff5_mauville_to_verdanturf.txt` (bren.sav header; warps to Mauville 38,8, waits, then
walks west at "ff 5", tapping B for calls, a winshot every 16 game frames) with WJPC_TEST_FF_DRAW=1 (the 3D world
updated only every 5th game frame, as the real loop does at fast forward) and WJPC_CAM_LOG=cam.txt (camera/belt per
frame). Before (old behaviour switches on): 57 of 118 frames had over 2000 sky pixels (up to 354,824). After: 0.
Camera across a crossing into a held-back map (WJPC_TEST_BUILD_HOLD=3000, Mauville 15,15 walking south): before it
jumped 0.42 tiles on the crossing frame, after it moves 0.06 a frame as before it.
Pictures: `ff_maps_before_100.png`, `ff_maps_after_100.png` (same moment of each run), `ff_maps_closeup_before_after.png`.
