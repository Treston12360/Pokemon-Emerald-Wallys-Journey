#!/usr/bin/env python3
"""usage: publish_report.py REPORT_DIR DOCS_DIR [--images-from-summary-only]

Project QA: copies a report made by report.py into the repo (DOCS_DIR, e.g. docs/qa/reports/hoenn_1080). The full
set of close-ups is too big for git (tens of MB), so only the close-ups shown on the summary page are copied; on the
per-map pages a picture that was not copied becomes its file name in brackets (the full set stays on the test
machine next to the results)."""
import os
import re
import shutil
import sys

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(dst, 'img'), exist_ok=True)
os.makedirs(os.path.join(dst, 'maps'), exist_ok=True)
summary = open(os.path.join(src, 'README.md')).read()
keep = set(re.findall(r'\]\((img/[^)]+)\)', summary))
for rel in keep:
    if os.path.exists(os.path.join(src, rel)):
        shutil.copy2(os.path.join(src, rel), os.path.join(dst, rel))
open(os.path.join(dst, 'README.md'), 'w').write(summary)


def fix(m):
    rel = m.group(2).replace('../', '')
    return m.group(0) if rel in keep else '(close-up on the test machine: `%s`)' % os.path.basename(rel)


for f in os.listdir(os.path.join(src, 'maps')):
    text = open(os.path.join(src, 'maps', f)).read()
    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', fix, text)
    open(os.path.join(dst, 'maps', f), 'w').write(text)
print('published: %d map pages, %d close-ups' % (len(os.listdir(os.path.join(dst, 'maps'))), len(keep)))
