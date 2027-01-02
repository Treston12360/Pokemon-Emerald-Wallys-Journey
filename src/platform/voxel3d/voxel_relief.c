/*
 * Reader for voxel/relief.bin (game data); see voxel_relief.h and the generator,
 * scripts/gen_voxel_relief.py.
 *
 * Layout (little endian):
 *   "VXL4", u16 layouts, u16 side (5)
 *   layouts x 14: u16 layout id, u16 cells, u16 width (bit 15: once a
 *                 level map's, no longer read; bit 14: wide, its
 *                 cells' heights are s16 pixels; bits 10-13: the south
 *                 seam's ease, 8 px a unit, see EaseAt), u16 height (bit 15:
 *                 drawn; bit 14: heights in units of 2 pixels; bits 10-13:
 *                 the belt's courses, see VoxelRelief_Belt), u32 offset,
 *                 s16 base (pixels: the level the whole map stands at)
 *   cells x (2 + 25): u8 x, u8 y, int8 heights[25] (row major, over the base);
 *   on a wide map x (2 + 50): u8 x, u8 y, s16 heights[25] - a mountain more
 *   than a signed byte of 2-pixel units tall (16 levels) over its base
 *
 * then the cut tiles (see VoxelRelief_Cut): u16 variants, u16 cells;
 *   variants x 36: u16 layout drawing the tileset, u16 metatile, u16 rows[16]
 *                  (bit set: background)
 *   cells x 14:    u16 layout, u8 x, u8 y, u16 variant, s16 foot (pixels),
 *                  u16 metatile of the ground behind it (0xFFFF: none),
 *                  u16 metatile its cliff walls are drawn with (0xFFFF: none),
 *                  u8 sides (bits 0-3: stretches of its west edge column, 4-7:
 *                  of its east one, that have rock for a wall to hang from),
 *                  u8 flags, `sides` bits 8-15 to VoxelRelief_Cut (1: all its
 *                  background is the plain ground behind it - written, no
 *                  longer read; 2: VOXEL_RELIEF_GOES_ON; 4:
 *                  VOXEL_RELIEF_BLOCK_WALLS; 8: VOXEL_RELIEF_THIN_DECK;
 *                  16: VOXEL_RELIEF_FACE_TOP; 32: VOXEL_RELIEF_GOES_ON_FACE; 64: VOXEL_RELIEF_GOES_ON_SOUTH)
 *   then, if the map's fixes fill its edges (VoxelRelief_EdgeFill), "EDGE",
 *   u16 stretches, u16 0; stretches x 18: u16 layout, u8 edge (1 west, 2
 *   east, 4 north, 8 south), u8 flags (2: `top` given; bits 4-7: metatile
 *   0-3 is water), s16 first, s16 last (the cells along the edge, -1 -1:
 *   all of it), s16 top (pixels over the map's base: where the fill's top
 *   stands), u16 metatiles[4] (the map's own ids: a 2x2 block tiled out as
 *   the game's border block is, VoxelRelief_EdgeFillAt)
 *   and last u32 the table's offset, "CUTS".
 *
 * A point's depth is its height in the world, its map's base and its own
 * ((u, h, v + h)), so the file does not carry it. The heights are decoded to
 * pixels at load: a drawn mountain can stand taller than a signed byte of
 * pixels.
 */
#include <math.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

/* Host tests define PORT_LOG away rather than link the console's logger. */
#ifndef PORT_LOG
#include "port_log.h"
#endif

#include "voxel_relief.h"
#include "voxel_file.h"
#include "voxel_env.h" // cached test switches (last include)
#include "voxel_thread.h"

#ifndef VOXEL_RELIEF_PATH
#define VOXEL_RELIEF_PATH "voxel/relief.bin"
#endif
#define GRID (VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE)
#define CELL_BYTES (2 + GRID)
#define WIDE_CELL_BYTES (2 + 2 * GRID)
#define ROW_BYTES 14

/*
 * Cells are searched, not indexed: every map with a ledge has a few dozen
 * lifted cells, and a dense index of each map's every cell cost more heap
 * than all of them. The generator writes them row by row, x within y.
 */
typedef struct
{
    uint16_t layoutId, width, height, count;
    int16_t base;          /* pixels */
    bool drawn;            /* the relief is all of this map's terrain */
    uint8_t belt;          /* courses the border stands, as drawn (0: as ever) */
    uint8_t ease;          /* the south seam's ease, 8 px a unit (EaseAt) */
    uint8_t easeRows;      /* the last rows it is spread over */
    int faceTile;          /* the cliff wall its cut cells hang most often, -1 */
    const uint8_t *cells;  /* into sBlob: x, y and the stored heights */
    uint8_t stride;        /* bytes a cell: CELL_BYTES, or WIDE_CELL_BYTES */
    int16_t *heights;      /* GRID per cell, pixels */
    int16_t *depths;       /* GRID per cell, pixels south a point stands; NULL: its height (StairFlights) */
    /* A drawn map's surface where it stands, for the sun to be stopped by:
     * its height (pixels) every lattice step of world X and Z, not of the
     * drawing's rows - a point of the drawing lies as far south as it is
     * high, so the table runs past the map's south edge as many cells as its
     * highest point is tall (SURFACE_SPAN at least). */
    int8_t *surface;       /* in units of surfaceUnit pixels */
    uint8_t surfaceUnit;   /* 2, or 4 where 2 do not reach its top */
    uint16_t surfaceW, surfaceH;
    float top;             /* its highest point, tiles */
} ReliefLayout;

#define SURFACE_SPAN 6
/* A rise between two lattice points of a drawing's column this high (pixels)
 * is a wall, not a slope (BuildSurface): half a level. */
#define SURFACE_WALL 8

/*
 * The cells last found, by their place in an 8x8 tiling of the layout: a
 * ground cell asks for itself, its eight neighbours (the face terms), its depth,
 * lift and shift and its walls' neighbours, a dozen and more searches of the
 * same few cells, and a ray over a mountain asks again cell by cell. Exact: a
 * cell is known by its layout and place, and a miss only searches. Cleared
 * with the layouts it points at (VoxelRelief_Shutdown).
 */
#define FIND_MEMO_SIDE 8u
typedef struct
{
    const ReliefLayout *layout;
    int16_t x, y;
    int k;
} FindMemo;
static VOXEL_TLS FindMemo sFindMemo[FIND_MEMO_SIDE * FIND_MEMO_SIDE]; /* (per thread: audit step 4) */

static int Find(const ReliefLayout *l, const VoxelMapInstance *inst, int x, int y);

/* The rows a south seam's ease is spread over (VoxelRelief_Stretch): six a
 * level, at most half the map; voxel_relief_fixes.py ease_rows. */
static unsigned EaseRows(const ReliefLayout *l)
{
    unsigned rows = (6u * 8u * l->ease + 15u) / 16u;

    return rows < l->height / 2u ? rows : l->height / 2u;
}
static bool BuildSurface(ReliefLayout *l);

/*
 * POL-44 (Brennan 2026-11-16: "the stairs leading up to the lifts east of lavaridge go straight up instead of
 * staggering like real stairs"). A flight of stairs drawn up a cliff face is drawn as tall as the face (its rows as
 * many as the pixels it climbs), so read as the drawing (every point at (u, h, v + h)) it stands straight up like
 * the face - Emerald 3DS's way too. Brennan (asked where the room for a slope comes from, 2026-11-17): "Half and
 * half" - half a flight out onto the ground in front, half cut back into the cliff top. So a listed flight is laid
 * as steps: each drawn step (8 rows: its tread rows 0-3, its riser's nose and face rows 4-7) a tread 8 px deep,
 * level, then a riser 8 px tall, straight down; the flight from `rise` px up to the ground, its middle where the
 * face was. The cliff top's cells north of it (`lip` rows) are drawn shorter, back to where the top tread starts.
 * Only the cells' depths change, and their heights by step: what stands on them (the player) climbs the treads.
 * WJPC_STAIRS_UPRIGHT=1: as drawn (upright).
 */
typedef struct
{
    uint16_t layout;
    uint8_t x0, x1;   /* the flight's columns */
    uint8_t row;      /* its top drawn row of cells */
    uint8_t steps;    /* drawn steps, 8 rows each */
    uint8_t lip;      /* cliff-top cells north of it laid shorter */
} StairFlight;

static const StairFlight sStairFlights[] = {
    /* Route 112, up to the cable car station (metatiles 0xaf, 0xcf, rows 41-43) */
    {28 /* LAYOUT_ROUTE112 */, 20, 21, 41, 6, 2},
};

static int16_t *DepthsOf(ReliefLayout *l)
{
    if (l->depths == NULL)
    {
        l->depths = malloc((size_t)(l->count ? l->count : 1) * GRID * sizeof(int16_t));
        if (l->depths == NULL)
            return NULL;
        memcpy(l->depths, l->heights, (size_t)l->count * GRID * sizeof(int16_t));
    }
    return l->depths;
}

static int FindIn(const ReliefLayout *l, int x, int y)
{
    for (unsigned k = 0; k < l->count; ++k)
    {
        const uint8_t *c = l->cells + (unsigned)k * l->stride;
        if (c[0] == x && c[1] == y)
            return (int)k;
    }
    return -1;
}

/*
 * Project QA Change 13 (Brennan, Change 12 Route114_08 box 0 "weird spike"; 2026-12-17 "Keep trying"): a point stands
 * as far south as it is high, so where low ground meets the foot of a higher ledge just south of it (Route 114's rock
 * steps at a ledge's back), the ledge's north edge stood further south than the low ground's south edge, and the
 * space between was filled by a slanted sheet - a wedge. There the low cell's south edge points stand as far south
 * as the ledge's north edge (their depth, not their height): the low ground runs on under the ledge's front. Only
 * the layouts listed (Route 114, layout 30). WJPC_UNDER_LEDGES_OFF=1: none.
 */
static const uint16_t sUnderLedgeLayouts[] = { 30 /* LAYOUT_ROUTE114 */ };

static void UnderLedges(ReliefLayout *l)
{
    const unsigned n = VOXEL_RELIEF_SIDE, last = (VOXEL_RELIEF_SIDE - 1) * VOXEL_RELIEF_SIDE;
    bool listed = false;
    int16_t *depths;

    for (unsigned i = 0; i < sizeof(sUnderLedgeLayouts) / sizeof(sUnderLedgeLayouts[0]); ++i)
        listed = listed || sUnderLedgeLayouts[i] == l->layoutId;
    if (!listed || getenv("WJPC_UNDER_LEDGES_OFF") != NULL)
        return;
    for (unsigned k = 0; k < l->count; ++k)
    {
        const uint8_t *c = l->cells + (unsigned)k * l->stride;
        int south = FindIn(l, c[0], c[1] + 1);
        if (south < 0)
            continue;
        for (unsigned col = 0; col < n; ++col)
        {
            int16_t low = l->heights[k * GRID + last + col], high = l->heights[(unsigned)south * GRID + col];
            if (high < low + 8)
                continue;
            if ((depths = DepthsOf(l)) == NULL)
                return;
            if (depths[k * GRID + last + col] < high)
                depths[k * GRID + last + col] = high;
        }
    }
}

/*
 * POL-47 (Brennan 2026-11-19 01:52, Routes 115 and 116: "every staircase is pasted flat onto a 90-degree vertical
 * cliff wall ... update our global terrain/metatile mesher so that every stair metatile across the entire region is
 * built as a true 3D sloped staircase"): stairs found, not listed. A stair cell is one the player walks on (collision
 * 0) whose relief climbs steeply up its rows - 12 px or more over the cell, as only a flight drawn up a face does
 * (walkable slopes climb a few px). A column's run of them is a flight; neighbouring columns with the same run one
 * flight. Each is laid as POL-44's Route 112 flight: half out, half into the cliff top (Brennan 2026-11-17 "Half and
 * half"). WJPC_STAIRS_LISTED=1: only the table.
 */
extern int Port_LayoutCollision(int id, int x, int y);
extern int Port_LayoutMetatile(int id, int x, int y);

/* the stair metatiles: the General tileset's stone flight (0AF left half, 0CF right half - Routes 112, 115, 116 ...).
 * (Found by their walkable steep relief alone, ledges and slopes came too.) */
extern bool Port_LayoutSecondaryStair(int id, int metatile);
extern bool Port_LayoutStairsOut(int id);
extern bool Port_LayoutJaggedStairs(int id);   /* (Jagged Pass and the layouts laid as it: voxel3d_pc.c) */
static bool StairMetatileOf(int layoutId, int mt)
{
    return mt == 0x0AF || mt == 0x0CF || Port_LayoutSecondaryStair(layoutId, mt);
}
#define StairMetatile(mt) StairMetatileOf(l->layoutId, (mt))
#define MAX_FOUND_FLIGHTS 96
typedef struct
{
    uint8_t x0, x1, row, rows;
    int16_t bottom, rise;     /* px: the flight's foot's height, its climb */
} FoundFlight;

static int CellRise(const ReliefLayout *l, int k, int16_t *topH, int16_t *botH)
{
    const int16_t *g = l->heights + (unsigned)k * GRID;
    int mid = VOXEL_RELIEF_SIDE / 2;
    *topH = g[mid];
    *botH = g[(VOXEL_RELIEF_SIDE - 1) * VOXEL_RELIEF_SIDE + mid];
    return *topH - *botH;
}

