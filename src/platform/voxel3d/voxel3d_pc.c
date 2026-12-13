// Wally's Journey PC: what Emerald 3DS's voxel modules expect from their 3DS port, done the PC way.
// The modules themselves are Emerald 3DS's (CC BY-NC-SA 4.0, see NOTICE.md); this file is ours.
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include "global.h"
#include "fieldmap.h"
#include "sprite.h"
#include "palette.h"
#include "3ds_video.h"
#include "port_platform.h"
#include "3ds_field_view.h"
#include "3ds_platform.h"

extern const struct MapLayout *const gMapLayouts[];
u16 WideView_NearestBorderMetatile(s32 gx, s32 gy);

void Voxel3D_Log(const char *fmt, ...)
{
    static int on = -1;
    va_list ap;

    if (on < 0)
        on = getenv("WJPC_VOXEL_LOG") != NULL;
    if (!on)
        return;
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    if (fmt[0] != '\0' && fmt[strlen(fmt) - 1] != '\n')
        fputc('\n', stderr);
}

uint32_t CtrVideo_Texel(unsigned x, unsigned y, unsigned width)
{
    unsigned morton = (x & 1) | ((y & 1) << 1) | ((x & 2) << 1)
                    | ((y & 2) << 2) | ((x & 4) << 2) | ((y & 4) << 3);
    return ((y / 8) * (width / 8) + x / 8) * 64 + morton;
}

uint32_t CtrVideo_RGBA8(uint16_t color, bool opaque)
{
    unsigned r = color & 31, g = (color >> 5) & 31, b = (color >> 10) & 31;
    r = (r << 3) | (r >> 2);
    g = (g << 3) | (g >> 2);
    b = (b << 3) | (b >> 2);
    return (r << 24) | (g << 16) | (b << 8) | (opaque ? 255 : 0);
}

uint16_t CtrVideo_RGBA5551(uint16_t color)
{
    return ((color & 31) << 11) | ((color & 0x3e0) << 1) | ((color >> 9) & 0x3e) | 1;
}

unsigned CtrVideo_ObjTile(unsigned base, unsigned x, unsigned y, unsigned width, bool color256, bool mapping1d)
{
    unsigned units = color256 ? 2 : 1;
    if (color256)
        base &= ~1u;
    return (base + y * (mapping1d ? width / 8 * units : 32) + x * units) & (TOTAL_OBJ_TILE_COUNT - 1);
}

const uint16_t *CtrVideo_ExtPalette(unsigned index)
{
    // OBJ palettes as shown (fades included): the second half of palette RAM.
    return (const uint16_t *)(PLTT + 0x200) + 16 * (index & (OBJ_PALETTE_COUNT - 1));
}

bool CtrVideo_InBattle(void)
{
    return FALSE;
}

// The PC doesn't keep asset sizes: "big enough". A compressed asset says its own size in its
// header; an uncompressed tileset is clamped to the tile area it fills (voxel_world.c).
u32 Port_GetAssetSizeExact(const void *p)
{
    return p != NULL ? 0x01000000u : 0;
}

const struct MapLayout *Port_GetMapLayoutById(u16 id)
{
    return id == 0 ? NULL : gMapLayouts[id - 1];
}

// POL-47 (voxel_relief.c DetectFlights): a layout cell's metatile id, -1 outside it / no layout
int Port_LayoutMetatile(int id, int x, int y)
{
    const struct MapLayout *l = id <= 0 ? NULL : gMapLayouts[id - 1];

    if (l == NULL || l->map == NULL || x < 0 || y < 0 || x >= l->width || y >= l->height)
        return -1;
    return l->map[y * l->width + x] & MAPGRID_METATILE_ID_MASK;
}

// POL-51 (Brennan 2026-11-19 14:23, Mt Pyre summit's bottom stairs): a stair drawn by a secondary tileset - its id
// means other art on other tile sets, so it is asked with the layout's own. Facility (Mt Pyre summit): 330, 331.
extern const struct Tileset gTileset_Facility;
extern const struct Tileset gTileset_MeteorFalls;
extern const struct Tileset gTileset_Lavaridge;
extern const struct Tileset gTileset_RusturfTunnel;
extern const struct Tileset gTileset_Sootopolis;
extern const struct Tileset gTileset_Pacifidlog;
extern const struct Tileset gTileset_Cave;
/* Project QA (Brennan's Hoenn 3D review, 2026-12-02/03: Mt Chimney "stairs not 3D"): the layouts whose stairs are laid
 * as Jagged Pass's (Brennan 2026-11-27 02:19 "yes i like them and only on jagged pass for now" - the review is his
 * asking for this one): Jagged Pass 292 and Mt Chimney 136 - the same Lavaridge flights (0x2AF). (Magma Hideout's, a
 * cave, are laid as the caves' stairs: voxel_mesh_builder.c CaveStairCell.) WJPC_CHIMNEY_STAIRS_UPRIGHT=1: only
 * Jagged Pass, as before. */
