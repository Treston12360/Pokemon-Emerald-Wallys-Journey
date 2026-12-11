#!/usr/bin/env python3
"""Project Prism: Black-White pictures for the 123 species and forms Showdown has none for (Brennan 2026-12-02,
day-2 review: the 112 PokeAPI pictures "Use them."; Furfrou "use the 3D ones if you cant find any pixel art" - his
Gen 9 Pack has pixel art; Shadow Lugia and Mega Zygarde from the files he sent).

usage: python3 -I tools/prism/missing_fill.py REPO POKEAPI_FILES GEN9_PACK SHADOW_SHEET OUT_DIR [OINKOLOGNE_F_BACK]

  POKEAPI_FILES  tools/prism/pokeapi_missing.py's OUTDIR/files (<species>_front|shiny|back|back_shiny.png, copied
                 from github.com/PokeAPI/sprites sprites/pokemon/versions/generation-v/black-white)
  GEN9_PACK      Brennan's Generation_9_Pack_v3_3_8.rar unpacked (Graphics/Pokemon/Front|Front shiny|Back|Back shiny;
                 fronts are 96x96 drawn at 2x, backs at 3x - shrunk back to 1x by taking every 2nd/3rd pixel, which is
                 exact: each pixel is a clean 2x2/3x3 block, checked below)
  SHADOW_SHEET   JoeTEStrikesBack's "B/W Shadow Lugia & Primal Dialga" sheet as Brennan attached it (the assembled
                 Shadow Lugia front and back are cells 624..719 x 4..131 and 136..263). The copy he sent was saved as
                 a JPEG somewhere on the way (thousands of blurred colours), so it is cleaned: the background taken
                 away by colour from the cell edges, the faint background-tinted rim dropped, and the rest snapped to
                 20 colours (k-means started from the most different colours so the red eyes keep their own colour).
                 Nothing is drawn.
  OINKOLOGNE_F_BACK  FishyTheMedic's female Oinkologne back (normal | shiny, 2x) - PokeAPI has only her front.
  Shadow Lugia is left out (Brennan 2026-12-02 22:38: "remove shadow lugia as he is not available.").
  OUT_DIR        pc_data/prism/pokemon: s x~<species>[-b][-s].png (stem x~<species constant in lower case>, the game
                 looks the stem up in src/platform/prism_bw_names.h written by bw_names.py) + index.txt lines like
                 bw_pack.py's (stem, width, height, frames = 1, 0 ms). tools/prism/bw_fetch.sh copies them into
                 build/prism/gen5.
"""
import os
import re
import sys
from collections import deque

import numpy as np
from PIL import Image

FURFROU = ['HEART', 'STAR', 'DIAMOND', 'DEBUTANTE', 'MATRON', 'DANDY', 'LA_REINE', 'KABUKI', 'PHARAOH']  # pack forms 1-9
PACK = {'SPECIES_FURFROU_' + t: 'FURFROU_%d' % (i + 1) for i, t in enumerate(FURFROU)}
PACK['SPECIES_ZYGARDE_MEGA'] = 'ZYGARDE_4'   # pokemon_forms_Gen_9_Pack.txt: [ZYGARDE,4] FormName = Mega Zygarde
KINDS = [('front', 'Front', '', 2), ('shiny', 'Front shiny', '-s', 2), ('back', 'Back', '-b', 3),
         ('back_shiny', 'Back shiny', '-b-s', 3)]


def missing_list(repo):
    md = open(os.path.join(repo, 'docs/prism_reports/2026-11-29_bw_coverage.md'), encoding='utf-8').read()
    return re.findall(r'^\| (SPECIES_[A-Z0-9_]+) \| \d+ \|', md, re.M)


def shrink(path, k):
    a = np.array(Image.open(path).convert('RGBA'))
    s = a[::k, ::k]
    if not (np.repeat(np.repeat(s, k, 0), k, 1)[:a.shape[0], :a.shape[1]] == a).all():
        sys.exit('%s is not a clean %dx picture' % (path, k))
    return Image.fromarray(s)