static unsigned DetectFlights(const ReliefLayout *l, FoundFlight *out)
{
    unsigned n = 0;

    if (getenv("WJPC_STAIRS_LISTED") != NULL)
        return 0;
    for (int x = 0; x < l->width; ++x)
        for (int y = 0; y < l->height; ++y)
        {
            int16_t t, b, topH = 0, botH = 0;
            int y0 = y, k;

            while (y < l->height && StairMetatile(Port_LayoutMetatile(l->layoutId, x, y)) && (k = FindIn(l, x, y)) >= 0
                   && CellRise(l, k, &t, &b) >= 4)
            {
                if (y == y0)
                    topH = t;
                botH = b;
                ++y;
            }
            if (y == y0 && getenv("WJPC_STAIRS_DUMP") != NULL && StairMetatile(Port_LayoutMetatile(l->layoutId, x, y)))
            {
                int kk = FindIn(l, x, y);
                int16_t tt = 0, bb = 0;
                int rr = kk >= 0 ? CellRise(l, kk, &tt, &bb) : -999;
                fprintf(stderr, "STAIRSKIP layout %u x %d y %d cell %d rise %d top %d bot %d\n", l->layoutId, x, y, kk, rr, tt, bb);
            }
            /* (two rows at least: a one-row drop the player walks onto is a ledge, jumped down, not stairs) */
            if (y - y0 < 1 || topH - botH < 8)
            {
                if (y > y0 && getenv("WJPC_STAIRS_DUMP") != NULL)
                    fprintf(stderr, "STAIRLOW layout %u x %d rows %d-%d top %d bot %d\n", l->layoutId, x, y0, y - 1, topH, botH);
                continue;
            }
            /* the same run in the column to the west: one flight */
            {
                bool merged = false;
                for (unsigned f = 0; f < n && !merged; ++f)
                    if (out[f].x1 == x - 1 && out[f].row == y0 && out[f].rows == y - y0)
                    {
                        out[f].x1 = (uint8_t)x;
                        merged = true;
                    }
                if (merged)
                    continue;
            }
            if (n < MAX_FOUND_FLIGHTS)
            {
                out[n].x0 = out[n].x1 = (uint8_t)x;
                out[n].row = (uint8_t)y0;
                out[n].rows = (uint8_t)(y - y0);
                out[n].bottom = botH;
                out[n].rise = (int16_t)(topH - botH);
                ++n;
            }
        }
    return n;
}

static bool LayFlight(ReliefLayout *l, int x0, int x1, int row, int rows, int bottom, int rise, int lip);

/*
 * POL-51 (Brennan 2026-11-19 16:4x, Mt Pyre, "Option C": solid stepped stairs, "zero see-through gaps from the sides
 * or underneath", "the top step flush with the upper grass ... no floating white bar"): a found flight is laid
 * wholly out in front of its face (sFlightOut): its top tread starts at the face, level with the ground above it,
 * nothing is cut back into that ground (no lip), and its last point comes down to the ground below. Its profile is
 * kept (sLaid) so the builder closes its sides down to its foot (VoxelRelief_FlightSide). WJPC_STAIRS_HALF=1: half
 * out, half into the cliff top, as before (POL-47).
 */
static bool sFlightOut, sFlightIn;
static int sRecess;   /* recessed: how far into the cliff top, px (<= the run) */
static int sOutToo;   /* recessed, and this far out over the floor in front too, px (Victory Road B2F) */
static int sOutRows;  /* (Victory Road 1F/B1F) the floor rows in front squeezed to make that room, 0: none */
#define MAX_LAID 256
#define MAX_PROFILE 65
typedef struct
{
    uint16_t layoutId;
    uint8_t x0, x1, row, rows;
    int16_t bottom, rise;
    uint8_t lip;
    bool in;
    bool half;      /* laid half out of its face and half into it (a listed flight: Route 112's) */
    int16_t face;   /* layout pixels: where its face stood (v + h), the line between the two halves */
    uint8_t n;
    int16_t z[MAX_PROFILE], h[MAX_PROFILE];   /* layout pixels: z = v + depth (world, as far south), h height */
} LaidFlight;
static LaidFlight sLaid[MAX_LAID];
static unsigned sLaidCount;

/* a flight laid half and half beside cell (x, y): TRUE, and where its face stood (world z) */
/* Is (x, y) a cell of a flight of stairs laid as steps (LayFlight, LayRampFlight's)? (Project QA Change 13: its
 * quads lit one by one - VoxelMesh's EmitReliefUV - so treads and risers read) */
bool VoxelRelief_InFlight(const VoxelMapInstance *inst, int x, int y)
{
    int lx, ly;

    if (inst == NULL)
        return false;
    lx = x - inst->originX;
    ly = y - inst->originY;
    for (unsigned f = 0; f < sLaidCount; ++f)
    {
        const LaidFlight *L = &sLaid[f];
        if (L->layoutId == (uint16_t)inst->layoutId && ly >= L->row && ly < L->row + L->rows && lx >= L->x0 && lx <= L->x1)
            return true;
    }
    return false;
}

bool VoxelRelief_FlightHalf(const VoxelMapInstance *inst, int x, int y, float *faceZ)
{
    int lx, ly;

    if (inst == NULL)
        return false;
    lx = x - inst->originX;
    ly = y - inst->originY;
    for (unsigned f = 0; f < sLaidCount; ++f)
    {
        const LaidFlight *L = &sLaid[f];
        if (L->layoutId != (uint16_t)inst->layoutId || ly != L->row || (lx != L->x0 && lx != L->x1))
            continue;
        if (!L->half)
            return false;
        *faceZ = (float)inst->originY + L->face / 16.0f;
        return true;
    }
    return false;
}

bool VoxelRelief_FlightSide(const VoxelMapInstance *inst, int x, int y, int *side, unsigned *n,
                            float *z, float *h, float *foot, float *topH, bool *in)
{
    int lx, ly;

    if (inst == NULL)
        return false;
    lx = x - inst->originX;
    ly = y - inst->originY;
    for (unsigned f = 0; f < sLaidCount; ++f)
    {
        const LaidFlight *L = &sLaid[f];
        if (L->layoutId != (uint16_t)inst->layoutId || ly != L->row || (lx != L->x0 && lx != L->x1))
            continue;
        *side = (lx == L->x0 ? 1 : 0) | (lx == L->x1 ? 2 : 0);
        *n = L->n;
        for (unsigned q = 0; q < L->n; ++q)
        {
            z[q] = (float)inst->originY + L->z[q] / 16.0f;
            h[q] = L->h[q] / 16.0f;
        }
        *foot = L->bottom / 16.0f;
        *topH = (L->bottom + L->rise) / 16.0f;
        *in = L->in;
        return true;
    }
    return false;
}

/*
 * POL-51 (Brennan 2026-11-19, Mt Pyre, "Option C": "Keep the 3D stepped stair treads ... fill in the entire volume
 * underneath and on the left/right sides ... Align the bottom step flush with the lower grass and the top step flush
 * with the upper grass so there is no floating white bar"): a flight whose relief is already a slope in the world
 * (the generator's ramp, Mt Pyre outside: its top and bottom edges lie apart in the world, not one upright face) is
 * stepped inside that same footprint - its top edge stays the upper ground's (height and place), its bottom edge the
 * lower ground's, and between them treads and upright risers (8 px each) at even spacing. Nothing is moved out of or
 * into the cliff (LayFlight's half and half, made for a flight drawn upright on a face). Column by column, each
 * column's own top and bottom. Returns false (LayFlight lays it) for an upright flight. WJPC_STAIRS_RAMP_OLD=1: off.
 */
static bool LayRampFlight(ReliefLayout *l, int x0, int x1, int row, int rows)
{
    enum { MAXP = 4 * 16 + 1 };
    const int P = rows * (VOXEL_RELIEF_SIDE - 1) + 1;
    int16_t *depths = DepthsOf(l);
    bool ramp = false;

    if (getenv("WJPC_STAIRS_RAMP_OLD") != NULL || depths == NULL || P > MAXP || rows < 1)
        return false;
    /* a ramp: the column's top and bottom edges are apart in the world (z = v + depth) */
    {
        int kt = FindIn(l, x0, row), kb = FindIn(l, x0, row + rows - 1);
        const int mid = VOXEL_RELIEF_SIDE / 2, last = VOXEL_RELIEF_SIDE - 1;
        if (kt < 0 || kb < 0)
            return false;
        int zt = 16 * row + depths[kt * GRID + mid];
        int zb = 16 * (row + rows) + depths[kb * GRID + last * VOXEL_RELIEF_SIDE + mid];
        ramp = zb - zt > 6;
    }
    if (getenv("WJPC_STAIRS_DUMP") != NULL)
    {
        int kt = FindIn(l, x0, row), kb = FindIn(l, x0, row + rows - 1);
        fprintf(stderr, "RAMP? layout %u x %d-%d row %d rows %d ramp %d zt %d zb %d\n", l->layoutId, x0, x1, row, rows,
                (int)ramp, 16 * row + depths[kt * GRID + 2], 16 * (row + rows) + depths[kb * GRID + 22]);
    }
    if (!ramp)
        return false;
    for (int x = x0; x <= x1; ++x)
        for (int i = 0; i < VOXEL_RELIEF_SIDE; ++i)
        {
            int hs[MAXP], zs[MAXP], n = 0;
            int kt = FindIn(l, x, row), kb = FindIn(l, x, row + rows - 1);
            const int last = VOXEL_RELIEF_SIDE - 1;
            if (kt < 0 || kb < 0)
                continue;
            int T = l->heights[kt * GRID + i], B = l->heights[kb * GRID + last * VOXEL_RELIEF_SIDE + i];
            int zt = 16 * row + depths[kt * GRID + i];
            int zb = 16 * (row + rows) + depths[kb * GRID + last * VOXEL_RELIEF_SIDE + i];
            int steps = (T - B + 4) / 8;
            if (steps < 1 || zb <= zt)
                continue;
            if (2 * steps + 1 > P)
                steps = (P - 1) / 2;
            /* the profile: (zt, T), then per step its riser down and its tread on, the last tread to (zb, B) */
            {
                float L = (float)(zb - zt) / (float)steps;
                hs[n] = T; zs[n] = zt; ++n;
                for (int s2 = 0; s2 < steps; ++s2)
                {
                    int zr = zt + (int)(L * s2 + 0.5f);
                    int hd = s2 == steps - 1 ? B : T - (T - B) * (s2 + 1) / steps;
                    if (s2 > 0) { hs[n] = hs[n - 1]; zs[n] = zr; ++n; }   /* the tread's end, at the riser */
                    hs[n] = hd; zs[n] = zr; ++n;                          /* the riser's foot */
                }
                hs[n] = B; zs[n] = zb; ++n;
                if (zs[0] == zs[1]) { /* the first riser at the top edge: keep the top's own point first */ }
            }
            /* more lattice points than the profile has: split the longest tread */
            while (n < P)
            {
                int best = -1, bl = 0;
                for (int q = 0; q + 1 < n; ++q)
                    if (hs[q] == hs[q + 1] && zs[q + 1] - zs[q] > bl)
                        bl = zs[q + 1] - zs[q], best = q;
                if (best < 0)
                    best = n - 2;
                for (int q = n; q > best + 1; --q)
                    hs[q] = hs[q - 1], zs[q] = zs[q - 1];
                hs[best + 1] = hs[best];
                zs[best + 1] = (zs[best] + zs[best + 2]) / 2;
                ++n;
            }
            for (int q = 0; q < P && q < n; ++q)
            {
                int r = q / last, j = q % last;
                if (q == P - 1)
                    r = rows - 1, j = last;
                int k = FindIn(l, x, row + r);
                int v = 16 * (row + r) + 4 * j;
                if (k < 0)
                    continue;
                l->heights[k * GRID + j * VOXEL_RELIEF_SIDE + i] = (int16_t)hs[q];
                depths[k * GRID + j * VOXEL_RELIEF_SIDE + i] = (int16_t)(zs[q] - v);
                /* a row's first point is the row above's last: the same */
                if (j == 0 && r > 0)
                {
                    int kp = FindIn(l, x, row + r - 1);
                    if (kp >= 0)
                    {
                        l->heights[kp * GRID + last * VOXEL_RELIEF_SIDE + i] = (int16_t)hs[q];
                        depths[kp * GRID + last * VOXEL_RELIEF_SIDE + i] = (int16_t)(zs[q] - (v));
                    }
                }
            }
        }
    return true;
}

/*
 * Brennan 2026-11-29 02:07 (north of Mauville, Route 111's south rows: "its the top set of stairs that look flat"): a
 * flight is recessed into the flat cliff top above it (POL-51), but only cells the relief records can be laid shorter,
 * and plain flat ground at the map's base is not recorded - so a flight under such ground had nothing to cut into and
 * stood upright, its steps painted on the face. Such cells are recorded now (flat, at the base) before the flight is
 * laid: the rows above a flight whose top is at the base, while they are flat ground (up to `rows`). A cell the
 * relief does not record is flat at height 0 (Sample: no grid, 0). WJPC_STAIRS_NO_NEW_CELLS=1: as before.
 */
static void RecordFlatAbove(ReliefLayout *l, int x0, int x1, int row, int rows)
{
    int add[64][2];
    unsigned n = 0;

    if (getenv("WJPC_STAIRS_NO_NEW_CELLS") != NULL)
        return;
    for (int r = row - 1; r >= 0 && r >= row - rows; --r)
    {
        bool flat = true;
        unsigned before = n;
        for (int x = x0; x <= x1 && flat; ++x)
        {
            int k = FindIn(l, x, r);
            if (k >= 0)
            {
                for (int g = 0; g < GRID && flat; ++g)
                    flat = l->heights[k * GRID + g] == 0;
            }
            else if (n < 64)
            {
                add[n][0] = x;
                add[n][1] = r;
                n++;
            }
        }
        if (!flat)
        {
            n = before;
            break;
        }
    }
    if (n == 0)
        return;
    {
        unsigned count = l->count + n, a = 0, b = 0, o = 0;
        uint8_t *cells = calloc(count, l->stride);
        int16_t *heights = calloc((size_t)count * GRID, sizeof(int16_t));
        int16_t *depths = l->depths != NULL ? calloc((size_t)count * GRID, sizeof(int16_t)) : NULL;
        /* (new cells sorted in row order, x within y, as the search wants) */
        for (unsigned i = 1; i < n; ++i)
            for (unsigned j = i; j > 0 && (add[j - 1][1] > add[j][1] || (add[j - 1][1] == add[j][1] && add[j - 1][0] > add[j][0])); --j)
            {
                int tx = add[j][0], ty = add[j][1];
                add[j][0] = add[j - 1][0];
                add[j][1] = add[j - 1][1];
                add[j - 1][0] = tx;
                add[j - 1][1] = ty;
            }
        if (cells == NULL || heights == NULL || (l->depths != NULL && depths == NULL))
        {
            free(cells);
            free(heights);
            free(depths);
            return;
        }
        while (a < l->count || b < n)
        {
            const uint8_t *c = a < l->count ? l->cells + a * l->stride : NULL;
            unsigned keyA = c != NULL ? ((unsigned)c[1] << 8 | c[0]) : 0xFFFFFFFFu;
            unsigned keyB = b < n ? ((unsigned)add[b][1] << 8 | (unsigned)add[b][0]) : 0xFFFFFFFFu;
            if (keyA < keyB)
            {
                memcpy(cells + o * l->stride, c, l->stride);
                memcpy(heights + o * GRID, l->heights + a * GRID, GRID * sizeof(int16_t));
                if (depths != NULL)
                    memcpy(depths + o * GRID, l->depths + a * GRID, GRID * sizeof(int16_t));
                a++;
            }
            else
            {
                cells[o * l->stride] = (uint8_t)add[b][0];
                cells[o * l->stride + 1] = (uint8_t)add[b][1];
                b++; // (heights 0: flat at the base)
            }
            o++;
        }
        free(l->heights);
        l->heights = heights;
        if (depths != NULL)
        {
            free(l->depths);
            l->depths = depths; // (new cells: depth 0, as a cell's own height there)
        }
        l->cells = cells; // (the old cells were the blob's: left there)
        l->count = (uint16_t)count;
        memset(sFindMemo, 0, sizeof(sFindMemo));
        if (getenv("WJPC_STAIRS_DUMP") != NULL)
            fprintf(stderr, "FLATCELLS layout %u x %d-%d above row %d: %u recorded\n", l->layoutId, x0, x1, row, n);
    }
}

