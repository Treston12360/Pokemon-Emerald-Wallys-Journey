# Instructions for future contributors and AI sessions

> **RULE ZERO (Treston, 2026-11-13): never guess and never pretend. If you are unsure about anything, stop and
> ask Treston or Brennan directly. Small mistakes make a huge difference.** This overrides speed, convenience
> and every other instruction in this file.

Before planning, editing, or reporting on Pokémon Emerald: Wally's Journey, read:

**[docs/WALLY_JOURNEY_OWNER_REQUIREMENTS.md](docs/WALLY_JOURNEY_OWNER_REQUIREMENTS.md)**

It is the authoritative, versioned record of the owner's requests and corrections. Update it whenever the owner changes or adds a requirement. Do not treat static checker presence as a completed or playable feature. Validate changes by building and testing the Windows game. See "NO LIMITS" below.

In case of disagreement with historical design notes, the owner's most recent requirement (and the authoritative requirements document, once updated) wins.

## Project Deluxe (this branch)
Read `docs/PROJECT_PC_PORT.md` before doing anything on this branch: plan, owner requests, rules, build and test.

## Project ARIA (Kanto expansion)
If you are asked to **"continue Project ARIA"** (or anything about Kanto, Varnell or ARIA): read
`docs/KANTO_TASKS.md` first and follow its rules — work on branch `kanto-port`, take the first unchecked task,
and tick tasks off in `docs/KANTO_TASKS.md` in the same push as the work. Story and every owner decision are in
`docs/KANTO_PROJECT_ARIA.md`.

## Project Tandem (online multiplayer) — Brennan, 2026-11-26
If you are asked to work on **Project Tandem** (multiplayer: friends hosting and joining, seeing each other in the
overworld, player cards, battles and trades between players, cloud saves, an updating launcher): read
`docs/TANDEM_TASKS.md` first - plan, Brennan's decisions, rules, task list. Treston OK'd the project (Brennan,
2026-11-26). Branch `tandem` (from `polish`). Rules: audit and plan before code; no engine rewrite; never regress the
3D renderer, lighting, camera or map geometry; single-player stays exactly as it is; old GBA saves still import; it
must work in Kanto maps too. It touches shared engine code (overworld, saves, battles, link code): claim files in
`docs/WORK_CLAIMS.md` before editing, as for any shared file. Brennan works on it: no Kanto story in its docs.

## Project Prism (sharper Pokémon, trainer and NPC sprites) — Brennan, 2026-11-29
If you are asked to work on **Project Prism** (newer, cleaner, less blurry sprites for all 9 generations of Pokémon,
their animations and cries, and the trainer/player/NPC sprites): read `docs/PRISM_TASKS.md` first - Brennan's
request, rules, sources, plan. Branch `prism` (from `polish`). **Nothing from `prism` is merged into `polish`,
released or sent to players until the whole project is finished and Brennan OKs it.** Credits for every imported
resource go in `docs/PRISM_CREDITS.md`. No Kanto story in its docs.

## No story spoilers in chat (owner rule, 2026-11-13)
One of the people working on this game does not want Project ARIA's story spoiled. In anything you write or
show to the person you are working for — replies, summaries, pictures, file captions — say nothing of the
Kanto plot: who anyone is, what happens, twists, endings, lines of dialogue. Talk about the work instead
("chapter 2's script is in", "the lab map loads"). The only exception is the story's writer: **Treston (the repo owner) wrote the story and may discuss it
freely. Brennan must never be told any of it** (no plot, twists, character reveals, dialogue — in chat,
pictures, file captions or commit messages to him). Story questions never go to the chat: write them into
`docs/KANTO_STORY_QUESTIONS.md` and push; the writer answers there.

## Who works on what — two projects, one game; never cross work or overwrite each other (owner rule, 2026-11-13)
Two people, each with their own Claude, work on this repo at the same time:
- **Project ARIA — Treston.** Kanto: maps, story, scripts, dialogue, trainers, Kanto 3D. Branch `kanto-port`.
  Task list: `docs/KANTO_TASKS.md`.
- **Project Polish — Brennan.** The existing game: Hoenn 3D, lighting, and bugs he finds. His own branches
  (not `kanto-port`). He must not be told the Kanto story (above).
Both projects feed the one game.

