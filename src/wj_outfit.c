#include "global.h"
#include "data.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "field_weather.h"
#include "item.h"
#include "main.h"
#include "menu.h"
#include "palette.h"
#include "random.h"
#include "script.h"
#include "sound.h"
#include "sprite.h"
#include "string_util.h"
#include "strings.h"
#include "task.h"
#include "text.h"
#include "window.h"
#include "wj_outfit.h"
#include "constants/event_objects.h"
#include "constants/items.h"
#include "constants/songs.h"
#include "constants/rgb.h"

// Wally's Journey: player outfits. See include/wj_outfit.h.

#define WJ_OUTFIT_MAGIC 0xA8
#define WJ_OUTFIT_MAGIC_087 0xA7 // 0.8.7 had the 20 outfits in a different order

enum { LAYER_NONE, LAYER_SKIN, LAYER_PRIMARY, LAYER_SECONDARY };

struct WJOutfitInfo
{
    const u8 *name;
    u8 gender;
    bool8 hasBack;
    u16 owPal[16];
    u8 owLayers[16];
    u16 frontPal[16];
    u8 frontLayers[16];
    u16 backPal[16];
    u8 backLayers[16];
};

#include "data/wj_outfits.h"

struct WJColour
{
    const u8 *name;
    u8 r, g, b;
};

// The colour each layer's brightest shade turns into; darker shades scale down from it.
static const struct WJColour sColours[] =
{
    {COMPOUND_STRING("Default"), 0, 0, 0},
    {COMPOUND_STRING("Red"),     31,  6,  6},
    {COMPOUND_STRING("Crimson"), 24,  3,  6},
    {COMPOUND_STRING("Orange"),  31, 16,  4},
    {COMPOUND_STRING("Gold"),    31, 24,  6},
    {COMPOUND_STRING("Yellow"),  31, 30,  8},
    {COMPOUND_STRING("Lime"),    18, 31,  6},
    {COMPOUND_STRING("Green"),    6, 24,  8},
    {COMPOUND_STRING("Forest"),   4, 16,  6},
    {COMPOUND_STRING("Teal"),     4, 22, 20},
    {COMPOUND_STRING("Cyan"),     8, 28, 31},
    {COMPOUND_STRING("Sky"),     14, 22, 31},
    {COMPOUND_STRING("Blue"),     6, 12, 31},
    {COMPOUND_STRING("Navy"),     5,  7, 20},
    {COMPOUND_STRING("Purple"),  18,  8, 28},
    {COMPOUND_STRING("Violet"),  24, 16, 31},
    {COMPOUND_STRING("Pink"),    31, 16, 24},
    {COMPOUND_STRING("Magenta"), 28,  6, 22},
    {COMPOUND_STRING("Brown"),   20, 12,  6},
    {COMPOUND_STRING("Tan"),     28, 22, 14},
    {COMPOUND_STRING("White"),   31, 31, 31},
    {COMPOUND_STRING("Silver"),  24, 24, 26},
    {COMPOUND_STRING("Gray"),    16, 16, 18},
    {COMPOUND_STRING("Black"),    7,  7,  8},
};

static const struct WJColour sSkinTones[] =
{
    {COMPOUND_STRING("Default"), 0, 0, 0},
    {COMPOUND_STRING("Tone 1"), 31, 27, 23},
    {COMPOUND_STRING("Tone 2"), 31, 24, 18},
    {COMPOUND_STRING("Tone 3"), 28, 20, 14},
    {COMPOUND_STRING("Tone 4"), 23, 16, 10},
    {COMPOUND_STRING("Tone 5"), 17, 11,  7},
    {COMPOUND_STRING("Tone 6"), 12,  8,  5},
};

EWRAM_DATA u16 gWJPlayerOwPal[16] = {0};
EWRAM_DATA u16 gWJPlayerFrontPal[16] = {0};
EWRAM_DATA u16 gWJPlayerBackPal[16] = {0};
EWRAM_DATA u32 gWJPlayerFrontPicBuf[(sizeof(struct TrainerFrontPicInfo) + 3) / 4] = {0};
EWRAM_DATA u32 gWJPlayerBackPicBuf[(sizeof(struct TrainerBackPicInfo) + 3) / 4] = {0};
// Project Tandem: a friend's outfit in a battle (TRAINER_PIC_WJ_FRIEND), so mine stays as it is
static EWRAM_DATA u16 sWJFriendFrontPal[16] = {0};
static EWRAM_DATA u16 sWJFriendBackPal[16] = {0};
EWRAM_DATA u32 gWJFriendFrontPicBuf[(sizeof(struct TrainerFrontPicInfo) + 3) / 4] = {0};
EWRAM_DATA u32 gWJFriendBackPicBuf[(sizeof(struct TrainerBackPicInfo) + 3) / 4] = {0};

extern const struct TrainerFrontPicInfo gWJOutfitFrontPics[WJ_OUTFIT_COUNT];
extern const struct TrainerBackPicInfo gWJOutfitBackPics[WJ_OUTFIT_COUNT];