static bool StairFlights(ReliefLayout *l)
{
    const char *env = getenv("WJPC_STAIRS_UPRIGHT");
    FoundFlight found[MAX_FOUND_FLIGHTS];
    unsigned nf;
    bool listed = false;

    if (env != NULL && env[0] == '1')
        return true;
    /* Brennan 2026-11-29 02:07 (Route 112's flight, laid half and half: "stairs bottom looks raised or open at the
     * bottom not flush with the ground, when going up it you flicker/jumping/sinking"): it is laid as every other flight
     * now (found, recessed into the cliff top - POL-51 "Recess every staircase back into the cliff footprint ... zero
     * protrusion"). WJPC_STAIRS_R112_HALF=1: half and half, as before. */
    for (unsigned f = 0; getenv("WJPC_STAIRS_R112_HALF") != NULL && f < sizeof(sStairFlights) / sizeof(sStairFlights[0]); ++f)
    {
        const StairFlight *s = &sStairFlights[f];
        if (l->layoutId != s->layout)
            continue;
        listed = true;
        if (!LayFlight(l, s->x0, s->x1, s->row, (8 * s->steps + 15) / 16, 0, 8 * s->steps, s->lip))
            return false;
    }
    if (listed)
        return true;
    nf = DetectFlights(l, found);
    for (unsigned f = 0; f < nf; ++f)
    {
        if (getenv("WJPC_STAIRS_DUMP") != NULL)
            fprintf(stderr, "STAIRS layout %u x %d-%d row %d rows %d bottom %d rise %d\n", l->layoutId, found[f].x0,
                    found[f].x1, found[f].row, found[f].rows, found[f].bottom, found[f].rise);
        /* POL-51 (Brennan 17:23: "Recess every staircase back into the cliff footprint so the top step meets the
         * upper grass edge and the bottom step ends cleanly at the cliff base line - zero protrusion"): wholly into
         * the cliff top (sFlightIn), the ground above shortened to make room. WJPC_STAIRS_OUT=1: wholly out (16:4x
         * try); WJPC_STAIRS_HALF=1: half and half (POL-47). */
        /* (Meteor Falls' one-wide rock stairs stand out in front of their face - Brennan 2026-11-23 06:28 "fixed
         * to be actual stairs": recessed, each was a dark pit in the narrow rock; Port_LayoutStairsOut) */
        sFlightOut = getenv("WJPC_STAIRS_OUT") != NULL || Port_LayoutStairsOut((int)l->layoutId);
        sFlightIn = !sFlightOut && getenv("WJPC_STAIRS_HALF") == NULL;
        {
            int run = 8 * ((found[f].rise + 4) / 8);
            int lip = sFlightOut ? 0 : sFlightIn ? run / 16 + 2 : 2;
            /* (the ground cut back for it is only the flat ground above the flight at its top's height: five rows
             * back it took in Mt Pyre's rock mound - a hole. Fewer flat rows: recessed as far as they let it) */
            sRecess = run;
            if (sFlightIn && found[f].bottom + found[f].rise == 0)
                RecordFlatAbove(l, found[f].x0, found[f].x1, found[f].row, run / 16 + 2);
            if (sFlightIn)
            {
                int flat = 0, topH = found[f].bottom + found[f].rise;
                for (int r = found[f].row - 1; r >= 0 && flat < lip; --r, ++flat)
                {
                    bool ok = true;
                    for (int x = found[f].x0; x <= found[f].x1 && ok; ++x)
                    {
                        int k = FindIn(l, x, r);
                        if (k < 0) { ok = false; break; }
                        for (int g = 0; g < GRID && ok; ++g)
                            ok = l->heights[k * GRID + g] == topH;
                    }
                    if (!ok)
                        break;
                }
                /* (Brennan 21:17: "a full 1-tile-wide flat green grass landing/walkway at the top of the stairs
                 * before the next cliff wall rises": the last flat row is never cut back) */
                lip = flat > 0 ? flat - 1 : 0;
                if (lip > run / 16 + 2)
                    lip = run / 16 + 2;
                if (16 * lip - 4 < sRecess)
                    sRecess = 16 * lip - 4 > 0 ? 16 * lip - 4 : 0;
                /* (Brennan 2026-11-24 21:12, Victory Road B2F: "stairs ... way to steep and not natural"; asked, "Run
                 * back into ledge". Its lower flight's ledge is two rows deep: 12 px of a 48 px climb, near upright.
                 * There the whole ledge is cut back (no landing row: the ledge's own rows each side are it), and
                 * what is still short runs out over the floor row in front. WJPC_VR_STAIRS_SHALLOW=1: as the rest.
                 * Brennan 22:02 ("is it walkable? It looks to barely have any room in front"): that floor row is the
                 * one-tile walkway to the stairs, and the stairs' foot out on it stood the player knee-deep in the bottom
                 * step - kept clear (steeper, ~60 degrees). WJPC_VR_STAIRS_OUT=1: out over it, as N65) */
                sOutToo = 0;
                sOutRows = 0;
                /* (Brennan 2026-11-24 22:31, Victory Road 1F: "I do not like those stairs. They go all the way up to the
                 * edge and you can't go around them. They go too far into the top of the ground. Revert that change and
                 * make them go more outwards so that ... you can end up on the top part flat and not on an edge". On
                 * 1F and B1F a flight is cut at most two rows into the ledge, its top row always left flat; the rest of
                 * its run is out in front, the floor rows before it (up to two, 8 px each) drawn that much shorter so
                 * the stairs' foot never stands on the floor the player stands on. WJPC_VR_STAIRS_DEEP=1: as N66) */
                /* (Jagged Pass the same, 2026-11-27, but never cut back at all: most of its flights have one flat
                 * row above them, nothing to cut into, and the three that could were sunk in a dark slot beside flights
                 * standing out. All run out over the floor rows in front alike, those drawn shorter - the player in
                 * front stands past the foot. WJPC_JAGGED_STAIRS_RECESS=1: cut back as Victory Road's) */
                /* (Southern Island, 2026-12-01 Project QA C5 - Brennan 2026-11-30 "Some stairs not 3D": its upper flight
                 * has one flat row above it, the landing never cut back, so it had no room at all - upright, steps
                 * painted on a slab. As Victory Road's: cut at most two rows in, the rest out over the flat ground
                 * in front, that drawn shorter. WJPC_SI_STAIRS_OLD=1: as before) */
                bool southern = l->layoutId == 290 && getenv("WJPC_SI_STAIRS_OLD") == NULL;
                /* (Route 114, Project QA Change 13 - Brennan 2026-12-17 20:16 "no 3D stairs": the lower of each pair of
                 * flights south of the Lanette's house path has one flat row above it, recess 0 - upright, the steps
                 * painted on a slab. As Southern Island's. WJPC_R114_STAIRS_OLD=1: as before) */
                southern = southern || (l->layoutId == 30 && getenv("WJPC_R114_STAIRS_OLD") == NULL);
                /* (Sky Pillar's top, Project QA Change 14 - Brennan: "the stairs are too far up and you cant go around the top of
                 * them to go to rayquaza": cut two rows into the upper floor. Not cut into it at all now: they come down in
                 * front of the wall, 24 px out, the three rows of the lower floor before them drawn that much shorter - who
                 * walks there stands before the lowest step, never in it. WJPC_SKY_PILLAR_STAIRS_IN=1: as before) */
                if ((l->layoutId == 331 || l->layoutId == 438) && getenv("WJPC_SKY_PILLAR_STAIRS_IN") == NULL)
                    lip = 0, sRecess = 0, sOutToo = 24, sOutRows = 3;
                else if ((l->layoutId == 163 || l->layoutId == 285 || Port_LayoutJaggedStairs((int)l->layoutId) || southern) && getenv("WJPC_VR_STAIRS_DEEP") == NULL)
                {
                    int bottomRow = found[f].row + found[f].rows, k = 0;
                    const int lipCut = lip > 2 ? 2 : lip;
                    if (lip > 2)
                        lip = 2;
                    if (Port_LayoutJaggedStairs((int)l->layoutId) && getenv("WJPC_JAGGED_STAIRS_RECESS") == NULL)
                        lip = 0;
                    sRecess = 16 * lip - 4 > 0 ? (16 * lip - 4 < run ? 16 * lip - 4 : run) : 0;
                    for (; k < 2 && bottomRow + k < l->height; ++k)
                    {
                        bool floor = true;
                        for (int x = found[f].x0; x <= found[f].x1 && floor; ++x)
                        {
                            int c = FindIn(l, x, bottomRow + k);
                            /* (a cell the relief doesn't list is flat at 0: Route 116's lower flights stand on it -
                             * Brennan 2026-12-03 "One stair is still not 3D") */
                            if (c < 0 && found[f].bottom == 0 && getenv("WJPC_JAGGED_NO_ROOM_FLAT") == NULL)
                                continue;
                            if (c < 0) { floor = false; break; }
                            for (int g = 0; g < GRID && floor; ++g)
                                floor = l->heights[c * GRID + g] == found[f].bottom;
                        }
                        if (!floor)
                            break;
                    }
                    if (sRecess < run && k > 0)
                    {
                        sOutToo = run - sRecess < 8 * k ? run - sRecess : 8 * k;
                        sOutRows = k;
                    }
                    /* (Project QA, Brennan 2026-12-03 on the review page, Route 116: "One stair is still not 3D" - a
                     * flight laid as Jagged Pass's with no flat floor in front to run out over (its foot on the sloping
                     * ground's edge) stayed upright, steps painted on its face: cut back into the ledge above instead,
                     * as Victory Road's. WJPC_JAGGED_NO_ROOM_FLAT=1: as before) */
                    else if (k == 0 && sRecess == 0 && lipCut > 0 && Port_LayoutJaggedStairs((int)l->layoutId)
                             && getenv("WJPC_JAGGED_NO_ROOM_FLAT") == NULL)
                    {
                        lip = lipCut;
                        sRecess = 16 * lip - 4 < run ? 16 * lip - 4 : run;
                    }
                }
                else if ((l->layoutId == 163 || l->layoutId == 285 || l->layoutId == 286) /* Victory Road */ && sRecess < run
                 && getenv("WJPC_VR_STAIRS_SHALLOW") == NULL)
                {
                    int bottomRow = found[f].row + found[f].rows;
                    bool floor = bottomRow < l->height;
                    lip = flat < run / 16 + 2 ? flat : run / 16 + 2;
                    sRecess = 16 * lip - 4 > 0 ? (16 * lip - 4 < run ? 16 * lip - 4 : run) : 0;
                    for (int x = found[f].x0; x <= found[f].x1 && floor; ++x)
                    {
                        int k = FindIn(l, x, bottomRow);
                        if (k < 0) { floor = false; break; }
                        for (int g = 0; g < GRID && floor; ++g)
                            floor = l->heights[k * GRID + g] == found[f].bottom;
                    }
                    if (floor && sRecess < run && getenv("WJPC_VR_STAIRS_OUT") != NULL)
                        sOutToo = run - sRecess < 12 ? run - sRecess : 12;
                }
                if (getenv("WJPC_STAIRS_DUMP") != NULL)
                    fprintf(stderr, "RECESS layout %u x %d-%d row %d: flat rows %d, recess %d of %d, out %d over %d rows\n",
                            l->layoutId, found[f].x0, found[f].x1, found[f].row, flat, sRecess, run, sOutToo, sOutRows);
            }
            if (!LayFlight(l, found[f].x0, found[f].x1, found[f].row, found[f].rows, found[f].bottom, found[f].rise, lip))
                return false;
        }
        sFlightOut = sFlightIn = false;
        sOutToo = 0;
        sOutRows = 0;
        if (getenv("WJPC_STAIRS_CELLS") != NULL && atoi(getenv("WJPC_STAIRS_CELLS")) == (int)l->layoutId)
        {
            int16_t *dd = DepthsOf(l);
            for (int yy = found[f].row - 5; yy < found[f].row + found[f].rows + 1; ++yy)
                for (int xx = found[f].x0 - 1; xx <= found[f].x1 + 1; ++xx)
                {
                    int kk = FindIn(l, xx, yy);
                    fprintf(stderr, "CELL %d,%d k%d:", xx, yy, kk);
                    for (int jj = 0; kk >= 0 && jj < 5; ++jj)
                        fprintf(stderr, " %d/%d", l->heights[kk * GRID + jj * 5 + 2], 16 * yy + 4 * jj + dd[kk * GRID + jj * 5 + 2]);
                    fprintf(stderr, "\n");
                }
        }
    }
    return true;
}

