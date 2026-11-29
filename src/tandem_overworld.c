/*
 * Project Tandem T2 (docs/TANDEM_TASKS.md): friends walking on the same map, seen in real time.
 *
 * Once an overworld frame (OverworldBasic): my place goes to the network (src/platform/tandem_net.c), and each friend
 * on my map is drawn as a character - a "ghost": an object event in the PC's spare slots (16-63, never saved), with the
 * friend's own look (their outfit, bike, surfing), walking with the game's own movement actions from tile to tile as
 * their steps arrive, so the 2D and 3D views draw them as any character. Ghosts block nobody and nobody blocks them
 * (Brennan 2026-11-27: friends walk through each other - event_object_movement.c GetObjectObjectCollidesWith), have no
 * script and are never saved. A friend on another map is not drawn (T3: neighbouring maps, warps).
 *
 * Not connected: TandemOverworld_Update returns at once - single-player exactly as before.
 */
#include "global.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "overworld.h"
#include "event_data.h"
#include "link.h"
#include "script.h"
#include "sprite.h"
#include "string_util.h"
#include "trainer_card.h"
#include "palette.h"
#include "field_weather.h"
#include "wj_outfit.h"
#include "tandem_overworld.h"
#include "tandem_link.h"
#include "constants/event_object_movement.h"
#include "constants/event_objects.h"
#include "constants/flags.h"
#include "constants/trainer_types.h"
#include "constants/wj_outfits.h"
#include "platform/tandem_net.h"

/* steps waiting to be walked, per friend; more than this behind and the ghost jumps to the latest */
#define GHOST_QUEUE 16
/* (Brennan 2026-11-28 20:07/20:08: a friend playing at a faster game speed, or fast-forwarding, jumped about on my screen -
   "yes do it that way": the steps they are ahead are walked faster instead - 2+ behind: walk-fast pace, 4+ behind:
   walk-faster pace - and only this far behind does the ghost jump to the latest place) */
#define GHOST_CATCH_UP 14

static TandemState sPending[TANDEM_MAX_PLAYERS][GHOST_QUEUE];
static u8 sPendingLen[TANDEM_MAX_PLAYERS];
static TandemState sLatest[TANDEM_MAX_PLAYERS];

/* (test aid: WJPC_TANDEM_DEBUG=1 - what the ghosts do, to the game's error output) */
#include <stdio.h>
extern char *getenv(const char *name);   /* (stdlib.h clashes with the game's macros) */
#define GHOST_LOG(...) do { static int sDbg = -1; if (sDbg < 0) sDbg = getenv("WJPC_TANDEM_DEBUG") != NULL; \
                            if (sDbg) fprintf(stderr, "[TandemGhost] " __VA_ARGS__); } while (0)

/* a ghost made from a template with every field set (SpawnSpecialObjectEventParameterized leaves the script, flag and
 * the rest of its template as whatever was on the stack, and a stray flag or script can stop the spawn) */
static u8 SpawnGhost(u16 gfx, u8 localId, s16 x, s16 y, u8 elevation)
{
    struct ObjectEventTemplate template;

    memset(&template, 0, sizeof(template));
    template.localId = localId;
    template.graphicsId = gfx;
    template.kind = OBJ_KIND_NORMAL;
    template.x = x - MAP_OFFSET;
    template.y = y - MAP_OFFSET;
    template.elevation = elevation;
    template.movementType = MOVEMENT_TYPE_NONE;
    template.trainerType = TRAINER_TYPE_NONE;
    return SpawnSpecialObjectEvent(&template);
}

static struct ObjectEvent *FindLocalId(u8 localId)
{
    u32 i;

    for (i = SAVED_OBJECT_EVENTS_COUNT; i < OBJECT_EVENTS_COUNT; i++)
        if (gObjectEvents[i].active && gObjectEvents[i].localId == localId)
            return &gObjectEvents[i];
    return NULL;
}

static struct ObjectEvent *FindGhost(unsigned slot)
{
    return FindLocalId(TANDEM_GHOST_LOCALID(slot));
}

/* the friend's following Pokemon */
static struct ObjectEvent *FindPet(unsigned slot)
{
    return FindLocalId(TANDEM_FOLLOWER_LOCALID(slot));
}

static void RemovePet(unsigned slot)
{
    struct ObjectEvent *pet = FindPet(slot);

    if (pet != NULL)
    {
        GHOST_LOG("friend %u: Pokemon removed\n", slot);
        RemoveObjectEvent(pet);
    }
}

