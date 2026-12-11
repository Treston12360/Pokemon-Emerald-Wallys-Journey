# Project Prism - credits

Every sprite, animation and sound brought into the game by Project Prism is listed here with its source, its artists
and its terms, before it is used. Pokémon and its characters are property of Nintendo, Game Freak, Creatures and
The Pokémon Company; Wally's Journey is a free fan game.

Nothing reaches players until the whole project is finished and Brennan OKs it (docs/PRISM_TASKS.md, rule 1).

## Battle Pokémon (Options "Pokémon Sprites: Black-White") - P2
- **Pokémon Showdown's Black/White sprites** (github.com/smogon/sprites `src/sprites/gen5`, pinned commit in
  tools/prism/bw_fetch.sh). #1-649: Pokémon Black/White's own sprites (Nintendo/Game Freak). #650 on: the Smogon
  Sprite Project's Black/White-style sprites by community artists (Gen 9 fronts KingOfThe-X-Roads, backs kyledove;
  every other artist in the Smogon Sprite Project credit charts). Smogon: "free for non-profit use", credit required.
  Not in git (85 MB): fetched when the game is packaged.

- **The Black-White style animations of the later Pokémon and forms** (Brennan 2026-12-10, day-51 answer "A"; not in
  git, fetched by tools/prism/bw_fetch.sh at a pinned commit): **PokeAPI/sprites** (github.com/PokeAPI/sprites,
  sprites/pokemon/versions/generation-v/black-white/animated, the same files as Pokémon Showdown's "gen5ani"): front,
  back, shiny and female animations. #1-649 are Pokémon Black/White's own; #650 on and the new forms are the **Smogon
  Sprite Project**'s animated Black/White-style sprites by community artists (credit charts:
  https://www.smogon.com/forums/threads/sword-shield-sprite-project.3647722/ and the X/Y, Sun/Moon and
  Scarlet/Violet sprite project threads; artist per sprite in the sheet
  https://docs.google.com/spreadsheets/d/1acgzAjh0dnFRQnjZu8kSjS177rKCzpFfEHRLtwuuXRU). Same terms: non-profit use,
  credit the artists.

- **The 123 species and forms Showdown has no picture for** (Brennan 2026-12-02, day-2 review; in git:
  pc_data/prism/pokemon, made by tools/prism/missing_fill.py; list: docs/prism_reports/2026-12-02_missing_online.md):
  - 112 from **PokeAPI/sprites** (github.com/PokeAPI/sprites, sprites/pokemon/versions/generation-v/black-white):
    spiky-eared Pichu, 54 Alcremie sweets/creams, female Oinkologne (front only), Pawmo, Naclstack, Wattrel,
    Toedscruel, Rellor, Rabsca, Farigiraf, Poltchageist (one picture for both forms), Iron Crown and 46 Megas.
    PokeAPI's README: above #650 these are "custom sprites designed by the Smogon community" (Smogon Sprite Project:
    https://www.smogon.com/forums/threads/sword-shield-sprite-project.3647722/; artist per sprite in the sheet
    https://docs.google.com/spreadsheets/d/1acgzAjh0dnFRQnjZu8kSjS177rKCzpFfEHRLtwuuXRU). Same terms as Smogon's:
    non-profit use, credit the artists.
  - Furfrou's 9 trims and Mega Zygarde from **Generation 9 Pack v3.3.8** for Pokémon Essentials (compiled by
    Caruban; Eevee Expo resource 1101 / PokéCommunity thread 527398; Brennan downloaded it and sent it 2026-12-02).
    Its Credits.txt: Gen 6 Pokémon sprites (Furfrou) - "All Contributors To Smogon X/Y Sprite Project"; PLZA sprites
    (Mega Zygarde) - "Caruban, ace_stryfe, KingOfThe-X-Roads, camiloveso, Mak"; Gen 8/9 resized sprites -
    http404error; full list https://docs.google.com/spreadsheets/d/1T-KC-4XDOeFKq0Z6tfN6Sz4JIlpaK7B8A0lbmBg9fNY.
    Terms on its page: "please give the properly credit". The pack's 2x/3x pictures are shrunk back to 1x (exact).
  - (Shadow Lugia: taken out again 2026-12-02 22:38 - "remove shadow lugia as he is not available." - not in the game.)
  - Female Oinkologne's back and shiny back: "Oinkologne Female gen 4 styled back" by **FishyTheMedic** (DeviantArt):
    "Free to use, credit appreciated." (drawn at 2x, halved). PokeAPI had only her front.

