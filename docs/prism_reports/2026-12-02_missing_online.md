# Pokemon still without a Black-White picture: what was found online (2026-12-02)

Brennan 2026-12-02 (question 3): "Use pokemon showdown pictures where they fit with the pokemon that they should be with.
Try using something else on the rest of the ones you don't have. Try and find them online if able. Let me know what you
find. If there's a link send it and I will download and provide you them."

123 species and forms still have no Black-White picture after the 79 Showdown files found under other names were put in
(2026-11-29_bw_coverage.md). Found (nothing put into the game yet - Brennan picks first):

1. **PokeAPI/sprites** (github.com/PokeAPI/sprites, folder sprites/pokemon/versions/generation-v/black-white; on the work
   machine at /home/claude/sprites_dl/pokeapi, commit c0542f7). Its README: the folder holds the official Black/White
   sprites "on top of custom sprites designed by the Smogon community" - "The sprites with IDs greater than 650 are
   thus not official", sources: the Smogon thread https://www.smogon.com/forums/threads/sword-shield-sprite-project.3647722/
   and the sheet https://docs.google.com/spreadsheets/d/1acgzAjh0dnFRQnjZu8kSjS177rKCzpFfEHRLtwuuXRU (artists per
   sprite). 121 of the 123 are there (front, shiny, back, back shiny). 123 species looked for; 112 found as DS-style pixel art, 9 found but not pixel art, 2 not found.
   - Pixel art (hard edges, drawn like a DS sprite): spiky-eared Pichu, all 54 other Alcremie sweets/creams, female
     Oinkologne, Pawmo, Naclstack, Wattrel, Toedscruel, Rellor, Rabsca, Farigiraf, Poltchageist (one picture for both
     forms - the game's two pictures look the same too), Iron Crown, and 46 of the 47 Megas (several use more than
     16 colours - fine, the game draws them in full colour; Mega Clefable's wings touch the edge of its 96x96 picture).
   - **Not pixel art:** Furfrou's 9 trims (hundreds of colours, soft edges - shrunk 3D pictures, not DS-style).
   - Not there: Shadow Lugia, Mega Zygarde.
2. **Shadow Lugia** - "B/W Shadow Lugia & Primal Dialga Sprites (Updated)" by JoeTEStrikesBack (DeviantArt, 2012; seen
   on the mirror https://art.cleberg.net/post/joetestrikesback/B-W-Shadow-Lugia-Primal-Dialga-Sprites-Updated-338093481).
   Terms in its description: "Feel free to use these for whatever you'd like, just make sure to mention that I made
   them." Brennan to download (not reachable from the work machine).
3. **Furfrou's trims and Mega Zygarde** - not found as DS-style pixel art. Maybe in Eevee Expo's "Generation 9 Resource
   Pack [v21.1] (Updated with Mega Dimension contents)" (https://eeveeexpo.com/resources/1101, download on MediaFire;
   "PLZA sprites - Caruban, ace_stryfe, KingOfThe-X-Roads, camiloveso, Mak"; its terms: "please give the properly
   credit") - not checked inside (the work machine can't reach MediaFire); Brennan could download it and send it.
4. Also seen: KingOfThe-X-Roads' Gen 9 sheets on DeviantArt
   (https://www.deviantart.com/kingofthe-x-roads/art/Gen-9-Sprites-Pokemon-Scarlet-and-Violet-908341834; "credit if
   used - only for NON- PROFIT projects please") - the Gen 9 Pokemon above are already covered by PokeAPI's files.

Pictures: tools/prism/pokeapi_missing.py -> found_1..5.png (the game's own picture | PokeAPI's, 2x). Table:

| Species constant | PokeAPI file | What it is | Pictures there | Link |
|---|---|---|---|---|
| SPECIES_PICHU_SPIKY_EARED | 172-spiky-eared | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/172-spiky-eared.png |
| SPECIES_FURFROU_HEART | 676-heart | not pixel art (537 colours, 552 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-heart.png |
| SPECIES_FURFROU_STAR | 676-star | not pixel art (582 colours, 537 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-star.png |
| SPECIES_FURFROU_DIAMOND | 676-diamond | not pixel art (574 colours, 601 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-diamond.png |
| SPECIES_FURFROU_DEBUTANTE | 676-debutante | not pixel art (648 colours, 479 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-debutante.png |
| SPECIES_FURFROU_MATRON | 676-matron | not pixel art (592 colours, 509 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-matron.png |
| SPECIES_FURFROU_DANDY | 676-dandy | not pixel art (612 colours, 499 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-dandy.png |
| SPECIES_FURFROU_LA_REINE | 676-la-reine | not pixel art (591 colours, 558 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-la-reine.png |
| SPECIES_FURFROU_KABUKI | 676-kabuki | not pixel art (669 colours, 557 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-kabuki.png |
| SPECIES_FURFROU_PHARAOH | 676-pharaoh | not pixel art (668 colours, 562 soft-edge pixels) | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/676-pharaoh.png |
| SPECIES_ALCREMIE_BERRY_VANILLA_CREAM | 869-vanilla-cream-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-vanilla-cream-berry-sweet.png |
| SPECIES_ALCREMIE_BERRY_RUBY_CREAM | 869-ruby-cream-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-cream-berry-sweet.png |
| SPECIES_ALCREMIE_BERRY_MATCHA_CREAM | 869-matcha-cream-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-matcha-cream-berry-sweet.png |
| SPECIES_ALCREMIE_BERRY_MINT_CREAM | 869-mint-cream-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-mint-cream-berry-sweet.png |
| SPECIES_ALCREMIE_BERRY_LEMON_CREAM | 869-lemon-cream-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-lemon-cream-berry-sweet.png |
| SPECIES_ALCREMIE_BERRY_SALTED_CREAM | 869-salted-cream-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-salted-cream-berry-sweet.png |
| SPECIES_ALCREMIE_BERRY_RUBY_SWIRL | 869-ruby-swirl-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-swirl-berry-sweet.png |
| SPECIES_ALCREMIE_BERRY_CARAMEL_SWIRL | 869-caramel-swirl-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-caramel-swirl-berry-sweet.png |
| SPECIES_ALCREMIE_BERRY_RAINBOW_SWIRL | 869-rainbow-swirl-berry-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-rainbow-swirl-berry-sweet.png |
| SPECIES_ALCREMIE_LOVE_VANILLA_CREAM | 869-vanilla-cream-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-vanilla-cream-love-sweet.png |
| SPECIES_ALCREMIE_LOVE_RUBY_CREAM | 869-ruby-cream-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-cream-love-sweet.png |
| SPECIES_ALCREMIE_LOVE_MATCHA_CREAM | 869-matcha-cream-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-matcha-cream-love-sweet.png |
| SPECIES_ALCREMIE_LOVE_MINT_CREAM | 869-mint-cream-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-mint-cream-love-sweet.png |
| SPECIES_ALCREMIE_LOVE_LEMON_CREAM | 869-lemon-cream-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-lemon-cream-love-sweet.png |
| SPECIES_ALCREMIE_LOVE_SALTED_CREAM | 869-salted-cream-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-salted-cream-love-sweet.png |
| SPECIES_ALCREMIE_LOVE_RUBY_SWIRL | 869-ruby-swirl-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-swirl-love-sweet.png |
| SPECIES_ALCREMIE_LOVE_CARAMEL_SWIRL | 869-caramel-swirl-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-caramel-swirl-love-sweet.png |
| SPECIES_ALCREMIE_LOVE_RAINBOW_SWIRL | 869-rainbow-swirl-love-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-rainbow-swirl-love-sweet.png |
| SPECIES_ALCREMIE_STAR_VANILLA_CREAM | 869-vanilla-cream-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-vanilla-cream-star-sweet.png |
| SPECIES_ALCREMIE_STAR_RUBY_CREAM | 869-ruby-cream-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-cream-star-sweet.png |
| SPECIES_ALCREMIE_STAR_MATCHA_CREAM | 869-matcha-cream-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-matcha-cream-star-sweet.png |
| SPECIES_ALCREMIE_STAR_MINT_CREAM | 869-mint-cream-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-mint-cream-star-sweet.png |
| SPECIES_ALCREMIE_STAR_LEMON_CREAM | 869-lemon-cream-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-lemon-cream-star-sweet.png |
| SPECIES_ALCREMIE_STAR_SALTED_CREAM | 869-salted-cream-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-salted-cream-star-sweet.png |
| SPECIES_ALCREMIE_STAR_RUBY_SWIRL | 869-ruby-swirl-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-swirl-star-sweet.png |
| SPECIES_ALCREMIE_STAR_CARAMEL_SWIRL | 869-caramel-swirl-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-caramel-swirl-star-sweet.png |
| SPECIES_ALCREMIE_STAR_RAINBOW_SWIRL | 869-rainbow-swirl-star-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-rainbow-swirl-star-sweet.png |
| SPECIES_ALCREMIE_CLOVER_VANILLA_CREAM | 869-vanilla-cream-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-vanilla-cream-clover-sweet.png |
| SPECIES_ALCREMIE_CLOVER_RUBY_CREAM | 869-ruby-cream-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-cream-clover-sweet.png |
| SPECIES_ALCREMIE_CLOVER_MATCHA_CREAM | 869-matcha-cream-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-matcha-cream-clover-sweet.png |
| SPECIES_ALCREMIE_CLOVER_MINT_CREAM | 869-mint-cream-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-mint-cream-clover-sweet.png |
| SPECIES_ALCREMIE_CLOVER_LEMON_CREAM | 869-lemon-cream-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-lemon-cream-clover-sweet.png |
| SPECIES_ALCREMIE_CLOVER_SALTED_CREAM | 869-salted-cream-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-salted-cream-clover-sweet.png |
| SPECIES_ALCREMIE_CLOVER_RUBY_SWIRL | 869-ruby-swirl-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-swirl-clover-sweet.png |
| SPECIES_ALCREMIE_CLOVER_CARAMEL_SWIRL | 869-caramel-swirl-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-caramel-swirl-clover-sweet.png |
| SPECIES_ALCREMIE_CLOVER_RAINBOW_SWIRL | 869-rainbow-swirl-clover-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-rainbow-swirl-clover-sweet.png |
| SPECIES_ALCREMIE_FLOWER_VANILLA_CREAM | 869-vanilla-cream-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-vanilla-cream-flower-sweet.png |
| SPECIES_ALCREMIE_FLOWER_RUBY_CREAM | 869-ruby-cream-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-cream-flower-sweet.png |
| SPECIES_ALCREMIE_FLOWER_MATCHA_CREAM | 869-matcha-cream-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-matcha-cream-flower-sweet.png |
| SPECIES_ALCREMIE_FLOWER_MINT_CREAM | 869-mint-cream-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-mint-cream-flower-sweet.png |
| SPECIES_ALCREMIE_FLOWER_LEMON_CREAM | 869-lemon-cream-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-lemon-cream-flower-sweet.png |
| SPECIES_ALCREMIE_FLOWER_SALTED_CREAM | 869-salted-cream-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-salted-cream-flower-sweet.png |
| SPECIES_ALCREMIE_FLOWER_RUBY_SWIRL | 869-ruby-swirl-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-swirl-flower-sweet.png |
| SPECIES_ALCREMIE_FLOWER_CARAMEL_SWIRL | 869-caramel-swirl-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-caramel-swirl-flower-sweet.png |
| SPECIES_ALCREMIE_FLOWER_RAINBOW_SWIRL | 869-rainbow-swirl-flower-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-rainbow-swirl-flower-sweet.png |
| SPECIES_ALCREMIE_RIBBON_VANILLA_CREAM | 869-vanilla-cream-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-vanilla-cream-ribbon-sweet.png |
| SPECIES_ALCREMIE_RIBBON_RUBY_CREAM | 869-ruby-cream-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-cream-ribbon-sweet.png |
| SPECIES_ALCREMIE_RIBBON_MATCHA_CREAM | 869-matcha-cream-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-matcha-cream-ribbon-sweet.png |
| SPECIES_ALCREMIE_RIBBON_MINT_CREAM | 869-mint-cream-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-mint-cream-ribbon-sweet.png |
| SPECIES_ALCREMIE_RIBBON_LEMON_CREAM | 869-lemon-cream-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-lemon-cream-ribbon-sweet.png |
| SPECIES_ALCREMIE_RIBBON_SALTED_CREAM | 869-salted-cream-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-salted-cream-ribbon-sweet.png |
| SPECIES_ALCREMIE_RIBBON_RUBY_SWIRL | 869-ruby-swirl-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-ruby-swirl-ribbon-sweet.png |
| SPECIES_ALCREMIE_RIBBON_CARAMEL_SWIRL | 869-caramel-swirl-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-caramel-swirl-ribbon-sweet.png |
| SPECIES_ALCREMIE_RIBBON_RAINBOW_SWIRL | 869-rainbow-swirl-ribbon-sweet | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/869-rainbow-swirl-ribbon-sweet.png |
| SPECIES_OINKOLOGNE_F | 916 | pixel art | front | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/female/916.png |
| SPECIES_PAWMO | 922 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/922.png |
| SPECIES_NACLSTACK | 933 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/933.png |
| SPECIES_WATTREL | 940 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/940.png |
| SPECIES_TOEDSCRUEL | 949 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/949.png |
| SPECIES_RELLOR | 953 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/953.png |
| SPECIES_RABSCA | 954 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/954.png |
| SPECIES_FARIGIRAF | 981 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/981.png |
| SPECIES_POLTCHAGEIST_COUNTERFEIT | 1012 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/1012.png |
| SPECIES_POLTCHAGEIST_ARTISAN | 1012 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/1012.png |
| SPECIES_IRON_CROWN | 1023 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/1023.png |
| SPECIES_LUGIA_SHADOW | - | not in PokeAPI either |  |  |
| SPECIES_CLEFABLE_MEGA | 10278 | pixel art, 23 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10278.png |
| SPECIES_STARMIE_MEGA | 10280 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10280.png |
| SPECIES_MEGANIUM_MEGA | 10282 | pixel art, 24 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10282.png |
| SPECIES_FERALIGATR_MEGA | 10283 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10283.png |
| SPECIES_SKARMORY_MEGA | 10284 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10284.png |
| SPECIES_FROSLASS_MEGA | 10285 | pixel art, 26 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10285.png |
| SPECIES_EMBOAR_MEGA | 10286 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10286.png |
| SPECIES_EXCADRILL_MEGA | 10287 | pixel art, 22 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10287.png |
| SPECIES_SCOLIPEDE_MEGA | 10288 | pixel art, 20 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10288.png |
| SPECIES_SCRAFTY_MEGA | 10289 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10289.png |
| SPECIES_EELEKTROSS_MEGA | 10290 | pixel art, 22 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10290.png |
| SPECIES_CHANDELURE_MEGA | 10291 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10291.png |
| SPECIES_CHESNAUGHT_MEGA | 10292 | pixel art, 19 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10292.png |
| SPECIES_DELPHOX_MEGA | 10293 | pixel art, 37 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10293.png |
| SPECIES_GRENINJA_MEGA | 10294 | pixel art, 24 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10294.png |
| SPECIES_PYROAR_MEGA | 10295 | pixel art, 18 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10295.png |
| SPECIES_MALAMAR_MEGA | 10297 | pixel art, 34 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10297.png |
| SPECIES_DRAGALGE_MEGA | 10299 | pixel art, 20 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10299.png |
| SPECIES_HAWLUCHA_MEGA | 10300 | pixel art, 23 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10300.png |
| SPECIES_FLOETTE_MEGA | 10296 | pixel art, 17 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10296.png |
| SPECIES_BARBARACLE_MEGA | 10298 | pixel art, 17 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10298.png |
| SPECIES_ZYGARDE_MEGA | 10301 | not in PokeAPI either |  |  |
| SPECIES_DRAMPA_MEGA | 10302 | pixel art, 19 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10302.png |
| SPECIES_FALINKS_MEGA | 10303 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10303.png |
| SPECIES_HEATRAN_MEGA | 10311 | pixel art, 23 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10311.png |
| SPECIES_DARKRAI_MEGA | 10312 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10312.png |
| SPECIES_ZERAORA_MEGA | 10319 | pixel art, 17 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10319.png |
| SPECIES_RAICHU_MEGA_X | 10304 | pixel art, 23 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10304.png |
| SPECIES_RAICHU_MEGA_Y | 10305 | pixel art, 23 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10305.png |
| SPECIES_CHIMECHO_MEGA | 10306 | pixel art, 20 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10306.png |
| SPECIES_ABSOL_MEGA_Z | 10307 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10307.png |
| SPECIES_STARAPTOR_MEGA | 10308 | pixel art, 19 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10308.png |
| SPECIES_GARCHOMP_MEGA_Z | 10309 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10309.png |
| SPECIES_LUCARIO_MEGA_Z | 10310 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10310.png |
| SPECIES_GOLURK_MEGA | 10313 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10313.png |
| SPECIES_MEOWSTIC_M_MEGA | 10314 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10314.png |
| SPECIES_MEOWSTIC_F_MEGA | 10326 | pixel art | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10326.png |
| SPECIES_CRABOMINABLE_MEGA | 10315 | pixel art, 19 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10315.png |
| SPECIES_GOLISOPOD_MEGA | 10316 | pixel art, 17 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10316.png |
| SPECIES_MAGEARNA_MEGA | 10317 | pixel art, 35 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10317.png |
| SPECIES_MAGEARNA_ORIGINAL_MEGA | 10318 | pixel art, 24 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10318.png |
| SPECIES_SCOVILLAIN_MEGA | 10320 | pixel art, 31 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10320.png |
| SPECIES_BAXCALIBUR_MEGA | 10325 | pixel art, 20 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10325.png |
| SPECIES_TATSUGIRI_CURLY_MEGA | 10322 | pixel art, 39 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10322.png |
| SPECIES_TATSUGIRI_DROOPY_MEGA | 10323 | pixel art, 41 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10323.png |
| SPECIES_TATSUGIRI_STRETCHY_MEGA | 10324 | pixel art, 40 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10324.png |
| SPECIES_GLIMMORA_MEGA | 10321 | pixel art, 27 colours | front, shiny, back, back shiny | https://github.com/PokeAPI/sprites/blob/master/sprites/pokemon/versions/generation-v/black-white/10321.png |
