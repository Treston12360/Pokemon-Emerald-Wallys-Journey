/*
 * Player and NPC billboards. See voxel_entities.h and NOTICE.md.
 */

/* Before global.h, which redefines abs() as a macro over stdlib's prototype. */
#include <stdlib.h>
#include <string.h>
#include <math.h>

#include "global.h"
#include "fieldmap.h"
#include "main.h"
#include "sprite.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "constants/field_effects.h"
#include "constants/event_objects.h"
#include "constants/maps.h"
#include "event_data.h"
#include "berry.h"
#include "rotating_gate.h"
#include "wally_journey.h"
#include "rtc.h"
#include "overworld.h"
#include "constants/berry.h"
#include "palette.h"
#include "constants/event_object_movement.h"
#include "platform/prism_bw.h" /* Project Prism: Prism_TemplateGfx */
#include "gba/io_reg.h"
#include "port_platform.h"
#include "3ds_log.h"

#include "3ds_video.h"
#include "voxel_building.h"
#include "voxel_entities.h"
#include "voxel_grade.h"
#include "voxel_relief.h"
#include "voxel_sprite_slots.h"
#include "voxel_tree.h"
#ifdef PORTABLE
#include "../hicolor.h" /* ENG-SPRITES full-colour sprite tiles (Project Prism P5) */
#endif
#include "voxel_world.h"
#include "voxel_lighting.h"
#include "voxel_sign.h"
#include "voxel_env.h" // cached test switches (last include)

/* 16 pixels of sprite is one world tile, as in the reference renderer. */
#define VOXEL_PIXELS_PER_TILE 16.0f

/* How far from the camera's aim people are drawn, tiles. The 3DS packs positions into 16 bits; the PC
 * draws them as far as the view goes into its haze (DLX-18: at 24 they popped in walking north). The game
 * loads them that far out too while the 3D view is on (wide_view.c UpdatePads). */
#ifdef PLATFORM_3DS
#define VOXEL_CARD_RANGE 24.0f
#else
#define VOXEL_CARD_RANGE 48.0f
#endif

/* Largest sprite this atlas can hold, 8bpp: 64*64 bytes of source tiles. */
#define VOXEL_SPRITE_MAX_BYTES (VOXEL_SPRITE_SLOT_DIM * VOXEL_SPRITE_SLOT_DIM)

/* Step durations, matching sStepTimes[] in event_object_movement.c. */
static const int sStepFrames[] = { 16, 8, 6, 4, 2 };

/*
 * What a slot was last decoded from. The animation of a walking object event
 * rewrites the tiles *behind* a fixed tileNum, so the descriptor alone cannot
 * detect a frame change: the source bytes and the palette are kept and
 * compared. That is ~2 KiB of memcmp per object per frame, which is far
 * cheaper than re-decoding one.
 */
typedef struct
{
    bool valid;
    u16 tileNum, paletteNum;
    /* The ext palette it was drawn with (sprite.c), 0xFF for paletteNum. */
    u8 extPalette;
    u8 shape, size;
    bool flipX, flipY, color256;
    int width, height;
    /* Texels across the atlas cell: `width`, or half of it for a picture
     * wider than the cell (every second column, VoxelSlots_AtlasWidth). The
     * card keeps `width` in the world; only its u range is this. */
    int atlasWidth;
    u32 sourceBytes;
    u8 source[VOXEL_SPRITE_MAX_BYTES];
    u16 palette[256];
    u32 paletteBytes;
    /* Extent last written into the atlas cell (atlas texels), so a shrinking
     * sprite clears exactly what it used to cover instead of the whole 64x64
     * slot. */
    int drawnWidth, drawnHeight;
    /* Empty rows under the feet of the standing pose: the art's feet sit this
     * far up the cell, and the card leaves them out to put them on the
     * ground (VisibleRows). For an object, the frame showing's (FrameFootPad);
     * for a field effect, its standing pose's. */
    int footPad;
    /* The standing pose's, measured once per picture table (StandingFootPad). */
    int standFootPad;
    const struct SpriteFrameImage *footPadImages;
    /* Measured on the standing pose itself; else, until that picture is in
     * memory, on the frame the object first showed (StandingFootPad). */
    bool footPadExact;
    /* Project Prism: how many of its tiles had full-colour pixels when it was decoded (HiColorTiles) */
    u16 hiMatched;
} VoxelSpriteSlot;

static VoxelSpriteSlot sSlots[VOXEL_SPRITE_SLOTS];
/* The field effect sprite a slot of an unused object event shows, plus one;
 * 0 for none (VoxelEntities_Emit). */
static u8 sSlotEffect[VOXEL_SPRITE_SLOTS];
static int sPlayerVertexFirst = -1;
/* The door frame the atlas's door slot holds is not known (FindDoors). */
static bool sDoorStale = true;

int VoxelEntities_PlayerVertexFirst(void) { return sPlayerVertexFirst; }

void VoxelEntities_Reset(void)
{
    sDoorStale = true;
    for (unsigned i = 0; i < VOXEL_SPRITE_SLOTS; ++i)
    {
        sSlots[i].valid = false;
        sSlotEffect[i] = 0;
    }
}

/* ── OAM geometry ───────────────────────────────────────────────────────── */

static void GetSpriteDimensions(u8 shape, u8 size, int *w, int *h)
{
    static const u8 square[4][2] = {{8,8},{16,16},{32,32},{64,64}};
    static const u8 wide[4][2]   = {{16,8},{32,8},{32,16},{64,32}};
    static const u8 tall[4][2]   = {{8,16},{8,32},{16,32},{32,64}};
    const u8 (*table)[2];

    if (shape == ST_OAM_SQUARE) table = square;
    else if (shape == ST_OAM_H_RECTANGLE) table = wide;
    else if (shape == ST_OAM_V_RECTANGLE) table = tall;
    else { *w = 16; *h = 32; return; }
    *w = table[size & 3][0];
    *h = table[size & 3][1];
}

/* ── Movement interpolation ─────────────────────────────────────────────── */

/*
 * Sub-tile progress in [0,1]: 0 at previousCoords, 1 at currentCoords.
 *
 * sprite->x/y are screen-space and already carry the camera offset, so they
 * cannot be used for a world position. The step timer can.
 */
/*
 * A jump keeps other things in the sprite data a step keeps its speed and
 * timer in (event_object_movement.c: sDistance, sJumpType, and the timer in
 * data[6]). Read as a step, a ledge's jump stood still at 0 and the jumper
 * went from tile to tile as the coordinates did: at the start, half way and
 * on landing.
 */
static bool IsJumpAction(u8 action)
{
    return (action >= MOVEMENT_ACTION_JUMP_2_DOWN && action <= MOVEMENT_ACTION_JUMP_2_RIGHT)
        || (action >= MOVEMENT_ACTION_JUMP_SPECIAL_DOWN && action <= MOVEMENT_ACTION_JUMP_SPECIAL_RIGHT)
        || (action >= MOVEMENT_ACTION_JUMP_DOWN && action <= MOVEMENT_ACTION_JUMP_IN_PLACE_RIGHT_LEFT)
        || (action >= MOVEMENT_ACTION_ACRO_WHEELIE_HOP_FACE_DOWN
         && action <= MOVEMENT_ACTION_ACRO_WHEELIE_JUMP_RIGHT);
}

/* In the air: the action has set the jump up (sActionFuncId) and not landed. */
static bool IsJumping(const struct ObjectEvent *obj, const struct Sprite *sprite)
{
    return (obj->singleMovementActive || obj->heldMovementActive)
        && IsJumpAction(obj->movementActionId) && sprite->data[2] == 1;
}

/*
 * A jump moves a pixel a frame, a special one a pixel every other frame, and
 * one of two tiles moves its coordinates on by the second tile half way
 * (UpdateJumpAnim): past 16 pixels it is that far into the second tile.
 */
static float GetJumpProgress(const struct ObjectEvent *obj, const struct Sprite *sprite)
{
    float pixels = (float)(u16)sprite->data[6];

    if (obj->movementActionId >= MOVEMENT_ACTION_JUMP_SPECIAL_DOWN
     && obj->movementActionId <= MOVEMENT_ACTION_JUMP_SPECIAL_RIGHT)
        pixels *= 0.5f;
    if (pixels >= VOXEL_PIXELS_PER_TILE)
        pixels -= VOXEL_PIXELS_PER_TILE;
    return pixels < VOXEL_PIXELS_PER_TILE ? pixels / VOXEL_PIXELS_PER_TILE : 1.0f;
}

static float GetMovementProgress(const struct ObjectEvent *obj, const struct Sprite *sprite)
{
    int speed, timer, stepLen;
    float t;

    /* Idle: ShiftStillObjectEventCoords has made previous == current. */
    if (!obj->singleMovementActive && !obj->heldMovementActive)
        return 1.0f;
    if (IsJumpAction(obj->movementActionId))
        return IsJumping(obj, sprite) ? GetJumpProgress(obj, sprite) : 1.0f;

    speed = (int)(u16)sprite->data[4];
    timer = (int)(u16)sprite->data[5];
    if (speed < 0 || speed >= (int)ARRAY_COUNT(sStepFrames))
        return 1.0f;
    stepLen = sStepFrames[speed];
    if (stepLen <= 0)
        return 1.0f;

    t = (float)timer / (float)stepLen;
    if (t < 0.0f) t = 0.0f;
    if (t > 1.0f) t = 1.0f;
    return t;
}

static bool GetObjectWorldPos(const struct ObjectEvent *obj, const struct Sprite *sprite,
                              float *outX, float *outZ)
{
    float prevX = (float)(obj->previousCoords.x - MAP_OFFSET);
    float prevZ = (float)(obj->previousCoords.y - MAP_OFFSET);
    float curX = (float)(obj->currentCoords.x - MAP_OFFSET);
    float curZ = (float)(obj->currentCoords.y - MAP_OFFSET);
    float t = GetMovementProgress(obj, sprite);

    *outX = prevX + (curX - prevX) * t;
    *outZ = prevZ + (curZ - prevZ) * t;
    return true;
}

/*
 * How high a bridge's deck lifts an object standing at world (x, z) of its
 * tile: the Seaside Cycling Road (voxel_bridge.py) carries whoever is up at
 * the deck's elevation, and lets the ones on the path or the sea pass under.
 * Tiles; 0 off any deck.
 */
static float ObjectDeck(const struct ObjectEvent *obj, float worldX, float worldZ)
{
    float cx = worldX + 0.5f, cz = worldZ + 0.5f, lift;
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt((int)floorf(cx), (int)floorf(cz));

    if (VoxelBuildings_DeckAt(inst, cx, cz, obj->currentElevation, &lift))
        return lift;
    /* (a cave's plank bridge: whoever walks on it is at the platforms' elevation, 4; the floor's 3 and the water's 1 pass
     * under) */
    if (obj->currentElevation != 3 && obj->currentElevation != 1
     && VoxelRelief_CaveDeck(inst, (int)floorf(cx), (int)floorf(cz), &lift))
        return fmaxf(0.0f, VoxelRelief_Base(inst) + lift - VoxelRelief_LiftAt(cx, cz));
    /* (an Acro Bike's rail: on its bar, Route 119 and Safari Zone South) */
    if (VoxelMesh_RailTop(inst, (int)floorf(cx), (int)floorf(cz), &lift))
        return fmaxf(0.0f, VoxelRelief_Base(inst) + lift - VoxelRelief_LiftAt(cx, cz));
    return 0.0f;
}

float VoxelEntities_PlayerDeck(void)
{
    const struct ObjectEvent *obj = &gObjectEvents[gPlayerAvatar.objectEventId];
    float x = 0.0f, z = 0.0f;

    if (!obj->active || obj->spriteId >= MAX_SPRITES)
        return 0.0f;
    GetObjectWorldPos(obj, &gSprites[obj->spriteId], &x, &z);
    if (VoxelWorld_InstanceCount() > 0)
    {
        x += (float)VoxelWorld_Instance(0)->originX;
        z += (float)VoxelWorld_Instance(0)->originY;
    }
    return ObjectDeck(obj, x, z);
}

float VoxelEntities_PlayerGround(void)
{
    const struct ObjectEvent *obj = &gObjectEvents[gPlayerAvatar.objectEventId];
    float x = 0.0f, z = 0.0f;

    if (!obj->active || obj->spriteId >= MAX_SPRITES)
        VoxelWorld_GetPlayerWorldCoords(&x, &z);
    else
    {
        GetObjectWorldPos(obj, &gSprites[obj->spriteId], &x, &z);
        if (VoxelWorld_InstanceCount() > 0)
        {
            x += (float)VoxelWorld_Instance(0)->originX;
            z += (float)VoxelWorld_Instance(0)->originY;
        }
    }
    /* Where the player's card stands (EmitBillboard): on the cell it is in,
     * not on the one its drawing is shifted south over. */
    return VoxelRelief_LiftAt(x + 0.5f, z + 0.5f) + VoxelEntities_PlayerDeck();
}

void VoxelEntities_GetPlayerWorldPos(float *worldX, float *worldZ)
{
    const struct ObjectEvent *obj = &gObjectEvents[gPlayerAvatar.objectEventId];
    float x = 0.0f, z = 0.0f;

    if (!obj->active || obj->spriteId >= MAX_SPRITES)
    {
        /* That helper already resolves to world space on its own. */
        VoxelWorld_GetPlayerWorldCoords(worldX, worldZ);
        return;
    }
    GetObjectWorldPos(obj, &gSprites[obj->spriteId], &x, &z);

    if (VoxelWorld_InstanceCount() > 0)
    {
        const VoxelMapInstance *inst = VoxelWorld_Instance(0);

        x += (float)inst->originX;
        z += (float)inst->originY;
    }
    /* The camera follows the player where the relief puts it, and up on
     * a bridge's deck as far south as it is high (the 45-degree rule). */
    z += VoxelRelief_ShiftAt(x + 0.5f, z + 0.5f) + ObjectDeck(obj, x, z);
    if (worldX != NULL) *worldX = x;
    if (worldZ != NULL) *worldZ = z;
}

/* ── Slot decoding ──────────────────────────────────────────────────────── */

/*
 * Gathers the source tiles of a sprite into `dest`, in reading order, using
 * the same address arithmetic the 2D compositor uses for OBJ: 1D or 2D
 * character mapping per DISPCNT bit 6, two VRAM units per tile at 8bpp.
 */
static u32 GatherSource(const struct Sprite *sprite, int w, int h, bool color256, u8 *dest)
{
    const u8 *vram = VRAM_ + 0x10000;
    bool mapping1d = (REG_DISPCNT & DISPCNT_OBJ_1D_MAP) != 0;
    unsigned bytesPerTile = color256 ? 64u : 32u;
    u32 written = 0;

    for (int ty = 0; ty < h / 8; ++ty)
    {
        for (int tx = 0; tx < w / 8; ++tx)
        {
            unsigned tile = CtrVideo_ObjTile(sprite->oam.tileNum, (unsigned)tx, (unsigned)ty,
                                             (unsigned)w, color256, mapping1d);
            unsigned offset = tile * 32;

            /* OBJ character data is the last 32 KiB of the 96 KiB VRAM bank. */
            if (offset + bytesPerTile > OBJ_VRAM0_SIZE)
                offset = 0;
            memcpy(dest + written, vram + offset, bytesPerTile);
            written += bytesPerTile;
        }
    }
    return written;
}

/* The atlas texel of the 8x8 block (bx, by), a block of 64 in Morton order. */
static uint16_t *AtlasBlock(uint16_t *atlas, unsigned bx, unsigned by)
{
    return atlas + (by * (VOXEL_SPRITE_ATLAS_W / 8) + bx) * 64u;
}

/*
 * Writes the gathered tiles into the slot's 64x64 cell of the atlas. A
 * sprite's tiles are whole 8x8 blocks of the atlas, flipped or not, so each
 * goes to one block; the colours are graded once each into a table, not per
 * pixel out of the 64 KiB grading table (a cache miss a pixel on an ARM11).
 * The same texels as a pixel at a time through CtrVideo_Texel.
 */
#ifdef PORTABLE
/* Test aid WJPC_HICOLOR_DEBUG=1: how many 3D sprite pixels were drawn in a full colour their 16-colour sprite does
 * not have (Project Prism P5 check that nothing is dropped in 3D), printed every 120 decodes that drew any. */
static unsigned sHiColorDiffer;
#endif
/* Project Prism (2026-12-11: a Poke Maniac standing still stayed in his 16-colour stand-in colours on some visits): a
 * picture is decoded again only when it changes, so one first decoded on a frame before its full-colour tiles matched
 * (hicolor.c, the frame it came in) kept the 16-colour look for as long as it stood still. How many of its tiles show
 * full-colour pixels now is part of "changed". */
static u16 HiColorTiles(u16 tileNum, int w, int h, u8 paletteNum, const u8 *source, bool color256)
{
    u16 n = 0;
#ifdef PORTABLE
    if (!gHiColorActive || color256)
        return 0;
    for (int ty = 0; ty < h / 8; ++ty)
        for (int tx = 0; tx < w / 8; ++tx)
        {
            const u8 *tile = source + (unsigned)(ty * (w / 8) + tx) * 32;
            unsigned vtile = CtrVideo_ObjTile(tileNum, (unsigned)tx, (unsigned)ty, (unsigned)w, false,
                                              (REG_DISPCNT & DISPCNT_OBJ_1D_MAP) != 0);
            for (unsigned i = 0; i < 64; ++i)
            {
                unsigned colorIdx = (tile[i / 2] >> ((i & 1) * 4)) & 0xF;
                u16 c;
                if (colorIdx != 0)
                {
                    n += HiColor_ObjPixel(vtile, i % 8, i / 8, paletteNum, colorIdx, &c) ? 1 : 0;
                    break;
                }
            }
        }
#endif
    return n;
}

static void DecodeSlot(VoxelSpriteSlot *slot, unsigned index, uint16_t *atlas)
{
    static uint8_t morton[64];
    static bool mortonReady;
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned bytesPerTile = slot->color256 ? 64u : 32u, colours = slot->color256 ? 256u : 16u;
    int tilesX = slot->width / 8, tilesY = slot->height / 8;
    /* Clearing only what was drawn before, union the new extent, keeps a
     * walking sprite's per-frame cost at its own size rather than 64x64. */
    int clearW = slot->drawnWidth > slot->atlasWidth ? slot->drawnWidth : slot->atlasWidth;
    int clearH = slot->drawnHeight > slot->height ? slot->drawnHeight : slot->height;
    uint16_t graded[256];

    if (!mortonReady)
    {
        for (unsigned i = 0; i < 64; ++i)
            morton[i] = (uint8_t)CtrVideo_Texel(i & 7, i / 8, 8);
        mortonReady = true;
    }
    for (int by = 0; by < (clearH + 7) / 8; ++by)
        for (int bx = 0; bx < (clearW + 7) / 8; ++bx)
            memset(AtlasBlock(atlas, baseX / 8 + (unsigned)bx, baseY / 8 + (unsigned)by), 0,
                   64 * sizeof(uint16_t));
    slot->drawnWidth = slot->atlasWidth;
    slot->drawnHeight = slot->height;
    for (unsigned c = 1; c < colours; ++c)
        graded[c] = VoxelGrade_RGBA5551(slot->palette[c]);

    /* Wider than the cell (the S.S. Tidal): every second column, a texel at
     * a time. Rare, and re-decoded only when its picture changes. */
    if (slot->atlasWidth != slot->width)
    {
        for (int y = 0; y < slot->height; ++y)
        {
            unsigned sy = (unsigned)(slot->flipY ? slot->height - 1 - y : y);

            for (int x = 0; x < slot->atlasWidth; ++x)
            {
                unsigned sx = VoxelSlots_SourceColumn((unsigned)x, (unsigned)slot->atlasWidth,
                                                      (unsigned)slot->width, slot->flipX);
                unsigned colorIdx = VoxelSlots_TilePixel(slot->source, (unsigned)slot->width,
                                                         sx, sy, slot->color256);

                if (colorIdx != 0)
                    atlas[CtrVideo_Texel(baseX + (unsigned)x, baseY + (unsigned)y,
                                         VOXEL_SPRITE_ATLAS_W)] = graded[colorIdx];
            }
        }
        return;
    }

    for (int ty = 0; ty < tilesY; ++ty)
    {
        for (int tx = 0; tx < tilesX; ++tx)
        {
            const u8 *tile = slot->source + (unsigned)(ty * tilesX + tx) * bytesPerTile;
            unsigned ox = (unsigned)(slot->flipX ? tilesX - 1 - tx : tx);
            unsigned oy = (unsigned)(slot->flipY ? tilesY - 1 - ty : ty);
            uint16_t *block = AtlasBlock(atlas, baseX / 8 + ox, baseY / 8 + oy);
            unsigned flipX = slot->flipX ? 7u : 0u, flipY = slot->flipY ? 7u : 0u;

            for (unsigned py = 0; py < 8; ++py)
            {
                const uint8_t *row = morton + ((py ^ flipY) * 8);

                for (unsigned px = 0; px < 8; ++px)
                {
                    unsigned index8 = py * 8 + px;
                    unsigned colorIdx = slot->color256
                        ? tile[index8]
                        : ((tile[index8 / 2] >> ((px & 1) * 4)) & 0xF);

                    /* Colour index 0 is transparent; the alpha bit carries it. */
                    if (colorIdx != 0)
                        block[row[px ^ flipX]] = graded[colorIdx];
                }
            }
#ifdef PORTABLE
            /* ENG-SPRITES (Project Prism P5, Brennan 2026-12-02 "don't drop a color"): a tile listed as a
             * full-colour sprite tile is drawn with its full-colour pixels, as the 2D view does (hicolor.c). */
            if (gHiColorActive && !slot->color256)
            {
                unsigned vtile = CtrVideo_ObjTile(slot->tileNum, (unsigned)tx, (unsigned)ty, (unsigned)slot->width,
                                                  false, (REG_DISPCNT & DISPCNT_OBJ_1D_MAP) != 0);
                for (unsigned py = 0; py < 8; ++py)
                {
                    const uint8_t *row = morton + ((py ^ flipY) * 8);
                    for (unsigned px = 0; px < 8; ++px)
                    {
                        unsigned colorIdx = (tile[(py * 8 + px) / 2] >> ((px & 1) * 4)) & 0xF;
                        u16 c;
                        if (colorIdx != 0 && HiColor_ObjPixel(vtile, px, py, slot->paletteNum, colorIdx, &c))
                        {
                            block[row[px ^ flipX]] = VoxelGrade_RGBA5551(c);
                            if (c != slot->palette[colorIdx])
                                sHiColorDiffer++; /* (test aid count: a pixel the 16-colour sprite could not show) */
                        }
                    }
                }
            }
#endif
        }
    }
#ifdef PORTABLE
    {
        static int sDebug = -1;
        if (sDebug < 0)
            sDebug = getenv("WJPC_HICOLOR_DEBUG") != NULL;
        if (sDebug && sHiColorDiffer > 0)
        {
            fprintf(stderr, "voxel hicolor: %u pixels in a colour their 16-colour sprite does not have\n", sHiColorDiffer);
            sHiColorDiffer = 0;
        }
    }
#endif
}

/*
 * Empty rows under the feet of an object's standing pose: frame 0 of its
 * picture table, facing south. Not of the frame showing: the art moves the
 * whole body between frames, a walk's steps a row lower than the standing
 * pose and a run's standing pose a row higher than its strides, and that
 * row is the bob of the walk. Standing on the ground, the pose seen most
 * meets its shadow; every other frame keeps its offset from it, as on the
 * GBA (VisibleRows).
 */
/* Object event pictures are 4bpp, tiles in rows (1D mapping). Bottom up,
 * the first row with an opaque pixel is the feet. */
