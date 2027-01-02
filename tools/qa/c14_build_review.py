#!/usr/bin/env python3
"""c14_build_review.py OUTDIR [PART...]: Project QA - Change 14's review pages.

One page a part: the questions first, each under its own pictures, then every place he marked in Change 13 - his marked
picture (his red boxes and their numbers on it) and the game now with a slider between, under it for every box his words, what
was done, and a close-up of it before and now. Red boxes can be drawn on any picture, notes written under any; both are saved
with the page (template review_page/template.html). Pictures: 1920x1080 JPG in OUTDIR/PART/fix.

Data: docs/qa/change13_answers/{answers,state}.json (his words and boxes; what was done), .../items.json + item_stops.json
(the Change 13 page's items and the test stops they were taken at), docs/qa/change14_review.json (the questions, and the places
that changed though he had not marked them). Pictures of now: the runs REV* (env NOW=glob), his marked ones: env BEFORE=glob.
"""
import collections, glob, html, json, os, re, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
C13 = ROOT + '/docs/qa/change13_answers/'
RUNS = '/home/claude/qa/c9p1/runs'
NOW = os.environ.get('NOW', RUNS + '/REV[0-9][0-9]/shots/%s.png')
BEFORE = os.environ.get('BEFORE', '/home/claude/p/*/fix/%s')
OUT = sys.argv[1]
ONLY = sys.argv[2:]
E = html.escape

ITEMS = json.load(open(C13 + 'items.json'))
STOPS = json.load(open(C13 + 'item_stops.json'))
ANS = json.load(open(C13 + 'answers.json'))
STATE = json.load(open(C13 + 'state.json'))
MORE = json.load(open(ROOT + '/docs/qa/change14_review.json'))

PARTS = [('part1', 'Towns and Routes 101 to 112', ('part1', 'part2')),
         ('part2', 'Routes 113 to 123', ('part3',)),
         ('part3', 'Battle Frontier, Mt. Pyre, Safari Zone, islands and sea routes', ('part4', 'part5')),
         ('part4', 'Caves, hideouts and ships', ('part7', 'part8')),
         ('part5', 'Buildings', ('part9', 'part10')),
         ('part6', 'New: seeing people behind things, shadows, and what else changed', ())]


def nice(stop):
    base, n = stop.rsplit('_', 1)
    s = re.sub(r'(?<=[a-z])(?=[A-Z0-9])|(?<=[0-9])(?=[A-Z][a-z])', ' ', base).replace('_', ', ')
    return '%s, picture %d' % (re.sub(r'\s+', ' ', s), int(n) + 1)


def now(stop):
    c = sorted(glob.glob(NOW % stop), key=os.path.getmtime)
    return cv2.imread(c[-1]) if c else None


def before(name):
    c = glob.glob(BEFORE % name)
    im = cv2.imread(c[0]) if c else None
    return im if im is None or im.shape[1] == 1920 else cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_CUBIC)


def save(im, path, q=87):
    cv2.imwrite(path, im, [cv2.IMWRITE_JPEG_QUALITY, q])


def label(im, text, x, y, back=(32, 32, 255), size=0.75):
    (w, h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, size, 2)
    x = min(max(x, 0), im.shape[1] - w - 10)
    y = max(y, h + 10)
    cv2.rectangle(im, (x, y - h - 10), (x + w + 10, y), back, -1)
    cv2.putText(im, text, (x + 5, y - 6), cv2.FONT_HERSHEY_SIMPLEX, size, (255, 255, 255), 2, cv2.LINE_AA)


def boxed(im, boxes):
    im = im.copy()
    for n, b in boxes:
        x, y, w, h = int(b[0] * 1920), int(b[1] * 1080), int(b[2] * 1920), int(b[3] * 1080)
        cv2.rectangle(im, (x, y), (x + w, y + h), (0, 0, 0), 5)
        cv2.rectangle(im, (x, y), (x + w, y + h), (32, 32, 255), 3)
        label(im, str(n), x - 1, y)
    return im


