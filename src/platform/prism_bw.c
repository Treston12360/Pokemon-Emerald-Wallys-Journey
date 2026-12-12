// Project Prism P2 (Brennan 2026-11-29): Options "Pokemon Sprites: Black-White".
//
// Pokemon Showdown's Black/White battle sprites (smogon/sprites src/sprites/gen5: s<name>[-b][-f|-g][-s].gif, or
// the still .png when there is no .gif - the way Showdown itself uses them) are drawn over the battle in place of
// the game's own 64x64 sprite, at window resolution.
//
// The game keeps running its own sprite exactly as before: it loads it, slides it in, shakes it, grows it from the
// Poke Ball, tints it, faints it. So everything the battle does to a Pokemon's sprite comes for free:
//  * gba_easy_draw.c leaves the battler's OAM sprite out of the GBA picture and, per GBA pixel, keeps a mask of
//    where that sprite's box would be the front-most thing (same priority, window and OAM-order rules as the GBA).
//    What is behind it stays in the picture.
//  * Prism_DrawOverlay (called by sdl2.c right after the game picture is drawn) draws the Black/White sprite inside
//    that mask: true shape (square pixels on screen, Brennan 2026-11-29 16:0x), as tall on screen as the game's own
//    sprite, its feet (the bottom centre of its first frame) where the game's sprite has its feet, moved/scaled/
//    turned by the OAM's affine matrix. Colours: the battler's palette as drawn is compared with the palette it was
//    loaded with; the difference (fades, the send-out flash, Transform's pink, Dynamax/Tera tints, move effects) is
//    applied as a blend toward a colour. Semi-transparent sprites and the brightness effect are applied too.
//  * Still pictures (no Showdown animation) get the breathing Brennan chose (tools/prism/mockup_breathing.py): rows
//    35-75% of the body repeated 0-2 times on a 1.6 s loop, the feet staying where they are.
//  * No file for a species/form, the Substitute doll, Ditto's face, contests: the game's own sprite, as before.
//  * P2b (prototype for Brennan, 2026-12-01 night): any other screen (summary, Pokedex, PC, evolution, hatching...)
//    too. decompress.c tells Prism each Pokemon picture it unpacks (Prism_PicLoaded: a hash of each frame's tiles);
//    each picture, a 64x64 sprite whose tiles in VRAM match one of those is drawn as its Black-White picture, the
//    same way as in battles (normal or shiny: the sprite's palette as loaded, gPlttBufferUnfaded, is matched).
// Files: prism/gen5/ next to the game (WJPC_PRISM_DIR=... for tests), made by tools/prism/bw_pack.py: every Showdown
// GIF as a PNG strip of its frames (SDL_image's GIF reader does not undo Showdown's "restore to previous" frames),
// stills as they are, and index.txt (stem, frame size, frames, ms per frame). WJPC_PRISM=1/0 forces the option.
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <stdbool.h>
#ifdef __ANDROID__
#include <SDL.h>
#include <SDL_image.h>
#else
#include <SDL2/SDL.h>
#include <SDL2/SDL_image.h>
#endif
#include "global.h"
#include "main.h"
#include "sprite.h"
#include "battle.h"
#include "wally_journey.h"
#include "constants/species.h"
#include "platform/prism_bw.h"
#include "prism_bw_names.h"
#include "prism_trainer_names.h"
#include "pokemon.h"
#include "palette.h"
#include "data.h"
#include "trainer.h"
#include "constants/wj_outfits.h"

extern bool8 PcBattle_OwnScreen(void);

u8 gPrismOamBattler[128];
u8 gPrismOamGrow[128];
#define PRISM_GROW 56           // texture pixels a battle Pokemon's mask reaches past its 64x64 box
#define PRISM_BACK_SCALE 0.94   // game pixels per Black-White pixel, every battle Pokemon's back picture
#define PRISM_BACK_MIN 72       // game pixels: a back picture's longer side at least this (day-47 answer B: 52; day-53 answer 2 C: 72)
#define PRISM_BACK_SMALL 40      // Black-White pixels: a back this long or shorter is made PRISM_BACK_MIN
#define PRISM_BACK_HREF 14.0    // decimetres: a back this tall in real life keeps its picture size (Tauros, 1.4 m)
#define PRISM_BACK_HPOW 0.25    // how much the real height counts (day-54 review)
#define PRISM_BACK_HMIN 0.75    // ... at most this much smaller
#define PRISM_BACK_HMAX 1.25    // ... and at most this much bigger
#define PRISM_BACK_BIG 130       // ... and from there up to this it grows evenly to the one-size scale (medium ones; day-49 answer C)
#define PRISM_BACK_DOUBLE_MIN 0.75 // a double battle's too-tall back made no smaller than this, the rest pulled down
#define PRISM_BACK_FEET_Y 113   // screen line a battle Pokemon's back sprite stands on (its picture's bottom, every species)
#define PRISM_BACK_TOP_SINGLE 46 // a back picture's top no higher than this: below the foe's HP box (single battle)
#define PRISM_BACK_TOP_DOUBLE 56 //   (double battle: two foe HP boxes)
#define PRISM_BACK_PULL 20      // a single battle's too-tall back pulled down at most this, then made smaller (day-53 answer 1 C)
#define PRISM_BACK_PULL_CHANDELURE 20 // Chandelure: its own pull-down (day-53 box "bigger"; 21:46 "too low"; day-54 answer 1 "A": 20)
#define PRISM_BACK_DROP 8       // every single battle back at least this far under the text box's top (day-53 review)
#define PRISM_BACK_LOWER 8      // ... and then every single battle back this much lower (Change 1 answer 1 "B": "lower all 8 pixels")
u8 gPrismBgOwner[4], gPrismBgPal[4];
struct PrismFrame gPrismFrame;
static u8 sBgCopyBattler[4], sBgCopyPal[4]; // a move's copy of a battler on BG1/BG2: battler + 1, its palette
static int sLog = -1; // WJPC_PRISM_LOG

// What each battler shows (written by the game, read by the renderer).
struct PrismRec
{
    u32 gen;          // changes with every load
    u8 valid;         // a Black/White file was found
    u16 species;
    u16 pal[16];      // the palette it was loaded with (before tints)
    u8 l, t, r, b;    // the game's own picture's opaque box in its 64x64 frame (r, b inclusive)
    int entry;        // its picture in index.txt
    u8 back;
    u8 trainer;       // a trainer picture (P5): drawn still, no breathing; `species` = its TRAINER_PIC_
    u8 sprite;        // P5 back pictures: the game's sprite showing it (gBattleStruct->trainerSlideSpriteIds)
    u8 hoenn;         // P5 back pictures: the game's frames run Hoenn-style (4: frame 3 standing) or Kanto-style (5)
    u8 poses;         // P5 back pictures: how many frames its picture holds (5, 4, 3, 2 or 1)
    u16 lay[4];       // P5 back pictures: the Outfit Case's colours per layer (WJ_OutfitLayerColours; 0xFFFF Default)
    u8 frame64;       // the VS screen: the game's sprite box shows the top of a 64x64 trainer frame (from its top-left)
};
static struct PrismRec sRec[PRISM_SUBJECTS];
static u32 sFailedGen[PRISM_SUBJECTS]; // a subject whose file failed to load: the game's own sprite until it changes
static u32 sGenCounter;

static int sForce = -2; // WJPC_PRISM: -1 not set, 0 off, 1 on

static bool32 Prism_Active(void)
{
    if (sForce == -2)
    {
        const char *e = getenv("WJPC_PRISM");
        sForce = e == NULL ? -1 : atoi(e) != 0;
    }
    if (sForce >= 0)
        return sForce;
    return WJ_ClassicGfx(WJGFX_POKEMON_SPRITES);
}

// P5: the player's outfit in the field draws its Black-White sprite (src/wj_outfit.c) under the same option.
// WJPC_PRISM_OW=0 (test aid) keeps today's overworld sprites with the option on.
bool32 Prism_OwOn(void)
{
    static int ow = -2;
    if (ow == -2)
    {
        const char *e = getenv("WJPC_PRISM_OW");
        ow = e == NULL ? -1 : atoi(e) != 0;
    }
    return ow != 0 && Prism_Active();
}

static const char *PrismDir(void)
{
    static char sDir[400];
    if (sDir[0] == '\0')
    {
        const char *e = getenv("WJPC_PRISM_DIR");
        if (e != NULL)
            snprintf(sDir, sizeof(sDir), "%s/", e);
        else
        {
            char *base = SDL_GetBasePath();
            snprintf(sDir, sizeof(sDir), "%sprism/gen5/", base != NULL ? base : "");
            if (base != NULL)
                SDL_free(base);
        }
    }
    return sDir;
}

// The game folder carries the pictures packed: prism/gen5/gen5_00.pak, gen5_01.pak ... (tools/prism/gen5_pack.py,
// made by tools/pc/make_package.sh) - 7,200 PNGs were more files than the game's updater can list (4,096, and games
// already out can't be changed: 2026-12-11, v0.12.15). A pack: "WJPAK1\n", u32 count, then count entries (u16 name
// length, the name, u32 offset from the file's start, u32 size), then the PNGs. A picture is read from the packs
// first, else as a file in the folder (a test folder, WJPC_PRISM_DIR, has only files).
struct PrismPakEntry
{
    char name[56];
    u8 pak;
    u32 off, size;
};
static struct PrismPakEntry *sPak;
static int sPakCount = -1;
static char sPakPath[16][520];

static int PakCompare(const void *a, const void *b)
{
    return strcmp(((const struct PrismPakEntry *)a)->name, ((const struct PrismPakEntry *)b)->name);
}

static u32 PakU32(const u8 *b)
{
    return b[0] | (b[1] << 8) | (b[2] << 16) | ((u32)b[3] << 24);
}

static void LoadPaks(void)
{
    int cap = 0;
    sPakCount = 0;
    for (int k = 0; k < 16; k++)
    {
        u8 head[11], e[2 + 64 + 8];
        FILE *f;
        snprintf(sPakPath[k], sizeof(sPakPath[k]), "%sgen5_%02d.pak", PrismDir(), k);
        if ((f = fopen(sPakPath[k], "rb")) == NULL)
            break;
        if (fread(head, 1, 11, f) != 11 || memcmp(head, "WJPAK1\n", 7) != 0)
        {
            fclose(f);
            break;
        }
        for (u32 i = 0, count = PakU32(head + 7); i < count; i++)
        {
            u16 len;
            if (fread(e, 1, 2, f) != 2 || (len = e[0] | (e[1] << 8)) == 0 || len >= sizeof(sPak[0].name)
             || fread(e + 2, 1, len + 8, f) != (size_t)len + 8)
                break;
            if (sPakCount == cap)
            {
                struct PrismPakEntry *grown = realloc(sPak, sizeof(*sPak) * (cap = cap ? cap * 2 : 1024));
                if (grown == NULL)
                    break;
                sPak = grown;
            }
            memcpy(sPak[sPakCount].name, e + 2, len);
            sPak[sPakCount].name[len] = '\0';
            sPak[sPakCount].pak = k;
            sPak[sPakCount].off = PakU32(e + 2 + len);
            sPak[sPakCount].size = PakU32(e + 6 + len);
            sPakCount++;
        }
        fclose(f);
    }
    if (sPakCount > 0)
        qsort(sPak, sPakCount, sizeof(*sPak), PakCompare);
}

