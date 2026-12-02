#!/usr/bin/env python3
"""usage: report.py PLAN_DIR RESULTS_DIR[,RESULTS_DIR...] OUT_DIR [--geometry GEOM_JSON ...] [--title TEXT] [--note TEXT ...]

Project QA report. Puts together, per map: the camera stops (where the player really stood, from objcount), the
gap test (CONFIRMED: nothing drawn at those pixels), the geometry checker's findings (CONFIRMED / SUSPECTED as it
labels them) and the picture checks (SUSPECTED). Writes OUT_DIR/README.md (summary table for all maps, then a
section per map with findings) and OUT_DIR/img/ (close-ups as JPEG, for findings only).

CONFIRMED means the thing is really there (exact from the picture or the mesh numbers). It does not by itself mean a
player will notice it: every item has its close-up so Brennan can judge."""
import glob
import json
import os
import re
import shutil
import sys

from PIL import Image

plan_dir, res_dir, out_dir = sys.argv[1:4]
geo_files, extra_notes = [], []
title = 'Project QA - Hoenn inspection'
a = sys.argv[4:]
while a:
    if a[0] == '--geometry':
        geo_files.append(a[1]); a = a[2:]
    elif a[0] == '--note':
        extra_notes.append(a[1]); a = a[2:]
    elif a[0] == '--title':
        title = a[1]; a = a[2:]
    else:
        sys.exit('unknown ' + a[0])

plan = json.load(open(os.path.join(plan_dir, 'presets.json')))
gaps, pics, where, shotdir = {}, {}, {}, {}
batch_dirs = [b for r in res_dir.split(',') for b in sorted(glob.glob(os.path.join(r, 'batch*')))]
for b in batch_dirs:   # later results folders (re-runs) replace earlier ones for the same stop
    if not os.path.isdir(b):
        continue
    for name, fn in (('gaps.json', gaps), ('pictures.json', pics)):
        p = os.path.join(b, name)
        if os.path.exists(p):
            fn.update(json.load(open(p)))
    p = os.path.join(b, 'objcount.log')
    if os.path.exists(p):
        cur, local = None, {}
        for line in open(p):
            m = re.match(r'(\S+) frame', line)
            if m:
                cur = m.group(1)
                continue
            m = re.search(r'map (\d+):(\d+) local 255 gfx \d+ at (-?\d+),(-?\d+)', line)
            if m and cur and cur not in local:
                local[cur] = tuple(map(int, m.groups()))
        where.update(local)
    for f in glob.glob(os.path.join(b, 'shots', '*')):
        shotdir[os.path.basename(f).split('.')[0]] = os.path.join(b, 'shots')

geo = {}
for gf in geo_files:
    d = json.load(open(gf))
    for f in d.get('findings', d if isinstance(d, list) else []):
        geo.setdefault(str(f.get('map')), []).append(f)

os.makedirs(os.path.join(out_dir, 'img'), exist_ok=True)


def closeup(src, dst_name):
    dst = os.path.join(out_dir, 'img', dst_name)
    if not os.path.exists(dst):
        im = Image.open(src).convert('RGB')
        im.save(dst, quality=90)
    return 'img/' + dst_name


