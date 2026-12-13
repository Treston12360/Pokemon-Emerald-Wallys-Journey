# Clean a JPEG-damaged sprite cut from a sheet: background by colour distance + flood fill from the edges,
# then snap the rest to N colours (median cut). Usage: clean_jpeg_sprite.py SHEET x0 y0 x1 y1 N OUT
import sys
from collections import deque
import numpy as np
from PIL import Image
sheet, x0, y0, x1, y1, n, out = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
c = np.array(Image.open(sheet).convert('RGB').crop((x0, y0, x1, y1))).astype(int)
h, w = c.shape[:2]
edge = np.concatenate([c[0], c[-1], c[:, 0], c[:, -1]])
bg = np.median(edge, axis=0)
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
# halo: edge pixels still tinted toward the background colour
for _ in range(2):
    pad = np.pad(~fg, 1, constant_values=True)
    touch = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    fg &= ~(touch & (dist < 110))
# palette: k-means started from farthest points, so small bright details (eyes) keep their own colour
P = c[fg].reshape(-1, 3).astype(float)
cent = [P[np.argmin(((P - P.mean(0)) ** 2).sum(1))]]
for _ in range(n - 1):
    d2 = np.min([((P - q) ** 2).sum(1) for q in cent], axis=0)
    cent.append(P[np.argmax(d2)])
cent = np.array(cent)
for _ in range(15):
    lab_ = np.argmin(((P[:, None, :] - cent[None]) ** 2).sum(2), 1)
    for j in range(n):
        if (lab_ == j).any(): cent[j] = P[lab_ == j].mean(0)
allp = c.reshape(-1, 3).astype(float)
idx = np.argmin(((allp[:, None, :] - cent[None]) ** 2).sum(2), 1)
q2 = np.round(cent[idx]).reshape(h, w, 3).astype(np.uint8)
o = np.zeros((h, w, 4), np.uint8)
o[..., :3] = q2; o[..., 3] = np.where(fg, 255, 0)
# drop specks of 4 pixels or fewer
lab = np.zeros((h, w), int); k = 0
for sy in range(h):
    for sx in range(w):
        if fg[sy, sx] and not lab[sy, sx]:
            k += 1; pts = []; q = deque([(sy, sx)])
            while q:
                y, x = q.popleft()
                if 0 <= y < h and 0 <= x < w and fg[y, x] and not lab[y, x]:
                    lab[y, x] = k; pts.append((y, x)); q.extend([(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)])
            if len(pts) <= 4:
                for y, x in pts: o[y, x] = 0
img = Image.fromarray(o)
img.save(out)
print(out, img.getbbox(), 'colours', len(set(map(tuple, o[o[..., 3] > 0].reshape(-1, 4)))))
