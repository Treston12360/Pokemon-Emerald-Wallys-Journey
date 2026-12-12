#ifndef GUARD_PRISM_BW_H
#define GUARD_PRISM_BW_H

// Project Prism P2 (Brennan 2026-11-29): Options "Pokemon Sprites: Black-White" - Pokemon Showdown's Black/White
// battle sprites drawn over the game's own (see prism_bw.c for how).

#define PRISM_BATTLERS 4

// Project Prism (Brennan 2026-12-11 16:39, Project Prism - Change 2 answer 2 "C"): the Bug Maniacs and Collectors share
// Emerald's Maniac sprite with the Poke Maniacs, who wear his Poke Maniac picture - so with Black-White on they get their
// own (brawlzilla's). These graphics ids are Prism's own, above the 16 OBJ_EVENT_GFX_VAR ids and below Project Tandem's
// friends (0xE00): src/event_object_movement.c gives them to those trainers and draws the Maniac for them with
// Black-White off; src/battle_tower.c's facility classes (Battle Frontier, Trainer Hill, apprentices) use them too.
#define PRISM_GFX_BUG_MANIAC 0xD00
#define PRISM_GFX_COLLECTOR  0xD01
// (Brennan 2026-12-11 17:27: "this sprite was only meant for Pokemaniac": his costume only on Poke Maniac trainers,
// Hoenn's (Emerald's Maniac sprite) and Kanto's (FireRed's Poke Maniac sprite))
#define PRISM_GFX_POKEMANIAC       0xD02
#define PRISM_GFX_POKEMANIAC_KANTO 0xD03
#define PRISM_GFX_FIRST PRISM_GFX_BUG_MANIAC
#define PRISM_GFX_LAST  0xDFF // (Prism's range; 0xD10 on: the townspeople, src/data/object_events/prism_townsfolk.h)
struct ObjectEventTemplate;
// a map object's graphics id: its template's, or Prism's own for a Bug Maniac, Collector, Poke Maniac, Burglar or one of
// the townspeople who share their sprite (by trainer class, or by map and place)
u16 Prism_TemplateGfx(const struct ObjectEventTemplate *template, u8 mapGroup, u8 mapNum);
// What the overlay draws: 0..3 a battler's Pokemon, 4..7 the trainer picture standing in that battler's place (P5),
// 8..15 a Pokemon picture on any other screen (P2b: summary, Pokedex, PC, evolution...; found by the picture's tiles)
// 16..17 the foe trainers' pictures on the VS screen before a battle (the Elite Four's "mugshots": Brennan 2026-12-03,
// day-7 answer "B" and day-8 "C" - vur3's Black/White-style Phoebe, Sidney, Glacia, Drake)
#define PRISM_BATTLE_SUBJECTS (2 * PRISM_BATTLERS)
#define PRISM_MENU_SUBJECTS 8
#define PRISM_MUGSHOT_SUBJECTS 2
#define PRISM_MUGSHOT_FIRST (PRISM_BATTLE_SUBJECTS + PRISM_MENU_SUBJECTS)
#define PRISM_SUBJECTS (PRISM_MUGSHOT_FIRST + PRISM_MUGSHOT_SUBJECTS)

// Where a battler's OAM sprite is in the picture (as the renderer read it), per picture.
struct PrismBox
{
    u8 seen, affine, dbl, flipX, flipY, semi, prio, pal, onBg; // onBg: 1/2 = a copy on that background
    s16 x, y;      // the OAM's top-left (already wrapped: may be negative)
    u8 w, h;       // the sprite's size (not doubled)
    s16 m[4];      // affine parameters pa, pb, pc, pd (8.8), screen -> sprite
};