static void RemoveGhost(unsigned slot)
{
    struct ObjectEvent *ghost = FindGhost(slot);

    if (ghost != NULL)
    {
        GHOST_LOG("friend %u: removed\n", slot);
        RemoveObjectEvent(ghost);
    }
    RemovePet(slot);
    sPendingLen[slot] = 0;
}

static u8 MySpeed(void)
{
    if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING | PLAYER_AVATAR_FLAG_UNDERWATER))
        return 3;
    if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_MACH_BIKE))
        return 2;
    if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_ACRO_BIKE | PLAYER_AVATAR_FLAG_DASH))
        return 1;
    return 0;
}

static void SendMyPlace(void)
{
    TandemState me;
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];

    memset(&me, 0, sizeof(me));
    if (player->active)
    {
        me.valid = 1;
        me.mapGroup = gSaveBlock1Ptr->location.mapGroup;
        me.mapNum = gSaveBlock1Ptr->location.mapNum;
        me.x = player->currentCoords.x;
        me.y = player->currentCoords.y;
        me.facing = player->facingDirection;
        me.speed = MySpeed();
        me.gfx = player->graphicsId;
        me.elevation = player->currentElevation;
        if (!WJ_OutfitMine(&me.outfit, &me.outfitSkin, &me.outfitColour1, &me.outfitColour2))
            me.outfit = 0xFF;
        {
            struct ObjectEvent *pet = GetFollowerObject();

            if (pet != NULL && pet->active && !pet->invisible)
            {
                me.followerGfx = pet->graphicsId;
                me.followerX = pet->currentCoords.x;
                me.followerY = pet->currentCoords.y;
                me.followerFacing = pet->facingDirection;
            }
        }
    }
    TandemNet_SetMyState(&me);
}

/* Where the friend's map lies from mine (Project Tandem T3): what to add to their coordinates to get mine. Their map is
 * mine, or one beside it (the map's connections, as the game joins them at a border); else FALSE - another town, a
 * house, a different region: not seen from here. */
static bool8 FriendMapShift(u8 mapGroup, u8 mapNum, s16 *dx, s16 *dy)
{
    const struct MapConnections *connections = gMapHeader.connections;
    s32 i;

    *dx = *dy = 0;
    if (mapGroup == gSaveBlock1Ptr->location.mapGroup && mapNum == gSaveBlock1Ptr->location.mapNum)
        return TRUE;
    if (connections == NULL || gMapHeader.mapLayout == NULL)
        return FALSE;
    for (i = 0; i < connections->count; i++)
    {
        const struct MapConnection *c = &connections->connections[i];
        const struct MapHeader *them;

        if (c->mapGroup != mapGroup || c->mapNum != mapNum)
            continue;
        them = Overworld_GetMapHeaderByGroupAndId(mapGroup, mapNum);
        if (them == NULL || them->mapLayout == NULL)
            return FALSE;
        /* (as fieldmap.c lays the neighbour beside this map: its top-left corner at ...) */
        switch (c->direction)
        {
        case CONNECTION_SOUTH: *dx = c->offset; *dy = gMapHeader.mapLayout->height; return TRUE;
        case CONNECTION_NORTH: *dx = c->offset; *dy = -them->mapLayout->height;     return TRUE;
        case CONNECTION_EAST:  *dx = gMapHeader.mapLayout->width; *dy = c->offset;  return TRUE;
        case CONNECTION_WEST:  *dx = -them->mapLayout->width;     *dy = c->offset;  return TRUE;
        default: break;   /* (dive / emerge: under or over the water, not beside) */
        }
    }
    return FALSE;
}

/* `in` placed on my map (`out`: the friend's and their Pokemon's tiles in my map's coordinates); FALSE: not seen here */
static bool8 PlaceOnMyMap(const TandemState *in, TandemState *out)
{
    s16 dx, dy;

    *out = *in;
    if (!in->valid || !FriendMapShift(in->mapGroup, in->mapNum, &dx, &dy))
        return FALSE;
    out->x += dx;
    out->y += dy;
    out->followerX += dx;
    out->followerY += dy;
    return TRUE;
}

/* the area round the player in which the game keeps its people (RemoveObjectEventIfOutsideView, event_object_movement.c:
 * the same box, widened for the PC's wide and 3D views); a ghost is only made inside it, as the game would remove it
 * outside - it is made when the friend walks into it, or when I do */