// a picture of the gen5 folder by its file name (e.g. "spikachu.png"): from the packs, else the file
static SDL_Surface *PrismLoadPng(const char *name)
{
    char path[600];
    if (sPakCount < 0)
        LoadPaks();
    if (sPakCount > 0)
    {
        struct PrismPakEntry key, *hit;
        snprintf(key.name, sizeof(key.name), "%s", name);
        hit = bsearch(&key, sPak, sPakCount, sizeof(*sPak), PakCompare);
        if (hit != NULL)
        {
            SDL_Surface *s = NULL;
            u8 *data = malloc(hit->size ? hit->size : 1);
            FILE *f = fopen(sPakPath[hit->pak], "rb");
            if (data != NULL && f != NULL && fseek(f, (long)hit->off, SEEK_SET) == 0
             && fread(data, 1, hit->size, f) == hit->size)
                s = IMG_Load_RW(SDL_RWFromConstMem(data, (int)hit->size), 1);
            if (f != NULL)
                fclose(f);
            free(data);
            if (s != NULL)
                return s;
        }
    }
    snprintf(path, sizeof(path), "%s%s", PrismDir(), name);
    return IMG_Load(path);
}

// index.txt: <stem> <w> <h> <frames> <ms...>, sorted by stem
struct PrismPic
{
    char stem[48];
    u16 w, h, n;
    int *delay;
};
static struct PrismPic *sPics;
static int sPicCount = -1;

static void LoadIndex(void)
{
    char path[512], line[8192];
    FILE *f;
    int cap = 0;
    sPicCount = 0;
    snprintf(path, sizeof(path), "%sindex.txt", PrismDir());
    f = fopen(path, "r");
    if (f == NULL)
        return;
    while (fgets(line, sizeof(line), f) != NULL)
    {
        struct PrismPic p;
        int w, h, n, pos = 0;
        char *q;
        if (sscanf(line, "%47s %d %d %d%n", p.stem, &w, &h, &n, &pos) != 4 || n < 1)
            continue;
        p.w = w, p.h = h, p.n = n;
        p.delay = malloc(sizeof(int) * n);
        if (p.delay == NULL)
            break;
        q = line + pos;
        for (int i = 0; i < n; i++)
            p.delay[i] = (int)strtol(q, &q, 10);
        if (sPicCount == cap)
        {
            cap = cap ? cap * 2 : 8192;
            sPics = realloc(sPics, sizeof(*sPics) * cap);
            if (sPics == NULL)
            {
                sPicCount = 0;
                break;
            }
        }
        sPics[sPicCount++] = p;
    }
    fclose(f);
}

static int FindPic(const char *stem)
{
    int lo = 0, hi;
    if (sPicCount < 0)
        LoadIndex();
    hi = sPicCount - 1;
    while (lo <= hi)
    {
        int mid = (lo + hi) / 2, c = strcmp(sPics[mid].stem, stem);
        if (c == 0)
            return mid;
        if (c < 0)
            lo = mid + 1;
        else
            hi = mid - 1;
    }
    return -1;
}

// s<name>[-b][-f|-g][-s]
static int FindFile(const char *name, bool32 back, const char *fg, bool32 shiny)
{
    char stem[64];
    snprintf(stem, sizeof(stem), "s%s%s%s%s", name, back ? "-b" : "", fg, shiny ? "-s" : "");
    return FindPic(stem);
}

// The battle's end (Brennan 2026-12-11: "after the battle ends your pokemon go back to the original sprite ... Also
// trainers go back to the original sprite when battle ends"): battle_main.c FreeResetData_ReturnToOvOrDoEvolutions
// frees the battle's data (FreeBattleResources, FreeBattleSpritesData) on the first frame of the fade to black, while
// the game's sprites still fade out on screen - the pictures stay (sLinger) until the battle's own screen has gone.
// The trainer's slide-in sprite is found through gBattleStruct, freed then: its ids are kept each picture.
static bool8 sLinger;
static u8 sTrainerSid[MAX_BATTLERS_COUNT];

static u8 TrainerSid(u32 battler)
{
    if (battler >= MAX_BATTLERS_COUNT)
        return MAX_SPRITES;
    if (gBattleStruct != NULL)
        return sTrainerSid[battler] = gBattleStruct->trainerSlideSpriteIds[battler];
    return sLinger ? sTrainerSid[battler] : MAX_SPRITES;
}

void Prism_BattleFreeing(void)
{
    if (gMain.inBattle && gPaletteFade.active)
        sLinger = TRUE;
    else
        Prism_ResetAll();
}

void Prism_ResetAll(void)
{
    sLinger = FALSE;
    for (int b = 0; b < PRISM_BATTLE_SUBJECTS; b++)
    {
        sRec[b].valid = FALSE;
        sRec[b].gen = ++sGenCounter;
    }
    memset(sBgCopyBattler, 0, sizeof(sBgCopyBattler));
}

// Moves like Struggle, Tackle's target shake, Double Team... draw the battler's picture on BG1 or BG2 (map (0,0),
// palette `palette`) and hide its sprite while they move that background (battle_anim.c MoveBattlerSpriteToBG)
void Prism_BattlerOnBg(u32 battler, u32 bg, u32 palette)
{
    if (bg < 4 && battler < PRISM_BATTLERS)
    {
        sBgCopyBattler[bg] = battler + 1;
        sBgCopyPal[bg] = palette & 15;
    }
}

void Prism_BgCleared(u32 bg)
{
    if (bg < 4)
        sBgCopyBattler[bg] = 0;
}

void Prism_BattlerNone(u32 battler)
{
    if (battler >= PRISM_BATTLERS)
        return;
    sRec[battler].valid = FALSE;
    sRec[battler].gen = ++sGenCounter;
}

// the game's own picture: where its pixels are (64x64, 8x8 tiles of 4 bits per pixel, 8 tiles a row)
static bool32 OpaqueBox(const u8 *gfx, int *pl, int *pt, int *pr, int *pb)
{
    int l = 64, t = 64, rr = -1, bb = -1;
    for (int y = 0; y < 64; y++)
        for (int x = 0; x < 64; x++)
        {
            u8 v = gfx[((y / 8) * 8 + x / 8) * 32 + (y % 8) * 4 + (x % 8) / 2];
            if (((x & 1) ? v >> 4 : v & 15) != 0)
            {
                if (x < l) l = x;
                if (x > rr) rr = x;
                if (y < t) t = y;
                if (y > bb) bb = y;
            }
        }
    *pl = l, *pt = t, *pr = rr, *pb = bb;
    return rr >= 0;
}

// a Pokemon's Black/White picture for subject record r; l, t, rr, bb: the game's own picture's opaque box
static void FillMonRec(struct PrismRec *r, u32 species, bool32 shiny, bool32 female, bool32 back, const u16 *palette,
                       int l, int t, int rr, int bb)
{
    const char *name = NULL;
    u8 flags = 0;

    r->valid = FALSE;
    r->gen = ++sGenCounter;
    for (unsigned i = 0; i < ARRAY_COUNT(sPrismBwNames); i++)
        if (sPrismBwNames[i].species == species)
        {
            name = sPrismBwNames[i].name;
            flags = sPrismBwNames[i].flags;
            break;
        }
    if (name == NULL || palette == NULL || rr < 0)
    {
        if (getenv("WJPC_PRISM_LOG") != NULL) // test aid (P7): a species with no Black-White name, or no picture
            fprintf(stderr, "[prism] MON species %u back %d -> %s\n", species, back != FALSE,
                    name == NULL ? "NONAME" : "EMPTY");
        return;
    }
    r->entry = -1;
    if (!(flags & 1) && female && (flags & 2))
        r->entry = FindFile(name, back, "-f", shiny);
    if (r->entry < 0)
        r->entry = FindFile(name, back, (flags & 1) ? "-g" : "", shiny);
    if (sLog < 0)
        sLog = getenv("WJPC_PRISM_LOG") != NULL;
    if (sLog) // test aid (P7 full check, 2026-12-10): which picture each battler gets
        fprintf(stderr, "[prism] MON species %u back %d shiny %d female %d -> %s\n", species, back != FALSE,
                shiny != FALSE, female != FALSE, r->entry >= 0 ? sPics[r->entry].stem : "NONE");
    if (r->entry < 0)
        return;
    r->back = back != FALSE;
    r->trainer = FALSE;
    memcpy(r->pal, palette, sizeof(r->pal));
    r->species = species;
    r->l = l, r->t = t, r->r = rr, r->b = bb;
    r->valid = TRUE;
}

void Prism_BattlerLoaded(u32 battler, u32 species, bool32 shiny, bool32 female, bool32 back, const u16 *palette,
                         const u8 *gfx)
{
    int l = 64, t = 64, rr = -1, bb = -1;

    if (battler >= PRISM_BATTLERS)
        return;
    if (gfx != NULL)
        OpaqueBox(gfx, &l, &t, &rr, &bb);
    FillMonRec(&sRec[battler], species, shiny, female, back, palette, l, t, rr, bb);
}

// ---------------------------------------------------------------- P2b: Pokemon pictures on other screens

// the Pokemon pictures unpacked lately (decompress.c), by a hash of each frame's tiles
struct PrismPicReg
{
    u64 hash[2];      // frame 1, frame 2 (0: none)
    u32 id;           // changes with every new picture (0: empty)
    u32 personality;
    u16 species;
    u8 front;
    u8 l, t, r, b;    // frame 1's opaque box (r < l: none)
};
#define PRISM_REG 48
static struct PrismPicReg sReg[PRISM_REG];
static u32 sRegNext, sRegId;

// 64-bit FNV-1a
#define FNV_START 0xcbf29ce484222325ull
static u64 Fnv(u64 h, const u8 *p, int n)
{
    for (int i = 0; i < n; i++)
        h = (h ^ p[i]) * 0x100000001b3ull;
    return h;
}

void Prism_PicLoaded(const void *gfx, u32 size, u32 species, u32 personality, bool32 front)
{
    struct PrismPicReg *e;
    u64 h0, h1;
    int l, t, rr, bb;

    if (gfx == NULL || size < MON_PIC_SIZE)
        return;
    h0 = Fnv(FNV_START, gfx, MON_PIC_SIZE);
    h1 = size >= 2 * MON_PIC_SIZE ? Fnv(FNV_START, (const u8 *)gfx + MON_PIC_SIZE, MON_PIC_SIZE) : 0;
    for (int i = 0; i < PRISM_REG; i++)
        if (sReg[i].id != 0 && sReg[i].hash[0] == h0 && sReg[i].hash[1] == h1 && sReg[i].species == species
         && sReg[i].front == (front != FALSE))
        {
            sReg[i].personality = personality; // the same picture again (the shiny palette is found when it is drawn)
            return;
        }
    e = &sReg[sRegNext++ % PRISM_REG];
    e->hash[0] = h0, e->hash[1] = h1;
    e->id = ++sRegId;
    e->personality = personality;
    e->species = species;
    e->front = front != FALSE;
    if (!OpaqueBox(gfx, &l, &t, &rr, &bb))
        l = 1, rr = 0, t = bb = 0;
    e->l = l, e->t = t, e->r = rr, e->b = bb;
}