static int FootPadOf(const u8 *tiles, int width, int height)
{
    int tilesX = width / 8;

    for (int y = height - 1; y >= 0; --y)
    {
        for (int tx = 0; tx < tilesX; ++tx)
        {
            const u8 *row = tiles + (u32)((y / 8) * tilesX + tx) * TILE_SIZE_4BPP + (y % 8) * 4;

            if (row[0] | row[1] | row[2] | row[3])
                return height - 1 - y;
        }
    }
    return 0;
}

/*
 * The standing pose is read only if it is in memory already. Its picture is
 * an asset of its own, and resolving one that is not loaded reads it off the
 * card - on the render thread, in the middle of the frame: every object that
 * came into view with a picture the game had not shown yet cost 10-20 ms on
 * hardware. Until it is, the pad is measured once on the frame the object
 * first showed (in VRAM already, the slot's own copy): the standing pose,
 * nearly always, and at worst a row off for as long as it takes the game to
 * load the picture - it is looked for again every frame.
 */
static int StandingFootPad(const struct ObjectEventGraphicsInfo *info,
                           const VoxelSpriteSlot *slot, bool *exact)
{
    const struct SpriteFrameImage *frame = &info->images[0];
    int tilesX = info->width / 8, tilesY = info->height / 8;
    u32 size = Port_GetSpriteFrameSize(frame->data, frame->size);
    const u8 *tiles = Port_PeekSpriteFramePointer(frame->data, size, 0);

    *exact = tiles != NULL;
    if (tilesX <= 0 || tilesY <= 0)
        return 0;
    if (tiles == NULL)
    {
        if (slot->color256 || slot->width != info->width || slot->height != info->height
         || slot->sourceBytes < (u32)(tilesX * tilesY) * TILE_SIZE_4BPP)
            return 0;
        return FootPadOf(slot->source, info->width, info->height);
    }
    if (size < (u32)(tilesX * tilesY) * TILE_SIZE_4BPP)
        return 0;
    return FootPadOf(tiles, info->width, info->height);
}

/*
 * The feet of the frame showing (Brennan 2026-11-23 18:34: "the player's feet sink into the ground while running and
 * then pop back out when standing still. Keep the player's feet cleanly on top of the surface both in motion and
 * while stationary"). The art draws a walk's and a run's strides a row lower than the standing pose (Brendan/May
 * walking: pads 1,1,1,0,0,0,0,0,0; running 2,2,1,1,1,0,0,0,0) - the GBA's bob. With the card cut at the standing
 * pose's feet a stride's feet were cut off (sunk) and the run's own standing pose stood a row over the ground. Now
 * each frame's feet are the card's foot. Only a frame within a row of the standing pose: art drawn higher on purpose
 * (a hop in the drawing) keeps its lift. WJPC_FOOT_BOB=1: the standing pose's feet for every frame, as before.
 */
static int FrameFootPad(const VoxelSpriteSlot *slot, const struct ObjectEventGraphicsInfo *info, bool still)
{
    static int bob = -1, standOwn = -1;
    int pad;

    if (bob < 0)
    {
        const char *env = getenv("WJPC_FOOT_BOB");

        bob = env != NULL && env[0] == '1';
    }
    if (bob || slot->color256 || slot->flipY || info == NULL
     || slot->width != info->width || slot->height != info->height
     || slot->sourceBytes < (u32)((info->width / 8) * (info->height / 8)) * TILE_SIZE_4BPP)
        return slot->standFootPad;
    pad = FootPadOf(slot->source, info->width, info->height);
    /* Project QA Change 13 (Brennan, Change 12 BattleFrontier_BattleTowerMultiBattleRoom_00 box 0, "feet in floor"):
     * the Black-White people (Project Prism) are drawn with their feet lower facing left or right than facing down
     * (images[0], the standing pose measured) - more than a row lower, so a person standing still facing sideways
     * had their shoes cut off. Standing still, a frame's own feet are the card's foot however much lower they are
     * (a walk's strides still keep the row band: their bob). WJPC_FOOT_STAND_POSE_ONLY=1: as before. */
    if (standOwn < 0)
        standOwn = getenv("WJPC_FOOT_STAND_POSE_ONLY") == NULL;
    if (standOwn && still && pad < slot->standFootPad - 1)
        return pad;
    if (pad < slot->standFootPad - 1 || pad > slot->standFootPad + 1)
        return slot->standFootPad;
    return pad;
}

/*
 * The size of a sprite's picture: its OAM's, or an object's own where a table
 * of subsprites draws it bigger than that - the moving truck is a 32x32 OAM
 * shown as 48x48 (sOamTable_48x48, its tiles row-major six wide), and its OAM
 * alone gave the card the truck's top-left corner (#36). The S.S. Tidal
 * (96x40) and the submarine's shadow (88x32) are wider than a slot: up to
 * twice as wide, a picture is kept at every second column (DecodeSlot) and
 * its card at its full width. Their OAM alone was an 8x8 corner (#72).
 */
bool VoxelEntities_MachineSprite(const struct Sprite *sprite);

static void PictureSize(const struct Sprite *sprite, const struct ObjectEvent *obj, int *w, int *h)
{
    const struct ObjectEventGraphicsInfo *info;

    GetSpriteDimensions(sprite->oam.shape, sprite->oam.size, w, h);
    if (obj == NULL && sprite->subspriteTables != NULL && VoxelEntities_MachineSprite(sprite))
    {
        /* (a machine's screen: its pieces lie in rows, their tiles one after another as in one picture) */
        const struct SubspriteTable *table = &sprite->subspriteTables[sprite->subspriteTableNum];
        int x0 = 0, x1 = 0, y0 = 0, y1 = 0;

        for (unsigned i = 0; table->subsprites != NULL && i < table->subspriteCount; ++i)
        {
            const struct Subsprite *sub = &table->subsprites[i];
            int sw, sh;

            GetSpriteDimensions(sub->shape, sub->size, &sw, &sh);
            x0 = sub->x < x0 ? sub->x : x0, x1 = sub->x + sw > x1 ? sub->x + sw : x1;
            y0 = sub->y < y0 ? sub->y : y0, y1 = sub->y + sh > y1 ? sub->y + sh : y1;
        }
        if (x1 - x0 >= *w && y1 - y0 >= *h
         && VoxelSlots_Fits((unsigned)(x1 - x0), (unsigned)(y1 - y0), sprite->oam.bpp != 0, VOXEL_SPRITE_SLOT_DIM,
                            VOXEL_SPRITE_MAX_BYTES))
        {
            *w = x1 - x0;
            *h = y1 - y0;
        }
        return;
    }
    if (obj == NULL || sprite->subspriteTables == NULL)
        return;
    info = GetObjectEventGraphicsInfo(obj->graphicsId);
    if ((info->width > *w || info->height > *h)
     && VoxelSlots_Fits((unsigned)info->width, (unsigned)info->height, sprite->oam.bpp != 0,
                        VOXEL_SPRITE_SLOT_DIM, VOXEL_SPRITE_MAX_BYTES))
    {
        *w = info->width;
        *h = info->height;
    }
}

/*
 * Brings a slot up to date with its sprite (an object's, or NULL for a field
 * effect). Returns true if it was re-decoded, which only happens when
 * something the picture depends on actually changed.
 */
static bool RefreshSlot(unsigned index, const struct Sprite *sprite, const struct ObjectEvent *obj,
                        uint16_t *atlas)
{
    VoxelSpriteSlot *slot = &sSlots[index];
    /* Static, not automatic: this runs in the VBlank handler and 4.5 KiB of
     * stack frame there is not worth the convenience. */
    static u8 source[VOXEL_SPRITE_MAX_BYTES];
    static u16 palette[256];
    int w, h;
    bool color256 = sprite->oam.bpp != 0;
    bool flipX = sprite->oam.affineMode == ST_OAM_AFFINE_OFF
              && (sprite->oam.matrixNum & 0x08) != 0;
    bool flipY = sprite->oam.affineMode == ST_OAM_AFFINE_OFF
              && (sprite->oam.matrixNum & 0x10) != 0;
    u32 sourceBytes, paletteBytes;
    u8 extPalette = color256 ? 0xFF : GetSpriteExtPalette(sprite);
    bool changed;
    u16 hiMatched;

    PictureSize(sprite, obj, &w, &h);
    if (!VoxelSlots_Fits((unsigned)w, (unsigned)h, color256, VOXEL_SPRITE_SLOT_DIM,
                         VOXEL_SPRITE_MAX_BYTES))
        return false;

    sourceBytes = GatherSource(sprite, w, h, color256, source);
    paletteBytes = color256 ? 256 * 2 : 16 * 2;
    /* OBJ palettes are the second half of PLTT; 8bpp uses it as one bank.
     * One given an ext palette shows that, as the 2D compositor does. */
    if (extPalette != 0xFF)
        memcpy(palette, CtrVideo_ExtPalette(extPalette), paletteBytes);
    else
        memcpy(palette, PLTT + 0x200 + (color256 ? 0 : sprite->oam.paletteNum * 32), paletteBytes);

    hiMatched = HiColorTiles(sprite->oam.tileNum, w, h, sprite->oam.paletteNum, source, color256);
    changed = !slot->valid
           || slot->hiMatched != hiMatched
           || slot->width != w || slot->height != h
           || slot->color256 != color256
           || slot->flipX != flipX || slot->flipY != flipY
           || slot->tileNum != sprite->oam.tileNum
           || slot->paletteNum != sprite->oam.paletteNum
           || slot->extPalette != extPalette
           || slot->sourceBytes != sourceBytes
           || memcmp(slot->source, source, sourceBytes) != 0
           || memcmp(slot->palette, palette, paletteBytes) != 0;
    if (!changed)
        return false;

    slot->valid = true;
    slot->hiMatched = hiMatched;
    slot->width = w;
    slot->height = h;
    slot->atlasWidth = (int)VoxelSlots_AtlasWidth((unsigned)w, VOXEL_SPRITE_SLOT_DIM);
    slot->color256 = color256;
    slot->flipX = flipX;
    slot->flipY = flipY;
    slot->tileNum = sprite->oam.tileNum;
    slot->paletteNum = sprite->oam.paletteNum;
    slot->extPalette = extPalette;
    slot->shape = sprite->oam.shape;
    slot->size = sprite->oam.size;
    slot->sourceBytes = sourceBytes;
    slot->paletteBytes = paletteBytes;
    memcpy(slot->source, source, sourceBytes);
    memcpy(slot->palette, palette, paletteBytes);
    DecodeSlot(slot, index, atlas);
    return true;
}

/* ── Billboards ─────────────────────────────────────────────────────────── */

/*
 * Rows of the sprite the card shows: all but the standing pose's empty rows
 * under the feet, so the card ends at the feet and they are on the ground.
 * Cut off rather than sunk under the ground: a step's feet, a row lower, would
 * be hidden by the terrain there, and the player's x-ray pass (ctr_voxel.c)
 * draws exactly what terrain hides.
 */
static int VisibleRows(const VoxelSpriteSlot *slot)
{
    int pad = slot->footPad < slot->height ? slot->footPad : slot->height - 1;

    return slot->height - pad;
}

/*
 * How far a card standing on (cx, cz) must come towards the camera so the
 * relief behind it stays behind it. A point of the drawing north of the feet,
 * dv tiles up the card, lands at depth v + h: on a flight of stairs (h rising
 * one pixel per pixel) that is exactly the card's own plane, and anything
 * steeper stands in front of it, so the ground drew over the walker. The card
 * is then moved along the line of sight (as far up as forward), which leaves
 * it where it was on screen and only changes what hides what. Flat ground and
 * walls (a south face lands behind the feet) give nothing.
 */
#define VOXEL_CARD_CLEAR (1.0f / VOXEL_PIXELS_PER_TILE)

static float CardPush(float cx, float cz, float halfW, float height)
{
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt((int)floorf(cx), (int)floorf(cz));
    float feet, worst = -1.0f;
    int x0 = (int)floorf(cx - halfW), x1 = (int)floorf(cx + halfW);
    int y0 = (int)floorf(cz - height), y1 = (int)floorf(cz);
    bool relief = false;

    /* Project QA Change 13 (Brennan, Change 12 MagmaHideout_3F_2R_00 box 0, "cut off head"): a flat block raised
     * over the ground (the Magma Hideout's robots, drawn as relief 16 px up with no model) is no slope, so the card
     * leaning back from the grunt south of them ran into the block and its middle - the face - was hidden. A cell
     * standing over the feet counts as a slope does. WJPC_CARD_PUSH_SLOPES_ONLY=1: slopes only, as before. */
    static int sSlopesOnly = -1;
    if (sSlopesOnly < 0)
        sSlopesOnly = getenv("WJPC_CARD_PUSH_SLOPES_ONLY") != NULL;
    feet = inst != NULL ? VoxelRelief_LiftAt(cx, cz) : 0.0f;
    for (int y = y0; y <= y1 && !relief; ++y)
        for (int x = x0; x <= x1 && !relief; ++x)
        {
            const VoxelMapInstance *ci = VoxelWorld_GetInstanceAt(x, y);
            const int16_t *g = VoxelRelief_Cell(ci, x, y);

            relief = VoxelRelief_IsSlope(g)
                  || (!sSlopesOnly && g != NULL && g[0] / 16.0f > feet + VOXEL_CARD_CLEAR);
        }
    if (inst == NULL || !relief)
        return 0.0f;
    for (int i = -1; i <= 1; ++i)
    {
        float x = cx + i * halfW * 0.75f;

        for (float dv = VOXEL_CARD_CLEAR; dv <= height; dv += 2.0f * VOXEL_CARD_CLEAR)
        {
            float over = VoxelRelief_LiftAt(x, cz - dv) - feet - dv;

            if (over > worst)
                worst = over;
        }
    }
    return worst > -VOXEL_CARD_CLEAR ? worst + VOXEL_CARD_CLEAR : 0.0f;
}

/*
 * Furniture against a room's back wall is modelled from its drawing, and the
 * drawing comes forward of the wall: half a cell, to the middle of the cell
 * before it, where a walker's card stands - or further, a Pokemon Center's
 * PC two pixels past it. Card and model front then share a depth, or the
 * card is behind, and the model, drawn first, hid the walker in front of it.
 * The card comes along the line of sight to a pixel in front of the model's
 * face there, as on the GBA. Under either edge of the card, not only its
 * middle: walking along the furniture, half the card is over a model's cell
 * before its middle is, and beside a machine a sliver of it is.
 *
 * The bound is on the face, not on the push: a face up to half a tile past
 * the feet - at most the walker's own cell's south edge - is the furniture's,
 * and the card goes a pixel past it. Bounding the push instead left out a
 * face right on the edge, a chair's front with someone seated in it (a face
 * at 6.0 before feet at 5.5 needs 0.5625), and the seated walker sat inside
 * the chair, a pixel's push from the fallback (#81).
 */
#define VOXEL_MODEL_PUSH_MAX 0.5f      /* a face further than that is not furniture's front */
#define VOXEL_MODEL_PUSH_HEIGHT 0.25f  /* where on the card the face is looked for */

static float ModelPush(float cx, float cz, float halfW)
{
    int y = (int)floorf(cz);
    float left = cx - halfW + VOXEL_CARD_CLEAR, right = cx + halfW - VOXEL_CARD_CLEAR;
    int x0 = (int)floorf(left), x1 = (int)floorf(right);
    float push = 0.0f;

    for (int x = x0; x <= x1; ++x)
    {
        const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
        float front, need = 0.0f;

        if (inst == NULL)
            continue;
        /* A model's face in the cell, whether or not the cell is the
         * model's: the PC's foot is drawn on the floor the walker uses it
         * from, in a cell that is the counter's. */
        bool faced = VoxelBuildings_FrontAt(inst, x, y, left, right, VOXEL_MODEL_PUSH_HEIGHT, &front)
                  && VoxelSlots_ModelFacePush(front, cz, VOXEL_CARD_CLEAR, VOXEL_MODEL_PUSH_MAX, &need);

        if (!faced && VoxelBuildings_CellAt(inst, x, y, NULL, NULL))
            need = VOXEL_CARD_CLEAR;
        if (need > push)
            push = need;
    }
    return push;
}

/*
 * A card standing on the ground at (cx, cz), moved (offX, offZ) from there
 * and raised by `rise`: an object stands on the centre of its tile, feet on
 * the ground; a field effect that belongs to an object is drawn in that
 * object's place, moved from it as it is on the GBA screen.
 */
/* A sprite drawn on an OAM matrix (a visible wild Pokemon growing in,
 * wild_encounter.c) is that much smaller or larger; the matrix maps the
 * screen onto the picture, so its size is one over the matrix's. */
static float SpriteScale(const struct Sprite *sprite)
{
    s16 a;

    if (!(sprite->oam.affineMode & ST_OAM_AFFINE_ON_MASK))
        return 1.0f;
    a = (s16)gOamMatrices[sprite->oam.matrixNum & (OAM_MATRIX_COUNT - 1)].a;
    return a > 0 ? 256.0f / a : 1.0f;
}

/* How far the cards lie down this update (VoxelCamera.lay), 0 upright. */
static float sLay;
/* Where the camera's eye is this update (Project QA Change 14). */
static float sEye[3];

static void EmitBillboard(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index,
                          float cx, float cz, float offX, float offZ, float rise, float deck,
                          float rightX, float rightZ, float stretch, float shade, float scale)
{
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    float u0 = baseX / (float)VOXEL_SPRITE_ATLAS_W;
    float u1 = (baseX + slot->atlasWidth) / (float)VOXEL_SPRITE_ATLAS_W;
    int rows = VisibleRows(slot);
    /* Row 0 in memory is v=1, the convention the whole port uses. */
    float v0 = 1.0f - baseY / (float)VOXEL_SPRITE_ATLAS_H;
    float v1 = 1.0f - (baseY + rows) / (float)VOXEL_SPRITE_ATLAS_H;
    float halfW = slot->width / VOXEL_PIXELS_PER_TILE * 0.5f * scale;
    float height = rows / VOXEL_PIXELS_PER_TILE * stretch * scale;
    /* On relief the sprite stands where its cell was lifted to, and rides
     * the lattice between cells, so a flight of stairs is climbed. */
    float lift = VoxelRelief_LiftAt(cx, cz) + rise + deck;
    float shift = VoxelRelief_ShiftAt(cx, cz) + deck;
    /* Up on a deck nothing of the ground or of a model's front is before
     * it: the deck is under its feet. */
    float push = deck > 0.0f ? 0.0f : CardPush(cx, cz, halfW, height);
    float model = deck > 0.0f ? 0.0f : ModelPush(cx, cz, halfW);

    if (model > push)
        push = model;
    /* Towards the camera: the right vector turned a quarter, unit length. */
    float along = push > 0.0f ? push / sqrtf(rightX * rightX + rightZ * rightZ) : 0.0f;
    float px = cx + offX - rightZ * along, pz = cz + offZ + shift + rightX * along;

    float up = push;

    /* Project QA Change 14 (Brennan, Steven at the end of his cave's path: "he looks a little to far to the right still"): the
     * card came as far up as forward - the line of sight only for a camera 45 degrees above and straight in front. Two
     * tiles of it, between two cliffs beside the middle of the picture, put him 0.4 of a tile off to the side. It comes along
     * the line to the camera's own eye now, and as much smaller as it is nearer: on the screen it stands where it stood,
     * with the rock behind it. WJPC_CARD_PUSH_45=1: as before. */
    if (push > 0.0f && sLay < 1.0f)
    {
        static int s45 = -1;
        const float fx = cx + offX, fz = cz + offZ + shift, norm = along / push;
        const float dx = sEye[0] - fx, dy = sEye[1] - lift, dz = sEye[2] - fz;
        const float toward = (dx * -rightZ + dz * rightX) * norm;   /* (how far off the eye is, along the ground) */

        if (s45 < 0)
            s45 = getenv("WJPC_CARD_PUSH_45") != NULL;
        if (!s45 && dy > 0.0f && toward > 2.0f * push)
        {
            const float t = push / toward, k = 1.0f - sLay;

            px += (fx + dx * t - px) * k;
            pz += (fz + dz * t - pz) * k;
            up += (dy * t - up) * k;
            halfW *= 1.0f - t * k;
            height *= 1.0f - t * k;
        }
    }
    lift += up;
    float ax = px - rightX * halfW, az = pz - rightZ * halfW;
    float bx = px + rightX * halfW, bz = pz + rightZ * halfW;
    /* Tilting back (sLay) to face the swoop's end camera, square on: the
     * top of the card swings north by the camera's pitch off vertical. */
    float angle = sLay * (90.0f - VOXEL_SWOOP_PITCH) * (3.14159265358979323846f / 180.0f);
    /* That camera stretches its picture by 1/sin(pitch) to square the
     * ground and squashes the world's height to VOXEL_SWOOP_HEIGHT
     * (ctr_voxel.c): a card facing it comes out cos(pitch) x (height + 1)
     * of its size, so it is made the inverse of that, the 2D sprite, 1:1. */
    float pitchRad = VOXEL_SWOOP_PITCH * (3.14159265358979323846f / 180.0f);
    float squat = 1.0f + sLay * (1.0f / (cosf(pitchRad) * (VOXEL_SWOOP_HEIGHT + 1.0f)) - 1.0f);
    float topY = height * squat * cosf(angle), topZ = -height * squat * sinf(angle);

    VoxelBuilder_Quad(builder,
        &(VoxelVertex){ax, lift,        az,        u0, v1, shade},
        &(VoxelVertex){bx, lift,        bz,        u1, v1, shade},
        &(VoxelVertex){bx, lift + topY, bz + topZ, u1, v0, shade},
        &(VoxelVertex){ax, lift + topY, az + topZ, u0, v0, shade});
}

/*
 * POL-4 (Brennan 2026-11-16 20:33, after 16k-test: "the fake tree is still disappearing whenever walking away"): a
 * ninja's tree / rock disguise copies its object's sprite's `invisible` (UpdateDisguiseFieldEffect), which the game
 * sets for an object off the 2D field of view - while this view draws the object itself (by obj->invisible only,
 * VoxelEntities_Emit) twice as far: the boy stood there without his tree. A disguise is hidden here only when its
 * object is.
 */
void UpdateDisguiseFieldEffect(struct Sprite *sprite); /* field_effect_helpers.c */

static bool DisguiseShown(const struct Sprite *sprite)
{
    u8 objectEventId;

    if (sprite->callback != UpdateDisguiseFieldEffect)
        return false;
    if (TryGetObjectEventIdByLocalIdAndMap((u8)sprite->data[2], (u8)sprite->data[3], (u8)sprite->data[4], &objectEventId))
        return false;
    return !gObjectEvents[objectEventId].invisible;
}

/*
 * POL-48 (Brennan 2026-11-19, audit batch 3: Routes 119 and 120's Ninja Boys hiding as a tree stood as a bright green
 * panel - the disguise's grass background, upright with its card - "Look like the 3D trees"): while a tree disguise
 * is still (state 0, not shaking off), neither it nor the boy under it is a card; its cell is noted and voxel_gl.c
 * draws the 3D small tree there (VoxelTree_EmitDisguise). The reveal's animation and the boy after it are the cards
 * as before. WJPC_DISGUISE_CARD=1: the card as before.
 */
#define VOXEL_DISGUISE_MAX 16
static int sDisguiseTrees[VOXEL_DISGUISE_MAX][2];
static unsigned sDisguiseCount;

static bool DisguiseAsTree(void)
{
    static int sOn = -1;

    if (sOn < 0)
        sOn = getenv("WJPC_DISGUISE_CARD") == NULL;
    return sOn != 0;
}