static bool8 InPeopleView(s16 x, s16 y)
{
    s16 left = gSaveBlock1Ptr->pos.x - 2 - WJ_SPAWN_PAD_X, right = gSaveBlock1Ptr->pos.x + 17 + WJ_SPAWN_PAD_X;
    s16 top = gSaveBlock1Ptr->pos.y - WJ_SPAWN_PAD_Y, bottom = gSaveBlock1Ptr->pos.y + 16 + WJ_SPAWN_PAD_Y;

    return x >= left && x <= right && y >= top && y <= bottom;
}

/* the next step of a ghost (a friend or their Pokemon) toward x, y (a tile it is at or next to; else it jumps there) */
static void StepGhost(struct ObjectEvent *ghost, s16 x, s16 y, u8 facing, u8 speed, u8 elevation, bool8 isPet)
{
    s16 dx = x - ghost->currentCoords.x, dy = y - ghost->currentCoords.y;
    u32 dir;
    u8 action;

    ghost->currentElevation = ghost->previousElevation = elevation;
    GHOST_LOG("step %d,%d -> %d,%d facing %u speed %u\n", ghost->currentCoords.x, ghost->currentCoords.y, x, y,
              facing, speed);
    if (dx == 0 && dy == 0)
    {
        if (facing >= DIR_SOUTH && facing <= DIR_EAST && ghost->facingDirection != facing)
            ObjectEventSetHeldMovement(ghost, GetFaceDirectionMovementAction(facing));
        return;
    }
    dir = dx > 0 ? DIR_EAST : dx < 0 ? DIR_WEST : dy > 0 ? DIR_SOUTH : DIR_NORTH;
    if ((dx == 0 || dy == 0) && (dx * dx + dy * dy) == 1)
    {
        /* (a Pokemon: walking, or walking fast - its picture has no running or faster steps: those animation numbers are
         * its Poke Ball's ones, and the friend's Pokemon spun on my screen while they ran - Brennan 2026-11-28 17:11/18:53
         * "the pokemon behind you spins in a circle": the friend's, on the other screen, in 3D) */
        if (isPet)
            speed = speed == 0 ? 0 : speed == 2 ? 2 : 3;   /* (2: catching up - its picture is fixed in PetFastPicture) */
        switch (speed)
        {
        case 1:  action = GetPlayerRunMovementAction(dir); break;
        case 2:  action = GetWalkFasterMovementAction(dir); break;
        case 3:  action = GetWalkFastMovementAction(dir); break;
        default: action = GetWalkNormalMovementAction(dir); break;
        }
        ObjectEventSetHeldMovement(ghost, action);
        return;
    }
    if ((dx == 0 || dy == 0) && (dx * dx + dy * dy) == 4)
    {
        /* (two tiles in a line: a ledge jump) */
        ObjectEventSetHeldMovement(ghost, GetJump2MovementAction(dir));
        return;
    }
    MoveObjectEventToMapCoords(ghost, x, y);
    ObjectEventTurn(ghost, facing >= DIR_SOUTH && facing <= DIR_EAST ? facing : DIR_SOUTH);
}

/* A Pokemon's walk-faster steps (a friend catching up, or on the Mach Bike) would show its Poke Ball pictures (its
 * GO_FASTER/GO_FASTEST animation numbers are those, above): its walk-fast picture instead */
static void PetFastPicture(unsigned slot)
{
    struct ObjectEvent *pet = FindPet(slot);
    struct Sprite *sprite;

    if (pet == NULL || pet->spriteId >= MAX_SPRITES)
        return;
    sprite = &gSprites[pet->spriteId];
    if (sprite->animNum >= ANIM_STD_GO_FASTER_SOUTH && sprite->animNum <= ANIM_STD_GO_FASTEST_EAST)
        StartSpriteAnim(sprite, GetMoveDirectionFastAnimNum(pet->movementDirection));
}