// Owner decision 2026-11-02: outfits with no battle back sprite stay out of the Outfit Case until real
// backs exist. A save wearing a hidden one goes back to Brendan/May on load.
// Project Prism (Brennan 2026-12-02, day-3 review): Nate, Rosa and Elio come back - their back pictures
// from the sheets he sent are drawn by prism_bw.c with both Sprites settings ("thats fine"); Selene and
// Victor too, from the back pictures he sent the same evening. "get rid of Leaf, Juliana, Florian": out of
// the Outfit Case. Gloria (22:38): "for gloria, use one that hasnt been used." - paradigmi's female
// trainer back, drawn by prism_bw.c with both settings - so she is shown again too.
static bool32 WJ_OutfitHidden(u32 outfit)
{
    switch (outfit)
    {
    case WJ_OUTFIT_LEAF:
    case WJ_OUTFIT_FLORIAN:
    case WJ_OUTFIT_JULIANA:
    // (Brennan 2026-12-03 19:28, Prism day-6 review: "just get rid of victor and gloria since we cant find certain
    // frames for them." - no running frames to be found for them; out of the Outfit Case, a save wearing one goes
    // back to Brendan/May on load)
    case WJ_OUTFIT_VICTOR:
    case WJ_OUTFIT_GLORIA:
        return TRUE;
    default:
        return FALSE;
    }
}

bool32 WJ_OutfitActive(void)
{
    return gSaveBlock3Ptr->wjOutfitMagic == WJ_OUTFIT_MAGIC && gSaveBlock3Ptr->wjOutfit < WJ_OUTFIT_COUNT;
}

u32 WJ_OutfitId(void)
{
    return gSaveBlock3Ptr->wjOutfit;
}

// (Project Tandem: also a friend's outfit, from its colour choices rather than the save's)
static void LayerColoursFrom(u32 skin, u32 c1, u32 c2, u16 *out)
{
    out[LAYER_NONE] = 0xFFFF;
    out[LAYER_SKIN] = (skin && skin < ARRAY_COUNT(sSkinTones)) ? RGB(sSkinTones[skin].r, sSkinTones[skin].g, sSkinTones[skin].b) : 0xFFFF;
    out[LAYER_PRIMARY] = (c1 && c1 < ARRAY_COUNT(sColours)) ? RGB(sColours[c1].r, sColours[c1].g, sColours[c1].b) : 0xFFFF;
    out[LAYER_SECONDARY] = (c2 && c2 < ARRAY_COUNT(sColours)) ? RGB(sColours[c2].r, sColours[c2].g, sColours[c2].b) : 0xFFFF;
}

static void GetLayerColours(u16 *out)
{
    LayerColoursFrom(gSaveBlock3Ptr->wjOutfitSkin, gSaveBlock3Ptr->wjOutfitColour[0], gSaveBlock3Ptr->wjOutfitColour[1], out);
}

// Project Prism P5 (src/platform/prism_bw.c): the colours picked in the Outfit Case for each layer (0xFFFF: Default),
// so the Black-White back pictures are recoloured like the game's own (Brennan 2026-12-02, Calem: "keep todays
// color, the grey.")
void WJ_OutfitLayerColours(u16 *out)
{
    GetLayerColours(out);
}

static u32 Grey(u16 c)
{
    u32 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31;
    return (r * 77 + g * 151 + b * 28) >> 8;
}

// Recolour each layer: a slot's shade is kept (its grey level relative to the layer's
// brightest slot) and multiplied by the chosen colour.
static void ApplyLayers(const u16 *base, const u8 *layers, const u16 *colours, u16 *out)
{
    u32 i, white[4] = {1, 1, 1, 1};
    for (i = 1; i < 16; i++)
    {
        u32 grey = Grey(base[i]);
        if (layers[i] && grey > white[layers[i]])
            white[layers[i]] = grey;
    }
    out[0] = base[0];
    for (i = 1; i < 16; i++)
    {
        u16 c = colours[layers[i] & 3];
        if (layers[i] == LAYER_NONE || c == 0xFFFF)
        {
            out[i] = base[i];
        }
        else
        {
            u32 grey = Grey(base[i]), w = white[layers[i]];
            u32 r = ((c & 31) * grey) / w, g = (((c >> 5) & 31) * grey) / w, b = (((c >> 10) & 31) * grey) / w;
            out[i] = RGB(min(r, 31), min(g, 31), min(b, 31));
        }
    }
}

#ifdef PORTABLE
static bool8 sPrismOwPal; // Project Prism P5: gWJPlayerOwPal holds a Black-White palette (PrismPlayerGfx)
#endif

void WJ_OutfitRefresh(void)
{
    u16 colours[4];
    const struct WJOutfitInfo *info;
    if (!WJ_OutfitActive())
        return;
    info = &sWJOutfits[gSaveBlock3Ptr->wjOutfit];
    GetLayerColours(colours);
    ApplyLayers(info->owPal, info->owLayers, colours, gWJPlayerOwPal);
#ifdef PORTABLE
    sPrismOwPal = FALSE; // (Project Prism P5: the outfit's own colours again; PrismPlayerGfx puts the Black-White ones back)
#endif
    ApplyLayers(info->frontPal, info->frontLayers, colours, gWJPlayerFrontPal);
    if (info->hasBack)
        ApplyLayers(info->backPal, info->backLayers, colours, gWJPlayerBackPal);
    memcpy(gWJPlayerFrontPicBuf, &gWJOutfitFrontPics[gSaveBlock3Ptr->wjOutfit], sizeof(struct TrainerFrontPicInfo));
    memcpy(gWJPlayerBackPicBuf, &gWJOutfitBackPics[gSaveBlock3Ptr->wjOutfit], sizeof(struct TrainerBackPicInfo));
}

