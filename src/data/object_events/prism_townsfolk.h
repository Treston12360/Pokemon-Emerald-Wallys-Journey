// Project Prism (Brennan 2026-12-11 19:29, Project Prism - Change 4): townspeople who share the Maniac / FireRed
// Poke Maniac sprite, each with the Black-White sprite he checked. Made by tools/prism/people_ow.py - do not edit.
// Included by src/event_object_movement.c after prism_people_gfx.h. PC build only.

#define PRISM_GFX_TOWN_ARTIST 0xD10
#define PRISM_GFX_TOWN_BACKERSM 0xD11
#define PRISM_GFX_TOWN_BACKERSM2 0xD12
#define PRISM_GFX_TOWN_BACKPACKERM 0xD13
#define PRISM_GFX_TOWN_BLUE_SHIRT_MAN 0xD14
#define PRISM_GFX_TOWN_BREEDERM 0xD15
#define PRISM_GFX_TOWN_BURGLAR 0xD16
#define PRISM_GFX_TOWN_DANCER 0xD17
#define PRISM_GFX_TOWN_DOCTOR 0xD18
#define PRISM_GFX_TOWN_DOCTOR_KANTO 0xD19
#define PRISM_GFX_TOWN_GENTLEMAN 0xD1A
#define PRISM_GFX_TOWN_HARLEQUIN 0xD1B
#define PRISM_GFX_TOWN_HIKER 0xD1C
#define PRISM_GFX_TOWN_HOOPSTER 0xD1D
#define PRISM_GFX_TOWN_INFIELDER 0xD1E
#define PRISM_GFX_TOWN_NPC11 0xD1F
#define PRISM_GFX_TOWN_NPC13 0xD20
#define PRISM_GFX_TOWN_NPC15 0xD21
#define PRISM_GFX_TOWN_NPC18 0xD22
#define PRISM_GFX_TOWN_NPC23 0xD23
#define PRISM_GFX_TOWN_NPC31 0xD24
#define PRISM_GFX_TOWN_NPC38 0xD25
#define PRISM_GFX_TOWN_PILOT 0xD26
#define PRISM_GFX_TOWN_POKE_FANM2 0xD27
#define PRISM_GFX_TOWN_RANGERM 0xD28
#define PRISM_GFX_TOWN_SCIENTISTM 0xD29
#define PRISM_GFX_TOWN_VETERANM 0xD2A
#define PRISM_GFX_TOWN_WORKER 0xD2B

static const struct { u16 id, shares; struct ObjectEventGraphicsInfo *copy; } sPrismOwnTown[] = {
    {0xD10, OBJ_EVENT_GFX_POKE_MANIAC_FRLG, &sPrismOwn_TownArtist},
    {0xD11, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownBackersM},
    {0xD12, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownBackersM2},
    {0xD13, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownBackpackerM},
    {0xD14, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownBlueShirtMan},
    {0xD15, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownBreederM},
    {0xD16, OBJ_EVENT_GFX_POKE_MANIAC_FRLG, &sPrismOwn_TownBurglar},
    {0xD17, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownDancer},
    {0xD18, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownDoctor},
    {0xD19, OBJ_EVENT_GFX_POKE_MANIAC_FRLG, &sPrismOwn_TownDoctorKanto},
    {0xD1A, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownGentleman},
    {0xD1B, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownHarlequin},
    {0xD1C, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownHiker},
    {0xD1D, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownHoopster},
    {0xD1E, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownInfielder},
    {0xD1F, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownNpc11},
    {0xD20, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownNpc13},
    {0xD21, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownNpc15},
    {0xD22, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownNpc18},
    {0xD23, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownNpc23},
    {0xD24, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownNpc31},
    {0xD25, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownNpc38},
    {0xD26, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownPilot},
    {0xD27, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownPokeFanM2},
    {0xD28, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownRangerM},
    {0xD29, OBJ_EVENT_GFX_POKE_MANIAC_FRLG, &sPrismOwn_TownScientistM},
    {0xD2A, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownVeteranM},
    {0xD2B, OBJ_EVENT_GFX_MANIAC, &sPrismOwn_TownWorker},
};