// which registered picture a 64x64 sprite shows (its tiles as the renderer will read them), or NULL
static const struct PrismPicReg *MatchSprite(const struct OamData *o, bool32 oneD)
{
    u64 h = FNV_START;
    for (int ty = 0; ty < 8; ty++)
        for (int tx = 0; tx < 8; tx++)
        {
            u32 tile = (oneD ? o->tileNum + ty * 8 + tx : o->tileNum + ty * 32 + tx) & 1023;
            h = Fnv(h, (const u8 *)OBJ_VRAM0 + tile * 32, 32);
        }
    for (int i = 0; i < PRISM_REG; i++)
        if (sReg[i].id != 0 && (sReg[i].hash[0] == h || (sReg[i].hash[1] != 0 && sReg[i].hash[1] == h)))
            return &sReg[i];
    return NULL;
}

// subjects PRISM_BATTLE_SUBJECTS.. : which picture each shows now
static struct
{
    u32 regId;
    s8 shiny;
    u32 lastSeen;
} sMenuSub[PRISM_MENU_SUBJECTS];
static u32 sPictureNo;

static void MenuSubjects(void)
{
    const struct OamData *oam = (const struct OamData *)OAM;
    bool32 oneD = (REG_DISPCNT & DISPCNT_OBJ_1D_MAP) != 0;

    if (sRegId == 0)
        return;
    sPictureNo++;
    for (int slot = 0; slot < 128; slot++)
    {
        const struct OamData *o = &oam[slot];
        const struct PrismPicReg *e;
        const u16 *live, *pn, *ps;
        int shiny, s, oldest = -1;

        if (o->affineMode == ST_OAM_AFFINE_ERASE || o->shape != ST_OAM_SQUARE || o->size != ST_OAM_SIZE_3)
            continue;
        e = MatchSprite(o, oneD);
        if (e == NULL)
            continue;
        // normal or shiny: the sprite's palette as loaded (before any fade)
        live = &gPlttBufferUnfaded[OBJ_PLTT_ID(o->paletteNum)];
        pn = GetMonSpritePalFromSpeciesAndPersonality(e->species, FALSE, e->personality);
        ps = GetMonSpritePalFromSpeciesAndPersonality(e->species, TRUE, e->personality);
        bool32 flat = TRUE; // one colour: a silhouette of the picture (the summary's shadow): the same subject, tinted
        for (int i = 2; i < 16 && flat; i++)
            flat = live[i] == live[1];
        if (ps != NULL && memcmp(live + 1, ps + 1, 15 * sizeof(u16)) == 0)
            shiny = 1;
        else if (pn != NULL && memcmp(live + 1, pn + 1, 15 * sizeof(u16)) == 0)
            shiny = 0;
        else if (flat)
        {
            shiny = 0;
            for (s = 0; s < PRISM_MENU_SUBJECTS; s++)
                if (sMenuSub[s].regId == e->id)
                {
                    shiny = sMenuSub[s].shiny;
                    break;
                }
        }
        else
        {
            if (sLog > 0)
                fprintf(stderr, "[prism] menu slot %d species %d: palette %d is neither its normal nor its shiny one"
                        " (live %04x %04x %04x %04x, normal %04x %04x %04x %04x, shiny %04x %04x %04x %04x)\n",
                        slot, e->species, o->paletteNum, live[1], live[2], live[3], live[4], pn ? pn[1] : 0,
                        pn ? pn[2] : 0, pn ? pn[3] : 0, pn ? pn[4] : 0, ps ? ps[1] : 0, ps ? ps[2] : 0, ps ? ps[3] : 0,
                        ps ? ps[4] : 0);
            continue;
        }
        for (s = 0; s < PRISM_MENU_SUBJECTS; s++)
            if (sMenuSub[s].regId == e->id && sMenuSub[s].shiny == shiny)
                break;
        if (s == PRISM_MENU_SUBJECTS)
        {
            // a new picture: the subject not seen for longest (never one already used in this picture)
            for (int k = 0; k < PRISM_MENU_SUBJECTS; k++)
                if (sMenuSub[k].lastSeen != sPictureNo && (oldest < 0 || sMenuSub[k].lastSeen < sMenuSub[oldest].lastSeen))
                    oldest = k;
            if (oldest < 0)
                continue;
            s = oldest;
            sMenuSub[s].regId = e->id;
            sMenuSub[s].shiny = shiny;
            FillMonRec(&sRec[PRISM_BATTLE_SUBJECTS + s], e->species, shiny,
                       GetGenderFromSpeciesAndPersonality(e->species, e->personality) == MON_FEMALE, !e->front,
                       shiny ? ps : pn, e->l, e->t, e->r, e->b);
        }
        sMenuSub[s].lastSeen = sPictureNo;
        {
            int b = PRISM_BATTLE_SUBJECTS + s;
            if (!sRec[b].valid || sFailedGen[b] == sRec[b].gen)
                continue;
            gPrismOamBattler[slot] = b + 1;
            gPrismFrame.cut[b] = 64; // the tiles are one of the picture's own frames: nothing wiped
        }
    }
}

// P5: the trainer picture a foe's battler slides in with (Black-White trainer pictures, prism/gen5/t~<name>.png)
void Prism_TrainerLoaded(u32 battler, u32 trainerPic, const u16 *palette, const u8 *gfx)
{
    struct PrismRec *r;
    const char *name = NULL;
    int l, t, rr, bb;
    char stem[64];

    if (battler >= PRISM_BATTLERS)
        return;
    r = &sRec[PRISM_BATTLERS + battler];
    r->valid = FALSE;
    r->gen = ++sGenCounter;
    for (unsigned i = 0; i < ARRAY_COUNT(sPrismTrainerNames); i++)
        if (sPrismTrainerNames[i].pic == trainerPic)
        {
            name = sPrismTrainerNames[i].name;
            break;
        }
    if (name == NULL || gfx == NULL || palette == NULL || !OpaqueBox(gfx, &l, &t, &rr, &bb))
        return;
    snprintf(stem, sizeof(stem), "t~%s", name);
    r->entry = FindPic(stem);
    if (r->entry < 0)
        return;
    r->back = FALSE;
    r->trainer = TRUE;
    memcpy(r->pal, palette, sizeof(r->pal));
    r->species = trainerPic;
    r->l = l, r->t = t, r->r = rr, r->b = bb;
    r->valid = TRUE;
}

// P5 back pictures (Brennan 2026-12-02: question 6 "Let's try and find back pictures for the player outfits", then
// "show them again" for Nate and Rosa): the player's own back picture - the outfit - while it slides in and throws.
// prism/gen5/p~<outfit>.png holds three poses side by side (standing, ball raised, throw; Black 2/White 2's own
// back pictures and the others he sent), shown in step with the game's own frame (see the table in PlayerBack).
// A picture of 64x64 frames is drawn as the game draws its own back sprite (a GBA-style back: frame on frame, 1:1).
// The outfits with no back sprite of their own (OwnBackMissing) show it with the option on Now too (Brennan
// 2026-12-02, day-3 review: "thats fine" - Nate, Rosa, Elio).
static const char *const sOutfitBackNames[WJ_OUTFIT_COUNT] = {
    [WJ_OUTFIT_BRENDAN] = "brendan", [WJ_OUTFIT_MAY] = "may", [WJ_OUTFIT_RED] = "red", [WJ_OUTFIT_LEAF] = "leaf",
    [WJ_OUTFIT_HILBERT] = "hilbert", [WJ_OUTFIT_ETHAN] = "ethan", [WJ_OUTFIT_LYRA] = "lyra", [WJ_OUTFIT_LUCAS] = "lucas",
    [WJ_OUTFIT_DAWN] = "dawn", [WJ_OUTFIT_HILDA] = "hilda", [WJ_OUTFIT_NATE] = "nate", [WJ_OUTFIT_ROSA] = "rosa",
    [WJ_OUTFIT_CALEM] = "calem", [WJ_OUTFIT_SERENA] = "serena", [WJ_OUTFIT_ELIO] = "elio", [WJ_OUTFIT_SELENE] = "selene",
    [WJ_OUTFIT_VICTOR] = "victor", [WJ_OUTFIT_GLORIA] = "gloria", [WJ_OUTFIT_FLORIAN] = "florian",
    [WJ_OUTFIT_JULIANA] = "juliana",
};

void WJ_OutfitLayerColours(u16 *out); // src/wj_outfit.c

static bool32 OwnBackMissing(u32 outfit)
{
    switch (outfit)
    {
    case WJ_OUTFIT_NATE: case WJ_OUTFIT_ROSA: case WJ_OUTFIT_ELIO: case WJ_OUTFIT_SELENE: case WJ_OUTFIT_VICTOR:
    case WJ_OUTFIT_GLORIA:
        return TRUE;
    default:
        return FALSE;
    }
}

// called each picture (game thread) for a player-side battler: is its slide-in sprite the player's outfit back
// picture? Then its record (made again when the sprite or the outfit changes) and the pose for the frame it shows.
static void PlayerBack(u32 battler)
{
    int b = PRISM_BATTLERS + battler;
    struct PrismRec *r = &sRec[b];
    u8 sid = TrainerSid(battler);
    const struct SpriteFrameImage *img = GetTrainerBackPicImage(TRAINER_PIC_WJ_PLAYER);
    u32 outfit = gSaveBlock3Ptr->wjOutfit;
    u16 lay[4];
    if (sid >= MAX_SPRITES || !gSprites[sid].inUse || gSprites[sid].images != img || outfit >= WJ_OUTFIT_COUNT)
    {
        if (r->valid && r->back && r->trainer)
            r->valid = FALSE, r->gen = ++sGenCounter;
        return;
    }
    WJ_OutfitLayerColours(lay);
    if (!(r->valid && r->back && r->trainer && r->sprite == sid && r->species == 0x8000 + outfit
          && memcmp(r->lay, lay, sizeof(lay)) == 0))
    {
        const union AnimCmd *const *anims = gSprites[sid].anims;
        int l, t, rr, bb;
        char stem[64];
        r->valid = FALSE;
        r->gen = ++sGenCounter;
        if (img->data == NULL || anims == NULL)
            return;
        r->hoenn = anims[0][0].frame.imageValue == 3;
        // its box: the game's standing frame (Hoenn-style 3, Kanto-style 0), lined up with the standing pose
        if (!OpaqueBox((const u8 *)img->data + (r->hoenn ? 3 : 0) * img->size, &l, &t, &rr, &bb))
            return;
        snprintf(stem, sizeof(stem), "p~%s", sOutfitBackNames[outfit]);
        r->entry = FindPic(stem);
        if (r->entry < 0)
            return;
        r->poses = (u8)sPics[r->entry].n;
        r->back = TRUE;
        r->trainer = TRUE;
        r->sprite = sid;
        memcpy(r->pal, GetTrainerBackPicPalette(TRAINER_PIC_WJ_PLAYER), sizeof(r->pal));
        r->species = 0x8000 + outfit;
        memcpy(r->lay, lay, sizeof(lay));
        r->l = l, r->t = t, r->r = rr, r->b = bb;
        r->valid = TRUE;
    }
    // the frame it shows: the frame whose tiles are in VRAM now (the game copies a frame there when it changes)
    {
        // the game's frame as a step of the throw (Kanto order: 0 standing, 1 ball in hand, 2 arm back, 3 thrown,
        // 4 after; Hoenn-style frames 0..3 are steps 1 2 3 0), then the picture's frame for that step by how many
        // frames it holds: 5 (a GBA/HGSS-style throw), 4 (no "after"), 3 (Black/White: standing, ball raised, throw),
        // 2 (standing, ball raised), 1 (one picture)
        static const u8 sHoennStep[4] = {1, 2, 3, 0};
        static const u8 sPose[6][5] = {{0, 0, 0, 0, 0}, {0, 0, 0, 0, 0}, {0, 1, 1, 1, 0}, {0, 1, 1, 2, 2},
                                       {0, 1, 2, 3, 3}, {0, 1, 2, 3, 4}};
        const u8 *vram = (const u8 *)OBJ_VRAM0 + gSprites[sid].oam.tileNum * 32;
        int nFrames = r->hoenn ? 4 : 5, n = r->poses > 5 ? 5 : r->poses;
        for (int fr = 0; fr < nFrames; fr++)
            if (memcmp(vram, (const u8 *)img->data + fr * img->size, img->size) == 0)
            {
                gPrismFrame.pose[b] = sPose[n][r->hoenn ? sHoennStep[fr] : fr];
                // (Brennan 2026-12-03 "Start them at the second pose" - Nate, Rosa, Hilbert and Hilda had no arms
                // standing - ended 2026-12-10: their standing pose has the sheets' own arm now (back_arms.py), and
                // day-42 question 1 "A": start them standing like every other outfit)
                break;
            }
    }
}