/* the friend's Pokemon: drawn while they have one showing, stepped with them (`to`: placed on my map) */
static void UpdatePet(unsigned slot, const TandemState *to, bool8 snap)
{
    struct ObjectEvent *pet = FindPet(slot);
    u8 facing = to->followerFacing >= DIR_SOUTH && to->followerFacing <= DIR_EAST ? to->followerFacing : DIR_SOUTH;

    if (pet != NULL && (to->followerGfx == 0 || pet->graphicsId != to->followerGfx))
    {
        RemovePet(slot);
        pet = NULL;
    }
    if (to->followerGfx == 0)
        return;
    if (pet == NULL)
    {
        u8 id;

        if (!InPeopleView(to->followerX, to->followerY))
            return;
        id = SpawnGhost(to->followerGfx, TANDEM_FOLLOWER_LOCALID(slot), to->followerX, to->followerY, to->elevation);
        if (id >= OBJECT_EVENTS_COUNT)
        {
            GHOST_LOG("friend %u: Pokemon NOT drawn (gfx %u at %d,%d)\n", slot, to->followerGfx, to->followerX, to->followerY);
            return;
        }
        GHOST_LOG("friend %u: Pokemon drawn at %d,%d in slot %u (gfx %u)\n", slot, to->followerX, to->followerY, id, to->followerGfx);
        ObjectEventTurn(&gObjectEvents[id], facing);
        return;
    }
    if (ObjectEventIsMovementOverridden(pet) && !ObjectEventClearHeldMovementIfFinished(pet))
    {
        /* (still on its last step: it keeps up with its trainer by going straight there) */
        if (!snap && pet->currentCoords.x == to->followerX && pet->currentCoords.y == to->followerY)
            return;
        ObjectEventClearHeldMovement(pet);
        snap = TRUE;
    }
    if (snap)
    {
        MoveObjectEventToMapCoords(pet, to->followerX, to->followerY);
        ObjectEventTurn(pet, facing);
        return;
    }
    StepGhost(pet, to->followerX, to->followerY, facing, to->speed, to->elevation, TRUE);
}

/* ── T4: friends in their own outfits ────────────────────────────────── */

/* A friend's sprite has a graphics id of its own (never Brendan's or May's, which the game draws in MY outfit when I
 * wear one): one per player and per player sprite - the 8 sprites of each outfit, as Brendan's and as May's */
#define GHOST_GFX_BASE 0xE00
#define GHOST_GFX_PER_FRIEND 16
STATIC_ASSERT(GHOST_GFX_BASE > OBJ_EVENT_GFX_VAR_F && GHOST_GFX_BASE + TANDEM_MAX_PLAYERS * GHOST_GFX_PER_FRIEND <= OBJ_EVENT_MON_FEMALE,
              TandemGhostGfxFree);
STATIC_ASSERT(TANDEM_MAX_PLAYERS == 5 && TANDEM_OW_PLAYERS == TANDEM_MAX_PLAYERS, TandemFriendPalettes);   /* (one palette each: event_object_movement.c sObjectEventSpritePalettes) */
STATIC_ASSERT(TANDEM_GHOST_LOCALID(TANDEM_MAX_PLAYERS - 1) < TANDEM_FOLLOWER_LOCALID(0) && TANDEM_FOLLOWER_LOCALID(TANDEM_MAX_PLAYERS - 1) < 236, TandemLocalIds);
static const u16 sPlayerGfx[GHOST_GFX_PER_FRIEND] =
{
    /* (in the outfits' order: WJ_OUTFIT_GFX_NORMAL ... WJ_OUTFIT_GFX_DECORATING) */
    OBJ_EVENT_GFX_BRENDAN_NORMAL, OBJ_EVENT_GFX_BRENDAN_MACH_BIKE, OBJ_EVENT_GFX_BRENDAN_ACRO_BIKE, OBJ_EVENT_GFX_BRENDAN_SURFING,
    OBJ_EVENT_GFX_BRENDAN_FIELD_MOVE, OBJ_EVENT_GFX_BRENDAN_FISHING, OBJ_EVENT_GFX_BRENDAN_WATERING, OBJ_EVENT_GFX_BRENDAN_DECORATING,
    OBJ_EVENT_GFX_MAY_NORMAL, OBJ_EVENT_GFX_MAY_MACH_BIKE, OBJ_EVENT_GFX_MAY_ACRO_BIKE, OBJ_EVENT_GFX_MAY_SURFING,
    OBJ_EVENT_GFX_MAY_FIELD_MOVE, OBJ_EVENT_GFX_MAY_FISHING, OBJ_EVENT_GFX_MAY_WATERING, OBJ_EVENT_GFX_MAY_DECORATING,
};

u16 gTandemFriendOwPal[TANDEM_MAX_PLAYERS][16];
static struct ObjectEventGraphicsInfo sFriendOutfitInfo[TANDEM_MAX_PLAYERS];
static u8 sFriendLook[TANDEM_MAX_PLAYERS][4];   /* the outfit their palette was made for (0xFF: none) */

