#!/usr/bin/env python3
"""Project Prism P5: Black-White battle back pictures for the player's outfits -> pc_data/prism/backs/p~<outfit>.png.

usage: python3 -I tools/prism/outfit_backs.py REPO BACKS_DIR OUT_DIR [CANDIDATES_DIR]
  BACKS_DIR  the back-picture sheets Brennan sent 2026-12-02 (work machine: /home/claude/prism_src/backs; EBDX's
             Red back from his EBDX.zip is read from the path in CANDIDATE_SOURCES):
    b2w2_trainers_back_redblueyellow.png  Black 2/White 2 "Trainers (Back)", redblueyellow ("No credit needed."):
                                          256x128 panels, 2-pixel grid; three assembled poses left, loose parts right
    bw_trainers_back_barubary.png         Black/White "Trainers (Back)", Barubary ("No need for credit, but don't claim
                                          as your own."): 256x128 panels, no grid, same layout
    hgss_trainers_back_mufasakong.png     HeartGold/SoulSilver "Trainers (Back)", MufasaKong ("No credits needed."):
                                          80x80 cells, 5 throw frames per trainer, two trainers per 98-pixel band
    brendan_back_bw_wolfang62.png         Brendan back, Black/White style, Wolfang62 (not used: Brennan kept the game's)
    calem_sheet.png                       Calem by Tebited15 (uploaded by mohammadataya): 3 back poses at the bottom
    elio_um_jrfort.png                    Ultra Moon Elio by JrFort: 5 throw frames (row 1); saved as JPEG on the way
    moon_selene_mid117.png                Sun/Moon trainer Moon by Mid117 ("Give credit if used."): 80x80 cells, 4
                                          looks x 5 throw frames; row 2 (dark hair, light skin = the game's Selene)
    red_back_ebdx.png                     Red's Black/White-style back from Elite Battle: DX (Luka S.J.; the B/W-style Red
                                          by Tebited15), from Brennan's EBDX.zip: 5 frames drawn at 2x (halved). Brennan
                                          2026-12-02 on the Red/Leaf backs: "whatever you think is best"
    gloria_female_trainer_paradigmi.png   "Female trainer backsprite" by paradigmi (DeviantArt): 4 frames at 2x (halved)
    victor_gba_zatozhi.png                Victor, back sprites by Zatozhi (front by Mid117): 2 back poses, GBA size;
                                          saved as JPEG on the way
    hilda_may_luckygirl88.png             May back, luckygirl88 (not used: Brennan kept the game's May back)
    serena_gba_destvol.png                Serena, GBA style, DestvoL (back by Ayrafeneres): 4 frames, 64x64; saved as
                                          JPEG on the way. Only with Sprites on Black-White (Brennan 2026-12-02)
  OUT_DIR    p~<outfit>.png: the frames side by side on one canvas each + index.txt (stem, frame w, h, frames, 0 ms).
             prism_bw.c PlayerBack() shows the frame for the game's own throw step (5 frames: GBA/HGSS throw; 4: no
             "after"; 3: Black/White standing / ball raised / throw; 2; 1). 64x64 frames are drawn 1:1 like the game's
             own back sprite; anything else at the one trainer scale (80 -> 64), top on the game's top.
  CANDIDATES_DIR  (optional) the other pictures that were shown for a pick (Red: Tebited15's Black/White look, his
             classic look, EBDX's) - written there, not into the game.

Pixels are never redrawn. Panels and cells: the plain background made see-through, a loose part beside a pose left
out. The JPEG-damaged sheets are cleaned like Shadow Lugia (missing_fill.clean_jpeg: background off, colours snapped
back to a small palette). Poses cut from a panel are lined up on the middle of their bottom row (where the body leaves
the picture); cells keep the place the artist drew them in.
"""
import importlib.util
import os
import sys
from collections import Counter

import numpy as np
from PIL import Image
from scipy import ndimage

REPO, SRC, OUT = sys.argv[1:4]
CAND = sys.argv[4] if len(sys.argv) > 4 else None
spec = importlib.util.spec_from_file_location('missing_fill', os.path.join(REPO, 'tools/prism/missing_fill.py'))
mf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mf)


def rgba(path):
    return np.array(Image.open(os.path.join(SRC, path)).convert('RGBA'))


def keep_figure(m):
    """the biggest piece and what lies within 2 pixels of it"""
    g, gn = ndimage.label(ndimage.binary_dilation(m, iterations=2), structure=np.ones((3, 3)))
    if gn > 1:
        sizes = ndimage.sum(m, g, range(1, gn + 1))
        m = m & (g == (1 + int(np.argmax(sizes))))
    return m


