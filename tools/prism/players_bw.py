#!/usr/bin/env python3
"""Project Prism: the player characters' Black-White sprites for every motion, made from the sprites we have.

Brennan 2026-12-07 20:58 (day-23 review, red boxes over every pink "Player - not changed yet" tile: Brendan, May, the
rivals, the link-room players, Red and Green): "create all these based on other sprites, with these motions". And his
answer to the day-23 head-swap picture: "brendans head is not correct or off his body in certain parts of moving,
needs fixed."

How: each character's own Black-White head (Brendan: kleinstudio's walking sheet; May: the May strip; Red and Green: their
Black-White walking frames) is put on the body of the HeartGold/SoulSilver protagonist with the motion we have (Ethan
for the boys, Lyra for the girls: walking, running, bike, surfing, Poke Ball throw, fishing - Dazz's rips, cut by
tools/prism/ow_hgss.py), and that body is recoloured in the character's clothes. The head follows the body in every
frame: the old head's top is found in each frame (it moves with every step, pedal and cast), the new head's chin goes
where the old chin was and its centre on the old head's centre (the back of the head from the side), so it never
floats off the body. Motions no sheet has are made from these: the acro bike from the bike frames (lifted, crouched or
tilted like the game's own acro frames), watering (the standing body with a watering can), decorating (holding a box),
underwater (the surfing body in the game's dark-blue underwater look) and the VS Seeker (the throw pose with the
device; on the bike too).

build() -> {set: {motion: [frames in the game's own sheet order]}} for brendan, may, red, leaf.
people() -> {object event name: [frames in its picture table's order]} for tools/prism/people_ow.py.
"""
import math
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def strip_frames(path, size):
    im = Image.open(path).convert('RGBA')
    return [im.crop((size * i, 0, size * i + size, size)) for i in range(im.width // size)]


# --- the bodies ------------------------------------------------------------------------------------------------------
# the old head's own colours (its top is the top of these in every frame: a raised arm or a rod may go higher)
HEADCOL = {'ethan': {hexc(h) for h in ('f8b020', 'b87020')},
           'lyra': {hexc(h) for h in ('c8c8d8', 'e8e8f8', 'a8a0c8')}}
DIRS9 = 'SNWSSNNWW'


def is_skin(c):
    r, g, b = c
    return r > 180 and 120 < g < 225 and 90 < b < 200 and r > g > b


def head_height(f):
    """rows from the top of the head to its chin: the first row below the face with no skin in the middle columns
    (counted in when it is only the chin's dark outline)"""
    px = f.load()
    bb = f.getbbox()
    top = bb[1]
    seen = False
    for y in range(top, min(32, top + 26)):
        xs = [x for x in range(32) if px[x, y][3]]
        if not xs:
            continue
        c = (xs[0] + xs[-1]) // 2
        mid = [px[x, y][:3] for x in range(c - 2, c + 3) if px[x, y][3]]
        skin = any(is_skin(q) for q in mid)
        if skin:
            seen = True
        elif seen:
            dark = all(lum(q) < 100 for q in mid)
            return (y - top + 1) if dark else (y - top)
    return 16


def head_span(f, top, h, cols=None):
    """the old head: its rows top..top+h and its columns (the pixels joined to its own colours, or all in those rows)"""
    px = f.load()
    xs = [x for y in range(top, top + h) for x in range(32) if px[x, y][3]]
    return min(xs), max(xs)


def body_top(f, who):
    px = f.load()
    w, hgt = f.size
    ys = [y for y in range(hgt) for x in range(w) if px[x, y][3] and px[x, y][:3] in HEADCOL[who]]
    return min(ys) if ys else f.getbbox()[1]


def swap(body, who, hb, head, d, rod=False, align=False, center=False, median=False, margin=None):
    """put head (a 32x32 stand frame: (image, top, height)) on body (any size) facing d, chin on the old chin"""
    img, ht, hh = head
    w, hgt = body.size
    out = body.copy()
    px = out.load()
    top = body_top(body, who)
    neck = top + hb                                   # first row of the body below the old head
    # the old head's columns: the pixels joined to its own colours above the neck
    seeds = [(x, y) for y in range(top, neck) for x in range(w) if px[x, y][3] and px[x, y][:3] in HEADCOL[who]]
    seen = set(seeds)
    stack = list(seeds)
    # only as wide as the old head (a rod or a raised arm reaching past it stays)
    if margin is None:
        margin = 8 if who == 'lyra' else 3            # (Lyra's pigtails stand out past her hat)
    c0 = min(x for x, y in seeds) - margin if seeds else 0
    c1 = max(x for x, y in seeds) + margin if seeds else w - 1
    if d == 'W':                                      # facing left: the back of his hair reaches further back
        c1 += 3
    while stack:
        x, y = stack.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q in seen or not (c0 <= q[0] <= c1 and 0 <= q[0] < w and top - 2 <= q[1] < neck) or not px[q][3]:
                continue
            seen.add(q)
            stack.append(q)
    if not seen:
        return out
    ox0, ox1 = min(q[0] for q in seen), max(q[0] for q in seen)
    old = {q: px[q] for q in seen}
    for (x, y) in seen:
        px[x, y] = (0, 0, 0, 0)
    # the new head
    hp = img.load()
    hxs = [x for y in range(ht, ht + hh) for x in range(32) if hp[x, y][3]]
    hx0, hx1 = min(hxs), max(hxs)
    if center:
        # day 26 ("top and bottom of body dont line up", "body is off centered"): the head's middle over his feet's
        feet = [x for y in range(max(0, hgt - 1), max(0, hgt - 12), -1) for x in range(w) if px[x, y][3]]
        fy = max(y for y in range(hgt) for x in range(w) if px[x, y][3])
        feet = [x for y in range(fy - 5, fy + 1) for x in range(w) if px[x, y][3] and px[x, y][:3] not in (
            hexc('c83838'), hexc('f86860'), hexc('c03838'), hexc('f06848'))]
        # day 27 ("head is still off body"): the middle of the whole body below the neck - the median of each row's
        # middle (the rod and its dark edge left out), not only the feet
        rodc = {hexc(h) for h in ('c83838', 'f86860', 'c03838', 'f06848', '384040', '784040')}
        mids = []
        for y in range(neck, fy + 1):
            xs = [x for x in range(w) if px[x, y][3] and px[x, y][:3] not in rodc]
            if len(xs) >= 4:
                mids.append((min(xs) + max(xs)) / 2.0)
        mids.sort()
        bm = mids[len(mids) // 2] if (mids and median) else (min(feet) + max(feet)) / 2.0   # (May's: feet, OK'd)
        dx = int(round(bm - (hx0 + hx1) / 2.0))
    elif d == 'W' and (rod or align) and who == 'lyra':
        # fishing, the girls (day 25, Green Fish "this sprite is not even"): Lyra's pigtails stick out behind her, so
        # backs together put the head too far back - the middle of the new head's top over the middle of her hat
        sx = [x for x, y in seeds]
        top4 = [x for y in range(ht, ht + 4) for x in range(32) if hp[x, y][3]]
        dx = int(round((min(sx) + max(sx)) / 2.0 - (min(top4) + max(top4)) / 2.0))
    elif d == 'W':                                    # facing left: the backs of the heads together
        dx = ox1 - hx1
    else:
        dx = int(round((ox0 + ox1) / 2.0 - (hx0 + hx1) / 2.0))
    dy = neck - (ht + hh)
    for y in range(ht, ht + hh):
        for x in range(32):
            p = hp[x, y]
            if p[3]:
                X, Y = x + dx, y + dy
                if 0 <= X < w and 0 <= Y < hgt:
                    px[X, Y] = p
    if rod:
        # fishing (Brennan 2026-12-08: "rod disappears in some frames", "fishing pole is bent", "fishing rod when back
        # is not straight"): the rod is a straight line - fitted through its pixels that the old head didn't cover
        # (beside it, and above it); its pixels the old head did cover, on that line, come back too. In front of the
        # new head when he faces you or the side, behind it (only where nothing is) when his back is to you.
        reds = {hexc(h) for h in ('c83838', 'f86860', 'c03838', 'f06848')}
        darks = {hexc(h) for h in ('784040', '384040')}
        hx = [x for x, y in seeds]
        a, b = min(hx), max(hx)
        bp = body.load()

        def thin(x, y):                               # a rod pixel out in the open (not a cuff or a hair tie)
            return sum(1 for ex in (-1, 0, 1) for ey in (-1, 0, 1) if (ex or ey) and
                       (not (0 <= x + ex < w and 0 <= y + ey < hgt) or not bp[x + ex, y + ey][3])) >= 3
        pts = [(x, y) for y in range(0, neck) for x in range(w) if bp[x, y][3] and bp[x, y][:3] in reds and
               (y < top or x < a or x > b) and thin(x, y)]
        keep = {}
        fill = []
        if len(pts) >= 3:
            # the straight line through the most of them (a red hair tie off the line doesn't count), then fitted
            best = []
            for i1 in range(len(pts)):
                for i2 in range(i1 + 1, len(pts)):
                    (x1, y1), (x2, y2) = pts[i1], pts[i2]
                    L = math.hypot(x2 - x1, y2 - y1)
                    if L < 2:
                        continue
                    inl = [q for q in pts if abs((x2 - x1) * (y1 - q[1]) - (x1 - q[0]) * (y2 - y1)) / L <= 1.0]
                    if len(inl) > len(best):
                        best = inl
            pts = best
        if len(pts) >= 3:
            mx = sum(q[0] for q in pts) / float(len(pts))
            my = sum(q[1] for q in pts) / float(len(pts))
            sxx = sum((q[0] - mx) ** 2 for q in pts)
            syy = sum((q[1] - my) ** 2 for q in pts)
            sxy = sum((q[0] - mx) * (q[1] - my) for q in pts)
            ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
            ux, uy = math.cos(ang), math.sin(ang)
            proj = [(q[0] - mx) * ux + (q[1] - my) * uy for q in pts]
            # where the old head hid the rod and the new head doesn't: the line drawn on, behind everything
            t = min(proj)
            while t <= max(proj):
                q = (int(round(mx + t * ux)), int(round(my + t * uy)))
                src = min(pts, key=lambda r: (r[0] - q[0]) ** 2 + (r[1] - q[1]) ** 2)
                fill.append((q, bp[src] if src[1] < top else old.get(src, bp[src])))
                t += 0.5
            hcx, hcy = (a + b) / 2.0, (top + neck) / 2.0
            t0, t1 = min(proj), max(proj)
            ends = [(t0, -1), (t1, 1)]
            tn, sgn = min(ends, key=lambda e: (mx + e[0] * ux - hcx) ** 2 + (my + e[0] * uy - hcy) ** 2)
            col = fill[0][1] if sgn < 0 else fill[-1][1]
            ext = []
            for k in range(1, 21):                    # only when it reaches him within 10 pixels (no dangling line)
                tt = tn + sgn * 0.5 * k
                q = (int(round(mx + tt * ux)), int(round(my + tt * uy)))
                if not (0 <= q[0] < w and 0 <= q[1] < hgt):
                    ext = []
                    break
                if px[q][3] and px[q][:3] in reds | darks:      # still the rod itself: on past it
                    continue
                if px[q][3]:
                    fill += ext
                    ext = None
                    break
                ext.append((q, col))
            if ext is not None:
                # it doesn't reach him: his hands on the rod's end were under the old head - they come back
                for q, p in old.items():
                    t = ((q[0] - mx) * ux + (q[1] - my) * uy - tn) * sgn
                    dist = abs(-(q[0] - mx) * uy + (q[1] - my) * ux)
                    if 0 < t <= 5 and dist <= 2.5 and not px[q][3]:
                        px[q] = p
            lo, hi = min(proj) - 3, max(proj) + 3
            for q, p in old.items():
                t = (q[0] - mx) * ux + (q[1] - my) * uy
                dist = abs(-(q[0] - mx) * uy + (q[1] - my) * ux)
                if lo <= t <= hi and ((p[:3] in reds and dist <= 1.0) or (p[:3] in darks and dist <= 0.75)):
                    keep[q] = p
        for q, p in old.items():                      # the rod beside the old head, as before
            if (q[0] < a or q[0] > b) and (p[:3] in reds or (p[:3] in darks and any(
                    (q[0] + ex, q[1] + ey) in old and old[(q[0] + ex, q[1] + ey)][:3] in reds
                    for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))))):
                if center and len(pts) >= 3 and abs(-(q[0] - mx) * uy + (q[1] - my) * ux) > 1.5:
                    continue                          # (day 26: off the rod's line - a hair tie, not the rod)
                keep[q] = p
        for q, p in keep.items():
            if d != 'N' or not px[q][3]:
                px[q] = p
        for q, p in fill:
            if 0 <= q[0] < w and 0 <= q[1] < hgt and not px[q][3]:
                px[q] = p
        for q, p in old.items():                      # the rod's tip above his head, where nothing covers it
            if q[1] < top and p[:3] in reds and not px[q][3]:
                px[q] = p
    return out


def recolour(f, table, below=0, low_table=None, low_from=None):
    """the body's clothes in the character's colours (rows from `below`); low_table for the bottom rows (trousers)"""
    px = f.load()
    w, h = f.size
    bb = f.getbbox()
    for y in range(below, h):
        for x in range(w):
            p = px[x, y]
            if not p[3]:
                continue
            t = low_table if (low_table and low_from is not None and y >= low_from) else table
            c = t.get(p[:3])
            if c is not None:
                px[x, y] = c + (255,)
    return f


def T(d):
    return {hexc(k): hexc(v) for k, v in d.items()}


# Ethan's clothes: dark jacket 486060/384040/282838, red inside c03838/f06848, shoes b8b0d0/e8e8f8, grey 9890b0/9088a8
CLOTHES = {
    'brendan': (T({'486060': '636262', '384040': '424242', '282838': '2c2c30', 'c03838': 'd2524a', 'f06848': 'ff7262',
                   'b8b0d0': 'd2524a', 'e8e8f8': 'ff7262', '9890b0': '7d5c58', '9088a8': '7d5c58'}), None),
    'red': (T({'486060': 'f4352e', '384040': 'a21b1b', '282838': '681111', 'c03838': '292929', 'f06848': '404040',
               'b8b0d0': 'c04040', 'e8e8f8': 'f6f6f6', '9890b0': 'b8b8c4', '9088a8': 'b8b8c4'}),
            T({'486060': '347fd0', '384040': '1f64ae', '282838': '0e1726', 'b8b0d0': 'c04040', 'e8e8f8': 'f6f6f6'})),
    # Lyra: red top c83838/f86860, blue 386088/384050, yellow bag c89838/f8d858
    'may': (T({'c83838': 'c8503c', 'f86860': 'e36650', '386088': '463e35', '384050': '101018', 'c89838': '4d6058',
               'f8d858': '81a56d', '582020': '463e35'}), None),
    'leaf': (T({'c83838': '386088', 'f86860': '47a4ef', '386088': 'c03838', '384050': '902828', '582020': '503018'}), None),
}
BODY = {'brendan': 'ethan', 'red': 'ethan', 'may': 'lyra', 'leaf': 'lyra'}


def load(repo):
    import io
    import contextlib
    argv = sys.argv
    sys.argv = ['x', repo]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import people_ow as P
            import people_edits as E
    finally:
        sys.argv = argv
    bodies = {}
    for who in ('ethan', 'lyra'):
        d = os.path.join(repo, 'graphics/prism/ow', who)
        bodies[who] = {k: strip_frames(os.path.join(d, k + '.png'), 64 if k == 'fishing' else 32)
                       for k in ('normal', 'mach_bike', 'surfing', 'field_move', 'fishing')}
    walk = {'brendan': P.frames('RivalBrendanNormal'),               # kleinstudio: walking and running
            'may': P.frames('RivalMayNormal')[:9],
            'red': E.apply('Red', P.frames('Red')),
            'leaf': E.apply('Leaf', P.frames('Leaf'))}
    return P, E, bodies, walk


def heads(frames):
    h = head_height(frames[0])
    return {d: (frames[i], frames[i].getbbox()[1], h) for d, i in (('S', 0), ('N', 1), ('W', 2))}


def shift(f, dy):
    g = Image.new('RGBA', f.size, (0, 0, 0, 0))
    g.alpha_composite(f, (0, dy)) if dy >= 0 else g.alpha_composite(f.crop((0, -dy, f.width, f.height)), (0, 0))
    return g


def tilt(f, angle):
    """the side bike frame tilted round its back wheel (angle < 0: the front wheel up)"""
    bb = f.getbbox()
    return f.rotate(angle, resample=Image.NEAREST, center=(bb[2] - 4, bb[3] - 2))


# the game's acro bike frames 9-26 (looked at one by one): direction, lift (rows down), tilt
ACRO = [('S', 1, 0), ('S', -2, 0), ('S', 2, 0), ('S', 3, 0), ('N', 0, 0), ('N', -1, 0), ('N', 1, 0), ('N', 2, 0),
        ('W', 0, -12), ('W', 0, -20), ('W', 0, 8), ('W', 0, 0), ('S', -2, 0), ('S', -2, 0), ('N', 0, 0), ('N', -1, 0),
        ('W', 0, -12), ('W', 0, -20)]


def put(px, x, y, c, w=32, h=32):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = (hexc(c) if isinstance(c, str) else c) + (255,)


def stamp(f, x0, y0, rows, pal):
    px = f.load()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                put(px, x0 + i, y0 + j, pal[ch], f.width, f.height)
    return f


def hand_at(f, side):
    """lowest-outermost skin pixel below the head on one side of the picture (the hand)"""
    px = f.load()
    bb = f.getbbox()
    pts = [(x, y) for y in range(bb[1] + 12, bb[3]) for x in range(32) if px[x, y][3] and is_skin(px[x, y][:3])]
    if not pts:
        return ((bb[0] + bb[2]) // 2, bb[1] + 18)
    return min(pts, key=lambda q: q[0]) if side == 'left' else max(pts, key=lambda q: q[0])


CAN = {'o': '#000000', 'b': '#7898C8', 'l': '#B8D0F0', 'd': '#405880', 'w': '#78C8F8'}


def watering(stand, d, pour):
    """the Wailmer Pail held in front of him (the frame after pours: drops below the spout)"""
    f = stand.copy()
    bb = f.getbbox()
    if d == 'S':
        x, y = (bb[0] + bb[2]) // 2 - 3, bb[1] + 18
        stamp(f, x, y, ['.oooo.', 'oblbbo', 'obbbbo', 'odddd o'.replace(' ', ''), '.oooo.'], CAN)
        if pour:
            stamp(f, x + 1, y + 6, ['w..w', '.w..'], CAN)
    elif d == 'N':
        x, y = (bb[0] + bb[2]) // 2 - 3, bb[1] + 17
        stamp(f, x - 4, y, ['.ooo', 'obbo', 'oddo', '.oo.'], CAN)
        if pour:
            stamp(f, x - 4, y + 4, ['w.w.'], CAN)
    else:
        # Brennan 2026-12-09 (day-37 box on Red's side frame): "to far from sprite" - the pail held against him: its
        # back edge on his front at the hand's rows (it was 3 past the head's front, a gap from his body below it)
        y = bb[1] + 16
        px = f.load()
        fronts = [min(x for x in range(32) if px[x, yy][3]) for yy in range(y + 1, y + 5)
                  if any(px[x, yy][3] for x in range(32))]
        x = (max(fronts) if fronts else bb[0]) - 4
        stamp(f, x, y, ['o.....', 'bo.oo.', '.oblbo', '..obbo', '..oddo', '...oo.'], CAN)
        if pour:
            stamp(f, x - 1, y + 2, ['w', '.', 'w'], CAN)
    return f


BOX = {'o': '#000000', 'r': '#D84838', 'l': '#F08060', 'd': '#902820', 'y': '#F8D040'}


def decorating(stand_w):
    f = stand_w.copy()
    bb = f.getbbox()
    # 'bring box closer to sprite' (Brennan 2026-12-08): held against him, over his hands; day 25 "to far into face":
    # two rows lower and one further out, under his chin
    stamp(f, bb[0] - 2, bb[1] + 17, ['oooooo', 'ollllo', 'orryro', 'orryro', 'oddddo', 'oooooo'], BOX)
    return f


UNDER = [hexc(h) for h in ('#101828', '#1C2C48', '#2C4468', '#46648C')]


def underwater(f):
    """the game's underwater look: the whole figure in four dark blues by brightness, outline black"""
    g = f.copy()
    px = g.load()
    for y in range(g.height):
        for x in range(g.width):
            p = px[x, y]
            if p[3] and p[:3] != (0, 0, 0):
                l = lum(p[:3])
                px[x, y] = UNDER[0 if l < 60 else 1 if l < 120 else 2 if l < 190 else 3] + (255,)
    return g


BALL = {'o': '#000000', 'r': '#E83830', 'w': '#F8F8F8', 'g': '#B0B0C0'}


def ball_frame(stand, k):
    """field move frames 0-2 (Brennan 2026-12-08, Brendan's field move "needs fixed": the crouched body made the head
    look as if it covered the body): him standing facing you - 0 hand at his belt, 1 the Poke Ball in his hand at his
    side, 2 the ball held up in front of his chest (as Emerald's frames)"""
    f = stand.copy()
    bb = f.getbbox()
    if k == 1:
        x, y = hand_at(f, 'right')
        stamp(f, x - 1, y - 2, ['.oo.', 'orro', 'owwo', '.oo.'], BALL)
    elif k == 2:
        cx = (bb[0] + bb[2]) // 2
        stamp(f, cx - 2, bb[1] + 17, ['.oo.', 'orro', 'owgo', '.oo.'], BALL)
    return f


def drop_floating(f, keep=25):
    """pieces of the old body left floating after the head swap (an arm's outline with its inside gone): every group
    of pixels not touching the rest and smaller than `keep` goes"""
    px = f.load()
    w, h = f.size
    seen = set()
    groups = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] and (x, y) not in seen:
                g, st = [], [(x, y)]
                seen.add((x, y))
                while st:
                    q = st.pop()
                    g.append(q)
                    for ex in (-1, 0, 1):
                        for ey in (-1, 0, 1):
                            r = (q[0] + ex, q[1] + ey)
                            if 0 <= r[0] < w and 0 <= r[1] < h and r not in seen and px[r][3]:
                                seen.add(r)
                                st.append(r)
                groups.append(g)
    big = max(groups, key=len) if groups else []
    for g in groups:
        if g is not big and len(g) < keep:
            for q in g:
                px[q] = (0, 0, 0, 0)
    return f


ROD = {'L': '#F06848', 'D': '#384040'}


def raise_rod(f, k, light='#F06848', dark='#384040'):
    """fishing frames 0 and 1 facing west (Brennan 2026-12-08 day 25, Brendan, May, Leaf: "need fixed"): the rod raised
    behind his head as in Emerald's frames - 0 leaning back up and to the right, 1 nearly straight up - in place of the
    short stub the HeartGold/SoulSilver body shows; drawn behind the head (only where nothing is), dark under it"""
    g = f.copy()
    px = g.load()
    w, h = g.size
    bb = g.getbbox()
    top = bb[1]
    reds = {hexc(c) for c in ('c83838', 'f86860', 'c03838', 'f06848', 'd2524a', 'ff7262', '784040', '384040')}
    rows = [y for y in range(top, top + 12)]
    hr = max(x for y in rows for x in range(w) if px[x, y][3] and px[x, y][:3] not in reds)
    for y in range(0, top + 6):                      # the old stub, out past the back of the head
        for x in range(hr - 1, w):
            if px[x, y][3] and px[x, y][:3] in reds:
                px[x, y] = (0, 0, 0, 0)
    ax, ay = hr - 3, top + 7
    vx, vy = ((11, -8), (4, -9))[k]
    n = math.hypot(vx, vy)
    vx, vy = vx / n, vy / n
    t, out = 0.0, 0
    last = None
    while out < (13 if k == 0 else 11) and t < 40:
        q = (int(round(ax + t * vx)), int(round(ay + t * vy)))
        t += 0.5
        if q == last or not (0 <= q[0] < w and 0 <= q[1] < h):
            continue
        last = q
        if px[q][3] and not (px[q][:3] in (hexc(light), hexc(dark))):
            continue
        out += 1
        px[q] = hexc(light) + (255,)
        d = (q[0], q[1] + 1) if k == 0 else (q[0] + 1, q[1])
        if 0 <= d[1] < h and 0 <= d[0] < w and not px[d][3]:
            px[d] = hexc(dark) + (255,)
    return g


SEEKER = {'o': '#000000', 'g': '#A8A8B8', 'd': '#585868', 's': '#58C8F8', 'L': '#F8F8A0'}


def seeker(f, where, beep=0):
    """the VS Seeker in his hand: 'chest' (just taken out) or 'up' (held up beside his head); beep 1/2: its light on"""
    g = f.copy()
    bb = g.getbbox()
    cx = (bb[0] + bb[2]) // 2
    if where == 'chest':
        stamp(g, cx + 1, bb[1] + 17, ['oooo', 'osso', 'oggo', 'oooo'], SEEKER)
    else:
        stamp(g, bb[2] - 2, bb[1] + 6, ['oooo', 'osso', 'osso', 'oggo', 'odgo', 'oooo'], SEEKER)
        stamp(g, bb[2] - 1, bb[1] + 12, ['og', 'og', 'o.'], {'o': '#000000', 'g': '#F8D0B8'})
        if beep:
            stamp(g, bb[2] + 2, bb[1] + 4, ['L.', '.L'] if beep == 1 else ['LL', 'L.'], SEEKER)
    return g


def build(repo):
    P, E, bodies, walk = load(repo)
    out = {}
    for who in ('brendan', 'may', 'red', 'leaf'):
        b = BODY[who]
        B = bodies[b]
        hb = head_height(B['normal'][0])
        H = heads(walk[who])
        table, low = CLOTHES[who]

        def S(f, d, kind=''):
            g = swap(f, b, hb, H[d], d, rod=kind in ('rod', 'rodc', 'rodm'), align=(kind == 'align'),
                     center=kind in ('center', 'rodc', 'rodm', 'centerm'), median=kind in ('rodm', 'centerm'))
            top = body_top(f, b) + hb
            lo = None
            if low:
                bb = g.getbbox()
                lo = bb[1] + (bb[3] - bb[1]) * 72 // 100
            return recolour(g, table, below=top, low_table=low, low_from=lo)

        m = {}
        if who == 'brendan':
            m['normal'] = walk[who][:18]
        elif who == 'leaf':
            m['normal'] = walk[who][:9] + [S(f, DIRS9[i]) for i, f in enumerate(B['normal'][9:18])]
        else:
            # May and Red: "sprites need to be the same size" (Brennan 2026-12-08) - their own walking frames were
            # taller than the running ones, so walking is built like running: the body's frames with their head
            m['normal'] = [S(f, DIRS9[i % 9]) for i, f in enumerate(B['normal'][:18])]
        m['mach_bike'] = [S(f, DIRS9[i]) for i, f in enumerate(B['mach_bike'])]
        base = {'S': m['mach_bike'][0], 'N': m['mach_bike'][1], 'W': m['mach_bike'][2]}
        acro = list(m['mach_bike'])
        for d, dy, ang in ACRO:
            f = base[d]
            if ang:
                f = tilt(f, ang)
            acro.append(shift(f, dy))
        m['acro_bike'] = acro
        m['surfing'] = [S(f, d) for f, d in zip(B['surfing'], 'SSNNWW')]
        m['field_move'] = [S(f, 'S' if i < 3 else 'W') for i, f in enumerate(B['field_move'])]
        m['fishing'] = [S(f, d, 'rod') for f, d in zip(B['fishing'], 'WWWWNNNNSSSS')]
        st = {'S': m['normal'][0], 'N': m['normal'][1], 'W': m['normal'][2]}
        m['field_move'][:3] = [ball_frame(st['S'], k) for k in range(3)]
        m['field_move'][3:] = [drop_floating(f) for f in m['field_move'][3:]]      # day 25: "these 2 need fixed"
        if who != 'red':                              # (Red's fishing: "all good", day 25)
            m['fishing'][:2] = [raise_rod(S(f, 'W', 'centerm' if who == 'brendan' else 'align'), k)
                                for k, f in enumerate(B['fishing'][:2])]
            # day 26: Brendan's casting frames and the girls' facing-you ones "body is off centered" - head over feet
            fix = (2, 3, 8, 9) if who == 'brendan' else (8, 9)
            for i in fix:
                m['fishing'][i] = S(B['fishing'][i], 'WWWWNNNNSSSS'[i], 'rodc' if who == 'may' else 'rodm')
                if who != 'brendan':                  # a red hair-tie pixel of Lyra's left out beside the hat
                    m['fishing'][i] = drop_floating(m['fishing'][i], keep=4)
        m['watering'] = [watering(st[d], d, k) for d in 'SNW' for k in (0, 1)]
        m['decorating'] = [decorating(st['W'])]
        sv = {'S': m['surfing'][0], 'N': m['surfing'][2], 'W': m['surfing'][4]}
        m['underwater'] = [underwater(sv[d]) for d in 'SNWW']
        if who in ('red', 'leaf'):
            fm = m['field_move']
            m['item'] = fm[:5] + [seeker(st['S'], 'chest'), seeker(st['S'], 'up'), seeker(st['S'], 'up', 1),
                                  seeker(st['S'], 'up', 2)]
            bs = m['mach_bike'][0]
            m['vs_seeker_bike'] = [bs, m['mach_bike'][3], seeker(bs, 'chest'), seeker(bs, 'up'), seeker(bs, 'up', 1),
                                   seeker(bs, 'up', 2)]
        out[who] = m
    return out


# object events -> (set, motion, frame per picture-table entry). The game's own tables (object_event_pic_tables.h):
SURF12 = [0, 2, 4, 0, 0, 2, 2, 4, 4, 1, 3, 5]
UNDER9 = [0, 1, 2, 0, 0, 1, 1, 2, 2]
WATER9 = [0, 2, 4, 1, 1, 3, 3, 5, 5]


def people(repo):
    sets = build(repo)
    out = {}
    for who, N in (('brendan', 'Brendan'), ('may', 'May')):
        m = sets[who]
        for pre in ('', 'Rival'):
            out[pre + N + 'MachBike'] = m['mach_bike']
            out[pre + N + 'AcroBike'] = m['acro_bike']
            out[pre + N + 'Surfing'] = [m['surfing'][i] for i in SURF12]
            out[pre + N + 'FieldMove'] = m['field_move']
        out[N + 'Normal'] = m['normal']
        out[N + 'Underwater'] = [m['underwater'][i] for i in UNDER9]
        out[N + 'Fishing'] = m['fishing']
        out[N + 'Watering'] = [m['watering'][i] for i in WATER9]
        out[N + 'Decorating'] = m['decorating']
        out['Link' + N] = m['normal']
    if 'RivalMayNormal' not in out:
        out['RivalMayNormal'] = sets['may']['normal']
    for who, N in (('red', 'Red'), ('leaf', 'Green')):
        m = sets[who]
        out[N + 'Normal'] = m['normal'] + [m['normal'][0], m['normal'][3]]
        out[N + 'Bike'] = m['mach_bike']
        out[N + 'Surf'] = [m['surfing'][i] for i in SURF12]
        out[N + 'FieldMove'] = m['item']
        out[N + 'VSSeeker'] = m['item']
        out[N + 'Fish'] = m['fishing']
        out[N + 'VSSeekerBike'] = m['vs_seeker_bike']
    return out


def pick_palette(count):
    """the same 15 stand-in colours rule as tools/prism/ow_diegowt.py / ow_hgss.py"""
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


OUTFIT_STRIPS = ('normal', 'mach_bike', 'acro_bike', 'surfing', 'field_move', 'fishing', 'watering', 'decorating')


def write_outfits(repo, sets):
    """the player's own sprite in the Outfit Case's Brendan / May / Red / Leaf: graphics/prism/ow/<outfit>/<strip>.png
    (full colour, the outfit sheets' own order: walking and running, bike, acro bike, surfing S S' N N' W W', field move,
    fishing W N S x4 in 64x64, watering S S' N N' W W', decorating), a palette per strip and the P-mode game picture"""
    for who, m in sets.items():
        for k in OUTFIT_STRIPS:
            write_strip(repo, who, k, m[k][:18] if k == 'normal' else m[k])


def write_strip(repo, who, k, fr):
    """one strip: graphics/prism/ow/<who>/<k>.png (full colour), its .pal and the stand-in game picture (also used by
    tools/prism/outfits_extra.py for the other outfits)"""
    out = os.path.join(repo, 'graphics/prism/ow')
    d = os.path.join(out, who)
    os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(out, 'game', who), exist_ok=True)
    fs = fr[0].width
    im = Image.new('RGBA', (fs * len(fr), fs), (0, 0, 0, 0))
    for i, f in enumerate(fr):
        im.paste(f, (fs * i, 0))
    im.save(os.path.join(d, k + '.png'))
    count = {}
    for p in im.getdata():
        if p[3]:
            count[p[:3]] = count.get(p[:3], 0) + 1
    pal = [(115, 197, 165)] + pick_palette(count)
    while len(pal) < 16:
        pal.append((0, 0, 0))
    with open(os.path.join(d, k + '.pal'), 'w', newline='\r\n') as fp:
        fp.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in pal))
    flat = [v for c in pal for v in c]
    g = Image.new('P', im.size, 0)
    g.putpalette(flat + [0] * (768 - len(flat)))
    g.save(os.path.join(out, 'game', who, k + '.png'))
    print(who, k, im.size, len(count), 'colours')

if __name__ == '__main__':
    repo = sys.argv[1]
    dst = sys.argv[2]
    sets = build(repo)
    if '--write' in sys.argv:
        write_outfits(repo, sets)
    rows = []
    for who, m in sets.items():
        for k, fr in m.items():
            fs = fr[0].width
            K = 3
            im = Image.new('RGBA', (len(fr) * (fs * K + 4) + 4, fs * K + 4), (200, 225, 205, 255))
            for i, f in enumerate(fr):
                im.alpha_composite(f.resize((fs * K, fs * K), Image.NEAREST), (4 + i * (fs * K + 4), 2))
            rows.append((who + ' ' + k, im))
    W = max(r.width for _, r in rows) + 150
    S = Image.new('RGBA', (W, sum(r.height + 4 for _, r in rows)), (255, 255, 255, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(S)
    y = 0
    for t, r in rows:
        d.text((4, y + 4), t, fill=(0, 0, 0))
        S.alpha_composite(r, (150, y))
        y += r.height + 4
    S.save(dst)
    print(dst, S.size)