// ---------------------------------------------------------------- renderer side (the drawing thread)

struct PrismAnim
{
    u32 gen;
    bool ok, still;
    int n, total;
    int cw, ch;          // canvas size (stills: 2 rows taller, for the breathing)
    int fx, fy, hgt;     // feet (bottom centre of the first frame, canvas pixels) and its height: front sprites
    int tx, ty, wid;     // top centre of the first frame and its width: back sprites
    int uty, uwid, uhgt; // every frame together: top row, width, height (a battle Pokemon's back: size and reach)
    int ufy;             // every frame together: the row under its lowest point (a battle Pokemon's back stands there)
    int scale;           // trainer pictures (one scale, Brennan 2026-12-02 "Let's try (B) one scale"): the
                         // picture's pixels that fill the game's 64-pixel frame (80; Kyledove's 2x drawings 160)
    SDL_Texture **tex, **white;
    int *delay;
    SDL_Surface *sheet;  // the frames (animations: textures are made the first time a frame is shown)
    int frameW;
};
static struct PrismAnim sAnim[PRISM_SUBJECTS];

// The VS screen before an Elite Four battle (Brennan 2026-12-03: day-7 "B" - do it; day-8 "C" - vur3's Black/White-style
// Phoebe, Sidney, Glacia, Drake, now in pc_data/prism/trainers as t~elite_four_*.png). battle_transition.c makes the
// foe's 64x64 trainer picture into a 64x32 double-size affine sprite (its top half, grown by the rotation/scale the
// trainer's mugshot data gives); the Black-White picture takes its place the same way as in battle (one trainer scale,
// on the bottom centre of the 64x64 frame), shown through that sprite's box, so the same top part shows.
static u8 sMugSprite[PRISM_MUGSHOT_SUBJECTS] = {MAX_SPRITES, MAX_SPRITES};
static u16 sMugTiles[PRISM_MUGSHOT_SUBJECTS];

void Prism_MugshotLoaded(u32 which, u32 spriteId, u32 trainerPic)
{
    struct PrismRec *r;
    const char *name = NULL;
    char stem[64];

    if (which >= PRISM_MUGSHOT_SUBJECTS || spriteId >= MAX_SPRITES)
        return;
    r = &sRec[PRISM_MUGSHOT_FIRST + which];
    r->valid = FALSE;
    r->gen = ++sGenCounter;
    sMugSprite[which] = MAX_SPRITES;
    for (unsigned i = 0; i < ARRAY_COUNT(sPrismTrainerNames); i++)
        if (sPrismTrainerNames[i].pic == trainerPic)
        {
            name = sPrismTrainerNames[i].name;
            break;
        }
    if (name == NULL)
        return;
    snprintf(stem, sizeof(stem), "t~%s", name);
    r->entry = FindPic(stem);
    if (r->entry < 0)
        return;
    r->back = FALSE;
    r->trainer = TRUE;
    r->frame64 = TRUE;
    memcpy(r->pal, GetTrainerFrontPicPalette(trainerPic), sizeof(r->pal));
    r->species = trainerPic;
    r->l = 0, r->t = 0, r->r = 63, r->b = 63; // (only the cut line reads these; nothing is cut on this screen)
    r->valid = TRUE;
    sMugSprite[which] = spriteId;
    sMugTiles[which] = gSprites[spriteId].oam.tileNum;
    if (sLog > 0)
        fprintf(stderr, "[prism] mugshot %u: sprite %u pic %u -> %s\n", which, spriteId, trainerPic, stem);
}

void Prism_MugshotEnd(void)
{
    for (int i = 0; i < PRISM_MUGSHOT_SUBJECTS; i++)
    {
        sMugSprite[i] = MAX_SPRITES;
        sRec[PRISM_MUGSHOT_FIRST + i].valid = FALSE;
    }
}

static void MugshotSubjects(void)
{
    const struct OamData *oam = (const struct OamData *)OAM;
    for (int i = 0; i < PRISM_MUGSHOT_SUBJECTS; i++)
    {
        int b = PRISM_MUGSHOT_FIRST + i;
        u8 sid = sMugSprite[i];
        if (sid >= MAX_SPRITES || !sRec[b].valid || sFailedGen[b] == sRec[b].gen || !gSprites[sid].inUse
         || gSprites[sid].oam.tileNum != sMugTiles[i])
            continue;
        for (int slot = 0; slot < 128; slot++)
            if (oam[slot].tileNum == sMugTiles[i] && oam[slot].affineMode != ST_OAM_AFFINE_ERASE)
                gPrismOamBattler[slot] = b + 1;
        gPrismFrame.cut[b] = 64;
    }
}

// wide_view.c: the field's own sprite drawing. A sprite showing tiles that an OAM entry Prism replaces this picture
// shows is left out there too; its box is recorded here (GBA screen coordinates) and the mask made by wide_view.c.
u8 Prism_WideOwner(u16 tileNum, u8 paletteNum)
{
    const struct OamData *oam = (const struct OamData *)OAM;
    (void)paletteNum;
    for (int slot = 0; slot < 128; slot++)
        if (gPrismOamBattler[slot] != 0 && oam[slot].tileNum == tileNum && oam[slot].affineMode != ST_OAM_AFFINE_ERASE)
            return (u8)(slot + 1);
    return 0;
}

void Prism_WideBox(u8 owner, s16 x, s16 y, u8 w, u8 h, u8 affine, u8 dbl, u8 flipX, u8 flipY, u8 semi, u8 prio, u8 pal,
                   const s16 *m)
{
    struct PrismBox *pb;
    if (owner == 0 || owner > 128)
        return;
    pb = &gPrismFrame.box[owner - 1];
    if (pb->seen)
        return;
    gPrismFrame.ownerBattler[owner - 1] = gPrismOamBattler[owner - 1] - 1;
    pb->seen = TRUE;
    pb->onBg = 0;
    pb->x = x, pb->y = y, pb->w = w, pb->h = h;
    pb->affine = affine, pb->dbl = affine && dbl, pb->flipX = flipX, pb->flipY = flipY;
    pb->semi = semi, pb->prio = prio, pb->pal = pal;
    pb->m[0] = m[0], pb->m[1] = m[1], pb->m[2] = m[2], pb->m[3] = m[3];
}

void Prism_BeginPicture(void)
{
    memset(gPrismOamBattler, 0, sizeof(gPrismOamBattler));
    memset(gPrismOamGrow, 0, sizeof(gPrismOamGrow));
    memset(gPrismBgOwner, 0, sizeof(gPrismBgOwner));
    gPrismFrame.any = FALSE;
    for (int o = 0; o < PRISM_OWNERS; o++)
        gPrismFrame.box[o].seen = FALSE;
    memset(gPrismFrame.fxOn, 0, sizeof(gPrismFrame.fxOn));
    memset(gPrismFrame.fxOff, 0, sizeof(gPrismFrame.fxOff));
    // with the option on Now, only the player's back picture of an outfit that has none of its own
    bool32 backOnly = !Prism_Active();
    if (backOnly && !(gMain.inBattle && PcBattle_OwnScreen() && gSaveBlock3Ptr->wjOutfit < WJ_OUTFIT_COUNT
                      && OwnBackMissing(gSaveBlock3Ptr->wjOutfit)))
        return;
    memcpy(gPrismFrame.objPal, (const u8 *)PLTT + 0x200, sizeof(gPrismFrame.objPal));
    memcpy(gPrismFrame.bgPal, (const u8 *)PLTT, sizeof(gPrismFrame.bgPal));
    gPrismFrame.bldcnt = REG_BLDCNT;
    gPrismFrame.bldalpha = REG_BLDALPHA;
    gPrismFrame.bldy = REG_BLDY;
    gPrismFrame.lineSet = FALSE;
    if (sLog < 0)
        sLog = getenv("WJPC_PRISM_LOG") != NULL;
    // P2b: any screen but the battle itself (the summary or the bag opened from a battle too)
    if (!gMain.inBattle || !PcBattle_OwnScreen())
    {
        if (sLinger)
            Prism_ResetAll();
        MenuSubjects();
        MugshotSubjects();
        return;
    }
    if (sLog && sBgCopyBattler[2] && (REG_DISPCNT & 7) != 0)
        fprintf(stderr, "[prism] LEAK b%d on an affine BG2 (mode %d) frame %u\n", sBgCopyBattler[2] - 1, REG_DISPCNT & 7,
                gMain.vblankCounter1);
    for (int bg = 1; bg <= 2 && !backOnly; bg++)
    {
        int b = sBgCopyBattler[bg] - 1;
        if (b < 0 || !sRec[b].valid || sFailedGen[b] == sRec[b].gen)
            continue;
        gPrismBgOwner[bg] = 128 + b + 1;
        gPrismBgPal[bg] = sBgCopyPal[bg];
        gPrismFrame.ownerBattler[128 + b] = b;
    }
    for (u32 battler = 0; battler < PRISM_BATTLERS && battler < gBattlersCount; battler++)
        if (IsOnPlayerSide(battler))
            PlayerBack(battler);
    for (int b = 0; b < PRISM_BATTLE_SUBJECTS; b++)
    {
        // a battler's Pokemon: its sprite (palette = the battler); a trainer picture (P5): the foe's slide-in sprite,
        // which carries its TRAINER_PIC_ in affineParam (battle_controllers.c BtlController_HandleDrawTrainerPic)
        bool32 tr = b >= PRISM_BATTLERS;
        if (backOnly && !(tr && sRec[b].back))
            continue;
        u8 sid = tr ? TrainerSid(b - PRISM_BATTLERS)
                    : gBattlerSpriteIds[b];
        if (!sRec[b].valid || sFailedGen[b] == sRec[b].gen || sid >= MAX_SPRITES || !gSprites[sid].inUse)
            continue;
        if (tr && sRec[b].back ? sid != sRec[b].sprite
            : tr ? gSprites[sid].oam.affineParam != sRec[b].species : gSprites[sid].oam.paletteNum != b)
            continue;
        // its OAM entries in the OAM being drawn: same tiles and palette (the OAM in VRAM is the one copied at the last
        // VBlank, a frame older than the sprite table's slot list, so slots are matched by what they show)
        // (by its tiles only: a move may draw it with another palette - a flash, a shadow - or make copies of it that
        // share its tiles; each such OAM entry gets the Black/White sprite, coloured from the palette it is drawn with)
        u16 tn = gSprites[sid].oam.tileNum;
        const struct OamData *oam = (const struct OamData *)OAM;
        for (int slot = 0; slot < 128; slot++)
            if (oam[slot].tileNum == tn && oam[slot].affineMode != ST_OAM_AFFINE_ERASE)
            {
                gPrismOamBattler[slot] = b + 1;
                // a Pokemon's picture may reach past the game's 64x64 box (one size for every back picture: Lugia's is
                // twice the box wide; a front as tall as the game's can be wider: Crobat's wings) - day-45 review
                gPrismOamGrow[slot] = tr ? 0 : PRISM_GROW;
            }
        if (sLog)
        {
            // test aid: a sprite showing part of this battler's picture that is not replaced (the old sprite on screen)
            for (int slot = 0; slot < 128; slot++)
                if (gPrismOamBattler[slot] == 0 && oam[slot].affineMode != ST_OAM_AFFINE_ERASE && oam[slot].tileNum > tn
                 && oam[slot].tileNum < tn + 64)
                    fprintf(stderr, "[prism] LEAK b%d slot %d tile %d (+%d) pal %d at %d,%d frame %u\n", b, slot,
                            oam[slot].tileNum, oam[slot].tileNum - tn, oam[slot].paletteNum, oam[slot].x, oam[slot].y,
                            gMain.vblankCounter1);
        }
        // the lowest row of the game's picture that still has pixels: when a Pokemon faints the game wipes its
        // picture's bottom rows as it sinks; the overlay is cut at the same line
        {
            const u8 *tiles = (const u8 *)OBJ_VRAM0 + tn * 32;
            int last = -1;
            for (int y = 63; y >= 0 && last < 0; y--)
                for (int tx = 0; tx < 8 && last < 0; tx++)
                {
                    const u8 *row = tiles + ((y / 8) * 8 + tx) * 32 + (y % 8) * 4;
                    if (row[0] | row[1] | row[2] | row[3])
                        last = y;
                }
            gPrismFrame.cut[b] = (u8)(last + 1);
        }
    }
}