// Project Tandem (src/tandem_overworld.c): my outfit, to send to friends; FALSE when I wear none.
bool32 WJ_OutfitMine(u8 *outfit, u8 *skin, u8 *colour1, u8 *colour2)
{
    if (!WJ_OutfitActive())
        return FALSE;
    *outfit = gSaveBlock3Ptr->wjOutfit;
    *skin = gSaveBlock3Ptr->wjOutfitSkin;
    *colour1 = gSaveBlock3Ptr->wjOutfitColour[0];
    *colour2 = gSaveBlock3Ptr->wjOutfitColour[1];
    return TRUE;
}

// Project Tandem: a friend's outfit in the overworld - its colours (as WJ_OutfitRefresh makes mine).
void WJ_OutfitOwPaletteFor(u32 outfit, u32 skin, u32 colour1, u32 colour2, u16 *out)
{
    u16 colours[4];
    if (outfit >= WJ_OUTFIT_COUNT)
        return;
    LayerColoursFrom(skin, colour1, colour2, colours);
    ApplyLayers(sWJOutfits[outfit].owPal, sWJOutfits[outfit].owLayers, colours, out);
}

// Project Tandem: a friend's card - their outfit's picture and colours in place of mine (TRAINER_PIC_WJ_PLAYER), until
// WJ_OutfitRefresh puts mine back.
void WJ_OutfitShowFriendFront(u32 outfit, u32 skin, u32 colour1, u32 colour2)
{
    u16 colours[4];
    if (outfit >= WJ_OUTFIT_COUNT)
        return;
    LayerColoursFrom(skin, colour1, colour2, colours);
    ApplyLayers(sWJOutfits[outfit].frontPal, sWJOutfits[outfit].frontLayers, colours, gWJPlayerFrontPal);
    memcpy(gWJPlayerFrontPicBuf, &gWJOutfitFrontPics[outfit], sizeof(struct TrainerFrontPicInfo));
}

// Project Tandem: a friend's outfit for a battle with or against them (TRAINER_PIC_WJ_FRIEND) - its pictures with its
// own colours, in buffers of its own so my outfit (TRAINER_PIC_WJ_PLAYER) is untouched. FALSE when the outfit has no
// back picture (the game then uses the plain Brendan/May pictures).
bool32 WJ_OutfitSetFriendPics(u32 outfit, u32 skin, u32 colour1, u32 colour2)
{
    u16 colours[4];
    const u16 *pal;
    if (outfit >= WJ_OUTFIT_COUNT || !sWJOutfits[outfit].hasBack)
        return FALSE;
    LayerColoursFrom(skin, colour1, colour2, colours);
    ApplyLayers(sWJOutfits[outfit].frontPal, sWJOutfits[outfit].frontLayers, colours, sWJFriendFrontPal);
    ApplyLayers(sWJOutfits[outfit].backPal, sWJOutfits[outfit].backLayers, colours, sWJFriendBackPal);
    memcpy(gWJFriendFrontPicBuf, &gWJOutfitFrontPics[outfit], sizeof(struct TrainerFrontPicInfo));
    memcpy(gWJFriendBackPicBuf, &gWJOutfitBackPics[outfit], sizeof(struct TrainerBackPicInfo));
    // (the outfit tables point at my colours: point the copies at the friend's)
    pal = sWJFriendFrontPal;
    memcpy((u8 *)gWJFriendFrontPicBuf + __builtin_offsetof(struct TrainerFrontPicInfo, paletteData), &pal, sizeof(pal));
    pal = sWJFriendBackPal;
    memcpy((u8 *)gWJFriendBackPicBuf + __builtin_offsetof(struct TrainerBackPicInfo, paletteData), &pal, sizeof(pal));
    return TRUE;
}

void WJ_OutfitOnNewGame(void)
{
    gSaveBlock3Ptr->wjOutfitMagic = 0;
    gSaveBlock3Ptr->wjOutfit = 0;
    gSaveBlock3Ptr->wjOutfitSkin = 0;
    gSaveBlock3Ptr->wjOutfitColour[0] = 0;
    gSaveBlock3Ptr->wjOutfitColour[1] = 0;
    if (!CheckBagHasItem(ITEM_OUTFIT_CASE, 1))
        AddBagItem(ITEM_OUTFIT_CASE, 1);
}

void WJ_OutfitOnLoad(void)
{
    if (gSaveBlock3Ptr->wjOutfitMagic == WJ_OUTFIT_MAGIC_087)
    {
        // 0.8.7 had the same 20 outfits in a different order.
        static const u8 sFrom087[] = {
            WJ_OUTFIT_BRENDAN, WJ_OUTFIT_MAY, WJ_OUTFIT_RED, WJ_OUTFIT_LEAF, WJ_OUTFIT_ETHAN, WJ_OUTFIT_LYRA,
            WJ_OUTFIT_LUCAS, WJ_OUTFIT_DAWN, WJ_OUTFIT_HILBERT, WJ_OUTFIT_HILDA, WJ_OUTFIT_NATE, WJ_OUTFIT_ROSA,
            WJ_OUTFIT_CALEM, WJ_OUTFIT_SERENA, WJ_OUTFIT_ELIO, WJ_OUTFIT_SELENE, WJ_OUTFIT_VICTOR, WJ_OUTFIT_GLORIA,
            WJ_OUTFIT_FLORIAN, WJ_OUTFIT_JULIANA,
        };
        u32 old = gSaveBlock3Ptr->wjOutfit;
        gSaveBlock3Ptr->wjOutfitMagic = WJ_OUTFIT_MAGIC;
        gSaveBlock3Ptr->wjOutfit = (old < ARRAY_COUNT(sFrom087)) ? sFrom087[old] : ((gSaveBlock2Ptr->playerGender == MALE) ? WJ_OUTFIT_BRENDAN : WJ_OUTFIT_MAY);
    }
    if (gSaveBlock3Ptr->wjOutfitMagic != WJ_OUTFIT_MAGIC || gSaveBlock3Ptr->wjOutfit >= WJ_OUTFIT_COUNT)
        gSaveBlock3Ptr->wjOutfitMagic = 0;
    else if (WJ_OutfitHidden(gSaveBlock3Ptr->wjOutfit))
        gSaveBlock3Ptr->wjOutfit = (gSaveBlock2Ptr->playerGender == MALE) ? WJ_OUTFIT_BRENDAN : WJ_OUTFIT_MAY;
    if (!CheckBagHasItem(ITEM_OUTFIT_CASE, 1))
        AddBagItem(ITEM_OUTFIT_CASE, 1);
    WJ_OutfitRefresh();
}

