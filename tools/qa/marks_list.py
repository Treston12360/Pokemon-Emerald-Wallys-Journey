#!/usr/bin/env python3
"""Every mark, note and answer of a review (answers.json) as one numbered list with its state (STATUS.md).

usage: marks_list.py DIR            (DIR/answers.json + DIR/state.json -> DIR/STATUS.md, and the count)
       marks_list.py DIR open       (print what is still open)

answers.json: {part: {answers: {item: words}, marks: {picture: [[x, y, w, h, words], ...]}, notes: {item: words}}}, the
box as fractions of the 1920x1080 picture. state.json: {id: {"s": "done"|"ask"|"open", "n": "what was done / why"}};
ids are PART.item, PART.item#N for its Nth box. Words that only approve ("looks good", "better", "fixed", ...) are not
listed. (Brennan 2026-12-29: his answers to the ten Change 13 pages.)
"""
import json, os, re, sys

FINE = re.compile(r"^(looks? (good|fine|better)|better|fixed|fine|good|it looks fine|this is fine|this is fine, keep same|they are fine|"
                  r"height is good|kept flat|keep the same|trees fixed|edge looks good|black boxes fixed|rocks are better|"
                  r"models look better|chairs look better|corner looks fine|much better|fixed this (part|spot)|"
                  r"all this is better|the after picture looks fine keep it that way)\.?$", re.I)


def items(a):
    for part in a:
        n = part.replace('part', 'P')
        for k, w in a[part].get('answers', {}).items():
            yield '%s.%s' % (n, k), 'answer', None, w
        for f, boxes in a[part].get('marks', {}).items():
            k = re.sub(r'\.jpg$', '', f)
            side = {'_a': 'after', '_b': 'before'}.get(k[-2:], '')
            k = k[:-2] if side else k
            for i, b in enumerate(boxes, 1):
                yield '%s.%s#%d' % (n, k, i), 'box (%s)' % side, b[:4], b[4]
        for k, w in a[part].get('notes', {}).items():
            yield '%s.%s' % (n, re.sub(r'^n_', '', k)), 'note', None, w


def main():
    d = sys.argv[1]
    a = json.load(open(os.path.join(d, 'answers.json')))
    sp = os.path.join(d, 'state.json')
    st = json.load(open(sp)) if os.path.exists(sp) else {}
    rows, fine = [], 0
    for i, kind, box, w in items(a):
        if kind != 'box (after)' and kind != 'box (before)' and (not w or FINE.match(w.strip())) and i not in st:
            fine += 1
            continue
        rows.append((i, kind, box, w, st.get(i, {'s': 'open', 'n': ''})))
    unknown = set(st) - {r[0] for r in rows}
    if unknown:
        print('state.json names nothing in answers.json:', sorted(unknown))
    n = {s: sum(r[4]['s'] == s for r in rows) for s in ('done', 'ask', 'open')}
    if len(sys.argv) > 2 and sys.argv[2] == 'open':
        for r in rows:
            if r[4]['s'] == 'open':
                print(r[0], '|', r[3].replace('\n', ' '), '|', r[4]['n'])
    print('%d to do: %d done, %d a question for him, %d open; %d only approve' % (len(rows), n['done'], n['ask'], n['open'], fine))
    with open(os.path.join(d, 'STATUS.md'), 'w') as f:
        f.write('# Brennan\'s marks on the ten Change 13 review pages, one by one\n\nMade by `tools/qa/marks_list.py`; his words are '
                'quoted as he wrote them. %d to do: **%d done, %d a question for him, %d open**. (%d more only say a fix is '
                'fine.)\n\n| id | his words | state | what was done |\n|---|---|---|---|\n' % (len(rows), n['done'], n['ask'], n['open'], fine))
        for i, kind, box, w, s in rows:
            f.write('| %s | %s | %s | %s |\n' % (i, (w or '(a box without words)').replace('\n', ' ').replace('|', '/'), s['s'], s['n'].replace('|', '/')))


main()
