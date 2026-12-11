// Project Prism P5 (Brennan 2026-12-02, question 7: "Yes use the DiegoWT, start on those don't drop a color"):
// the Black-White overworld sprites of the outfits - Nate and Rosa: DiegoWT's Black 2/White 2 protagonist sheets
// (OW_PACK_v2, DeviantArt 951055802); Hilbert and Hilda: Black/White's own sheet (Barubary), with DiegoWT's surfing and
// field move (Brennan 2026-11-29: "official Black/White sheets"); Elio and Selene: DiegoWT's Sun/Moon packs (credits:
// docs/PRISM_CREDITS.md); Lucas and Dawn: the Platinum look from Zygoat's pack (overworlds by PurpleZaffre; Brennan
// 2026-11-29 "Platinum look"); Victor and Gloria (DiegoWT walking) and Calem and Serena (tebited15): partial sets,
// "Mix new + today's". Shown at the DS's own size (32x32 frames,
// today's outfit sprites are 16x32). Made by tools/prism/ow_diegowt.py; the 16-colour pictures here are stand-ins:
// ENG-SPRITES (src/platform/hicolor.c, tools/pc/hicolor.py with graphics/prism/ow/hicolor_list.txt) draws their
// full-colour pixels, so Nate's 16th and 17th colours are not lost. One palette per strip
// (graphics/prism/ow/<outfit>/<strip>.pal), put in the player's outfit palette by src/wj_outfit.c when it shows.
// Used only for the player, only with the Black-White option (WJ_ClassicGfx(WJGFX_POKEMON_SPRITES) or WJPC_PRISM=1).
// Ethan and Lyra (Brennan 2026-12-06, day-20 question 2 "A"): Dazz's HeartGold/SoulSilver rips, cut by
// tools/prism/ow_hgss.py.
// Included by src/event_object_movement.c (for the animation tables); PC build only.

#include "prism_ow_layers.h" // each strip palette slot's Outfit Case layer (tools/prism/ow_layers.py)

