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

## Player overworld sprites (the same option) - P5 (Brennan 2026-12-02: "Yes use the DiegoWT, start on those don't drop a color")
- **DiegoWT** - "OW PACK v2" (DeviantArt 951055802), "B2W2 Protagonists": Nate and Rosa walking, running, bike,
  surfing and field-move frames (graphics/prism/ow, made by tools/prism/ow_diegowt.py: shown at the DS's own size,
  frames put in the game's order, colours unchanged). Terms: "Please, don't forget to give the proper credits, even if
  you are just using parts of my Overworlds to make yours." Based on Pokémon Black 2/White 2 (Nintendo/Game Freak).
