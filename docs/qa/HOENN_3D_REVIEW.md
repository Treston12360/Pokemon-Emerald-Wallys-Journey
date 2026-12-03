# Hoenn 3D review - standing owner instruction (start here for Project QA)

**Brennan, 2026-12-02 22:49:** "i have also updated the Hoenn 3D review, annotate this within Project QA, then
whenever i tell you to work on Project QA you will overlook the Hoenn 3D Review and make those changes, with
before/after just like you provided in the reviews."

What this means for every Project QA session:

1. First step when Brennan says to work on Project QA: go over the **Hoenn 3D review** page and make the changes
   he marked there.
   - Page: "Hoenn 3D review", artifact slug `422c532e-d6c6-4baa-96ec-fb8f1485c36f`
     (https://claude.ai/artifact/9AwPsfwvsiakDJLqWPV9qG). Local copy: `/home/claude/qa/review/index.html`.
   - The page has one picture per outdoor map and cave (180 maps, v0.12.11 build, 1920x1080). He marks a map as a
     problem and writes a note on it.
   - **His marks and notes are saved in his own browser** (the page's local storage, key `hoenn-review`), not on
     the page, so Claude cannot read them directly. The page's "Copy my notes" button copies them as text
     ("#N Map name [problem]: note"). Ask him to press it and paste the text in chat, then save that text in
     `docs/qa/reports/` before starting. Also read the page's comments (read_comments), in case he used those.
2. Every change gets full-size before/after pictures plus close-ups, in a review page he can comment on
   (questions at the top, before/after sliders), the same way as the Prism reviews. 3D pictures at the game's own
   widest zoom; gap tests at 1920x1080 and 2560x1440.
3. Usual rules: ask when unsure (never guess); small commits on `qa`; claim shared files in `docs/WORK_CLAIMS.md`.
