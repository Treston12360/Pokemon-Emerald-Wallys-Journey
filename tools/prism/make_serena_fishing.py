#!/usr/bin/env python3
"""Serena's fishing frames from the game's Leaf fishing sprite, the way make_calem_fishing.py (Brennan's script) makes
Calem's from Red's.

usage: python3 -I tools/prism/make_serena_fishing.py --src graphics/object_events/pics/people/leaf/green_fish.png \
           --out graphics/prism/sources/sheets/8_Calem_fishing_script/serena_fishing_from_leaf.png

Brennan 2026-12-04 (Prism day-10 answer 4 "B"): "Make hers the same way from the game's Leaf fishing frames, using
colours from her walking sheet". Every colour of Leaf's sprite is mapped to the colour that plays the same part on
Serena's walking sheet (graphics/prism/ow/serena/normal.png): white hat -> pink hat, brown hair -> blond hair, blue top
-> dark top, skin -> her skin. Red is both Leaf's hat band and her skirt: inside the hat (the patch of hat colours that
reaches highest in each frame, 4-connected, with the red touching it) it becomes Serena's dark hat band, elsewhere her
red skirt. Outlines, the rod and Leaf's yellow bag stay as they are.
"""
import argparse
from PIL import Image

HAT = {(238, 238, 255): (232, 117, 120), (180, 180, 213): (222, 56, 61)}
BAND_IN_HAT = {(197, 57, 57): (157, 26, 29), (106, 41, 41): (120, 64, 64)}
REST = {
    (197, 57, 57): (222, 56, 61), (106, 41, 41): (157, 26, 29), (255, 106, 74): (238, 93, 61),   # skirt reds
    (172, 123, 65): (247, 212, 77), (123, 65, 65): (194, 142, 46),                              # hair
    (65, 65, 213): (60, 60, 60), (115, 164, 197): (134, 134, 134), (57, 57, 123): (64, 40, 56),  # top
    (222, 148, 115): (208, 152, 112), (255, 197, 148): (248, 208, 184),                         # skin
}
FW = FH = 32


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    src = Image.open(a.src).convert('RGBA')
    bg = src.getpixel((0, 0))[:3]
    sp = src.load()
    out = Image.new('RGBA', src.size, (0, 0, 0, 0))
    op = out.load()
    for f in range(src.width // FW):
        ox = f * FW
        # the hat: the patch of hat colours (plus the band's reds touching it) reaching highest in the frame
        hatcol = set(HAT) | set(BAND_IN_HAT)
        seen, hat = set(), set()
        for y in range(FH):
            for x in range(ox, ox + FW):
                if hat or (x, y) in seen or sp[x, y][:3] not in HAT:
                    continue
                todo = [(x, y)]
                seen.add((x, y))
                comp = []
                while todo:
                    cx, cy = todo.pop()
                    comp.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if ox <= nx < ox + FW and 0 <= ny < FH and (nx, ny) not in seen and sp[nx, ny][:3] in hatcol:
                            seen.add((nx, ny))
                            todo.append((nx, ny))
                if len(comp) >= 8:
                    hat = set(comp)
        for y in range(FH):
            for x in range(ox, ox + FW):
                r, g, b, al = sp[x, y]
                if al == 0 or (r, g, b) == bg:
                    continue
                c = (r, g, b)
                if (x, y) in hat:
                    c = HAT.get(c, BAND_IN_HAT.get(c, c))
                else:
                    c = REST.get(c, c)
                op[x, y] = c + (255,)
    out.save(a.out)
    print('Serena fishing sheet ->', a.out)


if __name__ == '__main__':
    main()
