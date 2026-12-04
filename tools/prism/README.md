# tools/prism - Project Prism tools (see docs/PRISM_TASKS.md)

All of these only make pictures for Brennan to choose from; nothing here changes the game's art.

## mockup_options.py - side-by-side sheet + animated video of the sprite options
    python3 -I mockup_options.py REPO POKEAPI_DIR SMOGON_DIR OUTDIR
    ffmpeg -framerate 30 -i OUTDIR/frames/%04d.png -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2:color=white" \
           -c:v libx264 -pix_fmt yuv420p -crf 18 OUTDIR/prism_options_animated.mp4
Columns: Now | A Black/White style (PokeAPI gen5, animated GIF if any) | B Showdown 3D-model GIF (smogon/sprites
src/models) | C current art, Scale3x | D Pokemon HOME 512x512 render. Species list: MONS at the top.

## mockup_battle.py - the options drawn into a real 3D battle screenshot
    python3 -I mockup_battle.py NOW.png CLEAN.png REPO POKEAPI_DIR OUTDIR FRONT_FOLDER FRONT_DEX BACK_FOLDER BACK_DEX
    ffmpeg -framerate 30 -i OUTDIR/anim_A/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 16 OUTDIR/battle_A_animated.mp4
NOW.png / CLEAN.png come from `prism_battle.txt` run in the Windows game (Wine): the same battle frame with and
without the two Pokemon pictures (test script command `battlerhide B`, src/platform/sdl2.c - Prism test aid).
Where the pictures are and how big comes from the pixels that differ between the two shots. The game draws its
240x160 battle picture stretched to the window (1920x1080: 8 x 6.75 screen pixels a game pixel); replacements are
drawn at the same height, stretch and place. Colours of the game's own sprites come from each species' normal.pal.

