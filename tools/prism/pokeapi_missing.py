#!/usr/bin/env python3
"""Project Prism P3: look for Black-White pictures for the Pokemon that still have none, in PokeAPI's sprites.

Usage: pokeapi_missing.py REPO POKEAPI_SPRITES_CLONE POKEAPI_POKEMON_CSV OUTDIR

Brennan 2026-12-02 (question 3): "Try using something else on the rest of the ones you don't have. Try and find them
online if able. Let me know what you find."

PokeAPI/sprites (github.com/PokeAPI/sprites) keeps, in sprites/pokemon/versions/generation-v/black-white/, the official
Black/White sprites plus Gen 5-style sprites made by the Smogon community for the later Pokemon (its README: "The
sprites with IDs greater than 650 are thus not official ... We thank the spriters who contributed custom Gen 5-style
sprites"). Some of them are missing from smogon/sprites (what Prism uses). This script:
  - reads the species without a picture from docs/prism_reports/2026-11-29_bw_coverage.md;
  - finds each one's file in the PokeAPI clone (forms by name, Megas by PokeAPI's pokemon.csv id);
  - copies front / shiny / back / back shiny (and the female front) into OUTDIR/files;
  - marks each front "pixel art" (hard edges, 16 colours or fewer - the way DS sprites are drawn), "pixel art, N
    colours" (hard edges, more colours than a DS sprite holds - the game draws them in full colour anyway) or "not pixel
    art" (soft, half-see-through edges and hundreds of colours: a shrunk 3D render, not a DS-style drawing);
  - writes OUTDIR/found.md (one row per species: what was found, link) and OUTDIR/found_N.png (the game's own picture
    | the PokeAPI one, 2x).
Nothing is put into the game by this script: Brennan picks first.
"""
import csv, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

repo, clone, pcsv, outdir = sys.argv[1:5]
BW = 'sprites/pokemon/versions/generation-v/black-white/'
LINK = 'https://github.com/PokeAPI/sprites/blob/master/' + BW
os.makedirs(os.path.join(outdir, 'files'), exist_ok=True)

missing = re.findall(r'^\| (SPECIES_\w+) \| (\d+) \|', open(os.path.join(repo, 'docs/prism_reports/2026-11-29_bw_coverage.md')).read(), re.M)
ids = {row['identifier']: row['id'] for row in csv.DictReader(open(pcsv))}
listing = set(subprocess.run(['git', '-C', clone, 'ls-tree', '-r', '--name-only', 'HEAD', BW], capture_output=True,
                             text=True).stdout.split())

NAT = {'PICHU': 172, 'FURFROU': 676, 'ALCREMIE': 869, 'OINKOLOGNE': 916, 'PAWMO': 922, 'NACLSTACK': 933,
       'WATTREL': 940, 'TOEDSCRUEL': 949, 'RELLOR': 953, 'RABSCA': 954, 'FARIGIRAF': 981, 'POLTCHAGEIST': 1012,
       'IRON_CROWN': 1023, 'LUGIA': 249}


def stem_for(sp):
    """the PokeAPI file stem (no extension) for a game species constant, female flag; None if PokeAPI can't have it"""
    s = sp[len('SPECIES_'):]
    if s.endswith('_MEGA') or '_MEGA_' in s:
        ident = s.lower().replace('_', '-').replace('meowstic-m-', 'meowstic-male-').replace('meowstic-f-', 'meowstic-female-')
        return (ids.get(ident), False)
    if s == 'PICHU_SPIKY_EARED':
        return ('172-spiky-eared', False)
    if s.startswith('FURFROU_'):
        return ('676-' + s[len('FURFROU_'):].lower().replace('_', '-'), False)
    if s.startswith('ALCREMIE_'):
        sweet, cream = s.split('_')[1].lower(), '-'.join(s.split('_')[2:]).lower()
        return ('869-%s-%s-sweet' % (cream, sweet), False)
    if s == 'OINKOLOGNE_F':
        return ('916', True)
    if s.startswith('POLTCHAGEIST_'):
        return ('1012', False)   # PokeAPI has one picture; the two forms differ only by the stamp underneath
    if s == 'LUGIA_SHADOW':
        return (None, False)
    if s in NAT:
        return (str(NAT[s]), False)
    return (None, False)


def git_file(path, dest):
    if path not in listing:
        return False
    with open(dest, 'wb') as f:
        r = subprocess.run(['git', '-C', clone, 'show', 'HEAD:' + path], stdout=f)
    return r.returncode == 0


def kind(im):
    px = list(im.convert('RGBA').getdata())
    semi = sum(1 for p in px if 0 < p[3] < 255)
    cols = len(set(p[:3] for p in px if p[3] == 255))
    if semi:
        return 'not pixel art (%d colours, %d soft-edge pixels)' % (cols, semi), cols
    return ('pixel art' if cols <= 16 else 'pixel art, %d colours' % cols), cols


# the game's own picture (as tools/prism/bw_check_sheet.py finds it)
info = ''
for fn in sorted(os.listdir(os.path.join(repo, 'src/data/pokemon/species_info'))):
    info += open(os.path.join(repo, 'src/data/pokemon/species_info', fn), encoding='utf-8').read()
gfx = open(os.path.join(repo, 'src/data/graphics/pokemon.h'), encoding='utf-8').read()


