#include <stdio.h>
#include <stdlib.h>
/*
 * CPU geometry for the voxel overworld. See voxel_mesh_builder.h.
 *
 * The shapes, heights, face culling rules and the camera-side cutaway are
 * ported from the MIT-licensed src/platform/voxel/voxel_mesh.c of
 * pokeemerald-multiplatform (see NOTICE.md). The immediate-mode emission is
 * replaced by the builder, and the reference's 2048x2048 "wall consumed" array
 * is not ported at all: nothing here remembers what it has already emitted, so
 * a cell can be built without building its neighbours first.
 */

#include "port_log.h"
#include <math.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>

#include "voxel_mesh_builder.h"
#include "voxel_atlas.h"
#include "voxel_tree.h"
#include "voxel_lighting.h"
#include "voxel_sign.h"
#include "voxel_building.h"
#include "voxel_relief.h"
#include "constants/metatile_behaviors.h"
#include "voxel_env.h" // cached test switches (last include)

/*
 * Face shades, from the greys the reference gives its untextured side faces.
 * Here every face is textured and the shade multiplies the sample, so the
 * ordering is what matters: a lit top, a bright south face towards the camera,
 * a dark north face away from it.
 */
#define SHADE_TOP VOXEL_FACE_SHADE(1.00f)
#define MT_CHIMNEY_LAYOUT 136
#define SHADE_SOUTH VOXEL_FACE_SHADE(0.60f)
#define SHADE_NORTH VOXEL_FACE_SHADE(0.50f)
#define SHADE_WEST VOXEL_FACE_SHADE(0.65f)
#define SHADE_EAST VOXEL_FACE_SHADE(0.55f)
bool VoxelMesh_RailWaterArt(const VoxelMapInstance *inst, int x, int y);
int VoxelMesh_RailFloorArt(const VoxelMapInstance *inst);

/*
 * Solid furniture parts barely vary with facing. The shades above are meant
 * for metatile art, which is bright; a flat colour that is already dark goes
 * to black when multiplied by 0.55, which is how the first build turned every
 * television into a hole in the floor. Enough variation to read as a box, no
 * more.
 */
#define SOLID_LIT VOXEL_FACE_SHADE(1.00f)
#define SOLID_FRONT VOXEL_FACE_SHADE(0.94f)
#define SOLID_BACK VOXEL_FACE_SHADE(0.88f)
#define SOLID_SIDE VOXEL_FACE_SHADE(0.91f)

#include "voxel_thread.h"
/* (the window, its shapes and the builder's caches are per thread: maps are built on a worker too, audit step 4) */
static VOXEL_TLS int sWindowX0, sWindowY0, sWindowW, sWindowH;

/*
 * Classification of each tile in the window, computed at most once per
 * rebuild. 0 means "not yet", otherwise shape + 1.
 *
 * VoxelWorld_ClassifyTile is not cheap - it reads the block, the collision of
 * up to five neighbours and the metatile behaviour, which reaches into the
 * asset layer - and the rebuild asks for the same tile about five times: once
 * for itself, and once as the neighbour of each of its four neighbours when
 * they decide which faces to cull.
 */
static VOXEL_TLS uint8_t sShapes[VOXEL_WINDOW_MAX * VOXEL_WINDOW_MAX];

VoxelVisualShape VoxelMesh_Classify(int x, int y)
{
    int cx = x - sWindowX0, cy = y - sWindowY0;
    unsigned slot;
    VoxelVisualShape shape;

    if (cx < 0 || cx >= sWindowW || cy < 0 || cy >= sWindowH)
        return VoxelWorld_ClassifyTile(x, y);
    slot = (unsigned)(cy * VOXEL_WINDOW_MAX + cx);
    if (sShapes[slot] != 0)
        return (VoxelVisualShape)(sShapes[slot] - 1);
    shape = VoxelWorld_ClassifyTile(x, y);
    sShapes[slot] = (uint8_t)(shape + 1);
    return shape;
}

void VoxelBuilder_SetStretch(VoxelBuilder *builder, const VoxelMapInstance *inst)
{
    if (!VoxelRelief_Stretch(inst, &builder->stretchFrom, &builder->stretchTo, &builder->stretchAdd))
        builder->stretchAdd = 0.0f;
}

float VoxelBuilder_StretchZ(const VoxelBuilder *builder, float z)
{
    if (builder->stretchAdd <= 0.0f || z <= builder->stretchFrom)
        return z + builder->base;
    if (z >= builder->stretchTo)
        return z + builder->stretchAdd + builder->base;
    return builder->stretchFrom + (z - builder->stretchFrom)
         * (builder->stretchTo - builder->stretchFrom + builder->stretchAdd)
         / (builder->stretchTo - builder->stretchFrom) + builder->base;
}

void VoxelBuilder_Init(VoxelBuilder *builder, VoxelVertex *storage, unsigned capacity)
{
    builder->vertices = storage;
    builder->capacity = capacity;
    builder->count = 0;
    builder->dropped = 0;
    builder->atlas = NULL;
    builder->uncovered = 0;
    builder->originX = 0.0f;
    builder->originZ = 0.0f;
    builder->lift = 0.0f;
    builder->shift = 0.0f;
    builder->base = 0.0f;
    builder->stretchFrom = builder->stretchTo = builder->stretchAdd = 0.0f;
    builder->artShaded = false;
    builder->lighting = false;
    builder->lightingRefine = true;
    builder->lightingConstant = -1.0f;
    builder->rounded = false;
    builder->vertexFace = false;
    builder->statics = NULL;
    builder->staticCapacity = 0;
    builder->staticCount = 0;
}

void VoxelBuilder_SetOrigin(VoxelBuilder *builder, int originX, int originZ)
{
    builder->originX = (float)originX;
    builder->originZ = (float)originZ;
}

/* Does not clear `uncovered`: a rebuild walks several instances and several
 * atlases, and the caller wants the total. VoxelBuilder_Init clears it. */
void VoxelBuilder_SetAtlas(VoxelBuilder *builder, const struct VoxelAtlasMap *atlas)
{
    builder->atlas = atlas;
}

/* test aid (Project QA Change 14): WJPC_QUAD_TRACE="x z [ylo yhi]": every quad and triangle over the map's point (x, z)
 * (cells from the map's corner; spaces or _ between), with who lays it - the address in the exe, from which
 * tools/qa/who_draws.sh reads the source line */
static bool sInQuad;
static void TraceFace(const VoxelBuilder *builder, const VoxelVertex *const *q, int n, void *who)
{
    static int sOn = -1;
    static float tx, tz, ty0 = -1000.0f, ty1 = 1000.0f;

    if (sOn < 0)
        sOn = getenv("WJPC_QUAD_TRACE") != NULL && sscanf(getenv("WJPC_QUAD_TRACE"), "%f%*[ _]%f%*[ _]%f%*[ _]%f", &tx, &tz, &ty0, &ty1) >= 2;
    if (!sOn)
        return;
#ifdef _WIN32
    extern char __ImageBase;
    float x0 = 1e9f, x1 = -1e9f, z0 = 1e9f, z1 = -1e9f, y0 = 1e9f, y1 = -1e9f;

    for (int i = 0; i < n; ++i)
    {
        float vx = q[i]->x - builder->originX, vy = q[i]->y + builder->lift + builder->base;
        /* (its row on the map: ground h cells up stands h further south) */
        float vz = VoxelBuilder_StretchZ(builder, q[i]->z + builder->shift) - builder->originZ - vy;

        x0 = fminf(x0, vx); x1 = fmaxf(x1, vx); z0 = fminf(z0, vz); z1 = fmaxf(z1, vz); y0 = fminf(y0, vy); y1 = fmaxf(y1, vy);
    }
    if (tx >= x0 && tx <= x1 && tz >= z0 && tz <= z1 && y1 >= ty0 && y0 <= ty1)
        fprintf(stderr, "QUADTRACE rva %lx x %.3f-%.3f z %.3f-%.3f y %.3f-%.3f uv %.4f,%.4f shade %.2f map %d,%d\n",
                (unsigned long)((char *)who - &__ImageBase), x0, x1, z0, z1, y0, y1, q[0]->u, q[0]->v, q[0]->shade,
                (int)builder->originX, (int)builder->originZ);
#else
    (void)q; (void)n; (void)who;
#endif
}

void VoxelBuilder_Tri(VoxelBuilder *builder, const VoxelVertex *a,
                      const VoxelVertex *b, const VoxelVertex *c)
{
    if (builder->count + 3 > builder->capacity)
    {
        if (builder->dropped == 0)
            fprintf(stderr, "[3D] builder full: capacity %u vertices, triangles dropped\n", builder->capacity);
        ++builder->dropped;
        return;
    }
    const VoxelVertex *v[3] = { a, b, c };
    if (!sInQuad)
        TraceFace(builder, v, 3, __builtin_return_address(0));
    {
        /* test aid: WJPC_TRI_TRACE="x0 x1 y0 y1": who lays a triangle within world x0..x1, all its heights in y0..y1 */
        static int sOn = -1;
        static float tx0, tx1, ty0, ty1;
        if (sOn < 0)
            sOn = getenv("WJPC_TRI_TRACE") != NULL && sscanf(getenv("WJPC_TRI_TRACE"), "%f%*[ _]%f%*[ _]%f%*[ _]%f", &tx0, &tx1, &ty0, &ty1) == 4;
        if (sOn)
        {
            bool in = true;
            for (int i = 0; i < 3 && in; ++i)
            {
                float vx = v[i]->x - builder->originX, vy = v[i]->y + builder->lift + builder->base;
                in = vx >= tx0 && vx <= tx1 && vy >= ty0 && vy <= ty1;
            }
#ifdef _WIN32
            if (in)
            {
                extern char __ImageBase;
                fprintf(stderr, "TRITRACE rva %lx y %.3f\n", (unsigned long)((char *)__builtin_return_address(0) - &__ImageBase),
                        v[0]->y + builder->lift + builder->base);
            }
#endif
        }
    }

    for (int i = 0; i < 3; ++i)
    {
        VoxelVertex *out = &builder->vertices[builder->count++];

        *out = *v[i];
        out->x -= builder->originX;
        out->y += builder->lift + builder->base;
        out->z = VoxelBuilder_StretchZ(builder, out->z + builder->shift) - builder->originZ;
    }
}

void VoxelBuilder_Quad(VoxelBuilder *builder, const VoxelVertex *a, const VoxelVertex *b,
                       const VoxelVertex *c, const VoxelVertex *d)
{
    {
        /* test aid: WJPC_WALL_TRACE="x0 x1 ylo yhi": who lays a quad inside world x0..x1 spanning heights ylo..yhi */
        static int sOn = -1;
        static float wx0, wx1, wy0, wy1;
        if (sOn < 0)
            sOn = getenv("WJPC_WALL_TRACE") != NULL && sscanf(getenv("WJPC_WALL_TRACE"), "%f%*[ _]%f%*[ _]%f%*[ _]%f", &wx0, &wx1, &wy0, &wy1) == 4;
        if (sOn)
        {
            float x0 = fminf(fminf(a->x, b->x), fminf(c->x, d->x)) - builder->originX, x1 = fmaxf(fmaxf(a->x, b->x), fmaxf(c->x, d->x)) - builder->originX;
            float y0 = fminf(fminf(a->y, b->y), fminf(c->y, d->y)) + builder->lift + builder->base;
            float y1 = fmaxf(fmaxf(a->y, b->y), fmaxf(c->y, d->y)) + builder->lift + builder->base;
            if (x0 >= wx0 && x1 <= wx1 && y0 <= wy0 + 0.01f && y1 >= wy1 - 0.01f)
            {
#ifdef _WIN32
                extern char __ImageBase;
                fprintf(stderr, "WALLTRACE rva %lx x %.2f-%.2f y %.2f-%.2f\n", (unsigned long)((char *)__builtin_return_address(0) - &__ImageBase), x0, x1, y0, y1);
#endif
            }
        }
    }
    TraceFace(builder, (const VoxelVertex *const[]){ a, b, c, d }, 4, __builtin_return_address(0));
    sInQuad = true;
#if CTR_VOXEL_LIGHTING
    if (builder->lighting)
    {
        VoxelLighting_Quad(builder, a, b, c, d);
        sInQuad = false;
        return;
    }
#endif
    /* Whole or not at all: half a quad is a sliver along its diagonal. */
    if (builder->count + 6 > builder->capacity)
    {
        if (builder->dropped == 0)
            fprintf(stderr, "[3D] builder full: capacity %u vertices, quads dropped\n", builder->capacity);
        builder->dropped += 2;
        sInQuad = false;
        return;
    }
    VoxelBuilder_Tri(builder, a, b, c);
    VoxelBuilder_Tri(builder, a, c, d);
    sInQuad = false;
}

/* ── Window bookkeeping ─────────────────────────────────────────────────── */

static void WindowReset(int x0, int y0, int x1, int y1)
{
    sWindowX0 = x0;
    sWindowY0 = y0;
    sWindowW = x1 - x0;
    sWindowH = y1 - y0;
    if (sWindowW > VOXEL_WINDOW_MAX) sWindowW = VOXEL_WINDOW_MAX;
    if (sWindowH > VOXEL_WINDOW_MAX) sWindowH = VOXEL_WINDOW_MAX;
    /* Row by row rather than the whole 6.4 KiB: a chunk build opens a
     * rectangle of about 10x18, and clearing the other 6 KiB of a cache it
     * will never touch costs more than the classifications it saves. */
    for (int row = 0; row < sWindowH; ++row)
        memset(&sShapes[row * VOXEL_WINDOW_MAX], 0, (size_t)sWindowW);
}

/* ── UV lookup ──────────────────────────────────────────────────────────── */

/* Returns false when the atlas has no pixels for this tile's metatile; the
 * caller emits nothing, and `uncovered` has already asked for a rebuild. */
/* UVs of an explicit metatile id in the bound atlas. */
static bool MetatileUV(VoxelBuilder *builder, int metatileId,
                       float *u0, float *v0, float *u1, float *v1)
{
    unsigned slot;

    if (metatileId < 0 || metatileId >= (int)VOXEL_METATILE_IDS)
        return false;
    slot = builder->atlas->slotOf[metatileId];
    if (slot == 0 || slot == VOXEL_SLOT_PENDING)
    {
        ++builder->uncovered;
        return false;
    }
    if (slot == VOXEL_SLOT_ABSENT)
        return false;
    VoxelAtlas_SlotUV(slot - 1, u0, v0, u1, v1);
    return true;
}

bool VoxelMesh_MetatileUV(VoxelBuilder *builder, int metatileId,
                          float *u0, float *v0, float *u1, float *v1)
{
    return MetatileUV(builder, metatileId, u0, v0, u1, v1);
}

/* Project QA Change 13 (Brennan 2026-12-14, Change 12 q2, his pick D: "I think it was route 103 ... Apply this when
 * doing an edge on where land and water meet" - Route 103's fix, the lake's north bank drawn along the map's top row
 * (kArtSwap); his boxes "needs edge where land meets water like route 103" on Routes 117 and 118, "Needs an edge here
 * where the land and water meet" in Slateport, "Needs to have an edge" on Route 106): wherever open water (the
 * General's 0x170) meets land across a map's edge or in the belt past it - where the game draws no shore, the map's
 * own shores being drawn - the water cell is drawn as the game's own bank on that side: 0x189 land north, 0x190 west,
 * 0x192 east, 0x188 / 0x18A the north-west / north-east corners (Route 103's lake); sand with that water north of it,
 * the game's sand shore (0x11B-0x11D). Drawing only. WJPC_SHORE_ART_OFF=1:
 * plain water, as before. */
static bool BorderAt(int x, int y);
struct Tileset;
extern const struct Tileset gTileset_Fallarbor;
extern const struct Tileset gTileset_General;
static int ShoreCellMetatile(int x, int y, bool *belt)
{
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);

    if (inst != NULL)
    {
        *belt = false;
        return inst->indoor || inst->primaryTileset != (const void *)&gTileset_General ? -1
             : VoxelWorld_GetMetatileId(x, y);
    }
    if (!BorderAt(x, y))
        return -1;
    inst = VoxelWorld_BorderArtMap(x, y);
    if (inst != NULL && inst->primaryTileset != (const void *)&gTileset_General)
        return -1;
    *belt = true;
    return VoxelWorld_BorderMetatile(x, y) & 0xFFFF;
}

/* land a bank is drawn against: not the General's rock and cliffs (0x060-0x0BF), nor a secondary tileset's - beside a
 * cliff the bank lay out on the water as a dark line apart from it (Ever Grande's cliff over Routes 127/128) */
static bool ShoreLand(int x, int y, int m)
{
    const VoxelMapInstance *inst;
    if (m < 0 || (m >= 0x060 && m < 0x0C0) || (m >= 0x140 && m < 0x1C0))   /* (rock, cliffs, rocks in the sea) */
        return false;
    if (m < 0x200)
        return true;
    /* a secondary tileset's: its trees only (a wood's, Routes 106 / 118) */
    inst = VoxelWorld_GetInstanceAt(x, y);
    if (inst == NULL)
        inst = VoxelWorld_BorderArtMap(x, y);
    return inst != NULL && VoxelTree_Part(inst->secondaryTileset, m) >= 0;
}

/* the General's still pond in its bank: its water, its west, east and north sides, its corner to the south-west */
static bool PondWater(int m)
{
    return m == 0x0A1 || m == 0x0B8 || m == 0x0BA || m == 0x0CC || (m >= 0x0B0 && m <= 0x0B2);
}

static bool ShoreWater(int m)
{
    switch (m)
    {
    case 0x170: case 0x171: case 0x175: case 0x176: case 0x17D: case 0x17E: case 0x150: case 0x151: case 0x158:
    case 0x159: case 0x188: case 0x189: case 0x18A: case 0x190: case 0x192: case 0x198: case 0x19A: case 0x183:
    case 0x18B: case 0x1A2: case 0x164: case 0x165: case 0x16C: case 0x16D:
        return true;
    default:
        return false;
    }
}

/* Project QA Change 13 (Brennan, Change 12: "blue lines need fixed" on Routes 124, 127, 128, 129; "raised water here"):
 * a rock's north-edge metatile carries a strip of sea along its top row (the waterline the 2D game draws there). On a
 * lifted cell the strip stood up with the rock - a blue line along the rock's top, the rock behind it. Lifted, such a
 * cell is drawn as its twin without the strip (same pixels below it; found by tools/voxel3ds/sea_strip_twins.py).
 * WJPC_SEA_STRIP_KEEP=1: as before. */
extern const struct Tileset gTileset_Mossdeep, gTileset_Mauville, gTileset_Fortree;
static const struct { const void *secondary; uint16_t from, to; } kSeaStripTwins[] = {
    { NULL, 0x17B, 0x069 }, { NULL, 0x173, 0x069 }, { NULL, 0x191, 0x069 },
    { &gTileset_Mossdeep, 0x33C, 0x069 }, { &gTileset_Mossdeep, 0x2AC, 0x2A9 }, { &gTileset_Mossdeep, 0x339, 0x2A9 },
    { &gTileset_Mossdeep, 0x2F3, 0x2FB }, { &gTileset_Mauville, 0x26C, 0x2A7 }, { &gTileset_Mauville, 0x2F2, 0x344 },
};
int VoxelMesh_SeaStripTwin(const VoxelMapInstance *inst, int metatile)
{
    for (unsigned i = 0; i < sizeof(kSeaStripTwins) / sizeof(kSeaStripTwins[0]); ++i)
        if (kSeaStripTwins[i].from == metatile
         && (kSeaStripTwins[i].secondary == NULL ? metatile < 0x200 : kSeaStripTwins[i].secondary == inst->secondaryTileset))
            return kSeaStripTwins[i].to;
    return -1;
}

static bool BeltExtruded(int x, int y);
int VoxelMesh_ShoreArt(int x, int y, int metatile)
{
    static int sOff = -1;
    bool belt, nb;
    int n, w, e;
    bool landN, landW, landE;

    if (sOff < 0)
        sOff = getenv("WJPC_SHORE_ART_OFF") != NULL;
    if (sOff)
        return metatile;
    /* sand with the water north of it (Route 118's sandbars at its top row): the game's own sand shore, the water
     * along its top - 0x11B / 0x11C / 0x11D for the sand with water west, none, east */
    if ((metatile == 0x123 || metatile == 0x124 || metatile == 0x125) && ShoreCellMetatile(x, y, &belt) == metatile)
    {
        n = ShoreCellMetatile(x, y - 1, &nb);
        if (n >= 0 && ShoreWater(n) && (belt || nb))
            return metatile == 0x123 ? 0x11B : metatile == 0x124 ? 0x11C : 0x11D;
        return metatile;
    }
    if (metatile != 0x170 || ShoreCellMetatile(x, y, &belt) != 0x170)
        return metatile;
    n = ShoreCellMetatile(x, y - 1, &nb);
    landN = ShoreLand(x, y - 1, n) && !ShoreWater(n) && (belt || nb);
    w = ShoreCellMetatile(x - 1, y, &nb);
    landW = ShoreLand(x - 1, y, w) && !ShoreWater(w) && (belt || nb);
    e = ShoreCellMetatile(x + 1, y, &nb);
    landE = ShoreLand(x + 1, y, e) && !ShoreWater(e) && (belt || nb);
    /* Project QA Change 13: land carried out from the map's edge (BeltExtruded) meets the water as the map's own does -
     * the map's sea beside its sand is the plain sea, the shore line drawn on the sand */
    landN = landN && !BeltExtruded(x, y - 1);
    landW = landW && !BeltExtruded(x - 1, y);
    landE = landE && !BeltExtruded(x + 1, y);
    /* Project QA Change 13 (Brennan 2026-12-17 20:16, Route 115: "the edge is off in the water should not be there"):
     * the sand shore pieces 0x123-0x125 carry the water's edge themselves (Route 115's west column: sea with the sand
     * along it) - the belt's sea beside them drew a second shore line out in the water. WJPC_SHORE_SAND_EDGE=1: as before */
    if (getenv("WJPC_SHORE_SAND_EDGE") == NULL)
    {
        /* (and its other sand shore pieces: along the south, the north and round the corners - Slateport's south-east corner
         * had two pieces of quay out in the sea) */
#define SAND_SHORE(m) (((m) >= 0x123 && (m) <= 0x125) || ((m) >= 0x12B && (m) <= 0x12D) || ((m) >= 0x11B && (m) <= 0x11D) || (m) == 0x145)
        landN = landN && !SAND_SHORE(n);
        landW = landW && !SAND_SHORE(w);
        landE = landE && !SAND_SHORE(e);
#undef SAND_SHORE
    }
    if (landN && landW)
        return 0x188;
    if (landN && landE)
        return 0x18A;
    if (landN)
        return 0x189;
    if (landW)
        return 0x190;
    if (landE)
        return 0x192;
    return metatile;
}

int VoxelMesh_CableArtSwap(const VoxelMapInstance *inst, int metatile);
/* Project QA Change 13 (Brennan 22:05, red box on the Battle Frontier's west canal under its last flag): a flag's pole
 * is drawn on the curb it stands on (0x3F5 / 0x3F6 on the curb down, 0x3FD on the curb across, 0x39E on the ground
 * above it) - with the 3D flag's own pole rising there, the drawn one lay along the raised curb as dark stripes, the
 * curb past the flag looking a block wider. Under the 3D flags the curb and ground are drawn plain (0x05D, 0x066,
 * 0x05E): the cells' tops and the raised curbs' faces (EmitKeyedFace / EmitKeyedTriTex). WJPC_FLAG_POLE_ART=1: as
 * before. */
static bool LogBridgeTop(int m);
static bool LogBridgeBottom(int m);
extern const struct Tileset gTileset_Fortree;
extern const struct Tileset gTileset_GenericBuilding;
static int FlagPoleArt(const VoxelMapInstance *inst, int metatile)
{
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_FLAG_POLE_ART") != NULL;
    if (sOld || inst == NULL || (inst->layoutId != 265 && inst->layoutId != 345))
        return metatile;
    if (metatile == 0x3F5 || metatile == 0x3F6)
        return 0x05D;
    if (metatile == 0x3FD)
        return 0x066;
    if (metatile == 0x39E)
        return 0x05E;
    /* (and the cloth's east half on the ground beside the pole - 0x39F, 0x3F7: Brennan, Change 12 on the Frontier
     * east, "should be no 2D flags on the ground": a flat tail of yellow cloth beside every 3D flag) */
    if (metatile == 0x39F || metatile == 0x3F7)
        return 0x05E;
    return metatile;
}

/* Whole areas drawn as another metatile in 3D, under models too (the ground pass asks for a model's squares): what the 2D
 * drew there stands up as a model now. -1: none.
 * Project QA Change 14, the Battle Palace (Brennan: "archway and surrounding walls need to be 3D"): its railings, corner posts
 * and gate are models (tools/voxel3ds/blender, palace_*); the deck, the rock behind it and the path lie plain under them, and
 * the deck runs on round the Palace where the sea showed under its walls. WJPC_NO_ART_SWAP=1: as drawn. */
static int AreaArt(const VoxelMapInstance *inst, int x, int y)
{
    static const struct { uint16_t layout; uint8_t x0, y0, x1, y1; uint16_t as; } kArea[] = {
        { 345, 33, 23, 33, 23, 0x170 }, { 345, 45, 23, 45, 23, 0x170 },   /* (the corner posts' knobs over the sea) */
        { 345, 33, 24, 45, 24, 0x071 },
        { 345, 35, 30, 43, 30, 0x2AD }, { 345, 33, 25, 45, 30, 0x286 }, { 345, 33, 31, 45, 31, 0x29E },
        { 345, 38, 36, 38, 40, 0x1D8 }, { 345, 39, 36, 39, 40, 0x1D9 }, { 345, 40, 36, 40, 40, 0x1DA },
        /* (behind the Battle Factory: its roof is drawn over the sea there, and the quay was laid under all of it, a stepped platform out
         * to the cliff - Change 14, relief.bin; the quay ends where its walls beside it do) */
        { 265, 9, 30, 13, 30, 0x170 }, { 265, 4, 31, 17, 31, 0x170 }, { 265, 4, 32, 18, 32, 0x170 },
        { 265, 4, 30, 7, 30, 0x189 }, { 265, 8, 30, 8, 30, 0x198 }, { 265, 14, 30, 14, 30, 0x19A }, { 265, 15, 30, 18, 30, 0x189 },
        { 265, 18, 31, 18, 31, 0x19A },   /* (and the water along the cliff's foot, where it was the quay's paving at the sea's level) */
        { 265, 31, 62, 31, 64, 0x170 },   /* (the Frontier's quay: the shade beside its wall began three rows before the wall, a dark blue post in the sea) */
        { 7, 60, 2, 68, 5, 0x170 },   /* (Mossdeep's Space Center: the sea behind it, where its towers are drawn over the water) */
    };
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_NO_ART_SWAP") != NULL;
    if (sOff || inst == NULL)
        return -1;
    x -= inst->originX;
    y -= inst->originY;
    for (unsigned i = 0; i < sizeof(kArea) / sizeof(kArea[0]); ++i)
        if (inst->layoutId == kArea[i].layout && x >= kArea[i].x0 && x <= kArea[i].x1 && y >= kArea[i].y0 && y <= kArea[i].y1)
            return kArea[i].as;
    return -1;
}

bool VoxelMesh_TileUV(VoxelBuilder *builder, int x, int y,
                   float *u0, float *v0, float *u1, float *v1)
{
    unsigned slot;
    int metatile;
    bool hutTopEdge = false;

    /*
     * Nothing stands on a tile that belongs to no map on screen, and indoors
     * VOID is the black out-of-bounds filler. Asking either for its metatile
     * gives an id the atlas was never built with, which used to be counted as
     * a gap - so a wall whose top reached past the building had the atlas
     * rebuilt, every frame, for geometry that must not be drawn at all.
     */
    if (VoxelMesh_Classify(x, y) == VOXEL_SHAPE_VOID)
        return false;
    metatile = VoxelWorld_GetMetatileId(x, y);
    {
        const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
        if (VoxelWorld_UsesTreeSprites(inst))
            metatile = VoxelTree_FringeVariant(inst, VoxelTree_GroundMetatile(inst->secondaryTileset, metatile));
        /* Mt Pyre outside (Brennan 2026-11-19 22:30, the grass square on the rebuilt east corner: "change it to
         * rock"): drawn in 3D as the rock round it (General 0x071); the map itself (2D, walking) is unchanged.
         * WJPC_NO_ART_SWAP=1: as drawn. */
        /* Mt Pyre summit (Brennan 2026-11-20 12:30, the green square on the ridge end east of the upper stairs:
         * "make it rock"): the ridge's west-end cells (27,15) 068 and (27,16) 078 drawn as the ridge's own rock. */
        static const struct { uint16_t layout; uint8_t x, y; uint16_t as; } kArtSwap[] = {
            /* Routes 131 and 132, the last rows of the two rocks south of Pacifidlog Town (Change 14): a second slope and a low
             * piece of rock drawn off the map's edge, at no height that fits the rows above them - the sea and the rock's side */
            { 48, 67, 39, 0x170 }, { 48, 68, 39, 0x170 }, { 48, 69, 39, 0x17A }, { 48, 70, 38, 0x071 }, { 48, 70, 39, 0x071 },
            { 47, 13, 36, 0x170 }, { 47, 13, 37, 0x170 }, { 47, 14, 37, 0x170 }, { 47, 15, 37, 0x170 },
            /* Sky Pillar's top: the floor before the stairs, which stand on the shaded row under the wall now - plain */
            { 331, 11, 15, 0x234 }, { 331, 12, 15, 0x234 }, { 438, 11, 15, 0x234 }, { 438, 12, 15, 0x234 },
            /* Route 112, the notch in the mountainside (Change 14, "all these spikes needs fixed"): four squares drawn as level rock come
             * down twice as steeply as the rock faces beside them (relief.bin), the level drawing stretched along them - those faces' drawing */
            { 28, 14, 11, 0x26A }, { 28, 15, 11, 0x26A }, { 28, 14, 12, 0x272 }, { 28, 15, 12, 0x272 },
            /* The Battle Frontier's quay, two rock corners at the sea drawn with grass in their notch - whole rock (only a drawing
             * this map uses itself: the atlas has no other) */
            { 265, 35, 15, 0x07D }, { 265, 34, 16, 0x07D },
            /* Mt. Chimney: the rock behind the meteorite's machine (its own drawing stood on it: "fix coloration and weird rock") */
            { 136, 14, 5, 0x31C },
            /* Mossdeep City's first row: the lower half of the reef whose upper half is Route 125's last row */
            { 7, 2, 0, 0x158 }, { 7, 3, 0, 0x159 },
            /* and its big round tree on the north rim (Change 14, "2D trees on the ground"): the crown's two upper rows, drawn over the
             * sea and the rim behind the 3D tree, seen from Route 125 - the sea and the rim */
            { 7, 56, 3, 0x170 }, { 7, 57, 3, 0x170 }, { 7, 58, 3, 0x170 }, { 7, 56, 4, 0x002 }, { 7, 57, 4, 0x002 }, { 7, 58, 4, 0x002 },
            /* (and the crown's top of the one below the Gym's hill, over that rock's foot) */
            { 7, 42, 12, 0x001 }, { 7, 43, 12, 0x001 },
            /* Route 112, the four long ledges' south ends: a tree's crown drawn over each, the 3D tree stands south of it - the ledge itself */
            { 28, 10, 52, 0x2EE }, { 28, 13, 52, 0x2EE }, { 28, 15, 52, 0x2EE }, { 28, 17, 53, 0x2EE },
            /* Ever Grande City, the flowers on the west mountain's slope (Change 14, "Still black lines here"): the rock round them
             * is drawn with its foot on their grass, a dark blue line and a strip of grass along it - plain rock there */
            { 9, 7, 37, 0x07B }, { 9, 8, 38, 0x073 }, { 9, 8, 39, 0x07B }, { 9, 9, 39, 0x0A9 }, { 9, 10, 40, 0x073 },
            /* Route 104's dock (Change 14): the squares with its front edge's shadow drawn on the water, the plain lake */
            { 20, 24, 17, 0x20B }, { 20, 25, 17, 0x20A }, { 20, 26, 17, 0x209 }, { 20, 27, 17, 0x208 }, { 20, 28, 17, 0x20F }, { 20, 29, 17, 0x20E },
            /* (the exchange corner's floor beside its corners, filled now - RoomCornerFloor: without the wall's shadow drawn on it) */
            { 398, 1, 9, 0x3B9 }, { 398, 2, 10, 0x3B9 },
            /* Route 119's south log bridge (Change 14): the shadow the map draws on the river south of it, two rows of dark water apart from
             * the lifted deck, read as a second level of water - the river goes on plain */
            { 35, 21, 86, 0x206 }, { 35, 22, 86, 0x206 }, { 35, 23, 86, 0x206 }, { 35, 21, 87, 0x206 }, { 35, 22, 87, 0x206 }, { 35, 23, 87, 0x206 },
            /* Safari Zone South: the rock under the bike rail's two ends (EmitRailCell lays the bar over it) */
            { 241, 25, 3, 0x070 }, { 241, 25, 4, 0x070 }, { 241, 17, 7, 0x072 }, { 241, 17, 8, 0x072 },
            /* Route 111: the tip of Trainer Hill's roof, drawn on the rock behind it (the tower itself stands there now) */
            { 27, 31, 105, 0x071 }, { 392, 31, 105, 0x071 },
            { 302, 31, 23, 0x071 },
            /* Route 103's cliff, the notch at the map's top row: a rock face at its back (Change 14) */
            { 19, 47, 0, 0x07C }, { 19, 48, 0, 0x07C },
            { 303, 27, 15, 0x069 },
            { 303, 27, 16, 0x07C },
            /* Meteor Falls 1F (Brennan 2026-11-23 06:28, the dark patches by the bridge's east end: "Try redrawing
             * them to plain lighter rock"): the dark diagonal rock (0x215, 0x228, 0x218) drawn as its plain rock 0x23C */
            { 125, 23, 13, 0x23C }, { 125, 22, 14, 0x23C }, { 125, 23, 14, 0x23C }, { 125, 22, 15, 0x23C },
            { 125, 23, 15, 0x23C }, { 125, 22, 16, 0x23C }, { 125, 23, 16, 0x23C }, { 125, 22, 17, 0x23C },
            /* Route 133 (Brennan 2026-11-23 17:17, the left rock's north edge under the round boulder: blue slivers
             * "still persist"): the rock's north-edge art (0x157) carries a strip of sea along its top, seen as a blue
             * line where the boulder stands behind instead of the sea - drawn as the plain rock top (0x0DF) there */
            { 49, 15, 8, 0x0DF }, { 49, 16, 8, 0x0DF }, { 49, 17, 8, 0x0DF }, { 49, 18, 8, 0x0DF }, { 49, 19, 8, 0x0DF },
            { 49, 20, 8, 0x0DF },
            { 49, 19, 7, 0x15E }, { 49, 20, 7, 0x157 },   /* (the rock's north-east corner one cell west: relief.bin) */
            /* Route 103 (Project QA, Brennan 2026-12-03, review parts 1-3: the ridge "Along the north water side", "Add
             * ridge on this north water line", "needs ridgeline, see box 3 for example" - box 3 the lake's own bank):
             * its lake runs off the map's top edge into the wood past it, plain water against the snow. Its top row
             * drawn with the lake's own north bank - 0x188 / 0x189 / 0x18A, the north-west corner, the bank, the
             * north-east corner, as on its other shores. */
            { 19, 26, 0, 0x188 }, { 19, 27, 0, 0x189 }, { 19, 28, 0, 0x189 }, { 19, 29, 0, 0x189 }, { 19, 30, 0, 0x189 },
            { 19, 31, 0, 0x189 }, { 19, 32, 0, 0x189 }, { 19, 33, 0, 0x189 }, { 19, 34, 0, 0x189 }, { 19, 35, 0, 0x189 },
            { 19, 36, 0, 0x189 }, { 19, 37, 0, 0x18A },
            /* Magma Hideout 3F room 2 (Project QA, Brennan 2026-12-03, review part 3, the piece left of the right-hand
             * machine: "needs fixed"): the drills' box beside it shows its east side over the floor cell 0x30E, whose
             * light edge stretched down it in stripes - drawn as the plain floor 0x308 */
            { 340, 19, 3, 0x308 },
            /* (and the floor under the machine itself: its 2D drawing showed in stripes beside the model) */
            { 340, 20, 3, 0x308 }, { 340, 21, 3, 0x308 }, { 340, 20, 4, 0x308 }, { 340, 21, 4, 0x308 },
            { 340, 20, 5, 0x308 }, { 340, 21, 5, 0x308 },
        };
        static int sNoSwap = -1;
        if (sNoSwap < 0)
            sNoSwap = getenv("WJPC_NO_ART_SWAP") != NULL;
        if (!sNoSwap && VoxelMesh_RailWaterArt(inst, x, y))
            metatile = VoxelMesh_RailFloorArt(inst);   /* the river / grass under the 3D rails (EmitRailCell) */
        /* the plain rock under the cable car's drawn line and posts (the 3D ones, EmitCableCell) - if the atlas has it */
        {
            int plain = VoxelMesh_CableArtSwap(inst, metatile);
            if (plain != metatile && builder->atlas->slotOf[plain] != 0 && builder->atlas->slotOf[plain] != VOXEL_SLOT_PENDING
             && builder->atlas->slotOf[plain] != VOXEL_SLOT_ABSENT)
                metatile = plain;
        }
        if (inst != NULL && !sNoSwap)
        {
            int sea = VoxelWorld_SeaArtFor(inst->layoutId, metatile);
            if (sea >= 0 && builder->atlas->slotOf[sea] != 0 && builder->atlas->slotOf[sea] != VOXEL_SLOT_PENDING
             && builder->atlas->slotOf[sea] != VOXEL_SLOT_ABSENT)
                metatile = sea;
        }
        for (unsigned i = 0; inst != NULL && !sNoSwap && i < sizeof(kArtSwap) / sizeof(kArtSwap[0]); ++i)
            if (inst->layoutId == kArtSwap[i].layout && x - inst->originX == kArtSwap[i].x
             && y - inst->originY == kArtSwap[i].y)
                metatile = kArtSwap[i].as;
        {
            const int area = AreaArt(inst, x, y);
            if (area >= 0 && builder->atlas->slotOf[area] != 0 && builder->atlas->slotOf[area] != VOXEL_SLOT_PENDING
             && builder->atlas->slotOf[area] != VOXEL_SLOT_ABSENT)
                metatile = area;
        }
        if (inst != NULL)
            metatile = VoxelMesh_ShoreArt(x, y, metatile);
        if (inst != NULL)
            metatile = FlagPoleArt(inst, metatile);
        /* Project QA Change 14 (Brennan, Route 120: "weird ground lines", "brown line here", "not fixed"): the General's
         * grass at the back rim of a terrace (0x002, 0x0D3, 0x0D4, Fortree's 0x26C) has the rim drawn as a brown line along its top; with the
         * terrace standing in 3D the line lay across the grass by itself. Plain grass there on Route 120 - but not along
         * the pond's south bank (PondWater), where the line is the bank. WJPC_TERRACE_RIM_LINES=1: as drawn. */
        if (inst != NULL && inst->layoutId == 36 && (metatile == 0x002 || metatile == 0x0D3 || metatile == 0x0D4 || metatile == 0x26C)
         && !(y > inst->originY && PondWater(VoxelWorld_GetMetatileId(x, y - 1)))
         && builder->atlas->slotOf[0x001] != 0 && builder->atlas->slotOf[0x001] != VOXEL_SLOT_PENDING
         && builder->atlas->slotOf[0x001] != VOXEL_SLOT_ABSENT)
        {
            static int sRim = -1;

            if (sRim < 0)
                sRim = getenv("WJPC_TERRACE_RIM_LINES") != NULL;
            if (!sRim)
                metatile = 0x001;
        }
        /* Project QA Change 13 (Brennan, Change 12 PetalburgCity_House2 box 0 "back floor looks raised"): the floor
         * row under a house's back wall (GenericBuilding 0x224, only ever under the wall's foot - 10 layouts) is drawn
         * with the wall's shadow across its top, a dark band that read in 3D as a step up to the wall. Drawn as the
         * plain floor (0x223); the 3D wall stands there itself. WJPC_WALL_SHADOW_FLOOR=1: as drawn. */
        if (inst != NULL && !sNoSwap && metatile == 0x224 && inst->secondaryTileset == (const void *)&gTileset_GenericBuilding
         && getenv("WJPC_WALL_SHADOW_FLOOR") == NULL && builder->atlas->slotOf[0x223] != 0
         && builder->atlas->slotOf[0x223] != VOXEL_SLOT_PENDING && builder->atlas->slotOf[0x223] != VOXEL_SLOT_ABSENT)
            metatile = 0x223;
        /* Project QA Change 14 (Brennan, Dewford's first house: "whole flooring needs to be 3D"; Petalburg: "floor shadow needs
         * fixed"): the same for the houses with a floor of mats, which is raised now (tools/voxel3ds/raised_floors.py) - the
         * shadow painted along its back and left walls (0x221), on its wooden edge (0x320) and on the bare floor before it
         * (0x323). WJPC_WALL_SHADOW_FLOOR=1: as drawn. */
        if (inst != NULL && !sNoSwap && inst->secondaryTileset == (const void *)&gTileset_GenericBuilding
         && (metatile == 0x221 || metatile == 0x320 || metatile == 0x323) && getenv("WJPC_WALL_SHADOW_FLOOR") == NULL)
        {
            const int lit = metatile == 0x221 ? 0x229 : metatile == 0x320 ? 0x318 : 0x31B;

            if (builder->atlas->slotOf[lit] != 0 && builder->atlas->slotOf[lit] != VOXEL_SLOT_PENDING
             && builder->atlas->slotOf[lit] != VOXEL_SLOT_ABSENT)
                metatile = lit;
        }
        /* (and Devon Corporation's three floors: the carpet's dark squares along the walls and round the counter, two reds
         * side by side in 3D. WJPC_WALL_SHADOW_FLOOR=1: as drawn.) */
        if (inst != NULL && !sNoSwap && (inst->layoutId == 92 || inst->layoutId == 93 || inst->layoutId == 269)
         && (metatile == 0x381 || (metatile >= 0x383 && metatile <= 0x386)) && getenv("WJPC_WALL_SHADOW_FLOOR") == NULL
         && builder->atlas->slotOf[0x380] != 0 && builder->atlas->slotOf[0x380] != VOXEL_SLOT_PENDING
         && builder->atlas->slotOf[0x380] != VOXEL_SLOT_ABSENT)
            metatile = 0x380;
        /* Project QA Change 13 (Change 12 q3 B, Ever Grande's west cliff in rough steps -
         * tools/voxel3ds/evergrande_west_steps.py): a step's top is the rock's top (0x071), not the cliff face it was
         * drawn as - the face's drawing laid flat read as dark slabs. Its cut record names it: the rock run on down to
         * the sea (foot -176 px), walled with 0x073. */
        if (inst != NULL && inst->layoutId == 9 && x - inst->originX < 4)
        {
            float foot;
            int g, w;
            unsigned sd;
            if (VoxelRelief_Cut(inst, x, y, &foot, &g, &w, &sd) >= 0 && g == 0x071 && w == 0x073 && foot < -10.5f
             && builder->atlas->slotOf[0x071] != 0 && builder->atlas->slotOf[0x071] != VOXEL_SLOT_PENDING
             && builder->atlas->slotOf[0x071] != VOXEL_SLOT_ABSENT)
                metatile = 0x071;
        }
        /* (the new Pacifidlog huts, EmitPacifidlogHut: under them the deck, the finial's cell the sea) */
        if (inst != NULL && inst->layoutId == 16 && getenv("WJPC_PACIFIDLOG_OLD_HUTS") == NULL)
        {
            static const int8_t kHutAt[][2] = { { 1, 9 }, { 2, 19 }, { 11, 21 }, { 15, 10 }, { 16, 18 } };
            const int lx = x - inst->originX, ly = y - inst->originY;
            for (unsigned i = 0; i < sizeof(kHutAt) / sizeof(kHutAt[0]); ++i)
            {
                const int dx = lx - kHutAt[i][0], dy = ly - kHutAt[i][1];
                if (dx == 1 && dy == 0)
                    metatile = 0x170;
                else if (dx >= 0 && dx <= 2 && dy == 1)
                    metatile = 0x208, hutTopEdge = true;   /* (the deck's straight north edge: 0x208's east half) */
                else if (dx >= 0 && dx <= 2 && dy >= 2 && dy <= 3)
                    metatile = 0x221;
            }
        }
    }
    slot = builder->atlas->slotOf[metatile];
    /* test aid: WJPC_FLAT_TREE_DUMP=1 lists the squares whose ground is drawn with a tree in it - a drawing with two or more tiles
     * of the trees' own (those of the metatiles VoxelTree_Part knows, less the plain grounds'). tools/qa/flat_trees.py reads it. */
    {
        static int sDump = -1;
        const VoxelMapInstance *di = VoxelWorld_GetInstanceAt(x, y);

        if (sDump < 0)
            sDump = getenv("WJPC_FLAT_TREE_DUMP") != NULL;
        if (sDump && di != NULL && metatile >= 0 && metatile < 0x400)
        {
            extern const uint16_t *VoxelAtlas_MetatileEntries(const void *primary, const void *secondary, unsigned id);
            static const void *sFor[64];
            static uint8_t sTree[64][1024];
            const uint16_t *m = VoxelAtlas_MetatileEntries(di->primaryTileset, di->secondaryTileset, (unsigned)metatile), *e;
            int set = 0, n = 0;

            while (set < 63 && sFor[set] != NULL && sFor[set] != di->secondaryTileset)
                ++set;
            if (sFor[set] == NULL)
            {
                static const uint16_t kPlain[] = { 0x000, 0x001, 0x002, 0x004, 0x015, 0x170, 0x071, 0x07C, 0x0A9, 0x124, 0x121 };

                sFor[set] = di->secondaryTileset;
                for (unsigned id = 0; id < 0x400; ++id)
                    if (VoxelTree_Part(di->secondaryTileset, (int)id) >= 0 && VoxelTree_Part(di->secondaryTileset, (int)id) != VOXEL_TREE_GRASS
                     && (e = VoxelAtlas_MetatileEntries(di->primaryTileset, di->secondaryTileset, id)) != NULL)
                        for (int k = 0; k < 8; ++k)
                            sTree[set][e[k] & 0x3FF] = 1;
                for (unsigned i = 0; i < sizeof(kPlain) / sizeof(kPlain[0]); ++i)
                    if ((e = VoxelAtlas_MetatileEntries(di->primaryTileset, di->secondaryTileset, kPlain[i])) != NULL)
                        for (int k = 0; k < 8; ++k)
                            sTree[set][e[k] & 0x3FF] = 0;
                sTree[set][0] = 0;
            }
            for (int k = 0; m != NULL && k < 8; ++k)
                n += sTree[set][m[k] & 0x3FF];
            if (n >= 2)
                fprintf(stderr, "FLATTREE %d %d %d map %03X drawn %03X tiles %d\n", di->layoutId, x - di->originX, y - di->originY,
                        VoxelWorld_GetMetatileId(x, y), metatile, n);
        }
    }
    /* Project QA Change 13 (Brennan, Change 12 Route119_02: "weird raised water" north of the log bridge): a log
     * bridge's deck rows carry a strip of the river (the top row's first 3 px, the bottom row's last 3); lifted with
     * the deck the strip stood as a band of water up at the logs. The deck is drawn without it - its logs stretched
     * over the cell - the river beside it being the river's. WJPC_LOG_DECK_WATER=1: as before. */
    {
        const VoxelMapInstance *li = VoxelWorld_GetInstanceAt(x, y);
        static int sKeep = -1;
        if (sKeep < 0)
            sKeep = getenv("WJPC_LOG_DECK_WATER") != NULL || getenv("WJPC_LOG_BRIDGE_FLAT") != NULL;
        if (!sKeep && li != NULL && li->secondaryTileset == (const void *)&gTileset_Fortree
         && (LogBridgeTop(metatile) || LogBridgeBottom(metatile))
         && slot != 0 && slot != VOXEL_SLOT_PENDING && slot != VOXEL_SLOT_ABSENT)
        {
            VoxelAtlas_SlotUV(slot - 1, u0, v0, u1, v1);
            if (LogBridgeTop(metatile))
                *v0 = *v0 + (*v1 - *v0) * (3.0f / 16.0f);
            else
                *v1 = *v1 - (*v1 - *v0) * (3.0f / 16.0f);
            return true;
        }
    }
    if (hutTopEdge && slot != 0 && slot != VOXEL_SLOT_PENDING && slot != VOXEL_SLOT_ABSENT)
    {
        /* (Brennan 22:05's picture: a square notch where the corner cells' rounded edge met the full deck the huts'
         * row had become - the row the 2D hut stood on is sea with the deck's north edge, as the corners draw it) */
        VoxelAtlas_SlotUV(slot - 1, u0, v0, u1, v1);
        *u0 = *u0 + (*u1 - *u0) * 0.5f;
        return true;
    }

    if (slot == 0 || slot == VOXEL_SLOT_PENDING)
    {
        ++builder->uncovered;
        return false;
    }
    if (slot == VOXEL_SLOT_ABSENT)
        return false;
    VoxelAtlas_SlotUV(slot - 1, u0, v0, u1, v1);
    return true;
}

/* ── Face emission ──────────────────────────────────────────────────────── */

/* Horizontal face at height `h`, spanning the tile inset from its edges. */
void VoxelMesh_Top(VoxelBuilder *b, float wx, float wz, float h, float inset,
                    float u0, float v0, float u1, float v1, float shade)
{
    float x0 = wx + inset, x1 = wx + 1.0f - inset;
    float z0 = wz + inset, z1 = wz + 1.0f - inset;

    VoxelBuilder_Quad(b,
        &(VoxelVertex){x0, h, z0, u0, v0, shade},
        &(VoxelVertex){x1, h, z0, u1, v0, shade},
        &(VoxelVertex){x1, h, z1, u1, v1, shade},
        &(VoxelVertex){x0, h, z1, u0, v1, shade});
}

void VoxelMesh_South(VoxelBuilder *b, float wx, float wz, float yBottom, float yTop,
                      float inset, float u0, float v0, float u1, float v1)
{
    float x0 = wx + inset, x1 = wx + 1.0f - inset, z = wz + 1.0f - inset;

    VoxelBuilder_Quad(b,
        &(VoxelVertex){x0, yBottom, z, u0, v1, SHADE_SOUTH},
        &(VoxelVertex){x1, yBottom, z, u1, v1, SHADE_SOUTH},
        &(VoxelVertex){x1, yTop,    z, u1, v0, SHADE_SOUTH},
        &(VoxelVertex){x0, yTop,    z, u0, v0, SHADE_SOUTH});
}

void VoxelMesh_North(VoxelBuilder *b, float wx, float wz, float yBottom, float yTop,
                      float inset, float u0, float v0, float u1, float v1)
{
    float x0 = wx + inset, x1 = wx + 1.0f - inset, z = wz + inset;

    VoxelBuilder_Quad(b,
        &(VoxelVertex){x1, yBottom, z, u0, v1, SHADE_NORTH},
        &(VoxelVertex){x0, yBottom, z, u1, v1, SHADE_NORTH},
        &(VoxelVertex){x0, yTop,    z, u1, v0, SHADE_NORTH},
        &(VoxelVertex){x1, yTop,    z, u0, v0, SHADE_NORTH});
}

void VoxelMesh_West(VoxelBuilder *b, float wx, float wz, float yBottom, float yTop,
                     float inset, float u0, float v0, float u1, float v1)
{
    float x = wx + inset, z0 = wz + inset, z1 = wz + 1.0f - inset;

    VoxelBuilder_Quad(b,
        &(VoxelVertex){x, yBottom, z0, u0, v1, SHADE_WEST},
        &(VoxelVertex){x, yBottom, z1, u1, v1, SHADE_WEST},
        &(VoxelVertex){x, yTop,    z1, u1, v0, SHADE_WEST},
        &(VoxelVertex){x, yTop,    z0, u0, v0, SHADE_WEST});
}

void VoxelMesh_East(VoxelBuilder *b, float wx, float wz, float yBottom, float yTop,
                     float inset, float u0, float v0, float u1, float v1)
{
    float x = wx + 1.0f - inset, z0 = wz + inset, z1 = wz + 1.0f - inset;

    VoxelBuilder_Quad(b,
        &(VoxelVertex){x, yBottom, z1, u0, v1, SHADE_EAST},
        &(VoxelVertex){x, yBottom, z0, u1, v1, SHADE_EAST},
        &(VoxelVertex){x, yTop,    z0, u1, v0, SHADE_EAST},
        &(VoxelVertex){x, yTop,    z1, u0, v0, SHADE_EAST});
}

/* ── Single tiles ───────────────────────────────────────────────────────── */

/* Height of the block a shape is drawn as, or 0 for a flat tile.
 * The values are the reference's. Terrain has none: what stands
 * up outdoors is modelled or read off its drawing, never raised from here.
 * Water lies flush with the ground: recessed, its rim drew a line along every
 * shore that the art, which already draws its own bank, does not have. */
static float ShapeHeight(VoxelVisualShape shape)
{
    switch (shape)
    {
    case VOXEL_SHAPE_DECAL:   return 0.02f; /* rugs and mats, just off the floor */
    case VOXEL_SHAPE_COUNTER: return 0.70f;
    default:                  return 0.0f;
    }
}

/* ── Furniture ──────────────────────────────────────────────────────────── */

/* A box of one flat colour, inset from the tile edges. Used for the parts the
 * reference draws untextured: table sides and legs, television bodies. */
static void EmitSolidBox(VoxelBuilder *b, float wx, float wz, VoxelSolidColor color,
                         float x0, float z0, float x1, float z1, float yBottom, float yTop)
{
    float u0, v0, u1, v1;

    /* Written out rather than routed through the face helpers, which span a
     * whole tile; a leg is a tenth of one. */
    VoxelAtlas_SolidUV(color, &u0, &v0, &u1, &v1);
    VoxelBuilder_Quad(b,
        &(VoxelVertex){wx + x0, yTop, wz + z0, u0, v0, SOLID_LIT},
        &(VoxelVertex){wx + x1, yTop, wz + z0, u1, v0, SOLID_LIT},
        &(VoxelVertex){wx + x1, yTop, wz + z1, u1, v1, SOLID_LIT},
        &(VoxelVertex){wx + x0, yTop, wz + z1, u0, v1, SOLID_LIT});
    /* South */
    VoxelBuilder_Quad(b,
        &(VoxelVertex){wx + x0, yBottom, wz + z1, u0, v1, SOLID_FRONT},
        &(VoxelVertex){wx + x1, yBottom, wz + z1, u1, v1, SOLID_FRONT},
        &(VoxelVertex){wx + x1, yTop,    wz + z1, u1, v0, SOLID_FRONT},
        &(VoxelVertex){wx + x0, yTop,    wz + z1, u0, v0, SOLID_FRONT});
    /* North */
    VoxelBuilder_Quad(b,
        &(VoxelVertex){wx + x1, yBottom, wz + z0, u0, v1, SOLID_BACK},
        &(VoxelVertex){wx + x0, yBottom, wz + z0, u1, v1, SOLID_BACK},
        &(VoxelVertex){wx + x0, yTop,    wz + z0, u1, v0, SOLID_BACK},
        &(VoxelVertex){wx + x1, yTop,    wz + z0, u0, v0, SOLID_BACK});
    /* West */
    VoxelBuilder_Quad(b,
        &(VoxelVertex){wx + x0, yBottom, wz + z0, u0, v1, SOLID_SIDE},
        &(VoxelVertex){wx + x0, yBottom, wz + z1, u1, v1, SOLID_SIDE},
        &(VoxelVertex){wx + x0, yTop,    wz + z1, u1, v0, SOLID_SIDE},
        &(VoxelVertex){wx + x0, yTop,    wz + z0, u0, v0, SOLID_SIDE});
    /* East */
    VoxelBuilder_Quad(b,
        &(VoxelVertex){wx + x1, yBottom, wz + z1, u0, v1, SOLID_SIDE},
        &(VoxelVertex){wx + x1, yBottom, wz + z0, u1, v1, SOLID_SIDE},
        &(VoxelVertex){wx + x1, yTop,    wz + z0, u1, v0, SOLID_SIDE},
        &(VoxelVertex){wx + x1, yTop,    wz + z1, u0, v0, SOLID_SIDE});
}

/*
 * Furniture: VoxelWorld_ClassifyTile announces televisions only (TABLE, BED
 * and DECAL are kept in the enum for the scene dumps but never produced).
 */
static void EmitFurniture(VoxelBuilder *builder, int x, int y,
                          float u0, float v0, float u1, float v1)
{
    float wx = (float)x, wz = (float)y;
    /* A television: a stand, a screen facing south, and a dark body. */
    const float stand = 0.3f, top = 1.0f;

    EmitSolidBox(builder, wx, wz, VOXEL_SOLID_GREY,
                 0.0f, 0.0f, 1.0f, 1.0f, 0.0f, stand);
    EmitSolidBox(builder, wx, wz, VOXEL_SOLID_BLACK,
                 0.0f, 0.3f, 1.0f, 0.8f, stand, top);
    /* The metatile's own art is the screen. */
    VoxelBuilder_Quad(builder,
        &(VoxelVertex){wx,        stand, wz + 0.79f, u0, v1, SHADE_SOUTH},
        &(VoxelVertex){wx + 1.0f, stand, wz + 0.79f, u1, v1, SHADE_SOUTH},
        &(VoxelVertex){wx + 1.0f, top,   wz + 0.79f, u1, v0, SHADE_SOUTH},
        &(VoxelVertex){wx,        top,   wz + 0.79f, u0, v0, SHADE_SOUTH});
}

/* A sign or a potted plant: the metatile stood upright across the tile. */
static void EmitUpright(VoxelBuilder *builder, int x, int y,
                        float u0, float v0, float u1, float v1)
{
    float wx = (float)x, wz = (float)y + 0.5f;
    const float height = 1.0f;

    VoxelBuilder_Quad(builder,
        &(VoxelVertex){wx,        0.0f,   wz, u0, v1, SHADE_TOP},
        &(VoxelVertex){wx + 1.0f, 0.0f,   wz, u1, v1, SHADE_TOP},
        &(VoxelVertex){wx + 1.0f, height, wz, u1, v0, SHADE_TOP},
        &(VoxelVertex){wx,        height, wz, u0, v0, SHADE_TOP});
}

static void EmitTile(VoxelBuilder *builder, int x, int y, VoxelVisualShape shape)
{
    float wx = (float)x, wz = (float)y;
    float u0, v0, u1, v1;
    float h = ShapeHeight(shape);

    if (!VoxelMesh_TileUV(builder, x, y, &u0, &v0, &u1, &v1))
        return;

    switch (shape)
    {
    case VOXEL_SHAPE_FURNITURE:
        EmitFurniture(builder, x, y, u0, v0, u1, v1);
        return;
    case VOXEL_SHAPE_SIGN:
        EmitUpright(builder, x, y, u0, v0, u1, v1);
        return;
    default:
        break;
    }

    VoxelMesh_Top(builder, wx, wz, h, 0.0f, u0, v0, u1, v1, SHADE_TOP);
    if (h == 0.0f)
        return;

    {
        VoxelVisualShape south = VoxelMesh_Classify(x, y + 1);
        VoxelVisualShape north = VoxelMesh_Classify(x, y - 1);
        VoxelVisualShape west = VoxelMesh_Classify(x - 1, y);
        VoxelVisualShape east = VoxelMesh_Classify(x + 1, y);

        /* A face is hidden by the void and by a neighbour of the same height. */
        if (south != VOXEL_SHAPE_VOID && south != shape)
            VoxelMesh_South(builder, wx, wz, 0.0f, h, 0.0f, u0, v0, u1, v1);
        if (north != VOXEL_SHAPE_VOID && north != shape)
            VoxelMesh_North(builder, wx, wz, 0.0f, h, 0.0f, u0, v0, u1, v1);
        if (west != VOXEL_SHAPE_VOID && west != shape)
            VoxelMesh_West(builder, wx, wz, 0.0f, h, 0.0f, u0, v0, u1, v1);
        if (east != VOXEL_SHAPE_VOID && east != shape)
            VoxelMesh_East(builder, wx, wz, 0.0f, h, 0.0f, u0, v0, u1, v1);
    }
}

/*
 * A lifted cell: its own metatile laid on its relief lattice, every point of
 * the drawing at (u, h, v + h). Level cells need one quad; slopes take the
 * 4-pixel lattice. Shade 1: the drawing's own light is already in it.
 */
#if CTR_VOXEL_LIGHTING
/*
 * The sun's face term at lattice point (a, c) of cell (x, y), from the slope
 * a tile across: two points either side, reaching into the neighbouring
 * cells. The lattice follows the drawing pixel by pixel - a ledge's berm
 * rises 3 px on one row and 2 on the next - and a quad's own normal turned
 * that into stripes a quarter of a tile apart wherever a slope faces away
 * from the sun. The shape of a mountain or a berm is a tile or more across;
 * over an even span the alternation cancels out and the shape stays.
 *
 * Points (u, h, v + h): the surface's tangents are (1, hu, hu) and
 * (0, hv, 1 + hv), so its upward normal is (-hu, 1 + hv, -hv).
 */
static float ReliefHeight(const int16_t *const cells[3][3], int a, int c)
{
    const int n = VOXEL_RELIEF_SIDE - 1;
    int cx = a < 0 ? 0 : a > n ? 2 : 1, cz = c < 0 ? 0 : c > n ? 2 : 1;
    const int16_t *g = cells[cz][cx];

    if (g == NULL)
        return 0.0f;
    a -= (cx - 1) * n;
    c -= (cz - 1) * n;
    return (float)g[c * VOXEL_RELIEF_SIDE + a];
}

static float ReliefFace(const int16_t *const cells[3][3], int a, int c)
{
    /* pixels over four lattice steps (a tile): tiles per tile */
    float hu = (ReliefHeight(cells, a + 2, c) - ReliefHeight(cells, a - 2, c)) / 16.0f;
    float hv = (ReliefHeight(cells, a, c + 2) - ReliefHeight(cells, a, c - 2)) / 16.0f;

    return VoxelLighting_Face(-hu, 1.0f + hv, -hv);
}
#endif

/* A cut tile's flat ground, on the relief's own lattice: every edge it
 * shares with a relief cell beside it has that cell's points on it, so no
 * T-junction opens a crack between them. */
static bool OnFloor(const int16_t *g, int i, int j, int floor)
{
    return g[j * VOXEL_RELIEF_SIDE + i] <= floor && g[j * VOXEL_RELIEF_SIDE + i + 1] <= floor
        && g[(j + 1) * VOXEL_RELIEF_SIDE + i] <= floor && g[(j + 1) * VOXEL_RELIEF_SIDE + i + 1] <= floor;
}

/* Where a cut tile's ground runs on under the rock beside it. */
static const int8_t kCutFill[][2] = { { 0, 1 }, { -1, 1 }, { 1, 1 }, { -1, 0 }, { 1, 0 } };

/* A cut tile's drawing, flat at its foot (the builder's lift), in the
 * relief's own grid: its quads meet the relief's at every lattice point and
 * leave no crack between them. */
/* Does the 4x4 pixel block (i, j) of a cut tile have rock in it? `rows` are
 * the tile's background bits (VoxelRelief_CutVariant): a clear bit is rock. */
static int CutRockPixels(const uint8_t *rows, int i, int j)
{
    int rock = 0;

    for (int py = 4 * j; py < 4 * j + 4; ++py)
    {
        unsigned bits = (unsigned)rows[2 * py] | ((unsigned)rows[2 * py + 1] << 8);

        for (int px = 4 * i; px < 4 * i + 4; ++px)
            if (!((bits >> px) & 1u))
                ++rock;
    }
    return rock;
}

/* The light of the open ground at `level` (tiles, the map's base not counted) in square (x, y): the brightest of its points
 * lying there - those under rock have every ray to the sun stopped -; with none, the square north of it's south side.
 * (Project QA Change 14, the black smears and lines behind the corners of rocks.) */
static float OpenGroundLight(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, float level)
{
#if CTR_VOXEL_LIGHTING
    const int16_t *g = VoxelWorld_GetInstanceAt(x, y) == inst ? VoxelRelief_Cell(inst, x, y) : NULL;
    const float lift = b->lift, shift = b->shift;
    float best = -1.0f;

    if (!b->lighting)
        return 1.0f;
    b->lift = b->shift = level;
    for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; k += 2)
        if (g == NULL || g[k] <= (int)lroundf(level * 16.0f) + 1 || VoxelLighting_LandCastsNothing())
            best = fmaxf(best, VoxelLighting_VertexShade(b, &(VoxelVertex){ x + (k % VOXEL_RELIEF_SIDE) / (VOXEL_RELIEF_SIDE - 1.0f), 0.02f,
                                                                           y + (k / VOXEL_RELIEF_SIDE) / (VOXEL_RELIEF_SIDE - 1.0f), 0, 0, 1.0f }));
    /* (and in the shade of a tree beside it, all its points at the tree's foot: the open ground north of it lies in the sun -
     * a black corner beside a tree on Route 112's crest) */
    for (int k = 0; k < VOXEL_RELIEF_SIDE && best < 0.5f; k += 2)
        best = fmaxf(best, VoxelLighting_VertexShade(b, &(VoxelVertex){ x + k / (VOXEL_RELIEF_SIDE - 1.0f), 0.02f, y - 0.25f, 0, 0, 1.0f }));
    b->lift = lift;
    b->shift = shift;
    return best;
#else
    (void)b; (void)inst; (void)x; (void)y; (void)level;
    return 1.0f;
#endif
}

/*
 * A cut tile's flat layer, at its foot. Where a block of the drawing has rock
 * in it the layer is `gu0..` - the plain ground behind it - and where it is all
 * background, the tile's own drawing (a shore's foam, a coast's edge): the
 * rock the drawing carries, flat at the foot, was a second copy of the lifted
 * rock, which the camera's perspective moves off it - a wedge stuck to the
 * ground beside the mountain. With no rows or no ground, the whole tile.
 */
static void EmitCutGround(VoxelBuilder *b, int x, int y, float u0, float v0, float u1, float v1,
                          const uint8_t *rows, const float *gnd, const int16_t *g, int floor)
{
    const int n = VOXEL_RELIEF_SIDE - 1;
    int lo = floor, hi = INT16_MIN;
    /* a mountain's rock, a level or more of it over the foot; a ledge's lip
     * keeps its whole drawing flat under it, as it always had. Over the
     * foot, not over the cell's own lowest point: a rim or a band's corner
     * lifted whole (its lattice flat a level up) left its rock drawn again
     * flat at the foot, seen past the rim as the mountain painted on the
     * ground behind it */
    bool mountain;

    for (int k = 0; g != NULL && k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
    {
        if (g[k] < lo) lo = g[k];
        if (g[k] > hi) hi = g[k];
    }
    mountain = g != NULL && hi - lo >= 16;
    /* Project QA Change 14 (Brennan, Mt. Chimney's rocks: "weird lines"; black smears behind the corners of rocks everywhere):
     * the points of this layer that lie under the rock itself have every ray to the sun stopped, and the ground seen between
     * them and the rock's drawn outline ran into black. Those take the light of the nearest point beside the rock; under a
     * rim, all of it rock, the ground just behind it. WJPC_CUT_GROUND_DARK=1: as before. */
    float light[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    bool own = false;
    const bool lit = b->lighting;
#if CTR_VOXEL_LIGHTING
    static int sDark = -1;
    if (sDark < 0)
        sDark = getenv("WJPC_CUT_GROUND_DARK") != NULL;
    if (lit && g != NULL && b->lightingConstant < 0.0f && !sDark)
    {
        const float level = b->lift * 16.0f + 2.0f;
        bool open[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], any = false;

        for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
        {
            /* (with the sun in the south no point is dark for the rock over it; taken from the nearest open point, a whole
             * square at a slope's foot had the shade of a tree at its foot's end - a black square on Route 112's crest) */
            open[k] = g[k] <= level || VoxelLighting_LandCastsNothing();
            any = any || open[k];
        }
        for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
            if (open[k] || !any)
            {
                const VoxelVertex v = { x + (k % VOXEL_RELIEF_SIDE) / (float)n, 0.0f,
                                        any ? y + (k / VOXEL_RELIEF_SIDE) / (float)n : y - 0.125f, 0, 0, 1.0f };
                light[k] = VoxelLighting_VertexShade(b, &v);
            }
        for (int k = 0; any && k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
            if (!open[k])
            {
                int best = 1 << 20;

                for (int q = 0; q < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++q)
                {
                    const int dx = q % VOXEL_RELIEF_SIDE - k % VOXEL_RELIEF_SIDE, dy = q / VOXEL_RELIEF_SIDE - k / VOXEL_RELIEF_SIDE;

                    if (open[q] && dx * dx + dy * dy < best)
                        best = dx * dx + dy * dy, light[k] = light[q];
                }
            }
        own = true;
        b->lighting = false;
    }
#endif
#define CUT_LIGHT(i, j) (own ? light[(j) * VOXEL_RELIEF_SIDE + (i)] : SHADE_TOP)
    for (int j = 0; j < n; ++j)
        for (int i = 0; i < n; ++i)
        {
            float xa = x + i / (float)n, xb = x + (i + 1) / (float)n;
            float za = y + j / (float)n, zb = y + (j + 1) / (float)n;
            float ua, ub, va, vb;
            int rock = rows != NULL ? CutRockPixels(rows, i, j) : 0;

            /* a block that is mostly rock lying on the foot stays its own
             * drawing: it is the flank itself there (EmitRelief leaves it to
             * this layer). Anywhere the rock is lifted, its copy flat at the
             * foot is a second outline beside the lifted one - a row of grey
             * teeth along a flank's foot -, and the ground is drawn */
            if (rows != NULL && gnd != NULL && rock > 0
             && (rock < 12 || (mountain && !OnFloor(g, i, j, floor))))
            {
                ua = gnd[0] + (gnd[2] - gnd[0]) * i / n; ub = gnd[0] + (gnd[2] - gnd[0]) * (i + 1) / n;
                va = gnd[1] + (gnd[3] - gnd[1]) * j / n; vb = gnd[1] + (gnd[3] - gnd[1]) * (j + 1) / n;
            }
            else
            {
                ua = u0 + (u1 - u0) * i / n; ub = u0 + (u1 - u0) * (i + 1) / n;
                va = v0 + (v1 - v0) * j / n; vb = v0 + (v1 - v0) * (j + 1) / n;
            }

            VoxelBuilder_Quad(b, &(VoxelVertex){xa, 0.0f, za, ua, va, CUT_LIGHT(i, j)},
                              &(VoxelVertex){xb, 0.0f, za, ub, va, CUT_LIGHT(i + 1, j)},
                              &(VoxelVertex){xb, 0.0f, zb, ub, vb, CUT_LIGHT(i + 1, j + 1)},
                              &(VoxelVertex){xa, 0.0f, zb, ua, vb, CUT_LIGHT(i, j + 1)});
        }
#undef CUT_LIGHT
    b->lighting = lit;
}

/* A cut tile cut along its diagonals (VoxelRelief_CutDiagonals). */
typedef VoxelCutDiagonals CutDiagonals;

/* A triangle of the cell, its vertices at pixels (X, Y) of the tile, cut by
 * the diagonals: what is left drawn as quads (a fan of the convex piece),
 * an odd one left over as a triangle. */
static void EmitCutTri(VoxelBuilder *b, const VoxelVertex *v0, const VoxelVertex *v1,
                       const VoxelVertex *v2, const float px[3][2], const CutDiagonals *cut)
{
    VoxelVertex poly[2][3 + 4];
    float pp[2][3 + 4][2];
    int n = 3, cur = 0;

    poly[0][0] = *v0; poly[0][1] = *v1; poly[0][2] = *v2;
    for (int i = 0; i < 3; ++i)
    {
        pp[0][i][0] = px[i][0];
        pp[0][i][1] = px[i][1];
    }
    for (int k = 0; k < cut->count && n > 0; ++k)
    {
        int m = 0, nxt = cur ^ 1;

        for (int i = 0; i < n; ++i)
        {
            int j = (i + 1) % n;
            float di = cut->a[k] * pp[cur][i][0] + cut->b[k] * pp[cur][i][1] - cut->c[k];
            float dj = cut->a[k] * pp[cur][j][0] + cut->b[k] * pp[cur][j][1] - cut->c[k];

            if (di <= 0.0f)
            {
                poly[nxt][m] = poly[cur][i];
                pp[nxt][m][0] = pp[cur][i][0];
                pp[nxt][m][1] = pp[cur][i][1];
                ++m;
            }
            if ((di < 0.0f && dj > 0.0f) || (di > 0.0f && dj < 0.0f))
            {
                float t = di / (di - dj);
                const VoxelVertex *p = &poly[cur][i], *q = &poly[cur][j];

                poly[nxt][m] = (VoxelVertex){ p->x + (q->x - p->x) * t, p->y + (q->y - p->y) * t,
                                              p->z + (q->z - p->z) * t, p->u + (q->u - p->u) * t,
                                              p->v + (q->v - p->v) * t,
                                              p->shade + (q->shade - p->shade) * t };
                pp[nxt][m][0] = pp[cur][i][0] + (pp[cur][j][0] - pp[cur][i][0]) * t;
                pp[nxt][m][1] = pp[cur][i][1] + (pp[cur][j][1] - pp[cur][i][1]) * t;
                ++m;
            }
        }
        n = m;
        cur = nxt;
    }
    for (int i = 1; i + 1 < n; i += 2)
    {
        if (i + 2 < n)
            VoxelBuilder_Quad(b, &poly[cur][0], &poly[cur][i], &poly[cur][i + 1], &poly[cur][i + 2]);
        else
        {
#if CTR_VOXEL_LIGHTING
            if (b->lighting)
                VoxelLighting_Tri(b, &poly[cur][0], &poly[cur][i], &poly[cur][i + 1]);
            else
#endif
                VoxelBuilder_Tri(b, &poly[cur][0], &poly[cur][i], &poly[cur][i + 1]);
        }
    }
}

/* A quad of the cell (p0..p3 at pixels px), split into two triangles as
 * VoxelBuilder_Quad splits it, each cut by the diagonals; whole when none
 * of them reaches it. */
static void EmitCutQuad(VoxelBuilder *b, const VoxelVertex *p0, const VoxelVertex *p1,
                        const VoxelVertex *p2, const VoxelVertex *p3, const float px[4][2],
                        const CutDiagonals *cut)
{
    bool inside = true, outside = false;

    for (int k = 0; k < cut->count; ++k)
    {
        int in = 0;

        for (int i = 0; i < 4; ++i)
            in += cut->a[k] * px[i][0] + cut->b[k] * px[i][1] <= cut->c[k];
        inside = inside && in == 4;
        outside = outside || in == 0;
    }
    if (outside)
        return;
    if (inside)
    {
        VoxelBuilder_Quad(b, p0, p1, p2, p3);
        return;
    }
    {
        const float t0[3][2] = { { px[0][0], px[0][1] }, { px[1][0], px[1][1] }, { px[2][0], px[2][1] } };
        const float t1[3][2] = { { px[0][0], px[0][1] }, { px[2][0], px[2][1] }, { px[3][0], px[3][1] } };

        EmitCutTri(b, p0, p1, p2, t0, cut);
        EmitCutTri(b, p0, p2, p3, t1, cut);
    }
}

/*
 * Ground run on under cell (x, y) at the builder's lift: a quad two pixels
 * past the cell, so that no ray between it and the floors beside it - a
 * pixel or two higher - finds the clear colour. Past a side where the cell
 * beyond is lower than the run on within those two pixels (a band falling
 * away from it) it stops at the cell's edge: past it, it stood over the
 * band's foot as a slit of ground along the joint.
 */
static void EmitRunOn(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                      float u0, float v0, float u1, float v1)
{
    static const int8_t kSide[4][2] = { { -1, 0 }, { 1, 0 }, { 0, -1 }, { 0, 1 } };
    const int n = VOXEL_RELIEF_SIDE;
    const float m = 2.0f / 16.0f, level = b->lift * 16.0f;
    float pad[4];

    for (int k = 0; k < 4; ++k)
    {
        int nx = x + kSide[k][0], ny = y + kSide[k][1];
        const int16_t *g;
        float low = 0.0f;

        pad[k] = m;
        if (VoxelWorld_GetInstanceAt(nx, ny) != inst)
            continue;
        g = VoxelRelief_Cell(inst, nx, ny);
        if (g != NULL)
        {
            low = INT16_MAX;
            for (int t = 0; t < n; ++t)
            {
                /* the neighbour's edge facing this cell, and its points a
                 * lattice step in: two pixels in is half way */
                int edge, in;

                if (k < 2)
                {
                    int a = k == 0 ? n - 1 : 0;
                    edge = t * n + a;
                    in = t * n + (k == 0 ? a - 1 : a + 1);
                }
                else
                {
                    int c = k == 2 ? n - 1 : 0;
                    edge = c * n + t;
                    in = (k == 2 ? c - 1 : c + 1) * n + t;
                }
                if (g[edge] < low) low = g[edge];
                if ((g[edge] + g[in]) * 0.5f < low) low = (g[edge] + g[in]) * 0.5f;
            }
        }
        if (low < level - 0.01f)
            pad[k] = 0.0f;
    }
    VoxelBuilder_Quad(b, &(VoxelVertex){x - pad[0], 0.0f, y - pad[2], u0, v0, SHADE_TOP},
                      &(VoxelVertex){x + 1 + pad[1], 0.0f, y - pad[2], u1, v0, SHADE_TOP},
                      &(VoxelVertex){x + 1 + pad[1], 0.0f, y + 1 + pad[3], u1, v1, SHADE_TOP},
                      &(VoxelVertex){x - pad[0], 0.0f, y + 1 + pad[3], u0, v1, SHADE_TOP});
}

/* `metatile` >= 0 draws the cell with that atlas id (a cut tile's). With
 * `onFloor`, every quad lying on `floor` (pixels) is left out: the ground
 * drawn flat under it is that quad already, and the two would fight for
 * its depth. `rows`: the cut tile's background bits, cut along its
 * diagonals where it is a polygon (VoxelRelief_CutDiagonals). */
static void EmitReliefUV(VoxelBuilder *b, int x, int y, const int16_t *g, const int16_t *s,
                         float u0, float v0, float u1, float v1,
                         bool onFloor, int floor, const uint8_t *rows);

/*
 * Brennan 2026-11-24 13:14 (Shoal Cave: "The stairs ... don't look 3D ... Check and make sure stairs are 3D and that
 * they are accessible to go up and down them"): a cave's flight of stairs (the Cave tileset's 0x204, Shoal Cave's
 * icy 0x363) on its raised rock. Laid as its relief, every point as far south as it is high, a flight a rock's height
 * up one cell is an upright wall with the steps drawn on it. Here it is real steps: one a quarter of its rise (4 px
 * of a 16 px climb), tread and riser, from the floor at its top to the floor at its foot; where that is steeper than
 * the player's path (one cell up per cell along), its foot runs on over the floor below, half a cell. The drawing
 * is laid on it by the 45-degree screen key (z - y): its drawn steps where the real ones are. Treads lit full, risers
 * a little darker, the flight's sides darker still. WJPC_CAVE_STAIRS_FLAT=1: the relief's wall, as before.
 */
extern bool Port_LayoutJaggedStairs(int id);   /* (voxel3d_pc.c: Jagged Pass and the layouts whose stairs are laid as its) */
extern const struct Tileset gTileset_Cave;
extern const struct Tileset gTileset_Lavaridge;
extern const struct Tileset gTileset_MeteorFalls;
extern const struct Tileset gTileset_NavelRock;
extern const struct Tileset gTileset_Dewford;

static bool CaveStairCell(int x, int y, const VoxelMapInstance **out)
{
    static int sOff = -1;
    const VoxelMapInstance *inst;
    int m;

    if (sOff < 0)
        sOff = getenv("WJPC_CAVE_STAIRS_FLAT") != NULL;
    if (sOff || (inst = VoxelWorld_GetInstanceAt(x, y)) == NULL)
        return false;
    m = VoxelWorld_GetMetatileId(x, y);
    *out = inst;
    /* (Brennan 2026-11-24 14:28: "Stairs in birth island ... should be 3D": Birth Island's and Navel Rock's stone
     * flights, General tiles, on their islands' relief - tools/voxel3ds/island_relief.py) */
    if (inst->secondaryTileset == (const void *)&gTileset_Dewford
     && (inst->layoutId == 404 || inst->layoutId == 421))  /* LAYOUT_BIRTH_ISLAND_EXTERIOR, LAYOUT_NAVEL_ROCK_EXTERIOR */
        return m == 0x0AF || m == 0x0CF;
    /* Project QA Change 9 (Brennan 2026-12-12: Mossdeep "stairs are not 3D", Sootopolis "no stairs are 3D here"):
     * Mossdeep's stone flights (General 0xAF / 0xCF) and Sootopolis's (its 0x244 / 0x245) on their towns' relief,
     * laid as a slope with the steps drawn on it, are real steps too. WJPC_TOWN_STAIRS_FLAT=1: as before. */
    if (getenv("WJPC_TOWN_STAIRS_FLAT") == NULL)
    {
        if (inst->layoutId == 7)   /* LAYOUT_MOSSDEEP_CITY */
            return m == 0x0AF || m == 0x0CF;
        if (inst->layoutId == 8)   /* LAYOUT_SOOTOPOLIS_CITY */
            return m == 0x244 || m == 0x245;
        /* Project QA Change 13 (Brennan, Change 12 Route116_01 box 0 "steps need redone"): Route 116's grey stone
         * flights (General 0xAF / 0xCF), one level high, were a grey block with steps painted on it; as real
         * steps like Mossdeep's. Only Route 116: the taller flights elsewhere (Battle Frontier, Mt Pyre, Route
         * 115) look better as the jagged flights they are (tried 2026-12-16: as real steps they turned into a few
         * big blocks). WJPC_ROUTE_STAIRS_FLAT=1: as before. */
        if (inst->layoutId == 32 /* LAYOUT_ROUTE116 */ && (m == 0x0AF || m == 0x0CF)
         && getenv("WJPC_ROUTE_STAIRS_FLAT") == NULL)
            return true;
    }
    if (!inst->underground)
        return false;
    /* (and Meteor Falls' flights, Navel Rock's: the same in their own tiles - cave_relief.py STAIRS_BY_SET) */
    if (inst->secondaryTileset == (const void *)&gTileset_Cave)
        return m == 0x204 || m == 0x363;
    if (inst->secondaryTileset == (const void *)&gTileset_MeteorFalls)
        return m == 0x202;
    if (inst->secondaryTileset == (const void *)&gTileset_NavelRock)
        return m == 0x204 || m == 0x37B;
    /* (Project QA, Brennan's Hoenn 3D review 2026-12-02: Magma Hideout "stairs not 3D" on 1F-4F - its yellow-edged
     * flights 0x2AF and the General's grey one 0x0AF/0x0CF (1F), on the floors cave_relief.py now lifts by them) */
    if (inst->secondaryTileset == (const void *)&gTileset_Lavaridge && getenv("WJPC_MAGMA_STAIRS_FLAT") == NULL)
        return m == 0x2AF || m == 0x0AF || m == 0x0CF;
    return false;
}

static void StairVertex(VoxelVertex *v, float x, float h, float z, float u, float q0, float q1,
                        float v0, float v1, float shade)
{
    float q = z - h, t = q1 > q0 ? (q - q0) / (q1 - q0) : 0.0f;

    t = t < 0.0f ? 0.0f : t > 1.0f ? 1.0f : t;
    *v = (VoxelVertex){ x, h, z, u, v0 + (v1 - v0) * t, shade + 4.0f };
}

static bool EmitCaveStairs(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, const int16_t *g,
                           const int16_t *s, float u0, float v0, float u1, float v1)
{
    const int n5 = VOXEL_RELIEF_SIDE;
    /* Project QA Change 13 (Brennan, Change 12 ShoalCave_LowTideEntranceRoom_00 #1 "should be one stairs not 2
     * stacked onto another", ShoalCave_LowTideInnerRoom_04, ArtisanCave_B1F_06 #1 "doubles stairs ... should be one
     * staircase"): a flight two cells long (two stair tiles, one above the other) was two flights, each from its own
     * cell's top to its foot and each run on to the same half tile past its cell - the lower one stood under the upper
     * one. The cells of a column of stair tiles are one flight now: from the top cell's top to the bottom cell's foot,
     * each cell laying its share of the steps. WJPC_CAVE_STAIRS_PER_CELL=1: as before. */
    static int sPerCell = -1;
    const VoxelMapInstance *other;
    int top = y, bot = y;
    if (sPerCell < 0)
        sPerCell = getenv("WJPC_CAVE_STAIRS_PER_CELL") != NULL;
    while (!sPerCell && top > inst->originY && CaveStairCell(x, top - 1, &other) && other == inst
           && VoxelRelief_Cell(inst, x, top - 1) != NULL)
        --top;
    while (!sPerCell && bot < inst->originY + inst->height - 1 && CaveStairCell(x, bot + 1, &other) && other == inst
           && VoxelRelief_Cell(inst, x, bot + 1) != NULL)
        ++bot;
    const int16_t *gt = top == y ? g : VoxelRelief_Cell(inst, x, top), *st = top == y ? s : VoxelRelief_Depth(inst, x, top);
    const int16_t *gb = bot == y ? g : VoxelRelief_Cell(inst, x, bot), *sb = bot == y ? s : VoxelRelief_Depth(inst, x, bot);
    float hn = gt[2] / 16.0f, hs = gb[(n5 - 1) * n5 + 2] / 16.0f;
    float zn = top + st[2] / 16.0f, zs = bot + 1.0f + sb[(n5 - 1) * n5 + 2] / 16.0f;
    float rise = hn - hs, run, q0, q1;
    int steps, k0, k1;
    bool lighting = b->lighting;

    if (rise < 2.0f / 16.0f)
        return false;
    run = zs - zn;
    /* steeper than the path: on over the floor at its foot, if there is floor there */
    if (run < rise * 0.5f)
    {
        const int16_t *below = VoxelRelief_Cell(inst, x, bot + 1);
        float fb = below != NULL ? below[2] / 16.0f : 0.0f;

        if (fabsf(fb - hs) < 1.0f / 16.0f)
            run = rise * 0.5f;
    }
    if (run < 1.0f / 16.0f)
        return false;
    zs = zn + run;
    /* Project QA Change 14 (Brennan on Change 13's one flight, at Meteor Falls, Shoal Cave, Victory Road B1F and Artisan
     * Cave: "stairs look horrible now", "stairs need to be not sloped but like the stairs before", "make the stairs more
     * prominent and not so smooth angled"): each cell lays its own whole drawing over its own share of the steps, as
     * before Change 13 - one cell's drawing had been pulled over the whole flight, so its drawn steps no longer lay on
     * the real ones, a few coarse light and dark blocks. The flight stays one; the same number of steps in every cell
     * (four a tile climbed), the risers darker. WJPC_STAIRS_ONE_DRAWING=1: as Change 13. */
    static int sOneDrawing = -1;
    const int cells = bot - top + 1;
    if (sOneDrawing < 0)
        sOneDrawing = getenv("WJPC_STAIRS_ONE_DRAWING") != NULL;
    const float riser = sOneDrawing ? 0.84f : 0.72f;
    if (sOneDrawing)
    {
        steps = (int)lroundf(rise * 4.0f);
        steps = steps < 1 ? 1 : steps;
    }
    else
    {
        steps = (int)lroundf(rise * 4.0f / (float)cells);
        steps = (steps < 1 ? 1 : steps) * cells;
    }
    /* (this cell's share of the flight's steps) */
    k0 = steps * (y - top) / cells;
    k1 = steps * (y - top + 1) / cells;
    q0 = zn - hn;
    q1 = zs - hs;
    if (!sOneDrawing)
    {
        const float a = q0, d = q1 - q0;
        q0 = a + d * (float)k0 / (float)steps;
        q1 = a + d * (float)k1 / (float)steps;
    }
    b->lighting = false;  /* (their own shades: a cave has no sun) */
    for (int k = k0; k < k1; ++k)
    {
        float ht = hn - rise * k / steps, hb = hn - rise * (k + 1) / steps;
        float za = zn + run * k / steps, zb = zn + run * (k + 1) / steps;
        VoxelVertex p[4];

        /* tread */
        StairVertex(&p[0], x, ht, za, u0, q0, q1, v0, v1, 1.0f);
        StairVertex(&p[1], x + 1, ht, za, u1, q0, q1, v0, v1, 1.0f);
        StairVertex(&p[2], x + 1, ht, zb, u1, q0, q1, v0, v1, 1.0f);
        StairVertex(&p[3], x, ht, zb, u0, q0, q1, v0, v1, 1.0f);
        VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
        /* riser */
        StairVertex(&p[0], x, ht, zb, u0, q0, q1, v0, v1, riser);
        StairVertex(&p[1], x + 1, ht, zb, u1, q0, q1, v0, v1, riser);
        StairVertex(&p[2], x + 1, hb, zb, u1, q0, q1, v0, v1, riser);
        StairVertex(&p[3], x, hb, zb, u0, q0, q1, v0, v1, riser);
        VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
        /* the sides: the step's block down to the foot's floor, in the flight's edge columns */
        for (int e = 0; e < 2; ++e)
        {
            float sx = (float)(x + e), su = e == 0 ? u0 + (u1 - u0) / 32.0f : u1 - (u1 - u0) / 32.0f;

            StairVertex(&p[0], sx, ht, za, su, q0, q1, v0, v1, 0.68f);
            StairVertex(&p[1], sx, ht, zb, su, q0, q1, v0, v1, 0.68f);
            StairVertex(&p[2], sx, hs, zb, su, q0, q1, v0, v1, 0.68f);
            StairVertex(&p[3], sx, hs, za, su, q0, q1, v0, v1, 0.68f);
            VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
        }
    }
    /* Project QA Change 13 (Brennan, Change 12 ShoalCave_HighTideInnerRoom_01 "black box and weird stairs", _05 "fix
     * steps"): the flight's foot is one straight line (height hs at zs) across the cell, but the ground south of it
     * meets the stair cell along its own north edge - on the relief's 45-degree key, a line that rises where that
     * ground stands higher (Shoal Cave: 16 px at the flight's west side, 0 at its east). Between the two lines the
     * camera saw through to the black under the map: the black wedge beside the foot. The foot is joined to that
     * edge, in the foot's colour. WJPC_STAIR_FOOT_OPEN=1: as before. */
    static int sFootOpen = -1;
    if (sFootOpen < 0)
        sFootOpen = getenv("WJPC_STAIR_FOOT_OPEN") != NULL;
    if (!sFootOpen && y == bot && k1 == steps)
    {
        const int16_t *gS = VoxelRelief_Cell(inst, x, bot + 1), *sS = gS != NULL ? VoxelRelief_Depth(inst, x, bot + 1) : NULL;
        if (gS != NULL && sS != NULL)
        {
            b->lighting = false;
            for (int k = 0; k < n5 - 1; ++k)
            {
                VoxelVertex p[4];
                const float xa = x + k / (float)(n5 - 1), xb = x + (k + 1) / (float)(n5 - 1);
                const float ua = u0 + (u1 - u0) * k / (n5 - 1), ub = u0 + (u1 - u0) * (k + 1) / (n5 - 1);
                const float ha = gS[k] / 16.0f, hb = gS[k + 1] / 16.0f;
                const float za = bot + 1 + sS[k] / 16.0f, zb = bot + 1 + sS[k + 1] / 16.0f;

                if (fabsf(ha - hs) < 0.5f / 16.0f && fabsf(hb - hs) < 0.5f / 16.0f
                 && fabsf(za - zs) < 0.5f / 16.0f && fabsf(zb - zs) < 0.5f / 16.0f)
                    continue;
                StairVertex(&p[0], xa, hs, zs, ua, q0, q1, v0, v1, 0.84f);
                StairVertex(&p[1], xb, hs, zs, ub, q0, q1, v0, v1, 0.84f);
                StairVertex(&p[2], xb, hb, zb, ub, q0, q1, v0, v1, 0.84f);
                StairVertex(&p[3], xa, ha, za, ua, q0, q1, v0, v1, 0.84f);
                VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
                VoxelBuilder_Quad(b, &p[3], &p[2], &p[1], &p[0]);
            }
            /* ... and the flight's side walls on down past that joint, where the ground beside stands higher
             * (the rock the flight is sunk into): from the flight's top down to the joint, in its edge columns */
            for (int e = 0; e < 2; ++e)
            {
                VoxelVertex p[4];
                const int kk = e == 0 ? 0 : n5 - 1;
                const float sx = (float)(x + e), su = e == 0 ? u0 + (u1 - u0) / 32.0f : u1 - (u1 - u0) / 32.0f;
                const float he = gS[kk] / 16.0f, ze = bot + 1 + sS[kk] / 16.0f;
                const int16_t *gW = VoxelRelief_Cell(inst, x + (e == 0 ? -1 : 1), bot);
                const float hw = gW != NULL ? gW[(n5 - 1) * n5 + (e == 0 ? n5 - 1 : 0)] / 16.0f : 0.0f;

                if (hw <= hs + 0.5f / 16.0f || ze <= zs + 0.5f / 16.0f)
                    continue;
                StairVertex(&p[0], sx, hw, zs, su, q0, q1, v0, v1, 0.68f);
                StairVertex(&p[1], sx, hw > he ? hw : he, ze, su, q0, q1, v0, v1, 0.68f);
                StairVertex(&p[2], sx, he, ze, su, q0, q1, v0, v1, 0.68f);
                StairVertex(&p[3], sx, hs, zs, su, q0, q1, v0, v1, 0.68f);
                VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
                VoxelBuilder_Quad(b, &p[3], &p[2], &p[1], &p[0]);
            }
        }
    }
    b->lighting = lighting;
    return true;
}

/*
 * Brennan 2026-11-24 14:28 ("Trainer hill all inside looks 2D ... All should be 3D"): the Trainer Hill floors' boxes,
 * pillars and counters. Those floors are laid by the game at run time (each challenge its own: setmetatile from
 * trainer_hill.c's data), so no model made from the layout's drawing can stand on them. Here every blocked cell of
 * a Trainer Hill floor (below its back wall's rows) stands as a block of its own drawing, RAISED_BLOCK px tall: its top
 * set back by its height, its front at the cell's south edge, each point showing the drawing's pixel at the same
 * 45-degree screen key (z - y) - from the game's camera the drawing, from any other its depth.
 * WJPC_TRAINER_HILL_FLAT=1: flat, as before.
 */
/* (and, 14:28 too, rooms laid as flat drawings: the Oceanic Museum's cases and benches and its back wall, the event
 * islands' harbor's fences and wall, the Champion's Room's walls and dais). Per layout: its back wall's rows (stood
 * upright at their foot), the first row of blocks, their height, and which metatiles stand (none listed: every
 * blocked cell; listed: only those). */
typedef struct
{
    uint16_t layout;
    uint8_t wallRows, blockFrom;
    float height;
    uint16_t only[10];
} RaisedRoom;

static const RaisedRoom sRaisedRooms[] = {
    { 415, 0, 6, 12.0f / 16.0f, { 0 } },   /* Trainer Hill 1F-4F: the challenge's boxes, pillars, counters */
    { 416, 0, 6, 12.0f / 16.0f, { 0 } },
    { 417, 0, 6, 12.0f / 16.0f, { 0 } },
    { 418, 0, 6, 12.0f / 16.0f, { 0 } },
    { 86, 2, 2, 12.0f / 16.0f, { 0 } },    /* Oceanic Museum 1F, 2F */
    { 87, 2, 2, 12.0f / 16.0f, { 0 } },
    { 405, 3, 4, 10.0f / 16.0f, { 0x21F, 0x3C1, 0x3C5, 0x22A, 0x22B, 0x22E, 0x3C2, 0x3C3 } },  /* the islands' harbor */
    { 115, 0, 0, 20.0f / 16.0f, { 0 } },   /* the Champion's Room: its walls and dais */
};

static const RaisedRoom *RaisedRoomOf(const VoxelMapInstance *inst)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_TRAINER_HILL_FLAT") != NULL || getenv("WJPC_RAISED_ROOMS_FLAT") != NULL;
    if (sOff || inst == NULL)
        return NULL;
    for (unsigned i = 0; i < sizeof(sRaisedRooms) / sizeof(sRaisedRooms[0]); ++i)
        if (sRaisedRooms[i].layout == inst->layoutId)
            return &sRaisedRooms[i];
    return NULL;
}

/* Brennan 2026-11-24 14:55 (Trainer Hill 1F circled: "the back walls need to be 3D not flat", the boxes "cut off or
 * not correct"). Every Trainer Hill floor (415-418) has the same back: the wall each side of the stairs up (rows 0-1),
 * and in the middle the black well with the yellow wall round it (its front rows 3-4) and the arrival pad's alcove
 * (its back, row 3). Per column: the row the wall stands on (its foot) and its height in rows - the drawing's rows
 * above the foot stand upright, those above them lie on its top (WJPC_TRAINER_HILL_WALL_FLAT=1: flat, as N40). */
static const uint8_t sHillWallFoot[16] = { 2, 2, 2, 2, 5, 5, 4, 4, 4, 5, 5, 2, 2, 2, 2, 0 };
static const uint8_t sHillWallRise[16] = { 2, 2, 2, 2, 2, 2, 1, 1, 1, 2, 2, 2, 2, 2, 2, 0 };

static bool HillWallColumn(const VoxelMapInstance *inst, int col, int *foot, int *rise)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_TRAINER_HILL_WALL_FLAT") != NULL;
    if (sOff || inst == NULL || inst->layoutId < 415 || inst->layoutId > 418 || col < 0 || col >= 16
     || sHillWallFoot[col] == 0)
        return false;
    *foot = sHillWallFoot[col];
    *rise = sHillWallRise[col];
    return true;
}

/* Trainer Hill's stone blocks (the hexagonal stack drawn in one cell, every floor's colours: the metatiles whose top
 * layer is tiles 0x213/0x214) and its round pillars (the body cell, tiles 0x2AF/0x2BF; its cap drawn in the cell
 * above) - by metatile, as the game lays them at run time. */
static const uint16_t sHillStones[] = { 0x223, 0x224, 0x22B, 0x22C, 0x233, 0x234, 0x25B, 0x25C, 0x263, 0x264, 0x26B,
    0x26C, 0x283, 0x284, 0x28B, 0x28C, 0x293, 0x294, 0x2A3, 0x2A4, 0x2AB, 0x2AC, 0x2B4, 0x2B6, 0x2C3, 0x2C4, 0x2CB,
    0x2CC, 0x2D3, 0x2D4, 0x2E3, 0x2E4, 0x2EB, 0x2EC, 0x2F3, 0x2F4, 0x309 };
static const uint16_t sHillPillars[] = { 0x237, 0x26F, 0x297, 0x2B7, 0x2D7, 0x2F7 };
static const uint16_t sHillCaps[] = { 0x227, 0x247, 0x24F, 0x25F, 0x287, 0x2A7, 0x2C7, 0x2E7 };

static bool InList(const uint16_t *list, unsigned n, int m)
{
    for (unsigned i = 0; i < n; ++i)
        if (list[i] == m)
            return true;
    return false;
}

/* the plain floor of a stone's or a pillar's colours (the metatile of nothing but the tile its foot stands on) */
static int HillPlainFloor(int m)
{
    if (m >= 0x220 && m < 0x240)
        return 0x23B;
    if (m >= 0x258 && m < 0x270)
        return 0x273;
    if (m >= 0x280 && m < 0x2A0)
        return 0x29B;
    if (m >= 0x2A0 && m < 0x2C0)
        return 0x2BB;
    if (m >= 0x2C0 && m < 0x2E0)
        return 0x2DB;
    if (m >= 0x2E0 && m < 0x300)
        return 0x2FB;
    return -1;
}

static bool MuseumPropCell(const VoxelMapInstance *inst, int x, int y, bool *carpet);
#define MUSEUM_CARPET 7
#define MUSEUM_FLAT 8   /* drawn flat (a box stands over it; not the counter its behaviour would stand) */
/* Brennan 2026-11-24 18:19 (Trainer Hill: the blue bars circled, "the walls should be 3D"): the challenge's low blue
 * rails (their tiles 0x2C1/0x2D1 a run across, 0x2D0 a run down, 0x2C2 a corner, on every floor colour) lay flat.
 * Each quarter of a cell they are drawn in stands as a rail 3 px tall - its top the drawing's light and mid blue,
 * its front the dark rows under them (the drawing's 5 + 3 rows), keyed to the drawing. Per metatile: each quarter's
 * kind | hflip << 4 | vflip << 5. WJPC_TRAINER_HILL_RAILS_FLAT=1: flat. */
typedef struct
{
    uint16_t metatile;
    uint8_t q[4];   /* top-left, top-right, bottom-left, bottom-right */
} HillRail;

static const HillRail sHillRails[] = {
    { 0x220, { 0x00, 0x03, 0x00, 0x03 } },
    { 0x221, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x222, { 0x13, 0x00, 0x13, 0x00 } },
    { 0x228, { 0x00, 0x03, 0x00, 0x02 } },
    { 0x229, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x22A, { 0x13, 0x00, 0x12, 0x00 } },
    { 0x230, { 0x00, 0x00, 0x01, 0x02 } },
    { 0x232, { 0x00, 0x00, 0x12, 0x01 } },
    { 0x258, { 0x00, 0x03, 0x00, 0x03 } },
    { 0x259, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x25A, { 0x13, 0x00, 0x13, 0x00 } },
    { 0x260, { 0x00, 0x03, 0x00, 0x02 } },
    { 0x261, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x262, { 0x13, 0x00, 0x12, 0x00 } },
    { 0x268, { 0x00, 0x00, 0x01, 0x02 } },
    { 0x26A, { 0x00, 0x00, 0x12, 0x01 } },
    { 0x280, { 0x00, 0x03, 0x00, 0x03 } },
    { 0x281, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x282, { 0x13, 0x00, 0x13, 0x00 } },
    { 0x288, { 0x00, 0x03, 0x00, 0x02 } },
    { 0x289, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x28A, { 0x13, 0x00, 0x12, 0x00 } },
    { 0x290, { 0x00, 0x00, 0x01, 0x02 } },
    { 0x292, { 0x00, 0x00, 0x12, 0x01 } },
    { 0x2A0, { 0x00, 0x03, 0x00, 0x03 } },
    { 0x2A1, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x2A2, { 0x13, 0x00, 0x13, 0x00 } },
    { 0x2A8, { 0x00, 0x03, 0x00, 0x02 } },
    { 0x2A9, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x2AA, { 0x13, 0x00, 0x12, 0x00 } },
    { 0x2B0, { 0x00, 0x00, 0x01, 0x02 } },
    { 0x2B2, { 0x00, 0x00, 0x12, 0x01 } },
    { 0x2C0, { 0x00, 0x03, 0x00, 0x03 } },
    { 0x2C1, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x2C2, { 0x13, 0x00, 0x13, 0x00 } },
    { 0x2C8, { 0x00, 0x03, 0x00, 0x02 } },
    { 0x2C9, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x2CA, { 0x13, 0x00, 0x12, 0x00 } },
    { 0x2D0, { 0x00, 0x00, 0x01, 0x02 } },
    { 0x2D2, { 0x00, 0x00, 0x12, 0x01 } },
    { 0x2E0, { 0x00, 0x03, 0x00, 0x03 } },
    { 0x2E1, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x2E2, { 0x13, 0x00, 0x13, 0x00 } },
    { 0x2E8, { 0x00, 0x03, 0x00, 0x02 } },
    { 0x2E9, { 0x00, 0x00, 0x01, 0x01 } },
    { 0x2EA, { 0x13, 0x00, 0x12, 0x00 } },
    { 0x2F0, { 0x00, 0x00, 0x01, 0x02 } },
    { 0x2F2, { 0x00, 0x00, 0x12, 0x01 } },
};

static const HillRail *HillRailOf(int m)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_TRAINER_HILL_RAILS_FLAT") != NULL;
    if (sOff)
        return NULL;
    for (unsigned i = 0; i < sizeof(sHillRails) / sizeof(sHillRails[0]); ++i)
        if (sHillRails[i].metatile == m)
            return &sHillRails[i];
    return NULL;
}

#define HILL_RAIL 9

#define HILL_STONE 4
#define HILL_PILLAR 5
#define HILL_CAP 6
#define HILL_WALL 3

/* 1: a block, 2: a cell of the standing back wall, 3: a cell of a Trainer Hill floor's back wall (HillWallColumn),
 * 4: a Trainer Hill stone, 5: a pillar, 6: a pillar's cap's cell (floor: the pillar stands in front of it), 0: as
 * drawn */
static int RaisedBlockCell(const VoxelMapInstance *inst, int x, int y, float *height)
{
    const RaisedRoom *r = RaisedRoomOf(inst);
    int m, foot, rise;

    if (r == NULL)
        return 0;
    /* Project QA Change 14 (Brennan 2026-12-27, the Oceanic Museum: "desk looks to raised in some spots", the round
     * cases "not wider on the bottom", "backs of display is stil on the ground"): a square with a model of its own
     * (buildings.bin) is that model's - these rooms got models after this pass was made, and both stood there, one in
     * the other. WJPC_RAISED_ROOMS_TWICE=1: as before. */
    {
        static int sTwice = -1;

        if (sTwice < 0)
            sTwice = getenv("WJPC_RAISED_ROOMS_TWICE") != NULL;
        if (!sTwice && VoxelBuildings_CellAt(inst, x, y, NULL, NULL))
            return 0;
    }
    {
        bool carpet;

        if (MuseumPropCell(inst, x, y, &carpet))
            return carpet ? MUSEUM_CARPET : MUSEUM_FLAT;
    }
    if (HillWallColumn(inst, x - inst->originX, &foot, &rise) && y - inst->originY < foot)
    {
        *height = (float)rise;
        return HILL_WALL;
    }
    if (r->layout >= 415 && r->layout <= 418 && y - inst->originY >= r->blockFrom - 1)
    {
        static int sOff = -1;

        if (sOff < 0)
            sOff = getenv("WJPC_TRAINER_HILL_BLOCKS") != NULL;
        m = VoxelWorld_GetMetatileId(x, y);
        if (!sOff && InList(sHillCaps, sizeof(sHillCaps) / sizeof(sHillCaps[0]), m))
            return HILL_CAP;
        if (HillRailOf(m) != NULL)
            return HILL_RAIL;
        /* a floor cell north of a stone carries its top's tip, drawn there: the plain floor (the stone stands) */
        if (!sOff && VoxelWorld_GetCollision(x, y) == 0 && y + 1 < inst->originY + inst->height
         && VoxelWorld_GetCollision(x, y + 1) != 0
         && InList(sHillStones, sizeof(sHillStones) / sizeof(sHillStones[0]), VoxelWorld_GetMetatileId(x, y + 1))
         && HillPlainFloor(m) >= 0 && HillPlainFloor(m) != m)
            return HILL_CAP;
        if (!sOff && VoxelWorld_GetCollision(x, y) != 0 && y - inst->originY >= r->blockFrom)
        {
            if (InList(sHillStones, sizeof(sHillStones) / sizeof(sHillStones[0]), m))
                return HILL_STONE;
            if (InList(sHillPillars, sizeof(sHillPillars) / sizeof(sHillPillars[0]), m))
                return HILL_PILLAR;
        }
    }
    if (y - inst->originY < r->wallRows)
    {
        *height = (float)r->wallRows;
        return 2;
    }
    if (y - inst->originY < r->blockFrom || VoxelWorld_GetCollision(x, y) == 0)
        return 0;
    m = VoxelWorld_GetMetatileId(x, y);
    if (m == 0x001 || m == 0x170)
        return 0;   /* the void, the sea */
    if (r->only[0] != 0)
    {
        bool in = false;

        for (unsigned k = 0; k < 10 && r->only[k] != 0; ++k)
            in = in || r->only[k] == m;
        if (!in)
            return 0;
    }
    else if (r->layout >= 415 && r->layout <= 418
          && (x <= inst->originX || x >= inst->originX + inst->width - 1 || y >= inst->originY + inst->height - 1))
        return 0;
    *height = r->height;
    return 1;
}

/* Brennan 2026-11-24 14:55 (the Oceanic Museum 2F circled: the door arch, the pillar, the cases on the wall "flat on
 * the back wall", the computers "cut off"). Each a box read off the drawing - from the game's camera each point shows
 * the drawing's pixel at its 45-degree screen key (q = z - h), so a box whose front and top are where the drawing's
 * front and top are: the case on the wall 8 px deep and 16 tall (its glass top, then its front and its base), the
 * pillar the wall's height and 2 cells deep (its white top, its lilac front), each computer's desk 7 px tall with its
 * top back to the monitor, and the monitor on it. The arch: a doorway cut through the standing wall, its stairs
 * 8 px behind it, the frame's posts and lintel standing 3 px out. Layout pixels (x) and cells (z, h).
 * WJPC_MUSEUM_FLAT=1: as N40. */
typedef struct
{
    int16_t x0, x1;        /* layout pixels */
    float za, zb, h0, h1;  /* cells from the map's north edge; up */
    float zKey;            /* the front's drawing as if it stood here (0: at zb) */
    uint8_t faces;         /* 1 front, 2 top, 4 west, 8 east */
} KeyedBox;

static const KeyedBox sMuseum2F[] = {
    { 93, 115, 1.5f, 1.5f, 0.0f, 27.0f / 16.0f, 2.0f, 1 },                 /* the stairs behind the arch */
    { 93, 115, 1.5f, 2.0f, 0.0f, 0.0f, 2.0f, 2 },                          /* (their foot) */
    { 88, 93, 1.5f, 2.1875f, 0.0f, 27.0f / 16.0f, 2.0f, 1 | 4 | 8 },        /* its posts */
    { 115, 120, 1.5f, 2.1875f, 0.0f, 27.0f / 16.0f, 2.0f, 1 | 4 | 8 },
    { 88, 120, 1.5f, 2.1875f, 27.0f / 16.0f, 2.0f, 2.0f, 1 | 2 | 4 | 8 },   /* its lintel */
    { 128, 160, 2.0f, 2.5f, 0.0f, 1.0f, 0.0f, 1 | 2 | 4 | 8 },              /* the cases on the wall */
    { 240, 272, 2.0f, 2.5f, 0.0f, 1.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 288, 320, 2.0f, 2.5f, 0.0f, 1.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 160, 176, 2.0f, 4.0f, 0.0f, 2.0f, 0.0f, 1 | 2 | 4 | 8 },              /* the pillar */
    { 192, 216, 4.1875f, 5.0f, 0.0f, 7.0f / 16.0f, 0.0f, 1 | 2 | 4 | 8 },   /* the computers: desk, monitor */
    { 195, 207, 4.5f, 4.6875f, 7.0f / 16.0f, 1.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 240, 264, 4.1875f, 5.0f, 0.0f, 7.0f / 16.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 243, 255, 4.5f, 4.6875f, 7.0f / 16.0f, 1.0f, 0.0f, 1 | 2 | 4 | 8 },
    /* Brennan 2026-11-24 17:14 ("the tables with displays are not full tables, the display case on the wall is still
     * 2D"): each display table one box - its cream top back to the drawing's, its gold front 7 px - not a 12 px block
     * per cell; the ship models on them low boxes; the tall glass case on the wall standing 6 px out */
    { 32, 96, 3.3125f, 5.0f, 0.0f, 7.0f / 16.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 32, 96, 6.3125f, 8.0f, 0.0f, 7.0f / 16.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 49, 78, 6.8125f, 7.3125f, 7.0f / 16.0f, 13.0f / 16.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 208, 240, 7.25f, 7.9375f, 0.0f, 9.0f / 16.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 214, 238, 7.4375f, 7.8125f, 9.0f / 16.0f, 14.0f / 16.0f, 0.0f, 1 | 2 | 4 | 8 },
    { 192, 224, 2.0f, 2.375f, 0.0f, 2.0f, 2.0f, 1 | 2 | 4 | 8 },
};

static bool Museum2F(const VoxelMapInstance *inst)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_MUSEUM_FLAT") != NULL || getenv("WJPC_RAISED_ROOMS_FLAT") != NULL;
    return !sOff && inst != NULL && inst->layoutId == 87;
}

/* Doorways cut through a standing back wall (their stairs or doors set back behind them - sRoomProps): the Museum
 * 2F's arch; Brennan 2026-11-24 17:14 (Trainer Hill: "the background wall entrance and exit still look 2D"), the
 * Trainer Hill floors' door and stairs up. Layout pixels across, up to hh cells. */
typedef struct
{
    uint16_t lo, hi;      /* layouts */
    int16_t x0, x1;
    float hh;
} WallHole;

static const WallHole sWallHoles[] = {
    { 87, 87, 93, 115, 27.0f / 16.0f },
    { 415, 418, 31, 49, 19.0f / 16.0f },
    { 415, 418, 191, 209, 19.0f / 16.0f },
};

static bool HillWallColumn(const VoxelMapInstance *inst, int col, int *foot, int *rise);

static bool WallHoleOn(const VoxelMapInstance *inst, const WallHole *h)
{
    int f, r;

    if (inst == NULL || inst->layoutId < h->lo || inst->layoutId > h->hi)
        return false;
    if (h->lo == 87)
        return Museum2F(inst);
    return HillWallColumn(inst, h->x0 / 16 + 1, &f, &r);
}

/* the hole through cell column x (world): world x0..x1, up to hh */
static bool WallHoleAt(const VoxelMapInstance *inst, int x, float *x0, float *x1, float *hh)
{
    for (unsigned i = 0; i < sizeof(sWallHoles) / sizeof(sWallHoles[0]); ++i)
    {
        const WallHole *h = &sWallHoles[i];
        float a = inst->originX + h->x0 / 16.0f, e = inst->originX + h->x1 / 16.0f;

        if (WallHoleOn(inst, h) && x + 1 > a && x < e)
        {
            *x0 = a;
            *x1 = e;
            *hh = h->hh;
            return true;
        }
    }
    return false;
}

/* a standing wall's cell quad (x..x+1, bot..top at z foot), less the hole through it: false if none cuts it */
static bool EmitHoledWallQuad(VoxelBuilder *b, const VoxelMapInstance *inst, int x, float top, float bot, float foot,
                              float u0, float v0, float u1, float v1, float shade)
{
    float hx0, hx1, hh;

    if (!WallHoleAt(inst, x, &hx0, &hx1, &hh) || bot >= hh)
        return false;
    {
        float cx0 = hx0 > x ? hx0 : (float)x, cx1 = hx1 < x + 1 ? hx1 : (float)(x + 1);
        float pieces[3][4] = { { (float)x, cx0, bot, top }, { cx1, (float)(x + 1), bot, top },
                               { cx0, cx1, hh > bot ? hh : bot, top } };

        for (int k = 0; k < 3; ++k)
        {
            float a0 = pieces[k][0], a1 = pieces[k][1], h0 = pieces[k][2], h1 = pieces[k][3];
            float ua = u0 + (u1 - u0) * (a0 - x), ub = u0 + (u1 - u0) * (a1 - x);
            float va = v0 + (v1 - v0) * (top - h1), vb = v0 + (v1 - v0) * (top - h0);

            if (a1 - a0 < 0.001f || h1 - h0 < 0.001f)
                continue;
            VoxelBuilder_Quad(b, &(VoxelVertex){ a0, h1, foot, ua, va, shade },
                              &(VoxelVertex){ a1, h1, foot, ub, va, shade },
                              &(VoxelVertex){ a1, h0, foot, ub, vb, shade },
                              &(VoxelVertex){ a0, h0, foot, ua, vb, shade });
        }
    }
    return true;
}

/* the computers' cells: the plain carpet (each is drawn by its desk and monitor) */
static bool MuseumPropCell(const VoxelMapInstance *inst, int x, int y, bool *carpet)
{
    int c = x - inst->originX, r = y - inst->originY;

    if (!Museum2F(inst))
        return false;
    /* (the plain carpet under each: its drawing laid flat showed beside the box from the camera's side) */
    *carpet = ((r == 3 || r == 4) && (c == 12 || c == 13 || c == 15 || c == 16))
           || (c >= 2 && c <= 5 && (r == 3 || r == 4 || r == 6 || r == 7))   /* the tables', the round cases' */
           || ((c == 13 || c == 14) && (r == 6 || r == 7)) || (c == 18 && (r == 3 || r == 4 || r == 6 || r == 7));
    return *carpet || (c == 10 && (r == 2 || r == 3));     /* (the pillar's: inside it) */
}

/* a rectangle of a face cut where it crosses the drawing's cells: `pt(s, t)` its point, `key(s, t)` its pixel column
 * and screen row; s splits at sCuts, t at tCuts (both sorted, ends included) */
typedef struct
{
    float x0, x1, z0, z1, h0, h1;   /* world */
    int kind;                       /* 0 front (s: x, t: h), 1 top (s: x, t: z), 2 side (s: z, t: h) */
    float pxEdge, zKey, hTop;
} KeyedFace;

static void KeyedFacePoint(const KeyedFace *f, const VoxelMapInstance *inst, float s, float t, VoxelVertex *v,
                           float *px, float *q)
{
    if (f->kind == 0)
    {
        *v = (VoxelVertex){ s, t, f->z0, 0, 0, 0 };
        *px = (s - inst->originX) * 16.0f;
        *q = f->zKey - inst->originY - t;
    }
    else if (f->kind == 1)
    {
        *v = (VoxelVertex){ s, f->hTop, t, 0, 0, 0 };
        *px = (s - inst->originX) * 16.0f;
        *q = t - inst->originY - f->hTop;
    }
    else
    {
        *v = (VoxelVertex){ f->x0, t, s, 0, 0, 0 };
        *px = f->pxEdge;
        *q = f->zKey - inst->originY - t;   /* (the front's edge at the same height, stretched back) */
    }
}

static int CutsBetween(float a, float e, float off, float *out, int max)
{
    int n = 0;

    out[n++] = a;
    for (float k = floorf(a - off) + 1.0f; k + off < e - 0.0005f && n < max - 1; k += 1.0f)
        if (k + off > a + 0.0005f)
            out[n++] = k + off;
    out[n++] = e;
    return n;
}

/* test aid (Project QA Change 11): WJPC_SKIP_EMIT=Name[,Name...] leaves those emitters' faces out, to find which one
 * draws a face in a picture */
static bool DebugSkipEmit(const char *name)
{
    static const char *sList = (const char *)1;
    if (sList == (const char *)1)
        sList = getenv("WJPC_SKIP_EMIT");
    return sList != NULL && strstr(sList, name) != NULL;
}

static void EmitKeyedFace(VoxelBuilder *b, const VoxelMapInstance *inst, const KeyedFace *f, float s0, float s1,
                          float t0, float t1, float sOff, float tOff, bool flip, float shade)
{
    if (DebugSkipEmit("EmitKeyedFace"))
        return;
    float sc[24], tc[24];
    int ns = CutsBetween(s0, s1, sOff, sc, 24), nt = CutsBetween(t0, t1, tOff, tc, 24);

    for (int i = 0; i + 1 < ns; ++i)
        for (int j = 0; j + 1 < nt; ++j)
        {
            float sm = (sc[i] + sc[i + 1]) * 0.5f, tm = (tc[j] + tc[j + 1]) * 0.5f, pxm, qm;
            VoxelVertex p[4], dummy;
            float ss[4] = { sc[i], sc[i + 1], sc[i + 1], sc[i] }, tt[4] = { tc[j + 1], tc[j + 1], tc[j], tc[j] };
            int cx, cy;
            float u0, v0, u1, v1;

            /* the cell this piece reads (its middle's) */
            KeyedFacePoint(f, inst, sm, tm, &dummy, &pxm, &qm);
            cx = (int)floorf(pxm / 16.0f);
            cy = (int)floorf(qm < 0.0f ? 0.0f : qm);
            if (cx < 0) cx = 0;
            if (cx >= inst->width) cx = inst->width - 1;
            if (cy >= inst->height) cy = inst->height - 1;
            if (!MetatileUV(b, FlagPoleArt(inst, VoxelWorld_GetMetatileId(inst->originX + cx, inst->originY + cy)), &u0, &v0, &u1, &v1))
                continue;
            for (int k = 0; k < 4; ++k)
            {
                float px, q, fx, fy;

                KeyedFacePoint(f, inst, ss[k], tt[k], &p[k], &px, &q);
                fx = px / 16.0f - cx;
                fy = q - cy;
                fx = fx < 0.0f ? 0.0f : fx > 1.0f ? 1.0f : fx;
                fy = fy < 0.0f ? 0.0f : fy > 1.0f ? 1.0f : fy;
                p[k].u = u0 + (u1 - u0) * fx;
                p[k].v = v0 + (v1 - v0) * fy;
                p[k].shade = shade + 4.0f;
            }
            if (flip)
                VoxelBuilder_Quad(b, &p[1], &p[0], &p[3], &p[2]);
            else
                VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
        }
}

static void EmitKeyedBox(VoxelBuilder *b, const VoxelMapInstance *inst, const KeyedBox *k)
{
    float ox = (float)inst->originX, oy = (float)inst->originY;
    float x0 = ox + k->x0 / 16.0f, x1 = ox + k->x1 / 16.0f, za = oy + k->za, zb = oy + k->zb;
    float zKey = oy + (k->zKey > 0.0f ? k->zKey : k->zb);
    bool lighting = b->lighting;

    b->lighting = false;
    if (k->faces & 1)
    {
        /* front: s = x (cut at cells), t = h (cut where q = zKey - h crosses a row: h = zKey - oy - n) */
        KeyedFace f = { x0, x1, zb, zb, k->h0, k->h1, 0, 0, zKey, 0 };
        float tOff = zKey - oy - floorf(zKey - oy);

        EmitKeyedFace(b, inst, &f, x0, x1, k->h0, k->h1, ox - floorf(ox), tOff, false, 1.0f);
    }
    if ((k->faces & 2) && k->zb > k->za)
    {
        /* top: s = x, t = z (cut where q = z - oy - h crosses a row) */
        KeyedFace f = { x0, x1, za, zb, k->h1, k->h1, 1, 0, zKey, k->h1 };
        float tOff = oy + k->h1 - floorf(oy + k->h1);

        EmitKeyedFace(b, inst, &f, x0, x1, za, zb, ox - floorf(ox), tOff, true, 1.0f);
    }
    for (int e = 0; e < 2; ++e)
    {
        float tOff = zKey - oy - floorf(zKey - oy);

        if (!(k->faces & (e == 0 ? 4 : 8)) || k->zb <= k->za)
            continue;
        {
            /* a side: s = z, t = h; the front's edge column stretched back */
            KeyedFace f = { e == 0 ? x0 : x1, e == 0 ? x0 : x1, za, zb, k->h0, k->h1, 2,
                            e == 0 ? k->x0 + 0.5f : k->x1 - 0.5f, zKey, 0 };

            EmitKeyedFace(b, inst, &f, za, zb, k->h0, k->h1, 0.0f, tOff, e == 1, e == 0 ? 0.86f : 0.78f);
        }
    }
    b->lighting = lighting;
}

/*
 * A model laid on the map's own drawing (any shape): its points in the drawing's pixels - x across, z the row its
 * foot is drawn on, h up - each showing the drawing's pixel at its 45-degree screen key (row z - h); stood on the
 * ground at its foot (lift `lift`, the relief's shift `shift`: a point drawn on row r stands lifted and shifted, its
 * key still r). Each triangle is cut where it crosses the drawing's cells, each piece from its own cell.
 */
typedef struct
{
    const VoxelMapInstance *inst;
    float lift, shift;   /* tiles */
    bool lighting;
    bool flatKey;        /* the drawing's row by depth alone (z), not its screen key (z - h): an upright part (a
                          * trunk) showing the pixels drawn at its foot all the way up */
} KeyedSpace;

/* (the texture read at `tx`'s keys, the geometry at `p`'s: a face wearing another place's drawing) */
static void EmitKeyedTriTex(VoxelBuilder *b, const KeyedSpace *k, const float tx[3][3], const float p[3][3], float shade)
{
    /* p: x, h, z (drawing pixels); screen: sx = x / 16, sq = (z - h) / 16 (cells) */
    float sx[3], sq[3], minx = 1e9f, maxx = -1e9f, minq = 1e9f, maxq = -1e9f;
    float area;

    for (int i = 0; i < 3; ++i)
    {
        sx[i] = tx[i][0] / 16.0f;
        sq[i] = (tx[i][2] - (k->flatKey ? 0.0f : tx[i][1])) / 16.0f;
        minx = fminf(minx, sx[i]); maxx = fmaxf(maxx, sx[i]);
        minq = fminf(minq, sq[i]); maxq = fmaxf(maxq, sq[i]);
    }
    area = (sx[1] - sx[0]) * (sq[2] - sq[0]) - (sx[2] - sx[0]) * (sq[1] - sq[0]);
    for (int cy = (int)floorf(minq); cy <= (int)floorf(maxq - 1e-5f); ++cy)
        for (int cx = (int)floorf(minx); cx <= (int)floorf(maxx - 1e-5f); ++cx)
        {
            /* the triangle's part in this cell: (sx, sq) and its 3D point, clipped against the cell's 4 sides */
            float poly[2][12][5];
            int n = 3, cur = 0;
            float u0, v0, u1, v1;
            int mx = cx < 0 ? 0 : cx >= k->inst->width ? k->inst->width - 1 : cx;
            int my = cy < 0 ? 0 : cy >= k->inst->height ? k->inst->height - 1 : cy;

            if (fabsf(area) < 1e-6f)
            {
                /* edge-on to the camera: one cell, its middle's */
                if (cx != (int)floorf((sx[0] + sx[1] + sx[2]) / 3.0f) || cy != (int)floorf((sq[0] + sq[1] + sq[2]) / 3.0f))
                    continue;
                for (int i = 0; i < 3; ++i)
                {
                    poly[0][i][0] = fminf(fmaxf(sx[i], (float)cx), cx + 1.0f);
                    poly[0][i][1] = fminf(fmaxf(sq[i], (float)cy), cy + 1.0f);
                    poly[0][i][2] = p[i][0]; poly[0][i][3] = p[i][1]; poly[0][i][4] = p[i][2];
                }
            }
            else
            {
                for (int i = 0; i < 3; ++i)
                {
                    poly[0][i][0] = sx[i]; poly[0][i][1] = sq[i];
                    poly[0][i][2] = p[i][0]; poly[0][i][3] = p[i][1]; poly[0][i][4] = p[i][2];
                }
                for (int side = 0; side < 4 && n > 0; ++side)
                {
                    int axis = side < 2 ? 0 : 1, m = 0;
                    float lim = side == 0 ? (float)cx : side == 1 ? cx + 1.0f : side == 2 ? (float)cy : cy + 1.0f;
                    bool keepAbove = side == 0 || side == 2;

                    for (int i = 0; i < n && m < 11; ++i)
                    {
                        const float *a = poly[cur][i], *e = poly[cur][(i + 1) % n];
                        bool ina = keepAbove ? a[axis] >= lim : a[axis] <= lim;
                        bool ine = keepAbove ? e[axis] >= lim : e[axis] <= lim;

                        if (ina)
                        {
                            for (int c = 0; c < 5; ++c) poly[1 - cur][m][c] = a[c];
                            ++m;
                        }
                        if (ina != ine && m < 11)
                        {
                            float t = (lim - a[axis]) / (e[axis] - a[axis]);

                            for (int c = 0; c < 5; ++c) poly[1 - cur][m][c] = a[c] + (e[c] - a[c]) * t;
                            poly[1 - cur][m][axis] = lim;
                            ++m;
                        }
                    }
                    n = m;
                    cur = 1 - cur;
                }
                if (n < 3)
                    continue;
            }
            if (!MetatileUV(b, FlagPoleArt(k->inst, VoxelWorld_GetMetatileId(k->inst->originX + mx, k->inst->originY + my)), &u0, &v0, &u1, &v1))
                continue;
            for (int i = 1; i + 1 < n; ++i)
            {
                VoxelVertex t[3];
                int idx[3] = { 0, i, i + 1 };

                for (int j = 0; j < 3; ++j)
                {
                    const float *q = poly[cur][idx[j]];
                    float fx = fminf(fmaxf(q[0] - cx, 0.0f), 1.0f), fy = fminf(fmaxf(q[1] - cy, 0.0f), 1.0f);

                    t[j] = (VoxelVertex){ k->inst->originX + q[2] / 16.0f, k->lift + q[3] / 16.0f,
                                          k->inst->originY + q[4] / 16.0f + k->shift,
                                          u0 + (u1 - u0) * fx, v0 + (v1 - v0) * fy, shade + 4.0f };
                }
                VoxelBuilder_Tri(b, &t[0], &t[1], &t[2]);
            }
        }
}
static void EmitKeyedTri(VoxelBuilder *b, const KeyedSpace *k, const float p[3][3], float shade)
{
    EmitKeyedTriTex(b, k, p, p, shade);
}

/* an upright ellipsoid (centre x, h, z; radii rx, ry up, rz) - or with ry < 0, an upright cylinder from h to h - ry -
 * laid on the drawing; lit from above: the top in full light, the underside and the back darker */
static void EmitKeyedRound(VoxelBuilder *b, const KeyedSpace *k, float cx, float ch, float cz, float rx, float ry,
                           float rz, int lon, int lat, bool cylinder, float h1)
{
    for (int i = 0; i < lon; ++i)
    {
        float a0 = 6.2831853f * i / lon, a1 = 6.2831853f * (i + 1) / lon;

        if (cylinder)
        {
            float p0[3] = { cx + rx * cosf(a0), ch, cz + rz * sinf(a0) }, p1[3] = { cx + rx * cosf(a1), ch, cz + rz * sinf(a1) };
            float am = (a0 + a1) * 0.5f, sh = 0.78f + 0.18f * fmaxf(0.0f, sinf(am));
            float A[3][3] = { { p1[0], h1, p1[2] }, { p0[0], h1, p0[2] }, { p0[0], ch, p0[2] } };
            float B[3][3] = { { p1[0], h1, p1[2] }, { p0[0], ch, p0[2] }, { p1[0], ch, p1[2] } };

            EmitKeyedTri(b, k, (const float (*)[3])A, sh);
            EmitKeyedTri(b, k, (const float (*)[3])B, sh);
            {
                /* its top */
                float C[3][3] = { { cx, h1, cz }, { p0[0], h1, p0[2] }, { p1[0], h1, p1[2] } };

                EmitKeyedTri(b, k, (const float (*)[3])C, 1.0f);
            }
            continue;
        }
        for (int j = 0; j < lat; ++j)
        {
            float b0 = 3.14159265f * j / lat - 1.5707963f, b1 = 3.14159265f * (j + 1) / lat - 1.5707963f;
            /* (b: from the top (-pi/2) down) */
            float P[4][3];
            float bm = (b0 + b1) * 0.5f, am = (a0 + a1) * 0.5f;
            float up = -sinf(bm), front = cosf(bm) * sinf(am);
            float sh = 0.66f + 0.24f * fmaxf(0.0f, up) + 0.12f * fmaxf(0.0f, front);
            float bb[4] = { b0, b0, b1, b1 }, aa[4] = { a1, a0, a0, a1 };

            for (int q = 0; q < 4; ++q)
            {
                P[q][0] = cx + rx * cosf(bb[q]) * cosf(aa[q]);
                P[q][1] = ch - ry * sinf(bb[q]);
                P[q][2] = cz + rz * cosf(bb[q]) * sinf(aa[q]);
            }
            {
                float A[3][3] = { { P[0][0], P[0][1], P[0][2] }, { P[1][0], P[1][1], P[1][2] }, { P[2][0], P[2][1], P[2][2] } };
                float B[3][3] = { { P[0][0], P[0][1], P[0][2] }, { P[2][0], P[2][1], P[2][2] }, { P[3][0], P[3][1], P[3][2] } };

                if (j > 0)
                    EmitKeyedTri(b, k, (const float (*)[3])A, sh);
                if (j < lat - 1)
                    EmitKeyedTri(b, k, (const float (*)[3])B, sh);
            }
        }
    }
}

/* Brennan 2026-11-24 17:14 ("Birth island needs 3D trees and the one at the front needs to be brought up as its
 * below the ground"): its three trees (Dewford's big tree, drawn over 4 x 3 cells: a crown 46 px across over a short
 * trunk in its round shadow) were drawn on the ground - the peak's on the rock's slope, out of sight. Each now stands:
 * a crown 46 x 26 x 25 px (its round drawing from the game's camera) on a trunk 9 px across, at its shadow's middle.
 * Drawing pixels of the trunk's foot. WJPC_BIRTH_TREES_FLAT=1: drawn on the ground, as before. */
static const int16_t sBirthTrees[3][2] = { { 144, 264 }, { 352, 264 }, { 248, 88 } };

static void EmitBirthTrees(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_BIRTH_TREES_FLAT") != NULL;
    if (sOff || inst == NULL || inst->layoutId != 404)
        return;
    for (int i = 0; i < 3; ++i)
    {
        float tx = sBirthTrees[i][0], tz = sBirthTrees[i][1];
        float wx = inst->originX + tx / 16.0f, wz = inst->originY + tz / 16.0f;
        KeyedSpace k = { inst, 0, 0, false, false };
        bool lighting = b->lighting;

        if (inst->originX + (int)(tx / 16) != x || inst->originY + (int)(tz / 16) != y)
            continue;
        k.lift = VoxelRelief_LiftAt(wx, wz);
        k.shift = VoxelRelief_ShiftAt(wx, wz);
        b->lighting = false;
        /* the trunk, then the crown: its middle over the trunk, its drawing's rows 224-259 (key 241.5 = z - h).
         * Brennan 18:25 ("show trunk on tree raise up a little more"): the crown 7 px higher on a trunk 20 px tall,
         * the trunk showing its drawn foot's brown all the way up (flatKey); the crown, raised, keyed 7 px further
         * south so the game's camera still sees its drawing where it was drawn */
        {
            KeyedSpace trunk = k;

            trunk.flatKey = true;
            EmitKeyedRound(b, &trunk, tx, 0.0f, tz - 4.0f, 4.0f, -1.0f, 2.5f, 12, 0, true, 20.0f);
        }
        EmitKeyedRound(b, &k, tx, tz - 2.0f - (tz - 22.5f) + 7.0f, tz - 2.0f + 7.0f, 23.0f, 12.5f, 13.0f, 20, 10,
                       false, 0.0f);
        b->lighting = lighting;
    }
}

/*
 * Brennan 2026-11-24 21:12, Victory Road B2F: "the ladders are not straight theyre curved". Its four ladders were
 * models made from their drawing (N64, cave_ladder) laid over the cliff face and the floor in front - bent where the
 * one met the other. Each is now a ladder of its own: two straight rails and five rungs, its foot on the floor 6 px
 * out from the face, its top 2 px over the ledge, leaning on the face (the drawing's rails at columns 3-5 and 10-12;
 * the rails in the drawing's rail colour, the rungs in its rungs'). Its models are not drawn (voxel_building.c
 * VoxelBuildings_SkipModel). WJPC_VR_LADDERS_OLD=1: the models, as N64.
 */
/*
 * (and Victory Road 1F/B1F's: 2026-11-24 22:09 "continue"; then every cave's - Brennan 2026-11-26 18:48 "they all look
 * good continue on the rest": the ladders still bent in Shoal Cave (stairs room, lower room, the icy one in the ice
 * room), Artisan Cave B1F and Cave of Origin - every map on the Cave tile set. A ladder is two cells, its top on the
 * cliff face (0x20F; icy 0x377; Cave of Origin's 0x340) and its foot on the floor below (0x216, 0x217; 0x37F; 0x341),
 * all drawn alike, their colours at the same places. WJPC_CAVE_LADDERS_VR_ONLY=1: Victory Road's only, as N66)
 */
extern const struct Tileset gTileset_Cave;
static bool CaveLaddersOn(const VoxelMapInstance *inst)
{
    static int sOld = -1, sVrOnly = -1;

    if (sOld < 0)
        sOld = getenv("WJPC_VR_LADDERS_OLD") != NULL;
    if (sVrOnly < 0)
        sVrOnly = getenv("WJPC_CAVE_LADDERS_VR_ONLY") != NULL;
    if (sOld || inst == NULL)
        return false;
    if (sVrOnly)
        return inst->layoutId == 163 || inst->layoutId == 285 || inst->layoutId == 286;
    return inst->secondaryTileset == (const void *)&gTileset_Cave;
}

static bool CaveLadderTop(int m)
{
    return m == 0x20F || m == 0x377 || m == 0x340;
}

bool VoxelMesh_CaveLadderCell(const VoxelMapInstance *inst, int x, int y)
{
    int m;

    if (!CaveLaddersOn(inst))
        return false;   /* (first: every map's models ask, voxel_building.c SkipModel) */
    m = VoxelWorld_GetMetatileId(x, y);
    return CaveLadderTop(m) || m == 0x216 || m == 0x217 || m == 0x37F || m == 0x341;
}

/* (Victory Road B1F, 2026-11-24: between the 3D ladder's rungs the cells' own drawing showed - the flat ladder painted
 * on the face, a diagonal stroke behind the rungs. A ladder's cells are drawn as the cell beside them in their row
 * (the face's rock, the floor), the west one, else the east. WJPC_VR_LADDER_ART=1: as drawn) */
/* Brennan 2026-12-01 18:11 (Safari Zone Northwest, the grey boxes marked: "these should be 3D"): the Safari Zone's
 * Pokeblock feeders (Lilycove's 310 - blocked, MB_POKEBLOCK_FEEDER - its legs drawn on the cell south of it, 318/319)
 * lay painted on the ground. Each stands as a box on two legs read off the drawing, every point the drawing's pixel at
 * its screen key (as the museum's boxes, KeyedBox): its top rows 0-10, its front rows 11-17, its legs rows 18-22 at
 * columns 1-4 and 11-14, standing on the 2D drawing's foot (row 23 of the pair). Both cells are laid with the ground
 * round the feeder (the commonest of the foot cell's west, east and south neighbours). WJPC_FEEDER_FLAT=1: as before. */
static bool FeederOff(void)
{
    static int sOff = -1;
    if (sOff < 0)
        sOff = getenv("WJPC_FEEDER_FLAT") != NULL;
    return sOff != 0;
}

static bool FeederTop(const VoxelMapInstance *inst, int x, int y)
{
    extern const struct Tileset gTileset_Lilycove;
    return !FeederOff() && inst != NULL && !inst->indoor && inst->secondaryTileset == (const void *)&gTileset_Lilycove
        && VoxelWorld_GetInstanceAt(x, y) == inst && VoxelWorld_GetMetatileId(x, y) == 0x310;
}

static int FeederGround(const VoxelMapInstance *inst, int x, int y, int art)
{
    int fy, best = -1, bestN = 0, cand[3];

    if (FeederTop(inst, x, y))
        fy = y + 1;
    else if (FeederTop(inst, x, y - 1))
        fy = y;
    else
        return art;
    if (fy >= inst->originY + inst->height)
        return art;
    cand[0] = VoxelWorld_GetInstanceAt(x - 1, fy) == inst ? VoxelWorld_GetMetatileId(x - 1, fy) : -1;
    cand[1] = VoxelWorld_GetInstanceAt(x + 1, fy) == inst ? VoxelWorld_GetMetatileId(x + 1, fy) : -1;
    cand[2] = VoxelWorld_GetInstanceAt(x, fy + 1) == inst ? VoxelWorld_GetMetatileId(x, fy + 1) : -1;
    /* (Brennan 2026-12-03, Safari Zone Southeast: "Weird water texture under box." - a feeder by the water, its foot
     * cell's west and south neighbours the shore, east the grass, one each: the first, the shore's water, was laid
     * under it. A neighbour that is water is no candidate while one that isn't is there. WJPC_FEEDER_WATER_GROUND=1:
     * as before) */
    if (getenv("WJPC_FEEDER_WATER_GROUND") == NULL)
    {
        const int cx[3] = { x - 1, x + 1, x }, cy[3] = { fy, fy, fy + 1 };
        bool dry = false;
        for (int i = 0; i < 3; ++i)
            dry = dry || (cand[i] >= 0 && VoxelMesh_Classify(cx[i], cy[i]) != VOXEL_SHAPE_WATER);
        for (int i = 0; dry && i < 3; ++i)
            if (cand[i] >= 0 && VoxelMesh_Classify(cx[i], cy[i]) == VOXEL_SHAPE_WATER)
                cand[i] = -1;
    }
    for (int i = 0; i < 3; ++i)
    {
        int n = 0;
        if (cand[i] < 0 || cand[i] == 0x310 || cand[i] == 0x318 || cand[i] == 0x319)
            continue;
        for (int j = 0; j < 3; ++j)
            n += cand[j] == cand[i];
        if (n > bestN)
            best = cand[i], bestN = n;
    }
    return best >= 0 ? best : art;
}

static void EmitFeeder(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    float foot, lift, shift;
    KeyedBox box;

    if (!FeederTop(inst, x, y))
        return;
    foot = (float)(y - inst->originY) + 23.0f / 16.0f;
    lift = b->lift, shift = b->shift;
    b->lift = VoxelRelief_CellLift(inst, x, y);
    b->shift = VoxelRelief_CellShift(inst, x, y);
    /* the body: front rows 11-17 (h 5..12 px over the foot), top rows 0-10 */
    box.x0 = (int16_t)((x - inst->originX) * 16);
    box.x1 = (int16_t)(box.x0 + 16);
    box.h0 = 5.0f / 16.0f;
    box.h1 = 12.0f / 16.0f;
    box.zb = foot;
    box.za = (float)(y - inst->originY) + box.h1;
    box.zKey = 0.0f;
    box.faces = 1 | 2 | 4 | 8;
    EmitKeyedBox(b, inst, &box);
    /* the legs: columns 1-4 and 11-14, rows 18-22, 4 px deep */
    for (int leg = 0; leg < 2; ++leg)
    {
        box.x0 = (int16_t)((x - inst->originX) * 16 + (leg == 0 ? 1 : 11));
        box.x1 = (int16_t)(box.x0 + 4);
        box.h0 = 0.0f;
        box.h1 = 5.0f / 16.0f;
        box.zb = foot;
        box.za = foot - 4.0f / 16.0f;
        box.zKey = 0.0f;
        box.faces = 1 | 4 | 8;
        EmitKeyedBox(b, inst, &box);
    }
    b->lift = lift, b->shift = shift;
}

static int LadderGround(const VoxelMapInstance *inst, int x, int y, int art)
{
    static int sDrawn = -1;

    if (sDrawn < 0)
        sDrawn = getenv("WJPC_VR_LADDER_ART") != NULL;
    if (sDrawn || !VoxelMesh_CaveLadderCell(inst, x, y))
        return art;
    if (!VoxelMesh_CaveLadderCell(inst, x - 1, y) && VoxelWorld_GetInstanceAt(x - 1, y) == inst)
        return VoxelWorld_GetMetatileId(x - 1, y);
    if (!VoxelMesh_CaveLadderCell(inst, x + 1, y) && VoxelWorld_GetInstanceAt(x + 1, y) == inst)
        return VoxelWorld_GetMetatileId(x + 1, y);
    return art;
}

/* both windings: seen from either side */
static void LadderQuad(VoxelBuilder *b, VoxelVertex *p)
{
    VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
    VoxelBuilder_Quad(b, &p[3], &p[2], &p[1], &p[0]);
}

/* a bar from (x0..x1) wide, `d` deep (south), along the line from (h0, z0) to (h1, z1); u, v its colour's texel */
static void LadderBar(VoxelBuilder *b, float x0, float x1, float h0, float z0, float h1, float z1, float d,
                      float u, float v, float ue, float ve, float shade)
{
    VoxelVertex q[4];
    const float sd = shade * 0.85f, st = shade * 0.92f;

    /* front (south) */
    q[0] = (VoxelVertex){ x0, h1, z1 + d, u, v, shade + 4.0f };
    q[1] = (VoxelVertex){ x1, h1, z1 + d, u, v, shade + 4.0f };
    q[2] = (VoxelVertex){ x1, h0, z0 + d, u, v, shade + 4.0f };
    q[3] = (VoxelVertex){ x0, h0, z0 + d, u, v, shade + 4.0f };
    LadderQuad(b, q);
    /* back */
    q[0].z = z1; q[1].z = z1; q[2].z = z0; q[3].z = z0;
    for (int i = 0; i < 4; ++i) q[i].shade = sd + 4.0f;
    LadderQuad(b, q);
    /* west, east */
    for (int e = 0; e < 2; ++e)
    {
        float xx = e == 0 ? x0 : x1;
        q[0] = (VoxelVertex){ xx, h1, z1, ue, ve, sd + 4.0f };
        q[1] = (VoxelVertex){ xx, h1, z1 + d, ue, ve, sd + 4.0f };
        q[2] = (VoxelVertex){ xx, h0, z0 + d, ue, ve, sd + 4.0f };
        q[3] = (VoxelVertex){ xx, h0, z0, ue, ve, sd + 4.0f };
        LadderQuad(b, q);
    }
    /* top, bottom */
    for (int e = 0; e < 2; ++e)
    {
        float hh = e == 0 ? h1 : h0, zz = e == 0 ? z1 : z0, uu = e == 0 ? u : ue, vv = e == 0 ? v : ve;
        q[0] = (VoxelVertex){ x0, hh, zz, uu, vv, st + 4.0f };
        q[1] = (VoxelVertex){ x1, hh, zz, uu, vv, st + 4.0f };
        q[2] = (VoxelVertex){ x1, hh, zz + d, uu, vv, st + 4.0f };
        q[3] = (VoxelVertex){ x0, hh, zz + d, uu, vv, st + 4.0f };
        LadderQuad(b, q);
    }
}

static void EmitCaveLadder(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    const int16_t *face, *top, *floor, *faceDepth;
    float u0, v0, u1, v1, hf, ht, zFace, zFoot, zTop, hTop;
    bool lighting = b->lighting;
    int m = VoxelWorld_GetMetatileId(x, y);

    if (!CaveLaddersOn(inst) || !CaveLadderTop(m) || !MetatileUV(b, m, &u0, &v0, &u1, &v1))
        return;
    /* (a cell with no relief stands at the floor, 0: its model is not drawn either way - the ladder must be) */
    face = VoxelRelief_Cell(inst, x, y);
    faceDepth = VoxelRelief_Depth(inst, x, y);
    top = VoxelRelief_Cell(inst, x, y - 1);
    floor = VoxelRelief_Cell(inst, x, y + 1);
    ht = (top != NULL ? top[12] : face != NULL ? face[2] : 0) / 16.0f;
    hf = (floor != NULL ? floor[12] : face != NULL ? face[22] : 0) / 16.0f;
    if (ht - hf < 0.5f)
        ht = hf + 1.0f;   /* (no ledge above it in the relief: a ladder a tile tall, as drawn) */
    /* the face: where the cell's south edge stands (its foot), straight up from there */
    zFace = (float)y + 1.0f + (faceDepth != NULL ? faceDepth[22] : face != NULL ? face[22] : 0) / 16.0f;
    zFoot = zFace + 6.0f / 16.0f;
    zTop = zFace + 2.0f / 16.0f;
    hTop = ht + 2.0f / 16.0f;
    b->lighting = false;
    {
        /* the drawing's rail (205,172,123) at (4, 8), its rungs' (255,230,156) at (7, 8) - the icy and Cave of Origin
         * ladders' theirs at the same places */
        float ur = u0 + (u1 - u0) * 4.5f / 16.0f, vr = v0 + (v1 - v0) * 8.5f / 16.0f;
        float ug = u0 + (u1 - u0) * 7.5f / 16.0f, vg = v0 + (v1 - v0) * 8.5f / 16.0f;
        /* (its sides and undersides the drawing's outline (82,41,49) at (3, 8): the rails and rungs edged as drawn) */
        float ue = u0 + (u1 - u0) * 3.5f / 16.0f, ve = v0 + (v1 - v0) * 8.5f / 16.0f;
        const float d = 1.5f / 16.0f;
        static const float rails[2][2] = { { 3.5f, 5.0f }, { 10.5f, 12.0f } };

        for (int r = 0; r < 2; ++r)
            LadderBar(b, x + rails[r][0] / 16.0f, x + rails[r][1] / 16.0f, hf, zFoot, hTop, zTop, d, ur, vr, ue, ve, 1.0f);
        for (int k = 1; k <= 5; ++k)
        {
            float t = (k - 0.25f) / 5.5f, hh = hf + (hTop - hf) * t, zz = zFoot + (zTop - zFoot) * t;
            float t1 = t + 1.0f / 16.0f / (hTop - hf), hh1 = hf + (hTop - hf) * t1, zz1 = zFoot + (zTop - zFoot) * t1;

            LadderBar(b, x + rails[0][1] / 16.0f, x + rails[1][0] / 16.0f, hh, zz + 0.2f / 16.0f, hh1,
                      zz1 + 0.2f / 16.0f, 1.0f / 16.0f, ug, vg, ue, ve, 1.0f);
        }
    }
    b->lighting = lighting;
}

/* each doorway's way in, set back 8 px: the drawing inside it on its back, its floor, its jambs (the wall's edge) */
static const KeyedBox sHillDoorways[] = {
    { 31, 49, 1.5f, 1.5f, 0.0f, 19.0f / 16.0f, 2.0f, 1 },
    { 31, 49, 1.5f, 2.0f, 0.0f, 0.0f, 2.0f, 2 },
    { 29, 31, 1.5f, 2.0f, 0.0f, 19.0f / 16.0f, 2.0f, 8 },
    { 49, 51, 1.5f, 2.0f, 0.0f, 19.0f / 16.0f, 2.0f, 4 },
    { 191, 209, 1.5f, 1.5f, 0.0f, 19.0f / 16.0f, 2.0f, 1 },
    { 191, 209, 1.5f, 2.0f, 0.0f, 0.0f, 2.0f, 2 },
    { 189, 191, 1.5f, 2.0f, 0.0f, 19.0f / 16.0f, 2.0f, 8 },
    { 209, 211, 1.5f, 2.0f, 0.0f, 19.0f / 16.0f, 2.0f, 4 },
};

/*
 * Project QA E5 (Brennan 2026-12-11, Project QA - Change 1 question 1 "A": "Stand the sunset up behind the pyramid, as
 * a sky"). The Battle Pyramid top (layout 378) draws its sunset - the orange sky, its bands and the red sun - into the
 * map's own tiles, round the pyramid's peak; in 3D those cells lay flat like ground behind it, black above. Each sky
 * cell now stands upright on one plane just behind the peak (z = 7, the north edge of the peak's row), its rows rising
 * as the drawing's rise (the drawing seen at 45 degrees, as every lifted point is: a cell's row r at height 7 - r),
 * so from the game's camera the sun sits where the drawing has it and the sky stands as a backdrop. The plane goes on
 * past the map's sides and above its top row with the edge cells' colours, so no black shows round it (below the map's
 * bottom row, black as the 2D game's border there).
 * WJPC_PYRAMID_SKY_FLAT=1: flat, as before.
 */
#define PYRAMID_TOP_LAYOUT 378
#define PYRAMID_SKY_FOOT 7          /* the plane's z: the north edge of the peak's row 7, so whoever stands on the peak is in front of it */
#define PYRAMID_SKY_UP 14           /* rows of the top band carried on above row 0 */
#define PYRAMID_SKY_SIDE 24         /* columns carried on past each side */

static bool PyramidSkyMetatile(int m)
{
    /* the plain sky's bands (rows 0-15) and the sun's cells round the peak (rows 3-7, but not the peak's own
     * three: 0x299-0x29B, walked on) */
    static const uint16_t sSky[] = { 0x27D, 0x285, 0x23B, 0x243, 0x24B, 0x253, 0x25B };

    if (InList(sSky, sizeof(sSky) / sizeof(sSky[0]), m))
        return true;
    if ((m >= 0x278 && m <= 0x27C) || (m >= 0x280 && m <= 0x284) || (m >= 0x288 && m <= 0x28C)
     || (m >= 0x290 && m <= 0x294) || m == 0x298 || m == 0x29C)
        return true;
    return false;
}

/* (Brennan 2026-12-11, Project QA - Change 2 question 3 "B": smooth out the small steps in the horizon stripes) the
 * pyramid's edge cells: the sky on their bottom layer, the stone tip only on the top layer's lower half (tiles
 * 0x310-0x313) - their upper half is sky alone, drawn on the block's top it sat a little off the standing sky */
static bool PyramidEdgeMetatile(int m)
{
    static const uint16_t sEdge[] = { 0x238, 0x239, 0x23A, 0x246, 0x24C, 0x24D, 0x24E, 0x254, 0x255, 0x256,
                                      0x25C, 0x25D, 0x25E };

    return InList(sEdge, sizeof(sEdge) / sizeof(sEdge[0]), m);
}

static bool PyramidSkyOn(const VoxelMapInstance *inst)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_PYRAMID_SKY_FLAT") != NULL;
    return !sOff && inst != NULL && inst->layoutId == PYRAMID_TOP_LAYOUT;
}

static void PyramidSkyQuad(VoxelBuilder *b, float x0, float x1, float top, float bot, float z,
                           float u0, float v0, float u1, float v1)
{
    /* (shade 1 + 4: the shader lights it as level ground - vFlat - so it keeps the colours the sky had lying flat,
     * the same as the sky drawn into the pyramid's edge cells; lit by its facing it came out lighter than they) */
    VoxelBuilder_Quad(b, &(VoxelVertex){ x0, top, z, u0, v0, 5.0f },
                      &(VoxelVertex){ x1, top, z, u1, v0, 5.0f },
                      &(VoxelVertex){ x1, bot, z, u1, v1, 5.0f },
                      &(VoxelVertex){ x0, bot, z, u0, v1, 5.0f });
}

/* true when (x, y) is a sky cell of the pyramid top: it is drawn standing (and nothing else is drawn there) */
static bool EmitPyramidSky(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    int lx = x - inst->originX, ly = y - inst->originY, m;
    float z = (float)(inst->originY + PYRAMID_SKY_FOOT), u0, v0, u1, v1;
    bool lighting;

    if (!PyramidSkyOn(inst))
        return false;
    m = VoxelWorld_GetMetatileId(x, y);
    /* an edge cell: its block (as the ground pass stands it, EmitTile) only under the stone, its lower half - the
     * standing sky shows over its upper half. WJPC_PYRAMID_EDGE_WHOLE=1: the whole block, as before. */
    if (PyramidEdgeMetatile(m) && getenv("WJPC_PYRAMID_EDGE_WHOLE") == NULL && MetatileUV(b, m, &u0, &v0, &u1, &v1))
    {
        VoxelVisualShape shape = VoxelMesh_Classify(x, y);
        float h = ShapeHeight(shape), vm = v0 + (v1 - v0) * 0.5f, wx = (float)x, z0 = (float)y + 0.5f, z1 = (float)y + 1.0f;

        VoxelBuilder_Quad(b, &(VoxelVertex){ wx, h, z0, u0, vm, SHADE_TOP },
                          &(VoxelVertex){ wx + 1.0f, h, z0, u1, vm, SHADE_TOP },
                          &(VoxelVertex){ wx + 1.0f, h, z1, u1, v1, SHADE_TOP },
                          &(VoxelVertex){ wx, h, z1, u0, v1, SHADE_TOP });
        if (h > 0.0f)
        {
            VoxelVisualShape south = VoxelMesh_Classify(x, y + 1), west = VoxelMesh_Classify(x - 1, y),
                             east = VoxelMesh_Classify(x + 1, y);

            VoxelBuilder_Quad(b, &(VoxelVertex){ wx + 1.0f, 0.0f, z0, u0, v1, SHADE_NORTH },
                              &(VoxelVertex){ wx, 0.0f, z0, u1, v1, SHADE_NORTH },
                              &(VoxelVertex){ wx, h, z0, u1, vm, SHADE_NORTH },
                              &(VoxelVertex){ wx + 1.0f, h, z0, u0, vm, SHADE_NORTH });
            if (south != VOXEL_SHAPE_VOID && south != shape)
                VoxelMesh_South(b, wx, (float)y, 0.0f, h, 0.0f, u0, v0, u1, v1);
            if (west != VOXEL_SHAPE_VOID && west != shape)
                VoxelBuilder_Quad(b, &(VoxelVertex){ wx, 0.0f, z0, u0, v1, SHADE_WEST },
                                  &(VoxelVertex){ wx, 0.0f, z1, u1, v1, SHADE_WEST },
                                  &(VoxelVertex){ wx, h, z1, u1, vm, SHADE_WEST },
                                  &(VoxelVertex){ wx, h, z0, u0, vm, SHADE_WEST });
            if (east != VOXEL_SHAPE_VOID && east != shape)
                VoxelBuilder_Quad(b, &(VoxelVertex){ wx + 1.0f, 0.0f, z1, u0, v1, SHADE_EAST },
                                  &(VoxelVertex){ wx + 1.0f, 0.0f, z0, u1, v1, SHADE_EAST },
                                  &(VoxelVertex){ wx + 1.0f, h, z0, u1, vm, SHADE_EAST },
                                  &(VoxelVertex){ wx + 1.0f, h, z1, u0, vm, SHADE_EAST });
        }
        /* and its sky (its bottom layer: the band of its row) stands with the rest - the plane had a hole there */
        {
            int band = m <= 0x23A ? 0x23B : m == 0x246 ? 0x243 : m <= 0x24E ? 0x24B : m <= 0x256 ? 0x253 : 0x25B;
            float su0, sv0, su1, sv1, top = (float)(PYRAMID_SKY_FOOT - (y - inst->originY));
            bool lit = b->lighting;

            if (MetatileUV(b, band, &su0, &sv0, &su1, &sv1))
            {
                b->lighting = false;
                PyramidSkyQuad(b, wx, wx + 1.0f, top, top - 1.0f, (float)(inst->originY + PYRAMID_SKY_FOOT),
                               su0, sv0, su1, sv1);
                b->lighting = lit;
            }
        }
        return true;
    }
    if (!PyramidSkyMetatile(m) || !MetatileUV(b, m, &u0, &v0, &u1, &v1))
        return false;
    lighting = b->lighting;
    b->lighting = false;
    {
        float top = (float)(PYRAMID_SKY_FOOT - ly), bot = top - 1.0f;

        PyramidSkyQuad(b, (float)x, (float)x + 1, top, bot, z, u0, v0, u1, v1);
        /* the sides: an edge column's cell carried on outwards (each row of the sky is one colour across) */
        if (lx == 0)
            for (int k = 1; k <= PYRAMID_SKY_SIDE; ++k)
                PyramidSkyQuad(b, (float)(x - k), (float)(x - k + 1), top, bot, z, u0, v0, u1, v1);
        if (lx == inst->width - 1)
            for (int k = 1; k <= PYRAMID_SKY_SIDE; ++k)
                PyramidSkyQuad(b, (float)(x + k), (float)(x + k + 1), top, bot, z, u0, v0, u1, v1);
        /* (Brennan 2026-12-11, Change 2: "move some of the background here" - beside the pyramid's lower blocks,
         * past the map's side, black showed under the lowest band) past the sides the lowest band goes on down to the
         * map's bottom row (no further: below the map the 2D game's border is black too) */
        /* (Change 3, red box "black line here": under the pyramid's bottom row, between it and the map's end, a line
         * of black showed - every column's lowest band goes on down as far, behind the pyramid too.
         * WJPC_PYRAMID_SKY_MIDDLE_SHORT=1: the sides only, as before) */
        if (!PyramidSkyMetatile(VoxelWorld_GetMetatileId(x, y + 1)))
        {
            static int sShort = -1;
            if (sShort < 0)
                sShort = getenv("WJPC_PYRAMID_SKY_MIDDLE_SHORT") != NULL;
            for (int r = 1; ly + r < inst->height - 1; ++r)
            {
                float eu0, ev0, eu1, ev1;   /* (the band the map's side ends with, as the sides go on down: no sun under the sun) */

                int sideM = 0;
                for (int sy = inst->height - 1; sy >= 0 && sideM == 0; --sy)
                    if (PyramidSkyMetatile(VoxelWorld_GetMetatileId(inst->originX, inst->originY + sy)))
                        sideM = VoxelWorld_GetMetatileId(inst->originX, inst->originY + sy);
                if (!sShort && sideM != 0 && MetatileUV(b, sideM, &eu0, &ev0, &eu1, &ev1))
                    PyramidSkyQuad(b, (float)x, (float)x + 1.0f, bot - (float)(r - 1), bot - (float)r, z, eu0, ev0, eu1, ev1);
                for (int k = 1; k <= PYRAMID_SKY_SIDE && (lx == 0 || lx == inst->width - 1); ++k)
                {
                    float xs = lx == 0 ? (float)(x - k) : (float)(x + k);

                    PyramidSkyQuad(b, xs, xs + 1.0f, bot - (float)(r - 1), bot - (float)r, z, u0, v0, u1, v1);
                }
            }
        }
        /* above the top row: its band carried on upwards, across the sides too */
        if (ly == 0)
        {
            int from = lx == 0 ? -PYRAMID_SKY_SIDE : 0, to = lx == inst->width - 1 ? PYRAMID_SKY_SIDE : 0;

            for (int r = 1; r <= PYRAMID_SKY_UP; ++r)
                for (int k = from; k <= to; ++k)
                    PyramidSkyQuad(b, (float)(x + k), (float)(x + k + 1), top + (float)r, top + (float)r - 1.0f, z,
                                   u0, v0, u1, v1);
        }
    }
    b->lighting = lighting;
    return true;
}

/*
 * Project QA E4 (Brennan 2026-12-11, Project QA - Change 1 question 3 "A": "The mountain carried on past the edge, as
 * high as it is, with the same full trees, ending at the sea"). Route 115 (layout 31): past its east edge, south of
 * Route 114, its border is the sea - the mountain at the edge (rows 40-50) ended in a wall down to the water. Each of
 * those rows now goes on east, as high as the edge's east side stands: a cell as the edge cell, its heights those of
 * the edge cell's east side all across (the plateau at 96 px, its faces down to 80 and 64 and the long face to the
 * forest floor - each a face as the map draws them, one level a row), drawn with the map's own plateau, cliff-top and
 * face tiles; out as far as the sea goes (Route 114's woods further east are left as they are), at most
 * R115_EAST_REACH cells, then the cells' east side stands down to the sea. The forest's rows (51-79) go on as edge
 * fills (tools/voxel3ds/route115_east_relief.py: the map's own trees, in line). WJPC_R115_EAST_OLD=1: as before.
 */
#define R115_LAYOUT 31
#define R115_EAST_REACH 40       /* (Change 2 question 1 "B": on across the bay, to the woods - it stops at land) */
#define R115_EAST_FIRST 40
#define R115_EAST_LAST 50

static bool BorderWaterLevel(int x, int y, float *level, float *shift);

/* a belt cell under the carried-on mountain (its rows past the east edge, as far as it can reach): no ledge tree is
 * scattered there (VoxelMesh_LedgeTree) - the fill's ground under its face is the forest's floor only */
static bool R115EastCovers(int x, int y)
{
    static int sOld = -1;

    if (sOld < 0)
        sOld = getenv("WJPC_R115_EAST_OLD") != NULL;
    if (sOld)
        return false;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int lx, ly;

        if (m == NULL || m->layout == NULL || m->layoutId != R115_LAYOUT)
            continue;
        lx = x - m->originX - m->width;
        ly = y - m->originY;
        return lx >= 0 && lx < R115_EAST_REACH && ly >= R115_EAST_FIRST && ly <= R115_EAST_LAST;
    }
    return false;
}

/* (Brennan 2026-12-11, Project QA - Change 2) past Route 115's east edge, by Route 114's south side: rows 30-56 east
 * of the edge, where his red boxes said "remove these trees" (the lone trees scattered on the mountain's ledges,
 * VoxelMesh_LedgeTree) - and the forest carried on there (rows 51-79, its fills: route115_east_relief.py), whose floor
 * is the ground, not the trees' leaves ("the ground floor should be showing not leaves", "trees need to be the same":
 * the map's own woods show their ground between the trees) */
static bool R115EastArea(int x, int y, int ly0, int ly1)
{
    static int sOld = -1;

    if (sOld < 0)
        sOld = getenv("WJPC_R115_EAST_OLD") != NULL;
    if (sOld)
        return false;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);

        if (m == NULL || m->layout == NULL || m->layoutId != R115_LAYOUT)
            continue;
        return x >= m->originX + m->width && y - m->originY >= ly0 && y - m->originY <= ly1;
    }
    return false;
}

/* Project QA (Change 3 question 1 "B"): the forest past Route 115's east edge, rows 45-79, is one flat floor at the
 * map's forest level (0) - the yellow woods there stood on a ramp of the belt, up and down beside the fills' flat
 * forest (raised blocks of trees, a slope under them). A vertex of that floor. WJPC_R115_EAST_RAMP=1: as before. */
static bool R115EastMountainAt(int x, int y);
/* (Change 14, "trees still cut off", "trees need fixed": the map's forest level is Route 115's own ground, wherever the world
 * stands it - reached from Route 114 or Meteor Falls the map stands up to three levels over the world's zero, and the forest
 * past its edge stayed down there, its crowns behind the last whole row like cut-off trees) */
static bool R115EastFlatPoint(int vx, int vy, float *level)
{
    static int sOld = -1;

    if (sOld < 0)
        sOld = getenv("WJPC_R115_EAST_RAMP") != NULL || getenv("WJPC_R115_YELLOW_WOODS") != NULL;
    if (sOld)
        return false;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);

        if (m == NULL || m->layout == NULL || m->layoutId != R115_LAYOUT)
            continue;
        /* (row 80 is Route 116's edge: the floor meets the map there at the map's own height - forced to 0, a step
         * showed its ground in a light line along the forest's foot: Change 5, "some left over ground") */
        if (!(vx > m->originX + m->width && vy - m->originY >= 45 && vy - m->originY <= 79))
            return false;
        /* (not inside the mountain: its own sea and face stand there; at its foot, the forest's floor - Change 4,
         * "fix this corner": by its east end the ground sloped up from the sea in a slanted plate) */
        {
            int under = 0;
            for (int k = 0; k < 4; ++k)
                under += R115EastMountainAt(vx - 1 + (k & 1), vy - 1 + (k >> 1));
            *level = VoxelRelief_Base(m);
            return under < 4;
        }
    }
    return false;
}

/* the belt's trees by Route 114's south side, past Route 115's east edge (rows 36-44: the top row of the woods there,
 * on the mountain's shelf - Brennan's red boxes, "remove these trees"): none (voxel_tree.c VoxelTree_EmitBorder) */
/* how far the carried-on mountain's row `ly` reaches past the edge cell (ex, its world column): out over the sea; the
 * last two rows one further (the corner showed the sky); and (Change 5, red box by its east end: "this needs to be
 * mountain texture" - the forest's floor and a pocket of sea showed in the steps between its rows) all its rows as far as its foot
 * row, one straight east side. WJPC_R115_CORNER_STEPS=1: its rows stepped, as before. */
static int R115EastReach(int ex, int y, int ly)
{
    float wl, ws;
    int reach = 0, wy = ly == R115_EAST_LAST ? y - 1 : y;

    while (reach < R115_EAST_REACH && VoxelWorld_GetInstanceAt(ex + reach + 1, wy) == NULL
        && BorderWaterLevel(ex + reach + 1, wy, &wl, &ws))
        ++reach;
    if (reach > 0 && ly >= R115_EAST_LAST - 1 && getenv("WJPC_R115_CORNER_OPEN") == NULL)
        ++reach;
    if (ly >= R115_EAST_FIRST && ly < R115_EAST_LAST - 1 && getenv("WJPC_R115_CORNER_STEPS") == NULL)
    {
        int foot = R115EastReach(ex, y + (R115_EAST_LAST - 1 - ly), R115_EAST_LAST - 1);
        if (foot > reach)
            reach = foot;
    }
    return reach;
}

/* (x, y) under the carried-on mountain as EmitR115East reaches it (its rows 40-50, out over the sea) */
static bool R115EastMountainAt(int x, int y)
{
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int ly, ex, wy, reach = 0;
        float wl, ws;

        if (m == NULL || m->layout == NULL || m->layoutId != R115_LAYOUT)
            continue;
        ly = y - m->originY;
        ex = m->originX + m->width - 1;
        if (ly < R115_EAST_FIRST || ly > R115_EAST_LAST || x <= ex)
            return false;
        (void)wy, (void)wl, (void)ws;
        reach = R115EastReach(ex, y, ly);
        return x <= ex + reach;
    }
    return false;
}

/* (Change 5, red box by the mountain's east end: "this needs to be mountain texture") the ground right by the
 * mountain's east side, where no tree stands (the trees there leant over it), drawn with the mountain's own body tile
 * (264), so it reads as the mountain's foot. WJPC_R115_FOOT_GROUND=1: the ground, as before. */
static bool R115EastNearMountain(int x, int y)
{
    if (getenv("WJPC_R115_FOOT_GROUND") != NULL || !R115EastArea(x, y, 36, 50) || R115EastMountainAt(x, y))
        return false;
    for (int dy = 0; dy <= 4; ++dy)
        for (int dx = -2; dx <= 0; ++dx)
            if (R115EastMountainAt(x + dx, y + dy))
                return true;
    return false;
}

bool VoxelMesh_R115EastMountain(int x, int y)
{
    return R115EastMountainAt(x, y);
}

bool VoxelMesh_R115EastBare(int x, int y)
{
    int m;

    /* (Change 3: the forest carried on over the yellow woods - a tree by the mountain's east end, under it or behind
     * its lower rows, stood half inside its face: none there, the whole tree) */
    if (R115EastArea(x, y, 45, 50) && getenv("WJPC_R115_YELLOW_WOODS") == NULL)
    {
        int ox = x - ((x & 1) == 0), oy = y - ((y & 1) == 0);   /* (its tree's top-left: odd x, odd y) */

        /* (Change 5, red box: "check this back spot seems to be either tree or leaves under the mountain?" - a tree
         * right beside its east side leant its crown over the mountain: none there either) */
        for (int dy = 0; dy <= 4; ++dy)
            for (int dx = -1; dx <= 1; ++dx)
                if (R115EastMountainAt(ox + dx, oy + dy))
                    return true;
    }
    if (!R115EastArea(x, y, 36, 44))
        return false;
    m = VoxelWorld_BorderMetatile(x, y);   /* (its yellow trees only: Route 114's own woods further east stay) */
    return m == 0x26B || m == 0x26C || m == 0x273 || m == 0x274;
}

/* the level that forest stands on in the world: Route 115's own ground (R115EastFlatPoint) */
float VoxelMesh_R115EastLevel(void)
{
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);

        if (m != NULL && m->layout != NULL && m->layoutId == R115_LAYOUT)
            return VoxelRelief_Base(m);
    }
    return 0.0f;
}

/* the wood past Route 115's east edge, rows 51-79 (the bay's forest and the belt's woods beside it) */
bool VoxelMesh_R115EastWood(int x, int y)
{
    return R115EastArea(x, y, 45, 79);
}

/* Project QA Change 14 (the Battle Frontier's exchange corner, 398): the 2D room has its two front corners cut off, black; between the 3D
 * side walls, which run on to the front, they were holes in the floor. The floor goes on there, in its own pattern. -1: no such square. */
static int RoomCornerFloor(const VoxelMapInstance *inst, int x, int y)
{
    static const struct { uint16_t layout; uint8_t x, y; uint16_t tile; } kFloor[] = {
        { 398, 0, 9, 0x3CC }, { 398, 0, 10, 0x3CD }, { 398, 1, 10, 0x3B8 }, { 398, 13, 10, 0x3B8 }, { 398, 14, 9, 0x3B8 }, { 398, 14, 10, 0x3B9 },
    };

    for (unsigned i = 0; inst != NULL && i < sizeof(kFloor) / sizeof(kFloor[0]); ++i)
        if (inst->layoutId == kFloor[i].layout && x - inst->originX == kFloor[i].x && y - inst->originY == kFloor[i].y)
            return getenv("WJPC_NO_ART_SWAP") != NULL ? -1 : (int)kFloor[i].tile;
    return -1;
}

static int R115EastMetatile(int ly, int wx)
{
    switch (ly)
    {
    case 40: case 41: return 0x241;                 /* the plateau */
    case 42: case 44: case 46: return 0x23C;        /* a level row over a face: the cliff's top */
    case 50: return (wx & 1) ? 0x2D6 : 0x2D7;       /* the face's foot (2D7 on even columns, as the map) */
    default: return 0x264;                          /* a face */
    }
}

static void EmitR115East(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sOld = -1;
    int ly = y - inst->originY, reach = 0, m;
    const int16_t *g, *s;
    int16_t g2[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], s2[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    float u0, v0, u1, v1, wl, ws, fu0, fv0, fu1, fv1;
    bool lighting;

    if (sOld < 0)
        sOld = getenv("WJPC_R115_EAST_OLD") != NULL;
    if (sOld || inst->layoutId != R115_LAYOUT || x != inst->originX + inst->width - 1
     || ly < R115_EAST_FIRST || ly > R115_EAST_LAST)
        return;
    g = VoxelRelief_Cell(inst, x, y);
    s = VoxelRelief_Depth(inst, x, y);
    if (g == NULL || s == NULL)
        return;
    for (int c = 0; c < VOXEL_RELIEF_SIDE; ++c)
        for (int a = 0; a < VOXEL_RELIEF_SIDE; ++a)
        {
            g2[c * VOXEL_RELIEF_SIDE + a] = g[c * VOXEL_RELIEF_SIDE + VOXEL_RELIEF_SIDE - 1];
            s2[c * VOXEL_RELIEF_SIDE + a] = s[c * VOXEL_RELIEF_SIDE + VOXEL_RELIEF_SIDE - 1];
        }
    /* out over the sea only (the foot's row, 50, is land - its fill, route115_east_relief.py: as far as the row
     * over it) */
    /* (Project QA - Change 2, the bay filled with forest: the last two rows one cell further, over the belt's wood
     * beside the sea - the corner where the mountain, the forest and that wood meet showed the sky; Change 5: its
     * rows from 45 as far as its foot - R115EastReach) */
    reach = R115EastReach(x, y, ly);
    (void)wl, (void)ws;
    if (reach == 0)
        return;
    lighting = b->lighting;
    b->lighting = false;   /* (its neighbours are no map's cells: lit by the shader alone) */
    for (int k = 1; k <= reach; ++k)
    {
        m = R115EastMetatile(ly, x + k - inst->originX);
        if (MetatileUV(b, m, &u0, &v0, &u1, &v1))
            EmitReliefUV(b, x + k, y, g2, s2, u0, v0, u1, v1, false, 0, NULL);
    }
    /* the face's foot (row 50): a strip of its foot tiles in front of it, a hair over the ground - the sea under the
     * mountain is laid as far south as the edge is high, and showed there between the forest's first trees */
    if (ly == R115_EAST_LAST)
        for (int k = 1; k <= reach; ++k)
        {
            float zf = (float)y + 1.0f + s2[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE - 1] / 16.0f, hf = 1.0f / 32.0f;

            m = R115EastMetatile(ly, x + k - inst->originX);
            if (MetatileUV(b, m, &u0, &v0, &u1, &v1))
                VoxelBuilder_Quad(b, &(VoxelVertex){ (float)(x + k), hf, zf, u0, v0 + (v1 - v0) * 0.5f, SHADE_TOP },
                                  &(VoxelVertex){ (float)(x + k + 1), hf, zf, u1, v0 + (v1 - v0) * 0.5f, SHADE_TOP },
                                  &(VoxelVertex){ (float)(x + k + 1), hf, zf + 0.75f, u1, v1, SHADE_TOP },
                                  &(VoxelVertex){ (float)(x + k), hf, zf + 0.75f, u0, v1, SHADE_TOP });
        }
    /* the east side, down a level under the ground (the sea's surface is under it), each point as far south as the
     * cell's are drawn there; the face tile, one tile a level */
    /* (Change 5, red box by its east end: "this needs to be mountain texture" - the east side was the cliff-top
     * tile 243, a light ground face: now the mountain's own face tile, as its faces south; WJPC_R115_EAST_SIDE_243=1) */
    if (MetatileUV(b, getenv("WJPC_R115_EAST_SIDE_243") ? 0x243 : 0x23C, &fu0, &fv0, &fu1, &fv1))
    {
        const float ex = (float)(x + reach + 1), bot = -1.0f;

        for (int c = 0; c < VOXEL_RELIEF_SIDE - 1; ++c)
        {
            int i0 = c * VOXEL_RELIEF_SIDE, i1 = (c + 1) * VOXEL_RELIEF_SIDE;
            float h0 = g2[i0] / 16.0f, h1 = g2[i1] / 16.0f;
            float z0 = (float)y + c / 4.0f + s2[i0] / 16.0f, z1 = (float)y + (c + 1) / 4.0f + s2[i1] / 16.0f;
            float ua = fu0 + (fu1 - fu0) * c / 4.0f, ub = fu0 + (fu1 - fu0) * (c + 1) / 4.0f;

            /* in slices a level tall, from the top down (the tile's rows from its top, as the map's faces) */
            for (int j = 0; j < 16; ++j)
            {
                float t0a = h0 - (float)j, t1a = h1 - (float)j;       /* the slice's top at each end */
                float b0 = fmaxf(t0a - 1.0f, bot), b1 = fmaxf(t1a - 1.0f, bot);

                if (t0a <= bot && t1a <= bot)
                    break;
                t0a = fmaxf(t0a, bot);
                t1a = fmaxf(t1a, bot);
                VoxelBuilder_Quad(b, &(VoxelVertex){ ex, t0a, z0, ua, fv0, SHADE_EAST },
                                  &(VoxelVertex){ ex, t1a, z1, ub, fv0, SHADE_EAST },
                                  &(VoxelVertex){ ex, b1, z1, ub, fv0 + (fv1 - fv0) * (t1a - b1), SHADE_EAST },
                                  &(VoxelVertex){ ex, b0, z0, ua, fv0 + (fv1 - fv0) * (t0a - b0), SHADE_EAST });
            }
        }
    }
    b->lighting = lighting;
}

/*
 * Project QA pattern 7, Sky Pillar's rock (Brennan 2026-12-11, Project QA - Change 1 question 4 "A": "Yes, make it
 * again and show me" - the prototype of 2026-12-01 was lost with the old work machine; this is it made again). The rock
 * at the island's south-east (the map's bottom row, x 22-26, running on south past the map as edge fills, QA E3:
 * skypillar_sea_relief.py) stood as flat fills with upright walls - square corners whatever their heights. It is one
 * model now: a rounded-rectangle outline (from the map's row 22, which it takes over - north corners rounded 1.25; its
 * south corners rounded as the fills' reach was, 7/9/10/9/7 rows), its top level with the map's rock (0 px), a bevel round its rim, and its
 * sides the map's cliff face down under the sea (-16 px). The five fills are left to the sea under it
 * (voxel_relief.c VoxelRelief_EdgeFillAt). WJPC_SP_ROCK_OLD=1: the fills, as before.
 */
#define SP_LAYOUT 321
#define SP_ROCK_X0 22
#define SP_ROCK_X1 27            /* its east side (columns 22-26) */
#define SP_ROCK_LEN 10.0f        /* rows past the map's bottom edge (column 24's reach) */
#define SP_ROCK_RADIUS 3.0f      /* its south corners (columns 22 and 26 reach 7) */
#define SP_ROCK_RADIUS_N 1.25f   /* its north corners: the map's row 22 (its own curved corners) is the model's too */
#define SP_ROCK_BEVEL 0.2f
#define SP_ROCK_FOOT (-1.25f)    /* under the sea's surface (-1) */
#define SP_ARC 8
#define SP_ROCK_TIERS 3          /* its steps (Change 3: "stepped like the mountain in front of it") */

static bool SPRockOn(const VoxelMapInstance *inst)
{
    static int sOld = -1;

    if (sOld < 0)
        sOld = getenv("WJPC_SP_ROCK_OLD") != NULL;
    return !sOld && inst != NULL && inst->layoutId == SP_LAYOUT;
}

/* its outline, clockwise seen from above (x east, z south): north side, round the north-east corner, east side, the
 * south-east and south-west corners, west side, the north-west corner; `in` tiles in all round */
static int SPRockOutline(const VoxelMapInstance *inst, float in, float pts[][2])
{
    const float x0 = (float)(inst->originX + SP_ROCK_X0) + in, x1 = (float)(inst->originX + SP_ROCK_X1) - in;
    const float zN = (float)(inst->originY + inst->height - 1) + in, zS = (float)(inst->originY + inst->height) + SP_ROCK_LEN - in;
    const float rs = fmaxf(SP_ROCK_RADIUS - in, 0.5f), rn = fmaxf(SP_ROCK_RADIUS_N - in, 0.35f);
    const float cx[4] = { x1 - rn, x1 - rs, x0 + rs, x0 + rn }, cz[4] = { zN + rn, zS - rs, zS - rs, zN + rn };
    const float r[4] = { rn, rs, rs, rn };
    int n = 0;

    for (int c = 0; c < 4; ++c)          /* corners NE, SE, SW, NW: from -90 degrees round by 90 each */
        for (int k = 0; k <= SP_ARC; ++k)
        {
            float t = -1.57079633f + 1.57079633f * (float)c + 1.57079633f * (float)k / SP_ARC;
            pts[n][0] = cx[c] + r[c] * cosf(t), pts[n][1] = cz[c] + r[c] * sinf(t), ++n;
        }
    return n;
}

/* the map's own cells the model takes over: its bottom row's rock (x 22-26) */
static bool SPRockCell(const VoxelMapInstance *inst, int x, int y)
{
    return SPRockOn(inst) && y == inst->originY + inst->height - 1
        && x >= inst->originX + SP_ROCK_X0 && x < inst->originX + SP_ROCK_X1;
}

/* a convex polygon clipped to one side of a line (Sutherland-Hodgman); axis 0 x, 1 z; keep >= v (sign 1) or <= */
static int SPClip(const float in[][2], int n, int axis, float v, float sign, float out[][2])
{
    int m = 0;

    for (int i = 0; i < n; ++i)
    {
        const float *p = in[i], *q = in[(i + 1) % n];
        bool pin = (p[axis] - v) * sign >= 0.0f, qin = (q[axis] - v) * sign >= 0.0f;

        if (pin)
            out[m][0] = p[0], out[m][1] = p[1], ++m;
        if (pin != qin)
        {
            float t = (v - p[axis]) / (q[axis] - p[axis]);
            out[m][0] = p[0] + (q[0] - p[0]) * t, out[m][1] = p[1] + (q[1] - p[1]) * t, ++m;
        }
    }
    return m;
}

/* (px, pz) inside the outline pts[0..n) */
static bool SPInside(const float (*pts)[2], int n, float px, float pz)
{
    bool in = false;

    for (int i = 0, j = n - 1; i < n; j = i++)
        if ((pts[i][1] > pz) != (pts[j][1] > pz)
         && px < (pts[j][0] - pts[i][0]) * (pz - pts[i][1]) / (pts[j][1] - pts[i][1]) + pts[i][0])
            in = !in;
    return in;
}

/* a cell of the rock's step t (jagged: each cell's edge a little in or out, as the island's rock steps unevenly - its
 * own hash, the same every build), only on the step under it */
static bool SPRockStep(const VoxelMapInstance *inst, int t, int cx, int cz, int cx0, int cx1, int cz0, int cz1)
{
    float pts[4 * SP_ARC + 8][2];

    if (cx < cx0 || cx >= cx1 || cz < cz0 || cz >= cz1)
        return false;
    for (int k = 0; k <= t; ++k)
    {
        unsigned hsh = (unsigned)(cx * 73856093) ^ (unsigned)(cz * 19349663) ^ (unsigned)(k * 83492791);
        float jit = ((float)((hsh >> 8) % 1000u) / 1000.0f - 0.5f) * 1.3f;
        int n = SPRockOutline(inst, (float)k + jit, pts);

        if (!SPInside((const float (*)[2])pts, n, (float)cx + 0.5f, (float)cz + 0.5f))
            return false;
    }
    return true;
}

static void EmitSkyPillarRock(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    float top[4 * SP_ARC + 8][2], rim[4 * SP_ARC + 8][2], cell[64][2], tmp[64][2];
    float tu0, tv0, tu1, tv1, fu0, fv0, fu1, fv1;
    int n, face, tiers;
    bool lighting;
    static int sTiers = -1;

    if (!SPRockOn(inst) || x != inst->originX + SP_ROCK_X0 || y != inst->originY + inst->height - 1)
        return;
    /* (Brennan 2026-12-11, Change 2 question 2 "A", "but fix the corners" - red boxes on its two north corners, where
     * the map's own row 22, its curved corners cut pixel by pixel, met the model's straight sides: the model takes
     * that row over, rounded all round) */
    /* (Change 3: "make it stepped like the mountain in front of it" - the island's rock rises in steps, a level each,
     * each one a tile in from the one under it and as far south as it is high, as the map draws its terraces: the
     * rock is SP_ROCK_TIERS such steps now, each rounded as the first. WJPC_SP_ROCK_TIERS=1: one, flat, as before) */
    if (sTiers < 0)
        sTiers = getenv("WJPC_SP_ROCK_TIERS") ? atoi(getenv("WJPC_SP_ROCK_TIERS")) : SP_ROCK_TIERS;
    tiers = sTiers < 1 ? 1 : sTiers;
    face = VoxelRelief_FaceTile(inst);
    if (!MetatileUV(b, 0x071, &tu0, &tv0, &tu1, &tv1)
     || face < 0 || !MetatileUV(b, face, &fu0, &fv0, &fu1, &fv1))
        return;
    /* (Change 5, red boxes: "look into how the game code codes rocks for mountains, so you can make the rock the same
     * way the base game has its own mountains" / "use these edges for reference") the island's rock is its relief:
     * each cell a 5x5 height grid laid with its own drawing - flat tops (071) a level up, and every drop of a level a
     * one-cell slope down to the next (the sea one under the rim): its west sides 073, east 075, south faces a9,
     * the corners 07b/07d/089/074. The rock is laid the same way: its steps (SPRockStep, jagged) give each cell a level,
     * each corner the lowest of the cells round it, each cell's grid the slope between its corners and the drawing that
     * slope has on the island; every point stands as far south as it is high, as the island's. WJPC_SP_ROCK_BLOCKS=1:
     * blocks with upright sides, as Change 4. */
    if (getenv("WJPC_SP_ROCK_BLOCKS") == NULL && getenv("WJPC_SP_ROCK_ROUND") == NULL)
    {
        const int cx0 = inst->originX + SP_ROCK_X0, cx1 = inst->originX + SP_ROCK_X1;
        const int cz0 = inst->originY + inst->height - 1, cz1 = inst->originY + inst->height + (int)SP_ROCK_LEN;
        enum { GW = SP_ROCK_X1 - SP_ROCK_X0 + 2, GH = (int)SP_ROCK_LEN + 3 };
        int lev[GH][GW];   /* (cells cx0-1 .. cx1, cz0-1 .. cz1; -16 the sea) */

        for (int j = 0; j < GH; ++j)
            for (int i = 0; i < GW; ++i)
            {
                int cx = cx0 - 1 + i, cz = cz0 - 1 + j, l = -16;

                for (int t = 0; t < tiers; ++t)
                    if (SPRockStep(inst, t, cx, cz, cx0, cx1, cz0, cz1))
                        l = t * 16;
                lev[j][i] = l;
            }
        /* (Change 6, red box: "just fix this portion" - the jagged steps had a step's cell beside one two levels under
         * it and a cell sunk among higher ones, so a cell's slope fell two levels in one or folded in a pit. The
         * island's rock never does: each drop is one level a cell. So a cell lower than three of its four neighbours
         * rises to the next lowest of them, and no cell stands more than a level over any neighbour, the diagonal
         * ones too. WJPC_SP_ROCK_RAW=1: as Change 6.) */
        if (getenv("WJPC_SP_ROCK_RAW") == NULL)
        {
            /* (Change 7, red box: "this needs to be same height from the top and fill in the water spot" - a stretch
             * of a column lower than the rock north and south of it (a step down, a notch of sea in its side) rises
             * to the lower of the two: the rock keeps its height down its length, its sides whole. Rows likewise,
             * a cell or more lower than the rock west and east of it. WJPC_SP_ROCK_DIPS=1: as Change 7.) */
            for (int pass = 0; pass < 4 && getenv("WJPC_SP_ROCK_DIPS") == NULL; ++pass)
            {
                for (int i = 1; i < GW - 1; ++i)
                    for (int j = 1; j < GH - 1; ++j)
                    {
                        int e = j, lo;
                        if (lev[j][i] >= lev[j - 1][i] || lev[j - 1][i] < 0)
                            continue;
                        while (e < GH - 1 && lev[e][i] < lev[j - 1][i])
                            ++e;
                        if (e >= GH - 1 || lev[e][i] < 0 || e - j > 4)
                            continue;
                        lo = lev[j - 1][i] < lev[e][i] ? lev[j - 1][i] : lev[e][i];
                        for (int k = j; k < e; ++k)
                            if (lev[k][i] < lo)
                                lev[k][i] = lo;
                    }
                for (int j = 1; j < GH - 1; ++j)
                    for (int i = 1; i < GW - 1; ++i)
                    {
                        int e = i, lo;
                        if (lev[j][i] >= lev[j][i - 1] || lev[j][i - 1] < 0)
                            continue;
                        while (e < GW - 1 && lev[j][e] < lev[j][i - 1])
                            ++e;
                        if (e >= GW - 1 || lev[j][e] < 0)
                            continue;
                        lo = lev[j][i - 1] < lev[j][e] ? lev[j][i - 1] : lev[j][e];
                        for (int k = i; k < e; ++k)
                            if (lev[j][k] < lo)
                                lev[j][k] = lo;
                    }
            }
            for (int j = 1; j < GH - 1; ++j)
                for (int i = 1; i < GW - 1; ++i)
                {
                    int nb[4] = { lev[j - 1][i], lev[j + 1][i], lev[j][i - 1], lev[j][i + 1] }, higher = 0;

                    if (lev[j][i] < 0)
                        continue;
                    for (int k = 0; k < 4; ++k)
                        higher += nb[k] > lev[j][i];
                    if (higher >= 3)
                    {
                        for (int a = 0; a < 4; ++a)   /* (sorted: the second lowest) */
                            for (int c = a + 1; c < 4; ++c)
                                if (nb[c] < nb[a])
                                {
                                    int tmp = nb[a];
                                    nb[a] = nb[c], nb[c] = tmp;
                                }
                        lev[j][i] = nb[1];
                    }
                }
            for (bool changed = true; changed;)
            {
                changed = false;
                for (int j = 1; j < GH - 1; ++j)
                    for (int i = 1; i < GW - 1; ++i)
                        for (int q = 0; q < 9; ++q)
                        {
                            int v = lev[j - 1 + q / 3][i - 1 + q % 3];

                            if (lev[j][i] > v + 16)
                                lev[j][i] = v + 16, changed = true;
                        }
            }
        }
        if (getenv("WJPC_SP_ROCK_DUMP") != NULL)
            for (int j = 0; j < GH; ++j)
            {
                fprintf(stderr, "SPLEV %2d:", cz0 - 1 + j - inst->originY);
                for (int i = 0; i < GW; ++i)
                    fprintf(stderr, " %3d", lev[j][i]);
                fprintf(stderr, "\n");
            }
        for (int j = 1; j < GH - 1; ++j)
            for (int i = 1; i < GW - 1; ++i)
            {
                int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
                int c[4];   /* corners NW, NE, SW, SE: the lowest of the four cells round each */
                float dxs, dzs, u0, v0, u1, v1;
                int m;

                if (lev[j][i] < 0)
                    continue;
                for (int k = 0; k < 4; ++k)
                {
                    int ci = i + (k & 1), cj = j + (k >> 1), lo = 1 << 20;
                    for (int q = 0; q < 4; ++q)
                    {
                        int v = lev[cj - 1 + (q >> 1)][ci - 1 + (q & 1)];
                        lo = v < lo ? v : lo;
                    }
                    c[k] = lo;
                }
                for (int r = 0; r < VOXEL_RELIEF_SIDE; ++r)
                    for (int a = 0; a < VOXEL_RELIEF_SIDE; ++a)
                    {
                        float fx = a / (float)(VOXEL_RELIEF_SIDE - 1), fz = r / (float)(VOXEL_RELIEF_SIDE - 1);
                        float top = c[0] + (c[1] - c[0]) * fx, bot = c[2] + (c[3] - c[2]) * fx;
                        g[r * VOXEL_RELIEF_SIDE + a] = (int16_t)lroundf(top + (bot - top) * fz);
                    }
                dxs = (float)(c[1] + c[3] - c[0] - c[2]);
                dzs = (float)(c[2] + c[3] - c[0] - c[1]);
                m = dxs == 0 && dzs == 0 ? 0x071
                  : dzs < 0 && dxs > 0 ? 0x07B
                  : dzs < 0 && dxs < 0 ? 0x07D
                  : dzs < 0 ? 0x0A9
                  : dxs > 0 && dzs > 0 ? 0x089
                  : dxs < 0 && dzs > 0 ? 0x074
                  : dxs > 0 ? 0x073
                  : dxs < 0 ? 0x075 : 0x071;
                if (MetatileUV(b, m, &u0, &v0, &u1, &v1))
                    EmitReliefUV(b, cx0 - 1 + i, cz0 - 1 + j, g, g, u0, v0, u1, v1, false, 0, NULL);
            }
        return;
    }
    lighting = b->lighting;
    b->lighting = false;
    /* (Change 4: "make all around the rock jagged like the mountain above" - the island's rock is whole cells, its
     * edges stepping cell by cell: each step of the rock is the cells whose middles its rounded outline holds, a block
     * each, a wall of the face tile where its neighbour on that step is not rock. WJPC_SP_ROCK_ROUND=1: rounded) */
    if (getenv("WJPC_SP_ROCK_ROUND") == NULL)
    {
        const int cx0 = inst->originX + SP_ROCK_X0, cx1 = inst->originX + SP_ROCK_X1;
        const int cz0 = inst->originY + inst->height - 1, cz1 = inst->originY + inst->height + (int)SP_ROCK_LEN;
        /* (Change 5: "look into how the game code codes rocks for mountains ... use these edges for reference" - the
         * island's own rock: a step's west side its slope tile 073, its east side 075, its south side the dark face
         * a9, each a level of the tile; the tops its rock 071. WJPC_SP_ROCK_ONE_FACE=1: the one face tile all round) */
        float wu0 = fu0, wv0 = fv0, wu1 = fu1, wv1 = fv1, eu0 = fu0, ev0 = fv0, eu1 = fu1, ev1 = fv1;
        float su0 = fu0, sv0 = fv0, su1 = fu1, sv1 = fv1;
        if (getenv("WJPC_SP_ROCK_ONE_FACE") == NULL)
        {
            if (!MetatileUV(b, 0x073, &wu0, &wv0, &wu1, &wv1))
                wu0 = fu0, wv0 = fv0, wu1 = fu1, wv1 = fv1;
            if (!MetatileUV(b, 0x075, &eu0, &ev0, &eu1, &ev1))
                eu0 = fu0, ev0 = fv0, eu1 = fu1, ev1 = fv1;
            if (!MetatileUV(b, 0x0A9, &su0, &sv0, &su1, &sv1))
                su0 = fu0, sv0 = fv0, su1 = fu1, sv1 = fv1;
        }

        for (int t = 0; t < tiers; ++t)
        {
            const float h = (float)t, foot = t == 0 ? SP_ROCK_FOOT : h - 1.0f;
#define SP_IN(cx, cz) SPRockStep(inst, t, cx, cz, cx0, cx1, cz0, cz1)
            for (int cz = cz0; cz < cz1; ++cz)
                for (int cx = cx0; cx < cx1; ++cx)
                {
                    float x0 = (float)cx, x1 = x0 + 1.0f, z0 = (float)cz + h, z1 = z0 + 1.0f;

                    if (!SP_IN(cx, cz))
                        continue;
                    VoxelBuilder_Quad(b, &(VoxelVertex){ x0, h, z0, tu0, tv0, SHADE_TOP },
                                      &(VoxelVertex){ x1, h, z0, tu1, tv0, SHADE_TOP },
                                      &(VoxelVertex){ x1, h, z1, tu1, tv1, SHADE_TOP },
                                      &(VoxelVertex){ x0, h, z1, tu0, tv1, SHADE_TOP });
                    if (!SP_IN(cx, cz + 1))   /* south */
                        VoxelBuilder_Quad(b, &(VoxelVertex){ x0, h, z1, su0, sv0, SHADE_SOUTH },
                                          &(VoxelVertex){ x1, h, z1, su1, sv0, SHADE_SOUTH },
                                          &(VoxelVertex){ x1, foot, z1, su1, sv1, SHADE_SOUTH },
                                          &(VoxelVertex){ x0, foot, z1, su0, sv1, SHADE_SOUTH });
                    if (!SP_IN(cx, cz - 1))   /* north */
                        VoxelBuilder_Quad(b, &(VoxelVertex){ x1, h, z0, fu0, fv0, SHADE_NORTH },
                                          &(VoxelVertex){ x0, h, z0, fu1, fv0, SHADE_NORTH },
                                          &(VoxelVertex){ x0, foot, z0, fu1, fv1, SHADE_NORTH },
                                          &(VoxelVertex){ x1, foot, z0, fu0, fv1, SHADE_NORTH });
                    if (!SP_IN(cx - 1, cz))   /* west */
                        VoxelBuilder_Quad(b, &(VoxelVertex){ x0, h, z0, wu0, wv0, SHADE_WEST },
                                          &(VoxelVertex){ x0, h, z1, wu1, wv0, SHADE_WEST },
                                          &(VoxelVertex){ x0, foot, z1, wu1, wv1, SHADE_WEST },
                                          &(VoxelVertex){ x0, foot, z0, wu0, wv1, SHADE_WEST });
                    if (!SP_IN(cx + 1, cz))   /* east */
                        VoxelBuilder_Quad(b, &(VoxelVertex){ x1, h, z1, eu0, ev0, SHADE_EAST },
                                          &(VoxelVertex){ x1, h, z0, eu1, ev0, SHADE_EAST },
                                          &(VoxelVertex){ x1, foot, z0, eu1, ev1, SHADE_EAST },
                                          &(VoxelVertex){ x1, foot, z1, eu0, ev1, SHADE_EAST });
                }
#undef SP_IN
        }
        b->lighting = lighting;
        return;
    }
    for (int t = 0; t < tiers; ++t)
    {
        const float h = (float)t, in = (float)t, foot = t == 0 ? SP_ROCK_FOOT : h - 1.0f;

        n = SPRockOutline(inst, in + SP_ROCK_BEVEL, top);
        SPRockOutline(inst, in, rim);
        for (int i = 0; i < n; ++i)   /* (as far south as it is high) */
            top[i][1] += h, rim[i][1] += h;
        /* the top, cell by cell (one tile each, as the map's rock) */
        for (int cz = inst->originY + inst->height - 1; cz < inst->originY + inst->height + (int)SP_ROCK_LEN + tiers; ++cz)
            for (int cx = inst->originX + SP_ROCK_X0; cx < inst->originX + SP_ROCK_X1; ++cx)
            {
                int m = SPClip((const float (*)[2])top, n, 0, (float)cx, 1.0f, tmp);
                m = SPClip((const float (*)[2])tmp, m, 0, (float)cx + 1.0f, -1.0f, cell);
                m = SPClip((const float (*)[2])cell, m, 1, (float)cz, 1.0f, tmp);
                m = SPClip((const float (*)[2])tmp, m, 1, (float)cz + 1.0f, -1.0f, cell);
                for (int i = 1; i + 1 < m; ++i)
                {
                    VoxelVertex v[3];
                    const int k[3] = { 0, i, i + 1 };

                    for (int j = 0; j < 3; ++j)
                        v[j] = (VoxelVertex){ cell[k[j]][0], h, cell[k[j]][1],
                                              tu0 + (tu1 - tu0) * (cell[k[j]][0] - (float)cx),
                                              tv0 + (tv1 - tv0) * (cell[k[j]][1] - (float)cz), SHADE_TOP };
                    VoxelBuilder_Tri(b, &v[0], &v[2], &v[1]);
                }
            }
        /* the bevel and the sides, all round: pieces at most a tile long, the face tile on each, a level of it down
         * the side (to the step under it; the first under the sea) */
        for (int i0 = 0; i0 < n; ++i0)
        {
            int i = i0, j = (i0 + 1) % n;
            float len = hypotf(rim[j][0] - rim[i][0], rim[j][1] - rim[i][1]);
            int pieces = (int)ceilf(len - 1e-3f);
            float nx = rim[j][1] - rim[i][1], nz = -(rim[j][0] - rim[i][0]);   /* outwards (the outline runs
                                                                                         * clockwise seen from above) */
            float sh = fabsf(nz) >= fabsf(nx) ? (nz > 0.0f ? SHADE_SOUTH : SHADE_NORTH) : (nx > 0.0f ? SHADE_EAST : SHADE_WEST);

            if (pieces < 1)
                pieces = 1;
            for (int p = 0; p < pieces; ++p)
            {
                float a = (float)p / pieces, e = (float)(p + 1) / pieces, w = len / pieces;
                float ox0 = rim[i][0] + (rim[j][0] - rim[i][0]) * a, oz0 = rim[i][1] + (rim[j][1] - rim[i][1]) * a;
                float ox1 = rim[i][0] + (rim[j][0] - rim[i][0]) * e, oz1 = rim[i][1] + (rim[j][1] - rim[i][1]) * e;
                float ix0 = top[i][0] + (top[j][0] - top[i][0]) * a, iz0 = top[i][1] + (top[j][1] - top[i][1]) * a;
                float ix1 = top[i][0] + (top[j][0] - top[i][0]) * e, iz1 = top[i][1] + (top[j][1] - top[i][1]) * e;
                float ub = fu0 + (fu1 - fu0) * fminf(w, 1.0f);

                /* the bevel: the face tile's top rows */
                VoxelBuilder_Quad(b, &(VoxelVertex){ ix0, h, iz0, fu0, fv0, SHADE_TOP },
                                  &(VoxelVertex){ ix1, h, iz1, ub, fv0, SHADE_TOP },
                                  &(VoxelVertex){ ox1, h - SP_ROCK_BEVEL, oz1, ub, fv0 + (fv1 - fv0) * 0.2f, sh },
                                  &(VoxelVertex){ ox0, h - SP_ROCK_BEVEL, oz0, fu0, fv0 + (fv1 - fv0) * 0.2f, sh });
                /* the side, down to the step under it (the first: under the sea) */
                VoxelBuilder_Quad(b, &(VoxelVertex){ ox0, h - SP_ROCK_BEVEL, oz0, fu0, fv0 + (fv1 - fv0) * 0.2f, sh },
                                  &(VoxelVertex){ ox1, h - SP_ROCK_BEVEL, oz1, ub, fv0 + (fv1 - fv0) * 0.2f, sh },
                                  &(VoxelVertex){ ox1, foot, oz1, ub, fv1, sh },
                                  &(VoxelVertex){ ox0, foot, oz0, fu0, fv1, sh });
            }
        }
    }
    b->lighting = lighting;
}

static void EmitMuseumProps(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    const KeyedBox *list = sMuseum2F;
    unsigned n = sizeof(sMuseum2F) / sizeof(sMuseum2F[0]);
    int f, r;

    if (inst != NULL && inst->layoutId >= 415 && inst->layoutId <= 418 && HillWallColumn(inst, 2, &f, &r))
    {
        list = sHillDoorways;
        n = sizeof(sHillDoorways) / sizeof(sHillDoorways[0]);
    }
    else if (!Museum2F(inst))
        return;
    if (list == sMuseum2F)
    {
        /* the round glass cases (a cylinder 16 px across, 19.5 tall: their white tops and glass sides) and, on the
         * first table, the submarine and the ball - each the drawing's shape in the round */
        static const float sRounds[4][7] = {
            /* x, z (drawing px of the foot's middle), rx, rz, h (cylinder) or ry (ellipsoid: -), base h (px) */
            { 296.0f, 73.5f, 8.0f, 6.0f, 19.5f, 0.0f, 0 },
            { 296.0f, 121.5f, 8.0f, 6.0f, 19.5f, 0.0f, 0 },
            { 51.5f, 60.0f, 10.5f, 4.0f, -5.0f, 7.0f, 0 },
            { 72.0f, 58.0f, 4.5f, 3.0f, -3.5f, 7.0f, 0 },
        };

        for (int i = 0; i < 4; ++i)
        {
            const float *r = sRounds[i];
            KeyedSpace ks = { inst, r[5] / 16.0f, r[5] / 16.0f, false, false };
            bool lighting = b->lighting;

            if (inst->originX + (int)(r[0] / 16) != x || inst->originY + (int)((r[1] + r[5]) / 16) != y)
                continue;
            b->lighting = false;
            if (r[4] > 0.0f)
                EmitKeyedRound(b, &ks, r[0], 0.0f, r[1], r[2], -1.0f, r[3], 20, 0, true, r[4]);
            else
                EmitKeyedRound(b, &ks, r[0], -r[4], r[1], r[2], -r[4], r[3], 16, 8, false, 0.0f);
            b->lighting = lighting;
        }
    }
    for (unsigned i = 0; i < n; ++i)
    {
        const KeyedBox *k = &list[i];
        int ax = inst->originX + k->x0 / 16, ay = inst->originY + (int)floorf(k->zb - 0.001f);

        if (ax == x && ay == y)
            EmitKeyedBox(b, inst, k);
    }
}

static void EmitHillFloor(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                          float u0, float v0, float u1, float v1);
/* Project QA (Brennan 2026-11-30 21:53, Route 123's walkway to Mt Pyre: "make the barrier you see around the walkway
 * 3D"): the walkways' rails (the General's 045 - its left half - and 047 - its right half: the grey post and white
 * rail, Route 110, 122, 123, Slateport) lay as the drawing on the ground with a 3 px strip over them, read as flat.
 * Each stands as a low wall: the rail's half of the cell raised RAIL_H (8 px), its top the drawing (each point the
 * drawing's pixel at its screen key, as the museum's boxes), its sides and, at a run's south end, its front.
 * WJPC_WALKWAY_RAIL_FLAT=1: as before; WJPC_WALKWAY_RAIL_H=px. */
/* Project QA Change 13 (Brennan, Change 12 q8: Pacifidlog's houses, his pick C "clean the edges" and "Try also
 * building them new to see what they could look like"): a hut built new, in the round, on the drawing - eight-sided
 * walls 24 px tall on an ellipse 44 x 20 px round the drawn walls' middle, an eight-sided thatch roof over them (its
 * rim out past the walls, bulging up to its peak 20 px over the walls' top), and on the peak a small finial; each face
 * wearing the drawing at its key (z - h) - the drawn walls, door and thatch where they are drawn. Shown with the old
 * model (4286) taken out of buildings.bin. His pick (22:0x): "New build". WJPC_PACIFIDLOG_OLD_HUTS=1: none (put the model
 * back in buildings.bin to see the old ones). */
static void KeyedQuadPts(VoxelBuilder *b, const KeyedSpace *k, const float a[3], const float c[3], const float d[3],
                         const float e[3], float shade)
{
    const float t1[3][3] = { { a[0], a[1], a[2] }, { c[0], c[1], c[2] }, { d[0], d[1], d[2] } };
    const float t2[3][3] = { { a[0], a[1], a[2] }, { d[0], d[1], d[2] }, { e[0], e[1], e[2] } };
    EmitKeyedTri(b, k, t1, shade);
    EmitKeyedTri(b, k, t2, shade);
}

static void KeyedQuadTex(VoxelBuilder *b, const KeyedSpace *k, const float ta[3], const float tc[3], const float td[3],
                         const float te[3], const float a[3], const float c[3], const float d[3], const float e[3],
                         float shade)
{
    const float t1[3][3] = { { ta[0], ta[1], ta[2] }, { tc[0], tc[1], tc[2] }, { td[0], td[1], td[2] } };
    const float t2[3][3] = { { ta[0], ta[1], ta[2] }, { td[0], td[1], td[2] }, { te[0], te[1], te[2] } };
    const float g1[3][3] = { { a[0], a[1], a[2] }, { c[0], c[1], c[2] }, { d[0], d[1], d[2] } };
    const float g2[3][3] = { { a[0], a[1], a[2] }, { d[0], d[1], d[2] }, { e[0], e[1], e[2] } };
    EmitKeyedTriTex(b, k, t1, g1, shade);
    EmitKeyedTriTex(b, k, t2, g2, shade);
}

/* Project QA Change 13 (Brennan, Change 12 q4 "Show me pictures of each of these options so I can choose" - the
 * Battle Dome - and q7 "I need pictures of these to decide which one" - Verdanturf's Battle Tent): test shapes for the
 * pictures only, each a round building of rings wearing the drawing at its keys (as the Pacifidlog huts), drawn when
 * WJPC_MOCK_TENT / WJPC_MOCK_DOME name an option (the model taken out of a test buildings.bin). Nothing here is on
 * unless those are set. */
typedef struct { float r, h; } MockRing;
static void EmitRoundMock(VoxelBuilder *b, const VoxelMapInstance *inst, int cellX, int cellY, float xc, float zc,
                          float rx, float rz, float wallH, const MockRing *rings, int nRings, int segs, bool open)
{
    const float lift = VoxelRelief_CellLift(inst, cellX, cellY), shift = VoxelRelief_CellShift(inst, cellX, cellY);
    KeyedSpace ks = { inst, lift, shift, false, false };
    const bool lighting = b->lighting;
    b->lighting = false;
    for (int sgm = 0; sgm < segs; ++sgm)
    {
        const float a0 = (sgm + 0.5f) * 6.2831853f / segs, a1 = (sgm + 1.5f) * 6.2831853f / segs;
        const float c0 = cosf(a0), s0 = sinf(a0), c1 = cosf(a1), s1 = sinf(a1);
        const float shade = 0.72f + 0.28f * fmaxf(0.0f, 0.5f * (s0 + s1));
        if (wallH > 0.0f)
        {
            const float p0[3] = { xc + rx * c0, 0.0f, zc + rz * s0 }, p1[3] = { xc + rx * c1, 0.0f, zc + rz * s1 };
            const float q0[3] = { xc + rx * c0, wallH, zc + rz * s0 }, q1[3] = { xc + rx * c1, wallH, zc + rz * s1 };
            const float tp0[3] = { p0[0], 0.0f, zc + rz * fabsf(s0) }, tp1[3] = { p1[0], 0.0f, zc + rz * fabsf(s1) };
            const float tq0[3] = { q0[0], wallH, zc + rz * fabsf(s0) }, tq1[3] = { q1[0], wallH, zc + rz * fabsf(s1) };
            KeyedQuadTex(b, &ks, tq0, tq1, tp1, tp0, q0, q1, p1, p0, shade);
            if (open)   /* (its inside too, seen over the far wall) */
                KeyedQuadTex(b, &ks, tp0, tp1, tq1, tq0, p0, p1, q1, q0, 0.6f);
        }
        for (int r = 0; r + 1 < nRings; ++r)
        {
            const float ra = rings[r].r, ha = wallH + rings[r].h, rb = rings[r + 1].r, hb = wallH + rings[r + 1].h;
            const float A0[3] = { xc + rx * ra * c0, ha, zc + rz * ra * s0 }, A1[3] = { xc + rx * ra * c1, ha, zc + rz * ra * s1 };
            const float B0[3] = { xc + rx * rb * c0, hb, zc + rz * rb * s0 }, B1[3] = { xc + rx * rb * c1, hb, zc + rz * rb * s1 };
            const float tA0[3] = { A0[0], ha, zc + rz * ra * fabsf(s0) }, tA1[3] = { A1[0], ha, zc + rz * ra * fabsf(s1) };
            const float tB0[3] = { B0[0], hb, zc + rz * rb * fabsf(s0) }, tB1[3] = { B1[0], hb, zc + rz * rb * fabsf(s1) };
            KeyedQuadTex(b, &ks, tB0, tB1, tA1, tA0, B0, B1, A1, A0, 0.8f + 0.2f * (float)r / (float)(nRings - 1));
        }
    }
    b->lighting = lighting;
}

static void EmitMockups(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static const char *sTent = (const char *)1, *sDome = (const char *)1;
    if (sTent == (const char *)1)
    {
        sTent = getenv("WJPC_MOCK_TENT");
        sDome = getenv("WJPC_MOCK_DOME");
    }
    /* Verdanturf's Battle Tent (layout 15, its drawing over cells 1-5 x 3-7, the door at the bottom middle) */
    if (sTent != NULL && inst->layoutId == 15 && x - inst->originX == 3 && y - inst->originY == 7)
    {
        static const MockRing kDome[] = { { 1.06f, -1 }, { 0.97f, 9 }, { 0.82f, 17 }, { 0.6f, 23 }, { 0.32f, 27 }, { 0.0f, 28 } };
        static const MockRing kCircus[] = { { 1.12f, -2 }, { 0.75f, 9 }, { 0.42f, 19 }, { 0.15f, 28 }, { 0.0f, 32 } };
        static const MockRing kArena[] = { { 1.0f, 0 }, { 1.1f, 3 } };
        const float xc = 56.0f, zc = 104.0f, rx = 37.0f, rz = 20.0f;
        if (sTent[0] == 'A')
            EmitRoundMock(b, inst, x, y, xc, zc, rx, rz, 14.0f, kDome, 6, 16, false);
        else if (sTent[0] == 'B')
            EmitRoundMock(b, inst, x, y, xc, zc, rx, rz, 16.0f, kCircus, 5, 12, false);
        else if (sTent[0] == 'C')
        {
            EmitRoundMock(b, inst, x, y, xc, zc, rx, rz, 18.0f, kArena, 2, 20, true);
            /* (a lower ring of seats inside) */
            EmitRoundMock(b, inst, x, y, xc, zc, rx * 0.72f, rz * 0.72f, 9.0f, kArena, 2, 20, true);
        }
    }
    /* the Battle Dome (Battle Frontier west, layout 265: its drawing over cells 13-25 x 4-17) */
    if (sDome != NULL && inst->layoutId == 265 && x - inst->originX == 19 && y - inst->originY == 17)
    {
        static const MockRing kRibbed[] = { { 1.0f, 0 }, { 0.98f, 18 }, { 0.9f, 34 }, { 0.75f, 48 }, { 0.52f, 58 }, { 0.25f, 64 }, { 0.0f, 66 } };
        static const MockRing kBowlDome[] = { { 1.08f, 0 }, { 1.12f, 10 }, { 0.82f, 12 }, { 0.8f, 30 }, { 0.66f, 44 }, { 0.42f, 53 }, { 0.0f, 58 } };
        static const MockRing kClean[] = { { 1.02f, -1 }, { 0.96f, 14 }, { 0.8f, 30 }, { 0.55f, 42 }, { 0.0f, 48 } };
        const float xc = 312.0f, zc = 236.0f, rx = 100.0f, rz = 40.0f;
        if (sDome[0] == 'A')
            EmitRoundMock(b, inst, x, y, xc, zc, rx, rz, 22.0f, kRibbed, 7, 24, false);
        else if (sDome[0] == 'B')
            EmitRoundMock(b, inst, x, y, xc, zc, rx, rz, 16.0f, kBowlDome, 7, 24, false);
        else if (sDome[0] == 'C')
            EmitRoundMock(b, inst, x, y, xc, zc, rx, rz, 26.0f, kClean, 5, 24, false);
    }
}

static void EmitPacifidlogHut(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static const int8_t kHuts[][2] = { { 1, 9 }, { 2, 19 }, { 11, 21 }, { 15, 10 }, { 16, 18 } };
    static int sOn = -1;
    if (sOn < 0)
        sOn = getenv("WJPC_PACIFIDLOG_OLD_HUTS") == NULL;
    if (!sOn || inst->layoutId != 16 /* LAYOUT_PACIFIDLOG_TOWN */)
        return;
    for (unsigned i = 0; i < sizeof(kHuts) / sizeof(kHuts[0]); ++i)
    {
        if (x - inst->originX != kHuts[i][0] + 1 || y - inst->originY != kHuts[i][1] + 3)
            continue;
        {
            const float X0 = kHuts[i][0] * 16.0f, Z0 = kHuts[i][1] * 16.0f;
            const float xc = X0 + 24.0f, zc = Z0 + 52.0f, rx = 22.0f, rz = 10.0f, H = 24.0f;
            const float lift = VoxelRelief_CellLift(inst, x, y), shift = VoxelRelief_CellShift(inst, x, y);
            KeyedSpace ks = { inst, lift, shift, false, false };
            const bool lighting = b->lighting;
            /* roof rings: (radius share, height over the walls' top) */
            static const float kRoof[][2] = { { 1.12f, -2.0f }, { 0.85f, 8.0f }, { 0.5f, 15.0f }, { 0.12f, 20.0f } };
            b->lighting = false;
            for (int sgm = 0; sgm < 8; ++sgm)
            {
                const float a0 = (sgm + 0.5f) * 3.14159265f / 4.0f, a1 = (sgm + 1.5f) * 3.14159265f / 4.0f;
                const float c0 = cosf(a0), s0 = sinf(a0), c1 = cosf(a1), s1 = sinf(a1);
                /* (s > 0: the side towards the camera, south) */
                const float shade = 0.75f + 0.25f * fmaxf(0.0f, 0.5f * (s0 + s1));
                {
                    const float p0[3] = { xc + rx * c0, 0.0f, zc + rz * s0 }, p1[3] = { xc + rx * c1, 0.0f, zc + rz * s1 };
                    const float q0[3] = { xc + rx * c0, H, zc + rz * s0 }, q1[3] = { xc + rx * c1, H, zc + rz * s1 };
                    KeyedQuadPts(b, &ks, q0, q1, p1, p0, shade);
                }
                for (int r = 0; r + 1 < 4; ++r)
                {
                    const float ra = kRoof[r][0], ha = H + kRoof[r][1], rb = kRoof[r + 1][0], hb = H + kRoof[r + 1][1];
                    const float A0[3] = { xc + rx * ra * c0, ha, zc + rz * ra * s0 }, A1[3] = { xc + rx * ra * c1, ha, zc + rz * ra * s1 };
                    const float B0[3] = { xc + rx * rb * c0, hb, zc + rz * rb * s0 }, B1[3] = { xc + rx * rb * c1, hb, zc + rz * rb * s1 };
                    /* (its back half wears the front's thatch, mirrored: at its own keys the drawing past the drawn roof
                     * is the sea - Brennan 22:05, "tops of houses in pacificlog the backs are blue") */
                    const float tA0[3] = { A0[0], ha, zc + rz * ra * fabsf(s0) }, tA1[3] = { A1[0], ha, zc + rz * ra * fabsf(s1) };
                    const float tB0[3] = { B0[0], hb, zc + rz * rb * fabsf(s0) }, tB1[3] = { B1[0], hb, zc + rz * rb * fabsf(s1) };
                    KeyedQuadTex(b, &ks, tB0, tB1, tA1, tA0, B0, B1, A1, A0, 0.85f + 0.15f * (float)r / 3.0f);
                }
                {
                    /* the finial: a short post up from the peak */
                    const float fr = 2.5f, h0 = H + 20.0f, h1 = H + 27.0f;
                    const float f0[3] = { xc + fr * c0, h0, zc + fr * 0.6f * s0 }, f1[3] = { xc + fr * c1, h0, zc + fr * 0.6f * s1 };
                    const float g0[3] = { xc + fr * c0, h1, zc + fr * 0.6f * s0 }, g1[3] = { xc + fr * c1, h1, zc + fr * 0.6f * s1 };
                    const float top[3] = { xc, h1 + 2.0f, zc };
                    const float tri[3][3] = { { g0[0], g0[1], g0[2] }, { g1[0], g1[1], g1[2] }, { top[0], top[1], top[2] } };
                    KeyedQuadPts(b, &ks, g0, g1, f1, f0, shade);
                    EmitKeyedTri(b, &ks, tri, 1.0f);
                }
            }
            b->lighting = lighting;
        }
    }
}

/* Project QA Change 13 (Brennan 2026-12-14, Change 12 q5 pick A: Route 120's log bridge "real round logs side by side
 * with rope rails and short posts at each end"): every log bridge of the Fortree tiles (Routes 119, 120, 123 - the
 * deck's two rows, 0x2F5/0x297/0x296/0x30C/0x2EF over 0x29F/0x29E/0x314/0x2F7) - each 8 px log drawn there stands as
 * a log in the round: an octagonal half-cylinder lying north-south across the deck, its axis at the deck, its drawing
 * the drawn log's. At the bridge's ends, a short post at each side (dark wood, 10 px), and between them along both
 * edges a rope at 7 px, sagging 2 px at the middle. WJPC_LOG_BRIDGE_FLAT=1: the drawn deck alone, as before. */
extern const struct Tileset gTileset_Fortree;
/* (the deck's metatiles, found by their drawing - the drawn logs - in Routes 119 and 120: tools/voxel3ds note in the
 * commit) */
static bool LogBridgeTop(int m)
{
    return (m >= 0x210 && m <= 0x217) || m == 0x285 || m == 0x286 || m == 0x287 || m == 0x295 || m == 0x296
        || m == 0x297 || m == 0x2EF || m == 0x2F5 || m == 0x2FB || m == 0x2FC || m == 0x2FE || m == 0x30B || m == 0x30C;
}
static bool LogBridgeBottom(int m)
{
    return (m >= 0x218 && m <= 0x21F) || m == 0x28D || m == 0x28E || m == 0x28F || m == 0x29D || m == 0x29E
        || m == 0x29F || m == 0x2F7 || m == 0x303 || m == 0x304 || m == 0x306 || m == 0x313 || m == 0x314;
}

/* A square whose raised ground hovers: a log bridge, a deck on nothing (voxel_lighting.c: it still shades what is under it
 * where the land casts nothing, SunInTheSouth). */
bool VoxelMesh_DeckCell(const VoxelMapInstance *inst, int x, int y)
{
    float foot;
    int ground, wall = -1;
    unsigned sides = 0;

    if (inst->secondaryTileset == (const void *)&gTileset_Fortree)
    {
        const int m = VoxelWorld_GetMetatileId(x, y);
        if (LogBridgeTop(m) || LogBridgeBottom(m))
            return true;
    }
    return VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides) != -1 && (sides & VOXEL_RELIEF_THIN_DECK) != 0;
}

static void SolidBoxWorld(VoxelBuilder *b, float x0, float x1, float y0, float y1, float z0, float z1, VoxelSolidColor c)
{
    float u0, v0, u1, v1;
    VoxelAtlas_SolidUV(c, &u0, &v0, &u1, &v1);
    const float u = (u0 + u1) * 0.5f, v = (v0 + v1) * 0.5f;
    /* top, south, west, east, north */
    VoxelBuilder_Quad(b, &(VoxelVertex){x0, y1, z0, u, v, 1.0f}, &(VoxelVertex){x1, y1, z0, u, v, 1.0f},
                      &(VoxelVertex){x1, y1, z1, u, v, 1.0f}, &(VoxelVertex){x0, y1, z1, u, v, 1.0f});
    VoxelBuilder_Quad(b, &(VoxelVertex){x0, y1, z1, u, v, 0.8f}, &(VoxelVertex){x1, y1, z1, u, v, 0.8f},
                      &(VoxelVertex){x1, y0, z1, u, v, 0.8f}, &(VoxelVertex){x0, y0, z1, u, v, 0.8f});
    VoxelBuilder_Quad(b, &(VoxelVertex){x0, y1, z0, u, v, 0.7f}, &(VoxelVertex){x0, y1, z1, u, v, 0.7f},
                      &(VoxelVertex){x0, y0, z1, u, v, 0.7f}, &(VoxelVertex){x0, y0, z0, u, v, 0.7f});
    VoxelBuilder_Quad(b, &(VoxelVertex){x1, y1, z1, u, v, 0.7f}, &(VoxelVertex){x1, y1, z0, u, v, 0.7f},
                      &(VoxelVertex){x1, y0, z0, u, v, 0.7f}, &(VoxelVertex){x1, y0, z1, u, v, 0.7f});
    VoxelBuilder_Quad(b, &(VoxelVertex){x1, y1, z0, u, v, 0.6f}, &(VoxelVertex){x0, y1, z0, u, v, 0.6f},
                      &(VoxelVertex){x0, y0, z0, u, v, 0.6f}, &(VoxelVertex){x1, y0, z0, u, v, 0.6f});
}

static void EmitLogBridgeCell(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sFlat = -1;
    if (sFlat < 0)
        sFlat = getenv("WJPC_LOG_BRIDGE_FLAT") != NULL;
    if (sFlat || inst->indoor || inst->secondaryTileset != (const void *)&gTileset_Fortree)
        return;
    if (!LogBridgeTop(VoxelWorld_GetMetatileId(x, y)) || y + 1 >= inst->originY + inst->height
     || !LogBridgeBottom(VoxelWorld_GetMetatileId(x, y + 1)))
        return;
    {
        const float lift = VoxelRelief_CellLift(inst, x, y), shift = VoxelRelief_CellShift(inst, x, y);
        KeyedSpace ks = { inst, lift, shift, false, false };
        const float px = (float)((x - inst->originX) * 16), row0 = (float)((y - inst->originY) * 16), row1 = row0 + 32.0f;
        const float r = 4.0f;
        bool lighting = b->lighting;

        /* two logs a cell, 8 px each: a half octagon round, along the deck's two rows */
        for (int lg = 0; lg < 2; ++lg)
        {
            const float xc = px + 4.0f + 8.0f * lg;
            float ang[5] = { 180.0f, 135.0f, 90.0f, 45.0f, 0.0f };
            for (int i = 0; i < 4; ++i)
            {
                const float a0 = ang[i] * 3.14159265f / 180.0f, a1 = ang[i + 1] * 3.14159265f / 180.0f;
                const float xa = xc + r * cosf(a0), ha = r * sinf(a0), xb = xc + r * cosf(a1), hb = r * sinf(a1);
                const float shade = i == 0 || i == 3 ? 0.8f : 1.0f;
                /* (world z = the drawing's row + the height: the log shows the drawn log under it) */
                const float t1[3][3] = { { xa, ha, row0 + ha }, { xb, hb, row0 + hb }, { xb, hb, row1 + hb } };
                const float t2[3][3] = { { xa, ha, row0 + ha }, { xb, hb, row1 + hb }, { xa, ha, row1 + ha } };
                EmitKeyedTri(b, &ks, t1, shade);
                EmitKeyedTri(b, &ks, t2, shade);
            }
            /* the south end: its round face, the drawn log's end */
            for (int i = 0; i < 4; ++i)
            {
                const float a0 = ang[i] * 3.14159265f / 180.0f, a1 = ang[i + 1] * 3.14159265f / 180.0f;
                const float t[3][3] = { { xc, 0.0f, row1 }, { xc + r * cosf(a0), r * sinf(a0), row1 },
                                        { xc + r * cosf(a1), r * sinf(a1), row1 } };
                EmitKeyedTri(b, &ks, t, 0.75f);
            }
        }
        /* the ends' posts and the ropes between them */
        {
            const bool west = !LogBridgeTop(VoxelWorld_GetMetatileId(x - 1, y)), east = !LogBridgeTop(VoxelWorld_GetMetatileId(x + 1, y));
            const float ox = (float)inst->originX, oz = (float)inst->originY;
            const float hPost = 10.0f / 16.0f, hRope = 7.0f / 16.0f, t = 1.0f / 16.0f;
            const float zN = oz + (row0 + 1.0f) / 16.0f + shift, zS = oz + (row1 - 1.0f) / 16.0f + shift;
            int x0 = x, x1 = x;
            b->lighting = true;
            if (west || east)
                for (int side = 0; side < 2; ++side)
                {
                    const float pxw = ox + (px + (west ? 0.0f : 14.0f)) / 16.0f;
                    const float zz = side == 0 ? zN : zS;
                    if (west || east)
                        SolidBoxWorld(b, pxw, pxw + 2.0f / 16.0f, lift - 4.0f / 16.0f, lift + hPost, zz - t, zz + t,
                                      VOXEL_SOLID_WOOD_DARK);
                }
            /* the rope along this cell, its sag from the run's ends */
            while (LogBridgeTop(VoxelWorld_GetMetatileId(x0 - 1, y)))
                --x0;
            while (LogBridgeTop(VoxelWorld_GetMetatileId(x1 + 1, y)))
                ++x1;
            {
                const float L = (float)(x1 - x0 + 1);
                for (int seg = 0; seg < 4; ++seg)
                {
                    const float fa = ((float)(x - x0) + seg * 0.25f) / L, fb = ((float)(x - x0) + (seg + 1) * 0.25f) / L;
                    const float sa = 2.0f / 16.0f * 4.0f * fa * (1.0f - fa), sb = 2.0f / 16.0f * 4.0f * fb * (1.0f - fb);
                    const float xa = ox + (px + seg * 4.0f) / 16.0f, xb = xa + 4.0f / 16.0f;
                    const float ya = lift + hRope - (sa + sb) * 0.5f;
                    for (int side = 0; side < 2; ++side)
                    {
                        const float zz = side == 0 ? zN : zS;
                        SolidBoxWorld(b, xa, xb, ya - t * 0.5f, ya + t * 0.5f, zz - t * 0.5f, zz + t * 0.5f, VOXEL_SOLID_WOOD);
                    }
                }
            }
        }
        b->lighting = lighting;
    }
}

/* Project QA Change 13 (Brennan 2026-12-14, Change 12 q9, his pick D on the Battle Frontier's curbs: "All these look
 * horrible. Either some are raised and others aren't, some of the ground in front of them are raised needs to not be,
 * the ones under the flags are not raised at all. All should be raised by 3px" - and Slateport's, Route 110's ("All
 * curbs needs fixed"), Route 123's): every curb of the region 3 px tall, read off the game's drawing
 * (tools/voxel3ds/gen_curbs.py: its white bar and the greys round it, the curb models it replaces dropped from
 * buildings.bin). Each box a run of one or more pixel columns: its top the drawing down to the curb's last white row,
 * seen 3 px up, its front the drawn side under it (rows rTop..r1), standing where the drawing has it - the ground round
 * it flat. Emitted with the cell its run starts in. WJPC_CURBS_OFF=1: none (test aid - the models are gone). */
#include "voxel_curbs_table.h"

static void EmitCurbRow(VoxelBuilder *b, const VoxelMapInstance *inst, int x0, int x1, int y)
{
    static int sOff = -1;
    const int cy = y - inst->originY;

    if (sOff < 0)
        sOff = getenv("WJPC_CURBS_OFF") != NULL;
    if (sOff || inst->indoor)
        return;
    for (unsigned l = 0; l < sizeof(kCurbLayouts) / sizeof(kCurbLayouts[0]); ++l)
    {
        if (kCurbLayouts[l].layout != inst->layoutId)
            continue;
        for (unsigned i = 0; i < kCurbLayouts[l].count; ++i)
        {
            const CurbBox *c = &kCurbLayouts[l].boxes[i];
            const int cx = c->x0 / 16 + inst->originX;
            KeyedBox box;

            if (c->r0 / 16 != cy || cx < x0 || cx >= x1)
                continue;
            /* (on the ground as the relief lifts it: its cell's lift, and drawn as far south as it is high) */
            const float lift = VoxelRelief_CellLift(inst, cx, y), shift = VoxelRelief_CellShift(inst, cx, y);

            box.x0 = (int16_t)c->x0;
            box.x1 = (int16_t)c->x1;
            box.h0 = lift;
            box.h1 = lift + CURB_RISE_PX / 16.0f;
            box.za = (c->r0 + CURB_RISE_PX) / 16.0f + shift;
            box.zb = (c->rTop + CURB_RISE_PX) / 16.0f + shift;
            box.zKey = c->r1 / 16.0f + lift;
            if (c->r1 == c->rTop && c->r1 == c->r0)
                continue;
            box.faces = (c->r1 > c->rTop ? 1 : 0) | 4 | 8 | (c->rTop > c->r0 ? 2 : 0);
            EmitKeyedBox(b, inst, &box);
        }
        return;
    }
}

/* Project QA Change 13 (Brennan, Change 12 EverGrandeCity_03: "All hedges need to be 3D"): Ever Grande's stone
 * hedges round its flower beds, raised as the curbs are (EmitCurbRow), read off their drawing by
 * tools/voxel3ds/gen_hedges.py: each box a run of pixel columns, its top the light stones seen `rise` px up, its front
 * the dark stones drawn under them. WJPC_HEDGES_OFF=1: flat, as before. */
#include "voxel_hedges_table.h"

static void EmitHedgeRow(VoxelBuilder *b, const VoxelMapInstance *inst, int x0, int x1, int y)
{
    static int sOff = -1;
    const int cy = y - inst->originY;

    if (sOff < 0)
        sOff = getenv("WJPC_HEDGES_OFF") != NULL;
    if (sOff || inst->indoor)
        return;
    for (unsigned l = 0; l < sizeof(kHedgeLayouts) / sizeof(kHedgeLayouts[0]); ++l)
    {
        if (kHedgeLayouts[l].layout != inst->layoutId)
            continue;
        for (unsigned i = 0; i < kHedgeLayouts[l].count; ++i)
        {
            const HedgeBox *c = &kHedgeLayouts[l].boxes[i];
            const int cx = c->x0 / 16 + inst->originX;
            KeyedBox box;

            if (c->r0 / 16 != cy || cx < x0 || cx >= x1)
                continue;
            const float lift = VoxelRelief_CellLift(inst, cx, y), shift = VoxelRelief_CellShift(inst, cx, y);

            box.x0 = (int16_t)c->x0;
            box.x1 = (int16_t)c->x1;
            box.h0 = lift;
            box.h1 = lift + c->rise / 16.0f;
            box.za = (c->r0 + c->rise) / 16.0f + shift;
            box.zb = (c->rTop + c->rise) / 16.0f + shift;
            box.zKey = (c->r1 > c->rTop ? c->r1 : c->rTop + c->rise) / 16.0f + lift;
            if (c->r1 == c->rTop && c->rTop == c->r0)
                continue;
            box.faces = (c->r1 > c->rTop ? 1 : 0) | 4 | 8 | (c->rTop > c->r0 ? 2 : 0);
            EmitKeyedBox(b, inst, &box);
        }
        return;
    }
}

/* Project QA Change 14 (Brennan, Route 104's dock: "the bridge needs to be hovering over the water, no water cells should be
 * up with the bridge, try making the bridge hover and ramps on either end and make it look like a bridge with like rope
 * and posts"): a plank bridge built board by board over the water it crosses - each board of the game's drawing its own
 * 2.5 px thick plank, the water seen between them, two beams under it, a ramp down to the shore at each end. How high it
 * stands is the relief's (tools/voxel3ds/route104_bridge_relief.py), which whoever walks on it follows. The water under it
 * lies at the map's own level, drawn as the water beside it. WJPC_PLANK_BRIDGE_OFF=1: the relief's drawing, as before. */
typedef struct
{
    uint16_t layout;
    uint8_t x0, y0, x1, y1;     /* its squares */
    bool across;                /* walked west to east: its boards lie north to south, over two rows */
    int8_t shoreRow;            /* the row whose water has the shore's edge drawn in it (General 0x0B1), -1 none */
} PlankBridge;
static const PlankBridge kPlankBridges[] = {
    { 20, 24, 9, 25, 16, false, 9 }, { 20, 26, 15, 29, 16, true, -1 }, { 20, 30, 15, 31, 21, false, -1 },
};

static const PlankBridge *PlankBridgeAt(const VoxelMapInstance *inst, int x, int y)
{
    static int sOff = -1;
    const int lx = x - inst->originX, ly = y - inst->originY;

    if (sOff < 0)
        sOff = getenv("WJPC_PLANK_BRIDGE_OFF") != NULL;
    for (unsigned i = 0; !sOff && i < sizeof(kPlankBridges) / sizeof(kPlankBridges[0]); ++i)
        if (kPlankBridges[i].layout == inst->layoutId && lx >= kPlankBridges[i].x0 && lx <= kPlankBridges[i].x1
         && ly >= kPlankBridges[i].y0 && ly <= kPlankBridges[i].y1)
            return &kPlankBridges[i];
    return NULL;
}

/* the deck's height at row `z` (cells, world) of column x, from the relief: level across, straight from row to row */
static float PlankHeight(const VoxelMapInstance *inst, int x, int y, float z)
{
    const int16_t *g = VoxelRelief_Cell(inst, x, y);
    const int n = VOXEL_RELIEF_SIDE - 1;

    return g == NULL ? 0.0f : (g[0] + (g[n * VOXEL_RELIEF_SIDE] - g[0]) * (z - (float)y)) / 16.0f;
}

/* a beam x0..x1 from row za (its top at ha) to row zb (hb), `thick` deep: top, west, east and south sides */
static void EmitBeam(VoxelBuilder *b, float x0, float x1, float za, float ha, float zb, float hb, float thick, VoxelSolidColor c)
{
    float u0, v0, u1, v1;

    VoxelAtlas_SolidUV(c, &u0, &v0, &u1, &v1);
    const float u = (u0 + u1) * 0.5f, v = (v0 + v1) * 0.5f, wa = za + ha, wb = zb + hb;

    VoxelBuilder_Quad(b, &(VoxelVertex){ x0, ha, wa, u, v, 0.9f }, &(VoxelVertex){ x1, ha, wa, u, v, 0.9f },
                      &(VoxelVertex){ x1, hb, wb, u, v, 0.9f }, &(VoxelVertex){ x0, hb, wb, u, v, 0.9f });
    VoxelBuilder_Quad(b, &(VoxelVertex){ x0, ha, wa, u, v, 0.7f }, &(VoxelVertex){ x0, hb, wb, u, v, 0.7f },
                      &(VoxelVertex){ x0, hb - thick, wb, u, v, 0.7f }, &(VoxelVertex){ x0, ha - thick, wa, u, v, 0.7f });
    VoxelBuilder_Quad(b, &(VoxelVertex){ x1, hb, wb, u, v, 0.7f }, &(VoxelVertex){ x1, ha, wa, u, v, 0.7f },
                      &(VoxelVertex){ x1, ha - thick, wa, u, v, 0.7f }, &(VoxelVertex){ x1, hb - thick, wb, u, v, 0.7f });
    VoxelBuilder_Quad(b, &(VoxelVertex){ x0, hb, wb, u, v, 0.8f }, &(VoxelVertex){ x1, hb, wb, u, v, 0.8f },
                      &(VoxelVertex){ x1, hb - thick, wb, u, v, 0.8f }, &(VoxelVertex){ x0, hb - thick, wb, u, v, 0.8f });
}

static bool EmitPlankBridgeCell(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    const PlankBridge *p = PlankBridgeAt(inst, x, y);
    const float thick = 2.5f / 16.0f, beam = 2.0f / 16.0f, px = 1.0f / 16.0f;
    float u0, v0, u1, v1;
    int water;

    if (p == NULL)
        return false;
    /* the water under it: the Rustboro set's, whose eight drawings run on diagonally over the lake */
    water = y - inst->originY == p->shoreRow ? 0x0B1 : 0x208 + ((y - inst->originY + 2 - (x - inst->originX)) & 7);
    if (!MetatileUV(b, water, &u0, &v0, &u1, &v1))
        return false;
    VoxelMesh_Top(b, (float)x, (float)y, 0.0f, 0.0f, u0, v0, u1, v1, SHADE_TOP);
    if (!MetatileUV(b, VoxelWorld_GetMetatileId(x, y), &u0, &v0, &u1, &v1))
        return true;
#define PU(q) (u0 + (u1 - u0) * (q) / 16.0f)
#define PV(q) (v0 + (v1 - v0) * (q) / 16.0f)
    if (!p->across)
    {
        const bool west = x - inst->originX == p->x0, east = x - inst->originX == p->x1;
        const float hN = PlankHeight(inst, x, y, (float)y), hS = PlankHeight(inst, x, y, y + 1.0f);

        for (int k = 0; k < 2; ++k)
        {
            const float za = y + 0.5f * k, zb = za + 6.0f * px, r0 = 8.0f * k, r1 = r0 + 6.0f;
            const float ha = PlankHeight(inst, x, y, za), hb = PlankHeight(inst, x, y, zb);

            VoxelBuilder_Quad(b, &(VoxelVertex){ (float)x, ha, za + ha, u0, PV(r0), SHADE_TOP },
                              &(VoxelVertex){ x + 1.0f, ha, za + ha, u1, PV(r0), SHADE_TOP },
                              &(VoxelVertex){ x + 1.0f, hb, zb + hb, u1, PV(r1), SHADE_TOP },
                              &(VoxelVertex){ (float)x, hb, zb + hb, u0, PV(r1), SHADE_TOP });
            VoxelBuilder_Quad(b, &(VoxelVertex){ (float)x, hb, zb + hb, u0, PV(r1 - 0.9f), 0.7f },
                              &(VoxelVertex){ x + 1.0f, hb, zb + hb, u1, PV(r1 - 0.9f), 0.7f },
                              &(VoxelVertex){ x + 1.0f, hb - thick, zb + hb, u1, PV(r1 - 0.1f), 0.7f },
                              &(VoxelVertex){ (float)x, hb - thick, zb + hb, u0, PV(r1 - 0.1f), 0.7f });
            if (west)
                VoxelBuilder_Quad(b, &(VoxelVertex){ (float)x, ha, za + ha, PU(1.1f), PV(r0 + 1), 0.75f },
                                  &(VoxelVertex){ (float)x, hb, zb + hb, PU(1.1f), PV(r1), 0.75f },
                                  &(VoxelVertex){ (float)x, hb - thick, zb + hb, PU(1.9f), PV(r1), 0.75f },
                                  &(VoxelVertex){ (float)x, ha - thick, za + ha, PU(1.9f), PV(r0 + 1), 0.75f });
            if (east)
                VoxelBuilder_Quad(b, &(VoxelVertex){ x + 1.0f, hb, zb + hb, PU(15.1f), PV(r1), 0.75f },
                                  &(VoxelVertex){ x + 1.0f, ha, za + ha, PU(15.1f), PV(r0 + 1), 0.75f },
                                  &(VoxelVertex){ x + 1.0f, ha - thick, za + ha, PU(15.9f), PV(r0 + 1), 0.75f },
                                  &(VoxelVertex){ x + 1.0f, hb - thick, zb + hb, PU(15.9f), PV(r1), 0.75f });
        }
        if (west)
            EmitBeam(b, x + 3 * px, x + 5 * px, (float)y, hN - thick, y + 1.0f, hS - thick, beam, VOXEL_SOLID_WOOD_DARK);
        if (east)
            EmitBeam(b, x + 11 * px, x + 13 * px, (float)y, hN - thick, y + 1.0f, hS - thick, beam, VOXEL_SOLID_WOOD_DARK);
    }
    else
    {
        const bool first = y - inst->originY == p->y0, last = y - inst->originY == p->y1;
        const float h = PlankHeight(inst, x, y, (float)y), r0 = first ? 1.0f : 0.0f, r1 = last ? 15.0f : 16.0f;
        const float za = y + r0 * px + h, zb = y + r1 * px + h;

        for (int k = 0; k < 2; ++k)
        {
            const float xa = x + 0.5f * k, xb = xa + 6.0f * px, c0 = 8.0f * k, c1 = c0 + 6.0f;

            VoxelBuilder_Quad(b, &(VoxelVertex){ xa, h, za, PU(c0), PV(r0), SHADE_TOP }, &(VoxelVertex){ xb, h, za, PU(c1), PV(r0), SHADE_TOP },
                              &(VoxelVertex){ xb, h, zb, PU(c1), PV(r1), SHADE_TOP }, &(VoxelVertex){ xa, h, zb, PU(c0), PV(r1), SHADE_TOP });
            VoxelBuilder_Quad(b, &(VoxelVertex){ xa, h, za, PU(c0 + 1.1f), PV(r0 + 1), 0.75f }, &(VoxelVertex){ xa, h, zb, PU(c0 + 1.1f), PV(r1), 0.75f },
                              &(VoxelVertex){ xa, h - thick, zb, PU(c0 + 1.9f), PV(r1), 0.75f }, &(VoxelVertex){ xa, h - thick, za, PU(c0 + 1.9f), PV(r0 + 1), 0.75f });
            VoxelBuilder_Quad(b, &(VoxelVertex){ xb, h, zb, PU(c1 - 0.9f), PV(r1), 0.75f }, &(VoxelVertex){ xb, h, za, PU(c1 - 0.9f), PV(r0 + 1), 0.75f },
                              &(VoxelVertex){ xb, h - thick, za, PU(c1 - 0.1f), PV(r0 + 1), 0.75f }, &(VoxelVertex){ xb, h - thick, zb, PU(c1 - 0.1f), PV(r1), 0.75f });
            if (last)
                VoxelBuilder_Quad(b, &(VoxelVertex){ xa, h, zb, PU(c0), PV(r1 - 1.9f), 0.7f }, &(VoxelVertex){ xb, h, zb, PU(c1), PV(r1 - 1.9f), 0.7f },
                                  &(VoxelVertex){ xb, h - thick, zb, PU(c1), PV(r1 - 1.1f), 0.7f }, &(VoxelVertex){ xa, h - thick, zb, PU(c0), PV(r1 - 1.1f), 0.7f });
        }
        /* (its beams run along it, just in from the boards' ends) */
        {
            const float q = first ? y + 4 * px : y + 10 * px;

            EmitBeam(b, (float)x, x + 1.0f, q, h - thick, q + 2 * px, h - thick, beam, VOXEL_SOLID_WOOD_DARK);
        }
    }
#undef PU
#undef PV
    return true;
}

/* ... and its posts, standing in the water, with a rope from one to the next, a little slack (Route 114's bridge too:
 * "this looks fine, try adding posts and ropes"). In the map's pixels; `more`: a rope goes on to the next post here.
 * WJPC_BRIDGE_ROPES_OFF=1: none. */
static void EmitBridgeRopes(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static const struct { uint16_t layout; int16_t x, y; bool more; } kPosts[] = {
        /* Route 104: along the west and south side, then along the east and north side */
        { 20, 385, 152, true }, { 20, 385, 192, true }, { 20, 385, 230, true }, { 20, 385, 270, true },
        { 20, 417, 270, true }, { 20, 449, 270, true }, { 20, 481, 270, true }, { 20, 481, 308, true },
        { 20, 481, 348, false },
        { 20, 415, 152, true }, { 20, 415, 196, true }, { 20, 415, 241, true }, { 20, 447, 241, true },
        { 20, 479, 241, true }, { 20, 511, 241, true }, { 20, 511, 277, true }, { 20, 511, 312, true }, { 20, 511, 348, false },
        /* Route 114 */
        { 30, 306, 342, true }, { 30, 306, 386, true }, { 30, 306, 430, true }, { 30, 306, 474, true }, { 30, 306, 538, false },
        { 30, 366, 342, true }, { 30, 366, 386, true }, { 30, 366, 430, true }, { 30, 366, 474, true }, { 30, 366, 538, false },
    };
    static int sOff = -1;
    const float px = 1.0f / 16.0f, t = 0.5f * px;

    if (sOff < 0)
        sOff = getenv("WJPC_BRIDGE_ROPES_OFF") != NULL;
    if (sOff || (inst->layoutId != 20 && inst->layoutId != 30))
        return;
    for (unsigned i = 0; i < sizeof(kPosts) / sizeof(kPosts[0]); ++i)
    {
        float h[2], wx[2], wz[2];

        if (kPosts[i].layout != inst->layoutId || kPosts[i].x / 16 != x - inst->originX || kPosts[i].y / 16 != y - inst->originY)
            continue;
        for (int e = 0; e < (kPosts[i].more ? 2 : 1); ++e)
        {
            const int cx = inst->originX + kPosts[i + e].x / 16, cy = inst->originY + kPosts[i + e].y / 16;

            h[e] = PlankHeight(inst, cx, cy, inst->originY + kPosts[i + e].y * px);
            wx[e] = inst->originX + kPosts[i + e].x * px;
            wz[e] = inst->originY + kPosts[i + e].y * px + h[e];
        }
        SolidBoxWorld(b, wx[0] - px, wx[0] + px, (inst->layoutId == 30 ? 2.0f : 0.0f) - 4 * px, h[0] + 9 * px, wz[0] - px, wz[0] + px,
                      VOXEL_SOLID_WOOD_DARK);
        if (!kPosts[i].more)
            continue;
        {
            const float len = fabsf(wx[1] - wx[0]) + fabsf(wz[1] - wz[0]);
            const int segs = (int)ceilf(len * 4.0f);

            for (int k = 0; k < segs; ++k)
            {
                const float fa = k / (float)segs, fb = (k + 1) / (float)segs, f = (fa + fb) * 0.5f;
                const float ya = h[0] + (h[1] - h[0]) * f + 7.5f * px - 2.5f * px * 4.0f * f * (1.0f - f);
                const float xa = wx[0] + (wx[1] - wx[0]) * fa, xb = wx[0] + (wx[1] - wx[0]) * fb;
                const float za = wz[0] + (wz[1] - wz[0]) * fa, zb = wz[0] + (wz[1] - wz[0]) * fb;

                SolidBoxWorld(b, fminf(xa, xb) - t, fmaxf(xa, xb) + t, ya - t, ya + t, fminf(za, zb) - t, fmaxf(za, zb) + t, VOXEL_SOLID_WOOD);
            }
        }
    }
}

static void EmitWalkwayRail(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sFlat = -1;
    static float sH = -1.0f;
    extern const struct Tileset gTileset_General;
    int m, south;
    KeyedBox box;

    if (sFlat < 0)
    {
        sFlat = getenv("WJPC_WALKWAY_RAIL_FLAT") != NULL;
        sH = getenv("WJPC_WALKWAY_RAIL_H") ? (float)atof(getenv("WJPC_WALKWAY_RAIL_H")) : 8.0f;
    }
    if (sFlat || inst->indoor || inst->primaryTileset != (const void *)&gTileset_General)
        return;
    m = VoxelWorld_GetMetatileId(x, y);
    if (m != 0x045 && m != 0x047)
        return;
    if (VoxelRelief_Cell(inst, x, y) != NULL)   /* (only on flat ground: every walkway's is) */
        return;
    /* Project QA Change 13 (Brennan 22:05, red boxes on Route 123's pier and Slateport's canal corner): where the
     * curb table raises the curbs (EmitCurbRow, every curb 3 px), the 8 px rail stood inside them too - its side a
     * dark wedge past the curb's end, a second box in its corner. The curb is the curb there. */
    for (unsigned l = 0; l < sizeof(kCurbLayouts) / sizeof(kCurbLayouts[0]); ++l)
        if (kCurbLayouts[l].layout == inst->layoutId && getenv("WJPC_CURBS_OFF") == NULL)
            return;
    south = y + 1 < inst->originY + inst->height ? VoxelWorld_GetMetatileId(x, y + 1) : -1;
    box.x0 = (int16_t)((x - inst->originX) * 16 + (m == 0x045 ? 0 : 8));
    box.x1 = (int16_t)(box.x0 + 8);
    box.h0 = 0.0f;
    box.h1 = sH / 16.0f;
    box.za = (float)(y - inst->originY) + box.h1;
    box.zb = box.za + 1.0f;
    box.zKey = 0.0f;
    box.faces = 2 | 4 | 8 | (south != m ? 1 : 0);
    EmitKeyedBox(b, inst, &box);
}


static void EmitHillRails(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                          float u0, float v0, float u1, float v1)
{
    const HillRail *r = HillRailOf(VoxelWorld_GetMetatileId(x, y));
    int px = (x - inst->originX) * 16;
    float cy = (float)(y - inst->originY);

    EmitHillFloor(b, inst, x, y, u0, v0, u1, v1);
    if (r == NULL)
        return;
    for (int k = 0; k < 4; ++k)
    {
        int kind = r->q[k] & 0x0F, flip = (r->q[k] >> 4) & 1;
        int qx = px + (k & 1) * 8;
        float qy = cy + (k >> 1) * 0.5f;
        KeyedBox box;

        if (kind == 0)
            continue;
        /* across: the whole quarter (a run across), or the 5 columns the bar is drawn in (down, a corner) */
        box.x0 = (int16_t)(kind == 1 ? qx : flip ? qx + 3 : qx);
        box.x1 = (int16_t)(kind == 1 ? qx + 8 : flip ? qx + 8 : qx + 5);
        /* deep: its top the quarter's rows 0-4 seen 3 px up, its front at the quarter's foot (a run down: all 8
         * rows on its top, its front where the next quarter's starts) */
        box.za = qy + 3.0f / 16.0f;
        box.zb = qy + (kind == 3 ? 11.0f : 8.0f) / 16.0f;
        box.h0 = 0.0f;
        box.h1 = 3.0f / 16.0f;
        box.zKey = 0.0f;
        box.faces = 1 | 2 | 4 | 8;
        EmitKeyedBox(b, inst, &box);
    }
}

/* a cell of a room's back wall, stood upright at the wall's foot (row `rows`): its drawing's rows as they rise */
static void EmitStandingWall(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, float rows,
                             float u0, float v0, float u1, float v1)
{
    if (DebugSkipEmit("EmitStandingWall"))
        return;
    float foot = (float)inst->originY + rows, r = (float)(y - inst->originY);
    float top = rows - r, bot = rows - r - 1.0f;
    bool lighting = b->lighting;

    b->lighting = false;
    if (EmitHoledWallQuad(b, inst, x, top, bot, foot, u0, v0, u1, v1, 1.0f))
    {
        b->lighting = lighting;
        return;
    }
    VoxelBuilder_Quad(b, &(VoxelVertex){ (float)x, top, foot, u0, v0, 1.0f },
                      &(VoxelVertex){ (float)x + 1, top, foot, u1, v0, 1.0f },
                      &(VoxelVertex){ (float)x + 1, bot, foot, u1, v1, 1.0f },
                      &(VoxelVertex){ (float)x, bot, foot, u0, v1, 1.0f });
    b->lighting = lighting;
}

static void EmitRaisedBlock(VoxelBuilder *b, int x, int y, float h, float u0, float v0, float u1, float v1)
{
    const float z0 = (float)y, z1 = (float)y + 1.0f;
    const float q0 = z0, q1 = z1;  /* the drawing's rows: screen keys z0 .. z1 */
    VoxelVertex p[4];
    bool lighting = b->lighting;
    float du = (u1 - u0) / 32.0f;

    b->lighting = false;
    /* top, set back by its height */
    StairVertex(&p[0], x, h, z0 + h, u0, q0, q1, v0, v1, 1.0f);
    StairVertex(&p[1], x + 1, h, z0 + h, u1, q0, q1, v0, v1, 1.0f);
    StairVertex(&p[2], x + 1, h, z1, u1, q0, q1, v0, v1, 1.0f);
    StairVertex(&p[3], x, h, z1, u0, q0, q1, v0, v1, 1.0f);
    VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
    /* front */
    StairVertex(&p[0], x, h, z1, u0, q0, q1, v0, v1, 0.92f);
    StairVertex(&p[1], x + 1, h, z1, u1, q0, q1, v0, v1, 0.92f);
    StairVertex(&p[2], x + 1, 0.0f, z1, u1, q0, q1, v0, v1, 0.92f);
    StairVertex(&p[3], x, 0.0f, z1, u0, q0, q1, v0, v1, 0.92f);
    VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
    /* the sides, in the drawing's edge columns */
    for (int e = 0; e < 2; ++e)
    {
        float sx = (float)(x + e), su = e == 0 ? u0 + du : u1 - du;

        StairVertex(&p[0], sx, h, z0 + h, su, q0, q1, v0, v1, 0.78f);
        StairVertex(&p[1], sx, h, z1, su, q0, q1, v0, v1, 0.78f);
        StairVertex(&p[2], sx, 0.0f, z1, su, q0, q1, v0, v1, 0.78f);
        StairVertex(&p[3], sx, 0.0f, z0 + h, su, q0, q1, v0, v1, 0.78f);
        VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
    }
    b->lighting = lighting;
}

/* A vertex of a model laid on the drawing by the 45-degree screen key (z - h), in a cell's own pixels (px, pz from its
 * north-west corner, h up): q = pz - h rows into the cell; above its top (q < 0), the cell north of it (`n`). */
typedef struct
{
    float u0, v0, u1, v1;      /* the cell's drawing */
    float nu0, nv0, nu1, nv1;  /* the drawing north of it */
    int x, y;
} KeyedCell;

static void KeyedVertex(VoxelVertex *v, const KeyedCell *c, float px, float h, float pz, bool north, float shade)
{
    float q = pz - h + (north ? 16.0f : 0.0f), t = px / 16.0f;

    q = q < 0.0f ? 0.0f : q > 16.0f ? 16.0f : q;
    if (north)
        *v = (VoxelVertex){ c->x + px / 16.0f, h / 16.0f, c->y + pz / 16.0f, c->nu0 + (c->nu1 - c->nu0) * t,
                            c->nv0 + (c->nv1 - c->nv0) * q / 16.0f, shade + 4.0f };
    else
        *v = (VoxelVertex){ c->x + px / 16.0f, h / 16.0f, c->y + pz / 16.0f, c->u0 + (c->u1 - c->u0) * t,
                            c->v0 + (c->v1 - c->v0) * q / 16.0f, shade + 4.0f };
}

/* a convex polygon (cell pixels: x, z at height h, flat), cut along the line where q = 0 (z = h): each part from its
 * own cell's drawing */
static void EmitKeyedFlat(VoxelBuilder *b, const KeyedCell *c, const float (*pt)[2], int n, float h, float shade)
{
    for (int side = 0; side < 2; ++side)
    {
        float out[40][2];
        int m = 0;

        for (int i = 0; i < n && m < 38; ++i)
        {
            const float *a = pt[i], *e = pt[(i + 1) % n];
            bool ina = side == 0 ? a[1] >= h : a[1] < h, ine = side == 0 ? e[1] >= h : e[1] < h;

            if (ina)
            {
                out[m][0] = a[0]; out[m][1] = a[1]; ++m;
            }
            if (ina != ine)
            {
                float t = (h - a[1]) / (e[1] - a[1]);

                out[m][0] = a[0] + (e[0] - a[0]) * t; out[m][1] = h; ++m;
            }
        }
        for (int i = 1; i + 1 < m; ++i)
        {
            VoxelVertex p[3];

            KeyedVertex(&p[0], c, out[0][0], h, out[0][1], side == 1, shade);
            KeyedVertex(&p[1], c, out[i][0], h, out[i][1], side == 1, shade);
            KeyedVertex(&p[2], c, out[i + 1][0], h, out[i + 1][1], side == 1, shade);
            VoxelBuilder_Tri(b, &p[0], &p[1], &p[2]);
        }
    }
}

/* an upright face from (xa, za) to (xe, ze), 0..H high, cut where q = 0 (h = z) */
static void EmitKeyedSide(VoxelBuilder *b, const KeyedCell *c, float xa, float za, float xe, float ze, float H,
                          float shade)
{
    if (DebugSkipEmit("EmitKeyedSide"))
        return;
    float sa = za < 0.0f ? 0.0f : za > H ? H : za, se = ze < 0.0f ? 0.0f : ze > H ? H : ze;
    VoxelVertex p[4];

    if (sa > 0.0f || se > 0.0f)
    {
        KeyedVertex(&p[0], c, xa, sa, za, false, shade);
        KeyedVertex(&p[1], c, xe, se, ze, false, shade);
        KeyedVertex(&p[2], c, xe, 0.0f, ze, false, shade);
        KeyedVertex(&p[3], c, xa, 0.0f, za, false, shade);
        VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
    }
    if (sa < H || se < H)
    {
        KeyedVertex(&p[0], c, xa, H, za, true, shade);
        KeyedVertex(&p[1], c, xe, H, ze, true, shade);
        KeyedVertex(&p[2], c, xe, se, ze, true, shade);
        KeyedVertex(&p[3], c, xa, sa, za, true, shade);
        VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
    }
}

/* the floor under a stone or a pillar: the plain floor of its colours, else a walkable neighbour's drawing (the
 * floors are one pattern), else its own */
static void EmitHillFloor(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                          float u0, float v0, float u1, float v1)
{
    static const int8_t d[4][2] = { { 0, 1 }, { -1, 0 }, { 1, 0 }, { 0, -1 } };
    bool lighting = b->lighting;
    int plain = HillPlainFloor(VoxelWorld_GetMetatileId(x, y));

    for (int k = plain >= 0 && MetatileUV(b, plain, &u0, &v0, &u1, &v1) ? 4 : 0; k < 4; ++k)
    {
        int nx = x + d[k][0], ny = y + d[k][1], m;
        float h;

        if (nx < inst->originX || ny < inst->originY || nx >= inst->originX + inst->width
         || ny >= inst->originY + inst->height || VoxelWorld_GetCollision(nx, ny) != 0
         || RaisedBlockCell(inst, nx, ny, &h) != 0)
            continue;
        m = VoxelWorld_GetMetatileId(nx, ny);
        if (MetatileUV(b, m, &u0, &v0, &u1, &v1))
            break;
    }
    b->lighting = false;
    VoxelBuilder_Quad(b, &(VoxelVertex){ (float)x, 0.0f, (float)y, u0, v0, 5.0f },
                      &(VoxelVertex){ (float)x + 1, 0.0f, (float)y, u1, v0, 5.0f },
                      &(VoxelVertex){ (float)x + 1, 0.0f, (float)y + 1, u1, v1, 5.0f },
                      &(VoxelVertex){ (float)x, 0.0f, (float)y + 1, u0, v1, 5.0f });
    b->lighting = lighting;
}

/* A stone: the drawing's hexagon is a block turned 45 degrees - its top's corners at rows 3 (west, east) and 7
 * (front), its upright edges 6.5 px - so a prism on that plan, each point showing the drawing's pixel at its screen
 * key: from the game's camera, the drawing. */
static void EmitHillStone(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                          float u0, float v0, float u1, float v1)
{
    static const float plan[4][2] = { { 8.0f, 6.5f }, { 15.0f, 9.5f }, { 8.0f, 13.5f }, { 1.0f, 9.5f } };
    static const float shade[4] = { 0.8f, 0.94f, 1.0f, 0.8f };
    const float H = 6.5f;
    KeyedCell c = { u0, v0, u1, v1, u0, v0, u1, v1, x, y };
    bool lighting = b->lighting;

    EmitHillFloor(b, inst, x, y, u0, v0, u1, v1);
    b->lighting = false;
    EmitKeyedFlat(b, &c, plan, 4, H, 1.0f);
    for (int i = 0; i < 4; ++i)
    {
        const float *a = plan[(i + 1) % 4], *e = plan[i];   /* (wound as a front face: west to east seen from out) */

        EmitKeyedSide(b, &c, a[0], a[1], e[0], e[1], H, shade[i]);
    }
    b->lighting = lighting;
}

/* A pillar: the drawing's round column - its foot's front at row 13 of its cell, its top's back at row 8 of the cell
 * above, 14 px across - an upright cylinder 12 px tall on an oval 14 x 9 px (the drawing's rounds: from the game's
 * camera, the drawing), its top and its upper side from the cap drawn above it. */
static void EmitHillPillar(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                           float u0, float v0, float u1, float v1)
{
    enum { SEGS = 20 };
    const float H = 12.0f, cx = 8.0f, cz = 8.5f, rx = 7.0f, rz = 4.5f;
    KeyedCell c = { u0, v0, u1, v1, u0, v0, u1, v1, x, y };
    float ring[SEGS][2];
    bool lighting = b->lighting;

    if (y > inst->originY)
        MetatileUV(b, VoxelWorld_GetMetatileId(x, y - 1), &c.nu0, &c.nv0, &c.nu1, &c.nv1);
    EmitHillFloor(b, inst, x, y, u0, v0, u1, v1);
    b->lighting = false;
    for (int i = 0; i < SEGS; ++i)
    {
        float a = 6.2831853f * (float)i / SEGS;

        ring[i][0] = cx + rx * cosf(a);
        ring[i][1] = cz + rz * sinf(a);
    }
    EmitKeyedFlat(b, &c, (const float (*)[2])ring, SEGS, H, 1.0f);
    for (int i = 0; i < SEGS; ++i)
    {
        const float *a = ring[(i + 1) % SEGS], *e = ring[i];  /* (wound as the stone's sides) */
        float sh = (a[1] + e[1]) * 0.5f > cz ? 1.0f : 0.84f;

        EmitKeyedSide(b, &c, a[0], a[1], e[0], e[1], H, sh);
    }
    b->lighting = lighting;
}

/* A cell of a Trainer Hill floor's back wall (HillWallColumn): above its column's rise, its drawing lies on the
 * wall's top, set back by its height (as the game's camera sees a top); in the rise, it stands upright on the foot.
 * The column's sides where its neighbour's wall is shorter or stands further north are its foot's edge columns. */
static void EmitHillWall(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                         float u0, float v0, float u1, float v1)
{
    if (DebugSkipEmit("EmitHillWall"))
        return;
    int col = x - inst->originX, r = y - inst->originY, foot, rise;
    bool lighting = b->lighting;

    if (!HillWallColumn(inst, col, &foot, &rise))
        return;
    b->lighting = false;
    if (r < foot - rise)
    {
        /* Brennan 2026-11-24 18:19 (Trainer Hill: "what is the middle part it looks out of place and odd. the walls
         * should be 3D"): the middle block's top (the black well and its white rim, columns 4-10) lay at two heights
         * - lower over the stairs' alcove - with the dark sides of the higher parts standing round it like a pit.
         * It lies at one height, the block's (2 rows), over the alcove too: one solid block, the stairs set in its
         * front. WJPC_TRAINER_HILL_WELL_OLD=1: as N44. */
        static int sOld = -1;
        int topRise = rise;

        if (sOld < 0)
            sOld = getenv("WJPC_TRAINER_HILL_WELL_OLD") != NULL;
        if (!sOld && col >= 4 && col <= 10)
            topRise = 2;
        float z0 = (float)y + topRise, z1 = z0 + 1.0f, h = (float)topRise;

        VoxelBuilder_Quad(b, &(VoxelVertex){ (float)x, h, z0, u0, v0, 5.0f },
                          &(VoxelVertex){ (float)x + 1, h, z0, u1, v0, 5.0f },
                          &(VoxelVertex){ (float)x + 1, h, z1, u1, v1, 5.0f },
                          &(VoxelVertex){ (float)x, h, z1, u0, v1, 5.0f });
        b->lighting = lighting;
        return;
    }
    {
        float zf = (float)inst->originY + foot, top = (float)(foot - r), bot = top - 1.0f;

        if (!EmitHoledWallQuad(b, inst, x, top, bot, zf, u0, v0, u1, v1, 5.0f))
            VoxelBuilder_Quad(b, &(VoxelVertex){ (float)x, top, zf, u0, v0, 5.0f },
                              &(VoxelVertex){ (float)x + 1, top, zf, u1, v0, 5.0f },
                              &(VoxelVertex){ (float)x + 1, bot, zf, u1, v1, 5.0f },
                              &(VoxelVertex){ (float)x, bot, zf, u0, v1, 5.0f });
        /* its sides, this row's band of them (h bot..top): where the neighbour's wall does not stand */
        for (int e = 0; e < 2; ++e)
        {
            int nf = 0, nr = 0;
            float sx = (float)(x + e), su = e == 0 ? u0 + (u1 - u0) / 32.0f : u1 - (u1 - u0) / 32.0f;
            float zc0 = (float)inst->originY + rise, zc1 = zf, cuts[4][2];
            int n = 0;

            if (!HillWallColumn(inst, col + (e == 0 ? -1 : 1), &nf, &nr))
                nf = nr = 0;
            if (zc1 <= zc0)
                continue;
            if (nr < bot + 1.0f - 0.01f || nr == 0)
            {
                /* the neighbour's wall is lower than this band: the whole side shows */
                cuts[n][0] = zc0; cuts[n][1] = zc1; ++n;
            }
            else
            {
                float a = (float)inst->originY + nr, z = (float)inst->originY + nf;   /* its span: a .. z */

                if (zc0 < a)
                {
                    cuts[n][0] = zc0; cuts[n][1] = a < zc1 ? a : zc1; ++n;
                }
                if (z < zc1)
                {
                    cuts[n][0] = z > zc0 ? z : zc0; cuts[n][1] = zc1; ++n;
                }
            }
            for (int k = 0; k < n; ++k)
            {
                float za = cuts[k][0], zb = cuts[k][1];

                if (zb - za < 0.01f)
                    continue;
                if (e == 0)
                    VoxelBuilder_Quad(b, &(VoxelVertex){ sx, top, za, su, v0, 4.8f },
                                      &(VoxelVertex){ sx, top, zb, su, v0, 4.8f },
                                      &(VoxelVertex){ sx, bot, zb, su, v1, 4.8f },
                                      &(VoxelVertex){ sx, bot, za, su, v1, 4.8f });
                else
                    VoxelBuilder_Quad(b, &(VoxelVertex){ sx, top, zb, su, v0, 4.8f },
                                      &(VoxelVertex){ sx, top, za, su, v0, 4.8f },
                                      &(VoxelVertex){ sx, bot, za, su, v1, 4.8f },
                                      &(VoxelVertex){ sx, bot, zb, su, v1, 4.8f });
            }
        }
    }
    b->lighting = lighting;
}

/* Brennan 2026-11-24 18:19 (Birth Island's peak: "mountain looks green here"): the cells its trees' crowns are drawn
 * on (Dewford's big tree: its top two rows) lay that drawing on the ground under the 3D trees (N48) - a green ghost of
 * the crown below the peak's tree. They lie as plain grass (the trunk's row, with its shadow, as drawn).
 * WJPC_BIRTH_TREES_FLAT=1: as drawn. */
static int BirthTreeGround(const VoxelMapInstance *inst, int x, int y, int art)
{
    static const uint16_t sCrown[] = { 0x328, 0x329, 0x32A, 0x330, 0x331, 0x332, 0x32B, 0x32C, 0x32D, 0x32E, 0x333,
        0x334, 0x335, 0x336, 0x32F, 0x340, 0x337, 0x348 };
    int m;

    /* Project QA Change 13 (Brennan, Change 12 Route120_13 gap box 0: "this should not be in the water should be a
     * straight line down with the rest"): Route 120's last row (99) carries two land tiles at its south-east corner
     * (0x0CB, 0x0D3: the corner of the shore it shares with Route 121 below). In 3D they stuck out into the lake past
     * the shore's diagonal. They lie as the lake and the shore's edge, the shore one straight line down.
     * WJPC_R120_CORNER_DRAWN=1: as drawn. */
    if (inst != NULL && inst->layoutId == 36 && y - inst->originY == 99 && getenv("WJPC_R120_CORNER_DRAWN") == NULL)
    {
        if (x - inst->originX == 38)
            return 0x0A1;
        if (x - inst->originX == 39)
            return 0x0BA;
    }
    if (inst == NULL || (inst->layoutId != 404 && inst->layoutId != 421))
        return art;
    m = VoxelWorld_GetMetatileId(x, y);
    /* Brennan 2026-11-24 20:33 ("sea is different color"): the sea along the island's foot is drawn with the 2D
     * cliff's dark shadow on it - beside the standing cliff, a dark band of a different sea. It lies as the open sea
     * (WJPC_ISLAND_SHORE_DRAWN=1: as drawn). */
    if ((m == 0x189 || m == 0x190 || m == 0x192 || m == 0x198 || m == 0x19A)
     && getenv("WJPC_ISLAND_SHORE_DRAWN") == NULL)
        return 0x170;
    if (inst->layoutId != 404 || getenv("WJPC_BIRTH_TREES_FLAT") != NULL)
        return art;
    /* (the peak's: the rock of the peak round it - Brennan 18:32, "there is green this should match the
     * surrounding"; only the peak tree's six cells - 20:33, the side trees' crowns had turned to rock too) */
    if (m == 0x328 || m == 0x329 || m == 0x32A || m == 0x330 || m == 0x331 || m == 0x332)
        return 0x073;
    for (unsigned i = 0; i < sizeof(sCrown) / sizeof(sCrown[0]); ++i)
        if (sCrown[i] == m)
            return 0x001;
    return art;
}

static bool TreeBareUV(VoxelBuilder *b, int x, int y, float *u0, float *v0, float *u1, float *v1);
/* The rock a slope on the map's north row is drawn in, where a wood of the belt stands behind it (Mauville's 0x235/0x237, the rock with the
 * wood's crowns painted over it; the caller asks only for a drawing with clear pixels), or -1. `relief`: its 25 heights. */
static bool BeltIsTree(int x, int y);
static int EdgeSlopeRock(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, const int16_t *relief)
{
    float u0, v0, u1, v1;
    int face;

    if (inst == NULL || y != inst->originY || relief == NULL || !VoxelRelief_IsSlope(relief) || getenv("WJPC_EDGE_SLOPE_OWN_ART") != NULL
     || VoxelWorld_GetInstanceAt(x, y - 1) != NULL || !BorderAt(x, y - 1) || !BeltIsTree(x, y - 1))
        return -1;
    face = VoxelRelief_FaceTile(inst);
    if (face < 0 || !MetatileUV(b, face, &u0, &v0, &u1, &v1))
        return -1;
    /* (Change 14: where it comes down to the ground itself - Route 117's hill, relief.bin - the rock's side standing on grass,
     * west 0x070, east 0x072, not the one with a ledge's light rim at its foot) */
    if (inst->primaryTileset == (const void *)&gTileset_General && (relief[10] == 0) != (relief[14] == 0)
     && MetatileUV(b, relief[10] == 0 ? 0x070 : 0x072, &u0, &v0, &u1, &v1))
        return relief[10] == 0 ? 0x070 : 0x072;
    /* (and one that falls east in the east side's drawing: the west side's streaks ran the wrong way on it) */
    if (inst->primaryTileset == (const void *)&gTileset_General && face == 0x073 && relief[10] > relief[14]
     && MetatileUV(b, 0x075, &u0, &v0, &u1, &v1))
        return 0x075;
    return face;
}

/*
 * Project QA Change 13 (Brennan, Change 12 boxes "black box" / "black boxes" / "black bar" in Granite Cave, Artisan
 * Cave, Meteor Falls, Victory Road, Seafloor Cavern, Shoal Cave, New Mauville, Scorched Slab): two relief cells side by
 * side whose shared edge the relief gives two heights - Granite Cave B1F (11,8) ends at 32 px along its south edge,
 * (11,9) starts at 24 px - and no cut record (no cliff wall, EmitCliffWalls) between them: the camera saw between the
 * two edges into the black under the map. The edge is stitched: a strip from the neighbour's edge to this cell's, in
 * the higher side's edge pixels. Each cell stitches its north edge, either way (below). West edges too with
 * WJPC_RELIEF_STITCH_WEST=1 - off: tried, they closed no hole Brennan boxed and drew stretched flanks down Artisan
 * Cave B1F's rock ridges. Not beside a cut record: its
 * cliff walls close those steps, and a strip in their plane fought them (tried: Meteor Falls' east wall striped).
 * WJPC_RELIEF_STITCH_OFF=1: none; WJPC_RELIEF_STITCH_CUTS=1: beside cut records too (test only).
 */
static void EmitReliefStitch(VoxelBuilder *b, int x, int y, const int16_t *g, const int16_t *s,
                             float u0, float v0, float u1, float v1)
{
    static int sOff = -1;
    const int n = VOXEL_RELIEF_SIDE - 1;
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
    float foot;
    int ground, wall = -1;
    unsigned sides = 0;

    static int sWest = -1;
    static float sK = -1.0f;
    if (sK < 0.0f)
        sK = getenv("WJPC_RELIEF_STITCH_K") != NULL ? (float)atof(getenv("WJPC_RELIEF_STITCH_K")) : 0.0f;
    if (sOff < 0)
        sOff = getenv("WJPC_RELIEF_STITCH_OFF") != NULL;
    if (sWest < 0)
        sWest = getenv("WJPC_RELIEF_STITCH_WEST") != NULL ? atoi(getenv("WJPC_RELIEF_STITCH_WEST")) : 0;
    if (sOff || inst == NULL || s == NULL)
        return;
    static int sCuts = -1;
    if (sCuts < 0)
        sCuts = getenv("WJPC_RELIEF_STITCH_CUTS") != NULL;
    /* (beside a cut record: only a north edge this cell stands above all along - the north cell's own cliff wall
     * hangs only from a north cell standing higher, and this cell's walls are its west, east and south: that step
     * was open - the sea's blue under the islands' tiers on Routes 124-129, Brennan's "blue lines".
     * WJPC_RELIEF_STITCH_CUT_UP_OFF=1: none beside a cut record) */
    static int sCutUpOff = -1;
    if (sCutUpOff < 0)
        sCutUpOff = getenv("WJPC_RELIEF_STITCH_CUT_UP_OFF") != NULL;
    const bool cutOurs = !sCuts && VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides) != -1;
    if (cutOurs && sCutUpOff)
        return;
    /* (a thin deck hovers: nothing closes its edges down - Mt. Chimney's machine, 2026-12-17 16:59. WJPC_DECK_SKIRTS=1:
     * as before) */
    if (cutOurs && (sides & VOXEL_RELIEF_THIN_DECK) && getenv("WJPC_DECK_SKIRTS") == NULL)
        return;
    for (int d = 0; d < (sWest ? 2 : 1); ++d)
    {
        const int nx = d == 0 ? x : x - 1, ny = d == 0 ? y - 1 : y;
        const int16_t *gn, *sn;
        int wall2 = -1;
        unsigned sides2 = 0;

        if (VoxelWorld_GetInstanceAt(nx, ny) != inst)
            continue;
        gn = VoxelRelief_Cell(inst, nx, ny);
        sn = gn != NULL ? VoxelRelief_Depth(inst, nx, ny) : NULL;
        /* (a cell with no relief is plain ground at the map's base (voxel_relief.c) - Scorched Slab's pool, row 16,
         * at 0 beside the ledge's 23 px of row 17: Brennan's "black bar" along its south edge.
         * WJPC_RELIEF_STITCH_PLAIN_OFF=1: relief neighbours only) */
        static const int16_t kPlain[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
        static int sPlainOff = -1;
        if (sPlainOff < 0)
            sPlainOff = getenv("WJPC_RELIEF_STITCH_PLAIN_OFF") != NULL;
        if (gn == NULL && !sPlainOff && d == 0)
            gn = sn = kPlain;
        if (gn == NULL || sn == NULL)
            continue;
        if (cutOurs || (!sCuts && VoxelRelief_Cut(inst, nx, ny, &foot, &ground, &wall2, &sides2) != -1))
        {
            bool up = d == 0 && !sCutUpOff && gn != kPlain   /* (not over plain ground - the sea north of an
                                                                * island: a strip lay across the water) */
                   && !ShoreWater(VoxelWorld_GetMetatileId(nx, ny));   /* (nor over water: Route 119's river) */
            /* (Change 14: or meets at one end - Mt. Chimney's rock (15,12)/(15,13), a light line across it) */
            bool over = false;
            for (int k = 0; k <= n && up; ++k)
            {
                up = g[k] >= gn[n * VOXEL_RELIEF_SIDE + k];
                over = over || g[k] > gn[n * VOXEL_RELIEF_SIDE + k];
            }
            if (!up || !over)
                continue;
        }
        for (int k = 0; k < n; ++k)
        {
            VoxelVertex p[4];
            int ours[2], theirs[2];
            bool higher = false, any = false;

            for (int e = 0; e < 2; ++e)
            {
                const int kk = k + e;
                ours[e] = d == 0 ? kk : kk * VOXEL_RELIEF_SIDE;
                theirs[e] = d == 0 ? n * VOXEL_RELIEF_SIDE + kk : kk * VOXEL_RELIEF_SIDE + n;
                /* (north either way: the camera looks down more steeply at the bottom of the screen than at the
                 * top - about 0.8 rows south a row up there, 1.65 here - so the step opens up the screen where the
                 * north cell stands higher (Granite Cave B1F), down it where this one does (Meteor Falls B1F (6,27)).
                 * WJPC_RELIEF_STITCH_K=k: north only where k rows a row up would see between them (tests)) */
                if (sK <= 0.0f || sK * (gn[theirs[e]] - g[ours[e]]) > (float)(sn[theirs[e]] - s[ours[e]]) + 0.5f)
                    higher = true;
                if (gn[theirs[e]] != g[ours[e]] || sn[theirs[e]] != s[ours[e]])
                    any = true;
            }
            if (!any || (d == 0 && !higher))
                continue;
            /* (drawn from the higher side's edge: the step is that ground's face - its last row or column of
             * pixels at the shared edge, stretched down the step. Ours was the floor's colour up a rock ridge's
             * flank - Artisan Cave B1F's light stripes) */
            const bool theirsUp = gn[theirs[0]] + gn[theirs[1]] > g[ours[0]] + g[ours[1]];
            float su0 = u0, sv0 = v0, su1 = u1, sv1 = v1;
            if (theirsUp && !(TreeBareUV(b, nx, ny, &su0, &sv0, &su1, &sv1)))
                su0 = u0, sv0 = v0, su1 = u1, sv1 = v1;
            /* Project QA Change 14 (Brennan, on the backs of Route 112's mountain, Route 120's and 121's mounds and the
             * rock in its lake: "whatever you did in this area made spikes on the back of this mountain", "fix these spikes
             * of rock", "black line appeared"): where this cell is the higher one the step looks away from the camera, and
             * the strip down it, seen edge on, stuck out past the rock's sides as dark spikes and lay along its top as a
             * dark line. What the camera finds over that edge is the ground behind: it runs on level under this cell
             * instead, in its own drawing, a tile of it a row. (Mt. Chimney's too: its strips were the "weird lines" there.)
             * WJPC_STITCH_BACK_WALL=1: the strip, as before. */
            {
                static int sBackWall = -1;
                if (sBackWall < 0)
                    sBackWall = getenv("WJPC_STITCH_BACK_WALL") != NULL;
                if (d == 0 && !theirsUp && !sBackWall)
                {
                    float gu0, gv0, gu1, gv1, na[2], za[2], zb[2], lt[2] = { SHADE_TOP, SHADE_TOP }, nf;
                    int ng, nw;
                    unsigned ns;

                    /* (a model there - a Magma Hideout machine -: the floor it stands on, not its drawing once more) */
                    int modelGround;
                    if (!(VoxelBuildings_CellAt(inst, nx, ny, &modelGround, NULL) && modelGround >= 0
                          && MetatileUV(b, modelGround, &gu0, &gv0, &gu1, &gv1))
                     && !TreeBareUV(b, nx, ny, &gu0, &gv0, &gu1, &gv1))
                        continue;
                    /* (Route 117's hill: that square's drawing is the wood's crowns over the rock - the rock it stands there in) */
                    {
                        int cutArt, rock;

                        if (gn != kPlain && (cutArt = VoxelRelief_Cut(inst, nx, ny, &nf, &ng, &nw, &ns)) >= 0 && cutArt < (int)VOXEL_CUTS
                         && (rock = EdgeSlopeRock(b, inst, nx, ny, gn)) >= 0)
                            MetatileUV(b, rock, &gu0, &gv0, &gu1, &gv1);
                    }
                    /* (rock north of this one: a rim's drawing has the rock's top line in its upper half, which lay on the
                     * ground behind this rim as a second one - "weird lines" -, a corner's its rock in the lower. The
                     * lower half, back and forth from the edge the two share) */
                    const bool rim = gn != kPlain && VoxelRelief_Cut(inst, nx, ny, &nf, &ng, &nw, &ns) != -1;
                    for (int e = 0; e < 2; ++e)
                    {
                        na[e] = (gn[theirs[e]] - 0.5f) / 16.0f;
                        za[e] = y + sn[theirs[e]] / 16.0f;
                        zb[e] = y + s[ours[e]] / 16.0f;
#if CTR_VOXEL_LIGHTING
                        /* (lit as the ground at that edge: under this cell's rock every ray to the sun is stopped) */
                        if (b->lighting && b->lightingConstant < 0.0f)
                            lt[e] = VoxelLighting_VertexShade(b, &(VoxelVertex){ x + (k + e) / (float)n, gn[theirs[e]] / 16.0f,
                                                                                 za[e] - 0.01f, 0, 0, 1.0f });
#endif
                    }
                    /* (in a cave only as far as its front rim hides it: past that it hung out under the rim into the black, the
                     * floor of Navel Rock's shafts with the ladder on it once more) */
                    const int last = inst->originY + inst->height - 1;
                    if (inst->underground && last - y < 6 && VoxelWorld_GetInstanceAt(x, last + 1) == NULL)
                    {
                        const int16_t *fg = VoxelRelief_Cell(inst, x, last), *fs = fg != NULL ? VoxelRelief_Depth(inst, x, last) : NULL;

                        for (int e = 0; e < 2; ++e)
                        {
                            const float top = fg != NULL ? fg[n * VOXEL_RELIEF_SIDE + k + e] / 16.0f : 0.0f;
                            const float edge = last + 1 + (fs != NULL ? fs[n * VOXEL_RELIEF_SIDE + k + e] / 16.0f : 0.0f);

                            zb[e] = fminf(zb[e], fmaxf(za[e], edge - 1.7f * (top - na[e])));
                        }
                    }
                    /* (only as far as this square's own ground stands over it: where a low ledge's end comes down to that ground within
                     * the square - Route 120 (21,60), a hand's breadth of rock - it stuck out of the ledge's side as slivers of grass.
                     * WJPC_STITCH_PAST_SLOPE=1: as before) */
                    {
                        static int sPast = -1;

                        if (sPast < 0)
                            sPast = getenv("WJPC_STITCH_PAST_SLOPE") != NULL;
                        /* (a step at a corner point alone, gone a quarter of a square on: nothing) */
                        bool point = !sPast;
                        for (int e = 0; e < 2; ++e)
                            point = point && (g[ours[e]] <= gn[theirs[e]] || g[VOXEL_RELIEF_SIDE + ours[e]] <= gn[theirs[e]]);
                        if (point)
                            continue;
                        for (int e = 0; e < 2 && !sPast; ++e)
                            for (int r = 1; r <= n; ++r)
                                if (g[r * VOXEL_RELIEF_SIDE + ours[e]] <= gn[theirs[e]])
                                {
                                    zb[e] = fminf(zb[e], fmaxf(za[e], y + r / (float)n + s[r * VOXEL_RELIEF_SIDE + ours[e]] / 16.0f));
                                    break;
                                }
                    }
                    /* (and from a pixel north of the edge, under that ground: half a pixel lower it left a crack along
                     * it, where the dark plate under the map showed as a thin line) */
                    if (gn == kPlain || (gn[theirs[0] - VOXEL_RELIEF_SIDE] >= gn[theirs[0]] && gn[theirs[1] - VOXEL_RELIEF_SIDE] >= gn[theirs[1]]))
                        za[0] -= 1.0f / 16.0f, za[1] -= 1.0f / 16.0f;
                    const float ua = gu0 + (gu1 - gu0) * k / n, ub = gu0 + (gu1 - gu0) * (k + 1) / n;
                    const float unit = rim ? 0.5f : 1.0f;
                    const int rows = (int)ceilf((fmaxf(zb[0] - za[0], zb[1] - za[1]) - 0.01f) / unit);
                    const bool lit = b->lighting;
#if CTR_VOXEL_LIGHTING
                    if (lit && b->lightingConstant < 0.0f)
                        b->lighting = false;
#endif
                    for (int r = 0; r < rows; ++r)
                    {
                        const float a0 = fminf(za[0] + r * unit, zb[0]), a1 = fminf(za[0] + (r + 1) * unit, zb[0]);
                        const float b0 = fminf(za[1] + r * unit, zb[1]), b1 = fminf(za[1] + (r + 1) * unit, zb[1]);
                        /* (v at a depth into the strip's row) */
#define RUN_V(t) (rim ? ((r & 1) ? gv0 + (gv1 - gv0) * (0.5f + (t)) : gv1 + (gv0 - gv1) * (t)) : gv0 + (gv1 - gv0) * (t))

                        if (a1 - a0 < 0.01f && b1 - b0 < 0.01f)
                            continue;
                        VoxelBuilder_Quad(b,
                            &(VoxelVertex){ x + k / (float)n, na[0], a0, ua, RUN_V(0.0f), lt[0] },
                            &(VoxelVertex){ x + (k + 1) / (float)n, na[1], b0, ub, RUN_V(0.0f), lt[1] },
                            &(VoxelVertex){ x + (k + 1) / (float)n, na[1], b1, ub, RUN_V(b1 - b0), lt[1] },
                            &(VoxelVertex){ x + k / (float)n, na[0], a1, ua, RUN_V(a1 - a0), lt[0] });
#undef RUN_V
                    }
                    b->lighting = lit;
                    continue;
                }
            }
            /* (this cell's own cliff wall, when its cut record names one: the step is that rock's face - its edge
             * row of grass stretched down it stood as green spikes on Ever Grande's cliff steps) */
            if (d == 0 && !theirsUp && cutOurs && wall >= 0 && wall != VOXEL_RELIEF_NO_FACE)
            {
                float wu0, wv0, wu1, wv1;
                if (MetatileUV(b, wall, &wu0, &wv0, &wu1, &wv1))
                {
                    const float drop = 0.5f * ((g[ours[0]] - gn[theirs[0]]) + (g[ours[1]] - gn[theirs[1]]));
                    const float vb = wv0 + (wv1 - wv0) * fminf(1.0f, drop / 16.0f);
                    for (int e = 0; e < 2; ++e)
                    {
                        const int kk = k + e;
                        const float uu = wu0 + (wu1 - wu0) * kk / n;
                        p[e] = (VoxelVertex){ x + kk / (float)n, gn[theirs[e]] / 16.0f, y + sn[theirs[e]] / 16.0f, uu, vb, SHADE_TOP };
                        p[3 - e] = (VoxelVertex){ x + kk / (float)n, g[ours[e]] / 16.0f, y + s[ours[e]] / 16.0f, uu, wv0, SHADE_TOP };
                    }
                    VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
                    continue;
                }
            }
            if (d == 1)
            {
                /* (a west step: an upright wall in the plane x - the higher cell's whole drawing, a tile of it each
                 * 16 px down from its top, along the edge as the edge runs; a column of pixels stretched down it
                 * was streaks) */
                const int16_t *hg = theirsUp ? gn : g, *hs = theirsUp ? sn : s, *lg = theirsUp ? g : gn, *ls = theirsUp ? s : sn;
                const int hi[2] = { theirsUp ? theirs[0] : ours[0], theirsUp ? theirs[1] : ours[1] };
                const int lo[2] = { theirsUp ? ours[0] : theirs[0], theirsUp ? ours[1] : theirs[1] };
                float drop = fmaxf((float)(hg[hi[0]] - lg[lo[0]]), (float)(hg[hi[1]] - lg[lo[1]]));
                int bands = drop > 0.0f ? (int)ceilf(drop / 16.0f - 0.01f) : 1;

                if (drop <= 0.0f)
                    continue;
                for (int j = 0; j < bands; ++j)
                {
                    const float f0 = fminf(1.0f, 16.0f * j / drop), f1 = fminf(1.0f, 16.0f * (j + 1) / drop);
                    const float vb = sv0 + (sv1 - sv0) * (f1 - f0) * drop / 16.0f;
                    VoxelVertex q[4];

                    for (int e = 0; e < 2; ++e)
                    {
                        const int kk = k + e;
                        const float az = y + kk / (float)n, uu = su0 + (su1 - su0) * kk / n;
                        const float gt = hg[hi[e]] + (lg[lo[e]] - hg[hi[e]]) * f0, st0 = hs[hi[e]] + (ls[lo[e]] - hs[hi[e]]) * f0;
                        const float gb = hg[hi[e]] + (lg[lo[e]] - hg[hi[e]]) * f1, sb0 = hs[hi[e]] + (ls[lo[e]] - hs[hi[e]]) * f1;

                        q[e] = (VoxelVertex){ (float)x, gt / 16.0f, az + st0 / 16.0f, uu, sv0, SHADE_TOP };
                        q[3 - e] = (VoxelVertex){ (float)x, gb / 16.0f, az + sb0 / 16.0f, uu, vb, SHADE_TOP };
                    }
                    VoxelBuilder_Quad(b, &q[0], &q[1], &q[2], &q[3]);
                }
                continue;
            }
            for (int e = 0; e < 2; ++e)
            {
                const int kk = k + e;
                const float ax = d == 0 ? x + kk / (float)n : (float)x, az = d == 0 ? (float)y : y + kk / (float)n;
                /* along the edge, and the edge's own pixel row (or column) and the next one in */
                const float al = d == 0 ? su0 + (su1 - su0) * kk / n : sv0 + (sv1 - sv0) * kk / n;
                const float at = d == 0 ? (theirsUp ? sv1 : sv0) : (theirsUp ? su1 : su0);
                const float in = d == 0 ? (theirsUp ? sv1 - (sv1 - sv0) / n : sv0 + (sv1 - sv0) / n)
                                        : (theirsUp ? su1 - (su1 - su0) / n : su0 + (su1 - su0) / n);
                /* the higher side's point takes the edge's pixels, the lower one's the next ones in (19:24: on a
                 * step's back - this cell the higher - a few pixels in: the edge row is the drawing's dark outline,
                 * stretched down the step a black line along it. WJPC_STITCH_BACK_DARK=1: as before) */
                const bool backIn = d == 0 && inst->layoutId == MT_CHIMNEY_LAYOUT && getenv("WJPC_STITCH_BACK_DARK") == NULL;
                /* (one row of pixels, a few in: stretched over the strip, every point of it the ground's colour) */
                const float tHi = !backIn ? at : theirsUp ? sv1 - (sv1 - sv0) * 4.5f / 16.0f : sv0 + (sv1 - sv0) * 4.5f / 16.0f;
                const float tLo = !backIn ? in : tHi;
                const float tTheirs = theirsUp ? tHi : tLo, tOurs = theirsUp ? tLo : tHi;

                p[e] = (VoxelVertex){ ax, gn[theirs[e]] / 16.0f, az + sn[theirs[e]] / 16.0f,
                                      d == 0 ? al : tTheirs, d == 0 ? tTheirs : al, SHADE_TOP };
                p[3 - e] = (VoxelVertex){ ax, g[ours[e]] / 16.0f, az + s[ours[e]] / 16.0f,
                                          d == 0 ? al : tOurs, d == 0 ? tOurs : al, SHADE_TOP };
            }
            /* Project QA Change 13 (Brennan 2026-12-17 19:24, Mt. Chimney: red boxes on "black lines" along every
             * step south of the lava): a step's strip, seen edge on, was its edge's dark outline row stretched and lit
             * as a shadowed wall - a black line along every step. On Mt. Chimney it takes pixels a few in and is lit
             * as the ground it joins. WJPC_STITCH_BACK_DARK=1: as before. */
            static int sBackDark = -1;
            if (sBackDark < 0)
                sBackDark = getenv("WJPC_STITCH_BACK_DARK") != NULL;
            const unsigned before = b->count;
            VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
            /* (the bake gave it 0: lit as open ground) */
            if (d == 0 && inst->layoutId == MT_CHIMNEY_LAYOUT && !sBackDark)
                for (unsigned v = before; v < b->count; ++v)
                    if (b->vertices[v].shade <= 1.0f)
                        b->vertices[v].shade = 1.0f;
        }
    }
}

static void EmitRelief(VoxelBuilder *b, int x, int y, const int16_t *g, const int16_t *s,
                       int artY, int metatile, bool onFloor, int floor, const uint8_t *rows)
{
    float u0, v0, u1, v1;
    const VoxelMapInstance *stairs = NULL;

    {   /* (test aid WJPC_SKIP_RELIEF=Y[,Y...] or Y:ARTY: relief cells on world rows Y (drawn from art row ARTY) left
         * out - found the second bridge under Meteor Falls' deck, Change 11) */
        static int sOn = -1, sY, sA;
        if (sOn < 0)
        {
            const char *e = getenv("WJPC_SKIP_RELIEF");
            sOn = e != NULL;
            sA = -9999;
            if (e != NULL)
                sscanf(e, "%d:%d", &sY, &sA);
        }
        if (sOn && y == sY && (sA == -9999 || artY == sA))
            return;
        if (sOn && sA == -9999)
        {
            char key[16];
            snprintf(key, sizeof key, ",%d,", y);
            char list[128];
            snprintf(list, sizeof list, ",%s,", getenv("WJPC_SKIP_RELIEF"));
            if (strstr(list, key) != NULL)
                return;
        }
    }

    if (metatile >= 0 ? !MetatileUV(b, metatile, &u0, &v0, &u1, &v1)
                      : !VoxelMesh_TileUV(b, x, artY, &u0, &v0, &u1, &v1))
        return;
    if (artY == y && b->lift == 0.0f && CaveStairCell(x, y, &stairs)
     && EmitCaveStairs(b, stairs, x, y, g, s, u0, v0, u1, v1))
        return;
    EmitReliefUV(b, x, y, g, s, u0, v0, u1, v1, onFloor, floor, rows);
    if (b->lift == 0.0f && b->shift == 0.0f)
        EmitReliefStitch(b, x, y, g, s, u0, v0, u1, v1);
}

/* A tree's cell on a slope (voxel_tree.c): the trunk's ground, drawn from
 * the trees' texture at u0..v1, laid on the cell's relief. One on the rock
 * (VoxelMesh_TreeOnRock) is the ground pass's. */
void VoxelMesh_ReliefGround(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                            float u0, float v0, float u1, float v1)
{
    EmitReliefUV(b, x, y, VoxelRelief_Cell(inst, x, y), VoxelRelief_Depth(inst, x, y),
                 u0, v0, u1, v1, false, 0, NULL);
}

/* Is a tree's cell drawn as the rock its cut record names (`wall` with
 * VOXEL_RELIEF_FACE_TOP, voxel_relief.h): a wood on a mountain's band, the
 * band under the trees? Its relief is then the ground pass's, in the tiles'
 * atlas: laid by the tree pass, drawn with the trees' texture, the band's
 * coordinates came out as stripes of leaves down Route 120's bank. */
bool VoxelMesh_TreeOnRock(const VoxelMapInstance *inst, int x, int y)
{
    float foot;
    int ground, wall = -1;
    unsigned sides = 0;

    return VoxelRelief_Cell(inst, x, y) != NULL
        && VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides) != -1
        && (sides & VOXEL_RELIEF_FACE_TOP) && wall >= 0 && wall != VOXEL_RELIEF_NO_FACE;
}

/* Does the rectangle of lattice heights (or depths) from point (a0, c0),
 * wa steps across and wc down, lie on one plane, every point where its
 * corners put it? Exact: they are whole pixels. */
static bool SpanFlat(const int16_t *v, int a0, int c0, int wa, int wc)
{
    const int k0 = c0 * VOXEL_RELIEF_SIDE + a0;
    const int du = v[k0 + wa] - v[k0], dv = v[k0 + wc * VOXEL_RELIEF_SIDE] - v[k0];

    for (int c = 0; c <= wc; ++c)
        for (int a = 0; a <= wa; ++a)
            if (wa * wc * v[k0 + c * VOXEL_RELIEF_SIDE + a] != wa * wc * v[k0] + a * wc * du + c * wa * dv)
                return false;
    return true;
}

#if CTR_VOXEL_LIGHTING
/* Do the lattice's shades over that rectangle run as its corners' do - as
 * one quad's triangles draw them - within half a step of the eight bits a
 * colour is drawn in? The face term of a flank bends smoothly into the
 * cells round it. */
static bool SpanLinear(const float *shade, int a0, int c0, int wa, int wc)
{
    const int k0 = c0 * VOXEL_RELIEF_SIDE + a0;
    const float du = shade[k0 + wa] - shade[k0], dv = shade[k0 + wc * VOXEL_RELIEF_SIDE] - shade[k0];

    for (int c = 0; c <= wc; ++c)
        for (int a = 0; a <= wa; ++a)
            if (fabsf(shade[k0 + c * VOXEL_RELIEF_SIDE + a] - (shade[k0] + du * a / wa + dv * c / wc))
                >= 0.5f / 255.0f)
                return false;
    return true;
}
#endif

/* Is any quad of the rectangle from quad (i0, j0), wa by wc, drawn already? */
static bool SpanDrawn(unsigned drawn, int i0, int j0, int wa, int wc)
{
    const int n = VOXEL_RELIEF_SIDE - 1;

    for (int j = j0; j < j0 + wc; ++j)
        for (int i = i0; i < i0 + wa; ++i)
            if (drawn & (1u << (j * n + i)))
                return true;
    return false;
}

/* How far a level piece of a square's lattice is moved off the height it has, tiles, where another piece of ground has that height too:
 * two faces in one plane show in turn, pixel by pixel, by how high the world stands the map - dark dashes before the Safari Zone's
 * stairs, streaks at the foot of Route 114's slopes, a line across Mt. Pyre's summit (Project QA Change 14; found with
 * WJPC_TEST_LIFT and tools/qa/flicker.py).
 *  - What a slope or a flight ends in may lie past its own square, on the next ones' ground: a tenth of a pixel under it.
 *  - On its own cut record's flat layer (EmitCutGround, `floor`): as much over it.
 * WJPC_LEVEL_PIECES_OLD=1: neither. */
static float LevelPieceOff(int x, int y, const int16_t *g, const int16_t *s, int i0, int j0, int wa, int wc, bool layer, int floor)
{
    static int sOld = -1;
    const int n = VOXEL_RELIEF_SIDE - 1, a = j0 * VOXEL_RELIEF_SIDE + i0, b = a + wa, c = a + wc * VOXEL_RELIEF_SIDE, d = c + wa;
    const VoxelMapInstance *inst;
    float px, top, end;

    if (sOld < 0)
        sOld = getenv("WJPC_LEVEL_PIECES_OLD") != NULL;
    if (sOld || g[a] != g[b] || g[a] != g[c] || g[a] != g[d])
        return 0.0f;
    /* (its rows on the map: a point h up stands h further south) */
    if (4 * (j0 + wc) + s[c] - g[c] <= 17 && 4 * (j0 + wc) + s[d] - g[d] <= 17)
        return layer && g[a] == floor ? 0.1f / 16.0f : 0.0f;
    inst = VoxelWorld_GetInstanceAt(x, y);
    px = x + (i0 + 0.5f * wa) / n;
    top = fmaxf((float)(y + 1), y + (4 * j0 + s[a] - g[a]) / 16.0f);
    end = y + (4 * (j0 + wc) + 0.5f * (s[c] + s[d]) - g[a]) / 16.0f;
    for (int row = (int)floorf(top); inst != NULL && row < end; ++row)
    {
        const float pz = 0.5f * (fmaxf(top, (float)row) + fminf(end, row + 1.0f));
        float foot = 0.0f;
        int ground, wall;
        unsigned sides;

        if (VoxelWorld_GetInstanceAt((int)floorf(px), row) != inst || VoxelRelief_InFlight(inst, (int)floorf(px), row))
            break;
        /* (the next square's ground, or the flat layer at the foot of the rock that stands there) */
        if (fabsf(VoxelRelief_LiftAt(px, pz) - VoxelRelief_Base(inst) - g[a] / 16.0f) < 0.01f
         || (VoxelRelief_Cut(inst, (int)floorf(px), row, &foot, &ground, &wall, &sides) != -1 && fabsf(foot - g[a] / 16.0f) < 0.01f))
            return -0.1f / 16.0f;
    }
    return 0.0f;
}

/* The rectangle of a relief cell's lattice from quad (i0, j0), wa quads
 * across and wc down, drawn as one quad; `face` the lattice's face terms
 * (vertexFace), or NULL. */
static void EmitReliefSpan(VoxelBuilder *b, int x, int y, const int16_t *g, const int16_t *s,
                           float u0, float v0, float u1, float v1, const float *face,
                           int i0, int j0, int wa, int wc, bool onFloor, int floor,
                           const uint8_t *rows, const CutDiagonals *cut)
{
    const int n = VOXEL_RELIEF_SIDE - 1;
    static const int di[4] = { 0, 1, 1, 0 }, dj[4] = { 0, 0, 1, 1 };
    VoxelVertex p[4];
    float raise = 0.0f, px[4][2];

    bool one = wa == 1 && wc == 1;

    if (one && onFloor && OnFloor(g, i0, j0, floor))
    {
        /* the flat layer under rock is plain ground (EmitCutGround):
         * rock on the foot is drawn, half a pixel over it */
        int rock = rows != NULL ? CutRockPixels(rows, i0, j0) : 0;

        if (rock == 0 || rock >= 12)
            return;         /* all ground, or the flat layer is the rock itself */
        raise = 0.5f / 16.0f;
    }
    else
        raise = LevelPieceOff(x, y, g, s, i0, j0, wa, wc, onFloor || rows != NULL, floor);
    for (int k = 0; k < 4; ++k)
    {
        int a = i0 + di[k] * wa, c = j0 + dj[k] * wc, at = c * VOXEL_RELIEF_SIDE + a;

        p[k] = (VoxelVertex){ x + a / (float)n, g[at] / 16.0f + raise, y + c / (float)n + s[at] / 16.0f,
                              u0 + (u1 - u0) * a / n, v0 + (v1 - v0) * c / n,
                              face != NULL ? face[at] : SHADE_TOP };
        px[k][0] = 16.0f * a / n;
        px[k][1] = 16.0f * c / n;
    }
    /* Split along the crease: a mountain's corner is two planes meeting on
     * a diagonal of the cell (gen_voxel_relief.py), and a quad on it has its
     * two corners off the crease level with each other - cut the other way
     * it would fold across the crease. (A rectangle of several is flat.) */
    if (one && g[j0 * VOXEL_RELIEF_SIDE + i0] == g[(j0 + 1) * VOXEL_RELIEF_SIDE + i0 + 1]
     && g[j0 * VOXEL_RELIEF_SIDE + i0 + 1] != g[(j0 + 1) * VOXEL_RELIEF_SIDE + i0])
    {
        const float pr[4][2] = { { px[1][0], px[1][1] }, { px[2][0], px[2][1] },
                                 { px[3][0], px[3][1] }, { px[0][0], px[0][1] } };

        EmitCutQuad(b, &p[1], &p[2], &p[3], &p[0], pr, cut);
    }
    else
        EmitCutQuad(b, &p[0], &p[1], &p[2], &p[3], px, cut);
}

#if CTR_VOXEL_LIGHTING
/* Project QA Change 14 (Mt. Chimney's sides carried on past the map: every square of a carried cliff half dark, half lit, a saw of
 * dark patches along it): the heights of a square across a map's edge, for the light on the slope beside it - the next map's, or the
 * land's carried on there; where there is neither, the square's own edge gone on level. None was known there and it counted as the
 * bottom of the world: the last quarter of every map's edge squares faced away from the sun, or into it, whatever they were.
 * WJPC_EDGE_FACES_OLD=1: as before. */
static const int16_t *AcrossEdge(const VoxelBuilder *b, int nx, int ny, int dx, int dz, const int16_t *g, int16_t *room)
{
    static int sOld = -1;
    const int n = VOXEL_RELIEF_SIDE - 1;
    const VoxelMapInstance *m = VoxelWorld_GetInstanceAt(nx, ny), *ring;
    int16_t depth[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];

    if (sOld < 0)
        sOld = getenv("WJPC_EDGE_FACES_OLD") != NULL;
    if (sOld)
        return NULL;
    if (m != NULL && !m->indoor)
    {
        const int16_t *from = VoxelRelief_Cell(m, nx, ny);
        const int up = (int)lroundf((VoxelRelief_Base(m) - b->base) * 16.0f);

        for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
            room[k] = (int16_t)((from != NULL ? from[k] : 0) + up);
        return room;
    }
    if (m == NULL && (ring = VoxelWorld_BeltRing(nx, ny)) != NULL && VoxelMesh_ExtrudedLattice(nx, ny, room, depth))
    {
        const int up = (int)lroundf((VoxelRelief_Base(ring) - b->base) * 16.0f);

        for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
            room[k] = (int16_t)(room[k] + up);
        return room;
    }
    for (int r = 0; r <= n; ++r)
        for (int c = 0; c <= n; ++c)
            room[r * VOXEL_RELIEF_SIDE + c] = g[(dz < 0 ? 0 : dz > 0 ? n : r) * VOXEL_RELIEF_SIDE + (dx < 0 ? 0 : dx > 0 ? n : c)];
    return room;
}
#endif

static void EmitReliefUV(VoxelBuilder *b, int x, int y, const int16_t *g, const int16_t *s,
                         float u0, float v0, float u1, float v1,
                         bool onFloor, int floor, const uint8_t *rows)
{
    const int n = VOXEL_RELIEF_SIDE - 1;
    CutDiagonals cut;

    VoxelRelief_CutDiagonals(rows, &cut);
    /* The drawing's own light is in it, a face's included: shadows only. */
    b->artShaded = true;
    if (!VoxelRelief_IsSlope(g) && !VoxelRelief_IsSlope(s))
    {
        float h = g[0] / 16.0f + LevelPieceOff(x, y, g, s, 0, 0, VOXEL_RELIEF_SIDE - 1, VOXEL_RELIEF_SIDE - 1, onFloor || rows != NULL, floor),
              d = s[0] / 16.0f;
        static const float kWhole[4][2] = { { 0, 0 }, { 16, 0 }, { 16, 16 }, { 0, 16 } };

        /* Through the lit quad, as all ground is: what stands in the sun
         * (a house beside the mountain) shades it. */
        EmitCutQuad(b, &(VoxelVertex){x, h, y + d, u0, v0, SHADE_TOP},
                    &(VoxelVertex){x + 1, h, y + d, u1, v0, SHADE_TOP},
                    &(VoxelVertex){x + 1, h, y + 1 + d, u1, v1, SHADE_TOP},
                    &(VoxelVertex){x, h, y + 1 + d, u0, v1, SHADE_TOP}, kWhole, &cut);
        b->artShaded = false;
        return;
    }
#if CTR_VOXEL_LIGHTING
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
    const int16_t *cells[3][3];
    int16_t around[3][3][VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    float face[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];

    /* The face table is read only by a lit build: an unlit one (indoors)
     * skips its 8 neighbour lookups and 25 normals. */
    if (b->lighting)
    {
        for (int dz = -1; dz <= 1; ++dz)
            for (int dx = -1; dx <= 1; ++dx)
                cells[dz + 1][dx + 1] = dx == 0 && dz == 0 ? g
                                      : inst != NULL && VoxelWorld_GetInstanceAt(x + dx, y + dz) == inst
                                      ? VoxelRelief_Cell(inst, x + dx, y + dz)
                                      : AcrossEdge(b, x + dx, y + dz, dx, dz, g, around[dz + 1][dx + 1]);
        for (int c = 0; c <= n; ++c)
            for (int a = 0; a <= n; ++a)
                face[c * VOXEL_RELIEF_SIDE + a] = ReliefFace(cells, a, c);
    }
    /* Project QA Change 13 (Brennan, Change 12 Route114_08 #1 / Route114_10 #0 "not a 3D step", Route116_01 #0
     * "steps need redone", FarawayIsland_Entrance_02 "stairs need to be 3D"): a flight laid as steps (LayFlight) has
     * its treads and risers, but the face term above is the slope smoothed over a tile - two lattice steps either way
     * - and over a step 8 px tall that is the whole flight's slope: every tread and riser lit alike, one pale slab.
     * A flight's quads are lit one by one, each by its own facing: treads as level ground, risers (facing south) in
     * the shade. WJPC_STAIRS_SMOOTH_LIGHT=1: as before. */
    {
        static int sSmooth = -1;
        if (sSmooth < 0)
            sSmooth = getenv("WJPC_STAIRS_SMOOTH_LIGHT") != NULL;
        if (b->lighting && !sSmooth && cut.count == 0 && VoxelRelief_InFlight(inst, x, y))
        {
            float one[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];

            b->vertexFace = true;
            for (int j = 0; j < n; ++j)
                for (int i = 0; i < n; ++i)
                {
                    const int k00 = j * VOXEL_RELIEF_SIDE + i, k10 = k00 + 1, k01 = k00 + VOXEL_RELIEF_SIDE,
                              k11 = k01 + 1;
                    /* the quad's mean tangents: across (x) and down (z, with the depths) */
                    const float ax = 1.0f / n, ay = ((g[k10] - g[k00]) + (g[k11] - g[k01])) / 32.0f,
                                az = ((s[k10] - s[k00]) + (s[k11] - s[k01])) / 32.0f;
                    const float cy = ((g[k01] - g[k00]) + (g[k11] - g[k10])) / 32.0f,
                                cz = 1.0f / n + ((s[k01] - s[k00]) + (s[k11] - s[k10])) / 32.0f;
                    /* normal = down x across (y up) */
                    float nx = cy * az - cz * ay, ny = cz * ax, nz = -cy * ax;

                    if (ny < 0.0f)
                        nx = -nx, ny = -ny, nz = -nz;
                    one[k00] = one[k10] = one[k01] = one[k11] = VoxelLighting_Face(nx, ny, nz);
                    /* (its rows of the drawing 1/64 of a pixel in from their edges: read right on the edge, single pixels of the
                     * light tread stood along the top of every dark riser) */
                    {
                        const float in = 1.0f / 1024.0f, top = v0 + (v1 - v0) * (j / (float)n + in),
                                    step = (v1 - v0) * (1.0f / n - 2.0f * in);
                        EmitReliefSpan(b, x, y, g, s, u0, top - j * step, u1, top - j * step + n * step, one, i, j, 1, 1, onFloor,
                                       floor, rows, &cut);
                    }
                }
            b->vertexFace = false;
            b->artShaded = false;
            return;
        }
    }
    b->vertexFace = b->lighting;
    /* its shadows read ahead, with fewer rays (VoxelLighting_Lattice) */
    bool latticeLit = b->lighting && b->lightingConstant < 0.0f && !b->rounded;
    VoxelVertex lattice[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];

    if (latticeLit)
    {
        for (int c = 0; c <= n; ++c)
            for (int a = 0; a <= n; ++a)
            {
                int k = c * VOXEL_RELIEF_SIDE + a;

                lattice[k] = (VoxelVertex){ x + a / (float)n, g[k] / 16.0f, y + c / (float)n + s[k] / 16.0f,
                                            0.0f, 0.0f, face[k] };
            }
        VoxelLighting_Lattice(b, lattice);
    }
#endif
    /*
     * A rectangle of the lattice that is one plane, uncut, and lit as its
     * corners run across it is the same picture as one quad: its corners,
     * its texture's corners. Tried largest first - the whole cell, its
     * halves, its quarters, rows and columns of them - and what is left is
     * drawn quad by quad. A ramp's or a sloped flank's cell drew all sixteen,
     * and the mountains' routes put twice a town's vertices before the GPU
     * (Route 114: 66,000, 10 ms of an Old 3DS frame, port.log 2026-10-26).
     */
    static const int8_t kSpans[][2] = { { 4, 4 }, { 4, 2 }, { 2, 4 }, { 2, 2 }, { 4, 1 }, { 1, 4 },
                                        { 2, 1 }, { 1, 2 }, { 1, 1 } };
    unsigned drawn = 0;     /* the quads drawn so far, bit j * n + i */
    const float *faces = NULL;
#if CTR_VOXEL_LIGHTING
    float shade[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    bool shaded = false;

    if (b->vertexFace)
        faces = face;
#endif

    for (unsigned t = 0; t < sizeof(kSpans) / sizeof(kSpans[0]); ++t)
    {
        const int wa = kSpans[t][0], wc = kSpans[t][1];
        const bool one = wa == 1 && wc == 1;

        /* (a cut tile's quads are cut one by one) */
        if (!one && cut.count != 0)
            continue;
        for (int j0 = 0; j0 < n; j0 += wc)
            for (int i0 = 0; i0 < n; i0 += wa)
            {
                bool merge = one;

                if (SpanDrawn(drawn, i0, j0, wa, wc))
                    continue;
                if (!one && SpanFlat(g, i0, j0, wa, wc) && SpanFlat(s, i0, j0, wa, wc))
                {
                    merge = true;
                    for (int j = j0; j < j0 + wc && merge; ++j)
                        for (int i = i0; i < i0 + wa && merge; ++i)
                            merge = !onFloor || !OnFloor(g, i, j, floor);
#if CTR_VOXEL_LIGHTING
                    if (merge && latticeLit)
                    {
                        if (!shaded)
                            VoxelLighting_LatticeShades(b, lattice, shade);
                        shaded = true;
                        merge = SpanLinear(shade, i0, j0, wa, wc);
                    }
#endif
                }
                if (!merge)
                    continue;
                for (int j = j0; j < j0 + wc; ++j)
                    for (int i = i0; i < i0 + wa; ++i)
                        drawn |= 1u << (j * n + i);
                EmitReliefSpan(b, x, y, g, s, u0, v0, u1, v1, faces, i0, j0, wa, wc,
                               onFloor, floor, rows, &cut);
            }
    }
    b->vertexFace = false;
    b->artShaded = false;
}

/* ── Entry point ────────────────────────────────────────────────────────── */

void VoxelMesh_BeginWindow(int x0, int y0, int x1, int y1)
{
    WindowReset(x0, y0, x1, y1);
}

/*
 * Where the world does not close up, two maps meet at different levels
 * (voxel_relief.h: a map stands at its base) and the higher one's edge is a
 * step down to the other. It is closed by a skirt of the edge cell's own
 * drawing, hanging from the edge to the ground beyond it, so the seam is a
 * low wall and never a gap onto the clear colour.
 */
static bool BorderWaterLevel(int x, int y, float *level, float *shift);
static int BeltMetatileFor(int x, int wantY, int y);
/* POL-30: the base a cell of the belt is built over - its own map's (VoxelWorld_BeltRing), not instance 0's. */
static float BeltBase(int x, int y)
{
    return VoxelRelief_Base(VoxelWorld_BeltRing(x, y));
}

/* Project QA (2026-12-01, found by treefloor.py's region sweep; Brennan 2026-11-30 09:52 / 21:53 "2D trees flickering
 * through the ground ... south of Mt Pyre", "going through all the south of route 123"): the wood's floor took its
 * corners' heights over their map's base (BeltBase + level) but their way south without it - everything else (the
 * map, the trees, the field) stands as far south as its whole height (VoxelBuilder_StretchZ adds the base). Where a
 * wood's map has a base (Fortree's routes; Route 123 when reached from Route 121, six levels up - the lift Hoenn's
 * loop asks, voxel_world.c), the floor stood that many rows north of its trees: over the map's last rows, a flat
 * stretched picture of crowns, the trees sunk under it. Now with the base. WJPC_WOOD_FLOOR_SOUTH_OLD=1: as before. */
static float WoodSouthBase(int x, int y)
{
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_WOOD_FLOOR_SOUTH_OLD") != NULL;
    return sOld ? 0.0f : BeltBase(x, y);
}

/* A cell of the belt past the last map that is a tree's (VoxelTree_EmitBorder):
 * flat trunks and tilted crowns, nothing standing. */
static bool TreeBeltAt(int x, int y)
{
    const VoxelMapInstance *ring = VoxelWorld_BorderArtMap(x, y); /* POL-30: was instance 0 */

    return ring != NULL && VoxelWorld_GetInstanceAt(x, y) == NULL && VoxelWorld_UsesTreeSprites(ring)
        && VoxelTree_Part(ring->secondaryTileset, VoxelWorld_BorderMetatile(x, y)) >= 0;
}

/*
 * A cell's ground along one edge (d as EmitSeamSkirt's: north, south, west,
 * east), point by point of the lattice: heights in pixels over its base and
 * how far south each point stands, in cells from the edge's own row or
 * column. West, east and south, a cell with a cut record stands on its
 * foot: the rock over it closes those sides down to the base itself
 * (EmitCliffWalls). Everywhere else it is the edge as drawn, so a back is
 * closed right up to its edge and no further - one wall at the cell's
 * centre height stood half a level over a sloped back, a strip of the
 * tile's own drawing. `stands` (if wanted) has a bit a stretch of the edge
 * a wall may stand on: along a cut tile's back, not where its north row of
 * pixels is cleared - the wall showed through them as teeth, as on the map
 * (EmitNorthFace).
 */
static void SeamEdge(const VoxelMapInstance *inst, int x, int y, int d,
                     float h[VOXEL_RELIEF_SIDE], float z[VOXEL_RELIEF_SIDE], unsigned *stands)
{
    const int16_t *grid = VoxelRelief_Cell(inst, x, y);
    const int16_t *depth = VoxelRelief_Depth(inst, x, y);
    const unsigned last = VOXEL_RELIEF_SIDE - 1;
    float foot = 0.0f;
    int ground = -1, wall = -1;
    unsigned sides = 0;
    int cut = grid != NULL ? VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides) : -1;
    bool onFoot = cut != -1 && d != 0 && wall >= 0;
    const uint8_t *rows = NULL;
    unsigned layout, metatile;

    if (stands != NULL)
    {
        *stands = ~0u;
        if (d == 0 && cut >= 0 && cut != VOXEL_RELIEF_NO_VARIANT
         && VoxelRelief_CutVariant((unsigned)cut, &layout, &metatile, &rows))
        {
            uint16_t clear[16];
            const unsigned px = 16 / (VOXEL_RELIEF_SIDE - 1);

            VoxelRelief_CutClear(rows, clear);
            for (unsigned k = 0; k + 1 < VOXEL_RELIEF_SIDE; ++k)
                if ((clear[0] >> (k * px)) & ((1u << px) - 1u))
                    *stands &= ~(1u << k);
        }
    }

    for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
    {
        unsigned i = d == 0 ? k : d == 1 ? last * VOXEL_RELIEF_SIDE + k
                   : k * VOXEL_RELIEF_SIDE + (d == 2 ? 0 : last);

        h[k] = onFoot ? foot * 16.0f : grid != NULL ? grid[i] : 0.0f;
        z[k] = (onFoot ? foot * 16.0f : depth != NULL ? depth[i] : 0.0f) / 16.0f;
    }
}

static bool BeltTopWorld(int x, int y, float *top, float *z, unsigned *drawnOut);
static bool BorderAt(int x, int y);
static bool BeltIsTree(int x, int y);
static bool FieldOn(void);

/*
 * POL-46 (Brennan 2026-11-17 21:00: "Completely eliminate the blue triangle gap at the seam"; "tile the rock texture
 * cleanly by world-space height ... instead of stretching UVs"). A map's west, east or north edge standing over the
 * belt beside it (Route 112's mountain over the belt north of Lavaridge) was open down to the belt: only an edge
 * under the belt had a wall. It stands a wall of the map's cliff face from the belt's top up to the edge, point by
 * point of the edge, a tile of the face a level (by world height, never stretched). WJPC_EDGE_OPEN=1: as before.
 */
/* Q10 (Brennan 2026-11-20 12:27, Route 121 east, Lilycove's west edge over the sea: "it shows the ground underneath
 * dirt not covered up by sea water"): a wall closed down to belt water (EdgeOverBelt) is the map's own coast cliff,
 * drawn with the map's own cliff face (Lilycove's brown rock), not the face of another map's belt terraces (a dark
 * one). WJPC_EDGE_WATER_FACE_OLD=1: as before. */
static bool WaterFaceOld(void)
{
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_EDGE_WATER_FACE_OLD") != NULL;
    return sOld != 0;
}

static bool LavaridgeJoinLit(const VoxelMapInstance *inst, int x, int y);
static void EdgeOverBelt(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, int d, int nx, int ny)
{
    static int sOpen = -1;
    const int16_t *grid = VoxelRelief_Cell(inst, x, y);
    const int16_t *depth = VoxelRelief_Depth(inst, x, y);
    const unsigned last = VOXEL_RELIEF_SIDE - 1;
    float beltTop, beltZ, base = VoxelRelief_Base(inst), h[VOXEL_RELIEF_SIDE], z[VOXEL_RELIEF_SIDE], top = -1e9f;
    float u0, v0, u1, v1;
    unsigned drawn;
    int face;

    static int sSouthOld = -1;
    if (sOpen < 0)
        sOpen = getenv("WJPC_EDGE_OPEN") != NULL;
    if (sSouthOld < 0)
        sSouthOld = getenv("WJPC_EDGE_SOUTH_OLD") != NULL;
    /* Audit batch 2 (Mt. Chimney's and Route 112's south edges: little triangles of sky): the land in front of a
     * map's south edge is held under the edge where another map's cap reaches it (a level every 2 cells), and the
     * south side was the one never closed. Now it is, as the others: the edge's own cliff down to the belt's ground
     * (under the land in front, where that stands higher). WJPC_EDGE_SOUTH_OLD=1: open as before. */
    /* POL-56 (Brennan 2026-11-19 14:23, Route 120 south-west: "a light-blue skybox triangle"): the edge there slopes
     * a level down across one cell (48 -> 32 px) over a belt WOOD cell, which BeltTopWorld turns down - the triangle
     * between the sloped edge and the wood's flat ground stayed open. A wood cell south of the edge is closed the
     * same way (its ground is the belt's base). WJPC_EDGE_SKIP_WOODS=1: as before. */
    static int sSkipWoods = -1;
    if (sSkipWoods < 0)
        sSkipWoods = getenv("WJPC_EDGE_SKIP_WOODS") != NULL;
    /* Project QA pattern A (Brennan 2026-11-30 "Yes, start with A and B"): an edge tile with no relief cell (plain
     * ground, e.g. Route 115's east edge rows 51-79, the long sky stripe seen from Route 116) returned here with no
     * wall at all, so where the belt beside it lies lower the drop stood open. Such a tile is flat ground at height 0
     * (as the edge points are taken elsewhere, EdgePoints: no cell = 0), and gets its wall like any other edge; where
     * the belt is as high or higher the checks below still leave it out. WJPC_EDGE_NOCELL_OLD=1: open as before. */
    static int sNoCellOld = -1;
    if (sNoCellOld < 0)
        sNoCellOld = getenv("WJPC_EDGE_NOCELL_OLD") != NULL;
    if (sOpen || (grid == NULL && sNoCellOld) || (d == 1 && sSouthOld))
        return;
    if (grid == NULL && getenv("WJPC_EDGE_DUMP") != NULL)
        fprintf(stderr, "EDGENOCELL %d %d d%d map %d:%d\n", x, y, d, inst->mapGroup, inst->mapNum);
    /* POL-58 (Brennan 2026-11-19 14:23, Route 121 east: "Blue Skybox Leak Around Sea Rocks"): Lilycove's west edge
     * stands over the belt's sea north of Route 121 - BeltTopWorld turns water down, so the edge was open down to
     * the sea, a slanted strip of sky. An edge over belt water is closed down to the water's level.
     * WJPC_EDGE_SKIP_WATER=1: as before. */
    static int sSkipWater = -1;
    float wl = 0.0f, ws = 0.0f;
    bool overWater = false;
    if (sSkipWater < 0)
        sSkipWater = getenv("WJPC_EDGE_SKIP_WATER") != NULL;
    if (!BeltTopWorld(nx, ny, &beltTop, &beltZ, &drawn))
    {
        bool open = !BorderAt(nx, ny) || VoxelWorld_GetInstanceAt(nx, ny) != NULL;
        overWater = !open && !sSkipWater && BorderWaterLevel(nx, ny, &wl, &ws);
        if (getenv("WJPC_EDGE_DUMP") != NULL && !overWater)
            fprintf(stderr, "EDGESKIP %d %d d%d over %d,%d open %d tree %d\n", x, y, d, nx, ny, (int)open,
                    (int)BeltIsTree(nx, ny));
        if (!overWater && (sSkipWoods || d != 1 || open || !BeltIsTree(nx, ny)))
            return;
    }
    else if (getenv("WJPC_EDGE_DUMP") != NULL)
        fprintf(stderr, "EDGELAND %d %d d%d over %d,%d beltTop %.2f drawn %u map %d:%d\n", x, y, d, nx, ny, beltTop, drawn, inst->mapGroup, inst->mapNum);
    /* down to the belt's ground: the belt cell beside the wall's foot is drawn rows away (each stands as far south
     * as it is high), so the wall goes to the ground and the belt in front hides what is under its tops */
    beltTop = BeltBase(nx, ny) - base + (overWater ? wl - 1.0f : 0.0f);
    for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
    {
        unsigned i = d == 0 ? k : d == 1 ? last * VOXEL_RELIEF_SIDE + k : k * VOXEL_RELIEF_SIDE + (d == 2 ? 0 : last);
        h[k] = grid != NULL ? grid[i] / 16.0f : 0.0f;
        z[k] = (float)y + (d == 0 ? 0.0f : d == 1 ? 1.0f : k / (float)last)
             + (depth != NULL ? depth[i] : grid != NULL ? grid[i] : 0) / 16.0f;
        if (h[k] > top)
            top = h[k];
    }
    /* Brennan 2026-11-22 19:55 (Fiery Path: "this back wall flickers when walking"): its north row is the top of an
     * upright cliff face (two cells of face stood as far south as they are high), so this wall stood in the face's
     * own plane, from the ground up - the two fought (z-fighting) as the camera moved: stripes over the lower half.
     * A north edge's wall now stands half a pixel behind the edge (north): hidden behind the map's own face where
     * there is one, and from the south no gap opens between them (the wall runs on down behind the edge).
     * WJPC_EDGE_NORTH_IN_PLANE=1: in the plane, as before. */
    {
        static int sInPlane = -1;
        if (sInPlane < 0)
            sInPlane = getenv("WJPC_EDGE_NORTH_IN_PLANE") != NULL;
        /* (the south one as far inside too, Change 14: a map laid before the one south of it came has this wall still, in the plane of
         * that map's first cliff - a pale striped band over the cave by Verdanturf, coming along Route 116) */
        if (d <= 1 && !sInPlane)
            for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
                z[k] -= 1.0f / 32.0f;
    }
    if (getenv("WJPC_EDGE_DUMP") != NULL)
        fprintf(stderr, "EDGEBELT %d %d d%d over %d,%d water %d wl %.2f beltTop %.2f top %.2f h %.2f %.2f %.2f %.2f %.2f\n",
                x, y, d, nx, ny, (int)overWater, wl, beltTop, top, h[0], h[1], h[2], h[3], h[4]);
    if (top <= beltTop + 0.05f)
        return;
    /* Brennan 2026-11-30 08:11 (fix A's new wall on Route 115's east edge over the sea: "Make this [a beach]. So that
     * it flows together nicely instead of it looking like the ground is way above the water"; "Sandy beach slope"):
     * on a route, a plain edge tile (no relief cell) over the sea on the west or east edge goes down to the water as a
     * slope of the beach's own sand (General metatile 0x124, Route 115's beach), not an upright wall. It runs from the
     * edge's height to a little under the water's surface, twice as far out as it drops; one tile of sand art per
     * tile of slope (crisp, never stretched); each point drawn as far south as it is high, as everything is.
     * WJPC_EDGE_BEACH_OLD=1: the wall, as before. */
    {
        static int sBeachOld = -1;
        float su0, sv0, su1, sv1;
        if (sBeachOld < 0)
            sBeachOld = getenv("WJPC_EDGE_BEACH_OLD") != NULL;
        if (!sBeachOld && grid == NULL && overWater && inst->route && (d == 2 || d == 3)
         && MetatileUV(b, 0x124, &su0, &sv0, &su1, &sv1))
        {
            const float water = beltTop + 1.0f, foot = water - 0.3f, drop = top - foot, run = 2.0f * drop;
            const float ex = d == 3 ? (float)x + 1.0f : (float)x, dir = d == 3 ? 1.0f : -1.0f;
            const unsigned steps = (unsigned)ceilf(run - 1e-3f);
            for (unsigned i = 0; i < steps; ++i)
            {
                float s0 = (float)i, s1 = fminf((float)(i + 1), run);
                float h0 = top - drop * s0 / run, h1 = top - drop * s1 / run;
                float ua = su0, ub = su0 + (su1 - su0) * (s1 - s0);
                float x0 = ex + dir * s0, x1 = ex + dir * s1;
                if (d == 3)
                    VoxelBuilder_Quad(b,
                        &(VoxelVertex){x0, h0, (float)y + h0,        ua, sv0, SHADE_TOP},
                        &(VoxelVertex){x1, h1, (float)y + h1,        ub, sv0, SHADE_TOP},
                        &(VoxelVertex){x1, h1, (float)y + 1.0f + h1, ub, sv1, SHADE_TOP},
                        &(VoxelVertex){x0, h0, (float)y + 1.0f + h0, ua, sv1, SHADE_TOP});
                else
                    VoxelBuilder_Quad(b,
                        &(VoxelVertex){x1, h1, (float)y + h1,        ub, sv0, SHADE_TOP},
                        &(VoxelVertex){x0, h0, (float)y + h0,        ua, sv0, SHADE_TOP},
                        &(VoxelVertex){x0, h0, (float)y + 1.0f + h0, ua, sv1, SHADE_TOP},
                        &(VoxelVertex){x1, h1, (float)y + 1.0f + h1, ub, sv1, SHADE_TOP});
            }
            return;
        }
    }
    face = VoxelRelief_FaceTile(inst);
    /* beside the drawn belt's terraces, its rock (one mountain): the drawn map's cliff face - not for a coast over
     * the sea, which is this map's own cliff (Q10 below) */
    for (unsigned i = 0; i < VoxelWorld_InstanceCount() && !(overWater && face >= 0 && !WaterFaceOld()); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        if (m != NULL && m->layout != NULL && !m->indoor && VoxelRelief_Belt(m) != 0
         && abs(nx - (m->originX + m->width / 2)) <= m->width / 2 + 24 && abs(ny - (m->originY + m->height / 2)) <= m->height / 2 + 24
         && VoxelRelief_FaceTile(m) >= 0)
        {
            face = VoxelRelief_FaceTile(m);
            break;
        }
    }
    if (overWater && getenv("WJPC_EDGE_WATER_FACE") != NULL)
        face = (int)strtol(getenv("WJPC_EDGE_WATER_FACE"), NULL, 16);   /* test aid: the face over the sea */
    /* Brennan 2026-11-22 02:04 (Route 112's south border, two red boxes: the cliff faces "textured with a bright
     * red-and-white striped rock texture that clashes sharply with the rest of the mountainside ... Replace [it] with
     * the exact earthy tan/brown rocky cliff texture shown inside the blue box" - the land in front): a map's edge
     * standing over the field's plain land drops to it in that land's own drawing (the field cell's top, as
     * EmitFieldCell lays it), not the map's or the drawn belt's cliff face - one rock for the mountainside.
     * WJPC_EDGE_FACE_OWN=1: as before. */
    {
        float wl3, ws3;
        if (!overWater && FieldOn() && BorderAt(nx, ny) && !BeltIsTree(nx, ny) && !BorderWaterLevel(nx, ny, &wl3, &ws3)
         && getenv("WJPC_EDGE_FACE_OWN") == NULL)
        {
            int land = BeltMetatileFor(nx, ny, ny);
            float lu0, lv0, lu1, lv1;
            if (land >= 0 && MetatileUV(b, land, &lu0, &lv0, &lu1, &lv1))
                face = land;
        }
    }
    if (getenv("WJPC_EDGE_DUMP") != NULL)
        fprintf(stderr, "EDGEFACE %d %d d%d face %03x water %d\n", x, y, d, face, (int)overWater);
    if (face < 0 || !MetatileUV(b, face, &u0, &v0, &u1, &v1))
    {
        /* Project QA Change 14 (Brennan, Route 121's south-west corner: "this upright ground should be rock texture"): a
         * map without a cliff tile of its own (no cut walls) stood its flat ground's grass upright down to the sea. The
         * General's cliff face instead. WJPC_EDGE_GRASS_WALL=1: as before. */
        static const int kCliff[] = { 0x07C, 0x129 };
        bool cliff = false;

        if (overWater && !VoxelRelief_IsSlope(grid) && getenv("WJPC_EDGE_GRASS_WALL") == NULL)
            for (unsigned i = 0; !cliff && i < sizeof(kCliff) / sizeof(kCliff[0]); ++i)
                cliff = MetatileUV(b, kCliff[i], &u0, &v0, &u1, &v1);
        if (!cliff && !VoxelMesh_TileUV(b, x, y, &u0, &v0, &u1, &v1))
            return;
    }
    /* Q10 (Brennan 2026-11-20 16:22, "there is still blue sky showing" at Lilycove's north-west corner): a north
     * edge stands as far south as it is high, and the strip between the map's own edge (z = y) and its wall (z[k])
     * belongs to the map, so the belt lays no sea there - over the sea it was a slot of sky, seen past the corner.
     * The sea is laid on into it, at its own level. WJPC_EDGE_SEA_STRIP_OFF=1: as before. */
    {
        static int sStripOff = -1;
        float su0, sv0, su1, sv1;
        if (sStripOff < 0)
            sStripOff = getenv("WJPC_EDGE_SEA_STRIP_OFF") != NULL;
        if (overWater && d == 0 && !sStripOff
         && MetatileUV(b, VoxelWorld_BorderMetatile(nx, ny), &su0, &sv0, &su1, &sv1))
            for (unsigned k = 0; k < last; ++k)
            {
                float xa = (float)x + k / (float)last, xb = (float)x + (k + 1) / (float)last;
                float sa = su0 + (su1 - su0) * k / (float)last, sb = su0 + (su1 - su0) * (k + 1) / (float)last;
                float wy = beltTop + 1.0f;

                if (z[k] <= (float)y && z[k + 1] <= (float)y)
                    continue;
                VoxelBuilder_Quad(b,
                    &(VoxelVertex){xa, wy, (float)y, sa, sv0, SHADE_TOP},
                    &(VoxelVertex){xb, wy, (float)y, sb, sv0, SHADE_TOP},
                    &(VoxelVertex){xb, wy, z[k + 1], sb, sv1, SHADE_TOP},
                    &(VoxelVertex){xa, wy, z[k],     sa, sv1, SHADE_TOP});
            }
    }
    /* Project QA Change 14: a rock's back corner on a map's first row (Route 125's mountain) - its drawing cut along the
     * rock's outline, the sea behind it - has no north wall: past the outline it stood out as a dark spike. Inside the
     * maps such a corner has none either. */
    if (overWater && d == 0)
    {
        float cf;
        int cg, cw;
        unsigned cs;
        if (VoxelRelief_Cut(inst, x, y, &cf, &cg, &cw, &cs) >= 0)
            return;
    }
    /* Project QA Change 14: a rock two levels and more over the sea (Route 131's south edge) had the shore's wet foot of the
     * face over the sea (0x079) along every level; only the level that stands in the water has it, the others the face
     * over rock (0x07C) - as the maps draw such cliffs */
    float du = 0.0f, dv = 0.0f;
    if (overWater && face == 0x079)
    {
        float ru0, rv0, ru1, rv1;
        if (MetatileUV(b, 0x07C, &ru0, &rv0, &ru1, &rv1))
            du = ru0 - u0, dv = rv0 - v0;
    }
    for (unsigned k = 0; k < last; ++k)
    {
        /* (west and east half a pixel inside the edge, as the north one behind it: the land past the edge that climbs to the map
         * within its first square has a wall of its own in the edge's plane - Route 111's mountain north of Route 118, striped
         * black and brown. Change 14) */
        float xa = d <= 1 ? (float)x + k / (float)last : d == 2 ? (float)x + 1.0f / 32.0f : (float)x + 1.0f - 1.0f / 32.0f;
        float xb = d <= 1 ? (float)x + (k + 1) / (float)last : xa;
        float hi = h[k] > h[k + 1] ? h[k] : h[k + 1];
        float shade = d == 0 ? SHADE_NORTH : d == 1 ? SHADE_SOUTH : d == 2 ? SHADE_WEST : SHADE_EAST;
        float ua = u0 + (u1 - u0) * k / (float)last, ub = u0 + (u1 - u0) * (k + 1) / (float)last;

        /* a band a level of the face at a time, by world height */
        for (float lo = floorf(beltTop + base) - base; lo < hi; lo += 1.0f)
        {
            float b0 = lo > beltTop ? lo : beltTop, b1 = lo + 1.0f;
            float ta = b1 < h[k] ? b1 : h[k], tb = b1 < h[k + 1] ? b1 : h[k + 1];
            float fa0 = b0 - lo, fa1 = ta - lo, fb1 = tb - lo;

            if (ta <= b0 && tb <= b0)
                continue;
            if (ta < b0) ta = b0, fa1 = b0 - lo;
            if (tb < b0) tb = b0, fb1 = b0 - lo;
            const float eu = lo > beltTop + 1.5f ? du : 0.0f, ev = (lo > beltTop + 1.5f ? dv : 0.0f) + v1;
            VoxelBuilder_Quad(b,
                &(VoxelVertex){xa, b0, z[k],     ua + eu, ev - (v1 - v0) * fa0, shade},
                &(VoxelVertex){xb, b0, z[k + 1], ub + eu, ev - (v1 - v0) * fa0, shade},
                &(VoxelVertex){xb, tb, z[k + 1], ub + eu, ev - (v1 - v0) * fb1, shade},
                &(VoxelVertex){xa, ta, z[k],     ua + eu, ev - (v1 - v0) * fa1, shade});
        }
    }
}

/*
 * Project QA Change 13 (Brennan, Change 12 NavelRock_Top_01 #0-#2: "continue rocks here"): Navel Rock's summit
 * (layout 423) is its rock's top - 72 px and up - with nothing south of its last row: the camera looked down past
 * its front edge into the black under it, the summit a slab floating. Its south, west and east edges go on down as the rock's
 * face: an upright wall, each 16 px a tile of the summit's rock, to VOID_CLIFF_DEPTH tiles under the map's base. WJPC_VOID_CLIFF_OFF=1: none.
 */
#define VOID_CLIFF_DEPTH 12.0f
#define VOID_CLIFF_OUT 12
static void EmitVoidCliff(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sOff = -1;
    const int n = VOXEL_RELIEF_SIDE - 1;
    const int16_t *g, *s;
    float u0, v0, u1, v1;

    if (sOff < 0)
        sOff = getenv("WJPC_VOID_CLIFF_OFF") != NULL;
    const bool south = y == inst->originY + inst->height - 1, west = x == inst->originX,
               east = x == inst->originX + inst->width - 1;
    if (sOff || inst == NULL || inst->layoutId != 423 || !(south || west || east) || VoxelMesh_SkyPillarSpace(inst))
        return;   /* (Change 14: the whole mountain is a model now, SpaceCell) */
    g = VoxelRelief_Cell(inst, x, y);
    s = VoxelRelief_Depth(inst, x, y);
    /* (the summit's rock face - its cell (7, 27), 0x34C, beside the stairs on its last row: the edge cells' drawing
     * repeated the stairs' middle all the way down) */
    if (g == NULL || s == NULL || !VoxelMesh_TileUV(b, inst->originX + 7, inst->originY + 27, &u0, &v0, &u1, &v1))
        return;
    for (int side = 0; side < 3; ++side)
    for (int k = 0; k < n; ++k)
    {
        /* (south: along its last row; west / east: down its first / last column - Brennan's boxes #1 #2 beside it) */
        if ((side == 0 && !south) || (side == 1 && !west) || (side == 2 && !east))
            break;
        const int a = side == 0 ? n * VOXEL_RELIEF_SIDE + k : k * VOXEL_RELIEF_SIDE + (side == 1 ? 0 : n),
                  c = side == 0 ? a + 1 : a + VOXEL_RELIEF_SIDE;
        const float xa = side == 0 ? x + k / (float)n : x + (side == 2 ? 1.0f : 0.0f),
                    xc = side == 0 ? x + (k + 1) / (float)n : xa;
        const float za = (side == 0 ? y + 1.0f : y + k / (float)n) + s[a] / 16.0f,
                    zc = (side == 0 ? y + 1.0f : y + (k + 1) / (float)n) + s[c] / 16.0f;
        const float ha = g[a] / 16.0f, hc = g[c] / 16.0f, ua = u0 + (u1 - u0) * k / n, uc = u0 + (u1 - u0) * (k + 1) / n;
        float top = fmaxf(ha, hc);

        /* (west / east: the rock's top goes on out past the map's side VOID_CLIFF_OUT tiles, level with the edge, in
         * the edge cell's own drawing a tile at a time; south: the face goes on that far past both corners) */
        if (side != 0)
        {
            float eu0, ev0, eu1, ev1;
            if (VoxelMesh_TileUV(b, x, y, &eu0, &ev0, &eu1, &ev1))
                for (int t = 0; t < VOID_CLIFF_OUT; ++t)
                {
                    const float x0 = side == 1 ? xa - t - 1 : xa + t, x1 = x0 + 1.0f;
                    const float va = ev0 + (ev1 - ev0) * k / n, vc = ev0 + (ev1 - ev0) * (k + 1) / n;
                    VoxelBuilder_Quad(b, &(VoxelVertex){ x0, ha, za, eu0, va, SHADE_TOP },
                                      &(VoxelVertex){ x1, ha, za, eu1, va, SHADE_TOP },
                                      &(VoxelVertex){ x1, hc, zc, eu1, vc, SHADE_TOP },
                                      &(VoxelVertex){ x0, hc, zc, eu0, vc, SHADE_TOP });
                }
        }
        if (side == 0 && ((west && k == 0) || (east && k == n - 1)))
            for (int t = 0; t < VOID_CLIFF_OUT; ++t)
            {
                const float h = west && k == 0 ? ha : hc, z = west && k == 0 ? za : zc;
                const float x0 = west && k == 0 ? xa - t - 1 : xc + t, x1 = x0 + 1.0f;
                for (float q = 0.0f; q < h + VOID_CLIFF_DEPTH; q += 1.0f)
                {
                    const float b1 = q + 1.0f > h + VOID_CLIFF_DEPTH ? h + VOID_CLIFF_DEPTH : q + 1.0f;
                    const float vb = v0 + (v1 - v0) * (b1 - q);
                    VoxelBuilder_Quad(b, &(VoxelVertex){ x0, h - q, z, u0, v0, SHADE_TOP },
                                      &(VoxelVertex){ x1, h - q, z, u1, v0, SHADE_TOP },
                                      &(VoxelVertex){ x1, h - b1, z, u1, vb, SHADE_TOP },
                                      &(VoxelVertex){ x0, h - b1, z, u0, vb, SHADE_TOP });
                }
            }
        if (side != 0)
            continue;   /* (the sides' own faces stand under the rock carried on: none) */

        for (float t = 0.0f; t < top + VOID_CLIFF_DEPTH; t += 1.0f)
        {
            const float b0 = t + 1.0f > top + VOID_CLIFF_DEPTH ? top + VOID_CLIFF_DEPTH : t + 1.0f;
            const float vb = v0 + (v1 - v0) * (b0 - t);
            VoxelBuilder_Quad(b, &(VoxelVertex){ xa, ha - t, za, ua, v0, SHADE_TOP },
                              &(VoxelVertex){ xc, hc - t, zc, uc, v0, SHADE_TOP },
                              &(VoxelVertex){ xc, hc - b0, zc, uc, vb, SHADE_TOP },
                              &(VoxelVertex){ xa, ha - b0, za, ua, vb, SHADE_TOP });
        }
    }
}

/* (the light of an upright wall at a map's edge: a little under the ground's, by the way it faces) */
static bool SeamLit(void)
{
    static int sDark = -1;

    if (sDark < 0)
        sDark = getenv("WJPC_SEAM_WALLS_DARK") != NULL;
    return !sDark;
}
#define SEAM_SHADE(d) (4.0f + ((d) == 1 ? 0.88f : (d) == 2 ? 0.92f : 0.84f))

static bool WoodEdgeCorner(int vx, int vy, float *h, float *south);
static void BeltField(int vx, int vy, float *height, float *south);
static void EmitSeamSkirt(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    if (DebugSkipEmit("EmitSeamSkirt"))
        return;
    static const int kDir[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
    float wx = (float)x, southGap = 0.0f;
    float u0, v0, u1, v1;
    bool uv = false;

    for (int d = 0; d < 4; ++d)
    {
        int nx = x + kDir[d][0], ny = y + kDir[d][1];
        const VoxelMapInstance *other;
        float ourH[VOXEL_RELIEF_SIDE], ourZ[VOXEL_RELIEF_SIDE];
        float theirH[VOXEL_RELIEF_SIDE], theirZ[VOXEL_RELIEF_SIDE];
        float rebase16;
        unsigned stands;
        bool any = false;

        if (nx >= inst->originX && ny >= inst->originY
         && nx < inst->originX + inst->width && ny < inst->originY + inst->height)
            continue;
        other = VoxelWorld_GetInstanceAt(nx, ny);
        /* Project QA Change 14: a cave's rock ends at the map's edge, black round it as the game draws it - no wall down
         * its front. (Its last row fell away to the floor's level before: with the platforms level, tools/voxel3ds/
         * cave_levels.py, that fall stood out as spikes at the corners.) */
        if (other == NULL && (inst->secondaryTileset == (const void *)&gTileset_Cave
                              /* (the Magma Hideout and the Fiery Path, "this needs fixed" on the same spikes; Meteor Falls and
                               * Navel Rock, whose front corners hung down as two pale triangles - but not the wall behind Steven, where
                               * his path runs into the north edge) */
                              || (inst->underground && (inst->secondaryTileset == (const void *)&gTileset_Lavaridge
                                                        || (inst->secondaryTileset == (const void *)&gTileset_MeteorFalls && d != 0)
                                                        || inst->secondaryTileset == (const void *)&gTileset_NavelRock))))
            continue;
        if (other == NULL && !inst->indoor)
        {
            /* (Lavaridge's join: Route 112's west edge's wall lit as the ground - LavaridgeJoinLit) */
            const bool joinLit = d == 2 && LavaridgeJoinLit(inst, x, y), keepLit = b->lighting;
            const unsigned first = b->count;
            /* Project QA Change 14 (Brennan, Sootopolis and Route 121: "the color of the upright step needs to be the
             * same color and texture of the surrounding", "this upright ground should be rock texture"): the upright rock
             * at a map's edge carries on the cliffs drawn beside it, whose light is the drawing's own; lit by its facing
             * it stood out nearly black. In the ground's light, a little under it (SeamLit). WJPC_SEAM_WALLS_DARK=1: as
             * before */
            const bool seamLit = SeamLit();
            if (joinLit || seamLit)
                b->lighting = false;
            EdgeOverBelt(b, inst, x, y, d, nx, ny);
            b->lighting = keepLit;
            if (joinLit || seamLit)
                for (unsigned k = first; k < b->count; ++k)
                    if (b->vertices[k].shade < 3.0f)
                        b->vertices[k].shade = joinLit || b->vertices[k].shade > 0.99f ? b->vertices[k].shade + 4.0f
                                                                                       : SEAM_SHADE(d);
        }
        if (other == NULL && !inst->indoor && d != 1)
        {
            /*
             * The belt past the last map (VoxelMesh_EmitBorder) stands at the
             * base of instance 0. An edge lowered under it - Rustboro's sea,
             * Route 117's wood - left a step up to it with nothing in it, a
             * band of the clear colour along the map's edge. It is closed by
             * a wall of the edge cell's own drawing, from the edge up to the
             * belt. Not along the south edge: there the belt stands in front.
             * Its foot is the edge as the cell draws it, point by point of
             * the lattice: a rock or a slope at the edge stands each point at
             * its own height, and that far south (voxel_relief.h), and a foot
             * level at the centre's height left slivers of the clear under
             * it. Its top is where the belt stands, unmoved. Not round a
             * belt laid as the drawing (VoxelRelief_Belt): that meets every
             * edge at its height, and the map's faces close the steps. The
             * belt is drawn as far south as its base is high, as a map is
             * (VoxelBuilder_StretchZ): its top's edge is that far from ours.
             */
            const VoxelMapInstance *ring = VoxelWorld_BeltRing(nx, ny); /* POL-30: was instance 0 */
            float belt = ring != NULL ? VoxelRelief_Base(ring) - VoxelRelief_Base(inst) : 0.0f;
            const float beltZ = belt;
            const int16_t *grid = VoxelRelief_Cell(inst, x, y);
            const int16_t *depth = VoxelRelief_Depth(inst, x, y);
            const unsigned last = VOXEL_RELIEF_SIDE - 1;
            float footH[VOXEL_RELIEF_SIDE], footZ[VOXEL_RELIEF_SIDE], along[VOXEL_RELIEF_SIDE];
            float lowest, level, shift;
            bool water;

            if (ring == NULL || VoxelRelief_Belt(ring) != 0)
                continue;
            /* a belt of water lies at its own level (BorderWaterLevel), a
             * belt of land at its edge's (VoxelMesh_BorderLevel) */
            water = BorderWaterLevel(nx, ny, &level, &shift);
            if (water || VoxelMesh_BorderLevel(nx, ny, &level, &shift))
                belt += level;
            lowest = belt;
            for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
            {
                /* the north row, or the west or east column */
                unsigned i = d == 0 ? k : k * VOXEL_RELIEF_SIDE + (d == 2 ? 0 : last);
                along[k] = k / (float)last;
                footH[k] = (grid ? grid[i] : 0) / 16.0f;
                footZ[k] = (float)y + (d == 0 ? 0.0f : along[k]) + (depth ? depth[i] : 0) / 16.0f;
                if (footH[k] < lowest)
                    lowest = footH[k];
            }
            if (lowest >= belt - 0.05f)
                continue;
            /* Project QA Change 14 (Route 103's cliff: a dark arch over the notch in its back): behind the map's north edge a wood's
             * floor comes down to the edge by itself wherever that lies within a level of the wood (WoodEdgeCorner, as VoxelMesh_EmitBorder
             * lays it) - no wall in front of it there */
            if (d == 0 && !water && BeltIsTree(nx, ny))
            {
                const float own = VoxelRelief_Base(inst);
                float h0, h1, s0, s1;
                bool meets = true;

                if (!WoodEdgeCorner(x, y, &h0, &s0))
                    BeltField(x, y, &h0, &s0);
                if (!WoodEdgeCorner(x + 1, y, &h1, &s1))
                    BeltField(x + 1, y, &h1, &s1);
                for (unsigned k = 0; k < VOXEL_RELIEF_SIDE && meets; ++k)
                    meets = footH[k] >= h0 - own + (h1 - h0) * along[k] - 0.05f;
                if (meets)
                    continue;
            }
            /* Project QA Change 14 (Route 112's west edge seen from Route 113 before Jagged Pass is in reach: a dark red post three levels
             * tall in the wood's corner): the wall beside a wood goes up to the wood's floor where it is laid, corner by corner, not to
             * the level worked out for its square, which near a high mountain is the mountain's. WJPC_EDGE_WALL_SQUARE_LEVEL=1: as
             * before */
            float topH[VOXEL_RELIEF_SIDE];
            for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
                topH[k] = belt;
            if (d >= 2 && !water && BeltIsTree(nx, ny) && getenv("WJPC_EDGE_WALL_SQUARE_LEVEL") == NULL)
            {
                const float own = VoxelRelief_Base(inst);
                const int vx = d == 2 ? x : x + 1;
                float h0, h1, s0, s1;
                bool stands = false;

                if (!WoodEdgeCorner(vx, y, &h0, &s0))
                    BeltField(vx, y, &h0, &s0);
                if (!WoodEdgeCorner(vx, y + 1, &h1, &s1))
                    BeltField(vx, y + 1, &h1, &s1);
                for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
                {
                    const float floorH = h0 - own + (h1 - h0) * along[k];

                    if (floorH < topH[k])
                        topH[k] = floorH > footH[k] ? floorH : footH[k];
                    stands = stands || topH[k] > footH[k] + 0.05f;
                }
                if (!stands)
                    continue;
            }
            /* Brennan 2026-11-21 21:31 (21p's upright rock step on Route 111's west edge by Route 117: "Remove that
             * steep upright rock slab ... continue the horizontal stepped brown cliff tiers"; and Route 117's own
             * north-east corner cell, a wall two levels up to the ring's rock): beside the belt's plain land no wall
             * is drawn - the belt's own ground closes those seams (its risers run on along the edge). Beside the SEA
             * and beside a WOOD they stay: without them a sliver opens (Ever Grande's east cliff over the sea; Route
             * 104's west edge, a level under its wood, seen from Route 105). Checked with the magenta gap test (F7):
             * every outdoor map's west and east edges (200 views) at 1280x720, the 18 views where those walls show at
             * 1920x1080 and 2560x1440, every outdoor map's north edge (100 views) at 1920x1080 and 2560x1440
             * (Brennan 21:53: test at his resolutions). WJPC_EDGE_LAND_WALLS=1: drawn as before;
             * WJPC_EDGE_SIDE_WALLS_OFF=1 (test aid): none at all. */
            {
                static int sLandWalls = -1, sNone = -1;
                if (sLandWalls < 0)
                {
                    sLandWalls = getenv("WJPC_EDGE_LAND_WALLS") != NULL;
                    sNone = getenv("WJPC_EDGE_SIDE_WALLS_OFF") != NULL;
                }
                bool plain = !water && !BeltIsTree(nx, ny);

                if (getenv("WJPC_EDGE_DUMP") != NULL)
                    fprintf(stderr, "EDGELAND %d %d d%d water %d tree %d foot %.2f..%.2f belt %.2f drawn %d\n", x, y, d,
                            (int)water, (int)BeltIsTree(nx, ny), footH[0], footH[last], belt,
                            (int)!(sNone || (plain && !sLandWalls)));
                if (sNone || (plain && !sLandWalls))
                    continue;
            }
            /* Brennan 2026-11-21 17:25 (image 7, the same slab, below): the wall was the edge cell's own drawing -
             * grass, a green wall. It is the map's cliff face (VoxelRelief_FaceTile) now, a rock cliff where the ground
             * meets higher land. WJPC_EDGE_WALL_OWN_DRAWING=1: the cell's drawing, as before. */
            if (!uv)
            {
                static int sOwn = -1;
                int face;

                if (sOwn < 0)
                    sOwn = getenv("WJPC_EDGE_WALL_OWN_DRAWING") != NULL;
                face = sOwn ? -1 : VoxelRelief_FaceTile(inst);
                /* (a map with no cliff of its own - Route 117 - meets the ring's rock: the ring's face tile, when the
                 * two share their tilesets, so the atlas has it) */
                if (face < 0 && !sOwn && ring->primaryTileset == inst->primaryTileset
                 && ring->secondaryTileset == inst->secondaryTileset)
                    face = VoxelRelief_FaceTile(ring);
                /* Project QA - Change 9 (Brennan, Route 114 north: "rock right here needs fixed" - an olive wedge on the
                 * brick cliff's top by the wood past the edge): the wall was the map's own face (Route 114's olive rock,
                 * 0x265) whatever rock the cliffs at that point are (the brick, 0x269). Over a wood of the belt, where the
                 * map's face is its own tileset's (0x200 up; the General cliff's edges keep it), it takes the face of the
                 * nearest cliff in from the edge - a relief cell's wall, else the first sloped cell's own drawing, within
                 * 6 cells - the rock it is the back of. WJPC_EDGE_WOOD_FACE_MAP=1: the map's face, as before. */
                if (!sOwn && face >= 0x200 && BeltIsTree(nx, ny) && getenv("WJPC_EDGE_WOOD_FACE_MAP") == NULL)
                    for (int r = 0; r < 6; ++r)
                    {
                        int cx = x - kDir[d][0] * r, cy = y - kDir[d][1] * r, cg, cw = -1;
                        float cf, wu0, wv0, wu1, wv1;
                        unsigned cs;

                        if (VoxelWorld_GetInstanceAt(cx, cy) != inst || VoxelRelief_Cell(inst, cx, cy) == NULL)
                            continue;
                        /* its wall, or the cliff cell's own drawing (Route 114's brick faces have no wall record) */
                        if (!(VoxelRelief_Cut(inst, cx, cy, &cf, &cg, &cw, &cs) != -1 && cw >= 0 && cw < VOXEL_RELIEF_NO_FACE
                              && !(cs & (VOXEL_RELIEF_FACE_TOP | VOXEL_RELIEF_CANOPY))))
                            cw = VoxelRelief_IsSlope(VoxelRelief_Cell(inst, cx, cy))
                               && VoxelTree_Part(inst->secondaryTileset, VoxelWorld_GetMetatileId(cx, cy)) < 0
                               ? VoxelWorld_GetMetatileId(cx, cy) : -1;
                        if (cw >= 0 && MetatileUV(b, cw, &wu0, &wv0, &wu1, &wv1))
                        {
                            if (getenv("WJPC_EDGE_DUMP") != NULL)
                                fprintf(stderr, "EDGEWOODFACE %d %d d%d face %03x -> %03x (cell %d,%d)\n", x, y, d, face, cw, cx, cy);
                            face = cw;
                            break;
                        }
                    }
                uv = face >= 0 && MetatileUV(b, face, &u0, &v0, &u1, &v1);
                if (getenv("WJPC_EDGE_DUMP") != NULL)
                    fprintf(stderr, "EDGEWALL %d %d d%d foot %.2f..%.2f footZ %.2f lowest %.2f belt %.2f beltZ %.2f level %.2f shift %.2f instFace %d ringFace %d tiles %d/%d vs %d/%d uv %d\n",
                            x, y, d, footH[0], footH[last], footZ[0], lowest, belt, beltZ, level, shift, VoxelRelief_FaceTile(inst), VoxelRelief_FaceTile(ring),
                            (int)inst->primaryTileset, (int)inst->secondaryTileset,
                            (int)ring->primaryTileset, (int)ring->secondaryTileset, (int)uv);
            }
            if (!uv && !(uv = VoxelMesh_TileUV(b, x, y, &u0, &v0, &u1, &v1)))
                return;
            /* Brennan 2026-11-21 17:25 (image 7, Route 117 by the house: "a raised/tilted green grass block sticking up
             * higher than the surrounding ground"): Route 111's west edge south of its cliffs lies two levels under
             * the ring, and is drawn two rows north (its depth). The wall's foot was there, its top at the edge's own
             * row: it leant two tiles south, over the ring's lower terraces - the green slab. The top now stands over
             * the foot, an upright wall where the edge is drawn. (The ring's own shift there would do as well, but
             * beside Route 112 it differs from the map's by two rows: a saw-tooth of leaning walls.)
             * WJPC_EDGE_WALL_TOP_OLD=1: as before. */
            static int sTopOld = -1;
            if (sTopOld < 0)
                sTopOld = getenv("WJPC_EDGE_WALL_TOP_OLD") != NULL;
#define TOPZ(i, old) (sTopOld ? (old) : footZ[i])
            for (unsigned k = 0; k < last; ++k)
            {
                float hA = topH[k] - footH[k], hB = topH[k + 1] - footH[k + 1];
                float fA = hA < 1.0f ? hA : 1.0f, fB = hB < 1.0f ? hB : 1.0f;

                if (hA <= 0.05f && hB <= 0.05f)
                    continue;
                if (d == 0) /* faces south, on the map's north edge, where the belt's face ends */
                {
                    float xa = wx + along[k], xb = wx + along[k + 1];
                    float ua = u0 + (u1 - u0) * along[k], ub = u0 + (u1 - u0) * along[k + 1];

                    VoxelBuilder_Quad(b,
                        &(VoxelVertex){xa, footH[k],     footZ[k],     ua, v0 + (v1 - v0) * fA, SHADE_SOUTH},
                        &(VoxelVertex){xb, footH[k + 1], footZ[k + 1], ub, v0 + (v1 - v0) * fB, SHADE_SOUTH},
                        &(VoxelVertex){xb, belt,         TOPZ(k + 1, (float)y + beltZ), ub, v0, SHADE_SOUTH},
                        &(VoxelVertex){xa, belt,         TOPZ(k, (float)y + beltZ),     ua, v0, SHADE_SOUTH});
                }
                else
                {
                    float za = TOPZ(k, (float)y + along[k] + beltZ), zb = TOPZ(k + 1, (float)y + along[k + 1] + beltZ);
                    float va = v0 + (v1 - v0) * along[k], vb = v0 + (v1 - v0) * along[k + 1];

                    if (d == 2) /* faces east, on the west edge */
                        VoxelBuilder_Quad(b,
                            &(VoxelVertex){wx, topH[k + 1],  zb,           u0,                  vb, SHADE_EAST},
                            &(VoxelVertex){wx, topH[k],      za,           u0,                  va, SHADE_EAST},
                            &(VoxelVertex){wx, footH[k],     footZ[k],     u0 + (u1 - u0) * fA, va, SHADE_EAST},
                            &(VoxelVertex){wx, footH[k + 1], footZ[k + 1], u0 + (u1 - u0) * fB, vb, SHADE_EAST});
                    else /* faces west, on the east edge */
                        VoxelBuilder_Quad(b,
                            &(VoxelVertex){wx + 1.0f, topH[k],      za,           u1,                  va, SHADE_WEST},
                            &(VoxelVertex){wx + 1.0f, topH[k + 1],  zb,           u1,                  vb, SHADE_WEST},
                            &(VoxelVertex){wx + 1.0f, footH[k + 1], footZ[k + 1], u1 - (u1 - u0) * fB, vb, SHADE_WEST},
                            &(VoxelVertex){wx + 1.0f, footH[k],     footZ[k],     u1 - (u1 - u0) * fA, va, SHADE_WEST});
                }
            }
#undef TOPZ
            continue;
        }
        /* POL-56 (Brennan 2026-11-19 14:23, Route 120 south-west: "a light-blue skybox triangle is bleeding through
         * the trees/ground seam"): a grass strip of the belt there, not a tree - the same slope of the edge's drawing
         * closes any land belt under the edge, not only a wood. WJPC_SOUTH_SKIRT_TREES=1: trees only. */
        static int sTreesOnly = -1;
        if (sTreesOnly < 0)
            sTreesOnly = getenv("WJPC_SOUTH_SKIRT_TREES") != NULL;
        if (other == NULL && d == 1 && !inst->indoor
         && (TreeBeltAt(nx, ny) || (!sTreesOnly && VoxelWorld_BorderMetatile(nx, ny) >= 0 && !VoxelWorld_BorderIsWater(nx, ny))))
        {
            /*
             * South of the last map, a belt of trees: no wall stands in
             * front, its trunks lie flat at the belt's level. An edge lowered
             * under it on a drawn map ends that much further north, and the
             * slope from it up to the belt was open: through the crowns, the
             * clear colour at every tree (the Safari Zone's south-east, Route
             * 120). The edge cell's drawing goes on to the belt, point by
             * point of the lattice, as it does to a map at another level.
             */
            const VoxelMapInstance *ring = VoxelWorld_BeltRing(nx, ny); /* POL-30: was instance 0 */
            const int16_t *ours = VoxelRelief_Depth(inst, x, y);
            const int16_t *oursH = VoxelRelief_Cell(inst, x, y);
            const unsigned last = (VOXEL_RELIEF_SIDE - 1) * VOXEL_RELIEF_SIDE;
            float belt = (VoxelRelief_Base(ring) - VoxelRelief_Base(inst)) * 16.0f;
            /* (the belt as far south as its base is high, as the map is) */
            float beltZ = (float)y + 1.0f + belt / 16.0f;
            float level, shift;
            static int sSkirtZOld = -1;

            if (sSkirtZOld < 0)
                sSkirtZOld = getenv("WJPC_SOUTH_SKIRT_Z_OLD") != NULL;
            if (oursH == NULL || VoxelRelief_Belt(ring) != 0)
                continue;
            if (VoxelMesh_BorderLevel(nx, ny, &level, &shift))
            {
                belt += level * 16.0f;
                /* Brennan 2026-11-21 01:56 (image 7, Route 112: "massive stretched vertical pillars ... shooting
                 * straight up into the sky"): the belt's top is drawn as far south as its own shift says
                 * (EmitBorderNorth: y + shift), not at our edge. Where the belt stands levels over the edge (south of
                 * Route 112: 6-11), the skirt rose straight up from the edge to the belt's height - a wall of the
                 * edge cell's drawing (trees, rock) eleven tiles tall. Its top now meets the belt where the belt is
                 * drawn. WJPC_SOUTH_SKIRT_Z_OLD=1: as before. */
                if (!sSkirtZOld)
                    beltZ += shift;
            }
            /* Brennan 2026-11-21 17:25 (image 4, Route 112's south border: "stretched walls of rock and trees are
             * shooting straight up into the sky"): south of Route 112 the belt is the field's plain land (EmitFieldCell,
             * BeltField: it meets the map's edge exactly), but this skirt took its top from VoxelMesh_BorderLevel's
             * edge-fill mountain there - 3 to 11 levels over the edge - and drew the edge cell's grass up to it: long
             * green slabs five rows out. Beside the field's plain land no skirt, as beside it on the other sides
             * (21q). WJPC_EDGE_LAND_WALLS=1: as before. */
            {
                static int sLandWalls = -1;
                float wl2, ws2;
                if (sLandWalls < 0)
                    sLandWalls = getenv("WJPC_EDGE_LAND_WALLS") != NULL;
                if (!sLandWalls && FieldOn() && !BeltIsTree(nx, ny) && !BorderWaterLevel(nx, ny, &wl2, &ws2))
                    continue;
            }
            if (getenv("WJPC_EDGE_DUMP") != NULL)
                fprintf(stderr, "SOUTHSKIRT %d %d belt %.2f beltZ %.2f level %.2f shift %.2f tree %d\n", x, y, belt / 16.0f,
                        beltZ, level, shift, (int)TreeBeltAt(nx, ny));
            if (!uv && !(uv = VoxelMesh_TileUV(b, x, y, &u0, &v0, &u1, &v1)))
                return;
            for (unsigned k = 0; k + 1 < VOXEL_RELIEF_SIDE; ++k)
            {
                float hA = oursH[last + k], hB = oursH[last + k + 1];
                float zA = (float)y + 1.0f + (ours ? ours[last + k] : 0) / 16.0f;
                float zB = (float)y + 1.0f + (ours ? ours[last + k + 1] : 0) / 16.0f;
                float xa = wx + k / (float)(VOXEL_RELIEF_SIDE - 1);
                float xb = wx + (k + 1) / (float)(VOXEL_RELIEF_SIDE - 1);
                float ua = u0 + (u1 - u0) * k / (float)(VOXEL_RELIEF_SIDE - 1);
                float ub = u0 + (u1 - u0) * (k + 1) / (float)(VOXEL_RELIEF_SIDE - 1);

                if (belt - hA < 1.0f && belt - hB < 1.0f)
                    continue;
                VoxelBuilder_Quad(b,
                    &(VoxelVertex){xa, hA / 16.0f,   zA,                ua, v1, SHADE_TOP},
                    &(VoxelVertex){xb, hB / 16.0f,   zB,                ub, v1, SHADE_TOP},
                    &(VoxelVertex){xb, belt / 16.0f, beltZ,             ub, v0, SHADE_TOP},
                    &(VoxelVertex){xa, belt / 16.0f, beltZ,             ua, v0, SHADE_TOP});
            }
            continue;
        }
        if (other == NULL || other == inst || other->indoor)
            continue;
        /* both edges point by point, theirs over our base (a step where the
         * maps' bases differ, or where one edge stands over the other) */
        rebase16 = (VoxelRelief_Base(other) - VoxelRelief_Base(inst)) * 16.0f;
        SeamEdge(inst, x, y, d, ourH, ourZ, &stands);
        SeamEdge(other, nx, ny, d ^ 1, theirH, theirZ, NULL);
        for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
        {
            theirH[k] += rebase16;
            any = any || ourH[k] - theirH[k] > 0.8f;
        }
        if (getenv("WJPC_SEAM_DUMP") != NULL) // (test aid: each seam cell's two edges, point by point)
        {
            fprintf(stderr, "SEAM %d:%d %d %d d%d other %d:%d stands %x any %d lay %d/%d grid %d/%d ours", inst->mapGroup, inst->mapNum, x, y, d,
                    other->mapGroup, other->mapNum, stands, (int)any, inst->layoutId, other->layoutId,
                    VoxelRelief_Cell(inst, x, y) != NULL, VoxelRelief_Cell(other, nx, ny) != NULL);
            for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
                fprintf(stderr, " %.1f", ourH[k]);
            fprintf(stderr, " theirs");
            for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
                fprintf(stderr, " %.1f", theirH[k]);
            fprintf(stderr, "\n");
        }
        if (d == 1)
        {
            /*
             * A point stands as far south as it is high in the world
             * (voxel_relief.h), its map's base and all, so two maps meeting
             * at one level meet in the same row. Should their edges still lie
             * a row apart, the edge cell's drawing goes on south, 1:1, from
             * our edge to theirs at every point of the lattice - the water's
             * own animated tile, a band's slope as it falls -, never a gap
             * onto the clear colour.
             */
            const int16_t *ours = VoxelRelief_Depth(inst, x, y);
            const int16_t *theirs = VoxelRelief_Depth(other, nx, ny);
            const int16_t *oursH = VoxelRelief_Cell(inst, x, y);
            const int16_t *theirsH = VoxelRelief_Cell(other, nx, ny);
            /* their heights over our base, in pixels (and their depths: our
             * builder draws our base's) */
            float rebase = (VoxelRelief_Base(other) - VoxelRelief_Base(inst)) * 16.0f;
            const unsigned last = (VOXEL_RELIEF_SIDE - 1) * VOXEL_RELIEF_SIDE;
            float hA[VOXEL_RELIEF_SIDE], zA[VOXEL_RELIEF_SIDE];
            float hB[VOXEL_RELIEF_SIDE], zB[VOXEL_RELIEF_SIDE];
            float gap = 0.0f;
            bool meets = true;

            /* our south edge and their north edge, point by point of the
             * lattice: the same ground (a band's slope too) a row apart */
            for (unsigned k = 0; k < VOXEL_RELIEF_SIDE; ++k)
            {
                hA[k] = oursH ? oursH[last + k] : 0.0f;
                zA[k] = (float)y + 1.0f + (ours ? ours[last + k] : 0) / 16.0f;
                hB[k] = (theirsH ? theirsH[k] : 0.0f) + rebase;
                zB[k] = (float)y + 1.0f + ((theirs ? theirs[k] : 0) + rebase) / 16.0f;
                if (zB[k] - zA[k] > gap)
                    gap = zB[k] - zA[k];
                if (fabsf(hB[k] - hA[k]) > 1.0f)
                    meets = false;
            }
            /* (a map with an ease meets it with no gap: VoxelRelief_Stretch) */
            if (gap > 0.02f && meets && !VoxelRelief_Stretch(inst, NULL, NULL, NULL))
            {
                /* A row of the drawing a cell of the gap: a gap of more than
                 * one (ground two levels under the base: Route 111's south
                 * end over Mauville) repeats the edge row, never stretches it. */
                unsigned rows = (unsigned)ceilf(gap - 0.02f);
                float vb;

                if (!uv && !(uv = VoxelMesh_TileUV(b, x, y, &u0, &v0, &u1, &v1)))
                    return;
                vb = v0 + (v1 - v0) * (gap / (float)rows < 1.0f ? gap / (float)rows : 1.0f);
                for (unsigned s = 0; s < rows; ++s)
                {
                    float f0 = s / (float)rows, f1 = (s + 1) / (float)rows;

                    for (unsigned k = 0; k + 1 < VOXEL_RELIEF_SIDE; ++k)
                    {
                        float xa = wx + k / (float)(VOXEL_RELIEF_SIDE - 1);
                        float xb = wx + (k + 1) / (float)(VOXEL_RELIEF_SIDE - 1);
                        float ua = u0 + (u1 - u0) * k / (float)(VOXEL_RELIEF_SIDE - 1);
                        float ub = u0 + (u1 - u0) * (k + 1) / (float)(VOXEL_RELIEF_SIDE - 1);
#define SEAM_H(i, f) ((hA[i] + (hB[i] - hA[i]) * (f)) / 16.0f)
#define SEAM_Z(i, f) (zA[i] + (zB[i] - zA[i]) * (f))
                        VoxelBuilder_Quad(b,
                            &(VoxelVertex){xa, SEAM_H(k, f0),     SEAM_Z(k, f0),     ua, v0, SHADE_TOP},
                            &(VoxelVertex){xb, SEAM_H(k + 1, f0), SEAM_Z(k + 1, f0), ub, v0, SHADE_TOP},
                            &(VoxelVertex){xb, SEAM_H(k + 1, f1), SEAM_Z(k + 1, f1), ub, vb, SHADE_TOP},
                            &(VoxelVertex){xa, SEAM_H(k, f1),     SEAM_Z(k, f1),     ua, vb, SHADE_TOP});
#undef SEAM_H
#undef SEAM_Z
                    }
                }
                /* a step down is hung from where the ground now ends */
                southGap = gap;
            }
            else if (gap > 0.02f && !meets && !VoxelRelief_Stretch(inst, NULL, NULL, NULL))
            {
                /* Project QA pattern B (Brennan 2026-11-30 "Yes, start with A and B"): the map south of us stands a
                 * whole level or more higher, so its edge is drawn that many rows further south (a point h up stands
                 * h rows south), and nothing filled the rows between: our ground ended a row short of the foot of
                 * their step, a slot open onto the clear colour along the seam (Route 127 / Route 128, tiles 55-61:
                 * the long sky line at the cliff's foot; their wall is left out there too, its tiles' top pixels
                 * being see-through). Inside one map the lower ground runs on to the step's foot; here our ground
                 * runs on, flat at its own height, to where theirs is drawn - only at points where theirs is higher
                 * (a lower neighbour is closed by our own wall below). WJPC_SEAM_STEP_OLD=1: open as before. */
                static int sStepOld = -1;
                if (sStepOld < 0)
                    sStepOld = getenv("WJPC_SEAM_STEP_OLD") != NULL;
                if (!sStepOld)
                {
                    if (!uv && !(uv = VoxelMesh_TileUV(b, x, y, &u0, &v0, &u1, &v1)))
                        return;
                    /* Project QA Change 14 (Brennan, Route124_15: "the little section in the before needs fixed not the whole
                     * rock"): the foot of a cliff's face runs on as the ground at that foot - the sea, by the cut record of
                     * the square it meets -, not as the face laid flat (a dark square of rock on the water behind Route
                     * 126's rock). */
                    float fu0 = u0, fv0 = v0, fu1 = u1, fv1 = v1;
                    {
                        float cf;
                        int cg = -1, cw;
                        unsigned cs;

                        if (fabsf(hA[0] - hA[VOXEL_RELIEF_SIDE - 1]) < 1.0f && VoxelRelief_Cut(other, nx, ny, &cf, &cg, &cw, &cs) != -1
                         && cg >= 0 && fabsf(cf * 16.0f + rebase - hA[0]) < 2.0f && !MetatileUV(b, cg, &fu0, &fv0, &fu1, &fv1))
                            fu0 = u0, fv0 = v0, fu1 = u1, fv1 = v1;
                    }
                    for (unsigned k = 0; k + 1 < VOXEL_RELIEF_SIDE; ++k)
                    {
                        float xa = wx + k / (float)(VOXEL_RELIEF_SIDE - 1);
                        float xb = wx + (k + 1) / (float)(VOXEL_RELIEF_SIDE - 1);
                        float ua = fu0 + (fu1 - fu0) * k / (float)(VOXEL_RELIEF_SIDE - 1);
                        float ub = fu0 + (fu1 - fu0) * (k + 1) / (float)(VOXEL_RELIEF_SIDE - 1);
                        float da = zB[k] - zA[k], db = zB[k + 1] - zA[k + 1];

                        /* (Project QA Change 13, Change 12 Route124_15 box 0 "weird box here": in those rows the other
                         * map draws its own ground too where it is low - Route 126's sea beside its rock, at Route
                         * 124's foot's height - and the two flickered as a striped square. The fill lies 1/64 level
                         * under: theirs shows where they have ground, ours fills the rest. WJPC_SEAM_FILL_LEVEL=1: as
                         * before.) */
                        static float sSink = -1.0f;
                        if (sSink < 0.0f)
                            sSink = getenv("WJPC_SEAM_FILL_LEVEL") != NULL ? 0.0f : getenv("WJPC_SEAM_FILL_SINK") ? (float)atof(getenv("WJPC_SEAM_FILL_SINK")) : 1.0f / 256.0f;
                        if (hB[k] <= hA[k] + 1.0f || hB[k + 1] <= hA[k + 1] + 1.0f || (da <= 0.02f && db <= 0.02f))
                            continue;
                        /* (a tile of it a row, never one stretched over them all) */
                        const unsigned rows = (unsigned)fmaxf(1.0f, ceilf(fmaxf(da, db) - 0.02f));
                        for (unsigned r = 0; r < rows; ++r)
                        {
                            const float a0 = fminf((float)r, da), a1 = fminf(r + 1.0f, da), b0 = fminf((float)r, db), b1 = fminf(r + 1.0f, db);

                            VoxelBuilder_Quad(b,
                                /* (its first edge is our ground's own: sunk there too, light specks showed along the seam) */
                                &(VoxelVertex){xa, hA[k] / 16.0f - (r > 0 ? sSink : 0.0f),     zA[k] + a0,     ua, fv0, SHADE_TOP},
                                &(VoxelVertex){xb, hA[k + 1] / 16.0f - (r > 0 ? sSink : 0.0f), zA[k + 1] + b0, ub, fv0, SHADE_TOP},
                                &(VoxelVertex){xb, hA[k + 1] / 16.0f - sSink, zA[k + 1] + b1, ub, fv0 + (fv1 - fv0) * (b1 - b0), SHADE_TOP},
                                &(VoxelVertex){xa, hA[k] / 16.0f - sSink,     zA[k] + a1,     ua, fv0 + (fv1 - fv0) * (a1 - a0), SHADE_TOP});
                        }
                    }
                }
            }
        }
        if (!any)
            continue;
        if (!uv && !(uv = VoxelMesh_TileUV(b, x, y, &u0, &v0, &u1, &v1)))
            return;
        /* a wall of the cell's own drawing from their edge up to ours, each
         * stretch of the lattice where ours stands over theirs, at our
         * edge's points (a point h up stands h rows south) */
        for (unsigned k = 0; k + 1 < VOXEL_RELIEF_SIDE; ++k)
        {
            const float last = (float)(VOXEL_RELIEF_SIDE - 1);
            float ta = ourH[k] / 16.0f, tb = ourH[k + 1] / 16.0f;
            float la = fminf(theirH[k], ourH[k]) / 16.0f, lb = fminf(theirH[k + 1], ourH[k + 1]) / 16.0f;
            float fa = fminf(1.0f, ta - la), fb = fminf(1.0f, tb - lb);
            float ka = k / last, kb = (k + 1) / last;

            if ((ta - la <= 0.05f && tb - lb <= 0.05f) || !((stands >> k) & 1u))
                continue;
            /* (Change 14: a cliff's face in the map's first row stands in the very plane of this wall - dark bars in turn with the rock,
             * Route 127 (14,0) north of Mossdeep: the face closes it) */
            if (d == 0)
            {
                const int16_t *own = VoxelRelief_Cell(inst, x, y);
                const unsigned foot = (VOXEL_RELIEF_SIDE - 1) * VOXEL_RELIEF_SIDE;

                if (own != NULL && own[foot + k] <= own[k] - 12 && own[foot + k + 1] <= own[k + 1] - 12)
                    continue;
            }
            if (d == 0) /* faces north, at the north edge */
            {
                float za = (float)y + ourZ[k], zb = (float)y + ourZ[k + 1];
                float ua = u0 + (u1 - u0) * ka, ub = u0 + (u1 - u0) * kb;

                VoxelBuilder_Quad(b,
                    &(VoxelVertex){wx + kb, tb, zb, ub, v0,                 SHADE_NORTH},
                    &(VoxelVertex){wx + ka, ta, za, ua, v0,                 SHADE_NORTH},
                    &(VoxelVertex){wx + ka, la, za, ua, v0 + (v1 - v0) * fa, SHADE_NORTH},
                    &(VoxelVertex){wx + kb, lb, zb, ub, v0 + (v1 - v0) * fb, SHADE_NORTH});
            }
            else if (d == 1) /* faces south, at the south edge */
            {
                float za = (float)y + 1.0f + ourZ[k] + southGap, zb = (float)y + 1.0f + ourZ[k + 1] + southGap;
                float ua = u0 + (u1 - u0) * ka, ub = u0 + (u1 - u0) * kb;

                VoxelBuilder_Quad(b,
                    &(VoxelVertex){wx + ka, ta, za, ua, v1,                 SHADE_SOUTH},
                    &(VoxelVertex){wx + kb, tb, zb, ub, v1,                 SHADE_SOUTH},
                    &(VoxelVertex){wx + kb, lb, zb, ub, v1 - (v1 - v0) * fb, SHADE_SOUTH},
                    &(VoxelVertex){wx + ka, la, za, ua, v1 - (v1 - v0) * fa, SHADE_SOUTH});
            }
            else
            {
                float za = (float)y + ka + ourZ[k], zb = (float)y + kb + ourZ[k + 1];
                float va = v0 + (v1 - v0) * ka, vb = v0 + (v1 - v0) * kb;

                if (d == 2) /* faces west, at the west edge */
                    VoxelBuilder_Quad(b,
                        &(VoxelVertex){wx, ta, za, u0,                 va, SHADE_WEST},
                        &(VoxelVertex){wx, tb, zb, u0,                 vb, SHADE_WEST},
                        &(VoxelVertex){wx, lb, zb, u0 + (u1 - u0) * fb, vb, SHADE_WEST},
                        &(VoxelVertex){wx, la, za, u0 + (u1 - u0) * fa, va, SHADE_WEST});
                else /* faces east, at the east edge */
                    VoxelBuilder_Quad(b,
                        &(VoxelVertex){wx + 1.0f, tb, zb, u1,                 vb, SHADE_EAST},
                        &(VoxelVertex){wx + 1.0f, ta, za, u1,                 va, SHADE_EAST},
                        &(VoxelVertex){wx + 1.0f, la, za, u1 - (u1 - u0) * fa, va, SHADE_EAST},
                        &(VoxelVertex){wx + 1.0f, lb, zb, u1 - (u1 - u0) * fb, vb, SHADE_EAST});
            }
        }
        /* Audit #20 (Brennan 2026-11-23 21:03, Route 131 / Pacifidlog: "fix this issue, use the sea around it"): down a
         * west or east seam each row's wall stands where its row is drawn, as far south as it is high; where the next
         * row south is a level higher it is drawn a row further south, and the slope of ground between the two rows
         * (a cliff's face, Pacifidlog's east rocks at rows 33-34) had no wall under it: a gap onto the sky down to the
         * sea beside it. The wall goes on from this row's south end to the next row's north end, down to the other
         * map's edge (the sea's level there). WJPC_SEAM_ROW_GAP_OPEN=1: as before. */
        if ((d == 2 || d == 3) && y + 1 < inst->originY + inst->height && VoxelWorld_GetInstanceAt(nx, ny + 1) == other)
        {
            static int sOpen = -1;
            float nH[VOXEL_RELIEF_SIDE], nZ[VOXEL_RELIEF_SIDE], tH[VOXEL_RELIEF_SIDE], tZ[VOXEL_RELIEF_SIDE];
            const unsigned last = VOXEL_RELIEF_SIDE - 1;
            float zEnd, zNext;

            if (sOpen < 0)
                sOpen = getenv("WJPC_SEAM_ROW_GAP_OPEN") != NULL;
            if (sOpen)
                continue;
            SeamEdge(inst, x, y + 1, d, nH, nZ, NULL);
            SeamEdge(other, nx, ny + 1, d ^ 1, tH, tZ, NULL);
            zEnd = (float)y + 1.0f + ourZ[last];
            zNext = (float)y + 1.0f + nZ[0];
            if (zNext - zEnd > 0.02f)
            {
                float ta = ourH[last] / 16.0f, tb = nH[0] / 16.0f;
                float la = fminf(theirH[last], ourH[last]) / 16.0f, lb = fminf(tH[0] + rebase16, nH[0]) / 16.0f;
                float fa = fminf(1.0f, ta - la), fb = fminf(1.0f, tb - lb);
                float ex = d == 2 ? wx : wx + 1.0f;

                if (ta - la > 0.05f || tb - lb > 0.05f)
                {
                    if (d == 2)
                        VoxelBuilder_Quad(b,
                            &(VoxelVertex){ex, ta, zEnd,  u0,                  v1, SHADE_WEST},
                            &(VoxelVertex){ex, tb, zNext, u0,                  v1, SHADE_WEST},
                            &(VoxelVertex){ex, lb, zNext, u0 + (u1 - u0) * fb, v1, SHADE_WEST},
                            &(VoxelVertex){ex, la, zEnd,  u0 + (u1 - u0) * fa, v1, SHADE_WEST});
                    else
                        VoxelBuilder_Quad(b,
                            &(VoxelVertex){ex, tb, zNext, u1,                  v1, SHADE_EAST},
                            &(VoxelVertex){ex, ta, zEnd,  u1,                  v1, SHADE_EAST},
                            &(VoxelVertex){ex, la, zEnd,  u1 - (u1 - u0) * fa, v1, SHADE_EAST},
                            &(VoxelVertex){ex, lb, zNext, u1 - (u1 - u0) * fb, v1, SHADE_EAST});
                }
            }
        }
    }
}

/*
 * A cell's cliffs (voxel_relief.h), wherever its west, east or south edge
 * stands over its neighbour's. Down the west and east the rock's own edge
 * goes on to the ground, each pixel of the drawing's edge column drawn down
 * as far as the step falls: the camera sees such a wall edge on, and what
 * it shows is the rock's outline going down, never a sliver of anything
 * else (a cut tile's clear background stays clear down it too). Down the
 * south, the mountain's face (`wall`, or none for VOXEL_RELIEF_NO_FACE), a
 * level of it a level of the wall. Never the north edge, the back.
 */
/*
 * Whether a back stands as a wall straight up (EmitNorthFace): the cell north
 * of it in the same map, a level and the fill's two pixels under it lower
 * somewhere along the edge.
 */
#define VOXEL_NORTH_FACE_MIN 18     /* pixels: a level, and the fill's two under it */

static bool NorthFaceStands(const VoxelMapInstance *inst, int x, int y, const int16_t *g)
{
    const int n = VOXEL_RELIEF_SIDE - 1;
    const int16_t *o;

    if (VoxelWorld_GetInstanceAt(x, y - 1) != inst)
        return false;
    o = VoxelRelief_Cell(inst, x, y - 1);
    for (int k = 0; k <= n; ++k)
        if (g[k] - (o != NULL ? o[n * VOXEL_RELIEF_SIDE + k] : 0) >= VOXEL_NORTH_FACE_MIN)
            return true;
    return false;
}

/* a side's corners pushed south to the back's wall at z `wall` */
static void WallClip(float wall, float *za, float *zb, float *zc, float *zd)
{
    *za = fmaxf(*za, wall);
    *zb = fmaxf(*zb, wall);
    *zc = fmaxf(*zc, wall);
    *zd = fmaxf(*zd, wall);
}

/* a step between two stretches of a back's wall: the side of the rock at x,
 * from za to zb, from `bot` up to `top` pixels, a tile a level */
static void WallStep(VoxelBuilder *b, float x, float za, float zb, float bot, float top, bool west,
                     float u0, float v0, float u1, float v1)
{
    for (float h0 = bot; h0 < top; h0 = floorf(h0 / 16.0f + 1.0f) * 16.0f)
    {
        float h1 = fminf(top, floorf(h0 / 16.0f + 1.0f) * 16.0f), base = floorf(h0 / 16.0f) * 16.0f;
        float va = v1 + (v0 - v1) * (h0 - base) / 16.0f, vb = v1 + (v0 - v1) * (h1 - base) / 16.0f;
        float ua = u0 + (u1 - u0) * (za - floorf(za)), ub = ua + (u1 - u0) * fminf(1.0f, zb - za);

        if (west)
            VoxelBuilder_Quad(b, &(VoxelVertex){x, h0 / 16.0f, za, ua, va, SHADE_WEST},
                              &(VoxelVertex){x, h0 / 16.0f, zb, ub, va, SHADE_WEST},
                              &(VoxelVertex){x, h1 / 16.0f, zb, ub, vb, SHADE_WEST},
                              &(VoxelVertex){x, h1 / 16.0f, za, ua, vb, SHADE_WEST});
        else
            VoxelBuilder_Quad(b, &(VoxelVertex){x, h0 / 16.0f, zb, ub, va, SHADE_EAST},
                              &(VoxelVertex){x, h0 / 16.0f, za, ua, va, SHADE_EAST},
                              &(VoxelVertex){x, h1 / 16.0f, za, ua, vb, SHADE_EAST},
                              &(VoxelVertex){x, h1 / 16.0f, zb, ub, vb, SHADE_EAST});
    }
}

/* the part of a wall polygon at or under (sign 1) or at or over (sign -1)
 * `limit`, in height (or in z, `onZ`): its corners and where its edges
 * cross it */
static int ClipWall(const VoxelVertex *in, int n, float limit, float sign, bool onZ, VoxelVertex *out)
{
    int m = 0;

    for (int i = 0; i < n; ++i)
    {
        const VoxelVertex *a = &in[i], *c = &in[(i + 1) % n];
        float da = sign * ((onZ ? a->z : a->y) - limit), dc = sign * ((onZ ? c->z : c->y) - limit);

        if (da <= 0.0f)
            out[m++] = *a;
        if ((da < 0.0f && dc > 0.0f) || (da > 0.0f && dc < 0.0f))
        {
            float t = da / (da - dc);
            VoxelVertex v = *a;

            v.x += (c->x - a->x) * t;
            v.y += (c->y - a->y) * t;
            v.z += (c->z - a->z) * t;
            v.u += (c->u - a->u) * t;
            v.v += (c->v - a->v) * t;
            out[m++] = v;
        }
    }
    return m;
}

/* a fan from the first corner, two triangles a quad */
static void WallFan(VoxelBuilder *b, const VoxelVertex *p, int n)
{
    for (int i = 1; i + 1 < n; i += 2)
        VoxelBuilder_Quad(b, &p[0], &p[i], &p[i + 1], &p[i + 2 < n ? i + 2 : i + 1]);
}

/*
 * A wall standing more than a level, a tile a level: the quad `p` (its
 * corners round it, placed) cut in bands down from `top`, each band the
 * tile again, its row v0 at the band's top and v1 a level down. Stretched
 * over the whole height, a wall of a cave carved deep (Meteor Falls' sides,
 * nine levels and more) was one tile smeared to a few dark rows. A south
 * wall keeps the u of its corners; a west or east one (`across` 1 or -1)
 * takes it from where it stands in the world, a tile a cell of z from u0 to
 * u1 (-1: the other way), cut where the cells meet: on a drawn map its
 * points stand as far south as they are high, and such a wall runs over
 * several cells of z.
 */
static void WallBandsOf(VoxelBuilder *b, const VoxelVertex *p, int corners, float top, float v0, float v1,
                        int across, float u0, float u1)
{
    float lo = p[0].y;

    for (int i = 1; i < corners; ++i)
        lo = fminf(lo, p[i].y);
    for (float band = top; band > lo + 1.0f / 64.0f; band -= 1.0f)
    {
        VoxelVertex under[8], piece[8];
        int n = ClipWall(p, corners, band, 1.0f, false, under);
        float zlo, zhi;

        n = ClipWall(under, n, band - 1.0f, -1.0f, false, piece);
        if (n < 3)
            continue;
        for (int i = 0; i < n; ++i)
            piece[i].v = v0 + (v1 - v0) * (band - piece[i].y);
        if (across == 0)
        {
            WallFan(b, piece, n);
            continue;
        }
        zlo = zhi = piece[0].z;
        for (int i = 1; i < n; ++i)
        {
            zlo = fminf(zlo, piece[i].z);
            zhi = fmaxf(zhi, piece[i].z);
        }
        for (float cell = floorf(zlo); cell < zhi; cell += 1.0f)
        {
            VoxelVertex south[12], tile[12];
            int m = ClipWall(piece, n, cell + 1.0f, 1.0f, true, south);

            m = ClipWall(south, m, cell, -1.0f, true, tile);
            if (m < 3)
                continue;
            for (int i = 0; i < m; ++i)
                tile[i].u = across > 0 ? u0 + (u1 - u0) * (tile[i].z - cell) : u1 - (u1 - u0) * (tile[i].z - cell);
            WallFan(b, tile, m);
        }
    }
}

static void WallBands(VoxelBuilder *b, const VoxelVertex p[4], float top, float v0, float v1,
                      int across, float u0, float u1)
{
    WallBandsOf(b, p, 4, top, v0, v1, across, u0, u1);
}

#define EVER_GRANDE_LAYOUT 9   /* LAYOUT_EVER_GRANDE_CITY */
/*
 * Project QA Change 14 (Meteor Falls 1F beside its way out, a black triangle in the foot of the wall): where the ground
 * beside a wall steps up to the south - a ledge seen from behind, which the game's drawing leaves out - the walls of the
 * two squares end each at its own ground, and a height is drawn as far south as it is high: between the north square's
 * wall and the ledge's edge a triangle of the wall stayed open. Closed with the wall's own face. Caves only (outdoors a
 * ledge has a back of its own, EmitNorthFace). `d` 0: the wall faces west, 1: east; `o`, `os`: the ground beside this
 * square and its depth. WJPC_LEDGE_SIDE_OPEN=1: open, as before; WJPC_LEDGE_SIDE_DUMP=1 lists them.
 */
static void EmitLedgeSide(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, int d, const int16_t *g,
                          const int16_t *o, const int16_t *os, bool face, float u0, float v0, float u1, float v1)
{
    const int n = VOXEL_RELIEF_SIDE - 1, R = VOXEL_RELIEF_SIDE, nx = d == 0 ? x - 1 : x + 1, e = d == 0 ? n : 0;
    static int sOff = -1, sDump = -1;
    const int16_t *c, *cs;
    int hi = o[e], ours = g[d == 0 ? 0 : n], lo, los;

    if (sOff < 0)
    {
        sOff = getenv("WJPC_LEDGE_SIDE_OPEN") != NULL;
        sDump = getenv("WJPC_LEDGE_SIDE_DUMP") != NULL;
    }
    if (sOff || !inst->underground || VoxelWorld_GetInstanceAt(nx, y - 1) != inst)
        return;
    c = VoxelRelief_Cell(inst, nx, y - 1);
    cs = c != NULL ? VoxelRelief_Depth(inst, nx, y - 1) : NULL;
    lo = c != NULL ? c[n * R + e] : 0;
    los = cs != NULL ? cs[n * R + e] : 0;
    /* (a wall over the ledge, not the ledge running on level: there it stood behind the edge as a fin) */
    if (hi - lo < 3 || ours - hi < 3 || os[e] <= los)
        return;
    if (sDump)
        fprintf(stderr, "LEDGESIDE layout %d (%d,%d) %s from %d to %d px\n", inst->layoutId, x - inst->originX, y - inst->originY,
                d == 0 ? "west" : "east", lo, hi);
    {
        const float xe = (float)(d == 0 ? x : x + 1), shade = d == 0 ? SHADE_WEST : SHADE_EAST;
        const float yl = lo / 16.0f, yh = hi / 16.0f, zn = y + los / 16.0f, zs = y + os[e] / 16.0f;
        const VoxelVertex up = {xe, yh, zs, u0, v0, shade}, foot = {xe, yl, zs, u0, v0, shade}, back = {xe, yl, zn, u0, v0, shade};

        if (face)
        {
            const VoxelVertex west[3] = {up, foot, back}, east[3] = {up, back, foot};

            WallBandsOf(b, d == 0 ? west : east, 3, ceilf(yh - 0.01f), v0, v1, d == 0 ? 1 : -1, u0, u1);
        }
        else
        {
            /* (the edge column of its drawing, half a pixel in, as the wall beside it) */
            const float ue = d == 0 ? u0 + (u1 - u0) / 32.0f : u1 - (u1 - u0) / 32.0f;
            const VoxelVertex p = {xe, yh, zs, ue, v0 + (v1 - v0) * 0.25f, SHADE_TOP}, q = {xe, yl, zs, ue, v0 + (v1 - v0) * 0.25f, SHADE_TOP},
                              r = {xe, yl, zn, ue, v0, SHADE_TOP};

            b->artShaded = true;
            if (d == 0)
                VoxelBuilder_Quad(b, &r, &p, &q, &r);
            else
                VoxelBuilder_Quad(b, &p, &r, &r, &q);
            b->artShaded = false;
        }
    }
}

/* Project QA Change 14 (Route 120's ledge by the long grass, Route 118's: a thin dark line on the grass beside it): the low upright
 * side of a ledge's lip in the grass (6 px; the rock ledges of Jagged Pass are 8) faces away from the sun, and by its facing it had the
 * walls' light. It takes the ground's (shade + 4: voxel_gl.c, vFlat). WJPC_LEDGE_LIP_DARK=1: as before. */
static bool LedgeLipSide(const VoxelMapInstance *inst, int x, int y, float height)
{
    static int sDark = -1;
    unsigned behavior;

    if (sDark < 0)
        sDark = getenv("WJPC_LEDGE_LIP_DARK") != NULL;
    if (sDark || inst->indoor || inst->underground || height > 7.0f / 16.0f)
        return false;
    behavior = VoxelWorld_GetMetatileBehavior(x, y);
    return behavior >= MB_JUMP_EAST && behavior <= MB_JUMP_SOUTHWEST;
}

static void EmitCliffWalls(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                           const int16_t *g, const int16_t *s, int wall, int art, int artY,
                           unsigned sides, bool backed)
{
    if (DebugSkipEmit("EmitCliffWalls"))
        return;
    static const int16_t kLevel[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    const int n = VOXEL_RELIEF_SIDE - 1, R = VOXEL_RELIEF_SIDE;
    float f0, g0, f1, g1;      /* the face */
    float o0, p0, o1, p1;      /* the cell's own drawing */
    /* Project QA Change 11 (Brennan, Change 9 Part 1 EverGrandeCity_00 #1 "the cliff on the left look out of place
     * and discolored", Part 5 Route128_03 #1 - the same west cliff seen from the sea): Ever Grande's west edge
     * (its column of the General's 0x073, the striped rock's slope) stood its block walls in that drawing - dark
     * diagonal stripes, unlike every other cliff face there. They wear the town's cliff face 0x07C as the rest do.
     * WJPC_EG_WEST_073=1: as before. */
    static int sEgOld = -1;
    if (sEgOld < 0)
        sEgOld = getenv("WJPC_EG_WEST_073") != NULL;
    if (wall == 0x073 && inst->layoutId == EVER_GRANDE_LAYOUT && !sEgOld)
        wall = 0x07C;
    bool face = wall != VOXEL_RELIEF_NO_FACE && MetatileUV(b, wall, &f0, &g0, &f1, &g1);
    bool own = art >= 0 ? MetatileUV(b, art, &o0, &p0, &o1, &p1)
                        : VoxelMesh_TileUV(b, x, artY, &o0, &p0, &o1, &p1);
    /* a hand-built block: its west and east walls are the face as well */
    bool blockWalls = face && (sides & VOXEL_RELIEF_BLOCK_WALLS) != 0;
    /* a back standing straight up (EmitNorthFace): the sides stop at it. Run
     * on at 45 degrees as the old sloped back was, their north end hung past
     * the wall as a fin over the lower ground beside it */
    const bool walled = backed && NorthFaceStands(inst, x, y, g);
    static int sWallDump = -1;
    if (sWallDump < 0)
        sWallDump = getenv("WJPC_WALL_DUMP") != NULL;   /* (test aid: each cell's cliff wall tile) */
    if (sWallDump)
        fprintf(stderr, "CLIFFWALL %d %d wall %03x art %d artY %d sides %x face %d own %d block %d\n", x, y, wall, art, artY,
                sides, (int)face, (int)own, (int)blockWalls);

    for (int d = 0; d < 3; ++d)
    {
        int nx = x + (d == 0 ? -1 : d == 1 ? 1 : 0), ny = y + (d == 2 ? 1 : 0), st;
        const int16_t *o = NULL, *os = NULL;

        if (d == 2 ? !face : !(own || blockWalls))
            continue;
        if (VoxelWorld_GetInstanceAt(nx, ny) == inst)
        {
            o = VoxelRelief_Cell(inst, nx, ny);
            os = o != NULL ? VoxelRelief_Depth(inst, nx, ny) : NULL;
        }
        if (o == NULL)
            o = os = kLevel;
        if (d < 2 && !(sides & VOXEL_RELIEF_THIN_DECK) && o != kLevel)
        {
            /* beside a bridge's thin deck: the water under it runs up to
             * this cell's side, walled down to the water (seen past the
             * deck's edge, the gap under it showed the void) */
            static VOXEL_TLS int16_t under[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
            float nfoot;
            int ng, nw;
            unsigned ns = 0;

            if (VoxelRelief_Cut(inst, nx, ny, &nfoot, &ng, &nw, &ns) != -1 && (ns & VOXEL_RELIEF_THIN_DECK))
            {
                for (int i = 0; i < R * R; ++i)
                    under[i] = (int16_t)lroundf(nfoot * 16.0f);
                o = under;
            }
        }
        if (d < 2 && o != kLevel && !(sides & VOXEL_RELIEF_THIN_DECK) && (blockWalls || ((sides >> (d == 0 ? 0u : 4u)) & 1u)))
            EmitLedgeSide(b, inst, x, y, d, g, o, os, blockWalls, blockWalls ? f0 : o0, blockWalls ? g0 : p0, blockWalls ? f1 : o1,
                          blockWalls ? g1 : p1);
        /* A wall the same all along the edge and more than a level tall
         * (the rock round a cave carved deep): one piece the edge long, cut
         * a tile a level (WallBands), not four */
        st = 1;
        if ((d == 2 ? face : blockWalls) && !(sides & VOXEL_RELIEF_THIN_DECK))
        {
            int a0 = d == 0 ? 0 : d == 1 ? n : n * R, c0 = d == 0 ? n : 0;
            int along = d == 2 ? 1 : R;
            bool same = g[a0] - o[c0] > 16;

            for (int k = 1; k <= n && same; ++k)
                same = g[a0 + k * along] == g[a0] && o[c0 + k * along] == o[c0]
                    && s[a0 + k * along] == s[a0] && os[c0 + k * along] == os[c0];
            if (same)
                st = n;
        }
        for (int k = 0; k < n; k += st)
        {
            /* ours at a and b, theirs at c and d, along the edge */
            int ia, ib, ic, id;
            float ta, tb, ba, bb, za, zb, zc, zd, xa, xb;

            if (d == 0)
            {
                ia = k * R; ib = (k + st) * R; ic = k * R + n; id = (k + st) * R + n;
            }
            else if (d == 1)
            {
                ia = k * R + n; ib = (k + st) * R + n; ic = k * R; id = (k + st) * R;
            }
            else
            {
                ia = n * R + k; ib = n * R + k + st; ic = k; id = k + st;
            }
            if (g[ia] - o[ic] <= 0 && g[ib] - o[id] <= 0)
                continue;
            /* The edge column's pixels of this stretch that the tile clears
             * are the ground beside the rock, not rock: no wall stands on
             * them (a flank's sand corner hung from the rock as a flat
             * yellow triangle) */
            if (d < 2 && !blockWalls && !((sides >> ((d == 0 ? 0u : 4u) + (unsigned)k)) & 1u))
                continue;
            ta = g[ia] / 16.0f; tb = g[ib] / 16.0f;
            ba = (g[ia] > o[ic] ? o[ic] : g[ia]) / 16.0f;
            bb = (g[ib] > o[id] ? o[id] : g[ib]) / 16.0f;
            if (sides & VOXEL_RELIEF_THIN_DECK)
            {
                /* (Mt. Chimney's walkway over the lava: a block a level deep - Brennan 2026-12-17 18:50, "needs to be
                 * a 3D overhang ... a cube rectangle overhang"; a bridge's planks 4 px) */
                /* (its upright faces are EmitChimneyDeck's; these lean back under it and showed as a dark band
                 * under the front, 19:00) */
                const bool chimney = inst->layoutId == MT_CHIMNEY_LAYOUT && getenv("WJPC_CHIMNEY_DECK_OFF") == NULL;
                if (chimney)
                    continue;
                ba = fmaxf(ba, ta - VOXEL_RELIEF_DECK_EDGE);
                bb = fmaxf(bb, tb - VOXEL_RELIEF_DECK_EDGE);
            }
            if (d == 2)
            {
                float ua = f0 + (f1 - f0) * k / n, ub = f0 + (f1 - f0) * (k + st) / n;
                float dva = (g1 - g0) * fminf(1.0f, ta - ba), dvb = (g1 - g0) * fminf(1.0f, tb - bb);

                xa = x + k / (float)n; xb = x + (k + st) / (float)n;
                za = y + 1 + s[ia] / 16.0f; zb = y + 1 + s[ib] / 16.0f;
                zc = y + 1 + os[ic] / 16.0f; zd = y + 1 + os[id] / 16.0f;
                if (ta - ba > 1.0f || tb - bb > 1.0f)
                {
                    const VoxelVertex p[4] = {{xa, ta, za, ua, g0, SHADE_SOUTH}, {xb, tb, zb, ub, g0, SHADE_SOUTH},
                                              {xb, bb, zd, ub, g0, SHADE_SOUTH}, {xa, ba, zc, ua, g0, SHADE_SOUTH}};

                    WallBands(b, p, fmaxf(ta, tb), g0, g1, 0, 0.0f, 0.0f);
                }
                else
                    VoxelBuilder_Quad(b, &(VoxelVertex){xa, ta, za, ua, g0, SHADE_SOUTH},
                                      &(VoxelVertex){xb, tb, zb, ub, g0, SHADE_SOUTH},
                                      &(VoxelVertex){xb, bb, zd, ub, g0 + dvb, SHADE_SOUTH},
                                      &(VoxelVertex){xa, ba, zc, ua, g0 + dva, SHADE_SOUTH});
            }
            else if (blockWalls)
            {
                /* the face down the side, as down the south, laid on the
                 * wall where it stands in the world: across it by its z,
                 * down it from the level its top is at (a taller wall
                 * stretches it). A block's side beside a face is two
                 * pieces (the rows of two cells): mapped by the world they
                 * read as the one wall they are. Seen from the east the
                 * south is on the left, so that one runs the other way. */
                float xe = (float)(d == 0 ? x : x + 1);
                float shade = d == 0 ? SHADE_WEST : SHADE_EAST;
                float zm, yt;

                za = y + k / (float)n + s[ia] / 16.0f;
                zb = y + (k + st) / (float)n + s[ib] / 16.0f;
                zc = y + k / (float)n + os[ic] / 16.0f;
                zd = y + (k + st) / (float)n + os[id] / 16.0f;
                if (walled)
                    WallClip(y + (d == 0 ? fmaxf(s[0], s[1]) : fmaxf(s[n - 1], s[n])) / 16.0f, &za, &zb, &zc, &zd);
                zm = floorf((za + zb + zc + zd) * 0.25f);
                yt = ceilf(fmaxf(ta, tb) - 0.01f);
#define WALL_U(z) (d == 0 ? f0 + (f1 - f0) * fminf(1.0f, fmaxf(0.0f, (z) - zm)) \
                          : f1 - (f1 - f0) * fminf(1.0f, fmaxf(0.0f, (z) - zm)))
#define WALL_V(h) (g0 + (g1 - g0) * fminf(1.0f, fmaxf(0.0f, yt - (h))))
                if (yt - fminf(ba, bb) > 1.0f)
                {
                    /* (facing east, its corners the other way round) */
                    const VoxelVertex p[4] = {
                        {xe, ta, za, 0.0f, 0.0f, shade}, {xe, tb, zb, 0.0f, 0.0f, shade},
                        {xe, bb, zd, 0.0f, 0.0f, shade}, {xe, ba, zc, 0.0f, 0.0f, shade}};
                    const VoxelVertex q[4] = {p[1], p[0], p[3], p[2]};

                    WallBands(b, d == 0 ? p : q, yt, g0, g1, d == 0 ? 1 : -1, f0, f1);
                }
                else if (d == 0) /* faces west */
                    VoxelBuilder_Quad(b, &(VoxelVertex){xe, ta, za, WALL_U(za), WALL_V(ta), shade},
                                      &(VoxelVertex){xe, tb, zb, WALL_U(zb), WALL_V(tb), shade},
                                      &(VoxelVertex){xe, bb, zd, WALL_U(zd), WALL_V(bb), shade},
                                      &(VoxelVertex){xe, ba, zc, WALL_U(zc), WALL_V(ba), shade});
                else        /* faces east */
                    VoxelBuilder_Quad(b, &(VoxelVertex){xe, tb, zb, WALL_U(zb), WALL_V(tb), shade},
                                      &(VoxelVertex){xe, ta, za, WALL_U(za), WALL_V(ta), shade},
                                      &(VoxelVertex){xe, ba, zc, WALL_U(zc), WALL_V(ba), shade},
                                      &(VoxelVertex){xe, bb, zd, WALL_U(zd), WALL_V(bb), shade});
#undef WALL_U
#undef WALL_V
            }
            else
            {
                /* the edge column of the drawing, half a pixel in */
                float ue = d == 0 ? o0 + (o1 - o0) / 32.0f : o1 - (o1 - o0) / 32.0f;
                float va = p0 + (p1 - p0) * k / n, vb = p0 + (p1 - p0) * (k + st) / n;
                float xe = (float)(d == 0 ? x : x + 1);

                za = y + k / (float)n + s[ia] / 16.0f;
                zb = y + (k + st) / (float)n + s[ib] / 16.0f;
                zc = y + k / (float)n + os[ic] / 16.0f;
                zd = y + (k + st) / (float)n + os[id] / 16.0f;
                if (walled)
                    WallClip(y + (d == 0 ? fmaxf(s[0], s[1]) : fmaxf(s[n - 1], s[n])) / 16.0f, &za, &zb, &zc, &zd);
                if (b->lighting && LedgeLipSide(inst, x, y, fmaxf(ta - ba, tb - bb)))
                {
                    /* (its top corners in the light of the ground they end, its foot in that of the grass it stands on) */
                    VoxelVertex q[4] = { { xe, ta, za, ue, va, 0.0f }, { xe, tb, zb, ue, vb, 0.0f }, { xe, bb, zd, ue, vb, 0.0f },
                                         { xe, ba, zc, ue, va, 0.0f } };

                    for (int i = 0; i < 4; ++i)
                    {
                        VoxelVertex at = q[i];

                        at.x += (i < 2) == (d == 0) ? 0.06f : -0.06f;
                        q[i].shade = 4.0f + SHADE_TOP * VoxelLighting_VertexShade(b, &at);
                    }
                    b->lighting = false;
                    if (d == 0)
                        VoxelBuilder_Quad(b, &q[0], &q[1], &q[2], &q[3]);
                    else
                        VoxelBuilder_Quad(b, &q[1], &q[0], &q[3], &q[2]);
                    b->lighting = true;
                    continue;
                }
                /* lit as the drawing it goes on from: its own light is in
                 * it (EmitRelief), so the outline reads as one with it */
                b->artShaded = true;
                if (d == 0) /* faces west */
                    VoxelBuilder_Quad(b, &(VoxelVertex){xe, ta, za, ue, va, SHADE_TOP},
                                      &(VoxelVertex){xe, tb, zb, ue, vb, SHADE_TOP},
                                      &(VoxelVertex){xe, bb, zd, ue, vb, SHADE_TOP},
                                      &(VoxelVertex){xe, ba, zc, ue, va, SHADE_TOP});
                else        /* faces east */
                    VoxelBuilder_Quad(b, &(VoxelVertex){xe, tb, zb, ue, vb, SHADE_TOP},
                                      &(VoxelVertex){xe, ta, za, ue, va, SHADE_TOP},
                                      &(VoxelVertex){xe, ba, zc, ue, va, SHADE_TOP},
                                      &(VoxelVertex){xe, bb, zd, ue, vb, SHADE_TOP});
                b->artShaded = false;
            }
        }
    }
}

/* Project QA Change 14 (Brennan, Victory Road: the bridges "should be hovering over the ground not the ground sloped up
 * into the bottom of it"; voxel_relief.c VoxelRelief_CaveDeck): the drawing of the ground under a cave's bridge - a side
 * of the platform the bridge leaves from where that ground falls across the square, else the floor it goes on into south
 * of the bridge. */
static int CaveUnderBridge(const VoxelMapInstance *inst, int x, int y, const int16_t *g)
{
    const int west = g != NULL ? g[2 * VOXEL_RELIEF_SIDE] : 0, east = g != NULL ? g[2 * VOXEL_RELIEF_SIDE + VOXEL_RELIEF_SIDE - 1] : 0;

    if (west > east)
        return 0x212;
    if (west < east)
        return 0x210;
    for (int s = y + 1; s <= y + 2 && VoxelWorld_GetInstanceAt(x, s) == inst; ++s)
    {
        const int m = VoxelWorld_GetMetatileId(x, s);
        if (m == 0x201 || m == 0x207 || m == 0x211 || m == 0x23C)
            return m;
    }
    return g != NULL && g[0] > 16 ? 0x211 : 0x201;
}

/* One square of such a bridge: two planks a square, each a little rounded, 3 px thick, their ends drawn at the bridge's
 * south edge; and on the floor straight under the bridge its shadow. */
static void EmitCaveBridgeCell(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, float h)
{
    static const float kX[5] = { 0.0f, 1.0f, 4.0f, 7.0f, 8.0f }, kY[5] = { -2.0f, -0.5f, 0.0f, -0.5f, -2.0f };
    float u0, v0, u1, v1, other;
    const bool last = !VoxelRelief_CaveDeck(inst, x, y + 1, &other);

    if (!MetatileUV(b, VoxelWorld_GetMetatileId(x, y), &u0, &v0, &u1, &v1))
        return;
    for (int p = 0; p < 2; ++p)
        for (int i = 0; i < 4; ++i)
        {
            const float a = (8.0f * p + kX[i]) / 16.0f, c = (8.0f * p + kX[i + 1]) / 16.0f;
            const float ya = h + kY[i] / 16.0f, yc = h + kY[i + 1] / 16.0f, z0 = y + h, z1 = z0 + 1.0f;
            const float ua = u0 + (u1 - u0) * a, uc = u0 + (u1 - u0) * c;
            const float shade = i == 0 || i == 3 ? 0.8f : 1.0f;

            VoxelBuilder_Quad(b, &(VoxelVertex){ x + a, ya, z0, ua, v0, shade }, &(VoxelVertex){ x + c, yc, z0, uc, v0, shade },
                              &(VoxelVertex){ x + c, yc, z1, uc, v1, shade }, &(VoxelVertex){ x + a, ya, z1, ua, v1, shade });
            if (last)   /* the plank's end */
            {
                const float ve = v0 + (v1 - v0) * 12.0f / 16.0f;
                VoxelBuilder_Quad(b, &(VoxelVertex){ x + a, ya, z1, ua, ve, 0.7f }, &(VoxelVertex){ x + c, yc, z1, uc, ve, 0.7f },
                                  &(VoxelVertex){ x + c, h - 4.0f / 16.0f, z1, uc, v1, 0.7f },
                                  &(VoxelVertex){ x + a, h - 4.0f / 16.0f, z1, ua, v1, 0.7f });
            }
        }
    if (last)
    {
        int first = y;
        while (VoxelRelief_CaveDeck(inst, x, first - 1, &other))
            --first;
        for (int s = y + 1; s <= y + 5 && VoxelWorld_GetInstanceAt(x, s) == inst; ++s)
        {
            const int16_t *g = VoxelRelief_Cell(inst, x, s);
            const float f = g != NULL ? g[0] / 16.0f : 0.0f;
            const float a = fmaxf(first + h, s + f), c = fminf(y + 1 + h, s + 1 + f);
            bool flat = true;

            for (int k = 1; g != NULL && k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE && flat; ++k)
                flat = g[k] == g[0];
            if (!flat || f > h - 0.5f || c <= a || VoxelRelief_CaveDeck(inst, x, s, &other)
             || !MetatileUV(b, VoxelWorld_GetMetatileId(x, s), &u0, &v0, &u1, &v1))
                continue;
            {
                const float va = v0 + (v1 - v0) * (a - s - f), vc = v0 + (v1 - v0) * (c - s - f), yf = f + 0.02f;

                VoxelBuilder_Quad(b, &(VoxelVertex){ (float)x, yf, a, u0, va, 0.6f }, &(VoxelVertex){ x + 1.0f, yf, a, u1, va, 0.6f },
                                  &(VoxelVertex){ x + 1.0f, yf, c, u1, vc, 0.6f }, &(VoxelVertex){ (float)x, yf, c, u0, vc, 0.6f });
            }
        }
    }
}

/* Project QA Change 14 (Brennan, Fallarbor, boxes on the squares of ground hovering at both sides of the Contest Hall's
 * dome: "shouldnt be raised"): a building's square on the foot of a cliff lay flat at the middle of the slope - half a
 * level up, beside the dome that does not cover the square's corners. These squares are the cliff itself, in its own
 * drawing, standing on behind the building. WJPC_CLIFF_BEHIND_OFF=1: flat, as before. */
static bool CliffBehindModel(const VoxelMapInstance *inst, int x, int y, int *art)
{
    static const struct { uint16_t layout; uint8_t x0, y0, x1, y1; uint16_t art; } kCliff[] = {
        { 14, 6, 3, 10, 3, 0x269 },   /* LAYOUT_FALLARBOR_TOWN: the Contest Hall */
        /* LAYOUT_ROUTE119, behind and beside the Weather Institute (Brennan: "whole bottom part of this upright wall should
         * be rock, fill in the gap", "this needs to be a rock wall not see through") */
        { 35, 1, 26, 9, 26, 0x091 }, { 35, 10, 26, 10, 26, 0x07B }, { 35, 11, 26, 11, 26, 0x07C },
        { 35, 9, 27, 9, 27, 0x07B }, { 35, 10, 27, 11, 27, 0x091 },
    };
    static int sOff = -1;
    const int lx = x - inst->originX, ly = y - inst->originY;

    if (sOff < 0)
        sOff = getenv("WJPC_CLIFF_BEHIND_OFF") != NULL;
    for (unsigned i = 0; !sOff && i < sizeof(kCliff) / sizeof(kCliff[0]); ++i)
        if (inst->layoutId == kCliff[i].layout && lx >= kCliff[i].x0 && lx <= kCliff[i].x1 && ly >= kCliff[i].y0
         && ly <= kCliff[i].y1)
        {
            *art = kCliff[i].art;
            return true;
        }
    return false;
}

int VoxelMesh_DraftSlot(const VoxelMapInstance *inst, const struct VoxelAtlasMap *atlas,
                        int x, int y, unsigned *uncovered)
{
    int metatile;
    unsigned slot;

    /* Straight to the world, not through the window's cache: the build that
     * may be running keeps its own. Outdoors nothing is void. */
    if (inst->indoor && VoxelWorld_ClassifyTile(x, y) == VOXEL_SHAPE_VOID)
        return -1;
    metatile = VoxelWorld_GetMetatileId(x, y);
    /* The trunk's ground, not the card of the crown drawn over it. */
    if (VoxelWorld_UsesTreeSprites(inst))
        metatile = VoxelTree_GroundMetatile(inst->secondaryTileset, metatile);
    if (metatile < 0 || metatile >= (int)VOXEL_METATILE_REAL)
        return -1;
    slot = atlas->slotOf[metatile];
    if (slot == 0 || slot == VOXEL_SLOT_PENDING)
    {
        ++*uncovered;
        return -1;
    }
    if (slot == VOXEL_SLOT_ABSENT)
        return -1;
    return (int)slot - 1;
}

void VoxelMesh_DraftCell(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, int slot)
{
    float u0, v0, u1, v1;

    VoxelAtlas_SlotUV((unsigned)slot, &u0, &v0, &u1, &v1);
    /* At the level its relief puts it, as the ground of a modelled building
     * is: the draft is for seeing something, not for matching the slopes. */
    b->lift = VoxelRelief_CellLift(inst, x, y);
    b->shift = VoxelRelief_CellShift(inst, x, y);
    VoxelMesh_Top(b, (float)x, (float)y, 0.0f, 0.0f, u0, v0, u1, v1, SHADE_TOP);
    b->lift = 0.0f;
    b->shift = 0.0f;
}

/*
 * The ground behind a terrace's rim, run on under the cell at `foot`: under a
 * cut tile's own run on (kCutFill), and two pixels past the cell all round:
 * the floors beside it stand a pixel or two higher, and a ray between them
 * would find the clear colour. Those of cells side by side overlap: a hair
 * apart, by parity, so two drawings never share a plane.
 */
static VOXEL_TLS int sRunOnGround = -1;   /* (the metatile the caller runs on, for EmitGroundRunOn: -1 unknown) */
static void EmitGroundRunOn(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                            float foot, float u0, float v0, float u1, float v1)
{
    /* Project QA Change 13 (Brennan, Change 12 Route119_02 / 04 / 10: "weird raised water or lines" by the log
     * bridges): under a log bridge's deck the river runs on (its cut record's ground at the river's level); two pixels
     * down and sunlit it showed between the river and the lifted deck as a second, lighter sheet of water with a line
     * along it. There it lies a hair under the river and is lit as the river is. WJPC_LOG_RUNON_OLD=1: as before. */
    const int m = VoxelWorld_GetMetatileId(x, y);
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_LOG_RUNON_OLD") != NULL;
    /* (and any run on of water - a sand bank's cut over the river: Route 119_04's light strip and line) */
    const bool logDeck = !sOld && ((inst->secondaryTileset == (const void *)&gTileset_Fortree
                                    && (LogBridgeTop(m) || LogBridgeBottom(m)))
                                   || (sRunOnGround >= 0 && ShoreWater(sRunOnGround)));
    /* (not water run on north over sea that lies far lower - Mt Pyre's summit: its back wall's foot at the map's base,
     * the sea north of it at -64 px: the run on lay over it as a bright cyan strip along the wall's top, Brennan's
     * Change 12 MtPyre_Summit_01 #0. WJPC_RUNON_OVER_SEA=1: as before) */
    if (((sRunOnGround >= 0 && ShoreWater(sRunOnGround)) || ShoreWater(m)) && getenv("WJPC_RUNON_OVER_SEA") == NULL)
        for (int dy = 0; dy <= 1; ++dy)
        {
            const int16_t *gn = VoxelWorld_GetInstanceAt(x, y - dy) == inst ? VoxelRelief_Cell(inst, x, y - dy) : NULL;
            int hi = -32768;
            for (int i = 0; gn != NULL && i < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++i)
                hi = gn[i] > hi ? gn[i] : hi;
            if (gn != NULL && hi < (int)lroundf(foot * 16.0f) - 16)
                return;   /* (the water itself - its own cell or the one north - lies far under the foot) */
        }
    b->lift = foot - (logDeck ? (0.25f + 0.0625f * (float)((x + y) & 1)) / 16.0f : (2.0f + 0.125f * (float)((x + y) & 1)) / 16.0f);
    b->shift = b->lift;
    /* sunlit as the open ground it stands for: under the terrain's own
     * heights every ray is stopped, and the fill came out as a shadowed
     * olive patch */
    b->lightingConstant = logDeck ? -1.0f : 1.0f;
    EmitRunOn(b, inst, x, y, u0, v0, u1, v1);
    b->lightingConstant = -1.0f;
    b->lift = 0.0f;
    b->shift = 0.0f;
}

/*
 * A back's north side (a top, or a cut over the terrace behind). The game's
 * camera never looks at it, but from above, past a rim, it is the gap between
 * the two: a point h pixels up stands h/16 rows south, so a back k levels up
 * leaves k rows open. The flat ground run on under the cell (EmitGroundRunOn)
 * closes one; past that, the ground of the cell north goes on flat, at its
 * own south edge's height, up to this cell's north edge, and there the
 * mountain's back stands straight up to the top: a cliff wall, a tile a
 * level of its wall (the cell's own, else the map's commonest - VoxelRelief_
 * FaceTile; the ground behind where the map has none). From the game's 45
 * degrees both lie hidden behind the top's edge, as before; from above, the
 * ground behind shows, as in the drawing; from the side, a cliff. Laid as one
 * 45-degree slope instead it was a sheet stretched down to the ground, seen
 * from any camera but the game's. Route 112's rough slope stands backs nine
 * levels over the plateau behind it. The wall stands only behind a whole top
 * (wallTile -1 otherwise: the ground alone): through a cut tile's cleared
 * pixels it showed as teeth. Where the top slopes along its edge the wall
 * goes in steps square to the north (below), and the cell's sides stop at it
 * (EmitCliffWalls).
 */
/* Project QA Change 14 (the Battle Frontier's quay, a black triangle in the corner where it steps out over the sea): beside a back, where
 * the ground north of it meets higher ground to the west or east, that ground's side ended on the slant every wall here has - its foot as
 * many rows north as it is high - and between it, the back and the ground run on up to the back a triangle stood open. The side goes on
 * to the back's wall. `o`, `os`: the south edge of the square north of this one. WJPC_NORTH_CORNERS_OPEN=1: as before. */
static void NorthFaceCorners(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y, const int16_t *g, const int16_t *s,
                             const int16_t *o, const int16_t *os, int wallTile)
{
    static int sOpen = -1;
    const int n = VOXEL_RELIEF_SIDE - 1;

    if (sOpen < 0)
        sOpen = getenv("WJPC_NORTH_CORNERS_OPEN") != NULL;
    if (sOpen)
        return;
    for (int e = 0; e < 2; ++e)             /* its west end, its east end */
    {
        const int sx = e == 0 ? x - 1 : x + 1, k = e == 0 ? 0 : n, at = n * VOXEL_RELIEF_SIDE + (e == 0 ? n : 0);
        const int16_t *h, *hs;
        const float low = o[k] / 16.0f, zl = y + os[k] / 16.0f, top = g[k] / 16.0f, zt = y + s[k] / 16.0f;
        const float shade = e == 0 ? SHADE_EAST : SHADE_WEST, xe = e == 0 ? x - 1.0f / 64.0f : x + 1.0f + 1.0f / 64.0f;
        float high, zh, to, back, foot, u0, v0, u1, v1;
        int ground, wall = -1;
        unsigned sides;

        if (VoxelWorld_GetInstanceAt(sx, y - 1) != inst || VoxelWorld_GetInstanceAt(sx, y - 2) != inst)
            continue;
        if ((h = VoxelRelief_Cell(inst, sx, y - 1)) == NULL)
            high = 0.0f, zh = (float)y;
        else
            hs = VoxelRelief_Depth(inst, sx, y - 1), high = h[at] / 16.0f, zh = y + hs[at] / 16.0f;
        /* (level squares all three - a quay, a terrace; among slopes the ground lies in front) */
        if (VoxelRelief_IsSlope(h) || VoxelRelief_IsSlope(g) || VoxelRelief_IsSlope(VoxelRelief_Cell(inst, x, y - 1)))
            continue;
        to = fminf(high, top);
        if (to < low + 0.5f || zt < zl + 0.25f || zh < zl)
            continue;
        {
            const int cut = VoxelRelief_Cut(inst, sx, y - 1, &foot, &ground, &wall, &sides);

            /* (a corner cut along its rock, with none of it on this side: nothing stands there to close - behind Ever Grande's wall it
             * was a dark triangle on the lawn. WJPC_NCORNER_CUT=1: as before) */
            if (cut >= 0 && cut < (int)VOXEL_CUTS && !(sides >> (e == 0 ? 4 : 0) & 15u) && getenv("WJPC_NCORNER_CUT") == NULL)
                continue;
            if (cut == -1 || wall < 0 || wall >= VOXEL_RELIEF_NO_FACE)
                wall = VoxelRelief_FaceTile(inst) >= 0 ? VoxelRelief_FaceTile(inst) : wallTile;
        }
        if (wall < 0 || !MetatileUV(b, wall, &u0, &v0, &u1, &v1))
            continue;
        back = zh - 1.0f;
        zh = fminf(zt, zl + (zh - zl) * (to - low) / (high - low));
        if (getenv("WJPC_CORNER_DUMP") != NULL)     /* (test aid) */
            fprintf(stderr, "NCORNER %d:%d %d %d %c low %.2f high %.2f top %.2f\n", inst->mapGroup, inst->mapNum, x - inst->originX,
                    y - inst->originY, e == 0 ? 'w' : 'e', low, high, top);
        {
            const VoxelVertex p[4] = { { xe, to, zh, 0.0f, 0.0f, shade }, { xe, to, zt, 0.0f, 0.0f, shade },
                                       { xe, low, zt, 0.0f, 0.0f, shade }, { xe, low, zl, 0.0f, 0.0f, shade } };
            const VoxelVertex q[4] = { p[1], p[0], p[3], p[2] };
            const int16_t *behind = VoxelRelief_Cell(inst, sx, y - 2);
            VoxelVertex piece[8];
            int corners = 4;

            /* (the higher ground ends at its own back, upright a row north of here: none of it stands past that) */
            if ((behind != NULL ? behind[at] / 16.0f : 0.0f) < high - 0.01f)
                corners = ClipWall(e == 0 ? q : p, 4, back, -1.0f, true, piece);
            else
                memcpy(piece, e == 0 ? q : p, sizeof(p));
            if (corners >= 3)
                WallBandsOf(b, piece, corners, ceilf(to - 0.01f), v0, v1, e == 0 ? -1 : 1, u0, u1);
        }
    }
}

static void EmitNorthFace(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y,
                          const int16_t *g, const int16_t *s, int wallTile, int groundTile)
{
    if (DebugSkipEmit("EmitNorthFace"))
        return;
    /* (a log bridge's deck stands on nothing: the face under it, up from the water south of it, stays open - Brennan,
     * Change 12, Route 120 "weird rock under bridge". WJPC_LOG_BRIDGE_FLAT=1: as before) */
    if (inst->secondaryTileset == (const void *)&gTileset_Fortree && getenv("WJPC_LOG_BRIDGE_FLAT") == NULL
     && y > inst->originY)
        for (int dy = -2; dy <= 1; ++dy)
        {
            const int m = VoxelWorld_GetMetatileId(x, y + dy);
            if (LogBridgeTop(m) || LogBridgeBottom(m))
                return;
        }
    static const int16_t kFlat[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    const int n = VOXEL_RELIEF_SIDE - 1;
    const int16_t *o, *os;
    float u0, v0, u1, v1, gu0, gv0, gu1, gv1;
    int lo = INT16_MAX, hi = INT16_MIN;
    bool standing, ground;

    if (!NorthFaceStands(inst, x, y, g))
        return;
    o = VoxelRelief_Cell(inst, x, y - 1);
    os = o != NULL ? VoxelRelief_Depth(inst, x, y - 1) : NULL;
    if (o == NULL)
        o = os = kFlat;
    /* (their south edge, ours north) */
    o += n * VOXEL_RELIEF_SIDE;
    os += n * VOXEL_RELIEF_SIDE;
    for (int k = 0; k <= n; ++k)
    {
        lo = o[k] < lo ? o[k] : lo;
        hi = g[k] > hi ? g[k] : hi;
    }
    standing = wallTile >= 0 && MetatileUV(b, wallTile, &u0, &v0, &u1, &v1);
    ground = groundTile >= 0 && MetatileUV(b, groundTile, &gu0, &gv0, &gu1, &gv1);
    if (!standing && !ground)
        return;
    NorthFaceCorners(b, inst, x, y, g, s, o, os, wallTile);
    for (int k = 0; k < n; ++k)
    {
        float xs[2] = { x + k / (float)n, x + (k + 1) / (float)n };
        float bot[2] = { o[k], o[k + 1] }, top[2] = { g[k], g[k + 1] };
        float zb[2] = { y + os[k] / 16.0f, y + os[k + 1] / 16.0f };
        float zt[2] = { y + s[k] / 16.0f, y + s[k + 1] / 16.0f };
        float ua = u1 - (u1 - u0) * k / n, ub = u1 - (u1 - u0) * (k + 1) / n;

        for (int e = 0; e < 2; ++e)
            if (top[e] < bot[e])
                top[e] = bot[e];
        /* square to the north, under the top's edge: where the top slopes
         * along the edge, the edge runs aslant (a point h up stands h rows
         * south), and a wall on it faced the camera, a fin over the lower
         * ground beside it. So a step of the wall a stretch, each at the
         * stretch's south end, the steps closed between them */
        zt[0] = zt[1] = fmaxf(zt[0], zt[1]);
        /* (Change 14, Mt. Pyre's summit, "weird line" along the back walls: a wall whose own front falls straight down from this
         * edge stands in the same plane, and the two showed in turn, stripe by stripe, by how high the map stands. The back is a
         * quarter of a pixel behind it) */
        if (y + 1.0f / n + fminf(s[VOXEL_RELIEF_SIDE + k], s[VOXEL_RELIEF_SIDE + k + 1]) / 16.0f <= zt[0] + 0.001f)
            zt[0] = zt[1] = zt[0] - 1.0f / 64.0f;
        if (standing && k + 1 < n)
        {
            float zn = y + fmaxf(s[k + 1], s[k + 2]) / 16.0f;

            if (fabsf(zn - zt[1]) > 0.001f)
                WallStep(b, xs[1], fminf(zn, zt[1]), fmaxf(zn, zt[1]), o[k + 1], g[k + 1] > o[k + 1] ? g[k + 1] : o[k + 1],
                         zn < zt[1], u0, v0, u1, v1);
        }
        /* the wall, band by band of a level, the tile's top at the band's
         * top and read from behind (as VoxelMesh_North) */
        for (int band = lo; standing && band < hi; band += 16)
        {
            float h[2][2];
            bool any = false;

            for (int e = 0; e < 2; ++e)
            {
                h[e][0] = fmaxf(bot[e], (float)band);
                h[e][1] = fminf(top[e], (float)(band + 16));
                if (h[e][1] < h[e][0])
                    h[e][1] = h[e][0];
                any = any || h[e][1] > h[e][0];
            }
            if (!any)
                continue;
#define NORTH_V(hh) (v1 + (v0 - v1) * ((hh) - band) / 16.0f)
            VoxelBuilder_Quad(b, &(VoxelVertex){xs[1], h[1][0] / 16.0f, zt[1], ub, NORTH_V(h[1][0]), SHADE_NORTH},
                              &(VoxelVertex){xs[0], h[0][0] / 16.0f, zt[0], ua, NORTH_V(h[0][0]), SHADE_NORTH},
                              &(VoxelVertex){xs[0], h[0][1] / 16.0f, zt[0], ua, NORTH_V(h[0][1]), SHADE_NORTH},
                              &(VoxelVertex){xs[1], h[1][1] / 16.0f, zt[1], ub, NORTH_V(h[1][1]), SHADE_NORTH});
#undef NORTH_V
        }
        /* the ground behind, flat from the north cell's edge to the wall's
         * foot, a pixel under it (the fill run on under the cell lies two
         * under), a tile a row so that it is not stretched */
        if (!ground)
            continue;
        b->lightingConstant = 1.0f;
        /* (Brennan's doubled-ground cells - Route 111 28-30,86-87 and 29-32,119-120, Route 112's 14 - were this ground
         * and a cut tile's fill run on under the same cell from beside it (EmitRunOn: foot - 1/16 .. 1.5/16, not two
         * under as said above) in one plane: the depth test took either. Half a pixel under now, over every fill.
         * WJPC_NORTH_GROUND_OLD=1: a pixel, as before.) */
        {
            static int sOld = -1;
            if (sOld < 0)
                sOld = getenv("WJPC_NORTH_GROUND_OLD") != NULL;
            /* (an eighth more since Change 14: the ground run on behind a rim, EmitReliefStitch, lies at the half pixel - at the
             * Frontier's quay the two sheets of sea showed in turn) */
            for (int e = 0; e < 2; ++e)
                bot[e] -= sOld ? 1.0f : 0.625f;
        }
        {
            float za = fminf(zb[0], zb[1]), zz = fmaxf(zt[0], zt[1]);

            for (float row = floorf(za); row < zz; row += 1.0f)
            {
                float p[2][2], hh[2];
                bool any = false;

                for (int e = 0; e < 2; ++e)
                {
                    p[e][0] = fmaxf(zb[e], row);
                    p[e][1] = fminf(zt[e], row + 1.0f);
                    if (p[e][1] < p[e][0])
                        p[e][1] = p[e][0];
                    any = any || p[e][1] > p[e][0];
                    hh[e] = bot[e] / 16.0f;
                }
                if (!any)
                    continue;
#define GROUND_V(zz_) (gv0 + (gv1 - gv0) * ((zz_) - row))
                VoxelBuilder_Quad(b, &(VoxelVertex){xs[0], hh[0], p[0][0], gu0 + (gu1 - gu0) * k / n, GROUND_V(p[0][0]), SHADE_TOP},
                                  &(VoxelVertex){xs[1], hh[1], p[1][0], gu0 + (gu1 - gu0) * (k + 1) / n, GROUND_V(p[1][0]), SHADE_TOP},
                                  &(VoxelVertex){xs[1], hh[1], p[1][1], gu0 + (gu1 - gu0) * (k + 1) / n, GROUND_V(p[1][1]), SHADE_TOP},
                                  &(VoxelVertex){xs[0], hh[0], p[0][1], gu0 + (gu1 - gu0) * k / n, GROUND_V(p[0][1]), SHADE_TOP});
#undef GROUND_V
            }
        }
        b->lightingConstant = -1.0f;
    }
}

/*
 * A tree's cell where a wood climbs a step (voxel_terraces.py, "a wood's
 * step"): its ground is the tree pass's, one flat square at its level
 * (voxel_tree.c), but the step is the relief's - the lower ground run on
 * under the cell, and its walls of the tree's own drawing. Left to the tree
 * pass alone, every step between a lifted tree and a lower one was open onto
 * the clear colour (the Safari Zone's south-west wood).
 */
static void EmitTreeStep(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    if (DebugSkipEmit("EmitTreeStep"))
        return;
    const int16_t *relief = VoxelRelief_Cell(inst, x, y);
    float foot = 0.0f, u0, v0, u1, v1;
    int ground = -1, wall = -1;
    unsigned sides = 0xFF;
    int cut;

    if (relief == NULL)
        return;
    cut = VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides);
    if (getenv("WJPC_TREESTEP_DUMP") != NULL) /* test aid */
        fprintf(stderr, "TREESTEP %d %d (local %d %d) mt %03x cut %d ground %03x wall %03x sides %02x foot %.3f rock %d\n", x, y,
                x - inst->originX, y - inst->originY, VoxelWorld_GetMetatileId(x, y), cut, ground & 0xFFF, wall & 0xFFF,
                sides, foot, (int)VoxelMesh_TreeOnRock(inst, x, y));
    if (cut == -1)
        return;
    if (cut == VOXEL_RELIEF_NO_VARIANT && ground >= 0 && MetatileUV(b, ground, &u0, &v0, &u1, &v1))
        EmitGroundRunOn(b, inst, x, y, foot, u0, v0, u1, v1);
    /* on the rock: the rock's drawing on its relief, the tree pass's
     * ground left out (VoxelMesh_TreeOnRock) */
    if (VoxelMesh_TreeOnRock(inst, x, y) && MetatileUV(b, wall, &u0, &v0, &u1, &v1))
        EmitReliefUV(b, x, y, relief, VoxelRelief_Depth(inst, x, y), u0, v0, u1, v1, false, 0, NULL);
    if (wall >= 0)
        EmitCliffWalls(b, inst, x, y, relief, VoxelRelief_Depth(inst, x, y), wall, -1, y, sides, false);
}

/*
 * DLX-26 (Wally's Journey PC, owner-approved 2026-11-13, the same skirt rule as BeltWaterSkirts): a model's cell
 * (a boulder at sea) is laid flat at its centre's height (above: "a sea ramp under a rock ... still laid flat"),
 * while the cells round it follow the relief point by point; where the sea slopes (Route 108) their edges missed by
 * a pixel or so and the clear colour showed as a light bracket round the rock. Each edge of the flat cell is joined
 * to the neighbour's real edge (SeamEdge) wherever they differ, with the cell's own drawing.
 */
static void ModelFlatSkirts(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static const int kDir[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
    const unsigned n = VOXEL_RELIEF_SIDE;
    const float last = (float)(VOXEL_RELIEF_SIDE - 1);
    float h = VoxelRelief_CellLift(inst, x, y), z = VoxelRelief_CellShift(inst, x, y);
    float theirH[VOXEL_RELIEF_SIDE], theirZ[VOXEL_RELIEF_SIDE];
    float u0, v0, u1, v1;
    bool uv = false;

    if (getenv("WJPC_NO_MODEL_SKIRTS"))
        return;
    /* Project QA Change 13 (Brennan 2026-12-17 16:59, Mt. Chimney: "what the machine is sitting on is supposed to be
     * hovering over the lava, there shouldnt be any ground connecting it to below"): a model standing on a thin deck
     * (VOXEL_RELIEF_THIN_DECK) - its skirts stood from the deck's top down to the lava as a wall. None down from a
     * deck more than half a level. WJPC_DECK_SKIRTS=1: as before. */
    bool deck = false, upright = false;
    {
        float foot;
        int ground, wall;
        unsigned sides = 0;
        deck = getenv("WJPC_DECK_SKIRTS") == NULL && VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides) != -1
            && ((sides & VOXEL_RELIEF_THIN_DECK) || inst->layoutId == MT_CHIMNEY_LAYOUT);   /* (and the machine's model
            * over the shelf behind the walkway: its skirt hung down to the lava as stripes, 19:00) */
        /* (the machine's model stands on the cell south of the deck's row - its base row - which is the lava now:
         * its skirts went UP from the lava to the deck, a wall all the same) */
        const bool lavaUnder = getenv("WJPC_DECK_SKIRTS") == NULL && inst->layoutId == MT_CHIMNEY_LAYOUT
            && VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides) != -1 && (sides & VOXEL_RELIEF_FACE_TOP)
            && wall == 0x2BD;
        if (lavaUnder)
            return;
        /* (and what runs on under it - the lava - laid as under any deck: through the open sides it was the void) */
        float gu0, gv0, gu1, gv1;
        if (deck && (sides & VOXEL_RELIEF_THIN_DECK) && ground >= 0 && MetatileUV(b, ground, &gu0, &gv0, &gu1, &gv1))
            EmitGroundRunOn(b, inst, x, y, foot, gu0, gv0, gu1, gv1);
    }
    /* Project QA Change 14 (Mossdeep's house on the town's north rim, seen from Route 125: a black hole behind it): what lies far below
     * behind a building's square runs on under it as under any square of a rim (its cut record's ground) */
    if (!deck)
    {
        float foot, gu0, gv0, gu1, gv1;
        int ground, wall;
        unsigned sides = 0;

        if (VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides) == VOXEL_RELIEF_NO_VARIANT && ground >= 0 && foot < h - 1.5f
         && !(sides & (VOXEL_RELIEF_GOES_ON | VOXEL_RELIEF_GOES_ON_SOUTH | VOXEL_RELIEF_CANOPY))
         && MetatileUV(b, ground, &gu0, &gv0, &gu1, &gv1))
        {
            sRunOnGround = ground;
            EmitGroundRunOn(b, inst, x, y, foot, gu0, gv0, gu1, gv1);
            sRunOnGround = -1;
            /* (and its back stands upright behind it as any back does: the skirt, leaning as many rows north as it is high, was a line
             * drawn out over the water past the rock's corner - the Battle Palace. WJPC_MODEL_BACK_LEANS=1: as before) */
            if (getenv("WJPC_MODEL_BACK_LEANS") == NULL && VoxelRelief_Cell(inst, x, y) != NULL && VoxelRelief_Depth(inst, x, y) != NULL
             && NorthFaceStands(inst, x, y, VoxelRelief_Cell(inst, x, y)))
            {
                EmitNorthFace(b, inst, x, y, VoxelRelief_Cell(inst, x, y), VoxelRelief_Depth(inst, x, y),
                              inst->primaryTileset == (const void *)&gTileset_General ? 0x07C : VoxelRelief_FaceTile(inst), ground);
                upright = true;
                if (getenv("WJPC_BACK_DUMP") != NULL)     /* (test aid) */
                    fprintf(stderr, "MODELBACK layout %d (%d,%d) from %.2f to %.2f\n", inst->layoutId, x - inst->originX, y - inst->originY, h, foot);
            }
        }
    }
    for (int d = upright ? 1 : 0; d < 4; ++d)
    {
        int nx = x + kDir[d][0], ny = y + kDir[d][1];
        bool differs = false;

        if (VoxelWorld_GetInstanceAt(nx, ny) != inst || VoxelRelief_Cell(inst, nx, ny) == NULL)
            continue;
        SeamEdge(inst, nx, ny, d ^ 1, theirH, theirZ, NULL);
        /* Project QA Change 14 (the Battle Palace from the west, beside its railings' models: a strip of rock standing out over the sea
         * behind the hill): a rock's back corner, cut along its rock, reaches the square beside it at its own height, all along the edge;
         * taken at its foot (SeamEdge), the skirt was a wall down to the sea, slanting three rows out behind the rock. The same to the
         * north, where the corner's lowest row is all rock (the fence on the Battle Pike's island: a thin spike over the water).
         * WJPC_SKIRT_CORNER_FOOT=1: as before. */
        bool corner3D = false;   /* (the strip between its lowest row and this square: the rock's flank) */
        if (d != 1 && getenv("WJPC_SKIRT_CORNER_FOOT") == NULL)
        {
            float cornerFoot;
            int cornerGround, cornerWall;
            unsigned cornerSides = 0, cornerLayout, cornerTile;
            const uint8_t *cornerRows = NULL;
            uint16_t cornerClear[16];
            const int corner = VoxelRelief_Cut(inst, nx, ny, &cornerFoot, &cornerGround, &cornerWall, &cornerSides);
            bool whole = corner >= 0 && corner < (int)VOXEL_CUTS;

            if (whole && d >= 2)
                whole = ((cornerSides >> (d == 2 ? 4 : 0)) & 15u) == 15u;
            else if (whole)
            {
                whole = VoxelRelief_CutVariant((unsigned)corner, &cornerLayout, &cornerTile, &cornerRows) && cornerRows != NULL;
                if (whole)
                    VoxelRelief_CutClear(cornerRows, cornerClear);
                whole = whole && cornerClear[15] == 0;
            }
            corner3D = whole && d == 0;
            if (whole)
            {
                const int16_t *cg = VoxelRelief_Cell(inst, nx, ny), *cd = VoxelRelief_Depth(inst, nx, ny);

                for (unsigned k = 0; k < n; ++k)
                {
                    const unsigned at = d == 0 ? (n - 1) * n + k : k * n + (d == 2 ? n - 1 : 0);

                    theirH[k] = cg[at];
                    theirZ[k] = cd[at] / 16.0f;
                }
                if (getenv("WJPC_BACK_DUMP") != NULL)     /* (test aid) */
                    fprintf(stderr, "SKIRTCORNER layout %d (%d,%d) %s\n", inst->layoutId, x - inst->originX, y - inst->originY,
                            d == 0 ? "north" : d == 2 ? "west" : "east");
            }
        }
        float far = 0.0f;
        for (unsigned k = 0; k < n; ++k)
        {
            differs = differs || fabsf(theirH[k] / 16.0f - h) > 0.001f || fabsf(theirZ[k] - z) > 0.001f;
            far = fmaxf(far, fabsf(theirH[k] / 16.0f - h));
        }
        if (!differs)
            continue;
        if (deck && far >= 0.5f)
            continue;
        /* Project QA Change 13 (Change 12 MeteorFalls_1F_1R_00 box 0 "need fixed"): a skirt is for the pixel or so a
         * sea slope misses by; from a rock standing in the water to a ledge a level up (Meteor Falls) it was a
         * whole-level slope of the ledge's pixels, a strip in front of the ledge. WJPC_MODEL_SKIRTS_TALL=1: as before. */
        {
            static int sTall = -1;
            if (sTall < 0)
                sTall = getenv("WJPC_MODEL_SKIRTS_TALL") != NULL;
            if (!sTall && far >= 0.5f && ShoreWater(AreaArt(inst, x, y) >= 0 ? AreaArt(inst, x, y) : VoxelWorld_GetMetatileId(x, y)))
                continue;
        }
        if (!uv)
        {
            /* a lookup only: a model cell's own art missing from the atlas must not hold the map back */
            unsigned uncovered = b->uncovered;
            int laid = -1;

            /* Project QA Change 14: the ground laid flat under the model, where it has one of its own; the neighbour's square may
             * never be drawn by itself (Trainer Hill's ledge, Route 111: a strip of another tile's pixels). */
            uv = VoxelBuildings_CellAt(inst, x, y, &laid, NULL) && laid >= 0 && MetatileUV(b, laid, &u0, &v0, &u1, &v1);
            if (!uv)
                uv = VoxelMesh_TileUV(b, nx, ny, &u0, &v0, &u1, &v1);
            b->uncovered = uncovered;
            if (!uv)
                continue;
        }
        for (unsigned k = 0; k + 1 < n; ++k)
        {
            float ka = k / last, kb = (k + 1) / last;
            float xa, xb, za, zb, xA, xB, zA, zB;

            if (d < 2) /* north, south edge: along x */
            {
                float e = d == 0 ? 0.0f : 1.0f;
                xa = xA = x + ka; xb = xB = x + kb;
                za = y + e + z; zb = za;
                zA = y + e + theirZ[k]; zB = y + e + theirZ[k + 1];
            }
            else /* west, east edge: along z */
            {
                float e = d == 2 ? 0.0f : 1.0f;
                xa = xb = xA = xB = x + e;
                za = y + ka + z; zb = y + kb + z;
                zA = y + ka + theirZ[k]; zB = y + kb + theirZ[k + 1];
            }
            /* (Change 14: a drop of a level and more is a cliff - in the map's rock, a tile of it a level, not the lawn stretched down it) */
            {
                const int face = inst->primaryTileset == (const void *)&gTileset_General ? 0x07C : VoxelRelief_FaceTile(inst);
                float ru0, rv0, ru1, rv1;

                if ((far > 1.01f || corner3D) && theirH[k] / 16.0f < h - 0.01f && theirH[k + 1] / 16.0f < h + 0.001f && face >= 0
                 && MetatileUV(b, face, &ru0, &rv0, &ru1, &rv1))
                {
                    const float ua = ru0 + (ru1 - ru0) * ka, ub = ru0 + (ru1 - ru0) * kb;
                    const VoxelVertex p[4] = { { xa, h, za, ua, rv0, SHADE_TOP }, { xb, h, zb, ub, rv0, SHADE_TOP },
                                               { xB, theirH[k + 1] / 16.0f, zB, ub, rv0, SHADE_TOP }, { xA, theirH[k] / 16.0f, zA, ua, rv0, SHADE_TOP } };

                    WallBands(b, p, ceilf(h - 0.01f), rv0, rv1, d < 2 ? 0 : d == 2 ? 1 : -1, ru0, ru1);
                    continue;
                }
            }
            VoxelBuilder_Quad(b,
                &(VoxelVertex){xa, h, za, u0, v0, SHADE_TOP},
                &(VoxelVertex){xb, h, zb, u1, v0, SHADE_TOP},
                &(VoxelVertex){xB, theirH[k + 1] / 16.0f, zB, u1, v1, SHADE_TOP},
                &(VoxelVertex){xA, theirH[k] / 16.0f, zA, u0, v1, SHADE_TOP});
        }
    }
}

/* One row of the ground pass over [x0,x1), already clipped to the instance. */
/*
 * Polish option 2 (Brennan 2026-11-16, "go"): a safety floor. Where two
 * pieces of ground meet a hair apart (the foot of a tree's step beside a
 * ledge on Route 118: Emerald 3DS's own engine leaves the same gaps, its
 * console's 400x240 hides them), the camera looked through to the sky under
 * the map - a light blue line. Every cell gets its own drawing (a tree cell:
 * the ground it stands on, VoxelMesh_TileUV) laid once more, flat, a pixel
 * under the lowest point of it and its four neighbours, where nothing else
 * is ever drawn: a gap now shows the ground's colour. WJPC_NO_SAFETY_FLOOR=1:
 * off, to compare.
 */
static void EmitSafetyFloor(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sOff = -1;
    static const int kDir[5][2] = { {0, 0}, {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
    float u0, v0, u1, v1, low = 1e9f;

    if (sOff < 0)
        sOff = getenv("WJPC_NO_SAFETY_FLOOR") != NULL;
    if (sOff)
        return;
    /* Brennan 2026-11-21 18:14 (Route 111, F9 - the 3D trees hidden - "leaving behind the flat 2D ... sheets on the
     * ground - and those ground sheets kept strobing"): under a tree the cell's own drawing is the 2D tree, and this
     * plate laid it flat; and it lay at exactly the height of the ground run on under a tree's step (EmitTreeStep),
     * so the two took turns on his GPU (Route 111: 333 cells of the map laid twice at one height). Under a tree it
     * is the tree's plain ground now (VoxelTree_GroundMetatile; none where that is the tree's drawing itself - the
     * tree's own ground covers the cell), and it lies 5/512 tile lower again, a height no other ground piece takes.
     * WJPC_SAFETY_FLOOR_OLD=1: as before. */
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_SAFETY_FLOOR_OLD") != NULL;
    if (!sOld && VoxelWorld_UsesTreeSprites(inst))
    {
        int mt = VoxelWorld_GetMetatileId(x, y);

        if (VoxelTree_Part(inst->secondaryTileset, mt) >= 0)
        {
            int ground = VoxelTree_GroundMetatile(inst->secondaryTileset, mt);

            if (ground == mt || !MetatileUV(b, ground, &u0, &v0, &u1, &v1))
                return;
            goto haveUV;
        }
    }
    /* (Project QA E5: the Battle Pyramid top's sky stands upright behind the peak - laid flat here as well, it was a
     * floor over the standing sky's lower rows) */
    if (SPRockCell(inst, x, y))
        return;
    if (PyramidSkyOn(inst) && (PyramidSkyMetatile(VoxelWorld_GetMetatileId(x, y))
                               || (PyramidEdgeMetatile(VoxelWorld_GetMetatileId(x, y))
                                   && getenv("WJPC_PYRAMID_EDGE_WHOLE") == NULL)))
        return;
    if (!VoxelMesh_TileUV(b, x, y, &u0, &v0, &u1, &v1))
        return;
haveUV:
    /* POL-51 (Route 115's flight: a slab of the ground drawn through its top steps - this plate, laid at the lowest
     * of the cell and its neighbours): none in a stair notch (beside one it closed a hole: Mt Pyre), where the steps and their side walls close
     * everything. Found by turning it off (WJPC_NO_SAFETY_FLOOR=1). */
    if (VoxelRelief_InNotch(inst, x, y))
        return;
    float own = 1e9f;
    int lowDir = 0;
    for (int d = 0; d < 5; ++d)
    {
        int nx = x + kDir[d][0], ny = y + kDir[d][1];
        const int16_t *g;
        float m = 1e9f;

        if (VoxelWorld_GetInstanceAt(nx, ny) != inst)
            continue;
        g = VoxelRelief_Cell(inst, nx, ny);
        if (g == NULL)
            m = 0.0f;
        else
            for (int i = 0; i < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++i)
                m = fminf(m, g[i] / 16.0f);
        if (d == 0)
            own = m;
        if (m < low)
        {
            low = m;
            lowDir = d;
        }
    }
    /* Project QA - Change 9 (Brennan, Meteor Falls 1F "doubled bridge", Route 120 "looks like doubled bridge"): the
     * plate lies at the lowest level of the cell and its neighbours, a pixel under it. Under a cell standing wholly
     * over that level - a bridge's deck, a level over the water beside it - it was the cell's own drawing laid on the
     * water: a whole second bridge a level down, its north row of log ends showing behind the deck's. There the plate
     * wears the drawing of the low neighbour it lies at (the water), as it would if it showed. (Found by turning the
     * plate off, WJPC_NO_SAFETY_FLOOR=1.) WJPC_SAFETY_FLOOR_OWN_ART=1: its own drawing, as before. */
    static int sOwnArt = -1;
    if (sOwnArt < 0)
        sOwnArt = getenv("WJPC_SAFETY_FLOOR_OWN_ART") != NULL;
    if (!sOwnArt && lowDir != 0 && own >= low + 1.0f / 16.0f)
    {
        float nu0, nv0, nu1, nv1;

        /* (over water - the bridges: none at all; the water is drawn there, and the shore's drawing on the plate
         * was a thin dark line across Route 120's water by the deck) */
        if (VoxelMesh_Classify(x + kDir[lowDir][0], y + kDir[lowDir][1]) == VOXEL_SHAPE_WATER)
            return;

        /* (beside a tree the tree's bare ground, never its picture: Route 117's rock under the north wood) */
        if (TreeBareUV(b, x + kDir[lowDir][0], y + kDir[lowDir][1], &nu0, &nv0, &nu1, &nv1))
        {
            u0 = nu0; v0 = nv0; u1 = nu1; v1 = nv1;
        }
    }
    /* (5/512 tile lower again: the ground's levels are whole 1/16ths and EmitGroundRunOn's floors 2 or 2 1/8 pixels
     * under them - 1/64 more landed on those (Route 111 still had 261 doubled cells); a 5/512 step never can,
     * positions being kept in 1/512ths) */
    b->lift = low - 1.0f / 16.0f - (sOld ? 0.0f : 5.0f / 512.0f);
    b->shift = b->lift;
    /* Project QA Change 14 (Brennan, Mt. Chimney: "weird lines"): under rock every ray to the sun is stopped, so where this
     * plate shows - a sliver behind a rock's corner - it was a black smear on the ground beside it. It is lit as that ground:
     * the brightest of the lowest square's points that lie at that level. WJPC_SAFETY_FLOOR_DARK=1: as before. */
    static int sDark = -1;
    if (sDark < 0)
        sDark = getenv("WJPC_SAFETY_FLOOR_DARK") != NULL;
#if CTR_VOXEL_LIGHTING
    if (b->lighting && !sDark)
        b->lightingConstant = OpenGroundLight(b, inst, x + kDir[lowDir][0], y + kDir[lowDir][1], low);
#endif
    VoxelMesh_Top(b, (float)x, (float)y, 0.0f, 0.0f, u0, v0, u1, v1, SHADE_TOP);
    b->lightingConstant = -1.0f;
    b->lift = 0.0f;
    b->shift = 0.0f;
}

/*
 * POL-51 (Brennan 2026-11-19, Mt Pyre "Option C": "fill in the entire volume underneath and on the left/right sides
 * down into the terrain so they are solid 3D staircase blocks"): a flight laid out from its face
 * (voxel_relief.c LayFlight) closed on its west and east sides, from its profile down to its foot, in the map's rock
 * (its cliff face tile; else the cell's own drawing). WJPC_STAIRS_OPEN_SIDES=1: open.
 */
/* The ground beside a flight where it is seen at world z (its points as drawn: row + depth): the highest of column
 * nx's edge `i` (0 west, 4 east) over rows y0..y1, -1 where none of it is at z. */
static float SideGroundAt(const VoxelMapInstance *inst, int nx, int i, int y0, int y1, float z)
{
    const int n5 = VOXEL_RELIEF_SIDE;
    float best = -1.0f;

    for (int ry = y0; ry <= y1; ++ry)
    {
        const int16_t *g = VoxelRelief_Cell(inst, nx, ry), *d = VoxelRelief_Depth(inst, nx, ry);
        if (g == NULL || d == NULL)
            continue;
        for (int j = 0; j + 1 < n5; ++j)
        {
            float za = ry + j / 4.0f + d[j * n5 + i] / 16.0f, zb = ry + (j + 1) / 4.0f + d[(j + 1) * n5 + i] / 16.0f;
            float ha = g[j * n5 + i] / 16.0f, hb = g[(j + 1) * n5 + i] / 16.0f, lo = fminf(za, zb), hi = fmaxf(za, zb);
            if (z < lo - 1e-4f || z > hi + 1e-4f)
                continue;
            float hz = hi - lo < 1e-4f ? fmaxf(ha, hb) : ha + (hb - ha) * (z - za) / (zb - za);
            best = fmaxf(best, hz);
        }
    }
    return best;
}

/*
 * Ever Grande City, the cliff west of the right-hand waterfall (the gap test's pinhole under the map-name banner, open
 * since 2026-11-24 - Brennan 2026-11-24 22:55 "Move onto other tasks", asked: this first). Cell (14, 63) is a cliff
 * tile cut along its diagonal (cut record: foot -96, wall 117); its walls closed the drop under its north-west corner
 * (x 14, from -80 to -64 px) and under its south-east one (x 15, -64 to -48) but not the strip of wall between those
 * two corners - a sliver of sky through the rock. That strip, in the map's rock face tile.
 * WJPC_EVER_GRANDE_PINHOLE=1: open, as before.
 */
/*
 * Brennan 2026-11-25 07:12, Ever Grande, the cliffs each side of the right-hand waterfall (circled): "Fix these
 * textures. They should mirror the same around them". Their faces turned to the waterfall (east on the west cliff,
 * a few on the east one) have no sun at any hour (the sun's way is from the west) and lie in the cliff's own shadow:
 * the sky's light alone, the rock near black with its lighter streaks gone green-grey under it - not the brown rock
 * round them. The cells of those two faces are drawn as the rock round them is lit: by their own drawn shades, no
 * cast shadow, and lit as the ground is (the shader's vFlat). WJPC_EVER_GRANDE_NOOK_LIT=1: lit by the sun, as
 * before.
 */
static bool EverGrandeNook(const VoxelMapInstance *inst, int x, int y)
{
    static int sOld = -1;
    int lx, ly;

    if (sOld < 0)
        sOld = getenv("WJPC_EVER_GRANDE_NOOK_LIT") != NULL;
    if (sOld || inst == NULL || inst->layoutId != 9 /* LAYOUT_EVER_GRANDE_CITY */)
        return false;
    lx = x - inst->originX;
    ly = y - inst->originY;
    return ly >= 54 && ly <= 75 && ((lx >= 9 && lx <= 16) || (lx >= 25 && lx <= 31));
}

/*
 * Brennan 2026-11-27 04:40 / 04:48 (Lavaridge's north mountain joined to Route 112's peak, LavaridgeJoinFloor): with
 * the land west of Route 112 now as high as its west edge, the sun (from the west) reaches that edge's last sliver
 * of rock face only past the land beside it - every row's step of it lay in shadow, a dark band from top to bottom
 * along the join. Route 112's west column is lit as the ground there (shade + 4, the shader's vFlat), as the Ever
 * Grande nook is. (WJPC_N13_IDEA=4 for now.)
 */
static const VoxelMapInstance *PlacedLayout(int layoutId);
static bool LavaridgeJoinLit(const VoxelMapInstance *inst, int x, int y)
{
    const VoxelMapInstance *lav;
    int lx, ly;

    if (VoxelWorld_N13Variant() != 4 || inst == NULL || inst->layoutId != 28 /* LAYOUT_ROUTE112 */
     || (lav = PlacedLayout(13)) == NULL || inst->originX != lav->originX + lav->width || inst->originY + 40 != lav->originY)
        return false;
    lx = x - inst->originX;
    ly = y - inst->originY;
    return lx <= 1 && ly >= 5 && ly <= 40;
}

static void EmitEverGrandePatch(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sOff = -1;
    int face;
    float u0, v0, u1, v1;

    if (sOff < 0)
        sOff = getenv("WJPC_EVER_GRANDE_PINHOLE") != NULL;
    if (sOff || inst == NULL || inst->layoutId != 9 /* LAYOUT_EVER_GRANDE_CITY */
     || x - inst->originX != 14 || y - inst->originY != 63)
        return;
    /* (Project QA Change 14: that cliff is laid again from its drawing, tools/voxel3ds/relay_region.py; no cut record, no drop,
     * and this strip hung in the air over it) */
    {
        float foot;
        int g, w;
        unsigned sd;
        if (VoxelRelief_Cut(inst, x, y, &foot, &g, &w, &sd) < 0)
            return;
    }
    face = VoxelRelief_FaceTile(inst);
    if (face < 0 || !MetatileUV(b, face, &u0, &v0, &u1, &v1))
        return;
    {
        const float ox = (float)inst->originX, oz = (float)inst->originY;
        /* (heights and places as the relief has them: z = row + depth, the cell's own frame) */
        VoxelVertex p[4] = {
            { ox + 14.0f, -5.0f, oz + 58.0f, u0, v1, SHADE_WEST },
            { ox + 14.0f, -4.0f, oz + 59.0f, u0, v0, SHADE_WEST },
            { ox + 15.0f, -3.0f, oz + 61.0f, u1, v0, SHADE_WEST },
            { ox + 15.0f, -4.0f, oz + 60.0f, u1, v1, SHADE_WEST },
        };
        VoxelBuilder_Quad(b, &p[0], &p[1], &p[2], &p[3]);
        VoxelBuilder_Quad(b, &p[3], &p[2], &p[1], &p[0]);
    }
}

static void EmitFlightSides(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    if (DebugSkipEmit("EmitFlightSides"))
        return;
    float z[65], h[65], foot, topH, u0, v0, u1, v1;
    unsigned n;
    int side, face;
    bool in;

    if (getenv("WJPC_STAIRS_OPEN_SIDES") != NULL
     || !VoxelRelief_FlightSide(inst, x, y, &side, &n, z, h, &foot, &topH, &in))
        return;
    if (getenv("WJPC_STAIRS_DUMP") != NULL)
    {
        fprintf(stderr, "FLIGHTSIDE %d %d side %d n %u foot %.3f top %.3f in %d:", x, y, side, n, foot, topH, (int)in);
        for (unsigned q = 0; q < n; ++q)
            fprintf(stderr, " %.3f/%.3f", z[q], h[q]);
        fprintf(stderr, "\n");
    }
    /* recessed (Brennan 17:23): the cliff beside the flight closed from the steps up to the ground above, facing in */
    float faceZ = 0.0f;
    bool half = !in && VoxelRelief_FlightHalf(inst, x, y, &faceZ);
    const float footOut = foot;
    if (in)
    {
        foot = topH;   /* the band from the steps up to the top: its quads wound the other way, facing in */
    }
    face = VoxelRelief_FaceTile(inst);
    const bool skyTop = (inst->layoutId == 331 || inst->layoutId == 438) && getenv("WJPC_SKY_PILLAR_STAIRS_IN") == NULL;
    const bool sideByZ = in && (inst->layoutId == 163 || inst->layoutId == 285 || inst->layoutId == 286 /* VR */
                                || Port_LayoutJaggedStairs((int)inst->layoutId) /* Jagged Pass and the maps laid as it: as Victory Road 1F's */
                                || (inst->layoutId == 290 && getenv("WJPC_SI_STAIRS_OLD") == NULL) /* Southern Island, QA C5 */
                                || inst->layoutId == 30 /* Route 114, QA C14: "gap here in the stairs" */
                                || skyTop /* Sky Pillar's top, QA C14 */)
                      && getenv("WJPC_VR_STAIRS_SIDES_OLD") == NULL;
    /* (there, each tread's side in 8 pieces, the ground beside read at each: where the rock beside it drops straight
     * down to the floor, one piece across the drop left a sliver open - the gap test, Victory Road 1F 22:31) */
    static VOXEL_TLS float zr[64 * 8 + 1], hr[64 * 8 + 1];
    const unsigned n0 = n;
    const float zFoot = n > 0 ? z[n - 1] : 0.0f;
    if (sideByZ && n >= 2 && n <= 65)
    {
        unsigned m = 0;
        for (unsigned q = 0; q + 1 < n; ++q)
        {
            int parts = fabsf(z[q + 1] - z[q]) < 1e-4f ? 1 : 8;
            for (int k = 0; k < parts; ++k)
            {
                zr[m] = z[q] + (z[q + 1] - z[q]) * k / parts;
                hr[m] = h[q] + (h[q + 1] - h[q]) * k / parts;
                ++m;
            }
        }
        zr[m] = z[n - 1];
        hr[m] = h[n - 1];
        ++m;
        n = m;
    }
    const float *pz = sideByZ ? zr : z, *ph = sideByZ ? hr : h;
    /* Project QA - Change 9 (Brennan, "fix texture on inner wall" - Route 120's and the Battle Frontier's flights cut
     * into a ledge): the side faces east or west, and the one turned from the sun had the sky's light alone - the rock
     * read near black, the treads' edges light bands across it. A recessed flight's sides are lit as the ground they
     * are cut into (shade + 4, the shader's vFlat, as the Ever Grande nook). WJPC_FLIGHT_SIDE_SHADED=1: as before. */
    static int sShaded = -1;
    if (sShaded < 0)
        sShaded = getenv("WJPC_FLIGHT_SIDE_SHADED") != NULL;
    const unsigned litFrom = b->count;
    const bool keepLit = b->lighting;
    if (in && !sShaded)
        b->lighting = false;
    for (int s = 0; s < 2; ++s)
    {
        float wx;
        if (!(side & (1 << s)))
            continue;
        /* (Brennan 18:31: the cutout's sides "bright white/light-grey" - the stair cell's own drawing: the rock of
         * the cliff beside the flight instead, the cell next to it in its row; the map's face tile, else) */
        /* (Sky Pillar's stand out in front of a painted wall: their sides are their own stone) */
        /* (Route 114's flight beside a corner of the rock, Change 14: the corner's light rim, drawn along the side, stood in it as a
         * pale sliver - "gap here in the stairs". The rock there is the dark inner corner's, which has no rim) */
        if (!(inst->layoutId == 30 && s == 0 && VoxelWorld_GetMetatileId(x - 1, y) == 0x244 && MetatileUV(b, 0x24D, &u0, &v0, &u1, &v1))
         && !VoxelMesh_TileUV(b, skyTop ? x : s == 0 ? x - 1 : x + 1, y, &u0, &v0, &u1, &v1)
         && (face < 0 || !MetatileUV(b, face, &u0, &v0, &u1, &v1)))
            continue;
        wx = s == 0 ? (float)x : (float)x + 1.0f;
        const float tu0 = u0, tu1 = u1;
        /* (Victory Road 1F/B1F, a flight run out in front: the floor rows before it drawn shorter (voxel_relief.c
         * sOutRows) meet the floor beside them at other points along their shared edge - hairline cracks there, the
         * sky through them (gap test). A plate of the floor beside, a hair under the floor, under that edge) */
        /* (not Jagged Pass's: beside its flights the ground is ledges and slopes, not the floor - the plate stood
         * out over them as pink bands beside the steps; its gap test is clean without) */
        if (sideByZ && (inst->layoutId == 163 || inst->layoutId == 285 || skyTop))
        {
            int rows = (int)(n0 - 1) / (VOXEL_RELIEF_SIDE - 1), nx = s == 0 ? x - 1 : x + 1;
            float zF0 = (float)(y + rows) + footOut, pu0, pv0, pu1, pv1;
            if (zFoot > zF0 + 0.01f && VoxelMesh_TileUV(b, nx, y + rows, &pu0, &pv0, &pu1, &pv1))
            {
                float xa = wx - 0.5f, xb = wx + 0.5f, hp = footOut - 1.0f / 64.0f;
                float za = zF0 - 0.05f, zb = zF0 + 2.05f;
                VoxelBuilder_Quad(b,
                    &(VoxelVertex){xa, hp, za, pu0, pv0, SHADE_TOP},
                    &(VoxelVertex){xb, hp, za, pu1, pv0, SHADE_TOP},
                    &(VoxelVertex){xb, hp, zb, pu1, pv1, SHADE_TOP},
                    &(VoxelVertex){xa, hp, zb, pu0, pv1, SHADE_TOP});
            }
        }
        for (unsigned q = 0; q + 1 < n; ++q)
        {
            /* (half and half, Route 112: the part behind where the face stood is cut into the cliff - closed up to the
             * top, as a recessed flight's; the part in front stands out of it - closed down to the foot) */
            if (half)
                foot = 0.5f * (pz[q] + pz[q + 1]) < faceZ ? topH : footOut;
            float ha = ph[q], hb = ph[q + 1];
            /* (Victory Road B2F, Brennan 2026-11-24 22:03, the lower flight: "Cut this part of the wall as it's just a
             * straight piece upright" - the rock beside its lower steps slopes down to the floor, and the side stood
             * up to the ledge's top all along, a slab over it. There the side goes up only to the ground beside it) */
            float fa = foot, fb = foot;
            if (sideByZ)
            {
                int nx = s == 0 ? x - 1 : x + 1, ni = s == 0 ? VOXEL_RELIEF_SIDE - 1 : 0;
                float ga = SideGroundAt(inst, nx, ni, y - 4, y + 6, pz[q]);
                float gb = SideGroundAt(inst, nx, ni, y - 4, y + 6, pz[q + 1]);
                /* (and where the steps stand out over lower ground - Victory Road 1F/B1F's run out in front, 22:31 - the
                 * side goes down to it: closed below the steps, facing out) */
                fa = ga < 0.0f ? foot : fminf(fmaxf(ga, footOut), foot);
                fb = gb < 0.0f ? foot : fminf(fmaxf(gb, footOut), foot);
                /* (in front of where the face stood (y + its top's height) always down to the foot: the rock beside
                 * bulges a little past that line, and the side read from it left a gap at the face's foot) */
                {
                    const float zFace = (float)y + topH - 1.0f / 256.0f;
                    if (pz[q] >= zFace) fa = footOut;
                    if (pz[q + 1] >= zFace) fb = footOut;
                }
                if ((fa - ha) * (fb - hb) < 0.0f)
                {
                    /* (one end above its step, the other below: both to the side the most of it is on) */
                    if (fabsf(fa - ha) > fabsf(fb - hb)) fb = hb;
                    else fa = ha;
                }
            }
            float ta = fabsf(ha - fa), tb = fabsf(hb - fb);
            if (ta <= 0.01f && tb <= 0.01f)
                continue;
            if (fabsf(pz[q + 1] - pz[q]) < 1e-4f)
                continue;   /* a riser: the side's outline goes straight down there, no area */
            /* (Victory Road B2F, Brennan 2026-11-24 21:12: its flights cut back into the ledge, their sides showed the
             * rock's whole drawing squeezed into every 4 px stretch - streaks. There the drawing runs along the side
             * a tile a tile, as the rock beside it lies: u by z) */
            /* Project QA - Change 9 (Brennan, Route 120 and the Battle Frontier's flights: "fix texture on inner wall"):
             * every other flight's sides had the same streaks - the rock's drawing squeezed into each tread's 4 px of
             * side, dark and light bands. They run a tile a tile along the side too. WJPC_FLIGHT_SIDE_SQUEEZED=1: as
             * before. */
            static int sSqueezed = -1;
            if (sSqueezed < 0)
                sSqueezed = getenv("WJPC_FLIGHT_SIDE_SQUEEZED") != NULL;
            if (sideByZ || !sSqueezed)
            {
                float zm = floorf(0.5f * (pz[q] + pz[q + 1])), fa = pz[q] - zm, fb = pz[q + 1] - zm;
                fa = fa < 0.0f ? 0.0f : fa > 1.0f ? 1.0f : fa;
                fb = fb < 0.0f ? 0.0f : fb > 1.0f ? 1.0f : fb;
                float ua = tu0 + (tu1 - tu0) * fa, ub = tu0 + (tu1 - tu0) * fb;
                if (s == 0) u0 = ub, u1 = ua;
                else u0 = ua, u1 = ub;
            }
            if (s == 0) /* faces west */
                VoxelBuilder_Quad(b,
                    &(VoxelVertex){wx, fb, pz[q + 1], u0, v1, SHADE_WEST},
                    &(VoxelVertex){wx, fa, pz[q],     u1, v1, SHADE_WEST},
                    &(VoxelVertex){wx, ha,   pz[q],     u1, v1 - (v1 - v0) * (ta < 1.0f ? ta : 1.0f), SHADE_WEST},
                    &(VoxelVertex){wx, hb,   pz[q + 1], u0, v1 - (v1 - v0) * (tb < 1.0f ? tb : 1.0f), SHADE_WEST});
            else        /* faces east */
                VoxelBuilder_Quad(b,
                    &(VoxelVertex){wx, fa, pz[q],     u0, v1, SHADE_EAST},
                    &(VoxelVertex){wx, fb, pz[q + 1], u1, v1, SHADE_EAST},
                    &(VoxelVertex){wx, hb,   pz[q + 1], u1, v1 - (v1 - v0) * (tb < 1.0f ? tb : 1.0f), SHADE_EAST},
                    &(VoxelVertex){wx, ha,   pz[q],     u0, v1 - (v1 - v0) * (ta < 1.0f ? ta : 1.0f), SHADE_EAST});
        }
    }
    b->lighting = keepLit;
    if (in && !sShaded)
        for (unsigned k = litFrom; k < b->count; ++k)
            if (b->vertices[k].shade < 3.0f)
                b->vertices[k].shade += 4.0f;
}

/*
 * Route 119's Acro Bike rails as 3D models (Brennan 2026-11-20 17:53: "Build real 3D rail models" - thin rails with
 * posts, level with the grass banks at both ends; the hop rails kept separate, tidied). The rail cells' relief lies
 * flat at the river (tools/voxel3ds/lower_rails.py, OVER_PX 0) and is drawn as the river (RailWaterArt); on it each
 * rail cell over the water stands a bar at the bank's height - where the drawing puts it, its top the drawing's
 * white bar (horizontal: rows 12-15, columns 1-14; vertical: columns 5-9), 3 px thick - and a post down to the
 * water. The bank cells with a rail's end drawn on them (0EC, 0F0, 0F2) are the bank, and the bar meets them flush.
 * WJPC_RAIL_OLD=1: no models (and the cells drawn as they are).
 */
static bool RailsOn(const VoxelMapInstance *inst)
{
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_RAIL_OLD") != NULL;
    /* Brennan 2026-11-20 19:31: "Apply this exact 3D rail + dark support post model ... to every other Acro Bike rail
     * section across the entire region". By metatile behaviour (MB_*_RAIL) Hoenn has two: Route 119 (General
     * 0EC-0FD over the river) and Safari Zone South (Lilycove 312-322, the same drawing, over the grass floor). */
    return !sOld && inst != NULL && (inst->layoutId == 35 || inst->layoutId == 241);
}

/* Safari Zone South's copy of the General rail drawing, as the General's metatile (and its floor: grass) */
static int RailGeneral(const VoxelMapInstance *inst, int mt)
{
    if (inst == NULL || inst->layoutId != 241)
        return mt;
    switch (mt)
    {
    case 0x312: return 0x0F0;
    case 0x313: return 0x0F1;
    case 0x314: return 0x0F2;
    case 0x316: case 0x31E: return 0x0FB;
    case 0x31D: return 0x0FD;
    case 0x315: return 0x0F5;
    case 0x321: return 0x0F9;
    default: return -1;
    }
}

static int RailKind(int mt)   /* 1 horizontal bar, 2 vertical bar, 3 under a rail (posts, side), 0 none */
{
    switch (mt)
    {
    case 0x0ED: case 0x0F1: case 0x0FD: case 0x0FB: return 1;
    case 0x0F3: case 0x0F4: case 0x0F7: return 2;
    case 0x0F5: case 0x0F9: case 0x0FC: return 3;
    default: return 0;
    }
}

bool VoxelMesh_RailWaterArt(const VoxelMapInstance *inst, int x, int y)
{
    return RailsOn(inst) && RailKind(RailGeneral(inst, VoxelWorld_GetMetatileId(x, y))) != 0;
}

/* what is drawn under a rail: Route 119's river, Safari Zone South's grass */
int VoxelMesh_RailFloorArt(const VoxelMapInstance *inst)
{
    return inst != NULL && inst->layoutId == 241 ? 0x001 : 0x206;
}

static bool RailJoins(const VoxelMapInstance *inst, int x, int y, int kind)
{
    int mt = RailGeneral(inst, VoxelWorld_GetMetatileId(x, y));
    if (VoxelWorld_GetInstanceAt(x, y) != inst)
        return false;
    if (RailKind(mt) == kind)
        return true;
    /* the bank's cells with the rail's end drawn on them */
    return kind == 1 ? (mt == 0x0F0 || mt == 0x0F2) : (mt == 0x0EC);
}

static void RailBox(VoxelBuilder *b, float xa, float xb, float za, float zb, float ytop, float ybot,
                    float u0, float v0, float u1, float v1, bool west, bool east, bool south, bool north, float k)
{
    VoxelBuilder_Quad(b,
        &(VoxelVertex){xa, ytop, za, u0, v0, SHADE_TOP * k},
        &(VoxelVertex){xb, ytop, za, u1, v0, SHADE_TOP * k},
        &(VoxelVertex){xb, ytop, zb, u1, v1, SHADE_TOP * k},
        &(VoxelVertex){xa, ytop, zb, u0, v1, SHADE_TOP * k});
    if (south)
        VoxelBuilder_Quad(b,
            &(VoxelVertex){xa, ybot, zb, u0, v1, SHADE_SOUTH * k},
            &(VoxelVertex){xb, ybot, zb, u1, v1, SHADE_SOUTH * k},
            &(VoxelVertex){xb, ytop, zb, u1, v0, SHADE_SOUTH * k},
            &(VoxelVertex){xa, ytop, zb, u0, v0, SHADE_SOUTH * k});
    if (north)
        VoxelBuilder_Quad(b,
            &(VoxelVertex){xb, ybot, za, u1, v1, SHADE_NORTH * k},
            &(VoxelVertex){xa, ybot, za, u0, v1, SHADE_NORTH * k},
            &(VoxelVertex){xa, ytop, za, u0, v0, SHADE_NORTH * k},
            &(VoxelVertex){xb, ytop, za, u1, v0, SHADE_NORTH * k});
    if (west)
        VoxelBuilder_Quad(b,
            &(VoxelVertex){xa, ybot, za, u0, v1, SHADE_WEST * k},
            &(VoxelVertex){xa, ybot, zb, u1, v1, SHADE_WEST * k},
            &(VoxelVertex){xa, ytop, zb, u1, v0, SHADE_WEST * k},
            &(VoxelVertex){xa, ytop, za, u0, v0, SHADE_WEST * k});
    if (east)
        VoxelBuilder_Quad(b,
            &(VoxelVertex){xb, ybot, zb, u1, v1, SHADE_EAST * k},
            &(VoxelVertex){xb, ybot, za, u0, v1, SHADE_EAST * k},
            &(VoxelVertex){xb, ytop, za, u0, v0, SHADE_EAST * k},
            &(VoxelVertex){xb, ytop, zb, u1, v0, SHADE_EAST * k});
}

/* Project QA Change 14: how high a rail's bar stands over a cell (tiles over the map's base), for whoever rides on it
 * (voxel_entities.c ObjectDeck): they stood on the floor or the river under it. */
bool VoxelMesh_RailTop(const VoxelMapInstance *inst, int x, int y, float *top)
{
    const int16_t *grid;
    int mt, kind;

    if (!RailsOn(inst) || getenv("WJPC_RAIL_RIDERS_LOW") != NULL)
        return false;
    mt = VoxelWorld_GetMetatileId(x, y);
    kind = RailKind(RailGeneral(inst, mt));
    if (inst->layoutId == 241 && (mt == 0x312 || mt == 0x314))
    {
        *top = 1.0f;
        return true;
    }
    if ((kind != 1 && kind != 2) || (grid = VoxelRelief_Cell(inst, x, y)) == NULL)
        return false;
    *top = grid[0] / 16.0f + 1.0f;
    return true;
}

static void EmitRailCell(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    const float p = 1.0f / 16.0f;
    const int16_t *grid;
    int mt, kind;
    float u0, v0, u1, v1, water, top, bot, shift;
    float pu0, pv0, pu1, pv1;

    if (!RailsOn(inst))
        return;
    mt = VoxelWorld_GetMetatileId(x, y);
    kind = RailKind(RailGeneral(inst, mt));
    /* Project QA Change 14 (Brennan, Safari Zone South's pen: "this needs raised up"): the rail's end drawn on the rock at
     * its east and west side (0x314, 0x312) lay on the slope; the same bar runs on over it to the bank's top, level.
     * The slope is drawn as the slope beside it (kArtSwap). */
    if (inst->layoutId == 241 && (mt == 0x312 || mt == 0x314) && getenv("WJPC_RAIL_ENDS_FLAT") == NULL)
    {
        const float za = (float)y + 12.0f * p + 1.0f, zb = (float)y + 2.0f;

        if (MetatileUV(b, 0x313, &u0, &v0, &u1, &v1))
            RailBox(b, (float)x, (float)x + 1.0f, za, zb, 1.0f + p * 0.5f, 1.0f - 3.0f * p, u0, v0 + (v1 - v0) * 12.0f / 16.0f, u1, v1,
                    mt == 0x312, mt == 0x314, true, true, 1.0f);
        return;
    }
    if (kind != 1 && kind != 2)
        return;
    grid = VoxelRelief_Cell(inst, x, y);
    if (grid == NULL || !MetatileUV(b, mt, &u0, &v0, &u1, &v1))
        return;
    /* the posts (Brennan 18:57: "Restore the dark grey/wooden-brown color and darker underwater shading on all the
     * vertical support poles"): the drawing's own dark post grey, 0F5's left column rows 0-2 */
    if (!MetatileUV(b, inst->layoutId == 241 ? 0x315 : 0x0F5, &pu0, &pv0, &pu1, &pv1))
        pu0 = u0, pv0 = v0, pu1 = u1, pv1 = v1;
    else
        pu1 = pu0 + (pu1 - pu0) * 1.0f / 16.0f, pv1 = pv0 + (pv1 - pv0) * 3.0f / 16.0f;
    water = grid[0] / 16.0f;
    top = water + 1.0f;          /* the bank's height: a level over the river */
    bot = top - 3.0f * p;
    shift = top;                 /* as far south as it is high (the relief's rule: depth = height) */
#define RU(c) (u0 + (u1 - u0) * (c) / 16.0f)
#define RV(r) (v0 + (v1 - v0) * (r) / 16.0f)
    if (kind == 1)
    {
        bool w = RailJoins(inst, x - 1, y, 1), e = RailJoins(inst, x + 1, y, 1);
        float xa = (float)x + (w ? 0.0f : p), xb = (float)x + 1.0f - (e ? 0.0f : p);
        float za = (float)y + 12.0f * p + shift, zb = (float)y + 1.0f + shift;

        RailBox(b, xa, xb, za, zb, top, bot, RU(w ? 0 : 1), RV(12), RU(e ? 16 : 15), RV(16), !w, !e, true, true, 1.0f);
        /* a post at the cell's middle, down to the river */
        RailBox(b, (float)x + 7.0f * p, (float)x + 9.0f * p, zb - 2.0f * p, zb, bot, water,
                pu0, pv0, pu1, pv1, true, true, true, true, 0.7f);
    }
    else
    {
        bool n = RailJoins(inst, x, y - 1, 2), s2 = RailJoins(inst, x, y + 1, 2);
        float xa = (float)x + 5.0f * p, xb = (float)x + 10.0f * p;
        float za = (float)y + (n ? 0.0f : p) + shift, zb = (float)y + (s2 ? 1.0f : 15.0f * p) + shift;

        RailBox(b, xa, xb, za, zb, top, bot, RU(5), RV(n ? 0 : 1), RU(10), RV(s2 ? 16 : 15), true, true, !s2, !n, 1.0f);
        RailBox(b, (float)x + 6.5f * p, (float)x + 8.5f * p, (za + zb) * 0.5f - p, (za + zb) * 0.5f + p, bot, water,
                pu0, pv0, pu1, pv1, true, true, true, true, 0.7f);
    }
#undef RU
#undef RV
}


/*
 * The cable car in 3D (Brennan 2026-11-21 17:25, image 5: "Both the cable car tower/pylon and the diagonal cable line
 * running up Mt. Chimney are still flat 2D ... rebuild them as proper 3D models"; his choices, 2026-11-22: pylons "Match
 * the 2D T posts", cable "Slight sag", no cabin). The 3DS reference has none (its VOXEL_STATUS: "the cable car's cables
 * are flat"). The line and posts are drawn on Route 112's and Mt. Chimney's rock (Lavaridge 0x250-0x265): in 3D those
 * cells are their plain rock (CableArtSwap, each drawing's exact match without the line), and the pylons stand as T
 * posts where the posts' feet are drawn - their height the drawing's (crossbar to foot: 2.28 tiles, 36.5 px), their
 * light blue and slate the drawing's - with the cable strung through their crossbars to the stations and on past the
 * maps' edges, a little slack between them. WJPC_CABLE_CAR_FLAT=1: flat, as drawn.
 */
typedef struct { uint16_t layout; int8_t px[3], py[3]; uint8_t n; float westX, eastX; int8_t westOff, eastOff; } CableLine;
/* pylon feet (cells, the bottom of the drawn post), and the line's ends: x, and whether it goes on off the map there
 * (its slope the drawing's, 0.5 rows a column) or ends level at a station's wall */
static const CableLine kCableLines[] = {
    { 28, { 4, 12, 24 }, { 17, 21, 26 }, 3, -8.0f, 27.1f, 1, 0 },   /* Route 112: up the mountain west, the station east */
    { 136, { 28 }, { 35 }, 1, 20.0f, 47.0f, 0, 1 },                  /* Mt. Chimney: the station west, down the mountain east */
};
enum { CABLE_SWAPS = 14 };
static const uint16_t kCableArt[CABLE_SWAPS][2] = {
    { 0x250, 0x272 }, { 0x251, 0x272 }, { 0x252, 0x271 }, { 0x253, 0x271 }, { 0x254, 0x271 }, { 0x255, 0x271 },
    { 0x259, 0x272 }, { 0x25A, 0x271 }, { 0x25B, 0x271 }, { 0x25C, 0x271 }, { 0x25D, 0x271 }, { 0x261, 0x27B },
    { 0x264, 0x271 }, { 0x265, 0x271 },
};
static bool CableOn(const VoxelMapInstance *inst, const CableLine **line)
{
    static int sFlat = -1;
    if (sFlat < 0)
        sFlat = getenv("WJPC_CABLE_CAR_FLAT") != NULL;
    if (sFlat || inst == NULL)
        return false;
    for (unsigned i = 0; i < sizeof(kCableLines) / sizeof(kCableLines[0]); ++i)
        if (inst->layoutId == kCableLines[i].layout)
        {
            if (line != NULL)
                *line = &kCableLines[i];
            return true;
        }
    return false;
}

/* the plain rock under a drawn line or post (Lavaridge tile set), or the metatile as it is - for the atlas: every
 * picture of those tiles in 3D (tops, cut edges, cliff faces) is the plain rock's. The 14 ids are drawn only on Route
 * 112 and Mt. Chimney (checked over every layout on the Lavaridge set). */
int VoxelMesh_CableArtPlain(int metatile)
{
    static int sFlat = -1;
    if (sFlat < 0)
        sFlat = getenv("WJPC_CABLE_CAR_FLAT") != NULL;
    if (sFlat)
        return metatile;
    for (unsigned i = 0; i < CABLE_SWAPS; ++i)
        if (kCableArt[i][0] == metatile)
            return kCableArt[i][1];
    return metatile;
}

/* the plain rock under a drawn line or post, or the metatile as it is */
int VoxelMesh_CableArtSwap(const VoxelMapInstance *inst, int metatile)
{
    if (!CableOn(inst, NULL))
        return metatile;
    for (unsigned i = 0; i < CABLE_SWAPS; ++i)
        if (kCableArt[i][0] == metatile)
            return kCableArt[i][1];
    return metatile;
}

enum { CABLE_POST_H_16THS = 36 };   /* foot to crossbar top, px */
static void CableBox(VoxelBuilder *b, float xa, float xb, float za, float zb, float yb, float yt, VoxelSolidColor c,
                     float k)
{
    float u0, v0, u1, v1;
    VoxelAtlas_SolidUV(c, &u0, &v0, &u1, &v1);
    RailBox(b, xa, xb, za, zb, yt, yb, u0, v0, u1, v1, true, true, true, true, k);
}

/* where a pylon's foot stands: its height and its world z (as far south as it is high) */
static void CableFoot(const VoxelMapInstance *inst, int x, int y, float *h, float *z)
{
    *h = VoxelRelief_CellLift(inst, x, y);
    *z = (float)y + 0.9f + VoxelRelief_CellShift(inst, x, y);
}

static void EmitCablePylon(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    const float p = 1.0f / 16.0f, top = CABLE_POST_H_16THS * p;
    float h, z, cx = (float)x + 0.5f;

    CableFoot(inst, x, y, &h, &z);
    /* the drawing: a foot 8 px wide a tile tall, the post 6 px wide up to the crossbar, the crossbar 14 px wide and
     * 5 px thick; the outline's slate a pixel round each */
    CableBox(b, cx - 4.0f * p, cx + 4.0f * p, z - 4.0f * p, z + 4.0f * p, h - 2.0f * p, h + 1.0f * p,
             VOXEL_SOLID_PYLON_DARK, 1.0f);
    CableBox(b, cx - 4.0f * p, cx + 4.0f * p, z - 4.0f * p, z + 4.0f * p, h + 1.0f * p, h + 16.0f * p,
             VOXEL_SOLID_PYLON, 1.0f);
    CableBox(b, cx - 3.5f * p, cx + 3.5f * p, z - 3.5f * p, z + 3.5f * p, h + 16.0f * p, h + 17.0f * p,
             VOXEL_SOLID_PYLON_DARK, 1.0f);
    CableBox(b, cx - 3.0f * p, cx + 3.0f * p, z - 3.0f * p, z + 3.0f * p, h + 17.0f * p, h + top - 5.0f * p,
             VOXEL_SOLID_PYLON, 1.0f);
    CableBox(b, cx - 7.0f * p, cx + 7.0f * p, z - 3.0f * p, z + 3.0f * p, h + top - 5.0f * p, h + top,
             VOXEL_SOLID_PYLON, 1.0f);
    CableBox(b, cx - 7.5f * p, cx + 7.5f * p, z - 3.5f * p, z + 3.5f * p, h + top - 6.0f * p, h + top - 5.0f * p,
             VOXEL_SOLID_PYLON_DARK, 1.0f);
}

/* a thin cable from a to b (world points), sagging by `sag` at its middle: two crossed ribbons, 1.5 px */
static void EmitCableSpan(VoxelBuilder *b, const float a[3], const float e[3], float sag)
{
    enum { PIECES = 12 };
    const float w = 0.75f / 16.0f;
    float u0, v0, u1, v1;
    float dx = e[0] - a[0], dz = e[2] - a[2], l = sqrtf(dx * dx + dz * dz);
    float nx = l > 0.0f ? -dz / l * w : w, nz = l > 0.0f ? dx / l * w : 0.0f;

    VoxelAtlas_SolidUV(VOXEL_SOLID_CABLE, &u0, &v0, &u1, &v1);
    for (int i = 0; i < PIECES; ++i)
    {
        float t0 = i / (float)PIECES, t1 = (i + 1) / (float)PIECES, q[2][3];
        for (int k = 0; k < 2; ++k)
        {
            float t = k ? t1 : t0;
            q[k][0] = a[0] + dx * t;
            q[k][1] = a[1] + (e[1] - a[1]) * t - sag * 4.0f * t * (1.0f - t);
            q[k][2] = a[2] + dz * t;
        }
        VoxelBuilder_Quad(b, &(VoxelVertex){q[0][0], q[0][1] - w, q[0][2], u0, v0, SHADE_SOUTH},
                          &(VoxelVertex){q[1][0], q[1][1] - w, q[1][2], u1, v0, SHADE_SOUTH},
                          &(VoxelVertex){q[1][0], q[1][1] + w, q[1][2], u1, v1, SHADE_SOUTH},
                          &(VoxelVertex){q[0][0], q[0][1] + w, q[0][2], u0, v1, SHADE_SOUTH});
        VoxelBuilder_Quad(b, &(VoxelVertex){q[0][0] - nx, q[0][1] + w, q[0][2] - nz, u0, v0, SHADE_TOP},
                          &(VoxelVertex){q[1][0] - nx, q[1][1] + w, q[1][2] - nz, u1, v0, SHADE_TOP},
                          &(VoxelVertex){q[1][0] + nx, q[1][1] + w, q[1][2] + nz, u1, v1, SHADE_TOP},
                          &(VoxelVertex){q[0][0] + nx, q[0][1] + w, q[0][2] + nz, u0, v1, SHADE_TOP});
    }
}

static void EmitCableCell(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    const CableLine *line;
    int lx, ly;

    if (!CableOn(inst, &line))
        return;
    lx = x - inst->originX;
    ly = y - inst->originY;
    for (unsigned i = 0; i < line->n; ++i)
        if (lx == line->px[i] && ly == line->py[i])
            EmitCablePylon(b, inst, x, y);
    /* the whole line, once: with the first pylon */
    if (lx != line->px[0] || ly != line->py[0])
        return;
    {
        const float p = 1.0f / 16.0f;
        float pt[8][3];
        unsigned n = 0;

        for (unsigned i = 0; i < line->n; ++i)
        {
            float h, z;
            CableFoot(inst, inst->originX + line->px[i], inst->originY + line->py[i], &h, &z);
            pt[n][0] = (float)(inst->originX + line->px[i]) + 0.5f;
            pt[n][1] = h + (CABLE_POST_H_16THS - 2.5f) * p;
            pt[n][2] = z;
            ++n;
        }
        /* the ends: level to a station's wall, or on off the map down (east) / up (west) the mountain as the drawing
         * runs, half a row a column, a quarter level a column */
        {
            float w[3], e[3], first[3], last[3];
            memcpy(first, pt[0], sizeof first);
            memcpy(last, pt[n - 1], sizeof last);
            w[0] = (float)inst->originX + line->westX;
            e[0] = (float)inst->originX + line->eastX;
            if (line->westOff)
            {
                float dxw = first[0] - w[0];
                w[1] = first[1] + 0.25f * dxw;
                w[2] = first[2] - 0.5f * dxw + 0.25f * dxw;
            }
            else
                w[1] = first[1], w[2] = first[2];
            if (line->eastOff)
            {
                float dxe = e[0] - last[0];
                e[1] = last[1] - 0.25f * dxe;
                e[2] = last[2] + 0.5f * dxe - 0.25f * dxe;
            }
            else
                e[1] = last[1], e[2] = last[2];
            EmitCableSpan(b, w, pt[0], 0.0f);
            for (unsigned i = 0; i + 1 < n; ++i)
            {
                float dx = pt[i + 1][0] - pt[i][0], dz = pt[i + 1][2] - pt[i][2];
                EmitCableSpan(b, pt[i], pt[i + 1], 0.03f * sqrtf(dx * dx + dz * dz));
            }
            {
                float dx = e[0] - last[0], dz = e[2] - last[2];
                EmitCableSpan(b, last, e, line->eastOff ? 0.03f * sqrtf(dx * dx + dz * dz) : 0.0f);
            }
            (void)p;
        }
    }
}

/*
 * Brennan 2026-11-22 13:38 (C9, Meteor Falls: "the circular floor craters ... are still flat 2D textures - convert
 * them into proper 3D ... crater models"): a crater (Meteor Falls 0x282 0x283 / 0x28A 0x28B, a 2x2 block) has its
 * rim raised round the bowl - a ring of its own drawing, up to CRATER_CAP px, each point 0.4 of its height south as
 * the rock mounds (his pick D). WJPC_FLAT_CRATERS=1: flat.
 */
extern const struct Tileset gTileset_MeteorFalls;
static void EmitCraterRim(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sOff = -1;
    static const float kR = 12.0f, kW = 3.5f, kCap = 4.0f;
    const float p = 1.0f / 16.0f;
    float u0, v0, u1, v1, h[17][17];
    int mt, k;

    if (sOff < 0)
        sOff = getenv("WJPC_FLAT_CRATERS") != NULL;
    if (sOff || inst->secondaryTileset != &gTileset_MeteorFalls)
        return;
    mt = VoxelWorld_GetMetatileId(x, y);
    k = mt == 0x282 ? 0 : mt == 0x283 ? 1 : mt == 0x28A ? 2 : mt == 0x28B ? 3 : -1;
    if (k < 0 || !MetatileUV(b, mt, &u0, &v0, &u1, &v1))
        return;
    for (int j = 0; j <= 16; j++)
        for (int i = 0; i <= 16; i++)
        {
            float dx = (float)((k & 1) * 16 + i) - 16.0f, dy = (float)((k >> 1) * 16 + j) - 15.5f;
            float t = 1.0f - fabsf(sqrtf(dx * dx + dy * dy) - kR) / kW;
            h[j][i] = t > 0.0f ? kCap * sinf(t * 1.5707963f) * p : 0.0f;
        }
    b->lift = VoxelRelief_CellLift(inst, x, y);
    b->shift = VoxelRelief_CellShift(inst, x, y);
    for (int r = 0; r < 16; r++)
        for (int c = 0; c < 16; c++)
        {
            if (h[r][c] <= 0.0f && h[r][c + 1] <= 0.0f && h[r + 1][c] <= 0.0f && h[r + 1][c + 1] <= 0.0f)
                continue;
            float x0 = (float)x + c * p, x1 = x0 + p, z0 = (float)y + r * p, z1 = z0 + p;
            float cu0 = u0 + (u1 - u0) * (c + 0.02f) / 16.0f, cu1 = u0 + (u1 - u0) * (c + 0.98f) / 16.0f;
            float cv0 = v0 + (v1 - v0) * (r + 0.02f) / 16.0f, cv1 = v0 + (v1 - v0) * (r + 0.98f) / 16.0f;
            float nz = ((h[r][c] + h[r][c + 1]) - (h[r + 1][c] + h[r + 1][c + 1])) * 0.5f / p;
            float nx = ((h[r][c] + h[r + 1][c]) - (h[r][c + 1] + h[r + 1][c + 1])) * 0.5f / p;
            float s = 0.96f - 0.22f * nz + 0.06f * nx;
            s = s < 0.6f ? 0.6f : s > 1.0f ? 1.0f : s;
            VoxelBuilder_Quad(b,
                &(VoxelVertex){x0, h[r][c], z0 + 0.4f * h[r][c], cu0, cv0, s},
                &(VoxelVertex){x1, h[r][c + 1], z0 + 0.4f * h[r][c + 1], cu1, cv0, s},
                &(VoxelVertex){x1, h[r + 1][c + 1], z1 + 0.4f * h[r + 1][c + 1], cu1, cv1, s},
                &(VoxelVertex){x0, h[r + 1][c], z1 + 0.4f * h[r + 1][c], cu0, cv1, s});
        }
    b->lift = 0.0f;
    b->shift = 0.0f;
}

/* Project QA Change 11 (Brennan 2026-12-14, Change 9 part 4, Sky Pillar's top: "make the background black with stars
 * and galaxies and nebulas around."): the cloud tiles round the tower's top (Pacifidlog 0x2C1) and the belt past the
 * map are not drawn - the space backdrop (voxel_gl.c DrawSpace) shows round it. WJPC_SKY_PILLAR_CLOUDS=1: as before. */
bool VoxelMesh_SkyPillarSpace(const VoxelMapInstance *inst)
{
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_SKY_PILLAR_CLOUDS") != NULL;
    /* (Project QA Change 14, Navel Rock's summit, 423: "the background sky needs to be the nebula sky like sky pillar") */
    return !sOld && inst != NULL && (inst->layoutId == 331 || inst->layoutId == 438 || inst->layoutId == 423);
}

/* A cell that is not drawn there: Sky Pillar's clouds (Pacifidlog 0x2C1). On Navel Rock's summit all but its lower floor: the
 * rock itself with its stairs, its mountain and what of it lies past the map are one model
 * (tools/voxel3ds/blender/props_navel.py); the heights are navel_top_relief.py's. */
#define ISLAND_HARBOR_LAYOUT 405   /* LAYOUT_ISLAND_HARBOR */
static bool SpaceCell(const VoxelMapInstance *inst, int x, int y)
{
    if (inst->layoutId == 423)
    {
        const int cx = x - inst->originX, cy = y - inst->originY;

        return !(cx >= 10 && cx <= 14 && cy >= 16 && cy <= 21) || (cx == 12 && cy == 16);
    }
    /* (Change 14: the islands' harbour, the row behind its hall - the dark blue the 2D game has all round it, a strip in the black here) */
    if (inst->layoutId == ISLAND_HARBOR_LAYOUT)
        return VoxelWorld_GetMetatileId(x, y) == 0x201;
    return VoxelWorld_GetMetatileId(x, y) == 0x2C1;
}

/* Project QA Change 13 (Brennan, Change 12 notes on nearly every interior: "make the black background the texture and
 * color of the wall going out so it doesnt look empty space"): round a room, where the 2D game shows black (the void's
 * cells, and past the map's edge), a level surface at the top of the room's walls - the tallest model the room has -
 * drawn with the back wall: WJPC_INDOOR_SURROUND=wall (its drawing tiled on), =plain (one colour of it), unset: black as before (a choice for him, asked with pictures). */
static int IndoorSurroundMode(void)
{
    static int sMode = -1;
    if (sMode < 0)
    {
        const char *e = getenv("WJPC_INDOOR_SURROUND");
        sMode = e == NULL ? 0 : !strcmp(e, "wall") ? 1 : !strcmp(e, "plain") ? 2 : 0;
    }
    return sMode;
}

static bool IndoorSurroundOf(const VoxelMapInstance *inst, float *h, int *mt)
{
    static int sLayout = -1;
    static float sH;
    static int sMt;
    if (inst->layoutId != sLayout)
    {
        sLayout = inst->layoutId;
        sH = 0.0f;
        sMt = -1;
        /* its height: the room's tallest model (its walls) */
        for (int y = 0; y < inst->height; ++y)
            for (int x = 0; x < inst->width; ++x)
            {
                float top = 0.0f;
                if (VoxelBuildings_CellAt(inst, inst->originX + x, inst->originY + y, NULL, &top) && top > sH)
                    sH = top;
            }
        /* its drawing: the back wall's - the commonest metatile of the first row that is mostly model (the wall) */
        for (int y = 0; y < inst->height && y < 6 && sMt < 0; ++y)
        {
            int cnt = 0, best = 0;
            for (int x = 0; x < inst->width; ++x)
                cnt += VoxelBuildings_CellAt(inst, inst->originX + x, inst->originY + y, NULL, NULL) ? 1 : 0;
            if (cnt * 2 < inst->width)
                continue;
            for (int x = 0; x < inst->width; ++x)
            {
                const int m = VoxelWorld_GetMetatileId(inst->originX + x, inst->originY + y);
                int n = 0;
                if (!VoxelBuildings_CellAt(inst, inst->originX + x, inst->originY + y, NULL, NULL))
                    continue;
                for (int k = 0; k < inst->width; ++k)
                    n += VoxelWorld_GetMetatileId(inst->originX + k, inst->originY + y) == m;
                if (n > best)
                {
                    best = n;
                    sMt = m;
                }
            }
        }
    }
    *h = sH;
    *mt = sMt;
    return sMt >= 0 && sH > 0.2f;
}

static void IndoorSurroundCell(VoxelBuilder *b, float wx, float wz, float h, int mt, int mode)
{
    float u0, v0, u1, v1;
    bool lighting = b->lighting;
    if (!MetatileUV(b, mt, &u0, &v0, &u1, &v1))
        return;
    if (mode == 2)
    {
        /* one texel of it: the wallpaper's, the middle of its lower half */
        const float u = u0 + (u1 - u0) * (8.5f / 16.0f), v = v0 + (v1 - v0) * (11.5f / 16.0f);
        u0 = u1 = u;
        v0 = v1 = v;
    }
    b->lighting = false;
    /* drawn as far south as it is high, as everything at that height (u, h, v + h); and at the floor's level too,
     * filling what the raised one leaves open beside the room's front corners */
    VoxelMesh_Top(b, wx, wz + h, h, 0.0f, u0, v0, u1, v1, 1.0f);
    VoxelMesh_Top(b, wx, wz, -0.02f, 0.0f, u0, v0, u1, v1, 1.0f);
    b->lighting = lighting;
}

static void EmitIndoorSurround(VoxelBuilder *b, const VoxelMapInstance *inst, int x0, int x1, int y)
{
    const int mode = IndoorSurroundMode(), M = 28;
    float h;
    int mt;
    if (mode == 0 || !inst->indoor || !IndoorSurroundOf(inst, &h, &mt))
        return;
    for (int x = x0; x < x1; ++x)
        if (VoxelWorld_ClassifyTile(x, y) == VOXEL_SHAPE_VOID)
            IndoorSurroundCell(b, (float)x, (float)y, h, mt, mode);
    {
        const int left = inst->originX, right = inst->originX + inst->width, top = inst->originY,
                  bottom = inst->originY + inst->height;
        if (x0 == left)
            for (int x = left - M; x < left; ++x)
                IndoorSurroundCell(b, (float)x, (float)y, h, mt, mode);
        if (x1 == right)
            for (int x = right; x < right + M; ++x)
                IndoorSurroundCell(b, (float)x, (float)y, h, mt, mode);
        if (y == top)
            for (int yy = top - M; yy < top; ++yy)
                for (int x = (x0 == left ? left - M : x0); x < (x1 == right ? right + M : x1); ++x)
                    IndoorSurroundCell(b, (float)x, (float)yy, h, mt, mode);
        if (y == bottom - 1)
            for (int yy = bottom; yy < bottom + M; ++yy)
                for (int x = (x0 == left ? left - M : x0); x < (x1 == right ? right + M : x1); ++x)
                    IndoorSurroundCell(b, (float)x, (float)yy, h, mt, mode);
    }
}

/*
 * Project QA Change 13 (Brennan 2026-12-17 16:59, Mt. Chimney: "what the machine is sitting on is supposed to be
 * hovering over the lava, there shouldnt be any ground connecting it to below like it is now"): the rock tip the
 * meteorite machine stands on (layout 136: the machine's cell 14,6 and the tip east of it, 15,6) reaches out over the
 * lava. The cells under it are lava (relief.bin, tools/voxel3ds/README.md); the machine's cell is a thin deck (no
 * skirts, lava run on under it, ModelFlatSkirts); the tip is drawn here as a slab of the ledge's rock at the ledge's
 * height, DECK_SLAB thick, with nothing under it but the lava. WJPC_CHIMNEY_DECK_OFF=1: none.
 */
static void EmitChimneyDeck(VoxelBuilder *b, const VoxelMapInstance *inst, int x, int y)
{
    static int sOff = -1;
    /* (a block a level and a half deep, hovering over the lava - 19:19: "it still needs to be hovering i ddint say
     * make it go all the way to the ground") */
    const float slab = 1.5f;
    float u0, v0, u1, v1;
    const int16_t *ledge;

    if (sOff < 0)
        sOff = getenv("WJPC_CHIMNEY_DECK_OFF") != NULL;
    if (sOff || inst->layoutId != MT_CHIMNEY_LAYOUT || x - inst->originX < 10 || x - inst->originX > 15
     || y - inst->originY < 5 || y - inst->originY > 7 || (x - inst->originX == 10 && y - inst->originY == 7))
        return;
    /* the lava under the walkway, seen under its block: a hair over anything laid under a deck (its run on, the
     * safety floor - the walkway's own drawing, the machine's) */
    if (y - inst->originY >= 6)
    {
        const float lv = 112.0f / 16.0f + 0.25f / 16.0f;
        float lu0, lv0, lu1, lv1;
        if (MetatileUV(b, 0x2BD, &lu0, &lv0, &lu1, &lv1))
            VoxelBuilder_Quad(b, &(VoxelVertex){(float)x, lv, y + lv, lu0, lv0, SHADE_TOP},
                              &(VoxelVertex){x + 1.0f, lv, y + lv, lu1, lv0, SHADE_TOP},
                              &(VoxelVertex){x + 1.0f, lv, y + 1.0f + lv, lu1, lv1, SHADE_TOP},
                              &(VoxelVertex){(float)x, lv, y + 1.0f + lv, lu0, lv1, SHADE_TOP});
    }
    /* the shelf behind the walkway (14,5): its east end an upright face down to the lava, as the walkway's */
    if (y - inst->originY == 5 && x - inst->originX == 14)
    {
        const int16_t *g = VoxelRelief_Cell(inst, x, y);
        float fu0, fv0, fu1, fv1;
        if (g != NULL && MetatileUV(b, 0x274, &fu0, &fv0, &fu1, &fv1))
        {
            const float h = g[12] / 16.0f, lo = h - slab, zn = y + h, zs = y + 1.0f + h;
            VoxelBuilder_Quad(b, &(VoxelVertex){x + 1.0f, h, zs, fu0, fv0, SHADE_EAST},
                              &(VoxelVertex){x + 1.0f, h, zn, fu1, fv0, SHADE_EAST},
                              &(VoxelVertex){x + 1.0f, lo, zn, fu1, fv1, SHADE_EAST},
                              &(VoxelVertex){x + 1.0f, lo, zs, fu0, fv1, SHADE_EAST});
        }
        return;
    }
    /* the walkway's front over the lava: a face a level deep under its south edge (18:50: "a cube rectangle") */
    if (y - inst->originY == 7 && x - inst->originX >= 11 && x - inst->originX <= 14)
    {
        const int16_t *g = VoxelRelief_Cell(inst, x, y);
        float fu0, fv0, fu1, fv1;
        if (g != NULL && MetatileUV(b, 0x274, &fu0, &fv0, &fu1, &fv1))
        {
            const float h = g[22] / 16.0f, lo = h - slab, zs = y + 1.0f + h, zs2 = zs;   /* (upright in the world: a block's face, not leaning back under it) */
            VoxelBuilder_Quad(b, &(VoxelVertex){(float)x, h, zs, fu0, fv0, SHADE_SOUTH},
                              &(VoxelVertex){x + 1.0f, h, zs, fu1, fv0, SHADE_SOUTH},
                              &(VoxelVertex){x + 1.0f, lo, zs2, fu1, fv1, SHADE_SOUTH},
                              &(VoxelVertex){(float)x, lo, zs2, fu0, fv1, SHADE_SOUTH});
            if (x - inst->originX == 11)   /* (its west end, closed: seen past it, the dark under the walkway - 19:00) */
                VoxelBuilder_Quad(b, &(VoxelVertex){(float)x, h, zs - 1.0f, fu0, fv0, SHADE_WEST},
                                  &(VoxelVertex){(float)x, h, zs, fu1, fv0, SHADE_WEST},
                                  &(VoxelVertex){(float)x, lo, zs2, fu1, fv1, SHADE_WEST},
                                  &(VoxelVertex){(float)x, lo, zs2 - 1.0f, fu0, fv1, SHADE_WEST});
        }
    }
    if (x - inst->originX != 15 || y - inst->originY != 6)
        return;
    ledge = VoxelRelief_Cell(inst, x - 2, y);   /* (13,6): the ledge the tip comes off */
    /* (in the ledge's own rock: 0x27F, its drawing west of the machine - (13,6)'s holds the machine's) */
    if (ledge == NULL || !MetatileUV(b, 0x27F, &u0, &v0, &u1, &v1))
        return;
    {
        /* (Brennan 18:47, his blue box: the overhang a block of the walkway's rock, both its rows, its face a level
         * deep over the lava) */
        const float h = ledge[12] / 16.0f, lo = h - slab;
        float fu0, fv0, fu1, fv1;
        if (!MetatileUV(b, 0x274, &fu0, &fv0, &fu1, &fv1))
            fu0 = u0, fv0 = v0, fu1 = u1, fv1 = v1;
        for (int c = 0; c < 2; ++c)   /* (two cells out from the machine) */
        for (int r = 0; r < 2; ++r)
        {
            const float xa = (float)(x + c), xb = x + c + 1.0f;
            /* (a point stands as far south as it is high) */
            const float zn = y + r + h, zs = y + r + 1.0f + h, zn2 = zn, zs2 = zs;   /* (faces upright) */
            VoxelBuilder_Quad(b, &(VoxelVertex){xa, h, zn, u0, v0, SHADE_TOP}, &(VoxelVertex){xb, h, zn, u1, v0, SHADE_TOP},
                              &(VoxelVertex){xb, h, zs, u1, v1, SHADE_TOP}, &(VoxelVertex){xa, h, zs, u0, v1, SHADE_TOP});
            /* east */
            if (c == 1)
            VoxelBuilder_Quad(b, &(VoxelVertex){xb, h, zs, fu0, fv0, SHADE_EAST}, &(VoxelVertex){xb, h, zn, fu1, fv0, SHADE_EAST},
                              &(VoxelVertex){xb, lo, zn2, fu1, fv1, SHADE_EAST}, &(VoxelVertex){xb, lo, zs2, fu0, fv1, SHADE_EAST});
            /* underside */
            VoxelBuilder_Quad(b, &(VoxelVertex){xa, lo, zs2, u0, v0, SHADE_NORTH}, &(VoxelVertex){xb, lo, zs2, u1, v0, SHADE_NORTH},
                              &(VoxelVertex){xb, lo, zn2, u1, v1, SHADE_NORTH}, &(VoxelVertex){xa, lo, zn2, u0, v1, SHADE_NORTH});
            if (r == 1)   /* south: the face over the lava */
                VoxelBuilder_Quad(b, &(VoxelVertex){xa, h, zs, fu0, fv0, SHADE_SOUTH}, &(VoxelVertex){xb, h, zs, fu1, fv0, SHADE_SOUTH},
                                  &(VoxelVertex){xb, lo, zs2, fu1, fv1, SHADE_SOUTH}, &(VoxelVertex){xa, lo, zs2, fu0, fv1, SHADE_SOUTH});
            else          /* north */
                VoxelBuilder_Quad(b, &(VoxelVertex){xb, h, zn, fu0, fv0, SHADE_NORTH}, &(VoxelVertex){xa, h, zn, fu1, fv0, SHADE_NORTH},
                                  &(VoxelVertex){xa, lo, zn2, fu1, fv1, SHADE_NORTH}, &(VoxelVertex){xb, lo, zn2, fu0, fv1, SHADE_NORTH});
        }
    }
}

void VoxelMesh_EmitGroundRow(VoxelBuilder *builder, const VoxelMapInstance *inst,
                             int x0, int x1, int y)
{
    const bool space = VoxelMesh_SkyPillarSpace(inst)   /* (Change 11: Sky Pillar's clouds not drawn) */
                    || inst->layoutId == ISLAND_HARBOR_LAYOUT;
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitRailCell(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitCableCell(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitCraterRim(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        EmitChimneyDeck(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitSafetyFloor(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        if ((x == inst->originX || x == inst->originX + inst->width - 1
          || y == inst->originY || y == inst->originY + inst->height - 1) && !SPRockCell(inst, x, y))
            EmitSeamSkirt(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        EmitVoidCliff(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitFlightSides(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitWalkwayRail(builder, inst, x, y);
    EmitCurbRow(builder, inst, x0, x1, y);
    EmitHedgeRow(builder, inst, x0, x1, y);
    for (int x = x0; x < x1; ++x)
        EmitLogBridgeCell(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
    {
        EmitPacifidlogHut(builder, inst, x, y);
        EmitMockups(builder, inst, x, y);
    }
    EmitIndoorSurround(builder, inst, x0, x1, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitFeeder(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitR115East(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
        if (!(space && SpaceCell(inst, x, y)))
        EmitSkyPillarRock(builder, inst, x, y);
    for (int x = x0; x < x1; ++x)
    {
        VoxelVisualShape shape = VoxelMesh_Classify(x, y);

        if (space && SpaceCell(inst, x, y))
            continue;   /* (Change 11: Sky Pillar's clouds - space shows round its top) */
        /* The tree pass supplies both the trunk's ground and its crown; a
         * step it stands on is drawn here. A trunk in water leaves the
         * water to this pass (VoxelTree_LaysGround). */
        if (VoxelWorld_UsesTreeSprites(inst)
         && VoxelTree_Part(inst->secondaryTileset, VoxelWorld_GetMetatileId(x, y)) >= 0
         && VoxelTree_LaysGround(inst->secondaryTileset, VoxelWorld_GetMetatileId(x, y)))
        {
            EmitTreeStep(builder, inst, x, y);
            continue;
        }
        EmitBridgeRopes(builder, inst, x, y);
        if (EmitPlankBridgeCell(builder, inst, x, y))
            continue;
        EmitMuseumProps(builder, inst, x, y);
        EmitBirthTrees(builder, inst, x, y);
        EmitCaveLadder(builder, inst, x, y);
        if (EmitPyramidSky(builder, inst, x, y))
            continue;
        if (SPRockCell(inst, x, y))
        {
            /* (the sea round the model's rounded corners: the open sea (0x170), at the map's sea level - one level
             * under the rock, skypillar_sea_relief.py) */
            float su0, sv0, su1, sv1, sh = -1.0f;

            if (MetatileUV(builder, 0x170, &su0, &sv0, &su1, &sv1))
                VoxelMesh_Top(builder, (float)x, (float)y + sh, sh, 0.0f, su0, sv0, su1, sv1, SHADE_TOP);
            continue;
        }
        if (shape == VOXEL_SHAPE_VOID)
        {
            const int cornerFloor = RoomCornerFloor(inst, x, y);

            if (cornerFloor >= 0)
            {
                float cu0, cv0, cu1, cv1;

                /* (over the dark strip at the side walls' foot, 1/32 tile up) */
                if (MetatileUV(builder, cornerFloor, &cu0, &cv0, &cu1, &cv1))
                    VoxelMesh_Top(builder, (float)x, (float)y, 0.055f, 0.0f, cu0, cv0, cu1, cv1, SHADE_TOP);
                continue;
            }
            /* (Trainer Hill's middle block: its black well is the void's metatile - drawn nothing, it left a hole
             * in the block's top, the walls' dark inner sides standing in it. Its top lies there, black.) */
            float rh, u0, v0, u1, v1;

            if (getenv("WJPC_TRAINER_HILL_WELL_OLD") == NULL && RaisedBlockCell(inst, x, y, &rh) == HILL_WALL
             && MetatileUV(builder, VoxelWorld_GetMetatileId(x, y), &u0, &v0, &u1, &v1))
                EmitHillWall(builder, inst, x, y, u0, v0, u1, v1);
            continue;
        }
        {
            float u0, v0, u1, v1, rh;
            int raised = RaisedBlockCell(inst, x, y, &rh);

            if (raised != 0 && MetatileUV(builder, VoxelWorld_GetMetatileId(x, y), &u0, &v0, &u1, &v1))
            {
                if (raised == 1)
                    EmitRaisedBlock(builder, x, y, rh, u0, v0, u1, v1);
                else if (raised == HILL_WALL)
                    EmitHillWall(builder, inst, x, y, u0, v0, u1, v1);
                else if (raised == HILL_STONE)
                    EmitHillStone(builder, inst, x, y, u0, v0, u1, v1);
                else if (raised == HILL_PILLAR)
                    EmitHillPillar(builder, inst, x, y, u0, v0, u1, v1);
                else if (raised == HILL_CAP)
                    EmitHillFloor(builder, inst, x, y, u0, v0, u1, v1);
                else if (raised == HILL_RAIL)
                    EmitHillRails(builder, inst, x, y, u0, v0, u1, v1);
                else if (raised == MUSEUM_CARPET || raised == MUSEUM_FLAT)
                {
                    bool lighting = builder->lighting;

                    if (raised == MUSEUM_FLAT || MetatileUV(builder, 0x201, &u0, &v0, &u1, &v1))
                    {
                        builder->lighting = false;
                        VoxelBuilder_Quad(builder, &(VoxelVertex){ (float)x, 0.0f, (float)y, u0, v0, 5.0f },
                                          &(VoxelVertex){ (float)x + 1, 0.0f, (float)y, u1, v0, 5.0f },
                                          &(VoxelVertex){ (float)x + 1, 0.0f, (float)y + 1, u1, v1, 5.0f },
                                          &(VoxelVertex){ (float)x, 0.0f, (float)y + 1, u0, v1, 5.0f });
                        builder->lighting = lighting;
                    }
                }
                else
                    EmitStandingWall(builder, inst, x, y, rh, u0, v0, u1, v1);
                continue;
            }
        }
        /* A lifted cell lays its own drawing on its relief. A slope - rock,
         * stairs - is nothing but that; a level lifted cell still carries
         * whatever stands on it, drawn below with the same lift. */
        {
            const int16_t *relief = VoxelRelief_Cell(inst, x, y);

            /* A building's cells are its model's: a mountain's foot that
             * runs on under a roof is not drawn over it. Not under a model
             * lower than a level standing on a slope (Lavaridge's benches
             * and the stones of its spring along the face under the
             * boardwalk): it hides no face, and its ground laid flat at the
             * cell's centre was a plate half a level up the face, the void
             * either side of it. Only a face or a corner one level tall:
             * a sea ramp under a rock, Rustboro's slopes under its fences
             * are still laid flat. */
            float modelTop;
            /* a model's cell it stands over nothing of, its drawing on the
             * face behind: the relief, drawn less the model */
            int bare = -1;

            if (relief != NULL && VoxelBuildings_CellAt(inst, x, y, NULL, &modelTop)
             && !VoxelBuildings_BareVariant(inst, x, y, &bare) && !CliffBehindModel(inst, x, y, &bare))
            {
                int lo = relief[0], hi = relief[0];

                for (unsigned i = 1; i < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++i)
                {
                    lo = relief[i] < lo ? relief[i] : lo;
                    hi = relief[i] > hi ? relief[i] : hi;
                }
                if (!(modelTop > 0.0f && modelTop < 1.0f && hi - lo == 16))
                {
                    relief = NULL;
                    ModelFlatSkirts(builder, inst, x, y);
                }
            }
            if (relief != NULL)
            {
                /* A signpost's drawing is the sign: its relief is laid with
                 * the ground round it, and the sign stands without its own. */
                bool sign = VoxelSign_IsCell(inst, x, y);
                float foot = 0.0f, u0, v0, u1, v1;
                int ground = -1, art = -1, wall = -1;
                unsigned sides = 0xFF;
                const uint8_t *cutRows = NULL;
                int cut = sign ? -1 : VoxelRelief_Cut(inst, x, y, &foot, &ground, &wall, &sides);
                /* the ground behind its back, for its north face (not a
                 * band going on under it, a deck, a canopy) */
                const int back = cut != -1 && !(sides & (VOXEL_RELIEF_GOES_ON | VOXEL_RELIEF_GOES_ON_SOUTH
                                                         | VOXEL_RELIEF_THIN_DECK | VOXEL_RELIEF_CANOPY))
                               ? ground : -1;
                const int backWall = wall;
                /* a back's wall stands only behind a whole top: a cut tile's
                 * cleared pixels showed it through as teeth (EmitNorthFace) */
                const bool backStands = cut == VOXEL_RELIEF_NO_VARIANT;

                /* that ground: the one matched to the drawing round the sign
                 * (the cell south of it without one) */
                if (sign && VoxelSign_Ground(inst, x, y, &art)
                 && !MetatileUV(builder, art, &u0, &v0, &u1, &v1))
                {
                    /* Wally's Journey PC: the recorded ground isn't in this tileset;
                     * lay the ground of the cell south of the sign instead. */
                    art = VoxelWorld_GetMetatileId(x, y + 1);
                    if (!MetatileUV(builder, art, &u0, &v0, &u1, &v1))
                        art = -1;
                }
                /* and the cell north of a sign whose head is drawn in it
                 * (a gym sign's round top): the ground under the head, as
                 * on a map with no relief - its drawing laid on the relief
                 * painted the head flat on the ground behind the sign */
                if (!sign && cut == -1 && VoxelSign_HeadGround(inst, x, y, &art)
                 && !MetatileUV(builder, art, &u0, &v0, &u1, &v1))
                    art = -1;
                if (bare >= 0 && MetatileUV(builder, bare, &u0, &v0, &u1, &v1))
                    art = bare;
                /* a cave's plank bridge: the ground on under it in its own drawing, the planks over it */
                {
                    float deck;

                    if (VoxelRelief_CaveDeck(inst, x, y, &deck))
                    {
                        const int under = CaveUnderBridge(inst, x, y, relief);

                        EmitCaveBridgeCell(builder, inst, x, y, deck);
                        if (MetatileUV(builder, under, &u0, &v0, &u1, &v1))
                            art = under;
                    }
                }

                /* a canopy cleared: its variant on its relief, over a plate
                 * of the ground under the crown; the rest as a cell with no
                 * variant (VOXEL_RELIEF_CANOPY) */
                int canopy = -1, plate = -1;

                if (cut >= 0 && cut < (int)VOXEL_CUTS && (sides & VOXEL_RELIEF_CANOPY))
                {
                    if (MetatileUV(builder, (int)(VOXEL_CUT_FIRST + (unsigned)cut), &u0, &v0, &u1, &v1))
                        canopy = (int)(VOXEL_CUT_FIRST + (unsigned)cut);
                    if (canopy >= 0 && wall >= 0 && MetatileUV(builder, wall, &u0, &v0, &u1, &v1))
                        plate = wall;
                    wall = -1;
                    cut = VOXEL_RELIEF_NO_VARIANT;
                }

                /*
                 * A cut tile (voxel_relief.h): the cell's own drawing lies
                 * flat at its foot and its relief shows the rock alone, cut
                 * where its pixels end, leaving the quads on the foot to
                 * the flat drawing. Without a slot for the variant, the
                 * tile as it is.
                 */
                /*
                 * The ground behind a terrace's rim, run on under the cell
                 * two pixels under its own level (voxel_relief.h): only ever
                 * seen from above, past the rim's edge. The cell's relief
                 * is drawn as it is.
                 */
                if (cut == VOXEL_RELIEF_NO_VARIANT)
                {
                    /* (or the one south of it, a row back: a bridge's deck over
                     * a band whose row north is another plank) */
                    const int from = (sides & VOXEL_RELIEF_GOES_ON_SOUTH) ? y + 1 : y - 1;
                    const int16_t *north = VoxelWorld_GetInstanceAt(x, from) == inst
                                         ? VoxelRelief_Cell(inst, x, from) : NULL;

                    if ((sides & (VOXEL_RELIEF_GOES_ON | VOXEL_RELIEF_GOES_ON_SOUTH)) && north != NULL)
                    {
                        /* the flank north of this top goes on under it, a row
                         * on and a pixel down, its own drawing (its cut
                         * variant if it has one) */
                        float nf, a0, b0, a1, b1;
                        int ng, nw, nart = -1;
                        unsigned ns;
                        int nc = VoxelRelief_Cut(inst, x, from, &nf, &ng, &nw, &ns);

                        const uint8_t *nrows = NULL;
                        unsigned nl, nm;

                        if ((sides & VOXEL_RELIEF_GOES_ON_FACE) && wall >= 0
                         && MetatileUV(builder, wall, &a0, &b0, &a1, &b1))
                        {
                            /* a corner cut along its rock: whole, as the
                             * band's side face, or the gap a steeper camera
                             * finds between it and this top showed the
                             * ground below */
                            nart = wall;
                        }
                        else if (nc >= 0 && nc < (int)VOXEL_CUTS
                         && MetatileUV(builder, (int)(VOXEL_CUT_FIRST + (unsigned)nc), &a0, &b0, &a1, &b1))
                        {
                            nart = (int)(VOXEL_CUT_FIRST + (unsigned)nc);
                            if (!VoxelRelief_CutVariant((unsigned)nc, &nl, &nm, &nrows))
                                nrows = NULL;
                        }
                        builder->lift = -1.0f / 16.0f;
                        builder->shift = builder->lift;
                        EmitRelief(builder, x, y, north, VoxelRelief_Depth(inst, x, from), from, nart,
                                   false, 0, nrows);
                        builder->lift = 0.0f;
                        builder->shift = 0.0f;
                    }
                    /* (its `wall` was that face, no cliff of its own) */
                    if (sides & VOXEL_RELIEF_GOES_ON_FACE)
                        wall = -1;
                    if (ground >= 0 && MetatileUV(builder, ground, &u0, &v0, &u1, &v1))
                    {
                        sRunOnGround = ground;
                        EmitGroundRunOn(builder, inst, x, y, foot, u0, v0, u1, v1);
                        sRunOnGround = -1;
                    }
                    cut = -1;
                }
                else if (cut >= 0 && cut < (int)VOXEL_CUTS
                      && MetatileUV(builder, (int)(VOXEL_CUT_FIRST + (unsigned)cut), &u0, &v0, &u1, &v1)
                      && VoxelMesh_TileUV(builder, x, y, &u0, &v0, &u1, &v1))
                    art = (int)(VOXEL_CUT_FIRST + (unsigned)cut);
                else
                    cut = -1;
                /* Brennan 2026-11-21 23:06 (Route 117's rock mound under the north-west woods: "it should just be
                 * trees no green tiles"): a cut slope (a drawing with clear pixels) on the map's north row with a wood
                 * of the belt beyond it is drawn whole in the map's rock face. Its tile is the rock with the wood's crowns
                 * painted over it (Mauville's 0x235/0x237): laid on the slope, and flat at its foot with the ground
                 * under its clear pixels (EmitCutGround and the run-on), the crowns were green wedges at the mound's
                 * back corners. The wood's 3D trees are the crowns. WJPC_EDGE_SLOPE_OWN_ART=1: as before. */
                int edgeRock = -1;
                if (art >= (int)VOXEL_CUT_FIRST)
                    edgeRock = EdgeSlopeRock(builder, inst, x, y, relief);
                if (getenv("WJPC_EDGE_DUMP") != NULL && y == inst->originY && VoxelRelief_IsSlope(relief))
                    fprintf(stderr, "EDGESLOPE layout %d (%d,%d) mt %03X art %d cut %d rock %X west %d east %d\n", inst->layoutId, x - inst->originX,
                            y - inst->originY, VoxelWorld_GetMetatileId(x, y), art, cut, (unsigned)edgeRock, relief[10], relief[14]);
                if (cut >= 0 && edgeRock < 0)
                {
                    builder->lift = foot;
                    builder->shift = foot;
                    /*
                     * Its flat layer: with a ground behind it, that ground
                     * where the drawing has rock and the drawing where it is
                     * background (EmitCutGround); with none, the whole
                     * drawing. The rock the drawing carries, flat at the
                     * foot, showed as a dark wedge on the sand wherever the
                     * lifted rock did not cover it.
                     */
                    {
                        unsigned vLayout = 0, vMetatile = 0;
                        float gnd[4];

                        if (ground >= 0 && VoxelRelief_CutVariant((unsigned)cut, &vLayout, &vMetatile, &cutRows)
                         && MetatileUV(builder, ground, &gnd[0], &gnd[1], &gnd[2], &gnd[3]))
                            EmitCutGround(builder, x, y, u0, v0, u1, v1, cutRows, gnd,
                                          relief, (int)lroundf(foot * 16.0f));
                        else
                        {
                            cutRows = NULL;
                            EmitCutGround(builder, x, y, u0, v0, u1, v1, NULL, NULL, relief, 0);
                        }
                    }
                    /* and the ground behind it, run on under the rock beside
                     * it, a pixel under its own level: only ever seen through
                     * the clear background, never beside anything drawn */
                    if (ground >= 0 && MetatileUV(builder, ground, &u0, &v0, &u1, &v1))
                        for (unsigned k = 0; k < sizeof(kCutFill) / sizeof(kCutFill[0]); ++k)
                        {
                            int nx = x + kCutFill[k][0], ny = y + kCutFill[k][1];
                            const int16_t *n = VoxelWorld_GetInstanceAt(nx, ny) == inst
                                             ? VoxelRelief_Cell(inst, nx, ny) : NULL;
                            int top = INT16_MIN;

                            for (unsigned g = 0; n != NULL && g < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++g)
                                if (n[g] > top)
                                    top = n[g];
                            float nu0 = u0, nv0 = v0, nu1 = u1, nv1 = v1, nfoot;
                            int nground, nwall;
                            unsigned nsides;

                            if (n == NULL || top <= (int)lroundf(foot * 16.0f))
                                continue;
                            /* what runs on under the neighbour is the ground
                             * the neighbour itself stands on, if it has one of
                             * its own: this tile's sea under the next tile's
                             * sand was a bar of water across the beach */
                            /* (Change 14: not where the neighbour's lies a level over it - a terrace of its own: under that goes on
                             * this tile's. Behind Ever Grande's wall the terrace's rock lay a level too low, a brown corner on the
                             * lawn, "these spiked sloped walls need to be gone". WJPC_RUNON_TERRACE=1: as before) */
                            static int sTerrace = -1;
                            if (sTerrace < 0)
                                sTerrace = getenv("WJPC_RUNON_TERRACE") != NULL;
                            if (VoxelRelief_Cut(inst, nx, ny, &nfoot, &nground, &nwall, &nsides) != -1 && nground >= 0
                             && (sTerrace || nfoot < foot + 0.9f || ShoreWater(ground))
                             && !MetatileUV(builder, nground, &nu0, &nv0, &nu1, &nv1))
                            {
                                nu0 = u0; nv0 = v0; nu1 = u1; nv1 = v1;
                            }
                            /* a hair apart by side: two cut tiles may run
                             * their grounds on under the same cell */
                            builder->lift = foot - (1.0f + 0.125f * (float)k) / 16.0f;
                            builder->shift = builder->lift;
                            /* lit as the ground it is seen beside, this
                             * tile's own at its foot: in full sun it was a
                             * bright wedge in the shade the rock casts. A
                             * world point, the map's base counted: without
                             * it, on a raised map (Route 120) the sample lay
                             * inside the rock and the fill was a dark square
                             * on the water beside every cut tile */
                            builder->lightingConstant = 1.0f;
#if CTR_VOXEL_LIGHTING
                            /* (Change 14: the brightest of its open points; its middle lay under the rock itself in a
                             * corner square - a black line behind Mt. Chimney's. WJPC_CUT_GROUND_DARK=1: as before) */
                            if (builder->lighting)
                                builder->lightingConstant = getenv("WJPC_CUT_GROUND_DARK") == NULL
                                    ? OpenGroundLight(builder, inst, x, y, foot)
                                    : VoxelLighting_Sample(x + 0.5f, foot + builder->base + 0.05f,
                                                           VoxelBuilder_StretchZ(builder, y + 0.5f + foot));
#endif
                            EmitRunOn(builder, inst, nx, ny, nu0, nv0, nu1, nv1);
                            builder->lightingConstant = -1.0f;
                        }
                    builder->lift = 0.0f;
                    builder->shift = 0.0f;
                }
                if (getenv("WJPC_ART_DUMP") != NULL && inst->layoutId == MT_CHIMNEY_LAYOUT)   /* (test aid) */
                    fprintf(stderr, "ARTDUMP %d %d art %d cut %d sides %x wall %x\n", x - inst->originX, y - inst->originY, art, cut, sides, wall);
                /* a tree's cell on the rock: the rock's face, not the leaves */
                if (art < 0 && (sides & VOXEL_RELIEF_FACE_TOP) && wall >= 0
                 && MetatileUV(builder, wall, &u0, &v0, &u1, &v1))
                    art = wall;
                if (canopy >= 0)
                {
                    /* the ground the crown was drawn over, seen where its
                     * pixels are cleared */
                    if (plate >= 0)
                    {
                        /* (a pixel under it, not a pixel north: shifted
                         * too, its south edge left a hair of the void past
                         * the crown's cleared pixels there) */
                        builder->lift = -1.0f / 16.0f;
                        builder->shift = 0.0f;
                        EmitRelief(builder, x, y, relief, VoxelRelief_Depth(inst, x, y), y, plate,
                                   false, 0, NULL);
                        builder->lift = 0.0f;
                        builder->shift = 0.0f;
                    }
                    art = canopy;
                }
                /* Brennan 2026-11-21 23:06 (Route 117's rock mound under the north-west woods: "it should just be
                 * trees no green tiles"): a slope on the map's north row with a wood of the belt beyond it is drawn
                 * in the map's rock face - its tile (and its cut variant: the tile with its clear pixels cut out) is
                 * the rock with the wood's crowns painted over it (Mauville's 0x235/0x237), and laid on the slope the crowns were green wedges at the mound's back corners. The
                 * wood's 3D trees are the crowns. WJPC_EDGE_SLOPE_OWN_ART=1: its own drawing, as before. */
                if (edgeRock >= 0)
                {
                    /* (whole: the cut's clear pixels were the crowns, the ground showed through them) */
                    art = edgeRock;
                    cut = -1;
                    cutRows = NULL;
                    /* (Change 14, "2D tree still there": and whole on its sides too - the tile's clear pixels, the
                     * crowns, had left the rock open to the west, the ground under it showing. WJPC_EDGE_SLOPE_OPEN=1) */
                    if (getenv("WJPC_EDGE_SLOPE_OPEN") == NULL)
                    {
                        sides |= VOXEL_RELIEF_BLOCK_WALLS | 0xFFu;
                        if (inst->primaryTileset == (const void *)&gTileset_General)
                            wall = 0x07C;
                    }
                }
                art = BirthTreeGround(inst, x, sign ? y + 1 : y, art);
                art = LadderGround(inst, x, sign ? y + 1 : y, art);
                art = FeederGround(inst, x, y, art);
                const bool keepLit = builder->lighting, nook = EverGrandeNook(inst, x, y) || LavaridgeJoinLit(inst, x, y);
                const unsigned nookFirst = builder->count;
                if (nook)
                    builder->lighting = false;
                EmitRelief(builder, x, y, relief, VoxelRelief_Depth(inst, x, y),
                           sign ? y + 1 : y, art, cut >= 0, (int)lroundf(foot * 16.0f), cutRows);
                /* (a log bridge's deck stands on nothing: no rock face under it - Brennan, Change 12, Route 120 "weird
                 * rock under bridge"; the logs, EmitLogBridgeCell. WJPC_LOG_BRIDGE_FLAT=1: as before) */
                const bool logDeck = inst->secondaryTileset == (const void *)&gTileset_Fortree
                                  && getenv("WJPC_LOG_BRIDGE_FLAT") == NULL
                                  && (LogBridgeTop(VoxelWorld_GetMetatileId(x, y)) || LogBridgeBottom(VoxelWorld_GetMetatileId(x, y)));
                if (wall >= 0 && !logDeck)
                    EmitCliffWalls(builder, inst, x, y, relief, VoxelRelief_Depth(inst, x, y), wall,
                                   art, sign ? y + 1 : y, sides, back >= 0 && backStands);
                EmitEverGrandePatch(builder, inst, x, y);
                if (back >= 0)
                {
                    /* its back in its own cliff wall, else the map's */
                    int face = backWall >= 0 && backWall < VOXEL_RELIEF_NO_FACE ? backWall : VoxelRelief_FaceTile(inst);

                    EmitNorthFace(builder, inst, x, y, relief, VoxelRelief_Depth(inst, x, y),
                                  backStands ? (face >= 0 ? face : back) : -1, back);
                }
                builder->lighting = keepLit;
                /* (and lit as the ground: the shader lights a face by its facing, the sky's blue alone on one turned
                 * from the sun - shade + 4, its vFlat, as a cave's faces) */
                if (nook)
                    for (unsigned k = nookFirst; k < builder->count; ++k)
                        if (builder->vertices[k].shade < 3.0f)
                            builder->vertices[k].shade += 4.0f;
                if (VoxelRelief_IsSlope(relief))
                {
                    /* A signpost at the foot of a face stands on the ground
                     * under its board, three quarters of the way down the
                     * cell (voxel_sign.c's EmitSign). */
                    const int16_t *depth = VoxelRelief_Depth(inst, x, y);
                    const int under = 3 * VOXEL_RELIEF_SIDE + 2;

                    builder->lift = relief[under] / 16.0f;
                    builder->shift = depth[under] / 16.0f;
                    VoxelSign_EmitStanding(builder, inst, x, y);
                    builder->lift = 0.0f;
                    builder->shift = 0.0f;
                    continue;
                }
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                VoxelSign_EmitStanding(builder, inst, x, y);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
                continue;
            }
        }
        /* A modelled building brings its own walls and roof; what is
         * left of its cells is the ground its drawing was painted over. */
        {
            int ground;
            float u0, v0, u1, v1;

            if (VoxelBuildings_CellAt(inst, x, y, &ground, NULL))
            {
                /* Project QA Change 13 (Brennan, Change 12 EverGrandeCity_01: "There should be no 2D models still
                 * laying on the floor throughout the whole region when 3D is toggled on ... Anything that is 2D should
                 * not be on the floor behind the same 3D object like these bushes"): under a model standing for a
                 * drawn prop (a bush, a crown, a rock) whose plain ground is known (VoxelTree_GroundMetatile), that
                 * ground - the model's ground variant kept the prop's own drawing, its green rim round the 3D bush.
                 * WJPC_MODEL_GROUND_VARIANT=1: the variant, as before. */
                {
                    static int sVariant = -1;
                    const int own = VoxelWorld_GetMetatileId(x, y);
                    const int plain = VoxelTree_GroundMetatile(inst->secondaryTileset, own);
                    if (sVariant < 0)
                        sVariant = getenv("WJPC_MODEL_GROUND_VARIANT") != NULL;
                    if (!sVariant && plain != own && plain >= 0 && builder->atlas->slotOf[plain] != 0
                     && builder->atlas->slotOf[plain] != VOXEL_SLOT_PENDING && builder->atlas->slotOf[plain] != VOXEL_SLOT_ABSENT)
                        ground = plain;
                }
                {
                    const int area = AreaArt(inst, x, y);
                    if (area >= 0 && builder->atlas->slotOf[area] != 0 && builder->atlas->slotOf[area] != VOXEL_SLOT_PENDING
                     && builder->atlas->slotOf[area] != VOXEL_SLOT_ABSENT)
                        ground = area;
                }
                bool drawn = MetatileUV(builder, ground, &u0, &v0, &u1, &v1);

                /* A ground variant the atlas has no slot for (a full atlas)
                 * gives way to the cell's whole drawing: never a hole. */
                if (!drawn && ground >= (int)VOXEL_METATILE_REAL && ground < (int)VOXEL_METATILE_IDS
                 && builder->atlas->slotOf[ground] == VOXEL_SLOT_ABSENT)
                    drawn = MetatileUV(builder, VoxelWorld_GetMetatileId(x, y), &u0, &v0, &u1, &v1);
                if (drawn)
                {
                    /* at the level the cell's relief puts it, as the model
                     * standing on it is: Route 104's sea, a level under its
                     * land, under a rock in it */
                    builder->lift = VoxelRelief_CellLift(inst, x, y);
                    builder->shift = VoxelRelief_CellShift(inst, x, y);
                    VoxelMesh_Top(builder, (float)x, (float)y, 0.0f, 0.0f,
                                  u0, v0, u1, v1, SHADE_TOP);
                    builder->lift = 0.0f;
                    builder->shift = 0.0f;
                }
                /* a signpost in the model's cells stands in front of it
                 * (Lavaridge's gym sign on the gym's corner: the model is
                 * drawn without it); on a bridge it stands on its deck,
                 * lifted and moved south by the deck's height as its
                 * drawing is */
                if (VoxelSign_IsCell(inst, x, y))
                {
                    float deck = 0.0f;

                    if (!VoxelBuildings_DeckAt(inst, x + 0.5f, y + 0.5f, 0, &deck))
                        deck = 0.0f;
                    builder->lift = VoxelRelief_CellLift(inst, x, y) + deck;
                    builder->shift = VoxelRelief_CellShift(inst, x, y) + deck;
                    VoxelSign_EmitStanding(builder, inst, x, y);
                    builder->lift = 0.0f;
                    builder->shift = 0.0f;
                }
                continue;
            }
        }
        if (VoxelSign_EmitCell(builder, inst, x, y))
            continue;
        /* A lamp's lantern stands on its post; under it, the ground. */
        {
            int ground;
            float u0, v0, u1, v1;

            if (VoxelSign_HeadGround(inst, x, y, &ground))
            {
                if (MetatileUV(builder, ground, &u0, &v0, &u1, &v1))
                    VoxelMesh_Top(builder, (float)x, (float)y, 0.0f, 0.0f,
                                  u0, v0, u1, v1, SHADE_TOP);
                continue;
            }
        }
        {
            /* (a Safari feeder's cells: the ground round it - EmitFeeder) */
            int fg = FeederGround(inst, x, y, -1);
            float u0, v0, u1, v1;

            if (fg >= 0 && MetatileUV(builder, fg, &u0, &v0, &u1, &v1))
            {
                VoxelMesh_Top(builder, (float)x, (float)y, 0.0f, 0.0f, u0, v0, u1, v1, SHADE_TOP);
                continue;
            }
        }
        {
            /* (the islands' shore sea laid as the open sea: BirthTreeGround) */
            int m = VoxelWorld_GetMetatileId(x, y), open = BirthTreeGround(inst, x, y, m);
            float u0, v0, u1, v1;

            if (open != m && open == 0x170 && MetatileUV(builder, open, &u0, &v0, &u1, &v1))
            {
                VoxelMesh_Top(builder, (float)x, (float)y, 0.0f, 0.0f, u0, v0, u1, v1, SHADE_TOP);
                continue;
            }
        }
        EmitTile(builder, x, y, shape);
    }
}

void VoxelMesh_EmitInstance(VoxelBuilder *builder, const VoxelMapInstance *inst,
                            int x0, int y0, int x1, int y1)
{
    if (inst == NULL || builder->atlas == NULL)
        return;
    if (x0 < inst->originX) x0 = inst->originX;
    if (y0 < inst->originY) y0 = inst->originY;
    if (x1 > inst->originX + inst->width) x1 = inst->originX + inst->width;
    if (y1 > inst->originY + inst->height) y1 = inst->originY + inst->height;
    if (x1 <= x0 || y1 <= y0)
        return;

    /*
     * The ground, with the relief it is lifted on and the small things that
     * stand on it cell by cell (signs, furniture). The staging buffer is
     * finite, and this goes first so that it is never what gets refused:
     * losing the floor leaves a hole straight through the world to the clear
     * colour. Trees and modelled buildings follow in passes of their own.
     */
    for (int y = y0; y < y1; ++y)
        VoxelMesh_EmitGroundRow(builder, inst, x0, x1, y);
}

/*
 * The world past the last map.
 *
 * The window reaches beyond every instance on purpose, and until now those
 * tiles were VOID and drew nothing, so a town ended on a plate over the clear
 * colour and the horizon was a black wedge. The 2D game tiles the layout's 2x2
 * border block outwards for ever; this stands the same block up.
 *
 * Two courses, because that is what the block's own drawing measures: it is a
 * 2x2 pattern tiled, so a column through it reads one row, the other, the
 * first again - two distinct drawings, by the same rule every other column
 * here is heighted with. Laid flat instead, a border of trees reads as a leaf
 * carpet.
 *
 * Instance 0 only: the border belongs to the map the player is standing on,
 * and running it for every connection would stack four copies of it on the
 * same tiles.
 *
 * A map can say how tall its belt stands (VoxelRelief_Belt): a cave carved
 * out of the rock, its edges standing that high all round. Then the block is
 * laid as the drawing lays everything else, each of its cells at (u, h,
 * v + h): stood the map's courses and as many rows south of where the 2D game
 * tiles it, it meets the rock at the map's edges without a step or a gap -
 * stood where it is tiled, it left a trench along the north edge as wide as
 * it is tall, and doubled the rock along the south one.
 */
#define VOXEL_BORDER_COURSES 2

static bool BorderAt(int x, int y)
{
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
    if (inst == NULL)
        return true;
    /* Outdoor classifiers never produce VOID inside an instance. Do not read
     * metatiles, attributes and neighbours just to discover there is no belt. */
    if (!inst->indoor)
        return false;
    return VoxelMesh_Classify(x, y) == VOXEL_SHAPE_VOID;
}

/*
 * A belt of water (Slateport's sea, Lilycove's, every route's out at sea)
 * is no wall: stood two courses up like a wood it was a step of sea standing
 * over the map's own, a raised rim round the whole of the harbour. Water lies
 * flush with the ground (ShapeHeight), and the belt's lies flush with the
 * map's: at the level of the map's edge cell nearest it when that is water
 * (a sea lowered under the land, Rustboro's, goes on at its own level), at
 * the map's ground otherwise. Over instance 0's base, as the belt is built.
 */
/* How far along a map's edge a belt of water looks for the map's sea. */
#define VOXEL_BORDER_SEA_SEARCH 12

static bool BorderWaterLevelUncached(int x, int y, float *level, float *shift);
static bool BorderWaterLevel(int x, int y, float *level, float *shift)
{
    /* (kept per cell, as BeltField) */
    enum { N = 32768 };
    typedef struct { int x, y; unsigned gen; bool ok; float l, s; } WaterMemo;
    VOXEL_TLS_TABLE(WaterMemo, sMemo, N);
    unsigned gen = VoxelWorld_CellGen(), k = ((unsigned)x * 73856093u) ^ ((unsigned)y * 19349663u);

    if (sMemo == NULL)
        return BorderWaterLevelUncached(x, y, level, shift);

    k = (k ^ (k >> 15)) & (N - 1);
    if (gen == 0 || sMemo[k].gen != gen || sMemo[k].x != x || sMemo[k].y != y)
    {
        sMemo[k].l = sMemo[k].s = 0.0f;
        sMemo[k].ok = BorderWaterLevelUncached(x, y, &sMemo[k].l, &sMemo[k].s);
        sMemo[k].x = x;
        sMemo[k].y = y;
        sMemo[k].gen = gen;
    }
    if (sMemo[k].ok)
    {
        *level = sMemo[k].l;
        if (shift != NULL)
            *shift = sMemo[k].s;
    }
    return sMemo[k].ok;
}
static bool BorderWaterLevelUncached(int x, int y, float *level, float *shift)
{
    /* Project QA Change 13: a cell carried out from the map's edge (BeltExtruded - Route 119's river on west past the
     * edge) is the map's own cell, drawn as the map draws its water (its relief and drawing), not the belt's sea
     * (Change 14: kept with the cell - asked again each time it was the belt's build's largest part) */
    if (BeltExtruded(x, y))
        return false;
    /* POL-30: over the base of the map the cell stands with (BeltBase), at that map's sea's level - it was
     * always the current map's, so the belt beside the next map moved at the crossing. */
    const VoxelMapInstance *ring = VoxelWorld_BeltRing(x, y);
    int ex, ey;

    VoxelEdgeFill fill;

    if (ring == NULL || ring->indoor || VoxelRelief_Belt(ring) != 0
     || !VoxelWorld_BorderIsWater(x, y))
        return false;
    /* POL-51 (Brennan 2026-11-19: Mt Pyre's coast "a dark-grey/black vertical wall strip dropping into the sea"):
     * a sea fill given its own height (tools/voxel3ds/add_relief_edge.py --top) lies there, before the flat sea of
     * the map's own water - Mt Pyre outside has none, so the sea stood at its base, over the island's low south
     * edge, a wall up to it. WJPC_FILL_TOP_LATE=1: as before. */
    if (getenv("WJPC_FILL_TOP_LATE") == NULL && VoxelRelief_EdgeFillAt(ring, x, y, &fill) && fill.hasTop && fill.water)
    {
        *level = (float)fill.top / 16.0f;
        /* (drawn at its own rows, not as far south as it is low: 16 levels down it stood 16 rows south of the
         * built belt's north end, and the sky showed past it. Flat water: no edge to line up. WJPC_FILL_SEA_SHIFT=1:
         * shifted.) */
        *shift = getenv("WJPC_FILL_SEA_FLAT_ROWS") == NULL ? *level : 0.0f;   /* (with BELT_RADIUS 64 the far end is out of view again; at its rows it left the sky between it and a map's low south edge: the summit) */
        return true;
    }
    /* DLX-26 (owner's choice 2026-11-13, replaces the skirt walls): the whole belt of sea lies flat, at one
     * level - the level most of the map's own sea lies at - so no steps (and no lines) between belt cells. */
    if (getenv("WJPC_BELT_SEA_STEPS") == NULL)
    {
        /* (POL-30: one entry per map the belt stands with, not one in all) */
        static VOXEL_TLS int sKeys[8] = {-1, -1, -1, -1, -1, -1, -1, -1};
        static VOXEL_TLS float sLevels[8], sShifts[8];
        static VOXEL_TLS unsigned sNext;
        int key = (ring->mapGroup << 8 | ring->mapNum) ^ (ring->lift << 16);
        unsigned slot;
        for (slot = 0; slot < 8 && sKeys[slot] != key; ++slot)
            ;
        if (slot == 8)
        {
            float sFlatLevel, sFlatShift;
            slot = sNext++ % 8;
            float lv[16], sh[16];
            int cnt[16], kinds = 0, best = -1;
            for (int cy = ring->originY; cy < ring->originY + ring->height; ++cy)
                for (int cx = ring->originX; cx < ring->originX + ring->width; ++cx)
                {
                    float l, h;
                    int k;
                    if (VoxelMesh_Classify(cx, cy) != VOXEL_SHAPE_WATER)
                        continue;
                    l = VoxelRelief_CellLift(ring, cx, cy);
                    h = VoxelRelief_CellShift(ring, cx, cy);
                    for (k = 0; k < kinds && (lv[k] != l || sh[k] != h); ++k)
                        ;
                    if (k == kinds && kinds < 16)
                        lv[k] = l, sh[k] = h, cnt[k] = 0, kinds++;
                    if (k < kinds)
                        cnt[k]++;
                }
            sFlatLevel = 0.0f;
            sFlatShift = 0.0f;
            for (int k = 0; k < kinds; ++k)
                if (best < 0 || cnt[k] > cnt[best])
                    best = k;
            if (best >= 0)
                sFlatLevel = lv[best], sFlatShift = sh[best];
            sKeys[slot] = key;
            sLevels[slot] = sFlatLevel;
            sShifts[slot] = sFlatShift;
        }
        *level = sLevels[slot];
        *shift = sShifts[slot];
        return true;
    }
    ex = x < ring->originX ? ring->originX
       : x >= ring->originX + ring->width ? ring->originX + ring->width - 1 : x;
    ey = y < ring->originY ? ring->originY
       : y >= ring->originY + ring->height ? ring->originY + ring->height - 1 : y;
    /* (a fill the map's fixes give a height: there, laid on from the map's
     * edge as it is drawn - shifted by its own height instead, a fill set
     * lower than the edge stood rows away from it, a trench between) */
    if (VoxelRelief_EdgeFillAt(ring, x, y, &fill) && fill.hasTop)
    {
        *level = (float)fill.top / 16.0f;
        *shift = VoxelRelief_CellShift(ring, ex, ey);
        return true;
    }
    *level = 0.0f;
    *shift = 0.0f;
    /* Where the map's edge is land, the nearest of its sea along the edge:
     * a sea filled past an edge (VoxelWorld_BorderMetatile) lies level with
     * the map's, not raised to the belt's base beside a stretch of shore. */
    if (VoxelMesh_Classify(ex, ey) != VOXEL_SHAPE_WATER)
    {
        bool alongY = x < ring->originX || x >= ring->originX + ring->width;

        for (int k = 1; k <= VOXEL_BORDER_SEA_SEARCH; ++k)
        {
            int ax = alongY ? ex : ex - k, ay = alongY ? ey - k : ey;
            int bx = alongY ? ex : ex + k, by = alongY ? ey + k : ey;

            if (VoxelWorld_GetInstanceAt(ax, ay) == ring && VoxelMesh_Classify(ax, ay) == VOXEL_SHAPE_WATER)
            {
                ex = ax, ey = ay;
                break;
            }
            if (VoxelWorld_GetInstanceAt(bx, by) == ring && VoxelMesh_Classify(bx, by) == VOXEL_SHAPE_WATER)
            {
                ex = bx, ey = by;
                break;
            }
        }
    }
    if (VoxelMesh_Classify(ex, ey) == VOXEL_SHAPE_WATER)
    {
        *level = VoxelRelief_CellLift(ring, ex, ey);
        *shift = VoxelRelief_CellShift(ring, ex, ey);
    }
    return true;
}

/*
 * A belt of land stood at the base of the map the player is on, and a map
 * whose edge is lifted over its base ended in a cliff down to it: Route
 * 120's east edge, three levels up, over a wood three levels down. It stands
 * at the level of the map's edge cell nearest it instead (the corner's past
 * a corner), as a belt of water does (BorderWaterLevel); settings.txt's
 * voxel_border_edge=0 puts it back at the base, to compare.
 */
static bool sBorderFollowsEdge = true;

void VoxelMesh_SetBorderFollowsEdge(bool on)
{
    sBorderFollowsEdge = on;
}

static bool BeltIsTree(int x, int y);
static bool BeltTreeOwn(int x, int y);
static bool BorderWaterLevel(int x, int y, float *level, float *shift);
static bool ShoreTree(int x, int y, int *wx, int *wy);
static bool SeaWood(int x, int y, int *wx, int *wy);
enum { BELT_TIER_DEPTH = 2 };
static bool TerracesOn(void);
static bool FieldOn(void);
static void BeltField(int vx, int vy, float *height, float *south);

/*
 * POL-13 / POL-40 (Brennan 2026-11-16: "the rock still shows pillars ... just make a mountain round itself out
 * instead of pillars"; "all mountains we have added in are not 3D but more so 2D blocks ... the mirrored mountains
 * meshing well with one another"): a land cell of the belt took its nearest edge cell's height, so every column of
 * the map's edge went on outward at its own height - a cliff column of the edge a long ridge, the next column's
 * another: the pillars. Now the belt's land is one mountain: its height out at distance d is the map's edge
 * averaged along the edge over a reach that widens the further out it is (+-(1 + 2d) cells, the nearer the
 * heavier, water left out) - neighbouring columns grow together - and it rounds off going out: held for
 * BELT_HOLD cells, then down a quarter cosine to the ground over BELT_FALL. With the belt's sloped tops
 * (BeltCorner) that is one rounded slope, no walls. Trees keep their own rule (POL-41). WJPC_BELT_COLUMNS=1: as
 * before (each edge column straight out).
 */
enum { BELT_HOLD = 1, BELT_FALL = 7 };

/* Is a map whose belt is laid as its drawing (Lavaridge) within `reach` cells? There the belt's land keeps its edge
 * columns' heights: the drawn belt stands its rows that far south of where it is tiled, and a rounded slope beside
 * it opened a gap of sky between the two (Lavaridge's north-east, seen 2026-11-17). */
static bool NearDrawnBelt(int x, int y, int reach)
{
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int dx, dy;

        if (m == NULL || m->layout == NULL || m->indoor || VoxelRelief_Belt(m) == 0)
            continue;
        dx = x < m->originX ? m->originX - x : x >= m->originX + m->width ? x - (m->originX + m->width - 1) : 0;
        dy = y < m->originY ? m->originY - y : y >= m->originY + m->height ? y - (m->originY + m->height - 1) : 0;
        if (dx <= reach && dy <= reach)
            return true;
    }
    return false;
}

/* POL-46: the belt's terraces (so far round a drawn belt - Lavaridge's - and what of another map's belt meets it):
 * blocks and walls all round, no slopes. WJPC_BELT_SMOOTH=1: none. */
static bool TerraceBand(int x, int y)
{
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_BELT_SMOOTH") != NULL;
    return !sOff && (TerracesOn() || NearDrawnBelt(x, y, 24));
}

/* POL-13/40: a belt land cell `d` out from its map, its mountain `h` (shift `sh`) high: held BELT_HOLD cells, then
 * rounded down to the ground, and down to the water's level near water (BeltMountain, and the edge fills) */
static void BeltRoundOff(int x, int y, int d, float h, float sh, float *level, float *shift)
{
    float f;

    if (d <= BELT_HOLD)
        f = 1.0f;
    else if (d >= BELT_HOLD + BELT_FALL)
        f = 0.0f;
    else
        f = cosf((float)(d - BELT_HOLD) / (float)BELT_FALL * 1.5707963f);
    /* down to the ground the belt stands on (its courses under the map's zero), not under it */
    {
        const float floorLevel = -(float)VOXEL_BORDER_COURSES;
        float top = h > floorLevel ? h : floorLevel;

        *level = floorLevel + (top - floorLevel) * f;
        /* and down to the water's edge (Route 118's sea east of the mountain: the slope stood its full height
         * over the sea, a stair of tall dark walls along the shore): within BELT_SHORE cells of water - the map's
         * or the belt's - it comes down to the map's zero, the water's level, the nearer the lower */
        {
            enum { BELT_SHORE = 4 };
            int wd = BELT_SHORE + 1;
            float wl, ws;

            for (int r = 1; r <= BELT_SHORE && wd > BELT_SHORE; ++r)
                for (int j = -r; j <= r && wd > BELT_SHORE; ++j)
                    for (int i = -r; i <= r; ++i)
                    {
                        int qx = x + i, qy = y + j;

                        if (abs(i) != r && abs(j) != r)
                            continue;
                        if (VoxelWorld_GetInstanceAt(qx, qy) != NULL
                            ? VoxelMesh_Classify(qx, qy) == VOXEL_SHAPE_WATER
                            : BorderWaterLevel(qx, qy, &wl, &ws))
                        {
                            wd = r;
                            break;
                        }
                    }
            if (wd <= BELT_SHORE && *level > 0.0f)
            {
                float g = (float)(wd - 1) / (float)(BELT_SHORE - 1);

                g = sinf(g * 1.5707963f);
                *level *= g;
                top = top > 0.01f ? top : 0.01f;
            }
        }
        *shift = sh * (*level - floorLevel) / (top - floorLevel > 0.01f ? top - floorLevel : 1.0f);
    }
}

static void BeltMountain(const VoxelMapInstance *ring, int x, int y, int ex, int ey, float *level, float *shift)
{
    static int sOff = -1;
    bool alongY = x < ring->originX || x >= ring->originX + ring->width;
    bool alongX = y < ring->originY || y >= ring->originY + ring->height;
    int dx = x > ex ? x - ex : ex - x, dy = y > ey ? y - ey : ey - y;
    int d = dx > dy ? dx : dy, reach;
    float sumW = 0.0f, sumH = 0.0f, sumS = 0.0f, h, sh, f;

    if (sOff < 0)
        sOff = getenv("WJPC_BELT_COLUMNS") != NULL;
    if (sOff || BeltIsTree(x, y) || NearDrawnBelt(x, y, 8))
        return;
    reach = 1 + 2 * d;
    for (int k = -reach; k <= reach; ++k)
    {
        /* past a corner (both off the map) the reach runs along both edges' lines: the corner cell's own row */
        int cx = alongY && !alongX ? ex : ex + k, cy = alongY && !alongX ? ey + k : ey;
        float w = (float)(reach + 1 - abs(k));

        if (alongX && alongY && k != 0)
        {
            /* a corner: average the corner cell's two edges */
            cx = ex + ((k & 1) ? k / 2 : 0);
            cy = ey + ((k & 1) ? 0 : k / 2);
        }
        if (cx < ring->originX || cy < ring->originY || cx >= ring->originX + ring->width
         || cy >= ring->originY + ring->height || VoxelMesh_Classify(cx, cy) == VOXEL_SHAPE_WATER)
            continue;
        sumW += w;
        sumH += w * VoxelRelief_CellLift(ring, cx, cy);
        sumS += w * VoxelRelief_CellShift(ring, cx, cy);
    }
    if (sumW <= 0.0f)
        return;
    h = sumH / sumW;
    sh = sumS / sumW;
    BeltRoundOff(x, y, d, h, sh, level, shift);
}

/*
 * POL-46, Brennan 2026-11-17 22:07 ("generalize these exact rules into our global overworld terrain mesher so they
 * automatically apply across the entire Hoenn region"; "always generate horizontal stepped cliff ledges (fixed
 * tile-height vertical rock walls ... + flat horizontal top caps), never stretched vertical walls or organ-pipe
 * slivers"; "Continuous Mountain Massifs: When a mountain border ... or map connection meets another elevated map,
 * weld edge vertices and continue stepping tiers"). A cell of the belt's land (not trees, not water) stands as
 * the highest of every loaded map's terraces at it: each map's nearest edge cell, from its highest point (whole
 * levels, rounded up), down a level every BELT_TIER_DEPTH cells out; a drawn belt's (Lavaridge's) rings of ledges
 * climbing from its top the same way; never under the ground. Drawn as far south as it is high, as every point of
 * the drawing is, so neighbouring tops meet; walls all round (BeltCloseSeams), blocks not slopes (TerraceBand).
 * Beside a map the belt meets its edge's height (no gully, no wall over a gap); between two maps the higher's
 * terraces win, so their two mountains join. WJPC_BELT_OLD_LEVELS=1: the levels as before (edge-following,
 * rounded off).
 */
enum { BELT_TERRACE_REACH = 24, BELT_TERRACE_SPAN = 5 };
static bool TerracesOn(void)
{
    static int sOn = -1;
    if (sOn < 0)
        /* not yet by default: Route 118's north came out as tall columns (2026-11-17 22:55, WIP) */
        sOn = getenv("WJPC_BELT_TERRACES_ALL") != NULL && getenv("WJPC_BELT_SMOOTH") == NULL;
    return sOn != 0;
}

static bool BeltTerraces(int x, int y, const VoxelMapInstance *ring, float *level, float *shift)
{
    float best = -1e9f;

    if (!TerracesOn() || BeltIsTree(x, y))
        return false;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int mx, my, gx, gy, d;
        float top;

        if (m == NULL || m->layout == NULL || m->indoor)
            continue;
        mx = x < m->originX ? m->originX : x >= m->originX + m->width ? m->originX + m->width - 1 : x;
        my = y < m->originY ? m->originY : y >= m->originY + m->height ? m->originY + m->height - 1 : y;
        gx = x > mx ? x - mx : mx - x;
        gy = y > my ? y - my : my - y;
        d = gx > gy ? gx : gy;
        if (d < 1 || d > BELT_TERRACE_REACH)
            continue;
        if (VoxelRelief_Belt(m) != 0)
        {
            /* a drawn belt's rings (DrawnTierLift), its first ring its own courses */
            top = VoxelRelief_Base(m) + (float)VoxelRelief_Belt(m) + (float)((d - 1) / BELT_TIER_DEPTH);
        }
        else
        {
            float hi = -1e9f;

            if (VoxelMesh_Classify(mx, my) == VOXEL_SHAPE_WATER)
                continue;
            /* the edge's highest point over BELT_TERRACE_SPAN cells along it either way: a terrace runs on as one
             * ledge, never a column a cell (each its own height, its own way south: the organ pipes) */
            for (int k = -BELT_TERRACE_SPAN; k <= BELT_TERRACE_SPAN; ++k)
            {
                int cx = gy >= gx ? mx + k : mx, cy = gy >= gx ? my : my + k;
                const int16_t *g;
                float h;

                if (cx < m->originX || cy < m->originY || cx >= m->originX + m->width || cy >= m->originY + m->height
                 || VoxelMesh_Classify(cx, cy) == VOXEL_SHAPE_WATER)
                    continue;
                g = VoxelRelief_Cell(m, cx, cy);
                if (g != NULL)
                {
                    int t = g[0];
                    for (int q = 1; q < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++q)
                        t = g[q] > t ? g[q] : t;
                    h = t / 16.0f;
                }
                else
                    h = VoxelRelief_CellLift(m, cx, cy);
                hi = h > hi ? h : hi;
            }
            if (hi < -1e8f)
                continue;
            /* (south of a map the belt is in front of it, under the view: at the edge's height, never climbing) */
            top = VoxelRelief_Base(m) + ceilf(hi - 0.001f) + (float)VOXEL_BORDER_COURSES
                - (float)((d - 1) / BELT_TIER_DEPTH);
        }
        if (top > best)
            best = top;
    }
    if (best < -1e8f)
        return false;
    if (best < VoxelRelief_Base(ring))
        best = VoxelRelief_Base(ring);
    best = floorf(best + 0.001f);
    *level = best - VoxelRelief_Base(ring) - (float)VOXEL_BORDER_COURSES;
    *shift = best - VoxelRelief_Base(ring);
    return true;
}

/*
 * Brennan 2026-11-22 21:54 (the woods north of Fallarbor: "packed wall-to-wall in a tight, uniform grid ... scatter
 * them out naturally with small open patches of ground between them"): in a wood of an edge fill flagged sparse,
 * whether the tree whose top-left cell is (tx, ty) is left out - about half, fixed by place: clearings of
 * 6x3 cells and single trees. The tree emitter skips it (voxel_tree.c) and the floor there is laid in the light (EmitBorder).
 * WJPC_WOOD_DENSE=1: every tree.
 */
static uint32_t WoodHash(int x, int y)
{
    uint32_t h = (uint32_t)x * 0x8DA6B343u ^ (uint32_t)y * 0xD8163841u;
    h ^= h >> 13;
    h *= 0x85EBCA6Bu;
    h ^= h >> 16;
    return h;
}

/* whether the belt cell (x, y) is of a scattered fill (its open ground is the plateau's, not the wood's soil) */
bool VoxelMesh_WoodScatter(int x, int y)
{
    const VoxelMapInstance *ring;
    VoxelEdgeFill fill;

    return VoxelWorld_GetInstanceAt(x, y) == NULL && (ring = VoxelWorld_BeltRing(x, y)) != NULL
        && VoxelRelief_EdgeFillAt(ring, x, y, &fill) && fill.scatter;
}

bool VoxelMesh_WoodGap(int tx, int ty)
{
    static int sDense = -1;
    const VoxelMapInstance *ring;
    VoxelEdgeFill fill;
    uint32_t a, b;

    if (sDense < 0)
        sDense = getenv("WJPC_WOOD_DENSE") != NULL;
    if (sDense || VoxelWorld_GetInstanceAt(tx, ty) != NULL || (ring = VoxelWorld_BeltRing(tx, ty)) == NULL
     || !VoxelRelief_EdgeFillAt(ring, tx, ty, &fill) || !fill.sparse)
        return false;
    a = WoodHash(tx / 6, ty / 3) & 1023u;   /* clearings: a 6x3 patch of the wood */
    b = WoodHash(tx, ty) & 1023u;           /* and single trees */
    if (fill.scatter)                       /* (scattered: about one tree in six, in loose groups) */
    {
        /* none by a step between two fills (Route 114's 88 / 160 px rows): the ground slopes there and its trees
         * stood stretched down it in a line */
        /* (and none within two cells of another map's belt: where two maps' belts meet, a diagonal, the ground
         * steps and its trees stood stretched down it - Route 114's west against Route 115's north) */
        for (int dy = -2; dy <= 3; dy++)
            for (int dx = -2; dx <= 3; dx++)
            {
                VoxelEdgeFill nf;
                const VoxelMapInstance *nr;
                if (VoxelWorld_GetInstanceAt(tx + dx, ty + dy) == NULL
                 && (nr = VoxelWorld_BeltRing(tx + dx, ty + dy)) != NULL && nr != ring)
                    return true;
                if (VoxelWorld_GetInstanceAt(tx + dx, ty + dy) == NULL
                 && (nr = VoxelWorld_BeltRing(tx + dx, ty + dy)) != NULL
                 && (!VoxelRelief_EdgeFillAt(nr, tx + dx, ty + dy, &nf) || !nf.hasTop
                     || VoxelRelief_Base(nr) * 16 + nf.top != VoxelRelief_Base(ring) * 16 + fill.top))
                    return true;
            }
        return a < 600u || b < 700u;
    }
    /* not in the first rows by the map: the edge's own line of trees stays whole */
    if (ty >= ring->originY - 2 && ty < ring->originY + ring->height + 2 && tx >= ring->originX - 2
     && tx < ring->originX + ring->width + 2)
        return false;
    return a < 330u || b < 250u;
}

bool VoxelMesh_BorderLevel(int x, int y, float *level, float *shift)
{
    const VoxelMapInstance *ring = VoxelWorld_BeltRing(x, y); /* POL-30: was instance 0 (see BorderWaterLevel) */
    int ex, ey;

    VoxelEdgeFill fill;

    *level = 0.0f;
    *shift = 0.0f;
    if (ring == NULL || ring->indoor || VoxelRelief_Belt(ring) != 0
     || VoxelWorld_GetInstanceAt(x, y) != NULL)
        return false;
    /* (the forest past Route 115's east edge; not a wood carried out from Route 116's own edge, which stands as that edge does: its
     * trees stood a level down inside their hill, rows of roots on bare ground above them - Change 14) */
    {
        float flat;

        if (!BeltExtruded(x, y) && R115EastFlatPoint(x + 1, y + 1, &flat) && R115EastFlatPoint(x, y, &flat))
        {
            *level = *shift = flat - VoxelRelief_Base(ring);
            return true;
        }
    }
    /* Project QA Change 13: a cell carried out from the map's edge (BeltExtruded) stands where its edge cell's middle
     * does on the edge's line - the trees on it, and whatever else asks, at its own height, not the field's (Route
     * 104's row of tree bottoms west of the map hung down the rock face as dark arches) */
    if (BeltExtruded(x, y))
    {
        VoxelEdgeFill xf;
        int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], s[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
        const int mid = (VOXEL_RELIEF_SIDE - 1) / 2;

        if (VoxelRelief_EdgeFillAt(ring, x, y, &xf) && VoxelRelief_CarriedCell(ring, x, y, &xf, g, s))
        {
            *level = g[mid * VOXEL_RELIEF_SIDE + mid] / 16.0f;
            *shift = s[mid * VOXEL_RELIEF_SIDE + mid] / 16.0f;
            return true;
        }
    }
    ex = x < ring->originX ? ring->originX
       : x >= ring->originX + ring->width ? ring->originX + ring->width - 1 : x;
    ey = y < ring->originY ? ring->originY
       : y >= ring->originY + ring->height ? ring->originY + ring->height - 1 : y;
    /* POL-46 everywhere (Brennan 22:07: "do not hardcode this fix only for Lavaridge"): the belt's land as terraces
     * round every map (BeltTerraces) */
    if (BeltTerraces(x, y, ring, level, shift))
        return true;
    /* POL-46 rule B (Brennan 2026-11-17 22:07: "align the ground elevation beneath the trees with the adjacent cliff
     * terraces so trees sit on continuous grass/dirt plateaus rather than floating or sitting on disconnected black
     * shelves"): a wood of the belt stands on the field (BeltField) - the ledge under its middle, as far south as the
     * field there - so the trees and the terraces beside them are one ground. WJPC_BELT_TREES_OWN=1: as before. */
    if (FieldOn() && BeltIsTree(x, y) && !BeltTreeOwn(x, y))
    {
        float h = 1e9f, sh = 0.0f;
        /* the lowest of its corners (the mean stood a wood beside a map a quarter level over the map's edge, a
         * dark skirt down to it along the wood: Brennan 19:08 "thin black crack/line along the boundary") */
        for (int k = 0; k < 4; ++k)
        {
            float fh, fs;
            BeltField(x + (k & 1), y + (k >> 1), &fh, &fs);
            h = fh < h ? fh : h;
            sh += fs * 0.25f;
        }
        /* on the ledge it lies on (the field's terraces, EmitFieldCell) */
        *level = floorf(h + 1e-4f) - VoxelRelief_Base(ring);
        *shift = sh - VoxelRelief_Base(ring);
        return true;
    }
    /* a fill the map's fixes give a height stands its top there, laid on
     * from the map's edge as it is drawn (BorderWaterLevel) */
    if (VoxelRelief_EdgeFillAt(ring, x, y, &fill) && fill.hasTop && !fill.water)
    {
        *level = (float)fill.top / 16.0f - (float)VOXEL_BORDER_COURSES;
        *shift = VoxelRelief_CellShift(ring, ex, ey);
        /* Brennan 2026-11-23 08:20 (south-west of Fallarbor: trees "falling", cut by straight lines): a flat fill
         * lower than the map's edge beside it (Route 114's east, its edge climbing 2 -> 4 levels over the fill's 2)
         * took the edge's way south, its trees rows off their ground, stretched: there it goes only as far south as it
         * is high, as its ground does (FlatFillPoint). (Not everywhere - as far south as the fill's own height, Route
         * 114's west woods opened slits of sky at their far end, 2026-11-23: the thinned
         * woods - Route 114's west, Fallarbor's and Route 113's north, checked as they are - keep the edge's.)
         * WJPC_FLAT_FILL_EDGE_SHIFT=1: the edge's always, as before. */
        {
            static int sEdgeShift = -1;
            if (sEdgeShift < 0)
                sEdgeShift = getenv("WJPC_FLAT_FILL_EDGE_SHIFT") != NULL;
            if (fill.flat && !fill.sparse && !sEdgeShift && *shift > *level)
                *shift = *level;
        }
        /* POL-40 (Route 118's north: the fill stood the mountain's whole height out to the horizon, its side to
         * the sea a stair of tall dark walls): rounded off as the belt's own mountain is (WJPC_BELT_COLUMNS=1 not) */
        if (getenv("WJPC_BELT_COLUMNS") == NULL && !NearDrawnBelt(x, y, 8))
        {
            int fdx = x > ex ? x - ex : ex - x, fdy = y > ey ? y - ey : ey - y, d = fdx > fdy ? fdx : fdy;

            /* (a flat fill: level for its first FLAT_FILL_ROWS rows, then rounded off - level out to the window's
             * edge, the wood's end stood against the sky at the horizon) */
            enum { FLAT_FILL_ROWS = 24 };
            if (fill.flat)
                d = d > FLAT_FILL_ROWS ? d - FLAT_FILL_ROWS : 0;
            if (d > 0 || !fill.flat)
                BeltRoundOff(x, y, d, *level, *shift, level, shift);
        }
        return true;
    }
    if (!sBorderFollowsEdge)
        return false;
    if (VoxelMesh_Classify(ex, ey) == VOXEL_SHAPE_WATER)
        return false;
    /* Brennan 2026-11-26 20:55 / 21:03 (Route 103's north woods, red box: "the forest behind should be only trees it
     * should not be how it is right now being smoothed out"; "blurred, smeared, and smoothed out instead of rendering
     * as crisp, distinct ... trees like the rest of the forest"): Route 103's north edge is rock from x 37 east (its
     * mountain), and the woods north of it climbed with that edge - rows of trees on a slope, a step where they met
     * the flat woods over the lake. The woods north of Route 103 are one flat forest, as over the lake. Only there:
     * as a rule for every wood behind a rock edge it opened a white strip in Route 121's woods and left a bare rock
     * wall behind Route 116's.
     * WJPC_ROUTE103_WOODS_HILL=1: as before. */
    {
        static int sHill = -1;
        if (sHill < 0)
            sHill = getenv("WJPC_ROUTE103_WOODS_HILL") != NULL;
        if (!sHill && ring->layoutId == 19 /* LAYOUT_ROUTE103 */ && y < ring->originY && BeltIsTree(x, y))
            return false;
    }
    *level = VoxelRelief_CellLift(ring, ex, ey);
    *shift = VoxelRelief_CellShift(ring, ex, ey);
    BeltMountain(ring, x, y, ex, ey, level, shift);
    /*
     * POL-41 follow-up (Brennan 2026-11-16 17:56, west of the Weather Institute: dark bands between rows of the
     * wood): a wood of the belt took exactly its nearest edge cell's level, and where the edge climbs a cliff a
     * row of crowns stood a whole level over the next with the void under it. It takes the mean of its map's edge
     * cells along the edge over +-BELT_TREE_SPAN cells (the nearer the heavier; water left out): the wood rises
     * with the edge a little a row, and its crowns hide the rise.
     */
    /* Brennan 2026-11-20 19:48 ("only the blue sea water renders behind the back row of 3D trees"): a large tree of
     * a wood on its own ground (BeltTreeOwn) that touches the belt's sea stands at the sea's level, all four cells
     * alike - the wood's ground there was a level over the sea, a green step along the shore. WJPC_SHORE_TREES_HIGH=1:
     * as before. */
    {
        int wx, wy;
        if (ShoreTree(x, y, &wx, &wy) && BorderWaterLevel(wx, wy, level, shift))
            return true;
        /* (and the rest of such a wood near the sea, the same level: Brennan 20:00, a shore row lowered alone left
         * the next row's ground standing a level over it - green steps again) */
        if (SeaWood(x, y, &wx, &wy) && BorderWaterLevel(wx, wy, level, shift))
            return true;
    }
    if (BeltIsTree(x, y) && getenv("WJPC_BELT_TREE_STEPS") == NULL)
    {
        enum { BELT_TREE_SPAN = 4 };
        bool alongY = x < ring->originX || x >= ring->originX + ring->width;
        float sumW = 0.0f, sumH = 0.0f, sumS = 0.0f;

        for (int k = -BELT_TREE_SPAN; k <= BELT_TREE_SPAN; ++k)
        {
            int cx = alongY ? ex : ex + k, cy = alongY ? ey + k : ey;
            float w = (float)(BELT_TREE_SPAN + 1 - abs(k));

            if (cx < ring->originX || cy < ring->originY || cx >= ring->originX + ring->width
             || cy >= ring->originY + ring->height || VoxelMesh_Classify(cx, cy) == VOXEL_SHAPE_WATER)
                continue;
            sumW += w;
            sumH += w * VoxelRelief_CellLift(ring, cx, cy);
            sumS += w * VoxelRelief_CellShift(ring, cx, cy);
        }
        if (sumW > 0.0f)
        {
            *level = sumH / sumW;
            *shift = sumS / sumW;
        }
    }
    /*
     * POL-30: between two maps whose edges stand at different heights (Lavaridge's north cliff and Route 112's
     * west slope) the belt took the nearer one's and stood a tall wall where the two halves met. Every loaded
     * map's nearest edge now pulls on the cell, the nearer the stronger (1 / distance cubed): beside a map the
     * belt still meets that map's edge, and between maps it goes from one height to the other in small steps.
     * WJPC_BELT_NO_BLEND=1: the nearest map's alone, to compare.
     */
    {
        static int sBlend = -1;
        float sumW = 0.0f, sumH = 0.0f, sumS = 0.0f;
        const float ownLevel = *level, ownShift = *shift;

        if (sBlend < 0)
            sBlend = getenv("WJPC_BELT_NO_BLEND") == NULL && !VoxelWorld_BeltOld();
        /* POL-41 (Brennan 2026-11-16, Route 119: "The trees in the back ground look to be higher than the
         * others ... All trees should align together to show a full forest"): a wood of the belt stood each
         * column at the blend of every map's edge (Route 118's mountains pulled the wood west of Route 119 up
         * column by column), and the steps between columns read as walls of trees. A tree cell keeps its own
         * map's edge level, unblended: the wood lies as the map's edge beside it does. WJPC_BELT_TREE_BLEND=1:
         * blended as before. */
        static int sTreeBlend = -1;
        if (sTreeBlend < 0)
            sTreeBlend = getenv("WJPC_BELT_TREE_BLEND") != NULL;
        bool blendHere = sBlend && (sTreeBlend || !BeltIsTree(x, y));
        for (unsigned i = 0; blendHere && i < VoxelWorld_InstanceCount(); ++i)
        {
            const VoxelMapInstance *m = VoxelWorld_Instance(i);
            int mx, my, dx, dy, d;
            float w, h = 0.0f, sh = 0.0f;

            if (m == NULL || m->layout == NULL || m->indoor || VoxelRelief_Belt(m) != 0)
                continue;
            mx = x < m->originX ? m->originX : x >= m->originX + m->width ? m->originX + m->width - 1 : x;
            my = y < m->originY ? m->originY : y >= m->originY + m->height ? m->originY + m->height - 1 : y;
            dx = x > mx ? x - mx : mx - x;
            dy = y > my ? y - my : my - y;
            d = dx > dy ? dx : dy;
            if (d < 1)
                d = 1;
            if (m == ring)
            {
                h = ownLevel;  /* POL-13/40: the ring's own mountain (BeltMountain), not its edge cell's height */
                sh = ownShift;
            }
            else if (VoxelMesh_Classify(mx, my) != VOXEL_SHAPE_WATER)
            {
                h = VoxelRelief_CellLift(m, mx, my);
                sh = VoxelRelief_CellShift(m, mx, my);
            }
            w = 1.0f / ((float)d * (float)d * (float)d);
            sumW += w;
            sumH += w * (h + VoxelRelief_Base(m));
            sumS += w * sh;
        }
        if (sumW > 0.0f)
        {
            *level = sumH / sumW - VoxelRelief_Base(ring);
            *shift = sumS / sumW;
        }
    }
    /*
     * POL-46 (Brennan 2026-11-17 19:42: "Never leave open vertical seams between two adjacent elevation levels";
     * "Start by fixing the Lavaridge Town to Route 112/Mt. Chimney northern mountain seam"). Beside a belt laid as
     * its drawing (Lavaridge's, its rows 4 levels up) Route 112's part of the belt lay at the ground, 2 levels
     * under it, then rose to Route 112's mountain: a pit with the sky down its stair-shaped seam. Near a drawn belt
     * the cell now starts at the drawn belt's top where the two meet and goes over to its own height over
     * BELT_DRAWN_EASE cells (eased), so the mountain rises out of the drawn rock with no step.
     * WJPC_BELT_DRAWN_PIT=1: as before.
     */
    bool inDrawnBand = false;
    {
        enum { BELT_DRAWN_EASE = 8 };
        static int sPit = -1;

        if (sPit < 0)
            sPit = getenv("WJPC_BELT_DRAWN_PIT") != NULL;
        static int sTierBand = -1;
        if (sTierBand < 0)
            sTierBand = getenv("WJPC_BELT_SMOOTH") == NULL;
        const bool tiersHere = sTierBand && !BeltIsTree(x, y);
        for (unsigned i = 0; !sPit && i < VoxelWorld_InstanceCount(); ++i)
        {
            const VoxelMapInstance *m = VoxelWorld_Instance(i);
            int dm, dr, gx, gy;
            float drawnTop, ownTop, t;

            if (m == NULL || m == ring || m->layout == NULL || m->indoor || VoxelRelief_Belt(m) == 0)
                continue;
            gx = x < m->originX ? m->originX - x : x >= m->originX + m->width ? x - (m->originX + m->width - 1) : 0;
            gy = y < m->originY ? m->originY - y : y >= m->originY + m->height ? y - (m->originY + m->height - 1) : 0;
            dm = gx > gy ? gx : gy;
            gx = x < ring->originX ? ring->originX - x : x >= ring->originX + ring->width ? x - (ring->originX + ring->width - 1) : 0;
            gy = y < ring->originY ? ring->originY - y : y >= ring->originY + ring->height ? y - (ring->originY + ring->height - 1) : 0;
            dr = gx > gy ? gx : gy;
            /* Terraces (Brennan 21:00: "horizontal stepped plateaus (terraces)—each tier must have a vertical
             * rock wall of fixed tile height (1 to 2 tiles high ...) followed by a flat horizontal top ledge ...
             * before stepping up to the next tier", as Route 112's own behind the Mart): from the drawn belt's top a
             * level every BELT_TIER_DEPTH cells, never over its own height, every row drawn as far south as the
             * drawn belt's (one row of tops, no columns each a different way south: the "organ pipes"). The map
             * edge beside it closes what is left (EdgeOverBelt). */
            if (tiersHere)
            {
                enum { BELT_TIER_REACH = 24 };
                float own;

                if (dm - dr >= BELT_TIER_REACH)
                    continue;
                drawnTop = VoxelRelief_Base(m) + (float)VoxelRelief_Belt(m);
                own = VoxelRelief_Base(ring) + (float)VOXEL_BORDER_COURSES + *level;
                /* the drawn belt's rings of ledges, gone on across the seam (DrawnTierLift); and (Brennan 22:07,
                 * "Align the elevation tiers of the forested east wall with the horizontal cliff terraces ... one
                 * continuous, uniform mountain corner") its own map's edge coming down to them the same way, a level
                 * every 2 cells out from the edge: beside the edge the belt stands at the edge's height (no wall,
                 * no shelf), and the higher of the two wins */
                ownTop = drawnTop + (float)((dm > 1 ? dm - 1 : 0) / 2);
                {
                    /* from the edge cell's highest point (its lattice, not the blend of the edge): the belt beside
                     * it never under it, so no wall of the edge stands open over a gully (22:07 red box) */
                    int ex = x < ring->originX ? ring->originX : x >= ring->originX + ring->width ? ring->originX + ring->width - 1 : x;
                    int ey = y < ring->originY ? ring->originY : y >= ring->originY + ring->height ? ring->originY + ring->height - 1 : y;
                    const int16_t *eg = VoxelRelief_Cell(ring, ex, ey);
                    float edgeTop = own;

                    if (eg != NULL)
                    {
                        int hi = eg[0];
                        for (int g = 1; g < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++g)
                            hi = eg[g] > hi ? eg[g] : hi;
                        if (VoxelRelief_Base(ring) + hi / 16.0f > edgeTop)
                            edgeTop = VoxelRelief_Base(ring) + hi / 16.0f;
                    }
                    float cone = ceilf(edgeTop - 0.001f) - (float)((dr > 1 ? dr - 1 : 0) / 2);
                    if (cone > ownTop)
                        ownTop = cone;
                }
                ownTop = floorf(ownTop + 0.001f);
                *level = ownTop - VoxelRelief_Base(ring) - (float)VOXEL_BORDER_COURSES;
                /* drawn as far south as it is high, as the drawing has every point (the drawn belt and the map's
                 * edge both are): one rule, so every top meets its neighbours' */
                *shift = ownTop - VoxelRelief_Base(ring);
                inDrawnBand = true;
                continue;
            }
            if (dm - dr >= BELT_DRAWN_EASE)
                continue;
            t = dm - dr <= 0 ? 0.0f : (float)(dm - dr) / (float)BELT_DRAWN_EASE;
            t = 0.5f - 0.5f * cosf(t * 3.14159265f);
            drawnTop = VoxelRelief_Base(m) + (float)VoxelRelief_Belt(m);
            ownTop = VoxelRelief_Base(ring) + (float)VOXEL_BORDER_COURSES + *level;
            ownTop = drawnTop + (ownTop - drawnTop) * t;
            /* and drawn as far south as the drawn belt's rows are (its courses, VoxelMesh_EmitBorder), going over
             * to its own: tops at one height a different way south left the stair of sky as before */
            *shift = (float)VoxelRelief_Belt(m) + (*shift - (float)VoxelRelief_Belt(m)) * t;
            *level = ownTop - VoxelRelief_Base(ring) - (float)VOXEL_BORDER_COURSES;
        }
    }
    /* POL-46, Brennan's brief ("Mountains and background hills must step inward concentrically as height
     * increases ... tiered terraces"), asked to see it beside the rounded one ("Show me both"): WJPC_BELT_TIERS=1
     * stands the belt's land in whole levels, so a slope reads as terraces each a level up and further in. */
    {
        static int sTiers = -1;

        if (sTiers < 0)
            sTiers = getenv("WJPC_BELT_TIERS_ALL") != NULL;
        if (sTiers && !BeltIsTree(x, y) && !inDrawnBand)
        {
            float q = floorf(*level + 0.5f);

            /* (and drawn a whole row south a level: a terrace is a block of the belt, its rows whole) */
            *shift = floorf(*shift + (q - *level) + 0.5f);
            *level = q;
        }
    }
    return true;
}

/* POL-30 test aid (WJPC_BELT_TABLE, voxel_gl.c): what stands at a cell of the belt - its metatile, and its top's
 * height over the world's zero in 1/16 tile (water: its surface). FALSE: not a belt cell. */
bool VoxelMesh_BeltCell(int x, int y, int *metatile, int *height16)
{
    float level, shift;

    if (!BorderAt(x, y))
        return false;
    *metatile = VoxelWorld_BorderMetatile(x, y);
    bool follows = true;

    if (!BorderWaterLevel(x, y, &level, &shift))
    {
        follows = VoxelMesh_BorderLevel(x, y, &level, &shift);
        level += (float)VOXEL_BORDER_COURSES;
    }
    if (getenv("WJPC_BELT_TABLE_Z") != NULL && !follows)
        *metatile |= 1 << 28;
    *height16 = (int)floorf((level + BeltBase(x, y)) * 16.0f + 0.5f);
    if (getenv("WJPC_BELT_TABLE_Z") != NULL) /* (and how far south it is drawn, in the metatile's high bits) */
        *metatile |= ((int)floorf((shift + BeltBase(x, y)) * 16.0f + 0.5f) & 0xFFF) << 16;
    return true;
}

/* A belt cell's top over the one north of it, seen from above: a block
 * standing at its level is drawn as far south as it is high, so a step up
 * from the cell north left the rows between the two tops open (the belt
 * beside Route 112's slope, each row a level over the last). As on the map
 * (EmitNorthFace): the north cell's top goes on flat up to this cell's north
 * edge, and there a wall stands straight up to this top, a tile a level.
 * Beside the map (west or east of it) the flat part is capped down the
 * belt's courses: the map's edge cell stands that much lower. */
static void EmitBorderNorth(VoxelBuilder *b, int x, int y, float low, float lowShift,
                            float top, float shift, float u0, float v0, float u1, float v1)
{
    const float c = (float)VOXEL_BORDER_COURSES, za = y + lowShift, zb = y + shift;

    /* POL-30 (Brennan 2026-11-15: blue saw teeth past Fallarbor): two cells at one height can still lie
     * apart north to south (a filled edge beside another map's belt: each as far south as its own map's edge
     * says), and the sky showed between. The flat part is laid then too (it was only laid under a step), at
     * the lower of the two. */
    if (zb <= za)
        return;
    if (low > top)
        low = top;
    for (float band = floorf(low); band < top; band += 1.0f)
    {
        float h0 = fmaxf(low, band), h1 = fminf(top, band + 1.0f);
        float va = v1 + (v0 - v1) * (h0 - band), vb = v1 + (v0 - v1) * (h1 - band);

        if (h1 <= h0)
            continue;
        VoxelBuilder_Quad(b, &(VoxelVertex){(float)x + 1.0f, h0, zb, u0, va, SHADE_NORTH},
                          &(VoxelVertex){(float)x, h0, zb, u1, va, SHADE_NORTH},
                          &(VoxelVertex){(float)x, h1, zb, u1, vb, SHADE_NORTH},
                          &(VoxelVertex){(float)x + 1.0f, h1, zb, u0, vb, SHADE_NORTH});
    }
    for (float row = floorf(za); row < zb; row += 1.0f)
    {
        float p0 = fmaxf(za, row), p1 = fminf(zb, row + 1.0f);

        if (p1 <= p0)
            continue;
        VoxelBuilder_Quad(b, &(VoxelVertex){(float)x, low, p0, u0, v0 + (v1 - v0) * (p0 - row), SHADE_TOP},
                          &(VoxelVertex){(float)x + 1.0f, low, p0, u1, v0 + (v1 - v0) * (p0 - row), SHADE_TOP},
                          &(VoxelVertex){(float)x + 1.0f, low, p1, u1, v0 + (v1 - v0) * (p1 - row), SHADE_TOP},
                          &(VoxelVertex){(float)x, low, p1, u0, v0 + (v1 - v0) * (p1 - row), SHADE_TOP});
    }
    for (int side = 0; side < 2; ++side)
    {
        float cx = (float)(x + side);

        if (VoxelWorld_GetInstanceAt(x + (side ? 1 : -1), y) == NULL)
            continue;
        if (side)
            VoxelBuilder_Quad(b, &(VoxelVertex){cx, low - c, za, u0, v1, SHADE_TOP},
                              &(VoxelVertex){cx, low - c, zb, u1, v1, SHADE_TOP},
                              &(VoxelVertex){cx, low, zb, u1, v0, SHADE_TOP},
                              &(VoxelVertex){cx, low, za, u0, v0, SHADE_TOP});
        else
            VoxelBuilder_Quad(b, &(VoxelVertex){cx, low - c, zb, u1, v1, SHADE_TOP},
                              &(VoxelVertex){cx, low - c, za, u0, v1, SHADE_TOP},
                              &(VoxelVertex){cx, low, za, u0, v0, SHADE_TOP},
                              &(VoxelVertex){cx, low, zb, u1, v0, SHADE_TOP});
    }
}

/* The faces of a belt cell over a lower one beside it, west, east or south:
 * its own drawing from their level up to its own (a step along the belt
 * where the map's edge steps, or down to a belt of water); north, the wall
 * up from the top there (EmitBorderNorth). */
/* A belt cell drawn as a tree (VoxelTree_EmitBorder): it stands on the level itself, with no ground laid and
 * not the belt's courses higher as every other belt cell's top is. */
/* POL-46 (Brennan 2026-11-18 19:08: "dark flat 2D tree sprites are still visible on the ground plane beneath and
 * between the 3D voxel trees ... Replace 2D tree ground tiles with plain grass"): the ground laid under a wood's
 * edge is the tree's own ground (VoxelTree_GroundMetatile: the grass it stands on), not its drawing laid flat.
 * WJPC_BELT_TREE_ART_GROUND=1: the drawing, as before. */
/* Brennan 2026-11-20 19:48 / 20:00 ("ZERO green ground/grass visible behind or sticking out around the back row of
 * standing trees ... Extend the blue sea water ground plane directly underneath that entire back row"): a large
 * tree of a wood on its own ground (BeltTreeOwn) whose ring of cells round its 2x2 touches the belt's sea is a shore
 * tree: it stands at the sea's level (VoxelMesh_BorderLevel) on the sea itself (BeltTreeGround). (wx, wy): that sea
 * cell. WJPC_SHORE_TREES_HIGH=1: as before. */
/* Project QA Change 14 (Brennan, the wood on Route 103's cliff top: "sea block up here shouldnt be here"): a tree of a
 * fill with a height of its own (VoxelMesh_BorderLevel) stands up there on its own ground, not on the sea below it.
 * WJPC_FILL_TREE_ON_SEA=1: as before. */
static bool TreeOnFillTop(int x, int y)
{
    static int sOff = -1;
    const VoxelMapInstance *ring = VoxelWorld_BeltRing(x, y);
    VoxelEdgeFill fill;

    if (sOff < 0)
        sOff = getenv("WJPC_FILL_TREE_ON_SEA") != NULL;
    return !sOff && VoxelRelief_EdgeFillAt(ring, x, y, &fill) && fill.hasTop && !fill.water && fill.top > 32;
}

static bool ShoreTree(int x, int y, int *wx, int *wy)
{
    static const int kRing[12][2] = { {-1,-1},{0,-1},{1,-1},{2,-1},{-1,0},{2,0},{-1,1},{2,1},{-1,2},{0,2},{1,2},{2,2} };
    const VoxelMapInstance *art;
    int part, ox, oy;
    float wl, ws;

    if (getenv("WJPC_SHORE_TREES_HIGH") != NULL || !BeltIsTree(x, y) || !BeltTreeOwn(x, y) || TreeOnFillTop(x, y))
        return false;
    art = VoxelWorld_BorderArtMap(x, y);
    part = art != NULL ? VoxelTree_Part(art->secondaryTileset, VoxelWorld_BorderMetatile(x, y)) : -1;
    if (part < 0 || part > 3)
        return false;
    ox = x - (part & 1);
    oy = y - (part >> 1);
    for (int k = 0; k < 12; ++k)
        if (VoxelWorld_GetInstanceAt(ox + kRing[k][0], oy + kRing[k][1]) == NULL
         && BorderWaterLevel(ox + kRing[k][0], oy + kRing[k][1], &wl, &ws))
        {
            *wx = ox + kRing[k][0];
            *wy = oy + kRing[k][1];
            return true;
        }
    return false;
}

/* A large tree of a wood on its own ground with the belt's sea within SEA_WOOD_REACH cells of its 2x2: (wx, wy) the
 * nearest sea cell found. WJPC_SHORE_TREES_HIGH=1: none. */
enum { SEA_WOOD_REACH = 10 };
static bool SeaWoodUncached(int x, int y, int *wx, int *wy);
/* (kept per cell, as BeltField: every square of a wood asks several times, and each answer looks at up to 484 cells) */
static bool SeaWood(int x, int y, int *wx, int *wy)
{
    enum { N = 8192 };
    typedef struct { int x, y, wx, wy; unsigned gen; bool ok; } WoodMemo;
    VOXEL_TLS_TABLE(WoodMemo, sMemo, N);
    unsigned gen = VoxelWorld_CellGen(), k = ((unsigned)x * 73856093u) ^ ((unsigned)y * 19349663u);

    if (sMemo == NULL || gen == 0)
        return SeaWoodUncached(x, y, wx, wy);
    k = (k ^ (k >> 15)) & (N - 1);
    if (sMemo[k].gen != gen || sMemo[k].x != x || sMemo[k].y != y)
    {
        sMemo[k].ok = SeaWoodUncached(x, y, &sMemo[k].wx, &sMemo[k].wy);
        sMemo[k].x = x;
        sMemo[k].y = y;
        sMemo[k].gen = gen;
    }
    if (sMemo[k].ok)
    {
        *wx = sMemo[k].wx;
        *wy = sMemo[k].wy;
    }
    return sMemo[k].ok;
}
static bool SeaWoodUncached(int x, int y, int *wx, int *wy)
{
    const VoxelMapInstance *art;
    int part, ox, oy;
    float wl, ws;

    if (getenv("WJPC_SHORE_TREES_HIGH") != NULL || !BeltIsTree(x, y) || !BeltTreeOwn(x, y) || TreeOnFillTop(x, y))
        return false;
    art = VoxelWorld_BorderArtMap(x, y);
    part = art != NULL ? VoxelTree_Part(art->secondaryTileset, VoxelWorld_BorderMetatile(x, y)) : -1;
    if (part < 0 || part > 3)
        return false;
    ox = x - (part & 1);
    oy = y - (part >> 1);
    for (int r = 1; r <= SEA_WOOD_REACH; ++r)
        for (int dy = -r; dy <= r + 1; ++dy)
            for (int dx = -r; dx <= r + 1; ++dx)
            {
                int cx = ox + dx, cy = oy + dy;
                if (dx > -r && dx < r + 1 && dy > -r && dy < r + 1)
                    continue;   /* the ring at distance r only */
                if (VoxelWorld_GetInstanceAt(cx, cy) == NULL && BorderWaterLevel(cx, cy, &wl, &ws))
                {
                    *wx = cx;
                    *wy = cy;
                    return true;
                }
            }
    return false;
}

/* The plain ground a tree's cell stands on, whatever its drawing (`mt` itself where it is no tree or its ground is not
 * known). Used under the belt's trees (BeltTreeGround) and, Project QA Change 14, wherever a face borrows the drawing of
 * the cell beside it (TreeBareUV). */
static int TreePlainGround(const void *secondaryTileset, int mt)
{
    int g = VoxelTree_GroundMetatile(secondaryTileset, mt);
    /* the General's small trees (016-017, 0C6-0C7) name no ground of their own: its plain grass, 001 */
    if (g == mt && (mt == 0x016 || mt == 0x017 || mt == 0x0C6 || mt == 0x0C7))
        g = 0x001;
    /* nor does the long grass (015, Fortree's 208 at its foot: red strips of it lay by Route 120's rocks) */
    if (g == mt && VoxelTree_Part(secondaryTileset, mt) == VOXEL_TREE_GRASS)
        g = 0x001;
    /* nor do its large trees (1D4-1FD: Route 121's woods) - the step faces and the ground at a wood's edge took the
     * tree's own drawing: the flat dark tree squares over the sea (Brennan 2026-11-20 17:59). WJPC_BELT_TREE_ART_GROUND
     * =1 above: as before. */
    if (g == mt && mt >= 0x1D4 && mt <= 0x1FD && VoxelTree_Part(secondaryTileset, mt) >= 0)
        g = 0x001;
    /* Project QA Change 13 (Brennan, Change 12 red boxes on Route 106's south, "2D trees still on floor", "2D trees
     * still showing here"): Dewford's own small trees (0x23A on the sand, 0x243 inside its wood) name no ground either -
     * past Route 106's south edge the wood's floor was their whole green drawing, flat under the 3D trees. Their
     * sand (0x124, as under Dewford's crown top 0x239). WJPC_DEWFORD_BELT_TREE_ART=1: as before. */
    if (g == mt && secondaryTileset == (const void *)&gTileset_Dewford && (mt == 0x23A || mt == 0x243)
     && getenv("WJPC_DEWFORD_BELT_TREE_ART") == NULL)
        g = 0x124;
    /* (the same for Fallarbor's own large trees past Routes 113's and 114's and Fallarbor's edges - "2D trees need
     * gone", "2D Trees", "2D trees on ground need to be gone": the floor between the 3D crowns was the trees' own
     * drawing, flat crowns. Their wood's plain ground, VoxelTree_OwnWoodGround: the ash 0x218, the brown soil 0x279.
     * WJPC_OWN_BELT_TREE_ART=1: as before) */
    if (g == mt && getenv("WJPC_OWN_BELT_TREE_ART") == NULL)
    {
        int own = VoxelTree_OwnWoodGround(secondaryTileset, mt, false);
        if (own >= 0)
            g = own;
        /* (Change 14: and Mossdeep's own trees - the round ones on grass and in the shallows, the big one, the beach's: a corner of a
         * trunk's picture lay on the rock below one) */
        if (g == mt && secondaryTileset == (const void *)&gTileset_Mossdeep)
            g = (mt >= 0x312 && mt <= 0x314) || mt == 0x322 || mt == 0x323 || mt == 0x326 || mt == 0x327 || mt == 0x355 || mt == 0x356 ? 0x001
              : mt == 0x2F8 || mt == 0x2F9 || mt == 0x324 || mt == 0x325 ? 0x19E : mt == 0x310 || mt == 0x311 ? 0x124 : mt;
    }
    return g >= 0 ? g : mt;
}

/* Project QA Change 14 (Brennan, Routes 117 and 120, "2D tree still there", "revert back and remove the 2D trees"): the
 * drawing of cell (x, y) for a face that carries its ground on - under a rim, down a step. Beside a tree it was the
 * tree's own picture, a flat strip of crowns and trunks on the ground; it is the tree's bare ground.
 * WJPC_BORROWED_TREES=1: as before. */
static bool TreeBareUV(VoxelBuilder *b, int x, int y, float *u0, float *v0, float *u1, float *v1)
{
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_BORROWED_TREES") != NULL;
    if (!sOff && inst != NULL && !inst->indoor)
    {
        const int mt = VoxelWorld_GetMetatileId(x, y);

        if (VoxelTree_Part(inst->secondaryTileset, mt) >= 0)
        {
            const int bare = TreePlainGround(inst->secondaryTileset, mt);

            if (bare != mt && MetatileUV(b, bare, u0, v0, u1, v1))
                return true;
        }
    }
    return VoxelMesh_TileUV(b, x, y, u0, v0, u1, v1);
}

static int BeltTreeGround(int x, int y)
{
    const VoxelMapInstance *art = VoxelWorld_BorderArtMap(x, y);
    int mt = VoxelWorld_BorderMetatile(x, y);

    if (art == NULL || getenv("WJPC_BELT_TREE_ART_GROUND") != NULL)
        return mt;
    {
        int wx, wy;
        /* (not in the forest past Route 115's east edge: its floor is the forest's ground beside the sea under the
         * mountain too - Change 3) */
        /* Project QA Change 13 (Brennan 2026-12-14 22:05, Route 103's coast west of Slateport, now with its banks:
         * "fill in the blue triangles with ground"): a shore tree's cell with the sea south, west or east of it -
         * the wood's front and sides, seen - lies on the ground, the sea's bank (VoxelMesh_ShoreArt) its edge; the sea
         * under it stays for the back rows only (the sea north of it: his 11-20 "ZERO green ground ... behind the
         * back row"). WJPC_SHORE_TREE_SEA_ALL=1: the sea under every shore tree, as before. */
        static int sSeaAll = -1;
        float wl, ws;
        if (sSeaAll < 0)
            sSeaAll = getenv("WJPC_SHORE_TREE_SEA_ALL") != NULL;
        if (!R115EastArea(x, y, 45, 79) && ShoreTree(x, y, &wx, &wy)
         && (sSeaAll || !((VoxelWorld_GetInstanceAt(x, y + 1) == NULL && BorderWaterLevel(x, y + 1, &wl, &ws))
                          || (VoxelWorld_GetInstanceAt(x - 1, y) == NULL && BorderWaterLevel(x - 1, y, &wl, &ws))
                          || (VoxelWorld_GetInstanceAt(x + 1, y) == NULL && BorderWaterLevel(x + 1, y, &wl, &ws)))))
            return VoxelWorld_BorderMetatile(wx, wy);   /* the sea under a shore tree */
    }
    return TreePlainGround(art->secondaryTileset, mt);
}

static bool BeltIsTree(int x, int y)
{
    const VoxelMapInstance *current = VoxelWorld_BorderArtMap(x, y);

    return current != NULL && VoxelWorld_UsesTreeSprites(current)
        && VoxelTree_Part(current->secondaryTileset, VoxelWorld_BorderMetatile(x, y)) >= 0;
}

/* Brennan 2026-11-20 17:01 (Route 121's north woods: "squished, overlapped, and bunched together ... Space out and
 * rebuild those forest trees using the full, unclipped 3D tree model (matching the clean, individual 3D trees used in
 * standard Hoenn forests)"): a wood of LARGE trees (four-cell trees, the round leafy ones) stands on its own flat
 * ground at its edge's level, as the woods inside the maps do, not on the field's terraces (POL-46 rule B, which stays
 * for the small trees). WJPC_BELT_TREES_OWN=1: every wood so; WJPC_LARGE_TREES_ON_FIELD=1: large ones too on the
 * field, as before. */
static bool BeltTreeOwn(int x, int y)
{
    static int sAll = -1, sField = -1;
    const VoxelMapInstance *art;
    int part;

    if (sAll < 0)
    {
        sAll = getenv("WJPC_BELT_TREES_OWN") != NULL;
        sField = getenv("WJPC_LARGE_TREES_ON_FIELD") != NULL;
    }
    if (sAll)
        return true;
    if (sField)
        return false;
    art = VoxelWorld_BorderArtMap(x, y);
    part = art != NULL ? VoxelTree_Part(art->secondaryTileset, VoxelWorld_BorderMetatile(x, y)) : -1;
    return part >= 0 && part <= 3;
}

/*
 * POL-30 (Brennan 2026-11-15: "fix route 113"): the belt is emitted once per atlas it is drawn with - the
 * current map's, and those of loaded maps on other tile sets whose border the belt shows (voxel_gl.c's belt
 * layers). A pass only lays the cells whose metatile is of its tile sets.
 */
static VOXEL_TLS const void *sBeltPassPrimary, *sBeltPassSecondary;

void VoxelMesh_SetBeltPass(const void *primaryTileset, const void *secondaryTileset)
{
    sBeltPassPrimary = primaryTileset;
    sBeltPassSecondary = secondaryTileset;
}

static bool BeltInPass(int x, int y)
{
    const VoxelMapInstance *art;

    if (sBeltPassPrimary == NULL)
        return true; /* (no pass set: everything, as before) */
    art = VoxelWorld_BorderArtMap(x, y);
    return art == NULL || (art->primaryTileset == sBeltPassPrimary && art->secondaryTileset == sBeltPassSecondary);
}

/* The metatile of the belt at (x, wantY) for a cell at (x, y) (a standing cell reads the rows above it) - the
 * cell's own when that one is of other tile sets than this pass's. */
static int BeltMetatileFor(int x, int wantY, int y)
{
    return BeltInPass(x, wantY) ? VoxelWorld_BorderMetatile(x, wantY) : VoxelWorld_BorderMetatile(x, y);
}

/* The faces of a belt cell's step down to a lower neighbour (d: 0 south, 1 east, 2 west), from `other` up to
 * `level`, both over this cell's base. */
static void BeltStepFaces(VoxelBuilder *builder, int x, int y, int d, int nx, int ny, float other, float otherShift,
                          float level, float shift, float u0, float v0, float u1, float v1)
{
    /* POL-30: a tile a level, as EmitBorderNorth's wall - one drawing pulled over a tall step was streaks
     * (the belt rising behind Lavaridge to Route 112's slope) */
    for (float band = floorf(other); band < level; band += 1.0f)
    {
        float h0 = fmaxf(other, band), h1 = fminf(level, band + 1.0f);
        float vb = v1 + (v0 - v1) * (h0 - band), vt = v1 + (v0 - v1) * (h1 - band);

        if (h1 <= h0)
            continue;
        if (d == 0)
            VoxelMesh_South(builder, (float)x, (float)y + shift, h0, h1, 0.0f, u0, vt, u1, vb);
        else
        {
            /* POL-30 (Brennan 2026-11-15: blue saw teeth past Fallarbor): a cell is drawn as far south as
             * it is high, so the lower neighbour lies further north than this one. A side face standing
             * straight at this cell's row left a triangle of sky down to the neighbour: it leans from this
             * cell's row at the top to the neighbour's row at the foot. */
            float lowZ = otherShift + BeltBase(nx, ny) - BeltBase(x, y);
            float za = (float)y + lowZ + (shift - lowZ) * (h0 - other) / (level - other);
            float zb = (float)y + lowZ + (shift - lowZ) * (h1 - other) / (level - other);
            float fx = d == 1 ? (float)x + 1.0f : (float)x;
            uint8_t shade = d == 1 ? SHADE_EAST : SHADE_WEST;

            if (d == 1)
                VoxelBuilder_Quad(builder,
                    &(VoxelVertex){fx, h0, za + 1.0f, u0, vb, shade}, &(VoxelVertex){fx, h0, za, u1, vb, shade},
                    &(VoxelVertex){fx, h1, zb, u1, vt, shade}, &(VoxelVertex){fx, h1, zb + 1.0f, u0, vt, shade});
            else
                VoxelBuilder_Quad(builder,
                    &(VoxelVertex){fx, h0, za, u0, vb, shade}, &(VoxelVertex){fx, h0, za + 1.0f, u1, vb, shade},
                    &(VoxelVertex){fx, h1, zb + 1.0f, u1, vt, shade}, &(VoxelVertex){fx, h1, zb, u0, vt, shade});
        }
    }
}

/* POL-30: a flat belt cell (water, or a filled edge's top - BorderWaterLevel) beside one that is not flat and
 * stands lower: BeltWaterSkirts only closes flat against flat. (Fallarbor's filled edge beside Route 113's
 * trees: the blue saw teeth, Brennan 2026-11-15.) */
/* Project QA Change 13: a belt cell an edge fill stands as the map's edge cell carried out (VoxelEdgeFill.extrude,
 * VoxelMesh_EmitBorder) - its own heights, not the field's. WJPC_EXTRUDE_OFF=1: none are. */
static bool BeltExtruded(int x, int y)
{
    static int sOff = -1;
    VoxelEdgeFill fill;
    const VoxelMapInstance *ring;

    if (sOff < 0)
        sOff = getenv("WJPC_EXTRUDE_OFF") != NULL;
    if (sOff || VoxelWorld_GetInstanceAt(x, y) != NULL)
        return false;
    ring = VoxelWorld_BeltRing(x, y);
    return ring != NULL && VoxelRelief_EdgeFillAt(ring, x, y, &fill) && fill.extrude && !fill.water;
}

bool VoxelMesh_BeltExtruded(int x, int y)
{
    return BeltExtruded(x, y);
}

/* The heights and depths (sixteenths, over the ring's base) an extruded belt cell is drawn with - its map edge cell's
 * outer column (or row) repeated across, as VoxelMesh_EmitBorder draws it. For the squares of the trees on it. */
bool VoxelMesh_ExtrudedLattice(int x, int y, int16_t *g2, int16_t *s2)
{
    const VoxelMapInstance *ring;
    VoxelEdgeFill fill;

    return BeltExtruded(x, y) && (ring = VoxelWorld_BeltRing(x, y)) != NULL && VoxelRelief_EdgeFillAt(ring, x, y, &fill)
        && VoxelRelief_CarriedCell(ring, x, y, &fill, g2, s2);
}

/* Project QA Change 14 (Brennan, Route 121's south-west corner: "make this area rock", the sky showing beside it): the
 * upright sides of a square carried out from a map's edge, wherever the land or water beside it lies lower - a rock past
 * one map over another map's sea. In the rock of the General's cliffs (else the map's own cliff face), a tile a level.
 * `g`, `s`: its lattice as drawn, over builder->base. WJPC_EXTRUDE_SIDES_OFF=1: open, as before. */
static bool ExtrudedNeighbour(int nx, int ny, int d, float *h, float *z)
{
    const int n = VOXEL_RELIEF_SIDE - 1;
    int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], s[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(nx, ny);
    float base, level, shift;
    bool lattice = false;

    if (inst != NULL)
    {
        const int16_t *mg = VoxelRelief_Cell(inst, nx, ny), *ms = VoxelRelief_Depth(inst, nx, ny);

        base = VoxelRelief_Base(inst);
        lattice = true;
        for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
            g[k] = mg != NULL ? mg[k] : 0, s[k] = mg != NULL && ms != NULL ? ms[k] : 0;
    }
    else if (!BorderAt(nx, ny))
        return false;
    else
    {
        base = BeltBase(nx, ny);
        lattice = VoxelMesh_ExtrudedLattice(nx, ny, g, s);
    }
    for (int k = 0; k <= n; ++k)
    {
        const float along = d == 2 ? 0.0f : d == 3 ? 1.0f : k / (float)n;

        if (lattice)
        {
            const int i = d == 0 ? k * VOXEL_RELIEF_SIDE + n : d == 1 ? k * VOXEL_RELIEF_SIDE : d == 3 ? n * VOXEL_RELIEF_SIDE + k : k;
            h[k] = base + g[i] / 16.0f;
            z[k] = ny + along + base + s[i] / 16.0f;
        }
        else if (BorderWaterLevel(nx, ny, &level, &shift))
            h[k] = base + level - 0.125f, z[k] = ny + along + base + shift - 0.125f;
        else if (BeltIsTree(nx, ny))
        {
            if (!VoxelMesh_BorderLevel(nx, ny, &level, &shift))
                return false;
            h[k] = base + level, z[k] = ny + along + base + shift;
        }
        else
        {
            /* the field's ground, from corner to corner */
            const int ax = d == 1 ? nx : d == 0 ? nx + 1 : nx, bx = d >= 2 ? nx + 1 : ax;
            float h0, s0, h1, s1;

            BeltField(ax, d == 3 ? ny + 1 : ny, &h0, &s0);
            BeltField(bx, d == 2 ? ny : ny + 1, &h1, &s1);
            h[k] = h0 + (h1 - h0) * k / n;
            z[k] = ny + along + s0 + (s1 - s0) * k / n;
        }
    }
    return true;
}

/* test aid, WJPC_BELT_TILES=1: each drawing the land past the maps' edges is laid with, once a map (tools/qa/README.md) */
static void BeltTileSeen(const char *what, const VoxelMapInstance *ring, int metatile)
{
    static uint32_t sSeen[4096];
    static unsigned sCount;
    static int sOn = -1;
    const uint32_t key = ((uint32_t)(what[0] ^ (what[1] << 1)) << 24) | ((ring != NULL ? ring->layoutId : 0u) & 0xFFFu) << 12 | ((uint32_t)metatile & 0xFFFu);

    if (sOn < 0)
        sOn = getenv("WJPC_BELT_TILES") != NULL;
    if (!sOn || sCount >= sizeof(sSeen) / sizeof(sSeen[0]))
        return;
    for (unsigned i = 0; i < sCount; ++i)
        if (sSeen[i] == key)
            return;
    sSeen[sCount++] = key;
    fprintf(stderr, "BELTTILE %s layout %u tile %03x\n", what, ring != NULL ? (unsigned)ring->layoutId : 0u, (unsigned)metatile);
}

/* Project QA Change 14 (north of Route 117, the last "2D tree" on the ground): the drawing of a square carried on past a map's
 * edge. Where the 2D game paints a tree's crown over the rock or the water of that square (Mauville's 0x21F, Fortree's
 * 0x207), it is the rock or the water alone, as the map draws its own such squares (VoxelMesh_TileUV) - the raw tile was a
 * flat picture of a tree. WJPC_CARRIED_CROWNS=1: the raw tile, as before. */
static int CarriedArt(const VoxelBuilder *b, const VoxelMapInstance *ring, int metatile)
{
    static int sRaw = -1;
    int bare;

    if (sRaw < 0)
        sRaw = getenv("WJPC_CARRIED_CROWNS") != NULL;
    if (sRaw || ring == NULL || !VoxelWorld_UsesTreeSprites(ring))
        return metatile;
    bare = VoxelTree_FringeVariant(ring, VoxelTree_GroundMetatile(ring->secondaryTileset, metatile));
    if (bare < 0 || bare >= (int)VOXEL_METATILE_IDS || b->atlas->slotOf[bare] == 0 || b->atlas->slotOf[bare] == VOXEL_SLOT_PENDING
     || b->atlas->slotOf[bare] == VOXEL_SLOT_ABSENT)
        return metatile;
    return bare;
}

static void EmitExtrudedSides(VoxelBuilder *b, const VoxelMapInstance *ring, int x, int y, int metatile, const int16_t *g, const int16_t *s)
{
    static const int kDir[3][2] = { { -1, 0 }, { 1, 0 }, { 0, 1 } };
    const int n = VOXEL_RELIEF_SIDE - 1, own = VoxelRelief_FaceTile(ring);
    /* (land of the map's own rock in that rock: Route 114's olive plateau and its orange rock - the wall its cut records name
     * most often is its log bridge's side, 0x293: planks, a striped red band on Route 115's plateau) */
    const bool fallarbor = ring->secondaryTileset == (const void *)&gTileset_Fallarbor && metatile >= 0x200;
    const bool olive = metatile == 0x23C || (metatile >= 0x240 && metatile <= 0x245) || (metatile >= 0x263 && metatile <= 0x265);
    const int face = fallarbor ? (olive ? 0x264 : 0x269)
                   : ring->primaryTileset == (const void *)&gTileset_General && !(own >= 0x200 && metatile >= 0x200) ? 0x07C : own;
    float u0, v0, u1, v1;
    static int sOff = -1;

    if (sOff < 0)
        sOff = getenv("WJPC_EXTRUDE_SIDES_OFF") != NULL;
    if (sOff || face < 0 || !MetatileUV(b, face, &u0, &v0, &u1, &v1))
        return;
    for (int d = 0; d < 3; ++d)
    {
        const int nx = x + kDir[d][0], ny = y + kDir[d][1];
        float th[VOXEL_RELIEF_SIDE], tz[VOXEL_RELIEF_SIDE], drop = 0.0f;

        if (!ExtrudedNeighbour(nx, ny, d, th, tz))
            continue;
        for (int k = 0; k <= n; ++k)
        {
            const int i = d == 0 ? k * VOXEL_RELIEF_SIDE : d == 1 ? k * VOXEL_RELIEF_SIDE + n : n * VOXEL_RELIEF_SIDE + k;

            drop = fmaxf(drop, b->base + g[i] / 16.0f - th[k]);
        }
        /* (a wood's floor rises to an edge up to a level over it by itself: WoodEdgeCorner) */
        if (drop < (VoxelWorld_GetInstanceAt(nx, ny) == NULL && BeltIsTree(nx, ny) ? 1.02f : 2.0f / 16.0f))
            continue;
        BeltTileSeen(metatile >= 0x200 ? "side of 2xx" : "Side of 0xx", ring, face);
        for (int k = 0; k < n; ++k)
        {
            const int ia = d == 0 ? k * VOXEL_RELIEF_SIDE : d == 1 ? k * VOXEL_RELIEF_SIDE + n : n * VOXEL_RELIEF_SIDE + k;
            const int ib = d == 2 ? ia + 1 : ia + VOXEL_RELIEF_SIDE;
            const float ta = g[ia] / 16.0f, tb = g[ib] / 16.0f;
            const float ba = fminf(ta, th[k] - b->base), bb = fminf(tb, th[k + 1] - b->base);
            const float xa = d == 0 ? (float)x : d == 1 ? x + 1.0f : x + k / (float)n, xb = d == 2 ? x + (k + 1) / (float)n : xa;
            const float za = (d == 2 ? y + 1.0f : y + k / (float)n) + s[ia] / 16.0f;
            const float zb = (d == 2 ? y + 1.0f : y + (k + 1) / (float)n) + s[ib] / 16.0f;
            const float zc = ta - ba < 0.001f ? za : tz[k] - b->base, zd = tb - bb < 0.001f ? zb : tz[k + 1] - b->base;
            const float ua = u0 + (u1 - u0) * k / n, ub = u0 + (u1 - u0) * (k + 1) / n;
            const float shade = SeamLit() ? SEAM_SHADE(d == 0 ? 2 : d == 1 ? 3 : 1)
                              : d == 0 ? SHADE_WEST : d == 1 ? SHADE_EAST : SHADE_SOUTH;
            const VoxelVertex p[4] = { { xa, ta, za, ua, v0, shade }, { xb, tb, zb, ub, v0, shade },
                                       { xb, bb, zd, ub, v0, shade }, { xa, ba, zc, ua, v0, shade } };
            const VoxelVertex q[4] = { p[1], p[0], p[3], p[2] };

            if (ta - ba < 0.01f && tb - bb < 0.01f)
                continue;
            WallBands(b, d == 1 ? q : p, ceilf(fmaxf(ta, tb) - 0.01f), v0, v1, d == 2 ? 0 : d == 0 ? 1 : -1, u0, u1);
        }
    }
    /* Behind it, where the square north of it lies lower (two maps' land carried on, meeting along a diagonal: Route 112's rock
     * and Route 111's): that ground runs on under it to its own edge, a level further south for each level it is higher - a
     * camera steeper than the drawing looks into the slot between the two, which was the dark under the map. */
    {
        float th[VOXEL_RELIEF_SIDE], tz[VOXEL_RELIEF_SIDE];
        float gu0, gv0, gu1, gv1;
        static int sBackOff = -1;

        if (sBackOff < 0)
            sBackOff = getenv("WJPC_EXTRUDE_BACK_OFF") != NULL;
        if (!sBackOff && MetatileUV(b, metatile, &gu0, &gv0, &gu1, &gv1) && ExtrudedNeighbour(x, y - 1, 3, th, tz))
            for (int k = 0; k < n; ++k)
            {
                const float xa = x + k / (float)n, xb = x + (k + 1) / (float)n;
                const float ha = th[k] - b->base, hb = th[k + 1] - b->base, za = tz[k] - b->base, zb = tz[k + 1] - b->base;
                const float ea = y + s[k] / 16.0f, eb = y + s[k + 1] / 16.0f;
                const float ua = gu0 + (gu1 - gu0) * k / n, ub = gu0 + (gu1 - gu0) * (k + 1) / n;

                if (g[k] / 16.0f - ha < 2.0f / 16.0f && g[k + 1] / 16.0f - hb < 2.0f / 16.0f)
                    continue;
                /* (a tile of it a square, from its own edge back) */
                for (float back = 0.0f; back < fmaxf(ea - za, eb - zb) - 0.01f && back < 8.0f; back += 1.0f)
                {
                    const float sa = fmaxf(ea - back - 1.0f, za), sb = fmaxf(eb - back - 1.0f, zb);
                    const float ta = fmaxf(ea - back, za), tb = fmaxf(eb - back, zb);

                    VoxelBuilder_Quad(b,
                        &(VoxelVertex){ xa, ha, sa, ua, gv1 - (gv1 - gv0) * (ta - sa), SHADE_TOP },
                        &(VoxelVertex){ xb, hb, sb, ub, gv1 - (gv1 - gv0) * (tb - sb), SHADE_TOP },
                        &(VoxelVertex){ xb, hb, tb, ub, gv1, SHADE_TOP },
                        &(VoxelVertex){ xa, ha, ta, ua, gv1, SHADE_TOP });
                }
            }
    }
}

static void BeltFlatSteps(VoxelBuilder *builder, int x, int y, float level, float shift,
                          float u0, float v0, float u1, float v1)
{
    static const int kDir[4][2] = { {0, 1}, {1, 0}, {-1, 0}, {0, -1} };

    for (int d = 0; d < 4; ++d)
    {
        int nx = x + kDir[d][0], ny = y + kDir[d][1];
        float other, otherShift, rebase = BeltBase(nx, ny) - BeltBase(x, y);

        if (!BorderAt(nx, ny) || BorderWaterLevel(nx, ny, &other, &otherShift))
            continue;
        /* (an extruded cell stands as its map's edge cell, which meets the water itself - no step down to the field) */
        if (BeltExtruded(nx, ny))
            continue;
        VoxelMesh_BorderLevel(nx, ny, &other, &otherShift);
        other += rebase + (BeltIsTree(nx, ny) ? 0.0f : (float)VOXEL_BORDER_COURSES);
        if (other >= level - 0.05f)
            continue;
        if (d < 3)
            BeltStepFaces(builder, x, y, d, nx, ny, other, otherShift, level, shift, u0, v0, u1, v1);
        else
            EmitBorderNorth(builder, x, y, other, otherShift + rebase, level, shift, u0, v0, u1, v1);
    }
}

/* The art of a belt cell's sides (its steps). Brennan 2026-11-20 17:59 (Route 121's woods over the sea: "flat 2D
 * tree tops/sprites sticking out behind the back row of 3D trees"): a wood cell's sides by the sea are its ground's
 * (the grass under the trees), not the tree's drawing. Brennan 23:18 (the same woods, inland: "flat bright-green
 * square ground tiles are sticking out" in a diagonal row - the steps where the belt's ground rises inside the wood):
 * inside a wood (no sea within SeaWood's reach) the sides are the tree's drawing again, so they read as the wood.
 * WJPC_BELT_TREE_FACE_ART=1: the tree's drawing everywhere; WJPC_BELT_TREE_FACE_GROUND=1: the ground everywhere. */
static int BeltStepArt(int x, int y)
{
    int wx, wy;

    if (!BeltIsTree(x, y) || getenv("WJPC_BELT_TREE_FACE_ART") != NULL)
        return VoxelWorld_BorderMetatile(x, y);
    if (getenv("WJPC_BELT_TREE_FACE_GROUND") != NULL || SeaWood(x, y, &wx, &wy) || ShoreTree(x, y, &wx, &wy))
        return BeltTreeGround(x, y);
    return VoxelWorld_BorderMetatile(x, y);
}

static void EmitBorderSteps(VoxelBuilder *builder, int x, int y, float level, float shift)
{
    /* POL-30 (Brennan 2026-11-15: blue saw teeth past Fallarbor, where its filled edge meets Route 113's
     * trees): a tree cell's foot is the belt's courses under a standing cell's top, and nothing closed that
     * step - one map's border was all trees or none, so the two never met before the belt took each cell from
     * the nearest map. VoxelMesh_EmitBorder stands the courses' faces beside a tree cell, and lays the ground
     * under the first of the trees. */

    static const int kDir[3][2] = { {0, 1}, {1, 0}, {-1, 0} };
    float u0, v0, u1, v1, other, otherShift;

    /* Brennan 2026-11-20 17:59 (Route 121's woods over the sea: "flat 2D tree tops/sprites sticking out behind the
     * back row of 3D trees"): a wood cell's sides are its ground's (the grass under the trees), not the tree's
     * drawing. WJPC_BELT_TREE_FACE_ART=1: as before. */
    if (!MetatileUV(builder, BeltStepArt(x, y), &u0, &v0, &u1, &v1))
        return;
    for (int d = 0; d < 3; ++d)
    {
        int nx = x + kDir[d][0], ny = y + kDir[d][1];

        if (VoxelWorld_GetInstanceAt(nx, ny) != NULL)
            continue;
        /* (a belt of water beside it lies at its own level) */
        if (!BorderWaterLevel(nx, ny, &other, &otherShift))
            VoxelMesh_BorderLevel(nx, ny, &other, &otherShift);
        other += BeltBase(nx, ny) - BeltBase(x, y); /* POL-30: over this cell's base */
        if (other >= level - 0.05f)
            continue;
        BeltStepFaces(builder, x, y, d, nx, ny, other, otherShift, level, shift, u0, v0, u1, v1);
    }
    if (VoxelWorld_GetInstanceAt(x, y - 1) == NULL)
    {
        float low;

        if (BorderWaterLevel(x, y - 1, &other, &otherShift))
            low = other;
        else
        {
            VoxelMesh_BorderLevel(x, y - 1, &other, &otherShift);
            low = other + (BeltIsTree(x, y - 1) ? 0.0f : (float)VOXEL_BORDER_COURSES);
        }

        /* POL-30: over this cell's base, and as far south */
        low += BeltBase(x, y - 1) - BeltBase(x, y);
        otherShift += BeltBase(x, y - 1) - BeltBase(x, y);
        /* Brennan 2026-11-21 01:23 (Route 121's north woods: "a dark green square tile/box sticking out" behind
         * each tree of a diagonal row): where the wood's ground steps (its cells as far south as they are high),
         * a wood cell stood a wall two courses over its own ground at its north edge, above the crowns. Between
         * two wood cells the wall reaches only this cell's ground. WJPC_BELT_WOOD_NORTH_COURSES=1: as before. */
        float top = level + (float)VOXEL_BORDER_COURSES;
        if (BeltIsTree(x, y) && BeltIsTree(x, y - 1) && getenv("WJPC_BELT_WOOD_NORTH_COURSES") == NULL)
            top = level;
        EmitBorderNorth(builder, x, y, low, otherShift, top, shift, u0, v0, u1, v1);
    }
}

/*
 * DLX-26 (Wally's Journey PC, owner-approved 2026-11-13): BorderWaterLevel gives each belt column the level of the
 * map's nearest edge cell, so two belt water cells side by side can stand a little apart, and with nothing between
 * them the clear colour showed through as a thin light line across the sea (the wide view sees far more of the belt
 * than the 3DS's). Closed as 3DS closes its other seams - "a low wall and never a gap onto the clear colour" - by a
 * skirt of the cell's own drawing from its edge to the neighbour's. East and south only, so each edge once.
 */
static void BeltWaterSkirts(VoxelBuilder *b, int x, int y, float wx, float wz, float level, float shift,
                            float u0, float v0, float u1, float v1)
{
    float nl, ns;

    /* POL-30: the neighbour's level over this cell's base (and as far south) */
    const float here = BeltBase(x, y);

    if (BorderAt(x + 1, y) && BorderWaterLevel(x + 1, y, &nl, &ns)
     && (nl += BeltBase(x + 1, y) - here, ns += BeltBase(x + 1, y) - here, nl != level || ns != shift))
    {
        float ex = wx + 1.0f;
        VoxelBuilder_Quad(b,
            &(VoxelVertex){ex, level, wz + shift, u0, v0, SHADE_TOP},
            &(VoxelVertex){ex, level, wz + shift + 1.0f, u0, v1, SHADE_TOP},
            &(VoxelVertex){ex, nl, wz + ns + 1.0f, u1, v1, SHADE_TOP},
            &(VoxelVertex){ex, nl, wz + ns, u1, v0, SHADE_TOP});
    }
    if (BorderAt(x, y + 1) && BorderWaterLevel(x, y + 1, &nl, &ns)
     && (nl += BeltBase(x, y + 1) - here, ns += BeltBase(x, y + 1) - here, nl != level || ns != shift))
    {
        VoxelBuilder_Quad(b,
            &(VoxelVertex){wx, level, wz + shift + 1.0f, u0, v0, SHADE_TOP},
            &(VoxelVertex){wx + 1.0f, level, wz + shift + 1.0f, u1, v0, SHADE_TOP},
            &(VoxelVertex){wx + 1.0f, nl, wz + 1.0f + ns, u1, v1, SHADE_TOP},
            &(VoxelVertex){wx, nl, wz + 1.0f + ns, u0, v1, SHADE_TOP});
    }
}

/*
 * POL-40 (Brennan 2026-11-16, Route 118: "the background mountains are blocks instead of like the mountain south of
 * it"): past a map's edge the belt's land takes the level of the nearest map edges, blended between maps (POL-30),
 * and every cell stood flat at its own level with a wall a tile a level down to the next: a mountain going on past
 * the edge, or the ground rising from one map's height to another's, read as a staircase of blocks with the sky
 * between them. A land cell's top now lies on its corners instead, each corner the mean of the land cells round
 * it (in the world: their bases counted), so neighbouring land cells meet edge to edge as one slope and need no
 * walls between them. Walls still stand towards water, trees and the maps. WJPC_BELT_BLOCKS=1: as before.
 */
/*
 * POL-13/40 (Brennan: the belt's mountains should look "like the mountains that appear in front of them"): the
 * belt's rounded slope was laid with the border's drawing - the rock face's vertical streaks - and read as columns
 * again. The slope is laid with the map's own mountain top instead: the metatile most of its raised, unsloped
 * relief cells show (not the face tile). -1: none (the border's drawing, as before). WJPC_BELT_FACE_TOP=1: as before.
 */
static int BeltTopTile(const VoxelMapInstance *ring)
{
    static VOXEL_TLS const VoxelMapInstance *sRing[8];
    static VOXEL_TLS int sTile[8], sNext;
    static int sOff = -1;
    int counts[1024];
    int best = -1, bestN = 0;

    if (sOff < 0)
        sOff = getenv("WJPC_BELT_FACE_TOP") != NULL;
    if (sOff || ring == NULL)
        return -1;
    for (int i = 0; i < 8; ++i)
        if (sRing[i] == ring)
            return sTile[i];
    memset(counts, 0, sizeof(counts));
    for (int y = ring->originY; y < ring->originY + ring->height; ++y)
        for (int x = ring->originX; x < ring->originX + ring->width; ++x)
        {
            const int16_t *g = VoxelRelief_Cell(ring, x, y);
            int m;

            if (g == NULL || VoxelRelief_IsSlope(g) || g[0] < 16)
                continue;
            m = VoxelWorld_GetMetatileId(x, y);
            if (m >= 0 && m < 1024 && m != VoxelRelief_FaceTile(ring))
                counts[m]++;
        }
    for (int m = 0; m < 1024; ++m)
        if (counts[m] > bestN)
            bestN = counts[m], best = m;
    sRing[sNext] = ring;
    sTile[sNext] = best;
    sNext = (sNext + 1) % 8;
    return best;
}

static int sBeltSlopes = -1;

static bool BeltLand(int x, int y, float *top, float *shift)
{
    float level, sh;

    if (!BorderAt(x, y) || BorderWaterLevel(x, y, &level, &sh) || BeltIsTree(x, y))
        return false;
    if (!VoxelMesh_BorderLevel(x, y, &level, &sh))
        return false;
    *top = level + (float)VOXEL_BORDER_COURSES + BeltBase(x, y);
    *shift = sh + BeltBase(x, y);
    return true;
}

/* The corner (cx, cy) - a cell's top-left is (x, y) - over `base`: FALSE when no land cell is round it. */
static bool BeltCorner(int cx, int cy, float base, float *top, float *shift)
{
    float sumT = 0.0f, sumS = 0.0f, t, s;
    int n = 0;

    int land = 0;

    for (int dy = -1; dy <= 0; ++dy)
        for (int dx = -1; dx <= 0; ++dx)
            if (BeltLand(cx + dx, cy + dy, &t, &s))
                sumT += t, sumS += s, ++n, ++land;
            /* POL-40: water of the belt round the corner pulls it down to its surface, so a slope meets the sea
             * at the water instead of a wall a level tall all along the shore (WJPC_BELT_COLUMNS=1: not) */
            else if (BorderAt(cx + dx, cy + dy) && getenv("WJPC_BELT_COLUMNS") == NULL
                  && BorderWaterLevel(cx + dx, cy + dy, &t, &s))
                sumT += t + BeltBase(cx + dx, cy + dy), sumS += s + BeltBase(cx + dx, cy + dy), ++n;
    if (land == 0)
        return false;
    *top = sumT / n - base;
    *shift = sumS / n - base;
    return true;
}

/* POL-40: a sloped land cell's walls - only down to water or trees beside it (a land neighbour shares its
 * edge), from its edge as the slope leaves it down to the neighbour's level. */
static void BeltSlopeSteps(VoxelBuilder *builder, int x, int y, float level, float shift)
{
    static const int kDir[4][2] = { {0, 1}, {1, 0}, {-1, 0}, {0, -1} };
    /* each side's two corners, (dx, dy) from the cell's top-left, in the order the face is wound */
    static const int kEdge[4][2][2] = { {{1, 1}, {0, 1}}, {{1, 0}, {1, 1}}, {{0, 1}, {0, 0}}, {{0, 0}, {1, 0}} };
    float u0, v0, u1, v1, other, otherShift, t[2], z[2], t0, s0;

    (void)level; (void)shift;
    if (!MetatileUV(builder, BeltStepArt(x, y), &u0, &v0, &u1, &v1))
        return;
    for (int d = 0; d < 4; ++d)
    {
        int nx = x + kDir[d][0], ny = y + kDir[d][1];
        bool ok = true;

        if (VoxelWorld_GetInstanceAt(nx, ny) != NULL || BeltLand(nx, ny, &t0, &s0))
            continue;
        if (BorderWaterLevel(nx, ny, &other, &otherShift))
            ;
        else
        {
            VoxelMesh_BorderLevel(nx, ny, &other, &otherShift);
            if (!BeltIsTree(nx, ny))
                other += (float)VOXEL_BORDER_COURSES;
        }
        other += BeltBase(nx, ny) - BeltBase(x, y);
        otherShift += BeltBase(nx, ny) - BeltBase(x, y);
        for (int k = 0; k < 2 && ok; ++k)
            ok = BeltCorner(x + kEdge[d][k][0], y + kEdge[d][k][1], BeltBase(x, y), &t[k], &z[k]);
        if (!ok || (t[0] <= other + 0.01f && t[1] <= other + 0.01f))
            continue;
        {
            /* a tile a level up the wall, as BeltStepFaces (one drawing pulled over a tall wall was streaks) */
            float xa = (float)(x + kEdge[d][0][0]), xb = (float)(x + kEdge[d][1][0]);
            float za = (float)(y + kEdge[d][0][1]), zb = (float)(y + kEdge[d][1][1]);
            float top = fmaxf(t[0], t[1]);
            uint8_t shade = d == 0 ? SHADE_SOUTH : d == 1 ? SHADE_EAST : d == 2 ? SHADE_WEST : SHADE_NORTH;

            for (float band = other; band < top - 0.01f; band += 1.0f)
            {
                float ha0 = fminf(band, t[0]), ha1 = fminf(band + 1.0f, t[0]);
                float hb0 = fminf(band, t[1]), hb1 = fminf(band + 1.0f, t[1]);
                /* along the wall, z goes from the neighbour's row at its foot to this cell's at its top */
                float fa0 = t[0] > other ? (ha0 - other) / (t[0] - other) : 1.0f;
                float fa1 = t[0] > other ? (ha1 - other) / (t[0] - other) : 1.0f;
                float fb0 = t[1] > other ? (hb0 - other) / (t[1] - other) : 1.0f;
                float fb1 = t[1] > other ? (hb1 - other) / (t[1] - other) : 1.0f;

                if (ha1 <= ha0 && hb1 <= hb0)
                    continue;
                VoxelBuilder_Quad(builder,
                    &(VoxelVertex){xa, ha1, za + otherShift + (z[0] - otherShift) * fa1, u0, v1 + (v0 - v1) * (ha1 - band), shade},
                    &(VoxelVertex){xb, hb1, zb + otherShift + (z[1] - otherShift) * fb1, u1, v1 + (v0 - v1) * (hb1 - band), shade},
                    &(VoxelVertex){xb, hb0, zb + otherShift + (z[1] - otherShift) * fb0, u1, v1 + (v0 - v1) * (hb0 - band), shade},
                    &(VoxelVertex){xa, ha0, za + otherShift + (z[0] - otherShift) * fa0, u0, v1 + (v0 - v1) * (ha0 - band), shade});
            }
        }
    }
}

/*
 * POL-41 follow-up (Brennan 2026-11-16 17:53, Route 119, picture: "where the mountain edge and trees start there's
 * a black line with blue showing ... this needs to be meshed together"): a wood of the belt beside a map stands at
 * that map's edge level, but the map's edge cell is drawn at its own heights along the edge (a cliff, a slope),
 * and nothing filled the gap between the two: the sky showed through under the first column of crowns. The wood's
 * ground (laid beside a map too, BeltLand's caller) is joined to the map's edge point by point (SeamEdge) by a
 * skirt of the cell's own drawing, as ModelFlatSkirts joins a flat model cell.
 */
static void BeltTreeSeam(VoxelBuilder *b, int x, int y, float level, float shift,
                         float u0, float v0, float u1, float v1)
{
    static const int kDir[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
    const unsigned n = VOXEL_RELIEF_SIDE;
    const float last = (float)(VOXEL_RELIEF_SIDE - 1);
    const float here = BeltBase(x, y);

    for (int d = 0; d < 4; ++d)
    {
        int nx = x + kDir[d][0], ny = y + kDir[d][1];
        const VoxelMapInstance *m = VoxelWorld_GetInstanceAt(nx, ny);
        float theirH[VOXEL_RELIEF_SIDE], theirZ[VOXEL_RELIEF_SIDE], rebase;

        if (m == NULL || m->indoor || VoxelRelief_Cell(m, nx, ny) == NULL)
            continue;
        /* the map cell's edge facing this cell: north 0, south 1, west 2, east 3 */
        SeamEdge(m, nx, ny, d ^ 1, theirH, theirZ, NULL);
        rebase = VoxelRelief_Base(m) - here;
        for (unsigned k = 0; k + 1 < n; ++k)
        {
            float ka = k / last, kb = (k + 1) / last;
            float ha = theirH[k] / 16.0f + rebase, hb = theirH[k + 1] / 16.0f + rebase;
            float xa, xb, za, zb, zA, zB;

            if (fabsf(ha - level) < 0.01f && fabsf(hb - level) < 0.01f
             && fabsf(theirZ[k] + rebase - shift) < 0.01f && fabsf(theirZ[k + 1] + rebase - shift) < 0.01f)
                continue;
            if (d < 2)
            {
                float e = d == 0 ? 0.0f : 1.0f;
                xa = x + ka; xb = x + kb;
                za = zb = y + e + shift;
                zA = y + e + theirZ[k] + rebase; zB = y + e + theirZ[k + 1] + rebase;
            }
            else
            {
                float e = d == 2 ? 0.0f : 1.0f;
                xa = xb = x + e;
                za = y + ka + shift; zb = y + kb + shift;
                zA = y + ka + theirZ[k] + rebase; zB = y + kb + theirZ[k + 1] + rebase;
            }
            VoxelBuilder_Quad(b,
                &(VoxelVertex){xa, level, za, u0, v0, SHADE_TOP},
                &(VoxelVertex){xb, level, zb, u1, v0, SHADE_TOP},
                &(VoxelVertex){xb, hb, zB, u1, v1, SHADE_TOP},
                &(VoxelVertex){xa, ha, zA, u0, v1, SHADE_TOP});
        }
    }
}

/*
 * POL-46 (Brennan 2026-11-17 19:42, the 3D brief: "Every elevated terrain mass must be a watertight, closed 3D
 * manifold ... Never leave open vertical seams between two adjacent elevation levels"; first: "the Lavaridge Town
 * to Route 112/Mt. Chimney northern mountain seam"). A cell of the belt's top, in the world: its height and how far
 * south it is drawn, as VoxelMesh_EmitBorder stands it. FALSE for no standing belt cell (a map's, water, trees).
 */
/* POL-46 terraces round a belt laid as its drawing (Lavaridge's): a level up every BELT_TIER_DEPTH cells out from
 * its map, so its rock climbs away from the town in rings of ledges (north of it, ledges along the rows, their walls
 * facing the town). WJPC_BELT_SMOOTH=1: flat as before. */
/* WJPC_TERRACE_FLAT_ROWS=1: a drawn belt's ledges not drawn further south as they rise (as the 21:00 build) */
static bool TerraceSouthOff(void)
{
    static int sOff = -1;
    if (sOff < 0)
        sOff = getenv("WJPC_TERRACE_FLAT_ROWS") != NULL;
    return sOff != 0;
}
static float DrawnTierLift(int x, int y)
{
    static int sFlat = -1;
    const VoxelMapInstance *ring = VoxelWorld_BeltRing(x, y);
    int gx, gy, d;

    if (sFlat < 0)
        sFlat = getenv("WJPC_BELT_SMOOTH") != NULL;
    if (sFlat || ring == NULL || VoxelRelief_Belt(ring) == 0)
        return 0.0f;
    gx = x < ring->originX ? ring->originX - x : x >= ring->originX + ring->width ? x - (ring->originX + ring->width - 1) : 0;
    gy = y < ring->originY ? ring->originY - y : y >= ring->originY + ring->height ? y - (ring->originY + ring->height - 1) : 0;
    d = gx > gy ? gx : gy;
    /* not south of it: there the belt is in front of the town, under the view */
    if (y >= ring->originY + ring->height || d < 1)
        return 0.0f;
    return (float)((d - 1) / BELT_TIER_DEPTH);
}

static bool BeltTopWorld(int x, int y, float *top, float *z, unsigned *drawnOut)
{
    float level, shift, edge = 0.0f, edgeShift = 0.0f;
    const VoxelMapInstance *own;
    unsigned drawn;

    if (!BorderAt(x, y) || VoxelWorld_GetInstanceAt(x, y) != NULL || BeltIsTree(x, y)
     || BorderWaterLevel(x, y, &level, &shift))
        return false;
    own = VoxelWorld_BeltRing(x, y);
    drawn = own != NULL ? VoxelRelief_Belt(own) : 0u;
    VoxelMesh_BorderLevel(x, y, &edge, &edgeShift);
    *top = BeltBase(x, y) + (float)(drawn ? drawn : VOXEL_BORDER_COURSES) + edge + (drawn ? DrawnTierLift(x, y) : 0.0f);
    *z = (float)y + (float)drawn + edgeShift + (drawn && !TerraceSouthOff() ? DrawnTierLift(x, y) : 0.0f);
    *drawnOut = drawn;
    return true;
}

/*
 * Between a cell of a belt laid as the drawing (Lavaridge's) and one stood as the map's edge (Route 112's, its
 * mountain) nothing closed the step: the two tops stood at their own heights and the sky showed down the seam in a
 * stair of blue (BREN_1841_3/4, "lavaridge background holes"). The higher cell stands a wall of its own drawing
 * down to the lower one's top, on each side where the other kind is lower. WJPC_BELT_OPEN_SEAMS=1: as before.
 */
static void BeltCloseSeams(VoxelBuilder *builder, int x, int y, unsigned drawn, float wz)
{
    static int sOpen = -1;
    static const int kDir[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
    float myTop, myZ, base = builder->base;
    unsigned myDrawn;

    if (sOpen < 0)
        sOpen = getenv("WJPC_BELT_OPEN_SEAMS") != NULL;
    static int sTiersClose = -1;
    if (sTiersClose < 0)
        sTiersClose = getenv("WJPC_BELT_TIERS_ALL") != NULL;
    if (sOpen || !BeltTopWorld(x, y, &myTop, &myZ, &myDrawn))
        return;
    for (int d = 0; d < 4; ++d)
    {
        int nx = x + kDir[d][0], ny = y + kDir[d][1];
        float top, z, u0, v0, u1, v1;
        unsigned nDrawn;

        /* (terraces, WJPC_BELT_TIERS: every step of the belt, each side - a terrace is closed all round) */
        if (!BeltTopWorld(nx, ny, &top, &z, &nDrawn) || ((nDrawn != 0) == (drawn != 0) && !sTiersClose && !TerraceBand(x, y))
         || top > myTop - 0.05f)
            continue;
        /* a level of wall a tile of the drawing, from their top up to ours */
        for (float lo = top; lo < myTop - 0.05f; lo += 1.0f)
        {
            float hi = lo + 1.0f < myTop ? lo + 1.0f : myTop;
            float yb = lo - base, yt = hi - base;

            /* the ring's cliff face, a tile a level (Brennan 21:00: "a vertical rock wall of fixed tile height ...
             * with tiled rock UVs"), its own drawing where the map has no face */
            int face = VoxelRelief_FaceTile(VoxelWorld_BeltRing(x, y));
            /* beside a drawn belt, its walls as the drawn belt's (one mountain, one rock): the cliff face of the
             * map of the nearest drawn cell along the row */
            for (int k = 1; !drawn && k <= 24; ++k)
            {
                const VoxelMapInstance *r;
                int cx = x - k;
                bool found = (r = VoxelWorld_BeltRing(cx, y)) != NULL && VoxelRelief_Belt(r) != 0 && BorderAt(cx, y);

                if (!found)
                {
                    cx = x + k;
                    found = (r = VoxelWorld_BeltRing(cx, y)) != NULL && VoxelRelief_Belt(r) != 0 && BorderAt(cx, y);
                }
                if (found)
                {
                    face = VoxelRelief_FaceTile(r);
                    break;
                }
            }
            if (!(face >= 0 && MetatileUV(builder, face, &u0, &v0, &u1, &v1))
             && !MetatileUV(builder, BeltMetatileFor(x, y, y), &u0, &v0, &u1, &v1))
                break;
            v0 = v1 - (v1 - v0) * (hi - lo);
            if (d == 0) VoxelMesh_North(builder, (float)x, wz, yb, yt, 0.0f, u0, v0, u1, v1);
            if (d == 1) VoxelMesh_South(builder, (float)x, wz, yb, yt, 0.0f, u0, v0, u1, v1);
            if (d == 2) VoxelMesh_West(builder, (float)x, wz, yb, yt, 0.0f, u0, v0, u1, v1);
            if (d == 3) VoxelMesh_East(builder, (float)x, wz, yb, yt, 0.0f, u0, v0, u1, v1);
        }
    }
}

/*
 * POL-46, Brennan 2026-11-18 13:33 - the belt's land as ONE terraced heightfield ("Treat the mountain as a unified
 * 2D heightmap grid first, then mesh it cleanly"; "Weld/share vertices between adjacent columns (X and Z
 * neighbors) so neighboring cliff columns form a single continuous hillside surface"; "Stop extruding
 * axis-aligned square boxes (90 degree corners) per tile ... chamfer/bevel diagonal corners (45 degree corner
 * slopes) so the terrace ledges curve and flow naturally around the mountain corner"; earlier, 21:00: "each tier
 * must have a vertical rock wall of fixed tile height ... followed by a flat horizontal top ledge" with the rock
 * tiled by world height, never stretched).
 *
 * BeltField: one height (world tiles) and one way south for every CORNER of the grid - a pure function of the
 * corner, so a corner shared by four cells, by two chunks or by the belt and a map's edge is the same point
 * (watertight by construction, nothing to weld afterwards). Every loaded map gives the height of its nearest edge
 * point (its relief lattice there) and, off its north, west and east sides, climbs a level every
 * BELT_FIELD_RATE cells (to BELT_FIELD_RISE levels: the mountain behind rises away from the route); off its
 * south side (in front, under the view) it stays at the edge's height. The highest map wins, so two maps'
 * mountains join into one massif. Its way south: the nearest edge point's (the map's own drawing: where the belt
 * meets the map it meets it exactly), blended with distance.
 *
 * Each cell is two triangles of that field, terraced: the part between level k and k+1 lies flat at k; where the
 * field crosses a whole level a wall a level high stands along the crossing (straight, or across the cell at 45
 * degrees where the levels turn a corner - the chamfer). WJPC_BELT_BLOCKS_OLD=1: the cell-by-cell belt as before.
 */
enum { BELT_FIELD_REACH = 16, BELT_FIELD_RATE = 2, BELT_FIELD_RISE = 6, BELT_FIELD_SOUTH = 3, BELT_FIELD_PEAK = 14, BELT_PEAK_RATE = 3 };

static bool FieldOn(void)
{
    static int sOn = -1;
    if (sOn < 0)
        sOn = getenv("WJPC_BELT_BLOCKS_OLD") == NULL;
    return sOn != 0;
}

/* smooth value noise, -2.5..+2.5 levels: two octaves on 6- and 3-cell lattices of hashed values */
static float FieldLumpAt(int gx, int gy)
{
    unsigned h = (unsigned)gx * 374761393u + (unsigned)gy * 668265263u;
    h = (h ^ (h >> 13)) * 1274126177u;
    return (float)((h ^ (h >> 16)) & 0xFFFF) / 65535.0f * 2.0f - 1.0f;
}

static float FieldLumpOctave(int vx, int vy, int cell)
{
    int gx = vx >= 0 ? vx / cell : -((-vx + cell - 1) / cell), gy = vy >= 0 ? vy / cell : -((-vy + cell - 1) / cell);
    float tx = (float)(vx - gx * cell) / (float)cell, ty = (float)(vy - gy * cell) / (float)cell;
    float a = FieldLumpAt(gx, gy), b = FieldLumpAt(gx + 1, gy), c = FieldLumpAt(gx, gy + 1), d = FieldLumpAt(gx + 1, gy + 1);
    tx = tx * tx * (3.0f - 2.0f * tx);
    ty = ty * ty * (3.0f - 2.0f * ty);
    return (a + (b - a) * tx) + ((c + (d - c) * tx) - (a + (b - a) * tx)) * ty;
}

static float FieldLumps(int vx, int vy)
{
    return 1.7f * FieldLumpOctave(vx, vy, 6) + 0.8f * FieldLumpOctave(vx + 101, vy + 57, 3);
}

/* value noise at a point in lattice units (FieldLumpAt's values), -1..1 */
static float FieldNoiseAt(float x, float y, int seed)
{
    float fx = floorf(x), fy = floorf(y), tx = x - fx, ty = y - fy;
    int gx = (int)fx + seed * 101, gy = (int)fy + seed * 57;
    float a = FieldLumpAt(gx, gy), b = FieldLumpAt(gx + 1, gy), c = FieldLumpAt(gx, gy + 1), d = FieldLumpAt(gx + 1, gy + 1);

    tx = tx * tx * (3.0f - 2.0f * tx);
    ty = ty * ty * (3.0f - 2.0f * ty);
    return (a + (b - a) * tx) + ((c + (d - c) * tx) - (a + (b - a) * tx)) * ty;
}

/*
 * Brennan 2026-11-26 22:09 (Route 118 north: the mountain "straight, uniform, bare cliff tiers stacked like rigid
 * stairs"; wanted "organic, irregular mountain contours - staggering ridge lines, varying ledge shapes"): on the rock
 * north of Route 118 (VoxelWorld_R118North) the field's height moves up or down by up to R118_JITTER levels, a value
 * that drifts every six cells or so - so each ledge's edge steps in and out along its length, ledges come one to
 * four cells deep, and now and then two meet in a taller cliff (R118FieldRate varies their spacing too). Not near
 * anything that is not that rock (the maps' edges, the river, the trees): gone within 3 cells of it, so the land
 * still meets those exactly. (Not the smooth lumps Brennan turned down at Lavaridge, 2026-11-19 "this wavy warping
 * is wrong": those moved the whole slope up to 2.5 levels in long waves.) WJPC_R118_NORTH_FLAT=1: none.
 */
#define R118_JITTER 0.9f
static bool BeltIsTree(int x, int y);
static bool BorderWaterLevel(int x, int y, float *level, float *shift);

/*
 * Brennan 2026-11-27 03:57 (#13 ideas, "show me pictures of your idea for those places and i will say yes or no";
 * Lavaridge: "the mountain that shows in the north still looks very blocky and to the left is waves of mountain that
 * is not natural forming" - "try also applying the route 118 fix to the lavaridge problem"): with WJPC_N13_IDEA=1 the
 * Route 118 north treatment - uneven ledges (R118FieldJitter, R118FieldRate) - on the mountains round Lavaridge, Mt.
 * Chimney and Jagged Pass as well: their belt within NATURAL_REACH cells of the map, fading out over the next
 * NATURAL_FADE; never in front of (south of) the map - the low ground the camera looks over stays as it is - fading
 * back in over NATURAL_FRONT_SIDE cells past its sides. 0..1 (0 everywhere with the switch off).
 */
enum { NATURAL_REACH = 22, NATURAL_FADE = 8, NATURAL_FRONT_SIDE = 6 };
static float NaturalZoneAxis(int vx, int vy, bool *beside);
static float NaturalZone(int vx, int vy)
{
    return NaturalZoneAxis(vx, vy, NULL);
}

/* (and *beside: TRUE where the nearest of those maps is beside the point - west or east of it, the slope climbing
 * across - rather than north or south, the slope climbing up the rows) */
static float NaturalZoneAxis(int vx, int vy, bool *beside)
{
    float best = 0.0f, bestD = 1e9f;

    if (!VoxelWorld_N13Idea())
        return 0.0f;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int ox, oy, ex, ey;
        float dx, dy, d, z;

        /* (Lavaridge 13, Mt. Chimney 136, Jagged Pass 292) */
        if (m == NULL || m->layout == NULL || m->indoor
         || (m->layoutId != 13 && m->layoutId != 136 && m->layoutId != 292))
            continue;
        ox = m->originX;
        oy = m->originY;
        ex = ox + m->width;
        ey = oy + m->height;
        dx = (float)(vx < ox ? ox - vx : vx > ex ? vx - ex : 0);
        dy = (float)(vy < oy ? oy - vy : vy > ey ? vy - ey : 0);
        d = sqrtf(dx * dx + dy * dy);
        if (d <= 0.0f)
            continue;   /* (on or in the map) */
        z = d <= (float)NATURAL_REACH ? 1.0f : d >= (float)(NATURAL_REACH + NATURAL_FADE) ? 0.0f
          : 1.0f - (d - (float)NATURAL_REACH) / (float)NATURAL_FADE;
        if (vy > ey - 1)
        {
            /* in front of it: none in its columns, back in over NATURAL_FRONT_SIDE cells past its sides; starting
             * over the two rows round its south edge */
            float fy = (float)(vy - (ey - 1)) / 2.0f, fx = 1.0f - dx / (float)NATURAL_FRONT_SIDE;

            fy = fy > 1.0f ? 1.0f : fy;
            fx = fx < 0.0f ? 0.0f : fx;
            z *= 1.0f - fy * fx;
        }
        best = z > best ? z : best;
        if (beside != NULL && d < bestD)
        {
            bestD = d;
            *beside = dx > dy;
        }
    }
    return best;
}

/* a cell the uneven ledges may lie on: belt land, no map, no water, no trees - north of Route 118 its rock alone
 * (r118Only: only that, as N82 had it) */
static bool NaturalRockCell(int x, int y, bool r118Only)
{
    float wl, ws;
    int part;

    if (VoxelWorld_GetInstanceAt(x, y) != NULL)
        return false;
    part = VoxelWorld_R118North(x, y, NULL, NULL);
    if (part != VOXEL_R118N_NONE)
        return part == VOXEL_R118N_ROCK;
    if (r118Only)
        return false;
    return BorderAt(x, y) && !BeltIsTree(x, y) && !BorderWaterLevel(x, y, &wl, &ws);
}

/* the placed map of a layout (NULL if none) */
static const VoxelMapInstance *PlacedLayout(int layoutId)
{
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        if (m != NULL && m->layout != NULL && !m->indoor && m->layoutId == layoutId)
            return m;
    }
    return NULL;
}

static bool EdgePointHeight(const VoxelMapInstance *m, int px, int py, float *h, float *s);

/*
 * Brennan 2026-11-27 04:40 / 04:48 (Lavaridge north, red box: "needs to flow seemlessly into the mountain to its
 * right ... if you zoom out the mountain is cut off. the left side of the mountain needs to step up to the top of the
 * mountain as if it were one full mountain till its peak"; his sketch: a slope climbing from the left all the way up
 * to the peak on the right): Route 112's mountain (its west edge 15-18 levels over its base, rows 7-20) stood as a
 * tall wall over the land west of it, which the caps from Lavaridge's and Route 113's low edges held down. West of
 * Route 112, from Route 113's south edge to Lavaridge's north edge, the land now stands at least at Route 112's
 * edge height in the same row, less a level every LAV_JOIN_RATE cells west of it: the peak's flank steps down
 * westward and its ledges wrap round it - one mountain. Route 112's own rows north of the peak are low (its path to
 * Route 113), so north of the peak the land stays low, as Route 112's own does. Only with Lavaridge and Route 112
 * placed as Hoenn places them (Route 112's row 40 Lavaridge's row 0). (WJPC_N13_IDEA=4 for now.)
 */
#define LAV_JOIN_RATE 4.0f
#define LAV_JOIN_REACH 44
static bool LavaridgeJoinFloor(int vx, int vy, float *floorOut)
{
    const VoxelMapInstance *lav, *r112;
    float e, es;

    if (VoxelWorld_N13Variant() != 4 || (lav = PlacedLayout(13)) == NULL || (r112 = PlacedLayout(28)) == NULL
     || r112->originX != lav->originX + lav->width || r112->originY + 40 != lav->originY)
        return false;
    if (vx >= r112->originX || vx < r112->originX - LAV_JOIN_REACH || vy < r112->originY || vy > lav->originY)
        return false;
    if (!EdgePointHeight(r112, r112->originX, vy, &e, &es))
        return false;
    /* (level with the edge for the first cell west of it - a quarter level down there left the terraced cell beside
     * Route 112 a whole level under its edge, a dark strip of its west wall along the join) */
    {
        float out = (float)(r112->originX - vx) - 1.0f;
        *floorOut = e - (out > 0.0f ? out : 0.0f) / LAV_JOIN_RATE;
    }
    return true;
}

/* how much of the ledges' jogs the join takes: none beside Route 112's edge, all three cells out */
static float LavaridgeJoinJog(int vx)
{
    const VoxelMapInstance *r112 = PlacedLayout(28);
    float f;

    if (r112 == NULL)
        return 1.0f;
    f = ((float)(r112->originX - vx) - 1.0f) / 3.0f;
    return f < 0.0f ? 0.0f : f > 1.0f ? 1.0f : f;
}

/*
 * Brennan 2026-11-27 04:40 (Lavaridge west, circled: "add more trees over here to make it more natural formating. west
 * side try adding a little pond with trees scattered around it, this may help tie the mountain together"): a small
 * pond on the mountain west of Lavaridge, LAV_POND_DX cells west of its west edge and LAV_POND_DY rows down from its
 * north edge: water (the General's, as Hoenn's ponds) in an uneven oval about 5 x 4 cells, a flat rim of ground round
 * it, the slope blending back in over the next cells; trees scattered round it (VoxelMesh_LedgeTree). Its level is
 * the land's at its middle. (WJPC_N13_IDEA=4 for now.)
 */
#define LAV_POND_DX 8
#define LAV_POND_DY 5
#define LAV_POND_RX 2.6f
#define LAV_POND_RY 2.0f
static bool LavaridgePondAt(float px, float py, float *rOut, float *level);
static VOXEL_TLS int sNoPond;
static void BeltFieldUncached(int vx, int vy, float *height, float *south);

/* the pond's middle (world cells), FALSE without it */
static bool LavaridgePondCentre(float *cx, float *cy)
{
    const VoxelMapInstance *lav;

    if (VoxelWorld_N13Variant() != 4 || (lav = PlacedLayout(13)) == NULL)
        return false;
    *cx = (float)(lav->originX - LAV_POND_DX) + 0.5f;
    *cy = (float)(lav->originY + LAV_POND_DY) + 0.5f;
    return true;
}

/* how far point (px, py) is from the pond's middle, in units of its (uneven) shore - under 1 is water - and the
 * pond's level (world) */
static bool LavaridgePondAt(float px, float py, float *rOut, float *level)
{
    static VOXEL_TLS unsigned sGen;
    static VOXEL_TLS float sLevel;
    float cx, cy, dx, dy, a, wob;

    if (!LavaridgePondCentre(&cx, &cy))
        return false;
    dx = (px - cx) / LAV_POND_RX;
    dy = (py - cy) / LAV_POND_RY;
    if (fabsf(dx) > 4.0f || fabsf(dy) > 4.0f)
        return false;
    a = atan2f(dy, dx);
    /* (uneven: the shore wanders by a fifth of the radius round it) */
    wob = 1.0f + 0.12f * sinf(2.0f * a + 0.7f) + 0.08f * sinf(3.0f * a + 2.1f);
    *rOut = sqrtf(dx * dx + dy * dy) / wob;
    if (sGen == 0 || sGen != VoxelWorld_CellGen())
    {
        float h, s;
        sNoPond = 1;
        BeltFieldUncached((int)floorf(cx), (int)floorf(cy), &h, &s);
        sNoPond = 0;
        sLevel = floorf(h + 0.5f);
        sGen = VoxelWorld_CellGen();
    }
    *level = sLevel;
    return true;
}

/* TRUE for a cell of the pond's water (its level, world) */
static bool LavaridgePondWater(int x, int y, float *level)
{
    float r;
    return LavaridgePondAt((float)x + 0.5f, (float)y + 0.5f, &r, level) && r < 1.0f;
}

/*
 * Brennan 2026-11-27 04:51 (Route 116, its red rock behind the woods - the far edge of the land in front of Lavaridge,
 * where the world puts Lavaridge north of Route 116: "B lets try this and see what it looks like" - B: "give the cliff
 * the same uneven ledges and scattered trees as the other spots, so it doesn't read as one straight wall"): in front of
 * a map whose belt is its drawing (Lavaridge) the land stands at its edge's height (nearDrawnSouth) right up to the
 * line where another map's land is the nearer - one straight wall down to that map's woods. Over the last
 * FAR_EDGE_BAND cells before that line (the line wandering by a few cells) it steps down to the land beyond, jogged as
 * the other spots (JogValue), trees scattered on its ledges (VoxelMesh_LedgeTree). 0 well inside, 1 at the line.
 * (WJPC_N13_IDEA=4 for now.)
 */
#define FAR_EDGE_BAND 10.0f
static float FarEdgeBand(int vx, int vy)
{
    float dDrawn = 1e9f, dOther = 1e9f, gap, t;
    bool southOfDrawn = false;

    if (VoxelWorld_N13Variant() != 4)
        return 0.0f;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int ox, oy;
        float qx, qy, d;

        if (m == NULL || m->layout == NULL || m->indoor)
            continue;
        ox = m->originX;
        oy = m->originY;
        qx = vx < ox ? (float)ox : vx > ox + m->width ? (float)(ox + m->width) : (float)vx;
        qy = vy < oy ? (float)oy : vy > oy + m->height ? (float)(oy + m->height) : (float)vy;
        d = sqrtf(((float)vx - qx) * ((float)vx - qx) + ((float)vy - qy) * ((float)vy - qy));
        if (VoxelRelief_Belt(m) != 0)
        {
            if (d < dDrawn)
            {
                dDrawn = d;
                southOfDrawn = vy >= oy + m->height;
            }
        }
        else
            dOther = d < dOther ? d : dOther;
    }
    if (!southOfDrawn || dOther >= 1e8f || dDrawn >= dOther + 3.0f)
        return 0.0f;
    gap = (dOther - dDrawn) + 2.5f * FieldNoiseAt((float)vx / 7.0f, (float)vy / 7.0f, 41);
    if (gap >= FAR_EDGE_BAND)
        return 0.0f;
    t = 1.0f - (gap > 0.0f ? gap : 0.0f) / FAR_EDGE_BAND;
    return t * t * (3.0f - 2.0f * t);
}

/*
 * Brennan 2026-11-27 04:47 (#13, the flat red plains in front of Mt. Chimney and Jagged Pass: "yes dont keep them
 * flat"): low rolling hills there - up to FRONT_HILLS levels, rounded mounds about ten cells across - starting
 * FRONT_HILLS_FROM rows south of the map's edge (the rows the camera looks over when the player stands at it stay
 * flat) and full by FRONT_HILLS_FULL rows; fading out over six cells past the map's sides. (WJPC_N13_IDEA=4 for now.)
 */
enum { FRONT_HILLS_FROM = 3, FRONT_HILLS_FULL = 8 };
#define FRONT_HILLS 3.0f
static float FrontHills(int vx, int vy)
{
    float best = 0.0f;

    if (VoxelWorld_N13Variant() != 4)
        return 0.0f;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int ox, ex, ey;
        float fy, fx, n;

        if (m == NULL || m->layout == NULL || m->indoor || (m->layoutId != 136 && m->layoutId != 292))
            continue;
        ox = m->originX;
        ex = ox + m->width;
        ey = m->originY + m->height;
        if (vy <= ey + FRONT_HILLS_FROM)
            continue;
        fy = (float)(vy - ey - FRONT_HILLS_FROM) / (float)(FRONT_HILLS_FULL - FRONT_HILLS_FROM);
        fy = fy > 1.0f ? 1.0f : fy;
        fx = vx < ox ? 1.0f - (float)(ox - vx) / 6.0f : vx > ex ? 1.0f - (float)(vx - ex) / 6.0f : 1.0f;
        if (fx <= 0.0f)
            continue;
        n = 0.65f * FieldNoiseAt((float)vx / 9.0f, (float)vy / 7.0f, 31) + 0.35f * FieldNoiseAt((float)vx / 4.5f, (float)vy / 3.5f, 37);
        n = (n + 0.35f) / 1.2f;
        n = n < 0.0f ? 0.0f : n;
        n = n * n * (3.0f - 2.0f * n);   /* (rounded tops, soft feet) */
        n *= FRONT_HILLS * fy * fx;
        best = n > best ? n : best;
    }
    return best;
}

/* the 2D maps' way of drawing a ledge's edge (WJPC_N13_IDEA 4, R118FieldJitter): straight for a few cells, then a
 * jog - a value held over a block 4-7 cells along the ledges (`beside`: they run north-south) and 3 across, the blocks'
 * ends staggered; -0.75..0.75 levels, a little smooth wobble on top */
static float JogValue(int vx, int vy, bool beside)
{
    int along = beside ? vy : vx, across = beside ? vx : vy;
    int band = (int)floorf((float)across / 3.0f);
    uint32_t hb = (uint32_t)band * 0x9E3779B1u ^ (beside ? 0x68E31DA4u : 0u);
    int shift = (int)((hb >> 7) % 7u), len = 4 + (int)((hb >> 13) % 4u);
    int blk = (int)floorf((float)(along + shift) / (float)len);
    uint32_t h = (uint32_t)blk * 0x85EBCA77u ^ (uint32_t)band * 0xC2B2AE3Du;

    h ^= h >> 15;
    h *= 0x2C1B3C6Du;
    h ^= h >> 12;
    return 0.75f * ((float)(h & 1023u) / 511.5f - 1.0f) + 0.25f * FieldNoiseAt((float)vx / 6.0f, (float)vy / 4.5f, 7);
}

static float R118FieldJitter(int vx, int vy)
{
    static int sOff = -1;
    int lx, ly, nearest = 3;
    bool r118;
    float zone;

    if (sOff < 0)
        sOff = getenv("WJPC_R118_NORTH_FLAT") != NULL;
    if (sOff)
        return 0.0f;
    r118 = VoxelWorld_R118North(vx, vy, &lx, &ly) != VOXEL_R118N_NONE;
    zone = r118 ? 1.0f : NaturalZone(vx, vy);
    if (zone <= 0.0f)
        return 0.0f;
    /* (the point's distance, in cells, to the nearest cell round it that is not the rock) */
    for (int dy = -3; dy <= 2; ++dy)
        for (int dx = -3; dx <= 2; ++dx)
        {
            int d = dx < 0 ? -dx - 1 : dx, e = dy < 0 ? -dy - 1 : dy;

            d = d > e ? d : e;
            if (d < nearest && !NaturalRockCell(vx + dx, vy + dy, r118))
                nearest = d;
        }
    if (nearest == 0)
        return 0.0f;
    /* (one smooth octave, a value every 6 cells across and 4.5 up the slope: it changes the height less than the
     * slope climbs, so the ledges step in and out without pits or lone spikes - a second, finer octave left
     * one-cell pits and spikes all over, 2026-11-27) */
    /* (idea 4: the 2D map's way - each ledge's edge straight for a few cells, then a jog: the height moves by a
     * value held over a block of 4-7 cells along the slope and 3 rows up it, the blocks' ends staggered row band by
     * row band, so the jogs never line up. North of Route 118 past the river, up Route 111's east side, too: there
     * the smooth wobble drew long wavy lines - the "waves" Brennan does not want - blended in over rows 52-64) */
    float stripW = 0.0f;
    if (r118 && VoxelWorld_N13Variant() == 4)
    {
        stripW = ((float)-ly - 52.0f) / 12.0f;
        stripW = stripW < 0.0f ? 0.0f : stripW > 1.0f ? 1.0f : stripW;
    }
    if ((!r118 || stripW > 0.0f) && VoxelWorld_N13Variant() == 4)
    {
        /* (the blocks lie along the ledges: along the rows north or south of the map, along the columns beside it -
         * across them, the jogs stood as slivers of wall down the slope west of Lavaridge; up Route 111's east side
         * the ledges run north-south) */
        bool beside = r118;
        if (!r118)
            NaturalZoneAxis(vx, vy, &beside);
        int along = beside ? vy : vx, across = beside ? vx : vy;
        int band = (int)floorf((float)across / 3.0f);
        uint32_t hb = (uint32_t)band * 0x9E3779B1u ^ (beside ? 0x68E31DA4u : 0u);
        int shift = (int)((hb >> 7) % 7u), len = 4 + (int)((hb >> 13) % 4u);
        int blk = (int)floorf((float)(along + shift) / (float)len);
        uint32_t h = (uint32_t)blk * 0x85EBCA77u ^ (uint32_t)band * 0xC2B2AE3Du;

        h ^= h >> 15;
        h *= 0x2C1B3C6Du;
        h ^= h >> 12;
        {
            float jog = zone * (float)nearest / 3.0f * (0.75f * ((float)(h & 1023u) / 511.5f - 1.0f)
                                                       + 0.25f * FieldNoiseAt((float)vx / 6.0f, (float)vy / 4.5f, 7));
            if (!r118)
                return jog;
            return jog * stripW + (1.0f - stripW) * R118_JITTER * (float)nearest / 3.0f
                 * FieldNoiseAt((float)vx / 6.0f, (float)vy / 4.5f, 7);
        }
    }
    return zone * (!r118 && VoxelWorld_N13Variant() == 2 ? 0.7f : R118_JITTER) * (float)nearest / 3.0f
         * FieldNoiseAt((float)vx / 6.0f, (float)vy / 4.5f, 7);
}

/* Brennan 2026-11-26 22:09 (Route 118 north, "varying ledge shapes"): the land there climbs a level every 1.1 to 2.9
 * cells (BELT_FIELD_RATE elsewhere: 2) - a value that drifts every 7 cells or so, so stretches of the slope are steep
 * (narrow ledges, near-cliffs) and others gentle (wide shelves), the ledges fanning in and out between. Back to 2 by
 * the river's north end (VoxelWorld_R118North). WJPC_R118_NORTH_FLAT=1: 2 everywhere. (WJPC_N13_IDEA: by the
 * strip's end, and round Lavaridge, Mt. Chimney and Jagged Pass by NaturalZone; a drawn belt's peak climbs at its own
 * rate times the same factor.) */
static float R118FieldRate(int vx, int vy)
{
    static int sOff = -1;
    int lx, ly;
    float fade;

    if (sOff < 0)
        sOff = getenv("WJPC_R118_NORTH_FLAT") != NULL;
    if (sOff)
        return (float)BELT_FIELD_RATE;
    if (VoxelWorld_R118North(vx, vy, &lx, &ly) != VOXEL_R118N_NONE)
        fade = VoxelWorld_R118NorthRateFade(ly);
    else
    {
        fade = NaturalZone(vx, vy);
        /* (idea 2: spurs and gullies down the slope - the rate varies mostly along it, every ~9 cells across;
         * idea 3: no varied rate, big shapes instead - BeltFieldUncached) */
        if (fade > 0.0f && VoxelWorld_N13Variant() == 2)
            return (float)BELT_FIELD_RATE + fade * 1.1f * (0.8f * FieldNoiseAt((float)vx / 9.0f, (float)vy / 16.0f, 19)
                                                           + 0.3f * FieldNoiseAt((float)vx / 4.0f, (float)vy / 6.0f, 23));
        if (VoxelWorld_N13Variant() == 3)
            fade = 0.0f;
    }
    if (fade <= 0.0f)
        return (float)BELT_FIELD_RATE;
    return (float)BELT_FIELD_RATE + fade * 0.9f * FieldNoiseAt((float)vx / 7.0f, (float)vy / 7.0f, 19);
}

static bool BorderWaterLevel(int x, int y, float *level, float *shift);
/* TRUE when a grid corner touches a wood cell of the belt and no belt water lies within 12 cells (see BeltField) */
static bool FieldCornerWood(int vx, int vy)
{
    bool wood = false;
    float wl, ws;

    for (int k = 0; k < 4 && !wood; ++k)
    {
        int cx = vx - 1 + (k & 1), cy = vy - 1 + (k >> 1);
        wood = VoxelWorld_GetInstanceAt(cx, cy) == NULL && BorderAt(cx, cy) && BeltIsTree(cx, cy);
    }
    if (!wood)
        return false;
    /* Project QA - Change 9 (Brennan, Route 120's west woods: "tree height here looks wrong", "tree line has a black
     * lined edge"): the woods near the belt's sea climbing was for Route 118's wooded hill, but every wood within 12
     * cells of any belt water climbed - Route 120's west woods (by its lakes) stood in rows of steps, the raised
     * floor's side a dark line along its edge. The climb is kept for woods near Route 118 only (within 24 cells of
     * it). WJPC_WOODS_CLIMB_BY_WATER=1: by any water, as before. */
    {
        static int sAny = -1;
        if (sAny < 0)
            sAny = getenv("WJPC_WOODS_CLIMB_BY_WATER") != NULL;
        const VoxelMapInstance *r118 = sAny ? NULL : PlacedLayout(34 /* LAYOUT_ROUTE118 */);
        if (!sAny && (r118 == NULL || vx < r118->originX - 24 || vx > r118->originX + r118->width + 24
                      || vy < r118->originY - 24 || vy > r118->originY + r118->height + 24))
            return true;
    }
    for (int dy = -12; dy <= 12; dy += 2)
        for (int dx = -12; dx <= 12; dx += 2)
            if (VoxelWorld_GetInstanceAt(vx + dx, vy + dy) == NULL && BorderAt(vx + dx, vy + dy)
             && BorderWaterLevel(vx + dx, vy + dy, &wl, &ws))
                return false;
    return true;
}

/* (Brennan 2026-11-20 20:15, belt stalls: BeltField walks every placed map for a point, and the belt asks it for the
 * same points many times - kept per point until the maps change, VoxelWorld_CellGen) */
/* a lattice point on map m's border (world, whole cells): its height and its way south, as BeltFieldUncached reads
 * them (the higher of the two cells meeting there) */
static bool EdgePointHeight(const VoxelMapInstance *m, int px, int py, float *h, float *s)
{
    int cx = px - (px >= m->originX + m->width ? 1 : 0), cy = py - (py >= m->originY + m->height ? 1 : 0);
    int gi = px - cx == 0 ? 0 : VOXEL_RELIEF_SIDE - 1, gj = py - cy == 0 ? 0 : VOXEL_RELIEF_SIDE - 1;
    const int16_t *g = VoxelRelief_Cell(m, cx, cy), *dg = VoxelRelief_Depth(m, cx, cy);
    float e;

    if (cx < m->originX || cy < m->originY || cx >= m->originX + m->width || cy >= m->originY + m->height)
        return false;
    e = VoxelRelief_Base(m) + (g != NULL ? g[gj * VOXEL_RELIEF_SIDE + gi] / 16.0f : 0.0f);
    if (gi == 0 && cx > m->originX)
    {
        const int16_t *g2 = VoxelRelief_Cell(m, cx - 1, cy);
        float e2 = VoxelRelief_Base(m) + (g2 != NULL ? g2[gj * VOXEL_RELIEF_SIDE + VOXEL_RELIEF_SIDE - 1] / 16.0f : 0.0f);
        e = e2 > e ? e2 : e;
    }
    if (gj == 0 && cy > m->originY)
    {
        const int16_t *g2 = VoxelRelief_Cell(m, cx, cy - 1);
        float e2 = VoxelRelief_Base(m) + (g2 != NULL ? g2[(VOXEL_RELIEF_SIDE - 1) * VOXEL_RELIEF_SIDE + gi] / 16.0f : 0.0f);
        e = e2 > e ? e2 : e;
    }
    *h = e;
    *s = VoxelRelief_Base(m) + (dg != NULL ? dg[gj * VOXEL_RELIEF_SIDE + gi] / 16.0f
                               : g != NULL ? g[gj * VOXEL_RELIEF_SIDE + gi] / 16.0f : 0.0f);
    return true;
}

enum { BELT_WOOD_EDGE_SPAN = 3 };
/* TRUE when the four cells round a grid point are all woods of the belt (no map, no water, no open field) */
static bool FieldPointDeepWood(int vx, int vy)
{
    for (int k = 0; k < 4; ++k)
    {
        int cx = vx - 1 + (k & 1), cy = vy - 1 + (k >> 1);
        if (VoxelWorld_GetInstanceAt(cx, cy) != NULL || !BorderAt(cx, cy) || !BeltIsTree(cx, cy))
            return false;
    }
    return true;
}

/* TRUE for a grid point on a map's edge whose cells off the map are all woods of the belt (two of them at least) */
static bool FieldPointEdgeWood(int vx, int vy)
{
    int woods = 0;
    for (int k = 0; k < 4; ++k)
    {
        int cx = vx - 1 + (k & 1), cy = vy - 1 + (k >> 1);
        if (VoxelWorld_GetInstanceAt(cx, cy) != NULL)
            continue;
        if (!BorderAt(cx, cy) || !BeltIsTree(cx, cy))
            return false;
        ++woods;
    }
    return woods >= 2;
}

static void BeltFieldUncached(int vx, int vy, float *height, float *south);
static void BeltFieldMemo(int vx, int vy, float *height, float *south);
/* Project QA Change 9 (Brennan 2026-12-12, the land south of Route 113 above Lavaridge, red box: "whole area needs
 * fixed, doubled trees, spikes mountains, not 3D trees"; the batch's ask "rock formations ... shoot into the sky"):
 * the belt's mountain there ended on the low ground in walls up to 17 levels high in one row (the blend of the maps'
 * peaks beside a flat fill at 0), and each ridge's end stood as a thin dark spike. No point of the field stands
 * more than BELT_MAX_RISE levels a cell over any point within BELT_RISE_REACH cells of it now: the mountain slopes
 * down to the plain instead. WJPC_BELT_SPIKES=1: as before. */
enum { BELT_RISE_REACH = 10 };
#define BELT_MAX_RISE 2.0f
static void BeltFieldCapped(int vx, int vy, float *height, float *south);
static void BeltField(int vx, int vy, float *height, float *south)
{
    /* (its own memo: the cap reads up to 441 points) */
    enum { N = 32768 };
    typedef struct { int x, y; unsigned gen; float h, s; } CapMemo;
    VOXEL_TLS_TABLE(CapMemo, sCap, N);
    unsigned gen = VoxelWorld_CellGen(), k = ((unsigned)vx * 83492791u) ^ ((unsigned)vy * 2654435761u);

    if (sCap == NULL)
    {
        BeltFieldCapped(vx, vy, height, south);
        return;
    }
    k = (k ^ (k >> 15)) & (N - 1);
    if (gen == 0 || sCap[k].gen != gen || sCap[k].x != vx || sCap[k].y != vy)
    {
        BeltFieldCapped(vx, vy, &sCap[k].h, &sCap[k].s);
        sCap[k].x = vx;
        sCap[k].y = vy;
        sCap[k].gen = gen;
    }
    *height = sCap[k].h;
    *south = sCap[k].s;
}

static void BeltFieldCapped(int vx, int vy, float *height, float *south)
{
    static int sOld = -1;
    float nh, ns, cap = 1e9f;
    if (sOld < 0)
        sOld = getenv("WJPC_BELT_SPIKES") != NULL;
    BeltFieldMemo(vx, vy, height, south);
    /* (three levels over the ground there, not over the world's zero: a map stands as high as the way to it asks, and trees north-west of
     * the Safari Zone's pond stood half a level lower on one way than on another - Change 14, the test at two levels) */
    if (sOld || *height - BeltBase(vx, vy) < 3.0f)
        return;
    /* (not within 4 cells of a map: there the field meets the map's own edge exactly - Lavaridge's terraces - and a
     * lowered point stood off it, a smeared face between them) */
    for (int dy = -4; dy <= 4; dy++)
        for (int dx = -4; dx <= 4; dx++)
            if (VoxelWorld_GetInstanceAt(vx - 1 + dx, vy - 1 + dy) != NULL)
                return;
    for (int dy = -BELT_RISE_REACH; dy <= BELT_RISE_REACH; dy++)
        for (int dx = -BELT_RISE_REACH; dx <= BELT_RISE_REACH; dx++)
        {
            if (dx == 0 && dy == 0)
                continue;
            BeltFieldMemo(vx + dx, vy + dy, &nh, &ns);
            const float c = nh + BELT_MAX_RISE * sqrtf((float)(dx * dx + dy * dy));
            cap = c < cap ? c : cap;
        }
    if (*height > cap)
    {
        const float d = *height - cap;
        *height -= d;
        *south -= d;
    }
}
static void BeltFieldMemo(int vx, int vy, float *height, float *south)
{
    enum { N = 32768 };
    typedef struct { int x, y; unsigned gen; float h, s; } FieldMemo;
    VOXEL_TLS_TABLE(FieldMemo, sMemo, N);
    unsigned gen = VoxelWorld_CellGen(), k = ((unsigned)vx * 73856093u) ^ ((unsigned)vy * 19349663u);

    if (sMemo == NULL)
    {
        BeltFieldUncached(vx, vy, height, south);
        return;
    }

    k = (k ^ (k >> 15)) & (N - 1);
    if (gen == 0 || sMemo[k].gen != gen || sMemo[k].x != vx || sMemo[k].y != vy)
    {
        BeltFieldUncached(vx, vy, &sMemo[k].h, &sMemo[k].s);
        sMemo[k].x = vx;
        sMemo[k].y = vy;
        sMemo[k].gen = gen;
    }
    *height = sMemo[k].h;
    *south = sMemo[k].s;
}
/* Brennan 2026-11-22 21:56 (Route 114's west: "diagonal stretched cliff ribbons ... extend the snowy mountain plateau
 * ... smoothly outward to the west at matching elevations"): the field is a blend of the maps' edges, so a fill set
 * level (flags flat) lay under it only where it stood trees. A field point whose four cells are all of one flat fill
 * (within FLAT_FILL_ROWS of the map, never on the map's edge) stands at the fill's top: the plateau runs on level.
 * WJPC_FLAT_FILL_FIELD_OFF=1: the blend, as before. */
static bool FlatFillPoint(int vx, int vy, float *height)
{
    static int sOff = -1;
    float sum = 0.0f;

    if (sOff < 0)
        sOff = getenv("WJPC_FLAT_FILL_FIELD_OFF") != NULL;
    if (sOff)
        return false;
    for (int k = 0; k < 4; ++k)
    {
        int cx = vx - 1 + (k & 1), cy = vy - 1 + (k >> 1), ex, ey, d;
        const VoxelMapInstance *ring;
        VoxelEdgeFill fill;

        if (VoxelWorld_GetInstanceAt(cx, cy) != NULL || (ring = VoxelWorld_BeltRing(cx, cy)) == NULL
         || !VoxelRelief_EdgeFillAt(ring, cx, cy, &fill) || !fill.flat || !fill.hasTop || fill.water)
            return false;
        ex = cx < ring->originX ? ring->originX - cx : cx >= ring->originX + ring->width ? cx - (ring->originX + ring->width - 1) : 0;
        ey = cy < ring->originY ? ring->originY - cy : cy >= ring->originY + ring->height ? cy - (ring->originY + ring->height - 1) : 0;
        d = ex > ey ? ex : ey;
        if (d > 24)
            return false;
        sum += VoxelRelief_Base(ring) + (float)fill.top / 16.0f - (float)VOXEL_BORDER_COURSES;
    }
    *height = sum / 4.0f;
    return true;
}

/* A belt cell of a flat fill near its map (FlatFillPoint's): its own top, world height. */
static bool FlatFillCell(int cx, int cy, float *height)
{
    const VoxelMapInstance *ring;
    VoxelEdgeFill fill;
    int ex, ey;

    if (VoxelWorld_GetInstanceAt(cx, cy) != NULL || (ring = VoxelWorld_BeltRing(cx, cy)) == NULL
     || !VoxelRelief_EdgeFillAt(ring, cx, cy, &fill) || !fill.flat || !fill.hasTop || fill.water)
        return false;
    ex = cx < ring->originX ? ring->originX - cx : cx >= ring->originX + ring->width ? cx - (ring->originX + ring->width - 1) : 0;
    ey = cy < ring->originY ? ring->originY - cy : cy >= ring->originY + ring->height ? cy - (ring->originY + ring->height - 1) : 0;
    if ((ex > ey ? ex : ey) > 24)
        return false;
    *height = VoxelRelief_Base(ring) + (float)fill.top / 16.0f - (float)VOXEL_BORDER_COURSES;
    return true;
}

/* Brennan 2026-11-23 12:18 (Route 114's west: "The slope mountain doesn't look natural it looks like it's falling
 * this needs to be horizontal"): where two flat fills of different heights meet, each cell keeps its own fill's top,
 * standing where a cell of that height stands (its way south its height, as the 2D map's rows), a wall of rock down
 * to the lower one - the field's one-cell ramp between them stood as a band of squeezed ledges. A lower cell with a
 * higher one south of it reaches under that one's edge (no hole behind the step). WJPC_FLAT_STEP_RAMP=1: the ramp,
 * as before. */
static bool FlatStepsOn(void)
{
    static int sOn = -1;
    if (sOn < 0)
        sOn = getenv("WJPC_FLAT_STEP_RAMP") == NULL;
    return sOn != 0;
}

/* Project QA Change 11 (Brennan, Change 9 Part 6: Underwater_Route125_02 #1 "all of this should be gone and only sloped
 * down to the depths like it shows at the end of the rocks", Underwater_Route129_01 #1 "all this should only ... continue
 * what is south of it"): under the sea the land past the map's edge climbed as the mountains round a town do - terraces
 * up over the sea floor. There it slopes down from the edge instead, a level a cell, to the depths eight levels under
 * the edge, and stays there. WJPC_UNDERWATER_BELT_UP=1: as before. */
extern const struct Tileset gTileset_Underwater;
static bool UnderwaterBeltPoint(int vx, int vy, float *height)
{
    static int sOld = -1;
    const VoxelMapInstance *m0 = VoxelWorld_Instance(0);
    float best = 1e9f, e = 0.0f;

    if (sOld < 0)
        sOld = getenv("WJPC_UNDERWATER_BELT_UP") != NULL;
    if (sOld || m0 == NULL || m0->secondaryTileset != &gTileset_Underwater)
        return false;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int ox, oy, cx, cy, gi, gj;
        float qx, qy, d;
        const int16_t *g;

        if (m == NULL || m->layout == NULL || m->indoor || m->secondaryTileset != &gTileset_Underwater)
            continue;
        ox = m->originX;
        oy = m->originY;
        qx = vx < ox ? (float)ox : vx > ox + m->width ? (float)(ox + m->width) : (float)vx;
        qy = vy < oy ? (float)oy : vy > oy + m->height ? (float)(oy + m->height) : (float)vy;
        d = sqrtf(((float)vx - qx) * ((float)vx - qx) + ((float)vy - qy) * ((float)vy - qy));
        if (d >= best)
            continue;
        cx = (int)qx - (qx >= (float)(ox + m->width) ? 1 : 0);
        cy = (int)qy - (qy >= (float)(oy + m->height) ? 1 : 0);
        gi = (int)((qx - (float)cx) * (VOXEL_RELIEF_SIDE - 1) + 0.5f);
        gj = (int)((qy - (float)cy) * (VOXEL_RELIEF_SIDE - 1) + 0.5f);
        g = VoxelRelief_Cell(m, cx, cy);
        best = d;
        e = VoxelRelief_Base(m) + (g != NULL ? g[gj * VOXEL_RELIEF_SIDE + gi] / 16.0f : 0.0f);
    }
    if (best > 1e8f)
        return false;
    *height = e - fminf(best, 8.0f);
    return true;
}

/* Project QA - Change 13 (Brennan, Change 12 Route 115 (00): "all this needs to be same height as the south"): north of
 * Route 115 the field fell away from its edge (80-96 px) to a level or two, a low shelf seen past the map's top. Up to
 * R115_NORTH_REACH rows north of its edge, over its own width, the field holds the edge's height: each vertex that of
 * the edge's lattice at its column (row 0's north edge). WJPC_R115_NORTH_OLD=1: as before. */
#define R115_NORTH_REACH 24
static bool R115NorthFlatPoint(int vx, int vy, float *height)
{
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_R115_NORTH_OLD") != NULL;
    if (sOld)
        return false;
    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        if (m == NULL || m->layout == NULL || m->layoutId != R115_LAYOUT)
            continue;
        if (vy > m->originY || vy < m->originY - R115_NORTH_REACH || vx < m->originX || vx > m->originX + m->width)
            return false;
        {
            const int cx = vx < m->originX + m->width ? vx : vx - 1;
            const int16_t *g = VoxelRelief_Cell(m, cx, m->originY);
            if (g == NULL)
                return false;
            *height = (cx == vx ? g[0] : g[VOXEL_RELIEF_SIDE - 1]) / 16.0f + VoxelRelief_Base(m);
            return true;
        }
    }
    return false;
}

/* Project QA Change 14 (Mt. Chimney's sides, carried on row by row as the map draws them, under the north's plateau): a point of the
 * field on the edge of squares carried out with --no-corner (VoxelEdgeFill.noCorner) stands as they do there, so the land past the
 * map's corner comes down to them - it stood at its own height, an open slot under it five squares long. */
static bool CarriedPoint(int vx, int vy, float *height, float *south)
{
    const int n = VOXEL_RELIEF_SIDE - 1;
    float h = 0.0f, s = 0.0f;
    int count = 0;

    for (int k = 0; k < 4; ++k)
    {
        const int cx = vx - 1 + (k & 1), cy = vy - 1 + (k >> 1);
        const int i = ((k >> 1) != 0 ? 0 : n) * VOXEL_RELIEF_SIDE + ((k & 1) != 0 ? 0 : n);
        int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], d[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
        const VoxelMapInstance *ring;
        VoxelEdgeFill fill;

        if (VoxelWorld_GetInstanceAt(cx, cy) != NULL)
            return false;   /* (on the map's own edge: that edge, as everywhere) */
        if ((ring = VoxelWorld_BeltRing(cx, cy)) == NULL || !VoxelRelief_EdgeFillAt(ring, cx, cy, &fill) || !fill.extrude
         || !fill.noCorner || fill.water || !VoxelRelief_CarriedCell(ring, cx, cy, &fill, g, d))
            continue;
        h += VoxelRelief_Base(ring) + g[i] / 16.0f;
        s += VoxelRelief_Base(ring) + d[i] / 16.0f;
        ++count;
    }
    if (count == 0)
        return false;
    *height = h / count;
    *south = s / count;
    return true;
}

static void BeltFieldUncached(int vx, int vy, float *height, float *south)
{
    if (CarriedPoint(vx, vy, height, south))
        return;
    if (UnderwaterBeltPoint(vx, vy, height))
    {
        *south = *height;
        return;
    }
    if (R115EastFlatPoint(vx, vy, height))
    {
        *south = *height;
        return;
    }
    if (R115NorthFlatPoint(vx, vy, height))
    {
        *south = *height;
        return;
    }
    if (FlatFillPoint(vx, vy, height))
    {
        *south = *height;
        return;
    }
    {
    /* blended over the maps by 1/d^3 (the nearest map's edge wins near it, exactly on it): the edge's height, its way
     * south, and whether the point is off a side the mountain climbs from (north, west, east) or in front (south);
     * then the climb, by the distance to the nearest map. One smooth function: no map's cone outgrowing another's
     * with distance, no cliff where a map drops out of reach (both made walls of columns, 2026-11-18). */
    float sumW = 0.0f, sumE = 0.0f, sumS = 0.0f, sumBack = 0.0f, dmin = 1e9f;
    float exactE = 0.0f, exactS = 0.0f, capMin = 1e9f, sumRise = 0.0f, nearE = 0.0f;
    bool nearSouth = false, nearDrawnSouth = false, nearDrawn = false;
    int nearLayout = -1;
    float capOther = 1e9f;
    float drawnPeak = -1e9f, lumpAdd = 0.0f;
    const float r118j = R118FieldJitter(vx, vy), r118rate = R118FieldRate(vx, vy);
    const float rateK = r118rate / (float)BELT_FIELD_RATE;   /* (1 but where the ledges are uneven) */
    const float natZone = VoxelWorld_R118North(vx, vy, NULL, NULL) == VOXEL_R118N_NONE ? NaturalZone(vx, vy) : 0.0f;
    float r118jUse = r118j;
    bool exact = false;

    for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
    {
        const VoxelMapInstance *m = VoxelWorld_Instance(i);
        int ox, oy, cx, cy, gi, gj;
        float qx, qy, dx, dy, d, e, sd, w;
        const int16_t *g, *dg;

        if (m == NULL || m->layout == NULL || m->indoor)
            continue;
        ox = m->originX;
        oy = m->originY;
        if (vx > ox && vx < ox + m->width && vy > oy && vy < oy + m->height)
            continue;
        qx = vx < ox ? (float)ox : vx > ox + m->width ? (float)(ox + m->width) : (float)vx;
        qy = vy < oy ? (float)oy : vy > oy + m->height ? (float)(oy + m->height) : (float)vy;
        dx = (float)vx - qx;
        dy = (float)vy - qy;
        d = sqrtf(dx * dx + dy * dy);
        cx = (int)qx - (qx >= (float)(ox + m->width) ? 1 : 0);
        cy = (int)qy - (qy >= (float)(oy + m->height) ? 1 : 0);
        gi = (int)((qx - (float)cx) * (VOXEL_RELIEF_SIDE - 1) + 0.5f);
        gj = (int)((qy - (float)cy) * (VOXEL_RELIEF_SIDE - 1) + 0.5f);
        g = VoxelRelief_Cell(m, cx, cy);
        dg = VoxelRelief_Depth(m, cx, cy);
        e = VoxelRelief_Base(m) + (g != NULL ? g[gj * VOXEL_RELIEF_SIDE + gi] / 16.0f : 0.0f);
        /* POL-56 (Brennan 2026-11-19 14:23, Route 120 south-west: a sky triangle at the map's south edge): a point
         * on the edge between two of the map's cells is either cell's corner; a step between them (a cut tile beside
         * the grass) put the field at the lower one and left the higher cell's corner over open sky. The higher of
         * the two. WJPC_FIELD_ONE_CELL=1: the one cell, as before. */
        if (getenv("WJPC_FIELD_ONE_CELL") == NULL)
        {
            int ax = gi == 0 && cx > ox ? cx - 1 : -1, ay = gj == 0 && cy > oy ? cy - 1 : -1;
            if (ax >= 0)
            {
                const int16_t *g2 = VoxelRelief_Cell(m, ax, cy);
                float e2 = VoxelRelief_Base(m) + (g2 != NULL ? g2[gj * VOXEL_RELIEF_SIDE + VOXEL_RELIEF_SIDE - 1] / 16.0f : 0.0f);
                e = e2 > e ? e2 : e;
            }
            if (ay >= 0)
            {
                const int16_t *g2 = VoxelRelief_Cell(m, cx, ay);
                float e2 = VoxelRelief_Base(m) + (g2 != NULL ? g2[(VOXEL_RELIEF_SIDE - 1) * VOXEL_RELIEF_SIDE + gi] / 16.0f : 0.0f);
                e = e2 > e ? e2 : e;
            }
        }
        sd = VoxelRelief_Base(m) + (dg != NULL ? dg[gj * VOXEL_RELIEF_SIDE + gi] / 16.0f
                                    : g != NULL ? g[gj * VOXEL_RELIEF_SIDE + gi] / 16.0f : 0.0f);
        /* Brennan 2026-11-21 23:06 (Route 117's north-west woods, behind the small rock mound at the map's north
         * edge: "it should just be trees no green tiles on the tops of the tree"): the field took the edge's height
         * straight across, so the mound's profile (1, 2, 2, 1 over four cells) ran north under the whole wood as a
         * ridge, its steps' grass showing between the crowns. Under a deep wood (the four cells round the point all
         * woods of the belt; on the edge itself, its cells off the map all woods) the field takes the LOWEST edge point within BELT_WOOD_EDGE_SPAN cells along that edge
         * (and its way south): a bump narrower than that ends at the map, a wider rise still carries on.
         * WJPC_WOOD_FIELD_EDGE_OLD=1: as before. */
        /* (north of the map only - the woods there are behind it, the ridge ran under them; beside its west edge
         * the lowered field opened a speck of sky between the crowns: Verdanturf, 2026-11-22) */
        if (getenv("WJPC_WOOD_FIELD_EDGE_OLD") == NULL && vy <= oy
         && (d >= 1.0f ? FieldPointDeepWood(vx, vy) : FieldPointEdgeWood(vx, vy)))
        {
            bool alongX = qy == (float)oy || qy == (float)(oy + m->height);
            float keepE = e, keepS = sd;

            for (int k = -BELT_WOOD_EDGE_SPAN; k <= BELT_WOOD_EDGE_SPAN; ++k)
            {
                int px = alongX ? (int)qx + k : (int)qx, py = alongX ? (int)qy : (int)qy + k;
                float pe, ps;

                if (k == 0 || px < ox || px > ox + m->width || py < oy || py > oy + m->height)
                    continue;
                if (EdgePointHeight(m, px, py, &pe, &ps) && pe < e)
                {
                    e = pe;
                    sd = ps;
                }
            }
            /* (on the edge itself only a bump of a whole level or more: there the map's rock face closes the step
             * down to the wood - EdgeOverBelt; a gentler rise stays met point by point) */
            if (d < 1.0f && keepE - e < 1.0f)
            {
                e = keepE;
                sd = keepS;
            }
        }
        /* Brennan 2026-11-21 17:25 (image 4, Route 112's south border: "stretched walls of rock and trees are
         * shooting straight up into the sky - level/clamp them flush with the surrounding terrain"): in front of a
         * map the land took its edge point by point - Route 112's south rows are rock ledges three levels over its
         * woods, and the woods reach the edge between them, so the land in front jumped with them (walls facing the
         * camera). In front of a map (not a drawn belt's; not under a wood - levelled, a step ran through Route
         * 120's) its edge counts as the LOWEST edge point within BELT_SOUTH_SPAN cells along it; the ledges end in
         * their own rock face (EdgeOverBelt). Fed into the blend with the other maps (Brennan 2026-11-22 01:12
         * "smooth those ones too, they are too dark": set outright, the land jumped where the nearest map changed -
         * a dark wall line toward the camera by Route 111). WJPC_FIELD_SOUTH_EDGE=1: as before. */
        {
            static int sSouthEdge = -1;
            if (sSouthEdge < 0)
                sSouthEdge = getenv("WJPC_FIELD_SOUTH_EDGE") != NULL;
            if (!sSouthEdge && d >= 1.0f && vy > oy + m->height && vx >= ox && vx <= ox + m->width
             && VoxelRelief_Belt(m) == 0 && !FieldCornerWood(vx, vy))
            {
                enum { BELT_SOUTH_SPAN = 8 };
                for (int k = -BELT_SOUTH_SPAN; k <= BELT_SOUTH_SPAN; ++k)
                {
                    float pe, ps;
                    int px = (int)qx + k;
                    if (k != 0 && px >= ox && px <= ox + m->width
                     && EdgePointHeight(m, px, oy + m->height, &pe, &ps) && pe < e)
                    {
                        e = pe;
                        sd = ps;
                    }
                }
            }
        }
        /* POL-46 (Brennan 2026-11-18, Lavaridge's north-east: "Option 2 (One cliff + ledges)"): no point climbs
         * faster than a level every BELT_FIELD_RATE cells from ANY map's edge - from the low town the ledges stay
         * two squares deep; where a high edge (Route 112's) stands over that, its edge's own cliff (EdgeOverBelt,
         * rock tiled a level a tile) makes up the rest. WJPC_FIELD_NO_CAP=1: off. */
        {
            float cap = e + d / (VoxelRelief_Belt(m) != 0 && vy < oy && vx >= ox - 6 && vx <= ox + m->width + 6
                                 && getenv("WJPC_PEAK_RATE2") == NULL ? (float)BELT_PEAK_RATE * rateK : r118rate);
            if (VoxelRelief_Belt(m) != 0)
                capMin = cap < capMin ? cap : capMin;
            else
                capOther = cap < capOther ? cap : capOther;
        }
        if (d < 1e-4f)
        {
            if (!exact || e > exactE)
            {
                exactE = e;
                exactS = sd;
            }
            exact = true;
            continue;
        }
        /* 1/d^2 (Brennan 19:18: Lavaridge's north-east "turns into a tall, flat vertical rock wall", Route 118's
         * mountain's west side "shoots straight up"): 1/d^3 handed one map's edge height to the next's in a few
         * cells - a tall stack of ledges; 1/d^2 spreads the change wider, the ledges deeper. WJPC_FIELD_W3=1: old */
        w = getenv("WJPC_FIELD_W3") != NULL ? 1.0f / (d * d * d) : 1.0f / (d * d);
        sumW += w;
        sumE += w * e;
        sumS += w * sd;
        sumBack += w * (vy >= oy + m->height ? 0.0f : 1.0f);
        /* POL-46 (Brennan 22:39, Lavaridge north: "Mirror/extend the stepped rocky mountain peak from the east side
         * across to the west side"): behind a map whose belt is its drawing (Lavaridge's rock) the mountain goes on
         * climbing, as Route 112's does east of it, to BELT_FIELD_PEAK levels; elsewhere BELT_FIELD_RISE (Route 118,
         * locked in 22:39, unchanged). Blended by the same weights, so no seam where one map's pull gives way. */
        sumRise += w * (float)(VoxelRelief_Belt(m) != 0 && getenv("WJPC_FIELD_NO_PEAK") == NULL ? BELT_FIELD_PEAK
                                                                                            : BELT_FIELD_RISE);
        /* the peak behind a drawn belt's map stands on its own, not halved by the blend with the map across the
         * belt from it (the bare benches north of Lavaridge, 22:39 picture: Route 111's south edge pulled it down) */
        if (VoxelRelief_Belt(m) != 0 && getenv("WJPC_FIELD_NO_PEAK") == NULL && !(vy >= oy + m->height))
        {
            /* (north of the map, a level every BELT_PEAK_RATE cells: drawn as far south as it is high, a level every 2
             * left one-row shelves - a grid of short walls - where Route 112's peak beside it has deeper ones) */
            float rate = (vy < oy && vx >= ox - 6 && vx <= ox + m->width + 6 && getenv("WJPC_PEAK_RATE2") == NULL
                       ? (float)BELT_PEAK_RATE : (float)BELT_FIELD_RATE) * rateK;
            /* (WJPC_N13_IDEA 4: beside the map too the peak climbs a level every BELT_PEAK_RATE cells - at 2, with
             * the ledges' jogs, the west of Lavaridge broke up into slivers - eased in with the zone) */
            if (VoxelWorld_N13Variant() == 4 && natZone > 0.0f && !(vy < oy && vx >= ox - 6 && vx <= ox + m->width + 6))
                rate = ((float)BELT_FIELD_RATE + ((float)BELT_PEAK_RATE - (float)BELT_FIELD_RATE) * natZone) * rateK;
            float r = d / rate, pk = e + (r < (float)BELT_FIELD_PEAK ? r : (float)BELT_FIELD_PEAK);
            /* Audit batch 2 (Route 113 / Fallarbor: one flat wall of rock 15 levels tall north of the maps; Route
             * 111's east side): the peak held its full height at ANY distance, so Route 111's (6 + 14 = 20) stood
             * over the whole north of the world, a cell from Route 113's edge at 5. Past its own climb (BELT_FIELD_PEAK
             * levels at its rate) it comes down again at the same rate - a ridge, not a plateau; Lavaridge's peak
             * (within that reach) is as it was. WJPC_PEAK_NO_REACH=1: as before. */
            if (getenv("WJPC_PEAK_NO_REACH") == NULL && d > (float)BELT_FIELD_PEAK * rate)
                pk -= (d - (float)BELT_FIELD_PEAK * rate) / rate;
            /* POL-46 (Brennan 23:49: the north-west "looks too uniform and blocky - like straight rows of identical
             * stair bricks"; wants "irregular rocky terrain relief, varied ledge step widths, and broken-up cliff
             * outcrops" as the north-east peak): north of the map a smooth lumpy relief (FieldLumps), faded in
             * over 4 rows from the edge and over 6 columns past its sides (the far-west bowl stays as it is) */
            if (vy < oy && getenv("WJPC_FIELD_LUMPS") != NULL)
            {
                float fy = (float)(oy - vy) / 4.0f, fx = 1.0f;
                if (vx < ox) fx = 1.0f - (float)(ox - vx) / 6.0f;
                if (vx > ox + m->width) fx = 1.0f - (float)(vx - ox - m->width) / 6.0f;
                fy = fy > 1.0f ? 1.0f : fy;
                fx = fx < 0.0f ? 0.0f : fx;
                lumpAdd = fx * fy * FieldLumps(vx, vy);
            }
            drawnPeak = pk > drawnPeak ? pk : drawnPeak;
        }
        if (d < dmin)
        {
            nearE = e;
            nearLayout = m->layoutId;
            nearSouth = vy >= oy + m->height && vx >= ox && vx <= ox + m->width;
            /* (Brennan 23:31: the south ridge "horizontally straight to the left edge": south of a drawn-belt map,
             * west and east of it too) */
            nearDrawnSouth = vy >= oy + m->height && VoxelRelief_Belt(m) != 0;
            nearDrawn = VoxelRelief_Belt(m) != 0;
        }
        dmin = d < dmin ? d : dmin;
    }
    /* POL-46 (Brennan 23:31: "mirror its stepped rock shape across to the left (north-west) half ... one huge,
     * continuous mountain (removing the flat bench wall in the middle)"): the other maps' caps held the peak behind
     * a drawn belt down to the low west edge of Route 112 beside it (the flat benches); where that peak stands, only
     * the drawn map's own cap holds. Exactly on a map's edge the field is still that edge. */
    /* (Audit batch 2: only where the drawn map is the nearest - north of Route 113, by Route 111's corner, Route
     * 113's own low edge holds the land down; WJPC_PEAK_NO_REACH=1: as before) */
    if (drawnPeak < -1e8f || getenv("WJPC_FIELD_PEAK_CAPPED") != NULL
     || (!nearDrawn && getenv("WJPC_PEAK_NO_REACH") == NULL))
        capMin = capOther < capMin ? capOther : capMin;
    if (getenv("WJPC_FIELD_NO_CAP") != NULL)
        capMin = 1e9f;
    if (exact)
    {
        *height = exactE < capMin ? exactE : capMin;
        *south = exactE <= capMin || getenv("WJPC_FIELD_SOUTH_OLD") != NULL ? exactS : *height;
        return;
    }
    if (sumW <= 0.0f)
    {
        *height = 0.0f;
        *south = 0.0f;
        return;
    }
    {
        float r = dmin / r118rate, rise = sumRise / sumW;
        /* Audit batch 1 (Brennan 2026-11-19: the woods round Littleroot, Oldale, Routes 101/102/104 climbing as tall
         * walls of crowns - "Keep woods flat"): a corner of a wood of the belt does not climb; the rock beside it
         * still does. Route 118's wooded hill by its river (Brennan's "Wooded hill", locked in) keeps climbing: a wood
         * within 12 cells of the belt's sea. WJPC_WOODS_CLIMB=1: woods climb everywhere. */
        bool woodFlat = getenv("WJPC_WOODS_CLIMB") == NULL && FieldCornerWood(vx, vy);
        if (woodFlat)
            rise = 0.0f;
        /* (Audit batch 2: nor up a drawn map's peak where that map is not the nearest - the woods north of Route 113
         * climbed Route 111's) */
        if (woodFlat && !nearDrawn && getenv("WJPC_PEAK_NO_REACH") == NULL)
            drawnPeak = -1e9f;
        /* (Brennan 2026-11-26 22:09, R118FieldJitter: where the climb is done - the mountain's flat top - the land
         * only rises with it, outcrops, never pits) */
        if (r118j < 0.0f && r >= rise)
            r118jUse = 0.0f;
        r = r < rise ? r : rise;
        *height = sumE / sumW + r * (sumBack / sumW);
        /* Project QA - Change 9 (Brennan, Route 120: "tree line has a black lined edge"): a flat wood's floor was the
         * blend of every map's edge, so beside a map it stood a little over that map's edge - its side a dark line
         * along the wood. Within 2 cells of the nearest map it is that map's edge height, easing to the blend by 10
         * cells. WJPC_WOOD_EDGE_BLEND=1: the blend, as before. */
        if (woodFlat && getenv("WJPC_WOOD_EDGE_BLEND") == NULL)
        {
            float f = (dmin - 2.0f) / 8.0f;
            f = f < 0.0f ? 0.0f : f > 1.0f ? 1.0f : f;
            *height = nearE + (*height - nearE) * f;
        }
        if (*height < drawnPeak)
            *height = drawnPeak;
        /* (on the land itself, whichever pull made it - added to the peak alone it changed nothing: the blend stood
         * over the peak there) */
        *height += lumpAdd;
        /* (and the drawn map's own cap with it: the peak there IS that cap - edge + d/2, rings of identical steps -
         * so the lumps were clipped flat again) */
        capMin += lumpAdd;
        /* (Brennan 2026-11-26 22:09: the rock north of Route 118, its ledges uneven - R118FieldJitter; the caps
         * with it, as the lumps above) */
        *height += r118jUse;
        capMin += r118jUse;
        /* (WJPC_N13_IDEA, round Lavaridge, Mt. Chimney and Jagged Pass - NaturalZone: idea 3, big rounded shapes -
         * peaks and saddles, +-4 levels every ~15 cells - coming in from 2 to 10 cells out; idea 2, the ledges in
         * pairs - a two-level cliff and a shelf twice as deep - from 2.5 cells out) */
        if (natZone > 0.0f && VoxelWorld_N13Variant() == 3)
        {
            float f = (dmin - 2.0f) / 8.0f, p;

            f = f < 0.0f ? 0.0f : f > 1.0f ? 1.0f : f;
            p = natZone * f * 4.0f * (0.75f * FieldNoiseAt((float)vx / 16.0f, (float)vy / 13.0f, 3)
                                      + 0.35f * FieldNoiseAt((float)vx / 7.0f, (float)vy / 6.0f, 5));
            *height += p;
            capMin += p;
        }
        if (natZone > 0.0f && VoxelWorld_N13Variant() == 2)
        {
            float baseL = floorf(nearE + 1e-4f), up = *height - baseL;

            if (up > 0.0f)
            {
                const float g = 2.0f;
                float k = floorf(up / g), fr = up - k * g, st, f = dmin / 2.5f;

                st = (fr - (g - 0.6f)) / 0.6f;
                st = k * g + g * (st < 0.0f ? 0.0f : st > 1.0f ? 1.0f : st);
                f = (f > 1.0f ? 1.0f : f) * natZone;
                *height = baseL + up + (st - up) * f;
                capMin += 0.6f * f;
            }
        }
        /* POL-46 (Brennan 22:39, Lavaridge's south: "Make the Top of the Bottom Mountain Flush & Level Across the
         * Whole Width"; a blue triangle under the red-roofed houses): in front of a map (south of it) the land
         * never dips under the map's edge - the blend with farther, lower maps took it to 5.9 under an edge of 6.0,
         * a whole level down in places (sawtooth steps, a gap). WJPC_FIELD_SOUTH_DIP=1: as before. */
        if (nearSouth && *height < nearE && getenv("WJPC_FIELD_SOUTH_DIP") == NULL)
            *height = nearE;
        if (nearDrawnSouth && getenv("WJPC_FIELD_SOUTH_DIP") == NULL)
        {
            /* (Brennan 2026-11-27 04:51, Route 116 "B": near where another map's land takes over, stepping down to it,
             * jogged - FarEdgeBand) */
            float band = FarEdgeBand(vx, vy);
            /* (toward the edges' blend without the climb - the land the woods beyond stand on) */
            *height = nearE + (sumE / sumW - nearE) * band;
            if (band > 0.0f)
                *height += band * JogValue(vx, vy, false);
        }
        /* (Brennan 2026-11-27 04:47: rolling hills in front of Mt. Chimney and Jagged Pass - FrontHills) */
        *height += FrontHills(vx, vy);
        /* Project QA Change 13 (Brennan 2026-12-17 15:44/15:55/16:24, Mt. Chimney: "north part looks way too low compared
         * to the rest of the south"; "still needs to be a mountain, needs to be going up from bottom to the top of the
         * mountain which the lava pool is the top, so the lowest sides should be the outer sides of the mountain flowing
         * upwards"; "do the blue box idea of the sloping for the steps"; north of the lava "needs to be raised so that it
         * doesnt have the angled portion"): the land behind a map climbs away from it, so round the summit it stood
         * higher than the crater - the crater sank in a bowl. Behind Mt. Chimney (north, west, east; not in front) the
         * land is the mountain's own flank: from every cell of its edge it steps DOWN a whole level every BELT_FIELD_RATE
         * cells (square distance - ledges that follow the edge, stepping in and out like the map's own ledges), the
         * highest of those wins; its top row counts at the rim's height all along (the lava reaches the map's north edge:
         * the rim closes it there). Down to the map's foot level; past 40 cells it climbs back to the belt's own land a
         * level every 3 cells. WJPC_SUMMIT_FALL_OFF=1: as before. */
        {
            const VoxelMapInstance *mc = getenv("WJPC_SUMMIT_FALL_OFF") == NULL ? PlacedLayout(136) : NULL;
            if (mc != NULL && vy < mc->originY + mc->height)
            {
                const int ox = mc->originX, oy = mc->originY, ex = ox + mc->width, ey = oy + mc->height;
                const int ddx = vx < ox ? ox - vx : vx > ex ? vx - ex : 0, ddy = vy < oy ? oy - vy : 0;
                const int ring = ddx > ddy ? ddx : ddy;
                if (ring > 0 && ring <= 100)
                {
                    const float base = VoxelRelief_Base(mc);
                    float rim = -1e9f, best = -1e9f;
                    for (int cx = ox; cx < ex; ++cx)
                    {
                        const int16_t *eg = VoxelRelief_Cell(mc, cx, oy);
                        if (eg != NULL && eg[12] / 16.0f > rim)
                            rim = eg[12] / 16.0f;
                    }
                    /* the top row (at the rim), then the two side columns at their own heights */
                    for (int side = 0; side < 3; ++side)
                    {
                        const int n = side == 0 ? mc->width : mc->height;
                        for (int k = 0; k < n; ++k)
                        {
                            const int cx = side == 0 ? ox + k : side == 1 ? ox : ex - 1, cy = side == 0 ? oy : oy + k;
                            /* (the vertex at the cell's far corner: a vertex on the edge line is 0 from the cell) */
                            const int dx = vx < cx ? cx - vx : vx > cx + 1 ? vx - cx - 1 : 0;
                            const int dy = vy < cy ? cy - vy : vy > cy + 1 ? vy - cy - 1 : 0;
                            const int d = dx > dy ? dx : dy;
                            float hc;
                            if (side == 0)
                                hc = rim;
                            else
                            {
                                const int16_t *eg = VoxelRelief_Cell(mc, cx, cy);
                                if (eg == NULL)
                                    continue;
                                hc = eg[12] / 16.0f;
                            }
                            hc = floorf(hc + 1e-3f) - (float)(d / BELT_FIELD_RATE);
                            if (hc > best)
                                best = hc;
                        }
                    }
                    (void)ey;
                    if (best > -1e8f)
                    {
                        const float foot = 0.0f;
                        float back = foot + (float)((ring > 40 ? ring - 40 : 0) / 3);
                        float h;
                        if (back > *height - base)
                            back = *height - base;
                        h = base + (best > foot ? best : foot);
                        if (base + back > h)
                            h = base + back;
                        *height = h;
                        capMin = capMin > h ? capMin : h;
                    }
                }
            }
        }
        {   /* (test aid: WJPC_FIELD_TRACE=X_Y: what made the land's height at that corner) */
            static int sOn = -1, sTX, sTY;
            if (sOn < 0)
                sOn = getenv("WJPC_FIELD_TRACE") != NULL && sscanf(getenv("WJPC_FIELD_TRACE"), "%d_%d", &sTX, &sTY) == 2;
            if (sOn && abs(vx - sTX) <= 1 && vy == sTY)
                fprintf(stderr, "FIELD %d %d: blend %.3f nearest edge %.3f (layout %d) at %.2f, rise %.3f x %.3f back %.3f -> %.3f, peak %.3f cap %.3f wood %d zone %.2f\n",
                        vx, vy, sumE / sumW, nearE, nearLayout, dmin, r, rise, sumBack / sumW, *height, drawnPeak, capMin, (int)woodFlat, natZone);
        }
        if (*height > capMin)
            *height = capMin;
        /* POL-46 (Brennan 2026-11-18 19:18: "Step the mountain down on BOTH sides toward the water"): within
         * BELT_FIELD_SHORE cells of the belt's sea the land comes down to it a level every BELT_FIELD_RATE cells - no
         * sheer wall from the hilltop into the water. WJPC_FIELD_NO_SHORE=1: off. */
        if (getenv("WJPC_FIELD_NO_SHORE") == NULL)
        {
            enum { BELT_FIELD_SHORE = 12 };  /* (5 levelled the land behind Route 118's river: "bring it back") */
            float best = 1e9f;
            for (int dy = -BELT_FIELD_SHORE; dy < BELT_FIELD_SHORE; ++dy)
                for (int dx = -BELT_FIELD_SHORE; dx < BELT_FIELD_SHORE; ++dx)
                {
                    int cx = vx + dx, cy = vy + dy;
                    float wl, ws, dd, cap;

                    if (VoxelWorld_GetInstanceAt(cx, cy) != NULL || !BorderAt(cx, cy) || !BorderWaterLevel(cx, cy, &wl, &ws))
                        continue;
                    /* the distance from the corner to the water cell's nearest point */
                    {
                        float qx = (float)vx < (float)cx ? (float)cx : (float)vx > (float)cx + 1.0f ? (float)cx + 1.0f : (float)vx;
                        float qy = (float)vy < (float)cy ? (float)cy : (float)vy > (float)cy + 1.0f ? (float)cy + 1.0f : (float)vy;
                        dd = sqrtf(((float)vx - qx) * ((float)vx - qx) + ((float)vy - qy) * ((float)vy - qy));
                    }
                    cap = BeltBase(cx, cy) + wl + dd / r118rate;
                    /* (north of Route 118 the ledges down to the river uneven too, none under the water's level) */
                    cap += r118jUse * (dd < 3.0f ? dd / 3.0f : 1.0f);
                    best = cap < best ? cap : best;
                }
            if (*height > best)
                *height = best;
        }
        /* (Brennan 2026-11-27 04:40/04:48: Lavaridge's north mountain steps up into Route 112's peak -
         * LavaridgeJoinFloor; its ledges jogged as the rest of the zone) */
        {
            float jf;
            if (LavaridgeJoinFloor(vx, vy, &jf))
            {
                jf += r118jUse * LavaridgeJoinJog(vx);
                if (*height < jf)
                    *height = jf;
            }
        }
        /* (and the pond west of Lavaridge, its water and rim flat, the slope blending back in round it -
         * LavaridgePondAt) */
        if (!sNoPond)
        {
            float pr, pl;
            if (LavaridgePondAt((float)vx, (float)vy, &pr, &pl) && pr < 2.6f)
            {
                float w = pr < 1.6f ? 1.0f : 1.0f - (pr - 1.6f) / 1.0f;
                *height = *height + (pl - *height) * w;
            }
        }
        /* the way south only where the belt meets a map (to meet its edge exactly), gone over BELT_FIELD_SOUTH cells:
         * a mountain drawn as far south as it is high stood rows away from where it is, over the belt's sea and
         * trees beside it (which lie at their own rows), and left a hole of sky where it should have been */
        if (getenv("WJPC_FIELD_SOUTH_OLD") != NULL)
        {
            float k = 1.0f - dmin / (float)BELT_FIELD_SOUTH;
            *south = k > 0.0f ? (sumS / sumW) * k : 0.0f;
        }
        else
        {
            /* POL-46 (Lavaridge's north-east, red box: the wall between the north mountain and Route 112's hill):
             * the field drawn as far south as it is high, as every point of a map's drawing is (Route 112's slope
             * climbs a level every 2 rows, so in the world it stands far south of its rows): with its own way south
             * the field met that slope a dozen levels apart at the same place - a wall. Now one rule for both, so
             * the field's ledges run on into the map's tiers. */
            *south = *height;
        }
    }
    }
}

typedef struct { float x, y, h, s; } FieldPt;   /* grid position (cells), field height, way south */

static bool FlatFillPoint(int vx, int vy, float *height);
static bool FlatFillCell(int cx, int cy, float *height);

/* A flat fill cell's corner (vx, vy), its top `top`: on the fill (FlatFillPoint) its own top, standing where a cell of
 * that height stands (*own); on a map's edge that map's ground at the corner in this cell's own row (or column) -
 * the field's one point there is the higher of the two map cells it touches across a step in the map's edge, and
 * the cell beside the lower one stood a sliver of ledges up to it (the "spikes" by Route 114's west cliff); else the
 * field's point. (Brennan 2026-11-23 12:18, FlatStepsOn) */
/* Brennan 2026-11-23 13:00 (Route 114's west by the river: "mountain overhang"): whether corner (vx, vy) of a flat
 * fill's cell (cx, cy) lies on a map's edge whose ground there stands well over the fill (*top: the fill's, world
 * height; *edge, *edgeS: the map's ground and its way south at the corner, in this cell's own row or column). */
static bool FlatEdgeRise(int cx, int cy, int vx, int vy, float *top, float *edge, float *edgeS)
{
    static int sRamp = -1;
    float px = (float)vx + (vx > cx ? 0.01f : -0.01f), py = (float)vy + (vy > cy ? -0.01f : 0.01f);
    float qx = (float)vx + (vx > cx ? -0.01f : 0.01f), qy = (float)vy + (vy > cy ? 0.01f : -0.01f);
    float fp;

    if (sRamp < 0)
        sRamp = getenv("WJPC_FLAT_EDGE_RAMP") != NULL;
    if (sRamp || !FlatFillCell(cx, cy, top) || FlatFillPoint(vx, vy, &fp))
        return false;
    /* (only beside a map's west or east edge, where the slant showed: by a north or south edge the ramp is the
     * map's own way south - a wall there opened slits of sky by Route 115's north, 2026-11-23) */
    if (VoxelWorld_GetInstanceAt(cx - 1, cy) == NULL && VoxelWorld_GetInstanceAt(cx + 1, cy) == NULL)
        return false;
    if (VoxelWorld_GetInstanceAt((int)floorf(px), (int)floorf(py)) != NULL)
        *edge = VoxelRelief_LiftAt(px, py), *edgeS = VoxelRelief_ShiftAt(px, py);
    else if (VoxelWorld_GetInstanceAt((int)floorf(qx), (int)floorf(qy)) != NULL)
        *edge = VoxelRelief_LiftAt(qx, qy), *edgeS = VoxelRelief_ShiftAt(qx, qy);
    else
        return false;
    /* (over it by more than a quarter level: the "overhang"; under it by more than a level - the river's bank - a
     * leaning ramp too; a half level under, the plateau's own lip over the route's ground, stays a gentle ramp).
     * Judged by every map cell at the corner, so the two fill cells sharing it agree (a crack between them else). */
    for (int dq = 0; dq < 4; ++dq)
    {
        float sx = (float)vx + ((dq & 1) ? 0.01f : -0.01f), sy = (float)vy + ((dq & 2) ? 0.01f : -0.01f), l;
        if (VoxelWorld_GetInstanceAt((int)floorf(sx), (int)floorf(sy)) == NULL)
            continue;
        l = VoxelRelief_LiftAt(sx, sy);
        if (l > *top + 0.25f || l < *top - 1.0f)
            return true;
    }
    return false;
}

static FieldPt FlatCellCorner(int cx, int cy, int vx, int vy, float top, bool *own)
{
    FieldPt p;
    float fh;
    float px = (float)vx + (vx > cx ? 0.01f : -0.01f), py = (float)vy + (vy > cy ? -0.01f : 0.01f);
    float qx = (float)vx + (vx > cx ? -0.01f : 0.01f), qy = (float)vy + (vy > cy ? 0.01f : -0.01f);

    p.x = (float)vx;
    p.y = (float)vy;
    BeltField(vx, vy, &p.h, &p.s);
    *own = false;
    if (FlatFillPoint(vx, vy, &fh))
    {
        p.h = p.s = top;
        *own = true;
        return p;
    }
    /* Brennan 2026-11-30 18:11 (Sky Pillar's rock south of the island, "make this rock bigger towards the south so it
     * looks natural"): a fill's side on the belt's sea (its four cells flat fills, the belt's sea, or a map's sea or ground at its top)
     * kept the field's point there, the sea's - the side cell a ramp, cut into a ledge at sea and a wall in the middle
     * of the rock, a trench down it and a corner of sky at its end. It keeps its own top to its side, and the wall to
     * the sea (its sides on what is not the field, below) closes it. WJPC_FLAT_SEA_SIDE_OLD=1: as before. */
    {
        static int sOld = -1;
        bool sea = false, ok = true;
        if (sOld < 0)
            sOld = getenv("WJPC_FLAT_SEA_SIDE_OLD") != NULL;
        for (int k = 0; !sOld && ok && k < 4; ++k)
        {
            int nx = vx - 1 + (k & 1), ny = vy - 1 + (k >> 1);
            float t, wl, ws;
            if (VoxelWorld_GetInstanceAt(nx, ny) != NULL)
            {
                /* (a map's cell at the corner: its sea or a cell a level or more under this top - a rock in the sea by it -
                 * or its ground at this top: Sky Pillar's rock running on from the map's bottom row; anything else keeps
                 * the map's edge as before) */
                float l = VoxelRelief_LiftAt((float)vx + (nx < vx ? -0.01f : 0.01f), (float)vy + (ny < vy ? -0.01f : 0.01f));
                ok = VoxelMesh_Classify(nx, ny) == VOXEL_SHAPE_WATER || fabsf(l - top) < 0.01f || l <= top - 0.99f;
            }
            else if (FlatFillCell(nx, ny, &t))
                (void)t;   /* (a fill of another height beside: each keeps its own, the step's wall between) */
            else if (BorderAt(nx, ny) && BorderWaterLevel(nx, ny, &wl, &ws))
                sea = true;
            else
                ok = false;
        }
        if (!sOld && ok && sea)
        {
            p.h = p.s = top;
            *own = true;
            return p;
        }
    }
    /* (only a cell by a step of the fills: elsewhere the map's edge and the field's point agree, and a corner moved off
     * that point opened sky between them - Route 114's west cliff, 2026-11-23) */
    {
        static const int kN[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
        bool step = false;
        for (int d = 0; d < 4 && !step; ++d)
        {
            float t;
            step = FlatFillCell(cx + kN[d][0], cy + kN[d][1], &t) && fabsf(t - top) > 0.01f;
        }
        if (!step)
            return p;
    }
    if (VoxelWorld_GetInstanceAt((int)floorf(px), (int)floorf(py)) != NULL)
        p.h = VoxelRelief_LiftAt(px, py), p.s = VoxelRelief_ShiftAt(px, py);
    else if (VoxelWorld_GetInstanceAt((int)floorf(qx), (int)floorf(qy)) != NULL)
        p.h = VoxelRelief_LiftAt(qx, qy), p.s = VoxelRelief_ShiftAt(qx, qy);
    return p;
}

static FieldPt FieldLerp(FieldPt a, FieldPt b, float level)
{
    float t = (level - a.h) / (b.h - a.h);
    FieldPt r = { a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, level, a.s + (b.s - a.s) * t };
    return r;
}

/* the part of a polygon with field height >= lo (keepAbove) or < hi (else): Sutherland-Hodgman on a plane */
static int FieldClip(const FieldPt *in, int n, FieldPt *out, float level, bool keepAbove)
{
    int m = 0;
    for (int i = 0; i < n; ++i)
    {
        FieldPt a = in[i], b = in[(i + 1) % n];
        bool ina = keepAbove ? a.h >= level : a.h < level;
        bool inb = keepAbove ? b.h >= level : b.h < level;
        if (ina)
            out[m++] = a;
        if (ina != inb)
            out[m++] = FieldLerp(a, b, level);
    }
    return m;
}

static void FieldTriangle(VoxelBuilder *b, int cellX, int cellY, FieldPt p0, FieldPt p1, FieldPt p2,
                          float tu0, float tv0, float tu1, float tv1, bool haveWall,
                          float wu0, float wv0, float wu1, float wv1)
{
    FieldPt tri[3] = { p0, p1, p2 };
    float lo = p0.h, hi = p0.h;

    for (int i = 1; i < 3; ++i)
    {
        lo = tri[i].h < lo ? tri[i].h : lo;
        hi = tri[i].h > hi ? tri[i].h : hi;
    }
    /* the ledges: each level's part, flat at that level */
    for (float k = floorf(lo); k <= floorf(hi); k += 1.0f)
    {
        FieldPt a[8], c[10];
        int n = FieldClip(tri, 3, a, k, true);
        n = FieldClip(a, n, c, k + 1.0f, false);
        if (n < 3)
            continue;
        for (int i = 1; i + 1 < n; ++i)
        {
            const FieldPt *q[3] = { &c[0], &c[i], &c[i + 1] };
            VoxelVertex v[3];
            for (int j = 0; j < 3; ++j)
            {
                v[j].x = q[j]->x;
                v[j].y = k;
                v[j].z = q[j]->y + q[j]->s;
                v[j].u = tu0 + (tu1 - tu0) * (q[j]->x - (float)cellX);
                v[j].v = tv0 + (tv1 - tv0) * (q[j]->y - (float)cellY);
                v[j].shade = SHADE_TOP;
            }
            /* wound to face up */
            VoxelBuilder_Tri(b, &v[0], &v[2], &v[1]);
        }
    }
    /* the walls: where the field crosses a whole level, a level of rock along the crossing */
    if (!haveWall)
        return;
    for (float k = floorf(lo) + 1.0f; k <= hi; k += 1.0f)
    {
        FieldPt cut[2];
        int n = 0;
        float gx, gy;

        for (int i = 0; i < 3 && n < 2; ++i)
        {
            FieldPt a = tri[i], c = tri[(i + 1) % 3];
            if ((a.h < k) != (c.h < k))
                cut[n++] = FieldLerp(a, c, k);
        }
        if (n < 2)
            continue;
        /* the downhill way (the wall faces it): the field's gradient on the triangle */
        {
            float ax = p1.x - p0.x, ay = p1.y - p0.y, ah = p1.h - p0.h;
            float bx = p2.x - p0.x, by = p2.y - p0.y, bh = p2.h - p0.h;
            float det = ax * by - ay * bx;
            if (fabsf(det) < 1e-6f)
                continue;
            gx = (ah * by - bh * ay) / det;
            gy = (bh * ax - ah * bx) / det;
        }
        {
            float ex = cut[1].x - cut[0].x, ey = cut[1].y - cut[0].y;
            /* the quad's face is (-ey, ex) for this order; it must face downhill, -grad */
            if (-ey * -gx + ex * -gy < 0.0f)
            {
                FieldPt t = cut[0];
                cut[0] = cut[1];
                cut[1] = t;
            }
        }
        {
            float nx = -(cut[1].y - cut[0].y), ny = cut[1].x - cut[0].x;
            float shade = fabsf(nx) > fabsf(ny) ? (nx < 0 ? SHADE_WEST : SHADE_EAST) : (ny > 0 ? SHADE_SOUTH : SHADE_NORTH);
            VoxelVertex q0 = { cut[0].x, k - 1.0f, cut[0].y + cut[0].s, wu0, wv1, shade };
            VoxelVertex q1 = { cut[1].x, k - 1.0f, cut[1].y + cut[1].s, wu1, wv1, shade };
            VoxelVertex q2 = { cut[1].x, k,        cut[1].y + cut[1].s, wu1, wv0, shade };
            VoxelVertex q3 = { cut[0].x, k,        cut[0].y + cut[0].s, wu0, wv0, shade };
            VoxelBuilder_Quad(b, &q0, &q1, &q2, &q3);
        }
    }
}

/* Brennan 2026-11-22 17:01/17:14 (Verdanturf's west woods: "There shouldn't be open grass/snow blocks sitting in the
 * middle of that forest corner ... Fill that entire red-box area with full-height 3D trees"): where the wood climbs, its
 * floor shows between the rows of crowns. The floor under a wood is the wood's own drawing (its crowns, the cell's
 * border metatile), so what shows between the trees is forest. (Since 2026-12-03 the ground again: WoodFloorTile.) */
/* Brennan 2026-11-22 13:39 (D2, Route 119 south of Fortree: "that row of 3D trees is flickering/strobing when
 * moving"; B4 the same on Route 119's middle-west terrace): the belt trees' ground squares (1/64 tile over their level)
 * and the wood's floor under them at that level fought in the depth buffer far from the camera - speckled dark feet
 * that change as the camera moves. Fixed by raising the squares (voxel_tree.c, 1/16); lowering the floor instead
 * opened sky at the horizon. WJPC_WOOD_FLOOR_DROP=x tiles: lower it anyway (test). */
/* the shade the floor under a wood is drawn in (the crowns' shade); the belt trees' trunk decals take it too
 * (voxel_tree.c EmitCell), so their roots and shadow ring don't stand out bright on the shaded floor */
float VoxelMesh_WoodFloorShade(void)
{
    static float sShade = -1.0f;
    if (sShade < 0.0f)
        sShade = getenv("WJPC_WOOD_FLOOR_SHADE") ? (float)atof(getenv("WJPC_WOOD_FLOOR_SHADE")) : 0.35f;
    return sShade;
}

static float WoodFloorDrop(void)
{
    static float sDrop = -1.0f;
    if (sDrop < 0.0f)
        sDrop = getenv("WJPC_WOOD_FLOOR_DROP") ? (float)atof(getenv("WJPC_WOOD_FLOOR_DROP")) : 0.0f;
    return sDrop;
}

bool VoxelMesh_BeltWater(int x, int y)
{
    float l, sh;
    return VoxelWorld_GetInstanceAt(x, y) == NULL && BorderAt(x, y) && BorderWaterLevel(x, y, &l, &sh);
}

/* Project QA (Brennan 2026-12-03 09:05, the picks page's B - the ground under the trees - for Littleroot, Rustboro,
 * Routes 116 and 121: "Ground is good."; his review 12-02: "the forest floor is all green this needs to be like the
 * snowed ground underneath it (regular ground when not in season)"): the floor under a wood is the ground under its
 * trees again (BeltTreeGround - snowy in winter), not the wood's own drawing (the 11-22 crowns).
 * WJPC_WOOD_FLOOR_CROWNS=1: the crowns' drawing, as 11-22 to 12-03. */
/* Project QA (Brennan 2026-12-03, the fixes page: "Looks like there is doubles ground midway up them north and
 * south", "Ground doubled", "Trees have weird shadows on them, they also need trunks"): seen between the rows of a
 * wood, its floor was lanes of ground half way up the trees - as the 11-26 "thin lanes of snow" (#26) - and the
 * trunk decals inside the wood dark wedges between the crowns. The ground only along the wood's edge now, where it
 * is seen in front of the trees (a cell with a cell round it that is not a tree's), the trunks with it; inside the
 * wood the crowns' drawing, as 11-26. A test for his pick (WJPC_WOOD_FLOOR_EDGE=1): where the wood's trees stand
 * apart (Route 103's north) its floor shows wide, and the crowns' drawing there is the green floor he didn't want. */
static bool WoodFloorEdgeOn(void)
{
    static int sOn = -1;
    if (sOn < 0)
        sOn = getenv("WJPC_WOOD_FLOOR_EDGE") != NULL;
    return sOn != 0;
}

/* a wood's cell with a cell round it that is not a tree's: its edge, where the ground is seen in front of the trees */
bool VoxelMesh_WoodEdgeAt(int x, int y)
{
    for (int dy = -1; dy <= 1; dy++)
        for (int dx = -1; dx <= 1; dx++)
            if ((dx || dy) && VoxelTree_PartAt(x + dx, y + dy) < 0)
                return true;
    return false;
}

bool VoxelMesh_WoodFloorGroundAt(int x, int y)
{
    if (getenv("WJPC_WOOD_FLOOR_CROWNS") != NULL)
        return false;
    return !WoodFloorEdgeOn() || VoxelMesh_WoodEdgeAt(x, y);
}

static int WoodFloorTile(int x, int y)
{
    static int sGrass = -1;
    if (sGrass < 0)
        sGrass = getenv("WJPC_WOOD_FLOOR_GRASS") != NULL || getenv("WJPC_WOOD_FLOOR_CROWNS") == NULL; /* (Change 9: ground) */
    if (R115EastNearMountain(x, y))
        return 0x264;
    return sGrass || VoxelMesh_R115EastBare(x, y) || R115EastArea(x, y, 45, 79) ? BeltTreeGround(x, y)
                                                                         : VoxelWorld_BorderMetatile(x, y);
}

/* Brennan 2026-11-26 19:29 (#26 of the 11-23 audit, "work on this": thin lanes of snow between the tree rows of the
 * woods in winter - north-east of Verdanturf, north of Route 103): the floor under a wood is the wood's own drawing
 * (above), and that drawing is the 2D tree - a round crown with the ground between the trees round it (the General's
 * palette 2, colours 12-15: teal in the drawing, snow in the winter palette, pale yellow in autumn). Between the 3D
 * trees that ground showed: in winter a white lane along every row of trees. The floor shows only the crown now: a
 * large tree's quarter (1D4/1D5/1DC/1DD) its eighth of the crown's middle (its 8x8 toward the tree's centre, all
 * leaves) laid over the cell - the four quarters of a tree together the crown's middle - and the small trees' canopy
 * (0C6/0C7) without its outer column each side (the only ground in it: single dots). Other drawings as they are.
 * WJPC_WOOD_FLOOR_WHOLE=1: the whole drawing, as before. */
static void WoodFloorCrownUV(int mt, float *u0, float *v0, float *u1, float *v1)
{
    static int sWhole = -1;
    float iu, iv, um, vm;
    int part;

    if (sWhole < 0)
        sWhole = getenv("WJPC_WOOD_FLOOR_WHOLE") != NULL;
    if (sWhole)
        return;
    switch (mt)
    {
    case 0x1D4: part = 0; break;
    case 0x1D5: part = 1; break;
    case 0x1DC: part = 2; break;
    case 0x1DD: part = 3; break;
    case 0x0C6: case 0x0C7:
        *u0 += 1.0f / (float)VOXEL_ATLAS_W;
        *u1 -= 1.0f / (float)VOXEL_ATLAS_W;
        return;
    default:
        return;
    }
    /* (the slot's own margin at its edges, VoxelAtlas_SlotUV, kept at the middle line too: its 16 texels less the
     * rect's size, halved) */
    iu = (16.0f / (float)VOXEL_ATLAS_W - (*u1 - *u0)) * 0.5f;
    iv = (16.0f / (float)VOXEL_ATLAS_H - (*v0 - *v1)) * 0.5f;
    um = (*u0 + *u1) * 0.5f;
    vm = (*v0 + *v1) * 0.5f;
    /* (the tree's north-west quarter, part 0: its south-east 8x8. u grows east; v falls going south) */
    if ((part & 1) == 0)
        *u0 = um + iu;
    else
        *u1 = um - iu;
    if ((part >> 1) == 0)
        *v0 = vm - iv;
    else
        *v1 = vm + iv;
}

/*
 * Project QA - Change 14 (Brennan 2026-12-18, on Change 13's crowns drawn on the steep floor of the woods past Routes 119,
 * 120 and 116: "do not fill the ground with 'drawn with the tree picture' it needs to be bare ground underneath all trees
 * through the region, it should not be a stretched tree picture at all", "incorrect needs to be 3D trees not picture of
 * trees filling in the space"): a wood's floor is its ground however steep it climbs, and every tree of the wood stands on
 * the climb (voxel_tree.c: none left out any more), so the bank is covered by real trees. Only beside a map's own cliff
 * (its rock face a cell or two west or east, on this row) the climb carries that rock on instead of a bright bank of
 * grass against it. TRUE with the drawing for a steep cell (`climb`: its rise, levels); FALSE: the wood's ground.
 * WJPC_WOOD_STEEP_CROWNS=1: the crowns, as Change 13.
 */
static bool WoodSteepUV(VoxelBuilder *b, int x, int y, float climb, float *u0, float *v0, float *u1, float *v1)
{
    static int sCrowns = -1, sRaw = -1;

    if (sCrowns < 0)
    {
        sCrowns = getenv("WJPC_WOOD_STEEP_CROWNS") != NULL;
        sRaw = getenv("WJPC_WOOD_STEEP_RAW") != NULL;
    }
    if (climb < 0.5f)
        return false;
    if (sCrowns)
    {
        const int mt = VoxelWorld_BorderMetatile(x, y);

        if ((mt != 0x1D4 && mt != 0x1D5 && mt != 0x1DC && mt != 0x1DD && mt != 0x0C6 && mt != 0x0C7)
         || !MetatileUV(b, mt, u0, v0, u1, v1))
            return false;
        WoodFloorCrownUV(mt, u0, v0, u1, v1);
        return true;
    }
    for (int d = 1; d <= 2; ++d)
        for (int side = -1; side <= 1; side += 2)
        {
            const int cx = x + side * d;
            const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(cx, y);
            const int16_t *r = inst != NULL ? VoxelRelief_Cell(inst, cx, y) : NULL;
            int lo = 1 << 20, hi = -(1 << 20);

            if (r == NULL || VoxelTree_PartAt(cx, y) >= 0)
                continue;
            for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
                lo = r[k] < lo ? r[k] : lo, hi = r[k] > hi ? r[k] : hi;
            /* (as the map itself draws it: where the 2D game paints a tree's crown over the rock, the map lays the rock alone -
             * its raw tile was a square with a picture of a crown on the ground, north of Route 117. WJPC_WOOD_STEEP_RAW=1:
             * the raw tile) */
            if (hi - lo >= 8 && (sRaw ? MetatileUV(b, VoxelWorld_GetMetatileId(cx, y), u0, v0, u1, v1)
                                      : VoxelMesh_TileUV(b, cx, y, u0, v0, u1, v1)))
            {
                if (getenv("WJPC_WOOD_STEEP_DUMP") != NULL) /* test aid */
                    fprintf(stderr, "WOODSTEEP %d %d takes %d,%d of layout %u: tile %03x\n", x, y, cx - inst->originX,
                            y - inst->originY, (unsigned)inst->layoutId, (unsigned)VoxelWorld_GetMetatileId(cx, y));
                return true;
            }
        }
    return false;
}

/* Project QA Change 14 (Brennan, the wood north of Fallarbor: "raised block of ground", and the dark slope under the
 * trees where the town's edge meets it; Route 101 and Littleroot: "line still persists"): the floor of a wood of the belt
 * at a corner on a map's edge. The field there is eased towards the land further along the edge (no more than a level a
 * square), so it dipped under a map edge that falls away a few squares on, and the wood's floor sloped down into the dark
 * with it. Where the trees stand about at the map's own height the floor meets the map's ground itself. False where open
 * land of the belt touches the corner too (that land's rule), or no map does. WJPC_WOOD_EDGE_FIELD=1: as before. */
static bool WoodEdgeCorner(int vx, int vy, float *h, float *south)
{
    static int sOff = -1;
    const int n = VOXEL_RELIEF_SIDE - 1;
    float lvl[4], lvlS[4], sum = 0.0f, sumS = 0.0f;
    int trees = 0, lvls = 0, maps = 0;

    if (sOff < 0)
        sOff = getenv("WJPC_WOOD_EDGE_FIELD") != NULL;
    if (sOff)
        return false;
    for (int q = 0; q < 4; ++q)
    {
        const int cx = vx - 1 + (q & 1), cy = vy - 1 + (q >> 1);
        const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(cx, cy);
        float e, es;

        if (inst != NULL)
        {
            const int k = (vy - cy) * n * VOXEL_RELIEF_SIDE + (vx - cx) * n;
            const int16_t *g = VoxelRelief_Cell(inst, cx, cy), *s = g != NULL ? VoxelRelief_Depth(inst, cx, cy) : NULL;
            const float base = VoxelRelief_Base(inst), v = base + (g != NULL ? g[k] / 16.0f : 0.0f);

            if (inst->indoor)
                return false;
            lvl[lvls] = v, lvlS[lvls++] = base + (s != NULL ? s[k] / 16.0f : 0.0f);
            ++maps;
        }
        else if (BorderAt(cx, cy) && BeltIsTree(cx, cy) && VoxelMesh_BorderLevel(cx, cy, &e, &es))
            sum += BeltBase(cx, cy) + e, sumS += BeltBase(cx, cy) + es, ++trees;
        else
        {
            /* (a cell carried out from the map's edge stands as the map does there: Route 116's rock carried on north,
             * its woods on top - a black gap ran between the two) */
            int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], s[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
            const int k = (vy - cy) * n * VOXEL_RELIEF_SIDE + (vx - cx) * n;
            float v;

            if (!VoxelMesh_ExtrudedLattice(cx, cy, g, s))
                return false;
            v = BeltBase(cx, cy) + g[k] / 16.0f;
            lvl[lvls] = v, lvlS[lvls++] = BeltBase(cx, cy) + s[k] / 16.0f;
        }
    }
    if (lvls == 0 || trees == 0)
        return false;
    /* (of two squares of different height the one nearer the trees' own level: the wood's floor climbed the back of
     * Route 117's rock mound as a yellow wedge - "2D tree still there". WJPC_WOOD_EDGE_HIGHEST=1: the higher) */
    static int sHighest = -1;
    int pick = 0;

    if (sHighest < 0)
        sHighest = getenv("WJPC_WOOD_EDGE_HIGHEST") != NULL;
    for (int i = 1; i < lvls; ++i)
        if (sHighest ? lvl[i] > lvl[pick] : fabsf(lvl[i] - sum / (float)trees) < fabsf(lvl[pick] - sum / (float)trees) - 0.001f)
            pick = i;
    /* Project QA Change 14 (Brennan, Safari Zone North's tree line: "the front of the trees are cut off and have the wrong
     * ground beneath them"): behind a rim that stands over the wood, north of it, the floor climbed to the rim in front of
     * the first row's trunks. It runs on level under the rim instead. WJPC_WOOD_BEHIND_RIM_UP=1: as before. */
    {
        static int sUp = -1;
        const float own = sum / (float)trees;

        if (sUp < 0)
            sUp = getenv("WJPC_WOOD_BEHIND_RIM_UP") != NULL;
        bool under = true;

        for (int i = 0; i < lvls; ++i)
            under = under && lvl[i] - own > 0.5f && lvl[i] - own < 8.0f;
        if (!sUp && under && maps > 0 && VoxelWorld_GetInstanceAt(vx - 1, vy - 1) == NULL && VoxelWorld_GetInstanceAt(vx, vy - 1) == NULL
         && (VoxelWorld_GetInstanceAt(vx - 1, vy) != NULL || VoxelWorld_GetInstanceAt(vx, vy) != NULL))
        {
            *h = own;
            *south = lvlS[pick];
            return true;
        }
    }
    if (fabsf(lvl[pick] - sum / (float)trees) > 1.01f)
    {
        /* (beside rock carried on past the edge that stands more than a level over it, the wood stays level too, against
         * the rock's own side - EmitExtrudedSides: its last trees climbed it, a bare strip behind them) */
        if (maps == 0 && lvl[pick] > sum / (float)trees && getenv("WJPC_WOOD_BEHIND_RIM_UP") == NULL)
        {
            *h = sum / (float)trees;
            *south = sumS / (float)trees;
            return true;
        }
        return false;
    }
    *h = lvl[pick];
    *south = lvlS[pick];
    return true;
}

/* (the same, "black tree edge line", "line still persists": the wood's shade began right at the map's edge, a dark band in
 * front of its first trees while their own squares of ground lay in the light. A corner with open ground within a square
 * of it is in the light; the shade begins behind the first row. WJPC_WOOD_EDGE_LIT_1=1: only on the edge, as before) */
static bool WoodEdgeLit(int vx, int vy)
{
    static int sOne = -1;

    if (sOne < 0)
        sOne = getenv("WJPC_WOOD_EDGE_LIT_1") != NULL;
    if (sOne)
        return false;
    for (int dy = -2; dy <= 1; ++dy)
        for (int dx = -2; dx <= 1; ++dx)
            if (VoxelWorld_GetInstanceAt(vx + dx, vy + dy) != NULL ? VoxelTree_PartAt(vx + dx, vy + dy) < 0
                                                                   : BorderAt(vx + dx, vy + dy) && !BeltIsTree(vx + dx, vy + dy))
                return true;
    return false;
}

/* Project QA - Change 14 (Brennan on Change 13's pictures, Littleroot: "tree line edge needs fixed", "Line by tree still
 * persists", Route 101: "line still persists"): the floor of a wood past a map's edge had the light of the map's ground
 * at its corners alone, straight on between them - the map's own squares take it every half square (every quarter on
 * heights), so with the trees' shadows falling between the corners the two met in a line down the whole tree line, with
 * Gamma's light most of all. Along a side that lies on a map's ground the floor takes the light at the very points
 * the map's square takes it; inside, the four sides' light runs into each other (a Coons patch: a side shared with the
 * wood's next square stays straight, so no line comes up there either). v: the square's corners (north-west,
 * north-east, south-west, south-east). WJPC_WOOD_EDGE_CORNERS=1: as before. */
static bool WoodSideOpen(int x, int y)
{
    return VoxelWorld_GetInstanceAt(x, y) != NULL;
}

/* (a corner of the cells' grid that a map's own ground touches) */
static bool WoodCornerOpen(int vx, int vy)
{
    return WoodSideOpen(vx - 1, vy - 1) || WoodSideOpen(vx, vy - 1) || WoodSideOpen(vx - 1, vy) || WoodSideOpen(vx, vy);
}

/* (raise: how far the point lies over the ground whose light it takes; least: the darkest it gets) */
static float EdgeLight(const VoxelBuilder *b, const VoxelVertex *v, float raise, float least)
{
    VoxelVertex p = *v;

    p.y -= raise;
    return fmaxf(VoxelLighting_VertexShade(b, &p), least);
}

static float WoodFloorLight(const VoxelBuilder *b, const VoxelVertex *v)
{
    return SHADE_TOP * EdgeLight(b, v, 0.0f, VoxelMesh_WoodFloorShade());
}

static VoxelVertex WoodFloorPoint(const VoxelVertex *v, float fx, float fy)
{
    VoxelVertex p;
#define BIL(f) ((v[0].f * (1.0f - fx) + v[1].f * fx) * (1.0f - fy) + (v[2].f * (1.0f - fx) + v[3].f * fx) * fy)
    p.x = BIL(x);
    p.y = BIL(y);
    p.z = BIL(z);
    p.u = BIL(u);
    p.v = BIL(v);
    p.shade = BIL(shade);
#undef BIL
    return p;
}

/* v's shades: the light at the corners, taken already. False (nothing laid): no side of it on open ground. */
static bool EmitEdgeLit(VoxelBuilder *b, const VoxelVertex *v, int x, int y, float raise, float least)
{
    static const int8_t kSide[4][4] = {{0, -1, 0, 1}, {0, 1, 2, 3}, {-1, 0, 0, 2}, {1, 0, 1, 3}};
    static int sCorners = -1;
    float side[4][5];
    bool any = false;

    if (sCorners < 0)
        sCorners = getenv("WJPC_WOOD_EDGE_CORNERS") != NULL;
    for (int s = 0; s < 4; ++s)
    {
        const VoxelVertex *p = &v[kSide[s][2]], *q = &v[kSide[s][3]];
        const int mx = x + kSide[s][0], my = y + kSide[s][1];

        for (int i = 0; i < 5; ++i)
            side[s][i] = p->shade + (q->shade - p->shade) * i / 4.0f;
        if (sCorners || !WoodSideOpen(mx, my))
            continue;
        any = true;
        {
            const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(mx, my);
            const bool quarters = VoxelRelief_Cell(inst, mx, my) != NULL;

            for (int i = quarters ? 1 : 2; i < 4; i += quarters ? 1 : 2)
            {
                VoxelVertex m = *p;
                m.x += (q->x - p->x) * i / 4.0f;
                m.y += (q->y - p->y) * i / 4.0f;
                m.z += (q->z - p->z) * i / 4.0f;
                side[s][i] = SHADE_TOP * EdgeLight(b, &m, raise, least);
            }
            if (!quarters)
                side[s][1] = 0.5f * (side[s][0] + side[s][2]), side[s][3] = 0.5f * (side[s][2] + side[s][4]);
        }
    }
    if (!any)
        return false;
    {
        VoxelVertex g[5][5];

        for (int r = 0; r < 5; ++r)
            for (int c = 0; c < 5; ++c)
            {
                const float fx = c / 4.0f, fy = r / 4.0f;

                g[r][c] = WoodFloorPoint(v, fx, fy);
                g[r][c].shade = fmaxf((1.0f - fy) * side[0][c] + fy * side[1][c] + (1.0f - fx) * side[2][r] + fx * side[3][r]
                                      - g[r][c].shade, SHADE_TOP * fminf(least, 0.2f));
            }
        for (int r = 0; r < 4; ++r)
            for (int c = 0; c < 4; ++c)
            {
                VoxelBuilder_Tri(b, &g[r][c], &g[r + 1][c + 1], &g[r][c + 1]);
                VoxelBuilder_Tri(b, &g[r][c], &g[r + 1][c], &g[r + 1][c + 1]);
            }
    }
    return true;
}

static void EmitWoodFloor(VoxelBuilder *b, const VoxelVertex *v, int x, int y)
{
    if (EmitEdgeLit(b, v, x, y, 0.0f, VoxelMesh_WoodFloorShade()))
        return;
    VoxelBuilder_Tri(b, &v[0], &v[3], &v[1]);
    VoxelBuilder_Tri(b, &v[0], &v[2], &v[3]);
}

/* A belt tree's own ground square (v: north-west, north-east, south-west, south-east; its trunk, roots and shadow ring
 * with the ground round them), `raise` over the wood's floor: it covers the floor, so beside a map it takes the same
 * light at the same points. */
void VoxelMesh_WoodSquare(VoxelBuilder *b, const VoxelVertex *v, int x, int y, float raise)
{
    if (b->lighting && getenv("WJPC_WOOD_EDGE_CORNERS") == NULL)
    {
        VoxelVertex w[4];
        bool any = false;

        for (int k = 0; k < 4; ++k)
        {
            /* (off the map's edge as its neighbours in the wood take it: at its own height) */
            const bool open = WoodCornerOpen(x + (k & 1), y + (k >> 1));

            w[k] = v[k];
            w[k].shade = SHADE_TOP * EdgeLight(b, &v[k], open ? raise : 0.0f, 0.0f);
            any = any || open;
        }
        if (any)
        {
            b->lighting = false;
            if (!EmitEdgeLit(b, w, x, y, raise, 0.0f))
                VoxelBuilder_Quad(b, &w[0], &w[1], &w[3], &w[2]);
            b->lighting = true;
            return;
        }
    }
    VoxelBuilder_Quad(b, &v[0], &v[1], &v[3], &v[2]);
}

static void EmitFieldCell(VoxelBuilder *b, int x, int y)
{
    FieldPt c[4];
    float tu0, tv0, tu1, tv1, wu0, wv0, wu1, wv1;
    const VoxelMapInstance *ring = VoxelWorld_BeltRing(x, y);
    int face = ring != NULL ? VoxelRelief_FaceTile(ring) : -1;
    bool wall;
    const float keepBase = b->base, keepLift = b->lift, keepShift = b->shift, keepStretch = b->stretchAdd;

    int top = R115EastNearMountain(x, y) ? 0x264 : BeltIsTree(x, y) ? WoodFloorTile(x, y) : BeltMetatileFor(x, y, y);

    /* POL-46 (Brennan 2026-11-19 00:12: "use the exact same rocky mountain block/voxel texture and relief as the
     * north-east mountain peak right next to it"): north of a map whose belt is its drawing (Lavaridge), the field
     * takes the rock of the nearest map beside it along the row (Route 112's peak): its top drawing and its cliff
     * face. WJPC_FIELD_OWN_ROCK=1: the cell's own. */
    if (!BeltIsTree(x, y) && getenv("WJPC_FIELD_OWN_ROCK") == NULL)
    {
        const VoxelMapInstance *drawnMap = NULL, *beside = NULL;
        int bestD = 1 << 30;
        for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
        {
            const VoxelMapInstance *m = VoxelWorld_Instance(i);
            if (m != NULL && m->layout != NULL && !m->indoor && VoxelRelief_Belt(m) != 0 && y < m->originY
             && y >= m->originY - 24 && x >= m->originX - 2 && x < m->originX + m->width + 2)
                drawnMap = m;
        }
        for (unsigned i = 0; drawnMap != NULL && i < VoxelWorld_InstanceCount(); ++i)
        {
            const VoxelMapInstance *m = VoxelWorld_Instance(i);
            int dx;
            if (m == NULL || m == drawnMap || m->layout == NULL || m->indoor || VoxelRelief_Belt(m) != 0
             || y < m->originY || y >= m->originY + m->height)
                continue;
            dx = x < m->originX ? m->originX - x : x >= m->originX + m->width ? x - (m->originX + m->width - 1) : 0;
            if (dx > 0 && dx < bestD && dx <= 24)
            {
                bestD = dx;
                beside = m;
            }
        }
        if (beside != NULL)
        {
            int t = BeltTopTile(beside), f = VoxelRelief_FaceTile(beside);
            if (t >= 0)
                top = t;
            if (f >= 0)
                face = f;
        }
    }
    /* (a wood's cell: the field under its trees, in its grass - BeltTreeGround) */
    if (getenv("WJPC_FIELD_NONE") != NULL)
        return;
    if (!MetatileUV(b, top, &tu0, &tv0, &tu1, &tv1)
     && !(BeltIsTree(x, y) && MetatileUV(b, top = BeltTreeGround(x, y), &tu0, &tv0, &tu1, &tv1)))
        return; /* (a wood's drawing not in this atlas: its grass, which is) */
    BeltTileSeen(BeltIsTree(x, y) ? "wood" : "field", ring, top);
    if (BeltIsTree(x, y))
        WoodFloorCrownUV(top, &tu0, &tv0, &tu1, &tv1); /* (#26: only the crowns, no ground between them) */
    /* Brennan 2026-11-21 23:06 (21q, Route 117's north-east corner: the small flat patch of rock at the foot of the
     * terraces, "Make it grass"): a ledge of the field lying flat and flush with the ground of a map beside it (the
     * field there at the map's edge height, no step) is that ground going on - it takes the map edge cell's drawing
     * (grass there), not the ring's rock. Not when that edge is trees or water. WJPC_FIELD_FLUSH_ROCK=1: as before. */
    if (!BeltIsTree(x, y) && getenv("WJPC_FIELD_FLUSH_ROCK") == NULL)
    {
        static const int kSide[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
        float h0, h1, h2, h3, s0;

        BeltField(x, y, &h0, &s0);
        BeltField(x + 1, y, &h1, &s0);
        BeltField(x, y + 1, &h2, &s0);
        BeltField(x + 1, y + 1, &h3, &s0);
        if (fabsf(h0 - h1) < 0.01f && fabsf(h0 - h2) < 0.01f && fabsf(h0 - h3) < 0.01f)
            for (int d = 0; d < 4; ++d)
            {
                int nx = x + kSide[d][0], ny = y + kSide[d][1], mt;
                const VoxelMapInstance *m = VoxelWorld_GetInstanceAt(nx, ny);
                float u0, v0, u1, v1;

                if (m == NULL || m->indoor || VoxelTree_PartAt(nx, ny) >= 0
                 || VoxelMesh_Classify(nx, ny) == VOXEL_SHAPE_WATER
                 || fabsf(VoxelRelief_LiftAt((float)nx + 0.5f, (float)ny + 0.5f) - h0) > 0.05f)
                    continue;
                mt = VoxelWorld_GetMetatileId(nx, ny);
                if (mt >= 0 && MetatileUV(b, mt, &u0, &v0, &u1, &v1))
                {
                    if (getenv("WJPC_FIELD_DUMP") != NULL)
                        fprintf(stderr, "FIELDFLUSH %d %d %03x -> %03x (map cell %d,%d)\n", x, y, top, mt, nx, ny);
                    top = mt;
                    tu0 = u0, tv0 = v0, tu1 = u1, tv1 = v1;
                    break;
                }
            }
    }
    wall = (face >= 0 && MetatileUV(b, face, &wu0, &wv0, &wu1, &wv1))
        || MetatileUV(b, BeltMetatileFor(x, y, y), &wu0, &wv0, &wu1, &wv1);
    /* Brennan 2026-11-22 01:19 (Route 112's south, 21u: the walls "textured with a bright red-and-white striped rock
     * texture that clashes ... Replace [it] with the exact earthy tan/brown rocky cliff texture shown inside the blue
     * box" - the level land in front): in front of a map (its first rows south of it) the field drops from the map's
     * edge to its level land, and those ledges were faced in the ring's cliff tile (Route 112's red stripes) over a
     * top of the border's rock. They are faced in their own top's drawing now: one rock. WJPC_FIELD_FRONT_FACE_OLD=1:
     * as before. */
    /* (not a flat fill's cell on the belt's sea - Sky Pillar's rock, Brennan 2026-11-30 18:11: its wall to the sea
     * is the map's own cliff face all along, as the island's are; the top's drawing on its first rows stood a seam of
     * two faces down its side. WJPC_FLAT_SEA_SIDE_OLD=1: as before.) */
    bool seaRock = false;
    if (getenv("WJPC_FLAT_SEA_SIDE_OLD") == NULL && !BeltIsTree(x, y))
    {
        float t, wl, ws;
        static const int kSea[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
        if (FlatFillCell(x, y, &t))
            for (int d = 0; d < 4 && !seaRock; ++d)
                seaRock = VoxelWorld_GetInstanceAt(x + kSea[d][0], y + kSea[d][1]) == NULL && BorderAt(x + kSea[d][0], y + kSea[d][1])
                       && BorderWaterLevel(x + kSea[d][0], y + kSea[d][1], &wl, &ws);
    }
    if (wall && !seaRock && getenv("WJPC_FIELD_FRONT_FACE_OLD") == NULL && !BeltIsTree(x, y))
    {
        bool front = false;
        for (unsigned i = 0; i < VoxelWorld_InstanceCount() && !front; ++i)
        {
            const VoxelMapInstance *m = VoxelWorld_Instance(i);
            front = m != NULL && m->layout != NULL && !m->indoor && VoxelRelief_Belt(m) == 0
                 && y >= m->originY + m->height && y < m->originY + m->height + 3
                 && x >= m->originX - 1 && x <= m->originX + m->width;
        }
        if (front)
        {
            wu0 = tu0, wv0 = tv0, wu1 = tu1, wv1 = tv1;
        }
    }
    for (int k = 0; k < 4; ++k)
    {
        int vx = x + (k & 1), vy = y + (k >> 1);
        c[k].x = (float)vx;
        c[k].y = (float)vy;
        BeltField(vx, vy, &c[k].h, &c[k].s);
    }
    /* a flat fill's cell where it meets another's of another height: its own top (FlatStepsOn, FlatCellCorner) */
    bool flatOwn[4] = { false, false, false, false };
    float ownTop = 0.0f;
    bool flatCell = FlatStepsOn() && !BeltIsTree(x, y) && FlatFillCell(x, y, &ownTop);
    if (flatCell)
        for (int k = 0; k < 4; ++k)
            c[k] = FlatCellCorner(x, y, x + (k & 1), y + (k >> 1), ownTop, &flatOwn[k]);
    /* Brennan 2026-11-23 13:00 (Route 114's west, by the river: "Looks to be some mountain overhang ... This needs
     * fixed"): where a map's ground at its edge stands well over the fill (Route 114's mountain corner, 7 levels down
     * to 4, over the plateau's 3.5), the field's one cell from the fill up to the map's edge was a steep ramp of
     * squeezed ledges leaning out over the plateau. The fill stays level to the map's edge, a wall of rock rising
     * there straight up to the map's ground (in this cell's own row). WJPC_FLAT_EDGE_RAMP=1: the ramp, as before. */
    bool edgeWall[4] = { false, false, false, false };
    float edgeTop[4] = { 0 }, edgeS[4] = { 0 };
    {
        static int sRamp = -1;
        if (sRamp < 0)
            sRamp = getenv("WJPC_FLAT_EDGE_RAMP") != NULL;
        /* (a wood's cell of the fill too: its floor - Route 114's west woods by the mountain corner) */
        float anyTop = ownTop;
        bool anyFlat = flatCell || (FlatStepsOn() && BeltIsTree(x, y) && FlatFillCell(x, y, &anyTop));
        if (anyFlat && !flatCell)
            ownTop = anyTop;
        for (int k = 0; anyFlat && !sRamp && k < 4; ++k)
        {
            float t;
            edgeTop[k] = -1e9f;
            if (FlatEdgeRise(x, y, x + (k & 1), y + (k >> 1), &t, &edgeTop[k], &edgeS[k]))
            {
                c[k].h = c[k].s = ownTop;
                edgeWall[k] = true;
            }
        }
        /* the wall on the side facing the map, where both its corners rose */
        {
            static const int kSide[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
            static const int kCorner[4][2] = { {1, 0}, {2, 3}, {0, 2}, {3, 1} };
            for (int d = 0; d < 4; ++d)
            {
                int ka = kCorner[d][0], ke = kCorner[d][1];
                if ((!edgeWall[ka] && !edgeWall[ke]) || VoxelWorld_GetInstanceAt(x + kSide[d][0], y + kSide[d][1]) == NULL)
                    continue;
                /* (a corner where the map and the fill nearly meet: the wall there from the map's ground to the field's
                 * point - or, with no map's ground found, closing to that point) */
                bool nearA = !edgeWall[ka] && edgeTop[ka] > -1e8f, nearE = !edgeWall[ke] && edgeTop[ke] > -1e8f;
                {
                    float shade = d == 0 ? SHADE_NORTH : d == 1 ? SHADE_SOUTH : d == 2 ? SHADE_WEST : SHADE_EAST;
                    float su0 = wall ? wu0 : tu0, sv0 = wall ? wv0 : tv0, su1 = wall ? wu1 : tu1, sv1 = wall ? wv1 : tv1;
                    float base0 = flatCell ? ownTop : ownTop - WoodFloorDrop();
                    float loA = edgeTop[ka] < base0 ? edgeTop[ka] : base0, hiA = edgeTop[ka] < base0 ? base0 : edgeTop[ka];
                    float loE = edgeTop[ke] < base0 ? edgeTop[ke] : base0, hiE = edgeTop[ke] < base0 ? base0 : edgeTop[ke];
                    if (!edgeWall[ka])
                        loA = nearA && edgeTop[ka] < c[ka].h ? edgeTop[ka] : c[ka].h, hiA = nearA && edgeTop[ka] > c[ka].h ? edgeTop[ka] : c[ka].h;
                    if (!edgeWall[ke])
                        loE = nearE && edgeTop[ke] < c[ke].h ? edgeTop[ke] : c[ke].h, hiE = nearE && edgeTop[ke] > c[ke].h ? edgeTop[ke] : c[ke].h;
                    /* (down to the map's lowest ground at each corner - a step in the map's own edge there, both of
                     * its sides: no slit of sky under the wall) */
                    for (int q = 0; q < 2; ++q)
                    {
                        FieldPt cp = q == 0 ? c[ka] : c[ke];
                        float *lo = q == 0 ? &loA : &loE;
                        for (int dq = 0; dq < 4; ++dq)
                        {
                            float sx = cp.x + ((dq & 1) ? 0.01f : -0.01f), sy = cp.y + ((dq & 2) ? 0.01f : -0.01f);
                            if (VoxelWorld_GetInstanceAt((int)floorf(sx), (int)floorf(sy)) != NULL)
                            {
                                float l = VoxelRelief_LiftAt(sx, sy);
                                if (l < *lo)
                                    *lo = l;
                            }
                        }
                    }
                    float bot = loA < loE ? loA : loE, topH = hiA > hiE ? hiA : hiE;
                    FieldPt a = c[ka], e = c[ke];
                    /* (each corner's wall from the lower side's point to the higher's, each where it stands: the
                     * map's ground at its own way south, the fill's at its own - a wall as the map's walls are) */
                    float slA = loA < (edgeWall[ka] ? (edgeTop[ka] < base0 ? edgeTop[ka] : ownTop) : (nearA && edgeTop[ka] < c[ka].h ? edgeTop[ka] : c[ka].h)) - 0.01f ? loA
                              : edgeWall[ka] ? (edgeTop[ka] < base0 ? edgeS[ka] : ownTop)
                              : nearA && edgeTop[ka] < c[ka].h ? edgeS[ka] : c[ka].s;
                    float shA = edgeWall[ka] ? (edgeTop[ka] < base0 ? ownTop : edgeS[ka])
                              : nearA && edgeTop[ka] > c[ka].h ? edgeS[ka] : c[ka].s;
                    float slE = loE < (edgeWall[ke] ? (edgeTop[ke] < base0 ? edgeTop[ke] : ownTop) : (nearE && edgeTop[ke] < c[ke].h ? edgeTop[ke] : c[ke].h)) - 0.01f ? loE
                              : edgeWall[ke] ? (edgeTop[ke] < base0 ? edgeS[ke] : ownTop)
                              : nearE && edgeTop[ke] < c[ke].h ? edgeS[ke] : c[ke].s;
                    float shE = edgeWall[ke] ? (edgeTop[ke] < base0 ? ownTop : edgeS[ke])
                              : nearE && edgeTop[ke] > c[ke].h ? edgeS[ke] : c[ke].s;
#define WALL_S(h, lo, hi, sl, sh) ((hi) - (lo) < 0.001f ? (sl) : (sl) + ((sh) - (sl)) * (((h) - (lo)) / ((hi) - (lo))))
                    /* (its foot an eighth of a level under the ground it meets, hidden: a 3-7 px speck of sky showed
                     * at the foot by Route 114's river bank, 2026-11-23) */
                    if (hiA - loA > 0.01f)
                        loA -= 0.125f;
                    if (hiE - loE > 0.01f)
                        loE -= 0.125f;
                    bot = loA < loE ? loA : loE;
                    /* (Change 14: its heights are the world's - over the cell's base as well it stood that much too high, a
                     * dark triangle in the crowns past Route 115's east edge where the map is reached from the north) */
                    b->base = b->lift = b->shift = b->stretchAdd = 0.0f;
                    for (float lo = bot; lo < topH - 0.01f; lo += 1.0f)
                    {
                        float hi = lo + 1.0f < topH ? lo + 1.0f : topH;
                        float a0 = lo < loA ? loA : lo > hiA ? hiA : lo, a1 = hi < loA ? loA : hi > hiA ? hiA : hi;
                        float e0 = lo < loE ? loE : lo > hiE ? hiE : lo, e1 = hi < loE ? loE : hi > hiE ? hiE : hi;
                        VoxelVertex q0 = { a.x, a0, a.y + WALL_S(a0, loA, hiA, slA, shA), su0, sv1, shade };
                        VoxelVertex q1 = { e.x, e0, e.y + WALL_S(e0, loE, hiE, slE, shE), su1, sv1, shade };
                        VoxelVertex q2 = { e.x, e1, e.y + WALL_S(e1, loE, hiE, slE, shE), su1, sv1 + (sv0 - sv1) * (e1 - e0), shade };
                        VoxelVertex q3 = { a.x, a1, a.y + WALL_S(a1, loA, hiA, slA, shA), su0, sv1 + (sv0 - sv1) * (a1 - a0), shade };
                        if (a1 - a0 < 0.001f && e1 - e0 < 0.001f)
                            continue;
                        VoxelBuilder_Quad(b, &q0, &q1, &q2, &q3);
                        VoxelBuilder_Quad(b, &q3, &q2, &q1, &q0);   /* (either way: it faces the camera from a side) */
                    }
                    b->base = keepBase;
                    b->lift = keepLift;
                    b->shift = keepShift;
                    b->stretchAdd = keepStretch;
#undef WALL_S
                    /* (its foot stands as far south as the map's ground is high: on the fill's ground of the rows
                     * south of this one) */
                }
            }
        }
    }
    {
        static int sDump = -1;
        if (sDump < 0)
            sDump = getenv("WJPC_FIELD_DUMP") != NULL ? 1 : 0;
        static const void *sLast0;
        if (sDump && VoxelWorld_Instance(0) != NULL && sLast0 != (const void *)VoxelWorld_Instance(0)->layout)
        {
            sLast0 = (const void *)VoxelWorld_Instance(0)->layout;
            for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
            {
                const VoxelMapInstance *m = VoxelWorld_Instance(i);
                if (m != NULL)
                    fprintf(stderr, "INST %u %p origin %d,%d size %dx%d indoor %d layout %p base %.2f\n", i, (const void *)m,
                            m->originX, m->originY, m->width, m->height, (int)m->indoor, (const void *)m->layout,
                            VoxelRelief_Base(m));
            }
            int gy0 = getenv("WJPC_GRID_Y0") ? atoi(getenv("WJPC_GRID_Y0")) : -16;
            int gx0 = getenv("WJPC_GRID_X0") ? atoi(getenv("WJPC_GRID_X0")) : -8;
            for (int vy = gy0; vy <= gy0 + 18; ++vy)
            {
                fprintf(stderr, "GRID %3d:", vy);
                for (int vx = gx0; vx <= gx0 + 36; ++vx)
                {
                    float fh, fs;
                    BeltField(vx, vy, &fh, &fs);
                    fprintf(stderr, " %4.1f", fh);
                }
                fprintf(stderr, "\n");
            }
        }
        if (sDump)
            fprintf(stderr, "FIELD %d %d  %.2f/%.2f %.2f/%.2f %.2f/%.2f %.2f/%.2f  ring=%p top %03x\n", x, y, c[0].h, c[0].s,
                    c[1].h, c[1].s, c[2].h, c[2].s, c[3].h, c[3].s, (const void *)ring, top);
    }
    /* world heights and ways south, as they are */
    b->base = 0.0f;
    b->lift = 0.0f;
    b->shift = 0.0f;
    b->stretchAdd = 0.0f;
    /* (Brennan 2026-11-27 04:40: the pond west of Lavaridge - LavaridgePondWater: a flat sheet of the General's water
     * at its level, drawn as far south as it is high as the land round it) */
    /* (its shore in quarter cells, round as the 2D maps' ponds' shores are drawn - whole cells made it a rectangle:
     * a cell all water is only water, one partly water keeps its ground and the water lies a hair over it) */
    {
        float pl, pr, pu0, pv0, pu1, pv1;
        if (LavaridgePondAt((float)x + 0.5f, (float)y + 0.5f, &pr, &pl) && pr < 1.7f
         && MetatileUV(b, 0x170, &pu0, &pv0, &pu1, &pv1))
        {
            bool wet[16], all = true, any = false;
            for (int q = 0; q < 16; ++q)
            {
                float r2, l2;
                wet[q] = LavaridgePondAt((float)x + ((float)(q & 3) + 0.5f) / 4.0f, (float)y + ((float)(q >> 2) + 0.5f) / 4.0f,
                                         &r2, &l2) && r2 < 1.0f;
                all = all && wet[q];
                any = any || wet[q];
            }
            for (int q = 0; q < 16 && any; ++q)
            {
                VoxelVertex v[4];
                if (!wet[q])
                    continue;
                for (int k = 0; k < 4; ++k)
                {
                    float fx = (float)((q & 3) + (k & 1)) / 4.0f, fy = (float)((q >> 2) + (k >> 1)) / 4.0f;
                    v[k].x = (float)x + fx;
                    v[k].y = pl + (all ? 0.0f : 0.02f);
                    v[k].z = (float)y + fy + pl;
                    v[k].u = pu0 + (pu1 - pu0) * fx;
                    v[k].v = pv0 + (pv1 - pv0) * fy;
                    v[k].shade = SHADE_TOP;
                }
                VoxelBuilder_Tri(b, &v[0], &v[3], &v[1]);
                VoxelBuilder_Tri(b, &v[0], &v[2], &v[3]);
            }
            if (all)
            {
                b->base = keepBase;
                b->lift = keepLift;
                b->shift = keepShift;
                b->stretchAdd = keepStretch;
                return;
            }
        }
    }
    /* Brennan 2026-11-22 13:37 (B2, Verdanturf's west woods: "grey/snow-covered cliff blocks are jutting straight
     * through the middle of the 3D trees"): under a wood climbing a slope the field's ledges stood as blocks of grass
     * between the crowns. Under a cell of the woods the field is laid as one
     * smooth slope (no ledges, no walls), in the crowns' shade; the trees on it hide it. WJPC_WOOD_FIELD_LEDGES=1: ledges, as before. */
    {
        static int sLedges = -1;
        if (sLedges < 0)
            sLedges = getenv("WJPC_WOOD_FIELD_LEDGES") != NULL;
        float lo = c[0].h, hi = c[0].h;
        for (int k = 1; k < 4; ++k)
            lo = c[k].h < lo ? c[k].h : lo, hi = c[k].h > hi ? c[k].h : hi;
        /* (not the trees along the river's west bank north of Route 118, VoxelWorld_R118North: a band beside the
         * rock's ledges - laid smooth, its edge left slits of sky along every ledge of the rock beside it, which is
         * stepped; it is stepped as the rock is, its trees on the ledges) */
        if (!sLedges && BeltIsTree(x, y) && VoxelWorld_R118North(x, y, NULL, NULL) != VOXEL_R118N_BANK)
        {
            VoxelVertex v[4];
            for (int k = 0; k < 4; ++k)
            {
                /* each corner through the trees' own levels round it (VoxelMesh_BorderLevel, over their base), so
                 * the trees stand on it - at the field's own height a tree on a ledge was buried to its crown */
                int vx = x + (k & 1), vy = y + (k >> 1), n = 0;
                float sh = 0.0f, ss = 0.0f;
                bool open = false;
                for (int q = 0; q < 4; ++q)
                {
                    int cx = vx - 1 + (q & 1), cy = vy - 1 + (q >> 1);
                    float e, es;
                    if (VoxelWorld_GetInstanceAt(cx, cy) == NULL && BorderAt(cx, cy) && BeltIsTree(cx, cy)
                     && VoxelMesh_BorderLevel(cx, cy, &e, &es))
                        sh += BeltBase(cx, cy) + e, ss += WoodSouthBase(cx, cy) + es, ++n;
                    else
                        open = true; /* the wood's edge: the field's own height there, which its neighbour meets */
                }
                if (n > 0 && !open)
                    c[k].h = sh / (float)n, c[k].s = ss / (float)n;
                else if (n > 0)
                {
                    float eh, es2;
                    if (WoodEdgeCorner(vx, vy, &eh, &es2))
                        c[k].h = eh, c[k].s = es2;
                }
                if (edgeWall[k])
                    c[k].h = c[k].s = ownTop;   /* (the fill level to the map's edge: the wall above) */
                v[k].x = c[k].x;
                v[k].y = c[k].h - WoodFloorDrop();
                v[k].z = c[k].y + c[k].s;
                v[k].u = k & 1 ? tu1 : tu0;
                v[k].v = k >> 1 ? tv1 : tv0;
                {
                    static float sShade = -1.0f;
                    if (sShade < 0.0f)
                        sShade = getenv("WJPC_WOOD_FLOOR_SHADE") ? (float)atof(getenv("WJPC_WOOD_FLOOR_SHADE")) : 0.35f;
                    v[k].shade = SHADE_TOP * sShade; /* the wood's floor, in the crowns' shade */
                    /* (Change 13, as the belt's woods: a corner out where the wood meets open ground is in that
                     * ground's light, the shade running from it under the crowns - no dark line along the tree line.
                     * WJPC_BELT_WOOD_EDGE_DARK=1: as before) */
                    if ((open || WoodEdgeLit(vx, vy)) && getenv("WJPC_BELT_WOOD_EDGE_DARK") == NULL)
                        v[k].shade = getenv("WJPC_WOOD_EDGE_CORNERS") != NULL ? SHADE_TOP : WoodFloorLight(b, &v[k]);
                }
            }
            {
                float cu0, cv0, cu1, cv1;
                float ylo = fminf(fminf(v[0].y, v[1].y), fminf(v[2].y, v[3].y));
                float yhi = fmaxf(fmaxf(v[0].y, v[1].y), fmaxf(v[2].y, v[3].y));

                if (WoodSteepUV(b, x, y, yhi - ylo, &cu0, &cv0, &cu1, &cv1))
                    for (int k = 0; k < 4; ++k)
                    {
                        v[k].u = k & 1 ? cu1 : cu0;
                        v[k].v = k >> 1 ? cv1 : cv0;
                    }
            }
            EmitWoodFloor(b, v, x, y);
            b->base = keepBase;
            b->lift = keepLift;
            b->shift = keepShift;
            b->stretchAdd = keepStretch;
            return;
        }
    }
    /* the diagonal along the corner that differs most from the others' mean - the chamfer runs across a turn */
    if (fabsf(c[0].h - c[3].h) <= fabsf(c[1].h - c[2].h))
    {
        FieldTriangle(b, x, y, c[0], c[1], c[3], tu0, tv0, tu1, tv1, wall, wu0, wv0, wu1, wv1);
        FieldTriangle(b, x, y, c[0], c[3], c[2], tu0, tv0, tu1, tv1, wall, wu0, wv0, wu1, wv1);
    }
    else
    {
        FieldTriangle(b, x, y, c[0], c[1], c[2], tu0, tv0, tu1, tv1, wall, wu0, wv0, wu1, wv1);
        FieldTriangle(b, x, y, c[1], c[3], c[2], tu0, tv0, tu1, tv1, wall, wu0, wv0, wu1, wv1);
    }
    /* the step down to a lower flat fill beside it: a wall of rock from that fill's ground up to this one's, where a
     * cell of this height stands, and the lower land's ground on from its own edge to the wall's foot (the higher
     * land stands further south by its height: behind a step facing away a strip of the lower land shows, under one
     * facing the camera it is hidden). Each side corner: the lower cell's point there (lo) and this one's (hi). */
    if (flatCell)
    {
        static const int kStepSide[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
        static const int kStepCorner[4][2] = { {1, 0}, {2, 3}, {0, 2}, {3, 1} };
        for (int d = 0; d < 4; ++d)
        {
            float nTop;
            int nx = x + kStepSide[d][0], ny = y + kStepSide[d][1];
            int ka = kStepCorner[d][0], ke = kStepCorner[d][1];
            bool oa, oe;
            FieldPt ha = c[ka], he = c[ke], la, le;
            if ((!flatOwn[ka] && !flatOwn[ke]) || BeltIsTree(nx, ny) || !FlatFillCell(nx, ny, &nTop) || nTop >= ownTop - 0.01f)
                continue;
            la = FlatCellCorner(nx, ny, (int)ha.x, (int)ha.y, nTop, &oa);
            le = FlatCellCorner(nx, ny, (int)he.x, (int)he.y, nTop, &oe);
            if (la.h > ha.h) la.h = ha.h;
            if (le.h > he.h) le.h = he.h;
            {
                float shade = d == 0 ? SHADE_NORTH : d == 1 ? SHADE_SOUTH : d == 2 ? SHADE_WEST : SHADE_EAST;
                float su0 = wall ? wu0 : tu0, sv0 = wall ? wv0 : tv0, su1 = wall ? wu1 : tu1, sv1 = wall ? wv1 : tv1;
                float bottom = la.h < le.h ? la.h : le.h, topH = ha.h > he.h ? ha.h : he.h;
                /* the wall, a course at a time, at this cell's corners (each corner clamped to its own lo..hi) */
                for (float lo = bottom; lo < topH - 0.01f; lo += 1.0f)
                {
                    float hi = lo + 1.0f < topH ? lo + 1.0f : topH;
                    float a0 = lo < la.h ? la.h : lo > ha.h ? ha.h : lo, a1 = hi < la.h ? la.h : hi > ha.h ? ha.h : hi;
                    float e0 = lo < le.h ? le.h : lo > he.h ? he.h : lo, e1 = hi < le.h ? le.h : hi > he.h ? he.h : hi;
                    if (a1 - a0 < 0.001f && e1 - e0 < 0.001f)
                        continue;
                    {
                        VoxelVertex q0 = { ha.x, a0, ha.y + ha.s, su0, sv1, shade };
                        VoxelVertex q1 = { he.x, e0, he.y + he.s, su1, sv1, shade };
                        VoxelVertex q2 = { he.x, e1, he.y + he.s, su1, sv1 + (sv0 - sv1) * (e1 - e0), shade };
                        VoxelVertex q3 = { ha.x, a1, ha.y + ha.s, su0, sv1 + (sv0 - sv1) * (a1 - a0), shade };
                        VoxelBuilder_Quad(b, &q0, &q1, &q2, &q3);
                    }
                }
                /* the lower land's strip from its edge to the wall's foot (north or south sides), a cell at a time */
                if (d <= 1)
                {
                    float za0 = la.y + la.s, za1 = ha.y + ha.s, ze0 = le.y + le.s, ze1 = he.y + he.s;
                    float len = fabsf(za1 - za0) > fabsf(ze1 - ze0) ? fabsf(za1 - za0) : fabsf(ze1 - ze0);
                    int steps = (int)ceilf(len - 0.01f);
                    for (int st = 0; st < steps; ++st)
                    {
                        float t0 = (float)st / (float)steps, t1 = (float)(st + 1) / (float)steps;
                        float va = tv0 + (tv1 - tv0) * (len / (float)steps);
                        VoxelVertex f0 = { ha.x, la.h, za0 + (za1 - za0) * t0, tu0, tv0, SHADE_TOP };
                        VoxelVertex f1 = { he.x, le.h, ze0 + (ze1 - ze0) * t0, tu1, tv0, SHADE_TOP };
                        VoxelVertex f2 = { he.x, le.h, ze0 + (ze1 - ze0) * t1, tu1, va, SHADE_TOP };
                        VoxelVertex f3 = { ha.x, la.h, za0 + (za1 - za0) * t1, tu0, va, SHADE_TOP };
                        VoxelBuilder_Quad(b, &f0, &f1, &f2, &f3);
                        VoxelBuilder_Quad(b, &f3, &f2, &f1, &f0);   /* (either way up: it may be seen from below) */
                    }
                }
            }
        }
    }
    /* its sides on what is not the field (the belt's sea and trees, a map): a wall of rock from the ground up to
     * the ledges along that side, each stretch of the side at its whole level - the field's edge stood open over
     * the sea beside it, a hole of sky down the shore (Route 118's north, 2026-11-18) */
    if (wall)
    {
        static const int kSide[4][2] = { {0, -1}, {0, 1}, {-1, 0}, {1, 0} };
        /* each side's corners, in the order that faces it outward (see VoxelMesh_North/South/West/East) */
        static const int kCorner[4][2] = { {1, 0}, {2, 3}, {0, 2}, {3, 1} };

        for (int d = 0; d < 4; ++d)
        {
            int nx = x + kSide[d][0], ny = y + kSide[d][1];
            float floorH, wl, ws;
            FieldPt a = c[kCorner[d][0]], e = c[kCorner[d][1]], cut[8];
            int n = 0;
            float shade = d == 0 ? SHADE_NORTH : d == 1 ? SHADE_SOUTH : d == 2 ? SHADE_WEST : SHADE_EAST;

            if (VoxelWorld_GetInstanceAt(nx, ny) != NULL || !BorderAt(nx, ny))
                continue;   /* a map: its edge closes it (EdgeOverBelt, EmitSeamSkirt) */
            if (BorderWaterLevel(nx, ny, &wl, &ws) ? false
                : !BeltIsTree(nx, ny) || !BeltTreeOwn(nx, ny))
                continue;   /* the field (woods lie on it too): the same corners, nothing open */
            floorH = BeltBase(nx, ny) - 1.0f;
            /* the side, cut where the field crosses a whole level: each stretch one level of ledge */
            cut[n++] = a;
            {
                float lo = a.h < e.h ? a.h : e.h, hi = a.h < e.h ? e.h : a.h;
                for (float k = floorf(lo) + 1.0f; k <= hi && n < 7; k += 1.0f)
                    cut[n++] = FieldLerp(a, e, k);
                if (a.h > e.h)
                    for (int i = 1, j = n - 1; i < j; ++i, --j)
                    {
                        FieldPt t = cut[i];
                        cut[i] = cut[j];
                        cut[j] = t;
                    }
            }
            cut[n++] = e;
            for (int i = 0; i + 1 < n; ++i)
            {
                FieldPt p = cut[i], q = cut[i + 1];
                float top = floorf((p.h + q.h) * 0.5f + 1e-4f);
                for (float lo = floorH; lo < top; lo += 1.0f)
                {
                    float hi = lo + 1.0f < top ? lo + 1.0f : top;
                    float vb = wv1, vt = wv1 + (wv0 - wv1) * (hi - lo);
                    VoxelVertex q0 = { p.x, lo, p.y + p.s, wu0, vb, shade };
                    VoxelVertex q1 = { q.x, lo, q.y + q.s, wu1, vb, shade };
                    VoxelVertex q2 = { q.x, hi, q.y + q.s, wu1, vt, shade };
                    VoxelVertex q3 = { p.x, hi, p.y + p.s, wu0, vt, shade };
                    VoxelBuilder_Quad(b, &q0, &q1, &q2, &q3);
                }
            }
        }
    }
    /* Sky Pillar's rock (Brennan 2026-12-01 18:50): a flat fill running on south from a map's bottom row at that
     * row's height, by the sea - the map's last cell above it stands over a lower cell of the map beside it (the sea)
     * with no wall where its rock meets the fill's side, a corner of sky between the fill's wall to the sea and the
     * map's rock. The fill's side wall closes that wedge (below). WJPC_FLAT_SEA_SIDE_OLD=1:
     * as before. */
    if (flatCell && wall && getenv("WJPC_FLAT_SEA_SIDE_OLD") == NULL && VoxelWorld_GetInstanceAt(x, y - 1) != NULL)
    {
        for (int d = 2; d < 4; ++d)
        {
            int sx = d == 2 ? x : x + 1, ox = d == 2 ? x - 1 : x + 1;
            FieldPt a = c[d == 2 ? 0 : 1];
            float wl, ws, l, ln;
            if (!flatOwn[d == 2 ? 0 : 1] || VoxelWorld_GetInstanceAt(ox, y) != NULL || !BorderAt(ox, y)
             || !BorderWaterLevel(ox, y, &wl, &ws) || VoxelWorld_GetInstanceAt(ox, y - 1) == NULL)
                continue;
            l = VoxelRelief_LiftAt((float)sx + (d == 2 ? 0.01f : -0.01f), (float)y - 0.01f);
            ln = VoxelRelief_LiftAt((float)sx + (d == 2 ? -0.01f : 0.01f), (float)y - 0.01f);
            if (fabsf(l - ownTop) > 0.01f || ln > ownTop - 0.99f)
                continue;
            {
                float shade = d == 2 ? SHADE_WEST : SHADE_EAST, floorH = BeltBase(ox, y) - 1.0f;
                /* (the map's rock side stands as far south as it is high: from the fill's top at its own row it slants
                 * back a row for each level down - the corner left open is the wedge under that slant) */
                float vb = wv1, vt = wv1 + (wv0 - wv1) * (ownTop - floorH);
                VoxelVertex q0 = { (float)sx, floorH, a.y - 1.0f + a.s, wu0, vb, shade };
                VoxelVertex q1 = { (float)sx, floorH, a.y + a.s, wu1, vb, shade };
                VoxelVertex q2 = { (float)sx, ownTop, a.y + a.s, wu1, vt, shade };
                VoxelVertex q3 = { (float)sx, ownTop - 1.0f, a.y - 1.0f + a.s, wu0, wv1 + (wv0 - wv1) * (ownTop - 1.0f - floorH), shade };
                VoxelBuilder_Quad(b, &q0, &q1, &q2, &q3);
                VoxelBuilder_Quad(b, &q3, &q2, &q1, &q0);
                /* (and its last quarter row whole, sea to top: the curve's foot there) */
                q0.z = a.y - 0.25f + a.s;
                q3.z = q0.z, q3.y = ownTop, q3.v = vt;
                VoxelBuilder_Quad(b, &q0, &q1, &q2, &q3);
                VoxelBuilder_Quad(b, &q3, &q2, &q1, &q0);
            }
        }
    }
    b->base = keepBase;
    b->lift = keepLift;
    b->shift = keepShift;
    b->stretchAdd = keepStretch;
}

/*
 * POL-46 (Brennan 2026-11-18 19:18: "Place trees on the flat horizontal terrace shelves where a real hillside
 * forest would grow, avoiding steep cliff faces"; asked where: "Near existing woods"): a land cell of the field
 * whose four corners lie on one ledge, within BELT_LEDGE_WOOD cells of a wood (the belt's or a map's trees),
 * carries a small tree (two in three, by its place, so the edge of the wood thins out instead of a straight block).
 * Its level and way south: the ledge's. WJPC_NO_LEDGE_TREES=1: none.
 */
/* POL-46: TRUE when a wood cell of the belt lies across a wall of the field (its corners on two ledges): its tree
 * would straddle the drop, so it stands none (its grass is the field's). */
bool VoxelMesh_TreeOverDrop(int x, int y)
{
    float lo = 1e9f, hi = -1e9f;
    static int sEdge = -1;

    if (!FieldOn() || BeltTreeOwn(x, y) || getenv("WJPC_TREES_ON_DROPS") != NULL)
        return false;
    /* Project QA Change 14 (Brennan, Route 104's west shore: "add one tree in this gap"): a cell carried out from the map's
     * edge stands as that edge does, whatever the field round it does: its tree stands */
    if (BeltExtruded(x, y))
        return false;
    /* Brennan 2026-11-26 22:09 (Route 118 north: "Let trees wrap organically around the base of the mountain and along
     * curved riverbanks"): the trees along the river's west bank (VoxelWorld_R118North) stand on the slope down to
     * the water - a band one to three cells wide, nearly every cell of it across a ledge; with none there the band
     * was bare tree-floor slopes with a tree here and there. Each stands on its lowest corner (VoxelMesh_BorderLevel),
     * its crown over the step, as deep in a wood (below). WJPC_R118_NORTH_BANK_GAPS=1: none on drops. */
    if (getenv("WJPC_R118_NORTH_BANK_GAPS") == NULL && VoxelWorld_R118North(x, y, NULL, NULL) == VOXEL_R118N_BANK)
        return false;
    for (int k = 0; k < 4; ++k)
    {
        float fh, fs;
        BeltField(x + (k & 1), y + (k >> 1), &fh, &fs);
        fh = floorf(fh + 1e-4f);
        lo = fh < lo ? fh : lo;
        hi = fh > hi ? fh : hi;
    }
    /* Project QA Change 14 (Brennan, Route 117 by Mauville's mountain: "ground showing through" a tree's foot): the rock
     * right behind it rises more than a level in one row - ground stands as far south as it is high, so that rock hangs
     * over the tree's square and covered the lower half of its crown. No tree there. WJPC_TREES_UNDER_ROCK=1: as before */
    {
        static int sUnder = -1;

        if (sUnder < 0)
            sUnder = getenv("WJPC_TREES_UNDER_ROCK") != NULL;
        for (int k = 0; k < 2 && !sUnder; ++k)
        {
            float near, far, fs;

            if (VoxelWorld_GetInstanceAt(x, y - 1) != NULL)
                break;
            BeltField(x + k, y, &near, &fs);
            BeltField(x + k, y - 1, &far, &fs);
            if (far - near > 1.25f && !BeltIsTree(x, y - 1))
            {
                if (getenv("WJPC_TREE_DUMP") != NULL)
                    fprintf(stderr, "UNDERROCK %d %d rise %.2f\n", x, y, far - near);
                return true;
            }
        }
    }
    if (hi == lo)
        return false;
    /* Brennan 2026-11-21 17:25 (image 7, Route 117's north-west woods: "a strip of raised bright-green grass cuts
     * straight up through the woods instead of trees - fill that strip with full 3D trees"): the rock mound at the
     * map's north edge (cells 33-35) raises the field behind it into a ridge two cells wide running north, and every
     * wood cell either side of it straddled a step - none stood, two lines of bare grass. Deep in a wood (every cell round it
     * that is the belt's is its wood; a map's cells beside it do not count) the tree stands anyway, on the lower ledge (VoxelMesh_BorderLevel: the lowest
     * corner), its crown over the step; at a wood's edge, beside open terraces, still none (POL-46: no trees on the
     * cliff faces). WJPC_NO_TREES_ON_INNER_DROPS=1: none, as before. */
    if (sEdge < 0)
        sEdge = getenv("WJPC_NO_TREES_ON_INNER_DROPS") != NULL;
    if (!sEdge)
    {
        bool inner = true;
        for (int dy = -1; dy <= 1 && inner; ++dy)
            for (int dx = -1; dx <= 1 && inner; ++dx)
                if ((dx != 0 || dy != 0) && VoxelWorld_GetInstanceAt(x + dx, y + dy) == NULL)
                    inner = BorderAt(x + dx, y + dy) && BeltIsTree(x + dx, y + dy);
        if (getenv("WJPC_TREE_DUMP") != NULL)
            fprintf(stderr, "DROPTREE %d %d drop %.0f inner %d\n", x, y, hi - lo, (int)inner);
        if (inner)
            return false;
    }
    return true;
}

enum { BELT_LEDGE_WOOD = 2 };
/* a well-mixed 0..99 per cell (the scatter of single trees: no columns or rows) */
static unsigned TreeScatter(int x, int y)
{
    unsigned h = (unsigned)x * 0x9E3779B1u ^ ((unsigned)y + 0x7F4A7C15u) * 0x85EBCA77u;
    h ^= h >> 15;
    h *= 0x2C1B3C6Du;
    h ^= h >> 12;
    return h % 100u;
}
/*
 * Brennan 2026-11-23 06:28 (Route 114's west plateau: "Scatter some trees, let me see what it looks like"; 07:39 "match
 * the trees with the surrounding ones ... I like the grouping"): on a flat fill of plain ground flagged scatter
 * (relief.bin, add_relief_edge.py --scatter) trees stand in loose groups - the map's own lone tree where its tileset
 * has one (Fallarbor's, two cells wide: voxel_tree.c), else the General's small tree. Whether (x, y) is such a tree's
 * left cell: 4x3-cell patches, about two in five of them wooded; never within two cells of another map's belt or a fill
 * of another height (the seam's ground steps: a wood fill made stretched trees down it, 2026-11-23). VoxelMesh_LedgeTree
 * keeps them off steps. WJPC_NO_PLATEAU_TREES=1: none.
 */
bool VoxelMesh_PlateauTree(int x, int y)
{
    static int sOff = -1;
    VoxelEdgeFill f;
    const VoxelMapInstance *r;

    if (sOff < 0)
        sOff = getenv("WJPC_NO_PLATEAU_TREES") != NULL;
    if (sOff || (x & 1) != 0 || VoxelWorld_GetInstanceAt(x, y) != NULL || (r = VoxelWorld_BeltRing(x, y)) == NULL
     || !VoxelRelief_EdgeFillAt(r, x, y, &f) || !f.scatter || (!f.extrude && (!f.flat || !f.hasTop)) || f.water)
        return false;
    if (WoodHash(x >> 2, y / 3) % 5u >= 2u || TreeScatter(x, y) >= 50u)
        return false;
    /* (Project QA Change 14: on land carried out from the map's edge the same groups, wherever that land lies level
     * round the tree) */
    if (f.extrude)
    {
        const int mid = VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE / 2;
        int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], sh[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
        int level = 0;

        for (int dy = -1; dy <= 1; ++dy)
            for (int dx = -1; dx <= 2; ++dx)
            {
                if (!VoxelMesh_ExtrudedLattice(x + dx, y + dy, g, sh))
                    return false;
                if (dx == -1 && dy == -1)
                    level = g[mid];
                for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
                    if (g[k] != level)
                        return false;
            }
        return true;
    }
    for (int dy = -2; dy <= 2; ++dy)
        for (int dx = -2; dx <= 3; ++dx)
        {
            const VoxelMapInstance *nr;
            VoxelEdgeFill nf;
            if (VoxelWorld_GetInstanceAt(x + dx, y + dy) != NULL)
                continue;
            nr = VoxelWorld_BeltRing(x + dx, y + dy);
            if (nr != r || !VoxelRelief_EdgeFillAt(nr, x + dx, y + dy, &nf) || !nf.flat || nf.top != f.top)
                return false;
        }
    return true;
}

/* Project QA (Brennan 2026-11-30 21:53, Route 123's woods and east of Mt Pyre: "2D trees" - a flat, stretched tree
 * picture on the hillsides of the woods past the maps; his 09:52 "2D blinking trees ... flickering through the
 * ground"): where a wood of the belt meets a field or a map, its floor (EmitFieldCell) climbs to the field's own height
 * at its edge, while its trees stood at their own level - on a steep climb the floor rose behind and over them, a bare
 * slope painted with the crowns' drawing, the trees' tops poking through it. The floor under a cell here, as
 * EmitFieldCell lays it (the mean of its corners: the trees' levels round each inside the wood, the field's at its
 * edge), over everything's base. False where there is no field. */
static VOXEL_TLS float sWoodFloorLow; /* the lowest corner of the last VoxelMesh_WoodFloorMean */

/* Project QA Change 9: how far the wood floor under a tree's span climbs (highest corner minus lowest), so a tree's
 * own ground squares are laid only where its floor is level (voxel_tree.c). */
bool VoxelMesh_WoodFloorSpread(int x, int y, int span, float *spread)
{
    float hs, ss;
    if (!VoxelMesh_WoodFloorMean(x, y, span, &hs, &ss))
        return false;
    *spread = hs - sWoodFloorLow;
    return true;
}

bool VoxelMesh_WoodFloorMean(int x, int y, int span, float *height, float *south)
{
    float hs = -1e9f, ss = 0.0f;
    int corners = 0;
    sWoodFloorLow = 1e9f;

    if (!FieldOn())
        return false;
    for (int vy = y; vy <= y + span; ++vy)
        for (int vx = x; vx <= x + span; ++vx)
        {
            float sh = 0.0f, s2 = 0.0f, fh, fs;
            int n = 0;
            bool open = false;
            for (int q = 0; q < 4; ++q)
            {
                int cx = vx - 1 + (q & 1), cy = vy - 1 + (q >> 1);
                float e, es;
                if (VoxelWorld_GetInstanceAt(cx, cy) == NULL && BorderAt(cx, cy) && BeltIsTree(cx, cy)
                 && VoxelMesh_BorderLevel(cx, cy, &e, &es))
                    sh += BeltBase(cx, cy) + e, s2 += WoodSouthBase(cx, cy) + es, ++n;
                else
                    open = true;
            }
            if (n > 0 && !open)
                fh = sh / (float)n, fs = s2 / (float)n;
            else if (n == 0 || !WoodEdgeCorner(vx, vy, &fh, &fs))
                BeltField(vx, vy, &fh, &fs);
            {   /* (test aid: WJPC_FLOOR_DUMP=X_Y: the floor's corners the trees round (X, Y) stand on) */
                static int sOn = -1, sDX, sDY;
                if (sOn < 0)
                    sOn = getenv("WJPC_FLOOR_DUMP") != NULL && sscanf(getenv("WJPC_FLOOR_DUMP"), "%d_%d", &sDX, &sDY) == 2;
                if (sOn && abs(x - sDX) <= 1 && abs(y - sDY) <= 2)
                {
                    float wh = 0, ws = 0, bh = 0, bs = 0;
                    const bool we = WoodEdgeCorner(vx, vy, &wh, &ws);
                    BeltField(vx, vy, &bh, &bs);
                    fprintf(stderr, "FLOOR %d %d corner %d %d: %d trees open %d -> %.3f; edge corner %d %.3f, field %.3f, maps %d%d%d%d\n", x, y, vx, vy, n,
                            (int)open, fh, (int)we, wh, bh, VoxelWorld_GetInstanceAt(vx - 1, vy - 1) != NULL, VoxelWorld_GetInstanceAt(vx, vy - 1) != NULL,
                            VoxelWorld_GetInstanceAt(vx - 1, vy) != NULL, VoxelWorld_GetInstanceAt(vx, vy) != NULL);
                }
            }
            /* (the highest corner: on a steep climb the mean still left a tree's uphill side under the floor -
             * treefloor.py found 141 trees on Route 123's north hillside buried up to 0.8 tile) */
            if (corners == 0 || fh > hs)
                hs = fh, ss = fs;
            if (fh < sWoodFloorLow)
                sWoodFloorLow = fh;
            ++corners;
        }
    *height = hs;
    *south = ss;
    return true;
}

bool VoxelMesh_LedgeTree(int x, int y, float *level, float *shift)
{
    float lo = 1e9f, hi = -1e9f, sh = 0.0f, wl, ws;
    const VoxelMapInstance *ring;
    bool wood = false;

    if (!FieldOn() || getenv("WJPC_NO_LEDGE_TREES") != NULL || !BorderAt(x, y)
     || VoxelWorld_GetInstanceAt(x, y) != NULL || BeltIsTree(x, y) || BorderWaterLevel(x, y, &wl, &ws)
     || R115EastCovers(x, y) || R115EastArea(x, y, 30, 56))
        return false;
    /* Project QA Change 13 (Brennan, Change 12 Route104_06 box 0, "Try continuing the rock from the east moving to the
     * west"): a cell carried out from the map's edge (BeltExtruded: Route 104's rock ledge carried on west) is the
     * map's edge cell as drawn - small ledge trees had stood on the carried-on rock. Only those cells: on the other
     * edge fills' land (Routes 114 and 115) the ledge trees stay as approved. */
    if (BeltExtruded(x, y))
    {
        /* (Where its fill asks for scattered trees - Route 114's west plateau - none either: that land is Route 115's north, and there
         * "the tree should not be there" (Brennan 2026-12-17 20:16), "everything there looks perfect" of the picture without any;
         * for a day they had come back, half of them in the rock. WJPC_R115_NORTH_TREES=1: as then) */
        static int sCarriedTrees = -1;
        const int mid = VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE / 2;
        int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], south[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];

        /* (Project QA Change 14: and south of Mt. Chimney, its terraces carried on, the ash trees scattered there - Brennan 2026-11-26
         * "scatter some trees in the south section of the mountain" - wherever its land lies level) */
        const bool ash = VoxelWorld_ChimneySouthTree(x, y) >= 0;

        if (sCarriedTrees < 0)
            sCarriedTrees = getenv("WJPC_R115_NORTH_TREES") != NULL;
        if ((!ash && (!sCarriedTrees || !VoxelMesh_PlateauTree(x, y))) || !VoxelMesh_ExtrudedLattice(x, y, g, south))
            return false;
        for (int k = 0; ash && k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
            if (g[k] != g[mid])
                return false;
        *level = g[mid] / 16.0f;
        *shift = south[mid] / 16.0f;
        return true;
    }
    /* Project QA Change 13 (Brennan 2026-12-17 20:16, Route 115: "the tree should not be there" - a lone ledge tree on
     * the bare land north of the map): none on the land north of Route 115, over its width. WJPC_R115_NORTH_TREES=1:
     * as before. */
    if (getenv("WJPC_R115_NORTH_TREES") == NULL)
        for (unsigned i = 0; i < VoxelWorld_InstanceCount(); ++i)
        {
            const VoxelMapInstance *m = VoxelWorld_Instance(i);
            if (m != NULL && m->layoutId == 31 /* LAYOUT_ROUTE115 */ && !m->indoor && x >= m->originX - 4
             && x < m->originX + m->width + 4 && y < m->originY && y >= m->originY - 30)
                return false;
        }
    /* (south of Mt. Chimney its scattered ash trees, VoxelWorld_ChimneySouthTree - no General tree among them) */
    const bool chimney = VoxelWorld_ChimneySouth(x, y);
    if (chimney && VoxelWorld_ChimneySouthTree(x, y) < 0)
        return false;
    if (!chimney && (((unsigned)(x * 73856093) ^ (unsigned)(y * 19349663)) % 3u) == 0u)
        return false;
    /* Brennan 2026-11-22 02:10 (Route 112's south, red box: "a small cluster of 3D trees sticking down onto the bare
     * rocky mountainside below the grass forest line ... Remove those trees ... so the forest ends cleanly at the
     * grass edge and only the bare rock mountainside remains below it"): no ledge tree in front of a map (a map cell
     * within 4 rows north of it) - that land is the bare rock the map's edge drops to. WJPC_LEDGE_TREES_SOUTH=1: as
     * before. */
    if (getenv("WJPC_LEDGE_TREES_SOUTH") == NULL && !chimney)
        for (int k = 1; k <= 4; ++k)
            if (VoxelWorld_GetInstanceAt(x, y - k) != NULL)
                return false;
    wood = chimney;
    /* (the Lavaridge tile set's trees, 3D since 2026-11-26, are not a wood here: the General's green trees came up
     * on the bare rock beside Mt. Chimney and Jagged Pass - that land stays as it was) */
    for (int dy = -BELT_LEDGE_WOOD; dy <= BELT_LEDGE_WOOD && !wood; ++dy)
        for (int dx = -BELT_LEDGE_WOOD; dx <= BELT_LEDGE_WOOD && !wood; ++dx)
        {
            int nx = x + dx, ny = y + dy;
            wood = VoxelWorld_GetInstanceAt(nx, ny) != NULL
                 ? VoxelTree_PartAt(nx, ny) >= 0 && !VoxelTree_LavaridgeAt(nx, ny)
                 : BorderAt(nx, ny) && BeltIsTree(nx, ny);
        }
    /* POL-46 (Brennan 22:39: "Mirror the tree placement onto the western shelves too"): on the mountain behind a map
     * whose belt is its drawing (Lavaridge), its shelves two levels or more over the map's rock carry trees too */
    if (!wood && getenv("WJPC_FIELD_NO_PEAK") == NULL)
    {
        /* (the drawn-belt map north of which it stands - not the cell's ring, which up there is the nearer map
         * across the belt: no trees came, 23:31 picture) */
        const VoxelMapInstance *r = NULL;
        float fh, fs;
        for (unsigned i = 0; i < VoxelWorld_InstanceCount() && r == NULL; ++i)
        {
            const VoxelMapInstance *m = VoxelWorld_Instance(i);
            if (m != NULL && m->layout != NULL && !m->indoor && VoxelRelief_Belt(m) != 0 && y < m->originY
             && y >= m->originY - 24 && x >= m->originX - 2 && x < m->originX + m->width + 2)
                r = m;
        }
        BeltField(x, y, &fh, &fs);
        /* in clumps, as the east slope's (a tree on every shelf read as an orchard): 3x3-cell patches, about half
         * of them wooded */
        unsigned patch = ((unsigned)((x >> 2) * 83492791) ^ (unsigned)((y >> 1) * 2971215073u)) % 5u;
        /* (Brennan 23:31: none on the far-west curved terraces - "a bare volcanic rock mountain"; on the mountain
         * north of the town "only a few scattered trees on each step ... not neat rows") */
        wood = r != NULL && VoxelRelief_Belt(r) != 0 && y < r->originY
            && x >= r->originX - 2 && x < r->originX + r->width + 2
            && fh >= VoxelRelief_Base(r) + (float)VoxelRelief_Belt(r) + 2.0f
            && (TreeScatter(x, y) < 12u || getenv("WJPC_PEAK_TREES_ALL") != NULL);
    }
    /* Brennan 2026-11-26 22:09 (Route 118 north: "scattered trees across the mountain's ledges, slopes, and tiers
     * (matching the surrounding forest's pixel-art tree assets)"): on the rock there (VoxelWorld_R118North) single
     * trees and loose clumps - 4x3-cell patches, one in three of them wooded - on the flat of its ledges (the checks
     * below), the General's small tree as in the woods round it. WJPC_R118_NORTH_BARE=1: none. */
    if (!wood && getenv("WJPC_R118_NORTH_BARE") == NULL
     && VoxelWorld_R118North(x, y, NULL, NULL) == VOXEL_R118N_ROCK)
        wood = TreeScatter(x, y) < (WoodHash(x >> 2, y / 3) % 3u == 0u ? 60u : 14u);
    /* (WJPC_N13_IDEA 4: on the mountain north of Lavaridge as many as north of Route 118 - "apply the route 118 fix";
     * the far-west terraces stay bare, Brennan 2026-11-18 23:31) */
    if (!wood && VoxelWorld_N13Variant() == 4 && NaturalZone(x, y) > 0.5f)
        for (unsigned i = 0; i < VoxelWorld_InstanceCount() && !wood; ++i)
        {
            const VoxelMapInstance *m = VoxelWorld_Instance(i);
            if (m != NULL && m->layout != NULL && !m->indoor && m->layoutId == 13 && y < m->originY
             && x >= m->originX - 2 && x < m->originX + m->width + 8)
                wood = TreeScatter(x, y) < (WoodHash(x >> 2, y / 3) % 3u == 0u ? 60u : 14u);
            /* (Brennan 2026-11-27 04:40, the west side: "add more trees over here" - the far-west terraces were left
             * bare on 2026-11-18 23:31; this supersedes it - a little thicker than the north, half the patches) */
            else if (m != NULL && m->layout != NULL && !m->indoor && m->layoutId == 13 && x < m->originX
                  && y >= m->originY - 2 && y < m->originY + m->height + 2)
                wood = TreeScatter(x, y) < (WoodHash(x >> 2, y / 3) % 2u == 0u ? 55u : 15u);
        }
    /* (Route 116 "B": on the ledges where the land in front of Lavaridge steps down - FarEdgeBand) */
    if (!wood && VoxelWorld_N13Variant() == 4 && FarEdgeBand(x, y) > 0.25f)
        wood = TreeScatter(x, y) < (WoodHash(x >> 2, y / 3) % 2u == 0u ? 50u : 14u);
    /* (and round the pond west of Lavaridge, on its rim: "a little pond with trees scattered around it") */
    {
        float pr, pl;
        if (!wood && LavaridgePondAt((float)x + 0.5f, (float)y + 0.5f, &pr, &pl) && pr >= 1.45f && pr < 2.6f)
            wood = TreeScatter(x, y) < 45u;
        /* (none in the water or so near it that a crown stood over it: a tree is a cell and a half tall) */
        if (wood && LavaridgePondAt((float)x + 0.5f, (float)y + 0.5f, &pr, &pl) && pr < 1.45f)
            return false;
        if (wood && LavaridgePondAt((float)x + 0.5f, (float)y + 1.5f, &pr, &pl) && pr < 1.0f)
            return false;
    }
    /* Brennan 2026-11-23 06:28 (Route 114's west plateau: "Scatter some trees") - VoxelMesh_PlateauTree */
    bool plateau = !wood && VoxelMesh_PlateauTree(x, y);
    wood = wood || plateau;
    if (!wood)
        return false;
    /* Brennan 2026-11-23 12:18 (Route 114: "a few trees that weren't changed. Change these to the surrounding trees"):
     * where the map's own lone tree stands instead (VoxelTree_OwnLoneLedge: two cells wide) a tree starts only on an
     * even column, the shelf flat under both its cells */
    bool wide = plateau || VoxelTree_OwnLoneLedge(x, y);
    if (wide && (x & 1) != 0)
        return false;
    /* the shelf all round it flat too (Brennan: "Snap tree positions onto the flat centers of the terrace shelves"
     * - a tree on a shelf's edge cell hung its crown over the drop) */
    /* (its own corners and the next row's south of it: the shelf in front of the trunk, where the crown leans;
     * a 3x3 flat patch was too much for 2-square shelves - no trees at all on them) */
    for (int vy = y; vy <= y + 1; ++vy)
        for (int vx = x; vx <= x + (wide ? 2 : 1); ++vx)
        {
            float fh, fs;
            BeltField(vx, vy, &fh, &fs);
            fh = floorf(fh + 1e-4f);
            lo = fh < lo ? fh : lo;
            hi = fh > hi ? fh : hi;
            if (vx >= x && vx <= x + 1 && vy >= y && vy <= y + 1)
                sh += fs * 0.25f;
        }
    if (hi != lo)
        return false;   /* a wall crosses it or its neighbours: no tree on or over a cliff face */
    /* Project QA Change 11 (Brennan, Change 9 Part 4, Mt. Chimney's south "cut off tree" x4): the crown leans back
     * over the row north of the trunk - where that row is a higher shelf, the shelf's face cut the crown off flat
     * (its top half behind the rock). No ledge tree right in front of a higher shelf (the row north), nor two rows in
     * front of one more than a level up. WJPC_LEDGE_TREE_NORTH_WALL=1: as before. */
    {
        static int sNorthWall = -1;
        if (sNorthWall < 0)
            sNorthWall = getenv("WJPC_LEDGE_TREE_NORTH_WALL") != NULL;
        for (int vy = y - 1; vy >= y - 2 && !sNorthWall; --vy)
            for (int vx = x; vx <= x + (wide ? 2 : 1); ++vx)
            {
                float fh, fs;
                BeltField(vx, vy, &fh, &fs);
                fh = floorf(fh + 1e-4f);
                if (fh > lo + (vy == y - 1 ? 0.0f : 1.0f))
                    return false;
            }
    }
    ring = VoxelWorld_BeltRing(x, y);
    /* Brennan 2026-11-26 22:59 (Jagged Pass, bottom left: "plant clipped into the cliff"): a ledge tree beside a map
     * whose ground climbs from the tree's foot - (-1,30) at the foot of Jagged Pass's west slope - stood half sunk
     * behind the slope's rise. No ledge tree where the map cell beside it (east or west, the same row) climbs more than
     * a quarter level over the tree's foot within the half of that cell nearest the tree. Beside flat ground (the
     * woods on to the south) they stay. WJPC_LEDGE_TREE_BY_SLOPE=1: as before. */
    {
        static int sBySlope = -1;
        if (sBySlope < 0)
            sBySlope = getenv("WJPC_LEDGE_TREE_BY_SLOPE") != NULL;
        for (int side = 0; side < 2 && !sBySlope; ++side)
        {
            int cx = side == 0 ? x - 1 : x + (wide ? 2 : 1);

            if (VoxelWorld_GetInstanceAt(cx, y) == NULL)
                continue;
            for (int i = 0; i <= 2; ++i)
                for (int j = 0; j <= 4; ++j)
                {
                    /* (the edge nearest the tree first: west of it the cell's east half, east of it its west half) */
                    float px = side == 0 ? cx + 1.0f - 0.001f - i * 0.25f : cx + i * 0.25f;
                    float pz = y + fminf(j * 0.25f, 0.999f);

                    if (VoxelRelief_LiftAt(px, pz) > lo + 0.25f)
                        return false;
                }
        }
    }
    *level = lo - (ring != NULL ? VoxelRelief_Base(ring) : 0.0f);
    *shift = sh - (ring != NULL ? VoxelRelief_Base(ring) : 0.0f);
    /* Project QA Change 11 (Brennan, Change 9 Part 4, Mt. Chimney's south: "cut off tree" - two root patches on the
     * slope with no tree on them): south of Mt. Chimney the land drawn by the map's edge (VoxelMesh_BorderLevel, the
     * slope down from its last row) stood levels over the field's shelf the tree was put on - the tree sank under the
     * slope, only its roots' patch showing through. No tree there where the drawn land is over a level above the
     * tree's foot. WJPC_CHIMNEY_SUNK_TREES=1: as before. */
    if (chimney && getenv("WJPC_CHIMNEY_SUNK_TREES") == NULL)
    {
        float bl, bs;
        if (VoxelMesh_BorderLevel(x, y, &bl, &bs) && bl > *level + 1.0f)
            return false;
    }
    return true;
}

/* Project QA Change 14 (the wood on Route 103's cliff, where Route 110's sea cuts across it): a corner (vx, vy) of the wood's floor on
 * square (x, y) that has the sea beside it more than a level lower stands at the wood's own level, the wood on a cliff - it came
 * down to the sea in one step, dark gaps where the next square's water lies flat. */
static bool WoodOverSea(int x, int y, int vx, int vy, float *h, float *south)
{
    static int sOff = -1;
    float level, shift, own;
    bool sea = false;

    if (sOff < 0)
        sOff = getenv("WJPC_WOOD_OVER_SEA_OFF") != NULL;
    if (sOff || !VoxelMesh_BorderLevel(x, y, &level, &shift))
        return false;
    own = BeltBase(x, y) + level;
    for (int q = 0; q < 4; ++q)
    {
        const int cx = vx - 1 + (q & 1), cy = vy - 1 + (q >> 1);
        float l, s;

        if (VoxelWorld_GetInstanceAt(cx, cy) != NULL || !BorderAt(cx, cy))
            return false;
        if (BorderWaterLevel(cx, cy, &l, &s))
            sea = sea || own - (BeltBase(cx, cy) + l) > 1.02f;
        else if (BeltIsTree(cx, cy))
        {
            if (!VoxelMesh_BorderLevel(cx, cy, &l, &s) || fabsf(BeltBase(cx, cy) + l - own) > 0.51f)
                return false;
        }
        else if (!BeltExtruded(cx, cy))
            return false;
    }
    if (!sea)
        return false;
    *h = own;
    *south = BeltBase(x, y) + shift;
    return true;
}

#define ROUTE103_LAYOUT 19   /* LAYOUT_ROUTE103 */
void VoxelMesh_EmitBorder(VoxelBuilder *builder, int x0, int y0, int x1, int y1)
{
    float u0, v0, u1, v1;
    unsigned drawn, courses;

    if (builder->atlas == NULL)
        return;
    /* Indoors the border is the black filler outside the rooms: stood up it
     * was a black wall two tiles tall round the room, and the south one hid
     * the doorway. The 2D game shows black there, and so does the clear. */
    if (VoxelWorld_Instance(0) != NULL && VoxelWorld_Instance(0)->indoor)
        return;
    if (VoxelMesh_SkyPillarSpace(VoxelWorld_Instance(0)))
        return;   /* (Change 11: no clouds past Sky Pillar's top - space) */
    /* A belt laid as the drawing (above): each cell stands `drawn` courses,
     * that many rows south. Its cells are the window's; their blocks may
     * stand past it. */
    /*
     * POL-24/30/43 (Brennan 2026-11-16: "when going from route 112 to lavaridge the backgrounds disappear in the red
     * boxed areas"): whether the belt is laid as the drawing (a map's VoxelRelief_Belt, Lavaridge's) was the map the
     * player stood on's: crossing from Route 112 into Lavaridge switched the WHOLE belt - Route 112's side too -
     * from standing blocks to Lavaridge's drawn rock, and back. Each cell now goes with its own map (BeltRing), as
     * its art, height and base already do. WJPC_BELT_DRAWN_GLOBAL=1: as before.
     */
    static int sDrawnGlobal = -1;
    if (sDrawnGlobal < 0)
        sDrawnGlobal = getenv("WJPC_BELT_DRAWN_GLOBAL") != NULL;
    const unsigned drawnHere = VoxelWorld_Instance(0) != NULL ? VoxelRelief_Belt(VoxelWorld_Instance(0)) : 0u;
    const float callerBase = builder->base;
    for (int y = y0; y < y1; ++y)
        for (int x = x0; x < x1; ++x, builder->base = callerBase)
        {
            const VoxelMapInstance *own = sDrawnGlobal ? NULL : VoxelWorld_BeltRing(x, y);

            drawn = sDrawnGlobal ? drawnHere : own != NULL ? VoxelRelief_Belt(own) : 0u;
            courses = drawn ? drawn : VOXEL_BORDER_COURSES;
            float wx = (float)x, wz = (float)(y + (int)drawn);
            /* Only where the border meets something else: the inside of a
             * belt that reaches the whole way to the horizon is never seen,
             * and drawing it is most of the tiles in the window. */
            bool south, east, west;
            float level, shift, lift = 0.0f;

            if (!BorderAt(x, y) || !BeltInPass(x, y))
                continue;
            /* POL-30: each cell over the base of the map it stands with, not the current map's (a drawn cell too,
             * now that it goes with its own map) */
            if (!drawn || !sDrawnGlobal)
                builder->base = BeltBase(x, y);
            if (BorderWaterLevel(x, y, &level, &shift))
            {
                if (getenv("WJPC_FIELD_DUMP") != NULL)
                    fprintf(stderr, "WATER %d %d %.2f %.2f base %.2f mt %d uv %d pass %p\n", x, y, level, shift, builder->base,
                            VoxelWorld_BorderMetatile(x, y),
                            (int)MetatileUV(builder, VoxelWorld_BorderMetatile(x, y), &u0, &v0, &u1, &v1),
                            (const void *)sBeltPassPrimary);
                if (getenv("WJPC_FIELD_DUMP") != NULL)
                {
                    const VoxelMapInstance *am = VoxelWorld_BorderArtMap(x, y), *rg = VoxelWorld_BeltRing(x, y);
                    fprintf(stderr, "ART %d %d art %p (%d,%d) ring %p (%d,%d) uv %.4f %.4f %.4f %.4f\n", x, y, (const void *)am,
                            am ? am->originX : 0, am ? am->originY : 0, (const void *)rg, rg ? rg->originX : 0,
                            rg ? rg->originY : 0, u0, v0, u1, v1);
                }
                /* flat, and no faces: the map's own edge closes any step (against land: its bank, VoxelMesh_ShoreArt) */
                if (MetatileUV(builder, VoxelWorld_BorderMetatile(x, y), &u0, &v0, &u1, &v1))
                {
                    float su0 = u0, sv0 = v0, su1 = u1, sv1 = v1;
                    const int shore = VoxelMesh_ShoreArt(x, y, VoxelWorld_BorderMetatile(x, y));

                    if (shore != VoxelWorld_BorderMetatile(x, y))
                        (void)MetatileUV(builder, shore, &su0, &sv0, &su1, &sv1);
                    VoxelMesh_Top(builder, wx, wz + shift, level, 0.0f,
                                  su0, sv0, su1, sv1, SHADE_TOP);
                    /* (its skirts and steps the plain water: a bank's brown down a skirt stood as a dark wall) */
                    BeltWaterSkirts(builder, x, y, wx, wz, level, shift, u0, v0, u1, v1);
                    BeltFlatSteps(builder, x, y, level, shift, u0, v0, u1, v1);
                }
                continue;
            }
            /* Project QA Change 13 (Brennan, Change 12 Route104_06 box 0 "Try continuing the rock from the east moving
             * to the west"; 2026-12-16 20:31 "make the engine wide change if it will fix the problem"): the ground past
             * a map's edge had one height and one way south a corner (the field), so a map's edge cell shaped inside
             * itself - Route 104's rock ledge, a face standing up from the sand to the grass within one row - could
             * not go on past the edge: it came out as a thin flat strip with a dark step over it. An edge fill marked
             * to (edge byte 0x10, VoxelEdgeFill.extrude) stands its cells as the map's edge cell carried out: that
             * cell's heights and way south along the edge's own line (its outer column, or row, repeated), the fill's
             * drawing laid on them as the map lays its own (EmitReliefUV). WJPC_EXTRUDE_OFF=1: the field, as before. */
            {
                static int sExtrudeOff = -1;
                VoxelEdgeFill xf;
                const VoxelMapInstance *xr = VoxelWorld_BeltRing(x, y);
                if (sExtrudeOff < 0)
                    sExtrudeOff = getenv("WJPC_EXTRUDE_OFF") != NULL;
                if (!sExtrudeOff && xr != NULL && VoxelRelief_EdgeFillAt(xr, x, y, &xf) && xf.extrude && !xf.water)
                {
                    int16_t g2[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], s2[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
                    /* (the mountain carried on past Route 115's east edge stands here itself, EmitR115East: Route 114's plateau carried
                     * on to the south lay over its ledges in steps - Change 14) */
                    if (xr->secondaryTileset == (const void *)&gTileset_Fallarbor && R115EastMountainAt(x, y))
                        continue;
                    float xu0, xv0, xu1, xv1;
                    /* (a tree's cell is drawn with the ground under its tree, the 3D tree standing on it as on the
                     * map - VoxelMesh_BorderLevel - not with the tree's picture laid flat) */
                    const int carried = BeltIsTree(x, y) ? BeltTreeGround(x, y) : CarriedArt(builder, xr, xf.metatile);

                    if (VoxelRelief_CarriedCell(xr, x, y, &xf, g2, s2) && MetatileUV(builder, carried, &xu0, &xv0, &xu1, &xv1))
                    {
                        BeltTileSeen(BeltIsTree(x, y) ? "under a tree" : "carried", xr, carried);
                        builder->base = VoxelRelief_Base(xr);
                        /* (Project QA Change 14: under a tree a pixel lower - its own squares, trunk and shadow, lie
                         * level with the map's beside it and with the rock's edge (voxel_tree.c): raised a pixel over
                         * this ground they stood out from both by a dark line) */
                        if (BeltIsTree(x, y))
                            builder->base -= 1.0f / 16.0f;
                        if (getenv("WJPC_EXTRUDE_DUMP") != NULL) /* test aid: each extruded cell and its lattice */
                        {
                            fprintf(stderr, "EXTRUDE %d %d mt %03x base %.2f g", x, y, xf.metatile, builder->base);
                            for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
                                fprintf(stderr, " %d", g2[k]);
                            fprintf(stderr, " s");
                            for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
                                fprintf(stderr, " %d", s2[k]);
                            fprintf(stderr, "\n");
                        }
                        EmitReliefUV(builder, x, y, g2, s2, xu0, xv0, xu1, xv1, false, 0, NULL);
                        const bool keepSideLit = builder->lighting;
                        if (SeamLit())
                            builder->lighting = false;
                        EmitExtrudedSides(builder, xr, x, y, BeltIsTree(x, y) ? xf.metatile : carried, g2, s2);
                        builder->lighting = keepSideLit;
                        /* (the sea on under a side falling into it, at its own row) */
                        if (xf.fall && xr->primaryTileset == (const void *)&gTileset_General && MetatileUV(builder, 0x170, &xu0, &xv0, &xu1, &xv1))
                        {
                            const float sea = xf.floorPx / 16.0f;

                            VoxelMesh_Top(builder, (float)x, (float)y + sea, sea, 0.0f, xu0, xv0, xu1, xv1, SHADE_TOP);
                        }
                        continue;
                    }
                }
            }
            /* #23 (Brennan 2026-11-23 21:03, Route 103's north woods: "fix both of these issues, making the forest look
             * natural still"): where the belt's land stands at two heights with no face between them (a wood's floor
             * rising beside a flat strip north of Route 103, its cells 30-44 across, 12-26 north of it), a triangle of
             * sky showed through. Under those cells a floor of their ground lies 4 px under the base level: seen
             * through the slit, the forest floor, never sky. Only there: everywhere, it lay over belts that sink
             * under their base (Route 111's lower woods, Route 104's shore). WJPC_BELT_NO_FLOOR=1: none. */
            {
                static int sNoFloor = -1;
                const VoxelMapInstance *ring = VoxelWorld_BeltRing(x, y);
                if (sNoFloor < 0)
                    sNoFloor = getenv("WJPC_BELT_NO_FLOOR") != NULL;
                /* (Brennan 21:11: "fill this in with trees like the surrounding, also there are grass blocks floating
                 * in the middle of the trees": the floor only under the slit's own cells, 37-40 across and 15-23 north,
                 * and drawn as the woods' canopy - a tree's drawing - so through the slit it reads as more trees) */
                int canopy = -1;

                for (int k = 0; k < 6 && canopy < 0; ++k)
                    if (BeltIsTree(x + k, y))
                        canopy = VoxelWorld_BorderMetatile(x + k, y);
                    else if (BeltIsTree(x - k, y))
                        canopy = VoxelWorld_BorderMetatile(x - k, y);
                if (!sNoFloor && ring != NULL && ring->layoutId == ROUTE103_LAYOUT && canopy >= 0
                 && x - ring->originX >= 37 && x - ring->originX <= 40
                 && ring->originY - y >= 15 && ring->originY - y <= 23
                 && MetatileUV(builder, canopy, &u0, &v0, &u1, &v1))
                {
                    WoodFloorCrownUV(canopy, &u0, &v0, &u1, &v1); /* (#26: only the crowns) */
                    VoxelMesh_Top(builder, (float)x, (float)y, -0.25f, 0.0f, u0, v0, u1, v1, VOXEL_FACE_SHADE(0.55f));
                }
            }
            if (FieldOn() && !BeltIsTree(x, y))
            {
                EmitFieldCell(builder, x, y);
                continue;
            }
            /* Brennan 2026-11-22 13:37 (B2, Verdanturf's west woods: "grey/snow-covered cliff blocks are jutting
             * straight through the middle of the 3D trees"): a wood of large trees stood on its own flat ground at
             * its edge's level, a block a cell with step faces - on a slope (the woods climbing north-west of
             * Verdanturf) the blocks stood up between the crowns. Its floor is the field's now, laid as one smooth
             * slope in the crowns' shade (EmitFieldCell); the trees keep their own level. WJPC_WOOD_BLOCKS=1: blocks. */
            {
                static int sBlocks = -1;
                if (sBlocks < 0)
                    sBlocks = getenv("WJPC_WOOD_BLOCKS") != NULL;
                if (!sBlocks && !drawn && FieldOn() && BeltIsTree(x, y) && BeltTreeOwn(x, y))
                {
                    /* Brennan 2026-11-22 (C7, the woods north of Fallarbor: a slit of sky down the wood's floor): a point
                     * stands as far south as it is high, the map's base counted (VoxelBuilder_StretchZ adds the cell's
                     * base to z) - two wood cells over different maps' bases (Fallarbor's 2, the belt west of it 0) put
                     * their shared corner rows apart. Each corner's way south is over this cell's base now, as its
                     * height already was. WJPC_WOOD_Z_OLD=1: as before. */
                    static int sWoodZOld = -1;
                    if (sWoodZOld < 0)
                        sWoodZOld = getenv("WJPC_WOOD_Z_OLD") != NULL;
#define ZBase(cx, cy) (sWoodZOld ? 0.0f : BeltBase(cx, cy) - builder->base)
                    /* each corner the mean of the trees' levels round it (as they stand: VoxelMesh_BorderLevel) */
                    float ch[4], cs[4];
                    bool ok = true, overSea = false;
                    for (int k = 0; k < 4 && ok; ++k)
                    {
                        int vx = x + (k & 1), vy = y + (k >> 1), n = 0;
                        float sh = 0.0f, ss = 0.0f;
                        for (int q = 0; q < 4; ++q)
                        {
                            int cx = vx - 1 + (q & 1), cy = vy - 1 + (q >> 1);
                            float e, es;
                            /* (every wood cell round it, over its own base: the field's woods' floor meets it) */
                            if (VoxelWorld_GetInstanceAt(cx, cy) == NULL && BorderAt(cx, cy) && BeltIsTree(cx, cy)
                             && VoxelMesh_BorderLevel(cx, cy, &e, &es))
                                sh += BeltBase(cx, cy) - builder->base + e, ss += es + ZBase(cx, cy), ++n;
                        }
                        ok = n > 0;
                        if (ok)
                            ch[k] = sh / (float)n, cs[k] = ss / (float)n;
                        if (ok && n < 4)
                        {
                            /* the wood's edge: the field's own height there, which its neighbour meets */
                            float fh, fs;
                            if (WoodOverSea(x, y, vx, vy, &fh, &fs))
                                overSea = true;
                            else if (!WoodEdgeCorner(vx, vy, &fh, &fs))
                                BeltField(vx, vy, &fh, &fs);
                            ch[k] = fh - builder->base;
                            cs[k] = fs - (sWoodZOld ? 0.0f : builder->base);
                        }
                    }
                    float u0f, v0f, u1f, v1f;
                    /* (the tree on this cell left out: VoxelMesh_WoodGap, by the tree's left cell - own woods' trees
                     * are two cells wide, a trunk's half each) */
                    bool gapHere = false;
                    {
                        const VoxelMapInstance *ga = VoxelWorld_BorderArtMap(x, y);
                        int gp = ga != NULL ? VoxelTree_Part(ga->secondaryTileset, VoxelWorld_BorderMetatile(x, y)) : -1;
                        gapHere = gp >= 2 && gp <= 3 && VoxelMesh_WoodGap(x - (gp & 1), y);
                    }
                    int gapGround = -1;
                    if (gapHere)
                    {
                        const VoxelMapInstance *ga = VoxelWorld_BorderArtMap(x, y);
                        gapGround = ga != NULL ? VoxelTree_OwnWoodGround(ga->secondaryTileset, VoxelWorld_BorderMetatile(x, y),
                                                                         VoxelMesh_WoodScatter(x, y)) : -1;
                    }
                    bool haveFloor = false;
                    if (ok && !gapHere)
                        haveFloor = WoodSteepUV(builder, x, y, fmaxf(fmaxf(ch[0], ch[1]), fmaxf(ch[2], ch[3]))
                                                               - fminf(fminf(ch[0], ch[1]), fminf(ch[2], ch[3])),
                                                &u0f, &v0f, &u1f, &v1f);
                    if (ok && !haveFloor)
                    {
                        if (gapGround >= 0 && MetatileUV(builder, gapGround, &u0f, &v0f, &u1f, &v1f))
                            haveFloor = true;
                        else if (MetatileUV(builder, WoodFloorTile(x, y), &u0f, &v0f, &u1f, &v1f))
                        {
                            haveFloor = true;
                            /* (#26: only the crowns, no ground between them) */
                            WoodFloorCrownUV(WoodFloorTile(x, y), &u0f, &v0f, &u1f, &v1f);
                        }
                        else if (MetatileUV(builder, BeltTreeGround(x, y), &u0f, &v0f, &u1f, &v1f))
                            haveFloor = true;
                    }
                    if (haveFloor)
                    {
                        VoxelVertex v[4];
                        for (int k = 0; k < 4; ++k)
                        {
                            v[k].x = (float)(x + (k & 1));
                            v[k].y = ch[k] - WoodFloorDrop(); /* (under the trees' own ground: no fighting) */
                            v[k].z = (float)(y + (k >> 1)) + cs[k];
                            v[k].u = k & 1 ? u1f : u0f;
                            v[k].v = k >> 1 ? v1f : v0f;
                            static float sWoodShade = -1.0f;
                            if (sWoodShade < 0.0f)
                                sWoodShade = getenv("WJPC_WOOD_FLOOR_SHADE") ? (float)atof(getenv("WJPC_WOOD_FLOOR_SHADE")) : 0.35f;
                            v[k].shade = SHADE_TOP * sWoodShade; /* the floor under a wood, in its shade (also with Gamma lighting) */
                            if (gapHere)
                                v[k].shade = SHADE_TOP * 0.85f; /* (an open patch of a thinned wood: in the light) */
                            /* Project QA - Change 13 (Brennan, Change 12 Littleroot "Tree line has black edge", Route 120_06
                             * "black tree edge line", Route 101 "weird shadow on tree line"): where the belt's wood meets a
                             * map's open ground, its floor - in the crowns' shade - ended against the map's ground in full
                             * light: a dark strip and a hard line down the map's edge. A corner of the wood's floor that
                             * touches the map's open ground is in that ground's light, the shade running from it under the
                             * crowns. WJPC_BELT_WOOD_EDGE_DARK=1: as before. */
                            {
                                static int sEdgeDark = -1;
                                if (sEdgeDark < 0)
                                    sEdgeDark = getenv("WJPC_BELT_WOOD_EDGE_DARK") != NULL;
                                const int cxk = x + (k & 1), cyk = y + (k >> 1);
                                bool lit = false;
                                for (int q = 0; q < 4 && !sEdgeDark; ++q)
                                {
                                    const int qx = cxk - 1 + (q & 1), qy = cyk - 1 + (q >> 1);
                                    if (VoxelWorld_GetInstanceAt(qx, qy) != NULL && VoxelTree_PartAt(qx, qy) < 0)
                                        lit = true;
                                }
                                lit = lit || (!sEdgeDark && (WoodEdgeLit(cxk, cyk) || WoodCornerOpen(cxk, cyk)));
                                /* (in the light the map's ground has there - its corner's cast shadow too: at full light
                                 * a bright line stood where the crowns shade the map's last cells, Route 101's east) */
                                if (lit)
                                    v[k].shade = getenv("WJPC_BELT_WOOD_EDGE_FULL") ? SHADE_TOP
                                               : getenv("WJPC_WOOD_EDGE_CORNERS") ? SHADE_TOP * VoxelLighting_VertexShade(builder, &v[k])
                                               : WoodFloorLight(builder, &v[k]);
                            }
                        }
                        if (getenv("WJPC_WOOD_DUMP") != NULL) /* test aid: the wood floor's corners */
                            fprintf(stderr, "WOODFLOOR %d %d gap %d base %.3f y %.3f %.3f %.3f %.3f z %.3f %.3f %.3f %.3f\n", x, y,
                                    (int)gapHere, builder->base, v[0].y, v[1].y, v[2].y, v[3].y, v[0].z, v[1].z, v[2].z, v[3].z);
                        EmitWoodFloor(builder, v, x, y);
                        if (overSea)
                        {
                            /* (the rock it stands on, down to that sea) */
                            int16_t g2[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], s2[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
                            const bool keepSideLit = builder->lighting;

                            for (int r = 0; r < VOXEL_RELIEF_SIDE; ++r)
                                for (int c = 0; c < VOXEL_RELIEF_SIDE; ++c)
                                {
                                    const float fr = r / (VOXEL_RELIEF_SIDE - 1.0f), fc = c / (VOXEL_RELIEF_SIDE - 1.0f);
                                    const int i = r * VOXEL_RELIEF_SIDE + c;

                                    g2[i] = (int16_t)lroundf(16.0f * ((ch[0] * (1 - fc) + ch[1] * fc) * (1 - fr) + (ch[2] * (1 - fc) + ch[3] * fc) * fr));
                                    s2[i] = (int16_t)lroundf(16.0f * ((cs[0] * (1 - fc) + cs[1] * fc) * (1 - fr) + (cs[2] * (1 - fc) + cs[3] * fc) * fr));
                                }
                            if (SeamLit())
                                builder->lighting = false;
                            EmitExtrudedSides(builder, VoxelWorld_BeltRing(x, y), x, y, BeltTreeGround(x, y), g2, s2);
                            builder->lighting = keepSideLit;
                        }
#undef ZBase
                        continue;
                    }
                }
            }
            {
                float edge, edgeShift;

                if (sBeltSlopes < 0)
                    sBeltSlopes = getenv("WJPC_BELT_BLOCKS") == NULL && getenv("WJPC_BELT_TIERS_ALL") == NULL;
                if (VoxelMesh_BorderLevel(x, y, &edge, &edgeShift)
                 /* POL-46: a wood on the field (its ground eased with the field's) stood step faces of its own
                  * tree drawing between neighbours a fraction of a level apart: the dark flat tree squares
                  * between the crowns west of Route 119's Weather Institute. The crowns cover the rise. */
                 && !(FieldOn() && BeltIsTree(x, y) && !BeltTreeOwn(x, y)))
                {
                    if (!(sBeltSlopes && !drawn && !BeltIsTree(x, y) && !TerraceBand(x, y)))
                        EmitBorderSteps(builder, x, y, edge, edgeShift);
                    else
                        BeltSlopeSteps(builder, x, y, edge, edgeShift);
                }
                wz += edgeShift;
                lift = edge;
                if (drawn)
                {
                    /* (a ledge up is drawn a row further south, as every point of the drawing) */
                    float tier = DrawnTierLift(x, y);
                    lift += tier;
                    if (!TerraceSouthOff())
                        wz += tier;
                }
            }
            if (BeltIsTree(x, y))
            {
                /* POL-30: at the edge of the trees (a cell of another map's belt beside it) the sky showed under
                 * the leaning crowns: the cell's own drawing laid as ground there. */
                bool besideMap = VoxelWorld_GetInstanceAt(x - 1, y) || VoxelWorld_GetInstanceAt(x + 1, y)
                              || VoxelWorld_GetInstanceAt(x, y - 1) || VoxelWorld_GetInstanceAt(x, y + 1);

                /* POL-46: a wood on the field lies on the field itself (EmitFieldCell, in its grass): one ground
                 * with no gaps between cells - flat quads at eased heights showed the sky between them */
                if (!drawn && FieldOn() && !BeltTreeOwn(x, y))
                {
                    EmitFieldCell(builder, x, y);
                    continue;
                }
                /* Brennan 2026-11-20 23:18 (Route 121's west woods: "a light-blue skybox sliver is bleeding
                 * through the seam between the western trees"): inside a wood (trees all round) the cells had no
                 * ground - the crowns were meant to cover it, and where two columns of trees stand a little apart
                 * the sky showed between them in thin lines. Every wood cell has its ground now, shaded as the
                 * floor under a wood (darker than open grass). WJPC_BELT_WOOD_NO_FLOOR=1: as before. */
                static int sNoFloor = -1;
                bool inner = !besideMap && BeltIsTree(x - 1, y) && BeltIsTree(x + 1, y) && BeltIsTree(x, y - 1)
                          && BeltIsTree(x, y + 1);
                if (sNoFloor < 0)
                    sNoFloor = getenv("WJPC_BELT_WOOD_NO_FLOOR") != NULL;
                /* Brennan 2026-11-26 19:29 (#26: "thin lanes of snow between the tree rows" - north of Route 103 this
                 * floor, laid in the grass: snow in winter): laid in the wood's crowns as the floor under the other
                 * woods (WoodFloorTile, WoodFloorCrownUV), its grass only where that drawing is not in the atlas.
                 * WJPC_WOOD_INNER_GRASS=1: the grass, as before. */
                static int sInnerGrass = -1;
                bool innerFloor = false;
                if (sInnerGrass < 0)
                    sInnerGrass = getenv("WJPC_WOOD_INNER_GRASS") != NULL;
                if (!drawn && inner && !sNoFloor)
                {
                    const int fm = WoodFloorTile(x, y);
                    if (!sInnerGrass && MetatileUV(builder, fm, &u0, &v0, &u1, &v1))
                    {
                        WoodFloorCrownUV(fm, &u0, &v0, &u1, &v1);
                        innerFloor = true;
                    }
                    else
                        innerFloor = MetatileUV(builder, BeltTreeGround(x, y), &u0, &v0, &u1, &v1);
                }
                if (innerFloor)
                    VoxelMesh_Top(builder, wx, wz, lift, 0.0f, u0, v0, u1, v1, VOXEL_FACE_SHADE(0.55f));
                else if (!drawn && (besideMap
                               || !BeltIsTree(x - 1, y) || !BeltIsTree(x + 1, y) || !BeltIsTree(x, y - 1)
                               || !BeltIsTree(x, y + 1))
                 && MetatileUV(builder, BeltTreeGround(x, y), &u0, &v0, &u1, &v1))
                {
                    if (getenv("WJPC_FIELD_DUMP") != NULL)
                        fprintf(stderr, "TREEGROUND %d %d besideMap %d n %d%d%d%d\n", x, y, (int)besideMap,
                                (int)BeltIsTree(x - 1, y), (int)BeltIsTree(x + 1, y), (int)BeltIsTree(x, y - 1),
                                (int)BeltIsTree(x, y + 1));
                    VoxelMesh_Top(builder, wx, wz, lift, 0.0f, u0, v0, u1, v1, SHADE_TOP);
                    if (besideMap)
                        BeltTreeSeam(builder, x, y, lift, wz - (float)y, u0, v0, u1, v1);
                }
                continue; /* flat trunks and tilted crowns are appended later */
            }
            /* a standing cell beside a flat one of water shows its face too */
            /* (POL-30: and beside a tree cell, which stands the courses lower - EmitBorderSteps) */
            south = !BorderAt(x, y + 1) || BorderWaterLevel(x, y + 1, &level, &shift) || BeltIsTree(x, y + 1);
            east = !BorderAt(x + 1, y) || BorderWaterLevel(x + 1, y, &level, &shift) || BeltIsTree(x + 1, y);
            west = !BorderAt(x - 1, y) || BorderWaterLevel(x - 1, y, &level, &shift) || BeltIsTree(x - 1, y);
            /* Laid as drawn, a cell's top is its own drawing; stood where it
             * is tiled, the column reads the rows above it. */
            bool slopedTop = false;
            if (MetatileUV(builder, BeltMetatileFor(x, drawn ? y : y - (int)courses + 1, y),
                           &u0, &v0, &u1, &v1))
            {
                float ct[4], cz[4];
                const int kc[4][2] = { {0, 0}, {1, 0}, {1, 1}, {0, 1} };
                bool sloped = sBeltSlopes && !drawn && !TerraceBand(x, y);

                for (int k = 0; k < 4 && sloped; ++k)
                    sloped = BeltCorner(x + kc[k][0], y + kc[k][1], builder->base, &ct[k], &cz[k]);
                slopedTop = sloped;
                if (sloped)
                {
                    int topTile = BeltTopTile(VoxelWorld_BeltRing(x, y));

                    float tu0, tv0, tu1, tv1;

                    if (topTile >= 0 && MetatileUV(builder, topTile, &tu0, &tv0, &tu1, &tv1))
                        u0 = tu0, v0 = tv0, u1 = tu1, v1 = tv1;
                    /* a steep slope is cut a level a piece, each with the whole drawing (one drawing pulled
                     * over a tall slope was streaks, as EmitBorderNorth's wall) */
                    float lo = fminf(fminf(ct[0], ct[1]), fminf(ct[2], ct[3]));
                    float hi = fmaxf(fmaxf(ct[0], ct[1]), fmaxf(ct[2], ct[3]));
                    int n = (int)ceilf(hi - lo - 0.25f);

                    n = n < 1 ? 1 : n > 12 ? 12 : n;
                    for (int j = 0; j < n; ++j)
                        for (int i = 0; i < n; ++i)
                        {
                            VoxelVertex q[4];
                            const int di[4] = { 0, 1, 1, 0 }, dj[4] = { 0, 0, 1, 1 };

                            for (int k = 0; k < 4; ++k)
                            {
                                float a = (float)(i + di[k]) / n, c = (float)(j + dj[k]) / n;
                                float t = (ct[0] * (1 - a) + ct[1] * a) * (1 - c) + (ct[3] * (1 - a) + ct[2] * a) * c;
                                float zz = (cz[0] * (1 - a) + cz[1] * a) * (1 - c) + (cz[3] * (1 - a) + cz[2] * a) * c;

                                q[k] = (VoxelVertex){ wx + a, t, (float)y + c + zz, di[k] ? u1 : u0, dj[k] ? v1 : v0,
                                                      SHADE_TOP };
                            }
                            VoxelBuilder_Quad(builder, &q[0], &q[1], &q[2], &q[3]);
                        }
                }
                else
                    VoxelMesh_Top(builder, wx, wz, (float)courses + lift, 0.0f,
                                  u0, v0, u1, v1, SHADE_TOP);
            }
            /* Laid as drawn it meets the map at its own height: the map's
             * faces close every step there, and a wall of the belt's would
             * stand in the same place as the cave's north wall. */
            /* Wally's Journey PC: the wider view sees between a drawn belt's
             * rows of tops, so it keeps its faces too. */
            if (slopedTop)
            {
                /* POL-40: water and trees beside it have their walls in BeltSlopeSteps */
                south = !BorderAt(x, y + 1);
                east = !BorderAt(x + 1, y);
                west = !BorderAt(x - 1, y);
            }
            BeltCloseSeams(builder, x, y, drawn, wz);
            if (!south && !east && !west)
                continue;
            for (int h = 0; h < (int)courses; ++h)
            {
                float yBottom = (float)h + lift, yTop = (float)(h + 1) + lift;

                if (!MetatileUV(builder, BeltMetatileFor(x, drawn ? y : y - h, y),
                                &u0, &v0, &u1, &v1))
                    continue;
                if (south) VoxelMesh_South(builder, wx, wz, yBottom, yTop, 0.0f, u0, v0, u1, v1);
                if (east) VoxelMesh_East(builder, wx, wz, yBottom, yTop, 0.0f, u0, v0, u1, v1);
                if (west) VoxelMesh_West(builder, wx, wz, yBottom, yTop, 0.0f, u0, v0, u1, v1);
            }
        }
}
