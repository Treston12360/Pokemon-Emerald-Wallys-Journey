#!/usr/bin/env python3
"""crop_at.py OUT.png WIDTH PICTURE:MAP:X,H,Z [PICTURE:MAP:X,H,Z ...]: where a point of a map is in test pictures, cropped WIDTH pixels wide.

PICTURE without .png (its .mvp and .mvp.origins beside it), MAP as group_number, X and Z as list_models.py prints them (Z with the height in it).
For looking at what same_plane.py lists. A point outside the picture is said so. Three crops a row."""
import struct
import sys

import cv2
import numpy as np


def project(base, key, x, h, z, W, H):
    M = np.array(struct.unpack('<20f', open(base + '.mvp', 'rb').read(80))[:16]).reshape(4, 4).T
    for line in open(base + '.mvp.origins'):
        f = line.split()
        if len(f) >= 4 and '%s_%s' % (f[0], f[1]) == key:
            p = M @ [x + int(f[2]), h, z + int(f[3]), 1]
            return ((p[0] / p[3] + 1) / 2 * W, (p[1] / p[3] + 1) / 2 * H) if p[3] > 0 else None
    return None


def main():
    out, width = sys.argv[1], int(sys.argv[2])
    r = []
    for a in sys.argv[3:]:
        base, key, at = a.rsplit(':', 2)
        im = cv2.imread(base + '.png')
        H, W = im.shape[:2]
        q = project(base, key, *(float(v) for v in at.split(',')), W, H)
        if q is None or not (0 <= q[0] < W and 0 <= q[1] < H):
            print('not in the picture:', a, q)
            continue
        h = width * 9 // 16
        x0, y0 = int(min(max(0, q[0] - width / 2), W - width)), int(min(max(0, q[1] - h / 2), H - h))
        c = cv2.resize(im[y0:y0 + h, x0:x0 + width], (640, 360), interpolation=cv2.INTER_NEAREST)
        s = 640 / width
        cv2.circle(c, (int((q[0] - x0) * s), int((q[1] - y0) * s)), 26, (0, 0, 255), 1)
        cv2.putText(c, '%s %s' % (base.split('/')[-1], at), (4, 14), 0, 0.45, (0, 0, 255), 1, cv2.LINE_AA)
        r.append(c)
    while len(r) % 3:
        r.append(np.zeros((360, 640, 3), np.uint8))
    if r:
        cv2.imwrite(out, np.vstack([np.hstack(r[i:i + 3]) for i in range(0, len(r), 3)]))


if __name__ == '__main__':
    main()
