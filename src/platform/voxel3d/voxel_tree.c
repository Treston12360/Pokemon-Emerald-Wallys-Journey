#include <stdlib.h>
#include <stdio.h>
#include <stddef.h>
#include <math.h>
#include "voxel_tree.h"
#include "voxel_relief.h"
#include "voxel_regions.h"
#include "voxel_building.h"
#include "voxel_env.h" // cached test switches (last include)
#include "voxel_thread.h"

struct Tileset;
extern const struct Tileset gTileset_Pacifidlog;
extern const struct Tileset gTileset_Dewford;
extern const struct Tileset gTileset_Fortree;
extern const struct Tileset gTileset_Mauville;
extern const struct Tileset gTileset_Lavaridge;
extern const struct Tileset gTileset_Rustboro;
extern const struct Tileset gTileset_Cave;
extern const struct Tileset gTileset_Lilycove;
extern const struct Tileset gTileset_EverGrande;
extern const struct Tileset gTileset_BattleFrontierOutsideWest;
extern const struct Tileset gTileset_BattleFrontierOutsideEast; /* (Change 11: its round bushes) */
extern const struct Tileset gTileset_Mossdeep;
extern const struct Tileset gTileset_Fallarbor;
extern const struct Tileset gTileset_MeteorFalls;
extern const struct Tileset gTileset_RusturfTunnel;
extern const struct Tileset gTileset_MirageTower;
extern const struct Tileset gTileset_Underwater;
extern const struct Tileset gTileset_Slateport;

/* Where gen_voxel_trees.py packs each tree, in texels. */
#define TEX_U(px) ((float)(px) / VOXEL_TREE_TEXTURE_DIM)
#define TEX_V(py) (1.0f - (float)(py) / VOXEL_TREE_TEXTURE_DIM)

/* Ids from 0x200 are the secondary tileset's, the same number meaning a
 * different drawing on every map. */
#define SECONDARY_ID 0x200

/*
 * Fortree's houses, decks and bridges stand in the treetops (voxel_fortree.py
 * lifts them over the crowns): the cells they are drawn on are cells of the
 * wood, every one a small tree under them, as 22A is round them. The roof's
 * fronds (224-226), the hut and the deck (22B-22F, 233-237, 23B-23F), the
 * deck's front (243, 245-247) and a bridge over the wood (256).
 */
static bool FortreeWood(int metatileId)
{
    return (metatileId >= 0x224 && metatileId <= 0x226)
        || (metatileId >= 0x22B && metatileId <= 0x22F)
        || (metatileId >= 0x233 && metatileId <= 0x237)
        || (metatileId >= 0x23B && metatileId <= 0x23F)
        || metatileId == 0x243
        || (metatileId >= 0x245 && metatileId <= 0x247)
        || metatileId == 0x256
        /* POL-46 (Brennan 2026-11-18 19:08, Route 119 west of the Weather Institute: "dark flat 2D tree sprites
         * are still visible ... Populate interior forest tiles with 3D trees"): 2DC-2DE, the same small crown
         * over the wood's edge along the rock there, were laid flat */
        || (getenv("WJPC_TREE_NO_2DC") == NULL && metatileId >= 0x2DC && metatileId <= 0x2DE);
}

/* Where a small trunk's ground is packed: the General one's at 48,32,
 * Dewford's at 80,0, and the trunks a secondary tileset draws on its own
 * ground (3: the General's own grass). -1 for any other metatile. */
enum { TRUNK_JUNGLE, TRUNK_GRASS_ROAD, TRUNK_VOLCAN, TRUNK_GENERAL, TRUNK_ACCESS, TRUNK_ASH };

/* Brennan 2026-11-26 22:09 ("mt chimney all trees look to be 2D needs to be 3D"; Jagged Pass: "trees on the rocks in
 * red box are not 3D models"): the Lavaridge tile set's trees were laid flat as tiles. Its small ash-covered tree
 * (Mt. Chimney) is the General small tree's tiles in its palette 11 - 2CC its trunk, 2CD a trunk with the next crown's
 * top over it (the General's 0C6), 2C4-2C7 the crown's top over the rock (ground); its large trees, green (Jagged
 * Pass's ledges, Lavaridge) and ash-covered, are the General large tree's tiles but for their outer columns - upper
 * row 2D8/2D9, 2DA/2DB, 2E4/2E5 (green), 2C0/2C1, 2C2/2C3, 2CE/2CF (ash); lower row 2E2/2E3, 2E0/2E1, 2D6/2D7 (green),
 * 2C8/2C9, 2CA/2CB (ash); 2DE/2DF the crown's top fringe over the rock (ground). Cards: the ash crowns recoloured from
 * the General's, a ground on the pink rock (tools/voxel3ds/add_lavaridge_tree_cards.py). WJPC_LAVARIDGE_TREES_FLAT=1:
 * flat, as before. */
static bool LavaridgeTreesOn(void)
{
    static int sOn = -1;
    if (sOn < 0)
        sOn = getenv("WJPC_LAVARIDGE_TREES_FLAT") == NULL;
    return sOn != 0;
}

/* a Lavaridge large tree's part (0-3), its kind in *ash; -1 for any other metatile */
static int LavaridgeLargePart(const void *secondaryTileset, int metatileId, bool *ash)
{
    bool a = false;
    int part = -1;

    if (secondaryTileset != &gTileset_Lavaridge || !LavaridgeTreesOn())
        return -1;
    switch (metatileId)
    {
    case 0x2D8: case 0x2DA: case 0x2E4: part = 0; break;
    case 0x2D9: case 0x2DB: case 0x2E5: part = 1; break;
    case 0x2E2: case 0x2E0: case 0x2D6: part = 2; break;
    case 0x2E3: case 0x2E1: case 0x2D7: part = 3; break;
    case 0x2C0: case 0x2C2: case 0x2CE: part = 0; a = true; break;
    case 0x2C1: case 0x2C3: case 0x2CF: part = 1; a = true; break;
    case 0x2C8: case 0x2CA: part = 2; a = true; break;
    case 0x2C9: case 0x2CB: part = 3; a = true; break;
    /* (Brennan 22:59, Jagged Pass: the lower row of an ash tree with the next tree's crown right under it - 2B6/2B7 -
     * and with a neighbour's fringe beside it - 2BE - were laid flat, half trees in the wood) */
    case 0x2B6: part = 2; a = true; break;
    case 0x2B7: case 0x2BE: part = 3; a = true; break;
    }
    if (ash != NULL)
        *ash = a;
    return part;
}

/* Brennan 2026-11-26 22:59 (Jagged Pass): a Lavaridge tree's upper row drawn over the cliff behind its trunk (2CE/2CF
 * ash, 2E4/2E5 green) is that cliff in 3D - the ground pass draws it (its drawing less the crown,
 * VoxelTree_FringeVariant), not the tree's ground card: the card on the cliff's step stood a wall of rock and shadow
 * behind the trunk, hiding the crown's lower half. WJPC_LAVARIDGE_CLIFF_CARD=1: the card, as before. */
static bool LavaridgeCliffCrown(const void *secondaryTileset, int metatileId)
{
    static int sCard = -1;

    if (sCard < 0)
        sCard = getenv("WJPC_LAVARIDGE_CLIFF_CARD") != NULL;
    return !sCard && secondaryTileset == &gTileset_Lavaridge && LavaridgeTreesOn()
        && (metatileId == 0x2CE || metatileId == 0x2CF || metatileId == 0x2E4 || metatileId == 0x2E5);
}

static int SmallTrunkGround(const void *secondaryTileset, int metatileId)
{
    if (secondaryTileset == &gTileset_Fortree && metatileId == 0x253)
        return 0; /* tree_small_trunk_jungle.png at 48,48 */
    /* 22A: the General's 0C6 with the crown drawn on both layers, in the
     * woods round Fortree's tree houses */
    if (secondaryTileset == &gTileset_Fortree && (metatileId == 0x22A || FortreeWood(metatileId)))
        return 3;
    if (secondaryTileset == &gTileset_Mauville && metatileId == 0x226)
        return 1; /* tree_small_trunk_grass_road.png at 80,16 */
    /* Brennan 2026-11-22 13:37 (B2, Verdanturf: "there is still a flat 2D tree graphic lying on the ground"): 2C9,
     * Mauville's small trunk on its grass (Verdanturf 19,4 and 0,8, under 2C1/0C7 crowns), was laid flat as ground.
     * It stands as the General's small tree on grass. WJPC_FLAT_2C9=1: flat, as before. */
    if (secondaryTileset == &gTileset_Mauville && metatileId == 0x2C9 && getenv("WJPC_FLAT_2C9") == NULL)
        return TRUNK_GENERAL;
    /* Project QA Change 13 (Brennan, Change 12 Route110_00: "Tree cut off or 2D trees still"): the small trees drawn half
     * behind the cycling road's pillars (Mauville's 374/37C left of a pillar, 375/37D right of one) lay flat as 2D half
     * trees at the end of the 3D rows. They stand as the General's small tree; the pillar is its own model.
     * WJPC_FLAT_PILLAR_TREES=1: flat, as before. */
    if (secondaryTileset == &gTileset_Mauville
     && (metatileId == 0x374 || metatileId == 0x37C || metatileId == 0x375 || metatileId == 0x37D
      || metatileId == 0x376 || metatileId == 0x377 || metatileId == 0x386 || metatileId == 0x387)   /* (Change 14: and the three whose trunk stands in the road's shade) */
     && getenv("WJPC_FLAT_PILLAR_TREES") == NULL)
        return TRUNK_GENERAL;
    /* (Change 14: and the four at the ends of the Battle Palace's gate, their trunks drawn beside its beams) */
    if (secondaryTileset == &gTileset_BattleFrontierOutsideEast
     && (metatileId == 0x360 || metatileId == 0x361 || metatileId == 0x368 || metatileId == 0x369)
     && getenv("WJPC_FLAT_PILLAR_TREES") == NULL)
        return TRUNK_GENERAL;
    /* (Change 12 EverGrandeCity_03: "Still 2D trees on ground in 3D mode" - Ever Grande's small trunk on its grass,
     * 0x26A, under the General's crowns by the League: it lay flat at the foot of the 3D trees. Same rule.) */
    if (secondaryTileset == &gTileset_EverGrande && metatileId == 0x26A && getenv("WJPC_FLAT_PILLAR_TREES") == NULL)
        return TRUNK_GENERAL;
    /* At a wood's way in, on the darker grass of its path: Rustboro's 307
     * (Route 104, Southern Island, Faraway Island) and Lavaridge's 201
     * (Route 112) */
    if ((secondaryTileset == &gTileset_Rustboro && metatileId == 0x307)
     || (secondaryTileset == &gTileset_Lavaridge && metatileId == 0x201))
        return TRUNK_ACCESS; /* tree_small_trunk_access.png at 112,32 */
    /* 21A, 3B8 and 203 inside a wood, where the next crown overlaps the
     * trunk (the General's 0C6), on the soil and on the dark rock */
    if (secondaryTileset == &gTileset_Lavaridge
     && (metatileId == 0x218 || metatileId == 0x21A || metatileId == 0x3B8 || metatileId == 0x203))
        return 2; /* tree_small_trunk_volcan.png at 64,32 */
    /* the ash-covered small tree's trunk (LavaridgeTreesOn) */
    if (secondaryTileset == &gTileset_Lavaridge && (metatileId == 0x2CC || metatileId == 0x2CD) && LavaridgeTreesOn())
        return TRUNK_ASH;
    return -1;
}

/*
 * The 2x2 trees a secondary tileset draws with its own art: Mossdeep's round
 * tree (on grass and in the shallows) and the leaning tree of Route 113,
 * Fallarbor and Route 114 (on its brown soil and on the ash). Only the trunk
 * row is a tree part: its cell lays the trunk's ground and carries the crown,
 * the row above added over whatever stands there (EmitMissingRow), as the
 * crown row's own cells are their plain ground (VoxelTree_GroundMetatile).
 * In a wood the trees are staggered and a trunk's cell also holds the next
 * tree's crown top: it is that trunk. 2 for the left half, 3 the right; the
 * kind of ground in `ground`.
 */
enum { OWN_GRASS, OWN_SHALLOWS, OWN_SOIL, OWN_ASH };

/* Project QA Change 9 (Brennan 2026-12-12, Mossdeep red boxes: "tree needs to be 3D", "trees need to be fixed, and
 * not 3D", "tree not 3D"): two more of Mossdeep's own trees, drawn flat till now - its big round tree, 3x3
 * (302-304 / 30A-30C, trunk row 312-314), and the beach tree on its sand, 2x2 (308-309, trunk row 310-311). Their
 * trunk row's cells lay the trunk row's ground (roots and shadow) and stand the crown as two cards, the whole tree
 * (tools/voxel3ds/add_mossdeep_tree_cards.py: crowns at 0,128 and 96,128, grounds at 48,160 and 128,160).
 * Returns the trunk row column (0..2) and sets *wide (3 or 2); -1 for any other cell. WJPC_MOSSDEEP_TREES_FLAT=1:
 * flat, as before. */
static int MossSandTree(const void *secondaryTileset, int metatileId, int *wide)
{
    static int sFlat = -1;
    extern const struct Tileset gTileset_Mossdeep;
    if (sFlat < 0)
        sFlat = getenv("WJPC_MOSSDEEP_TREES_FLAT") != NULL;
    if (sFlat || secondaryTileset != &gTileset_Mossdeep)
        return -1;
    switch (metatileId)
    {
    case 0x312: case 0x313: case 0x314: *wide = 3; return metatileId - 0x312;
    case 0x310: case 0x311: *wide = 2; return metatileId - 0x310;
    }
    return -1;
}

static int OwnLargePart(const void *secondaryTileset, int metatileId, int *ground)
{
    int mossWide, mossCol = MossSandTree(secondaryTileset, metatileId, &mossWide);
    if (mossCol >= 0)
    {
        if (ground != NULL)
            *ground = 0; /* (OWN_GRASS: LargeArtOf is not used for these, EmitCell draws them itself) */
        return mossCol == 0 ? 2 : 3;
    }

    int part = -1, kind = -1;

    if (secondaryTileset == &gTileset_Mossdeep)
        switch (metatileId)
        {
        /* on grass: alone (322-323, 326-327 unused) and in a wood (355-356) */
        case 0x322: case 0x326: case 0x355: part = 2; kind = OWN_GRASS; break;
        case 0x323: case 0x327: case 0x356: part = 3; kind = OWN_GRASS; break;
        /* in the shallows: alone (2F8-2F9) and in a wood (324-325) */
        case 0x2F8: case 0x324: part = 2; kind = OWN_SHALLOWS; break;
        case 0x2F9: case 0x325: part = 3; kind = OWN_SHALLOWS; break;
        }
    else if (secondaryTileset == &gTileset_Fallarbor)
        switch (metatileId)
        {
        /* on the brown soil: alone (20E-20F), in a wood (26B-26C,
         * 273-274) and on the soil's orange rim (2CA-2CB, 2CE-2CF) */
        case 0x20E: case 0x26C: case 0x273: case 0x2CA: case 0x2CF: part = 2; kind = OWN_SOIL; break;
        case 0x20F: case 0x26B: case 0x274: case 0x2CB: case 0x2CE: part = 3; kind = OWN_SOIL; break;
        /* on the ash: alone (20C-20D) and in a wood (26D-26E, 275-276) */
        case 0x20C: case 0x26E: case 0x275: part = 2; kind = OWN_ASH; break;
        case 0x20D: case 0x26D: case 0x276: part = 3; kind = OWN_ASH; break;
        }
    if (ground != NULL)
        *ground = kind;
    return part;
}

/* The plain ground a secondary tileset's own wood stands on (Fallarbor's: the brown soil 279, the ash 218); -1 for
 * any other cell. For a thinned wood's open patches (VoxelMesh_WoodGap, Brennan 2026-11-22 21:54). */
int VoxelTree_OwnWoodGround(const void *secondaryTileset, int metatileId, bool scattered)
{
    int kind;

    if (metatileId < SECONDARY_ID || OwnLargePart(secondaryTileset, metatileId, &kind) < 0)
        return -1;
    /* (a scattered wood on Fallarbor's mountain: its mountain ground 0x241, Route 114's west plateau) */
    if (scattered && secondaryTileset == &gTileset_Fallarbor)
        return 0x241;
    if (secondaryTileset == &gTileset_Fallarbor)
        return kind == OWN_ASH ? 0x218 : kind == OWN_SOIL ? 0x279 : -1;
    return -1;
}

/* The plain ground under such a tree's cell: the tile its lower layer is.
 * -1 for any other. */
static int OwnLargeGround(const void *secondaryTileset, int metatileId)
{
    if (secondaryTileset == &gTileset_Mossdeep)
        switch (metatileId)
        {
        /* (Change 9: the crown rows of its big round tree on grass and its beach tree on sand, MossSandTree) */
        case 0x302: case 0x303: case 0x304: case 0x30A: case 0x30B: case 0x30C: return 0x001;
        case 0x308: case 0x309: return 0x124;
        case 0x2F0: case 0x2F1: case 0x2F8: case 0x2F9: case 0x324: case 0x325:
            return 0x19E; /* the shallows, animated */
        case 0x31A: case 0x31B: return 0x001; /* grass */
        case 0x31C: case 0x31D: return 0x07C; /* the cliff's face */
        case 0x31E: case 0x31F: return 0x002; /* grass at a ledge */
        }
    else if (secondaryTileset == &gTileset_Fallarbor)
        switch (metatileId)
        {
        case 0x204: case 0x205: return 0x218; /* ash */
        case 0x206: case 0x207: return 0x279; /* brown soil */
        case 0x214: case 0x215: return 0x271; /* the soil's orange rim */
        case 0x2C2: case 0x2C3: return 0x269; /* the brick rock */
        case 0x2CC: case 0x2CD: return 0x170; /* water */
        }
    return -1;
}

bool VoxelTree_LaysGround(const void *secondaryTileset, int metatileId)
{
    int ground;

    /* in the shallows the ground pass lays the animated water itself; a Lavaridge crown's row over the cliff, the
     * cliff (LavaridgeCliffCrown) */
    if (LavaridgeCliffCrown(secondaryTileset, metatileId))
        return false;
    return !(metatileId >= SECONDARY_ID && OwnLargePart(secondaryTileset, metatileId, &ground) >= 0
             && ground == OWN_SHALLOWS);
}

int VoxelTree_Part(const void *secondaryTileset, int metatileId)
{
    if (metatileId >= SECONDARY_ID)
    {
        int part = OwnLargePart(secondaryTileset, metatileId, NULL);

        if (part >= 0)
            return part;
        part = LavaridgeLargePart(secondaryTileset, metatileId, NULL);
        if (part >= 0)
            return part;
        /* Dewford's small tree: the trunk on the sand (23A), and inside the
         * wood (243), where the next crown overlaps it. */
        if (secondaryTileset == &gTileset_Dewford
         && (metatileId == 0x23A || metatileId == 0x243))
            return VOXEL_TREE_SMALL;
        /* The General's small tree drawn over another ground: Fortree's
         * jungle floor, Route 111's pale grass, Route 112's volcanic soil. */
        if (SmallTrunkGround(secondaryTileset, metatileId) >= 0)
            return VOXEL_TREE_SMALL;
        /* Fortree's long grass at a patch's south edge, over another ground */
        if (secondaryTileset == &gTileset_Fortree
         && (metatileId == 0x208
             || (metatileId >= 0x281 && metatileId <= 0x283 && getenv("WJPC_FLAT_BUSH") != NULL)))
            return VOXEL_TREE_GRASS;   /* (0x281-0x283: the big bush's upper row - its card, EmitFortreeBush, Change 11) */
        return -1;
    }
    switch (metatileId)
    {
    /* The secret base's tree: its upper row, and the lower closed (026-027)
     * or opened (036-037, set by secret_base.c). */
    case 0x01E: return 0;
    case 0x01F: return 1;
    case 0x026: case 0x036: return 2;
    case 0x027: case 0x037: return 3;
    case 0x1D4: case 0x1D6: return 0; /* upper left, including forest edge */
    case 0x1D5: case 0x1D7: return 1;
    case 0x1DC: case 0x1DE: case 0x1E4: case 0x1E6: return 2;
    case 0x1DD: case 0x1DF: case 0x1E5: case 0x1E7: return 3;
    /* A large tree's lower row under a small tree's canopy top. */
    case 0x1EC: return 2;
    case 0x1ED: return 3;
    /* A lower row under the canopy top of a tree one column to the side, as
     * in staggered woods: 1F3 is the left half, 1F2 the right. */
    case 0x1F3: return 2;
    case 0x1F2: return 3;
    /* An upper row in front of a fence or rock (the Safari Zone's). */
    case 0x1FC: return 0;
    case 0x1FD: return 1;
    /* Small trees: the edge of a wood, and inside it where the next crown
     * overlaps the trunk. 1F4-1F5 also carry a neighbour's leaves. */
    case 0x016: case 0x017: case 0x0C6: case 0x0C7:
    case 0x1F4: case 0x1F5: return VOXEL_TREE_SMALL;
    case 0x015: return VOXEL_TREE_GRASS; /* long grass */
    default: return -1;
    }
}