/* Brennan 2026-11-26 (the reveal watched with battles on: for about half a second the 3D tree turned into the 2D
 * game's flat green cloth before it flipped off; asked, he picked "Keep 3D tree, then pop": "The 3D tree stays until
 * the cloth flies off, then the boy appears. No flat green box."): the tree stands through the reveal's animation too
 * (the disguise's state 1 and 2, UpdateDisguiseFieldEffect) - the cloth's card and the boy are not drawn - and when the
 * cloth's animation has ended (its sReadyToEnd, data[7]) the tree is gone and the boy stands there. The "!" over him
 * is drawn as before. WJPC_DISGUISE_REVEAL_CARD=1: the reveal as the cloth's card, as before. */
static bool RevealAsTree(void)
{
    static int sOn = -1;

    if (sOn < 0)
        sOn = getenv("WJPC_DISGUISE_REVEAL_CARD") == NULL;
    return sOn != 0;
}

/* The disguise's state (data[0]) in which it stands as the 3D tree: still, or (RevealAsTree) shaking off until its
 * animation has ended. */
static bool DisguiseStateIsTree(const struct Sprite *d)
{
    if (d->data[0] == 0)
        return true;
    return RevealAsTree() && (d->data[0] == 1 || d->data[0] == 2) && d->data[7] == 0;
}

/* The tree disguise sprite of this object, still (not shaking off) - or shaking off, RevealAsTree - or NULL. */
static const struct Sprite *StillTreeDisguise(const struct ObjectEvent *obj)
{
    const struct Sprite *d;

    if (!DisguiseAsTree() || obj->movementType != MOVEMENT_TYPE_TREE_DISGUISE || obj->directionSequenceIndex != 1
     || obj->fieldEffectSpriteId >= MAX_SPRITES)
        return NULL;
    d = &gSprites[obj->fieldEffectSpriteId];
    if (!d->inUse || d->callback != UpdateDisguiseFieldEffect || d->data[1] != FLDEFF_TREE_DISGUISE
     || !DisguiseStateIsTree(d))
        return NULL;
    return d;
}

/* Project QA Change 13 (Brennan, Change 12 q5 pick A: Route 120's hidden rock - the Ninja Boy in his rock disguise,
 * (10,72), and Route 119's (19,49) - "a mossy grey boulder"): while a mountain disguise is still, or shaking off as the
 * tree's does (RevealAsTree), it stands as a 3D boulder - a mound of the mossy boulder's own drawing (Fallarbor's 0x223
 * card, voxel_tree.c VoxelTree_EmitDisguiseRock) - neither the cloth's card nor the boy drawn. WJPC_ROCK_DISGUISE_CARD=1:
 * the card as before. */
static bool DisguiseAsRock(void)
{
    static int sOn = -1;

    if (sOn < 0)
        sOn = getenv("WJPC_ROCK_DISGUISE_CARD") == NULL;
    return sOn != 0;
}

/* Brennan 2026-12-18 (Change 13 review, Route 119's Ninja Boy shown as that boulder: "no it needs to be a ninja boy hidden
 * behind the panel dont remove it"; what he had marked before was "ninja is going through the fake panel"): his painted
 * rock panel stands there again and the boy is behind it - not drawn until it has flown off, so no part of him shows
 * through it. Route 120's stays the mossy boulder he picked (Change 12 q5 A). WJPC_ROCK_DISGUISE_BOULDER=1: all of them. */
static bool DisguiseIsBoulder(u8 mapNum, u8 mapGroup)
{
    return DisguiseAsRock() && ((mapGroup == MAP_GROUP(MAP_ROUTE120) && mapNum == MAP_NUM(MAP_ROUTE120))
                             || getenv("WJPC_ROCK_DISGUISE_BOULDER") != NULL);
}

static const struct Sprite *StillRockDisguise(const struct ObjectEvent *obj)
{
    const struct Sprite *d;

    if (!DisguiseAsRock() || obj->movementType != MOVEMENT_TYPE_MOUNTAIN_DISGUISE || obj->directionSequenceIndex != 1
     || obj->fieldEffectSpriteId >= MAX_SPRITES)
        return NULL;
    d = &gSprites[obj->fieldEffectSpriteId];
    if (!d->inUse || d->callback != UpdateDisguiseFieldEffect || d->data[1] != FLDEFF_MOUNTAIN_DISGUISE
     || !DisguiseStateIsTree(d))
        return NULL;
    return d;
}

static void NoteDisguiseTree(float worldX, float worldZ)
{
    if (sDisguiseCount < VOXEL_DISGUISE_MAX)
    {
        sDisguiseTrees[sDisguiseCount][0] = (int)floorf(worldX);
        sDisguiseTrees[sDisguiseCount][1] = (int)floorf(worldZ);
        sDisguiseCount++;
    }
}

unsigned VoxelEntities_DisguiseTrees(const int (**cells)[2])
{
    *cells = sDisguiseTrees;
    return sDisguiseCount;
}

static int sDisguiseRocks[VOXEL_DISGUISE_MAX][2];
static unsigned sDisguiseRockCount;

static void NoteDisguiseRock(float worldX, float worldZ)
{
    if (sDisguiseRockCount < VOXEL_DISGUISE_MAX)
    {
        sDisguiseRocks[sDisguiseRockCount][0] = (int)floorf(worldX);
        sDisguiseRocks[sDisguiseRockCount][1] = (int)floorf(worldZ);
        sDisguiseRockCount++;
    }
}

unsigned VoxelEntities_DisguiseRocks(const int (**cells)[2])
{
    *cells = sDisguiseRocks;
    return sDisguiseRockCount;
}

/*
 * POL-17 (Brennan 2026-11-16 19:12: "the seeds sitting back behind off of the dirt, the seeds should be remaining in
 * the middle of the dirt as if they were planted"): a card stands on its cell's centre with its feet (the standing
 * pose's lowest row) there - right for people, half a tile north of where the GBA draws them. A berry plant's soil
 * is drawn across its cell and the one south of it (Route 111: 14b-14d over 113-115), and the GBA puts the plant's
 * frame's foot on the cell's south edge, the plant's base (rows 26-30 of 32) in the soil's middle. So a berry
 * plant stands on its cell's south edge with its whole frame (no foot pad: its picture table is the berry's own,
 * not its graphics info's, so the pad measured there was another picture's). WJPC_BERRY_CENTRE=1: as before.
 */
#define VOXEL_BERRY_STAND 0.999f   /* its cell's south edge, a hair inside it */

static bool BerryPlant(u16 graphicsId)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_BERRY_CENTRE") != NULL;
    return !sOff && (graphicsId == OBJ_EVENT_GFX_BERRY_TREE || graphicsId == OBJ_EVENT_GFX_BERRY_TREE_EARLY_STAGES
                     || graphicsId == OBJ_EVENT_GFX_BERRY_TREE_LATE_STAGES);
}

/*
 * POL-22 (Brennan 2026-11-16 19:12: "mauville to route 111, the breakable rocks at the passageway to go north is
 * still a 2D object it needs to be 3D"): a rock (Rock Smash's, Strength's boulder) is a mound, not a card. The
 * mound is built so that, seen at 45 degrees, every texel lands where the card put it - Emerald 3DS's rule, "the
 * drawing is the truth": a point (z, y) of the mound shows the card's row whose screen key z - y it shares.
 * Column by column (a pixel wide), the rows from the column's lowest opaque pixel up to its highest are laid on a
 * quarter round: up the front, over the top and back; the back drops at 45 degrees (seen edge on). The crown is
 * under 0.63 of the column's rows, so the front never leans out (the round's slope stays under the drawing's).
 * Shading by the faces' facing, a little darker to the sides. WJPC_FLAT_ROCKS=1: the old card.
 */
static bool MoundObject(u16 graphicsId)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_FLAT_ROCKS") != NULL;
    if (sOff)
        return false;
    /* Brennan 2026-11-20 19:31: overworld item Poke Balls "as a proper 3D voxel/spherical Poke Ball model sitting
     * cleanly on the ground" - the same mound of the ball's own drawing as the rocks (a dome, its crown under the
     * drawing's). WJPC_FLAT_ITEM_BALLS=1: the card. */
    static int sFlatBalls = -1;
    if (sFlatBalls < 0)
        sFlatBalls = getenv("WJPC_FLAT_ITEM_BALLS") != NULL;
    if (!sFlatBalls && graphicsId == OBJ_EVENT_GFX_ITEM_BALL)
        return true;
    return graphicsId == OBJ_EVENT_GFX_BREAKABLE_ROCK || graphicsId == OBJ_EVENT_GFX_PUSHABLE_BOULDER
        || graphicsId == OBJ_EVENT_GFX_BREAKABLE_ROCK_FRLG || graphicsId == OBJ_EVENT_GFX_PUSHABLE_BOULDER_FRLG;
}

/* Q11: where in its cell a seed's mound stands, north to south (WJPC_BERRY_SEED_Z overrides, for tests;
 * WJPC_BERRY_SEED_EDGE=1: the south edge, as before) */
static float BerrySeedZ(void)
{
    static float sZ = -1.0f;

    if (sZ < 0.0f)
    {
        const char *z = getenv("WJPC_BERRY_SEED_Z");
        sZ = getenv("WJPC_BERRY_SEED_EDGE") != NULL ? VOXEL_BERRY_STAND : z != NULL ? (float)atof(z) : 0.75f;
    }
    return sZ;
}

static bool SeedMound(const struct ObjectEvent *obj)
{
    static int sOff = -1;
    u8 stage;

    if (sOff < 0)
        sOff = getenv("WJPC_BERRY_SEED_CARD") != NULL;
    if (sOff || !BerryPlant(obj->graphicsId))
        return false;
    stage = GetStageByBerryTreeId(obj->trainerRange_berryTreeId);
    return stage == BERRY_STAGE_PLANTED || stage == BERRY_STAGE_SPROUTED;
}

#define VOXEL_MOUND_CROWN 0.5f   /* the crown's height, of the column's rows */

static void EmitMound(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index,
                      float cx, float cz, float rise, float rightX, float rightZ, float shade)
{
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    const float p = 1.0f / VOXEL_PIXELS_PER_TILE;
    int rows = VisibleRows(slot), w = slot->width;
    float halfW = w * p * 0.5f;
    float lift = VoxelRelief_LiftAt(cx, cz) + rise;
    float front = cz + VoxelRelief_ShiftAt(cx, cz);
    /* the sun's side: up and towards the camera */
    const float ly = 0.8f, lz = 0.6f;

    if (slot->atlasWidth != slot->width || slot->color256)
        return;
    /* a model's scale, not the cards' (narrowed for the camera's pitch): one pixel a pixel, as the rocks round it */
    {
        float len = sqrtf(rightX * rightX + rightZ * rightZ);

        if (len > 0.0f)
        {
            rightX /= len;
            rightZ /= len;
        }
    }
    for (int x = 0; x < w; ++x)
    {
        unsigned sx = (unsigned)(slot->flipX ? w - 1 - x : x);
        int top = -1, bot = -1;

        for (int y = 0; y < rows; ++y)
        {
            unsigned sy = (unsigned)(slot->flipY ? slot->height - 1 - y : y);

            if (VoxelSlots_TilePixel(slot->source, (unsigned)w, sx, sy, false) != 0)
            {
                if (top < 0)
                    top = y;
                bot = y;
            }
        }
        if (top < 0)
            continue;

        int n = bot + 1 - top;
        float crown = VOXEL_MOUND_CROWN * (float)n;
        float u0 = (baseX + (unsigned)x) / (float)VOXEL_SPRITE_ATLAS_W;
        float u1 = (baseX + (unsigned)x + 1) / (float)VOXEL_SPRITE_ATLAS_W;
        float a = x * p - halfW, b = a + p;
        float ax = cx + rightX * a, az = rightZ * a, bx = cx + rightX * b, bz = rightZ * b;
        float side = (x + 0.5f) / (float)w * 2.0f - 1.0f;
        float edge = 1.0f - 0.18f * side * side;
        float py = 0.0f, pz = front - (rows - (bot + 1)) * p, pv;

        pv = 1.0f - (baseY + (unsigned)(bot + 1)) / (float)VOXEL_SPRITE_ATLAS_H;
        for (int e = 1; e <= n; ++e)
        {
            int r = bot + 1 - e;  /* the row boundary this step reaches */
            float y = crown * sinf((float)e / (float)n * 1.5707963f) * p;
            float z = front - (rows - r) * p + y;
            float v = 1.0f - (baseY + (unsigned)r) / (float)VOXEL_SPRITE_ATLAS_H;
            float dz = z - pz, dy = y - py, len = sqrtf(dz * dz + dy * dy);
            float lit = len > 0.0f ? (-dz * ly + dy * lz) / len : 1.0f;
            float s = shade * edge * (0.72f + 0.28f * (lit > 0.0f ? lit : 0.0f));

            VoxelBuilder_Quad(builder,
                &(VoxelVertex){ax, lift + py, pz + az, u0, pv, s},
                &(VoxelVertex){bx, lift + py, pz + bz, u1, pv, s},
                &(VoxelVertex){bx, lift + y,  z + bz,  u1, v,  s},
                &(VoxelVertex){ax, lift + y,  z + az,  u0, v,  s});
            py = y;
            pz = z;
            pv = v;
        }
        /* the back, down at 45 degrees to the ground, in the colour under the top's outline (the camera's 40
         * degrees sees a sliver of it; in the outline's dark it was a black cap) */
        {
            int under = top + 1 <= bot ? top + 1 : top;
            float v = 1.0f - (baseY + (unsigned)under + 0.5f) / (float)VOXEL_SPRITE_ATLAS_H;
            float s = shade * edge * 0.72f;

            VoxelBuilder_Quad(builder,
                &(VoxelVertex){ax, lift + py,  pz + az,      u0, v, s},
                &(VoxelVertex){bx, lift + py,  pz + bz,      u1, v, s},
                &(VoxelVertex){bx, lift,       pz - py + bz, u1, v, s},
                &(VoxelVertex){ax, lift,       pz - py + az, u0, v, s});
        }
    }
}

/*
 * Brennan 2026-11-24 10:50: "Stairs, ladders, pokeballs in caves should be 3D". The item ball's mound (POL-22's
 * rule, 2026-11-20) is a dome half its drawing's height: from the game's camera it still read as a flat drawing. Now
 * a sphere, as wide as the drawn ball, resting on the ground where the drawing's ball touched it. Each point of it
 * shows the drawing's pixel at the same place across (its right/left) and the same 45-degree screen key (its
 * toward-the-camera minus its up, z - y): the red top, the band, the button and the white underside fall where the
 * drawing has them. Lit by its facing, as the mounds. WJPC_ITEM_BALL_MOUND=1: the mound, as before.
 */
static bool BallObject(u16 graphicsId)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_ITEM_BALL_MOUND") != NULL || getenv("WJPC_FLAT_ITEM_BALLS") != NULL;
    return !sOff && graphicsId == OBJ_EVENT_GFX_ITEM_BALL;
}

#define VOXEL_BALL_LON 20
#define VOXEL_BALL_LAT 12

/* the drawn ball's box in its picture: x0..x1, y0..y1 (its last column and row); false for no picture */
static bool BallBox(const VoxelSpriteSlot *slot, int rows, int box[4])
{
    int w = slot->width;
    int x0 = w, x1 = -1, y0 = rows, y1 = -1;

    if (slot->atlasWidth != slot->width || slot->color256)
        return false;
    for (int y = 0; y < rows; ++y)
        for (int x = 0; x < w; ++x)
        {
            unsigned sx = (unsigned)(slot->flipX ? w - 1 - x : x), sy = (unsigned)(slot->flipY ? slot->height - 1 - y : y);

            if (VoxelSlots_TilePixel(slot->source, (unsigned)w, sx, sy, false) != 0)
            {
                x0 = x < x0 ? x : x0, x1 = x > x1 ? x : x1;
                y0 = y < y0 ? y : y0, y1 = y > y1 ? y : y1;
            }
        }
    box[0] = x0, box[1] = x1, box[2] = y0, box[3] = y1;
    return x1 >= 0;
}

/* the ball: its middle at (ccx, ccy, ccz), radius r, the drawing (box, BallBox) on it */
static void EmitSphere(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index, const int box[4],
                       float ccx, float ccy, float ccz, float r, float rightX, float rightZ, float shade)
{
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    const int w = slot->width, x0 = box[0], x1 = box[1], y0 = box[2], y1 = box[3];
    const float dw = (float)(x1 + 1 - x0), dh = (float)(y1 + 1 - y0);
    const float tx = -rightZ, tz = rightX; /* towards the camera */
    VoxelVertex vtx[VOXEL_BALL_LAT + 1][VOXEL_BALL_LON + 1];

    for (int a = 0; a <= VOXEL_BALL_LAT; ++a)
    {
        float lat = -1.5707963f + 3.1415927f * (float)a / VOXEL_BALL_LAT;
        float cl = cosf(lat), sl = sinf(lat);

        for (int b = 0; b <= VOXEL_BALL_LON; ++b)
        {
            float lon = 6.2831853f * (float)b / VOXEL_BALL_LON;
            float nr = cl * sinf(lon), nt = cl * cosf(lon), nu = sl;   /* right, towards the camera, up */
            float nx = rightX * nr + tx * nt, nz = rightZ * nr + tz * nt;
            float key = (nt - nu) * 0.70710678f;                       /* -1 (top) .. 1 (bottom-front) */
            float px = (float)x0 + (nr * 0.5f + 0.5f) * dw;
            float py = (float)y0 + (key * 0.5f + 0.5f) * dh;
            float lit = 0.8f * nu + 0.6f * nt;
            float sx, sy;

            px = px < (float)x0 + 0.5f ? (float)x0 + 0.5f : px > (float)x1 + 0.5f ? (float)x1 + 0.5f : px;
            py = py < (float)y0 + 0.5f ? (float)y0 + 0.5f : py > (float)y1 + 0.5f ? (float)y1 + 0.5f : py;
            sx = slot->flipX ? (float)w - px : px;
            sy = slot->flipY ? (float)slot->height - py : py;
            vtx[a][b] = (VoxelVertex){ ccx + nx * r, ccy + nu * r, ccz + nz * r,
                                       (baseX + sx) / (float)VOXEL_SPRITE_ATLAS_W,
                                       1.0f - (baseY + sy) / (float)VOXEL_SPRITE_ATLAS_H,
                                       shade * (0.72f + 0.28f * (lit > 0.0f ? lit : 0.0f)) };
        }
    }
    for (int a = 0; a < VOXEL_BALL_LAT; ++a)
        for (int b = 0; b < VOXEL_BALL_LON; ++b)
            VoxelBuilder_Quad(builder, &vtx[a][b], &vtx[a][b + 1], &vtx[a + 1][b + 1], &vtx[a + 1][b]);
}

static bool EmitBall(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index,
                     float cx, float cz, float rise, float rightX, float rightZ, float shade)
{
    const float p = 1.0f / VOXEL_PIXELS_PER_TILE;
    int rows = VisibleRows(slot), w = slot->width, box[4], x0, x1, y1;
    float lift = VoxelRelief_LiftAt(cx, cz) + rise;
    float front = cz + VoxelRelief_ShiftAt(cx, cz);
    float len, r, ccx, ccy, ccz;

    if (!BallBox(slot, rows, box))
        return false;
    x0 = box[0], x1 = box[1], y1 = box[3];
    len = sqrtf(rightX * rightX + rightZ * rightZ);
    if (len <= 0.0f)
        return false;
    rightX /= len, rightZ /= len;
    r = (float)(x1 + 1 - x0) * p * 0.5f;
    /* across: the drawn ball's middle; down: its lowest screen key (the drawing's bottom row, on the ground) is the
     * sphere's, sqrt(2) r ahead of the centre's key - the centre a little behind where the drawing touched */
    {
        float mid = ((float)(x0 + x1 + 1) * 0.5f - (float)w * 0.5f) * p;
        float touch = front - (float)(rows - (y1 + 1)) * p;

        ccx = cx + rightX * mid;
        ccz = rightZ * mid + touch - (1.41421356f - 1.0f) * r;
        ccy = lift + r;
    }
    EmitSphere(builder, slot, index, box, ccx, ccy, ccz, r, rightX, rightZ, shade);
    return true;
}

/*
 * Project QA Change 14 (Brennan: "make sure pokeballs are placed correctly and not too forward or behind"): the balls
 * a Pokemon Center's machine heals, and its screen (the Hall of Fame's too). The game puts them by hand on the 240x160
 * picture around the player, so they were drawn over the 3D world where the camera saw that spot - or, without the
 * wide view, not at all. In the world now: what the drawing shows at that spot is looked up in the models
 * (VoxelBuildings_PickDrawn); a ball is a ball lying on the machine's tray there, the six as far apart as they are
 * wide (drawn, their rows overlap), the screen lies on the wall's face. WJPC_MACHINE_SPRITES_2D=1: as before.
 */
bool8 FieldEffect_IsMachineSprite(const struct Sprite *sprite);                               /* field_effect.c */
bool8 FieldEffect_IsMachineBall(const struct Sprite *sprite, s16 *midX, s16 *midY);

bool VoxelEntities_MachineSprite(const struct Sprite *sprite)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_MACHINE_SPRITES_2D") != NULL;
    return !sOff && !sprite->coordOffsetEnabled && FieldEffect_IsMachineSprite(sprite);
}

#define VOXEL_TRAY_BALL 2.3f    /* radius, px: three rows of them on the tray's 16 px */
#define VOXEL_TRAY_ROW 4.7f     /* from row to row, px */
#define VOXEL_TRAY_SINK 0.6f    /* how far they lie in the tray, px */
#define VOXEL_TRAY_FRONT 2.2f   /* and nearer than drawn, px: a ball stands up in front of what is behind it */

/* (playerX, playerZ): the player's tile, world; on the picture it is at 112,72 */
static void EmitMachineSprite(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index,
                              const struct Sprite *sprite, float playerX, float playerZ,
                              float rightX, float rightZ, float shade)
{
    const float p = 1.0f / VOXEL_PIXELS_PER_TILE;
    const float sx = (float)(sprite->x + sprite->x2), sy = (float)(sprite->y + sprite->y2);
    s16 midX, midY;
    float h = 0.0f, x, row;
    bool upright = false;

    if (VoxelWorld_InstanceCount() == 0)
        return;
    if (FieldEffect_IsMachineBall(sprite, &midX, &midY))
    {
        const float len = sqrtf(rightX * rightX + rightZ * rightZ);
        int box[4];

        x = playerX + ((float)midX - 112.0f) * p;
        row = playerZ + ((float)midY - 72.0f) * p;
        if (len <= 0.0f || !BallBox(slot, slot->height, box))
            return;
        if (!VoxelBuildings_PickDrawn(VoxelWorld_Instance(0), x, row, &h, &upright))
            h = 0.0f;
        {
            const float down = (sy - (float)midY) * (VOXEL_TRAY_ROW / 4.0f), out = VOXEL_TRAY_BALL - VOXEL_TRAY_SINK;

            /* (the Hall of Fame's machine stands up like a board: they are on its face, one over another) */
            EmitSphere(builder, slot, index, box, x + (sx - (float)midX) * p, h + (upright ? -down : out) * p,
                       row + h + (upright ? out : down + VOXEL_TRAY_FRONT) * p, VOXEL_TRAY_BALL * p,
                       rightX / len, rightZ / len, shade);
        }
        return;
    }
    x = playerX + (sx - 112.0f) * p;
    row = playerZ + (sy - 72.0f) * p;
    if (!VoxelBuildings_PickDrawn(VoxelWorld_Instance(0), x, row, &h, &upright))
        h = 0.0f, upright = false;
    {
        /* flat on what it is drawn on: a wall's face, or the top of a thing */
        const float u0 = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM / (float)VOXEL_SPRITE_ATLAS_W;
        const float u1 = u0 + slot->atlasWidth / (float)VOXEL_SPRITE_ATLAS_W;
        const float v0 = 1.0f - (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM / (float)VOXEL_SPRITE_ATLAS_H;
        const float v1 = v0 - slot->height / (float)VOXEL_SPRITE_ATLAS_H;
        const float halfW = slot->width * p * 0.5f, halfH = slot->height * p * 0.5f, off = 0.02f;
        const float z = row + h;
        const float yTop = upright ? h + halfH : h + off, yFoot = upright ? h - halfH : h + off;
        const float zTop = upright ? z + off : z - halfH, zFoot = upright ? z + off : z + halfH;

        VoxelBuilder_Quad(builder,
            &(VoxelVertex){x - halfW, yFoot, zFoot, u0, v1, shade},
            &(VoxelVertex){x + halfW, yFoot, zFoot, u1, v1, shade},
            &(VoxelVertex){x + halfW, yTop,  zTop,  u1, v0, shade},
            &(VoxelVertex){x - halfW, yTop,  zTop,  u0, v0, shade});
    }
}

/*
 * Brennan 2026-11-24 14:55 (Fortree Gym: "the moving gates need to be 3D"): a rotating gate's picture (seen from
 * above: a hub and its bars) lay as a card, and unturned - the 3D view drew its picture as stored, not through the
 * OAM matrix that turns it. Now a gate in the round, from the game's own data (rotating_gate.c RotatingGate_3DInfo):
 * a post 14 px tall on its pivot, and each arm a barrier 4 px thick and 12 tall reaching one or two cells, turned as
 * the game turns it, mid-turn too. Each face shows the gate's own picture: the hub's, and the bar's pixels along
 * the arm drawn north of the hub. WJPC_ROTATING_GATE_CARD=1: the card, as before.
 */
static bool GateSprite(const struct Sprite *sprite, s16 *x, s16 *y, u8 *arms, float *degrees)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_ROTATING_GATE_CARD") != NULL;
    s16 c, sn;

    if (sOff || !RotatingGate_3DInfo(sprite, x, y, arms, &c, &sn))
        return false;
    *degrees = atan2f((float)sn, (float)c) * (180.0f / 3.14159265f);
    return true;
}