def block(sp):
    m = re.search(r'\[%s\]\s*=' % sp, info)
    if not m:
        return ''
    nxt = re.search(r'\[SPECIES_[A-Z0-9_]+\]\s*=', info[m.end():])
    b = info[m.end(): m.end() + (nxt.start() if nxt else 6000)]
    mac = re.match(r'\s*\{?\s*([A-Z0-9_]+)(\([^)]*\))?\s*,', b)
    if '.frontPic' not in b and mac:
        d = re.search(r'#define %s\b(.*?)(?:\n(?!.*\\\s*$)|\Z)' % mac.group(1), info, re.S)
        if d:
            b += d.group(0)
    return b


def path_of(sym):
    m = re.search(r'\b%s\[\]\s*=\s*INC\w+\("([^"]+)"' % re.escape(sym), gfx)
    return os.path.join(repo, m.group(1)) if m else None


def game_pic(sp, female=False):
    b = block(sp)
    fp = re.search(r'\.frontPic%s\s*=\s*(gMonFrontPic_\w+)\s*,' % ('Female' if female else ''), b)
    pal = re.search(r'\.palette%s\s*=\s*(gMonPalette_\w+)\s*,' % ('Female' if female else ''), b)
    if not fp or not pal:
        return None
    pp, pl = path_of(fp.group(1)), path_of(pal.group(1))
    if not pp or not os.path.exists(pp):
        return None
    im = Image.open(pp)
    if pl and pl.endswith('.pal') and os.path.exists(pl):
        cols = [tuple(int(x) for x in l.split()) for l in open(pl).read().splitlines()[3:19] if len(l.split()) == 3]
        if im.mode == 'P' and len(cols) == 16:
            flat = [v for c in cols for v in c]
            im.putpalette(flat + [0] * (768 - len(flat)))
    im.info['transparency'] = 0
    return im.convert('RGBA').crop((0, 0, 64, 64))


rows, cells = [], []
for sp, num in missing:
    stem, female = stem_for(sp)
    if stem is None:
        rows.append((sp, '-', 'not in PokeAPI either', '', ''))
        cells.append((sp, None, None, 'nothing found'))
        continue
    front = (BW + 'female/' if female else BW) + stem + '.png'
    got = {}
    for label, path in (('front', front), ('shiny', BW + ('shiny/female/' if female else 'shiny/') + stem + '.png'),
                        ('back', BW + ('back/female/' if female else 'back/') + stem + '.png'),
                        ('back shiny', BW + ('back/shiny/female/' if female else 'back/shiny/') + stem + '.png')):
        dest = os.path.join(outdir, 'files', '%s_%s.png' % (sp[len('SPECIES_'):].lower(), label.replace(' ', '_')))
        if git_file(path, dest):
            got[label] = dest
    if 'front' not in got:
        rows.append((sp, stem, 'not in PokeAPI either', '', ''))
        cells.append((sp, game_pic(sp, female), None, 'nothing found'))
        continue
    im = Image.open(got['front']).convert('RGBA')
    k, _ = kind(im)
    rows.append((sp, stem, k, ', '.join(l for l in ('front', 'shiny', 'back', 'back shiny') if l in got),
                 LINK + ('female/' if female else '') + stem + '.png'))
    cells.append((sp, game_pic(sp, female), im, k))

with open(os.path.join(outdir, 'found.md'), 'w') as f:
    good = sum(1 for r in rows if r[2].startswith('pixel art'))
    f.write('# Pokemon still without a Black-White picture: what PokeAPI has (tools/prism/pokeapi_missing.py)\n\n')
    f.write('%d species looked for; %d found as DS-style pixel art, %d found but not pixel art, %d not found.\n\n'
            % (len(rows), good, sum(1 for r in rows if r[2].startswith('not pixel')), sum(1 for r in rows if r[2].startswith('not in'))))
    f.write('| Species constant | PokeAPI file | What it is | Pictures there | Link |\n|---|---|---|---|---|\n')
    for r in rows:
        f.write('| %s | %s | %s | %s | %s |\n' % r)

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
CW, CH, COLS, PER = 400, 250, 5, 30
for page in range((len(cells) + PER - 1) // PER):
    part = cells[page * PER:(page + 1) * PER]
    rws = (len(part) + COLS - 1) // COLS
    sheet = Image.new('RGB', (CW * COLS, CH * rws), (250, 250, 246))
    d = ImageDraw.Draw(sheet)
    for i, (sp, g, b, k) in enumerate(part):
        x0, y0 = (i % COLS) * CW, (i // COLS) * CH
        if g is not None:
            g2 = g.resize((128, 128), Image.NEAREST)
            sheet.paste(g2, (x0 + 10, y0 + 196 - 128), g2)
        if b is not None:
            bb = b.crop(b.getbbox())
            b2 = bb.resize((bb.width * 2, bb.height * 2), Image.NEAREST)
            sheet.paste(b2, (x0 + 150 + max(0, (240 - b2.width) // 2), y0 + 196 - b2.height), b2)
        d.text((x0 + 6, y0 + 204), sp[len('SPECIES_'):], font=F, fill=(0, 0, 0))
        d.text((x0 + 6, y0 + 224), 'game | PokeAPI: ' + k[:34], font=F,
               fill=(0, 110, 0) if k.startswith('pixel art') else (170, 0, 0))
        d.rectangle((x0, y0, x0 + CW - 1, y0 + CH - 1), outline=(210, 210, 200))
    sheet.save(os.path.join(outdir, 'found_%d.png' % (page + 1)))
print(os.path.join(outdir, 'found.md'), len(rows), 'rows')