int VoxelTree_GroundMetatile(const void *secondaryTileset, int metatileId)
{
    if (metatileId >= SECONDARY_ID)
    {
        int own = OwnLargeGround(secondaryTileset, metatileId);

        if (own >= 0)
            return own;
        /* Brennan 2026-11-21 17:25 (Verdanturf's flowers in 3D, VoxelTree_EmitInstance): under the Mauville
         * tileset's flower card the plain grass (0x204), not the tile's own teal square round the drawn flower.
         * WJPC_MAUVILLE_FLOWERS_FLAT=1: as drawn. */
        if (secondaryTileset == &gTileset_Mauville && metatileId >= 0x211 && metatileId <= 0x216)
        {
            static int sFlat = -1;
            if (sFlat < 0)
                sFlat = getenv("WJPC_MAUVILLE_FLOWERS_FLAT") != NULL;
            if (!sFlat)
                return 0x204;
        }
        /* Brennan 2026-11-23 21:03 (audit item 31, seaweed: "stand them up like tall grass"): under the Underwater
         * tileset's seaweed card (VoxelTree_EmitInstance) the trench floor next to it: 0x216 (Route 126's, 0x201's
         * palette), 0x2A9 (Route 124's darker one, 0x281's). WJPC_SEAWEED_FLAT=1: as drawn. */
        if (secondaryTileset == &gTileset_Underwater && (metatileId == 0x201 || metatileId == 0x281)
         && getenv("WJPC_SEAWEED_FLAT") == NULL)
            return metatileId == 0x201 ? 0x216 : 0x2A9;
        /* Brennan 2026-11-22 (13:37 list B1): under Rusturf Tunnel's rock mounds (VoxelTree_EmitInstance) its plain
         * floor (0x202) or rock top (0x211), the drawing's own ground layer. WJPC_FLAT_FLOOR_ROCKS=1: as drawn. */
        if (secondaryTileset == &gTileset_RusturfTunnel && metatileId >= 0x203 && metatileId <= 0x206
         && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            return metatileId <= 0x204 ? 0x202 : 0x211;
        /* Project QA (Brennan 2026-12-03, Shoal Cave's ice room: "Rocks need to be 3D"): under its ice rocks (0x37D,
         * 0x37E - rock mounds now, VoxelTree_EmitInstance) the striped ice (0x38D) */
        if (secondaryTileset == &gTileset_Cave && (metatileId == 0x37D || metatileId == 0x37E)
         && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            return 0x38D;
        if (secondaryTileset == &gTileset_Cave && (metatileId == 0x205 || metatileId == 0x35B)
         && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            return 0x211;
        /* (Change 13: under Mirage Tower's rocks its sand, 0x211) */
        if (secondaryTileset == &gTileset_MirageTower && (metatileId == 0x202 || metatileId == 0x203)
         && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            return 0x211;
        /* (Change 14, Sky Pillar: "needs to be 3D") under its rock (0x20F, on the dark row 0x207, at the north rail 0x2AD) and rubble
         * (0x21F, 0x217) the floor they are drawn on */
        if (secondaryTileset == &gTileset_Pacifidlog && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL
         && (metatileId == 0x20F || metatileId == 0x207 || metatileId == 0x2AD || metatileId == 0x21F || metatileId == 0x217))
            return metatileId == 0x2AD ? 0x264 : metatileId == 0x207 || metatileId == 0x217 ? 0x235 : 0x234;
        /* C9: under Meteor Falls' floor rocks, the floor (0x21F: the darker floor) */
        if (secondaryTileset == &gTileset_MeteorFalls && (metatileId == 0x20E || metatileId == 0x20F || metatileId == 0x21F)
         && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            return metatileId == 0x21F ? 0x229 : 0x201;
        /* (Change 9: under Slateport's bushes the grass, under Lilycove's urn its sand: add_prop_cards.py) */
        if (getenv("WJPC_FLAT_PROPS") == NULL && secondaryTileset == &gTileset_Slateport && metatileId == 0x243)
            return 0x001;
        if (getenv("WJPC_FLAT_PROPS") == NULL && secondaryTileset == &gTileset_Lilycove && metatileId == 0x2A2)
            return 0x002;
        if (getenv("WJPC_FLAT_PROPS") == NULL && secondaryTileset == &gTileset_Lilycove && metatileId == 0x240)
            return 0x19E;
        if (getenv("WJPC_FLAT_PROPS") == NULL && secondaryTileset == &gTileset_Mossdeep && metatileId == 0x300)
            return 0x001;
        /* (Change 11: under the Battle Frontier's round bushes the grass - the dark grass round 0x202, the light 0x203) */
        if (getenv("WJPC_FLAT_PROPS") == NULL && secondaryTileset == &gTileset_BattleFrontierOutsideEast
         && (metatileId == 0x202 || metatileId == 0x203))
            return metatileId == 0x202 ? 0x201 : 0x001;
        if (getenv("WJPC_FLAT_PROPS") == NULL && secondaryTileset == &gTileset_EverGrande)
        {
            if (metatileId == 0x23B || metatileId == 0x233 || metatileId == 0x234)
                return 0x001;
            if (metatileId == 0x220 || metatileId == 0x23F)
                return metatileId == 0x220 ? 0x221 : 0x222;
        }
        /* Brennan 2026-11-22 (C7): under the rocks by Fallarbor's Contest Hall (0x223), the soil. */
        if (secondaryTileset == &gTileset_Fallarbor && metatileId == 0x223 && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            return 0x279;
        /* Project QA (Brennan's Hoenn 3D review, Route 113: "the small rocks/boulders are 2D"): under its ash-covered
         * boulder (0x219) and rock pile (0x21A), the plain ash (0x218) */
        if (secondaryTileset == &gTileset_Fallarbor && (metatileId == 0x219 || metatileId == 0x21A)
         && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            return 0x218;
        /* Dewford's crown top over the sand. */
        if (secondaryTileset == &gTileset_Dewford && metatileId == 0x239)
            return 0x124;
        /* (Change 11, Brennan Change 9 part 2, Route 105's islands: "2D trees laying here", "2D Trees here" - the same
         * crown top drawn over the water (0x219), north of a small tree on the shore: the water. WJPC_DEWFORD_WATER_CROWN=1) */
        if (secondaryTileset == &gTileset_Dewford && metatileId == 0x219 && getenv("WJPC_DEWFORD_WATER_CROWN") == NULL)
            return 0x170;
        /* A secondary tileset's own small crown top over its ground, north
         * of a trunk, on the maps the relief does not clear it on (its
         * CANOPY record): the ground the crown is drawn over. */
        if ((secondaryTileset == &gTileset_Rustboro && metatileId == 0x2C0)
         || (secondaryTileset == &gTileset_Lilycove && metatileId == 0x277))
            return 0x079; /* rock (Southern Island, Route 123) */
        /* Route 112's crowns over its dark rock, where no slope of the
         * relief draws the rock instead */
        if (secondaryTileset == &gTileset_Lavaridge && (metatileId == 0x211 || metatileId == 0x20B))
            return metatileId == 0x211 ? 0x274 : 0x27A;   /* (Change 14: the red rock they are drawn over; brown 0x079 / 0x07D before) */
        if (secondaryTileset == &gTileset_BattleFrontierOutsideWest && metatileId == 0x3F8)
            return 0x204;
        if (secondaryTileset == &gTileset_Mauville && metatileId == 0x2C1)
            return 0x205; /* Verdanturf's grass */
        /* (their crown tops beside the pillars - 36C/37E left, 36D right: the grass, Change 13) */
        if (secondaryTileset == &gTileset_Mauville && getenv("WJPC_FLAT_PILLAR_TREES") == NULL
         && (metatileId == 0x36C || metatileId == 0x37E || metatileId == 0x36D))
            return 0x001;
        if (secondaryTileset == &gTileset_EverGrande && metatileId == 0x262)
            return 0x222;
        if (secondaryTileset == &gTileset_Fortree && (metatileId == 0x316 || metatileId == 0x317))
            return 0x001; /* grass (Faraway Island) */
        /* Project QA Change 11 (Route120_01 #3, "these should be 3D around the region"): the big round bush's lower
         * row - the bush stands as a card (EmitFortreeBush), the cells are its grass. WJPC_FLAT_BUSH=1: flat. */
        /* (Change 13: and the 4-wide bush's upper row - 0x2D7/0x2DF/0x2E7, its card - the grass) */
        if (secondaryTileset == &gTileset_Fortree && getenv("WJPC_FLAT_BUSH") == NULL
         && (metatileId == 0x2D7 || metatileId == 0x2DF || metatileId == 0x2E7))
            return 0x001;
        if (secondaryTileset == &gTileset_Fortree
         && ((metatileId >= 0x270 && metatileId <= 0x272) || (metatileId >= 0x281 && metatileId <= 0x283))
         && getenv("WJPC_FLAT_BUSH") == NULL)
            return 0x001;
        /* Fortree's canopy over the next row's trunks (its crowns' tops,
         * as 00E-00F are the General's), and the cells under a palm's
         * crown and trunk (the palm stands as a model of its own) */
        if (secondaryTileset == &gTileset_Fortree
         && (metatileId == 0x244
             || (metatileId >= 0x248 && metatileId <= 0x24A)
             || (metatileId >= 0x250 && metatileId <= 0x252)
             || metatileId == 0x241 || metatileId == 0x25C || metatileId == 0x273))
            return 0x001;
        /* Project QA Change 14 (Brennan, Route 119's river: "2D tree laid here needs to be gone"): the other tiles with a
         * small tree's crown top drawn over a cliff, water, pale grass or a path (found by their upper layer, the
         * General's 00E): the tile without it. WJPC_CROWN_TOPS_DRAWN=1: as drawn. */
        {
            static const struct { const struct Tileset *set; uint16_t mt, plain; } kTops[] = {
                { &gTileset_Fortree, 0x207, 0x206 }, { &gTileset_Fortree, 0x222, 0x078 }, { &gTileset_Fortree, 0x223, 0x07A },
                { &gTileset_Fortree, 0x227, 0x072 }, { &gTileset_Fortree, 0x276, 0x291 }, { &gTileset_Fortree, 0x2DC, 0x078 },
                { &gTileset_Fortree, 0x2DD, 0x079 }, { &gTileset_Fortree, 0x2DE, 0x07A }, { &gTileset_Fortree, 0x2E6, 0x001 },
                { &gTileset_Mauville, 0x21E, 0x221 }, { &gTileset_Mauville, 0x21F, 0x079 }, { &gTileset_Mauville, 0x243, 0x171 },
                { &gTileset_Mauville, 0x36E, 0x01C }, { &gTileset_Mauville, 0x36F, 0x35F },
                { &gTileset_Lavaridge, 0x210, 0x271 }, { &gTileset_Lavaridge, 0x203, 0x279 }, { &gTileset_Lavaridge, 0x21A, 0x271 },
            };
            static int sDrawn = -1;

            if (sDrawn < 0)
                sDrawn = getenv("WJPC_CROWN_TOPS_DRAWN") != NULL;
            for (unsigned i = 0; !sDrawn && i < sizeof(kTops) / sizeof(kTops[0]); ++i)
                if (secondaryTileset == kTops[i].set && metatileId == kTops[i].mt)
                    return kTops[i].plain;
        }
        /* the crown's top over the path (the General's 00E-00F on it) */
        if (secondaryTileset == &gTileset_Fortree && (metatileId == 0x24B || metatileId == 0x24C))
            return 0x261;
        /* Lavaridge (LavaridgeTreesOn): a small ash tree's crown top (2C4) and a large tree's top fringe (2DE-2DF green,
         * 2D0-2D1 ash) over the pink rock - the plain rock 271 (2C5-2C7, 2D2-2D5, 2DC-2DD, the same over the cliff, have
         * no plain tile: VoxelTree_FringeVariant) */
        if (secondaryTileset == &gTileset_Lavaridge && LavaridgeTreesOn()
         && (metatileId == 0x2C4 || metatileId == 0x2DE || metatileId == 0x2DF || metatileId == 0x2D0
             || metatileId == 0x2D1))
            return 0x271;
        return metatileId;
    }
    /* Project QA (Brennan's Hoenn 3D review, Safari Zone North: "pebble ricks are 2D"): under the General's small rock
     * on the sand (0x0E2, a rock mound now: VoxelTree_EmitInstance), the plain sand (0x124) */
    if (metatileId == 0x0E2 && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
        return 0x124;
    switch (metatileId)
    {
    case 0x1C6: case 0x1C7: return 0x00D; /* tall grass without canopy */
    case 0x1CE: case 0x1CF: return 0x001; /* ordinary grass */
    /* A small tree's canopy top, over whatever it stood in front of. The
     * fence feet under 040 have no metatile of their own: grass. */
    case 0x00E: case 0x00F: case 0x040: return 0x001;
    case 0x01D: return 0x002; /* ledge edge */
    case 0x025: return 0x00D; /* tall grass */
    case 0x02D: return 0x0A1; /* reflective water */
    case 0x035: case 0x193: return 0x170; /* calm water */
    case 0x0CE: return 0x091; /* rock wall, sand base */
    default: return metatileId;
    }
}

/*
 * The trunk's ground. Where the cell's relief is level, one plate at its
 * height. On a piece of slope one level tall (a band, a face, a corner: a
 * wood on a mountain's rock, Route 112's trees on the crags' bands) the
 * relief itself, the trunk's drawing laid on it: a plate at the centre's
 * height stood off the slope round it, half a level over its foot and
 * under its top, the void seen either side. The tree stands at the
 * centre's height either way. Anything taller is still a plate (Route
 * 120's wood, its cells rising two levels along their south edge: drawn,
 * more of the void showed past them). Past the last map, no relief.
 */
static bool OneLevelSlope(const int16_t *g)
{
    int lo, hi;

    if (g == NULL)
        return false;
    lo = hi = g[0];
    for (unsigned i = 1; i < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++i)
    {
        lo = g[i] < lo ? g[i] : lo;
        hi = g[i] > hi ? g[i] : hi;
    }
    return hi - lo == 16;
}

/* Brennan 2026-11-21 16:26 (21j: F9 and F12 each stopped it - the shadows under the far ring's trees flicker as the
 * camera moves): a ring tree lays its own ground (roots and shadow) as a map's tree does, and the ring's ground
 * (VoxelMesh_EmitBorder) lays its cell too, at the very same height - two faces in one place, which the depth
 * buffer decides differently from frame to frame (test machine, Route 110 by Mauville: 11498 of the ring trees'
 * ground points share a height with the ring's ground; a map's own ground leaves its trees' cells to them).
 * A ring tree's ground now lies 1/64 tile over it (a quarter of a game pixel) and always shows.
 * WJPC_BELT_TREE_GROUND_LEVEL=1: as before. */
static VOXEL_TLS float sGroundRaise;
static VOXEL_TLS bool sBeltNoGround;

/* Brennan 2026-11-21 17:25 (21k: "the bigger 3D trees have the exact same thin black border/edge line underneath/
 * around them that the fences had"): a tree's ground square read its picture right up to the texel edges, and his
 * GPU read the next square's pixels there (the fence lines' cause, 21k). A quarter texel in on each side (any
 * position inside the edge texel reads that texel). WJPC_TREE_GROUND_INSET=x texels: another inset (0: as before). */
static void InsetGroundUV(float *u0, float *v0, float *u1, float *v1)
{
    static float sIn = -1.0f;
    if (sIn < 0.0f)
        sIn = getenv("WJPC_TREE_GROUND_INSET") ? (float)atof(getenv("WJPC_TREE_GROUND_INSET")) : 0.45f; /* (22b: 0.25 -> 0.45, Route 102) */
    const float d = sIn / VOXEL_TREE_TEXTURE_DIM;
    *u0 += *u0 < *u1 ? d : -d;
    *u1 += *u0 < *u1 ? -d : d;
    *v0 += *v0 < *v1 ? d : -d;
    *v1 += *v0 < *v1 ? -d : d;
}

static void EmitGround(VoxelBuilder *builder, const VoxelMapInstance *inst, int x, int y,
                       float u0, float v0, float u1, float v1)
{
    float lift = builder->lift, shift = builder->shift;

    InsetGroundUV(&u0, &v0, &u1, &v1);

    /* on a mountain's rock the ground pass lays the rock (EmitTreeStep) */
    if (inst != NULL && VoxelMesh_TreeOnRock(inst, x, y))
        return;
    /* Brennan 2026-11-22 16:35 (Verdanturf's west woods, after 22b's floor: "jagged, overlapping grey ground shards
     * ... around and between the bases of the 3D trees"): a belt tree's own ground square stood at its tree's level,
     * over the wood's smooth floor (voxel_mesh_builder.c) - squares at many levels between the crowns. The floor is
     * the ground now; the belt's trees lay none (sBeltNoGround). WJPC_BELT_TREE_SQUARES=1: as before. */
    if (inst == NULL && sBeltNoGround)
        return;
    /* Project QA Change 9 (Brennan 2026-12-12: "the tree floor needs to be ground and trunks on trees not leaves, check
     * this for all forests"): a wood's trees past the maps lay their squares now; where the wood climbs, a flat square
     * at each tree's level stood as terraced panels with edges between the rows (Route 103's north woods). A belt
     * tree's square follows the wood's floor instead: each corner at the floor's height there (+ the raise).
     * WJPC_BELT_SQUARE_FLAT=1: flat at the tree's level, as before. */
    /* Project QA Change 13: a cell carried out from the map's edge lays its own ground (the map's edge cell's, as the
     * map's own trees stand on theirs) - a square of the wood's floor over it stood down the rock face past Route
     * 104's west edge, its skirt hanging as dark arches */
    /* (Brennan 2026-12-17 08:03, Route 119's river and Route 104: "Trees need shadows underneath it", "There are
     * still 2D trees on the ground"): without its square the tree had no trunk or shadow ring. Its square is laid
     * flat at the tree's own level (the extruded cell's, VoxelMesh_BorderLevel), with no skirt. */
    if (inst == NULL && VoxelMesh_BeltExtruded(x, y))
    {
        int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], sd[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
        const int n = VOXEL_RELIEF_SIDE - 1;
        /* (its corners on the cell's own ground - where the mountain ramps under it a flat square stood out as a
         * panel between the rows of trees, Safari Zone NE) */
        if (getenv("WJPC_EXTRUDE_NO_SQUARES") == NULL && VoxelMesh_ExtrudedLattice(x, y, g, sd))
        {
            static const int kCorner[4] = { 0, VOXEL_RELIEF_SIDE - 1, (VOXEL_RELIEF_SIDE - 1) * VOXEL_RELIEF_SIDE,
                                            VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE - 1 };
            VoxelVertex v[4];
            for (int q = 0; q < 4; q++)
            {
                int k = kCorner[q];
                v[q] = (VoxelVertex){ (float)x + (float)(q & 1), g[k] / 16.0f - builder->lift + sGroundRaise,
                                      (float)y + (float)(q >> 1) + sd[k] / 16.0f - builder->shift,
                                      (q & 1) ? u1 : u0, (q >> 1) ? v1 : v0, 1.0f };
            }
            float lo = v[0].y, hi = v[0].y;
            for (int q = 1; q < 4; q++)
                lo = v[q].y < lo ? v[q].y : lo, hi = v[q].y > hi ? v[q].y : hi;
            (void)n;
            /* (not on a steep cell - over half a level across it, as the wood's squares: stretched there it showed as
             * striped slivers beside the crowns; the trunk is behind the crown anyway) */
            if (hi - lo <= 0.5f)
                VoxelMesh_WoodSquare(builder, v, x, y, sGroundRaise);
        }
        return;
    }
    if (inst == NULL && getenv("WJPC_BELT_SQUARE_FLAT") == NULL && VoxelTree_PartAt(x, y) >= 0)
    {   /* (a wood's tree; not a lone ledge tree, whose ground is not the wood's floor - Lavaridge's terraces) */
        float hc[4], hs;
        bool ok = true;
        for (int q = 0; q < 4 && ok; q++)
            ok = VoxelMesh_WoodFloorMean(x + (q & 1), y + (q >> 1), 0, &hc[q], &hs);
        if (ok)
        {
            const float rel = builder->base + builder->lift;
            float lo = hc[0], hi = hc[0];
            for (int q = 1; q < 4; q++)
                lo = hc[q] < lo ? hc[q] : lo, hi = hc[q] > hi ? hc[q] : hi;
            /* (on a steep climb - over half a level across the cell: woods up a mountain's side, south of Route
             * 113 - the squares stood as tilted patches of the tree's grass on the rock: none there, the trunk is
             * out of sight behind the crown anyway) */
            /* (but not where the floor comes down to the shore - its low side at the ground's own level: nothing
             * stands under it there, and without its square the sky showed through - Petalburg's west woods by the
             * sea, Change 9 Part 1 "blue sky here") */
            /* (Change 14: from half a level on, and only beside the water it stays - Verdanturf's west woods, down from
             * Route 116, showed the trunks' red rings standing on end between the crowns) */
            if (hi - lo >= 0.5f && getenv("WJPC_STEEP_SQUARES") == NULL)
            {
                bool shore = false;
                for (int dy = -1; dy <= 1 && !shore; dy++)
                    for (int dx = -1; dx <= 1 && !shore; dx++)
                        shore = VoxelMesh_BeltWater(x + dx, y + dy);
                if (!shore)
                    return;
            }
            if (hi - lo > 1.0f / 64.0f && hi - lo < 2.0f)
            {
                const float x0 = (float)x, x1 = (float)x + 1.0f, z0 = (float)y, z1 = (float)y + 1.0f;
                const VoxelVertex sq[4] = {{x0, hc[0] - rel + sGroundRaise, z0, u0, v0, 1.0f},
                                           {x1, hc[1] - rel + sGroundRaise, z0, u1, v0, 1.0f},
                                           {x0, hc[2] - rel + sGroundRaise, z1, u0, v1, 1.0f},
                                           {x1, hc[3] - rel + sGroundRaise, z1, u1, v1, 1.0f}};
                VoxelMesh_WoodSquare(builder, sq, x, y, sGroundRaise);
                /* (Change 9 Part 1, Petalburg's west woods by the sea, "blue sky here": at the wood's edge the floor
                 * stood over the lower cell beside it - the sea's shore - with nothing under its side, and the sky
                 * showed through between. A skirt of the same ground hangs from each such side, 1.5 levels down.
                 * WJPC_WOOD_EDGE_OPEN=1: none, as before.) */
                if (getenv("WJPC_WOOD_EDGE_OPEN") == NULL)
                {
                    static const int kSide[4][4] = { {0, 2, -1, 0}, {1, 3, 1, 0}, {0, 1, 0, -1}, {2, 3, 0, 1} };
                    const float depth = 1.5f;
                    for (int k = 0; k < 4; k++)
                    {
                        int nx = x + kSide[k][2], ny = y + kSide[k][3];
                        if (VoxelTree_PartAt(nx, ny) >= 0 || VoxelWorld_GetInstanceAt(nx, ny) != NULL)
                            continue;
                        int a = kSide[k][0], b = kSide[k][1];
                        float ax = (float)x + (float)(a & 1), az = (float)y + (float)(a >> 1);
                        float bx = (float)x + (float)(b & 1), bz = (float)y + (float)(b >> 1);
                        float ha = hc[a] - rel + sGroundRaise, hb = hc[b] - rel + sGroundRaise;
                        VoxelBuilder_Quad(builder,
                            &(VoxelVertex){ax, ha, az, u0, v0, 0.8f},
                            &(VoxelVertex){bx, hb, bz, u1, v0, 0.8f},
                            &(VoxelVertex){bx, hb - depth, bz, u1, v1, 0.8f},
                            &(VoxelVertex){ax, ha - depth, az, u0, v1, 0.8f});
                    }
                }
                return;
            }
        }
    }
    if (inst == NULL && VoxelTree_PartAt(x, y) >= 0)
    {
        const VoxelVertex sq[4] = {{(float)x, sGroundRaise, (float)y, u0, v0, 1.0f},
                                   {(float)x + 1.0f, sGroundRaise, (float)y, u1, v0, 1.0f},
                                   {(float)x, sGroundRaise, (float)y + 1.0f, u0, v1, 1.0f},
                                   {(float)x + 1.0f, sGroundRaise, (float)y + 1.0f, u1, v1, 1.0f}};
        VoxelMesh_WoodSquare(builder, sq, x, y, sGroundRaise);
        return;
    }
    if (inst == NULL || !OneLevelSlope(VoxelRelief_Cell(inst, x, y)))
    {
        VoxelMesh_Top(builder, (float)x, (float)y, inst == NULL ? sGroundRaise : 0.0f, 0.0f, u0, v0, u1, v1, 1.0f);
        return;
    }
    builder->lift = 0.0f;
    builder->shift = 0.0f;
    VoxelMesh_ReliefGround(builder, inst, x, y, u0, v0, u1, v1);
    builder->lift = lift;
    builder->shift = shift;
}

/* The small crown is 16:32: width 1, length 2 tiles, at the same 50 degrees
 * and sunk the same way as the large one, standing on its one-cell trunk.
 * Dewford's own small tree has its art at 64,0, the General one at 32,32;
 * a trunk on a secondary tileset's ground keeps the General's crown.
 * Long grass is drawn the same: its tuft (16:32 at 80,32) leant back over
 * its floor (96,32), every cell of a patch alike. The tuft of the cell south
 * of a walker stands in front of it up to its shoulders, as the GBA's grass
 * covers all but its head. */
static VOXEL_TLS bool sNoGround; /* POL-48: the crown alone, on ground already drawn */

/* (voxel_tree.h: which vertices are whose tree, for the see-through) */
#define TREE_SPANS 2048u
static VOXEL_TLS unsigned sSpanCount;
static VOXEL_TLS VoxelTreeSpan *sSpanList;

void VoxelTree_SpansBegin(void)
{
    sSpanCount = 0;
}

const VoxelTreeSpan *VoxelTree_Spans(unsigned *count)
{
    *count = sSpanList != NULL ? sSpanCount : 0;
    return sSpanList;
}

/* the builder's vertices from `first` on are the tree's at (x, y) */
static void NoteSpan(const VoxelBuilder *builder, int x, int y, unsigned first)
{
    VOXEL_TLS_TABLE(VoxelTreeSpan, spans, TREE_SPANS);
    VoxelTreeSpan *last;

    sSpanList = spans;
    if (spans == NULL || builder->count <= first)
        return;
    last = sSpanCount != 0 ? &spans[sSpanCount - 1] : NULL;
    if (last != NULL && last->x == x && last->y == y && last->first + last->count == first)
    {
        last->count = builder->count - last->first;
        return;
    }
    if (sSpanCount >= TREE_SPANS)
        return;
    spans[sSpanCount++] = (VoxelTreeSpan){ x, y, first, builder->count - first };
}

/* (the packed wood of WJPC_PACK_SLOPE_WOODS: a second tree on a square, off its place) */
static VOXEL_TLS float sPackX, sPackZ;

static void EmitSmallCell(VoxelBuilder *builder, const VoxelMapInstance *inst, int x, int y,
                          const void *secondaryTileset, int metatileId, int part, bool rock)
{
    static const uint8_t kTrunks[][2] = {
        [TRUNK_JUNGLE] = { 48, 48 }, [TRUNK_GRASS_ROAD] = { 80, 16 }, [TRUNK_VOLCAN] = { 64, 32 },
        [TRUNK_GENERAL] = { 48, 32 }, [TRUNK_ACCESS] = { 112, 32 }, [TRUNK_ASH] = { 144, 48 },
    };
    bool grass = part == VOXEL_TREE_GRASS;
    int ground = grass ? -1 : SmallTrunkGround(secondaryTileset, metatileId);
    bool dewford = !grass && metatileId >= SECONDARY_ID && ground < 0;
    int cx = grass ? 80 : dewford ? 64 : 32, cy = dewford ? 0 : 32;
    if (ground == TRUNK_ASH) /* (the ash-covered small tree's own crown, 128,48) */
        cx = 128, cy = 48;
    int tx = ground >= 0 ? kTrunks[ground][0] : cx + 16, ty = ground >= 0 ? kTrunks[ground][1] : cy;
    float wx = (float)x + sPackX, wz = (float)y + sPackZ;
    /* Against a mountain's face (its rock right behind the crown's cell,
     * Route 110's cave) or under higher ground right behind the trunk (a
     * terrace's edge) the crown stands up steeper, its top at the trunk
     * cell's back edge: leant back at 50 degrees it ran into the rock and
     * came out of it wherever the rock falls away, a corner's slope, and
     * the higher ground's top cut it across. */
    const float rise = 1.532089f, run = rock ? 0.8f : 1.285575f;
    const float baseHeight = -0.10f;
    /* 0.15 further forward than half the large tree's: any less and the
     * leaves stand through the ground behind the trunk. Dewford's another
     * 0.15, so its crown stands over the shadow drawn on its sand. */
    float baseZ = wz + (dewford ? 0.975f : 0.825f);

    if (!sNoGround)
        EmitGround(builder, inst, x, y, TEX_U(tx), TEX_V(ty), TEX_U(tx + 16), TEX_V(ty + 16));
    const unsigned spanFirst = builder->count;
    builder->rounded = true;
    VoxelBuilder_Quad(builder,
        /* POL (Brennan 2026-11-15: "a white line going across the top of the trees", Route 111): the card's top
         * edge read the row of the tree texture over its own art (another tree's foot) wherever a screen row
         * fell right on the edge - a thin light line over a whole row of crowns. A quarter texel inside. */
        &(VoxelVertex){wx,        baseHeight + rise, baseZ - run, TEX_U(cx),      TEX_V(cy + 0.25f), 1.0f},
        &(VoxelVertex){wx + 1.0f, baseHeight + rise, baseZ - run, TEX_U(cx + 16), TEX_V(cy + 0.25f), 1.0f},
        &(VoxelVertex){wx + 1.0f, baseHeight,        baseZ,       TEX_U(cx + 16), TEX_V(cy + 32), 1.0f},
        &(VoxelVertex){wx,        baseHeight,        baseZ,       TEX_U(cx),      TEX_V(cy + 32), 1.0f});
    builder->rounded = false;
    if (!grass)
        NoteSpan(builder, x, y, spanFirst);
}

/* A 2x2 tree's art: its crown (rows of `rowPx` texels), its trunk's ground,
 * and how far into the trunk row the crown's foot stands (`foot`, cells
 * from its north edge): on its trunk's shadow. The General's large tree,
 * and the secret base's, closed or open: their upper rows are the same
 * drawing. The secret base's shadow is drawn further south and its crown
 * has no margin under the trunk: at the large tree's foot it stood on the
 * shadow's north rim, the tree floating over the ground. */
typedef struct
{
    uint8_t crownX, crownY, rowPx, groundX, groundY;
    float foot;
    /* the ground is a transparent decal over the water the ground pass
     * lays (VoxelTree_LaysGround), not an opaque plate */
    bool decal;
} LargeArt;

static const LargeArt kLargeTree = { 0, 0, 18, 32, 0, 0.35f, false };
static const LargeArt kBaseTree = { 0, 64, 16, 96, 0, 0.66f, false };
static const LargeArt kBaseTreeOpen = { 32, 64, 16, 96, 0, 0.66f, false };
/* A secondary tileset's own 2x2 trees: a 32x32 crown, trunk included, and
 * only the trunk row's ground (32x16); groundY is 16 texels above it, as the
 * trunk row is row 1. The foot stands the trunk's drawn foot on the middle
 * of its shadow. */
static const LargeArt kOwnTrees[] = {
    [OWN_GRASS] = { 64, 64, 16, 64, 80, 1.15f, false },    /* tree_base_mossdeep.png at 64,96 */
    [OWN_SHALLOWS] = { 64, 64, 16, 96, 80, 0.95f, true },  /* tree_base_water_mossdeep.png at 96,96 */
    [OWN_SOIL] = { 96, 64, 16, 0, 80, 1.00f, false },      /* tree_north_base_rock.png at 0,96 */
    [OWN_ASH] = { 96, 64, 16, 32, 80, 1.00f, false },      /* tree_north_base_ash.png at 32,96 */
};

/* Lavaridge's large trees (LavaridgeLargePart): the General's crown (green) or its ash copy at 128,0, on the pink
 * rock's ground at 160,0 (the ash tree's at 192,0: its roots in the ash trunk's red-browns)
 * (tools/voxel3ds/add_lavaridge_tree_cards.py) */
static const LargeArt kLavaridgeTree = { 0, 0, 18, 160, 0, 0.35f, false };
static const LargeArt kLavaridgeAshTree = { 128, 0, 18, 192, 0, 0.35f, false };

static const LargeArt *LargeArtOf(const void *secondaryTileset, int metatileId)
{
    int ground;
    bool ash;

    if (metatileId >= SECONDARY_ID && OwnLargePart(secondaryTileset, metatileId, &ground) >= 0)
        return &kOwnTrees[ground];
    if (metatileId >= SECONDARY_ID && LavaridgeLargePart(secondaryTileset, metatileId, &ash) >= 0)
        return ash ? &kLavaridgeAshTree : &kLavaridgeTree;
    switch (metatileId)
    {
    case 0x01E: case 0x01F: case 0x026: case 0x027: return &kBaseTree;
    case 0x036: case 0x037: return &kBaseTreeOpen;
    default: return &kLargeTree;
    }
}

/* One row of a large crown: the card that stands over the cell (x, y) as
 * the half of row `row`, column `col`, of a tree whose trunk row is
 * y - row + 1. */
static VOXEL_TLS bool sCrownCliff;   /* (VoxelTree_EmitInstance: a Lavaridge tree against its cliff) */

/* Project QA (Brennan 2026-12-03 13:36, "Doubles ground in woods and trees need trunks."; on the review page "It
 * needs to be ground underneath with the trees having trunks removing the weird shadows.", "Remove second ground
 * layer. Should only be the ground then trees with trunks."): the General large tree (kLargeTree) stands on a real
 * trunk - its crown raised by the trunk's height (WJPC_TREE_TRUNK_H, tiles, 0.4), a box of bark (the stump's own
 * pixels in its ground card) under it - and its square is the plain ground (the card at 0,128,
 * tools/voxel3ds/add_plain_ground_card.py), no stump or shadow ring drawn on it; past the map no trunk decal.
 * WJPC_TREE_TRUNKS_OFF=1: as before. */
/* (Brennan 2026-12-03 17:19, review part 2: "all trees trunks needs to revert back to the original, the second ground
 * layer in the forest is the main fix here." - off: the trees as drawn, their trunks the game's own. WJPC_TREE_TRUNKS_ON=1:
 * the trunk boxes, as the part 2 review) */
static bool TreeTrunksOn(void)
{
    static int sOn = -1;
    if (sOn < 0)
        sOn = getenv("WJPC_TREE_TRUNKS_ON") != NULL;
    return sOn != 0;
}

static float TreeTrunkH(void)
{
    static float sH = -1.0f;
    if (sH < 0.0f)
        sH = getenv("WJPC_TREE_TRUNK_H") ? (float)atof(getenv("WJPC_TREE_TRUNK_H")) : 0.4f;
    return sH;
}

/* the trunk: a box under the crown's foot, centred on cx, its front just behind the crown's bottom edge at zf */
static void EmitTreeTrunk(VoxelBuilder *builder, float cx, float zf)
{
    static float sW = -1.0f;
    if (sW < 0.0f)
        sW = getenv("WJPC_TREE_TRUNK_W") ? (float)atof(getenv("WJPC_TREE_TRUNK_W")) : 0.3f;
    const float x0 = cx - sW * 0.5f, x1 = cx + sW * 0.5f, zb = zf - sW;
    /* (its top runs on up behind the crown's leaves, WJPC_TREE_TRUNK_INTO (0.3): stopped at the crown's foot, a strip
     * of ground showed between the trunk and the leaves - the crown's drawing has a clear margin at its bottom) */
    static float sInto = -1.0f;
    if (sInto < 0.0f)
        sInto = getenv("WJPC_TREE_TRUNK_INTO") ? (float)atof(getenv("WJPC_TREE_TRUNK_INTO")) : 0.3f;
    const float bot = -0.05f, top = TreeTrunkH() + sInto;
    /* (its bark: the card at 32,128, the stump's browns lightened - tools/voxel3ds/add_plain_ground_card.py) */
    const float su0 = TEX_U(32.5f), su1 = TEX_U(39.5f), sv0 = TEX_V(128.5f), sv1 = TEX_V(135.5f);
    /* (lit as the ground round it - the shader's flat light, shade + 4, as Shoal Cave's ice rocks: by its facing,
     * under its own crown, it came out black at any hour. WJPC_TREE_TRUNK_FACING_LIT=1: by its facing) */
    const float sh = getenv("WJPC_TREE_TRUNK_FACING_LIT") ? 1.0f : 5.0f;

    VoxelBuilder_Quad(builder,
        &(VoxelVertex){x0, top, zf, su0, sv0, sh}, &(VoxelVertex){x1, top, zf, su1, sv0, sh},
        &(VoxelVertex){x1, bot, zf, su1, sv1, sh}, &(VoxelVertex){x0, bot, zf, su0, sv1, sh});
    VoxelBuilder_Quad(builder,
        &(VoxelVertex){x0, top, zb, su0, sv0, sh}, &(VoxelVertex){x0, top, zf, su1, sv0, sh},
        &(VoxelVertex){x0, bot, zf, su1, sv1, sh}, &(VoxelVertex){x0, bot, zb, su0, sv1, sh});
    VoxelBuilder_Quad(builder,
        &(VoxelVertex){x1, top, zf, su0, sv0, sh}, &(VoxelVertex){x1, top, zb, su1, sv0, sh},
        &(VoxelVertex){x1, bot, zb, su1, sv1, sh}, &(VoxelVertex){x1, bot, zf, su0, sv1, sh});
}

/* (with its trunk the crown can be drawn bigger, WJPC_TREE_CROWN_SCALE (1.0): its rows then cover the floor between
 * the rows of a wood) */
static float TreeCrownScale(void)
{
    static float sK = -1.0f;
    if (sK < 0.0f)
        sK = getenv("WJPC_TREE_CROWN_SCALE") ? (float)atof(getenv("WJPC_TREE_CROWN_SCALE")) : 1.0f;
    return sK;
}

/*
 * Project QA - Change 13 (Brennan, Safari Zone North/Northeast/Northwest/Southwest/Southeast, Sootopolis: "tops of
 * trees cut off", "trees cut off"): a General large tree against a cliff stood leant back as in the open, only a
 * tileset's own tree stood up steeper (EmitCrownCard) - its crown's top ran in behind the cliff's face and was cut
 * flat. A General large tree whose ground rises a level (the relief) within three rows behind its trunk stands up as
 * the own tree does. WJPC_GENERAL_TREE_ROCK_OFF=1: as before.
 */
static bool GeneralCliffBehind(const VoxelMapInstance *inst, int x, int yt, float lift)
{
    static int sOff = -1;
    if (sOff < 0)
        sOff = getenv("WJPC_GENERAL_TREE_ROCK_OFF") != NULL;
    if (sOff)
        return false;
    /* Project QA Change 14 (Brennan, the Safari Zone's east edge, its cliff now carried on past the map: a tree with a flat
     * top there): the belt's tree under a cliff carried out from the map's edge stands steep too - leant back, its crown
     * ran into the rock */
    if (inst == NULL)
    {
        int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], sh[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];

        for (int r = 1; r <= 3 && VoxelMesh_BeltExtruded(x, yt); ++r)
            if (VoxelMesh_ExtrudedLattice(x, yt - r, g, sh)
             && g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE / 2] / 16.0f > lift + 0.75f)
                return true;
        /* (and under the mountain carried on past Route 115's east edge: "trees still cut off", the first row's tops) */
        for (int r = 1; r <= 3; ++r)
            if (VoxelMesh_R115EastMountain(x, yt - r))
                return true;
        return false;
    }
    if (x < inst->originX || x >= inst->originX + inst->width)
        return false;
    for (int r = 1; r <= 3; ++r)
        if (yt - r >= inst->originY && yt - r < inst->originY + inst->height
         && VoxelRelief_CellLift(inst, x, yt - r) > lift + 0.75f)
            return true;
    return false;
}

/* Project QA Change 14 (Brennan, the woods north of Route 117 before the terrace carried on from Route 111: "ground showing
 * through"): does the land right behind square (x, y) of the belt, of a map or carried out from an edge, stand a level over
 * `level` (world)? The tree there stands up steeply: leant back its crown ran into the terrace, whose edge lay across it.
 * WJPC_BELT_TREE_LEANT=1: as before. */
static bool BeltCliffBehind(int x, int y, float level)
{
    static int sOff = -1;
    int16_t g[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE], sh[VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE];
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y - 1);
    int top = INT16_MIN;
    float base;

    if (sOff < 0)
        sOff = getenv("WJPC_BELT_TREE_LEANT") != NULL;
    if (sOff)
        return false;
    if (inst != NULL)
    {
        const int16_t *mg = VoxelRelief_Cell(inst, x, y - 1);

        base = VoxelRelief_Base(inst);
        for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
            top = mg != NULL && mg[k] > top ? mg[k] : mg == NULL ? 0 : top;
    }
    else
    {
        if (!VoxelMesh_ExtrudedLattice(x, y - 1, g, sh))
        {
            /* (a wood's floor climbing there: a level in a row is an upright face) */
            float fh, fs;
            return VoxelMesh_WoodFloorMean(x, y - 1, 1, &fh, &fs) && fh > level + 0.4f;
        }
        base = VoxelRelief_Base(VoxelWorld_BeltRing(x, y - 1));
        for (int k = 0; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
            top = g[k] > top ? g[k] : top;
    }
    return base + top / 16.0f > level + 0.75f;
}

static void EmitCrownCard(VoxelBuilder *builder, const LargeArt *art, int x, int y, int col, int row,
                          bool steep)
{
    float wx = (float)x, wz = (float)y;
    float u0 = (art->crownX + col * 16.0f) / VOXEL_TREE_TEXTURE_DIM;
    float u1 = u0 + 16.0f / VOXEL_TREE_TEXTURE_DIM;
    /* (a quarter texel inside at the very top, as the small tree's card: EmitSmallCell) */
    float v0 = 1.0f - (art->crownY + row * (float)art->rowPx + (row == 0 ? 0.25f : 0.0f)) / VOXEL_TREE_TEXTURE_DIM;
    float v1 = 1.0f - (art->crownY + (row + 1) * (float)art->rowPx) / VOXEL_TREE_TEXTURE_DIM;
    /* The crown keeps its aspect ratio: width 2, length 2.25 tiles for the
     * large tree's 32:36, 2 for the secret base's 32:32. sin/cos(50
     * degrees), fixed in the world rather than camera billboarding.
     * Lower the transparent bottom margin into the ground so the visible
     * leaves overlap the trunk instead of exposing a horizontal cut. */
    const bool trunked = art == &kLargeTree && TreeTrunksOn();
    float k = trunked ? TreeCrownScale() : 1.0f;
    /* Project QA (Brennan 2026-12-03 17:19: "the second ground layer in the forest is the main fix here"; on Route 116
     * "The ground is doubled half way up the trees", "second ground layer needs removed, keep old tree trunks"): inside a
     * wood the ground showed between its rows of trees - lanes of ground half way up the trees in front, a second ground
     * over the real one. A General large tree with another tree behind it (inside a wood) is drawn bigger,
     * WJPC_WOOD_CROWN_SCALE (1.15), its foot where it was: its crown reaches the row behind and the trees beside it, so
     * inside a wood no ground shows between the trees, as in 2D; along the wood's front edge the trunks still show.
     * WJPC_WOOD_CROWN_SCALE=1: as before. (Brennan 2026-12-03 18:18, review part 3: "all trees need to be same size",
     * asked which: "All original size" - 1 by default now; WJPC_WOOD_CROWN_SCALE=1.15 for the part 3 look) */
    if (!trunked && art == &kLargeTree)
    {
        static float sWood = -1.0f;
        if (sWood < 0.0f)
            sWood = getenv("WJPC_WOOD_CROWN_SCALE") ? (float)atof(getenv("WJPC_WOOD_CROWN_SCALE")) : 1.15f;
        const int xl = x - col, yt = y - row + 1;
        /* (Brennan 2026-12-03 19:1x, review part 4: "i think you were right, the bigger trees made the forests look much
         * better change these trees to the bigger ones you showed earlier" - and one size for all ("all trees need to be
         * same size"): every General large tree 1.15, not only those with a tree behind (part 3). WJPC_WOOD_CROWN_BEHIND=1:
         * only those, as part 3) */
        if (sWood != 1.0f && (getenv("WJPC_WOOD_CROWN_BEHIND") == NULL
                              || VoxelTree_PartAt(xl, yt - 2) >= 0 || VoxelTree_PartAt(xl + 1, yt - 2) >= 0))
            k = sWood;
    }
    const float length = art->rowPx / 8.0f * k;
    /* Against rock or higher ground behind the trunk, a tileset's own
     * tree stands up steeper as the small one does (EmitSmallCell): leant
     * back, its upper row ran into the rock. */
    /* (a Lavaridge tree whose crown the 2D art draws over the cliff behind it - its upper row is that cliff,
     * LavaridgeCliffCrown: the crown's top at the trunk row's back edge, its foot 0.825 into the trunk row, as the
     * small tree's against rock - leant back it stood through the cliff, only its top over it) */
    static float sRockRun = -1.0f;
    if (sRockRun < 0.0f)
        sRockRun = getenv("WJPC_ROCK_RUN") ? (float)atof(getenv("WJPC_ROCK_RUN")) : 0.4f;
    const float rise = 0.766044f * length, run = (sCrownCliff ? 0.36f : steep ? sRockRun : 0.642788f) * length;
    const float baseHeight = -0.10f + (trunked ? TreeTrunkH() : 0.0f);
    float wx0 = wx, wx1 = wx + 1.0f;
    if (k != 1.0f)
    {
        const float cx = wx + (col == 0 ? 1.0f : 0.0f);
        wx0 = cx + (wx0 - cx) * k;
        wx1 = cx + (wx1 - cx) * k;
    }
    float baseZ = wz - row + 1.0f + (sCrownCliff ? 0.825f : art->foot);
    float top = 1.0f - row * 0.5f, bottom = top - 0.5f;

    /* (Change 14: the bigger crowns reach over their neighbours in the row, in one plane with them, and the leaves of the two showed in
     * turn as you walked. Each crown is turned a hair, its west end nearer than its east end: the tree on the right always lies over
     * the one on its left. WJPC_CROWNS_IN_PLANE=1: as before) */
    static float sTurn = -1.0f;
    if (sTurn < 0.0f)
        sTurn = getenv("WJPC_CROWNS_IN_PLANE") != NULL ? 0.0f : 1.0f / 256.0f;
    const float z0 = k > 1.0f && col == 0 ? sTurn : 0.0f, z1 = k > 1.0f && col != 0 ? -sTurn : 0.0f;

    /* A crown card: lit as the rounded crown it stands for. */
    const unsigned spanFirst = builder->count;
    builder->rounded = true;
    VoxelBuilder_Quad(builder,
        &(VoxelVertex){wx0, baseHeight + top * rise,    baseZ - top * run + z0,    u0, v0, 1.0f},
        &(VoxelVertex){wx1, baseHeight + top * rise,    baseZ - top * run + z1,    u1, v0, 1.0f},
        &(VoxelVertex){wx1, baseHeight + bottom * rise, baseZ - bottom * run + z1, u1, v1, 1.0f},
        &(VoxelVertex){wx0, baseHeight + bottom * rise, baseZ - bottom * run + z0, u0, v1, 1.0f});
    builder->rounded = false;
    NoteSpan(builder, x - col, y - row + 1, spanFirst);
}

/* Brennan 2026-11-26 22:59 (Jagged Pass: the ash trees' crowns stood in two pieces, the upper half a level over the
 * lower): a Lavaridge tree's upper row often lies on the cliff's edge over its trunk (2CE/2CF, 2E4/2E5), a level up -
 * its half of the crown drawn at its trunk row's level and way south instead, so the two halves meet. Set by
 * VoxelTree_EmitInstance for the one cell. WJPC_LAVARIDGE_CROWN_OWN_LEVEL=1: each row at its own, as before. */
static VOXEL_TLS bool sCrownAtSet;
static VOXEL_TLS float sCrownLift, sCrownShift;

static bool BeltTrunksOff(void)
{
    static int sOff = -1;
    if (sOff < 0)
        sOff = getenv("WJPC_BELT_TRUNKS_OFF") != NULL;
    return sOff != 0;
}

/* Project QA (Brennan 2026-12-03, the pine trees and Mossdeep's trees: "Option A , yes show me one first."): the
 * secret base tree (the "pine" of Routes 118, 119, 121) stood as a solid, round tree made from its own drawing
 * (EmitSolidTree) instead of its two leaning cards. He OK'd it on the review page (his pick A, "every Secret Base
 * tree like this"). WJPC_SOLID_BASE_TREE_OFF=1: the cards, as before. */
static bool SolidBaseTree(void)
{
    static int sOn = -1;
    if (sOn < 0)
        sOn = getenv("WJPC_SOLID_BASE_TREE_OFF") == NULL;
    return sOn != 0;
}
static void EmitSolidTree(VoxelBuilder *builder, const LargeArt *art, int x, int y);

static void EmitCell(VoxelBuilder *builder, const VoxelMapInstance *inst, const void *secondaryTileset,
                     int x, int y, int part, int metatileId, bool rock)
{
    const LargeArt *art = LargeArtOf(secondaryTileset, metatileId);
    int col = part & 1, row = part >> 1;
    float u0 = (art->groundX + col * 16.0f) / VOXEL_TREE_TEXTURE_DIM;
    float u1 = u0 + 16.0f / VOXEL_TREE_TEXTURE_DIM;
    float v0 = 1.0f - (art->groundY + row * 16.0f) / VOXEL_TREE_TEXTURE_DIM;
    float v1 = v0 - 16.0f / VOXEL_TREE_TEXTURE_DIM;

    if (part == VOXEL_TREE_SMALL || part == VOXEL_TREE_GRASS)
    {
        EmitSmallCell(builder, inst, x, y, secondaryTileset, metatileId, part, rock);
        return;
    }
    {
        int wide, mcol = MossSandTree(secondaryTileset, metatileId, &wide);
        if (mcol >= 0)
        {
            /* (Change 9, MossSandTree: its own crown, rows of half its height) */
            const LargeArt moss = wide == 3 ? (LargeArt){ 48, 192, 24, 48, 176, 0.95f, false }
                                            : (LargeArt){ 96, 128, 16, 128, 176, 0.95f, false };
            float gu0 = (moss.groundX + mcol * 16.0f) / VOXEL_TREE_TEXTURE_DIM, gu1 = gu0 + 16.0f / VOXEL_TREE_TEXTURE_DIM;
            float gv0 = 1.0f - (moss.groundY - 16.0f) / VOXEL_TREE_TEXTURE_DIM, gv1 = gv0 - 16.0f / VOXEL_TREE_TEXTURE_DIM;
            EmitGround(builder, inst, x, y, gu0, gv0, gu1, gv1);
            EmitCrownCard(builder, &moss, x, y - 1, mcol, 0, false);
            EmitCrownCard(builder, &moss, x, y, mcol, 1, false);
            return;
        }
    }
    /* (Mossdeep's own trees the same - Brennan 2026-12-03, the pine trees and Mossdeep's trees: "Option A"; on his
     * answer A for the Secret Base tree, Mossdeep's next. WJPC_SOLID_MOSSDEEP_OFF=1: the cards, as before) */
    static int sSolidMossdeep = -1;
    if (sSolidMossdeep < 0)
        sSolidMossdeep = getenv("WJPC_SOLID_MOSSDEEP_ON") != NULL;   /* (review part 4: "they need to go back to what they were before.") */
    if (inst != NULL && SolidBaseTree() && (art == &kBaseTree || art == &kBaseTreeOpen
                                           || (sSolidMossdeep && (art == &kOwnTrees[OWN_GRASS] || art == &kOwnTrees[OWN_SHALLOWS]))))
    {
        /* (its cells' ground as drawn - the trunk's shadow - and the solid tree once, from its trunk row's west cell;
         * a tree in the shallows its roots and shadow just off the water, as its cards' - the water shows through) */
        if (art->decal)
        {
            InsetGroundUV(&u0, &v0, &u1, &v1);
            VoxelMesh_Top(builder, (float)x, (float)y, 0.02f, 0.0f, u0, v0, u1, v1, 1.0f);
        }
        else
            EmitGround(builder, inst, x, y, u0, v0, u1, v1);
        if (part == 2)
        {
            const unsigned spanFirst = builder->count;
            EmitSolidTree(builder, art, x, y);
            NoteSpan(builder, x, y, spanFirst);
        }
        return;
    }
    if (art == &kLargeTree && TreeTrunksOn())
    {
        if (part == 2)
        {
            const unsigned spanFirst = builder->count;
            EmitTreeTrunk(builder, (float)x + 1.0f, (float)y + art->foot - 0.02f);
            NoteSpan(builder, x, y, spanFirst);
        }
        /* (Brennan 2026-12-14 20:03, "make sure all background trees have stumps/trunks like original" - his reference
         * the lone tree in Safari Zone North: its drawn stump and shadow ring. WJPC_TREE_TRUNK_RING=1: with the trunk
         * box, the square's drawn ground (stump, roots and ring) instead of the plain ground - a choice for him) */
        if (!(inst == NULL && sBeltNoGround) && getenv("WJPC_TREE_TRUNK_RING") != NULL)
            EmitGround(builder, inst, x, y, u0, v0, u1, v1);
        else if (!(inst == NULL && sBeltNoGround))
            EmitGround(builder, inst, x, y, (0.0f + col * 16.0f) / VOXEL_TREE_TEXTURE_DIM,
                       1.0f - (128.0f + row * 16.0f) / VOXEL_TREE_TEXTURE_DIM,
                       (16.0f + col * 16.0f) / VOXEL_TREE_TEXTURE_DIM,
                       1.0f - (144.0f + row * 16.0f) / VOXEL_TREE_TEXTURE_DIM);
        goto crown;
    }
    /* over the water: its roots and shadow just off the surface, where the
     * water shows through and keeps its animation */
    if (art->decal)
    {
        InsetGroundUV(&u0, &v0, &u1, &v1);
        VoxelMesh_Top(builder, (float)x, (float)y, 0.02f, 0.0f, u0, v0, u1, v1, 1.0f);
    }
    /* Project QA (Brennan 2026-12-03 09:05, the woods' floor: "Ground is good. But all trees need trunks."): a belt
     * tree that lays no square of its own (sBeltNoGround - the wood's floor is the ground) lays its square's trunk,
     * roots and shadow ring without the square's ground: the card at 224,0 (tools/voxel3ds/add_trunk_decal_card.py,
     * the General large tree's ground card less its plain ground), just over the floor as its square would be.
     * WJPC_BELT_TRUNKS_OFF=1: none, as before. */
    else if (inst == NULL && sBeltNoGround && art == &kLargeTree && !BeltTrunksOff())
    {
        /* (the trunk row's half only: the upper row's half of the shadow lies under the crown, and where the wood
         * climbs it showed through the crowns of the row in front as thin lines) */
        /* (Brennan 2026-12-03, the fixes page: "Trees have weird shadows on them" - inside a wood the decals showed
         * only as dark wedges between the crowns, the trunks behind the row in front: along the wood's edge only,
         * where its trunks are seen. WJPC_WOOD_DECALS_ALL=1: under every belt tree, as 12-03 morning) */
        /* (Brennan 2026-12-03 17:19, review part 2: "the trees that did not have trunks need the games original trunks
         * with them" - under every belt tree, part 3; then on part 3's pictures, red boxes on the specks between the
         * crowns inside the woods: "need these shadows gone, look weird", "shadows are still there", "check for bad
         * shadows" - inside a wood a trunk shows only as a dark speck where two crowns part. Along the wood's edge
         * again, where the trunks are seen (the front row with its whole trunk and shadow, below).
         * WJPC_WOOD_DECALS_ALL=1: under every belt tree, as part 3) */
        /* (Brennan 2026-12-14 20:03: "make sure all background trees have stumps/trunks like original" - shown four
         * looks, his pick "B - Drawn stumps": the game's drawn stump and ring under every tree. Under every belt tree
         * again, by default. WJPC_WOOD_DECALS_EDGE_ONLY=1: along the wood's edge only, as 12-03 to 12-14) */
        static int sAllDecals = -1;
        if (sAllDecals < 0)
            sAllDecals = getenv("WJPC_WOOD_DECALS_EDGE_ONLY") == NULL;
        /* Project QA (Brennan 2026-12-03, review part 3, red boxes along the woods' front rows: "ground floor is
         * doubled still. or its the ground underneath the tree behind the other tree?", "the white line in the middle
         * of the tree line"): only the trunk row's half of the decal was laid - the lower half of the shadow ring, a
         * half circle lying out in front, and between it and the crown the floor: a white band like a second, raised
         * ground. A tree of the wood's front row (no tree south of its trunk row) lays the upper half too - its whole
         * trunk and shadow under the crown, as a tree inside a map does. Inside the wood the upper half stays off (it
         * showed through the crowns as thin lines where the wood climbs). WJPC_BELT_DECAL_UPPER_OFF=1: as before. */
        bool upper = false;
        if (row == 0 && getenv("WJPC_BELT_DECAL_UPPER_OFF") == NULL)
        {
            const int xl = x - col, yt = y + 1;
            upper = VoxelTree_PartAt(xl, yt + 1) < 0 || VoxelTree_PartAt(xl + 1, yt + 1) < 0;
        }
        if ((row == 0 && !upper) || !VoxelMesh_WoodFloorGroundAt(x, y) || (!sAllDecals && !VoxelMesh_WoodEdgeAt(x, y + (row == 0))))
            goto crown;
        float du0 = (224.0f + col * 16.0f) / VOXEL_TREE_TEXTURE_DIM, du1 = du0 + 16.0f / VOXEL_TREE_TEXTURE_DIM;
        float dv0 = 1.0f - (row * 16.0f) / VOXEL_TREE_TEXTURE_DIM, dv1 = dv0 - 16.0f / VOXEL_TREE_TEXTURE_DIM;
        InsetGroundUV(&du0, &dv0, &du1, &dv1);
        /* (in the floor's own shade: at full light the ring stood out round every tree, Route 103's north) */
        {
            /* (WJPC_WOOD_EDGE_DECAL_SHADE=x: a test - the decal along a wood's edge (WJPC_WOOD_FLOOR_EDGE) in that
             * shade, as the ground round it) */
            static float sEdgeShade = -2.0f;
            if (sEdgeShade < -1.0f)
                sEdgeShade = getenv("WJPC_WOOD_EDGE_DECAL_SHADE") ? (float)atof(getenv("WJPC_WOOD_EDGE_DECAL_SHADE")) : -1.0f;
            VoxelMesh_Top(builder, (float)x, (float)y, sGroundRaise, 0.0f, du0, dv0, du1, dv1,
                          sEdgeShade >= 0.0f ? sEdgeShade : VoxelMesh_WoodFloorShade());
        }
    }
    else if (!LavaridgeCliffCrown(secondaryTileset, metatileId))
    {
        /* Project QA (Brennan 2026-12-03, review part 3, red boxes between the crowns inside Littleroot's and
         * Southern Island's woods: "need these shadows gone, look weird", "fix shadow"): a tree inside a wood (another
         * tree south of its trunk row) lays the plain ground (the card at 0,128) - its square's drawn trunk and shadow
         * ring showed only as dark specks where two crowns part. A tree of a wood's front row keeps its drawn trunk
         * and shadow. WJPC_WOOD_INNER_SHADOWS=1: as before. */
        /* (Brennan 2026-12-14 20:03, his pick "B - Drawn stumps": a tree inside a wood keeps its drawn trunk and
         * shadow ring again, as every tree. WJPC_WOOD_INNER_PLAIN=1: the plain ground, as 12-03 to 12-14) */
        static int sInner = -1;
        if (sInner < 0)
            sInner = getenv("WJPC_WOOD_INNER_PLAIN") == NULL;
        const int yt = y - row + 1, xl = x - col;
        if (!sInner && inst != NULL && art == &kLargeTree
         && VoxelTree_PartAt(xl, yt + 1) >= 0 && VoxelTree_PartAt(xl + 1, yt + 1) >= 0)
            EmitGround(builder, inst, x, y, (0.0f + col * 16.0f) / VOXEL_TREE_TEXTURE_DIM,
                       1.0f - (128.0f + row * 16.0f) / VOXEL_TREE_TEXTURE_DIM,
                       (16.0f + col * 16.0f) / VOXEL_TREE_TEXTURE_DIM,
                       1.0f - (144.0f + row * 16.0f) / VOXEL_TREE_TEXTURE_DIM);
        else
            EmitGround(builder, inst, x, y, u0, v0, u1, v1);
    }
crown:
    {
        /* (a Lavaridge tree's upper row at its trunk row's level: sCrownAt, VoxelTree_EmitInstance) */
        float lift = builder->lift, shift = builder->shift;

        if (sCrownAtSet)
        {
            builder->lift = sCrownLift;
            builder->shift = sCrownShift;
        }
        const bool steep = rock && ((metatileId >= SECONDARY_ID && (OwnLargePart(secondaryTileset, metatileId, NULL) >= 0
                                                                    || LavaridgeLargePart(secondaryTileset, metatileId, NULL) >= 0))
                                    || (metatileId < SECONDARY_ID && art == &kLargeTree
                                        && GeneralCliffBehind(inst, x - col, y - row + 1, lift)));
        EmitCrownCard(builder, art, x, y, col, row, steep);
        /* Project QA - Change 13 (Brennan, Change 12 Route114_00 "half trees", Route 113/115/121 and the Safari Zone
         * "cut off trees"): a tree on a map's west or east edge whose other half lies past the edge, where the next
         * map or the border has no tree's half (the belt's ground or rock there), stood as half a tree - its crown cut
         * down the edge. Its other half's crown card stands too, at this cell's level. WJPC_EDGE_HALF_TREES=1: as
         * before. */
        if (inst != NULL && part >= 0 && part <= 3)
        {
            static int sHalf = -1;
            if (sHalf < 0)
                sHalf = getenv("WJPC_EDGE_HALF_TREES") != NULL;
            const int ox = col ? x - 1 : x + 1;
            /* (the other half is there only when the next map has it: the border's belt stands its trees at the
             * belt's own level - Route 114's west wood 3.5 tiles under the map's at 7 - or leaves them out) */
            const VoxelMapInstance *next = VoxelWorld_GetInstanceAt(ox, y);
            if (!sHalf && (ox < inst->originX || ox >= inst->originX + inst->width)
             && (next == NULL || VoxelTree_PartAt(ox, y) != (part ^ 1)))
            {
                EmitCrownCard(builder, art, ox, y, col ^ 1, row, steep);
                /* (a trunk row's half: its crown row's half over it too, as EmitMissingRow adds this cell's) */
                if (row == 1)
                    EmitCrownCard(builder, art, ox, y - 1, col ^ 1, 0, steep);
            }
        }
        builder->lift = lift;
        builder->shift = shift;
    }
}

/* Project QA - Change 13 (Brennan, Route 124 looking at Mossdeep's beach: "line in tree"): Mossdeep's two overlapping
 * beach trees (the south-west beach, 4,23) share a cell - the first tree's trunk-row east half with the second
 * tree's crown over it, metatile 0x356, which elsewhere is a grass wood tree's trunk-row east half. There it stood
 * that wood tree's half card a little deeper than the beach tree's west half: a seam down the crown. A 0x356 east of
 * the beach tree's trunk-row west half (0x310) is that tree's east half (0x311); the second tree stands its own
 * crown from its trunk row. WJPC_MOSS_OVERLAP_OLD=1: as before. */
static int MossOverlapTrunk(const VoxelMapInstance *inst, int x, int y, int metatileId)
{
    extern const struct Tileset gTileset_Mossdeep;
    static int sOld = -1;
    if (sOld < 0)
        sOld = getenv("WJPC_MOSS_OVERLAP_OLD") != NULL;
    if (sOld || metatileId != 0x356 || inst->secondaryTileset != &gTileset_Mossdeep || x - 1 < inst->originX
     || VoxelWorld_GetMetatileId(x - 1, y) != 0x310)
        return metatileId;
    return 0x311;
}

/* A tree part at a cell anywhere: this map's, the next map's (its own
 * tileset), or the repeated border's past the last map. */
int VoxelTree_PartAt(int x, int y)
{
    const VoxelMapInstance *at = VoxelWorld_GetInstanceAt(x, y);

    if (at == NULL)
    {
        at = VoxelWorld_Instance(0);
        return VoxelWorld_UsesTreeSprites(at)
             ? VoxelTree_Part(at->secondaryTileset, VoxelWorld_BorderMetatile(x, y)) : -1;
    }
    return VoxelWorld_UsesTreeSprites(at) ? VoxelTree_Part(at->secondaryTileset, VoxelWorld_GetMetatileId(x, y))
                                          : -1;
}

int VoxelTree_FringeVariant(const VoxelMapInstance *inst, int metatileId)
{
    static int sDrawn = -1;
    int v;

    if (sDrawn < 0)
        sDrawn = getenv("WJPC_LAVARIDGE_FRINGE_DRAWN") != NULL;
    if (sDrawn || inst == NULL || inst->secondaryTileset != &gTileset_Lavaridge || !LavaridgeTreesOn())
        return metatileId;
    switch (metatileId)
    {
    case 0x2C5: case 0x2C6: case 0x2C7: case 0x2D2: case 0x2D3: case 0x2D4: case 0x2D5: case 0x2DC: case 0x2DD:
    case 0x2CE: case 0x2CF: case 0x2E4: case 0x2E5:
        v = VoxelBuildings_LowerOnlyVariant((unsigned)metatileId);
        return v >= 0 ? v : metatileId;
    }
    return metatileId;
}

bool VoxelTree_LavaridgeAt(int x, int y)
{
    const VoxelMapInstance *at = VoxelWorld_GetInstanceAt(x, y);
    int mt;

    if (at == NULL || at->secondaryTileset != &gTileset_Lavaridge || !LavaridgeTreesOn())
        return false;
    mt = VoxelWorld_GetMetatileId(x, y);
    return mt == 0x2CC || mt == 0x2CD || LavaridgeLargePart(at->secondaryTileset, mt, NULL) >= 0;
}

/*
 * The other row of a large tree whose half is drawn over by something else:
 * a hedge, a roof, a fence or a ledge of the secondary tileset, whose
 * metatile is not a tree part. The GBA draws the rest of the leaves in that
 * metatile's art; here its row of the crown is added over it, so the crown
 * is not cut in two. Its ground is left as it is. Only inside the map: across
 * its edge the neighbour's own cells answer.
 */
/*
 * A secondary tileset's own tree (OwnLargePart) never has its crown row's
 * cells as parts: its trunk always adds that row, across the map's edge too
 * (the next map's cell, or the border's, is another tree's or its ground),
 * and so does a trunk of the repeated border (inst NULL).
 */
static void EmitMissingRow(VoxelBuilder *builder, const VoxelMapInstance *inst, const void *secondaryTileset,
                           int x, int y, int part, int metatileId, bool rock)
{
    int row = part >> 1;
    int other = row == 0 ? y + 1 : y - 1;
    bool own = metatileId >= SECONDARY_ID && OwnLargePart(secondaryTileset, metatileId, NULL) >= 0;

    if (part == VOXEL_TREE_SMALL || part == VOXEL_TREE_GRASS)
        return;
    {
        int wide;
        if (MossSandTree(secondaryTileset, metatileId, &wide) >= 0)
            return;   /* (its whole crown is stood by EmitCell) */
    }
    if (SolidBaseTree() && (LargeArtOf(secondaryTileset, metatileId) == &kBaseTree
                            || LargeArtOf(secondaryTileset, metatileId) == &kBaseTreeOpen))
        return;
    if (own)
    {
        if (VoxelTree_PartAt(x, other) == (part ^ 2))
            return;
    }
    else
    {
        if (inst == NULL || other < inst->originY || other >= inst->originY + inst->height)
            return;
        if (VoxelTree_Part(inst->secondaryTileset, VoxelWorld_GetMetatileId(x, other)) == (part ^ 2))
            return;
    }
    EmitCrownCard(builder, LargeArtOf(secondaryTileset, metatileId), x, other, part & 1, row ^ 1,
                  rock && (own || (metatileId < SECONDARY_ID && LargeArtOf(secondaryTileset, metatileId) == &kLargeTree
                                   && GeneralCliffBehind(inst, x - (part & 1), row == 0 ? y + 1 : y, builder->lift))));
}

/*
 * Does a tree whose trunk is at (x, y) stand against rock: a mountain's rock
 * behind the crown's cell, or ground higher than the trunk's right behind it
 * (the next terrace up, the next row of a wood climbing one: Route 112, 119),
 * or a 2x2 crown row standing on the rock itself (Fallarbor's brick by its
 * Pokemon Center)? Leant back, its crown ran into it.
 */
static bool AgainstRock(const VoxelMapInstance *inst, int x, int y, float lift)
{
    unsigned behind = VoxelRegions_RoleAt((unsigned)inst->layoutId, x - inst->originX, y - 2 - inst->originY);
    unsigned over = VoxelRegions_RoleAt((unsigned)inst->layoutId, x - inst->originX, y - 1 - inst->originY);
    int part = VoxelTree_Part(inst->secondaryTileset, VoxelWorld_GetMetatileId(x, y));
    bool large = part != VOXEL_TREE_SMALL && part != VOXEL_TREE_GRASS;

    /* Brennan 2026-11-23 06:59 ("below Fallarbor ... trees are spiked"): Route 114's staggered wood of Fallarbor's
     * own trees is marked cliff/shelf in its regions although it is level ground (the relief), so its trees leant
     * steep while Fallarbor's beside them at the seam stood normally - the two crowns crossed, cut straight down the
     * seam. An own tree with trees behind it leans steep only for ground that really climbs (the relief, below).
     * WJPC_OWN_TREE_ROLES=1: as before. */
    static int sRoles = -1;
    if (sRoles < 0)
        sRoles = getenv("WJPC_OWN_TREE_ROLES") != NULL;
    if (!sRoles && part >= 0 && VoxelWorld_GetMetatileId(x, y) >= SECONDARY_ID
     && OwnLargePart(inst->secondaryTileset, VoxelWorld_GetMetatileId(x, y), NULL) >= 0
     && VoxelTree_PartAt(x, y - 1) >= 0)
        behind = over = VOXEL_ROLE_FLOOR;
    if (behind == VOXEL_ROLE_CLIFF || behind == VOXEL_ROLE_SHELF)
        return true;
    if (large && (over == VOXEL_ROLE_CLIFF || over == VOXEL_ROLE_SHELF))
        return true;
    if (y - 1 >= inst->originY && VoxelRelief_CellLift(inst, x, y - 1) > lift + 0.25f)
        return true;
    /* Project QA - Change 9 (Brennan, Route 113 south: "cut off top of trees"): on a map's north row the cell behind is
     * the next map's - Route 112's wood under Route 113's cliff - and its height was never read, so the crowns leant
     * back into the cliff and lost their tops. Another map's cell behind counts too, by world height.
     * WJPC_TREE_ROCK_OWN_MAP=1: this map's cells only, as before. */
    if (y - 1 < inst->originY && getenv("WJPC_TREE_ROCK_OWN_MAP") == NULL)
    {
        const VoxelMapInstance *n = VoxelWorld_GetInstanceAt(x, y - 1);
        if (n != NULL && n != inst
         && VoxelRelief_Base(n) + VoxelRelief_CellLift(n, x, y - 1) > VoxelRelief_Base(inst) + lift + 0.25f)
            return true;
    }
    /* a 2x2 crown leans back over two rows: the terrace over a cliff's
     * face north of its crown row (Mossdeep's woods under the cliffs) */
    return large && y - 2 >= inst->originY && VoxelRelief_CellLift(inst, x, y - 2) > lift + 0.25f;
}

/*
 * POL-7 (Brennan 2026-11-16: flowers, flowerbeds and short grass in 3D, "same as tall grass"): the General
 * tileset's flowers (0x004) and plain grass (0x001) get a card standing on the ground, leant back as the long
 * grass's tuft is (EmitSmallCell): the flowers' own drawing less the grass (trees texture 0,112, 16x16), a
 * low tuft of blades for the grass (16,112, 16x8) and Petalburg's planter boxes (0x007, 32,112, 16x8, two a tile:
 * "the planter boxes ... were 2D") - tools/voxel3ds/add_tree_cards.py made them. The ground
 * stays the ground pass's. Not on a cell a building model stands on or on sloping relief.
 */
enum { CARD_FLOWER, CARD_TUFT, CARD_PLANTER, CARD_FLOWER_MAUVILLE };

static void EmitGroundCard(VoxelBuilder *builder, int x, int y, int kind, float at)
{
    static const float kLen[] = { 0.75f, 0.30f, 0.45f, 0.75f };  /* the card's length, tiles */
    static const uint8_t kTx[] = { 0, 16, 32, 48 }, kTh[] = { 16, 8, 8, 16 };
    const float len = kLen[kind];
    const float rise = 0.766044f * len, run = 0.642788f * len; /* 50 degrees, as the tuft */
    const float baseHeight = -0.02f;
    float wx = (float)x, baseZ = (float)y + at;
    int tx = kTx[kind], ty = 112, th = kTh[kind];

    /* POL-39 (Brennan 2026-11-16: "black lines and rough textures" on the
     * white flowers/grass): the uv 1/32 texel in from the card's edges - on
     * the edge itself a screen pixel could read the next card's column (dark
     * outlines), a dark tick at both ends of every card */
    const float in = 1.0f / 32.0f;

    builder->rounded = true;
    VoxelBuilder_Quad(builder,
        &(VoxelVertex){wx,        baseHeight + rise, baseZ - run, TEX_U(tx + in),      TEX_V(ty + 0.25f), 1.0f},
        &(VoxelVertex){wx + 1.0f, baseHeight + rise, baseZ - run, TEX_U(tx + 16 - in), TEX_V(ty + 0.25f), 1.0f},
        &(VoxelVertex){wx + 1.0f, baseHeight,        baseZ,       TEX_U(tx + 16 - in), TEX_V(ty + th - in), 1.0f},
        &(VoxelVertex){wx,        baseHeight,        baseZ,       TEX_U(tx + in),      TEX_V(ty + th - in), 1.0f});
    builder->rounded = false;
}

/* (audit item 31) the dive areas' seaweed: its own drawing less the trench floor (16x16 at (96,48) for 0x201, (112,48)
 * for 0x281: tools/voxel3ds/add_seaweed_cards.py), stood on the floor and leant back at the tall grass's 50 degrees,
 * one tile long (a walker in it is covered to the waist from the front, as in long grass), its foot 0.85 into the
 * cell so the next row's card stands in front of this one's top. */
static void EmitSeaweedCard(VoxelBuilder *builder, int x, int y, unsigned tx)
{
    const float len = 1.0f, rise = 0.766044f * len, run = 0.642788f * len;
    const float baseHeight = -0.02f, in = 1.0f / 32.0f;
    const unsigned ty = 48;
    float wx = (float)x, baseZ = (float)y + 0.85f;

    builder->rounded = true;
    VoxelBuilder_Quad(builder,
        &(VoxelVertex){wx,        baseHeight + rise, baseZ - run, TEX_U(tx + in),      TEX_V(ty + 0.25f), 1.0f},
        &(VoxelVertex){wx + 1.0f, baseHeight + rise, baseZ - run, TEX_U(tx + 16 - in), TEX_V(ty + 0.25f), 1.0f},
        &(VoxelVertex){wx + 1.0f, baseHeight,        baseZ,       TEX_U(tx + 16 - in), TEX_V(ty + 16 - in), 1.0f},
        &(VoxelVertex){wx,        baseHeight,        baseZ,       TEX_U(tx + in),      TEX_V(ty + 16 - in), 1.0f});
    builder->rounded = false;
}

/* Project QA Change 11 (Brennan 2026-12-14, Change 9 part 6, the dive areas: "show me what algae scattered around and
 * looks more like a natural occurring sea floor looks like"): clumps of the seaweed's drawing (its two cards, the
 * lighter and the darker) scattered over the sea floor - about one cell in eight, one to three fronds a clump, each
 * a third to two thirds of a cell wide and half to one and a quarter cells tall, leant back as the seaweed is, placed
 * by the cell's own hash so every visit lays them alike (Change 14: the map's own square, hx/hy - by the world's they lay
 * elsewhere when you came from the dive area beside it). WJPC_ALGAE_OFF=1: none (as before). */
static float AlgaeHash(int x, int y, int k)
{
    unsigned h = (unsigned)x * 73856093u ^ (unsigned)y * 19349663u ^ (unsigned)k * 83492791u;
    h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
    return (float)(h & 0xFFFFu) / 65535.0f;
}

static void EmitAlgae(VoxelBuilder *builder, int x, int y, int hx, int hy)
{
    const int n = 1 + (int)(AlgaeHash(hx, hy, 1) * 2.99f);
    const float in = 1.0f / 32.0f;
    const unsigned ty = 48;

    builder->rounded = true;
    for (int k = 0; k < n; k++)
    {
        const unsigned tx = AlgaeHash(hx, hy, 10 + k) < 0.5f ? 96u : 112u;
        const float w = 0.35f + 0.3f * AlgaeHash(hx, hy, 20 + k), len = 0.5f + 0.75f * AlgaeHash(hx, hy, 30 + k);
        const float cx = (float)x + 0.15f + 0.7f * AlgaeHash(hx, hy, 40 + k), cz = (float)y + 0.3f + 0.6f * AlgaeHash(hx, hy, 50 + k);
        const float rise = 0.766044f * len, run = 0.642788f * len, base = -0.02f;
        VoxelBuilder_Quad(builder,
            &(VoxelVertex){cx - w / 2, base + rise, cz - run, TEX_U(tx + in),      TEX_V(ty + 0.25f), 1.0f},
            &(VoxelVertex){cx + w / 2, base + rise, cz - run, TEX_U(tx + 16 - in), TEX_V(ty + 0.25f), 1.0f},
            &(VoxelVertex){cx + w / 2, base,        cz,       TEX_U(tx + 16 - in), TEX_V(ty + 16 - in), 1.0f},
            &(VoxelVertex){cx - w / 2, base,        cz,       TEX_U(tx + in),      TEX_V(ty + 16 - in), 1.0f});
    }
    builder->rounded = false;
}

/*
 * Brennan 2026-11-22 13:37 (list B1, Rusturf Tunnel: the floor rocks "still flat 2D ground textures - convert them into
 * proper 3D rock models"): a rock drawn on the ground stands as a mound of its own drawing (its card in the trees
 * texture, tools/voxel3ds/add_rock_cards.py; EmitRockMound), as the Rock Smash rocks are mounds of theirs. The ground under it is the cell's plain
 * ground (VoxelTree_GroundMetatile).
 */
static uint8_t sCardAlpha[VOXEL_TREE_TEXTURE_DIM * VOXEL_TREE_TEXTURE_DIM / 8];

static unsigned TreeTexel(unsigned x, unsigned y)
{
    unsigned m = (x & 1) | ((y & 1) << 1) | ((x & 2) << 1) | ((y & 2) << 2) | ((x & 4) << 2) | ((y & 4) << 3);
    return ((y / 8) * (VOXEL_TREE_TEXTURE_DIM / 8) + x / 8) * 64 + m;
}

void VoxelTree_KeepAlpha(const uint16_t *tiled)
{
    for (unsigned y = 0; y < VOXEL_TREE_TEXTURE_DIM; y++)
        for (unsigned x = 0; x < VOXEL_TREE_TEXTURE_DIM; x++)
        {
            unsigned i = y * VOXEL_TREE_TEXTURE_DIM + x;
            if (tiled[TreeTexel(x, y)] & 1)
                sCardAlpha[i / 8] |= (uint8_t)(1u << (i % 8));
            else
                sCardAlpha[i / 8] &= (uint8_t)~(1u << (i % 8));
        }
}

static bool CardPixel(unsigned x, unsigned y)
{
    unsigned i = y * VOXEL_TREE_TEXTURE_DIM + x;
    return (sCardAlpha[i / 8] >> (i % 8)) & 1;
}

bool VoxelTree_CardOpaque(float u, float v)
{
    int x = (int)floorf(u * VOXEL_TREE_TEXTURE_DIM), y = (int)floorf((1.0f - v) * VOXEL_TREE_TEXTURE_DIM);

    if (x < 0 || y < 0 || x >= (int)VOXEL_TREE_TEXTURE_DIM || y >= (int)VOXEL_TREE_TEXTURE_DIM)
        return false;
    return CardPixel((unsigned)x, (unsigned)y);
}

static VOXEL_TLS float sMoundCapPx;   /* (> 0: this mound's own height, px - kPropMounds) */
/* (a mound lit as the cave floor round it, not by its facing - the shader's flat light, shade + 4: Shoal Cave's ice
 * rocks came out a dark blue against the white ice, a cave having no sun. Set by the caller for the one mound.) */
static VOXEL_TLS bool sMoundFloorLit;
/* (a drawing of several stones: each a dome of its own over its middle, `cap` px high - one dome over the whole outline made a
 * lump of Sky Pillar's rock and the two stones at its foot. Set by the caller for the one mound.) */
typedef struct { float x, y, rx, ry, cap; } MoundStone;
static VOXEL_TLS const MoundStone *sMoundStones;
static VOXEL_TLS unsigned sMoundStoneCount;

/* Fortree's big round bush as one card, 3 cells wide and 2 long (its 48x32 drawing at 208,208 of the trees texture),
 * standing on the south edge of its lower row and leant back 50 degrees over its upper row, as a tree's crown. */
static void EmitBushMound(VoxelBuilder *builder, int x, int y, unsigned tx, unsigned ty, int w);

static void EmitFortreeBush(VoxelBuilder *builder, float x, int y, unsigned tx, unsigned ty, int w)
{
    /* Project QA Change 14 (Brennan, on Change 13's raised mounds of the big round and long bushes: "revert back",
     * "revert back the long bushes, i dont like them"): the bush is the leant card of its drawing again, w px wide (the
     * 3x2 bush's card at 208,208, the 4-wide one's at 128,96). WJPC_BUSH_MOUND=1: Change 13's mounds (EmitBushMound). */
    if (getenv("WJPC_BUSH_MOUND") != NULL)
    {
        EmitBushMound(builder, (int)x, y, tx, ty, w);
        return;
    }
    /* (the 4-wide one as the 3DS generator's model had it: from its lower row's south edge, 1.087 tiles up) */
    const bool wideOne = w > 48;
    const float rise = wideOne ? 1.087f : 0.766044f * 2.0f, run = wideOne ? 0.913f : 0.642788f * 2.0f;
    const float baseZ = (float)y + (wideOne ? 1.0f : 0.85f), baseH = wideOne ? 0.0f : -0.05f;
    const float wx = x, wide = (float)w / 16.0f;

    builder->rounded = true;
    VoxelBuilder_Quad(builder,
        &(VoxelVertex){wx,        baseH + rise, baseZ - run, TEX_U(tx),               TEX_V(ty + 0.25f), 1.0f},
        &(VoxelVertex){wx + wide, baseH + rise, baseZ - run, TEX_U(tx + (unsigned)w), TEX_V(ty + 0.25f), 1.0f},
        &(VoxelVertex){wx + wide, baseH,        baseZ,       TEX_U(tx + (unsigned)w), TEX_V(ty + 32), 1.0f},
        &(VoxelVertex){wx,        baseH,        baseZ,       TEX_U(tx),               TEX_V(ty + 32), 1.0f});
    builder->rounded = false;
}

static void EmitRockMound(VoxelBuilder *builder, int x, int y, unsigned tx, unsigned ty)
{
    /* a height field over the drawn pixels, the outline on the ground and neighbouring columns sharing their corners
     * (no seams). Brennan 2026-11-22 14:55 ("these rocks still look 2D"): with every point as far south as it is high
     * the texels landed where drawn and the rock looked flat; options B/C/D (docs/polish_reports/
     * RUSTURF_ROCK_OPTIONS.png), his pick "D: rounded, lower": a dome rising steeply at the outline to 6 px, 3 px in
     * (WJPC_ROCK_ROUND, WJPC_ROCK_CAP), each point only 0.4 of its height south (WJPC_ROCK_SOUTH; 1 = the first,
     * flat-looking version, with WJPC_ROCK_ROUND=0 WJPC_ROCK_CAP=5) - so the rock stands up toward the camera */
    const float p = 1.0f / 16.0f;
    float h[17][17];
    bool rock[16][16];

    for (int r = 0; r < 16; r++)
        for (int c = 0; c < 16; c++)
            rock[r][c] = CardPixel(tx + (unsigned)c, ty + (unsigned)r);
    for (int j = 0; j <= 16; j++)
        for (int i = 0; i <= 16; i++)
        {
            float best = 99.0f;
            for (int r = -1; r <= 16; r++)
                for (int c = -1; c <= 16; c++)
                {
                    if (r >= 0 && r < 16 && c >= 0 && c < 16 && rock[r][c])
                        continue;
                    float dx = (c + 0.5f) - (float)i, dy = (r + 0.5f) - (float)j, d = sqrtf(dx * dx + dy * dy) - 0.7071f;
                    if (d < best)
                        best = d;
                }
            {
                static float sK = -1.0f, sCap, sSouth;
                if (sK < 0.0f)
                {
                    sK = getenv("WJPC_ROCK_K") ? (float)atof(getenv("WJPC_ROCK_K")) : 0.7f;
                    sCap = getenv("WJPC_ROCK_CAP") ? (float)atof(getenv("WJPC_ROCK_CAP")) : 6.0f;
                    sSouth = getenv("WJPC_ROCK_SOUTH") ? (float)atof(getenv("WJPC_ROCK_SOUTH")) : 1.0f;
                }
                static float sRound = -2.0f;
                if (sRound < -1.0f)
                    sRound = getenv("WJPC_ROCK_ROUND") ? (float)atof(getenv("WJPC_ROCK_ROUND")) : 3.0f;
                if (sRound > 0.0f)
                {
                    /* a rounded dome: up steeply at the outline, flattening to sCap sRound px inside */
                    float t = best < 0.0f ? 0.0f : best / sRound;
                    best = (sMoundCapPx > 0.0f ? sMoundCapPx : sCap) * sinf((t > 1.0f ? 1.0f : t) * 1.5707963f);
                    if (sMoundStones != NULL)
                    {
                        float top = 0.0f;
                        for (unsigned k = 0; k < sMoundStoneCount; k++)
                        {
                            const MoundStone *q = &sMoundStones[k];
                            const float dx = ((float)i - q->x) / q->rx, dy = ((float)j - q->y) / q->ry, e = 1.0f - dx * dx - dy * dy;
                            if (e > 0.0f)
                                top = fmaxf(top, q->cap * sqrtf(e));
                        }
                        best = t <= 0.0f ? 0.0f : fminf(best * 1.6f + 0.6f, top);
                    }
                    h[j][i] = best * p;
                }
                else
                {
                best = best < 0.0f ? 0.0f : best * sK;
                h[j][i] = (best > sCap ? sCap : best) * p;
                }
                (void)sSouth;
            }
        }
    for (int r = 0; r < 16; r++)
        for (int c = 0; c < 16; c++)
        {
            if (!rock[r][c])
                continue;
            float x0 = (float)x + c * p, x1 = x0 + p, z0 = (float)y + r * p, z1 = z0 + p;
            float u0 = TEX_U(tx + (unsigned)c + 0.02f), u1 = TEX_U(tx + (unsigned)c + 0.98f);
            float v0 = TEX_V(ty + (unsigned)r + 0.02f), v1 = TEX_V(ty + (unsigned)r + 0.98f);
            /* lit by the facing: towards the sun (up and south) brighter */
            float nz = ((h[r][c] + h[r][c + 1]) - (h[r + 1][c] + h[r + 1][c + 1])) * 0.5f / p;
            float nx = ((h[r][c] + h[r + 1][c]) - (h[r][c + 1] + h[r + 1][c + 1])) * 0.5f / p;
            float s = 0.96f - 0.22f * nz + 0.06f * nx;
            s = s < 0.6f ? 0.6f : s > 1.0f ? 1.0f : s;
            if (sMoundFloorLit)
                s += 4.0f;

            static float sSouth = -1.0f;
            if (sSouth < 0.0f)
                sSouth = getenv("WJPC_ROCK_SOUTH") ? (float)atof(getenv("WJPC_ROCK_SOUTH")) : 0.4f;
            VoxelBuilder_Quad(builder,
                &(VoxelVertex){x0, h[r][c], z0 + sSouth * h[r][c], u0, v0, s},
                &(VoxelVertex){x1, h[r][c + 1], z0 + sSouth * h[r][c + 1], u1, v0, s},
                &(VoxelVertex){x1, h[r + 1][c + 1], z1 + sSouth * h[r + 1][c + 1], u1, v1, s},
                &(VoxelVertex){x0, h[r + 1][c], z1 + sSouth * h[r + 1][c], u0, v1, s});
        }
}

/* Fortree's big round bush (its 48x32 drawing at 208,208) as a mound of its drawing, as the rocks are (EmitRockMound):
 * a height field over its drawn pixels rising from the outline in a rounded dome to WJPC_BUSH_CAP px (24) by
 * WJPC_BUSH_ROUND px (12) in, each point WJPC_BUSH_SOUTH (0.6) of its height south so it stands up toward the camera;
 * its texels land where drawn. Over its two rows (y - 1, y), W / 16 cells wide (the 3x2 bush's card at 208,208, 48
 * wide; the 4-wide bush's at 128,96, 64 wide - add_fortree_wide_bush_card.py). */
static void EmitBushMound(VoxelBuilder *builder, int x, int y, unsigned TX, unsigned TY, int W)
{
    enum { H = 32, WMAX = 64 };
    static float sCap = -1.0f, sRound, sSouth;
    float h[H + 1][WMAX + 1];
    bool leaf[H][WMAX];
    const float p = 1.0f / 16.0f;

    if (sCap < 0.0f)
    {
        sCap = getenv("WJPC_BUSH_CAP") ? (float)atof(getenv("WJPC_BUSH_CAP")) : 24.0f;
        sRound = getenv("WJPC_BUSH_ROUND") ? (float)atof(getenv("WJPC_BUSH_ROUND")) : 12.0f;
        sSouth = getenv("WJPC_BUSH_SOUTH") ? (float)atof(getenv("WJPC_BUSH_SOUTH")) : 0.6f;
    }
    for (int r = 0; r < H; r++)
        for (int c = 0; c < W; c++)
            leaf[r][c] = CardPixel(TX + (unsigned)c, TY + (unsigned)r);
    for (int j = 0; j <= H; j++)
        for (int i = 0; i <= W; i++)
        {
            float best = 99.0f;
            for (int r = -1; r <= H; r++)
                for (int c = -1; c <= W; c++)
                {
                    if (r >= 0 && r < H && c >= 0 && c < W && leaf[r][c])
                        continue;
                    float dx = (c + 0.5f) - (float)i, dy = (r + 0.5f) - (float)j, e = sqrtf(dx * dx + dy * dy) - 0.7071f;
                    if (e < best)
                        best = e;
                }
            float t = best < 0.0f ? 0.0f : best / sRound;
            h[j][i] = sCap * sinf((t > 1.0f ? 1.0f : t) * 1.5707963f) * p;
        }
    const float ox = (float)x, oz = (float)y - 1.0f;
    for (int r = 0; r < H; r++)
        for (int c = 0; c < W; c++)
        {
            if (!leaf[r][c])
                continue;
            float x0 = ox + c * p, x1 = x0 + p, z0 = oz + r * p, z1 = z0 + p;
            float u0 = TEX_U(TX + (unsigned)c + 0.02f), u1 = TEX_U(TX + (unsigned)c + 0.98f);
            float v0 = TEX_V(TY + (unsigned)r + 0.02f), v1 = TEX_V(TY + (unsigned)r + 0.98f);
            float nz = ((h[r][c] + h[r][c + 1]) - (h[r + 1][c] + h[r + 1][c + 1])) * 0.5f / p;
            float nx = ((h[r][c] + h[r + 1][c]) - (h[r][c + 1] + h[r + 1][c + 1])) * 0.5f / p;
            float s = 0.96f - 0.22f * nz + 0.06f * nx;
            s = s < 0.6f ? 0.6f : s > 1.0f ? 1.0f : s;
            VoxelBuilder_Quad(builder,
                &(VoxelVertex){x0, h[r][c], z0 + sSouth * h[r][c], u0, v0, s},
                &(VoxelVertex){x1, h[r][c + 1], z0 + sSouth * h[r][c + 1], u1, v0, s},
                &(VoxelVertex){x1, h[r + 1][c + 1], z1 + sSouth * h[r + 1][c + 1], u1, v1, s},
                &(VoxelVertex){x0, h[r + 1][c], z1 + sSouth * h[r + 1][c], u0, v1, s});
        }
}

/* A small round bush as a ball of its own drawing (Project QA Change 14, Brennan on Slateport's and Ever Grande's:
 * "These bushes still have the 2D model below them on the floor they need to be gone", "The bushes still have the 2D
 * model on the floor"): raised as a mound its drawing's lower rows lay on the ground before it as a second, flat bush,
 * its middle a dark hollow (and the 3DS generator's own model of it, 27 / 4710-4712, stood in the same cell - dropped
 * from buildings.bin). Now a ball 14 px across standing on the ground, the drawing laid on it as the GBA looks at
 * it - from the south, 45 degrees up (`up`: the drawing's own upward) - so its light top is on top and its dark foot at
 * the foot, from every side; the far side carries the near one's texels. WJPC_BUSH_BALL_OFF=1: the mound, as before. */
static void EmitBushBall(VoxelBuilder *builder, int x, int y, unsigned tx, unsigned ty)
{
    enum { SEG = 16, RINGS = 10 };
    const float r = 7.0f / 16.0f, sink = 0.6f / 16.0f, upY = 0.7071f, upZ = -0.7071f;
    const float cx = (float)x + 0.5f, cy = r - sink, cz = (float)y + 0.5f;
    VoxelVertex ring[2][SEG + 1];

    for (int k = 0; k < RINGS; k++)
    {
        for (int e = 0; e < 2; e++)
        {
            const float a = (float)(k + e) / RINGS * 3.14159265f, ny = cosf(a), nr = sinf(a);

            for (int i = 0; i <= SEG; i++)
            {
                const float t = (float)i / SEG * 6.2831853f, nx = nr * sinf(t), nz = nr * cosf(t);
                /* (6.2 of the drawing's 7 px: its outline's corners are clear) */
                const float u = 8.0f + 6.2f * nx, v = 8.0f - 6.2f * (ny * upY + nz * upZ);

                ring[e][i] = (VoxelVertex){ cx + r * nx, cy + r * ny, cz + r * nz, TEX_U(tx + u), TEX_V(ty + v), 1.0f };
            }
        }
        for (int i = 0; i < SEG; i++)
            VoxelBuilder_Quad(builder, &ring[0][i], &ring[0][i + 1], &ring[1][i + 1], &ring[1][i]);
    }
}

/* The secret base tree as a solid (SolidBaseTree): turned round an upright axis through the middle of its two
 * columns, a ring for every other row of its 32x32 drawing as wide as the drawing's leaves (and trunk) are on that
 * row, the row's height from the drawing's foot. The drawing is laid on it from the front, as the GBA shows it; the
 * sides take the same columns. WJPC_SOLID_TREE_H (tiles tall, 1.75), WJPC_SOLID_TREE_DEPTH (its depth for its
 * width, 0.8), WJPC_SOLID_TREE_Z (the axis, cells into its trunk row, 0.5). */
static void EmitSolidTree(VoxelBuilder *builder, const LargeArt *art, int x, int y)
{
    enum { SEG = 16, MAXR = 40 };
    const unsigned tx = art->crownX, ty = art->crownY;
    const int rows = art->rowPx * 2;
    static float sH = -1.0f, sDepth, sZ, sLean;
    float left[MAXR], right[MAXR];
    int vrow[MAXR], n = 0;

    if (sH < 0.0f)
    {
        sH = getenv("WJPC_SOLID_TREE_H") ? (float)atof(getenv("WJPC_SOLID_TREE_H")) : 2.2f;
        sDepth = getenv("WJPC_SOLID_TREE_DEPTH") ? (float)atof(getenv("WJPC_SOLID_TREE_DEPTH")) : 0.7f;
        sZ = getenv("WJPC_SOLID_TREE_Z") ? (float)atof(getenv("WJPC_SOLID_TREE_Z")) : 0.6f;
        /* (leant back as the cards are - the camera looks down steeply, an upright tree came out squat) */
        sLean = getenv("WJPC_SOLID_TREE_LEAN") ? (float)atof(getenv("WJPC_SOLID_TREE_LEAN")) : 0.5f;
    }
    for (int v = 0; v <= rows && n < MAXR; v += 2)
    {
        int row = v < rows ? v : rows - 1, l = -1, r = -1;
        for (int c = 0; c < 32; c++)
            if (CardPixel(tx + (unsigned)c, ty + (unsigned)row))
            {
                if (l < 0)
                    l = c;
                r = c;
            }
        if (l < 0)
            continue;
        left[n] = (float)l;
        right[n] = (float)r + 1.0f;
        vrow[n] = row;
        n++;
    }
    const float cx = (float)x + 1.0f, cz = (float)y + sZ;
    /* Project QA (Brennan 2026-12-03, review part 2: "the trunk of the secret base tree doesnt look like its there at
     * all, use the original secret base tree for reference"): the drawing's trunk rows (under its last row of leaves at
     * least half the drawing wide) stand WJPC_SOLID_TREE_TRUNK (0.6) tiles tall and the leaves on top of them, their
     * own height as before: in proportion the trunk was a third of that, and from the camera's height the leaves' lowest
     * ring hid it, the drawing showing it under them. WJPC_SOLID_TREE_TRUNK=0: in proportion, as before. */
    static float sTrunk = -1.0f;
    if (sTrunk < 0.0f)
        sTrunk = getenv("WJPC_SOLID_TREE_TRUNK") ? (float)atof(getenv("WJPC_SOLID_TREE_TRUNK")) : 0.6f;
    int leafBottom = -1;
    for (int k = 0; k < n; k++)
        if (right[k] - left[k] >= 16.0f)
            leafBottom = vrow[k];
    const float hb = leafBottom >= 0 ? (float)(rows - leafBottom - 1) : 0.0f;
    /* (the trunk rows as a straight trunk: the drawing narrows them to a point at the foot - the GBA's perspective -
     * and turned round they stood as a cone on its tip. Each the widest trunk row's middle, at most 8 pixels, and its
     * pixels; WJPC_SOLID_TREE_TRUNK=0 as before) */
    int trow[MAXR];
    for (int k = 0; k < n; k++)
        trow[k] = vrow[k];
    if (sTrunk > 0.0f && leafBottom >= 0)
    {
        int wk = -1;
        for (int k = 0; k < n; k++)
            if (vrow[k] > leafBottom && (wk < 0 || right[k] - left[k] > right[wk] - left[wk]))
                wk = k;
        if (wk >= 0)
        {
            /* (Brennan 2026-12-03, review part 3: "unless you have another tree trunk idea for it that has a wider lower
             * base to look more natural", "pine tree needs to look more natural like box 2 tree trunk" - the big tree's
             * trunk, its roots spreading at the foot: 6 px wide, its foot ring the widest trunk row's whole width (10)) */
            const float full = (right[wk] - left[wk]) * 0.5f;
            const float m = (left[wk] + right[wk]) * 0.5f, hw = full > 3.0f ? 3.0f : full, root = full > 5.0f ? 5.0f : full;
            const int wr = vrow[wk];
            for (int k = 0; k < n; k++)
                if (vrow[k] > leafBottom)
                {
                    const float w = k == n - 1 ? root : hw;
                    left[k] = m - w;
                    right[k] = m + w;
                    trow[k] = wr;
                }
        }
    }
#define SOLID_PY(hr) ((sTrunk > 0.0f && hb > 0.0f) \
        ? ((hr) <= hb ? (hr) / hb * sTrunk : sTrunk + ((hr) - hb) / (float)rows * sH) \
        : (hr) / (float)rows * sH)
    for (int k = 0; k + 1 < n; k++)
    {
        VoxelVertex ring[2][SEG + 1];
        for (int e = 0; e < 2; e++)
        {
            const int kk = k + e;
            const float mid = (left[kk] + right[kk]) * 0.5f, rad = (right[kk] - left[kk]) * 0.5f;
            const float py = SOLID_PY((float)(rows - vrow[kk] - (kk == n - 1 ? 1 : 0))) - 0.05f;
            for (int i = 0; i <= SEG; i++)
            {
                const float t = (float)i / SEG * 6.2831853f;
                const float sx = sinf(t), cz2 = cosf(t);
                float pu = mid + rad * sx;
                pu = pu < left[kk] + 0.05f ? left[kk] + 0.05f : pu > right[kk] - 0.05f ? right[kk] - 0.05f : pu;
                ring[e][i] = (VoxelVertex){ cx + (mid - 16.0f + rad * sx) / 16.0f, py,
                                            cz + rad * cz2 * sDepth / 16.0f - py * sLean,
                                            TEX_U(tx + pu), TEX_V(ty + trow[kk] + 0.5f), 1.0f };
            }
        }
        for (int i = 0; i < SEG; i++)
            VoxelBuilder_Quad(builder, &ring[0][i], &ring[0][i + 1], &ring[1][i + 1], &ring[1][i]);
    }
    if (n > 0)
    {
        /* its top: a fan to the middle of the top ring */
        const float mid = (left[0] + right[0]) * 0.5f, rad = (right[0] - left[0]) * 0.5f;
        const float py = SOLID_PY((float)(rows - vrow[0])) - 0.05f;
        VoxelVertex c = { cx + (mid - 16.0f) / 16.0f, py + 0.02f, cz - py * sLean, TEX_U(tx + mid), TEX_V(ty + vrow[0] + 0.5f), 1.0f };
        for (int i = 0; i < SEG; i++)
        {
            const float t0 = (float)i / SEG * 6.2831853f, t1 = (float)(i + 1) / SEG * 6.2831853f;
            VoxelVertex a = { cx + (mid - 16.0f + rad * sinf(t0)) / 16.0f, py, cz + rad * cosf(t0) * sDepth / 16.0f - py * sLean,
                              TEX_U(tx + mid + rad * 0.9f * sinf(t0)), TEX_V(ty + vrow[0] + 0.5f), 1.0f };
            VoxelVertex b = { cx + (mid - 16.0f + rad * sinf(t1)) / 16.0f, py, cz + rad * cosf(t1) * sDepth / 16.0f - py * sLean,
                              TEX_U(tx + mid + rad * 0.9f * sinf(t1)), TEX_V(ty + vrow[0] + 0.5f), 1.0f };
            VoxelBuilder_Tri(builder, &c, &a, &b);
        }
    }
#undef SOLID_PY
}

static bool FlatRelief(const VoxelMapInstance *inst, int x, int y)
{
    const int16_t *g = VoxelRelief_Cell(inst, x, y);

    if (g == NULL)
        return true;
    for (int k = 1; k < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; ++k)
        if (g[k] != g[0])
            return false;
    return true;
}

void VoxelTree_EmitInstance(VoxelBuilder *builder, const VoxelMapInstance *inst,
                            int x0, int y0, int x1, int y1)
{
    if (getenv("WJPC_TREE_DUMP") != NULL) /* (Project QA beltline.py: which cells are a map's) */
        fprintf(stderr, "MAPRECT %d %d %d %d\n", inst->originX, inst->originY, inst->width, inst->height);
    if (!VoxelWorld_UsesTreeSprites(inst))
        return;
    if (x0 < inst->originX) x0 = inst->originX;
    if (y0 < inst->originY) y0 = inst->originY;
    if (x1 > inst->originX + inst->width) x1 = inst->originX + inst->width;
    if (y1 > inst->originY + inst->height) y1 = inst->originY + inst->height;
    for (int y = y0; y < y1; ++y)
        for (int x = x0; x < x1; ++x)
        {
            int metatileId = MossOverlapTrunk(inst, x, y, VoxelWorld_GetMetatileId(x, y));
            int part = VoxelTree_Part(inst->secondaryTileset, metatileId);
            /* Brennan 2026-11-20 17:50 (Lilycove's north edge over the sea: "two cut-off, half-rendered green tree
             * canopies floating over the blue water ... Completely remove those"): a large tree's lower row on a
             * map's north edge whose crown row is past the edge, where no tree's upper row stands (the sea), is
             * half a tree: not drawn (its ground is). WJPC_KEEP_HALF_TREES=1: as before. */
            if ((part == 2 || part == 3) && y == inst->originY && getenv("WJPC_KEEP_HALF_TREES") == NULL
             && !(metatileId >= SECONDARY_ID && OwnLargePart(inst->secondaryTileset, metatileId, NULL) >= 0)
             && VoxelTree_PartAt(x, y - 1) != (part ^ 2))
                continue;
            if (part >= 0)
            {
                float lift = VoxelRelief_CellLift(inst, x, y);
                bool rock = AgainstRock(inst, x, y, lift);

                /* a 2x2 tree is one: both its columns stand alike, as
                 * either one's back is rock */
                if (part == 2 || part == 3)
                {
                    int other = part == 2 ? x + 1 : x - 1;

                    if (other >= inst->originX && other < inst->originX + inst->width)
                        rock = rock || AgainstRock(inst, other, y, lift);
                    /* Project QA - Change 14 (Brennan, Fallarbor: "line upright needs gone"): a tree across two maps'
                     * edge too - Fallarbor's half leant back, Route 113's stood steep, and between the two the ground
                     * showed as an upright strip through the crown. WJPC_SEAM_TREES_OWN=1: each by its own map. */
                    else if (getenv("WJPC_SEAM_TREES_OWN") == NULL && VoxelTree_PartAt(other, y) == (part ^ 1))
                    {
                        const VoxelMapInstance *next = VoxelWorld_GetInstanceAt(other, y);
                        rock = rock || (next != NULL && AgainstRock(next, other, y, VoxelRelief_CellLift(next, other, y)));
                    }
                }
                /* (a Lavaridge tree's two rows draw their own halves of the crown, EmitCell: both rows stand as its
                 * trunk row does - steep in one row only, its crown came apart in two) */
                if (part >= 0 && part <= 3 && LavaridgeLargePart(inst->secondaryTileset, metatileId, NULL) >= 0)
                {
                    int ty = part < 2 ? y + 1 : y, tx = (part & 1) ? x - 1 : x;
                    bool found = false, steep = false;

                    for (int c = 0; c < 2; ++c)
                        if (tx + c >= inst->originX && tx + c < inst->originX + inst->width
                         && ty < inst->originY + inst->height
                         && VoxelTree_Part(inst->secondaryTileset, VoxelWorld_GetMetatileId(tx + c, ty)) == 2 + c)
                        {
                            found = true;
                            steep = steep || AgainstRock(inst, tx + c, ty, VoxelRelief_CellLift(inst, tx + c, ty));
                        }
                    if (found)
                        rock = steep;
                    /* (against its cliff: the tree's upper row is the cliff the crown is drawn over) */
                    sCrownCliff = found && ty - 1 >= inst->originY
                               && LavaridgeCliffCrown(inst->secondaryTileset, VoxelWorld_GetMetatileId(tx, ty - 1))
                               && LavaridgeCliffCrown(inst->secondaryTileset, VoxelWorld_GetMetatileId(tx + 1, ty - 1));
                    /* (the upper row's half of the crown at the trunk row's level, EmitCell) */
                    if (part < 2 && getenv("WJPC_LAVARIDGE_CROWN_OWN_LEVEL") == NULL && ty < inst->originY + inst->height
                     && VoxelTree_Part(inst->secondaryTileset, VoxelWorld_GetMetatileId(x, ty)) == part + 2)
                    {
                        sCrownAtSet = true;
                        sCrownLift = VoxelRelief_CellLift(inst, x, ty);
                        sCrownShift = VoxelRelief_CellShift(inst, x, ty);
                    }
                }
                builder->lift = lift;
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                if (getenv("WJPC_TREE_DUMP") != NULL)
                    fprintf(stderr, "MAPTREE %d %d part %d lift %.3f shift %.3f base %.3f rock %d\n", x, y, part,
                            builder->lift, builder->shift, builder->base, (int)rock);
                EmitCell(builder, inst, inst->secondaryTileset, x, y, part, metatileId, rock);
                sCrownAtSet = false;
                sCrownCliff = false;
                /* At the tree's own lift, so both rows meet. */
                EmitMissingRow(builder, inst, inst->secondaryTileset, x, y, part, metatileId, rock);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* (0x001, the grass's white flowers, stood as tufts too until 2026-11-16: Brennan, "revert back
             * all the white flowers to the 2D form") */
            /* Brennan 2026-11-21 17:25 (image 8, Verdanturf: "All the red/yellow flower patches ... are still flat 2D
             * ground tiles - convert them to 3D flower models (matching the 3D flowers used elsewhere)"): the Mauville
             * tileset's flowers (0x211-0x216: Verdanturf, Mauville, Route 117) as the General's (0x004), their card at
             * (48,112) (tools/voxel3ds/add_mauville_flower_card.py). WJPC_MAUVILLE_FLOWERS_FLAT=1: flat, as before. */
            else if (inst->secondaryTileset == &gTileset_Mauville && metatileId >= 0x211 && metatileId <= 0x216
                  && getenv("WJPC_MAUVILLE_FLOWERS_FLAT") == NULL && FlatRelief(inst, x, y)
                  && !VoxelBuildings_CellAt(inst, x, y, NULL, NULL))
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitGroundCard(builder, x, y, CARD_FLOWER_MAUVILLE, 0.80f);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            else if (inst->secondaryTileset == &gTileset_Underwater && (metatileId == 0x201 || metatileId == 0x281)
                  && getenv("WJPC_SEAWEED_FLAT") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitSeaweedCard(builder, x, y, metatileId == 0x201 ? 96u : 112u);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            else if (inst->secondaryTileset == &gTileset_Underwater
                  && (metatileId == 0x213 || metatileId == 0x215 || metatileId == 0x217 || metatileId == 0x216
                      || metatileId == 0x2A9 || metatileId == 0x228 || metatileId == 0x23A
                      || metatileId == 0x25B || metatileId == 0x21B
                      /* (not the dark trench, 0x256 - Brennan 2026-12-17 11:37, Underwater Route 125: "This algae needs
                       * removed"; it is the background round every dive area now. WJPC_ALGAE_TRENCH=1: as before) */
                      || (metatileId == 0x256 && getenv("WJPC_ALGAE_TRENCH") != NULL))
                  && AlgaeHash(x - inst->originX, y - inst->originY, 0) < 0.125f && getenv("WJPC_ALGAE_OFF") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitAlgae(builder, x, y, x - inst->originX, y - inst->originY);   /* (Change 11: algae scattered over the sea floor) */
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            else if (inst->secondaryTileset == &gTileset_RusturfTunnel && metatileId >= 0x203 && metatileId <= 0x206
                  && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitRockMound(builder, x, y, 64u + 16u * (unsigned)(metatileId - 0x203), 112u);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* Brennan 2026-11-22 13:38 (C7: "the four small rocks ... immediately to the left of the Fallarbor Contest
             * Hall are still flat 2D ground tiles - convert them to 3D rock models"): Fallarbor's boulder (0x223) a rock
             * mound as Rusturf's (his pick D), its card at (16,48) (was (0,32): see below). WJPC_FLAT_FLOOR_ROCKS=1: flat. */
            /* Brennan 2026-11-22 13:38 (C9, Meteor Falls: "the small floor rocks ... still flat 2D textures"): rock
             * mounds as Rusturf's, cards (64,48) 0x20E (was (16,32)) and (0,48) 0x20F / 0x21F. WJPC_FLAT_FLOOR_ROCKS=1: flat.
             * Brennan 2026-11-26 20:07 (Route 103's north woods, red box: "2D trees still laying on the ground" - white
             * and brown flecks along a diagonal): the large tree's crown card reads 36 rows of the trees texture
             * (kLargeTree, rows 0-35, the last ones meant to be clear, sunk into the ground), and the cards at (0,32)
             * and (16,32) put the tops of two rocks in its rows 33-35 - under every large crown, seen where the
             * wood's floor dips below a tree (a slope between two levels). Those two cards moved to free slots. */
            else if (inst->secondaryTileset == &gTileset_MeteorFalls
                  && (metatileId == 0x20E || metatileId == 0x20F || metatileId == 0x21F)
                  && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitRockMound(builder, x, y, metatileId == 0x20E ? 64u : 0u, 48u);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* Project QA Change 11 (Brennan, Change 9 Part 3, Route120_01 #3: "these should be 3D around the
             * region"): Fortree's big round bush (3x2: 0x281-0x283 over 0x270-0x272) stands as one card of its own
             * drawing (tools/voxel3ds/add_fortree_bush_card.py, 48x32 at 208,208), from its left lower cell, leant
             * back as the trees' crowns. WJPC_FLAT_BUSH=1: flat, as before. */
            /* (Change 13: only under its own upper row, 0x281 - Route 119's 4-wide bush, 0x2D7-0x2E7 over 0x270-0x272,
             * is a building model of its own (4242/4243 in layout 35): the card or mound stood doubled beside it.
             * WJPC_BUSH_ANY_TOP=1: as before) */
            else if (inst->secondaryTileset == &gTileset_Fortree && metatileId == 0x270 && getenv("WJPC_FLAT_BUSH") == NULL
                     && (VoxelWorld_GetMetatileId(x, y - 1) == 0x281 || getenv("WJPC_BUSH_ANY_TOP") != NULL))
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitFortreeBush(builder, (float)x, y, 208, 208, 48);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* Project QA Change 13 (Brennan, Change 12 Route119_00 #0/#1 "needs to be 3D, looks to flat"): Fortree's
             * 4-wide bush (0x2D7/0x2DF/0x2DF/0x2E7 over 0x270-0x272), a leaning building model till now (dropped from
             * buildings.bin: models 4231/4233/4234/4242/4243), stands from its own drawing as the 3x2 bush does (Change 14:
             * the leant card again). Its card at 128,96 (add_fortree_wide_bush_card.py). */
            else if (inst->secondaryTileset == &gTileset_Fortree && metatileId == 0x270 && getenv("WJPC_FLAT_BUSH") == NULL
                     && VoxelWorld_GetMetatileId(x, y - 1) == 0x2D7)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                /* (as it was before Change 13: the round bush's card behind it, which gave it its height - now in its
                 * middle - and the long one in front) */
                if (getenv("WJPC_BUSH_MOUND") == NULL)
                    EmitFortreeBush(builder, (float)x + 0.5f, y, 208, 208, 48);
                EmitFortreeBush(builder, (float)x, y, 128, 96, 64);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* Project QA Change 9 (Brennan 2026-12-12: Slateport's round bushes "these need to be 3D", Lilycove's
             * white urn on the beach "needs to be 3D"): mounds of their own drawing, as the floor rocks, taller
             * (tools/voxel3ds/add_prop_cards.py). WJPC_FLAT_PROPS=1: flat. */
            /* (Change 14, Brennan on Lilycove's beacon - 0x240 over 0x2A2, a model of its own since Change 13, 6237: "whats
             * behind it needs removed": no mound of its drawing under the model. WJPC_BEACON_MOUND=1: as before) */
            else if (((inst->secondaryTileset == &gTileset_Slateport && metatileId == 0x243)
                      || (inst->secondaryTileset == &gTileset_Lilycove && (metatileId == 0x2A2 || metatileId == 0x240)
                          && getenv("WJPC_BEACON_MOUND") != NULL)
                      || (inst->secondaryTileset == &gTileset_EverGrande
                          && (metatileId == 0x23B || metatileId == 0x220 || metatileId == 0x23F
                              /* (Change 14, Brennan on its south hedge: "this looks doubled" - the hedge is boxes of
                               * its own since Change 13, voxel_mesh_builder.c EmitHedgeRow, and this mound of the same
                               * drawing stood in front of it. WJPC_HEDGES_OFF=1, the boxes off: the mound) */
                              || ((metatileId == 0x233 || metatileId == 0x234) && getenv("WJPC_HEDGES_OFF") != NULL)))
                      || (inst->secondaryTileset == &gTileset_Mossdeep && metatileId == 0x300)
                      || (inst->secondaryTileset == &gTileset_BattleFrontierOutsideEast
                          && (metatileId == 0x202 || metatileId == 0x203)))
                  && getenv("WJPC_FLAT_PROPS") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                {
                    /* (Lilycove's beach is a model - a terrace - over its cells: the urn stands on its top) */
                    float top;
                    if (VoxelBuildings_CellAt(inst, x, y, NULL, &top) && top > builder->lift)
                        builder->lift = top;
                }
                if (inst->secondaryTileset == &gTileset_Mossdeep)
                {
                    /* (Mossdeep's white rock by the cliff, Brennan 2026-12-12: "rock not 3D") */
                    sMoundCapPx = 8.0f;
                    EmitRockMound(builder, x, y, 144u, 240u);
                }
                else if (inst->secondaryTileset == &gTileset_BattleFrontierOutsideEast)
                {
                    /* (the Battle Frontier's round bushes, Brennan 2026-12-14, Change 9 part 4: "these bushes need to
                     * be 3D", "need to be 3D" - as Ever Grande's) */
                    sMoundCapPx = 11.0f;
                    if (getenv("WJPC_BUSH_BALL_OFF") != NULL)
                        EmitRockMound(builder, x, y, 160u, 240u);
                    else
                        EmitBushBall(builder, x, y, 160u, 240u);
                }
                else if (inst->secondaryTileset == &gTileset_EverGrande)
                {
                    /* (Ever Grande, Brennan 2026-12-12: "these bushes are not 3D", "these hedge bushes are not 3D") */
                    bool hedge = metatileId == 0x233 || metatileId == 0x234;
                    sMoundCapPx = hedge ? 8.0f : 11.0f;
                    if (!hedge && getenv("WJPC_BUSH_BALL_OFF") == NULL)
                        EmitBushBall(builder, x, y, 96u, 240u);
                    else
                        EmitRockMound(builder, x, y, metatileId == 0x233 ? 112u : metatileId == 0x234 ? 128u : 96u, 240u);
                }
                else
                {
                sMoundCapPx = metatileId == 0x243 ? 11.0f : metatileId == 0x2A2 ? 9.0f : 7.0f;
                if (metatileId == 0x243 && getenv("WJPC_BUSH_BALL_OFF") == NULL)
                    EmitBushBall(builder, x, y, 0u, 192u);
                else
                EmitRockMound(builder, x, y, metatileId == 0x243 ? 0u : metatileId == 0x2A2 ? 16u : 32u, 192u);
                }
                sMoundCapPx = 0.0f;
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* (Shoal Cave's ice rocks: cards (160,48) 0x37D and (176,48) 0x37E, add_rock_cards.py) */
            else if (inst->secondaryTileset == &gTileset_Cave && (metatileId == 0x37D || metatileId == 0x37E)
                  && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                sMoundFloorLit = getenv("WJPC_ICE_ROCKS_FACING_LIT") == NULL;
                EmitRockMound(builder, x, y, metatileId == 0x37D ? 160u : 176u, 48u);
                sMoundFloorLit = false;
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* Project QA - Change 13 (Brennan, Mirage Tower 3F: "rocks should be 3D"): its boulder 0x202 and rock cluster
             * 0x203 rock mounds as Rusturf's, cards (128,80) and (144,80) (add_rock_cards.py), on the sand 0x211.
             * WJPC_FLAT_FLOOR_ROCKS=1: flat. */
            /* (and the Cave tileset's dark rock 0x205 - Shoal Cave, Victory Road - card (160,80), on the sand 0x211) */
            else if (inst->secondaryTileset == &gTileset_Cave && (metatileId == 0x205 || metatileId == 0x35B)
                  && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            {
                /* (0x35B: Shoal Cave's pale stones by the tide pools, card (176,80)) */
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitRockMound(builder, x, y, metatileId == 0x205 ? 160u : 176u, 80u);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* Project QA Change 14 (Brennan, Sky Pillar's top: five boxes on its rocks, "needs to be 3D"): its rock and its rubble,
             * cards (192,80) and (208,80), on every floor of the tower; the ones on the top that stood as cards 2 px deep are
             * out of signposts.bin (drop_signposts.py). WJPC_FLAT_FLOOR_ROCKS=1: flat. */
            else if (inst->secondaryTileset == &gTileset_Pacifidlog && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL
                  && (metatileId == 0x20F || metatileId == 0x207 || metatileId == 0x2AD || metatileId == 0x21F || metatileId == 0x217))
            {
                static const MoundStone kRock[] = { { 7.6f, 6.0f, 6.4f, 6.6f, 9.0f }, { 3.6f, 13.0f, 4.0f, 3.6f, 5.0f }, { 11.9f, 12.0f, 3.8f, 4.4f, 6.0f } };
                static const MoundStone kRubble[] = { { 5.4f, 2.6f, 3.0f, 3.0f, 4.0f }, { 3.4f, 7.0f, 3.6f, 4.0f, 6.0f },
                                                      { 11.0f, 6.2f, 5.0f, 5.4f, 7.5f }, { 4.0f, 12.0f, 3.6f, 3.6f, 5.0f }, { 11.4f, 12.8f, 3.8f, 3.4f, 5.0f } };
                const bool rubble = metatileId == 0x21F || metatileId == 0x217;

                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                sMoundStones = rubble ? kRubble : kRock;
                sMoundStoneCount = rubble ? sizeof(kRubble) / sizeof(kRubble[0]) : sizeof(kRock) / sizeof(kRock[0]);
                sMoundCapPx = rubble ? 7.5f : 9.0f;
                EmitRockMound(builder, x, y, rubble ? 208u : 192u, 80u);
                sMoundCapPx = 0.0f;
                sMoundStones = NULL;
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            else if (inst->secondaryTileset == &gTileset_MirageTower && (metatileId == 0x202 || metatileId == 0x203)
                  && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitRockMound(builder, x, y, metatileId == 0x202 ? 128u : 144u, 80u);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            else if (inst->secondaryTileset == &gTileset_Fallarbor && metatileId == 0x223
                  && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitRockMound(builder, x, y, 16u, 48u);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            /* Project QA (Brennan's Hoenn 3D review 2026-12-02: Route 113 "the small rocks/boulders are 2D, needs to be
             * 3D"; Safari Zone North "pebble ricks are 2D, needs to be 3D"): rock mounds as Rusturf's (his pick D) -
             * Route 113's ash-covered boulder 0x219 (card 208,48) and rock pile 0x21A (224,48), the General's small rock
             * on the sand 0x0E2 (192,48), tools/voxel3ds/add_rock_cards.py. WJPC_FLAT_FLOOR_ROCKS=1: flat. */
            else if (((inst->secondaryTileset == &gTileset_Fallarbor && (metatileId == 0x219 || metatileId == 0x21A))
                      || metatileId == 0x0E2)
                  && getenv("WJPC_FLAT_FLOOR_ROCKS") == NULL)
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                EmitRockMound(builder, x, y, metatileId == 0x0E2 ? 192u : metatileId == 0x219 ? 208u : 224u, 48u);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            else if ((metatileId == 0x004 || metatileId == 0x007) && FlatRelief(inst, x, y)
                  && !VoxelBuildings_CellAt(inst, x, y, NULL, NULL))
            {
                builder->lift = VoxelRelief_CellLift(inst, x, y);
                builder->shift = VoxelRelief_CellShift(inst, x, y);
                if (metatileId == 0x007)
                {
                    /* a planter box: the tile is two boxes, one over the other - a card for each */
                    EmitGroundCard(builder, x, y, CARD_PLANTER, 0.50f);
                    EmitGroundCard(builder, x, y, CARD_PLANTER, 1.00f);
                }
                else
                    EmitGroundCard(builder, x, y, metatileId == 0x004 ? CARD_FLOWER : CARD_TUFT,
                                   metatileId == 0x004 ? 0.80f : 0.70f);
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
        }
}

/* Whether a tree the belt stands at (x, y) (a ledge or plateau tree: VoxelMesh_LedgeTree) is the map's own lone
 * tree, two cells wide: its art map is drawn with Fallarbor's tileset and not Route 113's ash (its own trees ashen). */
bool VoxelTree_OwnLoneLedge(int x, int y)
{
    static int sSmall = -1;
    const VoxelMapInstance *art;

    if (sSmall < 0)
        sSmall = getenv("WJPC_PLATEAU_TREES_SMALL") != NULL;
    if (sSmall)
        return false;
    art = VoxelWorld_BorderArtMap(x, y);
    return art != NULL && art->secondaryTileset == &gTileset_Fallarbor && art->layoutId != 29;
}

static bool CutTreesSmall(void)
{
    static int sCutSmall = -1;
    if (sCutSmall < 0)
        sCutSmall = getenv("WJPC_CUT_TREES_SMALL") != NULL;
    return sCutSmall != 0;
}

void VoxelTree_EmitBorder(VoxelBuilder *builder, int x0, int y0, int x1, int y1)
{
    const VoxelMapInstance *current = VoxelWorld_Instance(0);

    if (getenv("WJPC_DEBUG_NO_BELT_TREES") != NULL || VoxelMesh_SkyPillarSpace(current))
        return;   /* (Change 11: nothing past Sky Pillar's top - space) */
    for (int y = y0; y < y1; ++y)
        for (int x = x0; x < x1; ++x)
        {
            int metatileId, part;
            /* POL-30: the tile sets the cell's metatile is of - another loaded map's when the belt draws that
             * map's border with its own atlas (VoxelWorld_BorderArtMap); it was always the current map's */
            const VoxelMapInstance *art;

            if (VoxelWorld_GetInstanceAt(x, y) != NULL || VoxelMesh_R115EastBare(x, y))
                continue;
            art = VoxelWorld_BorderArtMap(x, y);
            if (art == NULL || !VoxelWorld_UsesTreeSprites(art))
                continue;
            metatileId = VoxelWorld_BorderMetatile(x, y);
            part = VoxelTree_Part(art->secondaryTileset, metatileId);
            if (getenv("WJPC_TREE_DUMP") != NULL)
                fprintf(stderr, "BELTTREE %d %d art %d,%d mt %03x part %d\n", x, y, art->originX, art->originY,
                        metatileId, part);
            {
                float level, shift;
                bool ledge = part < 0 && VoxelMesh_LedgeTree(x, y, &level, &shift);
                if (ledge && getenv("WJPC_TREE_DUMP") != NULL)
                {
                    float bl, bs;
                    bool bk = VoxelMesh_BorderLevel(x, y, &bl, &bs);
                    fprintf(stderr, "BELTLEDGE %d %d level %.3f shift %.3f border %d %.3f %.3f\n", x, y, level, shift,
                            (int)bk, bl, bs);
                }

            if (part >= 0 && VoxelMesh_TreeOverDrop(x, y))
            {
                if (getenv("WJPC_TREE_DUMP") != NULL)
                    fprintf(stderr, "BELTTREE %d %d over a drop: none\n", x, y);
                continue;
            }

            /* Brennan 2026-11-23 07:39 (Route 114's west plateau: "match the trees with the surrounding ones"; 12:18
             * the same for the ledge trees by its woods): a tree scattered on a flat fill or on a ledge by a wood is
             * the map's own lone tree where its tileset has one - Fallarbor's (20E-20F), two cells wide, on the belt's
             * own ground (no soil square). VoxelTree_OwnLoneLedge; WJPC_PLATEAU_TREES_SMALL=1: the General's small
             * tree. */
            bool plateauOwn = false;
            if (ledge)
            {
                plateauOwn = VoxelTree_OwnLoneLedge(x, y);
                /* POL-46: a small tree on a ledge near a wood (the General's 0C7) */
                part = plateauOwn ? 2 : VOXEL_TREE_SMALL;
                metatileId = plateauOwn ? 0x20E : 0x0C7;
                /* (south of Mt. Chimney its own ash tree, Lavaridge 2CD: VoxelWorld_ChimneySouthTree) */
                if (!plateauOwn && art->secondaryTileset == &gTileset_Lavaridge && VoxelWorld_ChimneySouthTree(x, y) >= 0)
                    metatileId = 0x2CD;
            }
            /* Brennan 2026-11-20 16:22 (Route 121's north woods: "many overlapping trees ... they should be
             * standalone trees making up a forrest"; the coast: "2 random tops of trees that need to be removed"):
             * a large tree's four cells each stood at their own cell's belt level, so on the belt's slopes one tree
             * came apart into rows at different heights over its neighbours, and where the wood meets the sea a tree
             * cut by the seam stood as a lone half. A large tree of the belt is drawn only whole (its four cells are
             * its four parts), all four at its top-left cell's level. WJPC_BELT_TREE_CELLWISE=1: as before. */
            static int sCellwise = -1;
            int ox = x, oy = y;
            if (sCellwise < 0)
                sCellwise = getenv("WJPC_BELT_TREE_CELLWISE") != NULL;
            /* Brennan 2026-11-22 (C7, Route 113's and Fallarbor's background woods: "flat 2D tiled tree tops with
             * visible grid lines"): a wood of a secondary tileset's own trees (Fallarbor's soil and ash trees) is drawn
             * in the 2D game as rows of trunks, each with the next tree's crown top - its cells are lower-row parts
             * only, never a whole four, so they were left out (22a: the flat drawing showed) or stood as small trees
             * (22b: a mat of little crowns). They stand cell by cell, as inside a map (the trunk adds its crown row,
             * EmitMissingRow). WJPC_BELT_OWN_TREES_SMALL=1: as 22b. */
            static int sOwnSmall = -1;
            if (sOwnSmall < 0)
                sOwnSmall = getenv("WJPC_BELT_OWN_TREES_SMALL") != NULL;
            bool ownWood = !sOwnSmall && metatileId >= SECONDARY_ID && OwnLargePart(art->secondaryTileset, metatileId, NULL) >= 0;
            /* (a thinned wood: this tree left out - its left cell's, VoxelMesh_WoodGap) */
            if (ownWood && !plateauOwn && VoxelMesh_WoodGap(x - (part & 1), y))
                continue;
            /* Project QA Change 13 (Brennan, Change 12 Route114_01 box 1, "weird up and down lines"): such a tree's
             * right half stood at its own cell's level - where the belt climbs, a little under and before its left
             * half, and between the two a line one pixel wide down every crown. The right half stands at its left
             * half's level (that cell the same tree's left part). WJPC_OWN_WOOD_HALVES_OWN_LEVEL=1: as before. */
            static int sOwnHalves = -1;
            if (sOwnHalves < 0)
                sOwnHalves = getenv("WJPC_OWN_WOOD_HALVES_OWN_LEVEL") != NULL;
            if (ownWood && !plateauOwn && !ledge && !sOwnHalves && part >= 0 && part <= 3 && (part & 1)
             && VoxelWorld_GetInstanceAt(x - 1, y) == NULL && VoxelTree_PartAt(x - 1, y) == part - 1)
                ox = x - 1;
            /* Brennan 2026-12-01 07:03 (Safari Zone Southeast's east edge: "Make the trees on the left of the seam
             * continue to the right looking like they're all in a line"): a tree the map's edge cuts in half - its
             * other half the map's own cells, the same tree's parts - is whole: the belt draws its half at its own
             * cell's level, completing the map's (a fill puts the belt's half there, tools/voxel3ds/safari_se_relief.py).
             * It was a small tree. WJPC_BELT_MAP_HALF_SMALL=1: as before. */
            static int sMapHalfSmall = -1;
            bool mapHalf = false, cutWhole = false, cutWholeQa = false;
            int mapCells = 0;
            if (sMapHalfSmall < 0)
                sMapHalfSmall = getenv("WJPC_BELT_MAP_HALF_SMALL") != NULL;
            if (!ledge && !sCellwise && !ownWood && part >= 0 && part <= 3)
            {
                bool whole = true;

                ox = x - (part & 1);
                oy = y - (part >> 1);
                for (int k = 0; k < 4 && whole; ++k)
                {
                    int cx = ox + (k & 1), cy = oy + (k >> 1);
                    const VoxelMapInstance *in = VoxelWorld_GetInstanceAt(cx, cy);
                    const VoxelMapInstance *ca = in == NULL ? VoxelWorld_BorderArtMap(cx, cy) : NULL;

                    if (in != NULL && !sMapHalfSmall && VoxelWorld_UsesTreeSprites(in)
                     && in->secondaryTileset == art->secondaryTileset)
                    {
                        /* (the map's cell: this part, or no tree part at all - a trunk over the next ground, which
                         * the map draws the rest of the tree over, EmitMissingRow; never another tree's part) */
                        int mp = VoxelTree_Part(in->secondaryTileset, VoxelWorld_GetMetatileId(cx, cy));
                        mapCells++;
                        mapHalf = mapHalf || mp == k;
                        whole = mp == k || mp < 0;
                        continue;
                    }
                    whole = ca != NULL && VoxelTree_Part(ca->secondaryTileset, VoxelWorld_BorderMetatile(cx, cy)) == k;
                }
                if (mapCells > 0 && !mapHalf)
                    whole = false;
                if (!whole)
                    mapHalf = false;
                if (!whole)
                {
                    /* Brennan 2026-11-22 13:37 (B2, Verdanturf's west woods): where two borders' woods meet on a
                     * diagonal (Route 116's large trees, Verdanturf's small ones) the large trees the seam cuts in
                     * half were left out, a bare strip of ground through the wood. A cut large tree's cells stand as
                     * small trees (the General's 0C7, as the ledge trees) at their own level. WJPC_CUT_TREES_BARE=1:
                     * left out, as before. */
                    static int sBare = -1;
                    if (sBare < 0)
                        sBare = getenv("WJPC_CUT_TREES_BARE") != NULL;
                    if (sBare)
                        continue;
                    /* Project QA (Brennan 2026-12-11 22:19, the wood past Route 115's east edge, red box: "2D trees on
                     * the ground floor, trees need to be the same"): where the bay's forest (Route 115's own trees,
                     * tools/voxel3ds/route115_east_relief.py) meets the belt's woods on a diagonal, their trees are a
                     * row apart, so the trees the seam cuts stood as small flat trees. There a cut tree's top-left
                     * cell stands the whole large tree (as the others), its other cells the wood's ground floor.
                     * WJPC_R115_CUT_SMALL=1: small trees, as before. */
                    static int sR115Small = -1;
                    if (sR115Small < 0)
                        sR115Small = getenv("WJPC_R115_CUT_SMALL") != NULL;
                    if (!sR115Small && VoxelMesh_R115EastWood(x, y))
                    {
                        bool ok = part == 0;
                        for (int k = 1; k < 4 && ok; k++)
                            ok = VoxelTree_Part(art->secondaryTileset, metatileId + (k & 1) + (k >> 1) * 8) == k;
                        /* (its last row's trees, over Route 116's first row, too: the map's trees there are a row
                         * further on, as Route 115's own over Rustboro's - left out, a lane of bare ground ran along
                         * the forest's foot: Change 4, "this gap needs filled better") */
                        if (!ok)
                            continue;
                        cutWhole = true;
                        ox = x;
                        oy = y;
                    }
                    /* Project QA (Brennan 2026-12-03, review part 3, Southern Island: "wrong trees", "half done tree",
                     * "all trees need to be same size"; again 2026-12-14, Change 9 part 4: Southern Island, Mt Chimney
                     * "cut off trees"): in a wood of the General's large trees a cut large tree stands whole, from its
                     * trunk row's west cell, over the map's cells too; its other cut cells add nothing. This was on the
                     * qa branch and lost when qa was merged into polish (the merge kept polish's side of this block).
                     * WJPC_CUT_TREES_SMALL=1: small trees, as before. */
                    /* (Change 11 morning: compared the belt's map, `art`, with &kLargeTree - never equal, so this
                     * never ran and the cut trees stood as small ones: "cut off top of trees", Route 113 south; the
                     * tree's art is LargeArtOf its metatile) */
                    else if (!CutTreesSmall() && LargeArtOf(art->secondaryTileset, metatileId) == &kLargeTree
                          && metatileId < SECONDARY_ID)
                    {
                        if (part != 2)
                            continue;
                        cutWhole = true;
                        cutWholeQa = true;
                    }
                    else
                    {
                    part = VOXEL_TREE_SMALL;
                    metatileId = 0x0C7;
                    ox = x;
                    oy = y;
                    }
                }
            }
            /* Project QA (Change 5, red box: "check this back spot seems to be either tree or leaves under the
             * mountain?"): a tree of the belt behind or beside the mountain carried on past Route 115's east edge -
             * under it, or a row or four north of it, or right beside its east side - leant its crown over the
             * mountain: none there. WJPC_R115_EAST_RAMP=1: as before. */
            if (part >= 0 && getenv("WJPC_R115_EAST_RAMP") == NULL)
            {
                bool near = false;
                int span = (part <= 3 && !ledge) ? 2 : 1;
                for (int dy = 0; dy <= 4 && !near; ++dy)
                    for (int dx = -1; dx <= span && !near; ++dx)
                        near = VoxelMesh_R115EastMountain(ox + dx, oy + dy);
                if (near)
                    continue;
            }
            if (part >= 0)
            {
                float callerBase = builder->base;

                /* at its map edge's level (VoxelMesh_BorderLevel) */
                if (!ledge)
                    VoxelMesh_BorderLevel(mapHalf ? x : ox, oy, &level, &shift);   /* (a map's half: its own cell's) */
                builder->lift = level;
                builder->shift = shift;
                /* POL-30: over the base of the map the cell stands with (VoxelMesh_EmitBorder) */
                /* (POL-24/43: always the cell's own map's now, as voxel_mesh_builder.c's drawn belt) */
                if (VoxelRelief_Belt(current) == 0 || getenv("WJPC_BELT_DRAWN_GLOBAL") == NULL)
                    builder->base = VoxelRelief_Base(VoxelWorld_BeltRing(x, y));
                /* Brennan 2026-11-22 17:01 (Verdanturf's west woods on 22b's one floor: "half-buried tree tops poking
                 * out of that open grass patch ... Fill that entire red-box area with full-height 3D trees"): a tree
                 * stood at its own cell's level, the floor (voxel_mesh_builder.c) through the mean of the trees round
                 * each corner - where the wood climbs, trees sank into it. A tree now stands on the floor under it: the
                 * mean of the floor's corners over its cells. WJPC_BELT_TREE_OWN_LEVEL=1: as before. */
                {
                    static int sOwn = -1;
                    if (sOwn < 0)
                        sOwn = getenv("WJPC_BELT_TREE_ON_FLOOR") == NULL; /* (17:14: off - with the floor in the wood's own drawing
                         * the trees keep their level, and on the floor's the far woods opened the sky at Littleroot) */
                    const VoxelMapInstance *ring = VoxelWorld_BeltRing(x, y);
                    bool nearMap = false;
                    for (int dy = -6; dy <= 6 && !nearMap; dy += 2)
                        for (int dx = -6; dx <= 6 && !nearMap; dx += 2)
                            nearMap = VoxelWorld_GetInstanceAt(x + dx, y + dy) != NULL;
                    /* (near a map only, where the floor climbs with it: far out the woods kept their own level, and
                     * on the floor's level the woods at the window's edge opened the sky at the horizon) */
                    if (!sOwn && !ledge && nearMap && ring != NULL && VoxelRelief_Belt(ring) == 0)
                    {
                        int span = (part >= 0 && part <= 3) ? 2 : 1;
                        float sum = 0.0f, ssum = 0.0f;
                        int n = 0;
                        for (int vy = oy; vy <= oy + span; vy++)
                            for (int vx = ox; vx <= ox + span; vx++)
                                for (int q = 0; q < 4; q++)
                                {
                                    int cx = vx - 1 + (q & 1), cy = vy - 1 + (q >> 1);
                                    const VoxelMapInstance *ca;
                                    float e, es;
                                    if (VoxelWorld_GetInstanceAt(cx, cy) != NULL)
                                        continue;
                                    ca = VoxelWorld_BorderArtMap(cx, cy);
                                    if (ca == NULL || !VoxelWorld_UsesTreeSprites(ca)
                                     || VoxelTree_Part(ca->secondaryTileset, VoxelWorld_BorderMetatile(cx, cy)) < 0
                                     || !VoxelMesh_BorderLevel(cx, cy, &e, &es))
                                        continue;
                                    sum += VoxelRelief_Base(VoxelWorld_BeltRing(cx, cy)) - builder->base + e;
                                    ssum += es;
                                    n++;
                                }
                        /* (never lower than its own level: lowered with the floor where the wood falls away from
                         * the maps, the far woods sank and opened the sky at the horizon - Littleroot, Route 101) */
                        if (n > 0 && sum / (float)n > builder->lift)
                        {
                            /* (its way south with it: each point stands as far south as it is high) */
                            builder->shift += sum / (float)n - builder->lift;
                            builder->lift = sum / (float)n;
                            (void)ssum;
                        }
                    }
                }
                /* Project QA (Brennan 2026-11-30 21:53: the woods' hillsides past the maps a flat "2D" tree picture,
                 * the trees' tops poking through it): a tree never stands under the wood's floor - where the floor
                 * climbs to a field or a map at the wood's edge (VoxelMesh_WoodFloorMean), the tree stands on it, so
                 * the hillside is covered by real 3D trees. Never lower than its own level (the far woods' horizon).
                 * WJPC_BELT_TREE_UNDER_FLOOR=1: as before. */
                {
                    static int sUnder = -1;
                    float fh, fs;
                    /* (Project QA Change 14, Brennan's boxes on the wood north of Fallarbor, "cut off tree", "raised block of
                     * ground", "floating patch of dirt ground": such a wood's trees are drawn row by row - this cell and
                     * its half beside it, not the row south of it. Asked two rows down, the front row's trees by the map
                     * took the floor from inside the map: levels too high, their squares of ground cutting through the
                     * crowns behind. WJPC_OWN_WOOD_FLOOR_2=1: as before) */
                    static int sOwnFloor2 = -1;
                    if (sOwnFloor2 < 0)
                        sOwnFloor2 = getenv("WJPC_OWN_WOOD_FLOOR_2") != NULL;
                    const int span = ownWood && !plateauOwn && !sOwnFloor2 ? 1 : (part >= 0 && part <= 3) ? 2 : 1;
                    if (sUnder < 0)
                        sUnder = getenv("WJPC_BELT_TREE_UNDER_FLOOR") != NULL;
                    if (!sUnder && !ledge && VoxelMesh_WoodFloorMean(mapHalf ? x : ox, oy, mapHalf ? 1 : span, &fh, &fs)
                     && fh - builder->base > builder->lift + 1.0f / 32.0f)
                    {
                        builder->shift += fh - builder->base - builder->lift;
                        builder->lift = fh - builder->base;
                    }
                }
                {
                    static int sLevel = -1;
                    if (sLevel < 0)
                        sLevel = getenv("WJPC_BELT_TREE_GROUND_LEVEL") != NULL;
                    /* (Brennan 2026-11-22 13:39 D2/B4, Route 119: the squares at 1/64 over the wood's floor still fought
                     * with it far from the camera - flickering tree rows; 1/16 now. WJPC_BELT_TREE_RAISE=x tiles) */
                    static float sRaise = -1.0f;
                    if (sRaise < 0.0f)
                        sRaise = getenv("WJPC_BELT_TREE_RAISE") ? (float)atof(getenv("WJPC_BELT_TREE_RAISE")) : 1.0f / 16.0f;
                    /* (by the water only the old 1/64: raised more, the square stood open over the sea - slits of sky
                     * along Route 104's woods) */
                    bool byWater = false;
                    for (int k = 0; k < 8 && !byWater; k++)
                    {
                        static const int d8[8][2] = {{1,0},{-1,0},{0,1},{0,-1},{1,1},{1,-1},{-1,1},{-1,-1}};
                        byWater = VoxelMesh_BeltWater(x + d8[k][0], y + d8[k][1]);
                    }
                    sGroundRaise = sLevel || VoxelMesh_BeltExtruded(x, y) ? 0.0f : byWater ? 1.0f / 64.0f : sRaise;
                }
                {
                    static int sSquares = -1;
                    if (sSquares < 0)
                        sSquares = getenv("WJPC_BELT_TREE_SQUARES") != NULL || getenv("WJPC_WOOD_BLOCKS") != NULL
                                /* Project QA Change 9 (Brennan 2026-12-12, Littleroot/Petalburg/Rustboro red boxes: "the
                                 * tree floor needs to be ground and trunks on trees not leaves, check this for all
                                 * forests"): every wood past a map lays each tree's own squares - its trunk and shadow
                                 * on the ground - as Route 115's east forest does (Change 3), over a floor of ground
                                 * (voxel_mesh_builder.c WoodFloorTile). WJPC_WOOD_FLOOR_CROWNS=1: as before. */
                                || getenv("WJPC_WOOD_FLOOR_CROWNS") == NULL;
                    const VoxelMapInstance *ring = VoxelWorld_BeltRing(x, y);
                    sBeltNoGround = !sSquares && !ledge && ring != NULL && VoxelRelief_Belt(ring) == 0;
                    /* (at the wood's edge - the sea, a field, a map beside it - the square stays: it closed the seam
                     * there, a line of sky through the water without it) */
                    /* Brennan 2026-11-26 20:07 (Route 103's woods by the lake, red box: "2D trees still laying on
                     * the ground"): at a wood's edge only the edge row's cells had their squares - the lower half of
                     * each tree's shadow and its trunk, drawn flat: a row of half circles with trunks lying in front
                     * of the crowns. (Laid for the whole tree, the squares' ground showed between the trees, white
                     * in winter - Route 121.) A large tree's square stays only by the sea, where it closes the seam;
                     * beside a map or a field the edge's own ground (voxel_mesh_builder.c) is under the crowns. Small
                     * trees keep their trunks' squares. WJPC_BELT_EDGE_SQUARES=1: at every edge, as before. */
                    static int sEdgeSquares = -1;
                    if (sEdgeSquares < 0)
                        sEdgeSquares = getenv("WJPC_BELT_EDGE_SQUARES") != NULL;
                    for (int k = 0; k < 4 && sBeltNoGround; k++)
                    {
                        int nx = x + (k == 0) - (k == 1), ny = y + (k == 2) - (k == 3);
                        const VoxelMapInstance *na = VoxelWorld_GetInstanceAt(nx, ny) == NULL ? VoxelWorld_BorderArtMap(nx, ny) : NULL;
                        if (sEdgeSquares || part < 0 || part > 3) /* (a small tree: its trunk's square, as before) */
                            sBeltNoGround = na != NULL && VoxelWorld_UsesTreeSprites(na)
                                         && VoxelTree_Part(na->secondaryTileset, VoxelWorld_BorderMetatile(nx, ny)) >= 0;
                        else
                            sBeltNoGround = !VoxelMesh_BeltWater(nx, ny);
                    }
                    /* Brennan 2026-11-26 21:24 (Route 103's lake, the front row of trees over the water: "missing its
                     * tree trunks and the snowy ground base underneath them ... the green tree canopies look sliced off
                     * / floating"; "Every tree along the edge of the lake should visibly show its wooden trunk planted
                     * firmly into snow-covered ground, matching the exact look and height of the other trees on Route
                     * 103"): a large tree of the wood's front row over a map's water - its trunk row right north of
                     * a map's water cell (the lake) - lays all four of its squares, its whole trunk and shadow on the
                     * ground round it, as a tree inside a map does; north of Route 103 (its woods one flat forest, N74)
                     * in front of any of its cells that is not a tree and no more than a level high (the low rock east
                     * of the lake; behind the mountain further east the trunks are hidden and only the snow round them
                     * showed between the crowns, in specks) too. Tried wider, not
                     * kept: in front of any map cell that is not a tree, the squares lay flat at each tree's level
                     * where the wood climbs (Route 116's north: tilted panels with gaps between them) and stood alone
                     * in the wood (Route 121); beside a map's west or east edge, a thin white line (Littleroot).
                     * WJPC_BELT_FRONT_BARE=1: none, as N74. */
                    static int sFrontBare = -1;
                    if (sFrontBare < 0)
                        sFrontBare = getenv("WJPC_BELT_FRONT_BARE") != NULL;
                    if (sBeltNoGround && !sFrontBare && !sEdgeSquares && !sCellwise && !ownWood && part >= 0
                     && part <= 3)
                        for (int c = 0; c < 2 && sBeltNoGround; c++)
                        {
                            const int nx = ox + c, ny = oy + 2; /* (south of the trunk row) */
                            const VoxelMapInstance *front = VoxelWorld_GetInstanceAt(nx, ny);
                            bool low = true; /* (the ground in front no more than a level high: the trunk not hidden) */
                            if (front != NULL && front->layoutId == 19 /* LAYOUT_ROUTE103 */)
                            {
                                const int16_t *g = VoxelRelief_Cell(front, nx, ny);
                                for (int q = 0; g != NULL && q < VOXEL_RELIEF_SIDE * VOXEL_RELIEF_SIDE; q++)
                                    low = low && g[q] <= 16;
                            }
                            if (front != NULL && VoxelTree_PartAt(nx, ny) < 0
                             && (VoxelMesh_Classify(nx, ny) == VOXEL_SHAPE_WATER
                                 || (front->layoutId == 19 /* LAYOUT_ROUTE103 */ && low)))
                                sBeltNoGround = false;
                        }
                }
                if (plateauOwn)
                    sBeltNoGround = true;
                /* Project QA (Brennan 2026-12-11, Change 3 red box: "these trees need to be like the others they dont
                 * have trunks"): the forest past Route 115's east edge lays each tree's squares - its trunk and
                 * shadow on the ground - as the map's own trees beside it. WJPC_R115_TREES_NO_TRUNKS=1: none. */
                if (sBeltNoGround && part >= 0 && part <= 3 && VoxelMesh_R115EastWood(x, y)
                 && getenv("WJPC_R115_TREES_NO_TRUNKS") == NULL)
                    sBeltNoGround = false;
                /* Project QA (Change 4, red boxes: "these are too high", "some trees are sitting higher and also on
                 * top or meshed together"): the forest past Route 115's east edge stands on its one flat floor (0) -
                 * its trees were raised with the floor round them where it climbs to Route 114 (its first rows) and
                 * along the old woods' edge. WJPC_R115_EAST_RAMP=1: as before. */
                /* (not a wood carried out from Route 116's own edge: that stands as the edge does) */
                if (VoxelMesh_R115EastWood(x, y) && !ledge && getenv("WJPC_R115_EAST_RAMP") == NULL
                 && getenv("WJPC_R115_YELLOW_WOODS") == NULL && !VoxelMesh_BeltExtruded(x, y))
                {
                    builder->lift = VoxelMesh_R115EastLevel() - builder->base;
                    builder->shift = builder->lift;
                }
                if (getenv("WJPC_TREE_DUMP") != NULL)
                    fprintf(stderr, "BELTLEVEL %d %d part %d lift %.3f shift %.3f base %.3f%s ring %d r115 %d carried %d\n", x, y, part,
                            builder->lift, builder->shift, builder->base, mapHalf ? " maphalf" : "",
                            VoxelWorld_BeltRing(x, y) != NULL ? (int)VoxelWorld_BeltRing(x, y)->layoutId : 0,
                            (int)VoxelMesh_R115EastWood(x, y), (int)VoxelMesh_BeltExtruded(x, y));
                /* Project QA Change 9 (Brennan 2026-12-12, Verdanturf red box: "doubles trees here"): where a wood of
                 * small trees climbs steeply (west of Verdanturf, up to Route 117's raised woods) each row stood a
                 * level or so over the one in front, and every crown sat right on top of the next one down - two
                 * trees stacked in one place. There every other small tree is left out (a checkerboard), the floor
                 * of ground showing between. WJPC_STEEP_WOOD_FULL=1: every tree, as before. */
                bool steepSkip = false;
                {
                    float spread;
                    static int sFull = -1, sThin = -1;
                    if (sFull < 0)
                        sFull = getenv("WJPC_STEEP_WOOD_FULL") != NULL;
                    /* (Change 14, Brennan 2026-12-18: "needs to be 3D trees not picture of trees filling in the space",
                     * "bare ground underneath all trees": every tree stands again - with half of them gone the climb
                     * between showed as banks of ground. WJPC_STEEP_WOOD_THIN=1: every other one, as Change 9.) */
                    if (sThin < 0)
                        sThin = getenv("WJPC_STEEP_WOOD_THIN") != NULL;
                    steepSkip = sThin && part == 4 && !ledge && ((x + y) & 1)
                             && VoxelMesh_WoodFloorSpread(x, y, 1, &spread) && spread > 0.35f;
                    /* (and no tree at all where the wood's floor climbs over three levels across the tree:
                     * a mountain's side - south of Route 113 the border's woods ran up onto the rock below Mt.
                     * Chimney, crowns hanging off the cliffs; the rock stands bare there) */
                    /* (Project QA Change 13: not on a cell carried out from the map's edge - its ground is the map
                     * edge cell's, not the wood's floor: Safari Zone NE's woods past the east edge) */
                    if (VoxelMesh_BeltExtruded(x, y))
                        steepSkip = false;
                    else if (!sFull && !steepSkip && !ledge && part >= 0 && part <= 4)
                    {
                        const int span = part == 4 ? 1 : 2;
                        if (VoxelMesh_WoodFloorSpread(part == 4 ? x : ox, part == 4 ? y : oy, span, &spread)
                         && spread > 3.0f)
                            steepSkip = true;
                    }
                }
                /* Project QA Change 9 (Brennan 2026-12-12, the woods south of Fallarbor and Route 113: "doubled trees",
                 * "extra trees here that look not right"): where two maps' woods meet in the belt at different levels
                 * (Fallarbor's at its level, Route 113's two levels lower), a large tree on the seam had its left half
                 * drawn by one and its right half by the other, each at its own level - a crown split and stacked on
                 * itself, all the way down the seam. Such a tree stands whole at its left half's level now: the left
                 * cell draws the right half too, the right cell nothing. WJPC_SEAM_TREES_SPLIT=1: as before. */
                /* Project QA Change 9 (Brennan 2026-12-12, Mauville's north woods on the ledges: "trees cut off
                 * here"): a large tree of the belt whose crown row and trunk row stand on two ledges had its upper half
                 * a level over its lower - the crown cut across, the halves apart. The crown row is now drawn with the
                 * trunk row, at the trunk's level (the trunk row's cell draws both; the crown row's cell nothing).
                 * WJPC_BELT_CROWN_OWN_LEVEL=1: each row at its own, as before. */
                bool crownWithTrunk = false;
                if (part >= 0 && part <= 3 && !mapHalf && !cutWhole && !ledge && !plateauOwn
                 && getenv("WJPC_BELT_CROWN_OWN_LEVEL") == NULL)
                {
                    const int oy2 = (part >> 1) ? y : y + 1;   /* the trunk row */
                    const VoxelMapInstance *na = VoxelWorld_GetInstanceAt(x, oy2) == NULL && VoxelWorld_GetInstanceAt(x, oy2 - 1) == NULL
                                               ? VoxelWorld_BorderArtMap(x, oy2) : NULL;
                    const VoxelMapInstance *ca = na != NULL ? VoxelWorld_BorderArtMap(x, oy2 - 1) : NULL;
                    if (na != NULL && ca == na
                     && VoxelTree_Part(na->secondaryTileset, VoxelWorld_BorderMetatile(x, oy2)) == ((part & 1) | 2)
                     && VoxelTree_Part(na->secondaryTileset, VoxelWorld_BorderMetatile(x, oy2 - 1)) == (part & 1))
                    {
                        if ((part >> 1) == 0)
                            steepSkip = true;           /* (drawn with its trunk row) */
                        else
                            crownWithTrunk = true;
                    }
                }
                bool seamRight = false;
                if (part >= 0 && part <= 3 && !mapHalf && !cutWhole && !ledge && getenv("WJPC_SEAM_TREES_SPLIT") == NULL)
                {
                    const VoxelMapInstance *myRing = VoxelWorld_BeltRing(x, y);
                    const int nx = (part & 1) ? x - 1 : x + 1;
                    if (VoxelWorld_GetInstanceAt(nx, y) == NULL && myRing != NULL && VoxelWorld_BeltRing(nx, y) != NULL
                     && VoxelWorld_BeltRing(nx, y) != myRing)
                    {
                        const VoxelMapInstance *na = VoxelWorld_BorderArtMap(nx, y);
                        const int np = na != NULL ? VoxelTree_Part(na->secondaryTileset, VoxelWorld_BorderMetatile(nx, y)) : -1;
                        if ((part & 1) && np == part - 1)
                            steepSkip = true;                      /* (drawn by its left half) */
                        else if (!(part & 1) && np == part + 1)
                            seamRight = true;
                    }
                }
                if (getenv("WJPC_TREE_DUMP") != NULL)
                    fprintf(stderr, "BELTDRAW %d %d part %d skip %d crown %d seam %d lift %.2f\n", x, y, part,
                            (int)steepSkip, (int)crownWithTrunk, (int)seamRight, builder->lift);
                /* (under a cliff carried out from the map's edge: GeneralCliffBehind) */
                const bool rock = (part >= 0 && part <= 3 && !ledge
                                && GeneralCliffBehind(NULL, x, (part >> 1) ? y : y + 1, builder->lift))
                               || (part == VOXEL_TREE_SMALL && !ledge && BeltCliffBehind(x, y, builder->base + builder->lift));
                /* (Project QA Change 14, the wood north of Route 117 under the terraces carried on from Route 111: a tree a row further from
                 * the rock still ran its crown's top into it - one tree with a flat top. It stands steep, and half a square forward.
                 * WJPC_BELT_TREE_FORWARD_OFF=1: as before) */
                static int sForward = -1;
                if (sForward < 0)
                    sForward = getenv("WJPC_BELT_TREE_FORWARD_OFF") == NULL;
                const bool forward = sForward && !rock && part == VOXEL_TREE_SMALL && !ledge && VoxelWorld_BeltRing(x, y) != NULL
                                  && VoxelWorld_BeltRing(x, y)->layoutId == 33 /* LAYOUT_ROUTE117 */
                                  && VoxelMesh_BeltExtruded(x, y - 2) && BeltCliffBehind(x, y - 1, builder->base + builder->lift + 0.5f);
                if (forward && getenv("WJPC_TREE_DUMP") != NULL)
                    fprintf(stderr, "BELTFORWARD %d %d\n", x, y);
                if (forward)
                {
                    sPackZ = 0.45f;
                    EmitCell(builder, NULL, art->secondaryTileset, x, y, part, metatileId, true);
                    sPackZ = 0.0f;
                    steepSkip = true;
                }
                if (!steepSkip && crownWithTrunk)
                {
                    EmitCell(builder, NULL, art->secondaryTileset, x, y - 1, part - 2, metatileId - 8, rock);
                    if (seamRight)
                        EmitCell(builder, NULL, art->secondaryTileset, x + 1, y - 1, part - 1, metatileId - 7, rock);
                }
                /* (Project QA Change 14, the choice Brennan asked to see for the woods west of Verdanturf, "Give me both 1 & 2 to see
                 * which one's best" - 2: the slope kept, the trees packed closer. Only with WJPC_PACK_SLOPE_WOODS=1) */
                static int sPack = -1;
                float packSpread;
                if (sPack < 0)
                    sPack = getenv("WJPC_PACK_SLOPE_WOODS") != NULL;
                if (sPack && !steepSkip && part == VOXEL_TREE_SMALL && VoxelMesh_WoodFloorSpread(x, y, 1, &packSpread) && packSpread > 0.2f)
                    for (int k = 0; k < 3; ++k)
                    {
                        const bool noGround = sNoGround;
                        sPackX = k == 1 ? 0.0f : 0.5f;
                        sPackZ = k == 0 ? 0.0f : 0.5f;
                        sNoGround = true;
                        EmitSmallCell(builder, NULL, x, y, art->secondaryTileset, metatileId, part, rock);
                        sNoGround = noGround;
                        sPackX = sPackZ = 0.0f;
                    }
                if (!steepSkip)
                {
                    EmitCell(builder, NULL, art->secondaryTileset, x, y, part, metatileId, rock);
                    EmitMissingRow(builder, NULL, art->secondaryTileset, x, y, part, metatileId, rock);
                    if (seamRight)
                    {
                        EmitCell(builder, NULL, art->secondaryTileset, x + 1, y, part + 1, metatileId + 1, rock);
                        EmitMissingRow(builder, NULL, art->secondaryTileset, x + 1, y, part + 1, metatileId + 1, rock);
                    }
                }
                if (cutWholeQa && !steepSkip)
                {
                    /* (its other three quarters, from its trunk row's west cell: over a map's cell no square of the
                     * belt's ground - qa branch, 2026-12-03) */
                    static const int kq[3][3] = {{0, 0, 0x1D4}, {1, 0, 0x1D5}, {1, 1, 0x1DD}};
                    const bool noGround = sBeltNoGround;
                    for (int q = 0; q < 3; q++)
                    {
                        const int cx = x + kq[q][0], cy = y - 1 + kq[q][1];
                        sBeltNoGround = noGround || VoxelWorld_GetInstanceAt(cx, cy) != NULL;
                        EmitCell(builder, NULL, art->secondaryTileset, cx, cy, q == 0 ? 0 : q == 1 ? 1 : 3, kq[q][2], false);
                    }
                    sBeltNoGround = noGround;
                }
                for (int k = 1; k < 4 && cutWhole && !cutWholeQa && !steepSkip; k++)   /* (a cut tree stood whole: its other three parts) */
                {
                    /* (no squares over a map's cells - Route 116's first row: its own ground under its own trees; the
                     * squares lay a lighter ground there in triangles between the crowns: Change 5, "some left over
                     * ground") */
                    if (VoxelWorld_GetInstanceAt(x + (k & 1), y + (k >> 1)) != NULL)
                        sBeltNoGround = true;
                    EmitCell(builder, NULL, art->secondaryTileset, x + (k & 1), y + (k >> 1), k,
                             metatileId + (k & 1) + (k >> 1) * 8, false);
                    EmitMissingRow(builder, NULL, art->secondaryTileset, x + (k & 1), y + (k >> 1), k,
                                   metatileId + (k & 1) + (k >> 1) * 8, false);
                }
                if (plateauOwn)
                {
                    /* (its right half, on the next cell) */
                    EmitCell(builder, NULL, art->secondaryTileset, x + 1, y, 3, 0x20F, false);
                    EmitMissingRow(builder, NULL, art->secondaryTileset, x + 1, y, 3, 0x20F, false);
                }
                sBeltNoGround = false;
                sGroundRaise = 0.0f;
                builder->base = callerBase;
                builder->lift = 0.0f;
                builder->shift = 0.0f;
            }
            }
        }
}

/*
 * POL-48 (Brennan 2026-11-19: a Ninja Boy's tree disguise should "Look like the 3D trees"): the General's small
 * tree (0C7) standing on the cell, its crown only - the ground under it is the map's own, already drawn.
 * World coordinates (the builder's origin 0).
 */
/* Change 13 (Change 12 q5 A): a Ninja Boy's still rock disguise as a mossy boulder - the mound of Fallarbor's mossy
 * boulder card (16,48), as the rocks by its Contest Hall (voxel_entities.c StillRockDisguise) */
void VoxelTree_EmitDisguiseRock(VoxelBuilder *builder, int x, int y)
{
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
    float base = builder->base;

    if (inst == NULL)
        return;
    builder->base = VoxelRelief_Base(inst);
    builder->lift = VoxelRelief_CellLift(inst, x, y);
    builder->shift = VoxelRelief_CellShift(inst, x, y);
    sMoundCapPx = 9.0f;   /* (a boulder a boy could hide behind: taller than the floor rocks' 6 px) */
    EmitRockMound(builder, x, y, 16u, 48u);
    sMoundCapPx = 0.0f;
    builder->lift = 0.0f;
    builder->shift = 0.0f;
    builder->base = base;
}

void VoxelTree_EmitDisguise(VoxelBuilder *builder, int x, int y)
{
    const VoxelMapInstance *inst = VoxelWorld_GetInstanceAt(x, y);
    float base = builder->base;

    if (inst == NULL)
        return;
    builder->base = VoxelRelief_Base(inst);
    builder->lift = VoxelRelief_CellLift(inst, x, y);
    builder->shift = VoxelRelief_CellShift(inst, x, y);
    sNoGround = true;
    EmitSmallCell(builder, inst, x, y, inst->secondaryTileset, 0x0C7, VOXEL_TREE_SMALL,
                  AgainstRock(inst, x, y, builder->lift));
    sNoGround = false;
    builder->lift = 0.0f;
    builder->shift = 0.0f;
    builder->base = base;
}
