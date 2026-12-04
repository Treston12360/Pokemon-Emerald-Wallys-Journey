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

struct PrismPeopleSet
{
    const struct ObjectEventGraphicsInfo *own;
    const struct SpriteFrameImage *images;
};

static const struct PrismPeopleSet sPrismPeople[] = {
    {&gObjectEventGraphicsInfo_Hiker, sPrismPeopleTable_Hiker},
    {&gObjectEventGraphicsInfo_HikerFrlg, sPrismPeopleTable_HikerFrlg},
    {&gObjectEventGraphicsInfo_Sailor, sPrismPeopleTable_Sailor},
    {&gObjectEventGraphicsInfo_SailorFrlg, sPrismPeopleTable_SailorFrlg},
    {&gObjectEventGraphicsInfo_Scientist1, sPrismPeopleTable_Scientist1},
    {&gObjectEventGraphicsInfo_Scientist2, sPrismPeopleTable_Scientist2},
    {&gObjectEventGraphicsInfo_Scientist, sPrismPeopleTable_Scientist},
    {&gObjectEventGraphicsInfo_Gentleman, sPrismPeopleTable_Gentleman},
    {&gObjectEventGraphicsInfo_GentlemanFrlg, sPrismPeopleTable_GentlemanFrlg},
    {&gObjectEventGraphicsInfo_Policeman, sPrismPeopleTable_Policeman},
    {&gObjectEventGraphicsInfo_BlackBelt, sPrismPeopleTable_BlackBelt},
    {&gObjectEventGraphicsInfo_BlackBeltFrlg, sPrismPeopleTable_BlackBeltFrlg},
    {&gObjectEventGraphicsInfo_Cook, sPrismPeopleTable_Cook},
    {&gObjectEventGraphicsInfo_Chef, sPrismPeopleTable_Chef},
    {&gObjectEventGraphicsInfo_WorkerM, sPrismPeopleTable_WorkerM},
    {&gObjectEventGraphicsInfo_Clerk, sPrismPeopleTable_Clerk},
    {&gObjectEventGraphicsInfo_MartEmployee, sPrismPeopleTable_MartEmployee},
    {&gObjectEventGraphicsInfo_OldMan, sPrismPeopleTable_OldMan},
    {&gObjectEventGraphicsInfo_OldMan1, sPrismPeopleTable_OldMan1},
    {&gObjectEventGraphicsInfo_OldMan2, sPrismPeopleTable_OldMan2},
    {&gObjectEventGraphicsInfo_OldWoman, sPrismPeopleTable_OldWoman},
    {&gObjectEventGraphicsInfo_OldWomanFrlg, sPrismPeopleTable_OldWomanFrlg},
    {&gObjectEventGraphicsInfo_Youngster, sPrismPeopleTable_Youngster},
    {&gObjectEventGraphicsInfo_YoungsterFrlg, sPrismPeopleTable_YoungsterFrlg},
    {&gObjectEventGraphicsInfo_Lass, sPrismPeopleTable_Lass},
    {&gObjectEventGraphicsInfo_LassFrlg, sPrismPeopleTable_LassFrlg},
    {&gObjectEventGraphicsInfo_Beauty, sPrismPeopleTable_Beauty},
    {&gObjectEventGraphicsInfo_BeautyFrlg, sPrismPeopleTable_BeautyFrlg},
    {&gObjectEventGraphicsInfo_LittleBoy, sPrismPeopleTable_LittleBoy},
    {&gObjectEventGraphicsInfo_LittleBoyFrlg, sPrismPeopleTable_LittleBoyFrlg},
    {&gObjectEventGraphicsInfo_LittleGirl, sPrismPeopleTable_LittleGirl},
    {&gObjectEventGraphicsInfo_LittleGirlFrlg, sPrismPeopleTable_LittleGirlFrlg},
    {&gObjectEventGraphicsInfo_Nurse, sPrismPeopleTable_Nurse},
    {&gObjectEventGraphicsInfo_NurseFrlg, sPrismPeopleTable_NurseFrlg},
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
            sPrismPeopleReady[i] = TRUE;
        }
        return &sPrismPeopleInfo[i];
    }
    return NULL;
}
