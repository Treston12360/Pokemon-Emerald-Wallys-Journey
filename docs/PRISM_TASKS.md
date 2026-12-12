# Project Prism - sharper Pokémon, trainer and NPC sprites (Brennan, 2026-11-29)

Owner: **Brennan** (with Claude session 014PwRDj). Branch: **`prism`** (made from `polish` at 6e21d183).
Name: Brennan picked "Project Prism" on 2026-11-29 15:2x (offered: Prism, Vivid, Crisp, Spectrum).

## Brennan's request (his words, 2026-11-29 15:18)
"open up a new project ... our goal is for you to look through the internet for newer more clean and polished Sprites
for all 9 Generations of pokemon in Wallys Journey, we want the sprites to look better, animations, sounds for all
pokemon as well as the character models. currently the sprites are very blurry because its the base game of pokemon
Emerald visuals. research online to get the best options/ideas to get our project to where we want it to be. use any
new geometry or 3D or pixel programs, or any programs that will help you accomplish what we are looking for. if you
have any questions ask me, as always provide before/after pngs or videos showing the changes/ideas you think we'd like.
our main goal is to get all Pokemon/Character/NPC Sprites to be polished and less blurry. research into anything that
will help you or new coding programs to help."

15:20: "create the new project first and suggest new names for the project, so that we dont update or publish
anything until we have a finished product"

## Rules for this project
1. **Nothing leaves `prism` until the whole project is finished and Brennan OKs it.** No merge into `polish`, no
   release, no zip, no update to players before then. Work is pushed to `prism` only (small commits, as always).