bool Port_LayoutJaggedStairs(int id)
{
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_CHIMNEY_STAIRS_UPRIGHT") != NULL;
    /* (Sootopolis 8: recessed as the outdoor flights its stairs were dark slots in the white rock - laid as these) */
    /* (Route 116, 32: Brennan 2026-12-03 on the fixes page, "Stairs here need fixed." - its two flights up the
     * mountain, one a dark slot; laid as the Jagged Pass stairs he OK'd for Chimney and Sootopolis ("Yes go ahead.").
     * WJPC_ROUTE116_STAIRS_OLD=1: as before) */
    static int sR116Old = -1;
    if (sR116Old < 0)
        sR116Old = getenv("WJPC_ROUTE116_STAIRS_OLD") != NULL;
    /* (Safari Zone Southwest, 240: its flight up to the pond sank its whole climb into the rise, a dark slot -
     * Brennan's "Stairs that aren't 3D", 2026-12-03 13:36. WJPC_SAFARI_SW_STAIRS_OLD=1: as before) */
    static int sSwOld = -1;
    if (sSwOld < 0)
        sSwOld = getenv("WJPC_SAFARI_SW_STAIRS_OLD") != NULL;
    if (id == 292 || ((id == 136 || id == 8) && !sOld) || (id == 32 && !sR116Old) || (id == 240 && !sSwOld))
        return true;
    /* Project QA (Brennan 2026-12-03, review part 3, red boxes on Route 121's and Safari Zone's stairs: "fix shadow on
     * all stairs in the area"): a flight cut back into its ledge (POL-51) shows its lowest riser as a tall dark face -
     * the steps' drawing stretched down the cut - a dark band at its foot on every outdoor map. Every flight outside
     * the caves is laid as the Jagged Pass flights he OK'd ("Yes go ahead."; Route 116 and Safari Zone southwest
     * since): standing out over the floor in front. Caves (the Cave and Meteor Falls tilesets: Victory Road's flights
     * as he asked for them) as before. WJPC_OUTDOOR_STAIRS_RECESS=1: as before. */
    static int sRecess = -1;
    if (sRecess < 0)
        sRecess = getenv("WJPC_OUTDOOR_STAIRS_OUT") == NULL;   /* (review part 4: "stairs need to be like before not the after", "stairs dont need to change they need to revert back to what they were before." - off by default; WJPC_OUTDOOR_STAIRS_OUT=1: out, as part 4) */
    const struct MapLayout *l = id <= 0 ? NULL : gMapLayouts[id - 1];
    return !sRecess && l != NULL && l->secondaryTileset != &gTileset_Cave && l->secondaryTileset != &gTileset_MeteorFalls;
}

bool Port_LayoutSecondaryStair(int id, int metatile)
{
    const struct MapLayout *l = id <= 0 ? NULL : gMapLayouts[id - 1];

    if (l == NULL)
        return false;
    /* (Brennan 2026-11-23 06:28, Meteor Falls: "the stairs are shooting upright. These need to be fixed to be
     * actual stairs": its one-wide rock stairs 0x202) */
    if (l->secondaryTileset == &gTileset_MeteorFalls && metatile == 0x202)
        return true;
    /* (Project QA, Brennan's Hoenn 3D review 2026-12-02: Rusturf Tunnel "stairs not 3D" - its one-wide rock stairs
     * 0x21F in the cliff bands, laid as Meteor Falls' (out in front of their face, Port_LayoutStairsOut).
     * WJPC_RUSTURF_STAIRS_UPRIGHT=1: as before) */
    if (l->secondaryTileset == &gTileset_RusturfTunnel && metatile == 0x21F && getenv("WJPC_RUSTURF_STAIRS_UPRIGHT") == NULL)
        return true;
    /* (Project QA, the same review: Sootopolis "all the stairs here look straight upright" - its white two-wide
     * flights 0x244 / 0x245 up the crater's terraces, laid as every outdoor flight (recessed, POL-51).
     * WJPC_SOOTOPOLIS_STAIRS_UPRIGHT=1: as before) */
    /* (Project QA, Brennan 2026-12-03, review part 2: Sky Pillar's top, "A" - its back floor a level up, a real wall
     * and steps: the flight 0x29D / 0x29E in the wall, laid as every flight. WJPC_SKY_PILLAR_STAIRS_OFF=1: none) */
    if (l->secondaryTileset == &gTileset_Pacifidlog && (metatile == 0x29D || metatile == 0x29E)
     && getenv("WJPC_SKY_PILLAR_STAIRS_OFF") == NULL)
        return true;
    if (l->secondaryTileset == &gTileset_Sootopolis && (metatile == 0x244 || metatile == 0x245)
     && getenv("WJPC_SOOTOPOLIS_STAIRS_UPRIGHT") == NULL)
        return true;
    /* (Brennan 2026-11-24 21:12, Victory Road B2F: "stairs in victory road are way to steep and not natural" - asked,
     * "Run back into ledge": its cave stairs 0x204 laid as a flight recessed into the ledge above, as Mt Pyre's.
     * WJPC_VR_STAIRS_UPRIGHT=1: as before) */
    /* (2026-11-24 22:09 "Look good continue": all of Victory Road - 1F, B1F, B2F) */
    if ((id == 163 || id == 285 || id == 286) /* LAYOUT_VICTORY_ROAD_1F, _B1F, _B2F */ && metatile == 0x204
     && getenv("WJPC_VR_STAIRS_UPRIGHT") == NULL)
        return true;
    /* (Brennan 2026-11-26 22:59, Jagged Pass: "the stairs ... should be angled 3D stepped meshes with treads and
     * risers": its yellow-edged flights 0x217 and 0x2AF, a level up a row each - the first ones shown for his OK.
     * WJPC_JAGGED_STAIRS_UPRIGHT=1: as before) */
    if (Port_LayoutJaggedStairs(id) && l->secondaryTileset == &gTileset_Lavaridge
     && (metatile == 0x217 || metatile == 0x2AF) && getenv("WJPC_JAGGED_STAIRS_UPRIGHT") == NULL)
        return true;
    return l->secondaryTileset == &gTileset_Facility && (metatile == 0x330 || metatile == 0x331);
}

