# Work machine archive (Project QA and Project Prism)

Everything that was only on the 12-02/12-03 work machine (session 014PwRDjXGcLJqqHGfgN6Bdc), put here on 2026-12-09
because Brennan asked: "Everything that you have on only your machine put into a GitHub folder so that the new chat
can read through or have all photos/videos of everything we have completed/talked about."

Files that were already in GitHub with exactly the same content were left out (they are in the branch already).
The same folder is on the `prism` and `qa` branches.

## What is where

| Folder | What it holds |
|---|---|
| `qa_review_pages/` | Project QA review pages as built: `hpage`, `hpage2`, `hpage3`, `hpage4`, `b1page`-`b4page`, `review`, `qa_review1`, `qa_review2`. Each has its builder script (`build*.py`), `notes.jsonl` where kept, and `out/` = the page and every before/after picture and close-up in it. |
| `qa_sent_pictures/` | Project QA pictures sent in chat or shown for a choice: `send_*`, `fix_*`, `fixA_pics`, `fixB_pics`, `sheets`, `spots`, `angsheets`, `pyre_found`, `r122opts`, `morning`. |
| `prism_review_pages/` | Project Prism review pages day 2 to day 8 (builders and pictures). Day-7/day-8 pictures were published from other folders; their sprites are in the repo (`pc_data/prism`, `graphics/prism/sources`). |
| `prism_sent_pictures/` | Prism pictures and videos shown for picks: `morning` (cry and send-out videos, .mp4), `picks`, `picks2`, `menus6_keep`, `outfitcase_after`, before/after sets (`oink_*`, `pichu_*`, `minior_*`, `galardarm_*`, `lf_*`), `moves`, `pokeapi_found`. |
| `prism_source_packs/` | The source sprite packs and sheets used for Prism (B2W2, BW, Calem, Serena, Kris, Florian, Sis and Bro, Swimmer, DuncaPham trainers, Kyle Dove, DiegoWT / Zygoat / Gen 4 OW packs, Izzy's Gen 4 pack, PokeMMO Hoenn, backs, and the downloaded cries in `cries_dl`). The trainer back sheets are also in `graphics/prism/sources/back_sheets/`. |
| `brennan_uploads/` | Brennan's uploads that were not in GitHub yet. |
| `downloads/` | Pictures from downloaded packs: Gen 9 Pack graphics (from Brennan's folder), Elite Battle: DX graphics (his EBDX.zip), DPPt Style Gen VI graphics, largepnut. Only the pictures and readmes, not the packs' code or audio. |
| `prism_build_outputs/` | Built Black-White Pokemon sprites (`gen5/`) and the older pick (`gen5_oldpick/`), before they were copied into `pc_data/prism/pokemon`. |
| `reference_sheets/` | Reference pages and sheets looked at while matching sprites (Showdown client data, pret pokeheartgold notes, facet sheets). |
| `qa_scripts_and_notes/` | Every script, shot plan, spec (`*.json`), note and test config from the test area (`/home/claude/qa`). The harness: `hfix/run.sh`, `hfix/rungap.sh`, `hfix/mkplan.py`, `scripts/qa_pairs.py`. Prism test plans: `prism/t_*.txt`, `prism/s_*.txt`, `prism/scripts/`. |
| `unsaved_code_changes/` | Code changes that were never committed: `qa_geometry_tools.patch` + 3 new tools (tools/qa/geometry on the qa worktree), `gen3ds_voxel_scripts.patch` (the emerald-3ds voxel scripts), `old_worktree_a89775f3.patch` (Linux build fixes and an "outfit" test aid on an old checkout). |
| `scratch_tools/`, `cries_work/` | Small helper scripts. |

## Review pages online (claude.ai artifacts)

- QA part 2: a652e562-2703-4a27-8cb7-3b3d72d1b75c
- QA part 3: 04f44710-24a5-40e6-98f2-e87123e05165
- QA part 4: 9a242766-8885-48e5-bd0b-f8d6ae5c7d9f
- Prism day 6: d24d8f06-db3b-4b71-8a8f-94d8e411d746
- Prism day 7: e8b078a5-075f-48f5-9c9c-302f5af9ae27
- Prism day 8: 77aefce4-c5bf-4d9a-9c77-c512c0926203

## Left out on purpose

- Game builds (`*.exe`), Wine test folders, save files, logs and 3D data dumps (`vox_*`, `dump_*`): they are made
  again from the code.
- Raw test captures (about 3 GB of full-screen screenshots the review pictures were cut from), e.g. one folder per
  trainer or map run. The pictures that were shown are in the review page and sent-picture folders above.
- Toolchains and libraries built for the Windows build (`/home/claude/src`), other checkouts of this repo (all their
  commits are pushed), and big public downloads that can be fetched again (PokeAPI and Smogon sprite dumps, Pokemon
  Essentials, the packs' code and audio).