def closeup(a, b, box):
    """the box before and now side by side, 1290x360"""
    W, H = 640, 360
    x, y, w, h = box[0] * 1920, box[1] * 1080, box[2] * 1920, box[3] * 1080
    cw = min(max(w * 1.5, h * 1.5 * W / H, 320), 1700)
    ch = cw * H / W
    x0, y0 = min(max(x + w / 2 - cw / 2, 0), 1920 - cw), min(max(y + h / 2 - ch / 2, 0), 1080 - ch)
    out = np.full((H, 2 * W + 10, 3), 255, np.uint8)
    for k, (im, t) in enumerate(((a, 'Before'), (b, 'Now'))):
        c = im[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
        s = W / cw
        c = cv2.resize(c, (W, H), interpolation=cv2.INTER_NEAREST if s >= 2 else cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
        cv2.rectangle(c, (int((x - x0) * s), int((y - y0) * s)), (int((x + w - x0) * s), int((y + h - y0) * s)), (32, 32, 255), 1)
        label(c, t, 0, 28, (30, 30, 30), 0.6)
        out[:, k * (W + 10):k * (W + 10) + W] = c
    return out


def tools(*files):
    return '<div class="tools">%s</div>' % ''.join(
        '<button type="button" class="mkbtn" data-file="%s">%s</button>' % (f, t) for f, t in files)


def slider(b, a):
    return ('<div class="cmpwrap"><div class="cmp"><img loading="lazy" src="fix/%s" alt="Before"><div class="mkov l" data-file="%s"></div>'
            '<img loading="lazy" class="after" src="fix/%s" alt="Now"><div class="mkov r" data-file="%s"></div><div class="sbar"></div>'
            '<span class="tag l">Before</span><span class="tag r">Now</span></div>'
            '<input type="range" min="0" max="100" value="50" aria-label="Slide between before and now">%s'
            '<p class="links"><a href="fix/%s" target="_blank">Before, full size</a><a href="fix/%s" target="_blank">Now, full size</a></p></div>'
            % (b, b, a, a, tools((a, 'Draw red boxes on Now'), (b, 'Draw red boxes on Before')), b, a))


def one(f, cap):
    return ('<figure class="one"><figcaption>%s</figcaption><div class="mkw"><img loading="lazy" src="fix/%s" alt="%s">'
            '<div class="mkov" data-file="%s"></div></div>%s<p class="links"><a href="fix/%s" target="_blank">Full size</a></p></figure>'
            % (E(cap), f, E(cap), f, tools((f, 'Draw red boxes')), f))


def note(i):
    return ('<fieldset><legend>Anything still wrong here?</legend><textarea id="t_%s" data-n="%s" placeholder="Write what to change, or draw '
            'red boxes on a picture. Leave empty when it is good."></textarea><small class="state" data-n="%s"></small></fieldset>' % (i, i, i))


def question(q, D):
    pics = ''
    for k, p in enumerate(q.get('pics', [])):
        im = cv2.imread(p['file'])
        if im is None:
            sys.exit('no picture ' + p['file'])
        if p.get('crop'):
            x0, y0, x1, y1 = p['crop']
            im = im[y0:y1, x0:x1]
        f = '%s_%d.jpg' % (q['id'], k + 1)
        save(im, D + '/fix/' + f, 90)
        pics += one(f, p['cap'])
    opts = ''.join('<label class="opt"><input type="radio" id="o_%s_%d" name="%s" value="%s"> <span><b>%s</b>%s</span></label>'
                   % (q['id'], k, q['id'], E(v), E(v), ' - ' + E(t) if t else '') for k, (v, t) in enumerate(q['options']))
    return ('<article class="q" id="%s"><h3>%s</h3><div class="pics">%s</div><fieldset><legend>Your answer</legend><p class="qtext">%s</p>%s'
            '<textarea id="t_%s" data-q="%s" placeholder="Anything to add, or your answer in your own words"></textarea>'
            '<small class="state" data-q="%s"></small></fieldset></article>'
            % (q['id'], E(q['title']), pics, E(q['text']), opts, q['id'], q['id'], q['id']))


def place(stop, keys, D):
    """every mark of one picture"""
    tag, part = stop, ITEMS[keys[0]]['part']
    marks, ans = ANS[part].get('marks', {}), ANS[part].get('answers', {})
    P = part.replace('part', 'P')
    boxes, rows, n = [], [], 0
    src = None
    for k in keys:
        words = ans.get(k) or ANS[part].get('notes', {}).get('n_' + k) or ''    # (a note's key: n_ITEM)
        words = words if isinstance(words, str) else words.get('note') or words.get('choice') or ''
        st = STATE.get('%s.%s' % (P, k))
        if st:
            rows.append((None, words, st['n'], None))
        for suf in ('_a.jpg', '_b.jpg'):
            m = marks.get(k + suf, [])
            if m and src is None:
                src = before(k + suf)
            for j, b in enumerate(m):
                s2 = STATE.get('%s.%s#%d' % (P, k, j + 1))
                if s2 is None:
                    continue
                n += 1
                boxes.append((n, b))
                rows.append((n, b[4], s2['n'], b))
    if src is None:
        for suf in ('_a.jpg', '_b.jpg'):
            for k in keys:
                im = before(k + suf)
                if src is None and im is not None and im.mean() > 6:
                    src = im
    after = now(stop)
    if src is None or after is None:
        sys.exit('picture missing: %s %s' % (stop, keys))
    save(boxed(src, boxes), D + '/fix/%s_before.jpg' % tag)
    save(after, D + '/fix/%s_now.jpg' % tag)
    li = ''
    for num, words, done, b in rows:
        cu = ''
        if b is not None:
            f = '%s_box%d.jpg' % (tag, num)
            save(closeup(src, after, b), D + '/fix/' + f, 88)
            cu = '<img loading="lazy" class="cu" src="fix/%s" alt="Box %d before and now">' % (f, num)
        li += ('<li>%s<div><p class="you">%s</p><p class="done"><b>Done:</b> %s</p>%s</div></li>'
               % ('<b class="num">%d</b>' % num if num else '<b class="num all">all</b>',
                  'You wrote: &ldquo;%s&rdquo;' % E(words) if words else 'Your box, without words' if num else 'No words from you', E(done[:1].upper() + done[1:]), cu))
    extra = ''.join('<p class="mehr">%s</p>' % E(t) for t in MORE.get('notes', {}).get(stop, []))
    return ('<article class="item" id="%s"><h3>%s</h3>%s<ol class="boxes">%s</ol>%s%s</article>'
            % (tag, E(nice(stop)), slider('%s_before.jpg' % tag, '%s_now.jpg' % tag), li, extra, note('n_' + tag)), n)


def changed(c, D):
    """a place that changed though he had not marked it"""
    tag = 'x_' + c['id']
    if c.get('pics'):
        body = '<div class="pics">'
        for k, p in enumerate(c['pics']):
            im = cv2.imread(p['file'])
            if im is None:
                sys.exit('no picture ' + p['file'])
            if p.get('crop'):
                x0, y0, x1, y1 = p['crop']
                im = im[y0:y1, x0:x1]
            f = '%s_%d.jpg' % (tag, k + 1)
            save(im, D + '/fix/' + f, 90)
            body += one(f, p['cap'])
        body += '</div>'
    else:
        a = cv2.imread(c['before'])
        b = cv2.imread(c['after']) if c.get('after') else now(c['stop'])
        if a is None or b is None:
            sys.exit('picture missing: %s' % c['id'])
        if a.shape[1] != 1920:
            a = cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_CUBIC)
        save(a, D + '/fix/%s_before.jpg' % tag)
        save(b, D + '/fix/%s_now.jpg' % tag)
        body = slider('%s_before.jpg' % tag, '%s_now.jpg' % tag)
    return '<article class="item" id="%s"><h3>%s</h3><p>%s</p>%s%s</article>' % (tag, E(c['title']), E(c['text']), body, note('n_' + tag))


CSS = '''
.cmpwrap{margin:8px 0}.cmp img{aspect-ratio:16/9}
.item{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:0 0 24px}
.boxes{list-style:none;margin:10px 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,620px),1fr));gap:14px}
.boxes li{display:flex;gap:10px;align-items:flex-start;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:10px}
.boxes li>div{flex:1}.boxes p{margin:0 0 4px}.num{flex:none;background:#ff2020;color:#fff;border-radius:4px;min-width:28px;text-align:center;padding:1px 6px}
.num.all{background:#55665e}.you{color:var(--mute)}.cu{display:block;width:100%;height:auto;border-radius:6px;margin-top:6px}
.mehr{background:var(--q);border-radius:8px;padding:8px 12px}.qtext{font-weight:600;margin:.2em 0 .4em}
.one{margin:0;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:10px}.one figcaption{font-weight:700;margin:0 0 6px}
.opt span{flex:1}
'''

tpl = open(HERE + '/review_page/template.html').read()
head, tail = tpl[:tpl.index('<header>')], tpl[tpl.index('<div id="mk"'):]
head = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>\n?', '', head).replace('</style>', CSS + '</style>', 1)

order = collections.OrderedDict()
for k, it in ITEMS.items():
    if any(q.split('.', 1)[1].split('#')[0] == k for q in STATE):
        order.setdefault((it['part'], STOPS[k][0]), []).append(k)

total = 0
for key, title, old in PARTS:
    if ONLY and key not in ONLY:
        continue
    D = OUT + '/' + key
    os.makedirs(D + '/fix', exist_ok=True)
    n = [p[0] for p in PARTS].index(key) + 1
    name = 'Project QA - Change 14 - Part %d - %s' % (n, title)
    qs = [q for q in MORE['questions'] if q['part'] == key]
    places = [(stop, ks) for (p, stop), ks in order.items() if p in old]
    extra = [c for c in MORE['changed'] if c['part'] == key]
    body, marks = [], 0
    for stop, ks in places:
        t, m = place(stop, ks, D)
        body.append(t)
        marks += m
    total += marks
    intro = MORE['intro'].get(key) or MORE['intro']['all'] % (len(places), )
    links = []
    if qs:
        links.append('<a href="#questions">Questions (%d)</a>' % len(qs))
    if places:
        links.append('<a href="#marks">Your marks (%d pictures)</a>' % len(places))
    if extra:
        links.append('<a href="#changed">Also changed (%d)</a>' % len(extra))
    page = ['<header><h1>%s</h1><p>%s</p></header><nav>%s</nav>' % (E(name), intro, ''.join(links))]
    if qs:
        page.append('<div class="band qband" id="questions"><div class="in"><h2>Questions (%d)</h2>%s</div></div>'
                    % (len(qs), ''.join(question(q, D) for q in qs)))
    if places:
        page.append('<div class="band" id="marks"><div class="in"><h2>Your marks (%d pictures)</h2>%s</div></div>' % (len(places), ''.join(body)))
    if extra:
        page.append('<div class="band" id="changed"><div class="in"><h2>Also changed (%d)</h2><p>%s</p>%s</div></div>'
                    % (len(extra), MORE['changed_intro'], ''.join(changed(c, D) for c in extra)))
    page.append('<footer>%s. Answers, notes and red boxes save with the page.</footer>' % E(name))
    out = head + ''.join(page) + tail
    out = re.sub(r'<title>[^<]*</title>', '<title>%s</title>\n<meta name="claude:search" content="%s">' % (
        E(name), E('Review page of the game Wally\'s Journey: before and after pictures of %s with a slider, what was fixed for each marked '
                   'box, questions to answer, and red boxes to draw on any picture. Notes and boxes save with the page.' % title)), out, count=1)
    out = out.replace("const KEY='prism8-v1'", "const KEY='qa14-%s-v1'" % key).replace("const MKKEY='prism8-marks-v1'", "const MKKEY='qa14-%s-marks-v1'" % key)
    assert "qa14-%s-marks-v1" % key in out and "qa14-%s-v1" % key in out
    open(D + '/index.html', 'w').write(out)
    files = os.listdir(D + '/fix')
    print(key, 'questions', len(qs), 'pictures', len(places), 'boxes', marks, 'also', len(extra), 'files', len(files),
          sum(os.path.getsize(D + '/fix/' + x) for x in files) // 1000000, 'MB')
print('boxes', total)
