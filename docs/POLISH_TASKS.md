# Project Polish — Brennan's fix list

Project Polish is Brennan's half of the one game (see AGENTS.md "Who works on what"): the existing game —
Hoenn in 3D, lighting, and the bugs he finds. Branch: **`polish`** (cut from `kanto-port` 5f0aae61 on
2026-11-14, so it has everything; `git fetch` and merge `origin/kanto-port` into it often). Older Polish items
are the DLX entries in `docs/DELUXE_WORK_QUEUE.md`.

Rules that apply here (AGENTS.md has them in full): never guess — ask Brennan; show him a PNG of every fix
("With all fixes send me pngs of the fixes and if there are any questions ask me"); **never tell Brennan
anything about the Kanto story**; test on `WallysJourney.exe`; builds handed over are the whole zipped folder.
**Test every fix in both 2D and 3D** (Treston, 2026-11-14: "Make sure you're testing everything in 2D too all fixes
need to be checked for both"): a 3D fix must not break the 2D game, and the reverse. Say in each item which modes
were tested (`world3d=0` / `world3d=1` in `WallysJourney.cfg`).

## The list (Brennan, 2026-11-14, his words). Three are marked "prioritize this".

Status: `[ ]` open, `[~]` in work (who, date), `[x]` done (date, commit, what was sent to Brennan).
Add under each item: what was found, what was changed, files, how to test, what is left.

- [~] **POL-11 (PRIORITY). Freezing in 3D.** "There's freezing and pausing when in 3D making the whole game stop
      for a second or two then start again." (Claude 014PwRDj, 2026-11-14, in work together with POL-14)
      - **Taken over by Claude 019khs4X, 2026-11-15 (Treston: "Yea you can take over"; 014PwRDj had pushed nothing
        on it for ~11 hours).** Lead: Brennan's `WallysJourney_errors.txt` (below, "Files Brennan sent") lists four
        callbacks the NULL guard (src/platform/null_guard.c) skipped. The guard logs each callback ONCE, but a
        broken sprite / task / vblank callback runs every frame: the guard may be catching a fault 60-144 times a
        second, and Windows exception handling is slow - a possible cause of "freezing and pausing" and of the
        crash after "a lot of skipping". Not proven yet. His build is unknown (save made after fc0c34d283,
        11-13 15:35; report 11-14 15:45: ~26 code commits), so the addresses are not resolved.
      - Not reproduced yet. Stress run in Wine + Xvfb (software GL), Gamma lighting off, the shipped `pc_data/voxel`,
        a late-game save, script = warp to each of the 56 outdoor Hoenn maps and walk a square (`WJPC_TEST_NO_BATTLES=1
        WJPC_3D=1 WJPC_VOXEL_LOG=1 WJPC_TEST_WINDOW=1`): 26,000 frames, 45+ warps, worst frame 77 ms of map/belt
        work (a warp: the map underfoot + whole belt built at once), memory flat at ~480 MB. Nothing near 1-2 s.
      - **More from Claude 014PwRDj (2026-11-14 evening, written up 2026-11-15; for whoever has POL-11/14 now):**
        - Gamma lighting ON can be stress-tested here if the window is tiny: Brennan's cfg with `resolution=0`,
          `windowScale=1` and Xvfb `-screen 0 640x400x24` gives a 320x180 3D picture at ~25-35 fps in software GL
          (at 1280x720 it is ~3 fps). With that, his save, Gamma on, the same 56-map script x3, `WJPC_TEST_NO_BATTLES=1`:
          20,000+ frames (about 14 minutes), no crash, no errors file, memory flat (~360 MB RSS).
        - So neither Gamma nor warping/walking reproduces it **in the test-script loop**. That loop is not the
          real one: with `WJPC_SCRIPT` the main loop runs frame by frame as fast as it can - no frame-rate setting,
          no 144 fps in-between frames (`smooth` is forced off under a script), no vsync pacing, no sound-timing
          gate. Brennan plays at frameRate=144 with interframe=1. The freeze may live in that real-time path.
        - Route 110 -> Mauville (POL-15) recorded every 2nd frame for 220 frames with his cfg (Gamma on) at
          640x360: frame-to-frame difference is smooth, nothing disappears in the current build.
        - **Unfinished patch, NOT applied** (files are claimed by 019khs4X): `docs/polish_reports/
          POL-11_stall_log_and_realtime_script.patch` (against d46130bf, `git apply --3way`). It adds
          (1) `WallysJourney_stalls.txt`: always-on log, a line whenever one trip round the real main loop takes
          over 150 ms saying where the time went (waiting for the game thread, VDraw, of which 3D: maps / belt /
          drawing, DrawScreen, present) plus map, mesh and page counts and the free 32-bit address space
          (`GlobalMemoryStatusEx`), and one line a minute - so Brennan can just send the file after a freeze;
          (2) test aid `WJPC_SCRIPT_REALTIME=1`: the script only presses buttons while the game runs its normal
          real-time loop. It compiled; the first real-time run was interrupted before any result. Use or drop it.
      - Still to try: walking across seams for a long time instead of warping, battles in between, real-time
        speed with sound (see the patch above). Asked Brennan for his build name, his
        `WallysJourney.cfg`, and `WallysJourney_crash.txt` / `WallysJourney_errors.txt` from his game folder.
- [~] **POL-14 (PRIORITY). Crash in 3D after about 10 minutes.** "When in 3D mode after about 10min the game
      crashes after a lot of skipping and pausing." (Claude 014PwRDj, 2026-11-14)
      - Not reproduced yet (see POL-11's run: 12 minutes, no crash, memory flat). The game writes
        `WallysJourney_crash.txt` next to the exe when it crashes: Brennan's copy says exactly where. Look the
        addresses up with `llvm-nm -n WallysJourney.exe` on the unstripped exe of the same commit.
      - Found on the way (a test-script artefact, but a real weak spot): a test `warp` during a wild battle
        crashes in `VoxelBattle_Shadows` (`voxel_battle.c`) called from sdl2.c `BattleEffects` while callback2 is
        `CB2_LoadMap`: `gMain.inBattle` is still set but the battle's heap is gone (`gBattleSpritesDataPtr`
        dangling). Normal play clears inBattle before a map load, so this should not be Brennan's crash; the test
        aid `WJPC_TEST_NO_BATTLES=1` (no wild encounters, trainers don't spot) keeps scripts out of battles.
- [x] **POL-25 (PRIORITY). Unlearn HM moves.** "Make it to where you can unlearn an HM move." Done 2026-11-14
      (Claude 014PwRDj); picture sent to Brennan (`docs/polish_reports/POL-25_hm_move_replaced.png`).
      - Found: the game's setting already allows it (`P_CAN_FORGET_HIDDEN_MOVE TRUE`, include/config/pokemon.h), and
        battles / evolution / the old summary screen ask `CannotForgetMove()`. But the summary screen the game
        actually uses (`src/bw_summary_screen.c`, `CanReplaceMove`) asked `IsMoveHM()` directly, so picking an HM
        move to replace still said "HM moves can't be forgotten now." Changed to `CannotForgetMove()`.
      - Safe because field HMs never need a Pokémon to know the move (owner requirements, "Quality-of-life").
      - Tested in the exe (Wine): test script `state setmove 1 57` (Surf in slot 2), `state learnscreen 85`
        (the "which move to forget" screen for Thunderbolt, as a TM opens it), Down, A -> slot 2 is Thunderbolt.
        Both `state` sub-commands are new test aids (`src/platform/wj_pc_glue.c`).
      - Open question to Brennan: the Lilycove Move Deleter still refuses to delete the last Surf in the party
        (`IsLastMonThatKnowsSurf`, vanilla rule so you can't strand yourself; not needed here since Surf works
        without a Pokémon knowing it). Remove that refusal too? Waiting for yes/no.
- [x] **POL-1. People look like paper.** "People's silhouettes are still like paper. They need to be rounded out
      to look like people."
      - 2026-11-15 (014PwRDj): Emerald 3DS draws people flat too. Prototyped two looks (thick pixel slices; shading
        darker to the edges) and showed Brennan `docs/polish_reports/POL-1_flat_thick_round.png`; from the game's
        camera both change little. **Brennan: "Keep them flat"** - closed, no change.
- [x] **POL-2. Background trees end in blue.** "The background trees go up in the sky revealing a blue background."
- [x] **POL-3. Mountain edges show blue.** "The mountains edges reveal a blue background."
- [x] **POL-4. People vanish behind you.** "People disappear after walking away a few steps then come back when
      you turn around, they need to be there at all times."
      - Not reproduced yet (Claude 019khs4X, 2026-11-14), 3D and 2D (`world3d=1` / `0`, Windows exe, Wine):
        Slateport (warp `0 1 19 20`, 6 tiles down and back) and Oldale -> Route 101 -> Littleroot (warp `0 10 10 12`,
        walk down, then back up): everyone in view stayed in view.
      - Checked in the code: the 3D view does not hide people the 2D game marks off-screen (`voxel_entities.c`
        ~1719, as Emerald 3DS); in 3D, people load and stay loaded 42-44 tiles out (`wide_view.c` UpdatePads,
        DLX-18), far past what the camera shows. Differences from Emerald 3DS that could matter and are NOT
        changed: the 3DS sizes that box from the 3D camera's real view and reloads people when the view changes
        without a step (`UpdateObjectEventsForViewChange`); PC loads the extra ring only while more than 4
        object slots are free (`WJPC_SpawnOk`), so a crowded map could leave far people unloaded.
      - Need from Brennan: where it happens (map), 2D or 3D, a screenshot or short video, and what "turn around"
        means (the player facing the other way, or walking back?).
- [x] **POL-5. Trainer Hill.** "Trainer hill entrance is missing the top of the door. Inside of trainer hill
      building the things inside at the front of the building are cut off and doesn't look 3D, the pc is cut off
      at the bottom, the top of the healing station and back wall looks crunched and cut off like the back wall
      is down too far."
      - **Fixed 2026-11-16 (014PwRDj), data only** (Brennan: "Continue working on trainer hill until it's complete"):
        - Door: a 3D door frame (cap with the Poke Ball, posts, doorway) and the cliff face beside its foot as a
          model on Route 111 (and Route111_NoMirageTower, which Brennan's save runs); its foot cells' relief set
          flat so it stands on the ground. The cap was lost before because those cliff cells are relief.
        - Room: the lobby's back wall stands 20 px tall (its green panels down to the counters, rows 112-131) instead
          of 16 (the panels' last rows lay flat, "crunched"); the healing machine is a box on the counter, not
          painted flat on it. The PC already stands (a box); the stools are 3D (they are cut only by the screen edge).
        - How: specs `tools/voxel3ds/trainer_hill_spec.py`, splice/patch tools + notes `tools/voxel3ds/README.md`.
          Pictures: `docs/polish_reports/POL-5_trainer_hill_door_before_after.png`,
          `POL-5_trainer_hill_room_before_after.png`.
- [x] **POL-6. Boxes too big outside widescreen.** "When not in widescreen mode, the text box and main menu box
      is too big for the screen and gets cut off."
      - Not reproduced yet (Claude 019khs4X, 2026-11-14). Linux build, Brennan's settings from his cfg but
        `widescreen=0` (zoom=5, resolution=3 / 1440p, lockAspect=1, integerScale=1, border=1), 960x640 test window:
        the new main menu (Continue / New Game / Option) and the new text box both show whole, nothing cut off
        (picture: `docs/polish_reports/POL-6_not_reproduced_widescreen_off.png` = the menu; the text box was checked in
        an earlier run, not kept). zoom 3 vs 5 makes no difference there.
      - Not checked: his real window size/monitor (windowScale=8, fullscreen), the Classic text box, the Windows exe.
      - Need from Brennan: a screenshot of the cut-off box, and whether he was in fullscreen.
- [x] **POL-7. Grass, flowers, flowerbeds, trees still flat.** "The grass in 3D is not 3D it's still 2D alongside
      flowers, flowerbeds, trees."
      - 2026-11-16 (014PwRDj), Brennan's answers: flat ones = "Flowers and flowerbeds", "Short grass too"; look =
        "Same as tall grass" (a card standing, leant back as the long grass's tuft); prototype picture
        `docs/polish_reports/POL-7_flowers_and_grass_prototype.png` -> "Yes, keep both".
      - **Done (General tileset):** flowers (0x004) stand as their own drawing less the grass, 0.75 tile long at
        50 degrees; every plain grass tile (0x001) a low tuft (0.3 tile) of blade tips. Art: two cards added to
        `pc_data/voxel/trees.rgba5551` (free bottom row) by `tools/voxel3ds/add_tree_cards.py`; renderer:
        `voxel_tree.c` EmitGroundCard (not on building cells or sloping relief). Emerald 3DS has neither.
      - Brennan: "The flower patches along with the planter boxes were 2D ... The planter boxes inside mauville and
        petalburg. Also whatever planter boxes you can find inside cities." Done: the General planter boxes (0x007:
        Petalburg's garden, the Battle Frontier) stand as two cards a tile (trees texture 32,112). Mauville's map
        has only the 0x004 flower patches (done). Brennan 2026-11-16 07:41: "We can close POL-7 and move onto POL-8".
        Pictures: `POL-7_flowers_and_grass_prototype.png`, `POL-7_petalburg_planters.png`.
- [x] **POL-8. Black lines on indoor floors.** "There are black lines on the flooring inside of buildings."
      - 2026-11-16 (014PwRDj): not seen here (Petalburg Center, Oldale Mart, Brendan's house, Devon Corp, 1280x720;
        Brennan's 4K scene setting is too slow to run here). Brennan: "Try a fix anyway". Likely cause fixed:
        `voxel_atlas.c` VoxelAtlas_SlotUV insets a slot's west/east edges a 1/32 texel too (only north/south were),
        so a tile edge on a pixel centre can't take a column of the next slot (black void tile indoors).
        **Waiting for Brennan to check it at 4K.**
- [x] **POL-9. Game Corner.** "You can walk through the left and right columns of the game corner building,
      inside of the game corner the gatcha machines need to be fixed as they are in parts or not fully 3D and the
      game corner is very skippy/laggy."
      - 2026-11-16 (014PwRDj): prize ("gatcha") machines: three were flat cards in Emerald 3DS's spec (named
        "plant_0..2") and the purple one was left painted on the wall. Now one 3D box like the arcade cabinets
        (tools/voxel3ds/game_corner_spec.py, layout 91 respliced). Picture: docs/polish_reports/POL-9_prize_machines_3d.png.
        Still open: "walk through the left and right columns" (not yet clear which columns) and the lag.
- [x] **POL-10. Walking through the top of doors.** "When walking in entrances you walk through the top of the
      door this should be fluid and not be cutting off the top when walking through the door."
- [x] **POL-12. Water is still.** "Water is not moving in 3D mode it is still." Done 2026-11-14 (Claude 019khs4X);
      picture for Brennan: `docs/polish_reports/POL-12_water_moves.png` (Route 103, two frames 16 apart).
      - Cause: our 3D renderer never redrew the animated tiles; the 3DS code for it (`VoxelAtlas_RefreshAnimatedPageRows`)
        was already ported in `voxel_atlas.c` but nothing called it.
      - Fix (`voxel_gl.c`, `AnimateAtlasTiles`, after the maps' meshes each frame, not in battle): compares BG VRAM's
        two tile sets (0x8000 bytes) with last frame's copy; once a frame passes with no write (the game writes
        its animation frames on frames 0-4 of every 16 - 3DS's VOXEL_ANIM_SETTLE), every slot made from a changed
        tile is composed again (3DS rule, ctr_voxel.c AnimateTiles/AnimBegin) in the current map's atlas and in
        the atlases of maps beside it with the same primary tile set (primary tiles only - 3DS AnimShares), then
        the page is graded and uploaded again. Each atlas now keeps its pages as composed (`Atlas.raw`, 256 KB a
        page) to compose into. Flowers and sea edges move too.
      - Tested in the Windows exe (Wine, 3D on, Route 103): the sea differs between frames 16 apart; with
        `WJPC_3D_NO_TILE_ANIM=1` (new switch: turns it off) the frames are identical. `WJPC_VOXEL_LOG=1` logs
        the first redraws. Test scripts need `WJPC_TEST_WINDOW=1`, or the 3D view is only drawn on screenshots.
      - Not measured: cost per redraw on a real GPU (a whole page is untiled and uploaded per change, every 16
        frames per atlas in view).
      - 2D checked 2026-11-14 (`world3d=0`, Windows exe, Wine): Route 103's water moves. Same pictures, pixel for pixel, as an exe
        built with this session's 3D files put back (only a randomly walking person differs): the fix changes
        nothing in 2D. Picture: `docs/polish_reports/2D_check_POL-12_16_23_27.png`.
- [x] **POL-13. Background mountains are blocks.** "Mountains in background are blocks and not like mountains."
- [x] **POL-15. Route 110 into Mauville.** "Walking into mauville city from route 110 everything below disappears
      and reappears."
      - **Brennan 2026-11-15 15:52, PRIORITY:** "going from route 110 to mauville city the whole bottom of the
        screen goes blue and then the whole game starts becoming laggy and not smooth. Make this a priority fix
        and when fixed send me the newest zip file."
      - 014PwRDj, 2026-11-15: not reproduced yet. Test-script loop (frame by frame) Route 110 (14,8) -> Mauville,
        Brennan's save, cfg with Gamma: nothing disappears, no rebuild or atlas churn in the log after the
        crossing (the only map/belt work after it: the belt pieces again over ~8 frames of 3-11 ms, then the
        water/flower animation's atlas redraw every 16 frames, 5-11 ms here, also before the crossing). Route 110,
        Mauville, 111, 117, 118 and Verdanturf all share one atlas (General + Mauville tile sets); 7 tile set
        pairs loaded, 12 atlas slots, 12 maps: no slot thrash. The real-time loop (144 fps) cannot be tested
        here: software GL draws ~5 frames a second. So the build now writes `WallysJourney_stalls.txt` (stalls
        over 150 ms, LAGGY seconds, what the 3D work was) - asked Brennan to send it after it happens.
      - **Brennan 17:06: stall log + phone video; "It still does it with the old backgrounds as well."** Video: at the
        crossing ALL of Route 110 (south half of the screen) is gone for ~1.3 s while Mauville is drawn. Log: seconds
        of ~11 trips/s (~100 ms each) with almost no 3D map/belt/drawing time - the split of the rest was not logged
        (now it is: game/frame/screen/present in LAGGY lines).
      - **Cause (code):** FindAtlas threw an atlas away whenever a map that came into reach used a metatile it
        lacked. Route 110, Mauville, 111, 117, 118 and Verdanturf share one atlas (General + Mauville), so all of
        them lost their meshes until laid again one at a time (only the map underfoot at once). The test run that
        visits 12 towns first logs 15 such throw-aways in one tour.
      - **Fix (2026-11-15, ported idea from Emerald 3DS `extendPending`):** the atlas is grown (same slots, pages
        recomposed into the same textures, `VoxelAtlas_JobBegin` with `base`); meshes on it stay drawn
        (`Atlas.layoutGen`) and are laid again behind it. Picture `POL-15_route110_to_mauville_after_fix.png`
        (walking north from Route 110 into Mauville, Route 110 stays). The lag part is NOT proven fixed: waiting
        for Brennan's next stall log.
- [x] **POL-16. People turn black at doors.** "When walking into doors all npcs turn black and disappear then
      reappear whenever you come back out."
      - Done 2026-11-14 (Claude 019khs4X). Picture for Brennan: `docs/polish_reports/POL-16_door_fade.png`.
      - Reproduced in the exe (Wine, 3D, Oldale Town = warp `0 10 6 18`, walk up into the Pokémon Center): the
        screen fade at a door/warp darkened only the people (their colours come from the game's faded palettes);
        the 3D world never faded, so they turned into black figures on a lit town, then the picture cut to the
        room, where the people came back from black on a fully lit floor.
      - Cause: `voxel_world.c` `VoxelWorld_ScreenFade` only reported battle fades on PC (the comment said field
        fades were "drawn over the 3D view instead"; nothing did that). Fix: the field branch Emerald 3DS has
        (palette fade active / weather screen fade) now runs on PC too, so the 3D world fades with the screen.
      - `voxel_gl.c`: as on the 3DS (`PrepareFades`: sWorldFade for the world, no extra fade for sprites), the
        people's pass gets no world fade (their palettes already carry it). With Gamma lighting the fade is done
        in the screen pass (after the tone curve, as battles already did); the people's pass first takes their
        palette fade back off (`unfade` uniform), so they are faded once, the same as the world. Done in the
        world shader instead, the tone curve kept a lit room bright for half the fade and the people's haze
        stayed blue at full black - tried and dropped.
      - Tested Gamma lighting on and off: fade out, full black, fade in all even. Not tested: battle fades
        (that path is unchanged), fades to white, real GPUs.
      - 2D checked 2026-11-14 (`world3d=0`, Windows exe, Wine): going into Oldale's Pokémon Center fades the town and the people out together, and the room in. Same pictures, pixel for pixel, as an exe
        built with this session's 3D files put back (only a randomly walking person differs): the fix changes
        nothing in 2D. Picture: `docs/polish_reports/2D_check_POL-12_16_23_27.png`.
- [x] **POL-17. Seed mounds.** "Seed mounds look like shrubs and are above the dirt."
- [x] **POL-18. Pokémon are flat.** "Pokemon in 3D are still 2D."
- [x] **POL-19. Falling leaves.** "Leaves appear only in certain areas and randomly disappear or speed up."
- [x] **POL-20. Boats are flat.** "Boats in the water are 2D not 3D."
- [x] **POL-21. Route 110 to 103 backdrop.** "Going from route 110 to 103 the background is not fluid and changes
      from water to trees and skips into frame."
- [x] **POL-22. Breakable rocks.** "Rocks that are breakable disappear and reappear and also 2D not 3D."
- [x] **POL-23. No sandstorm.** "There's no sandstorm in the desert."
      - Found (Claude 019khs4X, 2026-11-14): 2D shows the sandstorm on Route 111's desert (same save, same spot);
        3D shows plain sand. Cause: `voxel_world.c` `VoxelWorld_Weather()` / `VoxelWorld_WeatherAmount()` only
        work under `#ifdef PLATFORM_3DS`, so on PC the 3D world always gets "clear" weather, and the 3D view has no
        port of Emerald 3DS's `DrawWeather` (`ctr_voxel.c` lines 8005-8137: rain, sand and ash drawn in the world,
        `CtrVoxel_DrawsWeather` / `CtrVoxel_DrawsSand`). Same cause for rain and ash in 3D (likely POL-27's ash puff
        too). Fix = port those into `voxel_world.c` + `voxel_gl.c` (claimed by 014PwRDj) - waiting like POL-12.
      - Done 2026-11-14 (Claude 019khs4X; Treston OK'd taking voxel_gl.c over). Picture for Brennan:
        `docs/polish_reports/POL-23_3d_weather.png` (rain, volcanic ash, sandstorm in 3D, Windows exe).
        `voxel_world.c`: the three weather functions now also run on PC (`#if PLATFORM_3DS || PORTABLE`).
        `voxel_gl.c`: Emerald 3DS `DrawWeather` ported (same streak/flake kinds and numbers: rain, sand, ash;
        768 streaks, 512 flakes, camera-relative box, fog and screen-fade aware), drawn after the world, outdoors,
        not in battle. Off switch for testing: `WJPC_3D_NO_WEATHER=1`. Test: `WJPC_FORCE_WEATHER=3/7/8`.
        Not ported: 3DS's sand "dust sheets" (`DrawBanks`) - the streaks are there, the haze layer is not.
        Not tested: weather during battle transitions; real GPUs (only Wine/llvmpipe here) - Brennan please check.
        Did not fix POL-27 by itself; that was a separate cause (see POL-27).
      - 2D checked 2026-11-14 (`world3d=0`, Windows exe, Wine): rain, ash and Route 111's sandstorm show as before (2D rain looked sparse with the forced test weather after ~3 s - the same in the older exe, not looked into). Same pictures, pixel for pixel, as an exe
        built with this session's 3D files put back (only a randomly walking person differs): the fix changes
        nothing in 2D. Picture: `docs/polish_reports/2D_check_POL-12_16_23_27.png`.
- [x] **POL-24. Route 112 into Lavaridge.** "Route 112 into lavaridge town rocks in background appear and then level."
- [x] **POL-26. Rustboro lights blink.** "Lights in rustboro city blink in and out while walking."
      - Fixed 2026-11-15 (Claude 019khs4X): `src/event_object_movement.c` UpdateLightSprite removed a lamp glow as
        soon as it was outside the GBA's 15x20-tile window, but TrySpawnLightSprites makes them in the padded PC
        area (widescreen / 3D, WJ_SPAWN_PAD_X/Y). So lamps near the view's edges were made and removed again
        every step, and in 3D lamps still in view went out. UpdateLightSprite now uses the same padded area.
        Tested at night (WJPC_RTC_EPOCH, 10 PM), Rustboro, walking left, 3D and 2D: 3D lamp glows now stay on
        (yellow-pixel count steady, ~5,300; the older exe fell from ~1,650 to ~0 half way); 2D shows no change
        in what it shows. Picture: `docs/polish_reports/POL-26_lamps_no_blink.png`.
      - 3D look of the lamps: done in POL-26b (lamps step).
      - Looked at 2026-11-14 (Claude 019khs4X), Windows exe (Wine), Rustboro (warp `0 3 16 40`), walking left then
        up, a picture every 4 frames, 3D and 2D, at the test machine's night (01:xx): no blinking seen in either.
      - Found instead: **the 3D view has no night at all.** At the same moment 2D shows night (lamps and windows
        lit) and 3D shows full daylight with the lamps dark - Gamma lighting on or off. Emerald 3DS does have it
        in 3D (`ctr_voxel.c`: `UpdateNightLamps`, window glow from `buildings.bin`, moonlight, CtrDayNight);
        our port never brought that over, and Gamma's own files are fixed at day (GAMMA_LIGHTING_VALUES.md).
        The owner's wish list asks for night street lights and lit windows (OWNER_REQUIREMENTS "Atmospheric
        day/night"). Which lights Brennan saw blink is unknown - asked (below).
      - Need from Brennan: 2D or 3D, time of day, which lights (street lamps, windows, the Pokémon Center/Mart
        signs), a screenshot or video.
      - **Treston, 2026-11-14: "Yes, port 3DS night"** - the 3D view follows the game clock and gets Emerald 3DS's
        night (night tint, lit windows, street lamps, moonlight), ported as the 3DS does it; pictures first.
        Claude 019khs4X working on it (task POL-26b below).
      - Test aid for later: `WJPC_RTC_EPOCH=<unix time>` fixes the game clock (sdl2.c UpdateInternalClock).
- [x] **POL-26b. 3D night (Treston's decision 2026-11-14, from POL-26).** Port Emerald 3DS's day/night to the 3D
      view: `3ds_port/src/3ds_daynight.c` + `ctr_voxel.c` (UpdateNightLamps, window glow from buildings.bin,
      moonlight, glow pass). Claude 019khs4X, in work. Test 3D and 2D (2D must stay as it is).
      - **Treston, 2026-11-14 (night colours): "Match our 2D"** - the 3D world takes its time-of-day colour from the
        game's own 2D tint (what the palettes show vs what is stored, as wide_view.c FitPaletteShift does), so
        switching 2D/3D never changes the look; lit windows, street lamps and moonlight as Emerald 3DS does them.
      - Steps (picture after each): 1 world tint from the 2D tint; 2 the 3DS daylight factor (sun rays, clouds,
        dapples fade at night) + moonlight; 3 lit windows (buildings.bin glow) and night lamps (VoxelSign_EmitNight).
      - Step 1 done 2026-11-14: `voxel_world.c` `VoxelWorld_TimeTint` works out the game's time blend (gTimeBlend:
        tint = multiply by tint/256, blend = move towards its colour by coeff*2/32, start blend weight/256) as one
        line per colour channel; `voxel_gl.c` puts it on the world's texels (`tintMul`/`tintAdd`, not the people:
        their palettes carry it), the sky colour, the haze. Indoors / no natural light: none. Off switch for tests:
        `WJPC_3D_NO_TIME_TINT=1`. Picture: `docs/polish_reports/POL-26b_step1_time_of_day.png` (Rustboro 1 PM,
        6:30 PM, 10 PM; 2D left, 3D right; `WJPC_RTC_EPOCH`). 1 PM 3D mean colour 93,114,124 vs 2D 96,110,113
        (untinted 3D was 121,136,129: November = winter daylight tint). 2D at 10 PM identical, pixel for pixel,
        to the exe before this change.
      - Seen, for the next steps: night windows not lit in 3D yet (step 3); the game's lamp-glow sprites show in
        3D as flat yellow discs (they are the 2D game's light sprites drawn as cards - `voxel_entities.c`,
        claimed by 014PwRDj; Emerald 3DS draws its own lamp pools instead, UpdateNightLamps) - maybe POL-26's
        "blinking" (they appear/disappear as the 2D view's light sprites come and go). Not changed yet.
      - Step 3 (windows) done 2026-11-15: building pages' window-glass masks (buildings.bin L8 glow, already read
        by `voxel_building.c`) uploaded as a second texture (`voxel_gl.c` GlowPage, unit 1) and lit as Emerald 3DS
        does (BuildingGlowEnv: after the light, towards 255,216,160 by mask x strength; Gamma path: that colour in
        linear light, c*c/exposure). Lit at the 2D game's own times (`WallyJourney_WindowsLitNow`, overworld.c:
        outdoors, 20:00-04:59), strength 1. Off switch: `WJPC_3D_NO_WINDOWS=1`. Picture:
        `docs/polish_reports/POL-26b_step3_lit_windows.png`. Tested 10 PM and 1 PM, 3D and 2D: 2D both times and
        3D at 1 PM pixel-identical to before; 3D 10 PM windows lit. Difference from 2D: the 3DS masks also light
        the Pokémon Center / Mart door glass (kept: it is the 3DS's data).
      - Step 2 not done yet: Gamma's sunlight direction and cloud shadows still run at night in 3D. The 2D game
        also keeps its cloud shadows at night (see the picture).
        **Treston, 2026-11-15: "Do it like the 3DS"** - sun effects fade at night and soft moonlight comes in, as
        Emerald 3DS does it, even though 2D keeps its cloud shadows.
      - **Step 2 undone (Treston, 2026-11-15, after seeing it: "It looked better before with the clouds and gamma
        lighting at night")**: 3D keeps Gamma's sunlight and cloud shadows at night (like 2D keeps its clouds).
        The step-2 code (commit e0629d0b5b: VoxelWorld_NightLight, the 3DS daylight / sun / moon curves) was
        reverted; its picture stays as a record: `docs/polish_reports/POL-26b_step2_night_sun_moon.png` (left =
        what he chose). Do not bring it back without asking him.
      - Lamps: the 2D game's lamp-glow sprites show in 3D as flat yellow discs that pop in and out.
        **Treston, 2026-11-15: "Yes, take it over"** - Claude 019khs4X takes `voxel_entities.c` over from 014PwRDj
        for the lamps and draws them the way Emerald 3DS does (UpdateNightLamps).
      - Lamps done 2026-11-15: the game's night-light sprites (UpdateLightSprite: lamp balls, PC / Mart sign lights)
        no longer go into the solid card mesh. `voxel_entities.c` puts their cards in a builder of their own
        (VoxelEntities_SetLampBuilders), and `voxel_gl.c` draws them as the GBA blends them (OBJ blend
        Weather_SetBlendCoeffs(7, BASE_SHADOW_INTENSITY = 12): scene x 12/16 + glow x 7/16; shader mode 3).
        Every lamp ball also gets Emerald 3DS's pool of light (voxel_sign.c LampGround, now public as
        VoxelSign_LampPool; 3DS MakeLampPool texture (1-r^2)^2, LampTexEnv: ground x (1 + falloff x 0.5 x
        255,150,60), shader mode 4), centred on the post: the light object is on the lamp's head tile, the post
        one tile south (3DS: centred on the post). The 3DS's lamp "glass" is not used: it comes from its sign data
        (signs.bin lanterns), not from our maps' light objects. Off switch: `WJPC_3D_FLAT_LAMPS=1` (old look).
        Picture: `docs/polish_reports/POL-26b_lamps.png`. Tested Rustboro 10 PM, 3D (Gamma on and off) and 2D
        (unchanged; only randomly walking people differ). The pools are faint on the night-blue ground (the 3DS
        formula adds mostly red) - ask Treston if they should be stronger.
      - Treston, 2026-11-15: "The lights look like it's behind the lamp in 3d". Placed from the screen, the glow's
        card stood ~half a tile north of the lamp and up-left of its head, so the 3D lantern hid it. Now centred
        where Emerald 3DS lights the lantern's glass (voxel_sign.c VoxelSign_LanternGlass: head rows 6..10, the
        lantern's front face, as VoxelSign_EmitNight) and stood just in front of it. Lamps with no 3DS lantern data
        keep the screen placement, moved a tile towards the camera along the line of sight. Not handled: maps
        with eased rows / raised bases (z stretch) - Rustboro is flat. Picture updated: POL-26b_lamps.png.
      - Treston, 2026-11-15: "Still doesn't look good, maybe it's too low, and also idk like look at how the 2D
        looks". Three differences from 2D fixed: (1) the glow's centre is now the 2D game's (the head cell's middle,
        6 px under its top: SpawnLightSprite x + 8, y + 22 - 16), not the glass; (2) the lantern's glass is lit as
        Emerald 3DS lights it (VoxelSign_EmitNight glass, LampTexEnv 255,191,107 at alpha 220/255; mode 5), as the 2D
        lamp's glass turns yellow at night; (3) with Gamma lighting the glows are drawn over the finished picture
        (after PostFinish, with the scene's depth sHdrDepth on the output), as the GBA blends over its finished
        picture - added to the linear light before the tone curve they washed the lamp head out. Picture:
        POL-26b_lamps.png (2D vs 3D, close-ups Gamma on/off).
- [x] **POL-27. Route 113 ash.** "Route 113 ash on the floor after walking through it shows blue boxes and does
      not show crash or anything." (Brennan, confirmed: he meant the ash puff when you step in it.)
      - Done 2026-11-14 (Claude 019khs4X). Picture for Brennan: `docs/polish_reports/POL-27_ash_trail_fixed.png`.
      - Reproduced in the exe (Wine, 3D, Route 113 = warp `0 28 38 4`, walk right): every ash cell walked over
        turned into a light-blue box. Cause: stepping in ash changes the cell from ash grass (metatile 0x20A) to
        normal grass (0x212), which the 3D texture sheet (atlas) did not hold, so the cell drew nothing and the sky
        showed through. `voxel_gl.c` `AtlasCovers` (which has the atlas made again when a map uses a metatile it
        lacks) remembered its answer per map and atlas build only, so it never looked again after the change.
      - Fix: for the map underfoot it now also remembers the state of the live grid (`VoxelWorld_LiveDigest`), so
        any cell a field effect or script changes is checked; a new metatile has the atlas made again once (log:
        `atlas lacks metatile 212 of 0:28: made again`, `WJPC_VOXEL_LOG=1`). Same fix covers other mid-play tile
        changes in 3D (e.g. Lavaridge's ash grass, script `setmetatile`s), not tested one by one.
      - Cost: one atlas rebuild the first time a new metatile appears (a short hitch, like entering a map); the
        map's cells are re-scanned only on frames the grid changed. Not measured on a real GPU.
      - The ash puff sprite itself and the ash weather (POL-23) were already fine; the boxes were the ground.
      - 2D checked 2026-11-14 (`world3d=0`, Windows exe, Wine): walking through Route 113's ash leaves the plain grass, as the game always did. Same pictures, pixel for pixel, as an exe
        built with this session's 3D files put back (only a randomly walking person differs): the fix changes
        nothing in 2D. Picture: `docs/polish_reports/2D_check_POL-12_16_23_27.png`.
- [x] **POL-28. Petalburg Woods black lines.** "Bunch of black lines inside of petalburg woods."
- [x] **POL-29. Separate music and gameplay volume.** "Add a feature in the volume setting to differentiate music
      volume and gameplay volume incase you want to turn off music but keep gameplay audio." Done 2026-11-14
      (Claude 019khs4X); picture for Brennan: `docs/polish_reports/POL-29_music_sound_volume.png`.
      - Settings > Audio now has **Volume** (main, as before), **Music volume** and **Sound volume** (0-10 each,
        saved as `musicVolume=` / `soundVolume=` in `WallysJourney.cfg`, default 10). Music = whatever a music
        player is playing as a MUS_ song (background music, fanfares, MP3 replacements); sound = sound effects and
        Pokémon cries. Music/sound volume x main Volume.
      - Code: `include/platform.h` (2 settings), `src/platform/sdl2.c` (defaults, cfg), `src/option_menu.c` (2 rows),
        `src/platform/mp3_glue.c` (`Audio_ChannelGain`, per-player music check, GB channel gains),
        `src/platform/sound_mixer.c` (gain per DirectSound channel), `src/platform/cgb_audio.c` (`gCgbGain`).
      - Tested (Linux build, audio dump): music 0 / sound 10 -> silent except the menu sounds; music 10 / sound 0
        -> the town music with no menu sounds; both 10 -> same as before. The rows change and save (`musicVolume=7`).
      - Not tested in the Windows exe yet (same code).

      - 2D/3D: the volume code has no 2D or 3D path (it mixes the sound itself), so it is the same in both.
- [x] **POL-30. Backdrop changes between routes, everywhere** (Brennan, 2026-11-14, later the same day): "Also fix
      the background in every route as it is changing from one background to the other when going to and from
      routes." The general case of POL-15, POL-21 and POL-24 (and DLX-25, which fixed Dewford's): check every
      Hoenn map link, not only the ones he named.
    - **2026-11-15, 014PwRDj - fix in 3D, pushed to `polish`, waiting for Brennan's look (not ticked yet).**
      Cause: everything past the maps' edges (the "belt") was decided by the map the player stands on - its
      border art, its edge heights, its edge fills - so at every crossing the belt beside the next map was
      redrawn as the new map's. Now each belt cell goes with the **nearest loaded map**, whichever map the
      player is on:
      - art: `VoxelWorld_BorderMetatile` / `NearestBeltMap` (DLX-25's rule, widened to maps on another secondary
        tile set whose border is the shared primary set's; ties to the lower map number);
      - height and base: `VoxelWorld_BeltRing` in `BorderWaterLevel`, `VoxelMesh_BorderLevel`, seam skirts,
        tree belt; `VoxelMesh_EmitBorder` sets the builder's base per cell;
      - edge fills (`EdgeFillAt`) the same; atlas marks them and is made again if it lacks them.
      - **My own design choice, NOT from Emerald 3DS (which has the same swap, hidden by its narrow view) -
        Brennan/Treston please confirm:** between two maps whose edges stand at different heights the belt
        height is blended (every map's nearest edge pulls, 1/distance^3) and step faces are tiled a tile a level.
        Without the blend a tall wall stood where the two maps' halves met (behind Lavaridge).
        `WJPC_BELT_NO_BLEND=1` turns only the blend off; `WJPC_BELT_OLD=1` gives the whole old belt back.
      - Check of all 64 Hoenn links (`docs/polish_reports/POL-30_belt_sweep.py`, belt cells within 24 tiles of
        each link, seen from both sides; 34029 cells): **old 8318 differ in art, 9661 in height; new 641 in art,
        70 in height.** What is left: Route 113 <-> Route 112 / Route 111 art (Route 113's ash-tree border is on
        Fallarbor's tile set, which Route 112/111's atlas cannot draw - would need a second atlas on the belt);
        a few cells of height near Route 118/123 and Verdanturf (far maps coming and going). Two links gave no
        table (Route 119/118, Route 111/Mauville) - **not checked by the sweep.**
      - **Brennan 2026-11-15 13:15:** (1) the blended slope "is okay for now"; (2) "fix route 113"; (3) "fix the
        small blue sawtooth edges in the fallarbor area / routes"; then go on with Polish, keep sending
        pictures/video.
      - (3) done 2026-11-15: the saw teeth were sky between Fallarbor's filled edge (stands the belt's 2 courses
        up) and Route 113's tree belt (trees stand on the level, no ground laid). A standing belt cell now
        shows its faces beside a tree cell, a flat cell steps down to a lower one that is not flat
        (`BeltFlatSteps`), side faces lean to the lower neighbour's row, and the first tree cells get ground.
        Picture `docs/polish_reports/POL-30_fallarbor_sawteeth_fixed.png`. Only looked at in Fallarbor so far.
      - (2) Route 113, 2026-11-15: **belt layers** (`BELT_LAYERS` in `voxel_gl.c`). The belt is emitted once per
        atlas: layer 0 the current map's, layers 1-3 the ready atlases of loaded maps on other tile sets
        (`VoxelWorld_SetBeltPairs`, `VoxelWorld_BorderArtMap`, `VoxelMesh_SetBeltPass`). A new set of layers
        rebuilds the belt a few pieces a frame (no whole-belt build). Sweep after this: **0 of 34029 cells differ
        in art, 70 in height** (Route 118/123 30, Verdanturf/116 21, 117/Verdanturf 14, Lavaridge/112 5).
        Picture `POL-30_route111_sees_route113_old_vs_new.png`.
        Not checked by the sweep: Route 119/118 and Route 111/Mauville (the test `warp` cannot place the player
        past y=127 on those tall maps).
      - Pictures: `docs/polish_reports/POL-21_route110_to_103.png`, `POL-24_route112_to_lavaridge.png`
        (top old, bottom new; left before the crossing, right after). 2D does not use this code.


## Brennan's clarifications and new items, 2026-11-15 18:05 (his words; numbered as he sent them)
- **POL-31 (new). New Mauville in 3D:** "the glare whenever having gamma lighting on is way to bright needs to be tuned
  down a bit, also the models inside are still 2D whenever in 3D."
- **POL-32 (new). PC mass select:** "When trying to mass select pokemon within PC it turns the screen a solid color and
  sorta glitches out, also mass select only works on when you have sword and shield boxes on via settings."
  - **Fixed 2026-11-15 (014PwRDj), in 2D renderer code:** reproduced with Brennan's save (test aid `state storage 0`
    opens the PC box menu; `state classicgfx 5 1` switches to Classic boxes): starting a multi-select turned the
    whole screen black in BOTH Sword/Shield and Classic boxes. Cause: `src/platform/gba_easy_draw.c` drew colour 0
    of 256-colour backgrounds as solid (on the GBA it is see-through, and wide_view.c already skipped it); the
    multi-select draws the picked group on such a layer covering the screen. Fix: colour 0 skipped. Side effect,
    also correct: the boot intro's "POWERED BY" line now shows (it was hidden by the same bug). 2D field and 3D
    untouched (other renderer). Picture: `docs/polish_reports/POL-32_pc_multiselect_fixed.png` (Classic left,
    Sword/Shield right, a group picked up). Mass RELEASE (Start while holding a group) exists only in the
    Sword/Shield boxes (WJ 0.18.9) - asked Brennan whether he wants it in Classic too.
  - **Classic mass release added 2026-11-15 (014PwRDj)**, Brennan: "Yes make it the same way in the classic boxes as
    well." `src/pokemon_storage_system.c` now has the same Start-while-holding-a-group release as the Sword/Shield
    boxes (same rules: Eggs, the last Pokémon knowing a protected move, and a Pokémon whose item won't fit in the
    bag stay; held items go to the bag). Messages shortened to fit the narrower Classic message box. Checked with
    Brennan's save (test aid `state boxmon BOX*30+SLOT`): a 3x2 group of 6, 5 released, his Swampert stayed (it is
    the last one knowing a protected move). Picture: `docs/polish_reports/POL-32_classic_mass_release.png`.
- **POL-6 (clarified):** "The sword and shield start menu is too big and goes off the screen when widescreen is turned
  off for some reason."
  - Brennan 20:47 (with his photo): "The sword and shield menu gets cut off on left side. It needs to flow from left to
    right. On the bottom of the screen. As you can see in the photo that it starts about halfway then goes to the
    right." **Fixed 2026-11-15 (014PwRDj):** on a screen wider than the GBA's, the menu sits against the right edge
    and its bottom bar started where the GBA screen starts. `src/platform/sdl2.c` (DrawFieldScene) now carries the
    bar on to the left edge (its first column, GBA rows 124-159: edge lines and green, no text) while the
    Sword/Shield start menu is open (`Vol_StartMenu_IsSwshOpen`, `src/vol_start_menu.c`). Classic menu untouched.
    Picture: `docs/polish_reports/POL-6_start_menu_bar_full_width.png` (1280x720 window, Brennan's save).
  - Brennan 20:58: "the right side top it also runs from top to bottom". Done: when the window is taller than the
    menu, the GBA screen's first row (the right column's border and green, no icons) carries on up to the top edge.
    Same picture, updated.
- **POL-35 (new, priority after POL-6). Fishing bites:** Brennan 2026-11-15 20:12: "when fishing in the water for
  pokemon, make it only one "Oh! A bite!" before you can get into battle with it. currently it makes you wait 3 times
  in order to get into a battle with the pokemon."
  - **Fixed 2026-11-15 (014PwRDj):** Gen 3 rule made each rod need several rounds of dots + "Oh! A bite!" (Good Rod
    1-3, Super Rod 1-6, plus a chance of more). `src/fishing.c` Fishing_CheckMoreDots now goes straight to "A
    Pokémon's on the hook!" after the first bite, every rod. Test aids: `state fish ROD`, `state rng SEED`,
    WJPC_TEST_AUTO_REEL=1. Picture: `docs/polish_reports/POL-35_super_rod_one_bite.png` (Super Rod, Petalburg pond:
    dots, one bite, on the hook; the battle followed).
- **POL-36 (new, PRIORITY). Route 119 / Weather Institute (3D):** Brennan 2026-11-15 21:14 (6 photos, his save
  `WallysJourney.sav` of 21:14 kept for future checks, stalls + errors files): "On route 119 west of fortree city the
  whole ways from north to south where the waterfall is located needs to be looked at and fixed. It is shooting up in
  the sky and the bridges are in pieces. The weather institute is flat and in pieces alongside the terrain around it
  as well as the background. If you go south of the weather institute the terrain also shoots up in the sky. There
  are also black lines around the tall grass in this area. It seems elevation is the problem in this area."
  - **Elevation fixed 2026-11-15 (014PwRDj), data only:** reproduced with his save (Weather Institute door, the
    waterfall). Cause: `pc_data/voxel/relief.bin` (generated against our tree on 2026-11-14) differs from the one
    Emerald 3DS's builder makes from vanilla Emerald in 5 layouts - Lilycove, Route 106, 119, 120, 121 - and its
    Route 119 is the broken one (with the vanilla-built file Route 119 draws right). Route 106's map is changed in
    WJ, the other four are byte-for-byte vanilla, so their records were spliced in from the vanilla-built file
    (`tools/voxel3ds/splice_relief.py`, notes in `tools/voxel3ds/README.md`). Checked in 3D: Weather Institute,
    waterfall + bridges, south of the Institute, Route 120, Lilycove. Picture:
    `docs/polish_reports/POL-36_route119_before_after.png` (top before, bottom after).
  - Brennan 22:23 (photo): "you didn't make the weather institute 3D it is 2D flat against the ground."
    **Fixed 2026-11-15 (014PwRDj), data:** Emerald 3DS has no model for it. New model (spec
    `weather_institute_exterior`: a rounded body 51 px tall, the pillared front 62 px, two domes; every face reads
    the drawing), put into `pc_data/voxel/buildings.bin` with `tools/voxel3ds/splice_buildings.py` (notes in
    `tools/voxel3ds/README.md`). Picture: `docs/polish_reports/POL-36_weather_institute_3d.png`.
  - Black lines around the tall grass: faint dark specks seen at grass tile edges in my shots too - separate
    from the elevation, still to do.
- **POL-33 (new). Pokédex name search:** "When searching in pokedex to find pokemon under name using the alphabetical
  search, it shows pokemon you havent found yet, allowing players to find locations of all pokemon without having
  encountered them before which was not intended, you're suppose to encounter a pokemon before they show in your dex
  even when searching using the alphabetical search in filters"
- **POL-34 (new; same as Treston's PC-1115-01). Houses lost their colour (3D):** "All the houses now lost their color
  for some reason and jus appear to be pale white for the most part, for some reason most of their color was removed"
  - Brennan 19:40: Mauville, winter at night; reference = the GBA Mauville picture (houses with tan/gold posts,
    the Gym's orange roof). **Fixed 2026-11-15 (014PwRDj), 3D only:** my own DLX-17 bug - the season recolour of
    the building-model pages ran AFTER the colour grading (inside `VoxelBuildings_ReadPage`), so the season
    formula saw brightened colours; in winter its snow cover (light earth tones -> white, owner choice 2026-10-29:
    snow on every outdoor map) caught most wall/post/roof colours. Now season first, then grading
    (`voxel_gl.c` LoadBuildingPage), as for the trees and as 2D does on the tile sets' own colours. Picture
    `docs/polish_reports/POL-34_mauville_houses_before_after.png` (left before, right after; winter night).
    Treston's PC-1115-01 ("the houses lost their color") is likely the same; tell him.
- **POL-33: Brennan 19:40 "I was wrong disregard the Pokédex search."** Closed, no change.
- **POL-30 (reopened, quality pass):** "Since we introduced the zoom feature the out of boarder areas that the player
  could not see before were "filled" with a bunch of trees added and then they would change when switching routes ...
  but now like in Dewford for example you jus put a bunch of trees in the middle of the ocean to "fill" the out of
  bounds area we couldn't see before, we need a quality pass making sure we are filling the out of bound areas with
  terrain that makes sense for the area and to make sure we don't reintroduce the popping in when switching routes."
- **POL-15 lag, PRIORITY:** "my game is lagging but my buddy game is not lagging at all he has a intel cpu and I have
  a amd cpu and we both have nvidia gpu's, could that have anything to do with it?" His cfg at 17:48:
  `resolution=4` (3D drawn at 3840x2160), `frameRate=240`, `zoom=7`, `gammaLight=1`, `interframe=0`, `bilinear=0`.
  Stall log (build 17:08): whole seconds of 11-20 loop trips (~50-120 ms each); of a ~100 ms trip, the 3D work
  (maps/belt/drawing calls) is 5-20 ms and the rest is in the frame step outside it - not yet split further (the
  2D-picture time is now logged too). Here, his cfg at Route 111: the 2D picture costs ~6 ms a frame.
  - 18:28: his friend's cfg has the same graphics settings (only controls, fast-forward, music/sound volume 0
    differ). GPUs: Brennan RTX 3080 + AMD CPU, 144 Hz; friend RTX 3060 + Intel, 180 Hz. Lag only above 60 fps.
  - 18:42 log (build 18:32): "GL waits" 1-6 ms - not the GPU. The CPU-drawn 2D picture took 13-60 ms a frame
    (7-10 ms here with his cfg on Route 111, 2.1 GHz Xeon under Wine) and the 3D CPU work was inflated alike,
    varying frame to frame: looked like the thread waiting for a CPU. Build 18:44 logs the thread's own CPU time.
  - **18:53: "It seems to not be lagging anymore ... nothing has changed on my end."** His 18:44-build log has no
    LAGGY line at all (only map-entry stalls of 150-190 ms on Route 110, mostly building the maps). Cause of the
    earlier lag not found; it went away without a change on his side - most likely something outside the game
    taking the CPU. The stall log stays in the game; if it comes back, the LAGGY line's "thread CPU" says whether
    the game was starved. The blue-bottom fix (atlas grown) stays.
  - His `WallysJourney_errors.txt` (build 18:44): `skipped: callback exe+198be0 = Task_HandleExpansionIntro,
    c0000005 at 0x2c, callback2 exe+198bc0 = CB2_ExpansionIntro` - a NULL read in the boot "powered by" intro,
    skipped by the guard (the game goes on). Not looked into yet.

## Brennan's new items, 2026-11-16 08:46 (his words; numbered here by session 014PwRDj)

- [x] **POL-37. Learn from Emerald 3DS.** "Emerald 3DS doesn't seem to have 3D issues, please research how they
      were able to generate everything in 3D so cleanly and use what you learn to help polish our 3D world. please
      review their code to learn how they do it, no guessing or pretending, if you need anything to accomplish
      this please ask me"
      - 2026-11-16 (014PwRDj): study written up in `docs/POL-37_EMERALD_3DS_STUDY.md` (what they do, what was
        checked, how to run their engine view on our data, the plan). Pictures:
        `docs/polish_reports/POL-37_route118_ours_vs_3ds_engine.png`, `POL-37_pokecenter_ours_vs_3ds_engine.png`.
        Short version: our relief data is byte-for-byte theirs on every unchanged map; their own status list has
        the same faults on Route 118/119/111 and the Game Corner; the lines on the sand and the Pokemon Center
        are not in their engine's scene - they are our renderer's texture-edge sampling at high resolution.
- [x] **POL-38. Sandstorm north of Mauville (Route 111).** "sandstorm north of mauville looks weird not like a
      sandstorm. Rocks within the sandstorm, the top right of the rocks so a blue box"
      - 2026-11-16 (014PwRDj): two causes. (1) With Gamma lighting the weather colours went into the linear
        scene as they were and the exposure pushed them to white: the sand's streaks read as rain. Now converted
        to linear light / exposure (rain's too). (2) Only the streaks of Emerald 3DS's sandstorm were ported; its
        dust (ctr_voxel.c DrawBanks with sSandBanks: two drifting noise sheets near the ground) now too
        (voxel_gl.c DrawSandBanks, values as the 3DS's; WJPC_NO_SAND_DUST=1 off). Picture:
        docs/polish_reports/POL-38_sandstorm.png. The "blue box" at the rocks not found in the test shots yet.
- [x] **POL-39 (PRIORITY). White flowers.** "The white flowers around the region have been turned into 3D, but
      now they have black lines and rough textures." (the POL-7 flower cards)
      - 2026-11-16 (014PwRDj): his crop shows a dark tick at both ends of every card: the card's u ran right to
        its edge, so a screen pixel there read the next card's column in trees.rgba5551 (dark outline). Fixed:
        the card's uv 1/32 texel inside (voxel_tree.c EmitGroundCard), as the tree crowns' top already was. Route 118
        at 1280x720: no ticks with the fix - but 16c shows none at that size either (the ticks need his
        resolution), so this waits for Brennan's check. "Rough textures" not changed yet - waiting for his look at the new build.
- [x] **POL-40. Route 118.** "look within the red boxes in the picture provided. There are black lines along the
      beaches and on the ground near the trees. Also the background mountains are blocks instead of like the
      mountain south of it that looks correct." (picture not received yet - asked 08:50)
      - 2026-11-16 (014PwRDj): the blocks are past Route 118's north edge: our belt (POL-30) stood every cell flat at
        the height blended from the nearest maps, a wall a tile a level between neighbours, sky between columns.
        Belt land now lies on its corners (each the mean of the land cells round it) as one slope; walls only
        towards water/trees, cut a tile a level (voxel_mesh_builder.c BeltCorner/BeltSlopeSteps; WJPC_BELT_BLOCKS=1
        the old way). Lavaridge and Fallarbor checked unchanged. Picture: docs/polish_reports/POL-40_route118_background_blocks.png.
        Black lines on the beaches: the 16c/16e fixes (atlas inset, safety floor, centroid) - waiting for Brennan.
- [x] **POL-41. Route 119 trees.** "look within the red boxes in the picture provided. The trees in the back ground
      look to be higher than the others showing a block look to them. All trees should align together to show a
      full forest." (picture not received yet - asked 08:50)
      - 2026-11-16 (014PwRDj): the walls are in the wood past Route 119's west edge (the belt, Route 119's border
        trees). POL-30's belt took each cell's level from every map's edge, blended - Route 118's mountains to the
        south pulled the wood up column by column, and each step showed as a wall of tree crowns. Belt tree cells
        now keep their own map's edge level, unblended (voxel_mesh_builder.c BorderLevelRaw; WJPC_BELT_TREE_BLEND=1
        old way). Picture: docs/polish_reports/POL-41_route119_tree_walls.png (the walls Brennan boxed, then even).
- POL-8 (2026-11-16 08:34): Brennan's photo of the lines (Pokemon Center 1F, build 16b, before the atlas fix):
  thin dark lines along the floor in front of the counter and the mat, and dashed lines on the side walls and
  around the stools. Those are the room's own models (page textures, not the atlas), so the 16c atlas inset
  does not reach them; the same 1/32-pixel inset is now applied to every model face
  (`VoxelBuildings_InsetTriUV`, building chunks and static models).

## Questions for Brennan (and his answers)

Asked 2026-11-14, answered the same day:
1. Crash files (`WallysJourney_crash.txt`, `WallysJourney_errors.txt`, `WallysJourney.cfg`): "yes I can provide
   that" - not received yet.
2. Which build: "I can't remember what version. But I start in 3D and have gamma on." -> test POL-11/14 with
   Gamma lighting ON.
3. Move Deleter refusing to delete the last Surf: "disregard 3" -> leave the Move Deleter as it is.
4. POL-27 Route 113: "yes you are right I misspoke" -> he meant the ash puff when stepping in the ash.
5. Who merges Polish fixes into the game: "by you" -> this session merges finished `polish` work into
   `kanto-port` (fetch + rebase first, never force-push, check WORK_CLAIMS; AGENTS.md rules).

### Files Brennan sent, 2026-11-14 17:09 (kept by session 014PwRDj in `/home/claude/keep/brennan_2026-11-14/`, not in git: his own save)
- `WallysJourney.cfg`: `world3d=1 battle3d=1 gammaLight=1 frameRate=144 resolution=3 (1440p) zoom=5 bilinear=1
  interframe=1 integerScale=1 vsync=1 lockAspect=1 widescreen=1 fullscreen=0 windowScale=8 volume=0`.
  -> test POL-11/14 with exactly these (Gamma on, 144 fps in-between frames, interframe blend, 1440p).
- `WallysJourney.sav`: 131,788 bytes = a PC save that already has the Kanto block with K4's vars/trainer flags,
  so his build is from 2026-11-13 evening or later. Player in Mauville. Loads fine in the current build (3D, Wine).
- `WallysJourney_errors.txt` (no `WallysJourney_crash.txt` was sent - ask again after the next crash). Addresses
  are exe-relative for HIS build, which we cannot identify yet, so they are not resolved:
  ```
  skipped: callback exe+19c110, c0000005, address 0000002c, callback2 exe+19c0f0
  skipped: callback exe+37c970, c0000005, address 00000000, callback2 exe+2395a0   (3 times)
  skipped: callback exe+2c76f0, c0000005, address 00000008, callback2 exe+239c60
  skipped: callback exe+1a40e0, c0000005, address 0000002c, callback2 exe+1a40c0
  ```
  (NULL reads the guard skipped: one callback skipped each time, not a crash by itself. To resolve them: get the
  zip name of his build, rebuild that commit unstripped, `llvm-nm -n`.)

## Brennan 2026-11-16 14:56: build 16f "laggy and there was also a crash" (+ "revert back all the white flowers to the 2D form")
- His files kept in /home/claude/keep/brennan_2026-11-16_1456.sav (save). cfg: resolution=4 (4K), antialias=4, gammaLight=1.
- Crash: c0000005 in the GL driver, stack through MakeBanks (POL-38's sand dust, first frame of Route 111's sandstorm):
  the texture upload ran with SDL's GL_UNPACK_ROW_LENGTH still set, reading past the texels. Unpack state reset first.
- Lag (LAGGY lines, 2D picture 18-25 ms + 3D 18-65 ms on Mauville/Route 111): option 5's 4x MSAA on an RGBA16F target
  at 3840x2160 (~265 MB, resolved each frame) - the change these builds added. MSAA now off above 1440p, 2x max at 1440p
  (WJPC_MSAA overrides). Waiting for his check on 16g.
- White flowers (General 0x001, the grass's flowers) back to 2D; red flowers (0x004) and planters (0x007) stay cards.
- POL-40 belt terraces work in progress on branch `polish-belt-wip` (not in 16g).

- [x] **POL-42. Ground moves vs Orthworm.** Brennan 2026-11-16 15:39: "ground type moves arent super effective against
      steel type as they should be. this happened when battling against Orthworm in the desert."
      - 014PwRDj, checked: the type chart is right (src/data/types_info.h, Ground -> Steel x2). Orthworm (Route 111's desert,
        wild_encounters.json) has the ability Earth Eater (gen_9_families.h: { EARTH_EATER, NONE, SAND_VEIL }) - as in
        Scarlet/Violet, a Ground move heals it instead of hurting it. Asked Brennan whether to keep that (official) or change it.
      - Brennan 2026-11-16: "Keep Earth Eater". Closed, no change.
- 16h (Brennan 15:34, 16g at 4K/240 fps "the lag is back whenever walking ... the whole game lags behind"): a catch-up
  spiral in sdl2.c's main loop - every game frame of a catch-up batch was drawn (CPU picture + whole 3D world), only the
  last shown; one slow trip made the next run up to 6 frames, each drawn. Now only the batch's last frame is drawn (as
  fast-forward did; WJPC_DRAW_EVERY_FRAME=1 old way). Measured here with his save in Mauville at frameRate=240 (software
  GL, so slow overall): old ~3000 ms trips (3D 2900 ms = ~6 world draws each), new ~250-500 ms (one draw). Stall log now
  says "N drawn" per worst trip. His save: /home/claude/keep/brennan_2026-11-16_1534.sav.

## Brennan 2026-11-16 ~19:00, after test builds 16i-test / 16j-test (his words) - HARD, PARKED FOR LATER
Brennan: "take all this info and update the github on these POLs, after updating lets try and complete the easier
tasks and we can leave these harder ones for later. if any questions ask me first."
- **POL-41 (Route 119 belt wood):** 17:56 - trees look good, but "where the mountain edge and trees start theres a black
  line with blue showing ... needs to be meshed together"; west of the Weather Institute "the trees have rock squares
  showing and blue showing through the ground". ~19:00 (16j-test): "Route 119 there is now more mountain blocks in
  between each tree cell, this needs to be only trees."
  - State: `polish` has the unblended belt wood (570268b8), BeltTreeSeam + edge mean +-4 (2eec5a4e). The 16j-test also
    carried the POL-40 WIP (branch `polish-belt-wip`: mirrored belt heights, BeltTopTile mountain tops, face-tile walls) -
    likely the source of the "mountain blocks between trees" (land belt cells next to wood drawn as rock). Not confirmed.
- **POL-40 (background mountains):** Route 118: "the rock still shows pillars on the most recent build, just make a
  mountain round itself out instead of pillars." Earlier: "make it like the mountains that appear in front of them and to
  the left ... staggered as it is getting higher". Lavaridge: "it is way incorrect make mountains where it makes sense to
  flow with the background"; earlier: "mirror whats on its west side and make it horizontal like the rest of it until it
  meets the trees and have it slope up from there".
  - Tried on `polish-belt-wip` (none shipped in a release build): flat blocks per cell at blended heights (pillars);
    corner-sloped tops (16f, "still pillars"); terraces: envelope + whole levels + rock rise (16i-test, pillars); mirrored
    heights (16j-test, pillars - each cell still a flat block); mirrored relief grid + face walls (picture
    POL-40_mirror_try.png: terraces' backs face the camera, light gaps at the water). Lavaridge's belt is a *drawn* belt
    (VoxelRelief_Belt != 0, relief_fixes) - none of the belt-land changes reach it.
  - Idea not tried: model the belt's mountains as their own relief (gen_voxel_relief / voxel_terraces over a padded map)
    rather than in the renderer.
- **NEW, numbered POL-43: Route 112 -> Lavaridge:** "when going from route 112 to lavaridge the backgrounds disappear in the red boxed
  areas" (pictures not received in this message).
- **NEW, numbered POL-44: Lavaridge cable-car stairs:** "the stairs leading up to the lifts east of lavaridge go straight up instead of
  staggering like real stairs."
- **Brennan's pictures for the above, 18:41** (`docs/polish_reports/BREN_1841_*`):
  1. Route 119, west of the Weather Institute: a dark/black box where belt trees should be (red box).
  2. A town by the sea (pink-roof houses, beach east): the mountain north of the town over the water is a block of
     stepped rock with vertical seams (red box). Brennan 18:44: "the town with the beach and pink roofed houses is route 118 left of mauville." So this is POL-40's Route 118 mountain (the belt past Route 118's north edge, x 6-13) - POL-45 folded into POL-40.
  3. Lavaridge: the background top-left (behind the Mart) has sky-blue holes and floating slabs; the bottom-right edge
     has a sky-blue strip.
  4. Same view on arriving from Route 112 (sign "ROUTE 112"): same holes top-left, and the bottom-left edge shows flat
     grass instead of the mountain.
  5. The "stairs" east of Lavaridge: the grass ledges run as long straight strips up the slope, not staggered steps.

## STATUS BOARD, 2026-11-16 18:45 (session 014PwRDj) - for Brennan to choose what comes next
Brennan 18:42: "update the github on everything that we have accomplished and the fixes that are left to do. give me a
list of all the POLs left so i can choose which ones we need to complete."

**Done (ticked):** POL-1 people round, POL-5 Trainer Hill, POL-7 3D flowers/grass/planters, POL-12 water moves,
POL-16 people black at doors, POL-23 sandstorm, POL-25 unlearn HMs, POL-26 + 26b Rustboro lights / 3D night,
POL-27 Route 113 ash, POL-29 music/sound volume, POL-42 Orthworm (keep Earth Eater).

**Done 2026-11-16 by 014PwRDj, not ticked (waiting for Brennan's eyes on his GPU):**
- POL-8 black lines indoors: 1/32-texel inset on the atlas and every model face (needs his 4K check).
- POL-37 Emerald 3DS study (docs/POL-37_EMERALD_3DS_STUDY.md); from it: safety floor under every map, MSAA (off above
  1440p), sand dust.
- POL-38 sandstorm look (colours + dust sheets). Left: the "blue box" at the rocks (not found).
- POL-39 white flowers back to 2D; red flowers/planters keep the inset fix. Left: "rough textures" if he still sees them.
- POL-9 prize machines now 3D. Left: walk-through columns (which ones?), the Game Corner lag.
- Crash fix (sand dust upload) and lag fixes (MSAA at 4K; draw once per catch-up batch at 240 fps).
- POL-41 belt wood level and seam (Brennan: "the trees look good"). Left: see below.

**Left - easier / need one answer from Brennan:**
- POL-4 people vanish behind you (not reproduced; need map + video).
- POL-6 boxes cut off outside widescreen (not reproduced; need screenshot + fullscreen or not).
- POL-10 walking through the top of doors.
- POL-17 seed mounds look like shrubs, sit above the dirt.
- POL-19 falling leaves appear/disappear/speed up.
- POL-15 Route 110 -> Mauville (atlas fix in; lag not proven fixed - need a new stall log).

**Left - bigger 3D model work:** POL-18 Pokemon flat, POL-20 boats flat, POL-22 breakable rocks flat / pop in.

**Left - hard, parked (the belt / backdrop past map edges):** POL-2 trees end in blue, POL-3 mountain edges blue,
POL-13 background mountains are blocks, POL-21 Route 110->103 backdrop, POL-24 + POL-43 Route 112 -> Lavaridge
backdrop, POL-28 Petalburg Woods lines, POL-30 backdrop changes between routes, POL-40 Route 118 pillars + Lavaridge
mountains, POL-41 leftovers (black box west of the Weather Institute, rock blocks between trees),
POL-44 Lavaridge cable-car stairs straight. (POL-45 = Route 118, folded into POL-40.)

## Brennan 2026-11-16 19:12 - his checks on test build 16j-test, every open POL (his words)
Closed by Brennan (ticked above): POL-6 ("close this one out"), POL-10 ("close this one out"), POL-15 ("the lag is no
longer there"), POL-18 ("close this one out"), POL-19 ("you can close this one out"), POL-20 ("boats have been fixed"),
POL-21 ("close this one out"), POL-38 ("the blue boxes are no longer there, and the sandstorm looks good"), POL-39 ("the
white flowers look good"), the 16f sandstorm crash and lag ("crash and lag from the sandstorm has been fixed").

Still open:
- **POL-4:** "people no longer disappear, only things are the kids in fortree city with the fake tree in front of them
  when walking away the fake tree disappears."
- **POL-8:** "the lines still appear as you are walking when at 4K."
- **POL-9:** "you can still walk through the columns at the front of the game corner, it is not so laggy anymore, the
  prize machines look scrunched down they need to be raised at the top to make it look full, the vending machines also
  do this same thing. imagine them as tall rectangles instead of squares"
- **POL-17:** "the picture provided shows the seeds sitting back behind off of the dirt, the seeds should be remaining in
  the middle of the dirt as if they were planted." Picture: `docs/polish_reports/BREN_1912_POL-17_berry_plants_behind_dirt.png`.
- **POL-22:** "mauville to route 111, the breakable rocks at the passageway to go north is still a 2D object it needs to
  be 3D". Picture: `docs/polish_reports/BREN_1912_POL-22_route111_rock_still_2D.png`.
- **POL-2/3:** "this still continues around the region, the bases around trees or some edge lines still show either
  black or blue. try using a green safety screen behind it so the colors match and dont show backgrounds"
- **POL-13:** "this is a continuing issue, all mountains we have added in are not 3D but more so 2D blocks. try
  researching into how the other mountains were created so that the mirrored mountains are meshing well with one
  another and make sense along side one another."
- **POL-24 & POL-43:** "this continues as a problem". **POL-30:** "this continues happening going from route 112 and
  lavaridge".
- **POL-28:** "the black lines appear at the base of the trees inside of the woods."
- **POL-40:** "try taking information from what i said in POL-13 to fix this issue." **POL-45** (= north of Route 118):
  "these mountains are located north of route 118, use what i have stated in POL-13 to fix this issue."
- **POL-41:** "this is still an issue". **POL-44:** "the stairs go straight up instead of stagger" (picture
  `BREN_1841_5_lavaridge_stairs_straight_up.png`).
- POL-37: Brennan asked what is left on it (answered in chat: the study is done; what is left are the plan items it
  produced, which are now POL-13/40/2/3/28).
Brennan: "lets focus on the easier POLs first, if any questions ask me." Order taken (014PwRDj): POL-17, POL-22, POL-9,
POL-4 (Fortree), POL-2/3 green safety screen, POL-28, POL-8; then the mountains (POL-13/40/45/41/24/43/30/44).

## Easier POLs, 2026-11-16 evening (session 014PwRDj) - what was done (build 16k-test)
- **POL-17 berry plants:** the GBA stands a berry plant's 32-row frame on its cell's south edge (its base, rows 26-30,
  in the soil's middle: the soil is drawn across its cell and the one south of it). Our cards stand on the cell's
  centre with the feet (pad measured on the graphics info's frame 0 - not the berry's own picture table) there: half a
  tile north, "behind off of the dirt". Now berry plants stand on the cell's south edge with their whole frame
  (`voxel_entities.c` BerryPlant, VOXEL_BERRY_STAND; WJPC_BERRY_CENTRE=1 old way).
- **POL-22 breakable rocks (and Strength boulders):** a mound instead of a card (`voxel_entities.c` EmitMound): column
  by column the sprite's rows are laid on a quarter round so at 45 degrees every texel is where the card had it
  (the 3DS rule "the drawing is the truth"), back face at 45 degrees, shaded by facing. WJPC_FLAT_ROCKS=1 old way.
- **POL-9 machines:** prize machines and the two back-left machines as tall boxes (gacha 14->24 px, arcade 14->22),
  same drawing, generator exact.
- **POL-9 front columns:** the Mauville Game Corner portal stood 8 px forward with its posts on row 14's cells, which
  the cartridge lets you walk on. Asked Brennan: "Pull the porch back" (not blocking the squares). The portal is now
  flush with the facade and the posts' feet are painted on the ground (spec game_corner(): portal part off; keep/exact
  without rows 64-72). Spliced with the new `splice_buildings.py ... 3 5 10 --replace`.
- **POL-4 Fortree ninjas:** Route 119's two ninja boys by Fortree hide under a tree / rock disguise (a field effect). When
  Route 119 is a neighbouring map their stand-in was drawn from the boy's own picture - the tree "disappeared". Now a
  disguised ninja's stand-in is the disguise's first frame (`wide_view.c` WideView_DisguiseInfo, used by the 3D
  stand-ins and the 2D wide view's neighbour people).
- **POL-2/3/8/28 crack fill:** in the final screen pass (Gamma lighting path), a pixel nothing was drawn on between two
  drawn pixels (1-2 px apart, across or down) takes their colour - the "safety screen" Brennan asked for, made of the
  ground's own colours instead of one green (so sand, water, floors and snow match too). WJPC_NO_CRACK_FILL=1 off.
- Checked here (Windows exe, Wine, 1280x720): berries planted (`POL-17_berry_plants_planted.png`), rock mound
  (`POL-22_breakable_rock_3d.png`), porch flush (`POL-9_game_corner_porch.png`), machines (`POL-9_machines_tall.png`).
  Not checked here: the Fortree ninja stand-ins (the test script's warp to Fortree times out under Wine) and the crack
  fill at 4K (cannot run 4K here) - both for Brennan's check on 16k-test.

## Brennan 2026-11-16 20:33, checks on 16k-test
- Closed: POL-17 ("berries are now fixed close this one out"), POL-22 ("that will suffice for now, close this out"),
  POL-9 ("Game corner now looks good, close this out").
- **POL-2/3, 8, 28:** "still show black lines inside of buildings." Picture: `BREN_2033_POL-8_house_lines.png` (a house,
  two thin dark lines across the floor/rug at tile-row boundaries, behind the table - floor seams, not screen rows).
  The crack fill did not catch them: being looked at with a 4K run here.
- **POL-4:** "the fake tree is still disappearing whenever walking away." Picture: `BREN_2033_POL-4_route119_ninja.png`.
  Cause found: the disguise field effect copies its object's sprite's `invisible` flag (UpdateDisguiseFieldEffect),
  which the game sets once the object is off the 2D screen; our 3D view draws the object itself further out (it
  ignores that flag for objects) but honoured it for effects - so the boy stood there without his tree. Fix:
  `voxel_entities.c` DisguiseShown - a disguise is hidden only when its object is (obj->invisible).
- 16l-test (2026-11-16 ~22:40) = 16k-test + the POL-4 disguise fix. Not checked here: since ~20:30 this machine's
  Wine test runs to Route 118 / Fortree end without a picture even with the older 16h exe (a test-setup problem here,
  not the game). POL-8 house lines: not reproduced at 1280x720 (zoom 1 and 4) and a 4K run here is too slow to reach
  the field; the floor of LAYOUT_HOUSE1 has no ground patches and chunks are quantised to 1/512 tile (no chunk
  cracks), so the cause is still open. Brennan (asked): the lines are "Both" - some stay put, more appear while walking.

## Harder POLs, night of 2026-11-16/17 (session 014PwRDj) - code pushed to `polish`, only partly seen
Brennan 23:17: "Continue onto the harder ones for now." 23:27: "Provide me pictures not a test build for right now".
- **POL-13/40/45 (belt mountains, Route 118 north):** `voxel_mesh_builder.c` BeltMountain / BeltRoundOff: a land cell
  of the belt takes the map's edge heights averaged along the edge over +-(1+2d) cells (d = distance out), held a
  cell, then rounded down to the ground over 7 cells (quarter cosine), and down to the water's level within 4 cells
  of water; Route 118's north edge FILL (relief.bin "EDGE", a plateau at 64 px out to the horizon - the "pillars":
  a stair of dark walls down to the sea, row by row) is rounded the same way; belt corners next to belt water are
  pulled down to the water's surface (BeltCorner); sloped belt tops laid with the map's mountain-top tile
  (BeltTopTile), not the face's streaks. Not near a drawn belt (NearDrawnBelt, 8 cells). Off: WJPC_BELT_COLUMNS=1,
  WJPC_BELT_FACE_TOP=1. Seen: `POL-40_route118_mountain_round_try1.png` (try 1); later tries: walls shorter, a low
  step still along the shore (m57); the last two changes not seen yet.
- **POL-24/30/43 (Route 112 <-> Lavaridge):** the drawn belt (VoxelRelief_Belt, Lavaridge's) was chosen by the map the
  player stands on, so crossing switched the whole belt. Now per cell, by its own map (VoxelWorld_BeltRing)
  (WJPC_BELT_DRAWN_GLOBAL=1 old). Seen: `POL-24-43_lavaridge_belt_before_after.png` - pillars / floating slabs gone,
  thin light lines left top right. With the round-off a sky gap opened at the drawn/undrawn seam -> NearDrawnBelt
  (not seen yet).
- **Test machine problem (not the game):** since ~20:30 the Wine test runs end with exit code 0 shortly after a warp
  to Lavaridge / Route 118 / Fortree (2D too, and with the 16h build), at varying frame counts; a fresh Wine prefix
  did not help. Earlier lesson: never `pkill -f wine...` from a command line that itself contains those words (it
  kills its own shell) - `scratchpad/cx/clean.sh` now kills by process name only. Not solved.
- Not started: POL-41 leftovers, POL-44 (Lavaridge cable-car stairs).

## GROUPS (Brennan 2026-11-17 10:43: "Combine all POLs that have to do with 3D generation together and then combine
## all POLs that have to do with the out of bounds terrain that the zoom feature allowed us to see, then work on the
## new mauville glare and 3d generation first since new mauville is all flat still, then once finished with that work
## on the remaining pols, no guessing or pretending please ask if you have any questions")
POL-2/3 asked: "One each" (POL-2 out of bounds, POL-3 3D generation).

**A. 3D generation (inside the maps)** - order: POL-31 first, then the rest
- [x] **POL-31** New Mauville: Gamma-lighting glare too bright; its models still 2D (Emerald 3DS has not modelled
  New Mauville at all: VOXEL_STATUS "Entrance/Inside" both not started). Done 2026-11-17 (Brennan 18:02: "things
  look to be fine, if there are anymore things to fix i will let you be aware"). All notes, fixes and how to rebuild:
  `docs/NEW_MAUVILLE_3D.md`. Entrance (layout 184) still flat.
- [x] **POL-3** mountain edges show blue (and "the bases around trees or some edge lines still show either black or
  blue"). Crack fill in the final pass (16k-test) - outdoor result not reported yet.
- [x] **POL-8** black lines on indoor floors at 4K ("Both": some stay, more while walking). Not reproduced here.
- [x] **POL-28** black lines at the base of the trees in Petalburg Woods.
- [x] **POL-44** Lavaridge cable-car stairs go straight up instead of staggering. (2026-11-29: superseded by POL-67 -
  Route 112's flight found and recessed like every other flight; v0.12.4.)
  2026-11-17: Brennan, asked where a sloped flight's room comes from: "Half and half". Done in `voxel_relief.c`
  StairFlights (Route 112 x 20-21 rows 41-43: 6 steps, 8 px tread + 8 px riser, top 24 px into the cliff top, foot
  24 px out onto the path; the 2 cliff-top cells north of it laid shorter). WJPC_STAIRS_UPRIGHT=1 = old. Other
  flights elsewhere are untouched (add rows to sStairFlights). Test: warp `0 27 20 39` (on the cliff top above the
  stairs) works; warping to the path below (`0 27 20 46`, `24 47`) ends the game 100-300 frames later (2D too, exit
  code 0, not this change - WJPC_STAIRS_UPRIGHT=1 does the same). Picture: `POL-44_route112_stairs.png`.
  Brennan 2026-11-17 19:33: "i will find more stairs and let you know whenever i have a list." (Other flights wait
  for his list; add each as a row of sStairFlights.)
- [x] **POL-37** the Emerald 3DS study (done; its findings are these POLs) - close when Brennan says.

**B. Out of bounds terrain (the belt past the map's edge, seen when zoomed out)**
- [x] **POL-2** background trees go up into the sky showing blue.
- [x] **POL-13 / POL-40 / POL-45** background mountains as blocks / pillars (Route 118 north) - rounded mountain
  (BeltMountain / BeltRoundOff), not seen in a test build yet.
- [x] **POL-24 / POL-30 / POL-43** backgrounds change / disappear going Route 112 <-> Lavaridge - per-cell drawn belt,
  not seen in a test build yet.
- [x] **POL-41** Route 119 belt trees: rock blocks between tree cells, black box west of the Weather Institute.

**Other:** - [x] **POL-4** Fortree ninjas' disguise (16l-test, not checked yet).
- POL-31 progress (2026-11-17): glare done (Brennan: "Good as is"). Walls: tried scaling relief heights for New
  Mauville (VoxelRelief_Cell) - no effect: New Mauville has NO relief cells and NO building models (relief.bin and
  buildings.bin checked); its walls only look raised because the art draws them. Reverted. Now modelling it in
  3ds_port/scripts/voxel_building_specs.py new_mauville_inside() (Mossdeep gym's way: wall runs 24 px, props as
  boxes); barriers/switches next. Brennan (asked about walls): "Too short" + "They just look flat like 2D".
- POL-31, Brennan 2026-11-17 16:00 (picture `BREN_1600_POL-31_new_mauville_walls.png`): "Red Box 1 - the wall is short
  and cut off from top to bottom, make this a full wall going from top to bottom / Red Box 2 - The cabinet is cut of
  at the top of it along with the wall behind being short, make the cabinet 3D model and raise the back wall to align
  with the rest across the top / Red Box 3 - ... the wall is short in this section among other sections check this
  along with others and raise them to be even across the top. / Red Box 4 - ... other walls also dont align at the
  top and are short or cut off." Cause: rect_pieces stood a run a single cell tall 12 px (and a prop against a wall
  took the wall's face row, leaving a 1-cell run). Fix in new_mauville_inside(): props against a wall leave that row
  to the wall (the prop stands in front, against=); every wall run whole=True (24 px). Switches: Brennan "Try to keep
  them raised and brighten them. If you can't ... leave them flat on the floor and as bright as the original art."
- POL-31, Brennan 2026-11-17 17:06 (picture `BREN_1706_POL-31_south_of_barriers.png`): "if you look to the south of
  each switched walls the wall to the bottom of it is still a half wall and not full in line with the top of the
  wall. check every wall in new mauville and check if their tops align with one another make it make sense and look
  clean." Causes: (1) the bar had taken the west half of the south wall's cell under it (only an east-half piece
  stood there, so a dark notch showed); (2) whole-cell wall runs: New Mauville's thin north-south walls are drawn
  8 px wide down one half of their cells (0x26a/272/27a/282, the other half black), and a column's run went on from an
  east-west wall down a thin wall, laying the east-west wall's face flat as a top. Fix (new_mauville_inside()): the
  south wall under each bar is a normal wall (its Bottom cell starts at row 4, below the bar's end); walls are built
  in half cells (8 px): an all-black half is no wall, a half's run ends at its foot (outline in row 15 under face
  colour), so every wall's front is its drawn face and every wall 24 px. Tried and dropped: running the bar on to the
  south wall's foot (the bar went dark). Picture: `POL-31_south_of_barriers_fixed.png`.

## POL-46 (new): Brennan's 3D brief, 2026-11-17 19:42
Brennan sent a brief ("overlook this information and work on this for our 3D POL section"): close every mountain
volume (no open back faces / sky leaks), stepped multi-sided ridges instead of flat blocks (Lilycove north), no black
void boxes behind trees (Route 119 Weather Institute), seamless map edges (Lavaridge south). "Start by fixing the
Lavaridge Town to Route 112/Mt. Chimney northern mountain seam." (The brief names 3DS code/limits; our game is the PC
renderer, src/platform/voxel3d, no 3DS limits.) Asked: stepped or rounded? "Show me both". Pictures: "Use old ones".
- Lavaridge NE seam (voxel_mesh_builder.c): cause = Lavaridge's drawn belt (4 levels, drawn 4 rows south) meeting
  Route 112's belt (2 levels, drawn where tiled) along a diagonal - a pit + a stair of sky. Fix: near a drawn belt
  the other belt starts at its top/shift and eases to its own over 8 cells; BeltCloseSeams walls between the two
  kinds. Terraces: WJPC_BELT_TIERS=1 (whole levels + whole rows, every step walled). Picture:
  `POL-46_lavaridge_seam_smooth_vs_tiers.png` (before / smooth / tiers). Thin slivers still show along the seam in
  both. Waiting: Brennan's pick. Next: Lilycove north ridge, Route 119 black box, Lavaridge south edge.
- Brennan 21:00 on that picture: blue triangle still at the seam; smooth = "stretched curtain" + black tears; tiers =
  "organ-pipe slivers". Wants "horizontal stepped plateaus (terraces)—each tier must have a vertical rock wall of fixed
  tile height (1 to 2 tiles high with tiled rock UVs) followed by a flat horizontal top ledge", like Route 112's own
  behind the Mart. Done for Lavaridge (DrawnTierLift, TerraceBand, BeltCloseSeams in the cliff face a tile a level,
  EdgeOverBelt): picture `POL-46_lavaridge_terraces.png`. Elsewhere still smooth; WJPC_BELT_TIERS_ALL=1 made Route
  118's north columns - the next thing to do right (terraces stepping along rows, not per cell).
- Brennan 22:07 (picture `BREN_2207_POL-46_lavaridge_red_box.png`): left terraces "look much better now and the blue
  sky leak is gone", but in the red box (upper right, where the terraces meet Route 112's east wall and forest):
  (1) missing cap blocks / dark notches on the uppermost tier; (2) a jagged black vertical seam where the terraces
  meet the east wall - needs east-facing cliff walls with rock UVs; (3) the raised trees on the right sit on a dark
  disconnected shelf - align their ground with the terraces so it is one mountain corner. Then: "do not hardcode this
  fix only for Lavaridge" - generalize to all of Hoenn: (A) mountains: horizontal terraces, walls on every exposed
  side, continuous massifs across borders/connections; (B) forests: tree ground aligned with terraces, border trees
  continuing across seams at matching height; (C) seas: sealed shorelines, ocean border extended flat to the horizon
  at sea level.
- 22:07 red box fixed (`POL-46_lavaridge_corner.png`): belt beside a drawn belt takes the higher of the drawn belt's
  rings and its own map's edge stepping down a level every 2 cells (from the edge cell's highest point), all drawn as
  far south as they are high - the terraces wrap the corner up to Route 112's edge, no gully, no sky.
- Generalizing (Brennan: "do not hardcode this fix only for Lavaridge"): `BeltTerraces` in voxel_mesh_builder.c
  (every loaded map's edge stepping down a level every 2 cells, highest wins; edge height = max over +-5 cells along
  the edge; walls all round; blocks). WIP, OFF by default (WJPC_BELT_TERRACES_ALL=1 turns it on): on Route 118 the
  north mountain came out as tall columns (pictures not committed: Route 118 at 0 33 9 5, shots after 40-120
  frames). Not found yet which heights make the columns (SPAN 2 -> 5 changed nothing). Forests (rule B) and seas
  (rule C) not started. Test note: warps to Route 118 / Lilycove now often close the game 150+ frames in (the old
  test-setup problem), take shots within ~120 frames.
- Brennan 2026-11-18 13:33: Lavaridge corner "blocky 90-degree Lego stair cutouts", a vertical strip of tree tiles in the
  rock; Route 118 "long, parallel extruded planks/beams with deep vertical grooves"; asked for a unified heightmap with
  shared vertices and chamfered (45 degree) terrace corners; and to fix "Route 118 crashing". Done (voxel_mesh_builder.c
  BeltField / EmitFieldCell, default on; WJPC_BELT_BLOCKS_OLD=1 old): one height per grid corner (maps' edge heights
  blended 1/d^3, exact on an edge, + a level every 2 cells by distance to the nearest map off its N/W/E sides, max 6),
  each cell two terraced triangles (flat ledges, 1-level walls along level crossings, 45 degrees at turns), walls down
  to the ground where the field meets the belt's sea or trees. Picture `POL-46_heightfield_lavaridge_route118.png`.
- The "Route 118 crash" was NOT the game: the test script's last screenshot before `quit` was lost (the game quit
  before it was written). With a `wait 60` after the last shot every shot is there (Route 118 ran 540+ frames fine).
  So zoomed-out shots work too. (3DS limits do not apply: PC game, NO LIMITS; BELT_LAYERS/PAIRS raised 4 -> 16.)
- Left: tree belt ground not yet on the field (rule B), seas (rule C), the small dark notch north-west of Lavaridge's
  hot spring, Lilycove / Route 119 not checked yet.
- Rule B (forests): belt woods stand on the field (BorderLevel: mean of BeltField's 4 corners, not floored;
  WJPC_BELT_TREES_OWN=1 old). Route 119 west of the Weather Institute: the black box is gone
  (`POL-46_route119_woods.png`); some crowns there are darker in squares - they are crowns in the shadow of taller
  ones, not holes (same with floored or smooth ground). Lilycove (Dept. Store spot): sea to the north, nothing open.
  Test note: `set zoom 5` in the script did not zoom out in these runs.
- Brennan 2026-11-18 19:08 (Route 119 red box): flat dark 2D tree tiles between the 3D trees west of the Weather
  Institute ("Replace 2D tree ground tiles with plain grass"; "Populate interior forest tiles with 3D trees"); a thin
  black line where the brown rock mound meets the grass/trees. Found: Fortree's 2DC-2DE (small crowns over the wood's
  edge along the rock) were not tree parts - added to FortreeWood (voxel_tree.c). Belt woods' edge ground is now the
  tree's ground metatile, not its drawing (BeltTreeGround; WJPC_BELT_TREE_ART_GROUND=1 old).
- Brennan 19:12: region-wide 3D audit in batches with PNGs (Batch 1: Littleroot, Oldale, Petalburg, Petalburg Woods
  outside, Rustboro, Routes 101-104 and 115-116; then Central, Eastern, Seas), each batch ending with a list: clean /
  fixed / flagged with PNGs.
- Brennan 19:18: Lavaridge - the north-east turns into a tall flat rock wall: step it in ledges into both sides; trees
  onto the ledges of the east slope, not a straight block. Route 118 - the tree line / sea / mountain meet in a sharp
  triangle: bring trees across the hillside's base; the mountain's west side shoots up like a block wall: step both
  sides down to the water.
- Brennan 19:19 answers: ledge trees "Near existing woods" (flat ledges within a few squares of a wood, never on
  cliff faces); audit pictures: "Fix zoom first"; order: Route 119, then Lavaridge/Route 118, then the audit.
- Brennan 21:09: "the forest west of the institute looks good now" (woods lie on the terraced field in their grass,
  trees on the ledges; `POL-46_route119_woods_2.png`).
- Lavaridge NE / Route 118 sides (19:18): field weights 1/d^3 -> 1/d^2 (WJPC_FIELD_W3=1 old) so heights change over
  more cells (deeper ledges, no tall stack); ledge trees (VoxelMesh_LedgeTree, voxel_tree.c VoxelTree_EmitBorder):
  a small tree (General 0C7) on flat field cells within 2 cells of a wood, 2 in 3 by place (WJPC_NO_LEDGE_TREES=1).
- Brennan 2026-11-18 (on `POL-46_lavaridge_route118_2.png`): Lavaridge NE: "Option 2 (One cliff + ledges)" - wide
  2-square ledges where they fit, then a taller rock cliff (tiled rock, no stretching) to Route 112, joined cleanly
  left and right; forest trees onto the wide shelves. Also Lavaridge: dark crease where rock terraces meet the tree
  slope (upper right); trees half off ledge drops - snap to flat shelf centres; flat empty green strip at the bottom
  below the two red-roofed houses - continue the southern border. Route 118: the northern mountain range behind the
  upper forest was replaced with water - bring it back, stepped on both sides; trees on the steep rock steps right of
  the purple-roofed house - only on flat ground; chamfer the central rock mound's square corners.
- Brennan answers: Route 118 north of the river: "Option 2 (Wooded hill)" - a forested hill climbing in wide 2-square
  ledges, trees centred on the flat shelves (never over drops), both ends tapering down to the water. Lavaridge NE
  (red box, `POL-46_lavaridge_route118_3.png`): no east-facing vertical cliff down the middle - blend the northern
  mountain and the eastern hill so the terraces curve round the inside corner (a concave corner / saddle) and join
  the eastern tiers; foothill ledges wrapping diagonally from the northern cliff into the eastern slope, with
  staggered trees on them.
- Brennan 22:39: "Route 118 ... looks awesome now ... ready to lock in" (`POL-46_zoomed_lavaridge_route118.png`) - do not
  change Route 118's look. Lavaridge (`BREN_2239_*`): north red box - the east half (stepped peak, trees on shelves)
  looks natural; the west half is a bare amphitheater of flat benches with a ridge where they meet: mirror the stepped
  peak and the staggered shelf trees across to the west so the forested ridge wraps the whole north. South red box:
  a small blue triangle under the two red-roofed houses (seal it); the foreground ridge's left side dips in sawtooth
  steps with dark cracks - make its top level and flush left to right.
- Lavaridge west now climbs in curved terraces with shelf trees (`POL-46_lavaridge_wrap.png`). Brennan: Route 118's few
  extra ledge trees - "Keep them". West tree amount: no answer - assumed clumps like the east slope (about 2 in 5
  patches of 4x2 cells wooded; WJPC_PEAK_TREES_ALL=1 every shelf). North middle block of drawn shelves (Lavaridge's
  own drawn rock): "[No preference]" - left as is.
- Brennan 23:31 (`BREN_2331_POL-46_lavaridge.png`): "do NOT put trees on the far-west curved terraces" - they stay
  bare volcanic rock. South-west corner of the foreground ridge: flat and horizontal straight to the left edge.
  North mountain behind the town: mirror the north-east stepped peak across to the north-west so it is one huge
  continuous mountain (no flat bench wall in the middle), with only a few scattered trees on each step (not rows).
  (Supersedes the clumps assumption above.)
- Brennan 23:49: west terraces bare and the flat south ridge "look great". Last for Lavaridge: the north-west half of
  the north mountain is "too uniform and blocky - like straight rows of identical stair bricks"; match the north-east
  peak's irregular relief, varied ledge widths, broken outcrops; a few scattered trees on its shelves (far-west bowl
  stays bare). Doing: FieldLumps (smooth 2-octave value noise, +-2.5 levels) on the drawn-belt peak north of the map,
  faded in over 4 rows and 6 columns past its sides (WJPC_FIELD_NO_LUMPS=1 off); peak trees looked up from the
  drawn-belt map north of which the cell stands (the ring there is the other map - why none came).
- 23:49 done (`POL-46_lavaridge_north_rugged.png`): the lumps had been clipped flat by the drawn map's own cap (the
  peak there was exactly edge + d/2, rings of identical steps); the lumps now go on the land and its cap alike. Trees:
  a few scattered on the north mountain; far-west bowl bare.
- Brennan 2026-11-19 00:12: "this wavy warping is wrong - please undo"; use the north-east peak's rock look and
  relief on the north-west, and a few scattered trees. Done (`POL-46_lavaridge_north_ledges.png`): lumps off by
  default (WJPC_FIELD_LUMPS=1 on); north of a drawn-belt map the peak climbs a level every 3 cells
  (BELT_PEAK_RATE; was 2 - with the field drawn as far south as it is high that left one-row shelves, a grid of short
  walls; WJPC_PEAK_RATE2=1 old); the field there takes the rock (top and cliff face) of the map beside it along the
  row - Route 112 - which turns out to be the same Lavaridge tiles (WJPC_FIELD_OWN_ROCK=1 off); single trees
  scattered by a mixed hash, about 12 in 100 shelf cells (TreeScatter); ledge trees need only their own corners flat.
  Still different from the NE peak: its colour - the NE peak is Route 112's own drawn map art (darker red rock), ours
  is the tiled rock.
- Brennan 2026-11-19 00:3x: "lets put this behind and work on other things, move on to the next task lets work on this
  last after everything else it complete." Lavaridge north (rock colour vs Route 112's darker drawn rock) PARKED until
  the end. Next: the Batch 1 audit (zoom pictures now work: WJPC_TEST_3D_ZOOM).

## Hoenn 3D audit (Brennan 2026-11-18 19:12) - Batch 1
Pictures: `docs/polish_reports/AUDIT_B1_sheet0-2.png` (zoomed out, WJPC_TEST_3D_ZOOM=28, from one spot per map, two for
the long maps). Test: one run warping to each (spots with no collision near the map's middle / quarters).
- Seen: Littleroot, Oldale, Petalburg, Route 101, 102, 103, 104, Rustboro. Route 115 / 116: the game ended at the
  Route 115 warp (0 30 20 20); retrying other spots.
- Flags (for Brennan): (1) blue sky at the far corners of every zoomed-out picture - the belt is built only 40 cells
  round the player (BELT_RADIUS) and this test camera sees further than the game's widest zoom; (2) the background
  woods round Littleroot, Oldale, Route 101/102/104 climb as tall walls of crowns (they stand on the field, which
  climbs up to 6 levels off a map's north/west/east sides); (3) Route 103's bare rock strips north of the pond.
- Brennan: far-corner sky "Test-only, skip". Woods: "Keep woods flat" - done: a field corner touching a belt wood
  does not climb (FieldCornerWood), except woods within 12 cells of the belt's sea (Route 118's approved wooded hill)
  (WJPC_WOODS_CLIMB=1 old).
- Batch 1 after "Keep woods flat" (`AUDIT_B1_flatwoods_sheet0-2.png`, `AUDIT_B1_route115_116.png`):
  - Fixed: background woods flat round Littleroot, Oldale, Petalburg, Route 101-104, Rustboro (no tall crown walls).
  - Clean in these views: Littleroot, Oldale, Petalburg, Route 101, 102, 104, Rustboro, Route 116.
  - For Brennan to look at: Route 103 (bare rock strips north of its pond, east end); Route 115 (its own map's grey
    mountain, dark in this light - map art, not the background). Far-corner sky: test camera only (skipped).
  - Not covered: Petalburg Woods (inside map), close-ups of buildings/bridges/stairs.
  - Test note: warping to Route 115 after Rustboro in one run ends the game (2nd time); a run of its own works.

## POL-47: stairs everywhere as real 3D steps (Brennan 2026-11-19 01:52)
"every staircase is pasted flat onto a 90-degree vertical cliff wall ... every stair metatile across the entire region
is built as a true 3D sloped staircase" (Routes 115 and 116 pictured); sealed side cheeks, steps' textures not
stretched. Doing (testing): voxel_relief.c DetectFlights - a stair cell = walkable (collision 0, Port_LayoutCollision)
whose relief climbs 12+ px over the cell, in a column run of 2+ rows (a 1-row drop is a ledge); neighbouring columns
with the same run = one flight; each laid by LayFlight as POL-44's (half out, half into the cliff top, 8 px treads and
risers, 2 lip rows). Table flights (Route 112) unchanged. WJPC_STAIRS_LISTED=1: only the table; WJPC_STAIRS_DUMP=1
prints the flights found. Not yet: side-facing (east/west) stairs; side cheeks.
- POL-47 Brennan 02:21: stairs "look good for now"; "move on to the next batch". (Other stair styles, side cheeks,
  walking up them: later if he asks.)

## Hoenn 3D audit - Batch 2: central Hoenn (session 014PwRDj, 2026-11-19)
Brennan 02:21: "move on to the next batch". Pictures (zoomed out, WJPC_TEST_3D_ZOOM=28): `AUDIT_B2_sheet0-2.png`
(clean maps), `AUDIT_B2_fix_route113.png`, `AUDIT_B2_fix_fallarbor_route111.png`, `AUDIT_B2_fix_south_edges.png`
(before / after). Warps used: Slateport 0 1, Mauville 0 2, Verdanturf 0 14, Fallarbor 0 13, Routes 109-114 0 24-29,
Route 117 0 32, Mt Chimney 24 12 (20,30), Jagged Pass 24 13. Five maps a run is about the most before the 1500 s limit.
- Clean: Slateport, Mauville, Verdanturf, Routes 109, 110, 114, 117, Mt. Chimney (top), Jagged Pass.
- Fixed (commits 096af7fd, a3fabdb9, 5fba7d05; testing until Brennan sees them):
  1. Route 113 / Fallarbor / Route 111 east: ONE tall flat rock wall ("curtain") instead of terraces. Cause: the
     drawn-belt peak (BELT_FIELD_PEAK) held full height at ANY distance - Route 111's (edge 6 + 14 = 20) stood over
     the whole north of the world, one cell from Route 113's edge at 2-5. Now the peak comes back down past its own
     reach at the same rate, and other maps' caps are dropped only where the drawn map is the NEAREST one (Lavaridge,
     unchanged in the test picture). WJPC_PEAK_NO_REACH=1: old.
  2. Woods north of Route 113 then climbed Route 111's peak: a wood corner no longer takes a drawn peak unless that
     map is the nearest (Brennan's batch 1 "Keep woods flat").
  3. Mt. Chimney / Route 112 south edges: small blue triangles of sky. The land in front of a map's south edge can be
     capped below the edge, and EdgeOverBelt never closed the south side. Now it does (the edge's cliff down to the
     belt's ground). WJPC_EDGE_SOUTH_OLD=1: old.
- Flagged for Brennan (not changed): Route 109 - a pale square round one sea rock (west side); Route 111's sandstorm
  (weather) covers the desert in these pictures; the far-corner sky (test camera only, his "skip").
- Lavaridge north: still PARKED until everything else is done (Brennan 2026-11-19 00:12).
- Next: Batch 3 (Fortree, Lilycove, Mt. Pyre, Routes 118-123 not yet seen), then Batch 4 (seas and islands).
- Brennan 2026-11-19 11:16: "try and fix the route 119 rock, then move onto batch 3" (taken as the Route 109 rock
  flagged above). Checked: the pale squares are Route 108's shallow-water tiles (metatiles 0x15E/15F/16E/16F/1AE,
  behaviour MB_SHALLOW_WATER) round some rocks just west of Route 109; the original 2D art draws the same squares
  (`AUDIT_B2_route108_shallow_water.png`: art drawn from the tileset beside the 3D picture). Not changed - asked
  Brennan whether to keep the original look or blend them. Also seen there (for Batch 4, seas): a thin white line and
  dark dashes across the sea at Route 108/109.
- Batch 3 started: Fortree, Route 119 north, Route 120, 121, Lilycove, Route 122, 123, Mt Pyre outside and summit
  (cx run_b6.sh; spots picked walkable, not water).
- Brennan 11:4x on the Route 108 shallow-water squares: "Keep original look". Closed, nothing changed.
- Brennan 12:41: audit pictures at the game's widest zoom (cfg zoom=7), not the test zoom 28: "take zoomed photos to the max of what we can zoom out as so it gives me a good idea of what it will look like in our eyes". Batch 3 restarted that way.

## Hoenn 3D audit - Batch 3: Fortree, Lilycove, Mt Pyre, Routes 119 north-123 (session 014PwRDj, 2026-11-19)
Pictures at the game's widest zoom (Brennan 12:41): `AUDIT_B3_sheet0-2.png`, `AUDIT_B3_ninja_disguise.png`.
- Clean: Fortree, Route 119 north, Route 120 (north, middle), Route 121 west, Lilycove (its east shallow-water art
  is the original's), Route 122, Route 123.
- Brennan's answers (2026-11-19 ~13:30):
  - Ninja Boy tree disguise (Routes 119 x2, 120: a bright green panel - the disguise card's grass background stood
    upright): "Look like the 3D trees".
  - Mt Pyre outside / summit (float in plain sky, joined to no map): "Sea all round".
- Found, being fixed: Route 120's south edge (12,99): a small triangle of sky where the belt's grass strip meets
  the map; Route 121 north-east (belt coast north of Route 121, x 70-79, y -10..-1, by Lilycove's west edge): a
  long thin strip of sky along the belt's shoreline. Fortree east: sky at the far top-right corner even at the
  game's own zoom.
- POL-48 Ninja Boy tree disguise -> 3D tree (testing, `POL-48_ninja_tree.png`): voxel_entities.c - while a
  MOVEMENT_TYPE_TREE_DISGUISE object's disguise sprite is still (state 0), the boy and the disguise card are not
  drawn and the cell is noted; voxel_gl.c draws VoxelTree_EmitDisguise there each frame (the General's small tree
  0C7, crown only). The shake-off animation and the boy after it are cards as before. WJPC_DISGUISE_CARD=1: old.
  NOT yet seen: the reveal itself (test runs have battles off) - check by walking up to one.

## Brennan 2026-11-19 14:23 - Batch 3 feedback (his full text: `docs/brennan/2026-11-19_1423_batch3_feedback.md`;
## his marked pictures: `polish_reports/BREN_1423_*.png`)
Numbered here POL-49..; status kept below as work goes.
- POL-49 berry seeds / early sprouts region-wide -> small 3D models centred in the soil (Routes 120, 121).
- POL-50 cuttable trees (HM01 Cut) region-wide -> 3D small tree on grass (Route 121).
- POL-51 stairs still flat or doubled: Mt Pyre outside (2), Mt Pyre summit (bottom), Route 121 (doubled, to the
  pier) - every staircase one clean 3D flight (follows POL-47).
- POL-52 Fortree: the 5 wide fern/palm clumps (red boxes) -> taller, larger 3D trees standing above the canopy.
- POL-53 Route 119 north river stands/walkways: lower, thin wooden posts into the water; all rivers using them.
- POL-54 Route 120 north: sky gap and a doubled bridge under the main bridge over the pond.
- POL-55 Route 120: large wide shrubs flat on the ground (2 red boxes, by the tall grass and by the trees) -> 3D bushes.
- POL-56 Route 120 south-west: sky triangle at the tree / ground seam (found by the audit too).
- POL-57 Route 121 south coast (west and east): trees standing in the sea -> open sea.
- POL-58 Route 121 east: fences lying flat -> upright; sky leak by the sea rocks (top right, the strip the audit
  found); northern woods' trees mismatched -> the same 3D forest tree as the woods round them.
- POL-59 Mt Pyre outside: gravestones -> 3D upright stones.
- POL-60 Mt Pyre summit: sky tear on the top-right outer rock edge; black vertical streaks on rock walls (left trench,
  right terraced corner).
- (and from 13:30: sea all round Mt Pyre.)
- Brennan 2026-11-19 15:37 (Mt Pyre height data): "You have full permission to research, modify, or replace the 3D
  data extraction/generation tool ... if building or upgrading the tool gives you cleaner, more reliable 3D height
  data across the region." For Mt Pyre Exterior and Summit "manually or programmatically reconstruct the elevation
  heightmap for the cliff tiers and stairways so the cliff terraces have real 3D depth and all stair flights (bottom
  entrance, mid terraces, and upper summit flight) stand out as true 3D staggered steps." Also: "Check if any other
  maps in Hoenn (such as Sky Pillar, Jagged Pass, Meteor Falls, or Sootopolis) are also being skipped or left flat by
  that legacy 3D data tool, and upgrade the generator so it handles them properly too." Then the to-do order.
- POL-51 Mt Pyre outside (2026-11-19): height data made with the upgraded generator (VOXEL_SPREAD_OK=mt_pyre_exterior,
  tools/voxel3ds/gen_relief_spread_ok.patch) and spliced in as layout 302 (`POL-51_mt_pyre_terraces.png`): real
  terraces, the stairs stepped flights between them. Seen: a tall dark cliff from the island's edge down to the sea
  on the west and east (the map stands high over the sea fill) - to look at. Generator survey: only Mt Pyre outside,
  Route 122 (excluded on purpose) and Slateport (no record) lacked height data; Sky Pillar, Jagged Pass, Meteor
  Falls, Sootopolis have it. Summit's two flights (rows 17, 31) still flat - next.
- POL-56 Route 120 south-west triangle: two tries (south seam over any land belt; edge corner = higher of two cells)
  did NOT close it - still open.
- Brennan 16:30 on `POL-51_mt_pyre_terraces.png` (his marks: `BREN_1630_mt_pyre.png`):
  1. Stairs: "thin floating slabs, so you can see dark hollow gaps underneath the stairs"; at the landings "the stair
     mesh clips through the grass ground and leaves a detached white/grey step bar floating at the top". Fix: "a
     solid, enclosed 3D wedge/stepped block all the way down to the underlying terrain (with closed side stringers and
     solid risers ...), and align the top and bottom steps flush with the upper and lower grass plateaus".
  2. Mt Pyre east, upper terrace: the right-side rock wall "disappeared into a flat/hollow strip" - mirror the left.
  3. "Revert the outer island shoreline/cliff-to-water boundary back to how it was structured in the original
     (BEFORE) layout so the brown mountain cliffs meet the ocean water cleanly" (no dark wall into the sea on the
     west, no blocky square overhangs on the east).
- Brennan 16:4x on `POL-51_stairs_A_vs_B.png` (A stepped LayFlight, B the generator's slope): "Neither A nor B is
  acceptable". Wanted, Option C: "Keep the 3D stepped stair treads from A, but fill in the entire volume underneath
  and on the left/right sides down into the terrain so they are solid 3D staircase blocks (zero see-through gaps from
  the sides or underneath). Align the bottom step flush with the lower grass and the top step flush with the upper
  grass so there is no floating white bar and no grass clipping through the steps." Plus (2) the upper terrace's right
  rock wall and (3) the island coastline as the original, both still open.
- Brennan 17:23 on `POL-51_stairs_solid.png`: right rock wall "looks great now". Stairs: they "stick out too far into
  the walkable path" - "Recess every staircase back into the cliff footprint so the top step meets the upper grass edge
  and the bottom step ends cleanly at the cliff base line - zero protrusion onto the lower grass path", as Route 115's;
  "Use the exact same uniform tile-grid step formula ... consistent step height, tread depth, and clean stone shading";
  and the coastline still to restore.
- POL-51 after 17:23 (`POL-51_recessed_coast.png`): stairs recessed into the cliff (sFlightIn), Route 115's too;
  Mt Pyre's sea at -256 px (its lowest edge) lies there (BorderWaterLevel: fill top first) - the dark strip is gone,
  brown cliffs into the sea; the belt built 64 cells out (was 40) so that low sea reaches the horizon. Lavaridge and
  Route 119 checked unchanged. Speed with the wider belt NOT measured here (test machine renders in software) -
  Brennan to tell if it feels slower. Seen still: a small grey bar by one west flight's top.
- Brennan 18:31 on `POL-51_recessed_coast.png`: Mt Pyre coast "completely solved". Recessed stairs: (1) "a flat grey
  stone slab/block sticking up on top of the upper grass terrace right at the top of the stairs" (Mt Pyre x2, Route
  115 x2) - "the highest step meets the green grass edge completely flush"; (2) the recessed cutout's side walls are
  "bright white/light-grey" - "Apply the surrounding brown cliff rock texture"; (3) the same for every recessed stair.
- Brennan 19:07 on `POL-51_flush_tops.png`: "worse than before because the brown cliff rock is now clipping straight
  through the middle of the grey steps" (Mt Pyre east, west, Route 115); the bottom west flight "a dark sunken slot".
  "Stop guessing with offsets." Method he set: (1) "Carve an Open Notch Out of the Cliff First (Omit Cliff Wall Faces on
  Stair Tiles)"; (2) "Interpolate Elevation Linearly Across the Stair Footprint" from Y_bottom at the front edge of the
  lowest stair tile to Y_top at the back edge of the highest, treads and risers along that plane; (3) bottom step flush
  with the lower walkway, top tread ends at Y_top, left/right brown rock retaining walls sloping down to the steps, normal
  lighting. Verify on Mt Pyre and Route 115: no rock through any step, no grey above the upper grass, steps inside the
  opening with natural lighting.
- POL-51 after 19:07 (`POL-51_notch_stairs.png`): what was wrong, found by turning parts off one at a time:
  (a) Route 115's rock through the top steps = the safety floor plate (EmitSafetyFloor, laid at the lowest of a cell and
  its neighbours) - now none inside a stair notch; (b) Mt Pyre's hole by the short flight = the cut-back (lip) reaching
  5 rows into a rock mound - now the lip is only the flat rows above at the flight's top height, and with less room the
  treads are shallower (steeper), never out past the cliff foot; (c) no cut record (rock layer, cliff walls) inside a
  notch. Mt Pyre outside got flat relief cells at x24-26 rows 19-20 (tools/voxel3ds/add_relief_cells.py). Checked in
  close-ups: no rock through any step, nothing grey above the grass, steps inside the opening, side walls rock.
  Steeper where the flat ground is short: Mt Pyre west long flight (44 of 80 px), x24-26 (28/48), x27-29 (28/64).
- Brennan 21:17 on `POL-51_notch_stairs.png` (marks: `BREN_2117_stair_landings.png`): notch "looks way better - zero
  brown rock clipping". (1) The notch goes "1 tile too far north into the upper terrace ... leaving no flat grass
  walkway at the top of the stairs" - restore "a full 1-tile-wide flat green grass landing/walkway at the top of the
  stairs before the next cliff wall rises". (2) Mt Pyre west, bottom-right flight: its top step "sits slightly
  below/behind a overhanging lip of green grass" - flush with zero lip.
  Done as: the cut-back always leaves the last flat row before the next rise untouched (lip <= flat rows - 1); with
  less room the treads are steeper, still no protrusion onto the path below (17:23).
- 21:17 fix seen (`POL-51_landings.png`): a grass landing row above every flight; Mt Pyre west's bottom-right flight (x27-29 row 38) meets its landing flush in a close-up. Steeper: Mt Pyre x9-10 (28/80 px), x24-26 (12/48), x26-27 (12/16), x27-29 (12/64); Route 115 x27-28 (12/16).
- Brennan 21:41: stairs "look great now - all of the stairways sit flush with the grass landings at both the top and
  bottom with zero clipping or grey bars". Left on Mt Pyre's east side (`BREN_2141_east_ridge.png`,
  `BREN_2141_east_hole.png`): (1) upper-right rock ridge "split down the middle by a deep dark vertical gap", the outer
  wall "pinched/collapsed inward" - a solid continuous terrace; (2) right of the upper staircase behind the small round
  rock, "a missing chunk / dark jagged hole in the brown cliff wall" - seal it.
- Brennan 21:5x: east ridges "Keep two ridges" (sand strip stays raised, done); right of the small round rock "That spot, smooth it". Tried flattening cells x30-32 rows 21-25 (whole-cell heights): it opened new dark gaps and a stray grass square - reverted, NOT done. Those cells are the generator's cut cliff tiles; smoothing them needs the cliff walls rebuilt, not cell heights. Open.
- Brennan 22:18 (rebuild the corner as one contour, not single squares): tools/voxel3ds/blend_relief_region.py re-lays
  cells x30-32 rows 21-25 as one surface blended row by row between the cliff columns beside them (x29 east edge,
  x33 west edge), so the block welds to both and falls -16 -> -64 with them. The generator's rock spike (-16..0 px)
  is gone (`MTPYRE_east_corner_contour.png`: left before, right after). Left: the grass tile at x31 row 23 (grass in the
  original art) now on the slope; a thin dark slit at the small round rock's right side (was there before).
- Brennan 22:30: grass square "change it to rock" (3D only: x31 row 23 drawn as 0x071 in VoxelMesh_TileUV, map unchanged; WJPC_NO_ART_SWAP=1 off) and "fix the dark line" (the generator's cut records at x30 rows 25-26, x31 rows 24-25 - cliff face 0x0A9 on every side - removed with tools/voxel3ds/drop_relief_cuts.py). Seen: both gone (`MTPYRE_east_corner_final.png`).
- Mt Pyre summit stairs (POL-51, 2026-11-19 night, `POL-51_summit_stairs.png`): the generator (also with
  VOXEL_SPREAD_OK) laid all of rows 15-36 at one level, so the flights at rows 17 and 31 joined equal ground; the map's
  elevation bits are all 3. New tools/voxel3ds/mtpyre_summit_levels.py reads the levels from the drawing: the landing
  rows 15-16 x18-28 stays 0, the rest of rows 15-30 -16 px, rows 32-36 -32 px, faces at row 17 (x19-27) and row 31
  stepped; missing cells added (1206 -> 1681). Both flights now found and laid as notch stairs. Sea fills round the
  summit at -64 px; sea fills now drawn as far south as they are low again (default; WJPC_FILL_SEA_FLAT_ROWS=1 at its
  rows) - at its rows a band of sky showed under the summit's low south edge; with BELT_RADIUS 64 Mt Pyre outside's
  north is still sea to the horizon (checked). Open: the summit's top-right flat teal patch / rock edge, dark streaks.
- Brennan 23:28 (`BREN_2328_summit_east.png`): centre stairs "look great now"; the east rock formations (red boxes) got
  sky tears and dark cracks vs the original (blue boxes). Cause: lowering rows 15-30 / 32-36 against the unchanged
  rows north of 15 in the east. Now the lowering fades out from x32 to x36 (none east of x36): the east terraces are as
  the generator made them (`MTPYRE_summit_east_fix.png`: original / last / now). Centre stairs unchanged.
- Brennan 23:41: dark lines round the foot of every rock in the lowered summit, and two tiny sky slivers. Cause of the lines: the cut records' foot heights were not moved with their cells; mtpyre_summit_levels.py now moves each cut cell's foot by its cell's offset (`MTPYRE_summit_rock_feet.png`). Sky slivers: not seen in these pictures - asked Brennan to check.
- Brennan 23:56: extra rock ledges on the summit's cliff line north of row 18 (two bands: row 14's face, then the ridge of rows 15-16 and its face at row 17; a boxy lump by the upper stairs; pinched slices right of them; a green notch mid-right). Columns x13-19 and x29-32 rows 14-17 now one straight face from row 14's top to row 17's foot (faded to the cells beside at the range ends - a sky seam stood there first), their old cut records dropped (`MTPYRE_summit_one_wall.png`). The grass's autumn colour in the after picture is the game's own season cycle (WallyJourney_GetSeason, by the in-game clock), not this change.
- Brennan 00:43 (`BREN_0043_summit_boxes.png`): the chunk right of the upper stairs = cells x27-28 rows 15-16 (rock ridge in the drawing) counted as the landing and left high; landing is now x20-26 and the one-wall range x27-32 (`MTPYRE_summit_stair_corner.png`). His 'pitch-black boxes' at wall bases: his picture was evening light; at midday (WJPC_RTC_EPOCH test clock) the bases are brown rock - one real dark notch at the round boulder by the flower bed, still to fix. Still open: a tiny sky sliver at the top of that corner, the flat teal sea square at the NE corner and the hanging rock flap there.
- Summit NE teal square: the map's own water tiles (north rows 0-8) were at the map base, 64 px over the sea; laid at -64 (`MTPYRE_summit_ne_sea.png`). Left: a thin teal strip along that north edge and the rock flap at the NE corner; dark notch at the boulder by the flower bed; ridge cracks.
- Summit NE rock flap (Brennan 00:43): cells (48,8) blended between (47,8) and (49,8) with its cut record dropped (blend_relief_region.py, drop_relief_cuts.py), and (49,9) re-laid by hand from (48,9)'s east edge to -48 px (its NE corner stood at 0 over the -64 sea: the spike). Gone in the midday test. NOTE: these three edits are on top of mtpyre_summit_levels.py's output - re-running that tool needs them again (302/303 sea fills too).

## Brennan 2026-11-20 02:48 - overnight rules (his words, condensed)
- Keep working through the remaining POL list (finish Mt Pyre cleanup, then the next pending POL items), "clean,
  predictable fixes" to the standards set (flush ground-to-rock bases, zero skybox bleeds, solid 3D stairs/props, no
  floating or protruding geometry).
- "Do NOT make any drastic architectural changes, major terrain redesigns, or risky global overrides" without his
  approval; a problem needing a structural change / risky trade-off / creative decision: pause that item, leave it
  intact, go to the next safe one.
- Keep a list of questions and proposals; present them when he says "I am awake now" (issue, options, what each
  affects).
- Every fix: an annotated changelog entry (map, POL, what and why) plus labelled BEFORE/AFTER PNGs.
Overnight log: docs/OVERNIGHT_2026-11-20.md.

## Hoenn 3D audit - Batch 4: seas and islands (session 014PwRDj, overnight 2026-11-20)
20 places at midday (WJPC_RTC_EPOCH=1795089600), game's widest zoom, exe p118: Dewford, Routes 105-108, Mossdeep,
Sootopolis, Pacifidlog, Ever Grande, Routes 124-134. Sheets: `polish_reports/AUDIT_B4_sheet1-4.png`. Bodies and
runner: scratch `cx/body_b7_0..3.txt`, `run_b7.sh` (warps listed in the overnight log).
- Clean: Dewford, Routes 105, 107, 124 (one light patch at the right edge = shallow water, left), 125, 128-134,
  Sootopolis, Pacifidlog. Shallow-water patches kept as the original (Brennan's answer for Route 108).
- Fixed: Ever Grande east edge rock post (overnight fix 4).
- Held as questions: Ever Grande east ridges (Q6), Mossdeep trees in water (Q7), Route 126 crater (Q8), Route 108
  dark diagonal line in the sea (being checked).
- Small, not touched: tiny dark notches at cliff feet on Routes 106 (x~500,500 of its picture), 127 (left cliff
  foot) and 133 (left island).

## Brennan 2026-11-28 12:57 and 13:43 (four fixes; session 014PwRDj, worked from the Tandem session)
His words: "after catching a pokemon it keep the background from the fight up and cant see any words or letters to
rename or anything. the stairs in route 112 right of lavaridge dont work correctly you phase through part of it. the
lightning doesnt flash the whole map only the npcs this needs changed to something better." 13:43: "in the pause menu
make it to where if you go all the way to the top and hit up one more time itll go to the bottom".
- [x] **POL-60 catch: nickname screen hidden.** With 3D battles the battle's 3D scenery was drawn whenever
  gMain.inBattle was set - also over screens opened from the battle (the caught Pokemon's Pokedex page, the nickname
  screen; the Bag and party too), which lost their own backgrounds and text (only sprites came through). Fix:
  `battle_main.c` PcBattle_OwnScreen (the battle's own callbacks: BattleMainCB2, the start-up ones,
  ReshowBattleScreenAfterMenu, the link end ones); `sdl2.c` draws the 3D scenery only then. In 2D battles the screen
  was always right (checked: catch, Pokedex page, "nickname?", the keyboard).
  15:13 Brennan sent a picture: the nickname screen with the 3D world behind it and no "nickname?" box - what the
  screen looked like before this fix. Checked again with the test aid WJPC_LOG_BATTLE3D=1 (sdl2.c: logs when the 3D
  scenery would be used): in the battle "yes", then "no" from the Pokedex page on, through the nickname screen.
  Asked Brennan which build his picture came from (the fix is in builds from 8daafef9 on).
- [x] **POL-61 Route 112 stairs (the flight north-east of Lavaridge, x 20-21, y 41-45).** Brennan 14:17 sent a picture
  (the follower on the bottom steps). Cause: this flight is laid half out of the cliff - its lowest steps stick out over
  the ground rows 44-45, but a person standing on those rows was drawn at the ground's height, so the steps covered
  them (the player vanished into the stairs). Fix: `voxel_relief.c` FlightFrontLift, used by VoxelRelief_LiftAt: a
  cell in front of a half-laid flight (inside its columns, up to 3 rows below it) takes the higher of the ground and
  the flight's own step height at the sprite's depth. Old way for comparison: WJPC_STAIRS_FRONT_OLD=1. Pictures
  `polish_reports/POL-61_*` (before/after, rows 45 and 44, full size + close-ups).
- [x] **POL-62 lightning lights the whole 3D world.** Before, a bolt only lit the people (their palettes: the 2D colour
  map 19) and the rain streaks. Now a bolt lights the world cold white for a moment, as Emerald 3DS does (ctr_voxel.c
  rain: "A bolt: the world lit cold white for a moment", sun/shade light towards 1.55/1.45): `voxel_gl.c` DrawWorld
  moves the world's colour (tintMul/tintAdd, the time-of-day tint) towards (1.50, 1.55, 1.65) by the bolt
  (VoxelWorld_Lightning, kept in WorldDrawInputs.bolt for the in-between refreshes); outdoors only, not in battles.
  Test aid WJPC_3D_BOLT=0..1 holds a bolt.
- [x] **POL-63 pause menu wraps round.** `vol_start_menu.c` Vol_StartMenu_HandleInput: up from the top icon goes to
  the bottom one, and down from the bottom to the top (it used to stop with a bump).
- [x] **POL-64 rain and thunder sound real, and never speed up.** Brennan 14:17: "the rain audio sounds like static,
  lets try and find a different audio for this that sounds more realistic and doesnt get sped up when speeding up. and
  dont speed up lightning sound as well, maybe try and find a better lightning audio." The game's rain is the Game Boy
  noise channel (static). New `src/platform/weather_sound.c`: recorded MP3s in the `sounds` folder (pc_data/sounds,
  README there): rain.mp3 (loop), optional rain_heavy.mp3, thunder1.mp3, optional thunder2.mp3. Levelled on load
  (rain RMS 0.10, thunder peak 0.70), loop end blended into its start. `mp3_glue.c` WeatherGlue_AddToFrame (called
  from music_player.c after the MP3 music, per real sound frame - fast forward never speeds it up): the rain follows
  the GBA rain song on SE3 (SE_RAIN 0.6, SE_DOWNPOUR 0.85 heavy, SE_THUNDERSTORM 1.0 heavy, stop songs / none: fades
  out over 1.5 s); SE_THUNDER / SE_THUNDER2 starting on SE1 plays thunder1/thunder2. When a file is there the GBA
  song still runs (game checks unchanged) but silent. Log lines "[weather] ..." show what plays. Checked: files load,
  Route 112's storm gives "rain 1.00 (heavy)" and "thunder 1"; a small test (/tmp, throwaway noise files) showed the
  level, the half-volume setting, the fade and the thunder ending.
  **15:13 Brennan sent kindland's "rain and thunders" (CC0) and: "its base volumne is very loud, try lowering this so
  that when start up of rain happens it doesnt bust your eardrums."** Cut into pc_data/sounds rain.mp3 (12 s with no
  thunder), thunder1.mp3, thunder2.mp3 (times in its README). Levels lowered: rain RMS 0.10 -> 0.018 (under an MP3
  song at its default 0.15), thunder peak 0.70 -> 0.35; rain fades in over 4 s (was 1.5), out over 2 s. Measured
  (small test, full storm): rain RMS ~0.015-0.02, thunder peak ~0.28. In game: Route 112's storm loads all three and
  plays them. Not heard by Claude (no speaker) - Brennan to say if the level is right.
- [x] **POL-65 Weather volume setting.** Brennan 14:19: "add a weather volume in the settings to turn down weather incase
  its ever too loud". PLATFORM_SETTING_WEATHER_VOLUME (0-10, default 10, cfg `weatherVolume=`), Options > Settings >
  Audio > "Weather volume" (option_menu.c MENUITEM_PC_WEATHERVOL). Applies to the recorded rain/thunder and, when a
  file is missing, to the GBA rain/downpour/thunderstorm/thunder songs (mp3_glue.c TrackGain). Picture
  `polish_reports/POL-65_weather_volume.png`.
- Test aid: script command `set3d 0|1` (sdl2.c) - a fast 2D start, then the 3D world (under Wine a 3D frame is slow).
- [x] **POL-66 Fast forward across maps: no sky, no camera jump.** Brennan 2026-11-29 01:29 (+ video 03:36): "when fast
  forwarding the map ahead pauses for a second then loads not quick enough ... the map youre going to snaps into place
  and then brings you back"; 12:56 "continue on the map arrived late fix, then the stairs". voxel_gl.c: the belt's
  pieces kept across crossings (belt frame sBeltFrameX/Z, BeltFrame_Move, BeltCache_Age), rebuilt nearest first
  (holes before old pieces), put together every few frames from new + old; a crossing into a map not drawn yet keeps
  the camera and belt (place from last frame's maps + player continuity). Tile-sheet changes still throw the pieces
  away (old belt up until ready). Report + test script: `polish_reports/2026-11-29_ff_maps/`. Test aids:
  WJPC_TEST_FF_DRAW (sdl2.c), WJPC_CAM_LOG, WJPC_TEST_BUILD_HOLD (voxel_gl.c). Not changed yet: "MAP LATE" (a map's
  own mesh up to ~0.1 s late at fast forward, his stall log). Affects: Hoenn and Kanto belts alike (same code).
- [x] **POL-67 Stairs: Route 112's flight recessed; Route 111's flat top flight (and 8 more) recessed.** Brennan
  2026-11-29 02:07: Route 112 "bottom looks raised or open ... not flush with the ground, when going up it you
  flicker/jumping/sinking"; north of Mauville "its the top set of stairs that look flat". voxel_relief.c StairFlights:
  the listed (half-out) Route 112 flight now found and recessed like all others (WJPC_STAIRS_R112_HALF=1: old);
  RecordFlatAbove records the plain flat ground above a flight so it can be recessed (WJPC_STAIRS_NO_NEW_CELLS=1: old).
  Walking up Route 112's: no backward jump (was 1.5 tiles). Report `polish_reports/2026-11-29_stairs/`. Affects: every
  flight under unrecorded flat ground (list in the report); FlightFrontLift (POL-61) now unused for Route 112.
- [x] **POL-68 Naming keyboard: capital letters went in small.** Brennan 2026-11-29 19:38: "when naming a pokemon the
  first letter always makes itself lowercase even when you try uppercase. prioritize this and publish once fixed."
  Cause: ec06267d (decapitalize all text) also lowered the capital keyboard page (`sKeyboardChars` in naming_screen.c:
  "Abcdef" ...), so only A, G, M, T went in as capitals. Put back as before ec06267d, plus the same mistake in the Union
  Room chat capitals (text_input_strings.c), hex digits (string_util.c sDigits) and Dodrio player letters. Titles stay
  in the decapped style. Tested: new-game name screen, B then r-e-n-n-a-n: before "brennan", after "Brennan".
  Report, pictures and script: `polish_reports/2026-11-29_naming/`. Affects: every naming screen (player, rival,
  Pokémon nickname, box, online name/password/code); names already saved unchanged; kanto-port has the same old lines.
  Published as v0.12.5 (build 19e9eb63fff0; the .exe under Wine typed "Brennan" too).
- [x] **POL-69 Safari Zone expansion opens after Winona.** Brennan 2026-11-29 20:45: "unlock those areas after you beat
  Winona, not after hall of fame. prioritize and publish". SafariZone_South OnTransition: with FLAG_BADGE06_GET the
  construction workers are hidden and the expansion's people shown (the two flags the Hall of Fame sets/clears).
  Saves that already have the badge open it on their next visit. Report and pictures: `polish_reports/2026-11-29_safari/`.
  Affects: the Safari Zone south/southeast/northeast maps only; the Hall of Fame still opens it for anyone without the badge.
  Published as v0.12.6 (build a0c6fa979614; the .exe under Wine: path open with the badge).
- [x] **v0.12.8: kanto-port merged in again (Treston 2026-11-30 01:31 "Yes").** Kanto ch. 6-11 + the Kanto Hall of
  Fame record hang fix (field_effect.c). Merge conflicts: `event_objects.h` (Mimi's palette tag moved to 0x11F9 on
  kanto-port; Tandem keeps 0x11F4-0x11F8) and the test-only objcount log in `sdl2.c` (polish's kept). Built with gcc
  (`-D_WIN32_WINNT=0x0601`), ROM link fails only in tandem_link.c as before (`make release -k`). Package checked in
  2D (Hall of Fame, vault, ending). Published as v0.12.8 (build d98353eb7c00), spoiler-free notes.
- [x] **v0.12.7: kanto-port merged in (Treston 2026-11-29 21:4x).** Treston: put the Kanto work into the game and
  publish it from here (Brennan offline). `origin/kanto-port` merged into polish (8c463cb7, 07fcf9cc); one conflict,
  `src/platform/sdl2.c` VDraw: **polish's version kept** (Treston: "ignore the haze fix"). Merge fix: `getenv` declared
  at file scope in wally_journey.c (a block-scope declaration broke the falling-leaves line). Built with the gcc
  toolchain (`make -f Makefile.pc WIN=1`, so the folder has SDL2.dll + SDL2_image.dll, as the hand-made builds always
  had; no llvm-mingw on this machine); `WallysJourneyServer.exe` linked with `-D_WIN32_WINNT=0x0601` (gcc mingw's
  headers hide `inet_ntop` below Vista - LLVM's don't). `make release` stops at `tandem_link.c` (%u for u32, -Werror,
  arm-none-eabi 13) - run with `-k`, it is only there for the data files. Checked under Wine from the zip: Hoenn save
  loads, 2D and 3D. Published as v0.12.7 (build 07fcf9cc00b7) with tools/pc/publish_release.sh.
- 2026-11-29 14:48 Brennan, on the open list: mountain edges/tree bases (POL-3), background mountains as blocks
  (POL-13/40/45), backgrounds between Route 112 and Lavaridge (POL-24/30/43), the Fortree ninjas (POL-4): "these are
  fixed and good. work on the next 4" - POL-8, POL-28, POL-2, POL-41 now.
- 2026-11-29 (014PwRDj) POL-2/8/28/41 checked again on the v0.12.4 code (build 5ec88a15 + docs), his settings
  (bren.cfg, Gamma on), midday clock (WJPC_RTC_EPOCH) and one night run: Route 119 west of the Weather Institute,
  Petalburg Woods (3 spots, walking), Petalburg/Oldale house (HOUSE1, walking), Routes 104/117/120. At 1920x1080,
  2560x1440 and 3840x2160, zoom 7 (his) and zoom 1. None of the four shows: no dark box or rock squares by the
  Institute, no lines at the woods' tree bases (day or night), no floor seams in the house, no sky above the woods.
  A line finder (`polish_reports/2026-11-29_old4/seams.py`, finds his 16 Nov house lines in his picture) found none
  in 136 frames (only lines drawn in the art). Scripts in that folder. Asked Brennan to look in v0.12.4 and send a picture of any still there.
- 2026-11-29 15:02 Brennan: "close all four" - POL-2, POL-8, POL-28, POL-41 closed (none reproduced on v0.12.4).
- 2026-11-29 15:03 Brennan: "close it to" - POL-37 closed. The Polish list has no open items.

- [x] **v0.12.9: Project QA merged into polish (Brennan 2026-11-30 21:53: "Treston said its okay ... fix if any before
  merging"; 21:57: publish to the auto-updating GitHub release, no zip).** Branch `qa` (tools/qa/, docs/qa/, audit
  docs/qa/REGION_AUDIT_2D3D.md). Player-visible fixes: map-edge holes A/B and the Route 115 beach slope; Route 122's
  Mt Pyre in 3D (relief.bin layout 38, tools/voxel3ds/route122_relief.py); Mt Pyre outside/summit sea = Route 122's
  (2D + 3D) and the summit's ridges rebuilt (tools/voxel3ds/summit_relief.py, layout 303); woods' trees no longer
  buried under the flat painted floor (2D tree hillsides, region-wide); walkway rails 3D; winter Center/Mart sign
  bands keep their colour; neighbouring maps' people drawn as far out as the map's own (no popping). New QA checks:
  flicker, bgcheck, drawn_flat, stairs3d, foldcheck, treefloor, ghost log. Verified: 180 outdoor maps + caves, winter
  night, before/after: 0 new holes (1 old, Southern Island interior). **Affects / don't revert:** pc_data/voxel/relief.bin
  layouts 38, 302, 303 (regenerating relief.bin must re-run the two scripts above - tools/voxel3ds/README.md);
  voxel_mesh_builder.c (EdgeOverBelt, EmitSeamSkirt, EmitWalkwayRail, VoxelMesh_WoodFloorMean), voxel_tree.c (belt
  trees on the floor), voxel_gl.c (FaceKind bevels), wide_view.c (neighbour people box) - Kanto's 3D gets these too.
  **Published 2026-12-01** as GitHub release v0.12.9 (build c0e9a7c5dd1f, tools/pc/publish_release.sh); the server
  auto-update picks it up.
- [x] **v0.12.10** (Brennan 2026-12-01 11:51: "Run the pass and publish so it gets an update. Then continue on collecting
  fixes on QA.") - qa merged into polish (fast-forward, efc26ff6): QA C5 Southern Island stairs, C6 Safari Zone Southeast
  3D, D5/D5b the woods past the maps (lined up with the map's trees, cut trees whole, shaded - Safari SE, Petalburg Woods,
  Safari NE, Southern Island). Verify pass: plan_angles 279 views, winter night, v0.12.9 release vs this build: 0 sky holes
  either side; pictures that changed are the woods past the maps now shaded (intended). **Published 2026-12-01** as GitHub
  release v0.12.10 (build efc26ff6ba2e).
  Affects / don't revert: voxel_lighting.c (BeltTreeCaster - Kanto's woods past maps too), voxel_tree.c (a map's cut tree
  completed by the belt), voxel_relief.c (layout 290 stairs as VR's; flight steps capped by the lattice), relief.bin edge
  fills (re-run tools/voxel3ds/safari_se_relief.py then belt_align.py --fix-all after regenerating it).
- [x] **v0.12.11** (Brennan 2026-12-01 16:45: "push whatever we had up to this point to the main build so its auto
  updated") - qa fast-forwarded (ba385505): QA D7 the woods' floor as far south as its whole height (Route 123 from Route
  121, Fortree's woods), D6 the woods north of Route 123 level. Verify pass: plan_angles 279 views, winter night, v0.12.10
  vs this build: 0 sky holes either side; changed: Route 123 and Fortree (stretched crown strips gone). **Published
  2026-12-01** as GitHub release v0.12.11 (build ba385505ffb9).
  Affects / don't revert: voxel_mesh_builder.c WoodSouthBase (Kanto's woods past raised maps too); relief.bin edge fill
  layout 39 north (re-run tools/voxel3ds/route123_north_relief.py after regenerating relief.bin).
- [x] **v0.12.12** - qa fast-forwarded (2d40d15a): QA E1 Sky Pillar outside, one sea level all round (relief.bin layout
  321 only; code as v0.12.11). Checked with the release build: Sky Pillar gap test 0 holes, pictures. Project QA complete
  (docs/qa/REGION_AUDIT_2D3D.md "Final report"). **Published 2026-12-01** as GitHub release v0.12.12 (build 2d40d15a9fb2).
  Affects / don't revert: relief.bin layout 321 (re-run tools/voxel3ds/skypillar_sea_relief.py after regenerating it).
- [x] **v0.12.13** (Brennan 2026-12-01 20:25: "any fixes that are pending push to the main build before starting Project
  Prism again") - qa fast-forwarded (c0a5a7cf): QA E2 Safari Zone Pokeblock feeders in 3D (EmitFeeder), E3 Sky Pillar
  outside (7 more sea rocks as placements past/in the map - voxel_building.c draws a placement past a map's east/south
  edge; the path runs on with its dirt edges; the bottom-right rock runs on south past the map; rim pits levelled).
  Not in it: the Sky Pillar rock's rounded sides (prototype waiting for Brennan, patch kept at /home/claude/qa/
  spr_proto.patch) and Route 115 east (E4 open, both tries rejected and taken out). Verify pass: plan_angles 180
  views, winter night, v0.12.11's pictures (v0.12.12 changed only Sky Pillar) vs this build: 0 sky holes either side;
  the only picture changed over 2% is Sky Pillar outside (intended). **Published 2026-12-01** as GitHub release
  v0.12.13 (build c0a5a7cfb745).
  Affects / don't revert: voxel_building.c (placements past a map's east/south edge - Kanto maps too,
  WJPC_BELT_PLACEMENTS_OFF), voxel_mesh_builder.c FlatCellCorner / flat fills by the belt's sea (WJPC_FLAT_SEA_SIDE_OLD),
  EmitFeeder (WJPC_FEEDER_FLAT); re-run tools/voxel3ds/skypillar_sea_relief.py and skypillar_rocks.py after
  regenerating relief.bin / buildings.bin.
- [x] **v0.12.14: Project Prism** (Brennan 2026-12-11 09:14 day-56 answer "A": merge Prism into polish; 10:05: "If
  everything is good publish to the main game") - origin/prism merged into polish (7256ac97, no conflicts; the work
  machine archive stays on prism). Options > Pokemon Sprites > Black-White: animated Black-White style battle sprites
  for every Pokemon and form, their cries, trainer/player/outfit sprites. Checked: battles with it on and off, a double
  battle, the 3D overworld on and off, the release exe. The zip is 194 MB (build/prism/gen5 171 MB + cries), over
  GitHub's 100 MB push limit: tools/pc/publish_release.sh now pushes a zip over 95 MB in parts and the workflow
  (tools/pc/release/publish-release.yml) joins them. **Published 2026-12-11** as GitHub release v0.12.14 (build
  7256ac9743c4). Affects / don't revert: the Prism files (docs/TASKS.md PRISM entry); a package needs build/prism/gen5
  and build/prism/cries (tools/prism/bw_fetch.sh, cries_fetch.sh) or the option shows the game's own sprites.
- [x] **v0.12.15: the update to v0.12.14 didn't all come** (found 2026-12-11 while finishing Project Tandem, Brennan 10:23
  "Work on project tandem to finish that work"): v0.12.14's folder had 8,371 files and the updater's list takes 4,096
  (server and games) - a player's game would get the new exe and 4,082 of the 7,196 Black-White pictures, none of the cries,
  and then count itself up to date. It never reached players: the zip had no cloud-server folder (the Linux server wasn't
  built before packaging), so the server's update script stopped and kept giving out v0.12.13; publish_release.sh now
  refuses such a zip. Fix: the pictures in 10 pack files (tools/prism/gen5_pack.py; prism_bw.c reads packs,
  then files), 1,193 files; make_package.sh refuses 4,096 or more (the games already out can't take more); the new game and
  server take any number. Tested with a game capped at 4,096 and the server built from the zip's cloud-server folder as the
  cloud computer builds it (docs/TANDEM_TASKS.md S3): every file, the same packs, up to date on the second start.
  **Published 2026-12-11** as GitHub release v0.12.15 (build c702afb27ed5; Brennan 10:56 "publish v0.12.15 as a GitHub
  release. Do this anytime I say to publish something."; his friend had found v0.12.14 wasn't in the game).
  Affects / don't revert: tools/pc/make_package.sh (gen5_pack.py, the 4,096 check), src/platform/prism_bw.c
  PrismLoadPng, src/platform/tandem_update.c ReadCache / MAX_FILES, src/platform/tandem_net.c UpdAdd (growing list).

- [x] **v0.12.16 published 2026-12-11 20:3x** (Brennan 20:30 "publish it"): build f6aa12bb0421, Project Prism Changes 1-9
  (battle-end pictures, settings moved to Looks, Nurse Joy, Poke Maniac costume, Bug Maniacs/Collectors, 28 townspeople,
  3D re-decode). Zip 190,907,208 bytes, latest = v0.12.16.

- [x] **v0.12.17 published 2026-12-12 12:2x** (Brennan 12:24 "publish"): build 4be26036942c, Project QA Changes 1-8
  (pyramid sky/stripes/line, Route 115 mountain + forest, Sky Pillar rock as the island's relief) and Project Prism
  Change 10 (battle pictures of a Pokemon a move draws on a background no longer cut by the other's box).
  Zip 190,918,552 bytes, latest = v0.12.17.
