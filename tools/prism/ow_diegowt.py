#!/usr/bin/env python3
"""Project Prism P5: DiegoWT's Black 2/White 2 protagonist overworld sheets -> the game's frame layout, full colour.

Usage: ow_diegowt.py PACK_DIR OUT_DIR

PACK_DIR = DiegoWT's "OW PACK" folder (OW_PACK_v2, DeviantArt 951055802; "Please, don't forget to give the proper
credits, even if you are just using parts of my Overworlds to make yours."), with "B2W2 Protagonists/trProtag_Boy*.png"
(Nate) and "trProtag_Girl*.png" (Rosa), and "BW Protagonists/trProtag_Boy*.png" (Hilbert) and "trProtag_Girl*.png"
(Hilda) - the same sheet layout (Hilbert and Hilda added 2026-12-02 night, the plan's next outfits).

Each sheet is 4 x 4 cells of 64x64: one 32x32 DS frame drawn at 2x (99.6% of 2x2 blocks are one colour; the rest are a
few edge pixels), rows facing down / left / right / up, columns stand / step / stand / step. Each cell is shown at the
real DS size (the top-left pixel of every 2x2 block) and put in the order the game's player sprites use:

  normal.png      18 frames: walk [S, N, W stand; S step x2, N step x2, W step x2], then run in the same order
  mach_bike.png    9 frames: the same order, from the bike sheet
  surfing.png      6 frames: [S, S', N, N', W, W'] - the sheet's first two columns of each row
  field_move.png   5 frames: facing down; the sheet's 4 frames as [0, 1, 1, 2, 3] (the game holds the first pose
                   for 3 frames, the DS sheet for 2)

East is the west frames mirrored, as the game does for every overworld sprite (DiegoWT's right-facing row is not used).
Frames are 32x32, any number of colours (Nate's sheets have 16-17 besides see-through - one or two more than a GBA
sprite palette holds; they go through ENG-SPRITES full-colour drawing, never a dropped colour). Transparent = alpha 0.
Not made yet: fishing (DiegoWT's fishing frames are 32x36, taller than a 32x32 sprite), acro bike (no DS-style
frames exist), watering, decorating.
"""
import os, sys
from PIL import Image

pack, out = sys.argv[1], sys.argv[2]
S, W, E, N = 0, 1, 2, 3
WALK = [(S, 0), (N, 0), (W, 0), (S, 1), (S, 3), (N, 1), (N, 3), (W, 1), (W, 3)]


def cell(sheet, row, col):
    c = sheet.crop((col * 64, row * 64, col * 64 + 64, row * 64 + 64))
    small = c.resize((32, 32), Image.NEAREST)  # PIL's NEAREST on an exact 2x reduction samples one pixel of each block
    # be explicit: take the top-left pixel of every 2x2 block
    px = c.load()
    for y in range(32):
        for x in range(32):
            small.putpixel((x, y), px[x * 2, y * 2])
    a = small.getchannel('A').point(lambda v: 255 if v >= 128 else 0)
    small.putalpha(a)
    return small


def strip(frames):
    im = Image.new('RGBA', (32 * len(frames), 32), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        im.paste(f, (i * 32, 0))
    return im


def load(folder, who, what):
    return Image.open(os.path.join(pack, folder, 'trProtag_%s%s.png' % (who, what))).convert('RGBA')


for folder, who, name in (('B2W2 Protagonists', 'Boy', 'nate'), ('B2W2 Protagonists', 'Girl', 'rosa'),
                          ('BW Protagonists', 'Boy', 'hilbert'), ('BW Protagonists', 'Girl', 'hilda')):
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=True)
    walk, run, bike, surf, hm = (load(folder, who, w) for w in ('Walk', 'Run', 'Bike', 'Surf', 'UseHM'))
    strip([cell(walk, r, c) for r, c in WALK] + [cell(run, r, c) for r, c in WALK]).save(os.path.join(d, 'normal.png'))
    strip([cell(bike, r, c) for r, c in WALK]).save(os.path.join(d, 'mach_bike.png'))
    strip([cell(surf, r, c) for r in (S, N, W) for c in (0, 1)]).save(os.path.join(d, 'surfing.png'))
    strip([cell(hm, S, c) for c in (0, 1, 1, 2, 3)]).save(os.path.join(d, 'field_move.png'))
    # One palette for all of this outfit's sprites (the game loads one palette for the player, whatever it is doing):
    # the 15 colours used most across the strips, colour 0 = the outfits' see-through colour. A colour left out (Nate
    # has 16-17) is drawn in full colour by ENG-SPRITES: tools/pc/hicolor.py with graphics/prism/ow/hicolor_list.txt
    # turns each strip into its 16-colour stand-in (the game's picture) and lists its full-colour tiles.
    count = {}
    strips = sorted(f for f in os.listdir(d) if f.endswith('.png'))
    for f in strips:
        for p in Image.open(os.path.join(d, f)).getdata():
            if p[3]:
                count[p[:3]] = count.get(p[:3], 0) + 1
    pal = [(115, 197, 165)] + sorted(count, key=lambda c: -count[c])[:15]
    while len(pal) < 16:
        pal.append((0, 0, 0))
    with open(os.path.join(out, name + '.pal'), 'w', newline='\r\n') as f:
        f.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in pal))
    os.makedirs(os.path.join(out, 'game', name), exist_ok=True)
    flat = [v for c in pal for v in c]
    for f in strips:
        im = Image.open(os.path.join(d, f))
        g = Image.new('P', im.size, 0)
        g.putpalette(flat + [0] * (768 - len(flat)))
        g.save(os.path.join(out, 'game', name, f))   # (its pixels are written by tools/pc/hicolor.py)
        cols = {p[:3] for p in im.getdata() if p[3]}
        print(name, f, im.size, len(cols), 'colours', '(%d not in the palette)' % len(cols - set(pal[1:])))
