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

// The Black-White picture for this outfit and action, its palette and each palette slot's Outfit Case layer (so
// src/wj_outfit.c recolours it with the colours picked, like the outfit's own); NULL = none (the outfit's own is used:
// acro bike, watering, decorating, and every other outfit for now).
struct PrismOwSet
{
    u8 outfit;
    const struct ObjectEventGraphicsInfo *info[5];
    const u16 *pal[5];
    const u8 *layers[5];
};

#define PRISM_OW_SET(OUTFIT, Name) {OUTFIT,                                                                              \
    {&sPrismGfxInfo_##Name##Normal, &sPrismGfxInfo_##Name##MachBike, &sPrismGfxInfo_##Name##Surfing, &sPrismGfxInfo_##Name##FieldMove, \
     &sPrismGfxInfo_##Name##Fishing},                                                                                    \
    {sPrismOwPal_##Name##Normal, sPrismOwPal_##Name##MachBike, sPrismOwPal_##Name##Surfing, sPrismOwPal_##Name##FieldMove,             \
     sPrismOwPal_##Name##Fishing},                                                                                       \
    {sPrismOwLayers_##Name##Normal, sPrismOwLayers_##Name##MachBike, sPrismOwLayers_##Name##Surfing, sPrismOwLayers_##Name##FieldMove, \
     sPrismOwLayers_##Name##Fishing}}

static const struct PrismOwSet sPrismOwSets[] = {
    PRISM_OW_SET(WJ_OUTFIT_NATE, Nate),
    PRISM_OW_SET(WJ_OUTFIT_ROSA, Rosa),
    PRISM_OW_SET(WJ_OUTFIT_HILBERT, Hilbert),
    PRISM_OW_SET(WJ_OUTFIT_HILDA, Hilda),
    PRISM_OW_SET(WJ_OUTFIT_ELIO, Elio),
    PRISM_OW_SET(WJ_OUTFIT_SELENE, Selene),
    PRISM_OW_SET(WJ_OUTFIT_LUCAS, Lucas),
    PRISM_OW_SET(WJ_OUTFIT_DAWN, Dawn),
    PRISM_OW_SET(WJ_OUTFIT_LYRA, Lyra),
    PRISM_OW_SET(WJ_OUTFIT_ETHAN, Ethan),
    // walking (and today's running) only: bike, surfing and field move stay the outfit's own sprites
    {WJ_OUTFIT_VICTOR, {&sPrismGfxInfo_VictorNormal}, {sPrismOwPal_VictorNormal}, {sPrismOwLayers_VictorNormal}},
    {WJ_OUTFIT_GLORIA, {&sPrismGfxInfo_GloriaNormal}, {sPrismOwPal_GloriaNormal}, {sPrismOwLayers_GloriaNormal}},
    {WJ_OUTFIT_CALEM, {&sPrismGfxInfo_CalemNormal, &sPrismGfxInfo_CalemMachBike, NULL, NULL, &sPrismGfxInfo_CalemFishing},
     {sPrismOwPal_CalemNormal, sPrismOwPal_CalemMachBike, NULL, NULL, sPrismOwPal_CalemFishing},
     {sPrismOwLayers_CalemNormal, sPrismOwLayers_CalemMachBike, NULL, NULL, sPrismOwLayers_CalemFishing}},
    {WJ_OUTFIT_SERENA, {&sPrismGfxInfo_SerenaNormal, NULL, NULL, NULL, &sPrismGfxInfo_SerenaFishing},
     {sPrismOwPal_SerenaNormal, NULL, NULL, NULL, sPrismOwPal_SerenaFishing},
     {sPrismOwLayers_SerenaNormal, NULL, NULL, NULL, sPrismOwLayers_SerenaFishing}},
};
#undef PRISM_OW_SET

const struct ObjectEventGraphicsInfo *Prism_OwGfxInfo(u32 outfit, u32 slot, const u16 **pal, const u8 **layers)
{
    int strip;
    switch (slot)
    {
    case WJ_OUTFIT_GFX_NORMAL: strip = 0; break;
    case WJ_OUTFIT_GFX_MACH_BIKE: strip = 1; break;
    case WJ_OUTFIT_GFX_SURFING: strip = 2; break;
    case WJ_OUTFIT_GFX_FIELD_MOVE: strip = 3; break;
    case WJ_OUTFIT_GFX_FISHING: strip = 4; break; // (Calem: Brennan's script on Red's; Serena: make_serena_fishing.py on Leaf's)
    default: return NULL;
    }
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
