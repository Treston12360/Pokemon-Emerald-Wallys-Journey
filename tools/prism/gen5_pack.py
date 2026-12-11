#!/usr/bin/env python3
"""Project Prism: pack the Black-White pictures of a game folder (prism/gen5/*.png) into a few pack files,
gen5_00.pak, gen5_01.pak ... (each about 16 MB), and take the PNGs away; index.txt stays as it is.

Why: the game's updater (src/platform/tandem_update.c, and the server's list, tandem_net.c) takes at most 4,096 files,
and the games already out can't be changed - v0.12.14 had 8,371 files (7,196 of them these PNGs), so the update
didn't work (2026-12-11). src/platform/prism_bw.c reads a picture from the packs first, else from a file.

A pack: b"WJPAK1\\n", u32 count, then count entries (u16 name length, the name in UTF-8, u32 offset from the file's
start, u32 size), then the PNGs one after another. Little-endian.

usage: python3 -I tools/prism/gen5_pack.py GAME_FOLDER/prism/gen5   (run by tools/pc/make_package.sh)
"""
import os, struct, sys

D = sys.argv[1]
LIMIT = 16 * 1024 * 1024
names = sorted(f for f in os.listdir(D) if f.endswith('.png'))
groups, cur, size = [], [], 0
for n in names:
    s = os.path.getsize(os.path.join(D, n))
    if cur and size + s > LIMIT:
        groups.append(cur)
        cur, size = [], 0
    cur.append(n)
    size += s
if cur:
    groups.append(cur)
if len(groups) > 16:
    sys.exit('more than 16 packs - prism_bw.c reads 16 at most')
for k, g in enumerate(groups):
    head = sum(2 + len(n.encode()) + 8 for n in g) + 11
    off, toc, blobs = head, b'', []
    for n in g:
        data = open(os.path.join(D, n), 'rb').read()
        nb = n.encode()
        if len(nb) >= 56:
            sys.exit('name too long for prism_bw.c: ' + n)
        toc += struct.pack('<H', len(nb)) + nb + struct.pack('<II', off, len(data))
        blobs.append(data)
        off += len(data)
    with open(os.path.join(D, 'gen5_%02d.pak' % k), 'wb') as f:
        f.write(b'WJPAK1\n' + struct.pack('<I', len(g)) + toc)
        for b in blobs:
            f.write(b)
for n in names:
    os.remove(os.path.join(D, n))
print('%d pictures in %d packs' % (len(names), len(groups)))