rows, sections, top = [], [], []
tot = {'maps': 0, 'stops': 0, 'done': 0, 'holes': 0, 'moved': 0, 'sus': 0, 'geo_c': 0, 'geo_s': 0}
for m in plan['maps']:
    key = '%d_%d' % (m['group'], m['num'])
    tags = ['%s_%02d' % (m['name'], k) for k in range(len(m['stops']))]
    done = [t for t in tags if t in gaps or t in pics]
    tot['maps'] += 1
    tot['stops'] += len(tags)
    tot['done'] += len(done)
    if not done:
        continue
    lines, holes_c, sus_c, moved = [], 0, 0, []
    for k, t in enumerate(tags):
        s = m['stops'][k]
        w = where.get(t)
        if w and w != (m['group'], m['num'], s['x'], s['y']):
            moved.append('%s: asked (%d,%d), player at map %d:%d (%d,%d) - the player ended up elsewhere (a map script, a cracked floor, or the warp limit of row 127)'
                         % (t, s['x'], s['y'], w[0], w[1], w[2], w[3]))
        g = gaps.get(t, {})
        indoor = m['type'] in ('MAP_TYPE_INDOOR', 'MAP_TYPE_UNDERGROUND', 'MAP_TYPE_SECRET_BASE')
        if indoor and g.get('holes'):
            # indoors a large enclosed empty area is usually the dark space between separate rooms of one map
            # (black on the original game too, e.g. the S.S. Tidal cabins); small ones are cracks
            big = [h for h in g['holes'] if h[0] >= 1000]
            if big:
                sus_c += 1
                lines.append('- SUSPECTED large dark area at stop %d (%d px): probably the dark space between rooms '
                             '(also black on the original) - check the close-up' % (k, sum(h[0] for h in big)))
                g = dict(g, holes=[h for h in g['holes'] if h[0] < 1000])
                g['hole_count'] = len(g['holes'])
                g['hole_px'] = sum(h[0] for h in g['holes'])
        if g.get('hole_count'):
            top.append((g['holes'][0][0], m['name'], m['group'], m['num'], k, s['x'], s['y'], t, indoor))
            holes_c += g['hole_count']
            lines.append('- **CONFIRMED hole** at stop %d (player at tile %d,%d): %d spot(s), %d pixels where nothing '
                         'was drawn (sky/void shows through). Largest: %s'
                         % (k, s['x'], s['y'], g['hole_count'], g['hole_px'],
                            ', '.join('%dpx at (%d,%d)' % (h[0], h[1], h[2]) for h in g['holes'][:3])))
            for j in range(3):
                src = os.path.join(shotdir.get(t, ''), '%s.hole%d.png' % (t, j))
                if os.path.exists(src):
                    lines.append('  ![%s hole %d](%s)' % (t, j, closeup(src, '%s.hole%d.jpg' % (t, j))))
        # indoors and in caves the dark space round the rooms runs off the picture: expected, not listed
        big_edge = [e for e in g.get('edge_areas', []) if e[0] >= 200] if not indoor else []
        if big_edge:
            sus_c += 1
            lines.append('- SUSPECTED %s at stop %d: %d px with nothing drawn that run off the picture edge, largest '
                         '%d px box (%d,%d)-(%d,%d)%s'
                         % ('open void at the edge' if indoor else 'gap running off the picture', k,
                            sum(e[0] for e in big_edge), big_edge[0][0], big_edge[0][1], big_edge[0][2], big_edge[0][3],
                            big_edge[0][4], ' (indoors this is usually the dark space round a room)' if indoor else ''))
            for src in glob.glob(os.path.join(shotdir.get(t, ''), '%s.edge*.png' % t)):
                lines.append('  ![%s](%s)' % (os.path.basename(src), closeup(src, os.path.basename(src)[:-4] + '.jpg')))
        p = pics.get(t, {})
        for kind, label in (('blown', 'light blown out (texture lost)'), ('black', 'pure black area inside the scene'),
                            ('flat_areas', 'flat area with no texture detail')):
            if kind == 'flat_areas' and indoor:
                continue          # plain indoor floors are flat on purpose
            for item in p.get(kind, [])[:3]:
                sus_c += 1
                lines.append('- SUSPECTED %s at stop %d: %d px, box (%d,%d)-(%d,%d) in the picture'
                             % (label, k, item[0], item[1], item[2], item[3], item[4]))
        for j in range(6):
            for src in glob.glob(os.path.join(shotdir.get(t, ''), '%s.sus%d_*.png' % (t, j))):
                if indoor and src.endswith('_flat.png'):
                    continue
                lines.append('  ![%s](%s)' % (os.path.basename(src), closeup(src, os.path.basename(src)[:-4] + '.jpg')))
    gl = geo.get(key, []) + geo.get(m['name'], [])
    gl = [f for f in gl if str(f.get('label', '')).upper() != 'INFO']
    gc = sorted([f for f in gl if str(f.get('label', '')).upper() == 'CONFIRMED'], key=lambda f: -float(f.get('score', f.get('size', 0)) or 0))
    gs = sorted([f for f in gl if str(f.get('label', '')).upper() == 'SUSPECTED'], key=lambda f: -float(f.get('score', f.get('size', 0)) or 0))
    for f in gc[:12] + gs[:8]:
        pos = f.get('pos') or f.get('position') or ('%.2f, %.2f (height %.2f)' % (f['x'], f['z'], f['y']) if 'x' in f else '')
        lines.append('- %s geometry (%s, %s): %s at tile %s' % (
            'CONFIRMED' if f in gc else 'SUSPECTED', f.get('check', ''), f.get('layer', ''),
            f.get('explain', f.get('text', '')), pos))
    tot['holes'] += holes_c
    tot['sus'] += sus_c
    tot['moved'] += len(moved)
    tot['geo_c'] += len(gc)
    tot['geo_s'] += len(gs)
    rows.append('| %s | %d:%d | %dx%d | %d/%d | %d | %d | %d | %d |' % (
        m['name'], m['group'], m['num'], m['w'], m['h'], len(done), len(tags), holes_c, len(gc), sus_c + len(gs),
        len(moved)))
    if lines or moved:
        sections.append('### %s (warp %d %d)\n' % (m['name'], m['group'], m['num']) +
                        '\n'.join(lines + ['- note: ' + x for x in moved]) + '\n')