## Pokémon cries (the same option) - P4 (Brennan 2026-11-29: "Showdown's for all")
- **PokéAPI cries, "latest" set** (github.com/PokeAPI/cries `cries/pokemon/latest`, pinned commit in
  tools/prism/cries_fetch.sh): the cries as played by Pokémon Showdown (the repository also names Veekun and The
  Sounds Resource as sources). Its terms: "All audio files contents within are Copyright The Pokémon Company";
  the repository itself is CC0 1.0. Which cry each of the game's cries gets: tools/prism/cry_names.py, report
  docs/prism_reports/2026-12-01_cries.md. Not in git (19 MB): fetched when the game is packaged.
- **stb_vorbis** (Ogg Vorbis decoder, src/platform/stb_vorbis.h = nothings/stb `stb_vorbis.c` v1.25, commit 6b5799ba):
  Sean Barrett and contributors; public domain / MIT (its own text at the end of the file). MP3 cries are decoded by
  dr_mp3, already in the game for its MP3 music.

## Trainer battle pictures (the same option) - P5
Every picture, its file, artist and terms: docs/prism_reports/2026-12-01_trainer_picks.md. By source:
- **Pokémon Black/White and Black 2/White 2** (Nintendo/Game Freak) via smogon/sprites `canonical/trainers/gen5`:
  Hoenn leaders, Tate and Liza, Wallace, Steven, and same-class pictures for the other jobs.
- **Pokémon Black 2/White 2's own trainer sheet**, ripped by redblueyellow (The Spriters Resource, "No credit
  needed."): Brock, Misty, Lt. Surge, Erika, Sabrina, Blaine, Giovanni, Janine, Blue, Lance, Red.
- **Pokémon Diamond/Pearl, HeartGold/SoulSilver** (Nintendo/Game Freak) via smogon/sprites `canonical/trainers/gen4`:
  Koga, Bruno and older jobs.
- **Fan-made Black/White style** via smogon/sprites `noncanonical/trainers` (Smogon sprite project, free for
  non-profit use, credit required): Wally, Sidney, Shelly, Anabel.
- **Kyledove - "ORAS Trainer Class Sprites"** (Eevee Expo resource 853; Male Ace Trainer by **Hyo**): 45 Hoenn jobs.
  Terms: credit; "please do not edit/recolour/splice my sprites" - used as they are.
