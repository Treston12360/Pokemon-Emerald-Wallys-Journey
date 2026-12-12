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
static const u32 sPrismPeoplePic_Wallace[] = INCGFX_U32("graphics/prism/ow/game/people/Wallace.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Wallace[] = {overworld_ascending_frames(sPrismPeoplePic_Wallace, 4, 4)};
static const u32 sPrismPeoplePic_Brock[] = INCGFX_U32("graphics/prism/ow/game/people/Brock.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Brock[] = {overworld_ascending_frames(sPrismPeoplePic_Brock, 4, 4)};
static const u32 sPrismPeoplePic_Red[] = INCGFX_U32("graphics/prism/ow/game/people/Red.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Red[] = {overworld_ascending_frames(sPrismPeoplePic_Red, 4, 4)};
static const u32 sPrismPeoplePic_Roxanne[] = INCGFX_U32("graphics/prism/ow/game/people/Roxanne.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Roxanne[] = {overworld_ascending_frames(sPrismPeoplePic_Roxanne, 4, 4)};
static const u32 sPrismPeoplePic_Giovanni[] = INCGFX_U32("graphics/prism/ow/game/people/Giovanni.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Giovanni[] = {overworld_ascending_frames(sPrismPeoplePic_Giovanni, 4, 4)};
static const u32 sPrismPeoplePic_Lance[] = INCGFX_U32("graphics/prism/ow/game/people/Lance.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Lance[] = {overworld_ascending_frames(sPrismPeoplePic_Lance, 4, 4)};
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
static const u32 sPrismPeoplePic_Boy1[] = INCGFX_U32("graphics/prism/ow/game/people/Boy1.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Boy1[] = {overworld_ascending_frames(sPrismPeoplePic_Boy1, 4, 4)};
static const u32 sPrismPeoplePic_Boy[] = INCGFX_U32("graphics/prism/ow/game/people/Boy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Boy[] = {overworld_ascending_frames(sPrismPeoplePic_Boy, 4, 4)};
static const u32 sPrismPeoplePic_Boy2[] = INCGFX_U32("graphics/prism/ow/game/people/Boy2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Boy2[] = {overworld_ascending_frames(sPrismPeoplePic_Boy2, 4, 4)};
static const u32 sPrismPeoplePic_Boy3[] = INCGFX_U32("graphics/prism/ow/game/people/Boy3.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Boy3[] = {overworld_ascending_frames(sPrismPeoplePic_Boy3, 4, 4)};
static const u32 sPrismPeoplePic_Girl1[] = INCGFX_U32("graphics/prism/ow/game/people/Girl1.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Girl1[] = {overworld_ascending_frames(sPrismPeoplePic_Girl1, 4, 4)};
static const u32 sPrismPeoplePic_Girl2[] = INCGFX_U32("graphics/prism/ow/game/people/Girl2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Girl2[] = {overworld_ascending_frames(sPrismPeoplePic_Girl2, 4, 4)};
static const u32 sPrismPeoplePic_Girl3[] = INCGFX_U32("graphics/prism/ow/game/people/Girl3.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Girl3[] = {overworld_ascending_frames(sPrismPeoplePic_Girl3, 4, 4)};
static const u32 sPrismPeoplePic_RichBoy[] = INCGFX_U32("graphics/prism/ow/game/people/RichBoy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RichBoy[] = {overworld_ascending_frames(sPrismPeoplePic_RichBoy, 4, 4)};
static const u32 sPrismPeoplePic_Woman1[] = INCGFX_U32("graphics/prism/ow/game/people/Woman1.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Woman1[] = {overworld_ascending_frames(sPrismPeoplePic_Woman1, 4, 4)};
static const u32 sPrismPeoplePic_Woman1Frlg[] = INCGFX_U32("graphics/prism/ow/game/people/Woman1Frlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Woman1Frlg[] = {overworld_ascending_frames(sPrismPeoplePic_Woman1Frlg, 4, 4)};
static const u32 sPrismPeoplePic_Woman2[] = INCGFX_U32("graphics/prism/ow/game/people/Woman2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Woman2[] = {overworld_ascending_frames(sPrismPeoplePic_Woman2, 4, 4)};
static const u32 sPrismPeoplePic_Woman2Frlg[] = INCGFX_U32("graphics/prism/ow/game/people/Woman2Frlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Woman2Frlg[] = {overworld_ascending_frames(sPrismPeoplePic_Woman2Frlg, 4, 4)};
static const u32 sPrismPeoplePic_Woman3[] = INCGFX_U32("graphics/prism/ow/game/people/Woman3.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Woman3[] = {overworld_ascending_frames(sPrismPeoplePic_Woman3, 4, 4)};
static const u32 sPrismPeoplePic_Woman3Frlg[] = INCGFX_U32("graphics/prism/ow/game/people/Woman3Frlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Woman3Frlg[] = {overworld_ascending_frames(sPrismPeoplePic_Woman3Frlg, 4, 4)};
static const u32 sPrismPeoplePic_Woman4[] = INCGFX_U32("graphics/prism/ow/game/people/Woman4.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Woman4[] = {overworld_ascending_frames(sPrismPeoplePic_Woman4, 4, 4)};
static const u32 sPrismPeoplePic_Woman5[] = INCGFX_U32("graphics/prism/ow/game/people/Woman5.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Woman5[] = {overworld_ascending_frames(sPrismPeoplePic_Woman5, 4, 4)};
static const u32 sPrismPeoplePic_FatMan[] = INCGFX_U32("graphics/prism/ow/game/people/FatMan.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_FatMan[] = {overworld_ascending_frames(sPrismPeoplePic_FatMan, 4, 4)};
static const u32 sPrismPeoplePic_FatManFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/FatManFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_FatManFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_FatManFrlg, 4, 4)};
static const u32 sPrismPeoplePic_BaldingMan[] = INCGFX_U32("graphics/prism/ow/game/people/BaldingMan.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BaldingMan[] = {overworld_ascending_frames(sPrismPeoplePic_BaldingMan, 4, 4)};
static const u32 sPrismPeoplePic_PokefanF[] = INCGFX_U32("graphics/prism/ow/game/people/PokefanF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_PokefanF[] = {overworld_ascending_frames(sPrismPeoplePic_PokefanF, 4, 4)};
static const u32 sPrismPeoplePic_PokefanM[] = INCGFX_U32("graphics/prism/ow/game/people/PokefanM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_PokefanM[] = {overworld_ascending_frames(sPrismPeoplePic_PokefanM, 4, 4)};
static const u32 sPrismPeoplePic_Man1[] = INCGFX_U32("graphics/prism/ow/game/people/Man1.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Man1[] = {overworld_ascending_frames(sPrismPeoplePic_Man1, 4, 4)};
static const u32 sPrismPeoplePic_Man2[] = INCGFX_U32("graphics/prism/ow/game/people/Man2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Man2[] = {overworld_ascending_frames(sPrismPeoplePic_Man2, 4, 4)};
static const u32 sPrismPeoplePic_Man3[] = INCGFX_U32("graphics/prism/ow/game/people/Man3.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Man3[] = {overworld_ascending_frames(sPrismPeoplePic_Man3, 4, 4)};
static const u32 sPrismPeoplePic_Man4[] = INCGFX_U32("graphics/prism/ow/game/people/Man4.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Man4[] = {overworld_ascending_frames(sPrismPeoplePic_Man4, 4, 4)};
static const u32 sPrismPeoplePic_Man5[] = INCGFX_U32("graphics/prism/ow/game/people/Man5.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Man5[] = {overworld_ascending_frames(sPrismPeoplePic_Man5, 4, 4)};
static const u32 sPrismPeoplePic_Man[] = INCGFX_U32("graphics/prism/ow/game/people/Man.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Man[] = {overworld_ascending_frames(sPrismPeoplePic_Man, 4, 4)};
static const u32 sPrismPeoplePic_ExpertM[] = INCGFX_U32("graphics/prism/ow/game/people/ExpertM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_ExpertM[] = {overworld_ascending_frames(sPrismPeoplePic_ExpertM, 4, 4)};
static const u32 sPrismPeoplePic_ExpertF[] = INCGFX_U32("graphics/prism/ow/game/people/ExpertF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_ExpertF[] = {overworld_ascending_frames(sPrismPeoplePic_ExpertF, 4, 4)};
static const u32 sPrismPeoplePic_HotSpringsOldWoman[] = INCGFX_U32("graphics/prism/ow/game/people/HotSpringsOldWoman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_HotSpringsOldWoman[] = {overworld_ascending_frames(sPrismPeoplePic_HotSpringsOldWoman, 4, 4)};
static const u32 sPrismPeoplePic_Camper[] = INCGFX_U32("graphics/prism/ow/game/people/Camper.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Camper[] = {overworld_ascending_frames(sPrismPeoplePic_Camper, 4, 4)};
static const u32 sPrismPeoplePic_CamperFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/CamperFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_CamperFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_CamperFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Picnicker[] = INCGFX_U32("graphics/prism/ow/game/people/Picnicker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Picnicker[] = {overworld_ascending_frames(sPrismPeoplePic_Picnicker, 4, 4)};
static const u32 sPrismPeoplePic_PicnickerFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/PicnickerFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_PicnickerFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_PicnickerFrlg, 4, 4)};
static const u32 sPrismPeoplePic_PsychicM[] = INCGFX_U32("graphics/prism/ow/game/people/PsychicM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_PsychicM[] = {overworld_ascending_frames(sPrismPeoplePic_PsychicM, 4, 4)};
static const u32 sPrismPeoplePic_HexManiac[] = INCGFX_U32("graphics/prism/ow/game/people/HexManiac.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_HexManiac[] = {overworld_ascending_frames(sPrismPeoplePic_HexManiac, 4, 4)};
static const u32 sPrismPeoplePic_SchoolKidM[] = INCGFX_U32("graphics/prism/ow/game/people/SchoolKidM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SchoolKidM[] = {overworld_ascending_frames(sPrismPeoplePic_SchoolKidM, 4, 4)};
static const u32 sPrismPeoplePic_Fisherman[] = INCGFX_U32("graphics/prism/ow/game/people/Fisherman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Fisherman[] = {overworld_ascending_frames(sPrismPeoplePic_Fisherman, 4, 4)};
static const u32 sPrismPeoplePic_Fisher[] = INCGFX_U32("graphics/prism/ow/game/people/Fisher.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Fisher[] = {overworld_ascending_frames(sPrismPeoplePic_Fisher, 4, 4)};
static const u32 sPrismPeoplePic_RunningTriathleteM[] = INCGFX_U32("graphics/prism/ow/game/people/RunningTriathleteM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RunningTriathleteM[] = {overworld_ascending_frames(sPrismPeoplePic_RunningTriathleteM, 4, 4)};
static const u32 sPrismPeoplePic_RunningTriathleteF[] = INCGFX_U32("graphics/prism/ow/game/people/RunningTriathleteF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RunningTriathleteF[] = {overworld_ascending_frames(sPrismPeoplePic_RunningTriathleteF, 4, 4)};
static const u32 sPrismPeoplePic_CrushGirl[] = INCGFX_U32("graphics/prism/ow/game/people/CrushGirl.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_CrushGirl[] = {overworld_ascending_frames(sPrismPeoplePic_CrushGirl, 4, 4)};
static const u32 sPrismPeoplePic_ReporterM[] = INCGFX_U32("graphics/prism/ow/game/people/ReporterM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_ReporterM[] = {overworld_ascending_frames(sPrismPeoplePic_ReporterM, 4, 4)};
static const u32 sPrismPeoplePic_ReporterF[] = INCGFX_U32("graphics/prism/ow/game/people/ReporterF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_ReporterF[] = {overworld_ascending_frames(sPrismPeoplePic_ReporterF, 4, 4)};
static const u32 sPrismPeoplePic_Cameraman[] = INCGFX_U32("graphics/prism/ow/game/people/Cameraman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Cameraman[] = {overworld_ascending_frames(sPrismPeoplePic_Cameraman, 4, 4)};
static const u32 sPrismPeoplePic_RooftopSaleWoman[] = INCGFX_U32("graphics/prism/ow/game/people/RooftopSaleWoman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RooftopSaleWoman[] = {overworld_ascending_frames(sPrismPeoplePic_RooftopSaleWoman, 4, 4)};
static const u32 sPrismPeoplePic_Artist[] = INCGFX_U32("graphics/prism/ow/game/people/Artist.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Artist[] = {overworld_ascending_frames(sPrismPeoplePic_Artist, 4, 4)};
static const u32 sPrismPeoplePic_DevonEmployee[] = INCGFX_U32("graphics/prism/ow/game/people/DevonEmployee.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_DevonEmployee[] = {overworld_ascending_frames(sPrismPeoplePic_DevonEmployee, 4, 4)};
static const u32 sPrismPeoplePic_RubySapphireLittleBoy[] = INCGFX_U32("graphics/prism/ow/game/people/RubySapphireLittleBoy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RubySapphireLittleBoy[] = {overworld_ascending_frames(sPrismPeoplePic_RubySapphireLittleBoy, 4, 4)};
static const u32 sPrismPeoplePic_WorkerF[] = INCGFX_U32("graphics/prism/ow/game/people/WorkerF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_WorkerF[] = {overworld_ascending_frames(sPrismPeoplePic_WorkerF, 4, 4)};
static const u32 sPrismPeoplePic_CooltrainerM[] = INCGFX_U32("graphics/prism/ow/game/people/CooltrainerM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_CooltrainerM[] = {overworld_ascending_frames(sPrismPeoplePic_CooltrainerM, 4, 4)};
static const u32 sPrismPeoplePic_CooltrainerF[] = INCGFX_U32("graphics/prism/ow/game/people/CooltrainerF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_CooltrainerF[] = {overworld_ascending_frames(sPrismPeoplePic_CooltrainerF, 4, 4)};
static const u32 sPrismPeoplePic_Captain[] = INCGFX_U32("graphics/prism/ow/game/people/Captain.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Captain[] = {overworld_ascending_frames(sPrismPeoplePic_Captain, 4, 4)};
static const u32 sPrismPeoplePic_Rocker[] = INCGFX_U32("graphics/prism/ow/game/people/Rocker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Rocker[] = {overworld_ascending_frames(sPrismPeoplePic_Rocker, 4, 4)};
static const u32 sPrismPeoplePic_GymGuy[] = INCGFX_U32("graphics/prism/ow/game/people/GymGuy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GymGuy[] = {overworld_ascending_frames(sPrismPeoplePic_GymGuy, 4, 4)};
static const u32 sPrismPeoplePic_Brawly[] = INCGFX_U32("graphics/prism/ow/game/people/Brawly.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Brawly[] = {overworld_ascending_frames(sPrismPeoplePic_Brawly, 4, 4)};
static const u32 sPrismPeoplePic_Flannery[] = INCGFX_U32("graphics/prism/ow/game/people/Flannery.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Flannery[] = {overworld_ascending_frames(sPrismPeoplePic_Flannery, 4, 4)};
static const u32 sPrismPeoplePic_Juan[] = INCGFX_U32("graphics/prism/ow/game/people/Juan.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Juan[] = {overworld_ascending_frames(sPrismPeoplePic_Juan, 4, 4)};
static const u32 sPrismPeoplePic_Winona[] = INCGFX_U32("graphics/prism/ow/game/people/Winona.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Winona[] = {overworld_ascending_frames(sPrismPeoplePic_Winona, 4, 4)};
static const u32 sPrismPeoplePic_Norman[] = INCGFX_U32("graphics/prism/ow/game/people/Norman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Norman[] = {overworld_ascending_frames(sPrismPeoplePic_Norman, 4, 4)};
static const u32 sPrismPeoplePic_Wattson[] = INCGFX_U32("graphics/prism/ow/game/people/Wattson.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Wattson[] = {overworld_ascending_frames(sPrismPeoplePic_Wattson, 4, 4)};
static const u32 sPrismPeoplePic_Archie[] = INCGFX_U32("graphics/prism/ow/game/people/Archie.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Archie[] = {overworld_ascending_frames(sPrismPeoplePic_Archie, 4, 4)};
static const u32 sPrismPeoplePic_Maxie[] = INCGFX_U32("graphics/prism/ow/game/people/Maxie.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Maxie[] = {overworld_ascending_frames(sPrismPeoplePic_Maxie, 4, 4)};
static const u32 sPrismPeoplePic_Lorelei[] = INCGFX_U32("graphics/prism/ow/game/people/Lorelei.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Lorelei[] = {overworld_ascending_frames(sPrismPeoplePic_Lorelei, 4, 4)};
static const u32 sPrismPeoplePic_ProfBirch[] = INCGFX_U32("graphics/prism/ow/game/people/ProfBirch.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_ProfBirch[] = {overworld_ascending_frames(sPrismPeoplePic_ProfBirch, 4, 4)};
static const u32 sPrismPeoplePic_Tate[] = INCGFX_U32("graphics/prism/ow/game/people/Tate.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Tate[] = {overworld_ascending_frames(sPrismPeoplePic_Tate, 4, 4)};
static const u32 sPrismPeoplePic_Liza[] = INCGFX_U32("graphics/prism/ow/game/people/Liza.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Liza[] = {overworld_ascending_frames(sPrismPeoplePic_Liza, 4, 4)};
static const u32 sPrismPeoplePic_NinjaBoy[] = INCGFX_U32("graphics/prism/ow/game/people/NinjaBoy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_NinjaBoy[] = {overworld_ascending_frames(sPrismPeoplePic_NinjaBoy, 4, 4)};
static const u32 sPrismPeoplePic_Channeler[] = INCGFX_U32("graphics/prism/ow/game/people/Channeler.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Channeler[] = {overworld_ascending_frames(sPrismPeoplePic_Channeler, 4, 4)};
static const u32 sPrismPeoplePic_RocketM[] = INCGFX_U32("graphics/prism/ow/game/people/RocketM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RocketM[] = {overworld_ascending_frames(sPrismPeoplePic_RocketM, 4, 4)};
static const u32 sPrismPeoplePic_RocketF[] = INCGFX_U32("graphics/prism/ow/game/people/RocketF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RocketF[] = {overworld_ascending_frames(sPrismPeoplePic_RocketF, 4, 4)};
static const u32 sPrismPeoplePic_MagmaMemberF[] = INCGFX_U32("graphics/prism/ow/game/people/MagmaMemberF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MagmaMemberF[] = {overworld_ascending_frames(sPrismPeoplePic_MagmaMemberF, 4, 4)};
static const u32 sPrismPeoplePic_MagmaMemberM[] = INCGFX_U32("graphics/prism/ow/game/people/MagmaMemberM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MagmaMemberM[] = {overworld_ascending_frames(sPrismPeoplePic_MagmaMemberM, 4, 4)};
static const u32 sPrismPeoplePic_AquaMemberM[] = INCGFX_U32("graphics/prism/ow/game/people/AquaMemberM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_AquaMemberM[] = {overworld_ascending_frames(sPrismPeoplePic_AquaMemberM, 4, 4)};
static const u32 sPrismPeoplePic_Wally[] = INCGFX_U32("graphics/prism/ow/game/people/Wally.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Wally[] = {overworld_ascending_frames(sPrismPeoplePic_Wally, 4, 4)};
static const u32 sPrismPeoplePic_RivalBrendanNormal[] = INCGFX_U32("graphics/prism/ow/game/people/RivalBrendanNormal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalBrendanNormal[] = {overworld_ascending_frames(sPrismPeoplePic_RivalBrendanNormal, 4, 4)};
static const u32 sPrismPeoplePic_SwimmerMLand[] = INCGFX_U32("graphics/prism/ow/game/people/SwimmerMLand.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SwimmerMLand[] = {overworld_ascending_frames(sPrismPeoplePic_SwimmerMLand, 4, 4)};
static const u32 sPrismPeoplePic_SwimmerFLand[] = INCGFX_U32("graphics/prism/ow/game/people/SwimmerFLand.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SwimmerFLand[] = {overworld_ascending_frames(sPrismPeoplePic_SwimmerFLand, 4, 4)};
static const u32 sPrismPeoplePic_Bard[] = INCGFX_U32("graphics/prism/ow/game/people/Bard.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Bard[] = {overworld_ascending_frames(sPrismPeoplePic_Bard, 4, 4)};
static const u32 sPrismPeoplePic_Hipster[] = INCGFX_U32("graphics/prism/ow/game/people/Hipster.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Hipster[] = {overworld_ascending_frames(sPrismPeoplePic_Hipster, 4, 4)};
static const u32 sPrismPeoplePic_Trader[] = INCGFX_U32("graphics/prism/ow/game/people/Trader.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Trader[] = {overworld_ascending_frames(sPrismPeoplePic_Trader, 4, 4)};
static const u32 sPrismPeoplePic_Storyteller[] = INCGFX_U32("graphics/prism/ow/game/people/Storyteller.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Storyteller[] = {overworld_ascending_frames(sPrismPeoplePic_Storyteller, 4, 4)};
static const u32 sPrismPeoplePic_Giddy[] = INCGFX_U32("graphics/prism/ow/game/people/Giddy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Giddy[] = {overworld_ascending_frames(sPrismPeoplePic_Giddy, 4, 4)};
static const u32 sPrismPeoplePic_OldManLyingDown[] = INCGFX_U32("graphics/prism/ow/game/people/OldManLyingDown.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_OldManLyingDown[] = {overworld_ascending_frames(sPrismPeoplePic_OldManLyingDown, 4, 4)};
static const u32 sPrismPeoplePic_SittingBoy[] = INCGFX_U32("graphics/prism/ow/game/people/SittingBoy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_SittingBoy[] = {overworld_ascending_frames(sPrismPeoplePic_SittingBoy, 4, 4)};
static const u32 sPrismPeoplePic_UnionRoomAttendant[] = INCGFX_U32("graphics/prism/ow/game/people/UnionRoomAttendant.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_UnionRoomAttendant[] = {overworld_ascending_frames(sPrismPeoplePic_UnionRoomAttendant, 4, 4)};
static const u32 sPrismPeoplePic_MysteryEventDeliveryman[] = INCGFX_U32("graphics/prism/ow/game/people/MysteryEventDeliveryman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MysteryEventDeliveryman[] = {overworld_ascending_frames(sPrismPeoplePic_MysteryEventDeliveryman, 4, 4)};
static const u32 sPrismPeoplePic_Leaf[] = INCGFX_U32("graphics/prism/ow/game/people/Leaf.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Leaf[] = {overworld_ascending_frames(sPrismPeoplePic_Leaf, 4, 4)};
static const u32 sPrismPeoplePic_TeachyTVHost[] = INCGFX_U32("graphics/prism/ow/game/people/TeachyTVHost.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TeachyTVHost[] = {overworld_ascending_frames(sPrismPeoplePic_TeachyTVHost, 4, 4)};
static const u32 sPrismPeoplePic_TrainerTowerDude[] = INCGFX_U32("graphics/prism/ow/game/people/TrainerTowerDude.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TrainerTowerDude[] = {overworld_ascending_frames(sPrismPeoplePic_TrainerTowerDude, 4, 4)};
static const u32 sPrismPeoplePic_MGDeliveryman[] = INCGFX_U32("graphics/prism/ow/game/people/MGDeliveryman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MGDeliveryman[] = {overworld_ascending_frames(sPrismPeoplePic_MGDeliveryman, 4, 4)};
static const u32 sPrismPeoplePic_Teala[] = INCGFX_U32("graphics/prism/ow/game/people/Teala.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Teala[] = {overworld_ascending_frames(sPrismPeoplePic_Teala, 4, 4)};
static const u32 sPrismPeoplePic_CableClubReceptionist[] = INCGFX_U32("graphics/prism/ow/game/people/CableClubReceptionist.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_CableClubReceptionist[] = {overworld_ascending_frames(sPrismPeoplePic_CableClubReceptionist, 4, 4)};
static const u32 sPrismPeoplePic_UnionRoomReceptionist[] = INCGFX_U32("graphics/prism/ow/game/people/UnionRoomReceptionist.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_UnionRoomReceptionist[] = {overworld_ascending_frames(sPrismPeoplePic_UnionRoomReceptionist, 4, 4)};
static const u32 sPrismPeoplePic_RivalMayNormal[] = INCGFX_U32("graphics/prism/ow/game/people/RivalMayNormal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalMayNormal[] = {overworld_ascending_frames(sPrismPeoplePic_RivalMayNormal, 4, 4)};
static const u32 sPrismPeoplePic_AquaMemberF[] = INCGFX_U32("graphics/prism/ow/game/people/AquaMemberF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_AquaMemberF[] = {overworld_ascending_frames(sPrismPeoplePic_AquaMemberF, 4, 4)};
static const u32 sPrismPeoplePic_Mom[] = INCGFX_U32("graphics/prism/ow/game/people/Mom.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Mom[] = {overworld_ascending_frames(sPrismPeoplePic_Mom, 4, 4)};
static const u32 sPrismPeoplePic_RivalMom[] = INCGFX_U32("graphics/prism/ow/game/people/RivalMom.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalMom[] = {overworld_ascending_frames(sPrismPeoplePic_RivalMom, 4, 4)};
static const u32 sPrismPeoplePic_Sidney[] = INCGFX_U32("graphics/prism/ow/game/people/Sidney.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Sidney[] = {overworld_ascending_frames(sPrismPeoplePic_Sidney, 4, 4)};
static const u32 sPrismPeoplePic_Phoebe[] = INCGFX_U32("graphics/prism/ow/game/people/Phoebe.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Phoebe[] = {overworld_ascending_frames(sPrismPeoplePic_Phoebe, 4, 4)};
static const u32 sPrismPeoplePic_GameboyKid[] = INCGFX_U32("graphics/prism/ow/game/people/GameboyKid.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GameboyKid[] = {overworld_ascending_frames(sPrismPeoplePic_GameboyKid, 4, 4)};
static const u32 sPrismPeoplePic_TuberM[] = INCGFX_U32("graphics/prism/ow/game/people/TuberM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TuberM[] = {overworld_ascending_frames(sPrismPeoplePic_TuberM, 4, 4)};
static const u32 sPrismPeoplePic_TuberF[] = INCGFX_U32("graphics/prism/ow/game/people/TuberF.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TuberF[] = {overworld_ascending_frames(sPrismPeoplePic_TuberF, 4, 4)};
static const u32 sPrismPeoplePic_ContestJudge[] = INCGFX_U32("graphics/prism/ow/game/people/ContestJudge.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_ContestJudge[] = {overworld_ascending_frames(sPrismPeoplePic_ContestJudge, 4, 4)};
static const u32 sPrismPeoplePic_Scott[] = INCGFX_U32("graphics/prism/ow/game/people/Scott.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Scott[] = {overworld_ascending_frames(sPrismPeoplePic_Scott, 4, 4)};
static const u32 sPrismPeoplePic_LinkReceptionist[] = INCGFX_U32("graphics/prism/ow/game/people/LinkReceptionist.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LinkReceptionist[] = {overworld_ascending_frames(sPrismPeoplePic_LinkReceptionist, 4, 4)};
static const u32 sPrismPeoplePic_TuberFFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/TuberFFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TuberFFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_TuberFFrlg, 4, 4)};
static const u32 sPrismPeoplePic_TuberMLand[] = INCGFX_U32("graphics/prism/ow/game/people/TuberMLand.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TuberMLand[] = {overworld_ascending_frames(sPrismPeoplePic_TuberMLand, 4, 4)};
static const u32 sPrismPeoplePic_TuberMWater[] = INCGFX_U32("graphics/prism/ow/game/people/TuberMWater.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TuberMWater[] = {overworld_ascending_frames(sPrismPeoplePic_TuberMWater, 4, 4)};
static const u32 sPrismPeoplePic_TuberMSwimming[] = INCGFX_U32("graphics/prism/ow/game/people/TuberMSwimming.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TuberMSwimming[] = {overworld_ascending_frames(sPrismPeoplePic_TuberMSwimming, 4, 4)};
static const u32 sPrismPeoplePic_Drake[] = INCGFX_U32("graphics/prism/ow/game/people/Drake.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Drake[] = {overworld_ascending_frames(sPrismPeoplePic_Drake, 4, 4)};
static const u32 sPrismPeoplePic_Glacia[] = INCGFX_U32("graphics/prism/ow/game/people/Glacia.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Glacia[] = {overworld_ascending_frames(sPrismPeoplePic_Glacia, 4, 4)};
static const u32 sPrismPeoplePic_Anabel[] = INCGFX_U32("graphics/prism/ow/game/people/Anabel.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Anabel[] = {overworld_ascending_frames(sPrismPeoplePic_Anabel, 4, 4)};
static const u32 sPrismPeoplePic_BugCatcher[] = INCGFX_U32("graphics/prism/ow/game/people/BugCatcher.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BugCatcher[] = {overworld_ascending_frames(sPrismPeoplePic_BugCatcher, 4, 4)};
static const u32 sPrismPeoplePic_BugCatcherFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/BugCatcherFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BugCatcherFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_BugCatcherFrlg, 4, 4)};
static const u32 sPrismPeoplePic_Blue[] = INCGFX_U32("graphics/prism/ow/game/people/Blue.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Blue[] = {overworld_ascending_frames(sPrismPeoplePic_Blue, 4, 4)};
static const u32 sPrismPeoplePic_LtSurge[] = INCGFX_U32("graphics/prism/ow/game/people/LtSurge.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LtSurge[] = {overworld_ascending_frames(sPrismPeoplePic_LtSurge, 4, 4)};
static const u32 sPrismPeoplePic_Sabrina[] = INCGFX_U32("graphics/prism/ow/game/people/Sabrina.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Sabrina[] = {overworld_ascending_frames(sPrismPeoplePic_Sabrina, 4, 4)};
static const u32 sPrismPeoplePic_Misty[] = INCGFX_U32("graphics/prism/ow/game/people/Misty.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Misty[] = {overworld_ascending_frames(sPrismPeoplePic_Misty, 4, 4)};
static const u32 sPrismPeoplePic_Erika[] = INCGFX_U32("graphics/prism/ow/game/people/Erika.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Erika[] = {overworld_ascending_frames(sPrismPeoplePic_Erika, 4, 4)};
static const u32 sPrismPeoplePic_Janine[] = INCGFX_U32("graphics/prism/ow/game/people/Janine.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Janine[] = {overworld_ascending_frames(sPrismPeoplePic_Janine, 4, 4)};
static const u32 sPrismPeoplePic_Blaine[] = INCGFX_U32("graphics/prism/ow/game/people/Blaine.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Blaine[] = {overworld_ascending_frames(sPrismPeoplePic_Blaine, 4, 4)};
static const u32 sPrismPeoplePic_Koga[] = INCGFX_U32("graphics/prism/ow/game/people/Koga.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Koga[] = {overworld_ascending_frames(sPrismPeoplePic_Koga, 4, 4)};
static const u32 sPrismPeoplePic_Bruno[] = INCGFX_U32("graphics/prism/ow/game/people/Bruno.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Bruno[] = {overworld_ascending_frames(sPrismPeoplePic_Bruno, 4, 4)};
static const u32 sPrismPeoplePic_Daisy[] = INCGFX_U32("graphics/prism/ow/game/people/Daisy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Daisy[] = {overworld_ascending_frames(sPrismPeoplePic_Daisy, 4, 4)};
static const u32 sPrismPeoplePic_GBAKid[] = INCGFX_U32("graphics/prism/ow/game/people/GBAKid.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GBAKid[] = {overworld_ascending_frames(sPrismPeoplePic_GBAKid, 4, 4)};
static const u32 sPrismPeoplePic_BugManiac[] = INCGFX_U32("graphics/prism/ow/game/people/BugManiac.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BugManiac[] = {overworld_ascending_frames(sPrismPeoplePic_BugManiac, 4, 4)};
static const u32 sPrismPeoplePic_Collector[] = INCGFX_U32("graphics/prism/ow/game/people/Collector.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Collector[] = {overworld_ascending_frames(sPrismPeoplePic_Collector, 4, 4)};
static const u32 sPrismPeoplePic_PokeManiac[] = INCGFX_U32("graphics/prism/ow/game/people/PokeManiac.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_PokeManiac[] = {overworld_ascending_frames(sPrismPeoplePic_PokeManiac, 4, 4)};
static const u32 sPrismPeoplePic_PokeManiacKanto[] = INCGFX_U32("graphics/prism/ow/game/people/PokeManiacKanto.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_PokeManiacKanto[] = {overworld_ascending_frames(sPrismPeoplePic_PokeManiacKanto, 4, 4)};
static const u32 sPrismPeoplePic_TownBackersM[] = INCGFX_U32("graphics/prism/ow/game/people/TownBackersM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownBackersM[] = {overworld_ascending_frames(sPrismPeoplePic_TownBackersM, 4, 4)};
static const u32 sPrismPeoplePic_TownPokeFanM2[] = INCGFX_U32("graphics/prism/ow/game/people/TownPokeFanM2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownPokeFanM2[] = {overworld_ascending_frames(sPrismPeoplePic_TownPokeFanM2, 4, 4)};
static const u32 sPrismPeoplePic_TownBackpackerM[] = INCGFX_U32("graphics/prism/ow/game/people/TownBackpackerM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownBackpackerM[] = {overworld_ascending_frames(sPrismPeoplePic_TownBackpackerM, 4, 4)};
static const u32 sPrismPeoplePic_TownNpc13[] = INCGFX_U32("graphics/prism/ow/game/people/TownNpc13.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownNpc13[] = {overworld_ascending_frames(sPrismPeoplePic_TownNpc13, 4, 4)};
static const u32 sPrismPeoplePic_TownNpc23[] = INCGFX_U32("graphics/prism/ow/game/people/TownNpc23.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownNpc23[] = {overworld_ascending_frames(sPrismPeoplePic_TownNpc23, 4, 4)};
static const u32 sPrismPeoplePic_TownBackersM2[] = INCGFX_U32("graphics/prism/ow/game/people/TownBackersM2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownBackersM2[] = {overworld_ascending_frames(sPrismPeoplePic_TownBackersM2, 4, 4)};
static const u32 sPrismPeoplePic_TownNpc31[] = INCGFX_U32("graphics/prism/ow/game/people/TownNpc31.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownNpc31[] = {overworld_ascending_frames(sPrismPeoplePic_TownNpc31, 4, 4)};
static const u32 sPrismPeoplePic_TownNpc18[] = INCGFX_U32("graphics/prism/ow/game/people/TownNpc18.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownNpc18[] = {overworld_ascending_frames(sPrismPeoplePic_TownNpc18, 4, 4)};
static const u32 sPrismPeoplePic_TownInfielder[] = INCGFX_U32("graphics/prism/ow/game/people/TownInfielder.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownInfielder[] = {overworld_ascending_frames(sPrismPeoplePic_TownInfielder, 4, 4)};
static const u32 sPrismPeoplePic_TownNpc15[] = INCGFX_U32("graphics/prism/ow/game/people/TownNpc15.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownNpc15[] = {overworld_ascending_frames(sPrismPeoplePic_TownNpc15, 4, 4)};
static const u32 sPrismPeoplePic_TownDancer[] = INCGFX_U32("graphics/prism/ow/game/people/TownDancer.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownDancer[] = {overworld_ascending_frames(sPrismPeoplePic_TownDancer, 4, 4)};
static const u32 sPrismPeoplePic_TownHiker[] = INCGFX_U32("graphics/prism/ow/game/people/TownHiker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownHiker[] = {overworld_ascending_frames(sPrismPeoplePic_TownHiker, 4, 4)};
static const u32 sPrismPeoplePic_TownBreederM[] = INCGFX_U32("graphics/prism/ow/game/people/TownBreederM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownBreederM[] = {overworld_ascending_frames(sPrismPeoplePic_TownBreederM, 4, 4)};
static const u32 sPrismPeoplePic_TownPilot[] = INCGFX_U32("graphics/prism/ow/game/people/TownPilot.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownPilot[] = {overworld_ascending_frames(sPrismPeoplePic_TownPilot, 4, 4)};
static const u32 sPrismPeoplePic_TownNpc11[] = INCGFX_U32("graphics/prism/ow/game/people/TownNpc11.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownNpc11[] = {overworld_ascending_frames(sPrismPeoplePic_TownNpc11, 4, 4)};
static const u32 sPrismPeoplePic_TownVeteranM[] = INCGFX_U32("graphics/prism/ow/game/people/TownVeteranM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownVeteranM[] = {overworld_ascending_frames(sPrismPeoplePic_TownVeteranM, 4, 4)};
static const u32 sPrismPeoplePic_TownRangerM[] = INCGFX_U32("graphics/prism/ow/game/people/TownRangerM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownRangerM[] = {overworld_ascending_frames(sPrismPeoplePic_TownRangerM, 4, 4)};
static const u32 sPrismPeoplePic_TownWorker[] = INCGFX_U32("graphics/prism/ow/game/people/TownWorker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownWorker[] = {overworld_ascending_frames(sPrismPeoplePic_TownWorker, 4, 4)};
static const u32 sPrismPeoplePic_TownHarlequin[] = INCGFX_U32("graphics/prism/ow/game/people/TownHarlequin.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownHarlequin[] = {overworld_ascending_frames(sPrismPeoplePic_TownHarlequin, 4, 4)};
static const u32 sPrismPeoplePic_TownHoopster[] = INCGFX_U32("graphics/prism/ow/game/people/TownHoopster.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownHoopster[] = {overworld_ascending_frames(sPrismPeoplePic_TownHoopster, 4, 4)};
static const u32 sPrismPeoplePic_TownNpc38[] = INCGFX_U32("graphics/prism/ow/game/people/TownNpc38.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownNpc38[] = {overworld_ascending_frames(sPrismPeoplePic_TownNpc38, 4, 4)};
static const u32 sPrismPeoplePic_TownGentleman[] = INCGFX_U32("graphics/prism/ow/game/people/TownGentleman.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownGentleman[] = {overworld_ascending_frames(sPrismPeoplePic_TownGentleman, 4, 4)};
static const u32 sPrismPeoplePic_TownDoctor[] = INCGFX_U32("graphics/prism/ow/game/people/TownDoctor.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownDoctor[] = {overworld_ascending_frames(sPrismPeoplePic_TownDoctor, 4, 4)};
static const u32 sPrismPeoplePic_TownBurglar[] = INCGFX_U32("graphics/prism/ow/game/people/TownBurglar.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownBurglar[] = {overworld_ascending_frames(sPrismPeoplePic_TownBurglar, 4, 4)};
static const u32 sPrismPeoplePic_TownArtist[] = INCGFX_U32("graphics/prism/ow/game/people/TownArtist.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownArtist[] = {overworld_ascending_frames(sPrismPeoplePic_TownArtist, 4, 4)};
static const u32 sPrismPeoplePic_TownDoctorKanto[] = INCGFX_U32("graphics/prism/ow/game/people/TownDoctorKanto.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownDoctorKanto[] = {overworld_ascending_frames(sPrismPeoplePic_TownDoctorKanto, 4, 4)};
static const u32 sPrismPeoplePic_TownScientistM[] = INCGFX_U32("graphics/prism/ow/game/people/TownScientistM.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownScientistM[] = {overworld_ascending_frames(sPrismPeoplePic_TownScientistM, 4, 4)};
static const u32 sPrismPeoplePic_TownBlueShirtMan[] = INCGFX_U32("graphics/prism/ow/game/people/TownBlueShirtMan.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_TownBlueShirtMan[] = {overworld_ascending_frames(sPrismPeoplePic_TownBlueShirtMan, 4, 4)};
static const u32 sPrismPeoplePic_Tucker[] = INCGFX_U32("graphics/prism/ow/game/people/Tucker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Tucker[] = {overworld_ascending_frames(sPrismPeoplePic_Tucker, 4, 4)};
static const u32 sPrismPeoplePic_Greta[] = INCGFX_U32("graphics/prism/ow/game/people/Greta.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Greta[] = {overworld_ascending_frames(sPrismPeoplePic_Greta, 4, 4)};
static const u32 sPrismPeoplePic_Spenser[] = INCGFX_U32("graphics/prism/ow/game/people/Spenser.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Spenser[] = {overworld_ascending_frames(sPrismPeoplePic_Spenser, 4, 4)};
static const u32 sPrismPeoplePic_Noland[] = INCGFX_U32("graphics/prism/ow/game/people/Noland.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Noland[] = {overworld_ascending_frames(sPrismPeoplePic_Noland, 4, 4)};
static const u32 sPrismPeoplePic_Lucy[] = INCGFX_U32("graphics/prism/ow/game/people/Lucy.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Lucy[] = {overworld_ascending_frames(sPrismPeoplePic_Lucy, 4, 4)};
static const u32 sPrismPeoplePic_Brandon[] = INCGFX_U32("graphics/prism/ow/game/people/Brandon.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Brandon[] = {overworld_ascending_frames(sPrismPeoplePic_Brandon, 4, 4)};
static const u32 sPrismPeoplePic_RubySapphireBrendan[] = INCGFX_U32("graphics/prism/ow/game/people/RubySapphireBrendan.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RubySapphireBrendan[] = {overworld_ascending_frames(sPrismPeoplePic_RubySapphireBrendan, 4, 4)};
static const u32 sPrismPeoplePic_RubySapphireMay[] = INCGFX_U32("graphics/prism/ow/game/people/RubySapphireMay.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RubySapphireMay[] = {overworld_ascending_frames(sPrismPeoplePic_RubySapphireMay, 4, 4)};
static const u32 sPrismPeoplePic_ProfOak[] = INCGFX_U32("graphics/prism/ow/game/people/ProfOak.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_ProfOak[] = {overworld_ascending_frames(sPrismPeoplePic_ProfOak, 4, 4)};
static const u32 sPrismPeoplePic_MrFuji[] = INCGFX_U32("graphics/prism/ow/game/people/MrFuji.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MrFuji[] = {overworld_ascending_frames(sPrismPeoplePic_MrFuji, 4, 4)};
static const u32 sPrismPeoplePic_Celio[] = INCGFX_U32("graphics/prism/ow/game/people/Celio.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Celio[] = {overworld_ascending_frames(sPrismPeoplePic_Celio, 4, 4)};
static const u32 sPrismPeoplePic_Agatha[] = INCGFX_U32("graphics/prism/ow/game/people/Agatha.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Agatha[] = {overworld_ascending_frames(sPrismPeoplePic_Agatha, 4, 4)};
static const u32 sPrismPeoplePic_Bill[] = INCGFX_U32("graphics/prism/ow/game/people/Bill.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Bill[] = {overworld_ascending_frames(sPrismPeoplePic_Bill, 4, 4)};
static const u32 sPrismPeoplePic_MomFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/MomFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MomFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_MomFrlg, 4, 4)};
static const u32 sPrismPeoplePic_UnusedMauvilleOldMan1[] = INCGFX_U32("graphics/prism/ow/game/people/UnusedMauvilleOldMan1.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_UnusedMauvilleOldMan1[] = {overworld_ascending_frames(sPrismPeoplePic_UnusedMauvilleOldMan1, 4, 4)};
static const u32 sPrismPeoplePic_UnusedMauvilleOldMan2[] = INCGFX_U32("graphics/prism/ow/game/people/UnusedMauvilleOldMan2.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_UnusedMauvilleOldMan2[] = {overworld_ascending_frames(sPrismPeoplePic_UnusedMauvilleOldMan2, 4, 4)};
static const u32 sPrismPeoplePic_BrendanNormal[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanNormal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanNormal[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanNormal, 4, 4)};
static const u32 sPrismPeoplePic_BrendanMachBike[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanMachBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanMachBike[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanMachBike, 4, 4)};
static const u32 sPrismPeoplePic_BrendanAcroBike[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanAcroBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanAcroBike[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanAcroBike, 4, 4)};
static const u32 sPrismPeoplePic_BrendanSurfing[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanSurfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanSurfing[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanSurfing, 4, 4)};
static const u32 sPrismPeoplePic_BrendanFieldMove[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanFieldMove.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanFieldMove[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanFieldMove, 4, 4)};
static const u32 sPrismPeoplePic_BrendanUnderwater[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanUnderwater.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanUnderwater[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanUnderwater, 4, 4)};
static const u32 sPrismPeoplePic_BrendanFishing[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanFishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanFishing[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanFishing, 8, 8)};
static const u32 sPrismPeoplePic_BrendanWatering[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanWatering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanWatering[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanWatering, 4, 4)};
static const u32 sPrismPeoplePic_BrendanDecorating[] = INCGFX_U32("graphics/prism/ow/game/people/BrendanDecorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_BrendanDecorating[] = {overworld_ascending_frames(sPrismPeoplePic_BrendanDecorating, 4, 4)};
static const u32 sPrismPeoplePic_MayNormal[] = INCGFX_U32("graphics/prism/ow/game/people/MayNormal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MayNormal[] = {overworld_ascending_frames(sPrismPeoplePic_MayNormal, 4, 4)};
static const u32 sPrismPeoplePic_MayMachBike[] = INCGFX_U32("graphics/prism/ow/game/people/MayMachBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MayMachBike[] = {overworld_ascending_frames(sPrismPeoplePic_MayMachBike, 4, 4)};
static const u32 sPrismPeoplePic_MayAcroBike[] = INCGFX_U32("graphics/prism/ow/game/people/MayAcroBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MayAcroBike[] = {overworld_ascending_frames(sPrismPeoplePic_MayAcroBike, 4, 4)};
static const u32 sPrismPeoplePic_MaySurfing[] = INCGFX_U32("graphics/prism/ow/game/people/MaySurfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MaySurfing[] = {overworld_ascending_frames(sPrismPeoplePic_MaySurfing, 4, 4)};
static const u32 sPrismPeoplePic_MayFieldMove[] = INCGFX_U32("graphics/prism/ow/game/people/MayFieldMove.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MayFieldMove[] = {overworld_ascending_frames(sPrismPeoplePic_MayFieldMove, 4, 4)};
static const u32 sPrismPeoplePic_MayUnderwater[] = INCGFX_U32("graphics/prism/ow/game/people/MayUnderwater.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MayUnderwater[] = {overworld_ascending_frames(sPrismPeoplePic_MayUnderwater, 4, 4)};
static const u32 sPrismPeoplePic_MayFishing[] = INCGFX_U32("graphics/prism/ow/game/people/MayFishing.png", ".4bpp", "-mwidth 8 -mheight 8");
static const struct SpriteFrameImage sPrismPeopleTable_MayFishing[] = {overworld_ascending_frames(sPrismPeoplePic_MayFishing, 8, 8)};
static const u32 sPrismPeoplePic_MayWatering[] = INCGFX_U32("graphics/prism/ow/game/people/MayWatering.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MayWatering[] = {overworld_ascending_frames(sPrismPeoplePic_MayWatering, 4, 4)};
static const u32 sPrismPeoplePic_MayDecorating[] = INCGFX_U32("graphics/prism/ow/game/people/MayDecorating.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_MayDecorating[] = {overworld_ascending_frames(sPrismPeoplePic_MayDecorating, 4, 4)};
static const u32 sPrismPeoplePic_RivalBrendanMachBike[] = INCGFX_U32("graphics/prism/ow/game/people/RivalBrendanMachBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalBrendanMachBike[] = {overworld_ascending_frames(sPrismPeoplePic_RivalBrendanMachBike, 4, 4)};
static const u32 sPrismPeoplePic_RivalBrendanAcroBike[] = INCGFX_U32("graphics/prism/ow/game/people/RivalBrendanAcroBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalBrendanAcroBike[] = {overworld_ascending_frames(sPrismPeoplePic_RivalBrendanAcroBike, 4, 4)};
static const u32 sPrismPeoplePic_RivalBrendanSurfing[] = INCGFX_U32("graphics/prism/ow/game/people/RivalBrendanSurfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalBrendanSurfing[] = {overworld_ascending_frames(sPrismPeoplePic_RivalBrendanSurfing, 4, 4)};
static const u32 sPrismPeoplePic_RivalBrendanFieldMove[] = INCGFX_U32("graphics/prism/ow/game/people/RivalBrendanFieldMove.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalBrendanFieldMove[] = {overworld_ascending_frames(sPrismPeoplePic_RivalBrendanFieldMove, 4, 4)};
static const u32 sPrismPeoplePic_RivalMayMachBike[] = INCGFX_U32("graphics/prism/ow/game/people/RivalMayMachBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalMayMachBike[] = {overworld_ascending_frames(sPrismPeoplePic_RivalMayMachBike, 4, 4)};
static const u32 sPrismPeoplePic_RivalMayAcroBike[] = INCGFX_U32("graphics/prism/ow/game/people/RivalMayAcroBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalMayAcroBike[] = {overworld_ascending_frames(sPrismPeoplePic_RivalMayAcroBike, 4, 4)};
static const u32 sPrismPeoplePic_RivalMaySurfing[] = INCGFX_U32("graphics/prism/ow/game/people/RivalMaySurfing.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalMaySurfing[] = {overworld_ascending_frames(sPrismPeoplePic_RivalMaySurfing, 4, 4)};
static const u32 sPrismPeoplePic_RivalMayFieldMove[] = INCGFX_U32("graphics/prism/ow/game/people/RivalMayFieldMove.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RivalMayFieldMove[] = {overworld_ascending_frames(sPrismPeoplePic_RivalMayFieldMove, 4, 4)};
static const u32 sPrismPeoplePic_LinkBrendan[] = INCGFX_U32("graphics/prism/ow/game/people/LinkBrendan.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LinkBrendan[] = {overworld_ascending_frames(sPrismPeoplePic_LinkBrendan, 4, 4)};
static const u32 sPrismPeoplePic_LinkMay[] = INCGFX_U32("graphics/prism/ow/game/people/LinkMay.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_LinkMay[] = {overworld_ascending_frames(sPrismPeoplePic_LinkMay, 4, 4)};
static const u32 sPrismPeoplePic_RedNormal[] = INCGFX_U32("graphics/prism/ow/game/people/RedNormal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RedNormal[] = {overworld_ascending_frames(sPrismPeoplePic_RedNormal, 4, 4)};
static const u32 sPrismPeoplePic_RedBike[] = INCGFX_U32("graphics/prism/ow/game/people/RedBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RedBike[] = {overworld_ascending_frames(sPrismPeoplePic_RedBike, 4, 4)};
static const u32 sPrismPeoplePic_RedSurf[] = INCGFX_U32("graphics/prism/ow/game/people/RedSurf.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RedSurf[] = {overworld_ascending_frames(sPrismPeoplePic_RedSurf, 4, 4)};
static const u32 sPrismPeoplePic_RedFieldMove[] = INCGFX_U32("graphics/prism/ow/game/people/RedFieldMove.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RedFieldMove[] = {overworld_ascending_frames(sPrismPeoplePic_RedFieldMove, 4, 4)};
static const u32 sPrismPeoplePic_RedFish[] = INCGFX_U32("graphics/prism/ow/game/people/RedFish.png", ".4bpp", "-mwidth 8 -mheight 8");
static const struct SpriteFrameImage sPrismPeopleTable_RedFish[] = {overworld_ascending_frames(sPrismPeoplePic_RedFish, 8, 8)};
static const u32 sPrismPeoplePic_RedVSSeeker[] = INCGFX_U32("graphics/prism/ow/game/people/RedVSSeeker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RedVSSeeker[] = {overworld_ascending_frames(sPrismPeoplePic_RedVSSeeker, 4, 4)};
static const u32 sPrismPeoplePic_RedVSSeekerBike[] = INCGFX_U32("graphics/prism/ow/game/people/RedVSSeekerBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_RedVSSeekerBike[] = {overworld_ascending_frames(sPrismPeoplePic_RedVSSeekerBike, 4, 4)};
static const u32 sPrismPeoplePic_GreenNormal[] = INCGFX_U32("graphics/prism/ow/game/people/GreenNormal.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GreenNormal[] = {overworld_ascending_frames(sPrismPeoplePic_GreenNormal, 4, 4)};
static const u32 sPrismPeoplePic_GreenBike[] = INCGFX_U32("graphics/prism/ow/game/people/GreenBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GreenBike[] = {overworld_ascending_frames(sPrismPeoplePic_GreenBike, 4, 4)};
static const u32 sPrismPeoplePic_GreenSurf[] = INCGFX_U32("graphics/prism/ow/game/people/GreenSurf.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GreenSurf[] = {overworld_ascending_frames(sPrismPeoplePic_GreenSurf, 4, 4)};
static const u32 sPrismPeoplePic_GreenFieldMove[] = INCGFX_U32("graphics/prism/ow/game/people/GreenFieldMove.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GreenFieldMove[] = {overworld_ascending_frames(sPrismPeoplePic_GreenFieldMove, 4, 4)};
static const u32 sPrismPeoplePic_GreenFish[] = INCGFX_U32("graphics/prism/ow/game/people/GreenFish.png", ".4bpp", "-mwidth 8 -mheight 8");
static const struct SpriteFrameImage sPrismPeopleTable_GreenFish[] = {overworld_ascending_frames(sPrismPeoplePic_GreenFish, 8, 8)};
static const u32 sPrismPeoplePic_GreenVSSeeker[] = INCGFX_U32("graphics/prism/ow/game/people/GreenVSSeeker.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GreenVSSeeker[] = {overworld_ascending_frames(sPrismPeoplePic_GreenVSSeeker, 4, 4)};
static const u32 sPrismPeoplePic_GreenVSSeekerBike[] = INCGFX_U32("graphics/prism/ow/game/people/GreenVSSeekerBike.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_GreenVSSeekerBike[] = {overworld_ascending_frames(sPrismPeoplePic_GreenVSSeekerBike, 4, 4)};

struct PrismPeopleSet
{
    const struct ObjectEventGraphicsInfo *own;
    const struct SpriteFrameImage *images;
    const union AnimCmd *const *anims; // NULL: the person's own
    bool8 big; // 64x64 frames (taller sheets drawn at their own size)
    u16 map0, map1; // only on these maps (0xFFFF: everywhere)
};

// people Emerald has no sprite of their own for (OWN_COPY): a copy of the person whose sprite they share, filled
// by src/event_object_movement.c (PrismOwnCopy) before it is looked up
static struct ObjectEventGraphicsInfo sPrismOwn_BugManiac;
static struct ObjectEventGraphicsInfo sPrismOwn_Collector;
static struct ObjectEventGraphicsInfo sPrismOwn_PokeManiac;
static struct ObjectEventGraphicsInfo sPrismOwn_PokeManiacKanto;
static struct ObjectEventGraphicsInfo sPrismOwn_TownArtist;
static struct ObjectEventGraphicsInfo sPrismOwn_TownBackersM;
static struct ObjectEventGraphicsInfo sPrismOwn_TownBackersM2;
static struct ObjectEventGraphicsInfo sPrismOwn_TownBackpackerM;
static struct ObjectEventGraphicsInfo sPrismOwn_TownBlueShirtMan;
static struct ObjectEventGraphicsInfo sPrismOwn_TownBreederM;
static struct ObjectEventGraphicsInfo sPrismOwn_TownBurglar;
static struct ObjectEventGraphicsInfo sPrismOwn_TownDancer;
static struct ObjectEventGraphicsInfo sPrismOwn_TownDoctor;
static struct ObjectEventGraphicsInfo sPrismOwn_TownDoctorKanto;
static struct ObjectEventGraphicsInfo sPrismOwn_TownGentleman;
static struct ObjectEventGraphicsInfo sPrismOwn_TownHarlequin;
static struct ObjectEventGraphicsInfo sPrismOwn_TownHiker;
static struct ObjectEventGraphicsInfo sPrismOwn_TownHoopster;
static struct ObjectEventGraphicsInfo sPrismOwn_TownInfielder;
static struct ObjectEventGraphicsInfo sPrismOwn_TownNpc11;
static struct ObjectEventGraphicsInfo sPrismOwn_TownNpc13;
static struct ObjectEventGraphicsInfo sPrismOwn_TownNpc15;
static struct ObjectEventGraphicsInfo sPrismOwn_TownNpc18;
static struct ObjectEventGraphicsInfo sPrismOwn_TownNpc23;
static struct ObjectEventGraphicsInfo sPrismOwn_TownNpc31;
static struct ObjectEventGraphicsInfo sPrismOwn_TownNpc38;
static struct ObjectEventGraphicsInfo sPrismOwn_TownPilot;
static struct ObjectEventGraphicsInfo sPrismOwn_TownPokeFanM2;
static struct ObjectEventGraphicsInfo sPrismOwn_TownRangerM;
static struct ObjectEventGraphicsInfo sPrismOwn_TownScientistM;
static struct ObjectEventGraphicsInfo sPrismOwn_TownVeteranM;
static struct ObjectEventGraphicsInfo sPrismOwn_TownWorker;

static const struct PrismPeopleSet sPrismPeople[] = {
    {&gObjectEventGraphicsInfo_Woman4, sPrismPeopleTable_RivalMom, NULL, FALSE, MAP_LITTLEROOT_TOWN_BRENDANS_HOUSE_1F, MAP_LITTLEROOT_TOWN_MAYS_HOUSE_1F},
    {&gObjectEventGraphicsInfo_Hiker, sPrismPeopleTable_Hiker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_HikerFrlg, sPrismPeopleTable_HikerFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Sailor, sPrismPeopleTable_Sailor, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SailorFrlg, sPrismPeopleTable_SailorFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Scientist1, sPrismPeopleTable_Scientist1, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Scientist2, sPrismPeopleTable_Scientist2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Scientist, sPrismPeopleTable_Scientist, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Gentleman, sPrismPeopleTable_Gentleman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GentlemanFrlg, sPrismPeopleTable_GentlemanFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Policeman, sPrismPeopleTable_Policeman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BlackBelt, sPrismPeopleTable_BlackBelt, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BlackBeltFrlg, sPrismPeopleTable_BlackBeltFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Cook, sPrismPeopleTable_Cook, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Chef, sPrismPeopleTable_Chef, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_WorkerM, sPrismPeopleTable_WorkerM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Clerk, sPrismPeopleTable_Clerk, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MartEmployee, sPrismPeopleTable_MartEmployee, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_OldMan, sPrismPeopleTable_OldMan, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_OldMan1, sPrismPeopleTable_OldMan1, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_OldMan2, sPrismPeopleTable_OldMan2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_OldWoman, sPrismPeopleTable_OldWoman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_OldWomanFrlg, sPrismPeopleTable_OldWomanFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Youngster, sPrismPeopleTable_Youngster, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_YoungsterFrlg, sPrismPeopleTable_YoungsterFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Lass, sPrismPeopleTable_Lass, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LassFrlg, sPrismPeopleTable_LassFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Beauty, sPrismPeopleTable_Beauty, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BeautyFrlg, sPrismPeopleTable_BeautyFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LittleBoy, sPrismPeopleTable_LittleBoy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LittleBoyFrlg, sPrismPeopleTable_LittleBoyFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LittleGirl, sPrismPeopleTable_LittleGirl, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LittleGirlFrlg, sPrismPeopleTable_LittleGirlFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Nurse, sPrismPeopleTable_Nurse, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_NurseFrlg, sPrismPeopleTable_NurseFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Wallace, sPrismPeopleTable_Wallace, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Brock, sPrismPeopleTable_Brock, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Red, sPrismPeopleTable_Red, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Roxanne, sPrismPeopleTable_Roxanne, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Giovanni, sPrismPeopleTable_Giovanni, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Lance, sPrismPeopleTable_Lance, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Steven, sPrismPeopleTable_Steven, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SwimmerM, sPrismPeopleTable_SwimmerM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SwimmerF, sPrismPeopleTable_SwimmerF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SwimmerMWater, sPrismPeopleTable_SwimmerMWater, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SwimmerFWater, sPrismPeopleTable_SwimmerFWater, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_CyclingTriathleteM, sPrismPeopleTable_CyclingTriathleteM, sAnimTable_Standard, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_CyclingTriathleteF, sPrismPeopleTable_CyclingTriathleteF, sAnimTable_Standard, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Biker, sPrismPeopleTable_Biker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Twin, sPrismPeopleTable_Twin, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Boy1, sPrismPeopleTable_Boy1, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Boy, sPrismPeopleTable_Boy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Boy2, sPrismPeopleTable_Boy2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Boy3, sPrismPeopleTable_Boy3, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Girl1, sPrismPeopleTable_Girl1, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Girl2, sPrismPeopleTable_Girl2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Girl3, sPrismPeopleTable_Girl3, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RichBoy, sPrismPeopleTable_RichBoy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Woman1, sPrismPeopleTable_Woman1, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Woman1Frlg, sPrismPeopleTable_Woman1Frlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Woman2, sPrismPeopleTable_Woman2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Woman2Frlg, sPrismPeopleTable_Woman2Frlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Woman3, sPrismPeopleTable_Woman3, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Woman3Frlg, sPrismPeopleTable_Woman3Frlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Woman4, sPrismPeopleTable_Woman4, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Woman5, sPrismPeopleTable_Woman5, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_FatMan, sPrismPeopleTable_FatMan, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_FatManFrlg, sPrismPeopleTable_FatManFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BaldingMan, sPrismPeopleTable_BaldingMan, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_PokefanF, sPrismPeopleTable_PokefanF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_PokefanM, sPrismPeopleTable_PokefanM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Man1, sPrismPeopleTable_Man1, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Man2, sPrismPeopleTable_Man2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Man3, sPrismPeopleTable_Man3, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Man4, sPrismPeopleTable_Man4, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Man5, sPrismPeopleTable_Man5, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Man, sPrismPeopleTable_Man, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_ExpertM, sPrismPeopleTable_ExpertM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_ExpertF, sPrismPeopleTable_ExpertF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_HotSpringsOldWoman, sPrismPeopleTable_HotSpringsOldWoman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Camper, sPrismPeopleTable_Camper, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_CamperFrlg, sPrismPeopleTable_CamperFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Picnicker, sPrismPeopleTable_Picnicker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_PicnickerFrlg, sPrismPeopleTable_PicnickerFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_PsychicM, sPrismPeopleTable_PsychicM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_HexManiac, sPrismPeopleTable_HexManiac, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SchoolKidM, sPrismPeopleTable_SchoolKidM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Fisherman, sPrismPeopleTable_Fisherman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Fisher, sPrismPeopleTable_Fisher, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RunningTriathleteM, sPrismPeopleTable_RunningTriathleteM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RunningTriathleteF, sPrismPeopleTable_RunningTriathleteF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_CrushGirl, sPrismPeopleTable_CrushGirl, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_ReporterM, sPrismPeopleTable_ReporterM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_ReporterF, sPrismPeopleTable_ReporterF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Cameraman, sPrismPeopleTable_Cameraman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RooftopSaleWoman, sPrismPeopleTable_RooftopSaleWoman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Artist, sPrismPeopleTable_Artist, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_DevonEmployee, sPrismPeopleTable_DevonEmployee, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RubySapphireLittleBoy, sPrismPeopleTable_RubySapphireLittleBoy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_WorkerF, sPrismPeopleTable_WorkerF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_CooltrainerM, sPrismPeopleTable_CooltrainerM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_CooltrainerF, sPrismPeopleTable_CooltrainerF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Captain, sPrismPeopleTable_Captain, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Rocker, sPrismPeopleTable_Rocker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GymGuy, sPrismPeopleTable_GymGuy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Brawly, sPrismPeopleTable_Brawly, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Flannery, sPrismPeopleTable_Flannery, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Juan, sPrismPeopleTable_Juan, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Winona, sPrismPeopleTable_Winona, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Norman, sPrismPeopleTable_Norman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Wattson, sPrismPeopleTable_Wattson, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Archie, sPrismPeopleTable_Archie, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Maxie, sPrismPeopleTable_Maxie, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Lorelei, sPrismPeopleTable_Lorelei, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_ProfBirch, sPrismPeopleTable_ProfBirch, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Tate, sPrismPeopleTable_Tate, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Liza, sPrismPeopleTable_Liza, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_NinjaBoy, sPrismPeopleTable_NinjaBoy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Channeler, sPrismPeopleTable_Channeler, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RocketM, sPrismPeopleTable_RocketM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RocketF, sPrismPeopleTable_RocketF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MagmaMemberF, sPrismPeopleTable_MagmaMemberF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MagmaMemberM, sPrismPeopleTable_MagmaMemberM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_AquaMemberM, sPrismPeopleTable_AquaMemberM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Wally, sPrismPeopleTable_Wally, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalBrendanNormal, sPrismPeopleTable_RivalBrendanNormal, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SwimmerMLand, sPrismPeopleTable_SwimmerMLand, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SwimmerFLand, sPrismPeopleTable_SwimmerFLand, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Bard, sPrismPeopleTable_Bard, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Hipster, sPrismPeopleTable_Hipster, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Trader, sPrismPeopleTable_Trader, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Storyteller, sPrismPeopleTable_Storyteller, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Giddy, sPrismPeopleTable_Giddy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_OldManLyingDown, sPrismPeopleTable_OldManLyingDown, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_SittingBoy, sPrismPeopleTable_SittingBoy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_UnionRoomAttendant, sPrismPeopleTable_UnionRoomAttendant, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MysteryEventDeliveryman, sPrismPeopleTable_MysteryEventDeliveryman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Leaf, sPrismPeopleTable_Leaf, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_TeachyTVHost, sPrismPeopleTable_TeachyTVHost, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_TrainerTowerDude, sPrismPeopleTable_TrainerTowerDude, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MGDeliveryman, sPrismPeopleTable_MGDeliveryman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Teala, sPrismPeopleTable_Teala, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_CableClubReceptionist, sPrismPeopleTable_CableClubReceptionist, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_UnionRoomReceptionist, sPrismPeopleTable_UnionRoomReceptionist, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalMayNormal, sPrismPeopleTable_RivalMayNormal, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_AquaMemberF, sPrismPeopleTable_AquaMemberF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Mom, sPrismPeopleTable_Mom, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Sidney, sPrismPeopleTable_Sidney, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Phoebe, sPrismPeopleTable_Phoebe, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GameboyKid, sPrismPeopleTable_GameboyKid, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_TuberM, sPrismPeopleTable_TuberM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_TuberF, sPrismPeopleTable_TuberF, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_ContestJudge, sPrismPeopleTable_ContestJudge, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Scott, sPrismPeopleTable_Scott, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LinkReceptionist, sPrismPeopleTable_LinkReceptionist, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_TuberFFrlg, sPrismPeopleTable_TuberFFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_TuberMLand, sPrismPeopleTable_TuberMLand, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_TuberMWater, sPrismPeopleTable_TuberMWater, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_TuberMSwimming, sPrismPeopleTable_TuberMSwimming, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Drake, sPrismPeopleTable_Drake, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Glacia, sPrismPeopleTable_Glacia, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Anabel, sPrismPeopleTable_Anabel, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BugCatcher, sPrismPeopleTable_BugCatcher, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BugCatcherFrlg, sPrismPeopleTable_BugCatcherFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Blue, sPrismPeopleTable_Blue, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LtSurge, sPrismPeopleTable_LtSurge, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Sabrina, sPrismPeopleTable_Sabrina, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Misty, sPrismPeopleTable_Misty, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Erika, sPrismPeopleTable_Erika, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Janine, sPrismPeopleTable_Janine, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Blaine, sPrismPeopleTable_Blaine, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Koga, sPrismPeopleTable_Koga, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Bruno, sPrismPeopleTable_Bruno, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Daisy, sPrismPeopleTable_Daisy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GBAKid, sPrismPeopleTable_GBAKid, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_BugManiac, sPrismPeopleTable_BugManiac, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_Collector, sPrismPeopleTable_Collector, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_PokeManiac, sPrismPeopleTable_PokeManiac, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_PokeManiacKanto, sPrismPeopleTable_PokeManiacKanto, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownBackersM, sPrismPeopleTable_TownBackersM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownPokeFanM2, sPrismPeopleTable_TownPokeFanM2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownBackpackerM, sPrismPeopleTable_TownBackpackerM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownNpc13, sPrismPeopleTable_TownNpc13, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownNpc23, sPrismPeopleTable_TownNpc23, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownBackersM2, sPrismPeopleTable_TownBackersM2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownNpc31, sPrismPeopleTable_TownNpc31, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownNpc18, sPrismPeopleTable_TownNpc18, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownInfielder, sPrismPeopleTable_TownInfielder, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownNpc15, sPrismPeopleTable_TownNpc15, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownDancer, sPrismPeopleTable_TownDancer, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownHiker, sPrismPeopleTable_TownHiker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownBreederM, sPrismPeopleTable_TownBreederM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownPilot, sPrismPeopleTable_TownPilot, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownNpc11, sPrismPeopleTable_TownNpc11, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownVeteranM, sPrismPeopleTable_TownVeteranM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownRangerM, sPrismPeopleTable_TownRangerM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownWorker, sPrismPeopleTable_TownWorker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownHarlequin, sPrismPeopleTable_TownHarlequin, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownHoopster, sPrismPeopleTable_TownHoopster, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownNpc38, sPrismPeopleTable_TownNpc38, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownGentleman, sPrismPeopleTable_TownGentleman, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownDoctor, sPrismPeopleTable_TownDoctor, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownBurglar, sPrismPeopleTable_TownBurglar, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownArtist, sPrismPeopleTable_TownArtist, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownDoctorKanto, sPrismPeopleTable_TownDoctorKanto, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownScientistM, sPrismPeopleTable_TownScientistM, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&sPrismOwn_TownBlueShirtMan, sPrismPeopleTable_TownBlueShirtMan, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Tucker, sPrismPeopleTable_Tucker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Greta, sPrismPeopleTable_Greta, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Spenser, sPrismPeopleTable_Spenser, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Noland, sPrismPeopleTable_Noland, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Lucy, sPrismPeopleTable_Lucy, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Brandon, sPrismPeopleTable_Brandon, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RubySapphireBrendan, sPrismPeopleTable_RubySapphireBrendan, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RubySapphireMay, sPrismPeopleTable_RubySapphireMay, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_ProfOak, sPrismPeopleTable_ProfOak, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MrFuji, sPrismPeopleTable_MrFuji, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Celio, sPrismPeopleTable_Celio, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Agatha, sPrismPeopleTable_Agatha, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_Bill, sPrismPeopleTable_Bill, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MomFrlg, sPrismPeopleTable_MomFrlg, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_UnusedMauvilleOldMan1, sPrismPeopleTable_UnusedMauvilleOldMan1, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_UnusedMauvilleOldMan2, sPrismPeopleTable_UnusedMauvilleOldMan2, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanNormal, sPrismPeopleTable_BrendanNormal, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanMachBike, sPrismPeopleTable_BrendanMachBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanAcroBike, sPrismPeopleTable_BrendanAcroBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanSurfing, sPrismPeopleTable_BrendanSurfing, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanFieldMove, sPrismPeopleTable_BrendanFieldMove, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanUnderwater, sPrismPeopleTable_BrendanUnderwater, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanFishing, sPrismPeopleTable_BrendanFishing, NULL, TRUE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanWatering, sPrismPeopleTable_BrendanWatering, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_BrendanDecorating, sPrismPeopleTable_BrendanDecorating, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MayNormal, sPrismPeopleTable_MayNormal, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MayMachBike, sPrismPeopleTable_MayMachBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MayAcroBike, sPrismPeopleTable_MayAcroBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MaySurfing, sPrismPeopleTable_MaySurfing, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MayFieldMove, sPrismPeopleTable_MayFieldMove, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MayUnderwater, sPrismPeopleTable_MayUnderwater, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MayFishing, sPrismPeopleTable_MayFishing, NULL, TRUE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MayWatering, sPrismPeopleTable_MayWatering, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_MayDecorating, sPrismPeopleTable_MayDecorating, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalBrendanMachBike, sPrismPeopleTable_RivalBrendanMachBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalBrendanAcroBike, sPrismPeopleTable_RivalBrendanAcroBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalBrendanSurfing, sPrismPeopleTable_RivalBrendanSurfing, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalBrendanFieldMove, sPrismPeopleTable_RivalBrendanFieldMove, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalMayMachBike, sPrismPeopleTable_RivalMayMachBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalMayAcroBike, sPrismPeopleTable_RivalMayAcroBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalMaySurfing, sPrismPeopleTable_RivalMaySurfing, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RivalMayFieldMove, sPrismPeopleTable_RivalMayFieldMove, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LinkBrendan, sPrismPeopleTable_LinkBrendan, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_LinkMay, sPrismPeopleTable_LinkMay, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RedNormal, sPrismPeopleTable_RedNormal, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RedBike, sPrismPeopleTable_RedBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RedSurf, sPrismPeopleTable_RedSurf, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RedFieldMove, sPrismPeopleTable_RedFieldMove, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RedFish, sPrismPeopleTable_RedFish, NULL, TRUE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RedVSSeeker, sPrismPeopleTable_RedVSSeeker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_RedVSSeekerBike, sPrismPeopleTable_RedVSSeekerBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GreenNormal, sPrismPeopleTable_GreenNormal, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GreenBike, sPrismPeopleTable_GreenBike, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GreenSurf, sPrismPeopleTable_GreenSurf, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GreenFieldMove, sPrismPeopleTable_GreenFieldMove, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GreenFish, sPrismPeopleTable_GreenFish, NULL, TRUE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GreenVSSeeker, sPrismPeopleTable_GreenVSSeeker, NULL, FALSE, 0xFFFF, 0xFFFF},
    {&gObjectEventGraphicsInfo_GreenVSSeekerBike, sPrismPeopleTable_GreenVSSeekerBike, NULL, FALSE, 0xFFFF, 0xFFFF},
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
        if (sPrismPeople[i].map0 != 0xFFFF)
        {
            u16 here = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
            if (here != sPrismPeople[i].map0 && here != sPrismPeople[i].map1)
                continue;
        }
        if (!sPrismPeopleReady[i])
        {
            sPrismPeopleInfo[i] = *own;
            if (sPrismPeople[i].big)
            {
                sPrismPeopleInfo[i].size = 2048;
                sPrismPeopleInfo[i].width = 64;
                sPrismPeopleInfo[i].height = 64;
                sPrismPeopleInfo[i].oam = &gObjectEventBaseOam_64x64;
                sPrismPeopleInfo[i].subspriteTables = sOamTables_64x64;
            }
            else
            {
                sPrismPeopleInfo[i].size = 512;
                sPrismPeopleInfo[i].width = 32;
                sPrismPeopleInfo[i].height = 32;
                sPrismPeopleInfo[i].oam = &gObjectEventBaseOam_32x32;
                sPrismPeopleInfo[i].subspriteTables = sOamTables_32x32;
            }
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