/* a flight: `rows` cells from `row` down, from bottom+rise px at its top to `bottom` at its foot, as steps (8 px tread,
 * 8 px riser); half out onto the ground, half into the cliff top; `lip` cells north of it laid back to its top tread */
static bool LayFlight(ReliefLayout *l, int x0, int x1, int row, int rows, int bottom, int rise, int lip)
{
    int steps = (rise + 4) / 8, top = 16 * row, n_all = rows * (VOXEL_RELIEF_SIDE - 1);
    /* the face stood at v + h = top + bottom + rise (as drawn); the top tread starts half a flight back */
    int recessUsed = sRecess < 8 * steps ? sRecess : 8 * steps;
    int span = recessUsed + (sFlightIn ? sOutToo : 0);   /* the run of a recessed flight: in, and out (sOutToo) */
    int z0 = top + bottom + rise - (sFlightOut ? 0 : sFlightIn ? recessUsed : (8 * steps) / 2);
    LaidFlight *laid = NULL;
    /* Brennan 2026-11-21 17:25 (image 4, Route 112: "a light-blue skybox gap is peeking through the side of the
     * steps"): a flight laid half and half (the listed ones: Route 112's) kept no profile, so its sides were never
     * closed (EmitFlightSides) - a sliver of sky at every step. It keeps one now, with where its face stood.
     * WJPC_STAIRS_HALF_OPEN=1: as before. */
    static int sHalfOpen = -1;
    if (sHalfOpen < 0)
        sHalfOpen = getenv("WJPC_STAIRS_HALF_OPEN") != NULL;
    if ((sFlightOut || sFlightIn || !sHalfOpen) && sLaidCount < MAX_LAID && n_all + 1 <= MAX_PROFILE)
    {
        laid = &sLaid[sLaidCount++];
        laid->layoutId = l->layoutId;
        laid->x0 = (uint8_t)x0;
        laid->x1 = (uint8_t)x1;
        laid->row = (uint8_t)row;
        laid->rows = (uint8_t)rows;
        laid->bottom = (int16_t)bottom;
        laid->rise = (int16_t)rise;
        laid->in = sFlightIn;
        laid->half = !sFlightIn && !sFlightOut;
        laid->face = (int16_t)(top + bottom + rise);
        laid->lip = (uint8_t)lip;
        laid->n = (uint8_t)(n_all + 1);
    }
    int16_t *depths = DepthsOf(l);

    if (depths == NULL)
        return false;
    if (steps < 1)
        return true;
    for (int x = x0; x <= x1; ++x)
    {
        {
            for (int r = 0; r < rows; ++r)
            {
                int k = FindIn(l, x, row + r);
                if (k < 0)
                    continue;
                for (int j = 0; j < VOXEL_RELIEF_SIDE; ++j)
                {
                    int nn = r * (VOXEL_RELIEF_SIDE - 1) + j;
                    int s2 = n_all > 0 ? nn * 2 * steps / n_all : 0;   /* tread / riser, two lattice slots a step */
                    int step, v = top + 4 * nn, h, z;
                    if (s2 > 2 * steps - 1) s2 = 2 * steps - 1;
                    step = s2 / 2;
                    h = bottom + rise - 8 * step;
                    z = z0 + 8 * step + (s2 % 2) * 8;
                    /* (recessed, Brennan 18:31: "the highest step meets the green grass edge completely flush" - no
                     * top tread of the stairs' grey level with the grass: the first riser is at the grass's edge,
                     * every tread a step lower, the last at the foot) */
                    if (sFlightIn)
                    {
                        /* the profile's points: 0 the grass edge; 2k+1 the foot of step k's riser (upright, at the
                         * same z as the tread above it ends); 2k+2 the end of step k's tread. A lattice point takes
                         * the nearest (a short flight's few points no longer make its first riser a slope - the
                         * grey slab Brennan saw on the one-row flights) */
                        /* (Project QA C5, 2026-12-01: a flight of more steps than its lattice has points for - two
                         * a step, a cell's row 4 - took every other point, each a tread's end: no upright riser, the
                         * steps a slope - Southern Island's 32 px climb in one row. It is laid in as many steps as the
                         * lattice shows, each that much taller: real treads and risers. WJPC_STAIRS_LATTICE_OLD=1: as
                         * before) */
                        static int sLatticeOld = -1;
                        int st = steps, sh = 8;
                        if (sLatticeOld < 0)
                            sLatticeOld = getenv("WJPC_STAIRS_LATTICE_OLD") != NULL;
                        if (!sLatticeOld && n_all > 0 && 2 * st > n_all)
                        {
                            st = n_all / 2 > 0 ? n_all / 2 : 1;
                            sh = rise / st;
                        }
                        int pp = n_all > 0 ? (nn * 2 * st + n_all / 2) / n_all : 0, kk;
                        if (pp > 2 * st) pp = 2 * st;
                        if (pp == 0)
                            h = bottom + rise, z = z0;
                        /* (treads 8 px deep, or shallower where the flat ground above leaves less room: steeper, never
                         * out past the cliff's foot - Brennan 17:23 "zero protrusion") */
                        else if (pp & 1)
                            kk = (pp - 1) / 2, h = bottom + rise - sh * (kk + 1), z = z0 + span * kk / st;
                        else
                            kk = (pp - 2) / 2, h = bottom + rise - sh * (kk + 1), z = z0 + span * (kk + 1) / st;
                        if (h < bottom) h = bottom;
                    }
                    if (h < bottom) h = bottom;
                    /* (out: the last point comes down to the ground below - the lowest step's front closed) */
                    if ((sFlightOut || sFlightIn) && nn == n_all)
                        h = bottom;
                    if (laid != NULL && x == x0 && nn <= n_all)
                    {
                        laid->z[nn] = (int16_t)z;
                        laid->h[nn] = (int16_t)h;
                    }
                    for (int i = 0; i < VOXEL_RELIEF_SIDE; ++i)
                    {
                        l->heights[k * GRID + j * VOXEL_RELIEF_SIDE + i] = (int16_t)h;
                        depths[k * GRID + j * VOXEL_RELIEF_SIDE + i] = (int16_t)(z - v);
                    }
                }
            }
            /* the lip: its cells' rows laid evenly from where they started to the top tread */
            {
                int lipTop = top - 16 * lip;
                int zTop = lipTop + bottom + rise;   /* as the drawing has it */
                for (int r = 0; r < lip; ++r)
                {
                    int k = FindIn(l, x, row - lip + r);
                    if (k < 0)
                        continue;
                    for (int j = 0; j < VOXEL_RELIEF_SIDE; ++j)
                    {
                        int v = lipTop + 16 * r + 4 * j;
                        int z = zTop + (v - lipTop) * (z0 - zTop) / (top - lipTop);
                        for (int i = 0; i < VOXEL_RELIEF_SIDE; ++i)
                            depths[k * GRID + j * VOXEL_RELIEF_SIDE + i] = (int16_t)(z - v);
                    }
                }
            }
            /* (Victory Road 1F/B1F: the floor rows in front drawn shorter, from the stairs' foot on - sOutRows) */
            if (sFlightIn && sOutToo > 0 && sOutRows > 0)
            {
                int floorTop = top + 16 * rows, zF0 = floorTop + bottom, zF1 = zF0 + 16 * sOutRows;
                int zFoot = z0 + span;
                if (zFoot > zF0 && zFoot < zF1)
                    for (int r = 0; r < sOutRows; ++r)
                    {
                        int k = FindIn(l, x, row + rows + r);
                        if (k < 0)
                            continue;
                        for (int j = 0; j < VOXEL_RELIEF_SIDE; ++j)
                        {
                            int v = floorTop + 16 * r + 4 * j, zo = v + bottom;
                            int z = zFoot + (zo - zF0) * (zF1 - zFoot) / (zF1 - zF0);
                            for (int i = 0; i < VOXEL_RELIEF_SIDE; ++i)
                                depths[k * GRID + j * VOXEL_RELIEF_SIDE + i] = (int16_t)(z - v);
                        }
                    }
            }
        }
    }
    return true;
}

static uint8_t *sBlob;
static ReliefLayout *sLayouts;
static unsigned sLayoutCount;
/* The layouts by id (their entry + 1, 0 for none): every height, lift and
 * shadow-ray step asks which layout a map is, and a scan of them all was the
 * bulk of what a step on a mountain cost. */
static uint16_t *sLayoutIndex;
static unsigned sLayoutIndexSize;
static const uint8_t *sCutVariants, *sCutCells;
static unsigned sCutVariantCount, sCutCellCount;
static const uint8_t *sEdges;
static unsigned sEdgeCount;
/* Project QA Change 14: each map edge's fills as a list in the file's order - for layout L and edge e (1 west, 2 east,
 * 4 north, 8 south) the first is sEdgeFirst[4 * L + bit of e] - 1, the one after record i sEdgeNext[i] - 1; 0 ends it.
 * The belt asks about hundreds of cells round each of its trees (SeaWood), and a look through every map's fills for
 * each of them was three quarters of the time the land past a map's edges took to build (Littleroot: 141 s of a test's
 * 188; the profile, WJPC_PROFILE). WJPC_EDGE_SCAN=1: the scan. */
static uint16_t *sEdgeFirst, *sEdgeNext;
static unsigned sEdgeLayouts;
#define EDGE_BYTES 18
#define CUT_VARIANT_BYTES 36
#define CUT_CELL_BYTES 14

/* The cut cells last looked up, tiled as sFindMemo: a relief cell asks about
 * itself and its neighbours several times a build (its walls, its ground,
 * the cells beside it), each a search of every map's cut cells. Exact, and
 * cleared with the table (VoxelRelief_Shutdown). */
typedef struct
{
    bool used;
    int layoutId;
    int16_t x, y;
    int record;            /* index into sCutCells, -1: not cut */
} CutMemo;
static VOXEL_TLS CutMemo sCutMemo[FIND_MEMO_SIDE * FIND_MEMO_SIDE]; /* (per thread: audit step 4) */

/* floorf as a conversion and one correction: the library call it replaces was
 * made at every step of every shadow ray over a mountain. */
static inline int FloorI(float v)
{
    int i = (int)v;

    return (float)i > v ? i - 1 : i;
}

static unsigned U16(const uint8_t *p) { return (unsigned)p[0] | ((unsigned)p[1] << 8); }
static uint32_t U32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16)
         | ((uint32_t)p[3] << 24);
}

static void ForgetSeams(void);
static void IndexEdges(void);