os.makedirs(os.path.join(out_dir, 'maps'), exist_ok=True)
for sec in sections:
    name = sec.split('\n', 1)[0][4:].split(' (')[0]
    with open(os.path.join(out_dir, 'maps', name + '.md'), 'w') as f:
        f.write('# ' + sec[4:].replace('](img/', '](../img/'))
with open(os.path.join(out_dir, 'README.md'), 'w') as f:
    f.write('# %s\n\n' % title)
    f.write('Generated by `tools/qa/report.py`. Pictures at the game\'s widest zoom, default camera angle, fixed clock. '
            'CONFIRMED = really there (exact from the gap picture or the mesh numbers); SUSPECTED = from colours or a '
            'heuristic, needs a person to look. Tile positions are the numbers `warp` uses. Each map with findings has '
            'its own page in `maps/`.\n\n')
    f.write('**Camera stops:** %d of %d done (%d maps). **Holes** (gap test, nothing drawn): %d spots. **Geometry** '
            '(mesh numbers, visible from the camera): %d confirmed, %d suspected. **Picture suspicions:** %d. Stops '
            'where the player did not end up where planned: %d.\n\n'
            % (tot['done'], tot['stops'], tot['maps'], tot['holes'], tot['geo_c'], tot['geo_s'], tot['sus'], tot['moved']))
    f.write('## Largest holes (one line per map, biggest spot)\n\n| Map | stop | player tile | biggest hole (px) | close-up |\n|---|---|---|---|---|\n')
    seen = set()
    for px, name, g_, n_, k, x, y, t, ind in sorted(top, reverse=True):
        if name in seen or px < 20:
            continue
        seen.add(name)
        img = 'img/%s.hole0.jpg' % t
        f.write('| [%s](maps/%s.md) (warp %d %d) | %d | %d,%d | %d%s | %s |\n' % (
            name, name, g_, n_, k, x, y, px, ' (indoors)' if ind else '',
            '![](%s)' % img if os.path.exists(os.path.join(out_dir, img)) and len(seen) <= 40 else ''))
    lights = sorted(((sum(x[0] for x in v.get('blown', [])), k) for k, v in pics.items() if v.get('blown')), reverse=True)
    if lights:
        f.write('\n## Light blown out (SUSPECTED, picture check)\n\nWhite areas where the texture is lost (message boxes and '
                'the map-name sign are left out). Biggest per map:\n\n')
        done_l = set()
        for px, k in lights:
            n_ = k.rsplit('_', 1)[0]
            if n_ in done_l:
                continue
            done_l.add(n_)
            f.write('- %s stop %s: %d px\n' % (n_, k.rsplit('_', 1)[1], px))
    if extra_notes:
        f.write('\n## Notes\n\n' + '\n'.join('- ' + x for x in extra_notes) + '\n')
    f.write('\n## All maps\n\n| Map | warp | size | stops done | holes (confirmed) | geometry confirmed | suspected | moved |\n'
            '|---|---|---|---|---|---|---|---|\n')
    f.write('\n'.join(rows) + '\n')
print('report: %d/%d stops, %d holes, %d suspected, %d moved' % (tot['done'], tot['stops'], tot['holes'], tot['sus'],
                                                                 tot['moved']))
