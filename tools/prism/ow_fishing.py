#!/usr/bin/env python3
"""Project Prism P5: fishing with the DS frames (Brennan 2026-12-03, day-7 question 1: "B" - "Do the engine work so the
new outfits fish with their DS frames").

usage: ow_fishing.py SHEETS_DIR OW_DIR [--report]
  SHEETS_DIR = graphics/prism/sources/sheets (Brennan's sheets, see its README)
  OW_DIR     = graphics/prism/ow (reads <outfit>/normal.png for the standing frames; writes <outfit>/fishing.png)

The game's fishing sprite: 12 frames, 0-3 facing west, 4-7 north, 8-11 south, each going from the rod raised to the
line out (sAnim_TakeOutRod*: frames 0->3; put away: 3->0; hooked: 2/3). East = west mirrored, as for every outfit sprite.
Sources, the same families the outfit's walking sprites come from:
  nate, rosa     DiegoWT OW PACK "B2W2 Protagonists" trProtag_BoyFish / trProtag_GirlFish (RPG Maker 4x4, drawn at 2x)
  elio, selene   DiegoWT's Sun/Moon packs trProtag_BoyFish_offset / trProtag_GirlFish_offset (4x4, 2x)
  lucas, dawn    Zygoat's pack NPC_199_Lucas_fishing / NPC_202_Dawn_fishing (the Platinum sets, 4x4, 2x)
  hilbert, hilda Black/White's own hero sheet (Barubary), fishing panels at (4,284) / (268,284): 4x3 cells of 64x64 at
                 1x, reading order 1-4 face down, 5-8 left, 9-11 + 0 up (tools/prism/mockup_bw_hero.py); played rod
                 raised -> line out as 1,2,3,4 / 5,6,7,8 / 9,0,10,11 (cell 0: the rod halfway, between 9 and 10)
RPG Maker sheets: rows face down / left / right / up; Pokemon Essentials plays a fishing sheet's columns 3 -> 0 when the
rod goes out (column 0 has the line in the water), so the game's frame k is column 3 - k.
Calem and Serena: tebited15's sheets have no fishing frames - their fishing stays today's sprite.

Each frame is put in a 64x64 frame so the character stands where its 32x32 walking frame stands: the fishing cell is
lined up with the outfit's standing frame facing the same way (the offset where the most opaque pixels are the same
colour), and that 32x32 frame sits bottom-centre in the 64x64 one (cols 16-47, rows 32-63) - with a 64x64 object event
sprite the game puts the frame's bottom where a 32x32 one's bottom is. Pixels below the feet (a line cast toward the
camera) would fall outside, so the frame is 64 wide and FISH_H tall with the standing frame's bottom at row FEET.
"""
import os, sys
import numpy as np
from PIL import Image

SHEETS, OW = sys.argv[1], sys.argv[2]
REPORT = '--report' in sys.argv
S, W, E, N = 0, 1, 2, 3
FW, FH = 64, 64      # the fishing frame
FEET = 64            # the standing 32x32 frame's bottom row in it (exclusive)


