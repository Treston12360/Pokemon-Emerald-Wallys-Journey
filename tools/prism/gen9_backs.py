#!/usr/bin/env python3
"""Project Prism (Brennan 2026-12-10, day-47 review: "Check some of the backs of pokemon. They look to be facing the
camera when they should be facing away. ... if they are on our team we should be seeing the back of the pokemon check
this on all"): Pokemon Showdown's gen5 folder has, for most Gen 9 Pokemon and a few others, no back picture of its
own - the "back" is the front picture flipped (so the Pokemon faces the camera). Every such back (found by comparing:
the back's first frame is exactly the front's first frame mirrored) is replaced by the real back from Brennan's
Generation 9 Pack (docs/work_machine_archive/downloads/gen9_pack_graphics/Pokemon/Back and Back shiny: 96x96 drawn at
3x, taken back to 1x by every 3rd pixel - each pixel is a clean 3x3 block). The pack's form (NAME_n) is picked by hand from
its Front pictures (FORMS below); a Pokemon with one form uses NAME.

usage: python3 -I tools/prism/gen9_backs.py GEN5_DIR PACK_POKEMON_DIR OUT_DIR
  OUT_DIR gets <stem>.png (and the shiny <stem>-s.png) as stills, and index.txt lines (stem w h 1 0) that
  tools/prism/bw_fetch.sh puts in place of Showdown's lines for those stems.
"""
import os, sys
import numpy as np
from PIL import Image

G, PACK, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
idx = {}
for l in open(os.path.join(G, 'index.txt')):
    p = l.split()
    if len(p) > 3:
        idx[p[0]] = (int(p[1]), int(p[2]))

def frame(stem):
    w, h = idx[stem]
    return np.asarray(Image.open(os.path.join(G, stem + '.png')).convert('RGBA').crop((0, 0, w, h)))

def packimg(folder, name, step):
    f = os.path.join(PACK, folder, name + '.png')
    if not os.path.exists(f):
        f = os.path.join(PACK, folder, name + '.PNG')
    if not os.path.exists(f):
        return None
    a = np.asarray(Image.open(f).convert('RGBA'))
    small = a[step // 2::step, step // 2::step]
    return small

def crop(a):
    ys, xs = np.nonzero(a[..., 3])
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1] if len(ys) else a

def sim(a, b):
    a, b = crop(a), crop(b)
    A = np.asarray(Image.fromarray(a).resize((48, 48), Image.BILINEAR)).astype(float)
    B = np.asarray(Image.fromarray(b).resize((48, 48), Image.BILINEAR)).astype(float)
    return -np.abs(A - B).mean()

FORMS = {  # Showdown stem (without s and -b) -> pack picture, where the pack numbers forms
    'tauros-opaldea_combat': 'TAUROS_1', 'tauros-opaldea_blaze': 'TAUROS_2', 'tauros-opaldea_aqua': 'TAUROS_3',
    'tatsugiri': 'TATSUGIRI', 'tatsugiri-odroopy': 'TATSUGIRI_1', 'tatsugiri-ostretchy': 'TATSUGIRI_2',
    'ogerpon': 'OGERPON', 'ogerpon-owellspring': 'OGERPON_1', 'ogerpon-ohearthflame': 'OGERPON_2',
    'ogerpon-ocornerstone': 'OGERPON_3', 'ogerpon-oteal_tera': 'OGERPON_4', 'ogerpon-owellspring_tera': 'OGERPON_5',
    'ogerpon-ohearthflame_tera': 'OGERPON_6', 'ogerpon-ocornerstone_tera': 'OGERPON_7',
    'squawkabilly': 'SQUAWKABILLY', 'squawkabilly-oblue': 'SQUAWKABILLY_1', 'squawkabilly-oyellow': 'SQUAWKABILLY_2',
    'squawkabilly-owhite': 'SQUAWKABILLY_3', 'maushold': 'MAUSHOLD', 'maushold-ofour': 'MAUSHOLD_1',
    'dudunsparce': 'DUDUNSPARCE', 'dudunsparce-othree_segment': 'DUDUNSPARCE_1', 'palafin': 'PALAFIN',
    'palafin-ohero': 'PALAFIN_1', 'terapagos': 'TERAPAGOS', 'terapagos-oterastal': 'TERAPAGOS_1',
    'terapagos-ostellar': 'TERAPAGOS_2', 'gimmighoul': 'GIMMIGHOUL', 'gimmighoul-oroaming': 'GIMMIGHOUL_1',
    'dragonite-omega': 'DRAGONITE_1', 'victreebel-omega': 'VICTREEBEL_1', 'ursaluna-obloodmoon': 'URSALUNA_1',
    'wooper-opaldea': 'WOOPER_1', 'sinistcha-omasterpiece': 'SINISTCHA',
}
names = sorted(n[:-4] for n in os.listdir(os.path.join(PACK, 'Back')))
lines, report = [], []
for st in sorted(idx):
    if not (st.startswith('s') and st.endswith('-b') and st[:-2] in idx):
        continue
    b, f = frame(st), frame(st[:-2])
    if b.shape != f.shape or not (b == f[:, ::-1]).all():
        continue
    base = st[1:-2].split('-o')[0].replace('_', '').upper()
    key = st[1:-2]
    best = FORMS.get(key, base if '-o' not in key else None)
    if best is None or packimg('Back', best, 3) is None:
        report.append('%s: no pack back (%s)' % (st, best or key))
        continue
    for suffix, folder in (('', 'Back'), ('-s', 'Back shiny')):
        im = packimg(folder, best, 3)
        if im is None or (suffix and st + suffix not in idx):
            continue
        im = crop(im)
        Image.fromarray(im).save(os.path.join(OUT, st + suffix + '.png'))
        lines.append('%s %d %d 1 0' % (st + suffix, im.shape[1], im.shape[0]))
    report.append('%s <- %s' % (st, best))
open(os.path.join(OUT, 'index.txt'), 'w').write('\n'.join(sorted(lines)) + '\n')
print('\n'.join(report))
