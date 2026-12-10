#!/usr/bin/env python3
"""gapfilter_probe.py - why did the gap test (tools/qa/gapcheck.py, version 3) not count an opening?

usage: gapfilter_probe.py SHOTS NAME X0 Y0 X1 Y1 [...]

Re-runs gapcheck.py's own steps (void_mask, enclosed areas, the version-3 'shows more clear colour than its ring'
filter) on a kept gap picture (NAME.gap.png or NAME.gap.jpg - a JPEG is lossy, so numbers can differ a little from
the run) and the normal picture, and prints for every enclosed area overlapping each box: its size, kc (clear colour
shown in the area), kr (in the ring round it) and whether version 3's filter drops it (kc - kr < 0.12 or kc < 0.15).
Read-only: writes nothing. (void_mask is gapcheck.py's own function, loaded from its source without running the
script part.)
"""
import ast
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

GAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gapcheck.py')


def load_void_mask():
    src = open(GAP).read()
    tree = ast.parse(src)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'void_mask')
    ns = {'np': np}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), GAP, 'exec'), ns)     # noqa: S102 (our own repo file)
    return ns['void_mask']


def main():
    shots, name = sys.argv[1], sys.argv[2]
    boxes = [tuple(int(v) for v in sys.argv[i:i + 4]) for i in range(3, len(sys.argv), 4)]
    void_mask = load_void_mask()
    gp = next(os.path.join(shots, name + e) for e in ('.gap.png', '.gap.jpg') if os.path.exists(os.path.join(shots, name + e)))
    a = np.asarray(Image.open(gp).convert('RGB')).astype(np.int16)
    N0 = np.asarray(Image.open(os.path.join(shots, name + '.png')).convert('RGB')).astype(np.int16)
    m = void_mask(a, N0)
    lab, n = ndimage.label(m)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = ndimage.sum(m, lab, range(1, n + 1)) if n else []
    Dk = (a[:, :, 0].astype(np.float32) - N0[:, :, 0] + a[:, :, 2] - N0[:, :, 2]) / 510.0
    H, W = m.shape
    objs = ndimage.find_objects(lab)
    print('gap picture', gp, 'void pixels', int(m.sum()))
    for bx in boxes:
        sub = lab[bx[1]:bx[3] + 1, bx[0]:bx[2] + 1]
        ids = sorted(set(np.unique(sub)) - {0})
        print('box', bx, 'void pixels in box', int((sub > 0).sum()), 'areas', len(ids))
        for i in ids:
            sl = objs[i - 1]
            y0, y1 = max(0, sl[0].start - 4), min(H, sl[0].stop + 4)
            x0, x1 = max(0, sl[1].start - 4), min(W, sl[1].stop + 4)
            comp = lab[y0:y1, x0:x1] == i
            ring = ndimage.binary_dilation(comp, iterations=3) & ~comp
            kc = float(Dk[y0:y1, x0:x1][comp].mean())
            kr = float(np.median(Dk[y0:y1, x0:x1][ring])) if ring.any() else float('nan')
            drop = (kc - kr < 0.12 or kc < 0.15)
            print('  area %d px at %s, touches edge %s, kc %.2f kr %.2f -> %s' % (
                int(sizes[i - 1]), (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop), i in edge, kc, kr,
                'DROPPED by the v3 filter' if drop and i not in edge else ('edge area' if i in edge else 'kept')))
        # how much of the box shows the clear colour at all (k)
        print('  mean clear-colour share in box %.2f' % float(Dk[bx[1]:bx[3] + 1, bx[0]:bx[2] + 1].mean()))


if __name__ == '__main__':
    main()