def off_background(p, keep=True):
    """a cell/panel as RGBA: its most common colour, where it touches the edge, see-through"""
    p = p.astype(int)
    bg = np.array(Counter(map(tuple, p[..., :3].reshape(-1, 3))).most_common(1)[0][0])
    near = np.abs(p[..., :3] - bg).sum(-1) == 0
    lab, n = ndimage.label(near)
    edge = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    edge.discard(0)
    fg = ~np.isin(lab, list(edge))
    if p.shape[2] == 4:
        fg &= p[..., 3] > 0
    if keep:
        fg = keep_figure(fg)
    out = np.zeros(p.shape[:2] + (4,), np.uint8)
    out[..., :3] = p[..., :3]
    out[..., 3] = fg * 255
    return out


def panel_poses(p, right=210):
    """three assembled poses on the left of a 256x128 panel"""
    p = p.astype(int)[..., :3]
    bg = np.array(Counter(map(tuple, p.reshape(-1, 3))).most_common(1)[0][0])
    fg = np.abs(p - bg).sum(-1) > 0
    fg[:, right:] = False
    col = fg.sum(0)
    xs = np.nonzero(col)[0]
    x0, x1 = xs.min(), xs.max() + 1
    cuts = []
    for t in (1 / 3, 2 / 3):
        c = int(x0 + (x1 - x0) * t)
        lo, hi = c - (x1 - x0) // 6, c + (x1 - x0) // 6
        cuts.append(lo + int(np.argmin(col[lo:hi])))
    lab, n = ndimage.label(fg, structure=np.ones((3, 3)))
    seg = np.zeros(n + 1, int)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        ys, xs2 = np.nonzero(lab[sl] == i + 1)
        cx = xs2.mean() + sl[1].start
        seg[i + 1] = 0 if cx < cuts[0] else (1 if cx < cuts[1] else 2)
    out = []
    for s in range(3):
        m = keep_figure((lab > 0) & (seg[lab] == s))
        a = np.zeros(p.shape[:2] + (4,), np.uint8)
        a[..., :3] = p
        a[..., 3] = m * 255
        out.append(a)
    return out


def boxes_poses(a, boxes, bottom):
    """poses inside boxes (x0, y0, x1) of an already see-through sheet, all cut at row `bottom`"""
    out = []
    for x0, y0, x1 in boxes:
        c = a[y0:bottom, x0:x1].copy()
        c[..., 3] = keep_figure(c[..., 3] > 0) * 255
        out.append(c)
    return out


def aligned(poses, native=False):
    """frames on one canvas each, lined up on the middle of their bottom row; native: 64x64 frames, bottom on 64"""
    mids, boxes = [], []
    for a in poses:
        ys, xs = np.nonzero(a[..., 3])
        bottom = xs[ys == ys.max()]
        mids.append((bottom.min() + bottom.max() + 1) / 2.0)
        boxes.append((xs.min(), xs.max() + 1, ys.min(), ys.max() + 1))
    if native:
        w = h = 64
        left = 34.0   # the standing frame's body near the middle, as the game's own backs stand
    else:
        left = max(m - b[0] for m, b in zip(mids, boxes))
        right = max(b[1] - m for m, b in zip(mids, boxes))
        w = int(np.ceil(left + right)) + 2
        h = max(b[3] for b in boxes)
    out = np.zeros((h, w * len(poses), 4), np.uint8)
    for i, (a, m, b) in enumerate(zip(poses, mids, boxes)):
        dx = int(round(left - m)) + (0 if native else 1)
        dy = h - b[3]
        for y in range(b[2], b[3]):
            for x in range(b[0], b[1]):
                if a[y, x, 3] and 0 <= x + dx < w and 0 <= y + dy < h:
                    out[y + dy, i * w + x + dx] = a[y, x]
    if not native:   # empty rows above every frame go
        top = int(np.nonzero(out[..., 3].any(1))[0].min())
        out = out[top:]
        h -= top
    return Image.fromarray(out), w, h


def cells(frames):
    w, h = frames[0].shape[1], frames[0].shape[0]
    out = np.zeros((h, w * len(frames), 4), np.uint8)
    for i, f in enumerate(frames):
        out[:, i * w:(i + 1) * w] = f
    return Image.fromarray(out), w, h


def halve(a):
    return a[::2, ::2]


def jpeg_clean(path, box, n=16):
    return np.array(mf.clean_jpeg(os.path.join(SRC, path), box, n))


# ------------------------------------------------------------------------------------------------ the outfits
def b2w2(r, c):
    a = rgba('b2w2_trainers_back_redblueyellow.png')
    return aligned(panel_poses(a[2 + r * 130:2 + r * 130 + 128, 2 + c * 258:2 + c * 258 + 256]))


def bw(r, c):
    a = rgba('bw_trainers_back_barubary.png')
    return aligned(panel_poses(a[r * 128:r * 128 + 128, c * 256:c * 256 + 256]))


def hgss(band, half):
    a = rgba('hgss_trainers_back_mufasakong.png')
    y0 = 18 + band * 98
    return cells([off_background(a[y0:y0 + 80, 1 + half * 405 + k * 81:1 + half * 405 + k * 81 + 80]) for k in range(5)])