// the layout's stair flights stand wholly out in front of their face (Meteor Falls' rock stairs)
bool Port_LayoutStairsOut(int id)
{
    const struct MapLayout *l = id <= 0 ? NULL : gMapLayouts[id - 1];

    return l != NULL && (l->secondaryTileset == &gTileset_MeteorFalls || l->secondaryTileset == &gTileset_RusturfTunnel);
}

// POL-47 (voxel_relief.c DetectFlights): a layout cell's collision (0 walkable), -1 outside it / no layout
int Port_LayoutCollision(int id, int x, int y)
{
    const struct MapLayout *l = id <= 0 ? NULL : gMapLayouts[id - 1];

    if (l == NULL || l->map == NULL || x < 0 || y < 0 || x >= l->width || y >= l->height)
        return -1;
    return (l->map[y * l->width + x] & MAPGRID_COLLISION_MASK) >> 10;
}

u32 Port_GetSpriteFrameSize(const void *data, u32 size)
{
    return size;
}

const u8 *Port_PeekSpriteFramePointer(const void *data, u32 size, u32 offset)
{
    return data == NULL ? NULL : (const u8 *)data + offset;
}

u32 GetMapClosedEdges(void)
{
    // The PC draws the maps around the current one (and their filler), so no edge stops the camera.
    return 0;
}

const u16 *MapGridGetCameraBorderAt(int x, int y, u8 *index)
{
    // As the 3DS: the current map's own 2x2 border. (The 2D wide view's nearest-map filler mixes in
    // other maps' borders, whose metatiles mean other art on this map's tilesets.)
    if (gMapHeader.mapLayout == NULL || gMapHeader.mapLayout->border == NULL)
        return NULL;
    *index = (u8)(((y & 1) << 1) | (x & 1));
    return gMapHeader.mapLayout->border;
}

u8 GetSpriteExtPalette(const struct Sprite *sprite)
{
    return sprite->oam.paletteNum;
}

float CtrFieldView_Limit(float at, float before, float after, float low, float high, unsigned closed)
{
    float least = low + before, most = high - after;

    if ((closed & CTR_FIELD_EDGE_LOW) && (closed & CTR_FIELD_EDGE_HIGH) && least > most)
        return (low + high + before - after) * 0.5f;
    if ((closed & CTR_FIELD_EDGE_LOW) && at < least)
        return least;
    if ((closed & CTR_FIELD_EDGE_HIGH) && at > most)
        return most;
    return at;
}

void CtrFieldView_SetVoxelShift(int x, int y)
{
}

static int sVoxelPitch = 40, sVoxelZoom = 100;
static bool sVoxelOn;

int CtrSettings_VoxelPitch(void)
{
    return sVoxelPitch;
}

int CtrSettings_VoxelZoom(void)
{
    return sVoxelZoom;
}

bool CtrSettings_Voxel(void)
{
    return sVoxelOn;
}

void Voxel3D_SetSettings(bool on, int pitch, int zoom)
{
    sVoxelOn = on;
    if (pitch > 0)
        sVoxelPitch = pitch;
    if (zoom > 0)
        sVoxelZoom = zoom;
}

// Weather sprites are drawn over the view, not as cards in the world: on PC the screen-space ones, and the falling
// leaves (Brennan 2026-11-28 22:11; drawn over the view by sdl2.c as Emerald 3DS draws its snow - wally_journey.c).
bool8 WallyJourney_IsFallingLeafSprite(const struct Sprite *sprite);
bool8 CtrSprite_IsVoxelWeather(const struct Sprite *sprite)
{
    return !sprite->coordOffsetEnabled || WallyJourney_IsFallingLeafSprite(sprite);
}

bool8 CtrSprite_IsVoxelCloud(const struct Sprite *sprite)
{
    return FALSE;
}

// The opening door's frame (the 3D view has no door animation yet).
bool8 PortDoor_Get(s16 *x, s16 *y, u8 *width, const u8 **tiles, const u8 **palettes)
{
    return FALSE;
}

bool8 PortDoor_GetTwin(s16 *x, s16 *y)
{
    return FALSE;
}