2. Every change or idea gets before/after PNGs or a video (full size + close-ups; 3D at the game's widest zoom) and a
   question to Brennan. He picks the direction; nothing is guessed (RULE ZERO).
3. **Sources:** sprites, animations and cries come from existing published resources (official game sprites as served
   by community archives, and community sprite projects). Every source and its artists are credited in
   `docs/PRISM_CREDITS.md`, with each resource's terms (several say "free for non-profit use, credit required").
   Claude does not draw new Pokémon, trainer or character art itself.
   **Brennan 2026-11-29 15:24: "if we come across not finding a sprite for a Pokemon or Character art, ask me what to
   do before making a choice. i want to decide if we can try creating one or what other options."** So a missing
   sprite is never filled in silently: it is listed and Brennan is asked, with the options at hand (another
   resource or artist's sprite, a conversion of an existing image of it - e.g. a 3D-model render made into a
   sprite by a script - a sharpened version of the current sprite, keeping the current one, or an artist he finds).
4. Tools and scripts made for the conversion go in the repo (`tools/prism/`) with a README.
5. Same repo rules as Polish/Tandem: claim shared files in `docs/WORK_CLAIMS.md`, fetch + rebase before every push,
   never force-push, never touch Project ARIA's work, no Kanto story anywhere.
6. Old GBA saves must still import (species numbers and save data are not changed by this project).

## What the game has now (found 2026-11-29)
- Pokémon battle sprites: the expansion's Gen 4/5-style art, 64x64, 16 colours, 2-frame front animation
  (`graphics/pokemon/<species>/anim_front.png` 64x128, `back.png`), `P_GBA_STYLE_SPECIES_GFX FALSE`
  (`include/config/pokemon.h`); the old GBA art is kept beside it (`*_gba.png`).
- Icons: updated style (`P_GBA_STYLE_SPECIES_ICONS FALSE`), 32x32 x2 frames.
- Follower / overworld Pokémon: `overworld.png` (e.g. Ralts 192x32), `OW_FOLLOWERS_ENABLED TRUE`.
- Cries: the expansion's cries (GBA sound format). Trainer pictures and overworld people: GBA art.
- In 3D (battle3d=1, world3d=1) these are drawn as cards scaled up many times - why they look blurry/blocky is part of
  the first audit (P0).

## Sources found so far (2026-11-29 research)
| Source | What | Notes |
| --- | --- | --- |
| PokeAPI/sprites (GitHub) | Gen 5 Black/White sprites 96x96 for all species: official BW art for #1-649, Smogon community art for #650+ (Gen 9 fronts by KingOfThe-X-Roads, backs by kyledovey); fronts, backs, shiny, female, **animated** GIFs; also HOME 512x512 renders, Showdown GIFs | Reachable from this machine (git sparse checkout works). Sprites are Nintendo/Game Freak/TPC property; community sprites credited per artist |
| smogon/sprites (GitHub, Pokémon Showdown) | The Showdown sprite repository: BW-style sprites for later generations, animated sets, PMD sprites from SpriteCollab | Code MIT; sprites property of Nintendo/GF/TPC; BW-style later-gen sprites made by community artists; Smogon sprite project: "free for non-profit use" |
| Smogon Sprite Project threads (XY, Gen 7, Gen 8/9) | The BW-style 96x96 community sprites and their credit charts | Credits per sprite in their charts |
| PokéCommunity: BW High Resolution Sprite Project; 80x80 pokeemerald branch (froggestspirit); Ultimate BW Pack; GBA-style 64x64 resource | Higher-resolution and BW-style art, an Emerald engine branch with 80x80 sprites | To check: completeness, terms |
| PMD SpriteCollab | Animated small sprites and portraits (Mystery Dungeon style) | Possible source for overworld/follower animation; credits list |

## Plan (phases; Brennan approves each direction with pictures before the next)
- [x] **P0 Audit** (2026-11-29, battle part; trainers/people next): how the PC game draws Pokémon sprites today -
  findings below ("P0 findings").
- [x] **P1 Options with mock-ups** (done: Black-White toggle chosen) (2026-11-29 15:4x: battle Pokémon options A/B/C/D/A+C sent to Brennan, waiting
  for his choice): battle sprites (A: Gen 5 BW-style 96x96 animated, every species; B: 3D-model
  renders; C: sharper scaling/upscale of the current art), trainers, overworld people, followers, cries - before/after
  pictures/videos for Brennan to choose from.
- **Direction: a toggle Now / Black-White** (Brennan 16:05 asked for Now / Black-White / Scarlet-Violet; 16:1x "lets
  just stick to black/white and what it is now", Scarlet/Violet "we are not doing this anymore"). Other options
  dropped. (Scarlet/Violet notes kept below for the record.) Scarlet/Violet = PokeAPI `versions/generation-ix/scarlet-violet/` (512x512 animated WebP renders of
  the game models, 30 fps, front/back/shiny/back-shiny; frame times in the WebP ANMF chunks). Coverage:
  `docs/prism_reports/2026-11-29_coverage.md` (BW: every Pokemon still, 157 fronts not animated; SV: 733/1025, 843 with
  Legends Z-A + Champions renders). Mock-ups: tools/prism/mockup_bw_sv.py. Size measured on 10 SV files: ~1.2 MB each
  as they come, ~0.47 MB at 256x256.
- [x] **P2 Engine:** (done, see below) the PC build shows bigger, full-colour, many-frame animated sprites (NO LIMITS rule: no 64x64 /
  16-colour limit), in 2D and 3D battles.
  **Design (2026-11-29 20:2x, Brennan 20:08 "continue"):** the game still loads and animates its own 64x64 battle
  sprite (positions, slides, shakes, faint, affine grow/shrink, palette tints all stay the game's own). With
  Options "Pokemon Sprites: Black-White" on, the renderer (gba_easy_draw.c) leaves that battler's OAM sprite out of
  the GBA picture and keeps, per GBA pixel, a mask of where the sprite's box would be the front-most thing (same
  priority/window/OAM-order rules as the GBA). sdl2.c then draws Showdown's Black/White sprite at window resolution
  inside that mask (clip per mask span), at true shape: its height = the game's own sprite height on screen, feet
  (content bottom-centre) where the game's sprite has its feet, transformed by the OAM's affine matrix. Colour
  changes are read back from the battler's live palette against the palette it was loaded with (fades, transform
  pink, dynamax/tera, move tints) and applied as a blend toward a colour; semi-transparent sprites get the alpha.
  Files: Showdown's own GIF/PNG, read with SDL2_image (IMG_LoadAnimation_RW: GIF reader is in both builds), from a
  `prism/gen5/` folder next to the game, filled from smogon/sprites at a pinned commit when packaging (not in git:
  147 MB of GIFs + 13 MB of PNGs). Stills get the breathing (mockup_breathing.py: rows 35-75% repeated 0-2 times,
  1.6 s). Substitute doll, Ditto's face, contests: the game's own sprite. Missing file: the game's own sprite.
  **Built 2026-11-29 20:2x-20:5x (code in `src/platform/prism_bw.c`, `include/platform/prism_bw.h`):** working in
  2D (Linux build) and 3D (Windows .exe under Wine) battles. Checked with test scripts (pictures 58/59, video 60):
  wild slide-in, the send-out (pink flash and grow from the ball follow the game's palette and matrix), attack,
  faint (the game wipes its sprite's bottom rows as it sinks; the overlay is cut at the same line), 3D scenery.
  Found and fixed on the way: Showdown's GIFs need their frames put together by Pillow (bw_pack.py) - SDL_image left
  Ledyba's antennae smeared; the OAM drawn is a frame older than the sprite table's slot list, so a battler's
  OAM is matched by its tiles + palette; back sprites scale by width with the top on the game sprite's top (as in
  the approved mock-ups); animations run on game time (60 a second). Coverage: docs/prism_reports/2026-11-29_bw_coverage.md
  (1371 of 1572 species/forms; 201 keep the game's own sprite - mostly cosmetic forms and the new Megas).
  Packaging: tools/prism/bw_fetch.sh -> build/prism/gen5 -> make_package.sh copies it as prism/gen5 (85 MB).
  Left in P2: double battles, shiny/female checks, trainer battles, the Options row picture, sizes for Brennan.
- **2026-12-01 night (Brennan 21:04: work on Prism until "i am awake", questions held):**
  - P2 checks in the Windows game (Wine; battle3d=0 for speed - 3D battles run well under a frame a second on the test
    machine, one 3D check queued): female Pokemon (wild Pikachu: Black/White's female picture), shiny (the player's
    shiny Zangoose's back picture), a double battle (Gabby & Ty: all four Pokemon), trainer battles - all draw the
    Black/White sprites. Pictures: /home/claude/qa/prism/<test>_p0 (option off) / _p1 (on).
  - **P5 trainer battle pictures built** (commits a01537d1, f93bca05): the foe trainer's slide-in picture is drawn as
    its Black-White pick when the option is on (prism_bw.c subjects 4..7; battle_gfx_sfx_util.c DecompressTrainerFrontPic).
    Picks per Brennan's answers: tools/prism/trainer_picks.py -> pc_data/prism/trainers (143 pictures, in git),
    report docs/prism_reports/2026-12-01_trainer_picks.md, credits docs/PRISM_CREDITS.md. Checked: Roxanne (B2W2),
    Gabby & Ty (Kyledove), Drake (duncapham), Calvin (Kyledove youngster), Tabitha (Showdown/kyledove), Wally (fan BW).
    Not drawn as Black-White (the game's own): the gym leader's VS mugshot before the battle (not the battle screen),
    the player's own back picture (no pick).
  - Found and fixed: the Options row read "Pokemon Sprites: Now / Black-Whi" (option_menu.c DrawOptionMenuChoice cut
    every choice at 15 bytes; now 32) - commit f2dce6a4. In a double battle a foe behind another was cut along the
    front one's box edge (Exploud's spikes behind Magnezone ended in a straight line): boxes are now drawn back to
    front and a picture may show inside the boxes of replaced sprites in front of it - commit 817dfc6e (wild battle
    unchanged pixel for pixel).
  - **P2b menus prototype** (commit 65270979, shown to Brennan before it is kept - question 5): with the option on,
    every other screen that shows a 64x64 Pokemon picture gets the Black-White one too (decompress.c tells Prism each
    picture it unpacks; a sprite with those tiles is replaced; the summary's shadow follows the new picture).
    Checked: Pokedex list and entry, summary pages 1-2 (also with Brennan's 3D-world settings), the evolution scene
    (start, the flashing silhouettes, the end). The PC boxes (the new Sword/Shield-style PC) show only the small icons:
    nothing changes there. Not checked yet: hatching, trade, Hall of Fame, starter choice. The VS mugshot before an
    Elite Four battle and the field move "Pokemon shows itself" are drawn over the field picture, where the overlay is
    not drawn: they keep today's picture (checked: nothing goes missing - tests/t_fieldmove.txt).
  - Longer battle with everything on (tests/t_longbattle.txt, Roxanne, 60 turns of A): moves, the foe's attack, a
    faint and the party screen, Black-White pictures and Showdown cries throughout, no crash.
  - 3D battles with Brennan's own settings (battle3d=1; test aid WJPC_TEST_WINDOW_NOBATTLE=1 so only the winshots are
    drawn - tests/go_nb.sh): wild battle and Roxanne draw the Black-White pictures over the 3D scenery. 2560x1440:
    wild and double battles fine (tests/runm_sz.sh).
  - Test aids added to sdl2.c's test scripts: `pcbox` (the PC's storage menu from the field), `evolve SLOT SPECIES`
    (the evolution scene).
  - Package check (tools/pc/make_package.sh with build/prism/gen5 + build/prism/cries): the folder is 195 MB (102 MB
    zipped); its WallysJourney.exe, run from the folder with no test paths (tests/run3d_pkg.sh links the package's
    prism/ in), draws the Black-White sprite and plays the Showdown cry from prism/gen5 and prism/cries. (Package not
    sent - nothing leaves prism.)
  - Videos: tools/prism/before_after_video.py (Roxanne's and Gabby & Ty's send-out, Now / Black-White, real and half
    speed). Test scripts in tools/prism/tests. Morning package (on the work machine): /home/claude/qa/prism/morning.
- [x] **P3 Import pipeline** (done: every species and form has a Black-White picture since ecab4d38; Shadow Lugia left out, "not available") (`tools/prism/`): source -> game format for every species and form; a coverage report
  (what has new art, what is missing).
- [x] **P4 Cries.** (done: Showdown's cries with the Black-White option) Brennan 2026-11-29 18:3x: "Showdown's for all" (Black-White option = Showdown's cries for every
  Pokemon; Now = today's). **Built 2026-12-01 night** (commits 4dcb566d, f5b439bb): sound.c PlayCryInternal plays the
  recording through a copy of the cry's own tone (the game's pitch/length/echo/reverse per cry mode and its wait stay);
  src/platform/prism_cries.c decodes prism/cries/<PokeAPI id>.ogg (stb_vorbis; dr_mp3 for 63 MP3 files) to 16-bit;
  sound_mixer.c plays 16-bit samples. All 1159 game cries have a Showdown cry (docs/prism_reports/2026-12-01_cries.md).
  Checked (Wine, WJPC_AUDIO_DUMP): Prism off = the same sound bit for bit as before; on = the new recordings (wild
  encounter cry, summary cry; the played cry matches its source, correlation 0.96). Before/after audio: morning
  package A1-A3. Every cry mode plays (tests/t_crymodes.txt: Zangoose in all 14 modes, test aid `cry SPECIES MODE`; A4). Left: Brennan listens.
- [x] **P5 Trainers, player, NPC overworld sprites.** (done through the day-44 review, 2026-12-10) Battle pictures built (above). Overworld (2026-12-01 night audit,
  no code yet - question 7): the 3D overworld draws people from the sprite tiles in VRAM (voxel_entities.c
  GatherSource), as the 2D one does, so a person's graphics swapped at load time (event_object_movement.c
  GetObjectEventGraphicsInfo with the option on) reach both. DiegoWT's sheets (OW_PACK_v2 "B2W2 Protagonists":
  4x4 cells of 64x64 = 2x-drawn 32x32 frames; rows down/left/right/up; 4 steps) need: halving, the game's frame order
  (face S/N/W, walk S/N/W x2, run ...), and 16+1 colours for some (Walk: 16 opaque) -> full-colour sprites
  (hicolor.c, Project ARIA's ENG-SPRITES) or 8bpp.
- [x] **P6 Follower / overworld Pokémon.** (Brennan 2026-12-08, day-30 "C": overworld Pokemon, decorations and world objects stay the originals)
- [x] **P6b Missing ones again** (done 2026-12-09, day 37-40) (Brennan 20:05: "we can reattack the missing ones after we get everything completed and
  ready for the main build"): swimming female triathlete, cool couple, copycat, acro bike, watering, Ethan/Lyra field
  move, Red/Leaf/Florian/Juliana full sets, Archie/Steven side-frame credits.
- [x] **P7 Full check** (every species in battle, menus, summary, Pokédex, followers; 1080p/1440p/4K), Brennan's OK,
  then merge into `polish` and publish. Merged into `polish` 2026-12-11 (his day-56 answer "A"); **published
  2026-12-11** as GitHub release v0.12.14 (build 7256ac9743c4; Brennan 10:05: "If everything is good publish to the
  main game").

## P0 findings (2026-11-29, measured in the Windows game under Wine, 1920x1080, Brennan's settings)
- **Battles (2D and 3D):** the Pokémon are the game's own 2D battle picture (GBA 240x160), drawn over the 3D scenery
  (voxel_battle.h). At 1920x1080 that picture is stretched to the window: **8 screen pixels per game pixel across,
  6.75 down** (Brennan's settings: widescreen=1, lockAspect=0). So a 64x64 sprite is ~512x432 on screen, nearest
  pixel: the "blur" is big square pixels, plus rows alternating 6/7 pixels tall, plus everything 18.5% wider than
  drawn. (Measured from battle_now/battle_clean: Spritzee's box 44x43 game pixels = 350x291 screen pixels.)
- **Overworld 3D:** people and followers are cards with GL_NEAREST textures (voxel_gl.c); at zoom 7 one sprite
  pixel is ~4 screen pixels, edges get one blended pixel from the 4x anti-aliasing.
- **The current art is already the best pixel art there is for most species:** the expansion's 64x64 sprites are
  the Gen 4/5-style art. Ralts is pixel-for-pixel the Black/White sprite (23x38 both). Big Pokémon were shrunk a
  little to fit 64x64 (Gardevoir 62x64 vs BW 69x73; Corviknight 47x60 vs Smogon's 51x68). For Gen 6+ the community
  BW-style 96x96 sprites can be *smaller* than ours (Spritzee 36x37 vs ours 44x43). No complete higher-resolution
  pixel-art set for all species was found.
- **What really changes sharpness at 1080p+:** higher-resolution art (Pokémon HOME 512x512 renders: every species,
  shiny too, but front only and not animated), or smoothing filters on the current art (Scale3x/xBR-type, every
  sprite, no new art), or real 3D models (animated, every angle - a much bigger job; sources are game rips).
- **Animation:** Black/White sprites (PokeAPI gen5 animated GIFs) animate fully for #1-649 (official) and many
  later ones (Smogon); Gen 8-9 are mostly still images (Sprigatito: still).
- Pictures: battle_now / A / C / D / A+C, close-ups, option A animated in the battle, a 4-Pokémon options sheet +
  video (sent 2026-11-29 15:4x; made with tools/prism/mockup_*.py).

## Open questions for Brennan
(asked with pictures as each phase starts)
- 2026-11-29 15:4x (P1): which look for battle Pokémon? **Answered 15:5x: "A: Black/White animated".** Keep the
  battle picture's 8 x 6.75 stretch or true shape? "Show me both" -> pictures 11/12/13 -> **"True shape"** (16:0x).
  (Cries, trainers/player/NPCs and followers come next, with their own pictures.)
- 2026-11-29 16:1x (P1, toggle): Scarlet/Violet questions closed (dropped). Black/White sprites with no animation
  (157 fronts / 207 backs): Brennan asked how Showdown does it - it shows the still Black/White picture (battle-dex.ts
  getSpriteData: gen5ani GIF if any, else gen5 PNG). Then "how hard would it be to turn those pokemon into animated
  versions?" -> mock-up 22 -> **"Script-made breathing"** (16:2x).

## Decided so far (battle Pokémon)
- Options toggle **Pokémon sprites: Now / Black-White** (next to the Text Box / Bag / Summary Classic toggles,
  `WJ_ClassicGfx`, src/option_menu.c).
- Black-White = **Pokémon Showdown's** Black/White sprites, from its repository smogon/sprites `src/sprites/gen5`
  (files `s<name>.gif` animated / `.png` still; `-b` back, `-s` shiny) - Brennan 16:46. Used as Showdown does: the
  animated GIF where one exists, else the still PNG, which gets **script-made breathing** (mockup_breathing.py). (The
  mock-ups used PokeAPI's copy of the same sprites: same pictures, different frame timing.)
- New sprites at their **true shape** (not the battle picture's 8 x 6.75 stretch); size on screen: the game's sprite
  of that Pokemon gives the height (mock-ups) - to confirm with pictures in P2.
- Still open: alternate forms (megas, regional forms, ...) - map the game's forms to the BW set, list any missing for
  Brennan.

## Scope (Brennan 16:2x)
- In: battle Pokémon (above), **trainer battle pictures** (Black/White style; pictures first), **cries** (samples
  first).
- To decide after examples: **player + NPC overworld sprites** and **follower Pokémon** in Black/White style.
  Found 2026-11-29 16:3x: Black/White had no following Pokémon (only a few overworld Pokémon), so there is no
  Black/White follower set; the game's followers are already DS-size walking sprites (32x32 frames, picture 24).
  Black/White overworld people exist as sheets on The Spriters Resource (and fan packs on Eevee Expo/PokéCommunity),
  which this machine cannot download from - asked Brennan to attach the sheets. Not on GitHub: the Black/White
  decompilations carry no graphics (checked squiddonaut/pokeblack, nds197/pokeblack2); pret/pokeheartgold has no
  overworld PNGs.
- 16:40 Brennan attached the Black 2/White 2 overworld sheets (people + Pokémon; kept on the work machine,
  /home/claude/prism_src/b2w2/). Findings (pictures 25, 26): the game's followers are the SAME art as Black 2/White 2's
  overworld Pokémon (Zangoose frame for frame), so followers are already Black/White style. People: B2W2's are 32x32
  frames with more detail than the game's 16x32 GBA people; matched by eye for 9 (hiker, youngster, policeman, sailor,
  scientist, nurse, Steven, old man, gentleman). Not checked yet: how many of the game's 175 people have a B2W2
  look-alike (Wally, Brendan/May, Team Aqua/Magma, Hoenn leaders are not B2W2 characters) - missing ones go to
  Brennan.
- Trainer pictures: the game's are already DS-style art at 64x64 (some a different design from B2W2/BW); the BW/B2W2
  originals have more pixels (Roxanne 40x74 vs 33x54 today). Showdown's are stills; B2W2's animated trainer pictures
  are not on GitHub either. Picture 23.
- 17:16 Brennan attached the Black 2/White 2 **player** sheets, Nate and Rosa (kept on the work machine,
  /home/claude/prism_src/b2w2/nate.png, rosa.png; rippers Dazz and redblueyellow, no credit required). The game has
  Nate and Rosa outfits today (graphics/object_events/pics/people/wj_outfits/). Picture 34 / video 35 compare them.
  The sheets have walk, run, bike, Poke Ball throw, fishing and an arms-out pose (maybe surfing - not confirmed).
  They have NO acro bike, watering, decorating or underwater frames. Asked Brennan what to do with those and with the
  other 18 outfits.
- 17:17 Brennan OK'd searching DeviantArt (in his built-in browser) for the artists of the 19 PokeMMO Hoenn sheets;
  stop and hand over at any sign-in or bot check.
- 17:3x DeviantArt search (picture 36, docs/prism_reports/2026-11-29_hoenn_pack_credits.md): the 19 look built on
  Kyle-Dove's 2009 "Hoenn People Overworlds" (with Kymotonian, KleinStudio; "free for use") and izzyvicious' 2016
  Gen 4 pack (same 4x4 layout; credits Brawlzilla for Brawly and Flannery). Eye check only - the full pack needs a
  DeviantArt log-in. May, Brendan, Winona, Archie are different art; Maxie not found. Credits not final.
- 17:5x Credits for the 19 Hoenn sheets (docs/prism_reports/2026-11-29_hoenn_pack_credits.md): PurpleZaffre 11 (gym
  leaders, Wallace, Maxie), Kyle-Dove 4 (May, Brendan, Birch, Magma Grunt), Kyle-Dove + izzyvicious 2 (Sidney, Wally),
  Steven (Kyle-Dove front/back, side unknown), Archie unknown.
- 18:00 Brennan downloaded three packs + the 12 iametrine base pictures (picture 38; tools/prism/mockup_outfit_sources.py):
  Lucas/Dawn (PurpleZaffre via Zygoat) is nearly complete incl. watering; Ethan/Lyra (HGSS) walk/run/bike/surf/fish;
  Hilbert/Hilda (DiegoWT, Gen 4 style) walk/run/bike/fish/surf/HM; DiegoWT's Nate/Rosa add surf + HM. DiegoWT calls
  the B2W2 arms-out pose "Wobble" and draws surf as a separate sitting pose, so Brennan's B2W2 Nate/Rosa sheets have
  NO surf frames. The iametrine pictures are blank bodies (no character art). No pack has acro bike frames.
  Still nothing for Brendan/May/Red/Leaf beyond walking, and nothing for Calem, Serena, Elio, Selene, Victor, Gloria,
  Florian, Juliana. DiegoWT's pack page states no terms.
- 18:10 Brennan attached Black/White's own "Hero (M/F) Overworld" sheet (Barubary: "No need for credit, but don't claim
  as your own"; kept at /home/claude/prism_src/bw/) and "OW_PACK_Reorganized_v2.rar" (the same 226 DiegoWT pictures,
  byte for byte, only renamed - still no terms inside). Pictures 39/40: Hilbert/Hilda BW have walk, run, bike, throw,
  fishing and wobble, but no surfing (like B2W2), so surfing would come from DiegoWT as for Nate/Rosa (to confirm).

- 18:2x Outfit plan so far (Black-White option): Nate/Rosa = B2W2 sheets + DiegoWT surf/HM; Hilbert/Hilda = BW sheet +
  DiegoWT surf; Lucas/Dawn = Platinum look (PurpleZaffre); Ethan/Lyra = HGSS (Vanilla Sunshine pack); Elio/Selene =
  DiegoWT full sets; Victor/Gloria = DiegoWT classic walking + today's for the rest; Calem/Serena = tebited15 + today's
  for the rest; Brendan/May = today's Emerald look; Red/Leaf/Florian/Juliana = today's (no DS sheets). Gaps still
  searched: acro bike (none), watering (Lucas/Dawn only), Ethan/Lyra field move.
- 18:3x P4 cries sample (video 43, tools/prism/mockup_cries.py): source = PokeAPI/cries "latest" (Pokemon Showdown's
  cries; 1,351 files incl. forms). The game's cries today are exactly PokeAPI's "legacy" set (GBA quality, 8-bit,
  10,512 Hz Gen 1-3 / 13,379 Hz later). Showdown's: 32,728 Hz (DS rate) for most; Pikachu and Sprigatito are 48,000 Hz
  from newer games and Sprigatito's is a different, much shorter cry (0.39 s vs today's 1.40 s). Loudness similar
  (mean -11 to -20 dB both). Waiting for Brennan to listen.
- 18:4x P5 trainer pictures (pictures 44-46, docs/prism_reports/2026-11-29_trainer_matches.md): 181 pictures (Varnell
  left out). 11 named characters have official B2W2 pictures (Hoenn leaders, Tate and Liza as two pictures, Wallace,
  Steven); 7 have fan-made BW-style ones (Wally, Sidney, Shelly, Red, Blue x2, Anabel - mostly later outfits); 54 are
  the same trainer class in BW/B2W2 (different drawings); 44 more exist only in Gen 4 DS games (Kanto leaders, Janine,
  Bruno, Lance, Bug Catcher, Camper, ...); 65 have nothing (Aqua/Magma, Archie, Maxie, Brendan/May, Phoebe, Glacia,
  Drake, Frontier Brains, triathletes, Expert, Kindler, Hex Maniac, ...). Asked Brennan which kinds to use.
- 19:2x Trainer picture plan (Black-White option): named characters = official B2W2 (Hoenn leaders, Tate+Liza as two
  pictures, Wallace, Steven, Kanto leaders, Janine, Blue, Lance, Red) + fan BW (Wally, Sidney, Shelly, Anabel);
  Hoenn jobs = Kyledove's ORAS set (45 pictures); other jobs = official BW/B2W2; Koga, Bruno and the rest of the
  older jobs = DPPt/HGSS. Still nothing: Magma grunts/admins, Archie, Maxie, Brendan/May (battle), Phoebe, Glacia,
  Drake, most Frontier Brains, female triathletes, Hex Maniac, Lorelei, Agatha, Oak and a few Kanto-only classes.
  Players overworld: see the outfit plan above, with Nate/Rosa/Hilbert/Hilda = DiegoWT sets and Brendan/May = DiegoWT
  ORAS sets shrunk to 24 px.
- 2026-11-29 evening, final search (Brennan: "try searching one more time, use all aspects/sites/code/etc you can"):
  Showdown credited trainer sprites cover most leftovers (picture 55; terms: credit the artist, DO NOT EDIT without
  permission). duncapham's DS-size RSE/FRLG redraws fill Drake, female triathletes (bike, running), old couple and the
  Kanto jobs crush girl/kin, cue ball, engineer, gamer, painter, rocker, tamer (picture 57; "free to use, but remember
  to credit me"). Red/Leaf: walking only (picture 56). Nothing for: swimming female triathlete, cool couple, copycat,
  acro bike, most watering, Ethan/Lyra field move. Details: prism_reports/2026-11-29_trainer_matches.md "Final search".
  Waiting on Brennan: which versions to use.
  Brennan's answers: duncapham's 12 gap fillers - use all; other leftover Hoenn trainers - Showdown's (Kyledove
  RSE-look first, no edits; show Archie gen6/usum and Brendan/May hyo-oppa/kyledove side by side before import); no
  source found - keep today's. Next: the import pipeline (P2) with these picks, credits into PRISM_CREDITS.md.

## Questions held for the morning (Brennan 2026-12-01 21:04: "try leaving all questions until i respond with that saying")
(The cries question was dropped: Brennan answered it on 2026-11-29 18:3x - "Showdown's for all", see the owner
requirements - so P4 cries go ahead.)
1. Trainer pictures waiting for a pick (picture Q1_trainer_picks_held.png): Archie A (Brumirage gen6) / B (kyledove
   USUM); Brendan A (hyo-oppa) / B (brendan-e, hyo-oppa); May A (hyo-oppa) / B (may-e, kyledove); Brendan and May in
   their R/S outfits (kyledove) yes/no; the Kanto ones that have Showdown pictures (Lorelei, Agatha, Oak, Channeler,
   Leaf) - use them, or keep today's? (Your answer named Hoenn trainers only.)
2. Trainer pictures stay still (Black/White's trainers are animated in the DS games, the files here are stills) - keep
   them still, or give them the same script-made breathing as the still Pokemon? (Note: Kyledove and the Showdown
   artists ask that their pictures are not edited; the breathing stretches the picture as it moves, which could count
   as editing - for theirs it would need their OK. The official Nintendo pictures have no such terms.)
3. Pokemon with no Black/White picture (202, docs/prism_reports/2026-11-29_bw_coverage.md) keep the game's own sprite.
   (a) Found under other names on a closer look (2026-12-01 night) - Showdown's picture of that very form, only named
   differently (picture Q3_found_under_other_names.png: the game's picture | the Black-White one): Minior's 7 cores
   and its 6 other meteor colours (one shell picture, as the game uses), Xerneas' Active mode, Totem Mimikyu, Ogerpon
   (Teal), Terapagos (Normal), Dudunsparce (two segments), Gimmighoul (chest), Sinistcha (Unremarkable), Palafin
   (Zero), Tatsugiri (Curly), Squawkabilly (Green), Maushold (family of three), Oinkologne (male), Zygarde 10% and 50%
   with Power Construct / Aura Break (same look), Rockruff (Own Tempo), Greninja (Battle Bond), Vivillon (Meadow),
   Mothim (Sandy, Trash), all Scatterbug and Spewpa patterns (the game also uses one picture for each of these), and
   Alcremie with the strawberry sweet in its 8 other creams. Use them?
   (b) Really missing: Furfrou's trims, Alcremie's other sweets, female Oinkologne, Pawmo, Naclstack, Wattrel,
   Toedscruel, Rellor, Rabsca, Farigiraf, Poltchageist (both forms), Iron Crown,
   shadow Lugia, spiky-eared Pichu (it had the ordinary Pichu's picture by mistake - fixed, picture 18), the new Megas:
   keep the game's own, or something else?
   (Also fixed: Galarian Darmanitan and Minior's meteor form had the wrong Black-White picture - pictures 16-17.)
4. Trainer picture size: each Black-White picture is drawn as tall as today's picture (the rule your mock-ups set for
   the Pokemon). A pose with a raised arm (Kyledove's youngster) then looks smaller than its neighbours. Keep that, or
   draw every trainer at one scale as the DS draws them (so they keep their sizes relative to each other)?
   (picture Q4_trainer_size.png: today / A as now / B one scale)
5. Black-White pictures on the other screens too (prototype, pictures 09-13 and 23-25: Pokedex list and entry,
   summary with its shadow, the evolution scene)? Keep it (then hatching, trade and Hall of Fame get checked), or
   battles only? (The PC boxes show only the small icons: nothing changes there.)
6. The player's own back picture in battle stays today's (no Black-White pick was made for it). Look for Black-White
   back pictures for the player's outfits, or keep today's?
7. Overworld people and outfits (P5) - your sheet picks are made (Nov 29), so this is about putting them in the game
   (picture Q7_overworld_nate.png). DiegoWT's sheets are drawn at 2x: show them at the real DS size (every other
   pixel; 99.6% of their 2x2 blocks are one colour, the rest are a few edge pixels), 32x32 frames in place of today's
   16x32. Some sheets have 16 colours, one more than a GBA sprite holds: draw those in full colour (the game's
   full-colour sprite support) rather than drop a colour. With the same Black-White option (and then rename the
   row, e.g. "Sprites: Now / Black-White")? OK to start with Nate and Rosa (walk, run, bike, surf, fishing, HM)?

## Brennan's answers, 2026-12-02 (comments on the review page; full words in WALLY_JOURNEY_OWNER_REQUIREMENTS.md)
1. "All picture options - B is fine" (Archie archie-usum, Brendan brendan-e, May may-e); "Ruby/Sapphire - use Emerald
   outfit for the Hoenn region" (brendan_rs/may_rs get brendan-e/may-e too); "Kanto - use the showdown ones"
   (lorelei-lgpe, agatha-lgpe, oak, channeler-lgpe, leaf-masters). Crush girl and cue ball: no background, only the
   person. **Done 2026-12-02** (trainer_picks.py section 6 + no_background(): the plain background colour touching the
   edge and a 2-pixel stray mark beside the crush girl made see-through; the figures untouched).
2. Animate the Kyledove/Showdown trainer pictures (he has their OK), or else a video of them breathing for his yes/no.
   No animation frames exist for these stills and Claude draws no new art -> breathing video (test aid
   WJPC_PRISM_TRAINER_BREATHE=1; tools/prism/breathe_video.py). **Answer (day-2 review): "no breathing animations for
   trainers, they dont look good."** Trainer pictures stay still; the test aid is removed.
3. Use Showdown's pictures where they fit the right Pokemon (3a: yes); look online for the rest and send links (he
   downloads them). **Done 2026-12-02:** bw_names.py --aliases (79 forms; 202 -> 123 without a picture); the 123 looked
   for: docs/prism_reports/2026-12-02_missing_online.md (PokeAPI/sprites has 112 as DS-style pixel art, Furfrou's 9
   trims only as shrunk renders, Shadow Lugia on DeviantArt by JoeTEStrikesBack, Mega Zygarde nothing). Waiting for
   his pick.
4. Try B (one scale). **Built 2026-12-02** (prism_bw.c; tools/prism/README "2026-12-02 round"); A/B pictures to him.
5. Keep the other screens; Black-White on all of them. Checked 2026-12-02 (test aid `scene`): egg hatching, starter
   choice, Hall of Fame, in-game trade. Still to do: the field-view cases (field move "Pokemon shows itself", the
   Elite Four VS mugshot) - the overlay is only drawn over the normal 240x160 picture today.
6. Look for back pictures for the player outfits. **Searched 2026-12-02:** official DS back pictures (The Spriters
   Resource): Hilbert/Hilda (Black/White "Trainers (Back)", sheet 34020), Nate/Rosa (Black 2/White 2, sheet 48032),
   Ethan/Lyra and Lucas/Dawn (HeartGold/SoulSilver, asset 41995; Lucas/Dawn also Zygoat's Eevee Expo resource 531);
   Brendan: fan-made "Brendan Back Sprite BW Style" by Wolfang62 (DeviantArt). Nothing found for May, Red, Leaf, Calem,
   Serena, Elio, Selene, Victor, Gloria, Florian, Juliana. Links to Brennan.
7. DiegoWT overworld sprites: yes, full colour (don't drop a colour), start with them and OK to do the rest.
   **Nate and Rosa built 2026-12-02** (tools/prism/README "P5 overworld outfits"): walking, running, bike, surfing,
   field move, 32x32 at the DS size; full colour in 2D and 3D (ENG-SPRITES; voxel_entities.c DecodeSlot now draws
   full-colour tiles too - checked with WJPC_HICOLOR_DEBUG=1: Nate's 16th colour drawn in the 3D view). Not yet:
   fishing (32x36 frames), acro bike/watering/decorating (no DS-style frames: the outfit's own sprite and colours).
   Note: Nate and Rosa are hidden in the Outfit Case (owner decision 2026-11-02, no battle back picture) - B2W2's own
   Nate/Rosa back pictures exist (question 6 links). Next: Hilbert/Hilda (DiegoWT "BW Protagonists"), then the rest.
Also: kept trainers (no pick) - research, else carry on (2026-12-02: nothing that is the same trainer; nearest
Showdown pictures: swimmer female "swimmerf-gen6" (kyledove) for the swimming female triathlete, Black/White's "Young
Couple" for the cool couple; sis and bro FRLG and copycat: nothing - today's pictures stay unless he picks those); "All cries should only be showdowns cries for all pokemon"
(asked: also with the option on Now?); "Check all sprites ... black/white" - checked, not swapped (Now = the game's
own Gen 4/5-style art), asked whether the back pictures stay Showdown's (picture S1_not_swapped_which_file.png).


## 2026-12-02 evening: move animations and Brennan's packs
- Asked: are the move animations Black/White? No: the ~940 move animations are the game's own (Prism swaps pictures).
  Searched online: no Black/White move animation pack exists that I could find (Gen 9 Move Animation Project = Reborn
  style, Essentials format; Elite Battle System Gen 5 overhaul = custom, abandoned 2017; BW's own are DS particle data).
- His packs (unpacked on the work machine in /home/claude/dl/ebdx, ebs4, pe19): EBDX v1.2.6 (Luka S.J.) - 54 custom
  move animations (Ruby scripts, 141 effect pictures), 17 common animations, per-ball bursts (72 pictures), VS/transition
  pictures (143), Black/White-style Red and Leaf back pictures (5 frames each); EBS4 v4.4.10 - older version, same effect
  pictures, Sun/Moon VS intros, a Red back (4 frames); PE19 = Pokemon Essentials v19.1 - 212 move + 24 common
  animations in Essentials' own cel style (not BW). Terms (Luka's pages): "Make sure to give full credits whenever using
  this resource" + the credit lists.
- Mock-up of EBDX's Flamethrower over a WJ battle: /home/claude/qa/prism/scripts/ebdx_flame_mock.py (same steps and
  numbers as FLAMETHROWER.rb). Review page published (slug cb0b45ef-d4a6-4587-b1ec-499612c9d344). Waiting for his
  choice (A port EBDX's 54 / B only ball bursts + status effects / C leave), Red/Leaf backs yes/no, VS screens.
- Team Aqua's Asset Repo feature branches: the BW items (BW Battle UI, BW Summary Screen, Gen 5ish Party Menu) are
  already in the game; nothing for move animations.

## 2026-12-02 night: day-3 comments and the pictures Brennan sent at 21:01 (day-4 review page)
- Done: back pictures for 15 outfits (pc_data/prism/backs via tools/prism/outfit_backs.py; prism_bw.c PlayerBack():
  the frame follows the game's throw step; 64x64 frames 1:1; others at the one trainer scale); Nate, Rosa, Elio, Selene,
  Victor back in the Outfit Case, their back pictures shown with Sprites on Now too (OwnBackMissing); Leaf, Juliana,
  Florian hidden (wj_outfit.c WJ_OutfitHidden); Sis and Bro (Kanto) = his 64x64 picture (drawn 1:1: trainer pictures of
  64x64 count as GBA size); swimming female triathlete = the 80x80 swimmer he sent; Red's back = EBDX's ("whatever you
  think is best"); move animations left as they are; no VS screens. Test command `outfitcase` (sdl2.c).
- Waiting for him (day-4 page): Serena (DestvoL's GBA back or today's), May's one pose, Elio's Ultra Moon outfit vs
  his Sun/Moon front, Selene/Victor in the Outfit Case, Leaf removal, credits (Sis and Bro artist; swimmer =
  swimmerf-gen6?), originals of the JPEG-damaged pictures.
- What is left (also on the day-4 page): Gloria back; overworld sprites for the other outfits (Hilbert/Hilda next) and
  for NPCs; Nate/Rosa fishing; the field move pop-up and Elite Four VS picture; shiny Shadow Lugia and female
  Oinkologne's back; the full check (P7) and his OK. Note: Black-White back pictures and overworld sprites use the
  artists' colours, not the Outfit Case colour choices.

## 2026-12-02 late night: 22:38 round and the day-4 comments (day-5 review page)
- 22:38 done (5505eb4d): Gloria = paradigmi's back, back in the Outfit Case; female Oinkologne back (FishyTheMedic);
  Shadow Lugia left out ("not available"); Kanto Sis and Bro credited to Nintendo/Game Freak (his Bulbapedia link).
- Day-4 comments done: Serena = DestvoL's back with Sprites on Black-White only; Ethan, Brendan and May keep the
  game's own back sprites (their Black-White pictures removed); Lucas stands on the game's bottom (prism_bw.c: a back
  figure that ends above the game's bottom when lined up on its top is lined up on its bottom); **every Black-White
  back picture now takes the Outfit Case's colours** (Calem: "keep todays color, the grey."; tools/prism/back_layers.py
  + prism_bw.c RecolourBack, src/wj_outfit.c WJ_OutfitLayerColours). Elio, Selene/Victor, Leaf: his OK.
- Overworld: Hilbert and Hilda (walk/run/bike from Black/White's own hero sheet - Brennan 2026-11-29 "official
  Black/White sheets" - surfing and field move from DiegoWT's "BW Protagonists"; a first build used DiegoWT for all,
  corrected the same night), Elio and Selene (DiegoWT's Sun/Moon packs). One palette per strip now (the strips can come
  from different sheets). All six Black-White overworld outfits take the Outfit Case's colours
  (tools/prism/ow_layers.py -> src/data/object_events/prism_ow_layers.h; wj_outfit.c PrismPlayerGfx).
  Lucas/Dawn: the Platinum look (Zygoat's pack, NPC_199/NPC_202 - the sets without the Diamond/Pearl yellow bag).
  Partial sets ("Mix new + today's"): Victor/Gloria walking (DiegoWT classic clothes; running = today's frames, so
  they shrink when they run - asked), Calem/Serena walking + running (+ Calem's bike) from tebited15's sheets.
  Ethan/Lyra: the Vanilla Sunshine pack says "do not redistribute" - asked first. Still to do: fishing (all).
- Asked on the day-5 page: the four "has no arms starting out" notes on the back pictures sheet (Nate, Rosa, Hilbert,
  Hilda - the official Black/White backs; Gloria's new one too): what to do instead.
- Still waiting: his message with the swimmer credit and the originals ("will send in a message", "sent in messages" -
  not received in this session yet).

## 2026-12-03 morning: day-5 comments (day-6 review page)
- "Start them at the second pose": Nate, Rosa, Hilbert and Hilda's backs stand with the ball raised (prism_bw.c: a
  back whose pose would be the first, armless one shows the second instead; they still throw from there).
- "The only one that needed to be changed was Calems to the grey. Everyone else's stays whatever color they were
  before.": back_layers.py and ow_layers.py keep RECOLOUR = {'calem'}; every other back and overworld set has its
  artist's colours again (the other p~*-l.png masks deleted; prism_ow_layers.h zero tables for the others).
- Lucas: "He's good now". Swimmer credit/originals: "I provided this already" (what we have stays as it is). Ethan and
  Lyra's overworld: "Just leave it on today's" (closed; the Vanilla Sunshine pack is not used).
- Victor/Gloria running: "Try searching for running sprites." Searched DeviantArt, Eevee Expo and PokeCommunity on
  12-03: no running frames for DiegoWT's Victor/Gloria found. Candidates listed on the day-6 page for Brennan to
  check (he can download them; Claude can't open DeviantArt pages from here).
- Still to do: fishing (all outfits); Victor/Gloria running (his pick on the day-6 page).

## 2026-12-03 night (session 014PwRDkMZ): day-7/day-8 answers
- Build machine rebuilt from scratch (the last one was lost): musl + compiler-rt + SDL2/SDL2_image static (Linux), mingw-w64
  v12 CRT + compiler-rt + SDL2 static (Windows), Kron4ek Wine 10 - all as docs/PROJECT_PC_PORT.md "Build environment".
- Brennan's source sheets are now in git (graphics/prism/sources/sheets; re-sent as a zip 20:46). ow_diegowt.py rebuilds
  graphics/prism/ow from them pixel for pixel.
- **Field move pop-up (day-7 Q3 "B"): done.** The field drawn wider than the GBA screen (wide_view.c, with or without the
  3D world) now leaves out the pop-up's Pokemon sprite and makes the Black-White mask; sdl2.c draws the Black-White picture
  over the field's UI layer. Checked: Zangoose (Brennan's save) behind the pop-up's streaks, Now vs Black-White.
- **Elite Four VS screen (day-7 Q3 "B", day-8 "C" vur3): done.** battle_transition.c tells Prism the foe sprites
  (Prism_MugshotLoaded: subjects 16-17, the box shows the top 64x32 of the 64x64 frame - rec.frame64); drawn over the 3D
  and 2D transition pictures and WIDE_VIEW_CENTER. The white fade runs line by line (per-line BLDCNT/BLDY kept by
  gba_easy_draw.c; the overlay follows it). Checked: Sidney, Phoebe, Glacia, Drake.
- Fast test runs: tools/prism/tests/run_fast.sh with run3d_fast.sh and QA_TESTWIN=WJPC_X=1 - only the winshots are drawn
  (software OpenGL takes seconds a frame at 1080p with 4x anti-aliasing): a whole test in ~35 s. Brennan's own save and
  settings (from his game folder, not in git) are the test save.
- **Fishing with the DS frames (day-7 Q1 "B"): done** for Nate, Rosa, Hilbert, Hilda, Elio, Selene, Lucas, Dawn
  (tools/prism/ow_fishing.py; 64x64 frames, feet where the standing frame's are). Checked in the Windows game at Route
  117's pond with Brennan's save, all eight, Now vs Black-White. Calem and Serena: no fishing frames exist in tebited15's
  sheets - their fishing stays today's (to tell Brennan).
- **Other people as Black 2/White 2 look-alikes (day-7 Q2 "B"): done** for 34 people (tools/prism/people_ow.py, the
  B2W2 Overworld Entities sheet, the matches made by eye on 2026-11-29 in people_matches.py; 32x32, full colour over
  each person's own palette; src/event_object_movement.c GetObjectEventGraphicsInfo -> prism_people_gfx.h). Checked:
  Oldale Pokemon Center (nurse, gentleman), Lilycove contest lobby (black belt, beauty...), Route 116 (youngster, hiker,
  lass), Slateport (sailors). Left out, to ask Brennan: Steven (no north-facing frames on the sheet), swimmers, cycling
  triathletes, biker, twins; the Hoenn/Kanto gym leaders, Wallace, Red, Lance that B2W2's World Tournament has.
- **Day-9 review page** published 2026-12-03 ~21:56 (slug f0efc6b1-3bb8-4837-a051-80d7efd16228): before/after for the
  four items above; questions: (1) World Tournament leaders' B2W2 sprites A all / B Hoenn only / C none; (2) Steven
  (no north frames) keep today's / he sends a sheet; (3) swimmers, cyclists, biker, twins leave / look further;
  (4) Calem and Serena fishing keep today's / he sends sheets; (5) the B2W2 entities sheet's ripper for CREDITS.md.
- **Day-9 answers (22:1x) done the same night:** Steven (kleinstudio's sheet he sent), swimmers/cyclists/biker/twin (DiegoWT),
  leaders "Both" (asked in chat) - their B2W2 blocks have no north/step frames, so full sheets from Brennan: Wallace
  (PurpleZaffre), Brock (zeekeer, FRLG anime style - GBA-sized 16x24), Red (jikaroriginal; cells lined up one by one) in;
  Roxanne (joojishibuki), Giovanni (joojishibuki), Blue (oceanslugiaspirit's Gary), Lance (x-5-4-5-2) came as compressed
  previews - originals needed (DeviantArt download needs his login). "All NPCs Black/White" + "Build my best matches":
  60 more people from DiegoWT's pack by look (people_ow.py BEST). Fixed: hicolor.c table overflow (hang at start).
  103 people swapped; 84 left (story characters, Aqua/Magma, Elite Four, Frontier Brains, Mauville's old men, special
  poses, Kanto story people, the leaders above) - links to find, list in the next review.
- 23:12 round: Roxanne (PurpleZaffre), Giovanni (pizzasun), Lance (x-5-4-5-2, 1x 3x4 grid) in - 106 people. Gary (both
  sheets), joojishibuki's previews: compressed (thousands of colours) - not usable. Calem fishing: Brennan's
  make_calem_fishing.py on the game's Red fishing (his usage line); on Hilbert's DS fishing it keeps Hilbert's white cap.
  Known flaw to show him: the script leaves the cap blue in most frames (it fixes only the top 34% of a frame) and with
  the Outfit Case colours that cap turns the jacket's dark grey. Serena: the script has no Serena colours - asked.
- 23:21 round: Brawly (brawlzilla; its own frame order, mapped by hand: CELLS1X), Flannery, Juan (PurpleZaffre), Winona,
  Tate (aveontrainer: 40-42 px tall 1x sheets, drawn at their own size in 64x64 frames - new `big` flag in the people
  table, 64x64 OAM as the fishing frames). 111 people. Sheet check for the day-10 page caught 4 bad DiegoWT picks:
  NPC46_2 (frames missing) -> Woman5 NPC19; NPC37 (always faces the camera) -> ReporterM NPC12, Cameraman NPC06; NPC35
  (one guitar pose) -> Rocker trGuitarist. Found PurpleZaffre full sets (Norman, Wattson, Winona, Tate, Liza, Brawly,
  Archie, Maxie, Lorelei) - links on the day-10 page for Brennan to download.
- Test note: fast runs need QA_TESTWIN=WJPC_X=1 (run_fast.sh does not set it) - without it every frame is drawn in
  software GL and a run looks hung.
- Day-10 review page: questions on Winona/Tate size (PurpleZaffre's normal-size sets), the links, Calem's cap, Serena's
  fishing, Brock's size, Blue/Daisy previews, the two big sheets. Next: his answers, then the full check (P7).
- 2026-12-04 round (day-10 answers): PurpleZaffre's Norman, Wattson, Archie, Maxie, Lorelei, Brawly, Winona and a Birch
  sheet in (116 people; aveontrainer's Winona/Tate out - "way too big"; Tate today's until Brennan says which of
  IMG_6241/IMG_6240 is Tate). Calem's fishing cap: make_calem_fishing.py finds the cap per frame (top connected patch)
  instead of the top 34% - checked in game. Serena fishing: new make_serena_fishing.py (Leaf's frames). Tate/Liza on the
  podium: a 3D deck fix in pc_data/voxel (ARIA's claim) - written up in WORK_CLAIMS for Treston, not applied.
  Not usable: JPEGs IMG_6262 (Rocket), 6261 (Magma table), 6260 (Aqua table), 6250 (Brock), 6248 (segesi E4); IMG_6253
  bug catcher (38 px tall, like aveontrainer's); IMG_6255 (a swimmer in water, last column cut off). Asked Brennan who
  IMG_6259/6258/6257/6254/6252/6249/6256 are. Answer 7 (look-alikes from the two big sheets) waits for those answers,
  so no one gets a look-alike that he is sending a real sheet for.
- 2026-12-04 day-11 round: Tate/Liza (PurpleZaffre) in; podium decks run on pc_data/voxel/buildings.bin (Treston OK'd,
  via Brennan) - Tate and Liza stand on the pink top (checked in game). Ninja Boy, Channeler (akizakura16, 35x35 1x cells,
  GRID35). JPEGs: tools/prism/jpeg_clean.py + jpeg_sheets.py - Brock and Team Rocket grunts clean (both drawn at 2x,
  checked by rebuild error); RocketF's last column is cut by the picture's edge (her S/N second steps = first steps
  mirrored, W = first step). Aqua/Magma tables were enlarged 1.5x before JPEG: rough previews only, not used (asked).
  Fishing size: Calem and Serena now fish with Hilbert's/Hilda's DS frames repainted (ow_fishing.py RECOLOUR_FROM) -
  the same size as their walking sprites; the GBA-size Red/Leaf scripts stay in the repo, unused. 122 people.
  IMG_6256 (13 people, 7 frames each, no south steps, no back view for Brendan/Wally): asked before using.
- 2026-12-04 day-12 round: Tate/Liza drawn smaller from the 2x sheets (SHRINK, 24 px, was 26; colours snapped to the
  sheet's own). Wally (kleinstudio). Magma grunts (man, woman), Aqua grunt (man) cleaned (2x). Shadows: rmxp_frames
  drops alpha-128 pixels (kleinstudio's shadows; no sheet in use had any). RivalBrendanNormal not swapped: 18 frames
  (walking + running) and the sheet is running only - asked. Brennan's deblur_sprites.py compared with jpeg_clean.py
  (his leaves a white JPEG fringe; same idea otherwise). IMG_6259/6258/6257/6252/6249 removed ("disregard them").
  126 people. Ordered list of the rest on the day-13 review.
- 2026-12-04 day-13 round: rival Brendan swapped with all 18 frames (WALK_RUN: walking sheet + running sheet; anims
  sAnimTable_BrendanMayNormal allowed) - checked in game (Brendan's room, flags 760/745 cleared by the test). Swimmers on
  land: tools/prism/land_swimmers.py (body shrunk 36 -> 26 px with palette snap; neck found per frame; water-swimmer head
  cut at the water line; skin and outfit from the water swimmer's palette). Brennan's make_land_swimmers.py kept: as
  written it put the heads in the wrong place (top-48% head crop; 30x40 cells). Tate/Liza: ROWCUT (2 whole rows out of
  the normal frames, hair and lower body) instead of the area filter - eyes untouched. Receptionists: candidate (white cap,
  green dress) asked before building. 129 people.
- 2026-12-04 13:30 round (Brennan's list with the Black/White Friendly Characters sheet): the bald old man (BW sheet
  block 544,160) for Mauville's Bard / Hipster / Trader / Storyteller / Giddy and Quinty Plump, outfit tinted per his list
  (jacket -> first colour, vest and trousers -> second; face, beard, eyebrows kept); Mauville's old man now swaps too
  (GetObjectEventGraphicsInfo's early return for OBJ_EVENT_GFX_BARD goes through Prism_PeopleGfxInfo) - checked in game
  (Mauville Pokemon Center: Giddy). Old man lying down: front frame, head upright on the right, body below the beard
  turned 90 degrees to the left. Sitting boy: the BW youngster's S/N/W standing frames through Brennan's
  tools/prism/make_bw_sitting_boy.py as written. Mystery Event deliveryman: BW deliveryman (block 608,544; shows only
  when a Wonder Card waits). Union Room attendant: BW counter lady (block 288,544) - checked in game (Union Room); asked
  whether she is right and whether Teala / Cable Club / Union Room receptionists get her too. Leaf: Brennan's sheet
  (RMXP 2x). Quinty Plump takes sAnimTable_Standard with 9 frames. Asked first: Teachy TV host (no reporter found in the
  BW sheet), the FRLG deliveryman ("Clerk / Postman variant"). 140 people.
- 2026-12-04 14:02: Teachy TV host from Brennan's sheet (ecto): the 2x set halved, checkerboard and shadow off by a fill
  from the cell edges; no side frames on the sheet, so west shows her front. 141 people. Brennan: "overlook the review" -
  questions 2 (FRLG deliveryman) and 3 (counter lady for Teala / receptionists) still open.
- 2026-12-04 14:34 round (day-16 answers 1 C, 2 A + notes; Brennan's pictures): Teachy TV host -> HGSS block (287,256)
  (his picture is that block; HGSS frame order worked out: S (2,1)/(2,2)/(2,3), N (0,0)/(2,0)/(1,3), W (0,2)/(0,1)/(0,3));
  rival May -> luckygirl88 (JPEG-cleaned, 10 colours, jpeg_sheets.py may(); runs with her walking frames); Aqua grunt
  woman -> aveontrainer, shrunk 38 -> 28 px nearest-pixel; Trainer Tower man -> B2W2 blue peaked-cap block (front frame
  672,864); MGDeliveryman -> the Clerk's B2W2 block; Teala / Cable Club / Union Room receptionists -> BW counter lady;
  lying man -> whole front frame turned 90 degrees clockwise; sitting boy -> the youngster's standing frames. Checked in
  game: Weather Institute (Aqua woman), May's room, Oldale PC 2F. Asked: Scott / Link receptionist (his Link receptionist
  recipe describes Scott; no Male Sightseer found). 148 people.
- 2026-12-04 15:04 round (day-17 answer 1 A + notes; Brennan's pictures and recipes): Mom, rival's mom, Sidney (2x RMXP,
  his shadow colour taken off), Phoebe (2x copy of a JPEG-compressed sheet, jpeg_sheets.py phoebe()). The rival's mom is
  OBJ_EVENT_GFX_WOMAN_4 (shared with 20 other women): the people table gains map0/map1 - her row only applies in
  MAP_LITTLEROOT_TOWN_BRENDANS_HOUSE_1F / MAYS_HOUSE_1F and comes first. tools/prism/recipes.py (new): Game Boy kid
  (DiegoWT trSchoolKid_M, eyes 1 px down on the front frame, 4x3 console + hands at chest height - y 18-22 is his face on
  this base), tubers (trPreschooler_M/F, boy's shirt -> skin, 3-row rounded tube yellow/pink at the waist; also used for
  TuberFFrlg, TuberMLand, TuberMWater, TuberMSwimming), contest judge (trGentleman, suit below the head -> navy, long tie
  -> crimson bow tie), Scott (NPC10, Brennan's recipe: hair #282830, sunglasses, light-blue floral shirt, khaki
  trousers). Link receptionist -> counter lady. May: 6 rows out (ROWCUT 3+3, 21 px) - now level with the wall top in
  her room. Aqua woman: whole rows/columns out (9/6) instead of nearest-pixel. people_ow.py ends with a __main__ guard
  (recipes.py imports its readers). YBW Pack Bases 1.8 saved, not used (DiegoWT's clothed sets fit the recipes); the
  phyromatical Gen 5 sheet is all Pokemon (no people). Checked in game: Brendan's house 1F (both moms), Sidney's and
  Phoebe's rooms, Route 109 (tubers), Lilycove Contest Hall (judge), Fortree (Game Boy kid), Battle Pike lobby (Link
  receptionist), Scott's house, May's room, Weather Institute. 162 people.
- 2026-12-04 15:42 round (day-18 answers/notes; new Aqua sheet; Glacia/Drake and Frontier Brain recipes): Aqua woman ->
  Brennan's new sheet (jpeg_sheets.py aqua_f2(), 2x JPEG-cleaned). May: back to full height (his marks: "she looks to
  scrunched down", "dont like") - asked how to handle the back wall. Kanto mom: keeps today's (answer B). recipes.py:
  Drake (NPC38 sea captain: coat white, trousers navy, hair white), Glacia (trSocialite: gown blue, trim pale, hair
  blonde), Noland (trWorker), Greta (trBattleGirl), Tucker (trDancer + two hair buns), Lucy (trAceTrainer_F), Spenser (BW
  bald old man + wooden staff), Brandon (trHiker), Anabel (trLass) - generic apply(): head (top 62%, face span kept) /
  body / trousers regions, his colours as each part's main shade. Checked in game: Glacia's and Drake's rooms, Battle
  Pyramid top (Brandon), Weather Institute (Aqua woman), May's room. The other Brains are placed by scripts. 171 people.
- 2026-12-04 18:54 round (day-19 answers: May A = full height; Aqua/Drake/Glacia/Brains "all good"; Spenser's cane:
  "try shortening his cane and putting his hand on top of it on each way he looks" - a 2x2 hand at hip height at his
  body's edge, the cane from under it to the ground; the pyramid-not-3D note went into Project QA's open list on polish
  as E5, docs only). Bug catcher recipe (recipes.py bug_catcher: DiegoWT trYoungster, straw cap + brim 1 px wider each
  side, olive shirt, khaki shorts, net + handle) for BugCatcher and BugCatcherFrlg. HGSS sheet blocks by the sheet's own
  order: Blue (= Brennan's picture), Lt. Surge, Sabrina, Misty, Erika, Janine, Blaine (row 4), Koga, Bruno (row 3);
  hgss_frames stops at each block's own right edge (some are 94 wide). Asked: Prof. Oak, Bill, Agatha, Daisy (not
  matched with confidence) and what Lyra's/Ethan's sheets are for. Checked in game: Petalburg Woods (bug catcher), the
  Celadon, Cerulean, Vermilion and Cinnabar gyms, Bruno's room. 182 people.
- 2026-12-06 round (day-20 answers): Daisy = HGSS block (861,768); Celadon beauties (BeautyFrlg) = DiegoWT trBeauty;
  Cerulean picnicker = recipes.py picnicker_frlg (trBreeder_F, top recoloured green #398B00); gym guide (GymGuy) =
  DiegoWT trScientist_M (black hair, glasses, white shirt, blue tie); bug catcher net removed; Spenser back to the
  day-19 staff. Ethan and Lyra outfits: tools/prism/ow_hgss.py cuts Dazz's HGSS sheets (walk, run, Mach Bike, surf,
  field move, fishing) into graphics/prism/ow/{ethan,lyra}/, wired in prism_ow_gfx.h (PRISM_OW_SET), hicolor list,
  ow_layers.py (no recolour). Checked in game: Celadon/Cerulean gyms, Daisy's house, Petalburg Woods; Ethan and Lyra
  walking, running, turning, fishing (tests t_d21, t_ow_ethan, t_ow_lyra). Bike and surf strips not seen in game (no
  test command for them). Day-21 review: the whole gallery (all 236 person sprites minus the story people). Open:
  player sprites (Brendan/May/Red/Leaf, rival bike/surf), Hoenn beauty, Kanto GBA kid, Mr. Fuji, Celio; Oak, Bill,
  Agatha waiting for Brennan's pictures. 183 people.
- 2026-12-06 round 2 (day-21 marks): new tools/prism/people_edits.py - colour marks (each part keeps its light and
  shade) and drawn changes (Man1 bald stripe, OldMan2 white hair ring, Cameraman camera, Chef = DiegoWT trWaiter + the
  B2W2 chef's hat); people_ow.py calls it on every person. New bases for "wrong sprite" (people_ow.py rebase(): Maniac and
  PokeManiacFrlg trRival01, Man5 NPC41_2, ReporterM NPC37, ReporterF NPC45, MartEmployee trDepotAgent, RooftopSaleWoman
  trWaitress, Teala NPC43, TrainerTowerDude trJanitor, WorkerM NPC07, WorkerF NPC44, Woman1Frlg trSchoolKid_F, swimmers on
  land NPC05/NPC45 as swimmers, Sidney trBenga, MGDeliveryman B2W2 green-cap man (320,864)). Dropped (back to today's):
  Quinty Plump, Tucker, Greta, Spenser, Noland, Lucy, Brandon (their strips removed). GBAKid = GameboyKid. Checked in
  game: Lilycove contest lobby, S.S. Anne kitchen, Slateport, Celadon and Cerulean gyms (tests/t_d22.txt). Day-22
  review: the marks, the gallery again, and the player-sheet search (walking sheets in the project for all four; hyo-oppa's
  Gen 4 Brendan on DeviantArt not reachable from here). 177 people.
- 2026-12-07 round (day-22 marks): people_edits.py - recolour engine: the face is only the skin in the middle half of
  each row (the ears made rows of hair level with them count as face: "one line of miscolored hair"), regions hair/top/
  chest/legs/left/back; ~70 colour rules; drawn: spiky_sides (Mauville old men, OLD_TINT recoloured red/blue/green/
  pink-blue/yellow-red, the two unused ones grey/black), microphone, camera_right, mohawk_bald + overall_straps (Sidney
  on trRoughneck), hair_to_mohawk (Biker), apron (+long hair), small_hat, heart, hat_circle, rocket_r, cane, tube,
  cap_over_hair (swim cap; cyclists' dome helmets), glasses, chef hat lower. people_ow.py day-22 block: new bases
  (Girl2 NPC14, Boy3 NPC12, Cook trWaiter, receptionists trLady, Mart/Rooftop NPC03, ContestJudge NPC04, tubers trTwins/
  NPC09, Man4 trClerk_M1, ReporterM trClerk_M0, Blaine trRoughneck_2, Scott NPC21, Spenser NPC02, Tucker trBlackBelt, Greta
  trSmasher, Noland trArtist, Lucy trBattleGirl, Brandon NPC25, Oak trDoctor, Fuji NPC11, Celio NPC40, Agatha trSocialite,
  Bill HGSS (96,768), Kanto mom = mom sheet, RS Brendan/May = the Emerald walking sheets in red); SittingBoy on NPC07.
  Checked in game: Mauville, Slateport, Route 110, One Island PC, Lilycove lobby (tests/t_d23.txt). Day-23 review:
  marks with names, gallery again, question on the player head-swap (scratch demo: Brendan's head on Ethan's strips)
  and Man 2's hair. 193 people.
- 2026-12-07 round (day-23 marks): people_edits.py day-23 block - "dirty blonde" ramp (DIRTY: today's Kanto khaki made
  lighter) for the 11 marked; colour fixes (Man 3 blonde, Woman 2 darker brown, Scientist/Scientist 1 hair circle, Girl 1
  yellow skirt, running triathlete yellow shorts, Game Boy kid green hair brown shorts, Kanto water swimmer green hair,
  Brandon/Noland dark brown, RS Brendan black band, lying old man white beard, Teala's darkest hair shade); new drawers:
  mauville_hair (spiky hair from a mask: the head 1 px bigger plus spikes pointing out, rising above the head), square
  glasses (Scott, PokeManiac), helmet (cyclists, as wide as the head), nurse_cap (3D cap with heart), spenser (beard
  found by flood from the chin, blue shirt, khaki trousers, cane with hand and arm where today's is), even_heads
  (Blaine), bigger_circle (Fisher), bald_top (Man 1), hair_round_back (Noland), slick_right (Contest judge),
  long_hair_back (rooftop sale woman), back_band (Kanto black belt), teala_hair, hiker_hat (flood from the top), tube at
  the waist (Hoenn tuber in the water). people_ow.py: new bases Boy 1 NPC23, Woman 1 HGSS old woman (96,256), Rocker
  trRival03, Brock HGSS (671,512), Rocket M HGSS (96,640); HEAD_SWAP (head_swapped): Swimmer (land) gets the
  Black-White swimmer's capped head, the Biker the bald roughneck's (mohawk drawn). New tools/prism/players_bw.py: the
  players in every motion (Brendan, May, Red, Leaf; rivals and link players from the same frames) - each one's own
  Black-White head on Ethan's/Lyra's body for that motion, the head's chin on the old chin in every frame (the day-23
  "head off his body" fix), the body recoloured in their clothes; acro bike from the bike frames (lifted/crouched/tilted
  like the game's own 27), watering (pail), decorating (box), underwater (dark blues), VS Seeker (device; on the bike
  too). Wired: people_ow.py PLAYERS (own animations, frames in the game's picture-table order, checked entry by entry),
  prism_ow_gfx.h PRISM_OW_SET8 (the player's own sprite in the Brendan/May/Red/Leaf outfits, all 8 WJ_OUTFIT_GFX slots;
  PrismOwSet now 8 slots), ow_layers.py (the 4 outfits, 3 more strips; its outfit-block regex no longer catches
  [WJ_OUTFIT_COUNT]). 235 people.
- 2026-12-08 round (day-24 marks, "overlook the review"): people_ow.py - new bases Boy 1 NPC22, Mr. Fuji HGSS (0,256),
  Captain HGSS (191,768), Prof. Oak HGSS (383,384); clean_lines (HGSS bases: a bottom row that is one colour run is
  cleared); swimmer_cap (Swimmer on land: NPC05's full body, its bowl hair off, trSwimmer_M's cap pasted with the goggles
  on the forehead; replaces the day-23 head swap, which cut his body short). people_edits.py day-24 block: colour rules
  (pink, brown, dirty blonde, yellow pants, Hex Maniac black/purple, Nurse bright pink, Noland red beret, Anabel's ends,
  Reporter F no band; new rules for Mr. Fuji/Prof. Oak/Boy 1, the Captain keeps HGSS colours); drawers bald_brown (Man 1),
  hiding_visor (Woman 4/5 side view: the top of the head round), straw_brim (both bug catchers), dark_hair_ends (Black
  Belt), white_circle (Fisherman), grey_back_hair (Artist), buzzcut (Scott: forehead showing, smooth darker tan hair - an
  erosion of the hair silhouette was tried and made his head pointed, dropped), bowtie (Contest judge), mirror_s_arms
  (Blaine frame 0), wide_gba (front only; the side already shows the device), spenser_hand_on_top (hand on the cane's top,
  from behind only the right hand on his back), long_hair_back2 (Trainer Tower man; Rooftop sale woman's side view hangs
  from the back of the head at the neck, not past her bun). players_bw.py: field move frames 0-2 standing with a Poke Ball
  (ball_frame; Red/Leaf item frames follow), May and Red walking built like running (same size), the fishing rod a
  straight line (RANSAC fit through its open pixels; the hidden part drawn back in front (S/W) or behind (N); reaches the
  hands or brings the hands back), decorating box at the body, W head flood 3 px further back (a stray pixel behind Red's
  head). Gallery: fishing tiles show S/N/W and the whole rod. Build order matters: players_bw --write, people_ow,
  hicolor.py (rewrites the game PNGs), THEN the outfit and people 4bpp, then delete event_object_movement.o (its INCGFX
  pictures are not make dependencies) and build - a stale outfit 4bpp made the player invisible with the option on.
  Checked in game (tests/t_d25.txt, t_d25w.txt, t_d24.txt; ~30 warm-up shots per map): Brendan and May fishing on Route
  117, May walking/running, Mauville, Mauville PC, Lilycove rooftop. Day-25 review: question on Woman 1's hair (her
  day-24 answer said white, her later gallery box dirty blonde).
- 2026-12-08 round (day-25 boxes): every sprite without a box is finished (Brennan: "remove any sprites that dont have
  red boxes as they are all complete and good to go"); the day-26 review shows only the boxed ones. players_bw.py:
  raise_rod (fishing frames 0-1 for Brendan/May/Leaf: the rod raised behind the head at Emerald's angles in place of
  the HGSS stub; Red's left as he OK'd it), swap align (girls' fishing to the side: the head centred on the hat, not
  backs together - Lyra's pigtails pushed it back), drop_floating (field move 3-4: leftover pieces of the old body),
  decorating box lower. people_edits.py day-25 block: Woman 4/5 headset as a sentinel colour peeled off her edge and
  filled from its neighbours, slit_eyes (black 1x2 slits as Emerald's), Woman 4 dirty blonde; Link receptionist's last
  brown; back_hair_dark (Black Belt from behind); helmet as a half circle; straw_hat (bug catchers: an oval brim ring
  round the crown, back half behind it, front half over the forehead); glasses_up (Scott), bowtie_right, wider_beret
  (Noland), spenser_back_arm. Game pictures moved to the middle of Mauville (whole city drawn, no sky):
  tests/t_d26.txt. Quinty Plump taken out of the review (asked whether out of the game too).
- 2026-12-08 round (day-26 boxes): players_bw.py swap(center=True) - the new head's middle over the feet (bottom 6
  rows, rod colours left out), for Brendan's fishing frames 0-3 and May/Leaf's 8-9; the rod's tip above the head comes
  back where nothing covers it; off-line red pixels (Lyra's hair tie) dropped in those frames. people_edits.py day-26
  block: Woman 4 hair in fewer, closer blondes; face_side_fill (headset outline bits, Woman 5's side hole; run before
  slit_eyes); helmet_back_line (Cycling M from behind: the rim line no wider than the helmet, the second black row his
  hair); glasses_right (Scott); Contest judge back to day 25's tie; noland_look (Emerald-like: big flat red beret 1 px
  over each side, blue bib over the white shirt). Test tools/prism/tests/t_d27.txt. Quinty Plump: unused in every
  branch's maps - nothing to remove.
- 2026-12-08 round (day-27 boxes): players_bw.py swap(median=True) - the head over the median of each body row's
  middle (rod colours left out), for Brendan's fishing 0-3 and 8-9 and Leaf's 8-9 (May keeps the feet centring he
  OK'd). people_edits.py day-27 block: earcup_mirror (Woman 4/5: the ear-cup side mirrored from the other side from
  eyebrows to chin, facing you and from behind; the side view's hole filled with hair; lone outline pixels dropped);
  noland_beret (an artist's beret template, front/back and side: puffy, drooping, stalk, 1 px over each side, one
  row higher with the face a row taller). Test tools/prism/tests/t_d28.txt.
- 2026-12-08 round (day-28 boxes): Woman 4's hair ends (472c23/302828 below the old headset rows) dirty blonde;
  noland_outfit + noland_tufts from research (Pokemon Wiki: puffy crimson cap, short spiky brown hair, long white
  sleeveless open coat over a black sleeveless top, black trousers with belt, red shoes, grey gloves): black top, bare
  arms with grey gloves, white coat tails, black trousers, red shoes, hair tufts under the cap. Review boxes now show
  today's sprite too (scratch ba29.py). Every other sprite is finished (Brennan's marks/notes through day 28).
- 2026-12-08 21:06 Brennan: "why is the review and pictures taking so long to load?" - the review pages carried
  every game picture as a full 1920x1080 PNG (about 2.3 MB each; the day-25 page was 22 MB) and asked Google Fonts for
  its fonts, which the artifact viewer blocks. From day 29: game pictures are lossless WebP at full size (same
  pixels, about 40% smaller), every picture loads lazily, no outside font request (the page uses system fonts).
- 2026-12-08 round (day-29 boxes): Woman 4 side view (woman4_side_fix: the black block in her hair is hair, the
  headset cord/mic left on her chest her red top). Noland rebuilt from research: people_ow.py rebase to DiegoWT
  trScientist_M (long white coat) + HEAD_SWAP trBreeder_M (puffy red cap, brown hair), HEAD_HB override 16 (the
  scientist's glasses stopped head_height at his eyes); people_edits.py: cap badge off, black top (shirt/tie/collar),
  open coat front, red shoes, grey gloves; the old Noland drawers (beret, bib, tufts) are no longer used. Still
  original (asked on day 30): ~55 overworld Pokemon (P6), ~45 decorations, world objects; Quinty Plump out; two
  Project ARIA characters left alone on purpose.
- 2026-12-08 round (day-30 boxes, Brennan's Frontier Brain art): new bases in people_ow.py (day-31 block), colours and
  drawers in people_edits.py (day-31 block: old rules for these six dropped first): Woman 4 HGSS woman (575,128) -
  shoulder-length wavy hair olive, pink dress, blue neckline; Anabel DiegoWT trSchoolKid_M - lilac hair/eyes, white
  jacket + yellow_trim, lilac trousers; Tucker DiegoWT trGymLeader08_2 (Iris) - purple hair with two spiky locks and gold
  ornaments, gold_circlet, purple vest, white trousers, purple boots, light skin; Greta DiegoWT trLass - blonde bob, black
  jacket with pink stripe, white_sash, blue trousers; Lucy HGSS Karen (861,384) - black hair, red_streaks, purple crop
  top, gold_belt, black trousers; Brandon DiegoWT trGymLeader03 (Burgh) - dark brown hair, green fatigues, black belt,
  brown boots. Tried and dropped: NPC42_2 for Tucker (twin tails cut off at 32 px, odd blue sticks), NPC46 for Woman 4
  (buns on top, hers are at the sides). Original overworld Pokemon, decorations and world objects stay (answer C).
  Test: tools/prism/tests/t_d31.txt (Battle Frontier Woman 4, Battle Pyramid top Brandon).
- 2026-12-08 round (day-31 boxes): Greta's hair rule zone 'top' -> 'hair' (her darkest hair rows at the ends, below the
  head split, stayed dark brown); Brandon's hair the art's grey-green sampled from frontier_brains_art.png (#A8B098 /
  #889078 / #586C68; zone the top 70% so his hand outlines stay), collar brown from behind made green. Test
  tools/prism/tests/t_d32.txt (Pyramid top Brandon).
- 2026-12-09 audit (Brennan: "let me know if there are any other sprites that don't match up"): every person's
  today-vs-Black-White S/N/W compared by eye. Not matching: Cameraman (blue vs dark cap/pink top), Channeler
  (black-pink vs white top/red skirt), Celio (brown hair vs light blonde + glasses), PicnickerFrlg (wide olive hat vs
  green cap), PokefanF (no hat vs brown hat), TeachyTVHost (blue vs black hair), Winona (light blue/purple vs navy),
  Tate (bows, lighter hair vs navy), PsychicM (purple vs pink hair), Boy2 (brown hair/purple top vs olive/pink), WorkerF
  (blonde, pointed bandana vs olive). Waiting on his day-33 answer. Brendan/May Decorating have one frame (as the game).
- 2026-12-09 round (day-33 box): Cameraman in people_edits.py (day-33 block): camera_like_original replaces
  camera_right - a big grey TV camera from templates (CAM_S lens facing you, right of the picture, top on the cap's
  brim, rod stubs; CAM_N grey/white back on his neck, rod across; CAM_W over his eyes, viewfinder at the back), and
  today's colours (slate cap, dark grey hair, magenta shirt with white, slate trousers). Test tools/prism/tests/t_d33.txt
  (Slateport, flag 835 cleared so Gabby and Ty show).
- 2026-12-09 round (day-34 boxes): Cameraman from behind - CAM_N moved onto his left shoulder (left of the picture,
  same shoulder as the right of the picture from the front), rod still across; from the side - raise_arm_w: hand under
  the camera's front, magenta sleeve back down to his shoulder (ARM_W), the hanging hand painted out. Camera size kept.
  Test t_d33.txt.
- 2026-12-09 round (day-35 boxes): Cameraman from behind - the rod only over the camera (2 past it on the left), the
  rest of his head back as it was; raise_arm_n: left hand up under the camera (ARM_N), the hanging hand cleared. Side
  view kept (he likes it). Test t_d33.txt.
- 2026-12-09 19:27: day-36 review "this looks fine", no boxes - the Cameraman is done. All 235 people/player overworld
  sprites are finished as far as Brennan's reviews go (the other 10 of the day-33 audit list stay, his answer "C";
  original overworld Pokemon, decorations and world objects stay, day-30 answer "C"). Left in the plan: P6b missing
  ones again, P7 full check -> Brennan's OK -> merge.
- 2026-12-09 P6b status (day-37 review): done since the day-3 list - all 158 trainer battle pictures (swimming female
  triathlete, cool couple, copycat), Ethan/Lyra field move, Red/Leaf full sets, Brendan/May/Red/Leaf Acro Bike,
  watering, decorating, Archie/Steven overworld sets (credited); Florian/Juliana/Leaf/Victor/Gloria out of the Outfit
  Case. Still missing (Prism_OwGfxInfo NULL -> today's): the PRISM_OW_SET outfits' acro bike, watering, decorating;
  Calem's surfing, field move; Serena's mach bike, surfing, field move. Battle backs: Brendan, May, Ethan use the game's
  own (no p~ file). Sheets: /home/claude/scratch/miss37.py (not in repo).
- [x] 2026-12-09 P6b built (day-37 "A"): tools/prism/outfits_extra.py - acro bike (own bike frames + players_bw.ACRO),
  watering (players_bw.watering), decorating (box under the chin, held against the front) for Ethan, Lyra, Lucas, Dawn,
  Hilbert, Hilda, Nate, Rosa, Elio, Selene, Calem, Serena; Calem's surfing/field move on Ethan's HGSS body, Serena's
  bike/surfing/field move on Lyra's (own head, clothes recoloured - CLOTHES). prism_ow_gfx.h: all 12 now
  PRISM_OW_SET8 (the new strips' pals, pics, tables, PRISM_OW_X_INFO); hicolor_list.txt and prism_ow_layers.h
  (ow_layers.py) updated. players_bw.write_strip split out of write_outfits. Watering from the side: the pail's back
  edge on his front at the hand rows (day-37 box "to far from sprite", all four players and the new ones). Test
  tools/prism/tests/t_d37.txt (Calem, Serena surfing at Mauville 38,17; "fieldmove" shows the black cut-in at those
  frames). Rebuild: rebuild.sh's outfit loop now covers all 16 outfits. Acro bike, watering and decorating could not be
  staged in the test harness (no command) - checked on the sheets.
- 2026-12-09 round (day-38 boxes): outfits_extra.py - the Ethan/Lyra body recoloured whole before the head goes on
  (the chest above the old chin kept Ethan's/Lyra's colours); Ethan's head cleared with a 5-pixel margin (a black line of
  his cap brim was left in front of Calem's cap); Serena's top black, her shoes dark (as her walking frames).
  players_bw.swap takes margin=. Next: the Outfit Case preview popup (mock-ups on day 39, waiting for his pick).
- 2026-12-09 round (day-39 "A" + box): **Outfit Case popup** (src/wj_outfit.c OpenOutfitPopup/DrawOutfitPopup/
  RecolourOutfitPopup/CloseOutfitPopup): a window left of the menu (bg 0, tiles 1,1 14x17, baseBlock 0x230) with the 15
  shown outfits' facing-you walking sprite (Black-White with the option on, else the outfit's own), in the colours
  picked, a red box on the one being worn; follows Left/Right and START, gone on A/B. Each sprite its own palette (tag
  0x5A40+outfit; the PC has 64 OBJ palettes), coordOffsetEnabled FALSE (screen space in 3D), priority 0. No names
  under the sprites: 4 rows of 34 pixels fill the space left of the menu (asked on day 40). **Color 1 / Color 2**:
  ow_layers.py and back_layers.py recolour every Black-White outfit now (RECOLOUR = all; before only Calem's
  were - the others kept the artist's colours whatever was picked); prism_ow_layers.h and pc_data/prism/backs/p~*-l.png
  regenerated. "Default" keeps the artist's colours (and the full-colour drawing). **Calem's and Serena's field move
  frames 3-4** (outfits_extra.throw_ref): on Hilbert's and Hilda's own throw frames (REF), clothes recoloured by rows
  below the neck (REF_CLOTHES), their facing-you head on, the raised hand with the ball (and Calem's left fist) put back
  in front (REF_KEEP). Test tools/prism/tests/t_d40.txt (popup, colours, Default), t_d40fm.txt (field move).
- 2026-12-09 round (day-40 answers/boxes): **popup names** ("B"): FONT_SMALL_NARROWER under each sprite, rows of 34
  (POPUP_TOP 4, POPUP_FEET 26), window 14x18 tiles (baseBlock 0x230-0x32B) - fills what 3D shows of the screen's height
  (its top and bottom ~12 pixels are cut off at 16:9); the tallest hair (Hilda, Selene, Lyra) reaches 2-4 pixels into
  the name above. **Field move frame 4** ("Head is still off of body"): the ball beside the cap has the cap's colours,
  so the head clearing took it in and centred the new head on head+ball - throw_ref now blanks REF_KEEP before
  PB.swap. **Back pictures**: new tools/prism/back_arms.py (run after outfit_backs.py, before back_layers.py; keeps
  the pictures as outfit_backs.py made them in graphics/prism/sources/backs_before_arms/): Calem's closed-in white gap
  see-through; an arm for Hilbert, Hilda, Nate, Rosa's standing frame cut from Tebited15's Calem (Hilbert's exact
  pose), sized to each body, own sleeve/skin/wristband colours, behind the body (in front of Rosa's twin tails). The
  BW/B2W2 back sheets (with the artists' own arm pieces) are not on this machine - asked for them on day 41.
  back_layers.serena_hair: small skin pieces with no dark outline, ringed by her hair's light browns -> no layer.
  **Found:** build/prism/gen5 (what the game reads) still had the 12-03 back pictures and masks - the colour layers
  of day 39 were not in the game's folder; copied in (tools/prism/bw_fetch.sh's cp lines). After any change to
  pc_data/prism/backs run those lines. Note: Hilbert, Hilda, Nate, Rosa start a battle at the second pose (Brennan
  12-03 "Start them at the second pose", prism_bw.c PlayerBack) so their standing frame is not shown - asked on day 41.
- 2026-12-09 22:28 (day-41 review): **Popup names kept** ("Let's try the names under"). **To go back to no names**
  (his "Keep in notes how they look without the names incase I want to revert"): the day-40 version is commit
  394af7f5 (src/wj_outfit.c: POPUP_CELL_H 34, window 14x17 tiles, sprite frame top 1 below the cell's top, no name
  loop in DrawOutfitPopup, red box the cell's 28x34) - picture docs/prism_reports/2026-12-09_popup_without_names.png.
  **Original back sheets searched for** ("search for the original back pictures ... on your machine or in the
  GitHub"): every branch and every commit of the repo (no Black/White or Black 2/White 2 "Trainers (Back)" sheet was
  ever committed - outfit_backs.py read them from /home/claude/prism_src/backs on the 12-02 work machine, a different
  machine from this one), this machine's files (/home/claude, /tmp, the chat's uploads: 82 files and two zips, none
  is a back sheet), past chats (nothing). His computer (bridge) and Chrome were not reachable. Asked him to attach
  them; the arms (back_arms.py) are left as they are until then. Day-42 review: what "pose 1" is (poses42.png).
  **Found and committed (2026-12-09 22:36, "You didn't provide them to me in GitHub when I gave them too you"):** the
  14 sheets were still on the 12-02 work machine; now in graphics/prism/sources/back_sheets/ (README there says which
  sheet makes which outfit). outfit_backs.py run on that folder rebuilds every pc_data/prism/backs picture byte for
  byte (Calem, Hilbert, Hilda, Nate, Rosa match backs_before_arms/, i.e. before back_arms.py).

## Work machine archive (2026-12-09)

Everything that was only on the 12-02/12-03 work machine is in `docs/work_machine_archive/` (also on the qa branch):
review pages with all their pictures, pictures and videos sent in chat, Brennan's uploads, the source packs, scripts,
test plans and notes, unsaved code changes. Start with its README.md.

- 2026-12-10 (day-42 answers): **back-picture arms from the originals** - graphics/prism/sources/back_sheets/ (put in
  GitHub by the other session 2026-12-09 22:38) has the Black/White and Black 2/White 2 sheets; their panels keep the
  standing arm as loose pieces right of the poses. tools/prism/back_arms.py rewritten: Hilbert/Hilda = upper arm +
  forearm-with-fist pieces, Nate/Rosa = one hanging-arm piece; placed by rules fitted on Hilbert against Tebited15's
  Calem (Hilbert's pose with that arm put together): upper arm top at row 51, its top right on the body's side, behind
  the body; forearm's top on the upper arm's bottom, 1 px left. Rosa's arm in front of her twin tails except its open
  top. Calem keeps his see-through gap (his artist's arm). **Start standing** (day-42 "A"): prism_bw.c PlayerBack no
  longer moves Hilbert/Hilda/Nate/Rosa to pose 2. Tests tools/prism/tests/t_d43_back_<outfit>.txt (slide-in every 4
  frames).
- 2026-12-10 07:23 (day-43 boxes): back_arms.py draws the arm pieces in front of the body (their tops in the
  shoulder, as Calem's arm comes out of his), not behind; the body's side for placing them now skips hair and the
  outlines next to it (Rosa's arm was placed on her twin tail, now at her shoulder: X 6 -> 16).
- 2026-12-10 07:32: day-44 review - the back-picture arms are approved ("These look good now."). No boxes left open
  from days 39-44 (popup with names, Color 1/2 on every outfit, Calem/Serena field move, Serena's back hair, arms on
  Hilbert/Hilda/Nate/Rosa's pose 1, those four start battles standing).
- 2026-12-10 07:54 status (Brennan: "Anything else left on project prism?"): P0-P6b done; left: **P7 full check**
  (every species in battle, menus, summary, Pokedex; 1080p/1440p/4K) -> Brennan's OK -> merge into polish and
  publish (only when he says). Raised with him: the Outfit Case colours on every Black-White outfit (day 39) reverse
  his 12-03 "The only one that needed to be changed was Calems to the grey. Everyone else's stays whatever color they
  were before." - newest kept, asked to confirm. Packaging note: build/prism/gen5 must be refreshed from pc_data/prism
  (tools/prism/bw_fetch.sh) before any package - on 12-09 it still had the 12-03 back pictures.
- 2026-12-10 07:57 Brennan: "Do the full check. Go with day 39 change colors on every outfit" -> DECIDED: Color 1/2
  recolouring on every Black-White outfit stays (ow_layers.py/back_layers.py RECOLOUR = all). P7 started.
- 2026-12-10 P7 FULL CHECK done (review day 45, artifact 6293dc6f-d6dd-43a2-b159-11f24038f816):
  data: 1572 species, 1571 named (SPECIES_LUGIA_SHADOW has no species data - accepted), 6676 files, 0 missing,
  0 unreadable after the Unown F fix (prism_bw_names.h x~unown_f - its back/back-shiny were looked up as unown-of);
  cries 1159 mapped (build/prism/cries made from docs/work_machine_archive/prism_source_packs/cries_dl).
  Battle: every species as wild foe (Lv2) and player lead, bren_2d.cfg, 1920x1080; WJPC_PRISM_LOG=1 "[prism] MON
  species N back B ... -> stem" / "LOADFAIL path" lines: 0 NONE/NONAME/EMPTY/LOADFAIL. Trap abilities (Diglett,
  Wobbuffet, Magnemite...) foe vs Gastly + lead vs Wurmple; Zorua/Zoroark backs with every party slot the same species
  (Illusion); Minior cores show as meteor and Xerneas turns Active in battle (game rules; their files checked).
  Shiny backs 24 sampled OK. Menus/scenes OK: Pokedex, summary, evolution, hatch, HoF, trade, PC, starter, field
  move, E4 VS (Sidney/Drake), double, 3D/2D wild. 2560x1440 and 3840x2160: wild 3D/2D, double, summary, dex, field
  move OK. Test notes: quick run (L) is a real Run and can fail - foe Lv2; tools/prism/tests/t_e4_vs.txt needs TID
  filled in (trainer 261-264). Next: Brennan's OK, then the merge (only when he says).
- 2026-12-10 09:42 round (day-45 review, merge "B" = not yet): **battle Pokemon size/place.** Cause: a back picture was
  made as wide as the game's own sprite (k = game width / BW width: Onix 0.63, Moltres 0.50, Lugia 0.42 ... Bulbasaur
  1.6, Aipom 1.97) with its top on the game's top, and every picture was cut at the game's 64x64 box (Crobat's wings).
  Now prism_bw.c: every battle Pokemon's back at one size PRISM_BACK_SCALE 0.94 (the middle of the old sizes, so a
  Zangoose-sized back is unchanged), feet (bottom centre) on the game's sprite's bottom centre (always screen y 113,
  the text box); gba_easy_draw.c: a battle Pokemon's mask reaches gPrismOamGrow (PRISM_GROW 56 texture px) past its box
  on every side, so a big picture is not cut (fix along the way: tex_x/tex_y compared with the unsigned width, so the
  left/top growth was lost - now (int)width). Fronts keep their size (as tall as the game's), only no longer cut.
  Not grown: a move's copy of a battler on BG1/BG2 (still the 64x64 map area).
  f3 (shiny): every species has shiny front and back files; 38 are the same as the normal one - Minior meteor and
  Ogerpon (the games have it so), and Showdown's Castform rainy/snowy/sunny, Impidimp back, Butterfree Gmax back,
  Mega Clefable back (asked him whether to make those). Review day 46: c97ec352-e8cf-4dec-bb08-b01ab62d0cfe.
- 2026-12-10 10:41 round (day-46 answers): (1) "B" small ones bigger - test aid WJPC_PRISM_BACKMIN=N (a back at least
  N game pixels on its longer side); sizes 44/52/60 shown on day 47 for him to pick, default still 0 (one size).
  (2) "A" shiny: tools/prism/shiny_fill.py -> pc_data/prism/shiny (copied over build/prism/gen5 by bw_fetch.sh):
  Impidimp back, Gigantamax Butterfree back, Mega Clefable back from their shiny fronts' colour change; Castform
  rainy/snowy/sunny front+back from the game's own palettes of that form (Showdown's are the same or nearly).
  (3) f3: a back picture's highest point (any animation frame) no higher than the foe's HP box bottom: screen line 42
  single, 56 double (PRISM_BACK_TOP_*), pulled down under the text box when it would be. f1 NOTE (his words): if we ever
  want them "closer like the original sprites with the black/white option off" (today's backs are bigger), it is
  PRISM_BACK_SCALE in prism_bw.c - one number scales every Black-White back the same way ("reflect the same zoomed in
  sprite on black/white").
  Review day 47: ed1577b5-6401-4926-958c-b15e3576f72f (size choice A 44 / B 52 / C 60 / D keep; full battle check again: 0 missing).
- 2026-12-10 11:49 round (day-47 answers): size "B" -> PRISM_BACK_MIN 52 (a back's longer side at least 52 game px;
  WJPC_PRISM_BACKMIN still overrides for tests). Facing the camera: 132 Showdown "backs" are only the front flipped
  (Gen 9 and a few: Ogerpon, Tauros Paldea, Squawkabilly, Mega Dragonite/Victreebel...) - tools/prism/gen9_backs.py finds
  them (back frame == front frame mirrored) and puts the real back from Brennan's Gen 9 Pack
  (docs/work_machine_archive/downloads/gen9_pack_graphics/Pokemon/Back, Back shiny; 3x -> 1x) in
  pc_data/prism/gen9backs (+ index.txt, put in place of Showdown's lines by tools/prism/index_override.py in
  bw_fetch.sh); forms picked by hand (FORMS). HP box: single-battle line 42 -> 46 and a still's breathing (2 rows)
  counted. Double battles: a too-tall back is made smaller to fit between the foe HP boxes (line 56) and the text
  box instead of pulled down, and moved in from the left screen edge.
  Review day 48: fa62ceba-db40-4939-8111-8cbe597a0312 (full battle check again: 0 missing).
- 2026-12-10 12:42 round (day-48 notes): medium backs - size on screen of the longer side grows evenly from
  PRISM_BACK_MIN 52 (BW side <= PRISM_BACK_SMALL 40) to the one-size scale at PRISM_BACK_BIG (90 = choice A; B 110,
  C 130 shown; test aid WJPC_PRISM_BACKBIG). Doubles: a too-tall back made no smaller than PRISM_BACK_DOUBLE_MIN
  (0.75 = choice A; B 0.875 shown; test aid WJPC_PRISM_DMIN), the rest pulled down. Review day 49 (two questions):
  779d5072-b1ad-4b2c-80a6-1d78ed15d763.
- 2026-12-10 12:51 (day-49 answers): medium "C" -> PRISM_BACK_BIG 130 (he saw no difference between A/B/C - they are
  close: Butterfree's longer side ~64/65/66 game px); doubles "A" -> PRISM_BACK_DOUBLE_MIN 0.75 (as it was).
  Full battle check again: 0 missing. Review day 50 (merge question): 4158b283-3e81-4b29-9ef5-25d35418d0c8.
- 2026-12-10 13:3x ANIMATION TEST (nothing in the game changed): today Gen 1-5 animate (Showdown gen5 GIFs), Gen 6-9 and
  most forms are stills with the breathing. Sources found, both reachable through git (github.com/PokeAPI/sprites,
  sparse checkout; play.pokemonshowdown.com itself is blocked here): A = sprites/pokemon/versions/generation-v/
  black-white/animated (+back/) = Showdown "gen5ani": real BW for Gen 1-5, Smogon fan animations for Gen 6-9 (fronts
  ~all animated, backs: Gen 6 64/72, Gen 9 92/120 with >=8 frames); B = sprites/pokemon/other/showdown (+back/) =
  Showdown "ani", the 3D games' models (X/Y-S/V) for Gen 1-9 (Gen 9 106/120). Files by national dex number (forms
  10001+). Test: 10 Pokemon (Greninja, Talonflame, Sylveon, Decidueye, Mimikyu, Corviknight, Dragapult, Sprigatito,
  Gholdengo, Koraidon) packed with bw_pack.py into copies of gen5 (scratch gen5_A / gen5_B, canvases cropped to the
  frames' union), battle filmed at 1280x720, 30 fps -> review day 51 video (53a225d5-9125-4b49-a4d8-1b5df66a87ce).
  B needs its own back size (Corviknight's back flaps so high it is pulled under the text box). Waiting for his pick.
- 2026-12-10 16:22 (day-51 answer "A", Black-White style animations for all): DONE in tools/prism/bw_fetch.sh's last
  step. tools/prism/ani_map.py matches each still front picture of the gen5 folder to a PokeAPI file by name
  (tools/prism/pokeapi_pokemon.csv; a short hand list for names PokeAPI spells differently: Maushold four, Dusk
  Rockruff, Gmax Toxtricity/Urshifu, Mega Meowstic, Alcremie sweets, Minior, Zygarde-c3, Eevee starter, Totem Salazzle,
  Poltchageist/Sinistcha forms) -> pc_data/prism/ani_map.txt (794 matched). tools/prism/ani_fill.py puts in every
  animated file of the match (<id>, back/, shiny/, back/shiny/, female/ ...: 3203 pictures), packed by bw_pack.py
  and cut to what the frames use; they take the place of the stills, Gen 9 Pack backs included. Where PokeAPI's shiny
  animation is the same as the normal one (or does not read: shiny Origin Palkia), the shiny is made from a colour
  change: the other side's new pair, else the old still pair laid on the first frame (Pangoro front/back, Origin Palkia,
  Gmax Centiskorch). Checked by eye: for Honedge (front/back), Malamar (front/back) and Kubfu's back that came out in
  the wrong colours, so they keep their old Black-White still shiny (KEEP_STILL_SHINY in ani_fill.py) - asked him in
  the day-52 review. Armarouge/Ceruledge backs and Gmax Butterfree's back: no source has a different shiny (as
  before). Still stills (no animation anywhere): the CAP Pokemon (not real Pokemon, Showdown-only), Ogerpon's 4 Tera
  forms, Neutral Xerneas, Eternamax Eternatus's back, Dada Zarude's back, Spiky-eared Pichu's back.
  gen5 folder 88 MB -> 171 MB. Full battle check with the animations (1,571 species/forms at 1920x1080, p16): all
  loaded, 0 missing; review day 52.
- 2026-12-10 20:28 (day-52 review): q1 "A" - the five still shinies stay (done). Backs fixed in
  src/platform/prism_bw.c DrawOverlay: (1) feet on one line for every species - the bottom of the 64x64 frame of a
  sprite with no backPicYOffset (single battle: screen line 113, the top of the text box), not the game's own sprite's
  bottom, which the per-species offset moved under the text box (Chingling 13, Timburr 15) or left high (Smoochum);
  (2) an animated back's size and reach come from every frame together (new PrismAnim uty/uwid/uhgt) - sized by its
  first frame, Chingling (36 rows, arms swing to 61) was made too big and then pulled down - and it stands on the
  lowest point of any frame (new ufy; Milcery's bounce took it 7 rows under its first frame, under the text box); (3) a single battle's
  too-tall back is no longer pulled down under the text box: PRISM_BACK_PULL 0 game pixels, it is made smaller until it
  fits under the foe's HP box (test aid WJPC_PRISM_PULL=N; 10 and 20 shown in the day-53 review as a question).
  Battle check: the 20 trap species (Arena Trap / Magnet Pull / Shadow Tag) were shown against a Gastly lead with a
  second shot of their back against Wurmple; now one shot with their own back, then the foe is knocked out
  (battlerhp 1 1 after the first move) instead of running (/home/claude/scratch/p7/mkscripts.py). Tauros "too small":
  asked (day 53, back minimum size 52 / 62 / 72).
- 2026-12-10 21:38 (day-53 answers 1 "C", 2 "C"): PRISM_BACK_PULL 20, PRISM_BACK_MIN 72, and every single-battle
  back at least PRISM_BACK_DROP 8 game pixels under the text box's top ("lowered a bit more"; test aid
  WJPC_PRISM_DROP=N; 4 / 8 / 12 shown in the day-54 review). Doubles unchanged (the day-49 layout he OK'd).
  Chandelure (day-53 box "needs to be a big sprite ... okay to move it lower"): its own pull-down
  PRISM_BACK_PULL_CHANDELURE - full size took 32 and he said at 21:46 "too low ... a little higher", so 12 (test aid
  WJPC_PRISM_CPULL=N; 20 / 12 / 8 in the day-54 review).
  Battle check found Timburr, Tympole, Gurdurr sunk again (their animation lifts a log or hops high, and the
  pull-down for big ones took their resting body with it): the pull-down is now at most what the first frame is
  taller than the room under the HP box (at least the drop).
- 2026-12-10 22:51 (day-54 answers 1 "A", 2 "B"): PRISM_BACK_PULL_CHANDELURE 20, PRISM_BACK_DROP 8 kept. Trapinch/
  Aron "too big", Electivire "too small" (by picture size alone a 0.4 m Aron came out as big as a 1.8 m Electivire):
  the back's size is now also times (real height / 1.4 m) ^ PRISM_BACK_HPOW 0.25, kept between 0.75 and 1.25
  (gSpeciesInfo height; Tauros, 1.4 m, keeps the size he liked; test aid WJPC_PRISM_HPOW in hundredths; 0 / 25 / 60
  in the day-55 review). Double battles: only made smaller by it (the day-49 layout stays).
- 2026-12-11 09:11 (day-55 answer "B", "All These look good", no boxes): PRISM_BACK_HPOW 0.25 stays. Nothing left
  open on the battle backs. Next: his OK to merge prism into polish (asked again in the day-56 review; the day-50
  question was never answered). prism is 115 commits ahead of polish, polish 3 ahead of prism.
- 2026-12-11 09:14 (day-56 answer "A" - "Yes, merge Prism into polish now"): merged origin/prism into polish (no
  conflicts). docs/work_machine_archive (the 2026-12-09 work machine archive: 27,000 files of downloaded packs, old
  build outputs, QA scripts and review pages) is kept out of polish - it stays on the prism branch. Checked on the
  merged polish build: battles with Black-White on and off, a double battle, the 3D overworld with it on and off.
  Black-White stays an option (Options > Pokemon Sprites); its pictures and cries come from tools/prism/bw_fetch.sh and
  cries_fetch.sh (not in git) and tools/pc/make_package.sh puts them in the game folder when they are there.

## Project Prism - Change 1 (2026-12-11, Brennan's 12:25 message; review page a366e1be-e893-4519-ac9e-a378930b211b)
- [x] Battle end: Pokémon and trainer went back to the original sprites in the fade to black. FreeResetData_ReturnToOvOrDoEvolutions
  frees gBattleStruct and calls FreeBattleSpritesData (Prism_ResetAll) on the fade's first frame. Now FreeBattleSpritesData
  calls Prism_BattleFreeing: during a battle's fade the records stay (sLinger) and the trainer slide-in sprite ids are kept
  (TrainerSid) until the battle's screen is gone. Checked: pictures stay to black; overworld and the next battle fine.
- [x] The Sprites (Now / Black-White) row moved from Settings > Speed to Settings > Looks ("3D, lighting"), under 3D Battles.
- [x] Nurse Joy shorter: tools/prism/people_ow.py NURSE_CUT (Nurse 31 -> 27 rows, NurseFrlg 29 -> 26), hicolor tiles rebuilt.
- [ ] Our Pokémon too high (3D battle, his cfg): question 1 on the review - today / 8 px lower / 16 px lower (WJPC_PRISM_DROP 8/16/24).
- [ ] Important sprites on ordinary trainers: only Poké Maniac (Maniac, PokeManiacFrlg) uses Cheren (DiegoWT trRival01).
  Battle pictures and map trainers checked: none. Question 2: Backpacker / Breeder / Emerald sprite.

## Project Prism - Change 2 (2026-12-11 13:45 answers; review page 7b2f0a83-e4d3-44fb-8e4c-607816f61cce)
- [x] Our Pokémon 8 px lower: PRISM_BACK_LOWER 8 on every single-battle back after the drop/pull-down (doubles unchanged).
- [x] Settings: Sprites row "Emerald / Black-White" (narrow font: in the normal font the words ran together); Speed keeps
  Game Speed, Battle Speed, Fast forward, Fast fwd button; Frame and every New / Classic row moved to Looks.
- [x] Poké Maniac: his sheet (graphics/prism/sources/sheets/18_From_Brennan_day58, tools/prism/maniac_sheet.py): overworld
  Maniac + PokeManiacFrlg at 1x (22 px), battle t~pokemaniac(_frlg) 80x80. Question: the Emerald Maniac sprite is shared
  by 7 Bug Maniacs and 3 Collectors - all wear it now.
- [x] Nurse Joy: Change 1's picture never reached the game - build/assets/... converted copies are not remade by
  Makefile.pc (docs/KANTO_TASKS.md). people_ow.py now remakes them with gbagfx; every Prism asset checked by content:
  only Nurse, NurseFrlg, Maniac, PokeManiacFrlg were stale. Nurse now 24 px (NurseFrlg 23); question: 24 / 22 / 20.

## Project Prism - Change 3 (2026-12-11 16:39 answers; review page 0ad367fb-5640-431c-8402-04248d02dbc9)
- [x] Bug Maniacs and Collectors get their own Black-White sprites (brawlzilla's, his sheets in
  graphics/prism/sources/sheets/18_From_Brennan_day58); Poke Maniacs keep his costume. Emerald shares one Maniac sprite,
  so Prism gives those trainers its own graphics ids PRISM_GFX_BUG_MANIAC 0xD00 / PRISM_GFX_COLLECTOR 0xD01 (above the
  OBJ_EVENT_GFX_VAR ids, below Tandem's 0xE00; include/constants/event_objects.h untouched - ARIA's claim):
  event_object_movement.c Prism_TrainerGfx (by trainer class, at spawn and when the sprite is made), the 3D stand-ins
  (voxel_entities.c), battle_tower.c facility classes (Frontier, Trainer Hill, apprentices; apprentice.c and
  frontier_util.c gfx locals u8 -> u16). With Black-White off they are Emerald's Maniac.
- [x] tools/prism/people_assets.py: remakes build/assets' converted people pictures - run AFTER hicolor.py (made before
  it, every Black-White person was see-through: caught in testing, never shipped).
- [ ] Question: the 24 townspeople with the Maniac sprite (costume / Backpacker / Emerald / other).
- [ ] Open: the Poke Maniac costume looked grey in a few spots (Wyatt on Route 113; Derek and Edwin before Change 3);
  its palette (npc_4, tag 0x1106) and tiles are right in the game; green on Route 114, Mt. Pyre, Oldale. Not found yet.

## Project Prism - Change 4 (2026-12-11 17:27 answer; review page 907624cb-4e14-433d-b548-7806a121440c)
- [x] His costume only on Poke Maniac trainers (Hoenn: Emerald Maniac sprite, PRISM_GFX_POKEMANIAC 0xD02; Kanto: FireRed
  Poke Maniac sprite, PRISM_GFX_POKEMANIAC_KANTO 0xD03; Frontier facility class too). The shared sprites themselves are
  Emerald's/FireRed's again: 24 Hoenn townspeople, 2 contest rivals, 6 Burglars, Graphic Artist, Metronome tutor, Super Nerd.
- [ ] Their own Black-White sprites: proposals in docs/qa/prism_change4_proposals.txt (number|place|role|DiegoWT sheet),
  waiting for his check. Then: per-person Prism graphics ids by map + local id (and contest rivals with number 13's).
- [x] voxel_entities.c: a sprite's 3D picture is decoded again when how many of its tiles have full-colour pixels changes
  (HiColorTiles; a still person kept a 16-colour first frame). Wyatt green 4/4.
- [ ] Open: Steve (Route 114) still grey in some runs, green in others.
- [x] tools/qa/skycheck.py + README: pictures every 1500 frames after a warp, the first at 0% sky.

## Project Prism - Change 5 (2026-12-11 19:29 answer; review page ba67adaa-6508-42db-be69-fbe6ba99770c)
- [x] 26 townspeople get their own Black-White sprites (numbers 1-18, 20-27 of docs/qa/prism_change4_proposals.txt;
  #25 NPC01 and #26 trArtist replace single-direction performers, #11 trDancer). Ids PRISM_GFX_TOWN_* 0xD10+ in
  src/data/object_events/prism_townsfolk.h (written by tools/prism/people_ow.py), placed by map + template x,y;
  Burglars by trainer class BURGLAR_FRLG. Checked in game, fully loaded: Oldale, Mauville, Slateport, Fossil, Frontier,
  Cinnabar Burglar, Celadon.
- [x] #28: his pick "A", trScientist_M (TownScientistM; Change 6).
- [ ] #19: "D" - other suggestions: Change 6 shows five unused Black/White NPCs from Barubary's Black/White sheet
  (BWF blocks A (288,160) B (512,288) C (224,416, 3-col) D (832,544) E (864,160)). A web search found nothing in style;
  he can attach one.
- [x] Contest rivals Milo and Corbin: "B" - keep the Emerald sprite (no change).
- [ ] Open: Steve (Route 114) grey costume in some runs.

## Project Prism - Change 6 (2026-12-11 19:54 answer; review page cba9b5f7-d0e7-4c41-84b9-0d765ef8933f)
- [x] #28 Two Island Super Nerd -> trScientist_M, checked in game (fully loaded).
- [x] #19: his pick "A" (Change 7): TownBlueShirtMan, BWF2 block (288,160), checked on Route 116.
- [ ] Open: Steve (Route 114) grey costume in some runs.

## Project Prism - Change 7 (2026-12-11 20:09 answer; review page 90b41e4d-0d31-41bb-8c77-ba44d02faf6a)
- [x] #19 Route 116 glasses man -> Black/White man in a blue shirt (Barubary's Black/White sheet). All 28 done.
- [x] His question "is this map kanto? ... not 3D at all?": answered (Kanto 3D is ARIA's K7, not built yet).
- [ ] Open: Steve (Route 114) grey costume in some runs.

## Project Prism - Change 8 (2026-12-11 20:14 answer; review page a05ae308-14c4-4ec9-888e-d125e172a461)
- [x] #19 "a little shorter": 29 -> 25 px (NURSE_CUT (2, 2): 2 rows from the head, 2 from the legs), checked on Route 116.
  2026-12-11 20:17 he said "yes thats good".
- [ ] Open: Steve (Route 114) grey costume in some runs.

## Project Prism - Change 9 (2026-12-11 20:18 "check those 2 thigns that are open"; review page 03d6db3e-3fd8-4241-b717-03a6529419cd)
- [x] Steve (Route 114) grey costume: 6 runs / 18 pictures with the current build (3 run.sh, 3 run_plain.sh = his settings,
  build thread on; 2 s to 75 s after arriving) all in colour. The Change 4 HiColorTiles re-decode covers him; gr1-gr4 were older.
- [x] Frontier / Trainer Hill Bug Maniacs and Collectors: gTowerMaleFacilityClasses gives PRISM_GFX_BUG_MANIAC/COLLECTOR to
  GetBattleFacilityTrainerGfxId (Tower/Pyramid/battle rooms, VAR_OBJ_GFX_ID_*) and FacilityClassToGraphicsId (Trainer Hill).
  Checked in game: test script "state var 0x4010 0xD00|0xD01" + warp to Mossdeep Game Corner B1F (an OBJ_EVENT_GFX_VAR_0
  object, no map script) - Prism on: brawlzilla's sprites; off: Emerald's Maniac. Trainer Hill has one: Coleman (Collector,
  Variety 2F); no Bug Maniacs.
- 2026-12-11 20:28 he OK'd both ("good", "looks fine"). Prism Changes 1-9 all done.

## Project Prism - Change 10 (2026-12-11 22:31: battle sprites cut off when a Pokemon moves during a move)
- Brennan: "whenever battling pokemon, using moves whenever the pokemon moves forward cuts off the sprites ... my idea is
  the moveset has a box around it or the pokemon sprites when moving forward that box shows over the other pokemon".
- Found (wild Bulbasaur's Struggle on Zangoose, frames every 2): a move that moves a Pokemon (monbg: Struggle, Tackle,
  Fury Cutter ...) draws it as a copy on BG1/BG2; its Black-White picture showed only where no other Pokemon's box was in
  front - and every Pokemon's box reaches PRISM_GROW (56) past its 64x64 for the big pictures, so the foe's box covered
  Zangoose's right side: cut along that box's edge (Brennan's guess was right). Also the copy's own mask was its 64x64.
- Fixed: prism_bw.c Prism_DrawOverlay - a BG copy's picture may show inside the boxes of replaced sprites in front, as
  the sprites' pictures do (WJPC_PRISM_BG_UNDER_BOXES_OLD=1: as before); gba_easy_draw.c - round the copy, as far as a
  sprite's mask reaches, where its BG shows nothing (see-through or hidden by a window) the picture may show
  (WJPC_PRISM_BG_BOX=1: the box only). Frames without a copy unchanged pixel for pixel. Review "Project Prism - Change 10".
- 2026-12-12 00:35 Brennan on the review: "good job". Prism Changes 1-10 all done.