- **duncapham** (DeviantArt; Drake's base by **IceJkai**): Drake, female triathletes (bike, running), old couple,
  crush girl, crush kin, cue ball, engineer, gamer, painter, rocker, tamer. "It's free to use, but remember to credit me".
  Crush girl and cue ball: their plain background made see-through (Brennan 2026-12-02), the figures unchanged.
- **Pokémon Showdown's trainer sprites** (artists from Showdown's sprites/trainers index; "Credit must be given to the
  appropriate artist if used elsewhere. DO NOT EDIT without permission." - used as they are): **kyledove** (Magma
  grunts, Tabitha, Matt, Hex Maniac, the six Frontier Brains Brandon, Greta, Lucy, Noland, Spenser, Tucker; Archie
  (archie-usum), May and May's R/S outfit (may-e), Prof. Oak (oak), Channeler (channeler-lgpe), Leaf (leaf-masters)),
  **hyo-oppa** (Maxie; Brendan and Brendan's R/S outfit (brendan-e)), **Brumirage** (Phoebe; Lorelei (lorelei-lgpe),
  Agatha (agatha-lgpe)), **Grapo** (Glacia); Sis and Bro (official).
  Brennan 2026-12-02: he has the OK from Kyledove and Showdown to animate their trainer pictures.

## Player battle back pictures (the same option) - P5 (Brennan 2026-12-02: question 6 "Let's try and find back
## pictures for the player outfits"; "show them again" for Nate and Rosa)
All made by tools/prism/outfit_backs.py -> pc_data/prism/backs/p~<outfit>.png from sheets Brennan sent 2026-12-02;
pixels untouched except where a sheet came saved as JPEG (cleaned: background off, colours snapped back; nothing drawn).
- **Nate, Rosa**: Pokémon Black 2/White 2 "Trainers (Back)", ripped by **redblueyellow** (The Spriters Resource):
  "Ripped by redblueyellow. No credit needed." (credited anyway).
- **Hilbert, Hilda**: Pokémon Black/White "Trainers (Back)", ripped by **Barubary** (The Spriters Resource): "No need
  for credit, but don't claim as your own."
- **Lyra, Lucas, Dawn**: Pokémon HeartGold/SoulSilver "Trainers (Back)", ripped by **MufasaKong** (The Spriters
  Resource): "No credits needed." (Lucas and Dawn: their Diamond/Pearl backs, on the same sheet.)
- **Serena** (Sprites on Black-White only - Brennan 2026-12-02: "use it only for Black/White"): "Serena sprite GBA" by
  **DestvoL** (DeviantArt; "back sprite from Ayrafeneres"); JPEG copy - cleaned.
- Not used any more (Brennan 2026-12-02, day-4 review, kept the game's own back sprites): Ethan (MufasaKong's
  HeartGold/SoulSilver sheet), Brendan ("Brendan Back Sprite BW Style" by Wolfang62), May ("Pokemon BW- May Trainer
  Back" by luckygirl88).
- **Calem**: "Pokemon Trainer Calem By Tedbited15 Updated" (DeviantArt): overworld and trainer sprites by **tedbited15**,
  the battle (back) and VS sprites added by **MohammadAtaya**; "Give credit to tedbited15 if used."
- **Elio**: "Pokémon Ultra Moon" Elio sheet by **JrFort** (signed on the sheet); the copy sent was JPEG - cleaned.
- **Selene**: "Pokémon Sun/Moon Trainer Moon Sprite" by **Mid117** (DeviantArt): "Made by Mid117. Give credit if used."
  (row with dark hair and light skin, as the game's Selene front).
- **Victor**: "Victor Sprite Pokemon GBA" by **Zatozhi** (DeviantArt): "trainer victor sprite by mid117 backsprites and
  ow sprites by me" - the back pictures are Zatozhi's; JPEG copy - cleaned.
- **Gloria**: "Female trainer backsprite" by **paradigmi** (DeviantArt): "Feel free to use and edit." (an edit of
  Black 2/White 2's female back; 4 frames drawn at 2x, halved). Brennan 2026-12-02: "for gloria, use one that hasnt
  been used."
- **Red**: EBDX's Red back (Elite Battle: DX, Luka S.J. et al.; the Black/White-style Red by **Tebited15**, "RED pkmn
  black and white style": "the complete sprite sheet of red in B W style edited from the original sheet"); 5 frames
  drawn at 2x, halved. Brennan 2026-12-02 on the Red/Leaf backs: "whatever you think is best".
- Colours: Brennan 2026-12-03 09:03: "The only one that needed to be changed was Calems to the grey. Everyone else's
  stays whatever color they were before." So only Calem's back takes the Outfit Case colours (tools/prism/back_layers.py,
  RECOLOUR = {'calem'}, the same way the game recolours its own back sprites); every other back keeps its artist's
  colours. Nate, Rosa, Hilbert and Hilda stand at their second pose (ball raised) - Brennan 12-03: "Start them at the
  second pose".

- **Copycat** (trainer picture, P5): **Kimba616**, "HGSS Kris Sprites" (DeviantArt): "Anyone can use these however
  they'd like, but please please please! Give me credit!" - the small full-body picture, cleaned (the copy sent was JPEG). Brennan 2026-12-02: "use the far left trainer sprite for the Foe for Copycat".
- **Sis and Bro (Kanto)**: the Ruby/Sapphire/Emerald Sis and Bro sprite (Nintendo/Game Freak; Brennan's credit link:
  Bulbapedia's "Sis & Bro (Trainer class)" page) - pixel for pixel the game's own Hoenn Sis and Bro picture.
- **Swimming triathlete (female)**: the 80x80 swimmer Brennan sent 2026-12-02 21:01, taken as Showdown's swimmerf-gen6
  by kyledove (asked to confirm).

## Player overworld sprites (the same option) - P5 (Brennan 2026-12-02: "Yes use the DiegoWT, start on those don't drop a color")
- **DiegoWT** - "OW PACK v2" (DeviantArt 951055802): "B2W2 Protagonists" - Nate and Rosa walking, running, bike,
  surfing and field-move frames; "BW Protagonists" - Hilbert's and Hilda's surfing and field-move frames
  (graphics/prism/ow, made by tools/prism/ow_diegowt.py: shown at the DS's own size, frames put in the game's order,
  colours unchanged). Terms: "Please, don't forget to give the proper credits, even if you are just using parts of my
  Overworlds to make yours." Based on Pokémon Black/White and Black 2/White 2 (Nintendo/Game Freak).
- **Hilbert and Hilda walking, running and bike**: Pokémon Black/White's own "Hero (M/F) Overworld" sheet, ripped by
  **Barubary** (The Spriters Resource): "No need for credit, but don't claim as your own." (Brennan 2026-11-29:
  "official Black/White sheets".)
- **Elio and Selene**: DiegoWT's "Sprite Pack - Elio" and "Sprite Pack - Selene" (DeviantArt; commissioned by
  roguewind22) - walking, running, bike, surfing and field move.
- **Lucas and Dawn** (Platinum look - Brennan 2026-11-29 "Platinum look"): Zygoat's "ALL Lucas and Dawn Sprites" pack
  (Eevee Expo), overworlds ripped and formatted by **PurpleZaffre** (pack credits: PurpleZaffre, Mr. Gela, Zygoat) -
  NPC_199_Lucas / NPC_202_Dawn: walking, running, bike, surfing, field move.
- **Victor and Gloria** walking (classic clothes): DiegoWT's "Pokemon Trainer Victor" / "Pokemon Trainer Gloria"
  (DeviantArt; commissioned by Gavin Torem). Running, bike, surfing and field move stay the outfits' own sprites
  (Brennan 2026-11-29: "Mix new + today's").
- **Calem and Serena** walking and running (and Calem's bike): **tebited15**, "Pokemon Trainer Calem Overworld" ("Credit
  please") and "Pokemon Trainer Serena Overworld" ("Give credit if use"), DeviantArt; the rest stays the outfits' own.
- Colours: only Calem's overworld takes the Outfit Case colours (tools/prism/ow_layers.py, RECOLOUR = {'calem'});
  every other set keeps its artist's colours (Brennan 2026-12-03 09:03, as for the backs above).
- **Fishing** (Brennan 2026-12-03, day-7 "B"): from the same sheets as each outfit's walking - DiegoWT's OW PACK v2
  "B2W2 Protagonists" (Nate, Rosa), Black/White's own hero sheet (Barubary; Hilbert, Hilda), DiegoWT's Sun/Moon packs
  (Elio, Selene), Zygoat's pack / PurpleZaffre (Lucas, Dawn).

## Other overworld people (Brennan 2026-12-03, day-7 question 2 "B")
- 34 of the game's people (hikers, sailors, scientists, gentlemen, policeman, black belts, cooks, worker, clerks, old
  men and women, youngsters, lasses, beauties, little boys and girls, nurses) as their Black 2/White 2 look-alikes:
  The Spriters Resource, "Pokémon Black 2 / White 2 - Overworld - Overworld Entities" (Brennan's download, in
  graphics/prism/sources/sheets/5_SpritersResource_B2W2_Overworld_Entities). Sprites © Nintendo / Game Freak / The
  Pokémon Company. Credit: The Spriters Resource (Brennan 2026-12-03, day-9: "Just credit The Spriters Resource").
- **Steven**: kleinstudio, "Kymotonian Steven complete" (DeviantArt; sent by Brennan 2026-12-03, day-9 answer 2).
- **Swimmers in the water, cycling triathletes, biker (motorcyclist), twin**: DiegoWT's OW PACK v2 (trSwimmer_M/F,
  trCyclist_M/F, trMotorcyclist, trTwins) - Brennan 2026-12-03, day-9 answer 3 ("look for other sheets").
- **Gym leaders and stars** (Brennan 2026-12-03, day-9 question 1 "Both"; sheets he sent, in
  graphics/prism/sources/sheets/7_Leaders_from_Brennan): **PurpleZaffre** - Roxanne ("Hoenn Gym Leader Roxanne"),
  Wallace ("Commission - Champion Wallace"), Flannery ("Hoenn Gym Leader Flannery"), Juan ("Hoenn Gym Leader Juan")
  (free resources, credit PurpleZaffre); **brawlzilla** - Brawly ("Brawly Gen IV Overworld Sprites"); **aveontrainer** -
  Winona ("Winona"), Tate ("Tate"); **zeekeer** - Brock (FRLG anime-style overworld); **jikaroriginal** - Red ("Red
  Classic Version Overworld BW"); **pizzasun** - Giovanni ("Redesigned Giovanni Gen IV Sprite Sheet"); **x-5-4-5-2** -
  Lance ("Lance Overworld Sprite Sheet"). All DeviantArt.
- **57 more people** (Brennan 2026-12-03, day-9: "Build my best matches"): DiegoWT's OW PACK v2 - Claude's picks by
  look, listed in tools/prism/people_ow.py (BEST).
- **Calem fishing**: tools/prism/make_calem_fishing.py, Brennan's script (2026-12-03 23:12), run on the game's own Red
  fishing sprite (graphics/object_events/pics/people/red/red_fish.png).
- Received, not used yet (Brennan 2026-12-03 23:21; graphics/prism/sources/sheets/9_More_from_Brennan): The Spriters
  Resource "Black/White - Friendly Characters - Overworld Entities" (ripped by Barubary), bws2cool "Pokemon Overworld
  Sprites" (Blake's), Segesi "Hoenn Overworlds v3" (a compressed preview). Credit them if any is used.
- **2026-12-04 (Brennan's day-10 images, graphics/prism/sources/sheets/10_From_Brennan_day10):** PurpleZaffre - Norman
  ("Hoenn Gym Leader Norman"), Wattson ("Commission - Gym Leader Wattson"), Archie ("Team Aqua Boss Archie"), Maxie
  ("Team Magma Boss Maxie"), Lorelei ("Kanto Elite Four Lorelei"), Brawly ("Hoenn Gym Leader Brawly" - in place of
  brawlzilla's), Winona ("Commission - Gym Leader Winona" - in place of aveontrainer's). Prof. Birch: **wolfang62**
  ("Birch - Sprite Overworld", DeviantArt). Serena's fishing: tools/prism/make_serena_fishing.py on the game's Leaf
  fishing sprite, colours from tebited15's Serena.
- **2026-12-04 (day-11 answers):** PurpleZaffre - Tate ("Hoenn Gym Leader Tate"), Liza ("Hoenn Gym Leader Liza");
  **akizakura16** - Ninja Boy and Channeler ("Ninja Trainers", DeviantArt); Brock and the Team Rocket grunts: Brennan's
  JPEG images (IMG_6250, IMG_6262; artists not named), cleaned into PNGs by tools/prism/jpeg_sheets.py. Calem's and
  Serena's fishing: the official Black/White Hilbert and Hilda fishing frames (The Spriters Resource sheet already
  credited above), repainted in tebited15's Calem/Serena colours.
- **2026-12-04 (day-12):** **kleinstudio** - Wally ("Kymotonian Wally Complete"); Brendan ("Brendan Running", saved,
  not used yet - asked). Team Magma grunts (man, woman) and the Team Aqua grunt (man): Brennan's sheets (artists not
  named), cleaned from JPEG compression by tools/prism/jpeg_sheets.py. tools/prism/deblur_sprites.py: Brennan's script.
- **2026-12-04 (day-13):** **kleinstudio** - rival Brendan walking ("Kymotonian Brendan Complete") with "Brendan
  Running". Swimmers on land: built by tools/prism/land_swimmers.py from Brennan's body base (walk_body_base.png) and
  DiegoWT's water swimmers' heads, the way of Brennan's make_land_swimmers.py. The Spriters Resource - Pokemon Black
  2/White 2 "Overworld Entities" (asset 48049), saved for the Pokemon Center receptionists (asked which block).
- **2026-12-04 (day-14 list):** The Spriters Resource - Pokemon Black/White "Friendly Characters - Overworld Entities"
  (ripped by **Barubary**, "No need for credit, but don't claim as your own") - the bald old man (Mauville's five old
  men and Quinty Plump, tinted; the old man lying down), the deliveryman, the Pokemon Center counter lady. Leaf: Brennan's
  sheet (artist not named). Sitting boy: Brennan's make_bw_sitting_boy.py on the Black 2/White 2 youngster.
- **2026-12-04 14:02:** **ecto** - the Teachy TV host (Brennan's sheet, signed "ecto").
- **2026-12-04 14:34:** The Spriters Resource - Pokemon HeartGold/SoulSilver "Trainers Overworld" (asset 26955, ripped
  by **Dragoon**, "credit wanted but not needed") - the Teachy TV host (replaces ecto's, kept in the sources).
  **luckygirl88** - rival May ("Pokemon BW May Sprite Sheet", DeviantArt). **aveontrainer** - the Team Aqua grunt woman
  ("Aqua Grunt F", DeviantArt). The Trainer Tower man: The Spriters Resource B2W2 "Overworld Entities" (credited above).
- **2026-12-04 15:04:** Mom, the rival's mom, Sidney, Phoebe: Brennan's sheets (artists not named). The Game Boy kid,
  tubers, contest judge and Scott: Brennan's recipes on **DiegoWT**'s OW PACK v2 sets (credited above). Saved, not
  used: "YBW Pack Bases 1.8" (credit: Game Freak, **Yamirian**, **Horo**; modifications allowed with that credit) and
  "All Gen 5 Overworld Sprites" (ripped by **phyromatical**; all Pokemon).
- **2026-12-04 15:42:** the Team Aqua grunt woman: Brennan's second sheet (artist not named). Drake, Glacia and the
  Frontier Brains: Brennan's recipes on **DiegoWT**'s OW PACK v2 sets and Barubary's Black/White sheet (credited above).
- **2026-12-04 18:54:** the bug catchers: Brennan's recipe on DiegoWT's trYoungster. Blue, Lt. Surge, Sabrina, Misty,
  Erika, Janine, Blaine, Koga, Bruno: the HGSS "Trainers Overworld" sheet (**Dragoon**, credited above). Saved, not used
  yet: HGSS Lyra and Ethan (The Spriters Resource, ripped by **Dazz**, "Credit Not Required").
- **2026-12-06:** Ethan and Lyra (Outfit Case, Black-White option): HGSS overworld sheets, The Spriters Resource, ripped by
  **Dazz** ("Credit Not Required", thanks to PokeTex); Daisy from the HGSS sheet (**Dragoon**); Celadon beauties and the
  gym guide: **DiegoWT** trBeauty, trScientist_M; Cerulean picnicker: DiegoWT trBreeder_F recoloured.
- **2026-12-06 (day-21 marks):** more **DiegoWT** OW PACK v2 bases (trRival01, NPC41_2, NPC37, NPC45, trDepotAgent,
  trWaitress, NPC43, trJanitor, NPC07, NPC44, trSchoolKid_F, NPC05, trBenga, trWaiter), recoloured or edited by
  tools/prism/people_edits.py; the B2W2 Overworld Entities sheet (The Spriters Resource, credited above): the green-cap
  man (Mystery Gift deliveryman) and the chef's hat on the Kanto chef.
- **2026-12-07 (day-22 marks):** more **DiegoWT** OW PACK v2 bases (NPC02, NPC03, NPC04, NPC09, NPC11, NPC12, NPC14,
  NPC21, NPC25, NPC40, trLady, trTwins, trClerk_M0/M1, trRoughneck/_2, trBlackBelt, trSmasher, trArtist, trBattleGirl,
  trDoctor, trSocialite, trWaiter); Bill from the HGSS trainers sheet (**Dragoon**); Ruby/Sapphire Brendan and May from
  the walking sheets already credited (**kleinstudio**, **luckygirl88**), recoloured.
- **2026-12-07 (day-23 marks):** more **DiegoWT** OW PACK v2 bases (NPC23, trRival03, trSwimmer_M's head, trRoughneck's
  head); from the HGSS trainers sheet (**Dragoon**): the old woman, Brock and the Rocket grunt. The players' motions are
  built from sprites already credited: **kleinstudio**'s Brendan, the May strip, the Black-White Red and Leaf, and
  **Dazz**'s HeartGold/SoulSilver Ethan and Lyra bodies (tools/prism/players_bw.py).
- **2026-12-08 (day-24 marks):** from the HGSS trainers sheet (**Dragoon**, credited above): Mr. Fuji (the bald old
  man), the Captain and Prof. Oak; **DiegoWT** OW PACK v2 NPC22 (Boy 1). Swimmer (land) is NPC05's body with
  trSwimmer_M's cap (both **DiegoWT**).
- **2026-12-08 (day-29 marks):** Noland from two **DiegoWT** OW PACK v2 sheets (trScientist_M's body, trBreeder_M's
  head).
- **2026-12-08 (day-30 marks):** **DiegoWT** OW PACK v2 trSchoolKid_M (Anabel), trGymLeader08_2 (Tucker), trLass
  (Greta), trGymLeader03 (Brandon); the HGSS trainers sheet (**Dragoon**): Karen's block (Lucy) and the woman at
  (575,128) (Woman 4). Reference only (not in the game): the Emerald art of the Frontier Brains Brennan sent
  (Game Freak / Ken Sugimori), sheets/16_From_Brennan_day30.
- **2026-12-09 (P6b, made from sprites already credited):** the other outfits' acro bike, watering and decorating from
  their own Black-White frames (credits above per outfit); Calem's surfing and field move and Serena's bike, surfing
  and field move use **Dazz**'s HeartGold/SoulSilver Ethan and Lyra rips as the body, with their own heads (tebited15).
- **2026-12-09 (day-39 box):** Calem's and Serena's field-move throw frames (3-4) are now built on **DiegoWT**'s
  "BW Protagonists" Hilbert and Hilda field-move frames (credited above), recoloured to their clothes, with their own
  heads (tebited15).
- **2026-12-09 (day-40 boxes):** the arm on Hilbert's, Hilda's, Nate's and Rosa's standing back picture is cut from
  **Tebited15**'s Calem back (credited above), sized and recoloured to each (tools/prism/back_arms.py), on the
  Black/White (**Barubary**) and Black 2/White 2 (**redblueyellow**) back pictures.
- **2026-12-11:** Poké Maniac overworld and battle picture: Brennan's own sheet (artist not named). Bug Maniac and
  Collector overworld sprites: brawlzilla (DeviantArt), "Bug Maniac Overworld Sprites Revamped" (525681624) and
  "DPPt Collector Overworld Sprites Revamped" (525697540), the sheets Brennan attached.