/* their graphics id on my screen */
static u16 FriendGfxId(unsigned slot, u16 gfx)
{
    u32 k;

    for (k = 0; k < GHOST_GFX_PER_FRIEND; k++)
        if (sPlayerGfx[k] == gfx)
            return GHOST_GFX_BASE + slot * GHOST_GFX_PER_FRIEND + k;
    return gfx;   /* (not a player sprite: as it is) */
}

bool8 TandemOverworld_IsGhostGfx(u16 graphicsId)
{
    return graphicsId >= GHOST_GFX_BASE && graphicsId < GHOST_GFX_BASE + TANDEM_MAX_PLAYERS * GHOST_GFX_PER_FRIEND;
}

const struct ObjectEventGraphicsInfo *TandemOverworld_GhostGfxInfo(u16 *graphicsId)
{
    u32 slot = (*graphicsId - GHOST_GFX_BASE) / GHOST_GFX_PER_FRIEND, k = (*graphicsId - GHOST_GFX_BASE) % GHOST_GFX_PER_FRIEND;
    const struct ObjectEventGraphicsInfo *outfit;

    *graphicsId = sPlayerGfx[k];
    if (sFriendLook[slot][0] >= WJ_OUTFIT_COUNT)
        return NULL;
    outfit = WJ_GetOutfitGfxInfo(sFriendLook[slot][0], k % WJ_OUTFIT_GFX_COUNT);
    if (outfit == NULL)
        return NULL;
    /* (their outfit's sprite in their own colours) */
    sFriendOutfitInfo[slot] = *outfit;
    sFriendOutfitInfo[slot].paletteTag = OBJ_EVENT_PAL_TAG_TANDEM_FRIEND + slot;
    return &sFriendOutfitInfo[slot];
}

/* their outfit changed (or first seen): their colours, and the sprite redrawn with them */
static void UpdateFriendLook(unsigned slot, const TandemState *st, struct ObjectEvent *ghost)
{
    u8 look[4] = {st->outfit < WJ_OUTFIT_COUNT ? st->outfit : 0xFF, st->outfitSkin, st->outfitColour1, st->outfitColour2};
    u8 paletteNum;

    if (memcmp(look, sFriendLook[slot], sizeof(look)) == 0)
        return;
    if (ghost != NULL && ObjectEventIsMovementOverridden(ghost))
        return;   /* (after this step) */
    memcpy(sFriendLook[slot], look, sizeof(look));
    if (look[0] < WJ_OUTFIT_COUNT)
        WJ_OutfitOwPaletteFor(look[0], look[1], look[2], look[3], gTandemFriendOwPal[slot]);
    paletteNum = IndexOfSpritePaletteTag(OBJ_EVENT_PAL_TAG_TANDEM_FRIEND + slot);
    if (paletteNum != 0xFF)
    {
        LoadPalette(gTandemFriendOwPal[slot], OBJ_PLTT_ID(paletteNum), PLTT_SIZE_4BPP);
        UpdateSpritePaletteWithWeather(paletteNum, FALSE);
    }
    if (ghost != NULL)
        ObjectEventSetGraphicsId(ghost, ghost->graphicsId);
    GHOST_LOG("friend %u: outfit %u (skin %u, colours %u %u)\n", slot, look[0], look[1], look[2], look[3]);
}

static u16 GhostGfx(u16 gfx)
{
    /* (test aid: WJPC_TANDEM_GHOST_GFX=N draws friends as graphics N) */
    static int sForce = -2;
    if (sForce == -2)
    {
        extern int atoi(const char *);
        const char *e = getenv("WJPC_TANDEM_GHOST_GFX");
        sForce = e != NULL ? atoi(e) : -1;
    }
    return sForce >= 0 ? (u16)sForce : gfx;
}

