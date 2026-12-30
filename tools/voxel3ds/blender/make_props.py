#!/usr/bin/env python3
"""The game's furniture and machines as Blender models: make_props.py [NAME ...]      (all of them without a name)

Run with Blender's Python (pip install bpy, or `blender -b -P make_props.py -- NAME`). Each function below builds one prop
out of the kit (wjkit.py), its colours and pieces of picture taken from the game's own drawings; it is written as
props/NAME.glb. PLACES (places_*.json beside this file) say where each stands; glb_to_game.py puts them there.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wjkit import Art, Prop, Rect, PROPS  # noqa: E402

ALL = {}


def prop(f):
    ALL[f.__name__] = f
    return f


def paint(text, **pal):
    """a little picture from letters: one line a row of pixels, pal: letter = '#rrggbb'; '.' clear"""
    rows = [r.strip() for r in text.strip().split('\n')]
    w = max(len(r) for r in rows)
    im = Image.new('RGBA', (w, len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                v = pal[c]
                im.putpixel((x, y), (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), 255))
    return im


# --- the houses' chair -----------------------------------------------------------------------------------------------
CHAIR = dict(o='#414a6a', l='#ffcd8b', m='#f68b62', d='#cd6239', k='#ac5a31', g='#8b8b94')


def chair(name, back):
    """The orange chair of the towns' houses (General building 0x344, 0x345 and its like), `back`: which side its back is on
    (E, W, N, S). Brennan: "chairs need to be 3D" - the old one was a slab 5 px high with a 5 px lip for a back."""
    p = Prop(name, 1, 1)
    c = {k: p.color(v) for k, v in CHAIR.items()}
    seat = p.add(paint('''
        mmmmmmmmmm
        mllllllllm
        mllmllmllm
        mlllmmlllm
        mllmllmllm
        mlllmmlllm
        mllmllmllm
        mllllllllm
        mmmmmmmmmm''', **CHAIR))
    rim = p.add(paint('''
        mmmmmmmmmmmm
        dddddddddddd
        kkkkkkkkkkkk
        oooooooooooo''', **CHAIR))
    inner = p.add(paint('''
        oooooooooo
        ommmmmmmmo
        omllllllmo
        omllllllmo
        omllllllmo
        omllllllmo
        omllllllmo
        ommmmmmmmo
        ommmmmmmmo''', **CHAIR))
    outer = p.add(paint('''
        oooooooooo
        oddddddddo
        odkkkkkkdo
        odkkkkkkdo
        odkkkkkkdo
        odkkkkkkdo
        odkkkkkkdo
        oddddddddo
        okkkkkkkko''', **CHAIR))
    edge = p.add(paint('''
        oooo
        olmo
        olmo
        olmo
        olmo
        olmo
        olmo
        olmo
        odko''', **CHAIR))
    crown = p.add(paint('''
        oooooooooo
        ollllllllo
        ommmmmmmmo
        oooooooooo''', **CHAIR))
    leg = p.add(paint('''
        og
        og
        og
        oo''', **CHAIR))
    # built with its back in the east, seat to the west; then turned
    for x, z in ((2.5, 4.0), (2.5, 11.5), (11.5, 4.0), (11.5, 11.5)):
        p.box(x, 0, z, x + 2, 4, z + 2, leg, None, leg, leg, leg)
    p.box(2, 4, 3.5, 14, 7, 14, rim, None, rim, rim, rim, c['k'])
    p.quad((2, 7, 3.5), (14, 7, 3.5), (14, 7, 14), (2, 7, 14), c['d'])
    p.box(2.5, 7, 4, 10.5, 8.2, 13.5, c['m'], seat, c['d'], None, c['d'])
    p.box(10.5, 7, 3.5, 14, 16, 14, edge, crown.turn(), inner, outer, edge.flip())
    p.moved(turn={'E': 0, 'S': 1, 'W': 2, 'N': 3}[back], about=(8, 8.75))
    return p


@prop
def chair_e():
    return chair('chair_e', 'E')


@prop
def chair_w():
    return chair('chair_w', 'W')


def main():
    names = [a for a in sys.argv[1:] if not a.startswith('-')] or list(ALL)
    if '--' in sys.argv:
        names = sys.argv[sys.argv.index('--') + 1:] or list(ALL)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in names:
        ALL[n]().save()


if __name__ == '__main__':
    main()
