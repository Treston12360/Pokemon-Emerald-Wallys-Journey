// Project Prism P5 (Brennan 2026-12-02, question 7: "Yes use the DiegoWT, start on those don't drop a color"):
// the Black-White overworld sprites of the Nate and Rosa outfits - DiegoWT's Black 2/White 2 protagonist sheets - and
// of Hilbert and Hilda (his Black/White protagonist sheets, 2026-12-02 night)
// (OW_PACK_v2, DeviantArt 951055802; credit DiegoWT, docs/PRISM_CREDITS.md), shown at the DS's own size (32x32 frames,
// today's outfit sprites are 16x32). Made by tools/prism/ow_diegowt.py; the 16-colour pictures here are stand-ins:
// ENG-SPRITES (src/platform/hicolor.c, tools/pc/hicolor.py with graphics/prism/ow/hicolor_list.txt) draws their
// full-colour pixels, so Nate's 16th and 17th colours are not lost. One palette per outfit (graphics/prism/ow/*.pal),
// put in the player's outfit palette by src/wj_outfit.c when these pictures are used.
// Used only for the player, only with the Black-White option (WJ_ClassicGfx(WJGFX_POKEMON_SPRITES) or WJPC_PRISM=1).
// Included by src/event_object_movement.c (for the animation tables); PC build only.

#include "prism_ow_layers.h" // each palette slot's Outfit Case layer (tools/prism/ow_layers.py)

const u16 gPrismOwPal_Nate[] = INCGFX_U16("graphics/prism/ow/nate.pal", ".gbapal");
const u16 gPrismOwPal_Rosa[] = INCGFX_U16("graphics/prism/ow/rosa.pal", ".gbapal");
const u16 gPrismOwPal_Hilbert[] = INCGFX_U16("graphics/prism/ow/hilbert.pal", ".gbapal");
const u16 gPrismOwPal_Hilda[] = INCGFX_U16("graphics/prism/ow/hilda.pal", ".gbapal");