static void UpdateFriend(unsigned slot)
{
    TandemState st, here;
    struct ObjectEvent *ghost;

    PetFastPicture(slot);
    /* everything that came in, in order: new tiles to walk; the latest place kept */
    while (TandemNet_PopState(slot, &st))
    {
        bool8 moved = sLatest[slot].x != st.x || sLatest[slot].y != st.y || sLatest[slot].mapNum != st.mapNum
                   || sLatest[slot].mapGroup != st.mapGroup
                   || sLatest[slot].followerX != st.followerX || sLatest[slot].followerY != st.followerY;
        if (st.mapGroup != sLatest[slot].mapGroup || st.mapNum != sLatest[slot].mapNum || st.valid != sLatest[slot].valid)
            GHOST_LOG("friend %u: now on map %u.%u at %d,%d (valid %u; me on %u.%u)\n", slot, st.mapGroup, st.mapNum, st.x, st.y,
                      st.valid, gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum);
        sLatest[slot] = st;
        if (!PlaceOnMyMap(&st, &here))
            continue;
        if (moved || sPendingLen[slot] == 0)
        {
            if (sPendingLen[slot] == GHOST_QUEUE)
            {
                memmove(&sPending[slot][0], &sPending[slot][1], sizeof(TandemState) * (GHOST_QUEUE - 1));
                sPendingLen[slot]--;
            }
            sPending[slot][sPendingLen[slot]++] = st;
        }
        else
            sPending[slot][sPendingLen[slot] - 1] = st;   /* (the same tile: only its facing or look changed) */
    }
    /* (gone through a door, to another town, out of the game's world beside mine: off my screen) */
    if (!PlaceOnMyMap(&sLatest[slot], &here))
    {
        RemoveGhost(slot);
        return;
    }
    ghost = FindGhost(slot);
    if (ghost == NULL)
    {
        u8 id;

        /* (not made outside the people's area - and when the game removed it there, its Pokemon goes too) */
        sPendingLen[slot] = 0;
        if (!InPeopleView(here.x, here.y))
        {
            static u32 sNotInView;
            if (++sNotInView % 120 == 1)
                GHOST_LOG("friend %u: at %d,%d - outside the people's area round me (%d,%d)\n", slot, here.x, here.y,
                          gSaveBlock1Ptr->pos.x, gSaveBlock1Ptr->pos.y);
            RemovePet(slot);
            return;
        }
        UpdateFriendLook(slot, &here, NULL);
        id = SpawnGhost(FriendGfxId(slot, GhostGfx(here.gfx)), TANDEM_GHOST_LOCALID(slot), here.x, here.y, here.elevation);
        if (id >= OBJECT_EVENTS_COUNT)
            return;
        ghost = &gObjectEvents[id];
        GHOST_LOG("friend %u: drawn at %d,%d in slot %u (gfx %u, map %u.%u)\n", slot, here.x, here.y, id, here.gfx,
                  here.mapGroup, here.mapNum);
        ObjectEventTurn(ghost, here.facing >= DIR_SOUTH && here.facing <= DIR_EAST ? here.facing : DIR_SOUTH);
        RemovePet(slot);
        UpdatePet(slot, &here, TRUE);
        return;
    }
    {
        static u32 sTick;
        if (++sTick % 60 == 0)
            GHOST_LOG("friend %u: at %d,%d active %d invisible %d offscreen %d sprite %u spr.invisible %d gfx %u\n", slot,
                      ghost->currentCoords.x, ghost->currentCoords.y, ghost->active, ghost->invisible, ghost->offScreen,
                      ghost->spriteId, gSprites[ghost->spriteId].invisible, ghost->graphicsId);
    }
    UpdateFriendLook(slot, &here, ghost);
    if (ghost->graphicsId != FriendGfxId(slot, GhostGfx(here.gfx)) && !ObjectEventIsMovementOverridden(ghost))
        ObjectEventSetGraphicsId(ghost, FriendGfxId(slot, GhostGfx(here.gfx)));
    /* (far behind: straight to the latest place) */
    if (sPendingLen[slot] > GHOST_CATCH_UP)
    {
        ObjectEventClearHeldMovement(ghost);
        MoveObjectEventToMapCoords(ghost, here.x, here.y);
        sPendingLen[slot] = 0;
        UpdatePet(slot, &here, TRUE);
        return;
    }
    /* (their Pokemon came out or went away - a Poke Ball, surfing - with no step) */
    if ((FindPet(slot) == NULL) != (here.followerGfx == 0) && sPendingLen[slot] == 0)
        UpdatePet(slot, &here, TRUE);
    if (ObjectEventIsMovementOverridden(ghost) && !ObjectEventClearHeldMovementIfFinished(ghost))
        return;   /* (still walking the last step) */
    if (sPendingLen[slot] > 0)
    {
        st = sPending[slot][0];
        memmove(&sPending[slot][0], &sPending[slot][1], sizeof(TandemState) * (GHOST_QUEUE - 1));
        sPendingLen[slot]--;
        /* (placed now, from where my map is now: I may have crossed a border since it came) */
        if (!PlaceOnMyMap(&st, &here))
            return;
        /* (behind them - they play faster than me, or my game was busy: catch up by walking faster, not by jumping) */
        if (sPendingLen[slot] >= 4)
            here.speed = 2;
        else if (sPendingLen[slot] >= 2 && here.speed == 0)
            here.speed = 3;
        StepGhost(ghost, here.x, here.y, here.facing, here.speed, here.elevation, FALSE);
        UpdatePet(slot, &here, FALSE);
    }
}