bool VoxelRelief_Init(void)
{
    FILE *file;
    long size;

    VoxelRelief_Shutdown();
    file = VoxelFile_Open(VOXEL_RELIEF_PATH);
    if (file == NULL)
    {
        PORT_LOG("[VIDEO] VOXEL relief: %s absent, terrain stays level\n", VOXEL_RELIEF_PATH);
        return false;
    }
    fseek(file, 0, SEEK_END);
    size = ftell(file);
    fseek(file, 0, SEEK_SET);
    sBlob = size > 8 ? malloc((size_t)size) : NULL;
    if (sBlob == NULL || fread(sBlob, 1, (size_t)size, file) != (size_t)size
     || memcmp(sBlob, "VXL4", 4) != 0 || U16(sBlob + 6) != VOXEL_RELIEF_SIDE
     || memcmp(sBlob + size - 4, "CUTS", 4) != 0)
        goto fail;
    {
        uint32_t at = U32(sBlob + size - 8);

        if ((long)at + 4 > size - 8)
            goto fail;
        sCutVariantCount = U16(sBlob + at);
        sCutCellCount = U16(sBlob + at + 2);
        sCutVariants = sBlob + at + 4;
        sCutCells = sCutVariants + CUT_VARIANT_BYTES * sCutVariantCount;
        if ((long)(sCutCells - sBlob) + (long)(CUT_CELL_BYTES * sCutCellCount) > size - 8)
            goto fail;
        {
            const uint8_t *e = sCutCells + CUT_CELL_BYTES * sCutCellCount;

            if ((long)(e - sBlob) + 8 <= size - 8 && memcmp(e, "EDGE", 4) == 0)
            {
                sEdgeCount = U16(e + 4);
                sEdges = e + 8;
                if ((long)(sEdges - sBlob) + (long)(EDGE_BYTES * sEdgeCount) > size - 8)
                    goto fail;
            }
        }
    }
    sLaidCount = 0;   /* POL-51: laid again with the table */
    sLayoutCount = U16(sBlob + 4);
    if (8 + (unsigned long)ROW_BYTES * sLayoutCount > (unsigned long)size)
        goto fail;
    sLayouts = calloc(sLayoutCount ? sLayoutCount : 1, sizeof(*sLayouts));
    if (sLayouts == NULL)
        goto fail;
    for (unsigned i = 0; i < sLayoutCount; ++i)
    {
        const uint8_t *row = sBlob + 8 + ROW_BYTES * i;
        ReliefLayout *l = &sLayouts[i];
        unsigned cells = U16(row + 2);
        uint32_t offset = U32(row + 8);

        l->layoutId = (uint16_t)U16(row);
        l->base = (int16_t)U16(row + 12);
        l->width = (uint16_t)(U16(row + 4) & 0x03FF);
        unsigned unit = (U16(row + 6) & 0x4000) ? 2 : 1;
        bool wide = (U16(row + 4) & 0x4000) != 0;

        l->height = (uint16_t)(U16(row + 6) & 0x03FF);
        l->drawn = (U16(row + 6) & 0x8000) != 0;
        l->belt = (uint8_t)((U16(row + 6) >> 10) & 0x0F);
        l->ease = (uint8_t)((U16(row + 4) >> 10) & 0x0F);
        l->easeRows = EaseRows(l);
        l->cells = sBlob + offset;
        l->count = (uint16_t)cells;
        l->stride = wide ? WIDE_CELL_BYTES : CELL_BYTES;
        if (offset > (uint32_t)size || (uint32_t)cells * l->stride > (uint32_t)size - offset)
            goto fail;
        for (unsigned k = 1; k < cells; ++k)
        {
            const uint8_t *a = l->cells + (k - 1) * l->stride, *c = a + l->stride;
            if (a[1] > c[1] || (a[1] == c[1] && a[0] >= c[0]))
                goto fail;  /* not in row order: the search would miss cells */
        }
        l->heights = malloc((size_t)(cells ? cells : 1) * GRID * sizeof(int16_t));
        if (l->heights == NULL)
            goto fail;
        for (unsigned k = 0; k < cells; ++k)
            for (unsigned g = 0; g < GRID; ++g)
                l->heights[k * GRID + g] = wide
                    ? (int16_t)U16(l->cells + k * WIDE_CELL_BYTES + 2 + 2 * g)
                    : (int16_t)((int8_t)l->cells[k * CELL_BYTES + 2 + g] * (int)unit);
        if (!StairFlights(l))
            goto fail;
        UnderLedges(l);
    }
    fclose(file);
    /* each map's commonest cliff wall (VoxelRelief_FaceTile): its cut cells
     * are sorted by layout, so a run of them is one map's */
    for (unsigned i = 0; i < sLayoutCount; ++i)
        sLayouts[i].faceTile = -1;
    for (unsigned k = 0; k < sCutCellCount;)
    {
        unsigned layout = U16(sCutCells + CUT_CELL_BYTES * k), end = k;
        unsigned walls[8] = {0}, counts[8] = {0}, kinds = 0, best = 0;

        while (end < sCutCellCount && U16(sCutCells + CUT_CELL_BYTES * end) == layout)
        {
            unsigned wall = U16(sCutCells + CUT_CELL_BYTES * end + 10), j = 0;

            ++end;
            if (wall >= 0xFFFEu)
                continue;
            while (j < kinds && walls[j] != wall)
                ++j;
            if (j == kinds && kinds < 8)
                walls[kinds++] = wall;
            if (j < kinds)
                ++counts[j];
        }
        for (unsigned j = 1; j < kinds; ++j)
            if (counts[j] > counts[best])
                best = j;
        for (unsigned i = 0; kinds > 0 && i < sLayoutCount; ++i)
            if (sLayouts[i].layoutId == layout)
                sLayouts[i].faceTile = (int)walls[best];
        k = end;
    }
    /* Brennan 2026-11-23 22:13 (Pacifidlog's rock shoal, its south front over the sea, red box: "this needs to be the
     * same texture as the surrounding rock"): Pacifidlog's commonest cut wall is 0x070, a slope's side with its green
     * edge - tiled along a front it drew green stripes, beside Route 131's plain cliff face (0x079) on the same rocks.
     * Pacifidlog's faces are Route 131's. WJPC_PACIFIDLOG_FACE_OLD=1: as before. */
    if (getenv("WJPC_PACIFIDLOG_FACE_OLD") == NULL)
        for (unsigned i = 0; i < sLayoutCount; ++i)
            if (sLayouts[i].layoutId == 16 /* LAYOUT_PACIFIDLOG_TOWN */ && sLayouts[i].faceTile == 0x070)
                sLayouts[i].faceTile = 0x079;
    for (unsigned i = 0; i < sLayoutCount; ++i)
        if (sLayouts[i].drawn && !BuildSurface(&sLayouts[i]))
        {
    PORT_LOG("[ERROR] VOXEL relief: no memory for a drawn map's surface\n");
            VoxelRelief_Shutdown();
            return false;
        }
    {
        unsigned most = 0;

        for (unsigned i = 0; i < sLayoutCount; ++i)
            if (sLayouts[i].layoutId > most)
                most = sLayouts[i].layoutId;
        sLayoutIndex = calloc((size_t)most + 1u, sizeof(*sLayoutIndex));
        if (sLayoutIndex != NULL)
        {
            sLayoutIndexSize = most + 1u;
            /* backwards: the first of two layouts of one id answers, as the scan did */
            for (unsigned i = sLayoutCount; i-- > 0;)
                sLayoutIndex[sLayouts[i].layoutId] = (uint16_t)(i + 1u);
        }
    }
    IndexEdges();
    PORT_LOG("[VIDEO] VOXEL relief: %u layouts\n", sLayoutCount);
    return true;

fail:
    fclose(file);
    PORT_LOG("[ERROR] VOXEL relief: %s is truncated or malformed\n", VOXEL_RELIEF_PATH);
    VoxelRelief_Shutdown();
    return false;
}

void VoxelRelief_Shutdown(void)
{
    for (unsigned i = 0; sLayouts != NULL && i < sLayoutCount; ++i)
    {
        free(sLayouts[i].surface);
        free(sLayouts[i].heights);
        free(sLayouts[i].depths);
    }
    memset(sFindMemo, 0, sizeof(sFindMemo));
    memset(sCutMemo, 0, sizeof(sCutMemo));
    ForgetSeams();
    free(sLayouts);
    free(sLayoutIndex);
    sLayoutIndex = NULL;
    sLayoutIndexSize = 0;
    free(sBlob);
    sLayouts = NULL;
    sBlob = NULL;
    sLayoutCount = 0;
    sCutVariants = sCutCells = NULL;
    sCutVariantCount = sCutCellCount = 0;
    sEdges = NULL;
    sEdgeCount = 0;
    free(sEdgeFirst);
    free(sEdgeNext);
    sEdgeFirst = sEdgeNext = NULL;
    sEdgeLayouts = 0;
}

/* Brennan 2026-11-23 12:18 (Route 114's west, "The slope mountain doesn't look natural it looks like it's falling
 * this needs to be horizontal"): a fill's top u16, when not negative, is its height in px (bits 0-9) and, in bits 10-14, how many cells
 * out from the edge it reaches (0: all the way) - so a map's fill can stand a cliff's foot along its edge and the
 * plateau further out, the cliff running on in line with the next map's instead of along the diagonal where the two
 * maps' fills meet. A record with a reach is looked at only that far out (out: 1 is the first cell past the edge;
 * 0 when the caller does not know - VoxelRelief_EdgeFills - takes any). */
static unsigned EdgeBit(unsigned edge) { return edge == 1 ? 0u : edge == 2 ? 1u : edge == 4 ? 2u : 3u; }

static void IndexEdges(void)
{
    unsigned most = 0;

    if (sEdgeCount == 0 || getenv("WJPC_EDGE_SCAN") != NULL)
        return;
    for (unsigned i = 0; i < sEdgeCount; ++i)
        if (U16(sEdges + EDGE_BYTES * i) > most)
            most = U16(sEdges + EDGE_BYTES * i);
    sEdgeFirst = calloc(4u * (most + 1u), sizeof(*sEdgeFirst));
    sEdgeNext = calloc(sEdgeCount, sizeof(*sEdgeNext));
    if (sEdgeFirst == NULL || sEdgeNext == NULL)
    {
        free(sEdgeFirst);
        free(sEdgeNext);
        sEdgeFirst = sEdgeNext = NULL;
        return;
    }
    sEdgeLayouts = most + 1u;
    for (unsigned i = sEdgeCount; i-- > 0;)     /* backwards, each put first: the list runs in the file's order */
    {
        const uint8_t *e = sEdges + EDGE_BYTES * i;
        uint16_t *first = &sEdgeFirst[4u * U16(e) + EdgeBit(e[2] & 0x0Fu)];

        sEdgeNext[i] = *first;
        *first = (uint16_t)(i + 1u);
    }
}

static bool EdgeFillFalls(const VoxelMapInstance *ring, int lx, int ly, const VoxelEdgeFill *fill);

static bool EdgeFillOut(const VoxelMapInstance *ring, int lx, int ly, unsigned layoutId, unsigned edge, int along, int out,
                        unsigned index, VoxelEdgeFill *fill)
{
    const bool listed = sEdgeFirst != NULL;
    unsigned i = 0;

    if (listed)
    {
        if (layoutId >= sEdgeLayouts)
            return false;
        i = (unsigned)sEdgeFirst[4u * layoutId + EdgeBit(edge)] - 1u;   /* (0: past the end) */
    }
    for (; i < sEdgeCount; i = listed ? (unsigned)sEdgeNext[i] - 1u : i + 1u)
    {
        const uint8_t *e = sEdges + EDGE_BYTES * i;
        int first = (int16_t)U16(e + 4), last = (int16_t)U16(e + 6);
        unsigned raw = U16(e + 8);
        int reach = (raw & 0x8000u) != 0 ? 0 : (int)(raw >> 10 & 31u);   /* (a top under the base: no reach) */

        if (U16(e) != layoutId || (e[2] & 0x0Fu) != edge)
            continue;
        if (first >= 0 && (along < first || along > last))
            continue;
        if (reach != 0 && out > reach)
            continue;
        /* (0x80: beside the map's own rows or columns alone, not past its corners - Mt. Chimney, whose sides go on at their own heights
         * below the north's plateau. Project QA Change 14, add_relief_edge.py --no-corner) */
        if ((e[2] & 0x80u) != 0 && ring != NULL
         && (edge <= 2u ? ly < 0 || ly >= ring->height : lx < 0 || lx >= ring->width))
            continue;
        index &= 3u;
        fill->metatile = (int)U16(e + 10 + 2 * index);
        fill->water = (e[3] >> (4u + index) & 1u) != 0;
        fill->hasTop = (e[3] & 2) != 0;
        fill->flat = (e[3] & 8) != 0;
        fill->sparse = (e[3] & 4) != 0;
        fill->scatter = (e[3] & 1) != 0;
        fill->extrude = (e[2] & 0x10u) != 0;
        fill->bySlope = (e[2] & 0x20u) != 0 ? e : NULL;
        fill->noCorner = (e[2] & 0x80u) != 0;
        fill->top = (raw & 0x8000u) != 0 ? (int)(int16_t)raw : (int)(raw & 0x3FFu);
        fill->fall = fill->extrude && fill->bySlope != NULL && (e[2] & 0x40u) != 0;
        fill->floorPx = 0;
        if (fill->fall)
        {
            /* (its height is the foot it falls to, not a top; and past that foot the next fill's turn) */
            fill->floorPx = fill->top;
            fill->top = 0;
            fill->hasTop = false;
            if (ring != NULL && !EdgeFillFalls(ring, lx, ly, fill))
                continue;
        }
        return true;
    }
    return false;
}

bool VoxelRelief_EdgeFill(unsigned layoutId, unsigned edge, int along, unsigned index, VoxelEdgeFill *fill)
{
    return EdgeFillOut(NULL, 0, 0, layoutId, edge, along, 0, index, fill);
}

/* Project QA Change 14 (Brennan, Sootopolis's crater past its west edge: "the color of the upright step needs to be the
 * same color and texture of the surrounding, also needs to be slanted like the surrounding"): an extruded fill whose
 * edge byte has 0x20 takes its drawing by how the carried-out cell lies, not by the border block's phase - its four
 * metatiles are the ground (level), and the step falling south, west and east. So one record carries a whole stepped
 * edge out as the map draws it (add_relief_edge.py --by-slope). */
static void EdgeFillSlope(const VoxelMapInstance *ring, int lx, int ly, VoxelEdgeFill *fill)
{
    if (fill->fall)
    {
        /* (its own slope down with it: a face goes on as a face, a level edge falls away west or east) */
        int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], s[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
        const int m = VOXEL_RELIEF_SIDE - 1, sw = m * VOXEL_RELIEF_SIDE;
        int east, south, kind = 0;

        if (VoxelRelief_CarriedCell(ring, ring->originX + lx, ring->originY + ly, fill, g, s))
        {
            east = g[m] + g[sw + m] - g[0] - g[sw];         /* up to the east */
            south = g[0] + g[m] - g[sw] - g[sw + m];        /* down to the south */
            kind = south > 8 ? 1 : east > 8 ? 2 : east < -8 ? 3 : 0;
        }
        fill->metatile = (int)U16(fill->bySlope + 10 + 2 * kind);
        return;
    }
    const int n = VOXEL_RELIEF_SIDE - 1, inset = fill->hasTop ? 0 : fill->top;
    const bool side = lx < 0 || lx >= ring->width;
    int cx = lx < 0 ? 0 : lx >= ring->width ? ring->width - 1 : lx;
    int cy = ly < 0 ? 0 : ly >= ring->height ? ring->height - 1 : ly;
    const int keep = (side ? lx < 0 : ly < 0) ? 0 : n;
    const int16_t *g;
    int from = 0, to = 0, k = 0;

    if (side)
        cx += lx < 0 ? inset : -inset;
    else
        cy += ly < 0 ? inset : -inset;
    if (cx >= 0 && cy >= 0 && cx < ring->width && cy < ring->height
     && (g = VoxelRelief_Cell(ring, ring->originX + cx, ring->originY + cy)) != NULL)
    {
        from = side ? g[keep] : g[keep * VOXEL_RELIEF_SIDE];
        to = side ? g[n * VOXEL_RELIEF_SIDE + keep] : g[keep * VOXEL_RELIEF_SIDE + n];
    }
    if (side)
        k = from > to ? 1 : 0;
    else
        k = from > to ? 3 : from < to ? 2 : 0;
    fill->metatile = (int)U16(fill->bySlope + 10 + 2 * k);
}

/*
 * The lattice of a cell carried out from the map's edge (Project QA Change 13): the map cell on its row or column, its
 * outer line repeated across. An extrude fill's top field (no hasTop) is an inset: the cell that many cells in from the
 * edge - past an edge cell that is an end piece (Safari Zone's west cliff ends in a cap at column 0; column 1 is the face).
 * One that falls (Change 14): lower by a level for every cell out, both ways past a corner as far as the farther.
 */
