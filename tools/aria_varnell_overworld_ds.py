#!/usr/bin/env python3
"""Varnell's overworld sprite, v8 DRAFT (DS style: nine 32x32 frames in Gen 3 order).

Owner, 2026-12-05: "remake varnells sprite based upon everything Brennen learned with sprites to make it as good as
possible". Project Prism (Brennan's branch `prism`, docs/PRISM_TASKS.md) moves people to DS-style 32x32 sprites
(Black 2/White 2 matches, then the Facets sets for everyone else), with every source credited. So v8 is the approved
v7 recipe (Steven's hair on top, the Scientist's face, glasses and lab coat below, recoloured to Varnell's battle
picture: grey hair, goatee, black turtleneck and gloves, dark trousers, red lapel pin) redone from DS-style sprites.

Sources (not drawn by hand; every pixel comes from one of these two, recoloured):
  hair:  Facets COMMUNITY  assets/npcs/community/gen3/rse/STEVEN.png       (KyleDove, Jext and Hyo)
  body:  Facets DIEGO      assets/npcs/diego/gen3/rse/SCIENTIST_1.png      (DiegoWT, OW PACK v2)
  Facets: github.com/ElvieBlooms/facets (code MIT); its README: each set "free to use with credit".
  Get them:  git clone --filter=blob:none --sparse https://github.com/ElvieBlooms/facets
             cd facets && git sparse-checkout set --no-cone /assets/npcs/community/gen3/rse/STEVEN.png \
                 /assets/npcs/diego/gen3/rse/SCIENTIST_1.png

usage: python3 -I tools/aria_varnell_overworld_ds.py FACETS_DIR [slate|v7]
  writes graphics/object_events/pics/people/varnell_ds.png (288x32, 4bpp-ready, index 0 transparent) and
  graphics/object_events/palettes/varnell_ds.pal (15 colours + transparent). Hair: 'slate' (default, nearer his
  battle picture's dark grey) or 'v7' (v7's lighter purple-grey).
NOT used by the game until the owner approves it (the game still draws v7, 16x32).
"""
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACETS = sys.argv[1]
HAIRSET = sys.argv[2] if len(sys.argv) > 2 else 'slate'
NPCS = os.path.join(FACETS, 'assets', 'npcs')
st = Image.open(os.path.join(NPCS, 'community/gen3/rse/STEVEN.png')).convert('RGBA')
sc = Image.open(os.path.join(NPCS, 'diego/gen3/rse/SCIENTIST_1.png')).convert('RGBA')
KIND = ['down', 'up', 'side', 'down', 'down', 'up', 'up', 'side', 'side']
BLACK = (0, 0, 0)
HAIR = {'v7': [(166, 158, 198), (100, 90, 124), (60, 50, 76)],          # v7's approved hair colours
        'slate': [(132, 122, 150), (90, 80, 108), (56, 48, 70)]}[HAIRSET]  # darker, nearer his battle picture
SKIN1, SKIN2, SKINO = (248, 208, 184), (216, 160, 120), (120, 64, 64)  # the DS sets' own skin (as Prism's people)
WHITE, COAT2, COAT3 = (232, 232, 248), (184, 184, 216), (128, 128, 144)
NECK, DARKEST, PANTS = (52, 50, 68), (28, 26, 36), (40, 36, 52)
GREY, RED = (152, 152, 160), (222, 49, 57)
PALETTE = [BLACK] + HAIR + [SKIN1, SKIN2, SKINO, WHITE, COAT2, COAT3, NECK, DARKEST, PANTS, GREY, RED]
TRANSPARENT = (115, 197, 164)                                          # index 0, as v7
S_HAIR = {(168, 200, 216): HAIR[0], (112, 152, 176): HAIR[1], (56, 88, 112): HAIR[2]}
C_HAIR = {(107, 107, 141): HAIR[0], (72, 72, 96): HAIR[1], (40, 40, 64): HAIR[2]}
FRAME = {(40, 40, 64): DARKEST, (72, 72, 96): NECK, (107, 107, 141): HAIR[1]}   # the glasses' frame
SKINS = (SKIN1, SKIN2, SKINO)
GLOVE = {SKIN1: NECK, SKIN2: DARKEST, SKINO: BLACK}


def fr(im, i):
    return im.crop((0, i * 32, 32, i * 32 + 32))


def keep_hair_xy(kind, x, y):
    """Steven's hair is kept down to the brow (row 16); below it only at the sides / behind the ear, never over
    the face. Seen from the back, all of his head is used."""
    lim = 21 if kind == 'up' else 16
    if y <= lim:
        return True
    if y > lim + 2:
        return False
    if kind == 'down':
        return x <= 9 or x >= 21
    if kind == 'side':
        return x >= 15
    return True