/* ── T4: player cards, and the menu on a friend ──────────────────────── */

extern const u8 Tandem_EventScript_Friend[];   /* data/scripts/tandem.inc */
static const u8 sText_YourFriend[] = _("your friend");

STATIC_ASSERT(sizeof(struct TrainerCard) <= TANDEM_CARD_MAX, TandemCardFits);

static u8 sTalkSlot;                    /* the friend last talked to */
static struct TrainerCard sTalkCard;    /* their card, as it was then */
static bool8 sViewingCard;              /* their card is on screen (cleared back in the overworld) */
static bool8 sCardOutfit;               /* ... with their outfit's picture in place of mine (put back then) */

/* my card (the one the game sends in a link), with my Hoenn badges in its spare byte - the card screen reads the
 * badges from the save, which on a friend's card would be mine */
static void SendMyCard(void)
{
    static u32 sTimer;
    struct TrainerCard card;
    u32 i;

    if (sTimer++ % 300 != 0)   /* (every 5 seconds: the play time, money and the rest change) */
        return;
    memset(&card, 0, sizeof(card));
    TrainerCard_GenerateCardForLinkPlayer(&card);
    card.unused = 0;
    for (i = 0; i < NUM_BADGES; i++)
        if (FlagGet(FLAG_BADGE01_GET + i))
            card.unused |= 1 << i;
    TandemNet_SetMyCard(&card, sizeof(card));
}

const u8 *TandemOverworld_GhostScript(const struct ObjectEvent *objectEvent)
{
    u8 localId = objectEvent->localId;

    GHOST_LOG("A pressed on ghost local id %u\n", localId);

    if (localId < TANDEM_GHOST_LOCALID(0) || localId > TANDEM_GHOST_LOCALID(TANDEM_MAX_PLAYERS - 1))
        return NULL;   /* (their Pokemon: nothing to say) */
    sTalkSlot = localId - TANDEM_GHOST_LOCALID(0);
    return Tandem_EventScript_Friend;
}

u8 TandemOverworld_TalkSlot(void)
{
    return sTalkSlot;
}

void TandemOverworld_SetTalkSlot(u8 slot)
{
    sTalkSlot = slot;
}

void Tandem_BufferFriendName(void)
{
    if (TandemNet_GetCard(sTalkSlot, &sTalkCard, sizeof(sTalkCard)) == sizeof(sTalkCard))
    {
        StringCopy_PlayerName(gStringVar1, sTalkCard.playerName);
        gSpecialVar_0x8004 = TRUE;
    }
    else
    {
        StringCopy(gStringVar1, sText_YourFriend);
        gSpecialVar_0x8004 = FALSE;
    }
}

/* T6b: a friend's name (from their card), or "your friend" if it hasn't come */
void TandemOverworld_GetFriendName(u8 slot, u8 *dst)
{
    struct TrainerCard card;

    if (slot < TANDEM_MAX_PLAYERS && TandemNet_GetCard(slot, &card, sizeof(card)) == sizeof(card))
        StringCopy_PlayerName(dst, card.playerName);
    else
        StringCopy(dst, sText_YourFriend);
}

/* T6b: the friend is "on my screen" (Brennan 2026-11-27: same map or the one across the border, close enough to see
 * each other): where they last were, placed on my map (FriendMapShift), inside the area the game draws people in round
 * me (InPeopleView - the PC's wide and 3D views) */
bool8 TandemOverworld_FriendOnScreen(u8 slot)
{
    TandemState here;

    if (slot >= TANDEM_MAX_PLAYERS || !TandemNet_SlotConnected(slot) || !PlaceOnMyMap(&sLatest[slot], &here))
        return FALSE;
    return InPeopleView(here.x, here.y);
}

