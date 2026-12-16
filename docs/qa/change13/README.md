# Project QA - Change 13 (Brennan's Change 12 red boxes)

- status.json: every Change 12 box (517): stop, idx, box (fractions of 1920x1080), his note, status fixed/question/open.
- items.jsonl: review items (title, before/after pictures on the QA machine, question text, boxes).
- open_notes.json: plain-words "where it stands" for each box still open.
- PROGRESS.md: the working log (what was tried, commits, what failed and why).
- tools/qa/c13_build_review.py builds the review pages ("Project QA - Change 13 - Part N") from these: questions
  first (answer under each picture), then fixed boxes (before = Change 12 with his box, after = final reshoot at the
  game's widest zoom, Black-White on, 1920x1080), then the boxes still being fixed. Paths in it are the QA machine's
  (/home/claude/qa/...); pictures are not in the repo.
- 2026-12-16 ~09:20 UTC: 345 fixed, 121 questions, 51 open.
