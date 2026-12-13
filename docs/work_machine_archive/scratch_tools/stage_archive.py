#!/usr/bin/env python3
"""Stage everything that only exists on this work machine into OUT (hard links, no extra disk).
Skips files whose exact content is already in GitHub (blob ids of the given refs), exe/dll/bin/sav,
logs, git folders, and any single file over 45 MB. Writes MANIFEST lines to stdout."""
import hashlib, os, subprocess, sys

REPO = '/home/claude/pokemon-emerald-wallys-journey'
OUT = sys.argv[1]
H = '/home/claude'
Q = H + '/qa'

PIC = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.mp4', '.webm'}
TXT = {'.py', '.sh', '.json', '.jsonl', '.md', '.txt', '.html', '.css', '.js', '.csv', '.cfg', '.patch', '.diff'}
SKIP_EXT = {'.exe', '.dll', '.bin', '.sav', '.log', '.so', '.o', '.pyc', '.zip', '.rar', '.7z', '.dmp', '.gba'}
MAXB = 45 * 1024 * 1024

known = set()
for ref in ('origin/prism', 'origin/qa', 'origin/master'):
    out = subprocess.run(['git', '-C', REPO, 'ls-tree', '-r', ref], capture_output=True, text=True).stdout
    for line in out.splitlines():
        known.add(line.split()[2])


def blob_id(p):
    h = hashlib.sha1()
    h.update(b'blob %d\0' % os.path.getsize(p))
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


stats = {}


def add(src, dst, exts=None, top=None):
    """src file or folder -> OUT/dst. exts: allowed extensions (None = pictures+text+anything not skipped)"""
    items = []
    if os.path.isfile(src):
        items = [(src, dst)]
    else:
        for root, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__', 'wpfx', 'drive_c')]
            for f in files:
                p = os.path.join(root, f)
                items.append((p, os.path.join(dst, os.path.relpath(p, src))))
    for p, d in items:
        if os.path.islink(p) or not os.path.isfile(p):
            continue
        e = os.path.splitext(p)[1].lower()
        if e in SKIP_EXT or (exts is not None and e not in exts):
            continue
        sz = os.path.getsize(p)
        k = top or dst.split('/')[0]
        if sz > MAXB:
            stats.setdefault(k, [0, 0, 0, 0])[3] += 1
            print('TOO_BIG', p, sz, file=sys.stderr)
            continue
        if blob_id(p) in known:
            stats.setdefault(k, [0, 0, 0, 0])[2] += 1
            continue
        t = os.path.join(OUT, d)
        os.makedirs(os.path.dirname(t), exist_ok=True)
        if not os.path.exists(t):
            os.link(p, t)
        s = stats.setdefault(k, [0, 0, 0, 0])
        s[0] += 1
        s[1] += sz


# 1. Review pages (built pages + every picture shown in them)
for d in ('hpage', 'hpage2', 'hpage3', 'hpage4', 'b1page', 'b2page', 'b3page', 'b4page'):
    add(f'{Q}/hfix/{d}', f'qa_review_pages/{d}')
for d in ('review', 'qa_review1', 'qa_review2'):
    add(f'{Q}/{d}', f'qa_review_pages/{d}')
for n in range(2, 9):
    add(f'{Q}/prism/day{n}', f'prism_review_pages/day{n}')

# 2. Pictures and videos sent in chat / shown for picks
for d in sorted(os.listdir(Q)):
    if d.startswith(('send_', 'fix_')) or d in ('fixA_pics', 'fixB_pics', 'sheets', 'spots', 'angsheets', 'pyre_found',
                                                  'r122opts', 'morning'):
        add(f'{Q}/{d}', f'qa_sent_pictures/{d}', PIC | TXT)
for d in ('morning', 'picks', 'picks2', 'menus6_keep', 'pokeapi_found', 'outfitcase_after', 'oink_before', 'oink_after',
          'pichu_old', 'pichu_new', 'minior_old', 'minior_new', 'galardarm_old', 'galardarm_new', 'lf_copycat',
          'lf_day4_before', 'lf_day5_before', 'lf_nocool', 'moves', 'ow_full'):
    add(f'{Q}/prism/{d}', f'prism_sent_pictures/{d}', PIC | TXT)

# 3. Scripts, shot plans, specs and notes (text only) from the whole test area
add(Q, 'qa_scripts_and_notes', TXT)

# 4. Brennan's uploads and the source packs / reference sheets
add(f'{H}/prism_in', 'brennan_uploads')
add(f'{H}/prism_src', 'prism_source_packs')
add(f'{H}/refs', 'reference_sheets')
add(f'{H}/dl/lucasdawn', 'downloads/lucasdawn')
add(f'{H}/dl/dppt6', 'downloads/dppt6_graphics', PIC | TXT)
add(f'{H}/dl/ebdx', 'downloads/ebdx_graphics', PIC | {'.txt', '.md'})
add(f'{H}/dl/gen9/Graphics', 'downloads/gen9_pack_graphics', PIC)
add(f'{H}/sprites_dl/largepnut', 'downloads/largepnut')
add(f'{H}/prism_build', 'prism_build_outputs')

# 5. Small tools
add(f'{H}/scratch_tools', 'scratch_tools', TXT)
add(f'{H}/cries_work', 'cries_work', TXT)

for k, (n, b, dup, big) in sorted(stats.items()):
    print(f'{k}\t{n}\t{b/1e6:.1f}MB\talready_in_github={dup}\ttoo_big={big}')