def steven_hair(px, x, y, kind):
    v = px[x, y]
    if v[3] == 0 or not keep_hair_xy(kind, x, y):
        return None
    rgb = v[:3]
    if rgb in S_HAIR:
        return S_HAIR[rgb]
    if rgb == BLACK:      # his outline, where it borders kept hair
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if 0 <= xx < 32 and 0 <= yy < 32 and px[xx, yy][3] and px[xx, yy][:3] in S_HAIR \
                    and keep_hair_xy(kind, xx, yy):
                return BLACK
    return None


def components(px, colours):
    seen, comps = set(), []
    for y in range(32):
        for x in range(32):
            if (x, y) in seen or px[x, y][3] == 0 or px[x, y][:3] not in colours:
                continue
            stack, comp = [(x, y)], []
            seen.add((x, y))
            while stack:
                a, b = stack.pop()
                comp.append((a, b))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c, d = a + dx, b + dy
                    if 0 <= c < 32 and 0 <= d < 32 and (c, d) not in seen and px[c, d][3] \
                            and px[c, d][:3] in colours:
                        seen.add((c, d))
                        stack.append((c, d))
            comps.append(comp)
    return comps


def build(i):
    kind = KIND[i]
    sp, cp = fr(st, i).load(), fr(sc, i).load()
    hands = set()        # the Scientist's hands: skin areas that don't reach the face
    for comp in components(cp, set(SKINS)):
        if min(y for _, y in comp) > 20:
            hands.update(comp)
    tie = [(x, y) for y in range(32) for x in range(32)
           if cp[x, y][3] and cp[x, y][:3] in ((88, 120, 168), (48, 72, 112))]
    out = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    op = out.load()
    for y in range(32):
        for x in range(32):
            v = cp[x, y]
            if v[3] == 0:
                continue
            rgb = v[:3]
            if kind == 'up' and y <= 21 and (rgb in C_HAIR or rgb == BLACK):
                continue                                   # the back of the head is all Steven's
            if (x, y) in hands:
                op[x, y] = GLOVE[rgb] + (255,)             # black gloves
                continue
            if y < 22:
                glasses = kind != 'up' and 16 <= y <= 19 and \
                    ((kind == 'down' and 10 <= x <= 20) or (kind == 'side' and 9 <= x <= 14))
                if glasses and rgb in FRAME:
                    op[x, y] = FRAME[rgb] + (255,)
                elif rgb in C_HAIR:
                    op[x, y] = C_HAIR[rgb] + (255,)
                else:
                    op[x, y] = v
            else:
                body = {(152, 152, 160): NECK,            # shirt -> black turtleneck
                        (88, 120, 168): PANTS, (48, 72, 112): DARKEST,   # tie -> turtleneck
                        (107, 107, 141): COAT3,
                        (72, 72, 96): PANTS, (40, 40, 64): DARKEST}      # trousers
                op[x, y] = (body[rgb] + (255,)) if rgb in body else v
    for y in range(32):
        for x in range(32):
            h = steven_hair(sp, x, y, kind)
            if h:
                op[x, y] = h + (255,)
    if kind != 'up':      # goatee: the chin's bottom row in grey (as v7, Blaine-style)
        face = [p for comp in components(op, {SKIN1, SKIN2}) if min(y for _, y in comp) <= 20 for p in comp]
        if face:
            bottom = max(y for _, y in face)
            for x, y in face:
                if y == bottom:
                    op[x, y] = GREY + (255,)
    if kind == 'down' and tie:      # red lapel pin on his left (the viewer's right), as his battle picture
        tx, ty = min(x for x, _ in tie), min(y for _, y in tie)
        for cand in ((tx + 3, ty + 1), (tx + 3, ty), (tx + 4, ty + 1), (tx + 2, ty + 1)):
            if op[cand][3] and op[cand][:3] in (WHITE, COAT2):
                op[cand] = RED + (255,)
                break
    for y in range(32):
        for x in range(32):
            v = op[x, y]
            if v[3] and v[:3] not in PALETTE:
                raise SystemExit('frame %d (%d,%d): colour %s not in the palette' % (i, x, y, v[:3]))
    return out


def main():
    frames = [build(i) for i in range(9)]
    pal = [TRANSPARENT] + PALETTE
    assert len(pal) == 16
    strip = Image.new('P', (32 * 9, 32), 0)
    strip.putpalette([c for p in pal for c in p] + [0] * (768 - 48))
    sp = strip.load()
    for i, f in enumerate(frames):
        fp = f.load()
        for y in range(32):
            for x in range(32):
                if fp[x, y][3]:
                    sp[i * 32 + x, y] = pal.index(fp[x, y][:3])
    png = os.path.join(ROOT, 'graphics/object_events/pics/people/varnell_ds.png')
    strip.save(png, transparency=0)
    with open(os.path.join(ROOT, 'graphics/object_events/palettes/varnell_ds.pal'), 'w', newline='') as f:
        f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % p for p in pal))
    print('wrote', png, '(hair: %s)' % HAIRSET)


if __name__ == '__main__':
    main()