static void FreeAnim(struct PrismAnim *a)
{
    for (int i = 0; i < a->n; i++)
    {
        if (a->tex != NULL && a->tex[i] != NULL)
            SDL_DestroyTexture(a->tex[i]);
        if (a->white != NULL && a->white[i] != NULL)
            SDL_DestroyTexture(a->white[i]);
    }
    free(a->tex);
    free(a->white);
    free(a->delay);
    if (a->sheet != NULL)
        SDL_FreeSurface(a->sheet);
    a->sheet = NULL;
    a->tex = a->white = NULL;
    a->delay = NULL;
    a->ok = false;
    a->n = 0;
}

// the still picture with `lift` extra rows (rows between 35% and 75% of its height repeated evenly), feet in place;
// canvas 2 rows taller than the picture
static SDL_Surface *Breathe(SDL_Surface *src, int top, int bot, int lift)
{
    SDL_Surface *out = SDL_CreateRGBSurfaceWithFormat(0, src->w, src->h + 2, 32, SDL_PIXELFORMAT_ARGB8888);
    int h = bot - top, lo = top + h * 35 / 100, hi = top + h * 75 / 100, yo = bot - 1 + 2;
    int dup[2] = {-1, -1};
    if (out == NULL)
        return NULL;
    SDL_FillRect(out, NULL, 0);
    for (int k = 0; k < lift; k++)
        dup[k] = lo + (hi - lo) * (k + 1) / (lift + 1);
    for (int y = bot - 1; y >= 0 && yo >= 0; y--)
    {
        int times = 1 + (y == dup[0]) + (y == dup[1]);
        while (times-- > 0 && yo >= 0)
        {
            memcpy((u8 *)out->pixels + yo * out->pitch, (u8 *)src->pixels + y * src->pitch, src->w * 4);
            yo--;
        }
    }
    return out;
}

static SDL_Texture *MakeTexture(SDL_Renderer *rd, SDL_Surface *s, bool white)
{
    SDL_Texture *t;
    if (white)
    {
        SDL_Surface *w = SDL_ConvertSurfaceFormat(s, SDL_PIXELFORMAT_ARGB8888, 0);
        if (w == NULL)
            return NULL;
        for (int y = 0; y < w->h; y++)
        {
            u32 *row = (u32 *)((u8 *)w->pixels + y * w->pitch);
            for (int x = 0; x < w->w; x++)
                row[x] = (row[x] & 0xFF000000u) | 0x00FFFFFFu;
        }
        t = SDL_CreateTextureFromSurface(rd, w);
        SDL_FreeSurface(w);
    }
    else
        t = SDL_CreateTextureFromSurface(rd, s);
    if (t != NULL)
    {
        SDL_SetTextureBlendMode(t, white ? SDL_BLENDMODE_ADD : SDL_BLENDMODE_BLEND);
        SDL_SetTextureScaleMode(t, SDL_ScaleModeNearest);
    }
    return t;
}

// P5 back pictures in the Outfit Case's colours (Brennan 2026-12-02, day-4 review, Calem: "keep todays color, the
// grey."; 2026-12-03: "The only one that needed to be changed was Calems to the grey. Everyone else's stays whatever
// color they were before." - so only Calem's picture has a layer file): prism/gen5/p~<outfit>-l.png says each pixel's layer (tools/prism/back_layers.py: grey 80 skin, 160 first
// colour, 240 second colour, 0 none), and a layer whose colour is picked is recoloured as src/wj_outfit.c ApplyLayers
// recolours the game's own back sprite: the pixel's shade (its grey next to the brightest of its layer) times the
// colour. A layer left on Default, or a picture with no layer file, keeps the artist's colours.
static void RecolourBack(SDL_Surface *sheet, const char *stem, const u16 *lay)
{
    char path[600];
    SDL_Surface *loaded, *mask;
    u32 white[4] = {1, 1, 1, 1};
    bool any = false;
    for (int i = 1; i < 4; i++)
        any |= lay[i] != 0xFFFF;
    if (!any)
        return;
    snprintf(path, sizeof(path), "%s-l.png", stem);
    loaded = PrismLoadPng(path);
    if (loaded == NULL)
        return;
    mask = SDL_ConvertSurfaceFormat(loaded, SDL_PIXELFORMAT_ARGB8888, 0);
    SDL_FreeSurface(loaded);
    if (mask == NULL)
        return;
    if (mask->w != sheet->w || mask->h != sheet->h || SDL_MUSTLOCK(sheet) || SDL_MUSTLOCK(mask))
    {
        SDL_FreeSurface(mask);
        return;
    }
    for (int pass = 0; pass < 2; pass++)
        for (int y = 0; y < sheet->h; y++)
        {
            u32 *row = (u32 *)((u8 *)sheet->pixels + y * sheet->pitch);
            const u32 *mrow = (const u32 *)((const u8 *)mask->pixels + y * mask->pitch);
            for (int x = 0; x < sheet->w; x++)
            {
                u32 L = (((mrow[x] >> 16) & 255) + 40) / 80, px = row[x];
                if (L == 0 || L > 3 || (px >> 24) < 128)
                    continue;
                u32 r = (px >> 16) & 255, g = (px >> 8) & 255, bl = px & 255;
                u32 grey = (r * 77 + g * 151 + bl * 28) >> 8;
                if (pass == 0)
                {
                    if (grey > white[L])
                        white[L] = grey;
                    continue;
                }
                u16 c = lay[L];
                if (c == 0xFFFF)
                    continue;
                u32 cr = (c & 31) * 255 / 31, cg = ((c >> 5) & 31) * 255 / 31, cb = ((c >> 10) & 31) * 255 / 31;
                r = cr * grey / white[L], g = cg * grey / white[L], bl = cb * grey / white[L];
                row[x] = (px & 0xFF000000u) | (min(r, 255u) << 16) | (min(g, 255u) << 8) | min(bl, 255u);
            }
        }
    if (getenv("WJPC_PRISM_LOG") != NULL)
        fprintf(stderr, "[prism] %s recoloured: skin %04X first %04X second %04X\n", stem, lay[1], lay[2], lay[3]);
    SDL_FreeSurface(mask);
}