#ifdef PORTABLE
// Project Prism P5 (Brennan 2026-12-02: "Yes use the DiegoWT, start on those don't drop a color"): with the
// Black-White option, the outfits that have DiegoWT's DS sprites (Nate, Rosa, Hilbert, Hilda: walking, running, bike,
// surfing, field move - src/data/object_events/prism_ow_gfx.h) show those. They have their own palette, recoloured with
// the colours picked in the Outfit Case like the outfit's own (Brennan 2026-12-02, day-4 review: "keep todays color,
// the grey."; each slot's layer from tools/prism/ow_layers.py); it goes in the player's outfit palette while they are
// shown, and the outfit's own colours come back for the actions without a Black-White sprite (acro bike, fishing,
// watering, decorating).
static const struct ObjectEventGraphicsInfo *PrismPlayerGfx(u32 slot)
{
    extern const struct ObjectEventGraphicsInfo *Prism_OwGfxInfo(u32 outfit, u32 slot, const u16 **pal, const u8 **layers);
    extern bool32 Prism_OwOn(void);
    const u16 *pal = NULL;
    const u8 *layers = NULL;
    u16 recoloured[16];
    const struct ObjectEventGraphicsInfo *bw = Prism_OwOn() ? Prism_OwGfxInfo(gSaveBlock3Ptr->wjOutfit, slot, &pal, &layers) : NULL;
    bool8 want = bw != NULL;
    if (want)
    {
        u16 colours[4];
        GetLayerColours(colours);
        ApplyLayers(pal, layers, colours, recoloured);
    }
    if (want != sPrismOwPal || (want && memcmp(gWJPlayerOwPal, recoloured, sizeof(gWJPlayerOwPal)) != 0))
    {
        u8 index;
        if (want)
        {
            memcpy(gWJPlayerOwPal, recoloured, sizeof(gWJPlayerOwPal));
        }
        else
        {
            u16 colours[4];
            GetLayerColours(colours);
            ApplyLayers(sWJOutfits[gSaveBlock3Ptr->wjOutfit].owPal, sWJOutfits[gSaveBlock3Ptr->wjOutfit].owLayers, colours,
                        gWJPlayerOwPal);
        }
        sPrismOwPal = want;
        index = IndexOfSpritePaletteTag(OBJ_EVENT_PAL_TAG_WJ_PLAYER);
        if (index != 0xFF) // (already on screen: put the new colours in its palette now)
        {
            LoadPalette(gWJPlayerOwPal, OBJ_PLTT_ID(index), PLTT_SIZE_4BPP);
            UpdateSpritePaletteWithWeather(index, FALSE);
        }
    }
    return bw;
}
#endif

// The player's own sprite ids (only for the player's gender, so the rival keeps their look).
const struct ObjectEventGraphicsInfo *WJ_OutfitGraphicsInfo(u16 graphicsId)
{
    u32 slot;
    if (gSaveBlock2Ptr->playerGender == MALE)
    {
        switch (graphicsId)
        {
        case OBJ_EVENT_GFX_BRENDAN_NORMAL:     slot = WJ_OUTFIT_GFX_NORMAL; break;
        case OBJ_EVENT_GFX_BRENDAN_MACH_BIKE:  slot = WJ_OUTFIT_GFX_MACH_BIKE; break;
        case OBJ_EVENT_GFX_BRENDAN_ACRO_BIKE:  slot = WJ_OUTFIT_GFX_ACRO_BIKE; break;
        case OBJ_EVENT_GFX_BRENDAN_SURFING:    slot = WJ_OUTFIT_GFX_SURFING; break;
        case OBJ_EVENT_GFX_BRENDAN_FIELD_MOVE: slot = WJ_OUTFIT_GFX_FIELD_MOVE; break;
        case OBJ_EVENT_GFX_BRENDAN_FISHING:    slot = WJ_OUTFIT_GFX_FISHING; break;
        case OBJ_EVENT_GFX_BRENDAN_WATERING:   slot = WJ_OUTFIT_GFX_WATERING; break;
        case OBJ_EVENT_GFX_BRENDAN_DECORATING: slot = WJ_OUTFIT_GFX_DECORATING; break;
        default: return NULL;
        }
    }
    else
    {
        switch (graphicsId)
        {
        case OBJ_EVENT_GFX_MAY_NORMAL:     slot = WJ_OUTFIT_GFX_NORMAL; break;
        case OBJ_EVENT_GFX_MAY_MACH_BIKE:  slot = WJ_OUTFIT_GFX_MACH_BIKE; break;
        case OBJ_EVENT_GFX_MAY_ACRO_BIKE:  slot = WJ_OUTFIT_GFX_ACRO_BIKE; break;
        case OBJ_EVENT_GFX_MAY_SURFING:    slot = WJ_OUTFIT_GFX_SURFING; break;
        case OBJ_EVENT_GFX_MAY_FIELD_MOVE: slot = WJ_OUTFIT_GFX_FIELD_MOVE; break;
        case OBJ_EVENT_GFX_MAY_FISHING:    slot = WJ_OUTFIT_GFX_FISHING; break;
        case OBJ_EVENT_GFX_MAY_WATERING:   slot = WJ_OUTFIT_GFX_WATERING; break;
        case OBJ_EVENT_GFX_MAY_DECORATING: slot = WJ_OUTFIT_GFX_DECORATING; break;
        default: return NULL;
        }
    }
#ifdef PORTABLE
    {
        const struct ObjectEventGraphicsInfo *bw = PrismPlayerGfx(slot);
        if (bw != NULL)
            return bw;
    }
#endif
    return WJ_GetOutfitGfxInfo(gSaveBlock3Ptr->wjOutfit, slot);
}

