#!/usr/bin/env python3
"""shotpos.py - where geomcheck findings land in a game screenshot, and optional close-up crops.

usage: shotpos.py FINDINGS.json SHOT [--top N] [--all] [--crop OUTDIR] [--size PX] [--mark]
       shotpos.py --point G_N X Y Z SHOT          (one position in map cells)

SHOT is the picture's path with or without .png: the game run (tools/qa/run3d.sh) leaves SHOT.mvp (16 float32
column-major camera matrix, then belt shift x, z, picture width, height) and SHOT.origins ("group num originX
originZ" per map drawn on that frame) beside it. The projection is the same as tools/pc/gapscan/pick.py
(world = map cells + that frame's origin; the picture is stored upside down from the projection: PICK_FLIP=0 turns
the flip off, as in pick.py).

Prints, per finding (best first): whether it is inside the picture, its pixel, and its depth (0 near .. 1 far).
With --crop, writes OUTDIR/<n>_<check>_<map>_<px>_<py>.png: full-resolution square crops (no scaling) centred
on the finding; --mark adds four small ticks around the centre (the centre itself is left untouched).
A finding inside the picture can still be hidden behind something nearer; geomcheck's 'visible' field estimates
that for the usual camera angles.
"""
import argparse
import json
import os
import struct
import sys


def load_shot(shot):
    base = shot[:-4] if shot.endswith(('.png', '.jpg')) else shot
    with open(base + '.mvp', 'rb') as fh:
        m = struct.unpack('<20f', fh.read(80))
    origins = {}
    for cand in (base + '.origins', base + '.mvp.origins'):
        if os.path.exists(cand):
            with open(cand) as fh:
                for line in fh:
                    p = line.split()
                    if len(p) >= 4:
                        origins['%s_%s' % (p[0], p[1])] = (int(p[2]), int(p[3]))
            break
    for ext in ('.png', '.jpg'):      # QA runs keep some pictures as .jpg
        if os.path.exists(base + ext):
            return base, m[:16], m[16:], origins, base + ext
    return base, m[:16], m[16:], origins, None


def project(M, W, H, x, y, z, flip=True):
    c = [M[0 * 4 + r] * x + M[1 * 4 + r] * y + M[2 * 4 + r] * z + M[3 * 4 + r] for r in range(4)]
    if c[3] <= 1e-6:
        return None
    nx, ny, nz = c[0] / c[3], c[1] / c[3], c[2] / c[3]
    px, py = (nx + 1) / 2 * W, (1 - ny) / 2 * H
    if flip:
        py = H - py
    return px, py, (nz + 1) / 2


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('args', nargs='+')
    ap.add_argument('--point', action='store_true', help='args are G_N X Y Z SHOT')
    ap.add_argument('--top', type=int, default=30)
    ap.add_argument('--all', action='store_true', help='include INFO findings')
    ap.add_argument('--hidden', action='store_true',
                    help='include findings geomcheck found hidden from every usual camera angle (visible 0)')
    ap.add_argument('--crop', help='write close-up crops of the findings inside the picture here')
    ap.add_argument('--size', type=int, default=160, help='crop size in pixels (default 160)')
    ap.add_argument('--mark', action='store_true', help='draw ticks round the centre of each crop')
    a = ap.parse_args(argv)
    flip = os.environ.get('PICK_FLIP', '1') == '1'
    if a.point:
        key, x, y, z, shot = a.args[0], float(a.args[1]), float(a.args[2]), float(a.args[3]), a.args[4]
        F = [dict(map=key, x=x, y=y, z=z, check='point', label='-', score=0, layer='-', tri=-1, size_text='')]
    else:
        with open(a.args[0]) as fh:
            F = json.load(fh)['findings']
        shot = a.args[1]
        if not a.all:
            F = [f for f in F if f['label'] != 'INFO']
        if not a.hidden:
            F = [f for f in F if f.get('visible', 1) > 0]
    base, M, (bsx, bsz, W, H), origins, png = load_shot(shot)
    img = None
    sx = sy = 1.0
    if png is not None:
        # the camera matrix's size can differ from the saved picture's (e.g. 3840x2160 drawn, 1920x1080 saved):
        # pixels are given in the picture's own size
        from PIL import Image, ImageDraw
        with Image.open(png) as im:
            sx, sy = im.size[0] / W, im.size[1] / H
    if a.crop:
        if png is None:
            sys.exit('no picture %s.png/.jpg to crop from' % base)
        img = Image.open(png).convert('RGB')
        os.makedirs(a.crop, exist_ok=True)
    n = shown = 0
    for f in F:
        if f.get('tri', 0) < 0 and f['check'] != 'point':
            continue
        o = origins.get(f['map'])
        if o is None:
            continue    # that map was not drawn on this frame
        q = project(M, W, H, f['x'] + o[0], f['y'], f['z'] + o[1], flip)
        n += 1
        inside = q is not None and 0 <= q[0] < W and 0 <= q[1] < H and 0 <= q[2] <= 1
        if not inside and not a.point:
            continue
        shown += 1
        print('%3d %-9s %-15s %s %s tri %d (%.2f, %.2f, %.2f) -> %s' % (
            shown, f['label'], f['check'], f['map'], f['layer'], f['tri'], f['x'], f['y'], f['z'],
            'pixel %.0f, %.0f  depth %.5f' % (q[0] * sx, q[1] * sy, q[2]) if inside else 'outside the picture'))
        if img is not None and inside:
            cx, cy = q[0] * sx, q[1] * sy
            h = a.size // 2
            box = (int(cx) - h, int(cy) - h, int(cx) - h + a.size, int(cy) - h + a.size)
            crop = img.crop(box)
            if a.mark:
                d = ImageDraw.Draw(crop)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    d.line([(h + dx * 10, h + dy * 10), (h + dx * 18, h + dy * 18)], fill=(255, 0, 255), width=1)
            name = '%02d_%s_%s_%d_%d.png' % (shown, f['check'], f['map'], int(cx), int(cy))
            crop.save(os.path.join(a.crop, name))
        if shown >= a.top:
            break
    if not a.point:
        print('%d findings on maps drawn in this frame, %d inside the picture (listed up to %d)' % (n, shown, a.top))


if __name__ == '__main__':
    main()
