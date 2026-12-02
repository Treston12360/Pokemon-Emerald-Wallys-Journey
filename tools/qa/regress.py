#!/usr/bin/env python3
"""Project QA visual regression.

usage:
  regress.py compare REF_DIR RUN_RESULTS_DIR OUT_JSON [--noise NOISE_JSON]
  regress.py approve RUN_RESULTS_DIR REF_DIR --i-am-approving   (only when Brennan asks: copies pictures to REF_DIR)
  regress.py noise RUN_A RUN_B OUT_JSON                          (two runs of the SAME build: what moves by itself)

References are never written by `compare` or by a test run. `approve` refuses to overwrite an existing reference
unless --replace NAME,NAME is given for exactly those pictures.

compare: per camera stop, the picture is compared with the reference in 16x16 blocks (mean colour difference per
block). Blocks that also change between two runs of the same build (the noise file: falling ash, water, flowers,
people walking, the follower) are ignored. A stop is CHANGED when changed blocks remain; every change is SUSPECTED
until a person looks (it may be an intended improvement). Writes OUT_JSON and NAME.diff.jpg (reference | new |
changed blocks in red) next to the run's picture.

Measured 2026-11-30: on the test machine (software drawing, fixed clock) the same build and script give byte-identical
pictures (29 stops, two runs 5 hours apart), so the noise file is empty there and any changed block is a real change."""
import glob
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

BS, THRESH = 16, 12.0


def pictures(results):
    out = {}
    for f in glob.glob(os.path.join(results, 'batch*', 'shots', '*')):
        base = os.path.basename(f)
        name, ext = base.split('.', 1)[0], base.split('.', 1)[1]
        if ext in ('jpg', 'png') and '.' not in base[:-4]:
            out[name] = f
    return out


def blocks(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    h, w = a.shape[0] // BS * BS, a.shape[1] // BS * BS
    return a[:h, :w].reshape(h // BS, BS, w // BS, BS, 3).mean(axis=(1, 3))


def changed(pa, pb):
    return np.abs(blocks(pa) - blocks(pb)).max(axis=2) > THRESH


def main():
    cmd = sys.argv[1]
    if cmd == 'noise':
        a, b = pictures(sys.argv[2]), pictures(sys.argv[3])
        out = {}
        for n in sorted(set(a) & set(b)):
            out[n] = np.argwhere(changed(a[n], b[n])).tolist()
        json.dump(out, open(sys.argv[4], 'w'))
        print('%d stops; noisy blocks per stop (mean) %.1f' % (len(out), np.mean([len(v) for v in out.values()] or [0])))
    elif cmd == 'compare':
        ref, run = pictures(sys.argv[2]), pictures(sys.argv[3])
        noise = {}
        if '--noise' in sys.argv:
            noise = json.load(open(sys.argv[sys.argv.index('--noise') + 1]))
        out = {}
        for n in sorted(set(ref) & set(run)):
            c = changed(ref[n], run[n])
            for y, x in noise.get(n, []):
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if 0 <= y + dy < c.shape[0] and 0 <= x + dx < c.shape[1]:
                            c[y + dy, x + dx] = False
            cells = np.argwhere(c)
            out[n] = {'changed_blocks': int(len(cells)), 'status': 'CHANGED (suspected)' if len(cells) else 'same'}
            if len(cells):
                ra, rb = Image.open(ref[n]).convert('RGB'), Image.open(run[n]).convert('RGB')
                mark = rb.copy()
                d = ImageDraw.Draw(mark)
                for y, x in cells:
                    d.rectangle((x * BS, y * BS, x * BS + BS - 1, y * BS + BS - 1), outline=(255, 0, 0), width=2)
                w = ra.width // 2
                side = Image.new('RGB', (w * 3 + 16, ra.height // 2), (255, 255, 255))
                for i, im in enumerate((ra, rb, mark)):
                    side.paste(im.resize((w, ra.height // 2)), (i * (w + 8), 0))
                side.save(os.path.splitext(run[n])[0] + '.diff.jpg', quality=90)
        json.dump(out, open(sys.argv[4], 'w'), indent=0)
        print('%d stops compared, %d changed, %d only in run, %d only in reference' % (
            len(out), sum(1 for v in out.values() if v['changed_blocks']), len(set(run) - set(ref)),
            len(set(ref) - set(run))))
    elif cmd == 'approve':
        if '--i-am-approving' not in sys.argv:
            sys.exit('refusing: references are only written when Brennan approves them (--i-am-approving)')
        run, dst = pictures(sys.argv[2]), sys.argv[3]
        replace = set()
        if '--replace' in sys.argv:
            replace = set(sys.argv[sys.argv.index('--replace') + 1].split(','))
        os.makedirs(dst, exist_ok=True)
        n_new = n_skip = 0
        for n, f in run.items():
            target = os.path.join(dst, 'batch_ref', 'shots', n + os.path.splitext(f)[1])
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if glob.glob(os.path.join(dst, 'batch_ref', 'shots', n + '.*')) and n not in replace:
                n_skip += 1
                continue
            shutil.copy2(f, target)
            n_new += 1
        print('approved %d new references, kept %d existing (not overwritten)' % (n_new, n_skip))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