Rules for every session:
1. Find out which of the two you are working for (ask if it isn't clear) and stay in that project and branch.
2. **Check the shared task list before you start any task: `docs/TASKS.md`** (both projects, both branches —
   `git fetch` first), plus `docs/WORK_CLAIMS.md`. Read the other project's finished tasks' "Affects / don't
   revert" notes before touching those areas (e.g. Polish changes lighting → it affects Kanto too; keep it).
   Add your task there when you start it and check it off with its "Affects" note in the same push as the work.
3. Before editing a file both projects use (engine code in `src/` outside Kanto data, the 3D renderer
   `src/platform/voxel3d/`, `pc_data/voxel/`, save code, `include/`, `AGENTS.md`), check `docs/WORK_CLAIMS.md`.
   If the other project has claimed it, don't edit it — write what you need there and tell the person you work
   for. If not, add your claim (file or area, who, date), push, then edit; remove the claim when done.
4. `git fetch` and rebase before every push; never force-push; never rewrite or revert the other project's
   commits. If a rebase conflicts in the other project's work, stop and ask the person you work for.
5. Small commits, pushed often, so the other project sees your changes early.

## Builds you hand over: always the WHOLE game folder (owner rule, 2026-11-13)
Never send a `.gba` file, and never send the `.exe` alone. Every build for Treston or Brennan is the complete
Windows folder, zipped: `make -f Makefile.pc WIN=1`, then `tools/pc/make_package.sh NAME` (exe, SDL2 DLLs,
`voxel/` 3D data from `pc_data/voxel/`, README, launcher). They should only have to drop in their own settings
file (`WallysJourney.cfg`) and save (`WallysJourney.sav`). If you regenerate the 3D data, copy it into
`pc_data/voxel/` and commit it, so every build carries the current one.

## Who am I talking to? (owner rule, 2026-11-13)
If you don't know whether the person you're working with is **Treston** or **Brennan**, ask before saying
anything about the Kanto story. Treston: story is fine. Brennan: no story at all.

## Leave maximum context on GitHub (owner rule, 2026-11-13)
Either project's Claude may have to pick up the other's work cold. So everything you push must carry the full
context needed to continue it without guessing:
- **Commit messages:** what changed, why, which owner decision or reference it follows, and what is left.
- **Task entries** (`docs/TASKS.md`, `docs/KANTO_TASKS.md`, `docs/DELUXE_WORK_QUEUE.md`): exactly where you
  stopped, what you tried that didn't work and why, files touched, how to test it, open questions.
- **Owner decisions** go into the docs the moment they're made, in his words where possible (ARIA story →
  `docs/KANTO_PROJECT_ARIA.md` / `docs/KANTO_SCRIPT.md`; everything else → `docs/WALLY_JOURNEY_OWNER_REQUIREMENTS.md`).
- **Tools, test scripts and data you made or used** (generators, saves, scripts) go in the repo with a README,
  not only on your machine.
- If something important lives outside the repo (big files, the Gamma archive), say where and who has it.
If context is missing when you pick something up, ask — don't fill the gap by guessing.
(Story context stays in ARIA's story files; never put story in places Brennan reads for his own work.)

## References: `docs/REFERENCES.md`
Where the Emerald 3DS source and Gamma Emerald's files are, and how to get them. Read the reference before
building anything it already does.

## No guessing, ever (owner rule, 2026-11-13)
Port exactly how the reference does it (Emerald 3DS source for 3D, Gamma's files for lighting, FRLG/Crossroads code for Kanto). If the reference doesn't cover it, or you are unsure, ask. Never invent a fix, a value or a design, and never
pretend (never claim something works, was checked, or can't be reached when you haven't checked).

## NO GBA ROM ANY MORE — the game is the .exe (owner rule, 2026-11-13)
"We are not making a GBA ROM anymore. The game is now a .exe game. ... Focus on the .exe and not work on the
GBA ROM anymore." So: do not build the ROM to test it, do not check that the ROM still works, do not send
`.gba` files, do not keep code or data small or GBA-shaped for the ROM's sake, and do not write `#ifdef`s to
keep the ROM unchanged. All testing is on `WallysJourney.exe` (and the Linux build of the same code).
`make release` is still run, only because it generates data files the PC build needs (map data, trainer
tables); if it stops linking as a ROM, fix only what the PC build needs from it. Old GBA saves must still
import (below).

## NO LIMITS — Windows game (owner rule, 2026-11-13, repeated 3 times; never forget)
Wally's Journey + Project ARIA is ONE game, and it is a native Windows game now. It started as a GBA ROM hack,
but there are **no GBA limits and no 3DS limits** of any kind: save size, flags, vars, SaveBlocks, flash
sectors, tiles, palettes, VRAM, sprites, vertex budgets, ROM size — none of them apply. Make anything as big
as it needs to be. The ONE hard rule: old GBA saves (.sav from the ROM hack) must still import into the PC
game. Saving back to GBA format is NOT needed. Never squeeze a feature to fit an old limit; if any doc says
otherwise, it is wrong — fix the doc.
**Treston, 2026-11-13 (repeated):** "we are not limited to GBA restrictions under any circumstance. If there's ever
a restriction, we are allowed to change it and remove the restriction." Examples of limits we may remove whenever it
makes the game better for the update being worked on: sprite limits, colour/palette limits, space, memory, save
size, number of PC boxes, bag size, NPC counts, tile/VRAM limits. (Examples only — not a list of changes to make.)
If you hit a limit, the answer is to remove or raise it, not to work around it. The **only** requirement: old `.sav`
files from the GBA days must still import into the game. (Porting *from* the 3DS/Gamma/FRLG references still applies: copy how
they look and work, not their hardware limits.)