def halve(c):
    out = Image.new('RGBA', (c.width // 2, c.height // 2), (0, 0, 0, 0))
    px, po = c.load(), out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x * 2, y * 2]
            po[x, y] = p if p[3] >= 128 else (0, 0, 0, 0)
    return out


def rmxp(path, double=True):
    sh = Image.open(path).convert('RGBA')
    cw, ch = sh.width // 4, sh.height // 4
    def cell(row, col):
        c = sh.crop((col * cw, row * ch, col * cw + cw, row * ch + ch))
        return halve(c) if double else c
    # game order: west 0-3, north 4-7, south 8-11; frame k = column 3 - k
    return [cell({W: 1, N: 3, S: 0}[d], 3 - k) for d in (W, N, S) for k in range(4)]


def official(path, x0, y0):
    sh = Image.open(path).convert('RGBA')
    bg = sh.getpixel((x0, y0))
    def cell(i):
        col, row = i % 4, i // 4
        c = sh.crop((x0 + col * 64, y0 + row * 64, x0 + col * 64 + 64, y0 + row * 64 + 64))
        px = c.load()
        for y in range(64):
            for x in range(64):
                if px[x, y][3] == 0 or px[x, y][:3] == bg[:3]:
                    px[x, y] = (0, 0, 0, 0)
        return c
    # (facing up the rod goes from behind - low on the right, cell 9 - over to straight up: 9, 0, 10, 11)
    order = {S: [1, 2, 3, 4], W: [5, 6, 7, 8], N: [9, 0, 10, 11]}
    return [cell(i) for d in (W, N, S) for i in order[d]]


P = os.path.join
B2 = P(SHEETS, '1_DiegoWT_OW_PACK_v2', 'OW PACK', 'B2W2 Protagonists')
SM = P(SHEETS, '1_DiegoWT_Elio_Selene')
LD = P(SHEETS, '2_Zygoat_Lucas_and_Dawn', 'ALL Lucas and Dawn Sprites', 'Overworlds')
BWS = P(SHEETS, '3_BW_Hero_and_B2W2_Nate_Rosa', 'hero_mf_overworld_bw.png')
# Calem (Brennan 2026-12-03 23:12: "use the pasted script for calem and serena's fishing"): tools/prism/make_calem_fishing.py
# (his script) run on the game's Red fishing sprite gives graphics/prism/sources/sheets/8_Calem_fishing_script/
# calem_fishing_from_red.png - 12 frames of 32x32 in the game's own order, put bottom-centre in the 64x64 frames as they are
#   python3 -I tools/prism/make_calem_fishing.py --src graphics/object_events/pics/people/red/red_fish.png \
#       --out graphics/prism/sources/sheets/8_Calem_fishing_script/calem_fishing_from_red.png --frame-w 32 --frame-h 32
# Serena (Brennan 2026-12-04, day-10 answer 4 "B"): tools/prism/make_serena_fishing.py on the game's Leaf fishing sprite
#   python3 -I tools/prism/make_serena_fishing.py --src graphics/object_events/pics/people/leaf/green_fish.png \
#       --out graphics/prism/sources/sheets/8_Calem_fishing_script/serena_fishing_from_leaf.png
AS_IS = {'calem': P(SHEETS, '8_Calem_fishing_script', 'calem_fishing_from_red.png'),
         'serena': P(SHEETS, '8_Calem_fishing_script', 'serena_fishing_from_leaf.png')}
SOURCES = {
    'nate': lambda: rmxp(P(B2, 'trProtag_BoyFish.png')),
    'rosa': lambda: rmxp(P(B2, 'trProtag_GirlFish.png')),
    'elio': lambda: rmxp(P(SM, 'Elio', 'trProtag_BoyFish_offset.png')),
    'selene': lambda: rmxp(P(SM, 'Selene', 'trProtag_GirlFish_offset.png')),
    'lucas': lambda: rmxp(P(LD, 'NPC_199_Lucas_fishing.png')),
    'dawn': lambda: rmxp(P(LD, 'NPC_202_Dawn_fishing.png')),
    'hilbert': lambda: official(BWS, 4, 284),
    'hilda': lambda: official(BWS, 268, 284),
}


def standing(outfit):
    st = Image.open(P(OW, outfit, 'normal.png')).convert('RGBA')
    fr = lambda i: st.crop((i * 32, 0, i * 32 + 32, 32))
    return {S: fr(0), N: fr(1), W: fr(2)}


def best_offset(cellim, stand):
    """(matches, dx, dy): cell pixel (x, y) lands on the standing frame's (x + dx, y + dy); dx, dy within 24 of the
    cell's own centring"""
    c = np.array(cellim).astype(np.int32)
    s = np.array(stand).astype(np.int32)
    cw, ch = cellim.width, cellim.height
    best = (-1, 0, 0)
    bx, by = (32 - cw) // 2, 32 - ch
    for dy in range(by - 24, by + 25):
        for dx in range(bx - 24, bx + 25):
            # overlap in standing-frame coordinates
            x0, x1 = max(0, dx), min(32, dx + cw)
            y0, y1 = max(0, dy), min(32, dy + ch)
            if x0 >= x1 or y0 >= y1:
                continue
            a = s[y0:y1, x0:x1]
            b = c[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
            m = (a[..., 3] > 0) & (b[..., 3] > 0) & np.all(a[..., :3] == b[..., :3], axis=-1)
            n = int(m.sum())
            if n > best[0]:
                best = (n, dx, dy)
    return best


def pick_palette(count):
    """(as tools/prism/ow_diegowt.py) 15 colours standing in for all of the strip's colours"""
    cols = sorted(count, key=lambda c: -count[c])
    if len(cols) <= 15:
        return cols
    pal = [cols[0]]
    near = {c: sum((a - b) ** 2 for a, b in zip(c, cols[0])) for c in cols}
    while len(pal) < 15:
        c = max(cols, key=lambda c: count[c] * near[c])
        pal.append(c)
        for q in cols:
            near[q] = min(near[q], sum((a - b) ** 2 for a, b in zip(q, c)))
    return pal


def palette(outfit, im):
    """fishing.pal and the 16-colour stand-in graphics/prism/ow/game/<outfit>/fishing.png (its pixels are written by
    tools/pc/hicolor.py with graphics/prism/ow/hicolor_list.txt), as ow_diegowt.py does for the other strips"""
    count = {}
    for p in im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata():
        if p[3]:
            count[p[:3]] = count.get(p[:3], 0) + 1
    pal = [(115, 197, 165)] + pick_palette(count)
    while len(pal) < 16:
        pal.append((0, 0, 0))
    with open(P(OW, outfit, 'fishing.pal'), 'w', newline='\r\n') as fp:
        fp.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in pal))
    flat = [v for c in pal for v in c]
    g = Image.new('P', im.size, 0)
    g.putpalette(flat + [0] * (768 - len(flat)))
    os.makedirs(P(OW, 'game', outfit), exist_ok=True)
    g.save(P(OW, 'game', outfit, 'fishing.png'))
    return len(count)


