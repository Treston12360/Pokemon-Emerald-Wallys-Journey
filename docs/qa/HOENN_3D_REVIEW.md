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
   - **Where his marks and notes are:** since 2026-12-03 the page saves them with the page itself (artifact
     database, collection `notes`, one document per map file name: `{flag, note}`) as well as in his browser. Read
     them with the artifact tools: `db_list(slug, "notes")`. The first time he opens the new version, notes that
     were only in his browser (local storage `hoenn-review`, from before 2026-12-03) are uploaded by the page
     itself; until then `notes` is empty and the page's "Copy my notes" button (text "#N Map name [problem]: note"
     for the chat) is the other way. Save what you read in `docs/qa/reports/` before starting. Also read the
     page's comments (read_comments), in case he used those.
2. Every change gets full-size before/after pictures plus close-ups, in a review page he can comment on
   (questions at the top, before/after sliders), the same way as the Prism reviews. 3D pictures at the game's own
   widest zoom; gap tests at 1920x1080 and 2560x1440.
3. Usual rules: ask when unsure (never guess); small commits on `qa`; claim shared files in `docs/WORK_CLAIMS.md`.
