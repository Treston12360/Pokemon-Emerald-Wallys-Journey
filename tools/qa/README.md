# Project QA tools (Brennan, 2026-11-29)

Automated 3D inspection of the real game. Plan and audit: `docs/qa/`. Progress: `docs/qa/PROGRESS.md`.
These programs only read the game's own test output (test scripts, `winshot`, `WJPC_DUMP_TERRAIN_ALL`,
`WJPC_DUMP_MVP`); they change nothing in the game.

- `map_info.py MAP [--grid]` - a map's warp numbers, size, neighbours, doors, people, passable tiles (game data).
- `plan_presets.py OUT [--maps A,B] [--batch N]` - camera stops for every Hoenn map + test-script batches.
- `run3d.sh EXE OUT BODY [WxH]` - one run of the Windows game under Wine + Xvfb, 3D on; pictures, camera matrix per
  picture, mesh dump. Needs Wine (`/opt/wine-dl/...`), a prefix, Brennan's save/cfg (`QA_SAVE`, `QA_CFG`; tandem
  lines are stripped). Put `wait 120`+ after each winshot.
- `run_all.sh EXE PLAN RESULTS [WxH]` - every batch in turn; restartable; `touch RESULTS/STOP` stops after a batch.
- `gapcheck.py SHOTS OUT.json` - holes (magenta enclosed by the scene) in the F7 gap pictures, full size, close-ups.
- `geometry/` - exact mesh checks (see its README).