def main():
    for outfit, path in AS_IS.items():
        im = Image.open(path).convert('RGBA')
        out = Image.new('RGBA', (FW * 12, FH), (0, 0, 0, 0))
        for k in range(12):
            f = im.crop((k * 32, 0, k * 32 + 32, 32))
            out.paste(f, (k * FW + (FW - 32) // 2, FEET - 32), f)
        out.save(P(OW, outfit, 'fishing.png'))
        print('%s: fishing.png from %s, %d colours' % (outfit, os.path.basename(path), palette(outfit, out)))
    for outfit, src in SOURCES.items():
        cells = src()
        st = standing(outfit)
        out = Image.new('RGBA', (FW * 12, FH), (0, 0, 0, 0))
        lost = 0
        where = {}
        # one offset per direction (the body is the same in all four frames of a direction): the best over its frames
        for di, d in enumerate((W, N, S)):
            scores = [best_offset(cells[di * 4 + k], st[d]) for k in range(4)]
            n, dx, dy = max(scores)
            for k in range(4):
                c = cells[di * 4 + k]
                ox, oy = (FW - 32) // 2 + dx, FEET - 32 + dy
                cp = c.load()
                for y in range(c.height):
                    for x in range(c.width):
                        if cp[x, y][3]:
                            X, Y = ox + x, oy + y
                            if 0 <= X < FW and 0 <= Y < FH:
                                out.putpixel(((di * 4 + k) * FW + X, Y), cp[x, y])
                            else:
                                lost += 1
                                where[(('L' if X < 0 else 'R' if X >= FW else '') + ('U' if Y < 0 else 'D' if Y >= FH else ''))] = \
                                    where.get(('L' if X < 0 else 'R' if X >= FW else '') + ('U' if Y < 0 else 'D' if Y >= FH else ''), 0) + 1
            if REPORT:
                print('%-8s %s offset %+d,%+d (%d matching pixels; per frame %s)' % (
                    outfit, 'WNS'[di], dx, dy, n, [s[0] for s in scores]))
        os.makedirs(P(OW, outfit), exist_ok=True)
        out.save(P(OW, outfit, 'fishing.png'))
        ncol = palette(outfit, out)
        print('%s: fishing.png %dx%d, %d colours, %d pixels outside the frame %s' % (outfit, out.width, out.height, ncol,
                                                                                        lost, where))


main()
