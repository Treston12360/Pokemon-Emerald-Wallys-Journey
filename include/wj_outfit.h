#ifndef GUARD_WJ_OUTFIT_H
#define GUARD_WJ_OUTFIT_H

#include "constants/wj_outfits.h"

// Wally's Journey: player outfits. Protagonist sprites (overworld, trainer card, battle back)
// come from Emerald Rogue by Pokabbie and its artists; the extra Emerald actions (bikes,
// surfing, fishing...) for protagonists Rogue doesn't draw them for are built from
// Brendan's/May's frames with the outfit's head and colours.

extern u16 gWJPlayerOwPal[16];
extern u16 gWJPlayerFrontPal[16];
extern u16 gWJPlayerBackPal[16];
extern u32 gWJPlayerFrontPicBuf[];
extern u32 gWJPlayerBackPicBuf[];
extern u32 gWJFriendFrontPicBuf[];
extern u32 gWJFriendBackPicBuf[];

bool32 WJ_OutfitActive(void);
bool32 WJ_OutfitMapHead(const u8 **gfx, const u16 **pal);
u32 WJ_OutfitId(void);
void WJ_OutfitRefresh(void);
void WJ_OutfitOnNewGame(void);
void WJ_OutfitOnLoad(void);
const struct ObjectEventGraphicsInfo *WJ_OutfitGraphicsInfo(u16 graphicsId);
const struct ObjectEventGraphicsInfo *WJ_GetOutfitGfxInfo(u32 outfit, u32 slot);
void WJ_OutfitMenu(void);
// Project Tandem: friends' outfits (src/tandem_overworld.c)
bool32 WJ_OutfitMine(u8 *outfit, u8 *skin, u8 *colour1, u8 *colour2);
void WJ_OutfitOwPaletteFor(u32 outfit, u32 skin, u32 colour1, u32 colour2, u16 *out);
void WJ_OutfitShowFriendFront(u32 outfit, u32 skin, u32 colour1, u32 colour2);
bool32 WJ_OutfitSetFriendPics(u32 outfit, u32 skin, u32 colour1, u32 colour2);

#endif // GUARD_WJ_OUTFIT_H
