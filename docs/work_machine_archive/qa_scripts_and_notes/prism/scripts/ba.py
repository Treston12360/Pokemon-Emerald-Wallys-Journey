# ba.py BEFORE AFTER OUT_PREFIX "before label" "after label" [x0 y0 x1 y1 as fractions for the close-up]
import sys
from PIL import Image, ImageDraw
b = Image.open(sys.argv[1]).convert('RGB'); a = Image.open(sys.argv[2]).convert('RGB'); out = sys.argv[3]
lb, la = sys.argv[4], sys.argv[5]
fr = [float(v) for v in sys.argv[6:10]] if len(sys.argv) >= 10 else [0.52, 0.05, 0.98, 0.62]
W, H = b.size
o = Image.new('RGB', (W * 2 + 30, H + 60), (30, 30, 30)); d = ImageDraw.Draw(o)
o.paste(b, (0, 60)); o.paste(a, (W + 30, 60)); d.text((20, 20), lb, fill=(255, 255, 255)); d.text((W + 50, 20), la, fill=(255, 255, 255))
o.save(out + '_before_after.png')
box = (int(W * fr[0]), int(H * fr[1]), int(W * fr[2]), int(H * fr[3]))
cb, ca = b.crop(box), a.crop(box)
c = Image.new('RGB', (cb.width * 2 + 30, cb.height + 60), (30, 30, 30)); d = ImageDraw.Draw(c)
c.paste(cb, (0, 60)); c.paste(ca, (cb.width + 30, 60)); d.text((20, 20), 'Close-up: ' + lb, fill=(255, 255, 255)); d.text((cb.width + 50, 20), 'Close-up: ' + la, fill=(255, 255, 255))
c.save(out + '_closeup.png')
