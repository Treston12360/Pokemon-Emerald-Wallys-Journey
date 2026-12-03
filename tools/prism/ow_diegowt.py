#!/usr/bin/env python3
"""Project Prism P5: DiegoWT's Black 2/White 2 protagonist overworld sheets -> the game's frame layout, full colour.

Usage: ow_diegowt.py PACK_DIR OUT_DIR [SM_DIR [BW_SHEET [LD_DIR]]]

PACK_DIR = DiegoWT's "OW PACK" folder (OW_PACK_v2, DeviantArt 951055802; "Please, don't forget to give the proper
credits, even if you are just using parts of my Overworlds to make yours."), with "B2W2 Protagonists/trProtag_Boy*.png"
(Nate) and "trProtag_Girl*.png" (Rosa), and "BW Protagonists/trProtag_Boy*.png" (Hilbert) and "trProtag_Girl*.png"
(Hilda) - the same sheet layout (Hilbert and Hilda added 2026-12-02 night, the plan's next outfits).
SM_DIR (optional) = the folder holding DiegoWT's Sun/Moon packs "sprite_pack_elio_by_diegowt_dmkfhah" (Elio) and
"sprite_pack_selene_by_diegowt_dmkfig1" (Selene), DeviantArt; Brennan downloaded them 2026-11-29 (work machine:
/home/claude/prism_src/packs/diegowt) - the same layout and file names.
BW_SHEET (optional) = Black/White's own "Hero (M/F) Overworld" sheet (The Spriters Resource, ripped by Barubary: "No
need for credit, but don't claim as your own."; work machine: /home/claude/prism_src/bw/hero_mf_overworld_bw.png).
Brennan 2026-11-29 18:0x: "Hilbert and Hilda: official Black/White sheets", with DiegoWT's surfing frames (the official
sheet has none; Brennan 18:13 "whatever you think is best"). So with BW_SHEET, Hilbert's and Hilda's walking, running
and bike frames come from it (1x, 32x32 cells, rows facing up / down / left / right, columns stand / step / step, each
panel's plain background made see-through) and only surfing and the field move from DiegoWT's "BW Protagonists"
(the official sheet has no field-move pose either).
LD_DIR (optional) = Zygoat's "ALL Lucas and Dawn Sprites/Overworlds" folder (overworlds by PurpleZaffre; Brennan
downloaded it 2026-11-29; work machine: /home/claude/prism_src/packs/Lucas_and_Dawn_Sprites). Brennan 2026-11-29 18:0x:
"Lucas and Dawn: Platinum look" - the Platinum sets are NPC_199_Lucas* and NPC_202_Dawn* (NPC_198/NPC_201 are the
Diamond/Pearl clothes, with the yellow bag); the same RPG Maker layout as DiegoWT's (2x, 4 x 4 cells of 64).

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
sm = sys.argv[3] if len(sys.argv) > 3 else None
bwsheet = Image.open(sys.argv[4]).convert('RGBA') if len(sys.argv) > 4 else None
ld = sys.argv[5] if len(sys.argv) > 5 else None
LD_FILES = {'Walk': '', 'Run': '_run', 'Bike': '_bike', 'Surf': '_surf', 'UseHM': '_HM'}

S, W, E, N = 0, 1, 2, 3
WALK = [(S, 0), (N, 0), (W, 0), (S, 1), (S, 3), (N, 1), (N, 3), (W, 1), (W, 3)]
# the official sheet's panels (left, top): walking, running, bike - Hilbert's row, then Hilda's
BW_PANELS = {'hilbert': {'walk': (4, 4), 'run': (112, 4), 'bike': (344, 4)},
             'hilda': {'walk': (4, 144), 'run': (112, 144), 'bike': (344, 144)}}
BW_ROW = {S: 1, N: 0, W: 2}                                  # its rows: up, down, left, right
BW_WALK = [(S, 0), (N, 0), (W, 0), (S, 1), (S, 2), (N, 1), (N, 2), (W, 1), (W, 2)]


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


def official(name, what, d, col):
    x0, y0 = BW_PANELS[name][what]
    c = bwsheet.crop((x0 + col * 32, y0 + BW_ROW[d] * 32, x0 + col * 32 + 32, y0 + BW_ROW[d] * 32 + 32))
    bg = bwsheet.getpixel((x0, y0))                          # the panel's plain background colour
    px = c.load()
    for y in range(32):
        for x in range(32):
            if px[x, y][3] == 0 or px[x, y][:3] == bg[:3]:
                px[x, y] = (0, 0, 0, 0)
    return c


def pick_palette(count):
    """15 colours for a strip: the most used one first, then each time the colour that the palette so far stands in for
    worst (its pixel count times its squared distance to the nearest colour already picked), so a strip with more than
    15 colours gets stand-ins close to every colour (the full colours are still drawn by ENG-SPRITES)"""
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


def load(folder, who, what):
    if who.startswith('NPC_'):                               # Zygoat's Lucas and Dawn files: NPC_199_Lucas_run.png
        return Image.open(os.path.join(folder, '%s%s.png' % (who, LD_FILES[what]))).convert('RGBA')
    return Image.open(os.path.join(pack, folder, 'trProtag_%s%s.png' % (who, what))).convert('RGBA')


SETS = [('B2W2 Protagonists', 'Boy', 'nate'), ('B2W2 Protagonists', 'Girl', 'rosa'),
        ('BW Protagonists', 'Boy', 'hilbert'), ('BW Protagonists', 'Girl', 'hilda')]
if sm:
    SETS += [(os.path.join(sm, 'sprite_pack_elio_by_diegowt_dmkfhah'), 'Boy', 'elio'),
             (os.path.join(sm, 'sprite_pack_selene_by_diegowt_dmkfig1'), 'Girl', 'selene')]
if ld:
    SETS += [(ld, 'NPC_199_Lucas', 'lucas'), (ld, 'NPC_202_Dawn', 'dawn')]
for folder, who, name in SETS:
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=True)
    walk, run, bike, surf, hm = (load(folder, who, w) for w in ('Walk', 'Run', 'Bike', 'Surf', 'UseHM'))
    if bwsheet is not None and name in BW_PANELS:
        strip([official(name, 'walk', r, c) for r, c in BW_WALK] + [official(name, 'run', r, c) for r, c in BW_WALK]
              ).save(os.path.join(d, 'normal.png'))
        strip([official(name, 'bike', r, c) for r, c in BW_WALK]).save(os.path.join(d, 'mach_bike.png'))
    else:
        strip([cell(walk, r, c) for r, c in WALK] + [cell(run, r, c) for r, c in WALK]).save(os.path.join(d, 'normal.png'))
        strip([cell(bike, r, c) for r, c in WALK]).save(os.path.join(d, 'mach_bike.png'))
    strip([cell(surf, r, c) for r in (S, N, W) for c in (0, 1)]).save(os.path.join(d, 'surfing.png'))
    strip([cell(hm, S, c) for c in (0, 1, 1, 2, 3)]).save(os.path.join(d, 'field_move.png'))
    # One palette per strip (src/wj_outfit.c PrismPlayerGfx puts the strip's palette in the player's outfit palette when
    # that strip shows - walking, bike, surfing and field move can come from different sheets, e.g. Hilbert's official
    # Black/White walking frames and DiegoWT's surfing frames). 15 colours chosen to stand in for all of the strip's
    # colours (pick_palette); colour 0 = the see-through colour. Every colour is still drawn as it is by ENG-SPRITES
    # (tools/pc/hicolor.py with graphics/prism/ow/hicolor_list.txt turns each strip into its 16-colour stand-in - the
    # game's picture - and lists its full-colour tiles); the stand-in colours show only when the Outfit Case recolours
    # the palette.
    strips = sorted(f for f in os.listdir(d) if f.endswith('.png'))
    os.makedirs(os.path.join(out, 'game', name), exist_ok=True)
    old = os.path.join(out, name + '.pal')
    if os.path.exists(old):
        os.remove(old)                                       # (one palette per outfit before 2026-12-03)
    for f in strips:
        im = Image.open(os.path.join(d, f))
        count = {}
        for p in im.getdata():
            if p[3]:
                count[p[:3]] = count.get(p[:3], 0) + 1
        pal = [(115, 197, 165)] + pick_palette(count)
        while len(pal) < 16:
            pal.append((0, 0, 0))
        with open(os.path.join(d, f[:-4] + '.pal'), 'w', newline='\r\n') as fp:
            fp.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in pal))
        flat = [v for c in pal for v in c]
        g = Image.new('P', im.size, 0)
        g.putpalette(flat + [0] * (768 - len(flat)))
        g.save(os.path.join(out, 'game', name, f))   # (its pixels are written by tools/pc/hicolor.py)
        cols = set(count)
        print(name, f, im.size, len(cols), 'colours', '(%d not in the palette)' % len(cols - set(pal[1:])))
