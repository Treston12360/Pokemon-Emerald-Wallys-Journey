#!/usr/bin/env python3
"""beltkeep.py - keep the belt (far ground ring) meshes of a running deep inspection.

usage: beltkeep.py DEEPDIR KEEPDIR [--poll 20]

post_all.sh deletes NAME.belt of pictures without holes. For the deep inspection every picture's belt is wanted
(to check the belt for off-grid corners and to draw each frame completely), so while the run goes this hard-links
every DEEPDIR/<folder>/batchNN/shots/NAME.belt to KEEPDIR/<folder>/NAME.belt (a hard link: no extra disk while the
original exists; run3d.sh replaces last.belt with a new file instead of writing into it, so a link never changes).
Stops when DEEPDIR/progress.log says 'deep done'.
"""
import argparse
import os
import time


def sweep(deep, keep):
    n = 0
    for folder in sorted(os.listdir(deep)):
        fd = os.path.join(deep, folder)
        if not os.path.isdir(fd) or folder == 'plan':
            continue
        for b in sorted(os.listdir(fd)):
            sd = os.path.join(fd, b, 'shots')
            if not os.path.isdir(sd):
                continue
            for f in os.listdir(sd):
                if not f.endswith('.belt') or f.endswith('.mvp.belt'):
                    continue
                dst_dir = os.path.join(keep, folder)
                os.makedirs(dst_dir, exist_ok=True)
                dst = os.path.join(dst_dir, f)
                if os.path.exists(dst):
                    continue
                src = os.path.join(sd, f)
                # only once the picture's camera file is there (the belt is complete then)
                if not os.path.exists(os.path.join(sd, f[:-5] + '.mvp')):
                    continue
                try:
                    os.link(src, dst)
                    n += 1
                except OSError:
                    pass
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('deep')
    ap.add_argument('keep')
    ap.add_argument('--poll', type=int, default=20)
    a = ap.parse_args()
    while True:
        n = sweep(a.deep, a.keep)
        if n:
            print(time.strftime('%H:%M:%S'), 'kept', n, flush=True)
        pl = os.path.join(a.deep, 'progress.log')
        if os.path.exists(pl) and 'deep done' in open(pl).read():
            sweep(a.deep, a.keep)
            break
        time.sleep(a.poll)


if __name__ == '__main__':
    main()
