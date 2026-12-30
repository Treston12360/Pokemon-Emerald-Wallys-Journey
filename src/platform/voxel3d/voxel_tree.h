/* General tileset trees: ground trunk and a north-leaning cutout crown. */
#ifndef CTR_VOXEL_TREE_H
#define CTR_VOXEL_TREE_H

#include "voxel_mesh_builder.h"

#define VOXEL_TREE_TEXTURE_DIM 256u /* (2026-11-26: was 128, full; the old cards keep their pixels) */
#define VOXEL_TREE_TEXTURE_PATH "romfs:/voxel/trees.rgba5551"

/* A small tree is one cell: its trunk, with the whole crown standing on it. */
#define VOXEL_TREE_SMALL 4
/* Long grass (Route 119, 120): its own floor and a tuft standing on it, a
 * card leant back as a small tree's crown is. */
#define VOXEL_TREE_GRASS 5

/* General IDs, plus the secondary tileset's own trees (Dewford's small one):
 * -1 for other art, the 2x2 quadrant (row*2+col) of a large tree, or
 * VOXEL_TREE_SMALL or VOXEL_TREE_GRASS. secondaryTileset is the map's, as in
 * VoxelMapInstance. */
int VoxelTree_Part(const void *secondaryTileset, int metatileId);
/* The same at a world cell: this map's, the next map's or the border's. */
int VoxelTree_PartAt(int x, int y);
/* Brennan 2026-11-26 22:59: a Lavaridge cliff tile with the tip of a tree's crown drawn over it (2C5-2C7, 2D2-2D5,
 * 2DC-2DD) - the cliff alone (an atlas variant, VoxelBuildings_LowerOnlyVariant); any other id as it is.
 * WJPC_LAVARIDGE_FRINGE_DRAWN=1: as drawn. */
int VoxelTree_FringeVariant(const VoxelMapInstance *inst, int metatileId);
/* the map cell at (x, y) is one of the Lavaridge tile set's trees (Mt. Chimney's, Jagged Pass's) */
bool VoxelTree_LavaridgeAt(int x, int y);
bool VoxelTree_OwnLoneLedge(int x, int y); /* a belt tree at (x, y) is the map's own lone tree, two cells wide */
/* Remove the old canopy from the cell above a tree, leaving its ground. */
int VoxelTree_GroundMetatile(const void *secondaryTileset, int metatileId);
/* the trees texture's alpha (tiled RGBA5551, as uploaded), kept for the rock mounds' shapes */
void VoxelTree_KeepAlpha(const uint16_t *tiled);
/* Does the tree pass lay a tree part's ground? Not for a trunk in water
 * (Mossdeep's shallows): the ground pass lays the water, animated, as
 * VoxelTree_GroundMetatile names it, and the tree its roots over it. */
bool VoxelTree_LaysGround(const void *secondaryTileset, int metatileId);

/* Appended after the ordinary terrain; these vertices use the tree texture. */
void VoxelTree_EmitInstance(VoxelBuilder *builder, const VoxelMapInstance *inst,
                            int x0, int y0, int x1, int y1);
void VoxelTree_EmitBorder(VoxelBuilder *builder, int x0, int y0, int x1, int y1);

/* POL-48: a Ninja Boy's tree disguise as the 3D small tree, world coordinates. */
void VoxelTree_EmitDisguise(VoxelBuilder *builder, int x, int y);
void VoxelTree_EmitDisguiseRock(VoxelBuilder *builder, int x, int y);

int VoxelTree_OwnWoodGround(const void *secondaryTileset, int metatileId, bool scattered);

/* Brennan 2026-12-29 (see-through, voxel_see.h): which vertices are whose tree. While a chunk is laid, every crown and
 * trunk notes its run of the builder's vertices with the tree it is part of: the tree's west cell and its trunk's row
 * (a small tree: its cell). Long grass, bushes and ground squares are not trees and note nothing. Per thread, as the
 * other builder state. */
typedef struct
{
    int x, y;
    unsigned first, count;
} VoxelTreeSpan;
void VoxelTree_SpansBegin(void);                         /* forget the last chunk's */
const VoxelTreeSpan *VoxelTree_Spans(unsigned *count);   /* this chunk's, in the order they were laid */
/* is the trees texture's drawing there (u, v as the vertices carry them)? */
bool VoxelTree_CardOpaque(float u, float v);

#endif