static const u32 sPrismPic_NateNormal[] = INCGFX_U32("graphics/prism/ow/game/nate/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_NateMachBike[] = INCGFX_U32("graphics/prism/ow/game/nate/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_NateSurfing[] = INCGFX_U32("graphics/prism/ow/game/nate/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_NateFieldMove[] = INCGFX_U32("graphics/prism/ow/game/nate/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RosaNormal[] = INCGFX_U32("graphics/prism/ow/game/rosa/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RosaMachBike[] = INCGFX_U32("graphics/prism/ow/game/rosa/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RosaSurfing[] = INCGFX_U32("graphics/prism/ow/game/rosa/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RosaFieldMove[] = INCGFX_U32("graphics/prism/ow/game/rosa/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_HilbertNormal[] = INCGFX_U32("graphics/prism/ow/game/hilbert/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_HilbertMachBike[] = INCGFX_U32("graphics/prism/ow/game/hilbert/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_HilbertSurfing[] = INCGFX_U32("graphics/prism/ow/game/hilbert/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_HilbertFieldMove[] = INCGFX_U32("graphics/prism/ow/game/hilbert/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_HildaNormal[] = INCGFX_U32("graphics/prism/ow/game/hilda/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_HildaMachBike[] = INCGFX_U32("graphics/prism/ow/game/hilda/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_HildaSurfing[] = INCGFX_U32("graphics/prism/ow/game/hilda/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_HildaFieldMove[] = INCGFX_U32("graphics/prism/ow/game/hilda/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");

// frame tables: the same frames as the outfits' own (src/data/object_events/wj_outfit_gfx.h), 32x32 each
#define PRISM_OW_TABLES(Name)                                                                                            \
static const struct SpriteFrameImage sPrismPicTable_##Name##Normal[] = {                                                \
    overworld_ascending_frames(sPrismPic_##Name##Normal, 4, 4),                                                          \
};                                                                                                                       \
static const struct SpriteFrameImage sPrismPicTable_##Name##MachBike[] = {                                              \
    overworld_ascending_frames(sPrismPic_##Name##MachBike, 4, 4),                                                        \
};                                                                                                                       \
static const struct SpriteFrameImage sPrismPicTable_##Name##Surfing[] = {                                               \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 0),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 2),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 4),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 0),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 0),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 2),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 2),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 4),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 4),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 1),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 3),                                                                 \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 5),                                                                 \
};                                                                                                                       \
static const struct SpriteFrameImage sPrismPicTable_##Name##FieldMove[] = {                                             \
    overworld_ascending_frames(sPrismPic_##Name##FieldMove, 4, 4),                                                       \
};

PRISM_OW_TABLES(Nate)
PRISM_OW_TABLES(Rosa)
PRISM_OW_TABLES(Hilbert)
PRISM_OW_TABLES(Hilda)
#undef PRISM_OW_TABLES

#define PRISM_OW_INFO(Name, Pics, Anims, Tracks)                                                                         \
static const struct ObjectEventGraphicsInfo sPrismGfxInfo_##Name = {                                                    \
    .tileTag = TAG_NONE,                                                                                                 \
    .paletteTag = OBJ_EVENT_PAL_TAG_WJ_PLAYER,                                                                           \
    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION,                                                         \
    .size = 512,                                                                                                         \
    .width = 32,                                                                                                         \
    .height = 32,                                                                                                        \
    .paletteSlot = PALSLOT_PLAYER,                                                                                       \
    .shadowSize = SHADOW_SIZE_M,                                                                                         \
    .inanimate = FALSE,                                                                                                  \
    .compressed = FALSE,                                                                                                 \
    .tracks = Tracks,                                                                                                    \
    .oam = &gObjectEventBaseOam_32x32,                                                                                   \
    .subspriteTables = sOamTables_32x32,                                                                                 \
    .anims = Anims,                                                                                                      \
    .images = Pics,                                                                                                      \
};

PRISM_OW_INFO(NateNormal, sPrismPicTable_NateNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(NateMachBike, sPrismPicTable_NateMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(NateSurfing, sPrismPicTable_NateSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(NateFieldMove, sPrismPicTable_NateFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(RosaNormal, sPrismPicTable_RosaNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(RosaMachBike, sPrismPicTable_RosaMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(RosaSurfing, sPrismPicTable_RosaSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(RosaFieldMove, sPrismPicTable_RosaFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(HilbertNormal, sPrismPicTable_HilbertNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(HilbertMachBike, sPrismPicTable_HilbertMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(HilbertSurfing, sPrismPicTable_HilbertSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(HilbertFieldMove, sPrismPicTable_HilbertFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(HildaNormal, sPrismPicTable_HildaNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(HildaMachBike, sPrismPicTable_HildaMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(HildaSurfing, sPrismPicTable_HildaSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(HildaFieldMove, sPrismPicTable_HildaFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
#undef PRISM_OW_INFO

// The Black-White picture for this outfit and action, its palette and each palette slot's Outfit Case layer (so
// src/wj_outfit.c recolours it with the colours picked, like the outfit's own); NULL = none (the outfit's own is used:
// acro bike, fishing, watering, decorating, and every other outfit for now).
const struct ObjectEventGraphicsInfo *Prism_OwGfxInfo(u32 outfit, u32 slot, const u16 **pal, const u8 **layers)
{
    static const struct ObjectEventGraphicsInfo *const sNate[WJ_OUTFIT_GFX_COUNT] = {
        [WJ_OUTFIT_GFX_NORMAL] = &sPrismGfxInfo_NateNormal,
        [WJ_OUTFIT_GFX_MACH_BIKE] = &sPrismGfxInfo_NateMachBike,
        [WJ_OUTFIT_GFX_SURFING] = &sPrismGfxInfo_NateSurfing,
        [WJ_OUTFIT_GFX_FIELD_MOVE] = &sPrismGfxInfo_NateFieldMove,
    };
    static const struct ObjectEventGraphicsInfo *const sRosa[WJ_OUTFIT_GFX_COUNT] = {
        [WJ_OUTFIT_GFX_NORMAL] = &sPrismGfxInfo_RosaNormal,
        [WJ_OUTFIT_GFX_MACH_BIKE] = &sPrismGfxInfo_RosaMachBike,
        [WJ_OUTFIT_GFX_SURFING] = &sPrismGfxInfo_RosaSurfing,
        [WJ_OUTFIT_GFX_FIELD_MOVE] = &sPrismGfxInfo_RosaFieldMove,
    };
    static const struct ObjectEventGraphicsInfo *const sHilbert[WJ_OUTFIT_GFX_COUNT] = {
        [WJ_OUTFIT_GFX_NORMAL] = &sPrismGfxInfo_HilbertNormal,
        [WJ_OUTFIT_GFX_MACH_BIKE] = &sPrismGfxInfo_HilbertMachBike,
        [WJ_OUTFIT_GFX_SURFING] = &sPrismGfxInfo_HilbertSurfing,
        [WJ_OUTFIT_GFX_FIELD_MOVE] = &sPrismGfxInfo_HilbertFieldMove,
    };
    static const struct ObjectEventGraphicsInfo *const sHilda[WJ_OUTFIT_GFX_COUNT] = {
        [WJ_OUTFIT_GFX_NORMAL] = &sPrismGfxInfo_HildaNormal,
        [WJ_OUTFIT_GFX_MACH_BIKE] = &sPrismGfxInfo_HildaMachBike,
        [WJ_OUTFIT_GFX_SURFING] = &sPrismGfxInfo_HildaSurfing,
        [WJ_OUTFIT_GFX_FIELD_MOVE] = &sPrismGfxInfo_HildaFieldMove,
    };
    if (slot >= WJ_OUTFIT_GFX_COUNT)
        return NULL;
    if (outfit == WJ_OUTFIT_HILBERT && sHilbert[slot] != NULL)
    {
        *pal = gPrismOwPal_Hilbert;
        *layers = sPrismOwLayers_Hilbert;
        return sHilbert[slot];
    }
    if (outfit == WJ_OUTFIT_HILDA && sHilda[slot] != NULL)
    {
        *pal = gPrismOwPal_Hilda;
        *layers = sPrismOwLayers_Hilda;
        return sHilda[slot];
    }
    if (outfit == WJ_OUTFIT_NATE && sNate[slot] != NULL)
    {
        *pal = gPrismOwPal_Nate;
        *layers = sPrismOwLayers_Nate;
        return sNate[slot];
    }
    if (outfit == WJ_OUTFIT_ROSA && sRosa[slot] != NULL)
    {
        *pal = gPrismOwPal_Rosa;
        *layers = sPrismOwLayers_Rosa;
        return sRosa[slot];
    }
    return NULL;
}