bool VoxelRelief_CarriedCell(const VoxelMapInstance *ring, int worldX, int worldY, const VoxelEdgeFill *fill, int16_t *g, int16_t *s)
{
    static const int16_t kFlat[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    const int n = VOXEL_RELIEF_SIDE - 1;
    const int lx = worldX - ring->originX, ly = worldY - ring->originY;
    const int inset = fill->hasTop ? 0 : fill->top;
    const bool side = lx < 0 || lx >= ring->width;
    int cx = lx < 0 ? 0 : lx >= ring->width ? ring->width - 1 : lx;
    int cy = ly < 0 ? 0 : ly >= ring->height ? ring->height - 1 : ly;
    int keep;
    const int16_t *eg, *es;

    if (!fill->extrude)
        return false;
    if (side)
        cx += lx < 0 ? inset : -inset;
    else
        cy += ly < 0 ? inset : -inset;
    if (cx < 0 || cy < 0 || cx >= ring->width || cy >= ring->height)
        return false;
    keep = side ? (lx < 0 ? 0 : n) : (ly < 0 ? 0 : n);
    eg = VoxelRelief_Cell(ring, ring->originX + cx, ring->originY + cy);
    es = VoxelRelief_Depth(ring, ring->originX + cx, ring->originY + cy);
    if (eg == NULL || es == NULL)
        eg = es = kFlat;    /* (a cell with no relief of its own is flat on the map's base - Route 119's river) */
    /* (south of a map the face is seen from the front: all of it falls from the edge's highest, so that it has one foot;
     * the lower squares go on level till that face passes them - Mt. Pyre's summit) */
    int highest = INT16_MIN;
    if (fill->fall && !side && ly >= ring->height)
        for (int x = 0; x < ring->width; ++x)
        {
            const int16_t *row = VoxelRelief_Cell(ring, ring->originX + x, ring->originY + ring->height - 1);

            for (int c = 0; c <= n; ++c)
                highest = row == NULL ? (highest > 0 ? highest : 0) : row[n * VOXEL_RELIEF_SIDE + c] > highest ? row[n * VOXEL_RELIEF_SIDE + c] : highest;
        }
    for (int r = 0; r <= n; ++r)
        for (int c = 0; c <= n; ++c)
        {
            const int i = r * VOXEL_RELIEF_SIDE + c;
            int k = side ? r * VOXEL_RELIEF_SIDE + keep : keep * VOXEL_RELIEF_SIDE + c;

            if (fill->fall)
            {
                /* quarters of a cell out from the map */
                const int tx = lx < 0 ? -lx * n - c : lx >= ring->width ? (lx - ring->width) * n + c : 0;
                const int ty = ly < 0 ? -ly * n - r : ly >= ring->height ? (ly - ring->height) * n + r : 0;
                int down = 16 * (tx > ty ? tx : ty) / n;

                if (side && (ly < 0 || ly >= ring->height))
                    k = (ly < 0 ? 0 : n) * VOXEL_RELIEF_SIDE + keep;    /* (past a corner: the corner's own height) */
                if (highest != INT16_MIN)
                    down = down - 2 * (highest - eg[k]) > 0 ? down - 2 * (highest - eg[k]) : 0;
                /* (its foot a little under the sea: level with it, it lay on the water as a strip) */
                if (eg[k] - down < fill->floorPx - 4)
                    down = eg[k] - fill->floorPx + 4 > 0 ? eg[k] - fill->floorPx + 4 : 0;
                /* (straight down: as far south as the edge stands, not leaning north as it gets lower) */
                g[i] = (int16_t)(eg[k] - down);
                s[i] = es[k];
            }
            else
                g[i] = eg[k], s[i] = es[k];
        }
    return true;
}

/* a fill that falls: does it still stand over its foot here? */
static bool EdgeFillFalls(const VoxelMapInstance *ring, int lx, int ly, const VoxelEdgeFill *fill)
{
    int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], s[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];

    if (!VoxelRelief_CarriedCell(ring, ring->originX + lx, ring->originY + ly, fill, g, s))
        return false;
    for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
        if (g[k] > fill->floorPx)
            return true;
    return false;
}

static bool EdgeFillAtRaw(const VoxelMapInstance *ring, int worldX, int worldY, VoxelEdgeFill *fill)
{
    int lx, ly, cx, cy;
    unsigned index;

    if (sEdgeCount == 0 || ring == NULL || ring->indoor || ring->width <= 0 || ring->height <= 0)
        return false;
    lx = worldX - ring->originX;
    ly = worldY - ring->originY;
    cx = lx < 0 ? 0 : lx >= ring->width ? ring->width - 1 : lx;
    cy = ly < 0 ? 0 : ly >= ring->height ? ring->height - 1 : ly;
    /* which of the block's four: phased from the map's corner as the game's
     * border block is (fieldmap.c, MAP_OFFSET 7 past it: odd) */
    index = (unsigned)(lx & 1) | ((unsigned)(ly & 1) << 1);
    /* a corner past two edges: the west or east edge's first, then the
     * north or south one's */
    if (lx < 0 && EdgeFillOut(ring, lx, ly, (unsigned)ring->layoutId, 1, cy, -lx, index, fill))
        return true;
    if (lx >= ring->width && EdgeFillOut(ring, lx, ly, (unsigned)ring->layoutId, 2, cy, lx - ring->width + 1, index, fill))
        return true;
    if (ly < 0 && EdgeFillOut(ring, lx, ly, (unsigned)ring->layoutId, 4, cx, -ly, index, fill))
        return true;
    if (ly >= ring->height && EdgeFillOut(ring, lx, ly, (unsigned)ring->layoutId, 8, cx, ly - ring->height + 1, index, fill))
    {
        /* Project QA pattern 7 (Brennan 2026-12-11): Sky Pillar's south-east rock is one rounded model now
         * (voxel_mesh_builder.c EmitSkyPillarRock) - its five fills (rock 0x071, x 22-26) are the sea under it.
         * WJPC_SP_ROCK_OLD=1: the fills, as before. */
        static int sRockOld = -1;

        if (sRockOld < 0)
            sRockOld = getenv("WJPC_SP_ROCK_OLD") != NULL;
        if (!sRockOld && ring->layoutId == 321 && fill->metatile == 0x071)
            return false;
        return true;
    }
    return false;
}

bool VoxelRelief_EdgeFillAt(const VoxelMapInstance *ring, int worldX, int worldY, VoxelEdgeFill *fill)
{
    if (!EdgeFillAtRaw(ring, worldX, worldY, fill))
        return false;
    if (fill->extrude && fill->bySlope != NULL)
        EdgeFillSlope(ring, worldX - ring->originX, worldY - ring->originY, fill);
    return true;
}

bool VoxelRelief_EdgeFills(unsigned layoutId, unsigned i, int *metatile)
{
    for (unsigned k = 0; k < sEdgeCount; ++k)
    {
        const uint8_t *e = sEdges + EDGE_BYTES * k;

        if (U16(e) != layoutId)
            continue;
        if (i < 4u)
        {
            *metatile = (int)U16(e + 10 + 2 * i);
            return true;
        }
        i -= 4u;
    }
    return false;
}

unsigned VoxelRelief_CutCount(void)
{
    return sCutVariantCount;
}

bool VoxelRelief_CutVariant(unsigned i, unsigned *layout, unsigned *metatile,
                            const uint8_t **rows)
{
    const uint8_t *v;

    if (i >= sCutVariantCount)
        return false;
    v = sCutVariants + CUT_VARIANT_BYTES * i;
    *layout = U16(v);
    *metatile = U16(v + 2);
    *rows = v + 4;
    return true;
}

static const int8_t kCutDir[8][2] = { { 0, -1 }, { 0, 1 }, { -1, 0 }, { 1, 0 },
                                      { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } };

/* The rock's eight sides (its hull: a*i + b*j <= c over its pixels), and
 * whether it is that hull: a polygon. */
static bool CutHull(const uint8_t *rows, int c[8])
{
    int rock = 0;

    for (int k = 0; k < 8; ++k)
        c[k] = INT16_MIN;
    for (int j = 0; j < 16; ++j)
    {
        unsigned bits = (unsigned)rows[2 * j] | ((unsigned)rows[2 * j + 1] << 8);

        for (int i = 0; i < 16; ++i)
            if (!((bits >> i) & 1u))
            {
                ++rock;
                for (int k = 0; k < 8; ++k)
                    if (kCutDir[k][0] * i + kCutDir[k][1] * j > c[k])
                        c[k] = kCutDir[k][0] * i + kCutDir[k][1] * j;
            }
    }
    if (rock == 0 || rock == 256)
        return false;
    for (int j = 0; j < 16; ++j)
    {
        unsigned bits = (unsigned)rows[2 * j] | ((unsigned)rows[2 * j + 1] << 8);

        for (int i = 0; i < 16; ++i)
        {
            bool in = true;

            for (int k = 0; k < 8 && in; ++k)
                in = kCutDir[k][0] * i + kCutDir[k][1] * j <= c[k];
            if (in == (((bits >> i) & 1u) != 0))
                return false;
        }
    }
    return true;
}

void VoxelRelief_CutDiagonals(const uint8_t *rows, VoxelCutDiagonals *out)
{
    int c[8];

    out->count = 0;
    if (rows == NULL || !CutHull(rows, c))
        return;
    for (int k = 4; k < 8; ++k)
    {
        /* its value at the corner of the rock's rectangle (its horizontal
         * and vertical sides): a side that clips nothing more is none */
        int a = kCutDir[k][0], b = kCutDir[k][1];
        int corner = a * (a > 0 ? c[3] : -c[2]) + b * (b > 0 ? c[1] : -c[0]);

        if (c[k] >= corner)
            continue;
        out->a[out->count] = (int8_t)a;
        out->b[out->count] = (int8_t)b;
        /* through the outer corners of the rock's pixels along it */
        out->c[out->count] = (int16_t)(c[k] + (a > 0) + (b > 0));
        ++out->count;
    }
}

/* Does the polygon of sides `c` (through the outer corners of the rock's
 * pixels) take in part of pixel (i, j)? */
static bool CutTakes(const int c[8], int i, int j)
{
    for (int k = 0; k < 8; ++k)
    {
        int a = kCutDir[k][0], b = kCutDir[k][1];
        int least = a * (a > 0 ? i : i + 1) + b * (b > 0 ? j : j + 1);

        if (least >= c[k] + (a > 0) + (b > 0))
            return false;
    }
    return true;
}

void VoxelRelief_CutClear(const uint8_t *rows, uint16_t clear[16])
{
    VoxelCutDiagonals d;
    int c[8];

    for (int j = 0; j < 16; ++j)
        clear[j] = (uint16_t)((unsigned)rows[2 * j] | ((unsigned)rows[2 * j + 1] << 8));
    VoxelRelief_CutDiagonals(rows, &d);
    if (d.count == 0)
        return;
    CutHull(rows, c);
    /* a horizontal or vertical side a pixel long, where a 45-degree side
     * ends at the tile's edge, is no side: the staircase's last step (a
     * half of the tile cut corner to corner has its rock a pixel short of
     * the far corner). Cut there, the tile's corner pixel was left clear,
     * a notch at the end of the diagonal the relief itself (cut along its
     * 45-degree sides only) does not have */
    for (int k = 0; k < 4; ++k)
    {
        int gained = 0;

        if (c[k] >= (kCutDir[k][0] + kCutDir[k][1] > 0 ? 15 : 0))
            continue;
        ++c[k];
        for (int j = 0; j < 16 && gained <= 1; ++j)
            for (int i = 0; i < 16; ++i)
                if (((clear[j] >> i) & 1u) && kCutDir[k][0] * i + kCutDir[k][1] * j == c[k]
                 && CutTakes(c, i, j))
                    ++gained;
        if (gained != 1)
            --c[k];
    }
    for (int j = 0; j < 16; ++j)
        for (int i = 0; i < 16; ++i)
        {
            /* a background pixel the polygon (its sides through the outer
             * corners of the rock's pixels) takes in part of: drawn */
            if (((clear[j] >> i) & 1u) && CutTakes(c, i, j))
                clear[j] &= (uint16_t)~(1u << i);
        }
}

int VoxelRelief_CutFringe(const uint8_t *rows, const uint16_t clear[16], int x, int y)
{
    static const int8_t kAround[8][2] = {{-1, 0}, {1, 0}, {0, -1}, {0, 1},
                                         {-1, -1}, {1, -1}, {-1, 1}, {1, 1}};
    unsigned row = (unsigned)rows[2 * y] | ((unsigned)rows[2 * y + 1] << 8);

    if (!((row >> x) & 1u) || ((clear[y] >> x) & 1u))
        return -1;
    for (int k = 0; k < 8; ++k)
    {
        int nx = x + kAround[k][0], ny = y + kAround[k][1];
        unsigned nrow;

        if (nx < 0 || nx > 15 || ny < 0 || ny > 15)
            continue;
        nrow = (unsigned)rows[2 * ny] | ((unsigned)rows[2 * ny + 1] << 8);
        if (!((nrow >> nx) & 1u))
            return ny * 16 + nx;
    }
    return -1;
}

/* POL-51 (Brennan 2026-11-19 19:07: "Carve an Open Notch Out of the Cliff First (Omit Cliff Wall Faces on Stair
 * Tiles)"): a cell of a laid flight - its rows, and the cells of the ground above cut back for it (its lip) - is in
 * the notch: no cut record (no flat rock layer, no cliff walls) is drawn there. WJPC_STAIRS_KEEP_CUTS=1: kept. */
static bool InLaidNotch(int layoutId, int lx, int ly)
{
    static int sKeep = -1;
    if (sKeep < 0)
        sKeep = getenv("WJPC_STAIRS_KEEP_CUTS") != NULL;
    if (sKeep)
        return false;
    for (unsigned f = 0; f < sLaidCount; ++f)
    {
        const LaidFlight *L = &sLaid[f];
        if (L->layoutId == (uint16_t)layoutId && lx >= L->x0 && lx <= L->x1
         && ly >= (int)L->row - (int)L->lip && ly < (int)L->row + (int)L->rows)
            return true;
    }
    return false;
}

bool VoxelRelief_InNotch(const VoxelMapInstance *inst, int x, int y)
{
    return inst != NULL && InLaidNotch(inst->layoutId, x - inst->originX, y - inst->originY);
}

