#!/usr/bin/env python3
"""Project Prism (Brennan 2026-12-10, day-51 answer "A": the Black-White style animations for every Pokemon): which
PokeAPI file (sprites/pokemon/versions/generation-v/black-white/animated/<id>.gif = Pokemon Showdown's "gen5ani")
belongs to which of the game's still pictures. Showdown's gen5 folder (what tools/prism/bw_fetch.sh packs) has only
a still picture for most Pokemon after Gen 5 and for many forms. Matched by name: the still's Showdown name (s<name>
or s<name>-o<form>) against PokeAPI's names (tools/prism/pokeapi_pokemon.csv, from PokeAPI/pokeapi data/v2/csv),
letters and digits only - the same name, or one that starts with the other ("tauros-paldea-combat-breed" for
stauros-opaldea_combat); among several, the one whose first frame looks the most like the still. The match carries
over to that Pokemon's back, shiny, back shiny and female files (same <id>).

(Run it on bw_fetch.sh's gen5 folder as it is before its animation step.)
usage: python3 -I tools/prism/ani_map.py GEN5_DIR POKEAPI_ANIMATED_DIR POKEMON_CSV OUT_MAP REPORT
  OUT_MAP lines: <front stem> <id> <PokeAPI name> <difference of the first frames>   (pc_data/prism/ani_map.txt; bw_fetch.sh reads it)
"""
import os, sys
import numpy as np
from PIL import Image

G, A, CSV, OUT, REP = sys.argv[1:6]
import re
def norm(x): return re.sub(r'[^a-z0-9]', '', x.lower())
names = {}
for l in open(CSV).read().split('\n')[1:]:
    p = l.split(',')
    if len(p) > 1 and p[0].isdigit():
        names[int(p[0])] = p[1]

idx = {}
for l in open(os.path.join(G, 'index.txt')):
    p = l.split()
    if len(p) > 3:
        idx[p[0]] = (int(p[1]), int(p[2]), int(p[3]))

def sig(im):
    im = im.convert('RGBA')
    bb = im.getbbox()
    if not bb:
        return None
    c = im.crop(bb)
    a = np.asarray(c.resize((24, 24), Image.BILINEAR)).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0
    return (c.width, c.height, a)

cands = {}  # file id ("925", "666-high-plains") -> its name, letters and digits only
for f in os.listdir(A):
    if not f.endswith('.gif'):
        continue
    fid = f[:-4]
    num, _, suffix = fid.partition('-')
    if not num.isdigit() or int(num) not in names:
        continue
    cands[fid] = norm(names[int(num)] if not suffix else names[int(num)].split('-')[0] + suffix)
# Showdown names that PokeAPI spells differently (checked by hand)
ALIAS = {
    'minior': 'minior-red', 'zygarde-c3': 'zygarde-50',
    'eevee-ostarter': 'eevee', 'salazzle-ototem': 'salazzle',  # these look the same as the plain one  # Showdown's plain Minior is the red core
    'maushold-ofour': 'maushold-family-of-four', 'rockruff-odusk': 'rockruff-own-tempo',
    'toxtricity-g': 'toxtricity-amped-gmax', 'urshifu-g': 'urshifu-single-strike-gmax',
    'meowstic_m_mega': 'meowstic-male-mega', 'meowstic_f_mega': 'meowstic-female-mega',
    'poltchageist_artisan': 'poltchageist', 'poltchageist_counterfeit': 'poltchageist',
    'sinistcha-omasterpiece': 'sinistcha',
}
def alcremie(n):  # alcremie_<sweet>_<cream> / alcremie-o<cream> -> PokeAPI's alcremie-<cream>-<sweet>-sweet
    m = re.match(r'alcremie(?:_(berry|clover|flower|love|ribbon|star))?[-_o]*(caramel_swirl|lemon_cream|matcha_cream|mint_cream|rainbow_swirl|ruby_cream|ruby_swirl|salted_cream|vanilla_cream)$', n)
    return 'alcremie%s%ssweet' % (norm(m.group(2)), m.group(1) or 'strawberry') if m else None
sigs = {}
def csig(cid):
    if cid not in sigs:
        im = Image.open(os.path.join(A, '%s.gif' % cid))
        im.seek(0)
        sigs[cid] = sig(im)
    return sigs[cid]

lines, rep = [], []
for st, (w, h, n) in sorted(idx.items()):
    if n != 1 or not st.startswith('s') or st.startswith(('p~', 't~')):
        continue
    if st.endswith(('-b', '-s', '-f')) or '-b-' in st:
        continue
    name = st[1:].replace('x~', '')
    if name.startswith('minior-ometeor'):
        name = 'minior-red-meteor'  # every meteor form looks the same
    base, _, form = name.partition('-o')
    key, nb = norm(base + form), norm(base.split('_')[0].split('-')[0])
    if name in ALIAS or name == 'minior-red-meteor':
        key = norm(ALIAS.get(name, name))
    if alcremie(name.replace('-o', '-')):
        key = alcremie(name.replace('-o', '-'))
    found = [c for c, k in cands.items() if k == key]
    if not found:
        found = [c for c, k in cands.items() if k.startswith(nb) and (k.startswith(key) or key.startswith(k)) and k != nb]
    if not found:
        rep.append('%s: no PokeAPI name (%s)' % (st, key))
        continue
    s0 = sig(Image.open(os.path.join(G, st + '.png')).crop((0, 0, w, h)))
    def dist(c):
        cs = csig(c)
        if s0 is None or cs is None:
            return 1e9
        return float(np.abs(cs[2] - s0[2]).mean())
    best = min(found, key=dist)
    lines.append('%s %s %s %.1f' % (st, best, cands[best], dist(best)))
open(OUT, 'w').write('\n'.join(lines) + '\n')
open(REP, 'w').write('\n'.join(rep) + '\n')
print(len(lines), 'matched,', len(rep), 'not')