static bool LoadAnim(SDL_Renderer *rd, int b)
{
    struct PrismAnim *a = &sAnim[b];
    struct PrismRec rec = sRec[b];
    const struct PrismPic *pic;
    char path[600];
    SDL_Surface *loaded, *sheet, *first;
    int n;
    FreeAnim(a);
    a->gen = rec.gen;
    if (!rec.valid || rec.entry < 0 || rec.entry >= sPicCount)
        return false;
    pic = &sPics[rec.entry];
    snprintf(path, sizeof(path), "%s.png", pic->stem);
    loaded = PrismLoadPng(path);
    if (loaded == NULL)
    {
        if (sLog > 0)
            fprintf(stderr, "[prism] LOADFAIL %s%s\n", PrismDir(), path);
        return false;
    }
    sheet = SDL_ConvertSurfaceFormat(loaded, SDL_PIXELFORMAT_ARGB8888, 0);
    SDL_FreeSurface(loaded);
    if (sheet == NULL)
        return false;
    n = pic->n;
    if (sheet->w < pic->w * n || sheet->h < pic->h)
    {
        SDL_FreeSurface(sheet);
        return false;
    }
    SDL_SetSurfaceBlendMode(sheet, SDL_BLENDMODE_NONE);
    if (rec.trainer && rec.back)
        RecolourBack(sheet, pic->stem, rec.lay);
    first = SDL_CreateRGBSurfaceWithFormat(0, pic->w, pic->h, 32, SDL_PIXELFORMAT_ARGB8888);
    if (first == NULL)
    {
        SDL_FreeSurface(sheet);
        return false;
    }
    SDL_Rect r0 = {0, 0, pic->w, pic->h};
    SDL_BlitSurface(sheet, &r0, first, NULL);
    // the first frame's box
    int l = first->w, t = first->h, r = -1, bt = -1;
    for (int y = 0; y < first->h; y++)
    {
        const u32 *row = (const u32 *)((const u8 *)first->pixels + y * first->pitch);
        for (int x = 0; x < first->w; x++)
            if ((row[x] >> 24) >= 128)
            {
                if (x < l) l = x;
                if (x > r) r = x;
                if (y < t) t = y;
                if (y > bt) bt = y;
            }
    }
    if (r < 0)
    {
        SDL_FreeSurface(first);
        SDL_FreeSurface(sheet);
        return false;
    }
    // A trainer picture stays still: Brennan 2026-12-02 (day-2 review, after the breathing video): "no breathing
    // animations for trainers, they dont look good." (The test aid that made that video is gone.)
    bool trainerStill = rec.trainer;
    if (rec.trainer && rec.back)
        n = pic->n; // P5 back pictures: its poses, picked by the game's own frame (PickFrame is not used)
    a->still = n == 1;
    a->n = a->still ? (trainerStill ? 1 : 3) : n;
    a->tex = calloc(a->n, sizeof(*a->tex));
    a->white = calloc(a->n, sizeof(*a->white));
    a->delay = calloc(a->n, sizeof(*a->delay));
    if (a->tex == NULL || a->white == NULL || a->delay == NULL)
    {
        SDL_FreeSurface(first);
        SDL_FreeSurface(sheet);
        FreeAnim(a);
        return false;
    }
    int lift = a->still && !trainerStill ? 2 : 0; // stills sit 2 rows lower in a canvas 2 rows taller
    a->cw = pic->w;
    a->ch = pic->h + lift;
    a->fx = (l + r + 1) / 2, a->fy = bt + 1 + lift, a->hgt = bt + 1 - t;
    a->tx = (l + r + 1) / 2, a->ty = t + lift, a->wid = r + 1 - l;
    {
        // the box of every frame together (Brennan 2026-12-10, day-52 review: Chingling's back "way too low" - its
        // first frame is 36 rows tall but its arms swing up to 61: sized by the first frame it was made too big
        // and then pulled down under the text box)
        int ul = l, ur = r, ut = t, ub = bt;
        for (int i = 1; i < n; i++)
        {
            for (int y = 0; y < pic->h; y++)
            {
                const u32 *row = (const u32 *)((const u8 *)sheet->pixels + y * sheet->pitch) + i * pic->w;
                for (int x = 0; x < pic->w; x++)
                    if ((row[x] >> 24) >= 128)
                    {
                        if (x < ul) ul = x;
                        if (x > ur) ur = x;
                        if (y < ut) ut = y;
                        if (y > ub) ub = y;
                    }
            }
        }
        a->uty = ut + lift, a->uwid = ur + 1 - ul, a->uhgt = ub + 1 - ut, a->ufy = ub + 1 + lift;
    }
    a->scale = 0;
    if (rec.trainer && !rec.back) // (a back picture: as wide as the game's own, like a Pokemon's back - DrawOverlay)
    {
        // One scale for every trainer picture (question 4, answer B; tools/prism/mockup_trainer_size.py): an 80x80
        // picture (Showdown's / the DS's canvas) fills the game's 64x64 frame, Kyledove's 160x160 2x drawings count
        // as half; a picture that came cropped (no canvas) gets the 80x80 one. A picture with its canvas stands on
        // the frame as the DS draws it (canvas bottom centre on the frame's bottom centre); a cropped one stands
        // with its feet there.
        bool canvas = pic->w == pic->h && (pic->w == 64 || pic->w == 80 || pic->w == 160);
        int big = pic->w > pic->h ? pic->w : pic->h;
        a->scale = pic->w >= 160 && pic->h >= 160 ? 160 : (big > 80 ? big : 80);
        if (pic->w == 64 && pic->h == 64)
            a->scale = 64; // a GBA-size picture (Brennan's Sis and Bro, 2026-12-02): pixel for pixel
        if (canvas)
            a->fx = pic->w / 2, a->fy = pic->h + lift;
    }
    if (a->still)
    {
        if (trainerStill)
        {
            a->tex[0] = MakeTexture(rd, first, false);
            a->white[0] = MakeTexture(rd, first, true);
        }
        for (int k = 0; k < a->n && !trainerStill; k++)
        {
            SDL_Surface *s = Breathe(first, t, bt + 1, k);
            if (s == NULL)
                continue;
            a->tex[k] = MakeTexture(rd, s, false);
            a->white[k] = MakeTexture(rd, s, true);
            SDL_FreeSurface(s);
        }
    }
    else
    {
        a->total = 0;
        for (int i = 0; i < n; i++)
        {
            a->delay[i] = pic->delay[i] >= 20 ? pic->delay[i] : 100;
            a->total += a->delay[i];
        }
        a->tex[0] = MakeTexture(rd, first, false);
        a->sheet = sheet; // kept: the other frames are made when first shown
        a->frameW = pic->w;
        sheet = NULL;
    }
    SDL_FreeSurface(first);
    if (sheet != NULL)
        SDL_FreeSurface(sheet);
    a->ok = a->tex[0] != NULL;
    return a->ok;
}

// frame i's texture (white: its silhouette for adding a colour), made from the sheet the first time it is needed
static SDL_Texture *FrameTexture(SDL_Renderer *rd, struct PrismAnim *a, int i, bool white)
{
    SDL_Texture **slot = white ? &a->white[i] : &a->tex[i];
    if (*slot == NULL && a->sheet != NULL)
    {
        SDL_Surface *s = SDL_CreateRGBSurfaceWithFormat(0, a->frameW, a->sheet->h, 32, SDL_PIXELFORMAT_ARGB8888);
        SDL_Rect ri = {i * a->frameW, 0, a->frameW, a->sheet->h};
        if (s == NULL)
            return NULL;
        SDL_BlitSurface(a->sheet, &ri, s, NULL);
        *slot = MakeTexture(rd, s, white);
        SDL_FreeSurface(s);
    }
    return *slot;
}

static int PickFrame(const struct PrismAnim *a, Uint32 ms)
{
    if (a->still && a->n == 1)
        return 0;
    if (a->still)
    {
        // 0..2..0 eased, 1.6 s (mockup_breathing.py lift_at)
        double p = (ms % 1600) / 1600.0, v = (1.0 - cos(2.0 * M_PI * p)) / 2.0;
        return (int)lround(v * 2.0);
    }
    if (a->total <= 0)
        return 0;
    int m = ms % a->total, k = 0;
    while (k < a->n - 1 && m >= a->delay[k])
        m -= a->delay[k++];
    return k;
}

// a battler's palette as drawn against its palette as loaded: per channel, drawn = loaded * mul + add (0..1 / 0..255)
static void FitTint(const u16 *base, const u16 *now, float mul[3], float add[3])
{
    for (int c = 0; c < 3; c++)
    {
        double sx = 0, sy = 0, sxx = 0, sxy = 0;
        int n = 0;
        for (int i = 1; i < 16; i++)
        {
            double x = (base[i] >> (c * 5)) & 31, y = (now[i] >> (c * 5)) & 31;
            sx += x, sy += y, sxx += x * x, sxy += x * y, n++;
        }
        double var = sxx - sx * sx / n, slope = var > 0.5 ? (sxy - sx * sy / n) / var : 1.0;
        if (slope < 0.0)
            slope = 0.0;
        if (slope > 1.0)
            slope = 1.0;
        double icpt = (sy - slope * sx) / n;
        if (fabs(slope - 1.0) < 0.02 && fabs(icpt) < 0.3)
            slope = 1.0, icpt = 0.0;
        mul[c] = (float)slope;
        add[c] = (float)(icpt * 255.0 / 31.0);
        if (add[c] < 0.0f)
            add[c] = 0.0f;
    }
}

