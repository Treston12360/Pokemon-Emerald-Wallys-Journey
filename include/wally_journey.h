#ifndef GUARD_WALLY_JOURNEY_H
#define GUARD_WALLY_JOURNEY_H
#include "global.h"
#include "palette.h"
void WallyJourney_Reset(void);
bool32 WallyJourney_HoldOnFrameScript(const u8 *script);
void WallyJourney_OnMapEntered(u8 mapGroup, u8 mapNum);
u16 WallyJourney_GetPeakBadges(void);
u16 WallyJourney_GetDiscoveredBiomes(void);
u16 WallyJourney_GetSuggestedAceLevel(void);
u16 WallyJourney_GetConfidence(void);
void WallyJourney_RecordRivalBattle(u8 playerWon);
u16 WallyJourney_GetWallyDefeats(void);
u16 WallyJourney_GetWallyVictories(void);
void WallyJourney_RecordObservedSpecies(u16 species);
u16 WallyJourney_GetLastObservedSpecies(void);
u16 WallyJourney_GetPreviousObservedSpecies(void);
bool8 WallyJourney_ShouldLeadWithMagneton(u16 primaryType,u16 secondaryType);
// Poké Ball-only rule: any other capture ball the player would receive becomes a Poké Ball.
bool32 WallyJourney_IsForbiddenBall(u16 itemId);
u16 WallyJourney_ConvertForbiddenBall(u16 itemId);
// Options-menu toggles (saved as event flags, so they persist through save/load).
bool32 WallyJourney_IsExpAllMode(void);
void WallyJourney_SyncExpItem(void);
void WallyJourney_SetupLeaderRematch(void);
void WallyJourney_ScaleLeaderParty(struct Pokemon *party, u16 trainerId);
void WallyJourney_ScaleImportantParty(struct Pokemon *party, u16 trainerId);
void WallyJourney_ScaleReporterParty(struct Pokemon *party, u16 trainerId);
bool32 WallyJourney_IsReporterTrainer(u16 trainerId);
bool32 WallyJourney_IsLeaderRematchTrainer(u16 trainerId);
bool32 WallyJourney_IsRepeatEliteFourBattle(u16 trainerId);
void WallyJourney_RecordLeaderPostgameWin(void);
bool8 WallyJourney_IsEliteFourRematchUnlocked(void);
void WallyJourney_RecordCatch(u16 species);
void WallyJourney_RecordWildEncounterShinies(void);
u32 WallyJourney_GetShinySeenSpecies(u16 *out, u32 max);
bool32 WallyJourney_NuzlockeOn(void);
void WallyJourney_NuzlockeRouteEncounter(void);
u32 WallyJourney_NuzlockeCatchBlock(void);
bool32 WallyJourney_NuzlockeKeepsFainted(struct Pokemon *mon);
bool32 WallyJourney_NuzlockeKeepsBoxMonFainted(struct BoxPokemon *boxMon);
void WallyJourney_NuzlockeCheckRunOver(void);

enum
{
    WJ_NUZLOCKE_CATCH_OK,
    WJ_NUZLOCKE_CATCH_AREA_USED, // this area's one catch is already used up
    WJ_NUZLOCKE_CATCH_DUPE,      // already caught this species (dupes clause: the area stays open)
};
void WallyJourney_SetFormSeen(u16 species);
void WallyJourney_SanitizeParty(void);
void WallyJourney_ResetEVsForStatPoints(void);
void WallyJourney_GrantStarterStones(void);
bool32 WallyJourney_FormSeen(u16 species);
struct Pokemon;
u32 WallyJourney_CatchCombo(u16 species);
u32 WallyJourney_CatchComboShinyRolls(u16 species);
u32 WallyJourney_CatchComboWeight(u16 species, u32 weight);
void WallyJourney_ApplyCatchComboIVs(struct Pokemon *mon);
extern u16 gWJShinyRollSpecies;
u32 WallyJourney_HiddenAbilityChance(u16 species);
bool32 WallyJourney_ZMovesEnabled(void);
void WallyJourney_GiveWildRayquazaDragonAscent(void);
// Seasons: 48 real hours each, spring -> summer -> autumn -> winter (RTC).
enum WallySeason { WALLY_SEASON_SPRING, WALLY_SEASON_SUMMER, WALLY_SEASON_AUTUMN, WALLY_SEASON_WINTER };
enum WallySeason WallyJourney_GetSeason(void);
struct BlendSettings WallyJourney_GetSeasonDayBlend(void);
u32 WallyJourney_SeasonalWeather(u32 weather);
void WallyJourney_UpdateLiveWeather(void);
bool32 WallyJourney_TryRegionalCoordWeather(u32 coordWeather);
void WallyJourney_TrySeasonNotice(void);
void WallyJourney_UpdateFallingLeaves(void);
bool32 WallyJourney_IsHiddenItemWaitingForBracelet(u16 item);
void WallyJourney_UpdateMegaStoneSparkles(void);
void WallyJourney_ApplySeasonalFoliage(u32 palStart, u32 palCount, bool32 alsoFaded, bool32 isPrimary);
void WallyJourney_SeasonalGrassSpritePalette(u32 spritePalSlot);
#ifdef PORTABLE
// PC 3D (DLX-17): the season recolouring for a whole tileset palette table (the 3D view bakes its
// textures from the tilesets), and a key that changes whenever that recolouring would.
u32 WallyJourney_FoliageKey(void);
void WallyJourney_SeasonalTilesetPalettes(const u16 *src, u16 *dst, bool32 isPrimary);
u16 WallyJourney_SeasonalColorNow(u16 color); // the formula alone (tilesets other than General)
#endif
bool32 WallyJourney_PrimaryFoliageStale(void);
struct ObjectEventTemplate;
bool32 WallyJourney_IsNpcAway(const struct ObjectEventTemplate *template);
bool32 WallyJourney_GetForecast(u32 mapSec, u8 *now, u8 *later);
void WallyJourney_PickContestPrize(void);
void WallyJourney_PickFrontierGimmickItem(void);
s32 WallyJourney_AdjustCatchRate(u32 species, s32 catchRate);
void WallyJourney_SetupTitanBattle(void);
#define WALLY_OW_SPEED_COUNT 3      // 1x, 2x, 4x
#define WALLY_BATTLE_SPEED_COUNT 4  // 1x, 2x, 3x, 4x
u32 WallyJourney_GetOverworldSpeed(void);
u32 WallyJourney_GetBattleSpeed(void);
void WallyJourney_SetSpeeds(u32 overworld, u32 battle);
u32 WallyJourney_OverworldExtraIterations(void);
u32 WallyJourney_BattleExtraIterations(void);
u16 WallyJourney_GetPartyMonLevel(void);

// Options → graphics: New (Wally's Journey) or Classic (Emerald) per feature.
enum
{
    WJGFX_3D_BACKGROUNDS,
    WJGFX_BATTLE_SCREEN,
    WJGFX_SUMMARY,
    WJGFX_PARTY,
    WJGFX_BAG,
    WJGFX_PC,
    WJGFX_TEXT_BOX,
    WJGFX_START_MENU,
    WJGFX_MAIN_MENU,
    WJGFX_POKEDEX,
    WJGFX_DITTO,
    WJGFX_POKEMON_SPRITES, // Project Prism: set = Black-White (Pokemon Showdown's), clear = Now (the game's own)
    WJGFX_COUNT
};
bool32 WJ_ClassicGfx(u32 feature);
u32 WJ_GetClassicGfxMask(void);
void WJ_SetClassicGfxMask(u32 mask);

#endif
