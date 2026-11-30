# Project QA - implementation plan (for Brennan's review)

Nothing below that touches the game is done until Brennan OKs it. Everything marked **(tools only)** is a separate
program in `tools/qa/` that reads the game's output; it is being built and run tonight.

## A. Game changes proposed (need Brennan's OK - all test-only, off in normal play)
Each is a new test-script command or `WJPC_` switch in the same style as the existing test aids, so a normal game
never runs it. No change to how anything looks or plays. Files: `src/platform/sdl2.c` (script commands) and, for
A1, `src/platform/voxel3d/voxel_camera.c` / `voxel_gl.c` (claimed in `docs/WORK_CLAIMS.md` first).

1. **`qacam YAW PITCH DIST` - a test-only camera.** Today the camera always looks north from above. Cliff faces,
   house fronts and seams facing away from the camera are never seen. This command turns/tilts the camera for the
   next pictures only; `qacam off` returns to the game's own camera. Lets the inspection look at a spot from the
   four sides (the "camera presets" of Phase 2 beyond the player's view).
2. **`mvp FILE` - the camera matrix at the moment of a picture.** Tonight an outside watcher copies it while the
   player stands still (works, but depends on timing). One command makes it exact.
3. **`qastill 1` - hold moving things still** for regression pictures: falling ash and other weather, water and
   flower animation, clouds, NPC walking. Several already exist as separate switches (`WJPC_3D_NO_WEATHER`,
   `WJPC_3D_NO_TILE_ANIM`, F1 cloud shadows); this would be one switch plus NPCs standing still.
4. **Frame timing per map** - extend the FPS log with the map number, frame-time spread (worst 1%), the 3D build
   time on entering a map, and triangle counts drawn. For build-vs-build comparison and to run on Brennan's own PC.
5. **`qadump` - texture/lighting facts**: which texture page and tile each face uses and the lighting values at a
   point, so a suspicious-looking spot in a picture can be traced to its texture or light.

## B. Tools (tools only - no OK needed, being done)
1. **Camera stops** `plan_presets.py`: every Hoenn map, stops from the map's own data (done: 503 maps, 1,227 stops).
2. **Runner** `run3d.sh` / `run_all.sh`: the real game under Wine, 3D on, 1920x1080 (then 2560x1440, Brennan's gap
   test sizes), normal picture + magenta gap picture per stop, mesh dump, camera matrix (done, running).
3. **Gap check** `gapcheck.py`: magenta inside the scene at full size = nothing drawn there (CONFIRMED), with
   close-ups (done).
4. **Geometry checker** `geometry/geomcheck.py` (helper): broken triangles, open edges and cracks, T-junctions,
   overlapping faces at any angle (z-fighting), seams between neighbouring maps - all from exact mesh numbers.
5. **Picture checks** (SUSPECTED only): very dark or blown-out areas, pure black or flat untextured patches,
   strong flicker between two pictures of the same still view (z-fighting).
6. **Report** per map: CONFIRMED / SUSPECTED lists, positions in map tiles (the same numbers `warp` uses),
   close-ups, and a Hoenn summary table.
7. **Regression**: compare a run against approved reference pictures; references are only ever written by an
   explicit "approve" step Brennan asks for - never overwritten by a test run.

## C. Questions for Brennan
1. OK to add the test-only commands A1-A5 (or which of them)?
2. Reference pictures: all 1,227 stops at full size are about 1 GB - too big for the repo. Suggest: a small approved
   set in the repo (one or two per map, JPEG), the full set kept on this machine / as a release download. OK?
3. Performance: should the timing tool (A4) be something you can double-click on your PC, so the numbers are
   real ones from your machine?