// What the renderer leaves for the overlay, per picture. An "owner" is one picture of a battler: 1..128 = an OAM
// slot + 1 (the battler's sprite, or a move's copy of it sharing its tiles), 129..132 = a battler's copy that a move
// drew on BG1/BG2 (128 + battler + 1). mask: per GBA pixel, the owner whose box is the front-most thing there.
#define PRISM_OWNERS (128 + PRISM_BATTLERS)
struct PrismFrame
{
    u8 any;
    u8 mask[DISPLAY_HEIGHT][DISPLAY_WIDTH];
    struct PrismBox box[PRISM_OWNERS];   // by owner - 1
    u8 ownerBattler[PRISM_OWNERS];       // by owner - 1: the subject (0..7)
    u16 objPal[256];   // the sprite palettes as drawn
    u16 bgPal[256];    // the background palettes as drawn (a battler's copy on BG1/BG2)
    u8 cut[PRISM_SUBJECTS]; // rows of the game's 64x64 picture that still have pixels (a fainting Pokemon loses its bottom rows)
    u8 pose[PRISM_SUBJECTS]; // P5 back pictures: which of the picture's poses goes with the game's own frame now
    u16 bldcnt, bldalpha, bldy;
    u16 lineBldcnt[DISPLAY_HEIGHT], lineBldy[DISPLAY_HEIGHT]; // per GBA line (a transition fades line by line: VS screen)
    u8 lineSet;                                               // the renderer filled them for this picture
    u16 fxOn[PRISM_OWNERS], fxOff[PRISM_OWNERS]; // by owner - 1: its pixels where the windows let colour effects
                                                 // (fades, blends) apply, and where they do not
};

extern u8 gPrismOamBattler[128];      // per OAM slot, this picture: subject + 1 (left out of the GBA picture), or 0
extern u8 gPrismOamGrow[128];          // per OAM slot: how far (texture pixels) its mask reaches past its box (big Pokemon)
extern u8 gPrismBgOwner[4];           // per BG, this picture: the owner whose copy is on it (129..132), or 0
extern u8 gPrismBgPal[4];             //   and the palette its tiles use
extern struct PrismFrame gPrismFrame; // the renderer's output for the picture it drew last

// renderer (gba_easy_draw.c): before each picture
void Prism_BeginPicture(void);

// game (battle_gfx_sfx_util.c): which picture a battler shows. gfx = the game's 64x64 4bpp picture it loaded
// (first frame), palette = its 16 colours before any tint.
void Prism_BattlerLoaded(u32 battler, u32 species, bool32 shiny, bool32 female, bool32 back, const u16 *palette,
                         const u8 *gfx);
void Prism_BattlerNone(u32 battler); // the game's own picture (Substitute doll, Ditto's face, contests)
// game (battle_gfx_sfx_util.c): the trainer picture a foe's battler slides in with (P5, Black-White trainer pictures);
// gfx = the 64x64 4bpp picture it loaded, palette = its 16 colours
void Prism_TrainerLoaded(u32 battler, u32 trainerPic, const u16 *palette, const u8 *gfx);
void Prism_ResetAll(void);          // a battle starts or ends
void Prism_BattleFreeing(void);     // the battle's data is freed (at its end the pictures stay while it fades out)
// decompress.c LoadSpecialPokePicIsEgg (P2b): a Pokemon picture was just unpacked into gfx (size bytes: 1 or 2 frames
// of 64x64 4bpp). Any 64x64 sprite showing those tiles, outside the battle screen, gets the Black-White picture.
void Prism_PicLoaded(const void *gfx, u32 size, u32 species, u32 personality, bool32 front);
// battle_anim.c / battle_anim_mons.c: a move drew a battler's picture on BG1/BG2 (and hid its sprite), and took it off
void Prism_BattlerOnBg(u32 battler, u32 bg, u32 palette);
void Prism_BgCleared(u32 bg);
// battle_transition.c Mugshots_CreateTrainerPics / the transition's end: the VS screen's foe trainer pictures
// (which = 0 opponent A, 1 opponent B; the sprite shows the top 64x32 of the 64x64 trainer picture, scaled)
void Prism_MugshotLoaded(u32 which, u32 spriteId, u32 trainerPic);
void Prism_MugshotEnd(void);
// wide_view.c (the field drawn wider than the GBA screen, with or without the 3D world under it): the field's own sprite
// drawing asks which sprites Prism draws (owner 1..128, as gPrismOamBattler; 0 = draw it as usual), and reports where
// each one's box is (GBA screen coordinates) so the mask can be made there too (the field move pop-up).
u8 Prism_WideOwner(u16 tileNum, u8 paletteNum);
void Prism_WideBox(u8 owner, s16 x, s16 y, u8 w, u8 h, u8 affine, u8 dbl, u8 flipX, u8 flipY, u8 semi, u8 prio, u8 pal,
                   const s16 *m);

#endif // GUARD_PRISM_BW_H