// Town Map / Frontier Pass head: 16x16 cut from the outfit's facing-down walking frame (2x4 tiles in
// sprite order), in the outfit's colours.
static EWRAM_DATA u8 sWJMapHeadGfx[4 * 32] = {0};
bool32 WJ_OutfitMapHead(const u8 **gfx, const u16 **pal)
{
    const struct ObjectEventGraphicsInfo *info;
    if (!WJ_OutfitActive())
        return FALSE;
    info = WJ_GetOutfitGfxInfo(gSaveBlock3Ptr->wjOutfit, WJ_OUTFIT_GFX_NORMAL);
    if (info == NULL || info->images == NULL)
        return FALSE;
    {
        // The walking frame has empty rows above the head: crop the 16 rows starting just above it.
        const u8 *src = info->images[0].data;
        u32 x, y, start = 0;
        for (y = 0; y < 32 && start == 0; y++)
        {
            for (x = 0; x < 16; x++)
            {
                u8 b = src[((y / 8) * 2 + x / 8) * 32 + (y % 8) * 4 + (x % 8) / 2];
                if ((x & 1) ? (b >> 4) : (b & 0xF))
                {
                    start = (y > 0) ? y - 1 : 0;
                    break;
                }
            }
        }
        if (start > 16)
            start = 16;
        memset(sWJMapHeadGfx, 0, sizeof(sWJMapHeadGfx));
        for (y = 0; y < 16; y++)
        {
            for (x = 0; x < 16; x++)
            {
                u32 sy = y + start;
                u8 b = src[((sy / 8) * 2 + x / 8) * 32 + (sy % 8) * 4 + (x % 8) / 2];
                u8 c = (x & 1) ? (b >> 4) : (b & 0xF);
                u8 *dst = &sWJMapHeadGfx[((y / 8) * 2 + x / 8) * 32 + (y % 8) * 4 + (x % 8) / 2];
                *dst |= (x & 1) ? (c << 4) : c;
            }
        }
    }
    *gfx = sWJMapHeadGfx;
    *pal = gWJPlayerOwPal;
    return TRUE;
}

// ---------------------------------------------------------------------------------------
// Outfit menu (Outfit Case key item). The player's own sprite on the map is the preview.

enum { ROW_OUTFIT, ROW_SKIN, ROW_COLOUR_1, ROW_COLOUR_2, ROW_COUNT };

#define tRow      data[0]
#define tWindowId data[1]
#define tOldMagic data[2]
#define tOldOutfit data[3]
#define tOldSkin  data[4]
#define tOldC1    data[5]
#define tOldC2    data[6]

static const struct WindowTemplate sOutfitWindowTemplate =
{
    .bg = 0,
    .tilemapLeft = 17,
    .tilemapTop = 1,
    .width = 12,
    .height = 12,
    .paletteNum = 15,
    .baseBlock = 0x100,
};

// Brennan 2026-12-09 20:24: "whenever you go into the Outfit case a popup comes up showing each sprite of what the
// outfits look like so you can see them before you chose the outfit"; day-39 answer "A" (every outfit at once): a
// window left of the menu with each outfit's walking sprite (facing you), in the colours picked below, and a red box
// on the one being worn. It changes with the menu; A or B closes it with the menu.
#define POPUP_COLUMNS 4
#define POPUP_CELL_W 28
#define POPUP_CELL_H 34
#define POPUP_TOP 4  // (the first row's top inside the window: in 3D the screen's top few pixels are cut off)
#define POPUP_FEET 26 // (the sprite's feet, and the name just under them, from the row's top - day-40 "B": names)
#define POPUP_PAL_TAG 0x5A40 // + outfit

static const struct WindowTemplate sOutfitPopupTemplate =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 1,
    .width = 14,
    .height = 18,
    .paletteNum = 15,
    .baseBlock = 0x230, // (after the menu window, 0x100-0x18F, and the frame tiles at 0x21A; to 0x32B)
};

static EWRAM_DATA u8 sPopupWindowId = WINDOW_NONE;
static EWRAM_DATA u8 sPopupSprites[WJ_OUTFIT_COUNT] = {0};

