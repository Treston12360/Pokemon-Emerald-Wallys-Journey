# Gamma Lighting wash-out check (DLX-29)

Why: with the Gamma Lighting option on, the white caves (Navel Rock, Dotted Hole, then Icefall Cave and Seafoam
Islands) turn almost white in 2D and 3D. Cause: the Gamma bloom (threshold 0.4 on luminance x exposure 2.06,
intensity 6 - DLX-9) adds a lot of light when most of the screen is bright. See `docs/DELUXE_WORK_QUEUE.md` DLX-29.

These tools run the game's own 2D lighting code (`src/platform/gamma2d.c`, unchanged) on a map picture drawn
from the repo data, so every map can be checked in seconds without running the game.

## Build the driver (from the repo root)
    gcc -O2 -DGAMMA2D_NO_THREADS -iquote include src/platform/gamma2d.c \
        tools/gamma_lighting/washout/g2d_main.c -lm -o tools/gamma_lighting/washout/g2d
(`-iquote`, not `-I`: the repo's `include/strings.h` would shadow the system one.) It reads
`docs/gamma/gamma_clouds.bin` (set `G2D_DATA` for another folder). Run it from the repo root.

## Files
- `viewrender.py` - draws the 2D view (384x216 map pixels, the size of the game's non-indoor field picture)
  around a tile, from layouts.json + tilesets (FireRed 640/640/7 split or Emerald 512/512/6), border blocks
  included. Bottom and top layers only: no people, no tile animations, no seasonal recolour. Output: raw BGR555.
- `g2d_main.c` - `g2d in.raw w h room out.ppm`; room as `WideView_GammaRoom()` (0 outdoors, 1 Granite Cave,
  2 Dewford gym, 3 any other cave).
- `sweep.py maps.json OUTDIR` - every outdoor/cave map in the list (format `[MAP_ID, group, num, x, y,
  MAP_TYPE_*]`, e.g. `tools/kanto_visual_audit/audit_maps.json`), prints "contrast kept" (5th..95th percentile
  brightness range lit / plain) and saves plain + lit pictures.

## Checked 2026-12-09 (session 019khs4X)
Darkest pixel of Dotted Hole B1F: 203 here vs 205 in the game's own 2D window shot (Wine), so the offline
result matches the game. Contrast kept (1.00 = unchanged): Kanto outdoors 0.74-1.0; dark caves 0.7-1.2;
Navel Rock 0.08-0.22 (Base 0.55); Dotted Hole 0.23-0.27; Icefall Cave 0.28-0.54; Seafoam Islands 0.41-0.47;
Tanoby chambers 0.65.
