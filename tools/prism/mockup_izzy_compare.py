"""Brennan's 19 PokeMMO Hoenn sheets (front frame) next to the matching character in izzyvicious'
"Pokemon Sprite Pack Generation 4" preview on DeviantArt (deviation 643304837, 2016).

The preview is a downscaled contact sheet (248x547, ~0.775 of the 32-px cells), so this is an
eye check only, not a pixel match. Captures A-D are 4x views of the preview taken in the built-in
browser (4x, pixelated, so slightly blurred by the screenshot): A/C = columns 0-5, B = columns 5-8;
A/B start 470 px down, C 830 px down.

    python3 -I mockup_izzy_compare.py PACK_DIR CAPTURE_DIR OUT.png
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

PACK, CAP, OUT = sys.argv[1:4]
# boxes (capture, x0, y0, x1, y1) found from the sprite outlines in each capture
AX = [8, 104, 204, 302, 392, 486]
AY = [(10, 128), (128, 246), (244, 360)]
BX = {5: (0, 90), 6: (87, 187), 7: (176, 276), 8: (268, 368)}
CY = [(0, 112), (112, 226), (226, 342)]
def box(cap, col, row):
    if cap in 'AC':
        x0 = AX[col]; x1 = x0 + 100
    else:
        x0, x1 = BX[col]
    y0, y1 = (AY if cap in 'AB' else CY)[row]
    return cap, (x0, y0, x1, y1)

# ours -> (global row, col) in the preview, or None when no candidate was seen
PAIRS = [
    ('01_roxanne', box('A', 0, 1)), ('02_brawly', box('A', 1, 1)), ('03_wattson', box('A', 2, 1)),
    ('04_flannery', box('A', 4, 1)), ('05_norman', box('A', 3, 1)), ('06_winona', box('B', 5, 1)),
    ('07_liza', box('B', 6, 1)), ('08_tate', box('B', 7, 1)), ('09_juan', box('B', 8, 1)),
    ('10_wallace', box('B', 8, 0)), ('11_sidney', box('A', 3, 0)), ('12_may', box('A', 1, 0)),
    ('13_brendan', box('A', 0, 0)), ('14_wally', box('A', 2, 0)), ('15_birch', box('B', 5, 2)),
    ('16_steven', box('B', 7, 0)), ('17_archie', box('C', 5, 0)), ('18_maxie', None),
    ('19_magma_grunt', box('C', 2, 0)),
]

def izzy_cell(cap, bx):
    return Image.open(os.path.join(CAP, cap + '.png')).convert('RGB').crop(bx)

def our_front(stem):
    im = Image.open(os.path.join(PACK, stem + '.png')).convert('RGBA')
    fw, fh = im.width // 4, im.height // 4
    fr = im.crop((0, 0, fw, fh))
    fr = fr.resize((fw // 2, fh // 2), Image.NEAREST)          # the sheets are drawn at 2x
    fr = fr.resize((fr.width * 4, fr.height * 4), Image.NEAREST)   # same 4x as the captures
    bg = Image.new('RGBA', fr.size, (184, 230, 0, 255)); bg.alpha_composite(fr)
    return bg.convert('RGB')

try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except OSError:
    F = f = ImageFont.load_default()

COLS, CW, CH = 5, 300, 165
rows = (len(PAIRS) + COLS - 1) // COLS
img = Image.new('RGB', (COLS * CW, 60 + rows * CH), (245, 245, 240))
d = ImageDraw.Draw(img)
d.text((10, 8), "Your 19 Hoenn sheets (left, front frame)  vs  izzyvicious' Gen 4 pack preview on DeviantArt (right), both 4x", font=F, fill=(20, 20, 20))
d.text((10, 32), 'Eye check only: the preview is shrunk, so pixels cannot be matched exactly.', font=f, fill=(140, 30, 30))
for i, (stem, rc) in enumerate(PAIRS):
    x, y = (i % COLS) * CW + 10, 60 + (i // COLS) * CH
    d.text((x, y), stem[3:].replace('_', ' ').title(), font=F, fill=(20, 20, 20))
    a = our_front(stem); img.paste(a, (x, y + 24))
    b = izzy_cell(*rc) if rc else None
    if b is not None:
        img.paste(b, (x + 150, y + 24))
    else:
        d.text((x + 150, y + 70), 'not seen in\nthe preview', font=f, fill=(140, 30, 30))
img.save(OUT)
print(OUT, img.size)