static const struct { u16 map; s16 x, y; u16 id; } sPrismTownsfolkAt[] = {
    {MAP_BATTLE_FRONTIER_BATTLE_DOME_LOBBY, 8, 14, 0xD11}, // 1 TownBackersM
    {MAP_BATTLE_FRONTIER_BATTLE_PALACE_LOBBY, 24, 5, 0xD27}, // 2 TownPokeFanM2
    {MAP_BATTLE_FRONTIER_LOUNGE2, 8, 4, 0xD13}, // 3 TownBackpackerM
    {MAP_BATTLE_FRONTIER_LOUNGE2, 10, 4, 0xD20}, // 4 TownNpc13
    {MAP_BATTLE_FRONTIER_LOUNGE2, 10, 3, 0xD23}, // 5 TownNpc23
    {MAP_BATTLE_FRONTIER_LOUNGE2, 10, 5, 0xD12}, // 6 TownBackersM2
    {MAP_BATTLE_FRONTIER_OUTSIDE_EAST, 42, 34, 0xD24}, // 7 TownNpc31
    {MAP_BATTLE_FRONTIER_OUTSIDE_EAST, 54, 31, 0xD22}, // 8 TownNpc18
    {MAP_BATTLE_FRONTIER_OUTSIDE_WEST, 13, 44, 0xD1E}, // 9 TownInfielder
    {MAP_BATTLE_FRONTIER_OUTSIDE_WEST, 14, 44, 0xD21}, // 10 TownNpc15
    {MAP_DEWFORD_TOWN_HALL, 8, 6, 0xD17}, // 11 TownDancer
    {MAP_FORTREE_CITY_HOUSE3, 0, 3, 0xD1C}, // 12 TownHiker
    {MAP_LILYCOVE_CITY_CONTEST_HALL, 14, 25, 0xD15}, // 13 TownBreederM
    {MAP_LILYCOVE_CITY_POKEMON_CENTER_1F, 11, 8, 0xD26}, // 14 TownPilot
    {MAP_MAUVILLE_CITY, 14, 11, 0xD1F}, // 15 TownNpc11
    {MAP_MAUVILLE_CITY_GAME_CORNER, 9, 8, 0xD2A}, // 16 TownVeteranM
    {MAP_OLDALE_TOWN, 8, 9, 0xD28}, // 17 TownRangerM
    {MAP_ROUTE114_FOSSIL_MANIACS_TUNNEL, 5, 3, 0xD2B}, // 18 TownWorker
    {MAP_ROUTE116, 74, 13, 0xD14}, // 19 TownBlueShirtMan
    {MAP_SS_TIDAL_ROOMS, 28, 5, 0xD1B}, // 20 TownHarlequin
    {MAP_SLATEPORT_CITY, 8, 24, 0xD1D}, // 21 TownHoopster
    {MAP_SLATEPORT_CITY_OCEANIC_MUSEUM_1F, 10, 2, 0xD25}, // 22 TownNpc38
    {MAP_SOOTOPOLIS_CITY, 17, 44, 0xD1A}, // 23 TownGentleman
    {MAP_SOOTOPOLIS_CITY_HOUSE5, 3, 3, 0xD18}, // 24 TownDoctor
    {MAP_CELADON_CITY_CONDOMINIUMS_3F, 4, 10, 0xD10}, // 26 TownArtist
    {MAP_CINNABAR_ISLAND_POKEMON_LAB_RESEARCH_ROOM, 5, 4, 0xD19}, // 27 TownDoctorKanto
    {MAP_TWO_ISLAND, 27, 6, 0xD29}, // 28 TownScientistM
};
