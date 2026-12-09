# Kanto visual audit (one picture of every Kanto map, 2D or 3D)

Used for the 2026-11-30 and 2026-12-09 audits (session 019khs4X, Project ARIA). Results and findings:
`docs/KANTO_OVERNIGHT_2026-11-30.md` ("Audit").

- `audit_maps.json` - 419 Kanto maps: `[MAP_ID, group, num, x, y, MAP_TYPE_*]`. The spot is a walkable tile next to
  the map's first warp. Group/num are the game's numbers at the time of the audit: if maps are added in the
  middle of a group, regenerate them (new maps are appended, KANTO_TASKS rule 8, so this should not happen).
- `audit_lane.sh LANE_DIR FROM TO [MODE]` - writes a test script per 15 maps (boot, `warp`, wait, `winshot`),
  runs the game, keeps 640x360 pictures in `LANE_DIR/audit3d/aNNN.png` (or `$PICS`), skips maps already shot.
  Two or three lanes can run at once (separate folders and Wine prefixes) on different index ranges, sharing
  one `PICS` folder.
- `run_lane.sh.example` - the Wine runner each lane needs (copy as `run_lane.sh`, set the paths).
- `flag.py` - run in the folder holding `audit3d/`: lists missing, black, white, whitish (more than 35% near-white)
  and same-as-previous pictures (writes `flagged.json`). Same-as-previous is normal for look-alike rooms (Lost Cave,
  SS Anne cabins, Trainer Tower floors...); whitish is normal for the white caves with Gamma Lighting on (DLX-29).
- `mk3d.py A B` - contact sheets of 24 pictures (`sheets3d/sNNN.png`) for indices A..B, to review by eye.

The lanes used a test save from earlier Kanto testing (`g.sav`, not in the repo); the script only needs a save
that continues into the overworld. It sets the ARIA story var to 46 so story-gated people and maps are in their
late state. Pictures taken in the first frames after a warp can catch
a map mid-load (grey or wrong map): retake those before calling them bugs.