static const struct ObjectEventGraphicsInfo *PopupGfx(u32 outfit, u16 *pal)
{
    const struct ObjectEventGraphicsInfo *info = NULL;
    u16 colours[4];
    GetLayerColours(colours);
#ifdef PORTABLE
    {
        extern const struct ObjectEventGraphicsInfo *Prism_OwGfxInfo(u32 outfit, u32 slot, const u16 **pal, const u8 **layers);
        extern bool32 Prism_OwOn(void);
        const u16 *bwPal = NULL;
        const u8 *bwLayers = NULL;
        if (Prism_OwOn())
            info = Prism_OwGfxInfo(outfit, WJ_OUTFIT_GFX_NORMAL, &bwPal, &bwLayers);
        if (info != NULL)
        {
            ApplyLayers(bwPal, bwLayers, colours, pal);
            return info;
        }
    }
#endif
    info = WJ_GetOutfitGfxInfo(outfit, WJ_OUTFIT_GFX_NORMAL);
    ApplyLayers(sWJOutfits[outfit].owPal, sWJOutfits[outfit].owLayers, colours, pal);
    return info;
}

static void PopupCell(u32 outfit, u32 *col, u32 *row)
{
    u32 i, n = 0;
    for (i = 0; i < outfit; i++)
        if (!WJ_OutfitHidden(i))
            n++;
    *col = n % POPUP_COLUMNS;
    *row = n / POPUP_COLUMNS;
}

// Brennan 2026-12-09 21:42 (day-40 question 1, "B"): each outfit's name under its picture ("Show me the before and
// after of this. If I don't like it I will let you know.") - 4 rows of 34 pixels (sprite and name) fill what 3D shows of
// the screen's height (its top and bottom 12 pixels are off the screen there); the tallest hair reaches the name above
static void DrawOutfitPopup(void)
{
    u32 outfit, col, row, x, y;
    if (sPopupWindowId == WINDOW_NONE)
        return;
    FillWindowPixelBuffer(sPopupWindowId, PIXEL_FILL(1));
    for (outfit = 0; outfit < WJ_OUTFIT_COUNT; outfit++)
    {
        s32 w;
        if (WJ_OutfitHidden(outfit))
            continue;
        PopupCell(outfit, &col, &row);
        w = GetStringWidth(FONT_SMALL_NARROWER, sWJOutfits[outfit].name, 0);
        AddTextPrinterParameterized(sPopupWindowId, FONT_SMALL_NARROWER, sWJOutfits[outfit].name,
                                    max(0, (s32)(col * POPUP_CELL_W + POPUP_CELL_W / 2) - w / 2),
                                    POPUP_TOP + row * POPUP_CELL_H + POPUP_FEET - 3, TEXT_SKIP_DRAW, NULL); // (ink 4 below)
    }
    PopupCell(gSaveBlock3Ptr->wjOutfit, &col, &row);
    x = col * POPUP_CELL_W;
    y = POPUP_TOP + row * POPUP_CELL_H;
    FillWindowPixelRect(sPopupWindowId, PIXEL_FILL(TEXT_COLOR_RED), x, y, POPUP_CELL_W, 1);
    FillWindowPixelRect(sPopupWindowId, PIXEL_FILL(TEXT_COLOR_RED), x, y + POPUP_CELL_H + 1, POPUP_CELL_W, 1);
    FillWindowPixelRect(sPopupWindowId, PIXEL_FILL(TEXT_COLOR_RED), x, y, 1, POPUP_CELL_H + 2);
    FillWindowPixelRect(sPopupWindowId, PIXEL_FILL(TEXT_COLOR_RED), x + POPUP_CELL_W - 1, y, 1, POPUP_CELL_H + 2);
    CopyWindowToVram(sPopupWindowId, COPYWIN_FULL);
}

// The picked colours on every outfit in the popup (Brennan 2026-12-09 20:52: "make sure you can change the colors
// for color 1 and color 2 make sure they change").
static void RecolourOutfitPopup(void)
{
    u32 outfit;
    for (outfit = 0; outfit < WJ_OUTFIT_COUNT; outfit++)
    {
        u16 pal[16];
        u8 index = IndexOfSpritePaletteTag(POPUP_PAL_TAG + outfit);
        if (sPopupSprites[outfit] == MAX_SPRITES || index == 0xFF)
            continue;
        PopupGfx(outfit, pal);
        LoadPalette(pal, OBJ_PLTT_ID(index), PLTT_SIZE_4BPP);
    }
}

static void OpenOutfitPopup(void)
{
    u32 outfit;
    sPopupWindowId = AddWindow(&sOutfitPopupTemplate);
    DrawStdWindowFrame(sPopupWindowId, FALSE);
    for (outfit = 0; outfit < WJ_OUTFIT_COUNT; outfit++)
    {
        u16 pal[16];
        struct SpritePalette spritePal = {pal, POPUP_PAL_TAG + outfit};
        struct SpriteTemplate template;
        const struct ObjectEventGraphicsInfo *info;
        u32 col, row;
        u8 spriteId;
        sPopupSprites[outfit] = MAX_SPRITES;
        if (WJ_OutfitHidden(outfit))
            continue;
        info = PopupGfx(outfit, pal);
        if (info == NULL || info->images == NULL || LoadSpritePalette(&spritePal) == 0xFF)
            continue;
        template.tileTag = TAG_NONE;
        template.paletteTag = POPUP_PAL_TAG + outfit;
        template.oam = info->oam;
        template.anims = info->anims;
        template.images = info->images;
        template.affineAnims = gDummySpriteAffineAnimTable;
        template.callback = SpriteCallbackDummy;
        PopupCell(outfit, &col, &row);
        // (centre of the cell; the window starts 8 pixels in and down. The frame's bottom 2 rows under the feet.)
        spriteId = CreateSprite(&template, 8 + col * POPUP_CELL_W + POPUP_CELL_W / 2,
                                8 + POPUP_TOP + row * POPUP_CELL_H + POPUP_FEET + 2 - info->height / 2, 0);
        if (spriteId == MAX_SPRITES)
        {
            FreeSpritePaletteByTag(POPUP_PAL_TAG + outfit);
            continue;
        }
        gSprites[spriteId].oam.priority = 0;
        gSprites[spriteId].coordOffsetEnabled = FALSE; // (a menu picture: in 3D, drawn over the view)
        StartSpriteAnim(&gSprites[spriteId], 0); // (ANIM_STD_FACE_SOUTH)
        sPopupSprites[outfit] = spriteId;
    }
    DrawOutfitPopup();
}

