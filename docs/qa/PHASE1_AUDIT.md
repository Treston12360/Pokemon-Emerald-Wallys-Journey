# Project QA - Phase 1 audit of the existing testing system

Session 014PwRDj for Brennan, 2026-11-29 (written overnight; Brennan asleep). Branch `qa` (from `polish` v0.12.6).
Read-only: nothing in the game was changed for this audit. Scope (Brennan): every Hoenn map - towns, routes, caves,
underwater, indoors. Kanto is Treston's and left out ("hoenn for now").

## 1. What exists today

### 1.1 Driving the real game (good - reused as is)
- **Test scripts** (`WJPC_SCRIPT=file`, `src/platform/sdl2.c` `TestStep`): the real game reads commands each frame -
  `warp G N X Y`, `wait F`, `waitfor free|locked|action|moves MAX`, `press KEYS N`, `ff N` (fast forward),
  `set zoom N` (Settings), `set3d 0|1`, `fxkey N` (as pressing F1-F12), `winshot FILE`, `objcount LABEL` (where every
  person and the player are, with map number), and battle aids. All marked "test aid"; they do nothing in normal play.
- **`winshot`** saves the whole window exactly as drawn (`SDL_RenderReadPixels` of the real renderer), at the window
  size (`WJPC_WINDOW=1920x1080`). This *is* the real renderer, as Brennan's rules ask. It writes a raw PPM picture
  (6 MB at 1080p) even when named .png - must be converted at once (the disk filled once).
- **3D on this machine**: only the Windows .exe under Wine with a headless X screen (Xvfb) draws 3D (software
  OpenGL, no graphics card). The Linux build's test mode has no 3D. Measured tonight: Route 113, 5 places with
  pictures, 39-43 seconds - fast enough for every map overnight.
- **Fixed clock** (`WJPC_RTC_EPOCH`) so day/night is the same every run; `WJPC_TEST_NO_BATTLES=1` stops wild
  battles; `WJPC_NO_UPDATE=1` stops the update check.

### 1.2 3D debug switches already in the game (good - reused)
- **F1-F12 effect toggles** (`ToggleFx`, also `fxkey N` in scripts): F1 cloud shadows, F2 glow (bloom), F3
  anti-aliasing, F4 3D every refresh, F5 depth blur, F6 crack fill, **F7 magenta background (gap test)**, F8 ground,
  F9 trees, F10 models (fences, buildings), F12 far ground ring. Lets a test isolate a layer.
- **Exact mesh dumps**: `WJPC_DUMP_TERRAIN_ALL=dir` writes every loaded map's built 3D triangles (terrain per texture
  page, trees, models) plus where the map sits (`.origin`). 24 bytes a corner: x, y (height), z, u, v, shade.
  This is the strongest base for exact geometry checks (holes, cracks, overlapping faces) - numbers, not pictures.
- **Camera matrix dump**: `WJPC_DUMP_MVP=file` writes the camera's matrix every frame and where each shown map is
  drawn - lets a tool find which 3D face is under any pixel of a picture (`tools/pc/gapscan/pick.py`).
- Many narrower dumps and logs (stairs, trees, edges, seams, quads at a point, camera log `WJPC_CAM_LOG`, FPS log
  `WJPC_FPS_LOG`, a Windows sampling profiler `WJPC_PROFILE`, 3D build time `WJPC_3D_BUILD_MS`).
- Zoom and angle: `set zoom 7` is the player's widest zoom; Options camera angle Top 40 / Angled 32 / Low 26 degrees.
  `WJPC_TEST_3D_ZOOM` goes further out than players can - **not used** for QA pictures (Brennan 2026-11-19: pictures
  at the game's own widest zoom).

### 1.3 Earlier test tools (partly reusable)
- `tools/pc/test3d/` (Polish 3D audit runner) and `tools/pc/gapscan/` (F7 magenta gap scan, `holes.py` finds
  magenta inside the scene = holes; `pick.py` names the face under a pixel). Worked, but paths point at an old
  scratch folder, the gap scan shrinks pictures to 960 wide (small holes vanish), and nothing ties results together.
- `tools/voxel3ds/coplanar_check.py`: overlapping flat ground faces (z-fighting) - horizontal faces only.
- `tools/pc/compare/`: GBA vs PC picture comparison (needs the GBA ROM, which is no longer made - not usable).
- `test/`: the engine's own C tests (battles, items) run on a GBA emulator - not usable for the PC game and not about 3D.

## 2. What is missing (against Brennan's 8 phases)

| Phase | Exists | Missing |
|---|---|---|
| 2 Map inspection, camera presets | warp + picture; zoom/angle settings | A list of stops per map from the game's data; a runner for many maps; knowing where the player really ended up |
| 3 Geometry | exact mesh dumps; horizontal overlap check | A checker for open edges, cracks, T-junctions, broken (zero-size) triangles, overlaps at any angle, seams between neighbouring maps |
| 4 Textures and lighting | layer toggles; bloom/exposure switches | Checks for stretched textures, missing/black textures, overexposed or crushed-dark areas - pictures can only make these *suspected* |
| 5 Visual regression | winshot; fixed clock | Approved reference pictures, a comparer with tolerances that ignores moving things (falling ash, water, people walking), a "never overwrite references" rule |
| 6 Performance | FPS log, profiler, build-time log | Numbers per map; any meaning beyond "compared with the last build on this same machine" (software drawing here is not Brennan's PC) |
| 7 Report | - | One report per map: confirmed vs suspected, close-ups, positions |
| 8 Rules | tests are env/script only | Written down here; QA code stays in `tools/qa/` and test aids |

## 3. Honest limits found
- **Camera**: always looks north, follows the player (`voxel_camera.c`). A "camera preset" is a player position plus
  the player's own zoom and angle. Other angles (looking south, close-ups from the side) would need a test-only
  camera - a game change, so only proposed (plan), not done.
- **Moving things**: falling ash on Route 113, water, flowers, walking people and the follower Pokémon change every
  picture. Picture comparison must mask them or allow for them; geometry checks are not affected.
- **Map scripts on arrival** can hold the player or move them (cutscenes); a warp-only test may not see a map the
  way a player would. Each stop logs where the player really is (`objcount`).
- **Underwater maps**: warping there without diving puts the player on the sea floor normally; the 3D map still
  loads, which is what the geometry checks need. Noted per map.
- **Performance figures here are not Brennan's PC.** Software drawing on 2 cores. Only build-vs-build on this machine.
- **Picture checks are suspicions**: anything found only from colours (z-fighting flicker, overexposure, "too dark")
  is labelled SUSPECTED with the picture for Brennan to judge. Only exact checks (mesh numbers; "nothing drawn here"
  in the magenta test) are CONFIRMED - and CONFIRMED still means "this is really there", not "a player will mind".

## 4. Tonight (no game changes)
Built in `tools/qa/` (separate programs; the game is untouched): `map_info.py` (map facts from the game's data),
`plan_presets.py` (camera stops for all 503 Hoenn maps used by the game - 1,227 stops), `run3d.sh` (one game run,
copies the camera matrix for each picture), `run_all.sh` (all batches, processed as they finish),
`gapcheck.py` (full-resolution holes in the magenta test, with close-ups), and - by the helper - a geometry checker.
Left out of the map list: 13 maps the game never uses (names with "Unused") and the 2 Route 104 prototype maps.