/* the game's link card screen (ShowTrainerCardInLink, as the Cable Club shows a partner's), from the card kept above */
void Tandem_ShowFriendCard(void)
{
    gTrainerCards[sTalkSlot] = sTalkCard;
    gLinkPlayers[sTalkSlot].language = GAME_LANGUAGE;
    sViewingCard = TRUE;
    if (sLatest[sTalkSlot].outfit < WJ_OUTFIT_COUNT)
    {
        WJ_OutfitShowFriendFront(sLatest[sTalkSlot].outfit, sLatest[sTalkSlot].outfitSkin, sLatest[sTalkSlot].outfitColour1,
                                 sLatest[sTalkSlot].outfitColour2);
        sCardOutfit = TRUE;
    }
    ShowTrainerCardInLink(sTalkSlot, CB2_ReturnToFieldContinueScriptPlayMapMusic);
}

/* a friend's outfit (outfit, skin, colour 1, colour 2) as they last sent it - for their picture in a battle with them
   (Brennan 2026-11-28 20:07: "friends sprite does not reflect what he has chosen for his costume"). FALSE when we have
   nothing from them or they wear no outfit. */
bool8 TandemOverworld_FriendOutfit(u8 slot, u8 *look)
{
    if (slot >= TANDEM_MAX_PLAYERS || !sLatest[slot].valid || sLatest[slot].outfit >= WJ_OUTFIT_COUNT)
        return FALSE;
    look[0] = sLatest[slot].outfit;
    look[1] = sLatest[slot].outfitSkin;
    look[2] = sLatest[slot].outfitColour1;
    look[3] = sLatest[slot].outfitColour2;
    return TRUE;
}

bool8 TandemOverworld_ViewingFriendCard(void)
{
    return sViewingCard;
}

bool8 TandemOverworld_FriendCardOutfit(void)
{
    return sViewingCard && sCardOutfit;
}

bool8 TandemOverworld_FriendCardBadges(u8 *badgeCount)
{
    u32 i;

    if (!sViewingCard)
        return FALSE;
    for (i = 0; i < NUM_BADGES; i++)
        badgeCount[i] = (sTalkCard.unused >> i) & 1;
    return TRUE;
}

void TandemOverworld_Update(void)
{
    unsigned slot;

    {
        /* (test aid: WJPC_TANDEM_TEST_OUTFIT=outfit,skin,colour1,colour2 puts that outfit on, as the Outfit Case would) */
        static bool8 sTestOutfitDone;
        if (!sTestOutfitDone)
        {
            extern int sscanf(const char *, const char *, ...);
            const char *e = getenv("WJPC_TANDEM_TEST_OUTFIT");
            int o, sk, c1, c2;
            sTestOutfitDone = TRUE;
            if (e != NULL && sscanf(e, "%d,%d,%d,%d", &o, &sk, &c1, &c2) == 4 && o >= 0 && o < WJ_OUTFIT_COUNT)
            {
                gSaveBlock3Ptr->wjOutfitMagic = 0xA8;   /* (WJ_OUTFIT_MAGIC, wj_outfit.c) */
                gSaveBlock3Ptr->wjOutfit = o;
                gSaveBlock3Ptr->wjOutfitSkin = sk;
                gSaveBlock3Ptr->wjOutfitColour[0] = c1;
                gSaveBlock3Ptr->wjOutfitColour[1] = c2;
                WJ_OutfitRefresh();
                ObjectEventSetGraphicsId(&gObjectEvents[gPlayerAvatar.objectEventId], gObjectEvents[gPlayerAvatar.objectEventId].graphicsId);
            }
        }
    }
    sViewingCard = FALSE;   /* (back in the overworld: no friend's card on screen) */
    if (sCardOutfit)
    {
        sCardOutfit = FALSE;
        WJ_OutfitRefresh();   /* (my outfit's picture back) */
    }
    if (!TandemNet_Active())
        return;
    SendMyPlace();
    SendMyCard();
    TandemLink_OverworldUpdate();   /* (T5: a friend asking to trade) */
    for (slot = 0; slot < TANDEM_MAX_PLAYERS; slot++)
    {
        if (slot == TandemNet_MySlot())
            continue;
        if (!TandemNet_SlotConnected(slot))
        {
            if (sLatest[slot].valid)
            {
                RemoveGhost(slot);
                memset(&sLatest[slot], 0, sizeof(sLatest[slot]));
                memset(sFriendLook[slot], 0, sizeof(sFriendLook[slot]));
            }
            continue;
        }
        UpdateFriend(slot);
    }
}

bool8 TandemOverworld_IsGhost(const struct ObjectEvent *objectEvent)
{
    return TANDEM_IS_GHOST_LOCALID(objectEvent->localId);
}
