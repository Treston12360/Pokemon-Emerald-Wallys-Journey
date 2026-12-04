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
# 2026-12-04 (day-11 red boxes on both: "sprite is too big compared to the fishing, fix this or make the fishing sprite
# bigger to the same size"): the scripts above work on the game's GBA-size Red/Leaf frames, a quarter smaller than the
# DS-size walking sprites. Calem and Serena now fish with the DS-size frames built below for Hilbert and Hilda,
# repainted in their colours (RECOLOUR_FROM, after SOURCES) - the same size, no stretching. The scripts stay in the repo.
AS_IS = {}
# colours: Hilbert's / Hilda's (graphics/prism/ow/<outfit>/fishing.png) -> Calem's / Serena's walking sheet
# (graphics/prism/ow/<outfit>/normal.png). HAT applies inside the cap/hat (per frame: the patch of HAT colours, 4-connected,
# reaching highest and starting from the cap's white (HAT_SEED) - at least 8 pixels), REST everywhere else; colours in neither stay.
RECOLOUR_FROM = {
    'calem': ('hilbert',
              # cap: Hilbert's is half red, half white - both halves to Calem's light cap colour, so it reads like his
              # standing cap (mostly the light shade); the shading to his middle and dark shades
              {(248, 248, 248): (240, 104, 72), (200, 216, 232): (240, 104, 72), (168, 184, 208): (192, 56, 56),
               (232, 104, 104): (240, 104, 72), (152, 88, 104): (192, 56, 56)},
              {(96, 64, 48): (56, 64, 64),                                                      # hair: dark grey
               (112, 160, 224): (79, 105, 174), (64, 120, 192): (53, 71, 117), (56, 80, 152): (31, 41, 69),  # jacket
               (88, 88, 128): (66, 65, 73), (64, 64, 88): (40, 39, 44)}),                       # trousers
    'serena': ('hilda',
               {(248, 248, 248): (232, 117, 120), (200, 216, 232): (232, 117, 120), (168, 184, 208): (222, 56, 61),
                (232, 88, 152): (157, 26, 29), (192, 80, 128): (157, 26, 29), (128, 64, 96): (126, 32, 54)},
               {(96, 64, 56): (194, 142, 46), (120, 88, 80): (247, 212, 77),                    # hair: blond
                (56, 80, 152): (185, 46, 46), (64, 120, 192): (222, 56, 61),                    # shorts -> red skirt
                (232, 88, 152): (222, 56, 61), (192, 80, 128): (185, 46, 46), (128, 64, 96): (157, 26, 29)}),  # pinks
}


HAT_SEED = {(248, 248, 248), (200, 216, 232), (168, 184, 208)}   # Hilbert's and Hilda's white cap


def recolour_from(src, hat_map, rest_map):
    im = Image.open(P(OW, src, 'fishing.png')).convert('RGBA')
    px = im.load()
    out = im.copy()
    op = out.load()
    for f in range(im.width // FW):
        ox = f * FW
        seen, hat = set(), set()
        for y in range(FH):
            for x in range(ox, ox + FW):
                if hat or (x, y) in seen or not px[x, y][3] or px[x, y][:3] not in HAT_SEED:
                    continue   # the hat starts from its white body (the rod can share the brim's colour)
                todo, comp = [(x, y)], []
                seen.add((x, y))
                while todo:
                    cx, cy = todo.pop()
                    comp.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if ox <= nx < ox + FW and 0 <= ny < FH and (nx, ny) not in seen and px[nx, ny][3] \
                                and px[nx, ny][:3] in hat_map:
                            seen.add((nx, ny))
                            todo.append((nx, ny))
                if len(comp) >= 8:
                    hat = set(comp)
        for y in range(FH):
            for x in range(ox, ox + FW):
                r, g, b, a = px[x, y]
                if not a:
                    continue
                m = hat_map if (x, y) in hat else rest_map
                op[x, y] = m.get((r, g, b), (r, g, b)) + (a,)
    return out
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
    for outfit, (src, hat_map, rest_map) in RECOLOUR_FROM.items():
        out = recolour_from(src, hat_map, rest_map)
        os.makedirs(P(OW, outfit), exist_ok=True)
        out.save(P(OW, outfit, 'fishing.png'))
        print('%s: fishing.png repainted from %s\'s, %d colours' % (outfit, src, palette(outfit, out)))


main()
