#!/usr/bin/env python3
"""Project Prism P2: Pokemon Showdown's Black/White sprites -> the files the game reads (prism/gen5/ next to it).

Showdown's animated GIFs use frame disposal "restore to previous", which SDL_image's GIF reader does not undo (frames
pile up: Ledyba's antennae became a black smear, 2026-11-29). So every GIF is turned here into a PNG strip of its
frames, each frame the whole GIF canvas, already put together (Pillow does the disposal right). Still PNGs are copied.
index.txt lists every picture:  <stem> <frame width> <frame height> <frames> <ms per frame...>
(<stem> = the Showdown file name without its extension; the GIF wins when both a .gif and a .png exist).

usage: bw_pack.py GEN5_DIR OUT_DIR
"""
import os
import shutil
import sys
from PIL import Image, ImageSequence


def main(src, out):
    os.makedirs(out, exist_ok=True)
    names = sorted(os.listdir(src))
    stems = {}
    for n in names:
        stem, ext = os.path.splitext(n)
        if ext in ('.gif', '.png') and (stem not in stems or ext == '.gif'):
            stems[stem] = ext
    lines = []
    for stem, ext in sorted(stems.items()):
        path = os.path.join(src, stem + ext)
        if ext == '.png':
            im = Image.open(path).convert('RGBA')
            shutil.copyfile(path, os.path.join(out, stem + '.png'))
            lines.append('%s %d %d 1 0' % (stem, im.width, im.height))
            continue
        im = Image.open(path)
        frames, delays = [], []
        for f in ImageSequence.Iterator(im):
            frames.append(f.convert('RGBA'))
            d = f.info.get('duration', 100) or 100
            delays.append(d if d >= 20 else 100)
        w, h = frames[0].size
        sheet = Image.new('RGBA', (w * len(frames), h), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            sheet.paste(f, (i * w, 0))
        sheet.save(os.path.join(out, stem + '.png'), optimize=True)
        lines.append('%s %d %d %d %s' % (stem, w, h, len(frames), ' '.join(str(d) for d in delays)))
    with open(os.path.join(out, 'index.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('pictures', len(lines))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
