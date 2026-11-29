# Stairs: Route 112's flight recessed, Route 111's flat top flight (POL-67, Brennan 2026-11-29)

Brennan 02:07: Route 112 - "stairs bottom looks raised or open at the bottom not flush with the ground, when going up it
you flicker/jumping/sinking"; north of Mauville - "its the top set of stairs that look flat".

Route 112: its flight was the one listed flight (sStairFlights), laid half out of its face (POL-44, 2026-11-17). Half
out, its foot stood 24 px out onto the sand, and walking up, the player's drawn place jumped 1.5 tiles back (south) on
the step from the sand onto the flight (cam log: 65.5 -> 67.0) and stood still 4 frames. Now it is laid as every other
flight (found, recessed - POL-51 "Recess every staircase back into the cliff footprint ... zero protrusion"): 48 of 48 px
recessed, the player's place only ever moves forward. WJPC_STAIRS_R112_HALF=1: as before.

Route 111 (north of Mauville): the top flight had nothing to be recessed into - the flat ground above it is not recorded
by the relief (plain ground at the base), and only recorded cells can be drawn shorter - so it stood upright, its steps
painted on the face. Such ground above a flight is recorded now (flat, height 0) before the flight is laid
(voxel_relief.c RecordFlatAbove). The same was true of 8 other flights, now recessed too: Ever Grande (25-27,26),
Route 104 (16-17,54; 28-29,70), Route 115 (10-11,70; 11-12,33; 16-17,46), Battle Frontier west (31,28), Safari Zone NE
(20-22,22) - `other_stairs_before_after_*.png` (before left, after right). Jagged Pass's (14-15,37) is cut 0 rows by
its own rule, unchanged. WJPC_STAIRS_NO_NEW_CELLS=1: as before.

Tests (Wine, 3D, 1920x1080, zoom 7, WJPC_RTC_EPOCH=1795957200 so both runs have midday light): `stairwalk.txt` (bren.sav
header; Route 112 20,46 walking up; Route 111 22,127), `otherstairs.txt` (a warp below each other flight), with
WJPC_CAM_LOG=cam.txt for the player's place each frame.