int VoxelRelief_Cut(const VoxelMapInstance *inst, int x, int y, float *foot, int *ground,
                    int *wall, unsigned *sides)
{
    if (inst != NULL && InLaidNotch(inst->layoutId, x - inst->originX, y - inst->originY))
        return -1;
    unsigned lo = 0, hi = sCutCellCount, key;
    const uint8_t *c;
    CutMemo *memo;

    if (inst == NULL || sCutCells == NULL)
        return -1;
    x -= inst->originX;
    y -= inst->originY;
    if (x < 0 || y < 0 || x > 255 || y > 255)
        return -1;
    memo = &sCutMemo[((unsigned)y & (FIND_MEMO_SIDE - 1u)) * FIND_MEMO_SIDE
                     + ((unsigned)x & (FIND_MEMO_SIDE - 1u))];
    if (!memo->used || memo->layoutId != inst->layoutId || memo->x != x || memo->y != y)
    {
        key = ((unsigned)inst->layoutId << 16) | ((unsigned)x << 8) | (unsigned)y;
        memo->used = true;
        memo->layoutId = inst->layoutId;
        memo->x = (int16_t)x;
        memo->y = (int16_t)y;
        memo->record = -1;
        while (lo < hi)
        {
            unsigned mid = (lo + hi) / 2;
            unsigned at;

            c = sCutCells + CUT_CELL_BYTES * mid;
            at = (U16(c) << 16) | ((unsigned)c[2] << 8) | c[3];
            if (at == key)
            {
                memo->record = (int)mid;
                break;
            }
            if (at < key)
                lo = mid + 1;
            else
                hi = mid;
        }
    }
    if (memo->record < 0)
        return -1;
    c = sCutCells + CUT_CELL_BYTES * (unsigned)memo->record;
    *foot = (int16_t)U16(c + 6) / 16.0f;
    *ground = U16(c + 8) == 0xFFFFu ? -1 : (int)U16(c + 8);
    *wall = U16(c + 10) == 0xFFFFu ? -1 : (int)U16(c + 10);
    *sides = (unsigned)c[12] | ((unsigned)c[13] << 8);
    return (int)U16(c + 4);
}

void VoxelRelief_ForEachCut(const VoxelMapInstance *inst, VoxelReliefCutVisit visit, void *ctx)
{
    unsigned lo = 0, hi = sCutCellCount, first;

    if (inst == NULL || sCutCells == NULL)
        return;
    first = (unsigned)inst->layoutId << 16;
    while (lo < hi)
    {
        unsigned mid = (lo + hi) / 2;
        const uint8_t *c = sCutCells + CUT_CELL_BYTES * mid;

        if (((unsigned)U16(c) << 16) < first)
            lo = mid + 1;
        else
            hi = mid;
    }
    for (; lo < sCutCellCount; ++lo)
    {
        const uint8_t *c = sCutCells + CUT_CELL_BYTES * lo;

        if (U16(c) != (unsigned)inst->layoutId)
            break;
        visit((int)c[2], (int)c[3],
              U16(c + 8) == 0xFFFFu ? -1 : (int)U16(c + 8),
              U16(c + 10) == 0xFFFFu ? -1 : (int)U16(c + 10), ctx);
    }
}

static const ReliefLayout *LayoutOf(const VoxelMapInstance *inst)
{
    if (inst == NULL)
        return NULL;
    if (sLayoutIndex != NULL)
    {
        unsigned k = (unsigned)inst->layoutId < sLayoutIndexSize ? sLayoutIndex[inst->layoutId] : 0u;

        return k != 0 ? &sLayouts[k - 1u] : NULL;
    }
    for (unsigned i = 0; i < sLayoutCount; ++i)
        if (sLayouts[i].layoutId == (unsigned)inst->layoutId)
            return &sLayouts[i];
    return NULL;
}

float VoxelRelief_Base(const VoxelMapInstance *inst)
{
    const ReliefLayout *l = LayoutOf(inst);

    if (inst == NULL)
        return 0.0f;
    return ((l != NULL ? l->base : 0) + inst->lift) / 16.0f;
}

/*
 * Hoenn does not close. Route 119 climbs six levels to Fortree's plateau, and
 * nothing on Routes 120 and 121 comes down again: Lilycove's sea stands where
 * Fortree does, the open sea round it (Routes 122 and 124) where Slateport's
 * does. Whatever level the world gives each map, some seam round that loop
 * asks for a step, and a step moved off one seam turns up at the next.
 *
 * No view sees the whole loop, though: only the maps round the player. So a
 * map is not placed at one level for good - each is placed from the map it
 * was reached by, as high as their seam asks, starting from the current map
 * (voxel_world.c AddConnections). The two sides of a seam always meet, and
 * what the loop adds up to is only ever where the view does not reach. A map
 * keeps the level it was placed at across a crossing (the new current map
 * keeps its lift), so nothing moves when the player walks over a seam.
 *
 * The step a seam asks: every cell along it compares the edge both maps
 * share, base and relief, the mean of its lattice points; the commonest
 * difference, where three cells in four agree on it (a seam whose maps only
 * differ in places - an island, a ledge - has none), in 4-pixel steps (a
 * lattice step of the sun's surface table). The pixels to add to `b`'s lift
 * for it to meet `a` as `a` stands; 0 for maps that do not touch.
 */
#define SEAM_CELLS_MAX 256

/*
 * Kept, as the relief it is read from never changes: the world is placed
 * again every frame (voxel_world.c BuildInstances), and its seams measured
 * with it took 2-3 ms of every frame round Route 110's eleven maps on an Old
 * 3DS, before the GPU could start (port.log, 2026-10-26: "VOXEL world parts
 * ... instances 2.92"). A seam is the two layouts, their sizes and where one
 * stands from the other.
 */
#define SEAM_MEMO 256u

static struct
{
    bool used;
    uint16_t layoutA, layoutB;
    int16_t dx, dy, widthA, heightA, widthB, heightB;
    int step;
} sSeamMemo[SEAM_MEMO];

static int SeamStepOf(const VoxelMapInstance *a, const VoxelMapInstance *b);

static void ForgetSeams(void)
{
    memset(sSeamMemo, 0, sizeof(sSeamMemo));
}

int VoxelRelief_SeamStep(const VoxelMapInstance *a, const VoxelMapInstance *b)
{
    int dx, dy;
    unsigned key;

    if (a == NULL || b == NULL)
        return 0;
    dx = b->originX - a->originX;
    dy = b->originY - a->originY;
    key = ((unsigned)a->layoutId * 73856093u ^ (unsigned)b->layoutId * 19349663u
         ^ (unsigned)dx * 83492791u ^ (unsigned)dy * 2654435761u) % SEAM_MEMO;
    if (!sSeamMemo[key].used || sSeamMemo[key].layoutA != a->layoutId
     || sSeamMemo[key].layoutB != b->layoutId || sSeamMemo[key].dx != dx || sSeamMemo[key].dy != dy
     || sSeamMemo[key].widthA != a->width || sSeamMemo[key].heightA != a->height
     || sSeamMemo[key].widthB != b->width || sSeamMemo[key].heightB != b->height)
    {
        sSeamMemo[key].used = true;
        sSeamMemo[key].layoutA = (uint16_t)a->layoutId;
        sSeamMemo[key].layoutB = (uint16_t)b->layoutId;
        sSeamMemo[key].dx = (int16_t)dx;
        sSeamMemo[key].dy = (int16_t)dy;
        sSeamMemo[key].widthA = (int16_t)a->width;
        sSeamMemo[key].heightA = (int16_t)a->height;
        sSeamMemo[key].widthB = (int16_t)b->width;
        sSeamMemo[key].heightB = (int16_t)b->height;
        sSeamMemo[key].step = SeamStepOf(a, b);
    }
    return sSeamMemo[key].step;
}

static int SeamStepOf(const VoxelMapInstance *a, const VoxelMapInstance *b)
{
    const ReliefLayout *la = LayoutOf(a), *lb = LayoutOf(b);
    const unsigned last = VOXEL_RELIEF_SIDE - 1;
    int diff[SEAM_CELLS_MAX];
    int from, to, ax, ay, bx, by, dx, dy;
    unsigned ai, aj, bi, bj, di, dj, count = 0, best = 0, n = 0;
    int step = 0;

    if (a == NULL || b == NULL || (la == NULL && lb == NULL))
        return 0;
    if (a->originX + a->width == b->originX || b->originX + b->width == a->originX)
    {
        bool east = a->originX + a->width == b->originX;

        from = a->originY > b->originY ? a->originY : b->originY;
        to = a->originY + a->height < b->originY + b->height ? a->originY + a->height
                                                             : b->originY + b->height;
        ax = east ? a->originX + a->width - 1 : a->originX;
        bx = east ? b->originX : b->originX + b->width - 1;
        ay = by = from;
        dx = 0, dy = 1;
        ai = east ? last : 0, bi = east ? 0 : last, aj = bj = 0, di = 0, dj = 1;
    }
    else if (a->originY + a->height == b->originY || b->originY + b->height == a->originY)
    {
        bool south = a->originY + a->height == b->originY;

        from = a->originX > b->originX ? a->originX : b->originX;
        to = a->originX + a->width < b->originX + b->width ? a->originX + a->width
                                                           : b->originX + b->width;
        ay = south ? a->originY + a->height - 1 : a->originY;
        by = south ? b->originY : b->originY + b->height - 1;
        ax = bx = from;
        dx = 1, dy = 0;
        aj = south ? last : 0, bj = south ? 0 : last, ai = bi = 0, di = 1, dj = 0;
    }
    else
        return 0;
    for (int c = from; c < to && n < SEAM_CELLS_MAX; ++c, ++n)
    {
        const int16_t *ga = VoxelRelief_Cell(a, ax + dx * (c - from), ay + dy * (c - from));
        const int16_t *gb = VoxelRelief_Cell(b, bx + dx * (c - from), by + dy * (c - from));
        int sum = 0;

        for (unsigned p = 0; p < VOXEL_RELIEF_SIDE; ++p)
        {
            unsigned ka = (aj + dj * p) * VOXEL_RELIEF_SIDE + ai + di * p;
            unsigned kb = (bj + dj * p) * VOXEL_RELIEF_SIDE + bi + di * p;

            sum += (la != NULL ? la->base : 0) + (ga != NULL ? ga[ka] : 0)
                 - (lb != NULL ? lb->base : 0) - (gb != NULL ? gb[kb] : 0);
        }
        /* to the nearest 4 pixels */
        diff[n] = (int)floorf(sum / (4.0f * VOXEL_RELIEF_SIDE) + 0.5f) * 4;
    }
    for (unsigned i = 0; i < n; ++i)
    {
        count = 0;
        for (unsigned j = 0; j < n; ++j)
            count += diff[j] == diff[i];
        if (count > best)
        {
            best = count;
            step = diff[i];
        }
    }
    return n != 0 && 4u * best >= 3u * n ? step : 0;
}

const int16_t *VoxelRelief_Cell(const VoxelMapInstance *inst, int x, int y)
{
    const ReliefLayout *l = LayoutOf(inst);
    int k = Find(l, inst, x, y);
    return k >= 0 ? l->heights + (unsigned)k * GRID : NULL;
}

const int16_t *VoxelRelief_Depth(const VoxelMapInstance *inst, int x, int y)
{
    const ReliefLayout *l = LayoutOf(inst);
    int k = Find(l, inst, x, y);

    if (k < 0)
        return NULL;
    return (l->depths != NULL ? l->depths : l->heights) + (unsigned)k * GRID;
}

/*
 * A point once stood as far south as it was high over its own map's base, so
 * a map whose south edge was ground under its base met the map south of it at
 * one height but rows short of it: Route 111's, two levels under the plateau
 * it stands on, two rows north of Mauville's. A point now stands as far south
 * as it is high in the world (the base counts), and maps meeting at one height
 * meet in the same row: the generator writes no ease. It wrote those rows,
 * the ease (voxel_relief_fixes.py seam_eases), and the map's last rows are
 * drawn that much longer in the world - everything on them, ground, rock,
 * trees and walkers alike - so its edge meets the next map's with nothing
 * between them and no step to walk over.
 */
bool VoxelRelief_Stretch(const VoxelMapInstance *inst, float *from, float *to, float *add)
{
    const ReliefLayout *l = LayoutOf(inst);
    float a;

    if (l == NULL || l->ease == 0 || l->easeRows == 0)
        return false;
    a = 8.0f * l->ease / 16.0f;
    if (to != NULL)
        *to = (float)(inst->originY + l->height) - a;
    if (from != NULL)
        *from = (float)(inst->originY + l->height) - a - (float)l->easeRows;
    if (add != NULL)
        *add = a;
    return true;
}

float VoxelRelief_StretchZ(const VoxelMapInstance *inst, float z)
{
    float from, to, add;

    if (!VoxelRelief_Stretch(inst, &from, &to, &add) || z <= from)
        return z;
    if (z >= to)
        return z + add;
    return from + (z - from) * (to - from + add) / (to - from);
}

static int Find(const ReliefLayout *l, const VoxelMapInstance *inst, int x, int y)
{
    unsigned lo = 0, hi, key;
    FindMemo *memo;

    if (l == NULL)
        return -1;
    x -= inst->originX;
    y -= inst->originY;
    if (x < 0 || y < 0 || x >= l->width || y >= l->height)
        return -1;
    memo = &sFindMemo[((unsigned)y & (FIND_MEMO_SIDE - 1u)) * FIND_MEMO_SIDE
                      + ((unsigned)x & (FIND_MEMO_SIDE - 1u))];
    if (memo->layout == l && memo->x == x && memo->y == y)
        return memo->k;
    key = ((unsigned)y << 8) | (unsigned)x;
    hi = l->count;
    memo->layout = l;
    memo->x = (int16_t)x;
    memo->y = (int16_t)y;
    memo->k = -1;
    while (lo < hi)
    {
        unsigned mid = (lo + hi) / 2;
        const uint8_t *c = l->cells + mid * l->stride;
        unsigned at = ((unsigned)c[1] << 8) | c[0];

        if (at == key)
        {
            memo->k = (int)mid;
            return (int)mid;
        }
        if (at < key)
            lo = mid + 1;
        else
            hi = mid;
    }
    return -1;
}

bool VoxelRelief_IsDrawn(const VoxelMapInstance *inst)
{
    const ReliefLayout *l = LayoutOf(inst);
    return l != NULL && l->drawn;
}

