#!/usr/bin/env python3
"""build_review.py [GROUP...]: Project QA - Change 13 review pages from review/items.jsonl + status.json.

Per part (the Change 12 groups): questions first (before/after, the question under its picture, an answer box),
then every fixed box (before with your box drawn, after from the final reshoot), then the boxes still being fixed
(what was tried). Pictures full size 1920x1080 JPG; red boxes can be drawn on any picture (template day8.html).
Output: /home/claude/qa/c13/pages/<group>/index.html + fix/*.jpg
"""
import json, os, re, html, sys, glob, collections
import cv2
exec(open('/home/claude/qa/c12/tools/page_head.py').read())
C13 = '/home/claude/qa/c13'
RUNS = '/home/claude/qa/c9p1/runs'
STOPS = json.load(open('/home/claude/qa/c12/stops.json'))
S = json.load(open(C13 + '/status.json'))
ITEMS = [json.loads(l) for l in open(C13 + '/review/items.jsonl')]
# boxes marked fixed/question in status.json but not listed in an item: attach to their item by id, or one
# synthesized "fixed" item per stop
_inb = set(b for it in ITEMS for b in it.get('boxes', []))
_byid = {it['id']: it for it in ITEMS}
_auto = collections.OrderedDict()
for _r in S:
    _k = '%s:%d' % (_r['stop'], _r['idx'])
    if _r['status'] in ('fixed', 'question') and _k not in _inb:
        if _r.get('item') in _byid:
            _byid[_r['item']].setdefault('boxes', []).append(_k)
        else:
            _auto.setdefault(_r['stop'], []).append(_k)
for _st, _ks in _auto.items():
    ITEMS.append({'id': 'auto_' + _st.replace('.', '_'), 'title': _st, 'boxes': _ks})
PROG = open(C13 + '/PROGRESS.md').read().split('\n')
OPEN_NOTES = json.load(open(C13 + '/review/open_notes.json')) if os.path.exists(C13 + '/review/open_notes.json') else {}
FINAL_RUNS = sorted(glob.glob(RUNS + '/FIN[0-9][0-9]'))


def rn(m):
    x = re.match(r'Route(\d+)$', m)
    return int(x.group(1)) if x else None


def group_of_stop(stop):
    s = STOPS.get(stop.replace('.gap', ''))
    if s is None:
        return 'buildings2'
    t, m = s['type'], s['map']
    if t in ('MAP_TYPE_CITY', 'MAP_TYPE_TOWN'): return 'towns'
    if t == 'MAP_TYPE_ROUTE' and rn(m) and rn(m) <= 112: return 'routes1'
    if t == 'MAP_TYPE_ROUTE' and rn(m) and rn(m) <= 123: return 'routes2'
    if t == 'MAP_TYPE_ROUTE': return 'routes3'
    if t == 'MAP_TYPE_OCEAN_ROUTE': return 'sea'
    if t == 'MAP_TYPE_UNDERWATER': return 'underwater'
    if t == 'MAP_TYPE_UNDERGROUND': return 'caves1' if m[0] < 'N' else 'caves2'
    return 'buildings1' if m[0] < 'N' else 'buildings2'


GROUPS = [
    ('towns', 'Part 1 - Towns and cities'),
    ('routes1', 'Part 2 - Routes 101 to 112'),
    ('routes2', 'Part 3 - Routes 113 to 123'),
    ('routes3', 'Part 4 - Outdoor areas (Battle Frontier, Mt. Pyre, Safari Zone, islands...)'),
    ('sea', 'Part 5 - Sea routes 124 to 134'),
    ('underwater', 'Part 6 - Underwater'),
    ('caves1', 'Part 7 - Caves and dungeons A to M'),
    ('caves2', 'Part 8 - Caves and dungeons N to Z'),
    ('buildings1', 'Part 9 - Buildings A to M'),
    ('buildings2', 'Part 10 - Buildings N to Z'),
]


