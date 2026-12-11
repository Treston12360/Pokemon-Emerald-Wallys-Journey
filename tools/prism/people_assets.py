#!/usr/bin/env python3
"""Project Prism: remake the build's converted copies of the overworld people's pictures.

usage: people_assets.py REPO        (run after tools/prism/people_ow.py AND tools/pc/hicolor.py, then touch
                                     src/event_object_movement.c and build)
Makefile.pc never remakes build/assets/graphics/prism/ow/game/people/<Name>.png_mwidth_N__mheight_N.4bpp when the
picture changes (docs/KANTO_TASKS.md), so a changed person kept the old one (2026-12-11: Nurse Joy's Change 1 picture
never reached the game) and a new person has none (the build stops). This makes every person's copy from the picture
as it is now, at the size src/data/object_events/prism_people_gfx.h asks for.
It must run after hicolor.py: people_ow.py writes each 16-colour picture blank and hicolor.py fills in its pixels (a
copy made in between is all see-through: everyone vanished from the overworld on 2026-12-11 that way).
"""
import os, re, subprocess, sys

REPO = sys.argv[1]
P = lambda *a: os.path.join(REPO, *a)
hdr = open(P('src/data/object_events/prism_people_gfx.h')).read()
out = P('build/assets/graphics/prism/ow/game/people')
os.makedirs(out, exist_ok=True)
n = 0
for name, m in re.findall(r'INCGFX_U32\("graphics/prism/ow/game/people/(\w+)\.png", "\.4bpp", "-mwidth (\d+) -mheight \d+"\)', hdr):
    src = P('graphics/prism/ow/game/people', name + '.png')
    subprocess.run([P('tools/gbagfx/gbagfx'), src, os.path.join(out, '%s.png_mwidth_%s__mheight_%s.4bpp' % (name, m, m)),
                    '-mwidth', m, '-mheight', m], check=True)
    n += 1
print(n, 'people remade in', out)