// one palette per strip (walking, bike, surfing and field move can come from different sheets)
static const u16 sPrismOwPal_NateNormal[] = INCGFX_U16("graphics/prism/ow/nate/normal.pal", ".gbapal");
static const u16 sPrismOwPal_NateMachBike[] = INCGFX_U16("graphics/prism/ow/nate/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_NateSurfing[] = INCGFX_U16("graphics/prism/ow/nate/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_NateFieldMove[] = INCGFX_U16("graphics/prism/ow/nate/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_RosaNormal[] = INCGFX_U16("graphics/prism/ow/rosa/normal.pal", ".gbapal");
static const u16 sPrismOwPal_RosaMachBike[] = INCGFX_U16("graphics/prism/ow/rosa/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_RosaSurfing[] = INCGFX_U16("graphics/prism/ow/rosa/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_RosaFieldMove[] = INCGFX_U16("graphics/prism/ow/rosa/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_HilbertNormal[] = INCGFX_U16("graphics/prism/ow/hilbert/normal.pal", ".gbapal");
static const u16 sPrismOwPal_HilbertMachBike[] = INCGFX_U16("graphics/prism/ow/hilbert/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_HilbertSurfing[] = INCGFX_U16("graphics/prism/ow/hilbert/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_HilbertFieldMove[] = INCGFX_U16("graphics/prism/ow/hilbert/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_HildaNormal[] = INCGFX_U16("graphics/prism/ow/hilda/normal.pal", ".gbapal");
static const u16 sPrismOwPal_HildaMachBike[] = INCGFX_U16("graphics/prism/ow/hilda/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_HildaSurfing[] = INCGFX_U16("graphics/prism/ow/hilda/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_HildaFieldMove[] = INCGFX_U16("graphics/prism/ow/hilda/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_ElioNormal[] = INCGFX_U16("graphics/prism/ow/elio/normal.pal", ".gbapal");
static const u16 sPrismOwPal_ElioMachBike[] = INCGFX_U16("graphics/prism/ow/elio/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_ElioSurfing[] = INCGFX_U16("graphics/prism/ow/elio/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_ElioFieldMove[] = INCGFX_U16("graphics/prism/ow/elio/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_SeleneNormal[] = INCGFX_U16("graphics/prism/ow/selene/normal.pal", ".gbapal");
static const u16 sPrismOwPal_SeleneMachBike[] = INCGFX_U16("graphics/prism/ow/selene/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_SeleneSurfing[] = INCGFX_U16("graphics/prism/ow/selene/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_SeleneFieldMove[] = INCGFX_U16("graphics/prism/ow/selene/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_LucasNormal[] = INCGFX_U16("graphics/prism/ow/lucas/normal.pal", ".gbapal");
static const u16 sPrismOwPal_LucasMachBike[] = INCGFX_U16("graphics/prism/ow/lucas/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_LucasSurfing[] = INCGFX_U16("graphics/prism/ow/lucas/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_LucasFieldMove[] = INCGFX_U16("graphics/prism/ow/lucas/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_DawnNormal[] = INCGFX_U16("graphics/prism/ow/dawn/normal.pal", ".gbapal");
static const u16 sPrismOwPal_DawnMachBike[] = INCGFX_U16("graphics/prism/ow/dawn/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_DawnSurfing[] = INCGFX_U16("graphics/prism/ow/dawn/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_DawnFieldMove[] = INCGFX_U16("graphics/prism/ow/dawn/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_LyraNormal[] = INCGFX_U16("graphics/prism/ow/lyra/normal.pal", ".gbapal");
static const u16 sPrismOwPal_LyraMachBike[] = INCGFX_U16("graphics/prism/ow/lyra/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_LyraSurfing[] = INCGFX_U16("graphics/prism/ow/lyra/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_LyraFieldMove[] = INCGFX_U16("graphics/prism/ow/lyra/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_EthanNormal[] = INCGFX_U16("graphics/prism/ow/ethan/normal.pal", ".gbapal");
static const u16 sPrismOwPal_EthanMachBike[] = INCGFX_U16("graphics/prism/ow/ethan/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_EthanSurfing[] = INCGFX_U16("graphics/prism/ow/ethan/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_EthanFieldMove[] = INCGFX_U16("graphics/prism/ow/ethan/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_VictorNormal[] = INCGFX_U16("graphics/prism/ow/victor/normal.pal", ".gbapal");
static const u16 sPrismOwPal_GloriaNormal[] = INCGFX_U16("graphics/prism/ow/gloria/normal.pal", ".gbapal");
static const u16 sPrismOwPal_CalemNormal[] = INCGFX_U16("graphics/prism/ow/calem/normal.pal", ".gbapal");
static const u16 sPrismOwPal_CalemMachBike[] = INCGFX_U16("graphics/prism/ow/calem/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_SerenaNormal[] = INCGFX_U16("graphics/prism/ow/serena/normal.pal", ".gbapal");
// fishing (Brennan 2026-12-03, day-7 question 1 "B"): the DS frames in 64x64 frames (tools/prism/ow_fishing.py)
static const u16 sPrismOwPal_NateFishing[] = INCGFX_U16("graphics/prism/ow/nate/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_RosaFishing[] = INCGFX_U16("graphics/prism/ow/rosa/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_HilbertFishing[] = INCGFX_U16("graphics/prism/ow/hilbert/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_HildaFishing[] = INCGFX_U16("graphics/prism/ow/hilda/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_ElioFishing[] = INCGFX_U16("graphics/prism/ow/elio/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_SeleneFishing[] = INCGFX_U16("graphics/prism/ow/selene/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_LucasFishing[] = INCGFX_U16("graphics/prism/ow/lucas/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_DawnFishing[] = INCGFX_U16("graphics/prism/ow/dawn/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_LyraFishing[] = INCGFX_U16("graphics/prism/ow/lyra/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_EthanFishing[] = INCGFX_U16("graphics/prism/ow/ethan/fishing.pal", ".gbapal");
// Calem: Brennan's make_calem_fishing.py on the game's Red fishing sprite (2026-12-03 23:12)
static const u16 sPrismOwPal_CalemFishing[] = INCGFX_U16("graphics/prism/ow/calem/fishing.pal", ".gbapal");
// Serena: tools/prism/make_serena_fishing.py on the game's Leaf fishing sprite (Brennan 2026-12-04, day-10 answer 4 "B")
static const u16 sPrismOwPal_SerenaFishing[] = INCGFX_U16("graphics/prism/ow/serena/fishing.pal", ".gbapal");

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
static const u32 sPrismPic_ElioNormal[] = INCGFX_U32("graphics/prism/ow/game/elio/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_ElioMachBike[] = INCGFX_U32("graphics/prism/ow/game/elio/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_ElioSurfing[] = INCGFX_U32("graphics/prism/ow/game/elio/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_ElioFieldMove[] = INCGFX_U32("graphics/prism/ow/game/elio/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_SeleneNormal[] = INCGFX_U32("graphics/prism/ow/game/selene/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_SeleneMachBike[] = INCGFX_U32("graphics/prism/ow/game/selene/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_SeleneSurfing[] = INCGFX_U32("graphics/prism/ow/game/selene/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_SeleneFieldMove[] = INCGFX_U32("graphics/prism/ow/game/selene/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LucasNormal[] = INCGFX_U32("graphics/prism/ow/game/lucas/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LucasMachBike[] = INCGFX_U32("graphics/prism/ow/game/lucas/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LucasSurfing[] = INCGFX_U32("graphics/prism/ow/game/lucas/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LucasFieldMove[] = INCGFX_U32("graphics/prism/ow/game/lucas/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_DawnNormal[] = INCGFX_U32("graphics/prism/ow/game/dawn/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_DawnMachBike[] = INCGFX_U32("graphics/prism/ow/game/dawn/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_DawnSurfing[] = INCGFX_U32("graphics/prism/ow/game/dawn/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_DawnFieldMove[] = INCGFX_U32("graphics/prism/ow/game/dawn/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LyraNormal[] = INCGFX_U32("graphics/prism/ow/game/lyra/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LyraMachBike[] = INCGFX_U32("graphics/prism/ow/game/lyra/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LyraSurfing[] = INCGFX_U32("graphics/prism/ow/game/lyra/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LyraFieldMove[] = INCGFX_U32("graphics/prism/ow/game/lyra/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_EthanNormal[] = INCGFX_U32("graphics/prism/ow/game/ethan/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_EthanMachBike[] = INCGFX_U32("graphics/prism/ow/game/ethan/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_EthanSurfing[] = INCGFX_U32("graphics/prism/ow/game/ethan/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_EthanFieldMove[] = INCGFX_U32("graphics/prism/ow/game/ethan/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_VictorNormal[] = INCGFX_U32("graphics/prism/ow/game/victor/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_GloriaNormal[] = INCGFX_U32("graphics/prism/ow/game/gloria/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_CalemNormal[] = INCGFX_U32("graphics/prism/ow/game/calem/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_CalemMachBike[] = INCGFX_U32("graphics/prism/ow/game/calem/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_SerenaNormal[] = INCGFX_U32("graphics/prism/ow/game/serena/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_NateFishing[] = INCGFX_U32("graphics/prism/ow/game/nate/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_RosaFishing[] = INCGFX_U32("graphics/prism/ow/game/rosa/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_HilbertFishing[] = INCGFX_U32("graphics/prism/ow/game/hilbert/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_HildaFishing[] = INCGFX_U32("graphics/prism/ow/game/hilda/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_ElioFishing[] = INCGFX_U32("graphics/prism/ow/game/elio/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_SeleneFishing[] = INCGFX_U32("graphics/prism/ow/game/selene/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_LucasFishing[] = INCGFX_U32("graphics/prism/ow/game/lucas/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_DawnFishing[] = INCGFX_U32("graphics/prism/ow/game/dawn/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_LyraFishing[] = INCGFX_U32("graphics/prism/ow/game/lyra/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_EthanFishing[] = INCGFX_U32("graphics/prism/ow/game/ethan/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_CalemFishing[] = INCGFX_U32("graphics/prism/ow/game/calem/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_SerenaFishing[] = INCGFX_U32("graphics/prism/ow/game/serena/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");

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
};                                                                                                                       \
static const struct SpriteFrameImage sPrismPicTable_##Name##Fishing[] = {                                               \
    overworld_ascending_frames(sPrismPic_##Name##Fishing, 8, 8),                                                         \
};

PRISM_OW_TABLES(Nate)
PRISM_OW_TABLES(Rosa)
PRISM_OW_TABLES(Hilbert)
PRISM_OW_TABLES(Hilda)
PRISM_OW_TABLES(Elio)
PRISM_OW_TABLES(Selene)
PRISM_OW_TABLES(Lucas)
PRISM_OW_TABLES(Dawn)
PRISM_OW_TABLES(Lyra)
PRISM_OW_TABLES(Ethan)
#undef PRISM_OW_TABLES
// Victor and Gloria: walking only (DiegoWT) with today's running frames - "Mix new + today's" (Brennan 2026-11-29)
static const struct SpriteFrameImage sPrismPicTable_VictorNormal[] = {
    overworld_ascending_frames(sPrismPic_VictorNormal, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_GloriaNormal[] = {
    overworld_ascending_frames(sPrismPic_GloriaNormal, 4, 4),
};
// Calem and Serena: tebited15's walking and running, Calem's bike - "Mix new + today's" (the rest stays today's)
static const struct SpriteFrameImage sPrismPicTable_CalemNormal[] = {
    overworld_ascending_frames(sPrismPic_CalemNormal, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_CalemMachBike[] = {
    overworld_ascending_frames(sPrismPic_CalemMachBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_CalemFishing[] = {
    overworld_ascending_frames(sPrismPic_CalemFishing, 8, 8),
};
static const struct SpriteFrameImage sPrismPicTable_SerenaFishing[] = {
    overworld_ascending_frames(sPrismPic_SerenaFishing, 8, 8),
};
static const struct SpriteFrameImage sPrismPicTable_SerenaNormal[] = {
    overworld_ascending_frames(sPrismPic_SerenaNormal, 4, 4),
};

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
PRISM_OW_INFO(ElioNormal, sPrismPicTable_ElioNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(ElioMachBike, sPrismPicTable_ElioMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(ElioSurfing, sPrismPicTable_ElioSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(ElioFieldMove, sPrismPicTable_ElioFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(SeleneNormal, sPrismPicTable_SeleneNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(SeleneMachBike, sPrismPicTable_SeleneMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(SeleneSurfing, sPrismPicTable_SeleneSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(SeleneFieldMove, sPrismPicTable_SeleneFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(LucasNormal, sPrismPicTable_LucasNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(LucasMachBike, sPrismPicTable_LucasMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(LucasSurfing, sPrismPicTable_LucasSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(LucasFieldMove, sPrismPicTable_LucasFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(DawnNormal, sPrismPicTable_DawnNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(DawnMachBike, sPrismPicTable_DawnMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(DawnSurfing, sPrismPicTable_DawnSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(DawnFieldMove, sPrismPicTable_DawnFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(LyraNormal, sPrismPicTable_LyraNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(LyraMachBike, sPrismPicTable_LyraMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(LyraSurfing, sPrismPicTable_LyraSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(LyraFieldMove, sPrismPicTable_LyraFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(EthanNormal, sPrismPicTable_EthanNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(EthanMachBike, sPrismPicTable_EthanMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(EthanSurfing, sPrismPicTable_EthanSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_INFO(EthanFieldMove, sPrismPicTable_EthanFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_INFO(VictorNormal, sPrismPicTable_VictorNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(GloriaNormal, sPrismPicTable_GloriaNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(CalemNormal, sPrismPicTable_CalemNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
PRISM_OW_INFO(CalemMachBike, sPrismPicTable_CalemMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_INFO(SerenaNormal, sPrismPicTable_SerenaNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT)
#undef PRISM_OW_INFO

// Fishing: 64x64 frames (the DS's rod and line reach past a 32x32 frame); the standing figure sits bottom-centre, where
// the game puts a 32x32 frame's bottom (a 64x64 object event sprite's bottom is a 32x32 one's bottom), so the feet stay
// on the same spot. The game's own fishing animations (sAnimTable_Fishing: west 0-3, north 4-7, south 8-11).
#define PRISM_OW_FISH_INFO(Name)                                                                                         \
static const struct ObjectEventGraphicsInfo sPrismGfxInfo_##Name##Fishing = {                                           \
    .tileTag = TAG_NONE,                                                                                                 \
    .paletteTag = OBJ_EVENT_PAL_TAG_WJ_PLAYER,                                                                           \
    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION,                                                         \
    .size = 2048,                                                                                                        \
    .width = 64,                                                                                                         \
    .height = 64,                                                                                                        \
    .paletteSlot = PALSLOT_PLAYER,                                                                                       \
    .shadowSize = SHADOW_SIZE_M,                                                                                         \
    .inanimate = FALSE,                                                                                                  \
    .compressed = FALSE,                                                                                                 \
    .tracks = TRACKS_FOOT,                                                                                               \
    .oam = &gObjectEventBaseOam_64x64,                                                                                   \
    .subspriteTables = sOamTables_64x64,                                                                                 \
    .anims = sAnimTable_Fishing,                                                                                         \
    .images = sPrismPicTable_##Name##Fishing,                                                                            \
};
PRISM_OW_FISH_INFO(Nate)
PRISM_OW_FISH_INFO(Rosa)
PRISM_OW_FISH_INFO(Hilbert)
PRISM_OW_FISH_INFO(Hilda)
PRISM_OW_FISH_INFO(Elio)
PRISM_OW_FISH_INFO(Selene)
PRISM_OW_FISH_INFO(Lucas)
PRISM_OW_FISH_INFO(Dawn)
PRISM_OW_FISH_INFO(Lyra)
PRISM_OW_FISH_INFO(Ethan)
PRISM_OW_FISH_INFO(Calem)
PRISM_OW_FISH_INFO(Serena)
#undef PRISM_OW_FISH_INFO

// The player characters (Brennan 2026-12-07 20:58, day-23 review: "create all these based on other sprites, with these
// motions"): Brendan, May, Red and Leaf in all eight motions, made by tools/prism/players_bw.py (each one's own
// Black-White head on Ethan's or Lyra's body for that motion, recoloured in their clothes; acro bike, watering,
// decorating made from those). The same frames are the rivals' and the link-room players' (prism_people_gfx.h).
static const u16 sPrismOwPal_BrendanNormal[] = INCGFX_U16("graphics/prism/ow/brendan/normal.pal", ".gbapal");
static const u16 sPrismOwPal_BrendanMachBike[] = INCGFX_U16("graphics/prism/ow/brendan/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_BrendanAcroBike[] = INCGFX_U16("graphics/prism/ow/brendan/acro_bike.pal", ".gbapal");
static const u16 sPrismOwPal_BrendanSurfing[] = INCGFX_U16("graphics/prism/ow/brendan/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_BrendanFieldMove[] = INCGFX_U16("graphics/prism/ow/brendan/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_BrendanFishing[] = INCGFX_U16("graphics/prism/ow/brendan/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_BrendanWatering[] = INCGFX_U16("graphics/prism/ow/brendan/watering.pal", ".gbapal");
static const u16 sPrismOwPal_BrendanDecorating[] = INCGFX_U16("graphics/prism/ow/brendan/decorating.pal", ".gbapal");
static const u32 sPrismPic_BrendanNormal[] = INCGFX_U32("graphics/prism/ow/game/brendan/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_BrendanMachBike[] = INCGFX_U32("graphics/prism/ow/game/brendan/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_BrendanAcroBike[] = INCGFX_U32("graphics/prism/ow/game/brendan/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_BrendanSurfing[] = INCGFX_U32("graphics/prism/ow/game/brendan/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_BrendanFieldMove[] = INCGFX_U32("graphics/prism/ow/game/brendan/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_BrendanFishing[] = INCGFX_U32("graphics/prism/ow/game/brendan/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_BrendanWatering[] = INCGFX_U32("graphics/prism/ow/game/brendan/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_BrendanDecorating[] = INCGFX_U32("graphics/prism/ow/game/brendan/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_MayNormal[] = INCGFX_U16("graphics/prism/ow/may/normal.pal", ".gbapal");
static const u16 sPrismOwPal_MayMachBike[] = INCGFX_U16("graphics/prism/ow/may/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_MayAcroBike[] = INCGFX_U16("graphics/prism/ow/may/acro_bike.pal", ".gbapal");
static const u16 sPrismOwPal_MaySurfing[] = INCGFX_U16("graphics/prism/ow/may/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_MayFieldMove[] = INCGFX_U16("graphics/prism/ow/may/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_MayFishing[] = INCGFX_U16("graphics/prism/ow/may/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_MayWatering[] = INCGFX_U16("graphics/prism/ow/may/watering.pal", ".gbapal");
static const u16 sPrismOwPal_MayDecorating[] = INCGFX_U16("graphics/prism/ow/may/decorating.pal", ".gbapal");
static const u32 sPrismPic_MayNormal[] = INCGFX_U32("graphics/prism/ow/game/may/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_MayMachBike[] = INCGFX_U32("graphics/prism/ow/game/may/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_MayAcroBike[] = INCGFX_U32("graphics/prism/ow/game/may/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_MaySurfing[] = INCGFX_U32("graphics/prism/ow/game/may/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_MayFieldMove[] = INCGFX_U32("graphics/prism/ow/game/may/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_MayFishing[] = INCGFX_U32("graphics/prism/ow/game/may/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_MayWatering[] = INCGFX_U32("graphics/prism/ow/game/may/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_MayDecorating[] = INCGFX_U32("graphics/prism/ow/game/may/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_RedNormal[] = INCGFX_U16("graphics/prism/ow/red/normal.pal", ".gbapal");
static const u16 sPrismOwPal_RedMachBike[] = INCGFX_U16("graphics/prism/ow/red/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_RedAcroBike[] = INCGFX_U16("graphics/prism/ow/red/acro_bike.pal", ".gbapal");
static const u16 sPrismOwPal_RedSurfing[] = INCGFX_U16("graphics/prism/ow/red/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_RedFieldMove[] = INCGFX_U16("graphics/prism/ow/red/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_RedFishing[] = INCGFX_U16("graphics/prism/ow/red/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_RedWatering[] = INCGFX_U16("graphics/prism/ow/red/watering.pal", ".gbapal");
static const u16 sPrismOwPal_RedDecorating[] = INCGFX_U16("graphics/prism/ow/red/decorating.pal", ".gbapal");
static const u32 sPrismPic_RedNormal[] = INCGFX_U32("graphics/prism/ow/game/red/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RedMachBike[] = INCGFX_U32("graphics/prism/ow/game/red/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RedAcroBike[] = INCGFX_U32("graphics/prism/ow/game/red/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RedSurfing[] = INCGFX_U32("graphics/prism/ow/game/red/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RedFieldMove[] = INCGFX_U32("graphics/prism/ow/game/red/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RedFishing[] = INCGFX_U32("graphics/prism/ow/game/red/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_RedWatering[] = INCGFX_U32("graphics/prism/ow/game/red/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_RedDecorating[] = INCGFX_U32("graphics/prism/ow/game/red/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_LeafNormal[] = INCGFX_U16("graphics/prism/ow/leaf/normal.pal", ".gbapal");
static const u16 sPrismOwPal_LeafMachBike[] = INCGFX_U16("graphics/prism/ow/leaf/mach_bike.pal", ".gbapal");
static const u16 sPrismOwPal_LeafAcroBike[] = INCGFX_U16("graphics/prism/ow/leaf/acro_bike.pal", ".gbapal");
static const u16 sPrismOwPal_LeafSurfing[] = INCGFX_U16("graphics/prism/ow/leaf/surfing.pal", ".gbapal");
static const u16 sPrismOwPal_LeafFieldMove[] = INCGFX_U16("graphics/prism/ow/leaf/field_move.pal", ".gbapal");
static const u16 sPrismOwPal_LeafFishing[] = INCGFX_U16("graphics/prism/ow/leaf/fishing.pal", ".gbapal");
static const u16 sPrismOwPal_LeafWatering[] = INCGFX_U16("graphics/prism/ow/leaf/watering.pal", ".gbapal");
static const u16 sPrismOwPal_LeafDecorating[] = INCGFX_U16("graphics/prism/ow/leaf/decorating.pal", ".gbapal");
static const u32 sPrismPic_LeafNormal[] = INCGFX_U32("graphics/prism/ow/game/leaf/normal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LeafMachBike[] = INCGFX_U32("graphics/prism/ow/game/leaf/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LeafAcroBike[] = INCGFX_U32("graphics/prism/ow/game/leaf/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LeafSurfing[] = INCGFX_U32("graphics/prism/ow/game/leaf/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LeafFieldMove[] = INCGFX_U32("graphics/prism/ow/game/leaf/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LeafFishing[] = INCGFX_U32("graphics/prism/ow/game/leaf/fishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sPrismPic_LeafWatering[] = INCGFX_U32("graphics/prism/ow/game/leaf/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u32 sPrismPic_LeafDecorating[] = INCGFX_U32("graphics/prism/ow/game/leaf/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
#define PRISM_OW_PLAYER_TABLES(Name) \
static const struct SpriteFrameImage sPrismPicTable_##Name##Normal[] = { \
    overworld_ascending_frames(sPrismPic_##Name##Normal, 4, 4), \
}; \
static const struct SpriteFrameImage sPrismPicTable_##Name##MachBike[] = { \
    overworld_ascending_frames(sPrismPic_##Name##MachBike, 4, 4), \
}; \
static const struct SpriteFrameImage sPrismPicTable_##Name##AcroBike[] = { \
    overworld_ascending_frames(sPrismPic_##Name##AcroBike, 4, 4), \
}; \
static const struct SpriteFrameImage sPrismPicTable_##Name##Surfing[] = { \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 0), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 2), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 4), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 0), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 0), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 2), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 2), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 4), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 4), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 1), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 3), \
    overworld_frame(sPrismPic_##Name##Surfing, 4, 4, 5), \
}; \
static const struct SpriteFrameImage sPrismPicTable_##Name##FieldMove[] = { \
    overworld_ascending_frames(sPrismPic_##Name##FieldMove, 4, 4), \
}; \
static const struct SpriteFrameImage sPrismPicTable_##Name##Fishing[] = { \
    overworld_ascending_frames(sPrismPic_##Name##Fishing, 8, 8), \
}; \
static const struct SpriteFrameImage sPrismPicTable_##Name##Watering[] = { \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 0), \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 2), \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 4), \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 1), \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 1), \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 3), \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 3), \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 5), \
    overworld_frame(sPrismPic_##Name##Watering, 4, 4, 5), \
}; \
static const struct SpriteFrameImage sPrismPicTable_##Name##Decorating[] = { \
    overworld_frame(sPrismPic_##Name##Decorating, 4, 4, 0), \
};
PRISM_OW_PLAYER_TABLES(Brendan)
PRISM_OW_PLAYER_TABLES(May)
PRISM_OW_PLAYER_TABLES(Red)
PRISM_OW_PLAYER_TABLES(Leaf)
#undef PRISM_OW_PLAYER_TABLES
#define PRISM_OW_PLAYER_INFO(Name, Pics, Anims, Tracks, Big)                                                       \
static const struct ObjectEventGraphicsInfo sPrismGfxInfo_##Name = {                                                    \
    .tileTag = TAG_NONE,                                                                                                 \
    .paletteTag = OBJ_EVENT_PAL_TAG_WJ_PLAYER,                                                                           \
    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION,                                                         \
    .size = (Big) ? 2048 : 512,                                                                                          \
    .width = (Big) ? 64 : 32,                                                                                            \
    .height = (Big) ? 64 : 32,                                                                                           \
    .paletteSlot = PALSLOT_PLAYER,                                                                                       \
    .shadowSize = SHADOW_SIZE_M,                                                                                         \
    .inanimate = FALSE,                                                                                                  \
    .compressed = FALSE,                                                                                                 \
    .tracks = Tracks,                                                                                                    \
    .oam = (Big) ? &gObjectEventBaseOam_64x64 : &gObjectEventBaseOam_32x32,                                              \
    .subspriteTables = (Big) ? sOamTables_64x64 : sOamTables_32x32,                                                      \
    .anims = Anims,                                                                                                      \
    .images = Pics,                                                                                                      \
};
PRISM_OW_PLAYER_INFO(BrendanNormal, sPrismPicTable_BrendanNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(BrendanMachBike, sPrismPicTable_BrendanMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE, 0)
PRISM_OW_PLAYER_INFO(BrendanAcroBike, sPrismPicTable_BrendanAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE, 0)
PRISM_OW_PLAYER_INFO(BrendanSurfing, sPrismPicTable_BrendanSurfing, sAnimTable_Surfing, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(BrendanFieldMove, sPrismPicTable_BrendanFieldMove, sAnimTable_FieldMove, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(BrendanFishing, sPrismPicTable_BrendanFishing, sAnimTable_Fishing, TRACKS_FOOT, 1)
PRISM_OW_PLAYER_INFO(BrendanWatering, sPrismPicTable_BrendanWatering, sAnimTable_Standard, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(BrendanDecorating, sPrismPicTable_BrendanDecorating, sAnimTable_Inanimate, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(MayNormal, sPrismPicTable_MayNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(MayMachBike, sPrismPicTable_MayMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE, 0)
PRISM_OW_PLAYER_INFO(MayAcroBike, sPrismPicTable_MayAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE, 0)
PRISM_OW_PLAYER_INFO(MaySurfing, sPrismPicTable_MaySurfing, sAnimTable_Surfing, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(MayFieldMove, sPrismPicTable_MayFieldMove, sAnimTable_FieldMove, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(MayFishing, sPrismPicTable_MayFishing, sAnimTable_Fishing, TRACKS_FOOT, 1)
PRISM_OW_PLAYER_INFO(MayWatering, sPrismPicTable_MayWatering, sAnimTable_Standard, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(MayDecorating, sPrismPicTable_MayDecorating, sAnimTable_Inanimate, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(RedNormal, sPrismPicTable_RedNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(RedMachBike, sPrismPicTable_RedMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE, 0)
PRISM_OW_PLAYER_INFO(RedAcroBike, sPrismPicTable_RedAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE, 0)
PRISM_OW_PLAYER_INFO(RedSurfing, sPrismPicTable_RedSurfing, sAnimTable_Surfing, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(RedFieldMove, sPrismPicTable_RedFieldMove, sAnimTable_FieldMove, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(RedFishing, sPrismPicTable_RedFishing, sAnimTable_Fishing, TRACKS_FOOT, 1)
PRISM_OW_PLAYER_INFO(RedWatering, sPrismPicTable_RedWatering, sAnimTable_Standard, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(RedDecorating, sPrismPicTable_RedDecorating, sAnimTable_Inanimate, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(LeafNormal, sPrismPicTable_LeafNormal, sAnimTable_BrendanMayNormal, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(LeafMachBike, sPrismPicTable_LeafMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE, 0)
PRISM_OW_PLAYER_INFO(LeafAcroBike, sPrismPicTable_LeafAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE, 0)
PRISM_OW_PLAYER_INFO(LeafSurfing, sPrismPicTable_LeafSurfing, sAnimTable_Surfing, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(LeafFieldMove, sPrismPicTable_LeafFieldMove, sAnimTable_FieldMove, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(LeafFishing, sPrismPicTable_LeafFishing, sAnimTable_Fishing, TRACKS_FOOT, 1)
PRISM_OW_PLAYER_INFO(LeafWatering, sPrismPicTable_LeafWatering, sAnimTable_Standard, TRACKS_FOOT, 0)
PRISM_OW_PLAYER_INFO(LeafDecorating, sPrismPicTable_LeafDecorating, sAnimTable_Inanimate, TRACKS_FOOT, 0)
#undef PRISM_OW_PLAYER_INFO


// P6b (Brennan 2026-12-09 19:57, day-37 review question 1 "A": "Build all of them from each outfit's Black-White
// frames"): the motions the other outfits had no Black-White picture for (today's showed) - acro bike, watering and
// decorating for Ethan, Lyra, Lucas, Dawn, Hilbert, Hilda, Nate, Rosa, Elio and Selene; those and surfing and field
// move for Calem; those and bike, surfing and field move for Serena. Made by tools/prism/outfits_extra.py.
static const u16 sPrismOwPal_EthanAcroBike[] = INCGFX_U16("graphics/prism/ow/ethan/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_EthanAcroBike[] = INCGFX_U32("graphics/prism/ow/game/ethan/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_EthanWatering[] = INCGFX_U16("graphics/prism/ow/ethan/watering.pal", ".gbapal");
static const u32 sPrismPic_EthanWatering[] = INCGFX_U32("graphics/prism/ow/game/ethan/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_EthanDecorating[] = INCGFX_U16("graphics/prism/ow/ethan/decorating.pal", ".gbapal");
static const u32 sPrismPic_EthanDecorating[] = INCGFX_U32("graphics/prism/ow/game/ethan/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_LyraAcroBike[] = INCGFX_U16("graphics/prism/ow/lyra/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_LyraAcroBike[] = INCGFX_U32("graphics/prism/ow/game/lyra/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_LyraWatering[] = INCGFX_U16("graphics/prism/ow/lyra/watering.pal", ".gbapal");
static const u32 sPrismPic_LyraWatering[] = INCGFX_U32("graphics/prism/ow/game/lyra/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_LyraDecorating[] = INCGFX_U16("graphics/prism/ow/lyra/decorating.pal", ".gbapal");
static const u32 sPrismPic_LyraDecorating[] = INCGFX_U32("graphics/prism/ow/game/lyra/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_LucasAcroBike[] = INCGFX_U16("graphics/prism/ow/lucas/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_LucasAcroBike[] = INCGFX_U32("graphics/prism/ow/game/lucas/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_LucasWatering[] = INCGFX_U16("graphics/prism/ow/lucas/watering.pal", ".gbapal");
static const u32 sPrismPic_LucasWatering[] = INCGFX_U32("graphics/prism/ow/game/lucas/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_LucasDecorating[] = INCGFX_U16("graphics/prism/ow/lucas/decorating.pal", ".gbapal");
static const u32 sPrismPic_LucasDecorating[] = INCGFX_U32("graphics/prism/ow/game/lucas/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_DawnAcroBike[] = INCGFX_U16("graphics/prism/ow/dawn/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_DawnAcroBike[] = INCGFX_U32("graphics/prism/ow/game/dawn/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_DawnWatering[] = INCGFX_U16("graphics/prism/ow/dawn/watering.pal", ".gbapal");
static const u32 sPrismPic_DawnWatering[] = INCGFX_U32("graphics/prism/ow/game/dawn/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_DawnDecorating[] = INCGFX_U16("graphics/prism/ow/dawn/decorating.pal", ".gbapal");
static const u32 sPrismPic_DawnDecorating[] = INCGFX_U32("graphics/prism/ow/game/dawn/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_HilbertAcroBike[] = INCGFX_U16("graphics/prism/ow/hilbert/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_HilbertAcroBike[] = INCGFX_U32("graphics/prism/ow/game/hilbert/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_HilbertWatering[] = INCGFX_U16("graphics/prism/ow/hilbert/watering.pal", ".gbapal");
static const u32 sPrismPic_HilbertWatering[] = INCGFX_U32("graphics/prism/ow/game/hilbert/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_HilbertDecorating[] = INCGFX_U16("graphics/prism/ow/hilbert/decorating.pal", ".gbapal");
static const u32 sPrismPic_HilbertDecorating[] = INCGFX_U32("graphics/prism/ow/game/hilbert/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_HildaAcroBike[] = INCGFX_U16("graphics/prism/ow/hilda/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_HildaAcroBike[] = INCGFX_U32("graphics/prism/ow/game/hilda/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_HildaWatering[] = INCGFX_U16("graphics/prism/ow/hilda/watering.pal", ".gbapal");
static const u32 sPrismPic_HildaWatering[] = INCGFX_U32("graphics/prism/ow/game/hilda/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_HildaDecorating[] = INCGFX_U16("graphics/prism/ow/hilda/decorating.pal", ".gbapal");
static const u32 sPrismPic_HildaDecorating[] = INCGFX_U32("graphics/prism/ow/game/hilda/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_NateAcroBike[] = INCGFX_U16("graphics/prism/ow/nate/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_NateAcroBike[] = INCGFX_U32("graphics/prism/ow/game/nate/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_NateWatering[] = INCGFX_U16("graphics/prism/ow/nate/watering.pal", ".gbapal");
static const u32 sPrismPic_NateWatering[] = INCGFX_U32("graphics/prism/ow/game/nate/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_NateDecorating[] = INCGFX_U16("graphics/prism/ow/nate/decorating.pal", ".gbapal");
static const u32 sPrismPic_NateDecorating[] = INCGFX_U32("graphics/prism/ow/game/nate/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_RosaAcroBike[] = INCGFX_U16("graphics/prism/ow/rosa/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_RosaAcroBike[] = INCGFX_U32("graphics/prism/ow/game/rosa/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_RosaWatering[] = INCGFX_U16("graphics/prism/ow/rosa/watering.pal", ".gbapal");
static const u32 sPrismPic_RosaWatering[] = INCGFX_U32("graphics/prism/ow/game/rosa/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_RosaDecorating[] = INCGFX_U16("graphics/prism/ow/rosa/decorating.pal", ".gbapal");
static const u32 sPrismPic_RosaDecorating[] = INCGFX_U32("graphics/prism/ow/game/rosa/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_ElioAcroBike[] = INCGFX_U16("graphics/prism/ow/elio/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_ElioAcroBike[] = INCGFX_U32("graphics/prism/ow/game/elio/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_ElioWatering[] = INCGFX_U16("graphics/prism/ow/elio/watering.pal", ".gbapal");
static const u32 sPrismPic_ElioWatering[] = INCGFX_U32("graphics/prism/ow/game/elio/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_ElioDecorating[] = INCGFX_U16("graphics/prism/ow/elio/decorating.pal", ".gbapal");
static const u32 sPrismPic_ElioDecorating[] = INCGFX_U32("graphics/prism/ow/game/elio/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SeleneAcroBike[] = INCGFX_U16("graphics/prism/ow/selene/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_SeleneAcroBike[] = INCGFX_U32("graphics/prism/ow/game/selene/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SeleneWatering[] = INCGFX_U16("graphics/prism/ow/selene/watering.pal", ".gbapal");
static const u32 sPrismPic_SeleneWatering[] = INCGFX_U32("graphics/prism/ow/game/selene/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SeleneDecorating[] = INCGFX_U16("graphics/prism/ow/selene/decorating.pal", ".gbapal");
static const u32 sPrismPic_SeleneDecorating[] = INCGFX_U32("graphics/prism/ow/game/selene/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_CalemSurfing[] = INCGFX_U16("graphics/prism/ow/calem/surfing.pal", ".gbapal");
static const u32 sPrismPic_CalemSurfing[] = INCGFX_U32("graphics/prism/ow/game/calem/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_CalemFieldMove[] = INCGFX_U16("graphics/prism/ow/calem/field_move.pal", ".gbapal");
static const u32 sPrismPic_CalemFieldMove[] = INCGFX_U32("graphics/prism/ow/game/calem/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_CalemAcroBike[] = INCGFX_U16("graphics/prism/ow/calem/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_CalemAcroBike[] = INCGFX_U32("graphics/prism/ow/game/calem/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_CalemWatering[] = INCGFX_U16("graphics/prism/ow/calem/watering.pal", ".gbapal");
static const u32 sPrismPic_CalemWatering[] = INCGFX_U32("graphics/prism/ow/game/calem/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_CalemDecorating[] = INCGFX_U16("graphics/prism/ow/calem/decorating.pal", ".gbapal");
static const u32 sPrismPic_CalemDecorating[] = INCGFX_U32("graphics/prism/ow/game/calem/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SerenaMachBike[] = INCGFX_U16("graphics/prism/ow/serena/mach_bike.pal", ".gbapal");
static const u32 sPrismPic_SerenaMachBike[] = INCGFX_U32("graphics/prism/ow/game/serena/mach_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SerenaSurfing[] = INCGFX_U16("graphics/prism/ow/serena/surfing.pal", ".gbapal");
static const u32 sPrismPic_SerenaSurfing[] = INCGFX_U32("graphics/prism/ow/game/serena/surfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SerenaFieldMove[] = INCGFX_U16("graphics/prism/ow/serena/field_move.pal", ".gbapal");
static const u32 sPrismPic_SerenaFieldMove[] = INCGFX_U32("graphics/prism/ow/game/serena/field_move.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SerenaAcroBike[] = INCGFX_U16("graphics/prism/ow/serena/acro_bike.pal", ".gbapal");
static const u32 sPrismPic_SerenaAcroBike[] = INCGFX_U32("graphics/prism/ow/game/serena/acro_bike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SerenaWatering[] = INCGFX_U16("graphics/prism/ow/serena/watering.pal", ".gbapal");
static const u32 sPrismPic_SerenaWatering[] = INCGFX_U32("graphics/prism/ow/game/serena/watering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const u16 sPrismOwPal_SerenaDecorating[] = INCGFX_U16("graphics/prism/ow/serena/decorating.pal", ".gbapal");
static const u32 sPrismPic_SerenaDecorating[] = INCGFX_U32("graphics/prism/ow/game/serena/decorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPicTable_EthanAcroBike[] = {
    overworld_ascending_frames(sPrismPic_EthanAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_EthanWatering[] = {
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 0),
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 2),
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 4),
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 1),
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 1),
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 3),
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 3),
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 5),
    overworld_frame(sPrismPic_EthanWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_EthanDecorating[] = {
    overworld_frame(sPrismPic_EthanDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_LyraAcroBike[] = {
    overworld_ascending_frames(sPrismPic_LyraAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_LyraWatering[] = {
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 0),
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 2),
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 4),
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 1),
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 1),
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 3),
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 3),
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 5),
    overworld_frame(sPrismPic_LyraWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_LyraDecorating[] = {
    overworld_frame(sPrismPic_LyraDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_LucasAcroBike[] = {
    overworld_ascending_frames(sPrismPic_LucasAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_LucasWatering[] = {
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 0),
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 2),
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 4),
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 1),
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 1),
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 3),
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 3),
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 5),
    overworld_frame(sPrismPic_LucasWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_LucasDecorating[] = {
    overworld_frame(sPrismPic_LucasDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_DawnAcroBike[] = {
    overworld_ascending_frames(sPrismPic_DawnAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_DawnWatering[] = {
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 0),
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 2),
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 4),
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 1),
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 1),
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 3),
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 3),
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 5),
    overworld_frame(sPrismPic_DawnWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_DawnDecorating[] = {
    overworld_frame(sPrismPic_DawnDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_HilbertAcroBike[] = {
    overworld_ascending_frames(sPrismPic_HilbertAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_HilbertWatering[] = {
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 0),
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 2),
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 4),
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 1),
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 1),
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 3),
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 3),
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 5),
    overworld_frame(sPrismPic_HilbertWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_HilbertDecorating[] = {
    overworld_frame(sPrismPic_HilbertDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_HildaAcroBike[] = {
    overworld_ascending_frames(sPrismPic_HildaAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_HildaWatering[] = {
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 0),
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 2),
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 4),
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 1),
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 1),
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 3),
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 3),
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 5),
    overworld_frame(sPrismPic_HildaWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_HildaDecorating[] = {
    overworld_frame(sPrismPic_HildaDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_NateAcroBike[] = {
    overworld_ascending_frames(sPrismPic_NateAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_NateWatering[] = {
    overworld_frame(sPrismPic_NateWatering, 4, 4, 0),
    overworld_frame(sPrismPic_NateWatering, 4, 4, 2),
    overworld_frame(sPrismPic_NateWatering, 4, 4, 4),
    overworld_frame(sPrismPic_NateWatering, 4, 4, 1),
    overworld_frame(sPrismPic_NateWatering, 4, 4, 1),
    overworld_frame(sPrismPic_NateWatering, 4, 4, 3),
    overworld_frame(sPrismPic_NateWatering, 4, 4, 3),
    overworld_frame(sPrismPic_NateWatering, 4, 4, 5),
    overworld_frame(sPrismPic_NateWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_NateDecorating[] = {
    overworld_frame(sPrismPic_NateDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_RosaAcroBike[] = {
    overworld_ascending_frames(sPrismPic_RosaAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_RosaWatering[] = {
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 0),
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 2),
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 4),
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 1),
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 1),
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 3),
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 3),
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 5),
    overworld_frame(sPrismPic_RosaWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_RosaDecorating[] = {
    overworld_frame(sPrismPic_RosaDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_ElioAcroBike[] = {
    overworld_ascending_frames(sPrismPic_ElioAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_ElioWatering[] = {
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 0),
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 2),
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 4),
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 1),
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 1),
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 3),
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 3),
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 5),
    overworld_frame(sPrismPic_ElioWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_ElioDecorating[] = {
    overworld_frame(sPrismPic_ElioDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_SeleneAcroBike[] = {
    overworld_ascending_frames(sPrismPic_SeleneAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_SeleneWatering[] = {
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 0),
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 2),
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 4),
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 1),
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 1),
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 3),
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 3),
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 5),
    overworld_frame(sPrismPic_SeleneWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_SeleneDecorating[] = {
    overworld_frame(sPrismPic_SeleneDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_CalemSurfing[] = {
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 0),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 2),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 4),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 0),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 0),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 2),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 2),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 4),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 4),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 1),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 3),
    overworld_frame(sPrismPic_CalemSurfing, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_CalemFieldMove[] = {
    overworld_ascending_frames(sPrismPic_CalemFieldMove, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_CalemAcroBike[] = {
    overworld_ascending_frames(sPrismPic_CalemAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_CalemWatering[] = {
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 0),
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 2),
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 4),
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 1),
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 1),
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 3),
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 3),
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 5),
    overworld_frame(sPrismPic_CalemWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_CalemDecorating[] = {
    overworld_frame(sPrismPic_CalemDecorating, 4, 4, 0),
};
static const struct SpriteFrameImage sPrismPicTable_SerenaMachBike[] = {
    overworld_ascending_frames(sPrismPic_SerenaMachBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_SerenaSurfing[] = {
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 0),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 2),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 4),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 0),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 0),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 2),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 2),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 4),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 4),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 1),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 3),
    overworld_frame(sPrismPic_SerenaSurfing, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_SerenaFieldMove[] = {
    overworld_ascending_frames(sPrismPic_SerenaFieldMove, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_SerenaAcroBike[] = {
    overworld_ascending_frames(sPrismPic_SerenaAcroBike, 4, 4),
};
static const struct SpriteFrameImage sPrismPicTable_SerenaWatering[] = {
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 0),
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 2),
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 4),
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 1),
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 1),
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 3),
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 3),
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 5),
    overworld_frame(sPrismPic_SerenaWatering, 4, 4, 5),
};
static const struct SpriteFrameImage sPrismPicTable_SerenaDecorating[] = {
    overworld_frame(sPrismPic_SerenaDecorating, 4, 4, 0),
};
#define PRISM_OW_X_INFO(Name, Anims, Tracks)                                                                             \
static const struct ObjectEventGraphicsInfo sPrismGfxInfo_##Name = {                                                 \
    .tileTag = TAG_NONE,                                                                                             \
    .paletteTag = OBJ_EVENT_PAL_TAG_WJ_PLAYER,                                                                       \
    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION,                                                     \
    .size = 512,                                                                                                     \
    .width = 32,                                                                                                     \
    .height = 32,                                                                                                    \
    .paletteSlot = PALSLOT_PLAYER,                                                                                   \
    .shadowSize = SHADOW_SIZE_M,                                                                                     \
    .inanimate = FALSE,                                                                                              \
    .compressed = FALSE,                                                                                             \
    .tracks = Tracks,                                                                                                \
    .oam = &gObjectEventBaseOam_32x32,                                                                               \
    .subspriteTables = sOamTables_32x32,                                                                             \
    .anims = Anims,                                                                                                  \
    .images = sPrismPicTable_##Name,                                                                                 \
};
PRISM_OW_X_INFO(EthanAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(EthanWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(EthanDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(LyraAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(LyraWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(LyraDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(LucasAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(LucasWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(LucasDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(DawnAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(DawnWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(DawnDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(HilbertAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(HilbertWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(HilbertDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(HildaAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(HildaWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(HildaDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(NateAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(NateWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(NateDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(RosaAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(RosaWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(RosaDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(ElioAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(ElioWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(ElioDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(SeleneAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(SeleneWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(SeleneDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(CalemSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_X_INFO(CalemFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_X_INFO(CalemAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(CalemWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(CalemDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
PRISM_OW_X_INFO(SerenaMachBike, sAnimTable_Standard, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(SerenaSurfing, sAnimTable_Surfing, TRACKS_FOOT)
PRISM_OW_X_INFO(SerenaFieldMove, sAnimTable_FieldMove, TRACKS_FOOT)
PRISM_OW_X_INFO(SerenaAcroBike, sAnimTable_AcroBike, TRACKS_BIKE_TIRE)
PRISM_OW_X_INFO(SerenaWatering, sAnimTable_Standard, TRACKS_FOOT)
PRISM_OW_X_INFO(SerenaDecorating, sAnimTable_Inanimate, TRACKS_FOOT)
#undef PRISM_OW_X_INFO

// The Black-White picture for this outfit and action (WJ_OUTFIT_GFX_*: normal, mach bike, acro bike, surfing, field move,
// fishing, watering, decorating), its palette and each palette slot's Outfit Case layer (so src/wj_outfit.c recolours
// it with the colours picked, like the outfit's own); NULL = none (the outfit's own is used).
struct PrismOwSet
{
    u8 outfit;
    const struct ObjectEventGraphicsInfo *info[WJ_OUTFIT_GFX_COUNT];
    const u16 *pal[WJ_OUTFIT_GFX_COUNT];
    const u8 *layers[WJ_OUTFIT_GFX_COUNT];
};

#define PRISM_OW_SET(OUTFIT, Name) {OUTFIT,                                                                              \
    {&sPrismGfxInfo_##Name##Normal, &sPrismGfxInfo_##Name##MachBike, NULL, &sPrismGfxInfo_##Name##Surfing,                \
     &sPrismGfxInfo_##Name##FieldMove, &sPrismGfxInfo_##Name##Fishing},                                                  \
    {sPrismOwPal_##Name##Normal, sPrismOwPal_##Name##MachBike, NULL, sPrismOwPal_##Name##Surfing,                        \
     sPrismOwPal_##Name##FieldMove, sPrismOwPal_##Name##Fishing},                                                        \
    {sPrismOwLayers_##Name##Normal, sPrismOwLayers_##Name##MachBike, NULL, sPrismOwLayers_##Name##Surfing,               \
     sPrismOwLayers_##Name##FieldMove, sPrismOwLayers_##Name##Fishing}}
// all eight (the players, day 23)
#define PRISM_OW_SET8(OUTFIT, Name) {OUTFIT,                                                                             \
    {&sPrismGfxInfo_##Name##Normal, &sPrismGfxInfo_##Name##MachBike, &sPrismGfxInfo_##Name##AcroBike,                    \
     &sPrismGfxInfo_##Name##Surfing, &sPrismGfxInfo_##Name##FieldMove, &sPrismGfxInfo_##Name##Fishing,                   \
     &sPrismGfxInfo_##Name##Watering, &sPrismGfxInfo_##Name##Decorating},                                                \
    {sPrismOwPal_##Name##Normal, sPrismOwPal_##Name##MachBike, sPrismOwPal_##Name##AcroBike, sPrismOwPal_##Name##Surfing,\
     sPrismOwPal_##Name##FieldMove, sPrismOwPal_##Name##Fishing, sPrismOwPal_##Name##Watering,                           \
     sPrismOwPal_##Name##Decorating},                                                                                    \
    {sPrismOwLayers_##Name##Normal, sPrismOwLayers_##Name##MachBike, sPrismOwLayers_##Name##AcroBike,                    \
     sPrismOwLayers_##Name##Surfing, sPrismOwLayers_##Name##FieldMove, sPrismOwLayers_##Name##Fishing,                   \
     sPrismOwLayers_##Name##Watering, sPrismOwLayers_##Name##Decorating}}

static const struct PrismOwSet sPrismOwSets[] = {
    PRISM_OW_SET8(WJ_OUTFIT_BRENDAN, Brendan),
    PRISM_OW_SET8(WJ_OUTFIT_MAY, May),
    PRISM_OW_SET8(WJ_OUTFIT_RED, Red),
    PRISM_OW_SET8(WJ_OUTFIT_LEAF, Leaf),
    PRISM_OW_SET8(WJ_OUTFIT_NATE, Nate),
    PRISM_OW_SET8(WJ_OUTFIT_ROSA, Rosa),
    PRISM_OW_SET8(WJ_OUTFIT_HILBERT, Hilbert),
    PRISM_OW_SET8(WJ_OUTFIT_HILDA, Hilda),
    PRISM_OW_SET8(WJ_OUTFIT_ELIO, Elio),
    PRISM_OW_SET8(WJ_OUTFIT_SELENE, Selene),
    PRISM_OW_SET8(WJ_OUTFIT_LUCAS, Lucas),
    PRISM_OW_SET8(WJ_OUTFIT_DAWN, Dawn),
    PRISM_OW_SET8(WJ_OUTFIT_LYRA, Lyra),
    PRISM_OW_SET8(WJ_OUTFIT_ETHAN, Ethan),
    // (Victor, Gloria: walking (and today's running) only - out of the Outfit Case since day 6)
    {WJ_OUTFIT_VICTOR, {&sPrismGfxInfo_VictorNormal}, {sPrismOwPal_VictorNormal}, {sPrismOwLayers_VictorNormal}},
    {WJ_OUTFIT_GLORIA, {&sPrismGfxInfo_GloriaNormal}, {sPrismOwPal_GloriaNormal}, {sPrismOwLayers_GloriaNormal}},
    PRISM_OW_SET8(WJ_OUTFIT_CALEM, Calem),
    PRISM_OW_SET8(WJ_OUTFIT_SERENA, Serena),
};
#undef PRISM_OW_SET
#undef PRISM_OW_SET8

const struct ObjectEventGraphicsInfo *Prism_OwGfxInfo(u32 outfit, u32 slot, const u16 **pal, const u8 **layers)
{
    // (Calem's fishing: Brennan's script on Red's; Serena's: make_serena_fishing.py on Leaf's)
    u32 strip = slot;
    if (strip >= WJ_OUTFIT_GFX_COUNT)
        return NULL;
    for (u32 i = 0; i < ARRAY_COUNT(sPrismOwSets); i++)
        if (sPrismOwSets[i].outfit == outfit)
        {
            if (sPrismOwSets[i].info[strip] == NULL)
                return NULL;
            *pal = sPrismOwSets[i].pal[strip];
            *layers = sPrismOwSets[i].layers[strip];
            return sPrismOwSets[i].info[strip];
        }
    return NULL;
}
