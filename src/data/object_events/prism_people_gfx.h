// Project Prism P5 (Brennan 2026-12-03, day-7 question 2 "B": "Use the Black 2/White 2 look-alikes where one exists"):
// other people as their Black 2/White 2 look-alikes (The Spriters Resource's B2W2 Overworld Entities sheet), 32x32
// frames in the game's order, drawn in full colour by ENG-SPRITES (stand-ins in each person's own palette).
// Made by tools/prism/people_ow.py - do not edit. Only with the Black-White option (Prism_OwOn). PC build only.
// Included by src/event_object_movement.c after prism_ow_gfx.h.

static const u32 sPrismPeoplePic_Hiker[] = INCGFX_U32("graphics/prism/ow/game/people/Hiker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Hiker[] = {overworld_ascending_frames(sPrismPeoplePic_Hiker, 4, 4)};
static const u32 sPrismPeoplePic_HikerFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/HikerFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_HikerFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_HikerFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Sailor[] = INCGFX_U32("graphics/prism/ow/game/people/Sailor.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Sailor[] = {overworld_ascending_frames(sPrismPeoplePic_Sailor, 4, 4)};
static const u32 sPrismPeoplePic_SailorFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/SailorFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SailorFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_SailorFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Scientist1[] = INCGFX_U32("graphics/prism/ow/game/people/Scientist1.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Scientist1[] = {overworld_ascending_frames(sPrismPeoplePic_Scientist1, 4, 4)};
static const u32 sPrismPeoplePic_Scientist2[] = INCGFX_U32("graphics/prism/ow/game/people/Scientist2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Scientist2[] = {overworld_ascending_frames(sPrismPeoplePic_Scientist2, 4, 4)};
static const u32 sPrismPeoplePic_Scientist[] = INCGFX_U32("graphics/prism/ow/game/people/Scientist.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Scientist[] = {overworld_ascending_frames(sPrismPeoplePic_Scientist, 4, 4)};
static const u32 sPrismPeoplePic_Gentleman[] = INCGFX_U32("graphics/prism/ow/game/people/Gentleman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Gentleman[] = {overworld_ascending_frames(sPrismPeoplePic_Gentleman, 4, 4)};
static const u32 sPrismPeoplePic_GentlemanFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/GentlemanFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GentlemanFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_GentlemanFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Policeman[] = INCGFX_U32("graphics/prism/ow/game/people/Policeman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Policeman[] = {overworld_ascending_frames(sPrismPeoplePic_Policeman, 4, 4)};
static const u32 sPrismPeoplePic_BlackBelt[] = INCGFX_U32("graphics/prism/ow/game/people/BlackBelt.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BlackBelt[] = {overworld_ascending_frames(sPrismPeoplePic_BlackBelt, 4, 4)};
static const u32 sPrismPeoplePic_BlackBeltFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/BlackBeltFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BlackBeltFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_BlackBeltFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Cook[] = INCGFX_U32("graphics/prism/ow/game/people/Cook.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Cook[] = {overworld_ascending_frames(sPrismPeoplePic_Cook, 4, 4)};
static const u32 sPrismPeoplePic_Chef[] = INCGFX_U32("graphics/prism/ow/game/people/Chef.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Chef[] = {overworld_ascending_frames(sPrismPeoplePic_Chef, 4, 4)};
static const u32 sPrismPeoplePic_WorkerM[] = INCGFX_U32("graphics/prism/ow/game/people/WorkerM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_WorkerM[] = {overworld_ascending_frames(sPrismPeoplePic_WorkerM, 4, 4)};
static const u32 sPrismPeoplePic_Clerk[] = INCGFX_U32("graphics/prism/ow/game/people/Clerk.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Clerk[] = {overworld_ascending_frames(sPrismPeoplePic_Clerk, 4, 4)};
static const u32 sPrismPeoplePic_MartEmployee[] = INCGFX_U32("graphics/prism/ow/game/people/MartEmployee.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MartEmployee[] = {overworld_ascending_frames(sPrismPeoplePic_MartEmployee, 4, 4)};
static const u32 sPrismPeoplePic_OldMan[] = INCGFX_U32("graphics/prism/ow/game/people/OldMan.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_OldMan[] = {overworld_ascending_frames(sPrismPeoplePic_OldMan, 4, 4)};
static const u32 sPrismPeoplePic_OldMan1[] = INCGFX_U32("graphics/prism/ow/game/people/OldMan1.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_OldMan1[] = {overworld_ascending_frames(sPrismPeoplePic_OldMan1, 4, 4)};
static const u32 sPrismPeoplePic_OldMan2[] = INCGFX_U32("graphics/prism/ow/game/people/OldMan2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_OldMan2[] = {overworld_ascending_frames(sPrismPeoplePic_OldMan2, 4, 4)};
static const u32 sPrismPeoplePic_OldWoman[] = INCGFX_U32("graphics/prism/ow/game/people/OldWoman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_OldWoman[] = {overworld_ascending_frames(sPrismPeoplePic_OldWoman, 4, 4)};
static const u32 sPrismPeoplePic_OldWomanFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/OldWomanFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_OldWomanFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_OldWomanFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Youngster[] = INCGFX_U32("graphics/prism/ow/game/people/Youngster.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Youngster[] = {overworld_ascending_frames(sPrismPeoplePic_Youngster, 4, 4)};
static const u32 sPrismPeoplePic_YoungsterFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/YoungsterFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_YoungsterFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_YoungsterFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Lass[] = INCGFX_U32("graphics/prism/ow/game/people/Lass.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Lass[] = {overworld_ascending_frames(sPrismPeoplePic_Lass, 4, 4)};
static const u32 sPrismPeoplePic_LassFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/LassFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LassFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_LassFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Beauty[] = INCGFX_U32("graphics/prism/ow/game/people/Beauty.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Beauty[] = {overworld_ascending_frames(sPrismPeoplePic_Beauty, 4, 4)};
static const u32 sPrismPeoplePic_BeautyFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/BeautyFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BeautyFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_BeautyFrlg, 4, 4)};
static const u32 sPrismPeoplePic_LittleBoy[] = INCGFX_U32("graphics/prism/ow/game/people/LittleBoy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LittleBoy[] = {overworld_ascending_frames(sPrismPeoplePic_LittleBoy, 4, 4)};
static const u32 sPrismPeoplePic_LittleBoyFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/LittleBoyFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LittleBoyFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_LittleBoyFrlg, 4, 4)};
static const u32 sPrismPeoplePic_LittleGirl[] = INCGFX_U32("graphics/prism/ow/game/people/LittleGirl.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LittleGirl[] = {overworld_ascending_frames(sPrismPeoplePic_LittleGirl, 4, 4)};
static const u32 sPrismPeoplePic_LittleGirlFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/LittleGirlFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LittleGirlFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_LittleGirlFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Nurse[] = INCGFX_U32("graphics/prism/ow/game/people/Nurse.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Nurse[] = {overworld_ascending_frames(sPrismPeoplePic_Nurse, 4, 4)};
static const u32 sPrismPeoplePic_NurseFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/NurseFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_NurseFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_NurseFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Steven[] = INCGFX_U32("graphics/prism/ow/game/people/Steven.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Steven[] = {overworld_ascending_frames(sPrismPeoplePic_Steven, 4, 4)};
static const u32 sPrismPeoplePic_SwimmerM[] = INCGFX_U32("graphics/prism/ow/game/people/SwimmerM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SwimmerM[] = {overworld_ascending_frames(sPrismPeoplePic_SwimmerM, 4, 4)};
static const u32 sPrismPeoplePic_SwimmerF[] = INCGFX_U32("graphics/prism/ow/game/people/SwimmerF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SwimmerF[] = {overworld_ascending_frames(sPrismPeoplePic_SwimmerF, 4, 4)};
static const u32 sPrismPeoplePic_SwimmerMWater[] = INCGFX_U32("graphics/prism/ow/game/people/SwimmerMWater.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SwimmerMWater[] = {overworld_ascending_frames(sPrismPeoplePic_SwimmerMWater, 4, 4)};
static const u32 sPrismPeoplePic_SwimmerFWater[] = INCGFX_U32("graphics/prism/ow/game/people/SwimmerFWater.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SwimmerFWater[] = {overworld_ascending_frames(sPrismPeoplePic_SwimmerFWater, 4, 4)};
static const u32 sPrismPeoplePic_CyclingTriathleteM[] = INCGFX_U32("graphics/prism/ow/game/people/CyclingTriathleteM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_CyclingTriathleteM[] = {overworld_ascending_frames(sPrismPeoplePic_CyclingTriathleteM, 4, 4)};
static const u32 sPrismPeoplePic_CyclingTriathleteF[] = INCGFX_U32("graphics/prism/ow/game/people/CyclingTriathleteF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_CyclingTriathleteF[] = {overworld_ascending_frames(sPrismPeoplePic_CyclingTriathleteF, 4, 4)};
static const u32 sPrismPeoplePic_Biker[] = INCGFX_U32("graphics/prism/ow/game/people/Biker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Biker[] = {overworld_ascending_frames(sPrismPeoplePic_Biker, 4, 4)};
static const u32 sPrismPeoplePic_Twin[] = INCGFX_U32("graphics/prism/ow/game/people/Twin.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Twin[] = {overworld_ascending_frames(sPrismPeoplePic_Twin, 4, 4)};

struct PrismPeopleSet
{
    const struct ObjectEventGraphicsInfo *own;
    const struct SpriteFrameImage *images;
    const union AnimCmd *const *anims; // NULL: the person's own
};

static const struct PrismPeopleSet sPrismPeople[] = {
    {&gObjectEventGraphicsInfo_Hiker, sPrismPeopleTable_Hiker, NULL},
    {&gObjectEventGraphicsInfo_HikerFrlg, sPrismPeopleTable_HikerFrlg, NULL},
    {&gObjectEventGraphicsInfo_Sailor, sPrismPeopleTable_Sailor, NULL},
    {&gObjectEventGraphicsInfo_SailorFrlg, sPrismPeopleTable_SailorFrlg, NULL},
    {&gObjectEventGraphicsInfo_Scientist1, sPrismPeopleTable_Scientist1, NULL},
    {&gObjectEventGraphicsInfo_Scientist2, sPrismPeopleTable_Scientist2, NULL},
    {&gObjectEventGraphicsInfo_Scientist, sPrismPeopleTable_Scientist, NULL},
    {&gObjectEventGraphicsInfo_Gentleman, sPrismPeopleTable_Gentleman, NULL},
    {&gObjectEventGraphicsInfo_GentlemanFrlg, sPrismPeopleTable_GentlemanFrlg, NULL},
    {&gObjectEventGraphicsInfo_Policeman, sPrismPeopleTable_Policeman, NULL},
    {&gObjectEventGraphicsInfo_BlackBelt, sPrismPeopleTable_BlackBelt, NULL},
    {&gObjectEventGraphicsInfo_BlackBeltFrlg, sPrismPeopleTable_BlackBeltFrlg, NULL},
    {&gObjectEventGraphicsInfo_Cook, sPrismPeopleTable_Cook, NULL},
    {&gObjectEventGraphicsInfo_Chef, sPrismPeopleTable_Chef, NULL},
    {&gObjectEventGraphicsInfo_WorkerM, sPrismPeopleTable_WorkerM, NULL},
    {&gObjectEventGraphicsInfo_Clerk, sPrismPeopleTable_Clerk, NULL},
    {&gObjectEventGraphicsInfo_MartEmployee, sPrismPeopleTable_MartEmployee, NULL},
    {&gObjectEventGraphicsInfo_OldMan, sPrismPeopleTable_OldMan, NULL},
    {&gObjectEventGraphicsInfo_OldMan1, sPrismPeopleTable_OldMan1, NULL},
    {&gObjectEventGraphicsInfo_OldMan2, sPrismPeopleTable_OldMan2, NULL},
    {&gObjectEventGraphicsInfo_OldWoman, sPrismPeopleTable_OldWoman, NULL},
    {&gObjectEventGraphicsInfo_OldWomanFrlg, sPrismPeopleTable_OldWomanFrlg, NULL},
    {&gObjectEventGraphicsInfo_Youngster, sPrismPeopleTable_Youngster, NULL},
    {&gObjectEventGraphicsInfo_YoungsterFrlg, sPrismPeopleTable_YoungsterFrlg, NULL},
    {&gObjectEventGraphicsInfo_Lass, sPrismPeopleTable_Lass, NULL},
    {&gObjectEventGraphicsInfo_LassFrlg, sPrismPeopleTable_LassFrlg, NULL},
    {&gObjectEventGraphicsInfo_Beauty, sPrismPeopleTable_Beauty, NULL},
    {&gObjectEventGraphicsInfo_BeautyFrlg, sPrismPeopleTable_BeautyFrlg, NULL},
    {&gObjectEventGraphicsInfo_LittleBoy, sPrismPeopleTable_LittleBoy, NULL},
    {&gObjectEventGraphicsInfo_LittleBoyFrlg, sPrismPeopleTable_LittleBoyFrlg, NULL},
    {&gObjectEventGraphicsInfo_LittleGirl, sPrismPeopleTable_LittleGirl, NULL},
    {&gObjectEventGraphicsInfo_LittleGirlFrlg, sPrismPeopleTable_LittleGirlFrlg, NULL},
    {&gObjectEventGraphicsInfo_Nurse, sPrismPeopleTable_Nurse, NULL},
    {&gObjectEventGraphicsInfo_NurseFrlg, sPrismPeopleTable_NurseFrlg, NULL},
    {&gObjectEventGraphicsInfo_Steven, sPrismPeopleTable_Steven, NULL},
    {&gObjectEventGraphicsInfo_SwimmerM, sPrismPeopleTable_SwimmerM, NULL},
    {&gObjectEventGraphicsInfo_SwimmerF, sPrismPeopleTable_SwimmerF, NULL},
    {&gObjectEventGraphicsInfo_SwimmerMWater, sPrismPeopleTable_SwimmerMWater, NULL},
    {&gObjectEventGraphicsInfo_SwimmerFWater, sPrismPeopleTable_SwimmerFWater, NULL},
    {&gObjectEventGraphicsInfo_CyclingTriathleteM, sPrismPeopleTable_CyclingTriathleteM, sAnimTable_Standard},
    {&gObjectEventGraphicsInfo_CyclingTriathleteF, sPrismPeopleTable_CyclingTriathleteF, sAnimTable_Standard},
    {&gObjectEventGraphicsInfo_Biker, sPrismPeopleTable_Biker, NULL},
    {&gObjectEventGraphicsInfo_Twin, sPrismPeopleTable_Twin, NULL},
};

// the person's own graphics info with the Black 2/White 2 frames (32x32), made once
static struct ObjectEventGraphicsInfo sPrismPeopleInfo[ARRAY_COUNT(sPrismPeople)];
static bool8 sPrismPeopleReady[ARRAY_COUNT(sPrismPeople)];

static const struct ObjectEventGraphicsInfo *Prism_PeopleGfxInfo(const struct ObjectEventGraphicsInfo *own)
{
    extern bool32 Prism_OwOn(void);
    if (own == NULL || !Prism_OwOn())
        return NULL;
    for (u32 i = 0; i < ARRAY_COUNT(sPrismPeople); i++)
    {
        if (sPrismPeople[i].own != own)
            continue;
        if (!sPrismPeopleReady[i])
        {
            sPrismPeopleInfo[i] = *own;
            sPrismPeopleInfo[i].size = 512;
            sPrismPeopleInfo[i].width = 32;
            sPrismPeopleInfo[i].height = 32;
            sPrismPeopleInfo[i].oam = &gObjectEventBaseOam_32x32;
            sPrismPeopleInfo[i].subspriteTables = sOamTables_32x32;
            sPrismPeopleInfo[i].images = sPrismPeople[i].images;
            sPrismPeopleInfo[i].compressed = FALSE;
            if (sPrismPeople[i].anims != NULL)
                sPrismPeopleInfo[i].anims = sPrismPeople[i].anims;
            sPrismPeopleReady[i] = TRUE;
        }
        return &sPrismPeopleInfo[i];
    }
    return NULL;
}