typedef struct
{
    float baseX, baseY, cx, cy;   /* the picture's slot, its hub's pixel */
} GatePicture;

static VoxelVertex GateVertex(const GatePicture *g, float x, float y, float z, float px, float py, float shade)
{
    return (VoxelVertex){ x, y, z, (g->baseX + px) / (float)VOXEL_SPRITE_ATLAS_W,
                          1.0f - (g->baseY + py) / (float)VOXEL_SPRITE_ATLAS_H, shade };
}

/* a box on the ground from radius r0 to r1 along (dx, dz), w either side of it, h tall; its faces from the picture's
 * column pu (across: pu - pw .. pu + pw) at rows py0 (at r0) .. py1 (at r1) */
static void EmitGateBar(VoxelBuilder *b, const GatePicture *g, float ox, float oy, float oz, float dx, float dz,
                        float r0, float r1, float w, float h, float pu, float pw, float py0, float py1, float shade)
{
    float px = -dz, pz = dx;   /* across: to the right of the bar's way */
    float c[4][2] = { { ox + dx * r0 - px * w, oz + dz * r0 - pz * w }, { ox + dx * r1 - px * w, oz + dz * r1 - pz * w },
                      { ox + dx * r1 + px * w, oz + dz * r1 + pz * w }, { ox + dx * r0 + px * w, oz + dz * r0 + pz * w } };
    float cu[4] = { pu - pw, pu - pw, pu + pw, pu + pw }, cv[4] = { py0, py1, py1, py0 };
    VoxelVertex q[4];

    /* the top: wound clockwise seen from above when (dx, dz) runs north (0, -1) */
    for (int k = 0; k < 4; ++k)
        q[k] = GateVertex(g, c[k][0], oy + h, c[k][1], cu[k], cv[k], shade);
    VoxelBuilder_Quad(b, &q[0], &q[1], &q[2], &q[3]);
    /* the four sides, darker by how far each faces from the light (from the south and above) */
    for (int k = 0; k < 4; ++k)
    {
        int j = (k + 1) % 4;
        float ex = c[j][0] - c[k][0], ez = c[j][1] - c[k][1], len = sqrtf(ex * ex + ez * ez);
        float nz = len > 0.0f ? ex / len : 0.0f;   /* the outward normal's z (clockwise winding: (ez, -ex)/len...) */
        float sh = shade * (0.74f + 0.14f * (nz < 0.0f ? -nz : 0.0f));

        q[0] = GateVertex(g, c[k][0], oy + h, c[k][1], cu[k], cv[k], sh);
        q[1] = GateVertex(g, c[j][0], oy + h, c[j][1], cu[j], cv[j], sh);
        q[2] = GateVertex(g, c[j][0], oy, c[j][1], cu[j], cv[j], sh);
        q[3] = GateVertex(g, c[k][0], oy, c[k][1], cu[k], cv[k], sh);
        VoxelBuilder_Quad(b, &q[1], &q[0], &q[3], &q[2]);
    }
}

