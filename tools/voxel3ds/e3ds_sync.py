#!/usr/bin/env python3
"""Keep the game's 3D models up to date with Emerald 3DS (github.com/ZallaxDev/emerald-3ds, branch dev).

Brennan 2026-12-13 14:57: "we need to put in something that keeps a checkup on whenever Emerald 3DS makes updates and
those updates gets pushed to our game anytime they do update it, further going".

What one run does (a scheduled task runs it every day; it can be run by hand the same way):
  1. Fetches Emerald 3DS's dev branch. If its head is the one last synced (e3ds_sync.json "synced"), it stops:
     exit 10, nothing to do.
  2. Checks the new head out beside this repo (a worktree), this repo's data/graphics/include/src/tools linked in,
     and applies our changes to their generator (wj_dev_2026-12-13.patch - the layout reader fixes, the Devon
     statue, the clean ship). If the patch no longer applies, it stops: exit 2 (their code moved under ours; the
     patch must be ported by hand).
  3. Generates a whole buildings.bin from our maps with every check on (each model against its drawing: exact,
     texel density). If a model fails, it stops: exit 3, nothing changes.
  4. Fingerprints every layout's models in that file and compares with the last sync's fingerprints. Each layout
     that changed is spliced whole into pc_data/voxel/buildings.bin (splice_buildings.py --layout), then the
     hand steps that layout needs are done again (POST). A layout we edited by hand in ways a splice would undo
     (PROTECTED) is not spliced: it is listed for a look instead.
  4b. Brennan 2026-12-14 09:25 ("If the Emerald 3DS changes a model I want to see ours and I want to see theirs so
     I can choose which looks better ... I want to look at their models and consider using them"): by default no
     changed layout goes into the game by itself any more. Each one is OFFERED: its picture from their new
     generator (theirs) and from the generator as last synced, with our patch (ours), side by side in DIR
     (--previews: LID_ours.png / LID_theirs.png), and recorded in e3ds_sync.json "offered" until he chooses.
     Then: e3ds_sync.py --apply LID[,LID...] (his "use theirs": regenerates at the offered head, splices those
     layouts, redoes their POST steps) or --keep-ours LID[,LID...] (his "keep ours": the offer is dropped). A
     layout offered once is not offered again until it changes again upstream. --auto: the old way (splice every
     changed layout that is not PROTECTED at once).
  5. Writes the new head, fingerprints and patch to e3ds_sync.json / wj_dev patch, logs the run in
     docs/qa/E3DS_SYNC_LOG.md, and prints what changed. With --commit it commits and pushes to the current branch.
     With --previews DIR it also renders each changed model from five angles (the generator's own preview) into DIR.

usage: e3ds_sync.py [--work DIR] [--commit] [--previews DIR] [--force] [--auto]
       e3ds_sync.py --apply LID[,LID...] [--commit]      (his pick: theirs)
       e3ds_sync.py --keep-ours LID[,LID...] [--commit]  (his pick: ours)
  --work: where Emerald 3DS is cloned and built (default ~/e3ds-sync); --force: run even when the head is unchanged.
Exit codes: 0 synced (something changed or not), 10 already up to date, 2 patch failed, 3 a model failed its check.
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
STATE = os.path.join(HERE, 'e3ds_sync.json')
PATCH = os.path.join(HERE, 'wj_dev_2026-12-13.patch')
LOG = os.path.join(REPO, 'docs', 'qa', 'E3DS_SYNC_LOG.md')
BUILDINGS = os.path.join(REPO, 'pc_data', 'voxel', 'buildings.bin')
UPSTREAM = 'https://github.com/ZallaxDev/emerald-3ds.git'
BRANCH = 'dev'
LINKS = ('data', 'graphics', 'include', 'src', 'tools')

sys.path.insert(0, HERE)
import splice_buildings as sb  # noqa: E402

# Layouts whose models we changed by hand in ways a whole-layout splice would undo (README.md has each one):
PROTECTED = {
    2: "Slateport: harbour curbs raised 3x (raise_models.py)",
    27: "Route 110: the shared curb models raised 3x; Trainer Hill door",
    39: "Route 123: the shared curb models raised 3x",
    35: "Route 119: Weather Institute spliced from an older donor",
    37: "Route 121: railing corner",
    91: "Game Corner prize machines",
    108: "Tate & Liza's gym: 4 hand-added decks",
    392: "Route 111 (no Mirage Tower): Trainer Hill door; fence corner patch cleared (clear_patch_bark.py)",
    414: "Trainer Hill lobby",
    345: "Battle Frontier East: own curbs (frontier_curb_east_own) set to 5 px (lower_frontier_curbs.py)",
    265: "Battle Frontier West: curbs set to 5 px (lower_frontier_curbs.py)",
}
# Hand steps redone after a layout is spliced: (script, args with OUT for the file)
POST = {
    4: [('scale_model_height.py', ['OUT', '4', '27', '38', '1.8'])],   # Rustboro's fountain, 2026-12-03
}


def sh(cmd, cwd=None, check=True, quiet=False):
    print('$', ' '.join(cmd), flush=True)
    r = subprocess.run(cmd, cwd=cwd, text=True,
                       stdout=subprocess.PIPE if quiet else None, stderr=subprocess.STDOUT if quiet else None)
    if check and r.returncode != 0:
        raise SystemExit('failed (%d): %s' % (r.returncode, ' '.join(cmd)))
    return r


def git_out(args, cwd):
    return subprocess.check_output(['git'] + args, cwd=cwd, text=True).strip()


def fingerprints(path):
    """{layout id: sha1 of its models (vertices, heights, footprints) and its page's texels}"""
    f = sb.parse(path)
    out = {}
    by = {}
    for p in f['places']:
        by.setdefault(sb.u16(p, 0), []).append(p)
    for lid, places in by.items():
        h = hashlib.sha1()
        pages = set()
        for p in sorted(places, key=lambda q: (sb.u16(q, 4), sb.u16(q, 6))):
            pm = f['pms'][sb.u16(p, 2)]
            m = f['models'][sb.u16(pm, 0)]
            w, hh = m[0], m[1]
            first, count, hts = sb.u32(m, 4), sb.u32(m, 8) & 0x7FFFFFFF, sb.u32(m, 12)
            h.update(bytes(p[4:8]) + bytes(m[:4]) + bytes(pm[4:8]))
            for v in f['verts'][first:first + count]:
                h.update(v)
            h.update(bytes(f['heights'][hts:hts + w * hh]))
            pages.add(sb.u16(pm, 2))
        for pg in sorted(pages):
            h.update(f['texels'][pg])
        out[str(lid)] = h.hexdigest()
    return out


def log(lines):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    new = not os.path.exists(LOG)
    with open(LOG, 'a', encoding='utf-8') as fp:
        if new:
            fp.write('# Emerald 3DS sync log\n\nEach run of tools/voxel3ds/e3ds_sync.py (daily scheduled task).\n')
        fp.write('\n' + '\n'.join(lines) + '\n')


def prepare_tree(clone, tree, rev, patch_text):
    """A worktree of Emerald 3DS at REV with this repo's data linked in and our generator patch applied."""
    if os.path.isdir(tree):
        sh(['git', 'worktree', 'remove', '--force', tree], cwd=clone, check=False)
        shutil.rmtree(tree, ignore_errors=True)
    sh(['git', 'worktree', 'prune'], cwd=clone)
    sh(['git', 'worktree', 'add', '-q', '--detach', tree, rev], cwd=clone)
    for d in LINKS:
        p = os.path.join(tree, d)
        if os.path.lexists(p):
            shutil.move(p, p + '_upstream')
        os.symlink(os.path.join(REPO, d), p)
    pf = os.path.join(tree, '..', os.path.basename(tree) + '.patch')
    open(pf, 'w').write(patch_text)
    return sh(['git', 'apply', '--3way', pf], cwd=tree, check=False).returncode == 0


def tools_ready():
    """what the generator reads that git does not hold (a fresh checkout has none of it, and the generator takes a
    missing one for an empty drawing): gbagfx, every tileset's tiles.4bpp and palettes, the tile animations' 4bpp"""
    # (our Battle Frontier curbs' page is taller than the console's 512 rows; the PC's renderer takes 1024)
    os.environ.setdefault('WJ_PAGE_ROWS', '1024')
    gbagfx = os.path.join(REPO, 'tools', 'gbagfx', 'gbagfx')
    if not os.path.exists(gbagfx):
        sh(['make', '-C', os.path.join(REPO, 'tools', 'gbagfx')])
    for root, _, files in os.walk(os.path.join(REPO, 'data', 'tilesets')):
        for fn in files:
            src = os.path.join(root, fn)
            out = (src[:-4] + '.4bpp' if fn == 'tiles.png' else
                   src[:-4] + '.gbapal' if fn.endswith('.pal') and os.path.basename(root) == 'palettes' else None)
            if out and not os.path.exists(out):
                sh([gbagfx, src, out], quiet=True)
        if '/anim' not in root.replace(os.sep, '/'):
            continue
        for fn in files:
            if fn.endswith('.png'):
                png = os.path.join(root, fn)
                out = png[:-4] + '.4bpp'
                if not os.path.exists(out):
                    subprocess.run([gbagfx, png, out], check=False)


def town_picture(tree, layout_name, dest):
    """the generator's own picture of a whole layout, models and all (its --town view), copied to DEST"""
    port = os.path.join(tree, '3ds_port')
    r = subprocess.run([sys.executable, 'scripts/gen_voxel_buildings.py', '--town', layout_name], cwd=port,
                       text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    got = [l.split('town preview:', 1)[1].strip() for l in r.stdout.splitlines() if 'town preview:' in l]
    if got:
        shutil.copy(os.path.join(port, got[0]) if not os.path.isabs(got[0]) else got[0], dest)
        return True
    return False


def splice_into_game(donor, lids, work):
    """splice LIDS from DONOR into the game's buildings.bin, each layout's POST steps after it; the ones done"""
    tmp = os.path.join(work, 'buildings_work.bin')
    shutil.copy(BUILDINGS, tmp)
    done = []
    for lid in lids:
        out = tmp + '.next'
        r = sh([sys.executable, os.path.join(HERE, 'splice_buildings.py'), '--layout', tmp, donor, out, str(lid)],
               check=False)
        if r.returncode != 0:
            continue
        for script, args in POST.get(lid, []):
            sh([sys.executable, os.path.join(HERE, script)] + [out if x == 'OUT' else x for x in args])
        shutil.move(out, tmp)
        done.append(lid)
    if done:
        shutil.copy(tmp, BUILDINGS)
    return done


def layout_names():
    return {i + 1: e.get('id') for i, e in enumerate(json.load(open(os.path.join(
        REPO, 'data', 'layouts', 'layouts.json')))['layouts'])}


def commit(files, msg, a):
    if a.commit:
        sh(['git', 'add'] + files, cwd=REPO)
        sh(['git', 'commit', '-q', '-m', msg + '\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'],
           cwd=REPO, check=False)
        sh(['git', 'push', '-q', 'origin', 'HEAD'], cwd=REPO, check=False)


def choose(a, state):
    """--apply / --keep-ours: Brennan's pick for offered layouts"""
    offered = state.setdefault('offered', {})
    names = layout_names()
    lids = [int(x) for x in (a.apply or a.keep_ours).split(',') if x.strip()]
    missing = [l for l in lids if str(l) not in offered]
    if missing:
        print('not offered (nothing to choose):', missing)
    lids = [l for l in lids if str(l) in offered]
    if not lids:
        return 1
    today = datetime.date.today()
    if a.keep_ours:
        for l in lids:
            state['fingerprints'][str(l)] = offered.pop(str(l))['fingerprint']
        json.dump(state, open(STATE, 'w'), indent=1, sort_keys=True)
        lines = ['## %s - Brennan kept ours: %s' % (today, ', '.join('%d %s' % (l, names.get(l, '?')) for l in lids))]
        log(lines)
        commit([STATE, LOG], 'E3DS sync: kept our models for ' + ', '.join(names.get(l, str(l)) for l in lids), a)
        print('\n'.join(lines))
        return 0
    # theirs: regenerate at the offered head (each offer records its head and the patch it was made with)
    heads = {offered[str(l)]['head'] for l in lids}
    clone = os.path.join(a.work, 'emerald-3ds')
    os.makedirs(a.work, exist_ok=True)
    if not os.path.isdir(os.path.join(clone, '.git')):
        sh(['git', 'clone', '--filter=blob:none', '--no-checkout', UPSTREAM, clone])
    sh(['git', 'fetch', '-q', 'origin', BRANCH], cwd=clone)
    tools_ready()
    applied = []
    for head in sorted(heads):
        group = [l for l in lids if offered[str(l)]['head'] == head]
        tree = os.path.join(a.work, 'tree')
        if not prepare_tree(clone, tree, head, open(PATCH).read()):
            print('PATCH FAILED at', head, '- port the patch first')
            return 2
        donor = os.path.join(a.work, 'donor_%s.bin' % head[:10])
        r = sh([sys.executable, 'scripts/gen_voxel_buildings.py', '--verify', '--output', donor],
               cwd=os.path.join(tree, '3ds_port'), check=False)
        if r.returncode != 0:
            print('A MODEL FAILED ITS CHECK - nothing changed')
            return 3
        done = splice_into_game(donor, group, a.work)
        for l in done:
            state['fingerprints'][str(l)] = offered.pop(str(l))['fingerprint']
        applied += done
    json.dump(state, open(STATE, 'w'), indent=1, sort_keys=True)
    lines = ['## %s - Brennan picked theirs: %s' % (today, ', '.join('%d %s' % (l, names.get(l, '?'))
                                                                      for l in applied) or 'none spliced')]
    left = [l for l in lids if l not in applied]
    if left:
        lines.append('- could not splice (still offered): %s' % ', '.join(map(str, left)))
    log(lines)
    commit([STATE, LOG] + ([BUILDINGS] if applied else []),
           'E3DS sync: Emerald 3DS models taken for ' + ', '.join(names.get(l, str(l)) for l in applied), a)
    print('\n'.join(lines))
    return 0 if not left else 4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', default=os.path.expanduser('~/e3ds-sync'))
    ap.add_argument('--commit', action='store_true')
    ap.add_argument('--previews', default=None)
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--auto', action='store_true', help='splice changed layouts at once (the old way), no offer')
    ap.add_argument('--apply', default=None, help='LID[,LID...]: his pick "theirs" for offered layouts')
    ap.add_argument('--keep-ours', default=None, help='LID[,LID...]: his pick "ours" for offered layouts')
    ap.add_argument('--baseline', default=None,
                    help='only record DONOR.bin\'s fingerprints and HEAD as synced (first set-up)')
    ap.add_argument('--head', default=None)
    a = ap.parse_args()
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if a.baseline:
        state.update(upstream=UPSTREAM, branch=BRANCH, synced=a.head, fingerprints=fingerprints(a.baseline),
                     when=datetime.date.today().isoformat())
        json.dump(state, open(STATE, 'w'), indent=1, sort_keys=True)
        print('baseline recorded:', a.head, len(state['fingerprints']), 'layouts')
        return 0
    if a.apply or a.keep_ours:
        return choose(a, state)

    work = a.work
    clone = os.path.join(work, 'emerald-3ds')
    os.makedirs(work, exist_ok=True)
    if not os.path.isdir(os.path.join(clone, '.git')):
        sh(['git', 'clone', '--filter=blob:none', '--no-checkout', UPSTREAM, clone])
    sh(['git', 'fetch', '-q', 'origin', BRANCH], cwd=clone)
    head = git_out(['rev-parse', 'FETCH_HEAD'], clone)
    old = state.get('synced')
    print('Emerald 3DS %s: %s (last synced %s)' % (BRANCH, head, old))
    if head == old and not a.force:
        print('up to date')
        return 10
    news = git_out(['log', '--format=%h %ad %s', '--date=short', '%s..%s' % (old, head)], clone) if old else ''
    gen_news = git_out(['log', '--format=%h %s', '%s..%s' % (old, head), '--', '3ds_port/scripts'], clone) if old else ''

    # 2. the worktree with our maps and our generator changes
    tree = os.path.join(work, 'tree')
    old_patch = open(PATCH).read()
    if not prepare_tree(clone, tree, head, old_patch):
        log(['## %s - %s..%s: STOPPED, our generator patch no longer applies' % (datetime.date.today(), old, head),
             'Their new commits:', '```', news, '```'])
        print('PATCH FAILED: port tools/voxel3ds/wj_dev_2026-12-13.patch to the new code by hand')
        return 2

    # 3. the whole file from our maps, every model checked
    tools_ready()
    donor = os.path.join(work, 'donor.bin')
    port = os.path.join(tree, '3ds_port')
    # (every model is checked; the checks' diagnostics go to 3ds_port/build/buildings)
    r = sh([sys.executable, 'scripts/gen_voxel_buildings.py', '--verify', '--output', donor], cwd=port, check=False)
    if r.returncode != 0:
        log(['## %s - %s..%s: STOPPED, a model failed its check against its drawing' % (datetime.date.today(), old,
                                                                                         head),
             'Nothing was changed. The generator\'s report is in the run\'s output.'])
        print('A MODEL FAILED ITS CHECK - nothing changed')
        return 3

    # 4. what changed, layout by layout
    now = fingerprints(donor)
    before = state.get('fingerprints', {})
    offered = state.setdefault('offered', {})
    # (a layout already offered with these very models is not offered again)
    changed = sorted(int(k) for k, v in now.items()
                     if before.get(k) != v and offered.get(k, {}).get('fingerprint') != v)
    gone = sorted(int(k) for k in before if k not in now)
    names = layout_names()
    spliced, held, offer = [], [], []
    if a.auto:
        spliced = splice_into_game(donor, [l for l in changed if l not in PROTECTED], work)
        held = [l for l in changed if l not in spliced]
    else:
        offer = changed
        for l in offer:
            offered[str(l)] = {'head': head, 'fingerprint': now[str(l)], 'when': datetime.date.today().isoformat(),
                               'hand_edited': PROTECTED.get(l)}
    if a.previews and (spliced or offer):
        os.makedirs(a.previews, exist_ok=True)
        show = (spliced or offer)[:8]
        for lid in show:
            town_picture(tree, names[lid], os.path.join(a.previews, '%d_theirs.png' % lid))
        if offer and old:
            # ours: the generator as last synced, with our patch as it was
            otree = os.path.join(work, 'tree_ours')
            if prepare_tree(clone, otree, old, old_patch):
                for lid in show:
                    town_picture(otree, names[lid], os.path.join(a.previews, '%d_ours.png' % lid))

    # 5. record
    keep = set(held) | set(offer)
    state.update(upstream=UPSTREAM, branch=BRANCH, synced=head, when=datetime.date.today().isoformat(),
                 fingerprints={k: (now[k] if int(k) not in keep else before.get(k, now[k])) for k in now})
    json.dump(state, open(STATE, 'w'), indent=1, sort_keys=True)
    # our changes as they now stand on their code (git apply --3way stages them: against HEAD)
    fresh = subprocess.run(['git', 'diff', 'HEAD', '--', '3ds_port/scripts'], cwd=tree, text=True,
                           stdout=subprocess.PIPE).stdout
    if fresh.strip():
        open(PATCH, 'w').write(fresh)
    def nm(ls, why=None):
        return ', '.join('%d %s%s' % (l, names.get(l, '?'), (' (%s)' % why(l)) if why and why(l) else '')
                         for l in ls) or 'none'
    lines = ['## %s - Emerald 3DS %s..%s' % (datetime.date.today(), (old or '')[:10], head[:10]),
             '- their commits: %d (%d touch the 3D generator)' % (len(news.splitlines()), len(gen_news.splitlines()))]
    if a.auto:
        lines += ['- models updated in the game: %s' % nm(spliced),
                  '- changed upstream but held for a look: %s' % nm(held, lambda l: PROTECTED.get(l, 'splice failed'))]
    else:
        lines += ['- changed upstream, offered to Brennan (ours | theirs; nothing in the game changed): %s'
                  % nm(offer, lambda l: ('we edited it by hand: ' + PROTECTED[l]) if l in PROTECTED else '')]
    if gone:
        lines.append('- layouts with no models upstream any more (left as they are): %s' % ', '.join(map(str, gone)))
    if gen_news:
        lines += ['', '```', gen_news, '```']
    log(lines)
    print('\n'.join(lines))
    commit([STATE, PATCH, LOG] + ([BUILDINGS] if spliced else []),
           'E3DS sync: Emerald 3DS %s..%s - %s' % ((old or '')[:10], head[:10],
                                                   ('models updated: ' + nm(spliced)) if spliced else
                                                   ('offered: ' + nm(offer)) if offer else 'no model changes'), a)
    return 0


if __name__ == '__main__':
    sys.exit(main())