static void CloseOutfitPopup(void)
{
    u32 outfit;
    for (outfit = 0; outfit < WJ_OUTFIT_COUNT; outfit++)
    {
        if (sPopupSprites[outfit] != MAX_SPRITES)
        {
            DestroySprite(&gSprites[sPopupSprites[outfit]]);
            FreeSpritePaletteByTag(POPUP_PAL_TAG + outfit);
            sPopupSprites[outfit] = MAX_SPRITES;
        }
    }
    if (sPopupWindowId != WINDOW_NONE)
    {
        ClearStdWindowAndFrameToTransparent(sPopupWindowId, TRUE);
        RemoveWindow(sPopupWindowId);
        sPopupWindowId = WINDOW_NONE;
    }
}

static const u8 *const sRowNames[ROW_COUNT] =
{
    COMPOUND_STRING("Outfit"),
    COMPOUND_STRING("Skin"),
    COMPOUND_STRING("Color 1"),
    COMPOUND_STRING("Color 2"),
};

static bool32 OutfitHasLayer(u32 layer)
{
    u32 i;
    const struct WJOutfitInfo *info = &sWJOutfits[gSaveBlock3Ptr->wjOutfit];
    for (i = 1; i < 16; i++)
        if (info->owLayers[i] == layer)
            return TRUE;
    return FALSE;
}

static void PreviewOutfit(void)
{
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];
    u8 slot;
    WJ_OutfitRefresh();
    ObjectEventSetGraphicsId(player, player->graphicsId);
    slot = IndexOfSpritePaletteTag(OBJ_EVENT_PAL_TAG_WJ_PLAYER);
    if (slot != 0xFF && WJ_OutfitActive())
    {
        LoadPalette(gWJPlayerOwPal, OBJ_PLTT_ID(slot), PLTT_SIZE_4BPP);
        UpdateSpritePaletteWithWeather(slot, FALSE);
    }
    ObjectEventTurn(player, DIR_SOUTH);
}

static void DrawOutfitMenu(u8 taskId)
{
    u32 row, windowId = gTasks[taskId].tWindowId;
    FillWindowPixelBuffer(windowId, PIXEL_FILL(1));
    for (row = 0; row < ROW_COUNT; row++)
    {
        const u8 *value;
        bool32 enabled = TRUE;
        switch (row)
        {
        case ROW_OUTFIT:
            value = sWJOutfits[gSaveBlock3Ptr->wjOutfit].name;
            break;
        case ROW_SKIN:
            value = sSkinTones[gSaveBlock3Ptr->wjOutfitSkin].name;
            enabled = OutfitHasLayer(LAYER_SKIN);
            break;
        case ROW_COLOUR_1:
            value = sColours[gSaveBlock3Ptr->wjOutfitColour[0]].name;
            enabled = OutfitHasLayer(LAYER_PRIMARY);
            break;
        default:
            value = sColours[gSaveBlock3Ptr->wjOutfitColour[1]].name;
            enabled = OutfitHasLayer(LAYER_SECONDARY);
            break;
        }
        if (row == gTasks[taskId].tRow)
            AddTextPrinterParameterized(windowId, FONT_SMALL, gText_SelectorArrow3, 0, row * 16 + 2, TEXT_SKIP_DRAW, NULL);
        AddTextPrinterParameterized(windowId, FONT_SMALL, sRowNames[row], 7, row * 16 + 2, TEXT_SKIP_DRAW, NULL);
        if (enabled)
        {
            StringCopy(gStringVar4, COMPOUND_STRING("{LEFT_ARROW}"));
            StringAppend(gStringVar4, value);
            StringAppend(gStringVar4, COMPOUND_STRING("{RIGHT_ARROW}"));
        }
        else
        {
            StringCopy(gStringVar4, COMPOUND_STRING("-"));
        }
        AddTextPrinterParameterized(windowId, FONT_SMALL, gStringVar4, 44, row * 16 + 2, TEXT_SKIP_DRAW, NULL);
    }
    AddTextPrinterParameterized(windowId, FONT_SMALL, COMPOUND_STRING("{A_BUTTON} Done {B_BUTTON} Cancel"), 0, ROW_COUNT * 16 + 2, TEXT_SKIP_DRAW, NULL);
    AddTextPrinterParameterized(windowId, FONT_SMALL, COMPOUND_STRING("{START_BUTTON} Random Colors"), 0, ROW_COUNT * 16 + 14, TEXT_SKIP_DRAW, NULL);
    CopyWindowToVram(windowId, COPYWIN_FULL);
}

