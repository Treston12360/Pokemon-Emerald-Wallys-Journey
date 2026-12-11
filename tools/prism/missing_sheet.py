#!/usr/bin/env python3
"""Project Prism: contact sheets of the pictures tools/prism/missing_fill.py put in (pc_data/prism/pokemon).

usage: python3 -I tools/prism/missing_sheet.py REPO POKEAPI_FILES OUTDIR
Writes OUTDIR/new_N.png (each species: the game's own front | the new front | the new back, 2x, labelled) and
OUTDIR/furfrou_choice.png (each trim: the game's own | PokeAPI's shrunk 3D picture | the Gen 9 Pack's pixel art, 3x).
"""
import os
import re
import sys

from PIL import Image, ImageDraw


def game_front(repo, const):
    """the game's own front picture (first 64x64 frame, its normal.pal), or None. The picture's symbol is the
    constant in CamelCase (SPECIES_PICHU_SPIKY_EARED -> gMonFrontPic_PichuSpikyEared), as in src/data/graphics/pokemon.h"""
    src = open(os.path.join(repo, 'src/data/graphics/pokemon.h'), encoding='utf-8').read()
    camel = ''.join(w.capitalize() for w in const[len('SPECIES_'):].split('_'))
    m = re.search(r'gMonFrontPic_' + camel + r'\[\]\s*=\s*INC\w+\("([^"]+\.png)"', src)
    if not m:
        return None
    path = os.path.join(repo, m.group(1))
    pal = os.path.join(os.path.dirname(path), 'normal.pal')
    im = Image.open(path)
    if im.mode == 'P' and os.path.exists(pal):
        lines = open(pal).read().split('\n')[3:19]
        flat = []
        for ln in lines:
            flat += [int(v) for v in ln.split()[:3]]
        im.putpalette(flat + [0] * (768 - len(flat)))
    idx = im.load() if im.mode == 'P' else None
    rgba = im.convert('RGBA').crop((0, 0, 64, 64))
    px = rgba.load()
    for y in range(64):
        for x in range(64):
            if (idx is not None and idx[x, y] == 0) or (idx is None and px[x, y] == px[0, 0]):
                px[x, y] = (0, 0, 0, 0)
    return rgba


def main(repo, pokeapi, outdir):
    os.makedirs(outdir, exist_ok=True)
    pdir = os.path.join(repo, 'pc_data/prism/pokemon')
    stems = sorted({f[1:-4] for f in os.listdir(pdir) if f.startswith('sx~') and '-' not in f[3:-4]})
    names = open(os.path.join(repo, 'src/platform/prism_bw_names.h'), encoding='utf-8').read()
    order = re.findall(r'\{(SPECIES_\w+), \d+, "(x~[^"]+)"\}', names)
    K, CW, CH = 2, 3 * 100 * 2 + 40, 2 * 100 + 40
    per = 24
    for page in range(0, len(order), per):
        part = order[page:page + per]
        cols = 3
        rows = (len(part) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * CW, rows * CH + 30), (236, 236, 236))
        d = ImageDraw.Draw(sheet)
        d.text((8, 8), 'Each: the game\'s own front | new Black-White front | new back (2x)', fill=(0, 0, 0))
        for i, (const, stem) in enumerate(part):
            x0, y0 = (i % cols) * CW + 10, (i // cols) * CH + 40
            d.text((x0, y0), const[len('SPECIES_'):], fill=(0, 0, 0))
            x = x0
            for im in (game_front(repo, const), *(Image.open(os.path.join(pdir, 's' + stem + s + '.png')).convert('RGBA')
                                                   if os.path.exists(os.path.join(pdir, 's' + stem + s + '.png')) else None
                                                   for s in ('', '-b'))):
                if im is not None:
                    big = im.resize((im.width * K, im.height * K), Image.NEAREST)
                    tile = Image.new('RGBA', (min(big.width, 200), min(big.height, 200)), (255, 255, 255, 255))
                    tile.alpha_composite(big.crop((0, 0, tile.width, tile.height)))
                    sheet.paste(tile.convert('RGB'), (x, y0 + 14))
                x += 210
        sheet.save(os.path.join(outdir, 'new_%d.png' % (page // per + 1)))
    # Furfrou: three candidates per trim
    trims = ['heart', 'star', 'diamond', 'debutante', 'matron', 'dandy', 'la_reine', 'kabuki', 'pharaoh']
    K = 3
    sheet = Image.new('RGB', (3 * 96 * K + 80, len(trims) * (96 * K + 30) + 40), (236, 236, 236))
    d = ImageDraw.Draw(sheet)
    d.text((10, 10), "Furfrou: the game's own | PokeAPI (shrunk 3D) | Gen 9 Pack (pixel art, used)", fill=(0, 0, 0))
    for r, t in enumerate(trims):
        y = 40 + r * (96 * K + 30)
        d.text((10, y), t, fill=(0, 0, 0))
        ims = [game_front(repo, 'SPECIES_FURFROU_' + t.upper()),
               Image.open(os.path.join(pokeapi, 'furfrou_%s_front.png' % t)).convert('RGBA'),
               Image.open(os.path.join(pdir, 'sx~furfrou_%s.png' % t)).convert('RGBA')]
        for c, im in enumerate(ims):
            if im is None:
                continue
            tile = Image.new('RGBA', (96 * K, 96 * K), (255, 255, 255, 255))
            big = im.resize((im.width * K, im.height * K), Image.NEAREST)
            tile.alpha_composite(big, ((tile.width - big.width) // 2, tile.height - big.height))
            sheet.paste(tile.convert('RGB'), (10 + c * (96 * K + 20), y + 16))
    sheet.save(os.path.join(outdir, 'furfrou_choice.png'))
    print('pages', (len(order) + per - 1) // per, 'species', len(order), 'stems', len(stems))


if __name__ == '__main__':
    main(*sys.argv[1:4])