// Draw every battler's Black/White sprite over the game picture that was just drawn into `vp` (the game area in
// the current render target; GBA pixel (x, y) of the picture's source rectangle is at vp.x + (x - srcX) * vp.w /
// srcW). fx, fy: GBA pixel -> window pixels of the final picture (true shape is square in the window).
void Prism_DrawOverlay(SDL_Renderer *rd, const struct PrismFrame *f, SDL_Rect vp, int srcX, int srcY, int srcW,
                       int srcH, float fx, float fy)
{
    if (f == NULL || !f->any)
        return;
    float dx = (float)vp.w / srcW, dy = (float)vp.h / srcH;
    // game time (60 frames a second, like the game's own sprites: paused with the game, faster at fast forward;
    // test recordings show the animation as it plays)
    Uint32 ms = (Uint32)((u64)gMain.vblankCounter1 * 1000u / 60u);
    SDL_Rect oldClip;
    SDL_bool hadClip = SDL_RenderIsClipEnabled(rd);
    SDL_RenderGetClipRect(rd, &oldClip);
    // Owners drawn back to front: a move's copy of a battler on BG1/BG2 first, then the sprites' boxes (a higher
    // priority value, then a higher OAM slot, is further back). A sprite's Black/White picture may also show inside
    // the boxes of replaced sprites in front of it (they are drawn after it, over it where they are not see-through):
    // two Pokemon whose boxes overlap in a double battle (before, the one behind was cut along the front one's box
    // edge), a picture and its shadow on the summary screen.
    // Project Prism - Change 10 (Brennan 2026-12-11 22:31: "whenever battling pokemon, using moves whenever the pokemon
    // moves forward cuts off the sprites ... my idea is the moveset has a box around it or the pokemon sprites when
    // moving forward that box shows over the other pokemon"): when a move draws a Pokemon on a background (its copy
    // on BG1/BG2 - Struggle, Tackle, Fury Cutter: monbg) its picture showed only where no other Pokemon's box was in
    // front, and the other Pokemon's box reaches far past its 64x64 (PRISM_GROW, for the big pictures): the Pokemon
    // was cut off along that box's edge. Its picture may show inside those boxes too, as the sprites' pictures do.
    // WJPC_PRISM_BG_UNDER_BOXES_OLD=1: as before.
    static int sBgUnderBoxesOld = -1;
    if (sBgUnderBoxesOld < 0)
        sBgUnderBoxesOld = getenv("WJPC_PRISM_BG_UNDER_BOXES_OLD") != NULL;
    int order[PRISM_OWNERS], rank[PRISM_OWNERS + 1], nOrder = 0, firstOam;
    for (int o = 129; o <= PRISM_OWNERS; o++)
        if (f->box[o - 1].seen)
            order[nOrder++] = o;
    firstOam = nOrder;
    for (int o = 128; o >= 1; o--)
        if (f->box[o - 1].seen)
            order[nOrder++] = o;
    for (int i = firstOam + 1; i < nOrder; i++)
        for (int j = i; j > firstOam && f->box[order[j - 1] - 1].prio < f->box[order[j] - 1].prio; j--)
        {
            int t = order[j]; order[j] = order[j - 1]; order[j - 1] = t;
        }
    for (int o = 0; o <= PRISM_OWNERS; o++)
        rank[o] = -1;
    for (int i = 0; i < nOrder; i++)
        rank[order[i]] = i;
    for (int oi = 0; oi < nOrder; oi++)
    {
        int o = order[oi];
        const struct PrismBox *bx = &f->box[o - 1];
        if (!bx->seen)
            continue;
        int b = f->ownerBattler[o - 1];
        if (b >= PRISM_SUBJECTS)
            continue;
        struct PrismAnim *a = &sAnim[b];
        struct PrismRec rec = sRec[b];
        if (a->gen != rec.gen && !LoadAnim(rd, b))
        {
            sFailedGen[b] = rec.gen; // next pictures draw the game's own sprite
            continue;
        }
        if (!a->ok)
            continue;
        // the game's sprite: screen -> texture matrix M (8.8), its inverse A
        double m00 = 1, m01 = 0, m10 = 0, m11 = 1;
        if (bx->affine)
            m00 = bx->m[0] / 256.0, m01 = bx->m[1] / 256.0, m10 = bx->m[2] / 256.0, m11 = bx->m[3] / 256.0;
        else
        {
            if (bx->flipX) m00 = -1;
            if (bx->flipY) m11 = -1;
        }
        double det = m00 * m11 - m01 * m10;
        if (fabs(det) < 1e-6)
            continue;
        double a00 = m11 / det, a01 = -m01 / det, a10 = -m10 / det, a11 = m00 / det;
        int rw = bx->w * (bx->dbl ? 2 : 1), rh = bx->h * (bx->dbl ? 2 : 1);
        double cx = bx->x + rw / 2.0, cy = bx->y + rh / 2.0;
        // The anchor (Brennan's mock-ups, 2026-11-29): the foe's sprite as tall as the game's, feet on its feet; the
        // player's (back) sprite as wide as the game's, top on its top (its bottom runs under the text box, as the
        // game's does). In the game's 64x64 picture, then on screen through the OAM's matrix.
        double gx = (rec.l + rec.r + 1) / 2.0, gy = rec.back ? rec.t : rec.b + 1;
        int ancX = rec.back ? a->tx : a->fx, ancY = rec.back ? a->ty : a->fy;
        double k = rec.back ? (double)(rec.r + 1 - rec.l) / a->wid  // game pixels per Black/White pixel
                            : (double)(rec.b + 1 - rec.t) / a->hgt;
        if (rec.back && !rec.trainer && b < PRISM_BATTLERS)
        {
            // A battle Pokemon's back (Brennan 2026-12-10, day-45 review: "some bigger pokemon are shrunk and brought
            // too forward in the battle making them in the middle of the screen. Bring them closer to the front and
            // where they should be located at the bottom left side." - Onix, Rhydon, Aerodactyl, Moltres, Dragonair
            // "too small"/"too forward", Gastly and Mankey "too low"). Before: as wide as the game's own sprite, top on
            // its top - a big Pokemon shrunk (Onix 0.63, Moltres 0.50) and a small one blown up (Bulbasaur 1.6), and a
            // tall one pushed down. Now, as in Black-White: every back picture at one size (PRISM_BACK_SCALE, the
            // middle of the old sizes, so a Zangoose-sized one stays as it was), standing on the game's sprite's
            // bottom, centred on it - a big one reaches up and out from the bottom left, a small one stays small.
            k = PRISM_BACK_SCALE;
            // A small one made bigger (Brennan 2026-12-10, day-46 answer 1 "B", day-47 answer "B": at least 52 game
            // pixels on its longer side) and a medium one kept medium (day-48 review: "Medium pokemon need to stay
            // medium not be small like the small pokemon", box on Butterfree): the size on screen of its longer side
            // grows evenly from PRISM_BACK_MIN (a Black-White side of PRISM_BACK_SMALL or less) to the one-size
            // scale's own size at PRISM_BACK_BIG, so a medium one stays between the small ones and the big ones
            // (test aids: WJPC_PRISM_BACKMIN=N, WJPC_PRISM_BACKBIG=N)
            {
                static int minSide = -1, bigSide = -1;
                if (minSide < 0)
                {
                    minSide = getenv("WJPC_PRISM_BACKMIN") != NULL ? atoi(getenv("WJPC_PRISM_BACKMIN")) : PRISM_BACK_MIN;
                    bigSide = getenv("WJPC_PRISM_BACKBIG") != NULL ? atoi(getenv("WJPC_PRISM_BACKBIG")) : PRISM_BACK_BIG;
                }
                int side = a->uwid > a->uhgt ? a->uwid : a->uhgt; // (every frame together)
                double want = k * side;
                if (side > 0 && side <= PRISM_BACK_SMALL)
                    want = minSide;
                else if (side > 0 && side < bigSide)
                    want = minSide + (side - PRISM_BACK_SMALL) * (k * bigSide - minSide) / (bigSide - PRISM_BACK_SMALL);
                if (side > 0 && want > k * side)
                    k = want / side;
                // ... and the Pokemon's real height counts too (Brennan 2026-12-10, day-54 review: "Some of the first
                // evolution pokemon are a little big. Like trapinch and Aron they just need to be a little smaller",
                // boxes on Trapinch and Aron "Too big", on Electivire "Too small" - by picture size alone a 0.4 m Aron
                // came out 72 and a 1.8 m Electivire about the same): times (height / PRISM_BACK_HREF) to the power
                // PRISM_BACK_HPOW, kept between PRISM_BACK_HMIN and PRISM_BACK_HMAX (test aid: WJPC_PRISM_HPOW=N, in
                // hundredths)
                {
                    static double hpow = -1;
                    if (hpow < 0)
                        hpow = getenv("WJPC_PRISM_HPOW") != NULL ? atoi(getenv("WJPC_PRISM_HPOW")) / 100.0 : PRISM_BACK_HPOW;
                    int dm = gSpeciesInfo[SanitizeSpeciesId(rec.species)].height; // decimetres
                    if (dm > 0 && hpow > 0)
                    {
                        double f = pow(dm / PRISM_BACK_HREF, hpow);
                        // (a double battle: only smaller - the day-49 layout he OK'd stays as it was for the big ones)
                        double fmax = (gBattleTypeFlags & BATTLE_TYPE_DOUBLE) ? 1.0 : PRISM_BACK_HMAX;
                        k *= f < PRISM_BACK_HMIN ? PRISM_BACK_HMIN : f > fmax ? fmax : f;
                    }
                }
            }
            // Its feet on one line for every species (Brennan 2026-12-10, day-52 review: "some pokemon sit lower than
            // the screen and is hard to see. some small sprites sit too high, they look to be more in the middle they
            // need to be lowered" - Chingling, Timburr, Chandelure under the text box, Smoochum up in the middle).
            // Before, it stood on the game's own sprite's bottom, which the game moves down per species
            // (backPicYOffset: its sprite's bottom then runs under the text box, or for a short sprite stays high).
            // Now the game's place without that move: the bottom of the 64x64 frame of a sprite with no offset - in a
            // single battle screen line PRISM_BACK_FEET_Y, the top of the text box.
            gy = 64 + 1 - gSpeciesInfo[SanitizeSpeciesId(rec.species)].backPicYOffset;
            // (standing on the lowest point of any frame: Milcery's bounce takes it 7 rows below its first frame,
            // which went under the text box)
            ancX = a->fx, ancY = a->still ? a->fy : a->ufy;
            // A very big one is pulled down (Brennan 2026-12-10, day-46 review: "the bigger pokemon sprites go up and
            // into the enemy HP bar and cuts off their heads, maybe if the pokemon is very big we pull them down a bit
            // like the original games sprites so that the tops don't get cut off"): its highest point (any frame of
            // its animation - the top of its picture; a still's own top) no higher than the bottom of the foe's HP
            // box. The game's sprite stands at screen line PRISM_BACK_FEET_Y, so the top is that minus its reach.
            {
                // (a still's breathing stretches it up to 2 rows taller)
                int reach = a->still ? a->fy - (a->ty - 2) : a->uhgt;
                double top = PRISM_BACK_FEET_Y - reach * k;
                if (gBattleTypeFlags & BATTLE_TYPE_DOUBLE)
                {
                    // a double battle (day-47 box on Lugia: "Handle this. Too low in double battles."): pulled down
                    // below both foe HP boxes a big one was mostly gone, so instead it is made smaller until it fits
                    // between them and the text box, feet where they were, and moved in from the screen's left edge
                    // ... (day-48 review: "They're too small."): made smaller only down to PRISM_BACK_DOUBLE_MIN of
                    // its size; if that still does not fit, the rest is pulled down (test aid: WJPC_PRISM_DMIN=f)
                    static double dmin = -1;
                    if (dmin < 0)
                        dmin = getenv("WJPC_PRISM_DMIN") != NULL ? atof(getenv("WJPC_PRISM_DMIN")) : PRISM_BACK_DOUBLE_MIN;
                    if (top < PRISM_BACK_TOP_DOUBLE)
                    {
                        double fit = (PRISM_BACK_FEET_Y - PRISM_BACK_TOP_DOUBLE) / (double)reach;
                        k = fit > k * dmin ? fit : k * dmin;
                        top = PRISM_BACK_FEET_Y - reach * k;
                        if (top < PRISM_BACK_TOP_DOUBLE)
                            gy += PRISM_BACK_TOP_DOUBLE - top;
                    }
                    // (its picture's left edge on the screen, while the game's sprite is not turned or scaled)
                    double left = bx->x + gx - ancX * k;
                    bool plain = !bx->affine || (bx->m[0] == 256 && bx->m[1] == 0 && bx->m[2] == 0 && bx->m[3] == 256);
                    if (left < 0 && plain && !bx->dbl)
                        gx -= left;
                }
                else
                {
                    // ... pulled down only a bit (Brennan 2026-12-10, day-52 review: "some pokemon sit lower than the
                    // screen and is hard to see" - Timburr, Chandelure, Chingling "way too low": their animation
                    // reaches high, so they were pulled down until most of them was under the text box): at most
                    // PRISM_BACK_PULL game pixels (day-53 answer 1 "C": 20); if it still reaches into the HP box it is
                    // made smaller until it fits (test aid: WJPC_PRISM_PULL=N). And every back stands a little lower
                    // (day-53 review: "the now just needs to be lowered a bit more", Tauros "i like this size but needs
                    // to be lowered so that its not so high up"): at least PRISM_BACK_DROP under the text box's top
                    // (test aid: WJPC_PRISM_DROP=N)
                    static int pullMax = -1, drop = -1;
                    if (pullMax < 0)
                    {
                        pullMax = getenv("WJPC_PRISM_PULL") != NULL ? atoi(getenv("WJPC_PRISM_PULL")) : PRISM_BACK_PULL;
                        drop = getenv("WJPC_PRISM_DROP") != NULL ? atoi(getenv("WJPC_PRISM_DROP")) : PRISM_BACK_DROP;
                        if (pullMax < drop)
                            pullMax = drop;
                    }
                    double need = PRISM_BACK_TOP_SINGLE - top;
                    int maxHere = pullMax;
                    // ... only as far as its resting body needs (day-54 battle check: Timburr, Tympole, Gurdurr sank
                    // under the text box again - not big themselves, their animation lifts a log or hops high, and the
                    // pull-down for big ones took their resting body down with it): the pull-down is at most what
                    // its first frame is taller than the room under the HP box
                    {
                        double rest = (a->fy - a->ty) * k - (PRISM_BACK_FEET_Y - PRISM_BACK_TOP_SINGLE);
                        int restPull = rest > drop ? (int)ceil(rest) : drop;
                        if (restPull < maxHere)
                            maxHere = restPull;
                    }
                    // Chandelure at its full size, pulled down as far as that takes (day-53 box: "chandelure needs to be
                    // a big sprite it looks to small, its okay to move it lower and bring it bigger if it cuts off some
                    // of the bottom") ... but not so far that its lamp goes under the text box (Brennan 2026-12-10 21:46,
                    // on the full-size one pulled down 32: "this is too low for reference, needs to be brought up a little
                    // higher."): pulled down at most PRISM_BACK_PULL_CHANDELURE, the rest made smaller (test aid:
                    // WJPC_PRISM_CPULL=N)
                    static int cPull = -1;
                    if (cPull < 0)
                        cPull = getenv("WJPC_PRISM_CPULL") != NULL ? atoi(getenv("WJPC_PRISM_CPULL")) : PRISM_BACK_PULL_CHANDELURE;
                    if (SanitizeSpeciesId(rec.species) == SPECIES_CHANDELURE)
                        maxHere = cPull > drop ? cPull : drop;
                    if (need > maxHere && reach > 0)
                    {
                        k = (PRISM_BACK_FEET_Y + maxHere - PRISM_BACK_TOP_SINGLE) / (double)reach;
                        need = maxHere;
                    }
                    gy += need > drop ? need : drop;
                    // (Brennan 2026-12-11, Project Prism - Change 1 answer 1 "B": "Specifically noticed breeloom standing
                    // above the text box which is way to high. But lower all 8 pixels" - every single battle back, the
                    // pulled-down big ones too; test aid: WJPC_PRISM_LOWER=N)
                    static int lower = -1;
                    if (lower < 0)
                        lower = getenv("WJPC_PRISM_LOWER") != NULL ? atoi(getenv("WJPC_PRISM_LOWER")) : PRISM_BACK_LOWER;
                    gy += lower;
                }
            }
        }
        if (rec.trainer && rec.back)
        {
            k = 64.0 / 80.0; // the one trainer scale (Brennan's "B": the DS's 80 pixels fill the game's 64), top on top
            // ... unless that leaves its bottom above the game's (Brennan 2026-12-02, day-4 review: "lucas sprite is
            // way too forward." - the game's Lucas has a tall beret, so top on top lifted the smaller HeartGold/
            // SoulSilver-style figure off the bottom): then it stands on the game's bottom instead
            if (rec.t + (a->fy - a->ty) * k < rec.b + 1)
                gy = rec.b + 1, ancY = a->fy;
            if (a->cw == 64 && a->ch == 64)
            {
                // a GBA-style back of 64x64 frames: drawn as the game draws its own, frame on frame
                k = 1.0, gx = bx->w / 2.0, gy = 0, ancX = 32, ancY = 0;
            }
        }
        if (rec.trainer && a->scale > 0)
        {
            // trainer pictures: one scale, standing on the bottom centre of the game's frame (LoadAnim)
            gx = bx->w / 2.0, gy = bx->h;
            k = (double)bx->h / a->scale;
            if (rec.frame64)
            {
                // the VS screen: the box shows the top of the 64x64 frame, so the frame (not the box) gives the place
                gx = 32.0, gy = 64.0;
                k = 64.0 / a->scale;
            }
        }
        double ftx = gx - bx->w / 2.0, fty = gy - bx->h / 2.0;
        double feetX = cx + a00 * ftx + a01 * fty, feetY = cy + a10 * ftx + a11 * fty;
        float px = vp.x + (float)((feetX - srcX) * dx), py = vp.y + (float)((feetY - srcY) * dy);
        double sx = k * fy * dx / fx, sy = k * dy;             // drawing-target pixels per Black/White pixel
        double ax = sqrt(a00 * a00 + a10 * a10), ay = sqrt(a01 * a01 + a11 * a11);
        double ang = atan2(a10, a00) * 180.0 / M_PI;
        SDL_RendererFlip flip = SDL_FLIP_NONE;
        if (a00 * a11 - a01 * a10 < 0)
        {
            flip = SDL_FLIP_HORIZONTAL;
            ax = -ax;
            ang = atan2(-a10, -a00) * 180.0 / M_PI;
            ax = -ax;
        }
        // the game's picture lost its bottom rows (fainting): cut the overlay at that line on screen
        float cutY = 1e9f;
        if (!bx->onBg && f->cut[b] < rec.b + 1)
            cutY = vp.y + (float)((cy + a11 * (f->cut[b] - bx->h / 2.0) - srcY) * dy);
        int fr = rec.trainer && rec.back ? (f->pose[b] < a->n ? f->pose[b] : a->n - 1) : PickFrame(a, ms);
        if (getenv("WJPC_PRISM_LOG") != NULL) // test aid: what each battler's overlay is drawn from
            fprintf(stderr, "[prism] o%d b%d bg%d oam %d,%d %dx%d aff %d dbl %d m %d %d %d %d pal %d prio %d -> feet %.1f,%.1f k %.3f "
                    "ax %.3f ay %.3f ang %.1f frame %d semi %d bld %04x %04x %04x fx %u/%u\n", o, b, bx->onBg, bx->x, bx->y, bx->w, bx->h, bx->affine, bx->dbl, bx->m[0],
                    bx->m[1], bx->m[2], bx->m[3], bx->pal, bx->prio, feetX, feetY, k, ax, ay, ang, fr, bx->semi, f->bldcnt, f->bldalpha,
                    f->bldy, f->fxOn[o - 1], f->fxOff[o - 1]);
        SDL_Texture *tex = FrameTexture(rd, a, fr, false), *wt = NULL;
        if (tex == NULL)
            continue;
        SDL_FRect dst;
        dst.w = (float)(a->cw * sx * ax);
        dst.h = (float)(a->ch * sy * ay);
        dst.x = px - (float)(ancX * sx * ax);
        dst.y = py - (float)(ancY * sy * ay);
        if (flip == SDL_FLIP_HORIZONTAL)
            dst.x = px - (float)((a->cw - ancX) * sx * ax);
        SDL_FPoint ctr = {px - dst.x, py - dst.y};
        // colours
        float mul[3], add[3];
        FitTint(rec.pal, bx->onBg ? &f->bgPal[bx->pal * 16] : &f->objPal[bx->pal * 16], mul, add);
        u8 alpha = 255;
        int mode = (f->bldcnt >> 6) & 3;
        u16 tgt1 = bx->onBg ? (1 << bx->onBg) : BLDCNT_TGT1_OBJ;
        // a window that switches colour effects off over most of the picture (the starter choice's white circle):
        // no fade or blend for it, as the game's own sprite gets none there (2026-12-02: the starter was drawn dark)
        if (f->fxOff[o - 1] > f->fxOn[o - 1])
            tgt1 = 0;
        float mul0[3] = {mul[0], mul[1], mul[2]}, add0[3] = {add[0], add[1], add[2]}; // before brightness
        if ((f->bldcnt & tgt1) && (mode == 2 || mode == 3))
        {
            float e = (f->bldy & 31) > 16 ? 1.0f : (f->bldy & 31) / 16.0f;
            for (int c = 0; c < 3; c++)
            {
                mul[c] *= 1.0f - e;
                add[c] = add[c] * (1.0f - e) + (mode == 2 ? 255.0f * e : 0.0f);
            }
        }
        if (bx->semi || ((f->bldcnt & tgt1) && mode == 1))
        {
            int eva = f->bldalpha & 31;
            alpha = (u8)(eva >= 16 ? 255 : eva * 255 / 16);
        }
        SDL_SetTextureColorMod(tex, (u8)(mul[0] * 255.0f + 0.5f), (u8)(mul[1] * 255.0f + 0.5f), (u8)(mul[2] * 255.0f + 0.5f));
        SDL_SetTextureAlphaMod(tex, alpha);
        bool addPass = add[0] > 0.5f || add[1] > 0.5f || add[2] > 0.5f;
        // per-line brightness (the VS screen's white fade runs down the screen line by line): the white pass may be needed
        bool perLine = false;
        if (f->lineSet && !bx->onBg)
            for (int y = 1; y < DISPLAY_HEIGHT && !perLine; y++)
                perLine = f->lineBldcnt[y] != f->lineBldcnt[0] || f->lineBldy[y] != f->lineBldy[0];
        if (perLine)
            addPass = true;
        if (addPass && (wt = FrameTexture(rd, a, fr, true)) == NULL)
            addPass = false;
        if (addPass)
        {
            SDL_SetTextureColorMod(wt, (u8)(add[0] > 255 ? 255 : add[0]), (u8)(add[1] > 255 ? 255 : add[1]),
                                   (u8)(add[2] > 255 ? 255 : add[2]));
            SDL_SetTextureAlphaMod(wt, alpha);
        }
        // inside the mask: runs of GBA pixels, rows with the same runs merged
        int prevRuns[2 * DISPLAY_WIDTH], nPrev = 0, y0 = 0;
        for (int y = srcY; y <= srcY + srcH; y++)
        {
            int runs[2 * DISPLAY_WIDTH], n = 0;
            if (y < srcY + srcH && y < DISPLAY_HEIGHT)
                for (int x = srcX; x < srcX + srcW && x < DISPLAY_WIDTH; x++)
                    if (f->mask[y][x] == o || ((o <= 128 || !sBgUnderBoxesOld) && f->mask[y][x] != 0 && f->mask[y][x] <= 128
                                               && rank[f->mask[y][x]] > oi))
                    {
                        int s = x;
                        while (x + 1 < srcX + srcW && x + 1 < DISPLAY_WIDTH
                            && (f->mask[y][x + 1] == o || ((o <= 128 || !sBgUnderBoxesOld) && f->mask[y][x + 1] != 0
                                                            && f->mask[y][x + 1] <= 128 && rank[f->mask[y][x + 1]] > oi)))
                            x++;
                        runs[n++] = s;
                        runs[n++] = x + 1;
                    }
            if (n == nPrev && memcmp(runs, prevRuns, n * sizeof(int)) == 0 && y < srcY + srcH
             && !(perLine && y < DISPLAY_HEIGHT && y0 < DISPLAY_HEIGHT
                  && (f->lineBldcnt[y] != f->lineBldcnt[y0] || f->lineBldy[y] != f->lineBldy[y0])))
                continue;
            if (perLine && y0 < DISPLAY_HEIGHT && nPrev > 0)
            {
                // the colour these rows get: the palette fit, then this line's brighten/darken
                u16 lc = f->lineBldcnt[y0], ly = f->lineBldy[y0];
                int lm = (lc >> 6) & 3;
                float m2[3], a2[3];
                for (int c = 0; c < 3; c++)
                    m2[c] = mul0[c], a2[c] = add0[c];
                if ((lc & tgt1) && (lm == 2 || lm == 3))
                {
                    float e = (ly & 31) > 16 ? 1.0f : (ly & 31) / 16.0f;
                    for (int c = 0; c < 3; c++)
                    {
                        m2[c] *= 1.0f - e;
                        a2[c] = a2[c] * (1.0f - e) + (lm == 2 ? 255.0f * e : 0.0f);
                    }
                }
                SDL_SetTextureColorMod(tex, (u8)(m2[0] * 255.0f + 0.5f), (u8)(m2[1] * 255.0f + 0.5f), (u8)(m2[2] * 255.0f + 0.5f));
                if (wt != NULL)
                    SDL_SetTextureColorMod(wt, (u8)(a2[0] > 255 ? 255 : a2[0]), (u8)(a2[1] > 255 ? 255 : a2[1]),
                                           (u8)(a2[2] > 255 ? 255 : a2[2]));
            }
            for (int i = 0; i < nPrev; i += 2)
            {
                int X0 = vp.x + (int)floorf((prevRuns[i] - srcX) * dx), X1 = vp.x + (int)floorf((prevRuns[i + 1] - srcX) * dx);
                int Y0 = vp.y + (int)floorf((y0 - srcY) * dy), Y1 = vp.y + (int)floorf((y - srcY) * dy);
                if (Y1 > cutY)
                    Y1 = (int)floorf(cutY);
                SDL_Rect clip = {X0, Y0, X1 - X0, Y1 - Y0};
                if (clip.w <= 0 || clip.h <= 0)
                    continue;
                SDL_RenderSetClipRect(rd, &clip);
                SDL_RenderCopyExF(rd, tex, NULL, &dst, ang, &ctr, flip);
                if (addPass)
                    SDL_RenderCopyExF(rd, wt, NULL, &dst, ang, &ctr, flip);
            }
            memcpy(prevRuns, runs, n * sizeof(int));
            nPrev = n;
            y0 = y;
        }
    }
    SDL_RenderSetClipRect(rd, hadClip ? &oldClip : NULL);
}