static void EmitGate(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index, s16 mx, s16 my,
                     const u8 *arms, float degrees, float shade)
{
    const float p = 1.0f / VOXEL_PIXELS_PER_TILE;
    GatePicture g;
    float ox, oz, oy;

    if (VoxelWorld_InstanceCount() == 0)
        return;
    g.baseX = (float)((index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM);
    g.baseY = (float)((index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM);
    g.cx = slot->width * 0.5f;
    g.cy = slot->height * 0.5f - 0.5f;
    /* Brennan 2026-11-24 17:14 ("they overlap some other objects and ensure they turn the ways they are supposed
     * to based off the original"): the game puts a gate's pivot on its cell's north-west corner (its sprite's
     * middle at the cell's top-left pixel: GetMapCoordsFromSpritePos), the arms along the lines between cells,
     * blocking a step across them. Stood on the cell's middle, every arm lay half a cell off - over the cells
     * beside it, into the trees. */
    ox = (float)(mx + VoxelWorld_Instance(0)->originX);
    oz = (float)(my + VoxelWorld_Instance(0)->originY);
    oy = VoxelRelief_LiftAt(ox, oz);
    for (int a = 0; a < 4; ++a)
    {
        float t = (degrees + 90.0f * a) * (3.14159265f / 180.0f);
        float dx = sinf(t), dz = -cosf(t);   /* north turned clockwise */

        for (int j = 0; j < 2; ++j)
        {
            float r0 = j == 0 ? 3.0f : 15.0f, r1 = j == 0 ? 15.0f : 30.0f;

            if (!arms[2 * a + j] || r1 > g.cy)
                continue;
            /* Brennan 2026-11-24 20:27 ("on left gate theres a green square"): at rest, an arm lying along the line
             * between two trees (both cells beside it blocked - the game draws it over them) ran through their
             * sides, the trees' green showing round it. It is not drawn there: the trees stand closed. */
            /* An arm along one tree's edge stands just clear of it (the tree is round, its cell's width: an arm on
             * the line ran through its side, the tree's green poking up through the arm's top). */
            float sx = 0.0f, sz = 0.0f;

            if (fmodf(fabsf(degrees) + 1.0f, 90.0f) < 2.0f && getenv("WJPC_GATE_ARMS_IN_TREES") == NULL)
            {
                float mxw = ox + dx * (j + 0.5f), mzw = oz + dz * (j + 0.5f);
                int ax = (int)floorf(mxw - dz * 0.5f + 0.0001f), az = (int)floorf(mzw + dx * 0.5f + 0.0001f);
                int bx = (int)floorf(mxw + dz * 0.5f + 0.0001f), bz = (int)floorf(mzw - dx * 0.5f + 0.0001f);
                bool ab = VoxelWorld_GetCollision(ax, az) != 0, bb = VoxelWorld_GetCollision(bx, bz) != 0;

                if (ab && bb)
                    continue;
                if (ab != bb)
                {
                    float d = (ab ? 5.0f : -5.0f) * p;   /* toward the open cell (b's side is (dz, -dx)) */

                    sx = dz * d;
                    sz = -dx * d;
                }
            }
            /* (the picture's north arm, unturned, its middle rows - its tip's open pixels, drawn on, had shown as a
             * fork) */
            EmitGateBar(builder, &g, ox + sx, oy, oz + sz, dx, dz, r0 * p, r1 * p, 1.5f * p, 12.0f * p,
                        g.cx, 1.5f, g.cy - 6.0f, g.cy - 12.0f, shade);
        }
    }
    /* the post on the pivot: its hub's pixels */
    EmitGateBar(builder, &g, ox, oy, oz, 0.0f, -1.0f, -3.0f * p, 3.0f * p, 3.0f * p, 14.0f * p,
                g.cx, 2.5f, g.cy + 2.5f, g.cy - 2.5f, shade);
}

/*
 * Brennan 2026-11-24 14:55 (the islands' harbor: "the ferry try remodeling that so that it is an actual 3D ferry
 * model"): the S.S. Tidal's drawing (96 x 40, bow to the left) read as a ship. Its hull 7 px above the water - the
 * bow and stern decks behind its side's portholes and red stripes, the bow raked back 7 px at the waterline - the
 * superstructure over its middle up to 18 px (its two decks of windows on its side, its slatted roof, the roof's
 * corners cut as the drawing's), the two round stacks on the stern deck and the mast on the roof. Each point shows the
 * drawing's pixel at the same place along the ship and the same 45-degree screen key (z - y), so from the game's
 * camera it is the drawing; from any other, a ship. Drawing pixels: x along it, z its depth (0 = the drawing's top
 * row's key), y up. WJPC_FERRY_CARD=1: the card, as before.
 */
static bool FerryObject(u16 graphicsId)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_FERRY_CARD") != NULL;
    return !sOff && graphicsId == OBJ_EVENT_GFX_SS_TIDAL;
}

typedef struct
{
    float cx, front, lift, rows, w, shade;
    float baseX, baseY, squeeze;   /* (the atlas holds the drawing's columns squeezed: atlas width / width) */
    float scale;                   /* (its size against the drawing's: the triangle stone a little bigger) */
    bool flip;
} FerryFrame;

static void FerryVertex(VoxelVertex *v, const FerryFrame *f, float x, float z, float y, float shade)
{
    const float p = 1.0f / VOXEL_PIXELS_PER_TILE;
    float key = z - y, drawn = f->flip ? f->w - x : x;

    key = key < 0.5f ? 0.5f : key > f->rows - 0.5f ? f->rows - 0.5f : key;
    *v = (VoxelVertex){ f->cx + (drawn - f->w * 0.5f) * p * f->scale, f->lift + y * p * f->scale,
                        f->front + (z - f->rows) * p * f->scale,
                        /* (the atlas holds the drawing as drawn: flipped already) */
                        (f->baseX + (drawn < 0.5f ? 0.5f : drawn > f->w - 0.5f ? f->w - 0.5f : drawn) * f->squeeze)
                            / (float)VOXEL_SPRITE_ATLAS_W,
                        1.0f - (f->baseY + key) / (float)VOXEL_SPRITE_ATLAS_H, f->shade * shade };
}

static void FerryQuad(VoxelBuilder *b, const FerryFrame *f, VoxelVertex *q)
{
    if (f->flip)
        VoxelBuilder_Quad(b, &q[1], &q[0], &q[3], &q[2]);
    else
        VoxelBuilder_Quad(b, &q[0], &q[1], &q[2], &q[3]);
}

/* a solid between two outlines of n points (x, z), `lo` at height y0 and `hi` at y1 - both wound clockwise seen from
 * above: its sides, and its top */
static void FerryLoft(VoxelBuilder *b, const FerryFrame *f, const float (*lo)[2], const float (*hi)[2], int n,
                      float y0, float y1)
{
    VoxelVertex q[4];

    for (int i = 0; i < n; ++i)
    {
        int j = (i + 1) % n;
        float dx = hi[j][0] - hi[i][0], dz = hi[j][1] - hi[i][1];
        /* (the tops in full light, the side facing the camera (+z: it runs west) a step darker, the ends darker
         * again - the light from above, so the ship reads as a solid, not as its drawing) */
        float sh = dx < -0.01f && fabsf(dz) < fabsf(dx) ? 0.84f : dz > 0.01f ? 0.72f : 0.64f;

        FerryVertex(&q[0], f, hi[j][0], hi[j][1], y1, sh);
        FerryVertex(&q[1], f, hi[i][0], hi[i][1], y1, sh);
        FerryVertex(&q[2], f, lo[i][0], lo[i][1], y0, sh);
        FerryVertex(&q[3], f, lo[j][0], lo[j][1], y0, sh);
        FerryQuad(b, f, q);
    }
    for (int i = 1; i + 1 < n; ++i)
    {
        VoxelVertex t[3];

        FerryVertex(&t[0], f, hi[0][0], hi[0][1], y1, 1.0f);
        FerryVertex(&t[1], f, hi[i][0], hi[i][1], y1, 1.0f);
        FerryVertex(&t[2], f, hi[i + 1][0], hi[i + 1][1], y1, 1.0f);
        if (f->flip)
            VoxelBuilder_Tri(b, &t[1], &t[0], &t[2]);
        else
            VoxelBuilder_Tri(b, &t[0], &t[1], &t[2]);
    }
}

static bool EmitFerry(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index,
                      float cx, float cz, float rise, float shade)
{
    /* the hull: its deck's outline (7 px up) and the waterline's (the bow 7 px further back) */
    static const float deck[7][2] = { { 9, 15 }, { 90, 15 }, { 95, 20 }, { 95, 36 }, { 5, 36 }, { 0, 31 }, { 0, 20 } };
    static const float water[7][2] = { { 16, 15 }, { 90, 15 }, { 95, 20 }, { 95, 36 }, { 12, 36 }, { 7, 31 }, { 7, 20 } };
    /* the superstructure, to the roof's (18 px) */
    static const float cabin[6][2] = { { 25, 18 }, { 61, 18 }, { 68, 25 }, { 68, 36 }, { 17, 36 }, { 17, 26 } };
    /* the mast */
    static const float mast[4][2] = { { 51, 27 }, { 55, 27 }, { 55, 28 }, { 51, 28 } };
    FerryFrame f;

    /* (the ship is wider than a slot: the atlas holds it squeezed to atlasWidth columns - N46 had refused that, so
     * the ship had stayed a card; Brennan 17:14 saw it so) */
    if (slot->color256 || slot->width != 96 || slot->atlasWidth <= 0 || VisibleRows(slot) < 37)
        return false;
    f.squeeze = (float)slot->atlasWidth / (float)slot->width;
    /* Project QA Change 13 (Brennan, Change 12 q6: the S.S. Tidal "full size" at the Frontier's pier - "Show me both
     * the smaller version and full size"): WJPC_FERRY_SCALE=x draws the ship x times its drawing's size (test aid for
     * the question's pictures; 1 = as now), moved out from the pier by the extra length so its decks stay off it. */
    {
        static float sScale = -1.0f;
        if (sScale < 0.0f)
            sScale = getenv("WJPC_FERRY_SCALE") ? (float)atof(getenv("WJPC_FERRY_SCALE")) : 1.0f;
        f.scale = sScale > 0.1f ? sScale : 1.0f;
    }
    f.baseX = (float)((index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM);
    f.baseY = (float)((index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM);
    f.cx = cx;
    /* Brennan 2026-11-24 17:14 ("does it cover the whole door? if so bring this to the front more so that you can see
     * the walkway"): stood where its card stood, the ship's decks reached back over the harbor's walkway to the
     * door. It sits one cell further out on the water: the walkway clear behind it. */
    f.front = cz + VoxelRelief_ShiftAt(cx, cz) + (getenv("WJPC_FERRY_AT_CARD") ? 0.0f : 1.0f)
            + (f.scale - 1.0f) * 2.5f;
    f.lift = VoxelRelief_LiftAt(cx, cz) + rise;
    f.rows = (float)VisibleRows(slot);
    f.w = (float)slot->width;
    f.shade = shade;
    f.flip = slot->flipX;
    (void)slot->flipY;
    FerryLoft(builder, &f, water, deck, 7, 0.0f, 7.0f);
    FerryLoft(builder, &f, cabin, cabin, 6, 7.0f, 18.0f);
    FerryLoft(builder, &f, mast, mast, 4, 18.0f, 28.0f);
    /* the stacks: round, 10 px across, on the stern deck to 11 px (the drawing's rings: their tops, rims and sides) */
    for (int k = 0; k < 2; ++k)
    {
        enum { SEG = 16 };
        float ring[SEG][2], zc = k == 0 ? 19.0f : 30.5f;

        for (int i = 0; i < SEG; ++i)
        {
            float a = 6.2831853f * (float)i / SEG;

            ring[i][0] = 75.5f + 5.0f * cosf(a);
            ring[i][1] = zc + 2.5f * sinf(a);
        }
        FerryLoft(builder, &f, (const float (*)[2])ring, (const float (*)[2])ring, SEG, 7.0f, 11.0f);
    }
    return true;
}

/*
 * Brennan 2026-11-24 18:18 ("birth island triangle stone in the middle doesnt look 3D"): the Deoxys triangle's
 * drawing (32 x 32: a grey pyramid on a dark plinth, its tip at row 16) stood as a card. It stands as that shape -
 * a plinth 15 x 8 px and 2 tall, a four-sided pyramid on it rising to 10.5 px - each point showing the drawing's
 * pixel at the same place across and the same 45-degree screen key (the ferry's frame: FerryVertex), so from the
 * game's camera it is the drawing. WJPC_TRIANGLE_CARD=1: the card, as before.
 */
static bool TriangleObject(u16 graphicsId)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_TRIANGLE_CARD") != NULL;
    return !sOff && graphicsId == OBJ_EVENT_GFX_DEOXYS_TRIANGLE;
}

static bool EmitTriangle(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index,
                         float cx, float cz, float rise, float shade)
{
    static const float plinth[4][2] = { { 9, 23 }, { 23, 23 }, { 23, 31 }, { 9, 31 } };
    static const float foot[4][2] = { { 10, 23 }, { 22, 23 }, { 22, 30 }, { 10, 30 } };
    static const float tip[4][2] = { { 16, 26.5f }, { 16, 26.5f }, { 16, 26.5f }, { 16, 26.5f } };
    FerryFrame f;

    if (slot->color256 || slot->width != 32 || slot->atlasWidth != slot->width || VisibleRows(slot) < 32)
        return false;
    f.baseX = (float)((index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM);
    f.baseY = (float)((index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM);
    f.squeeze = 1.0f;
    f.scale = 1.4f;   /* Brennan 18:25: "make stone a little bigger" */
    f.cx = cx;
    f.front = cz + VoxelRelief_ShiftAt(cx, cz);
    f.lift = VoxelRelief_LiftAt(cx, cz) + rise;
    f.rows = 32.0f;
    f.w = 32.0f;
    f.shade = shade;
    f.flip = slot->flipX;
    FerryLoft(builder, &f, plinth, plinth, 4, 0.0f, 2.0f);
    FerryLoft(builder, &f, foot, tip, 4, 2.0f, 10.5f);
    return true;
}


/*
 * Brennan 2026-11-20 23:18 (Route 121's berry patch: "the grown Berry plants ... are still rendering as flat 2D
 * sprites/billboards ... Convert all Berry growth stages ... into true 3D voxel models (with 3D foliage and 3D
 * berries hanging on the branches) centered cleanly in the dirt patches"): a berry plant past its sprout (taller,
 * flowering, berries) is its own drawing built of voxels - each opaque pixel a block a pixel wide and high, as deep
 * as it is far inside the plant's outline (rounded: thin at the edges, up to VOXEL_PLANT_DEPTH pixels through the
 * middle), standing upright on the middle of its soil cell. Faces only where a block is deeper than its neighbour
 * (no hidden faces); the top faces lit, the sides and back darker. Every face is the pixel's own colour, so the
 * berries and leaves of the drawing are the model's. The seeds and sprouts stay their mounds (POL-49, Q11).
 * WJPC_BERRY_PLANT_CARD=1: the card, as before.
 */
#define VOXEL_PLANT_DEPTH 8   /* pixels through the thickest part */
#define WJ_PMIN(a, b) ((a) < (b) ? (a) : (b))

static bool PlantModel(const struct ObjectEvent *obj)
{
    static int sOff = -1;
    u8 stage;

    if (sOff < 0)
        sOff = getenv("WJPC_BERRY_PLANT_CARD") != NULL;
    if (sOff || !BerryPlant(obj->graphicsId))
        return false;
    stage = GetStageByBerryTreeId(obj->trainerRange_berryTreeId);
    return stage == BERRY_STAGE_TALLER || stage == BERRY_STAGE_FLOWERING || stage == BERRY_STAGE_BERRIES;
}

static void EmitVoxelPlant(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index,
                           float cx, float cz, float rise, float rightX, float rightZ, float stretch, float shade)
{
    enum { MAXW = 64, MAXH = 64 };
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    const float p = 1.0f / VOXEL_PIXELS_PER_TILE;
    int rows = VisibleRows(slot), w = slot->width, low = -1;
    static unsigned char depth[MAXH][MAXW];
    float lift = VoxelRelief_LiftAt(cx, cz) + rise;
    float fx, fz, len;

    cz += VoxelRelief_ShiftAt(cx, cz); /* where the ground is drawn (as the mounds' front) */

    {
        static int sSaid;
        if (sSaid < 8 && getenv("WJPC_PLANT_DUMP"))
        {
            sSaid++;
            fprintf(stderr, "PLANT w %d h %d rows %d atlasW %d c256 %d at %.2f %.2f lift %.2f n %u\n", w, slot->height,
                    rows, slot->atlasWidth, slot->color256, cx, cz, VoxelRelief_LiftAt(cx, cz) + rise, builder->count);
        }
    }
    if (slot->atlasWidth != slot->width || slot->color256 || w > MAXW || rows > MAXH)
        return;
    len = sqrtf(rightX * rightX + rightZ * rightZ);
    if (len > 0.0f)
    {
        rightX /= len;
        rightZ /= len;
    }
    /* towards the camera: the right vector turned a quarter (as the cards face it) */
    fx = rightZ;
    fz = -rightX;
    if (fz < 0.0f)
    {
        fx = -fx;
        fz = -fz;
    }
    /* the mask, then each pixel's distance in from the outline (city-block, two passes) */
    for (int y = 0; y < rows; ++y)
        for (int x = 0; x < w; ++x)
        {
            unsigned sx = (unsigned)(slot->flipX ? w - 1 - x : x);
            unsigned sy = (unsigned)(slot->flipY ? slot->height - 1 - y : y);
            bool on = VoxelSlots_TilePixel(slot->source, (unsigned)w, sx, sy, false) != 0;

            depth[y][x] = on ? 200 : 0;
            if (on)
                low = y;
        }
    if (getenv("WJPC_PLANT_DUMP"))
        fprintf(stderr, "PLANT low %d src %p\n", low, (const void *)slot->source);
    if (low < 0)
        return;
    for (int y = 0; y < rows; ++y)
        for (int x = 0; x < w; ++x)
            if (depth[y][x])
            {
                int d = depth[y][x];
                d = WJ_PMIN(d, (x > 0 ? depth[y][x - 1] : 0) + 1);
                d = WJ_PMIN(d, (y > 0 ? depth[y - 1][x] : 0) + 1);
                depth[y][x] = (unsigned char)d;
            }
    for (int y = rows - 1; y >= 0; --y)
        for (int x = w - 1; x >= 0; --x)
            if (depth[y][x])
            {
                int d = depth[y][x];
                d = WJ_PMIN(d, (x + 1 < w ? depth[y][x + 1] : 0) + 1);
                d = WJ_PMIN(d, (y + 1 < rows ? depth[y + 1][x] : 0) + 1);
                depth[y][x] = (unsigned char)d;
            }
    /* thickness in pixels: 2 at the outline, 2 more a pixel further in, up to VOXEL_PLANT_DEPTH (even: centred) */
    for (int y = 0; y < rows; ++y)
        for (int x = 0; x < w; ++x)
            if (depth[y][x])
                depth[y][x] = (unsigned char)WJ_PMIN(VOXEL_PLANT_DEPTH, 2 * depth[y][x]);

    float halfW = w * p * 0.5f;
#define PLANT_PT(px, py, pd) (VoxelVertex){ cx + rightX * ((px) * p - halfW) + fx * (pd) * p, \
        lift + (low + 1 - (py)) * p * stretch, cz + rightZ * ((px) * p - halfW) + fz * (pd) * p, u, v, k }
#define PLANT_DEPTH(xx, yy) ((xx) >= 0 && (xx) < w && (yy) >= 0 && (yy) < rows ? depth[yy][xx] : 0)
    for (int y = 0; y < rows; ++y)
    {
        float v = 1.0f - (baseY + (unsigned)y + 0.5f) / (float)VOXEL_SPRITE_ATLAS_H, k;

        /* front, back, top and bottom: runs of the row alike (one quad each, its texture across the run) */
        for (int pass = 0; pass < 3; ++pass)
            for (int x = 0; x < w;)
            {
                int d = depth[y][x], n = pass == 1 ? PLANT_DEPTH(x, y - 1) : pass == 2 ? PLANT_DEPTH(x, y + 1) : 0;
                int e = x + 1;

                if (d == 0 || n >= d || (pass == 2 && y == low))
                {
                    x++;
                    continue;
                }
                while (e < w && depth[y][e] == d
                       && (pass == 0 || (pass == 1 ? PLANT_DEPTH(e, y - 1) : PLANT_DEPTH(e, y + 1)) == n))
                    e++;
                float u0 = (baseX + (unsigned)x) / (float)VOXEL_SPRITE_ATLAS_W;
                float u1 = (baseX + (unsigned)e) / (float)VOXEL_SPRITE_ATLAS_W;
                float mid = ((x + e) * 0.5f) / (float)w * 2.0f - 1.0f;
                float edge = 1.0f - 0.12f * mid * mid, h = d * 0.5f, a = n * 0.5f, u;

                if (pass == 0)
                {
                    k = shade * edge * 0.94f;
                    u = u0;
                    VoxelVertex q0 = PLANT_PT(x, y + 1, h), q3 = PLANT_PT(x, y, h);
                    u = u1;
                    VoxelVertex q1 = PLANT_PT(e, y + 1, h), q2 = PLANT_PT(e, y, h);
                    VoxelBuilder_Quad(builder, &q0, &q1, &q2, &q3);
                    k = shade * edge * 0.66f;
                    u = u0;
                    q0 = PLANT_PT(x, y + 1, -h);
                    q3 = PLANT_PT(x, y, -h);
                    u = u1;
                    q1 = PLANT_PT(e, y + 1, -h);
                    q2 = PLANT_PT(e, y, -h);
                    VoxelBuilder_Quad(builder, &q0, &q1, &q2, &q3);
                }
                else
                {
                    int yy = pass == 1 ? y : y + 1;
                    k = shade * edge * (pass == 1 ? 1.06f : 0.6f);
                    for (int side = 1; side >= -1; side -= 2)
                    {
                        u = u0;
                        VoxelVertex q0 = PLANT_PT(x, yy, side * a), q3 = PLANT_PT(x, yy, side * h);
                        u = u1;
                        VoxelVertex q1 = PLANT_PT(e, yy, side * a), q2 = PLANT_PT(e, yy, side * h);
                        VoxelBuilder_Quad(builder, &q0, &q1, &q2, &q3);
                    }
                }
                x = e;
            }
        /* the sides: where the next pixel along is thinner */
        for (int x = 0; x < w; ++x)
        {
            int d = depth[y][x];

            if (d == 0)
                continue;
            float u = (baseX + (unsigned)x + 0.5f) / (float)VOXEL_SPRITE_ATLAS_W;
            float side = (x + 0.5f) / (float)w * 2.0f - 1.0f;
            float h = d * 0.5f;

            k = shade * (1.0f - 0.12f * side * side) * 0.8f;
            for (int dir = -1; dir <= 1; dir += 2)
            {
                int nd = PLANT_DEPTH(x + dir, y), sx = dir < 0 ? x : x + 1;
                float a = nd * 0.5f;

                if (nd >= d)
                    continue;
                VoxelVertex q0 = PLANT_PT(sx, y + 1, a), q1 = PLANT_PT(sx, y + 1, h), q2 = PLANT_PT(sx, y, h),
                            q3 = PLANT_PT(sx, y, a);
                VoxelBuilder_Quad(builder, &q0, &q1, &q2, &q3);
                q0 = PLANT_PT(sx, y + 1, -h);
                q1 = PLANT_PT(sx, y + 1, -a);
                q2 = PLANT_PT(sx, y, -a);
                q3 = PLANT_PT(sx, y, -h);
                VoxelBuilder_Quad(builder, &q0, &q1, &q2, &q3);
            }
        }
    }
#undef PLANT_DEPTH
    if (getenv("WJPC_PLANT_DUMP"))
        fprintf(stderr, "PLANT verts now %u (cap %u) at %.2f %.2f lift %.2f f %.2f %.2f r %.2f %.2f\n", builder->count,
                builder->capacity, cx, cz, lift, fx, fz, rightX, rightZ);
#undef PLANT_PT
}

/*
 * A mark on the ground (a ripple, footprints, tyre tracks) lies on it: a
 * card standing up would be a wall of footprints. The top of the picture is
 * north, as on the GBA screen.
 */
#define VOXEL_DECAL_LIFT 0.025f   /* over the ground, under cast shadows (0.03) */

static void EmitDecal(VoxelBuilder *builder, const VoxelSpriteSlot *slot, unsigned index,
                      float cx, float cz, float lift, float shade)
{
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    float u0 = baseX / (float)VOXEL_SPRITE_ATLAS_W;
    float u1 = (baseX + slot->atlasWidth) / (float)VOXEL_SPRITE_ATLAS_W;
    float v0 = 1.0f - baseY / (float)VOXEL_SPRITE_ATLAS_H;
    float v1 = 1.0f - (baseY + slot->height) / (float)VOXEL_SPRITE_ATLAS_H;
    float halfW = slot->width / VOXEL_PIXELS_PER_TILE * 0.5f;
    float halfH = slot->height / VOXEL_PIXELS_PER_TILE * 0.5f;
    float y = VoxelRelief_LiftAt(cx, cz) + VOXEL_DECAL_LIFT + lift;
    float z = cz + VoxelRelief_ShiftAt(cx, cz);

    VoxelBuilder_Quad(builder,
        &(VoxelVertex){cx - halfW, y, z + halfH, u0, v1, shade},
        &(VoxelVertex){cx + halfW, y, z + halfH, u1, v1, shade},
        &(VoxelVertex){cx + halfW, y, z - halfH, u1, v0, shade},
        &(VoxelVertex){cx - halfW, y, z - halfH, u0, v0, shade});
}

/*
 * A door opening or closing. The game draws its frames on the tilemap, which
 * this view does not show: the walker went through a door that stayed shut,
 * card and all. Here the frame the game draws (field_door.c, the same tiles
 * it puts on the tilemap) is drawn where the door's drawing is in the world:
 * up the wall the door is drawn on, by the 45-degree rule that put the model
 * where its drawing was, or lying on the door's cells where the building is
 * not modelled and its drawing lies flat. Whoever steps through it is gone
 * into the dark, as on the GBA they are behind the wall.
 */
bool8 PortDoor_Get(s16 *x, s16 *y, u8 *width, const u8 **tiles, const u8 **palettes);
bool8 PortDoor_GetTwin(s16 *x, s16 *y);      /* field_door.c */

#define VOXEL_DOOR_DEPTH 0.03f    /* the frame, in front of its wall */
#define VOXEL_DOOR_DUSK 0.5f      /* tiles before it over which a walker darkens */
#define VOXEL_DOOR_DARK 0.35f
#define VOXEL_DOOR_ROWS 32        /* the frame's pixels down: two metatiles */
/* A multi corridor's (Battle Frontier) second door shows the same frame. */
#define VOXEL_DOORS 2

typedef struct
{
    bool on, upright;
    int x, y, width;        /* world cells: the door's own, the lower of its two */
    float z;                /* the wall, or the cell's south edge */
} VoxelDoor;

/* The wall of a door at (x, y), found once: looking for it reads the whole
 * model. One remembered for each door. */
static void FindDoorWall(VoxelDoor *door, const VoxelMapInstance *inst, unsigned which)
{
    static int lastLayout[VOXEL_DOORS] = { -1, -1 }, lastX[VOXEL_DOORS], lastY[VOXEL_DOORS];
    static bool lastUpright[VOXEL_DOORS];
    static float lastZ[VOXEL_DOORS];

    if (lastLayout[which] != inst->layoutId || lastX[which] != door->x || lastY[which] != door->y)
    {
        lastLayout[which] = inst->layoutId;
        lastX[which] = door->x;
        lastY[which] = door->y;
        lastZ[which] = (float)door->y + 1.0f;
        lastUpright[which] = VoxelBuildings_CellAt(inst, door->x, door->y, NULL, NULL);
        if (lastUpright[which])
            VoxelBuildings_DoorWall(inst, door->x, door->y, &lastZ[which]);
    }
    door->upright = lastUpright[which];
    door->z = lastZ[which];
}

/*
 * The doors showing a frame, and the frame in the atlas's door slot, decoded
 * again only when it is another: the frame's tiles, the door's palettes or
 * the map's. Its colours are the tilesets' own, as the atlas the walls were
 * drawn from has them (voxel_atlas.c): index 0 is the backdrop, opaque, as
 * the GBA shows it under the door's tiles. Returns whether it was decoded.
 */
static bool FindDoors(VoxelDoor doors[VOXEL_DOORS], uint16_t *atlas)
{
    static const u8 *lastTiles, *lastPalettes;
    static const uint16_t *lastPrimary, *lastSecondary;
    static int lastWidth;
    const VoxelMapInstance *inst;
    const uint16_t *primary, *secondary;
    const u8 *tiles, *palettes;
    unsigned baseX = (VOXEL_DOOR_SLOT % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (VOXEL_DOOR_SLOT / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    s16 x, y;
    u8 width;

    for (unsigned d = 0; d < VOXEL_DOORS; ++d)
        doors[d].on = false;
    if (VoxelWorld_InstanceCount() == 0 || !PortDoor_Get(&x, &y, &width, &tiles, &palettes))
        return false;
    inst = VoxelWorld_Instance(0);
    primary = Voxel_ResolvePalettes(inst->primaryTileset);
    secondary = Voxel_ResolvePalettes(inst->secondaryTileset);
    if (primary == NULL || secondary == NULL)
        return false;
    for (unsigned d = 0; d < VOXEL_DOORS; ++d)
    {
        if (d > 0 && !PortDoor_GetTwin(&x, &y))
            break;
        doors[d].on = true;
        doors[d].x = x - MAP_OFFSET + inst->originX;
        doors[d].y = y - MAP_OFFSET + inst->originY;
        doors[d].width = width;
        FindDoorWall(&doors[d], inst, d);
    }
    if (!sDoorStale && tiles == lastTiles && palettes == lastPalettes && primary == lastPrimary
     && secondary == lastSecondary && width == lastWidth)
        return false;
    sDoorStale = false;
    lastTiles = tiles;
    lastPalettes = palettes;
    lastPrimary = primary;
    lastSecondary = secondary;
    lastWidth = width;
    for (unsigned py = 0; py < VOXEL_DOOR_ROWS; ++py)
        for (unsigned px = 0; px < 32u; ++px)
        {
            uint16_t texel = 0;

            if (px < width * 16u)
            {
                unsigned palette, index = VoxelSlots_DoorPixel(tiles, palettes, px, py, &palette);
                uint16_t bgr15 = index == 0 ? primary[0]
                               : palette < Voxel_PrimaryPals(inst->primaryTileset) ? primary[palette * 16u + index]
                               : secondary[palette * 16u + index];

                texel = VoxelGrade_RGBA5551(bgr15);
            }
            atlas[CtrVideo_Texel(baseX + px, baseY + py, VOXEL_SPRITE_ATLAS_W)] = texel;
        }
    return true;
}

/* In a doorway's column: 0 through it, up to 1 a little way before it. */
static float DoorLight(const VoxelDoor doors[VOXEL_DOORS], float cx, float cz)
{
    float light = 1.0f;

    for (unsigned d = 0; d < VOXEL_DOORS; ++d)
    {
        const VoxelDoor *door = &doors[d];
        float t;

        if (!door->on || cx < (float)door->x || cx >= (float)(door->x + door->width)
         || cz < (float)door->y || cz >= door->z + VOXEL_DOOR_DEPTH + VOXEL_DOOR_DUSK)
            continue;
        if (cz <= door->z + VOXEL_DOOR_DEPTH)
            return 0.0f;
        t = (cz - door->z - VOXEL_DOOR_DEPTH) / VOXEL_DOOR_DUSK;
        t = VOXEL_DOOR_DARK + (1.0f - VOXEL_DOOR_DARK) * t;
        if (t < light)
            light = t;
    }
    return light;
}

/* The light a face of the door's turned (nx, ny, nz) gets: the sun's facing
 * outdoors, as the model's own faces (VoxelLighting_ModelShade). */
static float DoorShade(float nx, float ny, float nz)
{
#if CTR_VOXEL_LIGHTING
    if (!VoxelWorld_Instance(0)->indoor)
        return VoxelLighting_Face(nx, ny, nz);
#endif
    (void)nx;
    (void)ny;
    (void)nz;
    return 1.0f;
}

/* The rows of the door's drawing from `from` to `to` (world tiles), where
 * the 45-degree rule puts them against a wall at `wall`. */
static void EmitDoorRows(VoxelBuilder *builder, const VoxelDoor *door, float wall,
                         float from, float to, float shade)
{
    unsigned baseX = (VOXEL_DOOR_SLOT % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (VOXEL_DOOR_SLOT / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    float u0 = baseX / (float)VOXEL_SPRITE_ATLAS_W;
    float u1 = (baseX + (unsigned)door->width * 16u) / (float)VOXEL_SPRITE_ATLAS_W;
    float top = (float)door->y - 1.0f;
    float v0 = 1.0f - (baseY + (from - top) * 16.0f) / (float)VOXEL_SPRITE_ATLAS_H;
    float v1 = 1.0f - (baseY + (to - top) * 16.0f) / (float)VOXEL_SPRITE_ATLAS_H;
    float x0 = (float)door->x, x1 = (float)(door->x + door->width);
    float cx = (float)door->x + door->width * 0.5f;
    float lift = VoxelRelief_LiftAt(cx, (float)door->y + 0.5f);
    float shift = VoxelRelief_ShiftAt(cx, (float)door->y + 0.5f);
    float h0, h1, z0, z1;

    VoxelSlots_DoorRow(from, wall, &h0, &z0);
    VoxelSlots_DoorRow(to, wall, &h1, &z1);
    /* Up the wall, just in front of it; on the ground, just over it. */
    if (h0 > 0.0f)
    {
        z0 += VOXEL_DOOR_DEPTH;
        z1 += VOXEL_DOOR_DEPTH;
    }
    else
        lift += VOXEL_DECAL_LIFT + 0.01f;
    VoxelBuilder_Quad(builder,
        &(VoxelVertex){x0, lift + h1, z1 + shift, u0, v1, shade},
        &(VoxelVertex){x1, lift + h1, z1 + shift, u1, v1, shade},
        &(VoxelVertex){x1, lift + h0, z0 + shift, u1, v0, shade},
        &(VoxelVertex){x0, lift + h0, z0 + shift, u0, v0, shade});
}

static void EmitDoor(VoxelBuilder *builder, const VoxelDoor *door)
{
    /* The drawing's rows: the metatile over the door's, then the door's. */
    float top = (float)door->y - 1.0f, bottom = (float)door->y + 1.0f;
    /* A door drawn flat has no wall: all of it lies on the ground. */
    float wall = door->upright ? door->z : top;
    float split = wall < top ? top : wall > bottom ? bottom : wall;

    if (!door->on)
        return;
    if (split > top)
        EmitDoorRows(builder, door, wall, top, split, DoorShade(0.0f, 0.0f, 1.0f));
    if (split < bottom)
        EmitDoorRows(builder, door, wall, split, bottom, DoorShade(0.0f, 1.0f, 0.0f));
}

#if CTR_VOXEL_LIGHTING
/*
 * The billboard's own picture laid on the ground along the sun: the feet stay
 * where they are and every row of the sprite slides away from the sun by its
 * height, which is exactly where the fixed sun would put the shadow of a flat
 * card standing there. Same texture and texels as the sprite, so it walks,
 * turns and animates with it; one quad per object and no clipping work.
 *
 * The strength goes out in `shade`, which the shadow pass reads as alpha
 * (ctr_voxel.c). An object already in the scenery's shadow has no sun to
 * cast with, so its shadow fades out with the light it receives.
 */
#define VOXEL_CAST_SHADOW_ALPHA 0.36f
#define VOXEL_CAST_SHADOW_LIFT 0.03f    /* over decals (0.02) */
#define VOXEL_CAST_SHADOW_LIT 0.70f     /* sample at or below: no sun */

/* The ground a shadow's corner (x, z) lies on, for someone whose feet stand at (cx, cz). Past the last map's edge it is
 * the land at the feet's own map's level: read there as no map's, it was the world's zero, and the ferry's shadow at the
 * Frontier's pier came out half as long where the map stands higher (Project QA - Change 14, the test at two levels). */
static void ShadowGround(float x, float z, float cx, float cz, float *y, float *south)
{
    const VoxelMapInstance *feet;

    if (VoxelWorld_GetInstanceAt((int)floorf(x), (int)floorf(z)) == NULL
     && (feet = VoxelWorld_GetInstanceAt((int)floorf(cx), (int)floorf(cz))) != NULL)
    {
        *y = *south = VoxelRelief_Base(feet);
        return;
    }
    *y = VoxelRelief_LiftAt(x, z);
    *south = VoxelRelief_ShiftAt(x, z);
}

static void EmitCastShadow(VoxelBuilder *shadows, const VoxelSpriteSlot *slot, unsigned index,
                           float worldX, float worldZ, float rightX, float rightZ, float stretch,
                           float light, float lift, float deck)
{
    if (gVoxelSun.strength == 0.0f)
        return;
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    float u0 = baseX / (float)VOXEL_SPRITE_ATLAS_W;
    float u1 = (baseX + slot->atlasWidth) / (float)VOXEL_SPRITE_ATLAS_W;
    /* The rows the card shows (VisibleRows), from the feet: they meet their
     * own shadow. */
    int rows = VisibleRows(slot);
    float v0 = 1.0f - baseY / (float)VOXEL_SPRITE_ATLAS_H;
    float v1 = 1.0f - (baseY + rows) / (float)VOXEL_SPRITE_ATLAS_H;
    float halfW = slot->width / VOXEL_PIXELS_PER_TILE * 0.5f;
    float height = rows / VOXEL_PIXELS_PER_TILE * stretch;
    /* Off the ground by `lift` (riding), the feet's shadow falls that much
     * further along the sun. */
    float cx = worldX + 0.5f + VOXEL_SUN_DX * lift, cz = worldZ + 0.5f + VOXEL_SUN_DZ * lift;
    float ax = cx - rightX * halfW, az = cz - rightZ * halfW;
    float bx = cx + rightX * halfW, bz = cz + rightZ * halfW;
    float sx = VOXEL_SUN_DX * height, sz = VOXEL_SUN_DZ * height;
    /* Each corner on the ground under it: at a face's foot the ground under
     * the shadow's far end is not the ground under the feet. */
    /* On a deck, on the deck: as high, and as far south (the 45-degree
     * rule, as the walker). */
    float ya, yb, yc, yd, za, zb, zc, zd;

    ShadowGround(ax, az, cx, cz, &ya, &za);
    ShadowGround(bx, bz, cx, cz, &yb, &zb);
    ShadowGround(bx + sx, bz + sz, cx, cz, &yc, &zc);
    ShadowGround(ax + sx, az + sz, cx, cz, &yd, &zd);
    ya += VOXEL_CAST_SHADOW_LIFT + deck, za += deck;
    yb += VOXEL_CAST_SHADOW_LIFT + deck, zb += deck;
    yc += VOXEL_CAST_SHADOW_LIFT + deck, zc += deck;
    yd += VOXEL_CAST_SHADOW_LIFT + deck, zd += deck;
    float strength = (light - VOXEL_CAST_SHADOW_LIT) / (1.0f - VOXEL_CAST_SHADOW_LIT);

    if (strength <= 0.0f)
        return;
    if (strength > 1.0f)
        strength = 1.0f;
    strength *= VOXEL_CAST_SHADOW_ALPHA * gVoxelSun.strength;
    VoxelBuilder_Quad(shadows,
        &(VoxelVertex){ax,      ya, az + za,      u0, v1, strength},
        &(VoxelVertex){bx,      yb, bz + zb,      u1, v1, strength},
        &(VoxelVertex){bx + sx, yc, bz + sz + zc, u1, v0, strength},
        &(VoxelVertex){ax + sx, yd, az + sz + zd, u0, v0, strength});
}

/*
 * The shadow of something lying flat a little over the ground - the surf mon
 * on the water: its own picture again on the ground, moved along the sun by
 * how high it is. Mostly under it, it shows as a dark rim on the far side,
 * which is what sets it on the water.
 */
static void EmitDecalShadow(VoxelBuilder *shadows, const VoxelSpriteSlot *slot, unsigned index,
                            float cx, float cz, float height, float light)
{
    if (gVoxelSun.strength == 0.0f)
        return;
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    float u0 = baseX / (float)VOXEL_SPRITE_ATLAS_W;
    float u1 = (baseX + slot->atlasWidth) / (float)VOXEL_SPRITE_ATLAS_W;
    float v0 = 1.0f - baseY / (float)VOXEL_SPRITE_ATLAS_H;
    float v1 = 1.0f - (baseY + slot->height) / (float)VOXEL_SPRITE_ATLAS_H;
    float halfW = slot->width / VOXEL_PIXELS_PER_TILE * 0.5f;
    float halfH = slot->height / VOXEL_PIXELS_PER_TILE * 0.5f;
    float x = cx + VOXEL_SUN_DX * height, z0 = cz + VOXEL_SUN_DZ * height;
    float y = VoxelRelief_LiftAt(x, z0) + VOXEL_CAST_SHADOW_LIFT;
    float z = z0 + VoxelRelief_ShiftAt(x, z0);
    float strength = (light - VOXEL_CAST_SHADOW_LIT) / (1.0f - VOXEL_CAST_SHADOW_LIT);

    if (strength <= 0.0f)
        return;
    if (strength > 1.0f)
        strength = 1.0f;
    strength *= VOXEL_CAST_SHADOW_ALPHA * gVoxelSun.strength;
    VoxelBuilder_Quad(shadows,
        &(VoxelVertex){x - halfW, y, z + halfH, u0, v1, strength},
        &(VoxelVertex){x + halfW, y, z + halfH, u1, v1, strength},
        &(VoxelVertex){x + halfW, y, z - halfH, u1, v0, strength},
        &(VoxelVertex){x - halfW, y, z - halfH, u0, v0, strength});
}
#endif

/* Require every map cell under the actual, relief-shifted quad to be
 * reflective. Checking only the first south cell let a long reflection spill
 * across shorelines into grass. The small AABB is conservative when yawed. */
static bool IsReflectiveFootprint(float ax, float az, float bx, float bz, float length)
{
    float minX = fminf(ax, bx), maxX = fmaxf(ax, bx);
    float minZ = fminf(az, bz), maxZ = fmaxf(az, bz) + length;
    int firstX = (int)floorf(minX + 0.0001f);
    int lastX = (int)floorf(maxX - 0.0001f);
    int firstZ = (int)floorf(minZ + 0.0001f);
    int lastZ = (int)floorf(maxZ - 0.0001f);

    for (int z = firstZ; z <= lastZ; ++z)
    {
        for (int x = firstX; x <= lastX; ++x)
        {
            if (!VoxelWorld_IsVisibleReflectiveSurface(x, z))
                return false;
        }
    }
    return true;
}

/* A reflected object's quad. Grow only through cells that the world marks as
 * water or ice; the original ground effect merely says water is nearby. It is
 * cut across the card in VOXEL_REFLECTION_STRIPS strips, each grown over the
 * water under it alone: a step onto a one-tile puddle has the reflection come
 * in with the walker, as the GBA's shows through the water's own pixels,
 * instead of none until the card is wholly over the puddle and then all of it
 * at once. Neighbouring strips of one length are one quad. */
static void EmitReflection(VoxelBuilder *reflections, const VoxelSpriteSlot *slot,
                           unsigned index, float worldX, float worldZ,
                           float rightX, float rightZ, float stretch)
{
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    float u0 = baseX / (float)VOXEL_SPRITE_ATLAS_W;
    float u1 = (baseX + slot->atlasWidth) / (float)VOXEL_SPRITE_ATLAS_W;
    float v0 = 1.0f - baseY / (float)VOXEL_SPRITE_ATLAS_H;
    float v1 = 1.0f - (baseY + slot->height) / (float)VOXEL_SPRITE_ATLAS_H;
    float halfW = slot->width / VOXEL_PIXELS_PER_TILE * 0.5f;
    float cardLength = slot->height / VOXEL_PIXELS_PER_TILE * stretch;
    float fullLength = cardLength;
    float lengths[VOXEL_REFLECTION_STRIPS];
    float cx = worldX + 0.5f, nearZ = worldZ + 1.0f;
    float shift = VoxelRelief_ShiftAt(cx, nearZ + 0.5f);
    float y = VoxelRelief_LiftAt(cx, nearZ + 0.5f) + 0.035f;
    const unsigned strips = VOXEL_REFLECTION_STRIPS;

    if (fullLength > 1.75f) fullLength = 1.75f;
    for (unsigned s = 0; s < strips; ++s)
    {
        /* across the card: t = 0 at its left edge (u0), 1 at its right (u1) */
        float a = halfW * (2.0f * s / strips - 1.0f), b = halfW * (2.0f * (s + 1) / strips - 1.0f);
        /* (the water under it by its cells, not where they are drawn) */
        float ax = cx + rightX * a, az = nearZ + rightZ * a;
        float bx = cx + rightX * b, bz = nearZ + rightZ * b;

        lengths[s] = 0.0f;
        for (float next = 0.25f; next <= fullLength + 0.0001f; next += 0.25f)
        {
            if (!IsReflectiveFootprint(ax, az, bx, bz, next))
                break;
            lengths[s] = next;
        }
    }
    for (unsigned s = 0, e; s < strips; s = e)
    {
        float length = lengths[s];

        for (e = s + 1; e < strips && lengths[e] == length; ++e)
            ;
        if (length < 0.25f)
            continue;
        float t0 = (float)s / strips, t1 = (float)e / strips;
        float a = halfW * (2.0f * t0 - 1.0f), b = halfW * (2.0f * t1 - 1.0f);
        float ax = cx + rightX * a, az = nearZ + rightZ * a + shift;
        float bx = cx + rightX * b, bz = nearZ + rightZ * b + shift;
        float ua = u0 + (u1 - u0) * t0, ub = u0 + (u1 - u0) * t1;
        float vFar = v1 + (v0 - v1) * (length / cardLength);

        VoxelBuilder_Quad(reflections,
            &(VoxelVertex){ax, y, az, ua, v1, 1.0f},
            &(VoxelVertex){bx, y, bz, ub, v1, 1.0f},
            &(VoxelVertex){bx, y, bz + length, ub, vFar, 1.0f},
            &(VoxelVertex){ax, y, az + length, ua, vFar, 1.0f});
    }
}

/* The part of a cloud whose corner is (left, top) over the world's rectangle
 * (x0, z0)-(x1, z1), on the water at height y. */
static void EmitCloudPiece(VoxelBuilder *reflections, const VoxelSpriteSlot *slot, unsigned index,
                           float left, float top, float x0, float z0, float x1, float z1,
                           float y, float shift)
{
    unsigned baseX = (index % VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    unsigned baseY = (index / VOXEL_SPRITE_COLUMNS) * VOXEL_SPRITE_SLOT_DIM;
    float width = slot->width / VOXEL_PIXELS_PER_TILE, height = slot->height / VOXEL_PIXELS_PER_TILE;
    float u0, u1, v0, v1;

    x0 = fmaxf(x0, left);
    x1 = fminf(x1, left + width);
    z0 = fmaxf(z0, top);
    z1 = fminf(z1, top + height);
    if (x1 <= x0 || z1 <= z0)
        return;
    u0 = (baseX + slot->atlasWidth * (x0 - left) / width) / (float)VOXEL_SPRITE_ATLAS_W;
    u1 = (baseX + slot->atlasWidth * (x1 - left) / width) / (float)VOXEL_SPRITE_ATLAS_W;
    v0 = 1.0f - (baseY + slot->height * (z0 - top) / height) / (float)VOXEL_SPRITE_ATLAS_H;
    v1 = 1.0f - (baseY + slot->height * (z1 - top) / height) / (float)VOXEL_SPRITE_ATLAS_H;
    VoxelBuilder_Quad(reflections,
        &(VoxelVertex){x0, y, z0 + shift, u0, v0, 1.0f},
        &(VoxelVertex){x1, y, z0 + shift, u1, v0, 1.0f},
        &(VoxelVertex){x1, y, z1 + shift, u1, v1, 1.0f},
        &(VoxelVertex){x0, y, z1 + shift, u0, v1, 1.0f});
}

/*
 * A cloud of WEATHER_SUNNY_CLOUDS. The GBA draws it under the ground's
 * layer, so it shows only through the water, drifting over it: here it lies
 * on the water's cells alone, with the reflections, and in each only where
 * the GBA shows it (VoxelWorld_UnderGroundMask): not over a pond's grassy
 * rim or a puddle's corners. Rows alike are one band, each run of pixels in
 * it a quad. (left, top): its north-west corner in the world.
 */
static void EmitCloud(VoxelBuilder *reflections, const VoxelSpriteSlot *slot, unsigned index,
                      float left, float top)
{
    float right = left + slot->width / VOXEL_PIXELS_PER_TILE;
    float bottom = top + slot->height / VOXEL_PIXELS_PER_TILE;

    for (int z = (int)floorf(top); z < (int)ceilf(bottom); ++z)
        for (int x = (int)floorf(left); x < (int)ceilf(right); ++x)
        {
            uint16_t rows[16];
            float y, shift;

            if (!VoxelWorld_IsVisibleReflectiveSurface(x, z))
                continue;
            y = VoxelRelief_LiftAt((float)x + 0.5f, (float)z + 0.5f) + 0.035f;
            shift = VoxelRelief_ShiftAt((float)x + 0.5f, (float)z + 0.5f);
            if (!VoxelWorld_UnderGroundMask(x, z, rows))
            {
                EmitCloudPiece(reflections, slot, index, left, top,
                               (float)x, (float)z, (float)x + 1.0f, (float)z + 1.0f, y, shift);
                continue;
            }
            for (unsigned r0 = 0, r1; r0 < 16; r0 = r1)
            {
                uint16_t mask = rows[r0];

                for (r1 = r0 + 1; r1 < 16 && rows[r1] == mask; ++r1)
                    ;
                for (unsigned a = 0, b; a < 16; a = b)
                {
                    if (!(mask & (1u << a)))
                    {
                        b = a + 1;
                        continue;
                    }
                    for (b = a + 1; b < 16 && (mask & (1u << b)); ++b)
                        ;
                    EmitCloudPiece(reflections, slot, index, left, top,
                                   x + a / 16.0f, z + r0 / 16.0f, x + b / 16.0f, z + r1 / 16.0f, y, shift);
                }
            }
        }
}

/*
 * The clouds drift west for ever (UpdateCloudSprite), far off the map: the
 * GBA shows them because a sprite's place on the screen wraps, every 512
 * pixels across and 256 down. So a cloud is a lattice on the map, 32 cells
 * across by 16 down, laid wherever it meets the camera's view (wider and
 * deeper to the north than the GBA's screen).
 */
#define VOXEL_CLOUD_PERIOD_X 32.0f
#define VOXEL_CLOUD_PERIOD_Z 16.0f

static void EmitClouds(VoxelBuilder *reflections, const VoxelSpriteSlot *slot, unsigned index,
                       const VoxelCamera *camera, float left, float top)
{
    float width = slot->width / VOXEL_PIXELS_PER_TILE, height = slot->height / VOXEL_PIXELS_PER_TILE;
    float minX = camera->targetX - 16.0f, maxX = camera->targetX + 16.0f;
    float minZ = camera->targetZ - 20.0f, maxZ = camera->targetZ + 10.0f;

    left -= VOXEL_CLOUD_PERIOD_X * floorf((left + width - minX) / VOXEL_CLOUD_PERIOD_X);
    top -= VOXEL_CLOUD_PERIOD_Z * floorf((top + height - minZ) / VOXEL_CLOUD_PERIOD_Z);
    for (float z = top; z < maxZ; z += VOXEL_CLOUD_PERIOD_Z)
        for (float x = left; x < maxX; x += VOXEL_CLOUD_PERIOD_X)
            EmitCloud(reflections, slot, index, x, z);
}

/* ── Field effects ──────────────────────────────────────────────────────── */

/*
 * Every other sprite on the map: the Pokémon the player surfs on, grass
 * shaking under a step, a trainer's "!", splashes, sand piles. The GBA draws
 * them over the map at a screen position; here each one is a card like the
 * objects' own, in an atlas slot no object event is using.
 *
 * One drawn over an object belongs to it (the surf mon, the grass, the icon
 * over a head) and stands in that object's place, moved from it by as much as
 * on the GBA screen, just in front of it or just behind it as the GBA orders
 * the two. One drawn behind the object and below its feet is what the object
 * rides - the surf mon - and lifts it: the rider sits on it as on the GBA, and
 * the mon floats on the water instead of sinking under it. A sprite on its own
 * stands where its feet are drawn, placed from the player; a mark on the
 * ground lies on it (EmitDecal).
 *
 * Not here: object shadows and reflections, which this renderer draws its own
 * way; the weather, drawn over the view (ComposeVoxelOverlay); and sprites
 * placed on the screen rather than on the map (the mon shown for a field
 * move, the bird of Fly and its rider), drawn over the view too.
 */
bool8 CtrSprite_IsVoxelWeather(const struct Sprite *sprite);   /* sprite.c */
bool8 CtrSprite_IsVoxelCloud(const struct Sprite *sprite);     /* sprite.c */

#define VOXEL_EFFECTS_MAX VOXEL_SPRITE_SLOTS
/* How far an effect card sits in front of or behind the object it belongs to. */
#define VOXEL_EFFECT_DEPTH 0.04f
/* The surf mon lies on the water (the GBA draws it from above, an oval) and
 * its rider sits on its back this much over it, tiles. */
#define VOXEL_SURF_SEAT 0.04f
/* How high the mon's back stands over the water, for its shadow, tiles. */
#define VOXEL_SURF_BODY 0.12f

typedef struct
{
    bool drawn;
    bool hidden;                 /* behind his rock panel (StillRockDisguise): placed, not drawn */
    float worldX, worldZ;    /* the tile, world */
    int screenX;             /* GBA screen: centre, */
    int top, base, feet;     /* top edge, bottom edge, feet (no y2) */
    const struct Sprite *sprite;
    float rise;              /* onto what it rides */
    float deck;              /* up on a bridge's deck, tiles */
    float shade;
    bool outdoor;            /* casts a shadow */
} VoxelObjectCard;

typedef struct
{
    const struct Sprite *sprite;
    unsigned slot;
    int owner;               /* object index, or -1 */
    bool front, decal, tile;
    bool surf;               /* the surf mon: lying on the water, ridden */
    bool cloud;              /* a cloud, laid on the water (EmitCloud) */
    bool machine;            /* a healing machine's ball or screen (EmitMachineSprite) */
} VoxelEffectCard;

static bool IsTemplate(const struct SpriteTemplate *template, unsigned first, unsigned last)
{
    for (unsigned i = first; i <= last; ++i)
        if (template == gFieldEffectObjectTemplatePointers[i])
            return true;
    return false;
}

/* Grass that rustles where it was stepped on keeps that tile in its data
 * (field_effect_helpers.c: sX, sY) and stays there while its object walks on:
 * placed from the object, it floated in the object's plane, off its tile. */
static bool IsTileEffect(const struct SpriteTemplate *template)
{
    return template == gFieldEffectObjectTemplatePointers[FLDEFFOBJ_TALL_GRASS]
        || template == gFieldEffectObjectTemplatePointers[FLDEFFOBJ_LONG_GRASS];
}

static bool IsDecal(const struct SpriteTemplate *template)
{
    return template == gFieldEffectObjectTemplatePointers[FLDEFFOBJ_RIPPLE]
        || template == gFieldEffectObjectTemplatePointers[FLDEFFOBJ_SAND_FOOTPRINTS]
        || template == gFieldEffectObjectTemplatePointers[FLDEFFOBJ_DEEP_SAND_FOOTPRINTS]
        || template == gFieldEffectObjectTemplatePointers[FLDEFFOBJ_BIKE_TIRE_TRACKS];
}

/* wild_encounter.c, from the optional visible wild Pokemon (patch 0056);
 * without it no sprite is one. */
bool8 VisibleWild_IsSprite(u8 spriteId);

bool8 __attribute__((weak)) VisibleWild_IsSprite(u8 spriteId)
{
    (void)spriteId;
    return FALSE;
}

/*
 * Which effects get the slots the objects leave (VoxelSlots_Assign): only
 * those the camera can see, a visible wild Pokemon first and grass rustling
 * on its tile last, each kept in the slot it had. Taken in sprite order, a
 * route's grass and the effects of trainers far off the view filled the slots
 * first, which can starve wild Pokemon of slots as sprites come and go
 * (a possible contributor to #93). Wide of the 24 tiles the cards are cut at by as much as an effect's
 * placement can differ from this estimate.
 */
#define VOXEL_EFFECT_RANGE (VOXEL_CARD_RANGE + 2.0f)

static u8 EffectPriority(const struct Sprite *sprite, unsigned id)
{
    if (VisibleWild_IsSprite((u8)id))
        return VOXEL_SLOT_PRIORITY_WILD;
    if (IsTileEffect(sprite->template))
        return VOXEL_SLOT_PRIORITY_DECOR;
    return VOXEL_SLOT_PRIORITY_EFFECT;
}

/* Drawn over `object` on the GBA screen: sprites come first in OAM, and so
 * on top, by priority and then subpriority. */
static bool DrawnOver(const struct Sprite *sprite, const struct Sprite *object)
{
    if (sprite->oam.priority != object->oam.priority)
        return sprite->oam.priority < object->oam.priority;
    return sprite->subpriority <= object->subpriority;
}

static int SpriteHeight(const struct Sprite *sprite)
{
    int w, h;

    GetSpriteDimensions(sprite->oam.shape, sprite->oam.size, &w, &h);
    return h;
}

/* The object an effect is drawn over, or -1: its centre inside the object's
 * picture, the nearest to the object's middle. */
static int EffectOwner(const struct Sprite *sprite, const VoxelObjectCard *objects)
{
    int x = sprite->x + sprite->x2;
    int y = sprite->y + sprite->y2 + sprite->centerToCornerVecY + SpriteHeight(sprite) / 2;
    int best = -1, bestDistance = 0x7fff;

    for (unsigned i = 0; i < OBJECT_EVENTS_COUNT; ++i)
    {
        const VoxelObjectCard *object = &objects[i];
        int y2, distance;

        if (!object->drawn || abs(x - object->screenX) > 8)
            continue;
        y2 = object->sprite->y2;
        if (y < object->top + y2 || y > object->base + y2)
            continue;
        distance = abs(y - (object->top + object->base) / 2 - y2);
        if (distance < bestDistance)
        {
            best = (int)i;
            bestDistance = distance;
        }
    }
    return best;
}

#ifdef VOXEL_STANDIN_FIRST
/*
 * DLX-18: the people of the neighbouring maps. The game only loads the current map's object events, so the
 * next map's people appeared from nothing as the player crossed into it (in 3D its ground is in sight long
 * before). They are drawn here as they start - their spot, their first facing, standing - unless a flag
 * hides them, the same stand-ins the zoomed-out 2D view draws (wide_view.c AddNeighbourPeople); the real
 * ones take their place on the crossing. Their colours are the 2D view's copies (tinted for the time of
 * day and faded with the screen like any sprite's).
 */
extern int WideView_GhostPalette(u16 tag);
extern const struct ObjectEventGraphicsInfo *WideView_DisguiseInfo(const struct ObjectEventTemplate *t); /* POL-4 */
extern const u8 gInitialMovementTypeFacingDirections[];

typedef struct
{
    bool used;
    u8 mapGroup, mapNum, localId;
    u32 seen;
} VoxelStandInKey;

typedef struct
{
    bool drawn;
    float worldX, worldZ, shade;
    bool outdoor;
} VoxelStandInCard;

static VoxelStandInKey sStandInKeys[VOXEL_STANDIN_SLOTS];
static VoxelStandInCard sStandIns[VOXEL_STANDIN_SLOTS];
static u32 sStandInFrame;

/* The real object of that template is out already (a map just left keeps its people a while). */
static bool StandInIsLoaded(u8 localId, u8 mapNum, u8 mapGroup)
{
    for (unsigned i = 0; i < OBJECT_EVENTS_COUNT; ++i)
        if (gObjectEvents[i].active && gObjectEvents[i].localId == localId
         && gObjectEvents[i].mapNum == mapNum && gObjectEvents[i].mapGroup == mapGroup)
            return true;
    return false;
}

static int StandInSlot(u8 mapGroup, u8 mapNum, u8 localId)
{
    int free = -1;

    for (unsigned k = 0; k < VOXEL_STANDIN_SLOTS; ++k)
    {
        VoxelStandInKey *key = &sStandInKeys[k];

        if (key->used && key->mapGroup == mapGroup && key->mapNum == mapNum && key->localId == localId)
        {
            key->seen = sStandInFrame;
            return (int)k;
        }
        if (free < 0 && (!key->used || key->seen != sStandInFrame))
            free = (int)k;
    }
    if (free < 0)
        return -1;
    sStandInKeys[free].used = true;
    sStandInKeys[free].mapGroup = mapGroup;
    sStandInKeys[free].mapNum = mapNum;
    sStandInKeys[free].localId = localId;
    sStandInKeys[free].seen = sStandInFrame;
    sSlots[VOXEL_STANDIN_FIRST + free].valid = false;
    return free;
}

/* A stand-in's picture into its slot, from the graphics info itself (not VRAM). */
static bool RefreshStandIn(unsigned index, const struct ObjectEventGraphicsInfo *info, u32 frame, bool flipX,
                           int paletteNum, uint16_t *atlas)
{
    VoxelSpriteSlot *slot = &sSlots[index];
    const struct SpriteFrameImage *image = &info->images[frame];
    u32 size = Port_GetSpriteFrameSize(image->data, image->size);
    const u8 *tiles = Port_PeekSpriteFramePointer(image->data, size, 0);
    const u16 *palette = &gPlttBufferFaded[OBJ_PLTT_ID(paletteNum)];
    int w = info->width, h = info->height;
    u32 bytes = (u32)(w / 8) * (u32)(h / 8) * TILE_SIZE_4BPP;

    if (tiles == NULL || size < bytes || bytes > VOXEL_SPRITE_MAX_BYTES
     || !VoxelSlots_Fits((unsigned)w, (unsigned)h, false, VOXEL_SPRITE_SLOT_DIM, VOXEL_SPRITE_MAX_BYTES))
    {
        slot->valid = false;
        return false;
    }
    if (slot->valid && slot->width == w && slot->height == h && slot->flipX == flipX
     && slot->sourceBytes == bytes && memcmp(slot->source, tiles, bytes) == 0
     && memcmp(slot->palette, palette, 32) == 0)
        return false;
    slot->valid = true;
    slot->width = w;
    slot->height = h;
    slot->atlasWidth = (int)VoxelSlots_AtlasWidth((unsigned)w, VOXEL_SPRITE_SLOT_DIM);
    slot->color256 = false;
    slot->flipX = flipX;
    slot->flipY = false;
    slot->tileNum = 0xFFFF;
    slot->paletteNum = (u16)paletteNum;
    slot->extPalette = 0xFF;
    slot->shape = info->oam != NULL ? info->oam->shape : 0;
    slot->size = info->oam != NULL ? info->oam->size : 0;
    slot->sourceBytes = bytes;
    slot->paletteBytes = 32;
    memcpy(slot->source, tiles, bytes);
    memcpy(slot->palette, palette, 32);
    DecodeSlot(slot, index, atlas);
    /* The standing pose's feet, as an object's (StandingFootPad). */
    slot->footPadImages = info->images;
    slot->footPadExact = true;
    {
        const struct SpriteFrameImage *stand = &info->images[0];
        u32 standSize = Port_GetSpriteFrameSize(stand->data, stand->size);
        const u8 *standTiles = Port_PeekSpriteFramePointer(stand->data, standSize, 0);

        slot->footPad = standTiles != NULL && standSize >= bytes ? FootPadOf(standTiles, w, h) : 0;
        slot->standFootPad = slot->footPad;
    }
    return true;
}

/* The stand-ins' time this trip round the main loop (sdl2.c's stall log, "people nearby"; Brennan 2026-11-21 15:33).
 * (SDL's timer declared here: SDL.h does not build in this file) */
extern unsigned long long SDL_GetPerformanceCounter(void);
unsigned long long gVoxelStandInTicks;

/* WallyJourney_IsNpcAway for a stand-in, remembered for half a second (30 frames; longer kept a wrong answer
 * asked while a warp was still loading the map): it reads the clock (GetTimeOfDay,
 * the RTC) and the weather each call, and asking it for every neighbouring person every frame cost 22 ms a frame on
 * Brennan's PC (21g stall log, 2026-11-21 11:01: every second LAGGY, frame 28 ms) and 170 ms under wine. The answer
 * only changes with the hour or the weather. */
static bool StandInAway(const struct ObjectEventTemplate *t)
{
    static struct { const struct ObjectEventTemplate *t; uint32_t frame; bool away; } sMemo[4096];
    unsigned h = (unsigned)(((uint32_t)(uintptr_t)t * 2654435761u) >> 20), k = h; /* (high bits: templates are 24 bytes apart) */

    /* a few places on: two templates on one place took turns there every frame */
    for (unsigned probe = 0; probe < 8u; probe++)
    {
        unsigned q = (h + probe) & 4095u;

        if (sMemo[q].t == t || sMemo[q].t == NULL)
        {
            k = q;
            break;
        }
    }
    if (sMemo[k].t != t || sStandInFrame - sMemo[k].frame >= 30u)
    {
        /* (it also sets the game's clock globals as it reads the clock: put back as they were, so the frame
         * drawn sees the same time as the game frame it shows) */
        struct Time keepTime = gLocalTime;
        u8 keepTimeOfDay = gTimeOfDay;

        sMemo[k].t = t;
        sMemo[k].frame = sStandInFrame - (k * 7u % 30u); /* refreshes spread over the half second, not all in one frame */
        sMemo[k].away = WallyJourney_IsNpcAway(t);
        gLocalTime = keepTime;
        gTimeOfDay = keepTimeOfDay;
    }
    return sMemo[k].away;
}

/* Finds and decodes this frame's stand-ins near the camera; their slots are all claimed. */
static unsigned GatherStandIns(const VoxelCamera *camera, uint16_t *atlas, bool *claimed)
{
    static int sOff = -1, sAwayOff = -1;
    unsigned updates = 0;

    sStandInFrame++;
    for (unsigned k = 0; k < VOXEL_STANDIN_SLOTS; ++k)
    {
        claimed[VOXEL_STANDIN_FIRST + k] = true;
        sStandIns[k].drawn = false;
    }
    if (sOff < 0)
        sOff = getenv("WJPC_TEST_NO_GHOSTS") != NULL; // test aid: as before
    if (sOff)
        return 0;
    for (unsigned m = 1; m < VoxelWorld_InstanceCount(); ++m)
    {
        const VoxelMapInstance *inst = VoxelWorld_Instance(m);
        const struct MapHeader *header = inst->header;
        const struct MapEvents *ev = header != NULL ? header->events : NULL;

        if (ev == NULL || ev->objectEvents == NULL || inst->indoor)
            continue;
        for (u32 i = 0; i < ev->objectEventCount; ++i)
        {
            const struct ObjectEventTemplate *t = &ev->objectEvents[i];
            const struct ObjectEventGraphicsInfo *info;
            float worldX = (float)(inst->originX + t->x), worldZ = (float)(inst->originY + t->y);
            VoxelStandInCard *card;
            int k, pal;
            u8 dir;
            u32 frame;

            if (t->kind == OBJ_KIND_CLONE || (t->flagId != 0 && FlagGet(t->flagId)))
                continue;
            /* Brennan 2026-11-21 01:56 (images 8-9: three Mauville people seen from Route 110 "completely vanish the
             * moment you step north across the Mauville City border"): those were townsfolk gone home for the night
             * (WallyJourney_IsNpcAway: night, evening, rain). The live spawn (TrySpawnObjectEventTemplate) leaves
             * them out; their stand-ins here did not, so a neighbour showed people its own map has not got. The
             * stand-in now asks the same. WJPC_STANDIN_AWAY_OFF=1: as before. */
            if (sAwayOff < 0)
                sAwayOff = getenv("WJPC_STANDIN_AWAY_OFF") != NULL;
            if (!sAwayOff && StandInAway(t))
                continue;
            if (t->graphicsId == OBJ_EVENT_GFX_BERRY_TREE || t->graphicsId == OBJ_EVENT_GFX_LIGHT_SPRITE
             || (t->graphicsId & OBJ_EVENT_MON))
                continue;
            if (fabsf(worldX - camera->targetX) > VOXEL_CARD_RANGE
             || fabsf(worldZ - camera->targetZ) > VOXEL_CARD_RANGE)
                continue;
            if (StandInIsLoaded(t->localId, (u8)inst->mapNum, (u8)inst->mapGroup))
                continue;
            info = WideView_DisguiseInfo(t); /* POL-4: a hidden ninja is its disguise */
            if (info == NULL)
                info = GetObjectEventGraphicsInfo(Prism_TemplateGfx(t, (u8)inst->mapGroup, (u8)inst->mapNum)); /* Project Prism: a
                Bug Maniac's, Collector's or townsperson's own sprite, as when the map is loaded */
            if (info == NULL || info->images == NULL || info->compressed)
                continue;
            pal = WideView_GhostPalette(info->paletteTag);
            if (pal < 0)
                continue;
            k = StandInSlot((u8)inst->mapGroup, (u8)inst->mapNum, t->localId);
            if (k < 0)
                continue;
            dir = t->movementType < NUM_MOVEMENT_TYPES ? gInitialMovementTypeFacingDirections[t->movementType] : DIR_SOUTH;
            frame = info->inanimate ? 0 : dir == DIR_NORTH ? 1 : (dir == DIR_WEST || dir == DIR_EAST) ? 2 : 0;
            if (RefreshStandIn(VOXEL_STANDIN_FIRST + (unsigned)k, info, frame, dir == DIR_EAST && !info->inanimate,
                               pal, atlas))
                ++updates;
            if (!sSlots[VOXEL_STANDIN_FIRST + k].valid)
                continue;
            card = &sStandIns[k];
            card->drawn = true;
            card->worldX = worldX;
            card->worldZ = worldZ;
            card->shade = 1.0f;
            card->outdoor = true;
#if CTR_VOXEL_LIGHTING
            {
                float cx = worldX + 0.5f, cz = worldZ + 0.5f;

                VoxelLighting_SetFrame(VoxelRelief_Base(VoxelWorld_Instance(0)));
                card->shade = VoxelLighting_SampleAlone(cx, VoxelRelief_LiftAt(cx, cz) + 0.75f,
                                                        cz + VoxelRelief_ShiftAt(cx, cz));
            }
#endif
        }
    }
    /* Keys not seen this frame free their slots for others. */
    for (unsigned k = 0; k < VOXEL_STANDIN_SLOTS; ++k)
        if (sStandInKeys[k].used && sStandInKeys[k].seen != sStandInFrame)
        {
            sStandInKeys[k].used = false;
            sSlots[VOXEL_STANDIN_FIRST + k].valid = false;
        }
    return updates;
}
#endif

/*
 * POL-26b (Treston, 2026-11-15: lamps in 3D the 3DS way): the game's night-light sprites (UpdateLightSprite:
 * lamp balls, the Pokemon Center / Mart sign lights). The GBA draws them semi-transparent (OBJ blend,
 * Weather_SetBlendCoeffs(7, BASE_SHADOW_INTENSITY)); as solid cards they were flat yellow discs. Their cards go
 * to a builder of their own, drawn blended as the GBA blends them (voxel_gl.c), and every lamp ball also gets
 * Emerald 3DS's pool of light on the ground (voxel_sign.c LampGround). NULL: drawn with the other cards.
 */
static VoxelBuilder *sGlowBuilder, *sPoolBuilder, *sGlassBuilder;

void VoxelEntities_SetLampBuilders(VoxelBuilder *glows, VoxelBuilder *pools, VoxelBuilder *glass)
{
    sGlowBuilder = glows;
    sPoolBuilder = pools;
    sGlassBuilder = glass; /* the 3DS's lit lantern glass (VoxelSign_LanternGlass) */
}

/*
 * Audit step 5 (Brennan 2026-11-21 02:12, 240 fps): the people and their effects are emitted once a game frame; on
 * the refreshes between game frames (voxel_gl.c Voxel3D_Redraw) each is drawn part of the way from where it was
 * the frame before. Each emitted thing (an object, an effect) is a record: its vertices in the three builders and a
 * key (the object's slot and who is in it; an effect's sprite and its callback). Its move is the change of the
 * middle of its own vertices since the last game frame (so it holds whatever placed it); a move of half a tile or
 * more (a warp, a jump to another map's coordinates, a new picture size) is not eased.
 */
#define INTERP_RECORDS 256
typedef struct
{
    uint32_t key, who;
    unsigned v0, v1, s0, s1, r0, r1; // ranges in sprites, shadows, reflections
    float cx, cz;                    // the middle of its vertices
    float dx, dz;                    // its move since the last game frame
} InterpRecord;
static InterpRecord sInterp[2][INTERP_RECORDS];
static unsigned sInterpCount[2], sInterpCur;
static bool sInterpOpen;
static const VoxelBuilder *sInterpB[3];
/* game frames the moves are measured over (fast forward draws one of several: voxel_gl.c Voxel3D_SetDrawSpan): a
 * walker's or a bike's move over them is eased, half a tile a game frame or more is a jump */
static unsigned sInterpSpan = 1;

void VoxelEntities_SetDrawSpan(unsigned frames)
{
    sInterpSpan = frames < 1 ? 1 : frames;
}

static void InterpClose(void)
{
    InterpRecord *r;
    unsigned n = 0;
    float sx = 0.0f, sz = 0.0f;

    if (!sInterpOpen)
        return;
    sInterpOpen = false;
    r = &sInterp[sInterpCur][sInterpCount[sInterpCur]];
    r->v1 = sInterpB[0] != NULL ? sInterpB[0]->count : 0;
    r->s1 = sInterpB[1] != NULL ? sInterpB[1]->count : 0;
    r->r1 = sInterpB[2] != NULL ? sInterpB[2]->count : 0;
    for (unsigned k = r->v0; k < r->v1; k++, n++)
    {
        sx += sInterpB[0]->vertices[k].x;
        sz += sInterpB[0]->vertices[k].z;
    }
    if (n == 0)
        for (unsigned k = r->s0; k < r->s1; k++, n++)
        {
            sx += sInterpB[1]->vertices[k].x;
            sz += sInterpB[1]->vertices[k].z;
        }
    if (n == 0)
        for (unsigned k = r->r0; k < r->r1; k++, n++)
        {
            sx += sInterpB[2]->vertices[k].x;
            sz += sInterpB[2]->vertices[k].z;
        }
    if (n == 0)
        return; // nothing emitted: no record
    r->cx = sx / (float)n;
    r->cz = sz / (float)n;
    r->dx = r->dz = 0.0f;
    {
        const InterpRecord *prev = sInterp[sInterpCur ^ 1];

        for (unsigned i = 0; i < sInterpCount[sInterpCur ^ 1]; i++)
            if (prev[i].key == r->key && prev[i].who == r->who)
            {
                float dx = r->cx - prev[i].cx, dz = r->cz - prev[i].cz;
                float jump = 0.5f * (float)sInterpSpan;
                if (fabsf(dx) < jump && fabsf(dz) < jump)
                {
                    r->dx = dx;
                    r->dz = dz;
                }
                break;
            }
    }
    sInterpCount[sInterpCur]++;
}

static void InterpOpen(uint32_t key, uint32_t who)
{
    InterpRecord *r;

    InterpClose();
    if (sInterpCount[sInterpCur] >= INTERP_RECORDS)
        return;
    r = &sInterp[sInterpCur][sInterpCount[sInterpCur]];
    r->key = key;
    r->who = who;
    r->v0 = sInterpB[0] != NULL ? sInterpB[0]->count : 0;
    r->s0 = sInterpB[1] != NULL ? sInterpB[1]->count : 0;
    r->r0 = sInterpB[2] != NULL ? sInterpB[2]->count : 0;
    sInterpOpen = true;
}

/* (see-through: voxel_entities.h VoxelEntities_People) */
#define PEOPLE_MAX (OBJECT_EVENTS_COUNT + 32u)
static VoxelPersonCard sPeople[PEOPLE_MAX];
static unsigned sPeopleCount;

static void NotePerson(const VoxelBuilder *builder, unsigned first, uint32_t key, bool player)
{
    if (builder->count == first + 6 && sPeopleCount < PEOPLE_MAX)
        sPeople[sPeopleCount++] = (VoxelPersonCard){ first, key, player };
}

unsigned VoxelEntities_People(const VoxelPersonCard **people)
{
    *people = sPeople;
    return sPeopleCount;
}

/* Moves the vertices of this game frame's records `back` (0..1) of their move back towards where they were. */
void VoxelEntities_Interpolate(VoxelVertex *sprites, VoxelVertex *shadows, VoxelVertex *reflections, float back)
{
    const InterpRecord *rec = sInterp[sInterpCur];

    for (unsigned i = 0; i < sInterpCount[sInterpCur]; i++)
    {
        float ox = -rec[i].dx * back, oz = -rec[i].dz * back;

        if (ox == 0.0f && oz == 0.0f)
            continue;
        if (sprites != NULL)
            for (unsigned k = rec[i].v0; k < rec[i].v1; k++)
            {
                sprites[k].x += ox;
                sprites[k].z += oz;
            }
        if (shadows != NULL)
            for (unsigned k = rec[i].s0; k < rec[i].s1; k++)
            {
                shadows[k].x += ox;
                shadows[k].z += oz;
            }
        if (reflections != NULL)
            for (unsigned k = rec[i].r0; k < rec[i].r1; k++)
            {
                reflections[k].x += ox;
                reflections[k].z += oz;
            }
    }
}

unsigned VoxelEntities_Emit(VoxelBuilder *builder, uint16_t *atlas, const VoxelCamera *camera,
                            VoxelBuilder *shadows, VoxelBuilder *reflections)
{
    /* The billboards turn about the vertical axis to face the camera. With the
     * default yaw of 0 this is (1,0,0), the same plane the reference uses.
     * The card stands upright and the camera looks down on it, so on screen
     * its height comes out cos(pitch) short. That is made up half on each
     * side: the width comes down by sqrt(cos(pitch)) and the height goes up
     * by as much, so on screen both are sqrt(cos(pitch)) of the sprite's
     * (0.875 at 40 degrees). The proportions are the sprite's, and so is the
     * area on screen of the plain card. All of it off the width left the
     * characters small, all of it on the height big. Still upright, so it
     * sorts against walls as before. Shadow and reflection are the card's
     * own, so they take the same size. */
    float yawRad = camera->yaw * (3.14159265358979323846f / 180.0f);
    float narrow = sqrtf(cosf(camera->pitch * (3.14159265358979323846f / 180.0f)));
    float stretch;

    /* A card tilted to face the swoop's camera is seen square on: nothing
     * to make up (upright at a top-down pose it was a hair wide, seven tall). */
    sPeopleCount = 0;
    sDisguiseCount = 0; /* POL-48: noted again this frame */
    sDisguiseRockCount = 0;
    sInterpCur ^= 1;    /* (step 5: this frame's records; last frame's kept to measure the moves) */
    sInterpCount[sInterpCur] = 0;
    sInterpOpen = false;
    sInterpB[0] = builder;
    sInterpB[1] = shadows;
    sInterpB[2] = reflections;
    sLay = camera->lay;
    sEye[0] = camera->x, sEye[1] = camera->y, sEye[2] = camera->z;
    narrow = 1.0f + (narrow - 1.0f) * (1.0f - sLay);
    stretch = 1.0f / narrow;
    float rightX = cosf(yawRad) * narrow, rightZ = -sinf(yawRad) * narrow;
    /* Towards the camera, along the ground. */
    float towardX = sinf(yawRad), towardZ = cosf(yawRad);
    float pixel = stretch / VOXEL_PIXELS_PER_TILE;
    /* Static, not automatic: this runs in the VBlank handler. */
    static VoxelObjectCard objects[OBJECT_EVENTS_COUNT];
    static VoxelEffectCard effects[VOXEL_EFFECTS_MAX];
    /* Every sprite that could be an effect card this frame, before the
     * slots are handed out. */
    static VoxelEffectCard candidates[MAX_SPRITES];
    static VoxelSlotRequest requests[MAX_SPRITES];
    static bool objectSprite[MAX_SPRITES];
    static u16 objectTiles[OBJECT_EVENTS_COUNT];
    bool claimed[VOXEL_SPRITE_SLOTS] = {false};
    bool reset[VOXEL_SPRITE_SLOTS] = {false};
    unsigned objectTileCount = 0, effectCount = 0, candidateCount = 0, dropped;
    unsigned updates = 0;
    VoxelDoor doors[VOXEL_DOORS];
    sPlayerVertexFirst = -1;

    /* The lighting caches are the chunks' own, valid until the world
     * changes (ctr_voxel.c resets them then), so they are not reset here. */
#if !CTR_VOXEL_LIGHTING
    (void)shadows;
#endif
    memset(objectSprite, 0, sizeof(objectSprite));
    for (unsigned i = 0; i < OBJECT_EVENTS_COUNT; ++i)
    {
        const struct ObjectEvent *obj = &gObjectEvents[i];
        const struct Sprite *sprite;
        VoxelObjectCard *card = &objects[i];
        float worldX = 0.0f, worldZ = 0.0f;
        float shade = 1.0f;
        bool outdoor = false;

        card->drawn = false;
        if (!obj->active)
            continue;
        /* An object in use takes its slot back from any field effect. */
        claimed[i] = true;
        if (sSlotEffect[i] != 0)
        {
            sSlotEffect[i] = 0;
            sSlots[i].valid = false;
            sSlots[i].footPadImages = NULL;
        }
        if (obj->spriteId >= MAX_SPRITES)
            continue;
        sprite = &gSprites[obj->spriteId];
        objectSprite[obj->spriteId] = true;
        objectTiles[objectTileCount++] = sprite->oam.tileNum;
        /*
         * Not sprite->invisible: the game also sets that for an object that
         * has left the 2D field of view (offScreen), and the 3D camera sees
         * twice as far north. Only the object's own flag hides it here.
         */
        if (obj->invisible)
            continue;
        /* Carried on the screen instead of the map - the rider of Fly's
         * bird - it is drawn with the screen's sprites, over the view. */
        if (!sprite->coordOffsetEnabled)
            continue;

        GetObjectWorldPos(obj, sprite, &worldX, &worldZ);
        /* POL-48: hidden in a tree - the 3D tree is drawn instead (its disguise card is skipped below).
         * POL-50 (Brennan 2026-11-19 14:23: "Replace all cuttable trees region-wide with 3D voxel shrub/tree models
         * sitting cleanly on grass ground"): a cuttable tree standing (its first animation; Cut plays
         * ANIM_REMOVE_OBSTACLE, and that is the card as before). WJPC_CUT_TREE_CARD=1: the card. */
        if (StillTreeDisguise(obj) != NULL
         || ((obj->graphicsId == OBJ_EVENT_GFX_CUTTABLE_TREE || obj->graphicsId == OBJ_EVENT_GFX_CUTTABLE_TREE_FRLG) && sprite->animNum == 0 && DisguiseAsTree()
             && getenv("WJPC_CUT_TREE_CARD") == NULL))
        {
            NoteDisguiseTree(worldX, worldZ);
            continue;
        }
        card->hidden = false;
        if (StillRockDisguise(obj) != NULL)
        {
            if (DisguiseIsBoulder(obj->mapNum, obj->mapGroup))
            {
                NoteDisguiseRock(worldX, worldZ);
                continue;
            }
            card->hidden = true; /* (behind his panel: only the panel is drawn, placed by him) */
        }
        /* Object coordinates are map-local; the mesh is in world space. */
        if (VoxelWorld_InstanceCount() > 0)
        {
            const VoxelMapInstance *inst = VoxelWorld_Instance(0);

            worldX += (float)inst->originX;
            worldZ += (float)inst->originY;
        }
        /* Active events may be dozens of tiles beyond the camera, including
         * across map connections. They cannot appear in this view, and packing
         * them relative to the camera's tile overflows the 16-bit format. */
        if (fabsf(worldX - camera->targetX) > VOXEL_CARD_RANGE
         || fabsf(worldZ - camera->targetZ) > VOXEL_CARD_RANGE)
            continue;
        if (RefreshSlot(i, sprite, obj, atlas))
            ++updates;
        if (!sSlots[i].valid)
            continue;
        {
            const struct ObjectEventGraphicsInfo *info = GetObjectEventGraphicsInfo(obj->graphicsId);

            bool changed = sSlots[i].footPadImages != info->images;

            if (changed || !sSlots[i].footPadExact)
            {
                bool exact = true;
                int pad = info->images != NULL ? StandingFootPad(info, &sSlots[i], &exact) : 0;

                sSlots[i].footPadImages = info->images;
                /* A provisional pad is taken once, never from each frame of a
                 * walk: that would undo its bob. */
                if (changed || exact)
                    sSlots[i].standFootPad = pad;
                sSlots[i].footPadExact = exact;
            }
            sSlots[i].footPad = FrameFootPad(&sSlots[i], info, !obj->singleMovementActive && !obj->heldMovementActive);
        }
        /* POL-17: a berry plant shows its whole frame (its art is the plant, from the soil up), see BerryPlant */
        if (BerryPlant(obj->graphicsId))
        {
            sSlots[i].footPad = 0;
            sSlots[i].footPadExact = true;
        }
        card->deck = ObjectDeck(obj, worldX, worldZ);
#if CTR_VOXEL_LIGHTING
        {
            const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt((int)floorf(worldX + 0.5f),
                                                                   (int)floorf(worldZ + 0.5f));
            outdoor = inst != NULL && !inst->indoor;
            /* Where the card stands (EmitBillboard): on its cell's relief and
             * its map's base, and up on a bridge's deck, the light over the
             * deck, not under it. At 0.75 over the world's zero, a sprite on
             * a raised map or a mountain was sampled inside the rock and
             * drawn in its shadow. One sample, as ever: this runs every
             * frame. */
            if (outdoor)
            {
                float cx = worldX + 0.5f, cz = worldZ + 0.5f;

                VoxelLighting_SetFrame(VoxelRelief_Base(VoxelWorld_Instance(0)));
                shade = VoxelLighting_SampleAlone(cx, VoxelRelief_LiftAt(cx, cz) + 0.75f + card->deck,
                                             cz + VoxelRelief_ShiftAt(cx, cz) + card->deck);
            }
        }
#endif
        card->drawn = true;
        card->worldX = worldX;
        card->worldZ = worldZ;
        card->screenX = sprite->x + sprite->x2;
        /* A picture bigger than its OAM (PictureSize) is centred on the
         * sprite as its subsprites are: half the difference higher. */
        card->top = sprite->y + sprite->centerToCornerVecY
                  - (sSlots[i].height - SpriteHeight(sprite)) / 2;
        card->base = card->top + sSlots[i].height;
        card->feet = card->base - (sSlots[i].height - VisibleRows(&sSlots[i]));
        card->sprite = sprite;
        card->rise = 0.0f;
        card->shade = shade;
        card->outdoor = outdoor;
    }

    for (unsigned id = 0; id < MAX_SPRITES; ++id)
    {
        const struct Sprite *sprite = &gSprites[id];
        VoxelEffectCard *effect = &candidates[candidateCount];
        VoxelSlotRequest *request = &requests[candidateCount];
        const VoxelObjectCard *reference;
        unsigned t;
        int w, h;
        bool inRange = false, cloud, machine;

        /* sprite->invisible is honoured: an effect hidden on purpose (a
         * blinking one's off frames) is hidden here too. */
        machine = sprite->inUse && VoxelEntities_MachineSprite(sprite);
        if (!sprite->inUse || (sprite->invisible && !DisguiseShown(sprite)) || !(sprite->coordOffsetEnabled || machine)
         || objectSprite[id])
            continue;
        /* POL-48: a still tree disguise is the 3D tree its object noted */
        if (DisguiseAsTree() && sprite->callback == UpdateDisguiseFieldEffect && sprite->data[1] == FLDEFF_TREE_DISGUISE
         && DisguiseStateIsTree(sprite))
            continue;
        if (sprite->callback == UpdateDisguiseFieldEffect && sprite->data[1] == FLDEFF_MOUNTAIN_DISGUISE
         && DisguiseStateIsTree(sprite) && DisguiseIsBoulder((u8)sprite->data[3], (u8)sprite->data[4]))
            continue;
        cloud = CtrSprite_IsVoxelCloud(sprite);
        if (IsTemplate(sprite->template, FLDEFFOBJ_SHADOW_S, FLDEFFOBJ_SHADOW_XL)
         || (CtrSprite_IsVoxelWeather(sprite) && !cloud && !machine))
            continue;
        /* A reflection is a copy of its object's picture. */
        for (t = 0; t < objectTileCount && objectTiles[t] != sprite->oam.tileNum; ++t)
            ;
        if (t < objectTileCount)
            continue;
        GetSpriteDimensions(sprite->oam.shape, sprite->oam.size, &w, &h);
        if (w > (int)VOXEL_SPRITE_SLOT_DIM || h > (int)VOXEL_SPRITE_SLOT_DIM)
            continue;
        effect->sprite = sprite;
        effect->slot = 0;
        effect->surf = sprite->template == gFieldEffectObjectTemplatePointers[FLDEFFOBJ_SURF_BLOB];
        effect->cloud = cloud;
        effect->machine = machine;
        effect->decal = IsDecal(sprite->template) || cloud;
        effect->tile = IsTileEffect(sprite->template);
        /* A visible wild Pokemon stands on its own tile, never on an object:
         * a tile south of the player, owned by it, it sank under the ground. */
        effect->owner = effect->decal || effect->tile || machine || VisibleWild_IsSprite((u8)id)
                      ? -1 : EffectOwner(sprite, objects);
        effect->front = effect->owner < 0 || DrawnOver(sprite, objects[effect->owner].sprite);

        /* Where it will be drawn, near enough to tell whether the camera
         * can see it (the placement below). */
        reference = gPlayerAvatar.objectEventId < OBJECT_EVENTS_COUNT
                  ? &objects[gPlayerAvatar.objectEventId] : NULL;
        if (effect->tile)
        {
            float cx = (float)(sprite->data[1] - MAP_OFFSET) + 0.5f;
            float cz = (float)(sprite->data[2] - MAP_OFFSET) + 0.5f;

            if (VoxelWorld_InstanceCount() > 0)
            {
                cx += (float)VoxelWorld_Instance(0)->originX;
                cz += (float)VoxelWorld_Instance(0)->originY;
            }
            /* Long grass stands in 3D there (voxel_tree.c): its tuft hides
             * the walker, and the GBA's picture of it laid on the new floor
             * was a patch of the old drawing. */
            if (sprite->template == gFieldEffectObjectTemplatePointers[FLDEFFOBJ_LONG_GRASS]
             && VoxelTree_PartAt((int)floorf(cx), (int)floorf(cz)) == VOXEL_TREE_GRASS)
                continue;
            inRange = fabsf(cx - camera->targetX) <= VOXEL_EFFECT_RANGE
                   && fabsf(cz - camera->targetZ) <= VOXEL_EFFECT_RANGE;
        }
        else if (effect->owner >= 0 && !effect->surf)
        {
            /* On a drawn object: that one is in sight. */
            inRange = true;
        }
        else if (reference != NULL && reference->drawn)
        {
            int base = sprite->y + sprite->centerToCornerVecY + h;
            float cx = reference->worldX + 0.5f
                     + (sprite->x + sprite->x2 - reference->screenX) / VOXEL_PIXELS_PER_TILE;
            float cz = reference->worldZ + 0.5f + (base - reference->base) / VOXEL_PIXELS_PER_TILE;

            inRange = fabsf(cx - camera->targetX) <= VOXEL_EFFECT_RANGE
                   && fabsf(cz - camera->targetZ) <= VOXEL_EFFECT_RANGE;
        }
        /* A cloud is everywhere its lattice repeats it (EmitClouds). */
        if (cloud || machine)
            inRange = true;
        request->id = (uint8_t)id;
        request->priority = EffectPriority(sprite, id);
        request->inRange = inRange;
        request->slot = -1;
        ++candidateCount;
    }

#ifdef VOXEL_STANDIN_FIRST
    {
        unsigned long long t0 = SDL_GetPerformanceCounter();
        updates += GatherStandIns(camera, atlas, claimed);
        gVoxelStandInTicks += SDL_GetPerformanceCounter() - t0;
    }
#endif
    /* All but the door's slot. */
    dropped = VoxelSlots_Assign(requests, candidateCount, sSlotEffect, claimed, reset,
                                VOXEL_DOOR_SLOT, OBJECT_EVENTS_COUNT);
    if (dropped > 0)
    {
        /* Not drawn this frame: logged, at most every ten seconds. */
        static uint32_t sLastFull;

        if (sLastFull == 0 || gMain.vblankCounter1 - sLastFull >= 600)
        {
            sLastFull = gMain.vblankCounter1 ? gMain.vblankCounter1 : 1;
            CtrLog_Write(CTR_LOG_VIDEO, "VOXEL sprite slots full: %u in sight left out, lowest priority first",
                         dropped);
        }
    }
    for (unsigned s = 0; s < VOXEL_SPRITE_SLOTS; ++s)
    {
        if (!reset[s])
            continue;
        sSlots[s].valid = false;
        sSlots[s].footPad = 0;
        sSlots[s].standFootPad = 0;
        sSlots[s].footPadImages = NULL;
    }
    /* In sprite order, as they were drawn before. */
    for (unsigned c = 0; c < candidateCount && effectCount < VOXEL_EFFECTS_MAX; ++c)
    {
        VoxelEffectCard *effect = &effects[effectCount];

        if (requests[c].slot < 0)
            continue;
        *effect = candidates[c];
        effect->slot = (unsigned)requests[c].slot;
        /* Behind its object and below its feet: what the object rides. Only
         * the surf mon is ridden; grass behind a walker's feet, as it steps
         * onto or off a tile of it, lifted the walker a moment. The mon is
         * seen from above, an oval on the water: stood up as a card it was a
         * wall with the rider perched on top of it, in the air. It lies on
         * the water instead (a decal placed from the player, bobbing as the
         * GBA bobs it) and the rider sits just over its back. */
        if (effect->surf)
        {
            if (effect->owner >= 0 && !effect->front && VOXEL_SURF_SEAT > objects[effect->owner].rise)
                objects[effect->owner].rise = VOXEL_SURF_SEAT;
            effect->decal = true;
            effect->owner = -1;
            effect->front = true;
        }
        ++effectCount;
    }
    /* Slots neither an object nor an effect wants this frame. */
    for (unsigned s = 0; s < VOXEL_SPRITE_SLOTS; ++s)
    {
        if (claimed[s]) continue;
        sSlotEffect[s] = 0;
        sSlots[s].valid = false;
    }

    if (FindDoors(doors, atlas))
        ++updates;
    for (unsigned d = 0; d < VOXEL_DOORS; ++d)
        EmitDoor(builder, &doors[d]);
    for (unsigned i = 0; i < OBJECT_EVENTS_COUNT; ++i)
    {
        VoxelObjectCard *card = &objects[i];
        float rise, dusk;

        InterpClose();
        if (!card->drawn || card->hidden)
            continue;
        InterpOpen(0x10000u | i, (uint32_t)gObjectEvents[i].localId | (uint32_t)gObjectEvents[i].mapNum << 8
                                 | (uint32_t)gObjectEvents[i].mapGroup << 16 | (uint32_t)gObjectEvents[i].graphicsId << 24);
        /* Through an open door: gone, shadow and all. */
        dusk = DoorLight(doors, card->worldX + 0.5f, card->worldZ + 0.5f);
        if (dusk <= 0.0f)
            continue;
        /* Riding: up and down with what it rides, as the GBA bobs both. */
        rise = card->rise > 0.0f ? card->rise - card->sprite->y2 * pixel : 0.0f;
        /* Jumping: the arc the GBA draws, over a shadow left on the ground. */
        if (IsJumping(&gObjectEvents[i], card->sprite))
            rise -= card->sprite->y2 * pixel;
#if CTR_VOXEL_LIGHTING
        /* Riding, it is off the ground: its shadow falls from its feet,
         * moved along the sun by how high they are, onto the water past
         * the mon's back. */
        if (shadows != NULL && card->outdoor)
            EmitCastShadow(shadows, &sSlots[i], i, card->worldX, card->worldZ, rightX, rightZ,
                           stretch, card->shade, card->rise > 0.0f ? rise : 0.0f, card->deck);
#endif
        if (reflections != NULL && gObjectEvents[i].hasReflection)
            EmitReflection(reflections, &sSlots[i], i, card->worldX, card->worldZ,
                           rightX, rightZ, stretch);
        unsigned first = builder->count;
        /* POL-49 (Brennan 2026-11-19 14:23: "Convert all Berry seeds and early sprouts across the entire region into
         * small 3D voxel models centered naturally inside the dirt soil patches"): a berry plant planted or just
         * sprouted is a mound of its own drawing (as the rocks, POL-22), where its card stood (POL-17's spot, the
         * soil's middle). WJPC_BERRY_SEED_CARD=1: the card. */
        if (SeedMound(&gObjectEvents[i]) && card->deck <= 0.0f)
        {
            /* Q11 (Brennan 2026-11-20 12:27: "make sure the seeds are 3D models sitting in the middle of the dirt
             * as if they would be planted naturally"): centred in its soil cell, as the rocks' mounds are - not on
             * the cell's south edge where the taller plants' cards stand (VOXEL_BERRY_STAND).
             * WJPC_BERRY_SEED_EDGE=1: on the south edge as before. */
            EmitMound(builder, &sSlots[i], i, card->worldX + 0.5f,
                      card->worldZ + BerrySeedZ(), rise,
                      rightX, rightZ, card->shade * dusk);
            continue;
        }
        if (PlantModel(&gObjectEvents[i]) && card->deck <= 0.0f)
        {
            /* (as tall on screen as its card: stretched up as the cards are for the camera's pitch) */
            /* Brennan 2026-11-21 01:56 (Route 121 east: "the 3D Berry plants ... are shifted slightly north (up)
             * out of the center of the brown dirt soil patch. Center all 3D Berry models squarely in the middle"):
             * a plant two tiles tall standing on its cell's middle reads as standing on the soil's north half (its
             * leaves cover the soil behind). It stands where the seeds' mounds do (BerrySeedZ, Q11: "the middle of
             * the dirt" as Brennan saw it). WJPC_BERRY_PLANT_Z=z: elsewhere in the cell (tests). */
            static float sPlantZ = -1.0f;
            if (sPlantZ < 0.0f)
                sPlantZ = getenv("WJPC_BERRY_PLANT_Z") ? (float)atof(getenv("WJPC_BERRY_PLANT_Z")) : BerrySeedZ();
            EmitVoxelPlant(builder, &sSlots[i], i, card->worldX + 0.5f, card->worldZ + sPlantZ, rise,
                           rightX, rightZ, stretch, card->shade * dusk);
            continue;
        }
        if (TriangleObject(gObjectEvents[i].graphicsId)
            && EmitTriangle(builder, &sSlots[i], i, card->worldX + 0.5f, card->worldZ + 0.5f, rise, card->shade * dusk))
            continue;
        if (FerryObject(gObjectEvents[i].graphicsId)
            && EmitFerry(builder, &sSlots[i], i, card->worldX + 0.5f, card->worldZ + 0.5f, rise, card->shade * dusk))
            continue;
        if (BallObject(gObjectEvents[i].graphicsId) && card->deck <= 0.0f
            && EmitBall(builder, &sSlots[i], i, card->worldX + 0.5f, card->worldZ + 0.5f, rise,
                        rightX, rightZ, card->shade * dusk))
            continue;
        if (MoundObject(gObjectEvents[i].graphicsId) && card->deck <= 0.0f)
        {
            EmitMound(builder, &sSlots[i], i, card->worldX + 0.5f, card->worldZ + 0.5f, rise,
                      rightX, rightZ, card->shade * dusk);
            continue;
        }
        EmitBillboard(builder, &sSlots[i], i, card->worldX + 0.5f,
                      card->worldZ + (BerryPlant(gObjectEvents[i].graphicsId) ? VOXEL_BERRY_STAND : 0.5f),
                      0.0f, 0.0f, rise, card->deck, rightX, rightZ, stretch, card->shade * dusk, 1.0f);
        if (i == gPlayerAvatar.objectEventId && builder->count == first + 6)
            sPlayerVertexFirst = (int)first;
        if (!BerryPlant(gObjectEvents[i].graphicsId))
            NotePerson(builder, first, 0x40000000u | (uint32_t)gObjectEvents[i].localId | (uint32_t)gObjectEvents[i].mapNum << 8
                                       | (uint32_t)gObjectEvents[i].mapGroup << 16 | (uint32_t)i << 24,
                       i == gPlayerAvatar.objectEventId);
    }
    InterpClose();
#ifdef VOXEL_STANDIN_FIRST
    for (unsigned k = 0; k < VOXEL_STANDIN_SLOTS; ++k)
    {
        const VoxelStandInCard *card = &sStandIns[k];
        unsigned slot = VOXEL_STANDIN_FIRST + k;
        float dusk;

        if (!card->drawn)
            continue;
        dusk = DoorLight(doors, card->worldX + 0.5f, card->worldZ + 0.5f);
        if (dusk <= 0.0f)
            continue;
#if CTR_VOXEL_LIGHTING
        if (shadows != NULL && card->outdoor)
            EmitCastShadow(shadows, &sSlots[slot], slot, card->worldX, card->worldZ, rightX, rightZ,
                           stretch, card->shade, 0.0f, 0.0f);
#endif
        {
            const unsigned first = builder->count;

            EmitBillboard(builder, &sSlots[slot], slot, card->worldX + 0.5f, card->worldZ + 0.5f,
                          0.0f, 0.0f, 0.0f, 0.0f, rightX, rightZ, stretch, card->shade * dusk, 1.0f);
            NotePerson(builder, first, 0x80000000u | slot, false);
        }
    }
#endif

    for (unsigned e = 0; e < effectCount; ++e)
    {
        const VoxelEffectCard *effect = &effects[e];
        const struct Sprite *sprite = effect->sprite;
        const VoxelObjectCard *reference;
        int h, x, base;

        InterpOpen((uint32_t)(uintptr_t)sprite, (uint32_t)(uintptr_t)sprite->callback);

        if (RefreshSlot(effect->slot, sprite, NULL, atlas))
            ++updates;
        if (!sSlots[effect->slot].valid)
            continue;
        {
            s16 gx, gy;
            u8 arms[8];
            float turn;

            if (GateSprite(sprite, &gx, &gy, arms, &turn))
            {
                float shade = gPlayerAvatar.objectEventId < OBJECT_EVENTS_COUNT && objects[gPlayerAvatar.objectEventId].drawn
                            ? objects[gPlayerAvatar.objectEventId].shade : 1.0f;

                EmitGate(builder, &sSlots[effect->slot], effect->slot, gx, gy, arms, turn, shade);
                continue;
            }
        }
        h = sSlots[effect->slot].height;
        x = sprite->x + sprite->x2;
        base = sprite->y + sprite->centerToCornerVecY + h;
        if (sprite->callback == UpdateLightSprite && sGlowBuilder != NULL)
        {
            /* POL-26b: placed as a card on its own is (below), into the glow builder. A lamp ball's pool goes on
             * the ground of the lamp's post (sLightXPos / sLightYPos, map coordinates: the light object is on
             * the lamp's head tile, the post one tile south; the 3DS centres its pool on the post). */
            bool ball = sprite->data[5] == LIGHT_TYPE_BALL && VoxelWorld_InstanceCount() > 0;
            float px = 0.0f, pz = 0.0f;

            reference = gPlayerAvatar.objectEventId < OBJECT_EVENTS_COUNT
                      ? &objects[gPlayerAvatar.objectEventId] : NULL;
            if (reference == NULL || !reference->drawn)
                continue;
            if (ball)
            {
                px = (float)(sprite->data[6] - MAP_OFFSET + VoxelWorld_Instance(0)->originX) + 0.5f;
                pz = (float)(sprite->data[7] - MAP_OFFSET + VoxelWorld_Instance(0)->originY) + 1.5f;
            }
            {
                float cx = reference->worldX + 0.5f + (x - reference->screenX) / VOXEL_PIXELS_PER_TILE;
                float cz = reference->worldZ + 0.5f + (base - reference->base) / VOXEL_PIXELS_PER_TILE;
                float rise = -sprite->y2 * pixel;

                if (fabsf(cx - camera->targetX) > VOXEL_CARD_RANGE || fabsf(cz - camera->targetZ) > VOXEL_CARD_RANGE)
                    continue;
                float gx, gy, gz;
                const VoxelMapInstance *lampInst = ball ? VoxelWorld_GetInstanceAt((int)floorf(px), (int)floorf(pz)) : NULL;

                /* Treston, 2026-11-15: "The lights look like it's behind the lamp in 3d". Placed from the screen,
                 * the glow's card stood about half a tile north of the lamp and up-left of its head, the lamp's
                 * 3D model in front of it. The lamp is Emerald 3DS's lantern (sign data): the glow stands just in
                 * front of it, centred where the 2D game centres it on the lamp's head (then: "Still doesn't look
                 * good, maybe it's too low ... look at how the 2D looks"), and the lantern's glass is lit as the
                 * 3DS lights it (VoxelSign_LanternGlass), as the 2D lamp's glass turns yellow at night. */
                if (ball && VoxelSign_LanternGlass(lampInst, (int)floorf(px), (int)floorf(pz), &gx, &gy, &gz, sGlassBuilder))
                {
                    /* the card shows the slot's top VisibleRows rows, its bottom at the lift; the glow's middle
                     * is the sprite's middle row, (rows - height / 2) pixels above that bottom */
                    float above = (VisibleRows(&sSlots[effect->slot]) - sSlots[effect->slot].height * 0.5f)
                                * pixel * SpriteScale(sprite);
                    float front = gz + 0.05f;

                    EmitBillboard(sGlowBuilder, &sSlots[effect->slot], effect->slot, gx, front, 0.0f, 0.0f,
                                  gy - VoxelRelief_LiftAt(gx, front) - above, 0.0f, rightX, rightZ, stretch,
                                  1.0f, SpriteScale(sprite));
                }
                else
                {
                    /* No 3DS lantern there: placed from the screen, moved a tile straight towards the camera
                     * (along the line of sight a card keeps its place on the screen, a few % bigger). */
                    float cy = VoxelRelief_LiftAt(cx, cz) + rise + sSlots[effect->slot].height * pixel * 0.5f;
                    float dx = camera->x - cx, dy = camera->y - cy, dz = camera->z - cz;
                    float len = sqrtf(dx * dx + dy * dy + dz * dz);
                    float d = len > 2.0f ? 1.0f / len : 0.0f;

                    EmitBillboard(sGlowBuilder, &sSlots[effect->slot], effect->slot, cx, cz, dx * d, dz * d,
                                  rise + dy * d, reference->deck, rightX, rightZ, stretch, 1.0f, SpriteScale(sprite));
                }
            }
            if (ball && sPoolBuilder != NULL)
            {
                const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt((int)floorf(px), (int)floorf(pz));

                VoxelSign_LampPool(sPoolBuilder, inst, px, pz);
            }
            continue;
        }
        if (effect->machine)
        {
            reference = gPlayerAvatar.objectEventId < OBJECT_EVENTS_COUNT
                      ? &objects[gPlayerAvatar.objectEventId] : NULL;
            if (reference != NULL && reference->drawn)
                EmitMachineSprite(builder, &sSlots[effect->slot], effect->slot, sprite, reference->worldX,
                                  reference->worldZ, rightX, rightZ, reference->shade);
            continue;
        }
        if (effect->cloud)
        {
            /* Placed from the player as a decal is: its picture's bottom
             * edge 8 px under the middle of the player's tile. */
            reference = gPlayerAvatar.objectEventId < OBJECT_EVENTS_COUNT
                      ? &objects[gPlayerAvatar.objectEventId] : NULL;
            if (reflections != NULL && reference != NULL && reference->drawn)
                EmitClouds(reflections, &sSlots[effect->slot], effect->slot, camera,
                           reference->worldX + 0.5f
                               + (x - reference->screenX) / VOXEL_PIXELS_PER_TILE
                               - sSlots[effect->slot].width / VOXEL_PIXELS_PER_TILE * 0.5f,
                           reference->worldZ + 0.5f
                               + (base - h - (reference->base - 8)) / VOXEL_PIXELS_PER_TILE);
            continue;
        }
        if (effect->tile)
        {
            /* Lying on its own tile over the ground's drawing of it, which it
             * animates: stood up as a card it read as a flat picture on top
             * of the tile instead of the tile itself. */
            float cx = (float)(sprite->data[1] - MAP_OFFSET) + 0.5f;
            float cz = (float)(sprite->data[2] - MAP_OFFSET) + 0.5f;
            float shade = 1.0f;

            if (gPlayerAvatar.objectEventId < OBJECT_EVENTS_COUNT
             && objects[gPlayerAvatar.objectEventId].drawn)
                shade = objects[gPlayerAvatar.objectEventId].shade;

            if (VoxelWorld_InstanceCount() > 0)
            {
                cx += (float)VoxelWorld_Instance(0)->originX;
                cz += (float)VoxelWorld_Instance(0)->originY;
            }
            if (fabsf(cx - camera->targetX) > VOXEL_CARD_RANGE || fabsf(cz - camera->targetZ) > VOXEL_CARD_RANGE)
                continue;
            EmitDecal(builder, &sSlots[effect->slot], effect->slot, cx, cz, 0.0f, shade);
            continue;
        }
        if (effect->owner >= 0)
        {
            const VoxelObjectCard *object = &objects[effect->owner];
            float depth = effect->front ? VOXEL_EFFECT_DEPTH : -VOXEL_EFFECT_DEPTH;
            float along = (x - object->screenX) / VOXEL_PIXELS_PER_TILE;
            /* The owner's feet on the ground, lifted by what it rides. */
            float rise = object->rise + (object->feet - base - sprite->y2) * pixel;

            EmitBillboard(builder, &sSlots[effect->slot], effect->slot,
                          object->worldX + 0.5f, object->worldZ + 0.5f,
                          rightX * along + towardX * depth, rightZ * along + towardZ * depth,
                          rise, object->deck, rightX, rightZ, stretch, object->shade, SpriteScale(sprite));
            continue;
        }
        /* On its own: placed from the player, whose feet are on the centre of
         * its tile and whose picture ends at the tile's bottom edge. */
        reference = gPlayerAvatar.objectEventId < OBJECT_EVENTS_COUNT
                  ? &objects[gPlayerAvatar.objectEventId] : NULL;
        if (reference == NULL || !reference->drawn)
            continue;
        {
            float cx = reference->worldX + 0.5f + (x - reference->screenX) / VOXEL_PIXELS_PER_TILE;
            float cz;

            if (effect->decal)
            {
                /* Its middle on the ground: a tile's middle is 8 px above
                 * its bottom edge. */
                cz = reference->worldZ + 0.5f
                   + (base - h / 2 - (reference->base - 8)) / VOXEL_PIXELS_PER_TILE;
                if (fabsf(cx - camera->targetX) > VOXEL_CARD_RANGE || fabsf(cz - camera->targetZ) > VOXEL_CARD_RANGE)
                    continue;
                if (effect->surf)
                {
                    /* Up and down with the GBA's bob, its rider with it. */
                    float lift = sprite->y2 < 0 ? -sprite->y2 * pixel : 0.0f;

                    /* Under its rider as the GBA draws the two: the rider's
                     * feet a little in front of the oval's middle. Placed as
                     * ground, it lay 8 px south of that - the rider's card
                     * stands on its tile's middle, where the GBA draws feet
                     * at the tile's bottom edge - and the rider sat on its
                     * back rim instead. */
                    cz -= 8.0f / VOXEL_PIXELS_PER_TILE;

                    EmitDecal(builder, &sSlots[effect->slot], effect->slot, cx, cz, lift,
                              reference->shade);
#if CTR_VOXEL_LIGHTING
                    if (shadows != NULL && reference->outdoor)
                        EmitDecalShadow(shadows, &sSlots[effect->slot], effect->slot, cx, cz,
                                        lift + VOXEL_SURF_BODY, reference->shade);
#endif
                    continue;
                }
                EmitDecal(builder, &sSlots[effect->slot], effect->slot, cx, cz, 0.0f, reference->shade);
                continue;
            }
            cz = reference->worldZ + 0.5f + (base - reference->base) / VOXEL_PIXELS_PER_TILE;
            if (fabsf(cx - camera->targetX) > VOXEL_CARD_RANGE || fabsf(cz - camera->targetZ) > VOXEL_CARD_RANGE)
                continue;
            EmitBillboard(builder, &sSlots[effect->slot], effect->slot, cx, cz, 0.0f, 0.0f,
                          -sprite->y2 * pixel, reference->deck, rightX, rightZ, stretch,
                          reference->shade, SpriteScale(sprite));
        }
    }
    InterpClose();
    return updates;
}