def calem():
    a = off_background(rgba('calem_sheet.png'), keep=False)
    return aligned(boxes_poses(a, [(116, 200, 177), (180, 200, 250), (254, 200, 330)], 328))


def elio():
    a = jpeg_clean('elio_um_jrfort.png', (0, 95, 420, 178), 24)
    return aligned(boxes_poses(a, [(14, 0, 66), (78, 0, 140), (160, 0, 232), (251, 0, 323), (334, 0, 406)], a.shape[0]))


def selene():
    a = rgba('moon_selene_mid117.png')
    xs = [0, 81, 162, 243, 324]
    return cells([off_background(a[132:212, x + 1:x + 81]) for x in xs])


def victor():
    a = jpeg_clean('victor_gba_zatozhi.png', (80, 0, 167, 70), 16)
    # the magenta background also shows between his hands (not reached from the edge): no magenta in the figure
    a[..., 3][np.abs(a[..., :3].astype(int) - np.array([251, 7, 252])).sum(-1) < 160] = 0
    return aligned(boxes_poses(a, [(55, 0, 87), (4, 0, 52)], a.shape[0]), native=True)   # standing, ball raised


def serena():
    # Brennan 2026-12-02 (day-4 review): DestvoL's GBA-style back (credited to Ayrafeneres there) - "use it only for
    # Black/White" (Serena has a back sprite of her own, so with Sprites on Now the game's stays). 4 frames, 64x64.
    return cells([jpeg_clean('serena_gba_destvol.png', (0, 64 * k, 64, 64 * k + 64), 16) for k in range(4)])


def red():
    a = halve(rgba('red_back_ebdx.png'))          # EBDX's Red back (5 frames drawn at 2x, halved)
    return cells([a[:, k * 80:(k + 1) * 80] for k in range(5)])


def gloria():
    # Brennan 2026-12-02 22:38: "for gloria, use one that hasnt been used." - paradigmi's "Female trainer backsprite"
    # ("Feel free to use and edit."; an edit of Black 2/White 2's female back), 4 frames drawn at 2x (halved)
    a = halve(rgba('gloria_female_trainer_paradigmi.png'))
    return cells([a[:, k * 80:(k + 1) * 80] for k in range(4)])


# Brennan 2026-12-02 (day-4 review): Ethan "prefer the today ethan back sprite.", Brendan "keep today sprite not now
# sprite.", May "keep the games May back" - those three keep the game's own back sprite (no picture here).
OUTFITS = {'red': red, 'gloria': gloria, 'nate': lambda: b2w2(0, 0), 'rosa': lambda: b2w2(0, 1), 'hilbert': lambda: bw(0, 0),
           'hilda': lambda: bw(0, 1), 'lyra': lambda: hgss(0, 1), 'lucas': lambda: hgss(4, 1), 'dawn': lambda: hgss(5, 0),
           'calem': calem, 'elio': elio, 'selene': selene, 'victor': victor, 'serena': serena}

CANDIDATE_SOURCES = {'red_ebdx': '/home/claude/dl/ebdx/Graphics/Trainers/POKEMONTRAINER_Red_back.png'}


def candidates(out):
    os.makedirs(out, exist_ok=True)
    # Tebited15's Red: the Black/White look (row at 255..380) and his classic look (390..515), 4 poses each
    for name, (y0, y1) in (('red_tebited15_bw', (252, 382)), ('red_tebited15_classic', (388, 518))):
        a = jpeg_clean('red_bw_tebited15.png', (10, y0, 385, y1), 24)
        lab, n = ndimage.label(a[..., 3] > 0, structure=np.ones((3, 3)))
        objs = sorted([sl for sl in ndimage.find_objects(lab) if sl[0].stop - sl[0].start > 40], key=lambda s: s[1].start)
        im, w, h = aligned(boxes_poses(a, [(s[1].start, 0, s[1].stop) for s in objs[:4]], a.shape[0]))
        im.save(os.path.join(out, 'p~%s.png' % name))
    e = np.array(Image.open(CANDIDATE_SOURCES['red_ebdx']).convert('RGBA'))[::2, ::2]
    im, w, h = cells([e[:, k * 80:(k + 1) * 80] for k in range(5)])
    im.save(os.path.join(out, 'p~red_ebdx.png'))


def main():
    os.makedirs(OUT, exist_ok=True)
    idx = []
    for name, make in sorted(OUTFITS.items()):
        im, w, h = make()
        n = im.width // w
        stem = 'p~' + name
        im.save(os.path.join(OUT, stem + '.png'))
        idx.append('%s %d %d %d %s' % (stem, w, h, n, ' '.join(['0'] * n)))
        print(stem, w, h, n)
    with open(os.path.join(OUT, 'index.txt'), 'w') as f:
        f.write('\n'.join(sorted(idx)) + '\n')
    if CAND:
        candidates(CAND)


main()