def clean_jpeg(sheet, box, n=20):
    c = np.array(Image.open(sheet).convert('RGB').crop(box)).astype(int)
    h, w = c.shape[:2]
    bg = np.median(np.concatenate([c[0], c[-1], c[:, 0], c[:, -1]]), axis=0)
    dist = np.sqrt(((c - bg) ** 2).sum(2))
    near = dist < 48
    seen = np.zeros((h, w), bool)
    q = deque([(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)])
    while q:
        y, x = q.popleft()
        if 0 <= y < h and 0 <= x < w and not seen[y, x] and near[y, x]:
            seen[y, x] = True
            q.extend([(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)])
    fg = ~seen
    for _ in range(2):
        pad = np.pad(~fg, 1, constant_values=True)
        touch = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
        fg &= ~(touch & (dist < 110))
    p = c[fg].reshape(-1, 3).astype(float)
    cent = [p[np.argmin(((p - p.mean(0)) ** 2).sum(1))]]
    for _ in range(n - 1):
        cent.append(p[np.argmax(np.min([((p - q_) ** 2).sum(1) for q_ in cent], axis=0))])
    cent = np.array(cent)
    for _ in range(15):
        lab = np.argmin(((p[:, None, :] - cent[None]) ** 2).sum(2), 1)
        for j in range(n):
            if (lab == j).any():
                cent[j] = p[lab == j].mean(0)
    idx = np.argmin(((c.reshape(-1, 3)[:, None, :] - cent[None]) ** 2).sum(2), 1)
    o = np.zeros((h, w, 4), np.uint8)
    o[..., :3] = np.round(cent[idx]).reshape(h, w, 3)
    o[..., 3] = np.where(fg, 255, 0)
    lab = np.zeros((h, w), int)
    k = 0
    for sy in range(h):          # specks of 4 pixels or fewer go
        for sx in range(w):
            if fg[sy, sx] and not lab[sy, sx]:
                k += 1
                pts, q = [], deque([(sy, sx)])
                while q:
                    y, x = q.popleft()
                    if 0 <= y < h and 0 <= x < w and fg[y, x] and not lab[y, x]:
                        lab[y, x] = k
                        pts.append((y, x))
                        q.extend([(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)])
                if len(pts) <= 4:
                    for y, x in pts:
                        o[y, x] = 0
    return Image.fromarray(o)


def main(repo, pokeapi, pack, shadow, out, oink=None):
    os.makedirs(out, exist_ok=True)
    index, notes = [], []
    for c in missing_list(repo):
        stem = 'x~' + c[len('SPECIES_'):].lower()
        pics = {}
        if c in PACK:
            for kind, folder, suf, k in KINDS:
                f = os.path.join(pack, 'Graphics/Pokemon', folder, PACK[c] + '.png')
                if os.path.exists(f):
                    pics[suf] = shrink(f, k)
            src = 'Gen 9 Pack ' + PACK[c]
        elif c == 'SPECIES_LUGIA_SHADOW':
            # Brennan 2026-12-02 22:38: "remove shadow lugia as he is not available." (not in the game)
            notes.append('%s: left out (not in the game)' % c)
            continue
        else:
            for kind, folder, suf, k in KINDS:
                f = os.path.join(pokeapi, '%s_%s.png' % (c[len('SPECIES_'):].lower(), kind))
                if os.path.exists(f):
                    pics[suf] = Image.open(f).convert('RGBA')
            src = 'PokeAPI'
            if c == 'SPECIES_OINKOLOGNE_F' and oink and os.path.exists(oink):
                # PokeAPI has only her front: her back and shiny back from FishyTheMedic's "Oinkologne Female gen 4
                # styled back" (DeviantArt, "Free to use, credit appreciated."; Brennan sent it 2026-12-02): normal and
                # shiny side by side, each 96x96 drawn at 2x (halved)
                b = shrink(oink, 2)
                pics['-b'] = b.crop((0, 0, 96, 96))
                pics['-b-s'] = b.crop((96, 0, 192, 96))
                src = 'PokeAPI + FishyTheMedic'
        if '' not in pics:
            notes.append('%s: nothing found' % c)
            continue
        for suf, im in pics.items():
            name = 's' + stem + suf
            im.save(os.path.join(out, name + '.png'))
            index.append('%s %d %d 1 0' % (name, im.width, im.height))
        notes.append('%s: %s (%s)' % (c, src, ', '.join({'': 'front', '-s': 'shiny', '-b': 'back', '-b-s': 'back shiny'}[s]
                                                       for s in ('', '-s', '-b', '-b-s') if s in pics)))
    with open(os.path.join(out, 'index.txt'), 'w') as f:
        f.write('\n'.join(sorted(index)) + '\n')
    print('\n'.join(notes))
    print('pictures', len(index))


if __name__ == '__main__':
    main(*sys.argv[1:7])