static void ChangeRow(u8 taskId, s32 delta)
{
    u32 row = gTasks[taskId].tRow;
    switch (row)
    {
    case ROW_OUTFIT:
        do
            gSaveBlock3Ptr->wjOutfit = (gSaveBlock3Ptr->wjOutfit + WJ_OUTFIT_COUNT + delta) % WJ_OUTFIT_COUNT;
        while (WJ_OutfitHidden(gSaveBlock3Ptr->wjOutfit));
        break;
    case ROW_SKIN:
        if (!OutfitHasLayer(LAYER_SKIN))
            return;
        gSaveBlock3Ptr->wjOutfitSkin = (gSaveBlock3Ptr->wjOutfitSkin + ARRAY_COUNT(sSkinTones) + delta) % ARRAY_COUNT(sSkinTones);
        break;
    case ROW_COLOUR_1:
    case ROW_COLOUR_2:
        if (!OutfitHasLayer(row == ROW_COLOUR_1 ? LAYER_PRIMARY : LAYER_SECONDARY))
            return;
        gSaveBlock3Ptr->wjOutfitColour[row - ROW_COLOUR_1] = (gSaveBlock3Ptr->wjOutfitColour[row - ROW_COLOUR_1] + ARRAY_COUNT(sColours) + delta) % ARRAY_COUNT(sColours);
        break;
    }
    PlaySE(SE_SELECT);
    PreviewOutfit();
    DrawOutfitMenu(taskId);
    RecolourOutfitPopup();
    DrawOutfitPopup();
}

static void CloseOutfitMenu(u8 taskId)
{
    CloseOutfitPopup();
    ClearStdWindowAndFrameToTransparent(gTasks[taskId].tWindowId, TRUE);
    RemoveWindow(gTasks[taskId].tWindowId);
    DestroyTask(taskId);
    ScriptContext_Enable();
}

static void Task_OutfitMenu(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    if (JOY_NEW(DPAD_UP))
    {
        PlaySE(SE_SELECT);
        tRow = (tRow + ROW_COUNT - 1) % ROW_COUNT;
        DrawOutfitMenu(taskId);
    }
    else if (JOY_NEW(DPAD_DOWN))
    {
        PlaySE(SE_SELECT);
        tRow = (tRow + 1) % ROW_COUNT;
        DrawOutfitMenu(taskId);
    }
    else if (JOY_REPEAT(DPAD_LEFT))
    {
        ChangeRow(taskId, -1);
    }
    else if (JOY_REPEAT(DPAD_RIGHT))
    {
        ChangeRow(taskId, 1);
    }
    else if (JOY_NEW(START_BUTTON))
    {
        PlaySE(SE_SELECT);
        gSaveBlock3Ptr->wjOutfitSkin = Random() % ARRAY_COUNT(sSkinTones);
        gSaveBlock3Ptr->wjOutfitColour[0] = Random() % ARRAY_COUNT(sColours);
        gSaveBlock3Ptr->wjOutfitColour[1] = Random() % ARRAY_COUNT(sColours);
        PreviewOutfit();
        DrawOutfitMenu(taskId);
        RecolourOutfitPopup();
    }
    else if (JOY_NEW(A_BUTTON))
    {
        PlaySE(SE_SELECT);
        CloseOutfitMenu(taskId);
    }
    else if (JOY_NEW(B_BUTTON))
    {
        PlaySE(SE_SELECT);
        gSaveBlock3Ptr->wjOutfitMagic = tOldMagic;
        gSaveBlock3Ptr->wjOutfit = tOldOutfit;
        gSaveBlock3Ptr->wjOutfitSkin = tOldSkin;
        gSaveBlock3Ptr->wjOutfitColour[0] = tOldC1;
        gSaveBlock3Ptr->wjOutfitColour[1] = tOldC2;
        PreviewOutfit();
        CloseOutfitMenu(taskId);
    }
}

// special WJ_OutfitMenu (followed by waitstate)
void WJ_OutfitMenu(void)
{
    u8 taskId = CreateTask(Task_OutfitMenu, 80);
    s16 *data = gTasks[taskId].data;
    tOldMagic = gSaveBlock3Ptr->wjOutfitMagic;
    tOldOutfit = gSaveBlock3Ptr->wjOutfit;
    tOldSkin = gSaveBlock3Ptr->wjOutfitSkin;
    tOldC1 = gSaveBlock3Ptr->wjOutfitColour[0];
    tOldC2 = gSaveBlock3Ptr->wjOutfitColour[1];
    if (!WJ_OutfitActive())
    {
        // First time: start from the player's own Brendan/May look.
        gSaveBlock3Ptr->wjOutfitMagic = WJ_OUTFIT_MAGIC;
        gSaveBlock3Ptr->wjOutfit = (gSaveBlock2Ptr->playerGender == MALE) ? WJ_OUTFIT_BRENDAN : WJ_OUTFIT_MAY;
        gSaveBlock3Ptr->wjOutfitSkin = 0;
        gSaveBlock3Ptr->wjOutfitColour[0] = 0;
        gSaveBlock3Ptr->wjOutfitColour[1] = 0;
    }
    tRow = ROW_OUTFIT;
    tWindowId = AddWindow(&sOutfitWindowTemplate);
    DrawStdWindowFrame(tWindowId, FALSE);
    PreviewOutfit();
    DrawOutfitMenu(taskId);
    OpenOutfitPopup();
}