int VoxelRelief_FaceTile(const VoxelMapInstance *inst)
{
    const ReliefLayout *l = LayoutOf(inst);
    return l != NULL ? l->faceTile : -1;
}

unsigned VoxelRelief_Belt(const VoxelMapInstance *inst)
{
    const ReliefLayout *l = LayoutOf(inst);
    return l != NULL ? l->belt : 0u;
}

bool VoxelRelief_IsSlope(const int16_t *grid)
{
    for (unsigned i = 1; grid != NULL && i < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++i)
        if (grid[i] != grid[0])
            return true;
    return false;
}

float VoxelRelief_CellLift(const VoxelMapInstance *inst, int x, int y)
{
    const int16_t *g = VoxelRelief_Cell(inst, x, y);
    return g ? g[2 * VOXEL_RELIEF_SIDE + 2] / 16.0f : 0.0f;
}

float VoxelRelief_CellShift(const VoxelMapInstance *inst, int x, int y)
{
    const int16_t *g = VoxelRelief_Depth(inst, x, y);
    return g ? g[2 * VOXEL_RELIEF_SIDE + 2] / 16.0f : 0.0f;
}

static float Sample(const int16_t *g, float worldX, float worldZ);

/*
 * Project QA Change 14 (Brennan, Victory Road 1F and B1F: "shouldnt be like this underneath the bridges they should be
 * hovering over the ground not the ground sloped up into the bottom of it"): a plank bridge of the Cave tile set. Its
 * squares' relief is the ground that runs on under it (tools/voxel3ds/cave_levels.py); the planks stand at the height of
 * the floor at the bridge's ends. True for such a square of a bridge that has room under it, `level` the planks' height
 * in tiles over the map's base. WJPC_CAVE_BRIDGE_OFF=1: none.
 */
extern const struct Tileset gTileset_Cave;

static bool CavePlank(const VoxelMapInstance *inst, int x, int y)
{
    int m;

    if (VoxelWorld_GetInstanceAt(x, y) != inst)
        return false;
    m = VoxelWorld_GetMetatileId(x, y);
    return (m >= 0x2BB && m <= 0x2BF) || (m >= 0x2C3 && m <= 0x2C7)
        || (m >= 0x393 && m <= 0x395) || (m >= 0x39B && m <= 0x39D);   /* (the last: over Shoal Cave's high water) */
}

bool VoxelRelief_CaveDeck(const VoxelMapInstance *inst, int x, int y, float *level)
{
    static int sOff = -1;
    int x0 = x, x1 = x, top = INT16_MIN;
    bool room = false;

    if (sOff < 0)
        sOff = getenv("WJPC_CAVE_BRIDGE_OFF") != NULL;
    if (sOff || inst == NULL || inst->secondaryTileset != (const void *)&gTileset_Cave || !CavePlank(inst, x, y))
        return false;
    while (CavePlank(inst, x0 - 1, y))
        --x0;
    while (CavePlank(inst, x1 + 1, y))
        ++x1;
    for (int e = 0; e < 2; ++e)
    {
        const int ex = e == 0 ? x0 - 1 : x1 + 1;
        const int16_t *g;

        if (VoxelWorld_GetInstanceAt(ex, y) != inst)
            continue;
        g = VoxelRelief_Cell(inst, ex, y);
        {
            const int h = g != NULL ? g[2 * VOXEL_RELIEF_SIDE + (e == 0 ? VOXEL_RELIEF_SIDE - 1 : 0)] : 0;
            top = h > top ? h : top;
        }
    }
    if (top == INT16_MIN)
        return false;
    for (int c = x0; c <= x1 && !room; ++c)
    {
        const int16_t *g = VoxelRelief_Cell(inst, c, y);
        for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE && !room; ++k)
            room = (g != NULL ? g[k] : 0) < top - 8;
    }
    if (!room)
        return false;
    *level = top / 16.0f;
    return true;
}

/*
 * POL-61 (Brennan 2026-11-28 12:57 + picture 14:17, Route 112's flight up to the cable car: "you phase through part of
 * it"): a flight laid half and half (POL-44) stands half out over the ground in front of its face - its lowest steps
 * over the cells south of it, which the 2D game has as flat ground. Whoever stands there (the player, a follower) was
 * placed at that ground's height, inside the steps. Now someone on a cell in front of such a flight, inside its
 * columns, stands on the steps there: the flight's own profile (sLaid) at their place, where it is higher.
 */
static bool FlightFrontLift(const VoxelMapInstance *inst, int x, int y, float worldZ, float *lift)
{
    int lx, ly;

    if (inst == NULL || getenv("WJPC_STAIRS_FRONT_OLD") != NULL)
        return false;
    lx = x - inst->originX;
    ly = y - inst->originY;
    for (unsigned f = 0; f < sLaidCount; ++f)
    {
        const LaidFlight *L = &sLaid[f];
        float zpx, best = -1.0f;

        if (L->layoutId != (uint16_t)inst->layoutId || !L->half || lx < L->x0 || lx > L->x1
            || ly < L->row + L->rows || ly > L->row + L->rows + 3 || L->n < 2)
            continue;
        zpx = (worldZ - (float)inst->originY) * 16.0f;
        for (unsigned q = 0; q + 1 < L->n; ++q)
        {
            float za = L->z[q], zb = L->z[q + 1], h;
            if (zpx < za || zpx > zb)
                continue;
            if (zb - za < 0.5f)   /* (a riser: the step's top) */
                h = L->h[q] > L->h[q + 1] ? L->h[q] : L->h[q + 1];
            else
                h = L->h[q] + (L->h[q + 1] - L->h[q]) * (zpx - za) / (zb - za);
            if (h > best)
                best = h;
        }
        if (best >= 0.0f)
        {
            *lift = best / 16.0f;
            return true;
        }
    }
    return false;
}

float VoxelRelief_LiftAt(float worldX, float worldZ)
{
    int x = FloorI(worldX), y = FloorI(worldZ);
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
    float lift = VoxelRelief_Base(inst) + Sample(VoxelRelief_Cell(inst, x, y), worldX, worldZ), step;

    if (FlightFrontLift(inst, x, y, worldZ, &step) && VoxelRelief_Base(inst) + step > lift)
        return VoxelRelief_Base(inst) + step;
    return lift;
}

float VoxelRelief_ShiftAt(float worldX, float worldZ)
{
    int x = FloorI(worldX), y = FloorI(worldZ);
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
    float shift = Sample(VoxelRelief_Depth(inst, x, y), worldX, worldZ);

    /* where it is drawn: on a map's eased rows, as its ground is, and as far
     * south again as its map's base is high (VoxelBuilder_StretchZ) */
    return VoxelRelief_StretchZ(inst, worldZ + shift) + VoxelRelief_Base(inst) - worldZ;
}

static float Sample(const int16_t *g, float worldX, float worldZ)
{
    int x = FloorI(worldX), y = FloorI(worldZ);
    float fx, fy, a, b;
    int i, j;

    if (g == NULL)
        return 0.0f;
    fx = (worldX - x) * (VOXEL_RELIEF_SIDE - 1);
    fy = (worldZ - y) * (VOXEL_RELIEF_SIDE - 1);
    i = (int)fx;
    j = (int)fy;
    if (i > VOXEL_RELIEF_SIDE - 2) i = VOXEL_RELIEF_SIDE - 2;
    if (j > VOXEL_RELIEF_SIDE - 2) j = VOXEL_RELIEF_SIDE - 2;
    fx -= i;
    fy -= j;
    a = g[j * VOXEL_RELIEF_SIDE + i] * (1 - fx) + g[j * VOXEL_RELIEF_SIDE + i + 1] * fx;
    b = g[(j + 1) * VOXEL_RELIEF_SIDE + i] * (1 - fx) + g[(j + 1) * VOXEL_RELIEF_SIDE + i + 1] * fx;
    return (a * (1 - fy) + b * fy) / 16.0f;
}

/* A lattice point of a layout's drawing: its height over the base and its
 * depth, pixels - as far south as it stands high in the world. */
static void Point(const ReliefLayout *l, unsigned i, unsigned j, int *h, int *d)
{
    const unsigned n = VOXEL_RELIEF_SIDE - 1;
    unsigned x = i / n, y = j / n, a, b;
    int k;
    VoxelMapInstance inst;

    if (x >= l->width) x = l->width - 1u;
    if (y >= l->height) y = l->height - 1u;
    a = i - x * n;
    b = j - y * n;
    memset(&inst, 0, sizeof(inst));
    inst.layoutId = l->layoutId;
    k = Find(l, &inst, (int)x, (int)y);
    *h = k >= 0 ? l->heights[(unsigned)k * GRID + b * VOXEL_RELIEF_SIDE + a] : 0;
    *d = l->base + *h;
}

/* Each column of the drawing, walked down its rows, runs south through the
 * world as v + d: the height at every world lattice row it passes is read off
 * between the two points either side of it (the drawing never folds over). */
static bool BuildSurface(ReliefLayout *l)
{
    const unsigned n = VOXEL_RELIEF_SIDE - 1, step = 16 / n;
    unsigned w = l->width * n + 1u, rows, span = SURFACE_SPAN;
    int top = 0, most = 0, deepest = l->base;

    /* The highest point stands as many cells south of its row as it is tall
     * in the world, and a byte of 2-pixel units holds 16 levels of it. */
    for (unsigned g = 0; g < (unsigned)l->count * GRID; ++g)
    {
        if (abs(l->heights[g]) > most)
            most = abs(l->heights[g]);
        if (l->base + l->heights[g] > deepest)
            deepest = l->base + l->heights[g];
    }
    if (deepest > 0 && (unsigned)(deepest + 15) / 16u + 1u > span)
        span = (unsigned)(deepest + 15) / 16u + 1u;
    l->surfaceUnit = most > 254 ? 4 : 2;
    rows = (l->height + span) * n + 1u;
    l->surface = calloc((size_t)w * rows, 1);
    if (l->surface == NULL)
        return false;
    l->surfaceW = (uint16_t)w;
    l->surfaceH = (uint16_t)rows;
    for (unsigned i = 0; i < w; ++i)
    {
        int h0, d0;
        unsigned k = 0;

        Point(l, i, 0, &h0, &d0);
        for (unsigned j = 1; j <= l->height * n; ++j)
        {
            int h1, d1;
            float z0 = (float)((j - 1) * step) + d0, z1;

            Point(l, i, j, &h1, &d1);
            z1 = (float)(j * step) + d1;
            for (; k < rows && (float)(k * step) <= z1; ++k)
            {
                float t = z1 > z0 ? ((float)(k * step) - z0) / (z1 - z0) : 1.0f;
                int v;

                if (t < 0.0f) t = 0.0f;
                /* A wall rising to the next point: the ground below runs on
                 * to its foot, hidden behind it, and the wall stands
                 * straight up there, as the geometry has it. Read between
                 * the two points it was a slope up through that hidden
                 * ground, which shaded the strip north of every block - a
                 * square of shadow cut straight along the block's north
                 * edge, seen from a camera steeper than the drawing. The
                 * row before its foot already has its top: the surface
                 * rises across that row's step, never under the block's
                 * edge, which would let the sun through its top's lip. */
                if (h1 - h0 >= SURFACE_WALL)
                    t = (float)((k + 1) * step) > z1 ? 1.0f : 0.0f;
                v = (int)(h0 + (h1 - h0) * t + 0.5f);
                {
                    int u = l->surfaceUnit;
                    l->surface[k * w + i] = (int8_t)(v >= 0 ? (v + u / 2) / u : -((u / 2 - v) / u));
                }
                if (v > top) top = v;
            }
            h0 = h1;
            d0 = d1;
        }
    }
    l->top = top / 16.0f;
    return true;
}

static float SurfacePoint(const ReliefLayout *l, int i, int k)
{
    if (i < 0 || k < 0 || i >= l->surfaceW || k >= l->surfaceH)
        return 0.0f;
    return (float)l->surfaceUnit * l->surface[k * l->surfaceW + i];
}

/* (frame: worldZ is counted from a world standing that many tiles high and south - voxel_lighting.c) */
float VoxelRelief_SurfaceAt(float worldX, float worldZ, float frame)
{
    const int n = VOXEL_RELIEF_SIDE - 1;
    int x = FloorI(worldX), z = FloorI(worldZ);
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, z);
    const ReliefLayout *l = LayoutOf(inst);
    float fx, fz;
    int i, k;

    if (l == NULL || l->surface == NULL)
        return 0.0f;
    fx = (worldX - inst->originX) * n;
    /* the table is of the drawing on its base: a lift moves it south too */
    fz = (worldZ + frame - inst->originY) * n - inst->lift / 4.0f;
    i = FloorI(fx);
    k = FloorI(fz);
    fx -= i;
    fz -= k;
    return ((SurfacePoint(l, i, k) * (1 - fx) + SurfacePoint(l, i + 1, k) * fx) * (1 - fz)
          + (SurfacePoint(l, i, k + 1) * (1 - fx) + SurfacePoint(l, i + 1, k + 1) * fx) * fz)
           / 16.0f;
}

float VoxelRelief_SurfaceTop(const VoxelMapInstance *inst, int x, int z, float frame, float *bottom)
{
    const ReliefLayout *l = LayoutOf(inst);
    const int n = VOXEL_RELIEF_SIDE - 1;
    float top = 0.0f, low = 1000.0f;

    *bottom = 0.0f;
    if (l == NULL || l->surface == NULL)
        return 0.0f;
    x -= inst->originX;
    z -= inst->originY;
    /* (a lift is in 4-pixel steps, one of the table's rows each) */
    z = z * n + (int)lroundf(frame * n) - inst->lift / 4;
    for (int k = z; k <= z + n; ++k)
        for (int i = x * n; i <= x * n + n; ++i)
        {
            float v = SurfacePoint(l, i, k);

            if (v > top)
                top = v;
            if (v < low)
                low = v;
        }
    *bottom = low / 16.0f;
    return top / 16.0f;
}

float VoxelRelief_DrawnTop(const VoxelMapInstance *inst)
{
    const ReliefLayout *l = LayoutOf(inst);
    return l != NULL && l->surface != NULL ? l->top : 0.0f;
}