def final_shot(stop):
    stop = stop.replace('.gap', '')
    for r in reversed(FINAL_RUNS):
        p = '%s/shots/%s.png' % (r, stop)
        if os.path.exists(p):
            return p
    c = sorted(glob.glob('%s/*/shots/%s.png' % (RUNS, stop)), key=os.path.getmtime)
    return c[-1] if c else None


def before_shot(stop):
    c = sorted(glob.glob('/home/claude/qa/c12/*/shots/%s.png' % stop))
    return c[0] if c else None


def boxrow(key):
    st, i = key.rsplit(':', 1)
    for r in S:
        if r['stop'] == st and r['idx'] == int(i):
            return r


def jpg(src, dst, boxes=()):
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src):
        return True
    im = cv2.imread(src)
    if im is None:
        return False
    H, W = im.shape[:2]
    for r in boxes:
        x, y, w, h = r['box']
        p0, p1 = (int(x * W), int(y * H)), (int((x + w) * W), int((y + h) * H))
        cv2.rectangle(im, p0, p1, (0, 230, 255), 3)
        lab = 'your box %d' % (r['idx'] + 1)
        cv2.putText(im, lab, (p0[0] + 4, max(22, p0[1] - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
        cv2.putText(im, lab, (p0[0] + 4, max(22, p0[1] - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 230, 255), 2)
    cv2.imwrite(dst, im, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return True


def nice(stop):
    m = stop.replace('.gap', '')
    base, n = m.rsplit('_', 1)
    s = re.sub(r'(?<=[a-z])(?=[A-Z0-9])|(?<=[0-9])(?=[A-Z])', ' ', base).replace('_', ' - ')
    return '%s, picture %d' % (re.sub(r'\s+', ' ', s), int(n) + 1)


def tried(stop, idx):
    """the last PROGRESS line about this box (what was tried), in plain words"""
    keys = ['%s:%d' % (stop, idx), '%s:' % stop, stop]
    for k in keys:
        for line in reversed(PROG):
            if k in line:
                t = re.sub(r'^-\s*', '', line).strip()
                t = re.sub(r'\b[0-9a-f]{10}\b', '', t)
                return t
    return ''


def ask_block(qid, text):
    return ('<fieldset><legend>Your answer</legend><p class="qtext">%s</p>'
            '<textarea data-q="%s" placeholder="Your answer"></textarea><small class="state" data-q="%s"></small></fieldset>'
            % (html.escape(text), qid, qid))


only = sys.argv[1:] or [g[0] for g in GROUPS]
for key, title in GROUPS:
    if key not in only:
        continue
    D = C13 + '/pages/' + key
    os.makedirs(D + '/fix', exist_ok=True)
    qs, fixed, still = [], [], []
    for it in ITEMS:
        bx = [boxrow(b) for b in it.get('boxes', [])]
        bx = [b for b in bx if b]
        if not bx:
            continue
        stop = bx[0]['stop']
        if group_of_stop(stop) != key:
            continue
        (qs if it.get('question') else fixed).append((it, stop, bx))
    for r in S:
        if r['status'] == 'open' and group_of_stop(r['stop']) == key:
            still.append(r)
    body = ['<header><h1>Project QA - Change 13 - %s</h1><p>Every box you drew in Change 12 for this part. '
            '<b>%d question%s</b> first (answer under each picture), then <b>%d fixed</b>, then <b>%d still being fixed</b>. '
            'Before = Change 12 with your box in yellow; After = the game now (widest zoom, Black-White on, 1920x1080). '
            'Slide between them; draw red boxes on anything still wrong. Items with no red box count as done.</p></header>'
            % (html.escape(title), len(qs), '' if len(qs) == 1 else 's', len(fixed), len(still))]

    def pair(tag, it, stop, bx, after_src):
        b = before_shot(stop)
        bf, af = '%s_b.jpg' % tag, '%s_a.jpg' % tag
        ok1 = b and jpg(b, D + '/fix/' + bf, [r for r in bx if r['stop'].replace('.gap', '') == stop.replace('.gap', '')])
        ok2 = after_src and jpg(after_src, D + '/fix/' + af)
        if not (ok1 and ok2):
            return '<p><i>(picture missing)</i></p>'
        return ba('%s - %s' % (nice(stop), ', '.join(('box %d' % (r['idx'] + 1)) if r['stop'] == bx[0]['stop'] else '%s box %d' % (nice(r['stop']), r['idx'] + 1) for r in bx)), bf, af,
                  html.escape('You wrote: ' + ' / '.join('"%s"' % (r.get('note') or '') for r in bx)))

    if qs:
        body.append('<div class="band"><div class="in"><h2>Questions (%d)</h2>' % len(qs))
        for it, stop, bx in qs:
            a = it.get('after') or ''
            a = (C13 + '/' + a) if a and not a.startswith('/') else a
            # (a test picture made for the question stays; a plain shot of the place is taken from the final reshoot)
            if not a or not os.path.exists(a) or not ('/extra/' in a or '/review/q/' in a):
                a = final_shot(stop)
            body.append('<article class="q" id="%s"><h3>%s</h3>' % (html.escape(it['id']), html.escape(it['title'])))
            body.append(pair(it['id'], it, stop, bx, a))
            body.append(ask_block(it['id'], it['question']) + '</article>')
        body.append('</div></div>')
    if fixed:
        body.append('<div class="band"><div class="in"><h2>Fixed (%d)</h2>' % len(fixed))
        for it, stop, bx in fixed:
            a = final_shot(stop) or it.get('after')
            body.append('<article class="item" id="%s"><h3>%s</h3>' % (html.escape(it['id']), html.escape(nice(stop) if it['id'].startswith('auto_') else it['title'])))
            body.append(pair(it['id'], it, stop, bx, a) + note('n_' + it['id']) + '</article>')
        body.append('</div></div>')
    if still:
        body.append('<div class="band"><div class="in"><h2>Still being fixed (%d)</h2><p>Not finished yet. What was tried is '
                    'under each one; I keep working on these.</p>' % len(still))
        for r in still:
            tag = 'open_%s_%d' % (r['stop'].replace('.', '_'), r['idx'])
            body.append('<article class="item" id="%s"><h3>%s - box %d</h3>' % (tag, html.escape(nice(r['stop'])), r['idx'] + 1))
            body.append(pair(tag, None, r['stop'].replace('.gap', ''), [r], final_shot(r['stop'])))
            t = OPEN_NOTES.get('%s:%d' % (r['stop'], r['idx'])) or tried(r['stop'], r['idx'])
            if t:
                body.append('<p class="tried"><b>Where it stands:</b> %s</p>' % html.escape(t))
            body.append(note('n_' + tag) + '</article>')
        body.append('</div></div>')
    body.append('<footer>Project QA - Change 13 (%s). Answers and red boxes save with the page.</footer>' % html.escape(title))
    out = head + ''.join(body) + tail
    t = 'Project QA - Change 13 - %s' % title
    out = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % html.escape(t), out, count=1)
    out = re.sub(r'<meta name="claude:search" content="[^"]*">', '<meta name="claude:search" content="%s">' % html.escape(t), out, count=1)
    out = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>\n?', '', out)
    out = out.replace('<img src="fix/', '<img loading="lazy" src="fix/')
    out = out.replace('</style>', 'p.qtext{font-weight:600;margin:.2em 0 .6em}p.tried{background:#fff6e0;padding:.5em .7em;border-radius:6px}</style>', 1)
    out = out.replace("const KEY='prism8-v1'", "const KEY='qa13-%s-v1'" % key).replace("const MKKEY='prism8-marks-v1'", "const MKKEY='qa13-%s-marks-v1'" % key)
    open(D + '/index.html', 'w').write(out)
    files = os.listdir(D + '/fix')
    print(key, 'q', len(qs), 'fixed', len(fixed), 'still', len(still), 'files', len(files),
          sum(os.path.getsize(D + '/fix/' + x) for x in files) // 1000000, 'MB')