## prism_battle.txt - test script (WJPC_SCRIPT) for the battle shots
Starts from a save at the title screen, warps to Route 117's grass (warp 0 32 30 16), walks left/right until a wild
battle starts, presses B through the intro text, waits for FIGHT/BAG/POKEMON/RUN, then `winshot f/battle_now.png`,
`battlerhide 1`, `battlerhide 0`, `winshot f/battle_clean.png`. Run as Polish runs its Wine tests, with
WJPC_TEST_WINDOW=1 WJPC_WINDOW=1920x1080 WJPC_3D=1 WJPC_NO_UPDATE=1 WJPC_RTC_EPOCH=1795957200 (midday)
WJPC_TEST_WINDOW_NOBATTLE=1 (battle frames are only drawn for the winshots - drawing every battle frame under the
test machine's software OpenGL takes seconds a frame). The settings file was Brennan's (zoom 7, widescreen, 3D
battles, antialias 4) with the tandemKey line taken out. Which Pokemon you meet is random.

## Downloads used (not in the repo)
Sparse clones: `git clone --filter=blob:none --sparse https://github.com/PokeAPI/sprites` and
`https://github.com/smogon/sprites`, then `git sparse-checkout add <files>`. Credits/terms: docs/PRISM_CREDITS.md.

## mockup_bw_sv.py - the three styles of the toggle (Now / Black-White / Scarlet-Violet), Brennan 16:05
    python3 -I mockup_bw_sv.py REPO POKEAPI_DIR NOW.png CLEAN.png OUTDIR
    ffmpeg -framerate 30 -i OUTDIR/sheet_frames/%04d.png -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2:color=white" \
           -c:v libx264 -pix_fmt yuv420p -crf 18 OUTDIR/bw_sv_sheet_animated.mp4
    ffmpeg -framerate 30 -i OUTDIR/battle_frames/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 16 OUTDIR/battle_now_bw_sv.mp4
Sheet: front and back of 5 Pokemon in each style. Battle: Gardevoir (foe) and Zangoose (player's) drawn into the
battle_clean shot (Gardevoir where the game puts it: sprite centre 176,40 + frontPicYOffset; the foe's name box in the
shot still says Spritzee, the Pokemon met when it was taken). Each style at the height of the game's sprite, new
styles at their true shape. Scarlet/Violet WebP frame times are read from the file's ANMF chunks.

## mockup_breathing.py - script-made "breathing" for Black/White sprites with no animation (an idea, not a decision)
    python3 -I mockup_breathing.py POKEAPI_DIR OUTDIR
    ffmpeg -framerate 30 -i OUTDIR/frames/%04d.png -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2:color=white" \
           -c:v libx264 -pix_fmt yuv420p -crf 16 OUTDIR/breathing_animated.mp4
Rows of the body (35-75% of the sprite's height) are repeated 0-2 times on a 1.6 s loop, feet fixed: the still
picture rises and settles; nothing is drawn or recoloured. Beside it a real hand-animated Black/White sprite.

## mockup_trainers.py - trainer pictures now vs Black/White; the game's follower sheets
    python3 -I mockup_trainers.py REPO SMOGON_DIR OUTDIR
Trainer pictures: the game's front_pics (cropped to the person) beside smogon/sprites' Black/White and Black 2/White 2
pictures (Hoenn leaders and Steven from B2W2's World Tournament; Wally is a fan-made BW-style picture). 4x, nearest.
Followers: graphics/pokemon/<mon>/overworld.png with overworld_normal.pal, 4x.

## split_ow_sheet.py / mockup_people.py - Black 2/White 2 overworld sheets (attached by Brennan 2026-11-29 16:40)
The two Spriters Resource sheets ("Pokemon Black 2 / White 2 - Overworld - Overworld Entities", "... - Pokemon
Overworld", 1024 px wide, 32x32 frames on coloured blocks) are kept outside the repo, on the work machine in
/home/claude/prism_src/b2w2/ (Brennan has them too). split_ow_sheet.py numbers the blocks and makes a contact sheet
(blocks.json gives each block's place). Block layouts differ: 3 columns x 4 rows (up, down, left, right; stand + 2
steps) or 4x2 (row 0: up, up-step, down, down-step; row 1: side frames).
    python3 -I split_ow_sheet.py SHEET.png OUTDIR
    python3 -I mockup_people.py REPO ENTITIES.png POKEMON_OW.png OUTDIR
mockup_people.py: 9 of the game's people (front frame, real palette from npc_*.pal) beside the closest-looking B2W2
character - matched by eye, the sheet has no names - and Zangoose's follower sheet beside B2W2's (the same art).

## people_catalog.py / people_matches.py - every overworld person vs Black 2/White 2 (Brennan 16:5x)
    python3 -I people_catalog.py REPO OUTDIR            # people.json + contact sheets (real palettes)
    python3 -I people_matches.py REPO ENTITIES.png OUTDIR/people.json OUTDIR2
people_matches.py holds the matches (game name -> B2W2 front frame x,y, and how sure: match / probably / look-alike),
made by eye; writes matches.png, nomatch.png, matches.md (docs/prism_reports/2026-11-29_people_matches.md).

## people_fanmade.py - fan-made DS-style versions for the people without a real B2W2 match (Brennan 17:0x)
    git clone --filter=blob:none --sparse https://github.com/ElvieBlooms/facets && git sparse-checkout set /assets/npcs/ /README.md
    python3 -I people_fanmade.py REPO FACETS_DIR OUTDIR/people.json tools/prism OUTDIR2
Looks each person up in Facets' four DS-style people sets by name (CamelCase -> UPPER_SNAKE; *Frlg -> frlg folder);
writes fanmade_N.png (game | DIEGO | COMMUNITY | TAIGA | ZAFFRE) and fanmade.md.

## mockup_hoenn_pack.py - Brennan's 19 DS-style Hoenn sheets (attached 2026-11-29 17:06) vs now / B2W2 / Facets
    python3 -I mockup_hoenn_pack.py REPO PACK_DIR ENTITIES.png FACETS_DIR OUTDIR/people.json OUTDIR2
The sheets are kept on the work machine in /home/claude/prism_src/pokemmo_hoenn/ (NN_<name>.png; Liza/Tate, Birch and
Archie named by look). 4x4 frames, rows down/left/right/up, drawn at 2x (halved here); Sidney's and Archie's are resized
copies (not a clean 2x). Walking only - no running, bike, surf or fishing frames.

## mockup_player_outfit.py - Nate and Rosa outfits today vs Brennan's Black 2/White 2 player sheets (attached 17:16)
    python3 -I mockup_player_outfit.py REPO B2W2_DIR OUTDIR
B2W2_DIR holds nate.png and rosa.png (364x724, kept on the work machine in /home/claude/prism_src/b2w2/; ripped by
Dazz and redblueyellow, "no credit required/needed"). 32x32 cells on magenta, 33-px grid; rows up, down, left, right.
Walk cols 0-2, run cols 4-6, bike cols 8-10, row 11 Poke Ball throw, rows 12-15 an arms-out pose (not confirmed to be
the surfing pose), fishing 64x64 cells from y=529 on a 65-px grid (row 1 faces down). Writes outfits_compare.png
(every action, today | B2W2) and outfit_walk/ frames (walk, run, bike facing down then left) for the video.
Today's frame order: normal 0 down, 1 up, 2 left, 3-4 down steps, 9+ running; surfing 0/1 down, 2/3 up, 4/5 left;
fishing 0-3 left, 4-7 up, 8-11 down.

## mockup_izzy_compare.py - the 19 Hoenn sheets vs izzyvicious' Gen 4 pack preview (eye check)
    python3 -I mockup_izzy_compare.py PACK_DIR CAPTURE_DIR OUT.png
CAPTURE_DIR holds A.png..C.png: 4x views of the DeviantArt preview of deviation 643304837 taken in the built-in browser
(kept on the work machine in /tmp/izzy/; the browser blurs them slightly, so this is not a pixel match). Boxes per
character are listed in PAIRS. Findings: docs/prism_reports/2026-11-29_hoenn_pack_credits.md.

## mockup_outfit_sources.py - player outfits today vs the DS-style packs Brennan downloaded (18:00)
    python3 -I mockup_outfit_sources.py REPO PACKS_DIR OUT.png
PACKS_DIR (work machine: /home/claude/prism_src/packs/) holds the unpacked zips: Gen_4_OWs_v1.5_-_Vanilla_Sunshine/
(HGSS Ethan/Lyra: trchar000/001 walk, boy_/girl_ run, bike, surf, fish_offset), Lucas_and_Dawn_Sprites/ (Zygoat;
PurpleZaffre's overworlds: walk, run, bike, bike hop/stop, fishing, surf, HM, watering, heal, save, Poketch, VS
Seeker), OW_PACK_v2/ (DiegoWT, Gen 5 characters in Gen 4 style; BW and B2W2 protagonists: walk, run, bike, bike stop,
fish, surf, UseHM, heal, save, wobble). All RPG Maker XP 4x4 sheets drawn at 2x; halved here. Also iametrine_base/:
the 12 blank base pictures from the PokeCommunity project (bald bodies, no character art).

## mockup_bw_hero.py - Hilbert and Hilda today vs Black/White's own sheet (Brennan 18:10)
    python3 -I mockup_bw_hero.py REPO BW_SHEET DIEGO_BW_DIR OUTDIR
BW_SHEET: The Spriters Resource "Hero (M/F) Overworld" (Pokemon Black/White, ripped by Barubary: "No need for credit,
but don't claim as your own"), kept on the work machine at /home/claude/prism_src/bw/hero_mf_overworld_bw.png. Panel
positions are in the script. It has walk, run, bike, Poke Ball throw, fishing and the arms-out "wobble" - no surfing,
so surfing is shown from DiegoWT's Gen 4-style sheet (DIEGO_BW_DIR = OW PACK/BW Protagonists), as chosen for Nate/Rosa.

## mockup_outfit_sources2.py - player outfits batch 2 (Brennan 18:22)
    python3 -I mockup_outfit_sources2.py REPO DIEGO_DIR CALEM_PNG SERENA_PNG OUT.png
DIEGO_DIR = /home/claude/prism_src/packs/diegowt/ (DiegoWT's Elio, Selene, ORAS Brendan, ORAS May: Walk, Run, Bike,
BikeIdle, Fish_offset, Surf, UseHM; Victor and Gloria: Walk only, classic + gym uniform). CALEM_PNG = tebited15's
Black/White-style Calem (/home/claude/prism_src/calem/), SERENA_PNG = his Serena (/home/claude/prism_src/serena/); 1x,
boxes listed in the script.

## mockup_cries.py - P4 sample: today's cries vs Pokemon Showdown's
    python3 -I mockup_cries.py REPO CRIES_REPO OUTDIR
CRIES_REPO = a sparse clone of github.com/PokeAPI/cries (CC0 repo; "All audio files contents within are Copyright The
Pokemon Company"; sounds from Showdown, Veekun and The Sounds Resource), work machine: /home/claude/sprites_dl/cries
(fetch single files with git sparse-checkout - never list blob sizes). cries/pokemon/latest/<id>.ogg = Showdown's
(32,728 Hz; some 48,000 Hz), legacy/<id>.ogg = the GBA-era cries, the same as the game's own today (10,512 / 13,379 Hz,
8-bit). Writes cries_compare.mp4 (9 Pokemon, today then Showdown) and cries.txt.

## trainer_matches.py - P5: every trainer battle picture vs Black/White-style candidates
    python3 -I trainer_matches.py REPO SMOGON_DIR OUTDIR
SMOGON_DIR = sparse clone of smogon/sprites with src/_uncategorized/canonical/trainers/gen4, gen5 and
noncanonical/trainers/gen5-7 checked out (all small). Kinds: OFFICIAL (same named character, B2W2), FAN (same named
character, fan-made BW style - often a later outfit), CLASS (same trainer class in BW/B2W2, a different drawing), GEN4
(not in BW: same character/class in DPPt/HGSS, DS style), NONE. Writes named.png, classes.png, gen4.png, matches.md
(copied to docs/prism_reports/2026-11-29_trainer_matches.md). Varnell is left out (Treston's character).

## trainer_b2w2_sheet.py - P5: Black 2/White 2's own trainer sheet (Brennan 18:53)
    python3 -I trainer_b2w2_sheet.py REPO SHEET OUTDIR
SHEET = The Spriters Resource "Pokemon Black 2 / White 2 - Trainers - Trainers" (redblueyellow, "No credit needed."),
kept at /home/claude/prism_src/b2w2/trainers_b2w2.png: 164 panels of animation parts, one assembled picture each.
Writes contact.png (every panel numbered) and b2w2_found.png (today vs B2W2 for the panels in PICK).

## mockup_mix_lineup.py - does mixing sources look mismatched? (Brennan 19:04)
    python3 -I mockup_mix_lineup.py REPO SMOGON_DIR B2W2_FIGS_PKL KYLEDOVE_DIR FACETS_DIR PACKS_DIR B2W2_DIR OUTDIR
Lines up one picture from each source family at the same scale, today vs the Black-White option: mix_trainers.png
(BW, B2W2, B2W2 sheet, DP, HGSS, Kyledove ORAS, fan BW) and mix_overworld.png (Facets DIEGO/COMMUNITY/ZAFFRE, B2W2
Nate, PurpleZaffre Lucas, HGSS Ethan, DiegoWT Elio, a kept GBA outfit). People use their npc_*.pal palettes.

## mockup_small_outfits.py - outfits without full DS sets next to the new people (Brennan 19:0x)
    python3 -I mockup_small_outfits.py REPO FACETS_DIR PACKS_DIR OUTDIR
small_outfits.png: A) today's small Brendan among DS people, B) Brendan as DiegoWT's ORAS DS set, C) Victor part-DS
(DS walking, today's bike/surf). small_outfits.mp4: Victor walking (DS) then biking (today's frames).

## mockup_shrink.py - "can we shrink option B somehow?" (Brennan 19:1x)
    python3 -I mockup_shrink.py REPO FACETS_DIR PACKS_DIR OUT.png
DiegoWT's ORAS Brendan/May as-is, shrunk by script to 24 px and to 21 px tall (nearest pixel: rows/columns dropped,
nothing redrawn), next to the new people and today's Brendan. Reuses the helpers of mockup_small_outfits.py.

## trainer_kyledove.py - P5: Kyledove's ORAS Trainer Class Sprites vs the game (Brennan 19:03 download)
    python3 -I trainer_kyledove.py REPO KYLEDOVE_DIR SMOGON_DIR OUTDIR
KYLEDOVE_DIR = /home/claude/prism_src/packs/kyledove_oras/ORAS Trainer Classes (51 pictures, 160x160). new.png: the
11 trainers that had nothing; overlap.png: 34 jobs that already have an official pick (today | pick | Kyledove).
Terms: credit Kyledove (Male Ace Trainer: Hyo); no edits/recolours/splicing without asking.

## trainer_showdown_avatars.py - final search: the leftover trainers vs Pokémon Showdown's credited trainer sprites (picture 55)
    python3 -I trainer_showdown_avatars.py REPO MIRROR_TRAINERS_DIR CREDITS_PHP OUT.png
MIRROR_TRAINERS_DIR = a sparse checkout of github.com/largepnut/sprites (trainers/), CREDITS_PHP = Showdown's
sprites/trainers/index.php (artist per file). Showdown's terms: "Credit must be given to the appropriate artist if used
elsewhere. DO NOT EDIT without permission."

## trainer_duncapham.py - final search: trainers that had nothing vs duncapham's DS-size (80x80) versions (picture 57)
    python3 -I trainer_duncapham.py REPO DUNCAPHAM_DIR OUT.png
DUNCAPHAM_DIR = /home/claude/prism_src/duncapham (13 files fetched from the deviation pages, each checked by SHA-256
against the page's own file). Credits and terms: docs/prism_reports/2026-11-29_trainer_matches.md, "Final search".

## bw_names.py - the game's species -> Showdown's Black/White file names (P2/P3)
    python3 -I bw_names.py REPO GEN5_DIR src/platform/prism_bw_names.h docs/prism_reports/2026-11-29_bw_coverage.md
Names come from the SPECIES_* constants (lower case = smogon's file names: nidoran_f, mr_mime, tapu_bulu); forms are
<base>-o<form> (rattata-oalola, charizard-omega_x), Gigantamax -g; a national species whose game name carries its
first form (arceus_normal, flabebe_red) uses Showdown's plain file. Writes the table the game uses and the coverage
report (1371 of 1572 with a picture; the 201 without keep the game's own sprite).

## bw_pack.py - Showdown's GIFs/PNGs -> what the game reads (prism/gen5/)
    python3 -I bw_pack.py GEN5_DIR OUT_DIR
Every GIF becomes a PNG strip of its frames (Pillow puts each frame together; SDL_image's GIF reader does not undo
the "restore to previous" frames Showdown's GIFs use), stills are copied, index.txt lists stem / frame size /
frames / ms per frame. 6415 pictures, 85 MB.

## pokeapi_missing.py - look for the Pokemon still without a Black-White picture in PokeAPI's sprites (P3)
    python3 -I tools/prism/pokeapi_missing.py . POKEAPI_SPRITES_CLONE POKEMON_CSV OUTDIR
POKEAPI_SPRITES_CLONE = a clone of github.com/PokeAPI/sprites (blob-less is fine; files are read with git show);
POKEMON_CSV = PokeAPI's data/v2/csv/pokemon.csv (github.com/PokeAPI/pokeapi; for the Megas' ids). Reads the missing list
from docs/prism_reports/2026-11-29_bw_coverage.md, copies what PokeAPI's generation-v/black-white folder has for each
(front, shiny, back, back shiny) to OUTDIR/files, marks each "pixel art" or "not pixel art" (soft edges: a shrunk 3D
picture), writes OUTDIR/found.md and found_N.png (game | PokeAPI). Puts nothing into the game. Report:
docs/prism_reports/2026-12-02_missing_online.md.

## missing_fill.py - pictures for the 123 species Showdown has none for (2026-12-02, day-2 review)
    python3 -I tools/prism/missing_fill.py . POKEAPI_FILES GEN9_PACK SHADOW_SHEET pc_data/prism/pokemon
POKEAPI_FILES = pokeapi_missing.py's OUTDIR/files; GEN9_PACK = Brennan's Generation_9_Pack_v3_3_8.rar unpacked (no
unrar on the work machine: libarchive through Python ctypes, into an empty folder); SHADOW_SHEET = the JoeTEStrikesBack
sheet he attached (on the work machine /mnt/user-data/uploads/d08d5dfb-image.png). Writes s x~<species>[-b][-s].png
+ index.txt (in git, 2 MB); bw_names.py maps a species to x~<species> when that file is there; bw_fetch.sh copies them
into build/prism/gen5. Run bw_names.py on a folder holding Showdown's gen5 files AND these (a folder of links), or the
coverage report's animated count reads 0. Report: docs/prism_reports/2026-12-02_bw_coverage.md (0 missing).
## missing_sheet.py - contact sheets of those pictures
    python3 -I tools/prism/missing_sheet.py . POKEAPI_FILES OUTDIR
new_N.png (the game's own front | new front | new back) and furfrou_choice.png (game | PokeAPI 3D | Gen 9 Pack).

## outfit_backs.py - the player outfits' Black-White battle back pictures (P5, 2026-12-02)
    python3 -I tools/prism/outfit_backs.py . BACKS_DIR pc_data/prism/backs [CANDIDATES_DIR]
BACKS_DIR = the back sheets Brennan sent (work machine: /home/claude/prism_src/backs; the list and how each is cut is
at the top of the script). Writes p~<outfit>.png (the throw frames side by side) + index.txt; CANDIDATES_DIR gets the
pictures shown for the Red pick. prism_bw.c PlayerBack() shows them over the player's own back sprite, the frame
following the game's throw step (5 frames: the GBA/HGSS throw; 4; 3: Black/White standing / ball raised / throw; 2;
1), 64x64 frames 1:1 like the game's own, others at the one trainer scale (80 -> 64), top on the game's top - or on
the game's bottom when top on top would leave the figure's bottom above the game's (Lucas). Outfits with no back
sprite of their own (Nate, Rosa, Elio, Selene, Victor, Gloria) show it with Sprites on Now too. 14 outfits (Brendan,
May and Ethan keep the game's own; Serena's is for Black-White only - she has her own). Tests:
tests/t_back_<outfit>.txt (state outfit 0 ID, a trainer battle, a shot every 3 frames); EXTRA=WJPC_PRISM=0 for the
Now setting. tests/t_outfitcase.txt (test command `outfitcase`: the outfit menu, RIGHT through every outfit offered).

## back_layers.py - the back pictures in the Outfit Case's colours (P5, 2026-12-02)
    python3 -I tools/prism/back_layers.py . pc_data/prism/backs [SHEET.png]
Run after outfit_backs.py. Writes p~<outfit>-l.png next to each back picture: which pixels take the skin colour, the
first colour or the second colour picked in the Outfit Case (grey 80 / 160 / 240; 0 keeps the artist's colour). Each
colour of the new back takes the layer of the nearest colour in the outfit's own picture in the game (its back sprite,
or its front picture when it has none), with hand-picked fixes at the top of the script (Calem's hair, Gloria's hat
and sleeves, ...). prism_bw.c RecolourBack() recolours the picture when it loads, as src/wj_outfit.c ApplyLayers
recolours the game's own sprite (shade times the colour picked). SHEET.png: the game's picture and the new back, as
drawn and recoloured with test colours (Lime, Purple, skin tone 5), to check the same parts change colour.

## bw_fetch.sh - fetch smogon/sprites at the pinned commit and pack it into build/prism/gen5
Run from the repo root before tools/pc/make_package.sh, which copies build/prism/gen5 into the game as prism/gen5.

## trainer_names.py - TRAINER_PIC_ -> file name (P5)
    python3 -I tools/prism/trainer_names.py . src/platform/prism_trainer_names.h
Reads src/data/graphics/trainers.h; the game finds a trainer's Black-White picture by its file name
(prism/gen5/t~<name>.png). Run again when trainer pictures are added.

## trainer_picks.py - Brennan's trainer picture picks -> pc_data/prism/trainers (P5)
    python3 -I tools/prism/trainer_picks.py . SPRITES_DL PRISM_SRC pc_data/prism/trainers REPORT_DIR
SPRITES_DL = smogon/sprites (src/_uncategorized) + Showdown's trainer sprites (largepnut/sprites/trainers; artists
from the Showdown client's sprites/trainers/index.php); PRISM_SRC = the files Brennan attached or downloaded (B2W2's
trainer sheet, Kyledove's ORAS Trainer Classes, duncapham's 13 pictures) - on the work machine at
/home/claude/prism_src (Brennan has them too). The pictures it writes are in git (pc_data/prism/trainers, 0.6 MB) so a
build never needs those sources; bw_fetch.sh copies them into build/prism/gen5. Writes REPORT_DIR/picks.md (each
picture: source, artist, how, terms - copy in docs/prism_reports/2026-12-01_trainer_picks.md) and contact sheets
(today vs pick). The picks themselves are written at the top of the script, with Brennan's words.

## Test scripts (P5)
Run in the Windows game under Wine with tools/qa/run3d.sh, `WJPC_PRISM=0|1 WJPC_PRISM_DIR=Z:/path/to/gen5` and the
test commands `trainerbattle ID` / `wildbattle SPECIES LEVEL` / `partyshiny SLOT 1`. 3D battles under software
OpenGL run at well under a frame a second - battle3d=0 in the settings file for the quick checks.
Scripts used on 2026-12-01 night: `tests/` (copies; paths inside are the work machine's):
- `go.sh TEST...` - each test (`s_TEST.txt` or `t_TEST.txt`) with Prism off (`TEST_p0`, Wine prefix wpfx) and on
  (`TEST_p1`, wpfx_test) in two lanes. Settings file: Brennan's WallysJourney.cfg with `battle3d=0` (CFG=... to use
  another one; the 3D checks `wild3d`/`roxanne3d` use his own, TO=3600). Never run two scripts on the same Wine prefix
  at once (run3d.sh starts with `wineserver -k`, which kills the other run's game).
- `runm.sh TEST EXE P` - one run on the spare prefix (wpfx_adhoc), the 2D world (`world3d=0`), WJPC_PRISM_LOG=1.
- Trainers: `t_roxanne/gabby/drake/calvin/tabitha/wally.txt` (one picture each); `t_roxvid2.txt`, `t_gabvid2.txt`
  (a winshot every 3 game frames through the intro, then A and 100 more through the send-out) ->
  `before_after_video.py OFF_SHOTS ON_SHOTS OUT.mp4 20 'v2?.png' 'w0[0-6]?.png'` (Now / Black-White, real and half
  speed, labelled, full size).
- Menus (P2b): `t_menus5.txt` (Pokedex list, a Pokedex entry, the Options row, the summary), `t_menus6.txt` (Options
  row and summary only). Start menu: START opens it with the Pokedex's Pokedex/DexNav choice open (B closes the choice);
  DOWN x6 = Settings; Settings > Speed (DOWN 1, A) row 16 = "Pokemon Sprites"; leaving the Pokedex with B goes back to
  the field (START again).

## P2b menus prototype (2026-12-01 night, for Brennan's before/after - not yet asked for)
decompress.c LoadSpecialPokePicIsEgg calls `Prism_PicLoaded` with every Pokemon picture it unpacks (a hash of each
frame's tiles, the species, personality, front/back). Each picture, outside the battle screen, every 64x64 sprite whose
tiles in VRAM match one is drawn as its Black-White picture (prism_bw.c MenuSubjects, subjects 8..15): normal or shiny
by the sprite's palette as loaded (gPlttBufferUnfaded); a one-colour palette is a silhouette of the picture (the
summary screen's shadow) and is drawn as the Black-White picture tinted that colour, behind the picture and inside
both boxes. Covers every screen that shows a 64x64 Pokemon picture without screen-specific code (summary, Pokedex,
PC, evolution, hatching, trade, Hall of Fame...); checked so far: Pokedex list and entry, summary (pages 1 and 2).
Brennan 2026-12-02 (question 5): "Keep it. Should be a black/white option for all these places."

## 2026-12-02 round (Brennan's answers on the review page)
- `trainer_before_after.py OUTDIR "NAME|LABEL|BEFORE.png|LABEL|AFTER.png[|LABEL|AFTER2.png]" ...`: full-size labelled
  before/after window shots of a trainer battle plus a close-up of the foe trainer's corner, side by side.
- `breathe_video.py OUT.mp4 "TITLE|SHOTS_DIR" ...`: the breathing video (question 2) from runs of `tests/t_br_<name>.txt`
  with `WJPC_PRISM_TRAINER_BREATHE=1` (a test aid in prism_bw.c at the time; removed after Brennan's "no breathing
  animations for trainers" on the day-2 review, so the video can no longer be remade from the current code).
- `tests/go_b.sh LANE_PREFIX SUFFIX EXE TEST...`: one lane, Prism on, output `<test>_<SUFFIX>` (`EXTRA=` extra game
  environment, `PDIR=` another Prism data folder - e.g. a link farm with an older picture swapped in).
- `tests/t_<trainer>.txt`: trainer battles for the picks (Kanto trainers by their KANTO_TRAINER ids: crush girl Sharon
  2448, cue ball Koji 2198, Lorelei 2358, Agatha 2360, channeler Patricia 2389).
- Trainer size (question 4, "Let's try (B) one scale"): prism_bw.c LoadAnim/DrawOverlay - every trainer picture at one
  scale: an 80x80 picture fills the game's 64x64 frame (Kyledove's 160x160 2x drawings: half that); a picture with its
  canvas (80x80 or 160x160) stands canvas-bottom-centre on the frame's bottom centre, a cropped one with its feet there.
- Test aid `scene hatch SLOT | trade SLOT | hof | starter` (sdl2.c): the egg hatching, in-game trade (trade 0), Hall of
  Fame (no save) and starter choice screens, for the Black-White checks on those screens (`tests/t_hatch.txt` etc.).

## P5 overworld outfits - ow_diegowt.py (Brennan 2026-12-02: "Yes use the DiegoWT, start on those don't drop a color")
    python3 -I tools/prism/ow_diegowt.py "PACK_DIR/OW PACK" graphics/prism/ow
    python3 tools/pc/hicolor.py graphics/hicolor/list.txt graphics/prism/ow/hicolor_list.txt
    python3 -I tools/prism/ow_diegowt.py "PACK_DIR/OW PACK" graphics/prism/ow SM_DIR BW_SHEET LD_DIR TEB_DIR   (12 outfits)
DiegoWT's B2W2 Nate/Rosa sheets, Black/White's own hero sheet for Hilbert/Hilda (walk, run, bike; DiegoWT's surf and
field move), DiegoWT's Sun/Moon Elio/Selene packs, Zygoat's Platinum Lucas/Dawn (PurpleZaffre) (2x-drawn 4x4 cells; the
official sheet is 1x); partial sets ("Mix new + today's"): Victor/Gloria walking (DiegoWT; running = today's frames
in a 32x32 frame), Calem/Serena walking and running + Calem's bike (tebited15, cells boxed by hand) ->
graphics/prism/ow/<outfit>/*.png (full colour, the game's frame order, 32x32), graphics/prism/ow/<outfit>/<strip>.pal
(one palette per strip: 15 colours standing in for all of the strip's, the strip's palette is loaded when it shows) and
graphics/prism/ow/game/<outfit>/*.png (16-colour stand-ins, written by hicolor.py; ENG-SPRITES draws the full-colour
pixels in 2D and - since this change - in 3D too: voxel_entities.c DecodeSlot). Game side:
src/data/object_events/prism_ow_gfx.h (Prism_OwGfxInfo), src/wj_outfit.c PrismPlayerGfx (the player only; the outfit
palette swapped for the Black-White one while those sprites show), prism_bw.c Prism_OwOn (the Black-White option;
test aid WJPC_PRISM_OW=0 keeps today's overworld sprites). Done: walking, running, bike, surfing, field move. Not yet:
fishing (DiegoWT's frames are 32x36), acro bike / watering / decorating (no DS-style frames) - those keep the outfit's
own sprite and colours. East = west mirrored, as the game does.
**New graphics need their build assets** (the PC build reads build/assets, made by the ROM Makefile): e.g.
`PATH=/opt/armshim:$PATH make build/assets/graphics/prism/ow/nate/normal.pal.gbapal build/assets/graphics/prism/ow/game/nate/normal.png_mwidth_4__mheight_4.4bpp`.
Without /opt/armshim on PATH that make run fails half way and deletes src/data/trainers_frlg.h (generated, not in
git): run it again with the shim to get it back.
Test: tests/t_ow_<outfit>.txt for nate rosa hilbert hilda elio selene lucas dawn victor gloria calem serena (`state outfit
0 ID`,
then a warp; standing, walking, running, facing each way) - b2d.cfg for 3D, m2d.cfg for 2D.
Colours: `python3 -I tools/prism/ow_layers.py . [SHEET.png]` (after ow_diegowt.py) writes
src/data/object_events/prism_ow_layers.h - each Black-White palette slot's Outfit Case layer (the nearest colour of the
outfit's own overworld palette decides; OVERRIDES for hand fixes). wj_outfit.c PrismPlayerGfx recolours the palette with
the colours picked in the Outfit Case (ApplyLayers); on Default it is the artist's palette and ENG-SPRITES also draws
the full-colour pixels (a recoloured palette no longer matches the full-colour tiles' palette, so those tiles are drawn
in the recoloured 16 colours).

## P4 cries (Brennan 2026-11-29 18:3x: "Showdown's for all")
- `cry_names.py REPO POKEAPI_CSV_DIR CRIES_DIR OUT_HEADER OUT_REPORT.md`: each of the game's cries (include/constants/
  cries.h - the game already decides which species share a cry) -> the PokeAPI Pokemon it is named after (its id =
  the file name in PokeAPI/cries `cries/pokemon/latest`), else that species' default Pokemon; a small ALIAS table for
  names that differ. Writes src/platform/prism_cry_names.h (with cries.h's own #if lines) and the report. PokeAPI's
  pokemon.csv / pokemon_species.csv come from PokeAPI/pokeapi `data/v2/csv` (git sparse checkout).
- `cries_fetch.sh`: PokeAPI/cries at the pinned commit -> build/prism/cries/<id>.ogg (only the 1159 the game uses);
  make_package.sh ships them as prism/cries.
- Engine: src/sound.c PlayCryInternal asks src/platform/prism_cries.c for the recording (option on and a file there)
  and plays it through a copy of the cry's own tone, so pitch, length, echo, reverse and the wait are the game's own;
  the file is decoded once (stb_vorbis, or dr_mp3 for the 63 files that are MP3s under an .ogg name) to 16-bit mono;
  src/platform/sound_mixer.c plays 16-bit samples (WaveData.type 0x5316). Test aids: WJPC_PRISM_CRIES_DIR=folder,
  WJPC_PRISM_LOG=1 (prism_cries.log in the game folder: each cry asked for), WJPC_AUDIO_DUMP=file (the mixer's output,
  f32 stereo 42060 Hz) - tests/runc.sh.

## P5 fishing - ow_fishing.py (Brennan 2026-12-03, day-7 question 1: "B")
    python3 -I tools/prism/ow_fishing.py graphics/prism/sources/sheets graphics/prism/ow [--report]
    python3 tools/pc/hicolor.py graphics/hicolor/list.txt graphics/prism/ow/hicolor_list.txt
    python3 -I tools/prism/ow_layers.py .
Writes graphics/prism/ow/<outfit>/fishing.png (12 frames of 64x64: west 0-3, north 4-7, south 8-11, rod raised -> line
out), fishing.pal and the stand-in graphics/prism/ow/game/<outfit>/fishing.png for Nate, Rosa (DiegoWT B2W2), Hilbert,
Hilda (Black/White's own sheet; up = cells 9, 0, 10, 11), Elio, Selene (DiegoWT Sun/Moon), Lucas, Dawn (Zygoat's Platinum
sets). RPG Maker sheets: frame k = column 3 - k (Essentials casts columns 3 -> 0). Each direction is lined up with the
outfit's standing frame (the offset where most opaque pixels match), standing 32x32 frame bottom-centre in the 64x64 one -
a 64x64 object event's bottom is where a 32x32 one's is, so the feet do not move. The line's tip below the feet (facing
down) is cut at the feet, as today's fishing sprite is (the 3D card ends at the feet anyway). Calem and Serena: no fishing
frames - today's sprite. Game side: src/data/object_events/prism_ow_gfx.h (sPrismGfxInfo_<Name>Fishing, 64x64,
sAnimTable_Fishing), strip 4 of Prism_OwGfxInfo. New assets need building first (see "P5 overworld outfits").
Test: tests/t_fish_outfit.txt (OUTFIT = the outfit number; Route 117's pond edge, facing west, `state fish 2`).
