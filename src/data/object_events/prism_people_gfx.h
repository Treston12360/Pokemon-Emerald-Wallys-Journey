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
static const u32 sPrismPeoplePic_Maniac[] = INCGFX_U32("graphics/prism/ow/game/people/Maniac.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_Maniac[] = {overworld_ascending_frames(sPrismPeoplePic_Maniac, 4, 4)};
static const u32 sPrismPeoplePic_PokeManiacFrlg[] = INCGFX_U32("graphics/prism/ow/game/people/PokeManiacFrlg.png", ".4bpp", "-mwidth 4 -mheight 4");
static const struct SpriteFrameImage sPrismPeopleTable_PokeManiacFrlg[] = {overworld_ascending_frames(sPrismPeoplePic_PokeManiacFrlg, 4, 4)};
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
    {&gObjectEventGraphicsInfo_Wallace, sPrismPeopleTable_Wallace, NULL},
    {&gObjectEventGraphicsInfo_Brock, sPrismPeopleTable_Brock, NULL},
    {&gObjectEventGraphicsInfo_Red, sPrismPeopleTable_Red, NULL},
    {&gObjectEventGraphicsInfo_Roxanne, sPrismPeopleTable_Roxanne, NULL},
    {&gObjectEventGraphicsInfo_Giovanni, sPrismPeopleTable_Giovanni, NULL},
    {&gObjectEventGraphicsInfo_Lance, sPrismPeopleTable_Lance, NULL},
    {&gObjectEventGraphicsInfo_Steven, sPrismPeopleTable_Steven, NULL},
    {&gObjectEventGraphicsInfo_SwimmerM, sPrismPeopleTable_SwimmerM, NULL},
    {&gObjectEventGraphicsInfo_SwimmerF, sPrismPeopleTable_SwimmerF, NULL},
    {&gObjectEventGraphicsInfo_SwimmerMWater, sPrismPeopleTable_SwimmerMWater, NULL},
    {&gObjectEventGraphicsInfo_SwimmerFWater, sPrismPeopleTable_SwimmerFWater, NULL},
    {&gObjectEventGraphicsInfo_CyclingTriathleteM, sPrismPeopleTable_CyclingTriathleteM, sAnimTable_Standard},
    {&gObjectEventGraphicsInfo_CyclingTriathleteF, sPrismPeopleTable_CyclingTriathleteF, sAnimTable_Standard},
    {&gObjectEventGraphicsInfo_Biker, sPrismPeopleTable_Biker, NULL},
    {&gObjectEventGraphicsInfo_Twin, sPrismPeopleTable_Twin, NULL},
    {&gObjectEventGraphicsInfo_Boy1, sPrismPeopleTable_Boy1, NULL},
    {&gObjectEventGraphicsInfo_Boy, sPrismPeopleTable_Boy, NULL},
    {&gObjectEventGraphicsInfo_Boy2, sPrismPeopleTable_Boy2, NULL},
    {&gObjectEventGraphicsInfo_Boy3, sPrismPeopleTable_Boy3, NULL},
    {&gObjectEventGraphicsInfo_Girl1, sPrismPeopleTable_Girl1, NULL},
    {&gObjectEventGraphicsInfo_Girl2, sPrismPeopleTable_Girl2, NULL},
    {&gObjectEventGraphicsInfo_Girl3, sPrismPeopleTable_Girl3, NULL},
    {&gObjectEventGraphicsInfo_RichBoy, sPrismPeopleTable_RichBoy, NULL},
    {&gObjectEventGraphicsInfo_Woman1, sPrismPeopleTable_Woman1, NULL},
    {&gObjectEventGraphicsInfo_Woman1Frlg, sPrismPeopleTable_Woman1Frlg, NULL},
    {&gObjectEventGraphicsInfo_Woman2, sPrismPeopleTable_Woman2, NULL},
    {&gObjectEventGraphicsInfo_Woman2Frlg, sPrismPeopleTable_Woman2Frlg, NULL},
    {&gObjectEventGraphicsInfo_Woman3, sPrismPeopleTable_Woman3, NULL},
    {&gObjectEventGraphicsInfo_Woman3Frlg, sPrismPeopleTable_Woman3Frlg, NULL},
    {&gObjectEventGraphicsInfo_Woman4, sPrismPeopleTable_Woman4, NULL},
    {&gObjectEventGraphicsInfo_Woman5, sPrismPeopleTable_Woman5, NULL},
    {&gObjectEventGraphicsInfo_FatMan, sPrismPeopleTable_FatMan, NULL},
    {&gObjectEventGraphicsInfo_FatManFrlg, sPrismPeopleTable_FatManFrlg, NULL},
    {&gObjectEventGraphicsInfo_BaldingMan, sPrismPeopleTable_BaldingMan, NULL},
    {&gObjectEventGraphicsInfo_PokefanF, sPrismPeopleTable_PokefanF, NULL},
    {&gObjectEventGraphicsInfo_PokefanM, sPrismPeopleTable_PokefanM, NULL},
    {&gObjectEventGraphicsInfo_Man1, sPrismPeopleTable_Man1, NULL},
    {&gObjectEventGraphicsInfo_Man2, sPrismPeopleTable_Man2, NULL},
    {&gObjectEventGraphicsInfo_Man3, sPrismPeopleTable_Man3, NULL},
    {&gObjectEventGraphicsInfo_Man4, sPrismPeopleTable_Man4, NULL},
    {&gObjectEventGraphicsInfo_Man5, sPrismPeopleTable_Man5, NULL},
    {&gObjectEventGraphicsInfo_Man, sPrismPeopleTable_Man, NULL},
    {&gObjectEventGraphicsInfo_ExpertM, sPrismPeopleTable_ExpertM, NULL},
    {&gObjectEventGraphicsInfo_ExpertF, sPrismPeopleTable_ExpertF, NULL},
    {&gObjectEventGraphicsInfo_HotSpringsOldWoman, sPrismPeopleTable_HotSpringsOldWoman, NULL},
    {&gObjectEventGraphicsInfo_Camper, sPrismPeopleTable_Camper, NULL},
    {&gObjectEventGraphicsInfo_CamperFrlg, sPrismPeopleTable_CamperFrlg, NULL},
    {&gObjectEventGraphicsInfo_Picnicker, sPrismPeopleTable_Picnicker, NULL},
    {&gObjectEventGraphicsInfo_PicnickerFrlg, sPrismPeopleTable_PicnickerFrlg, NULL},
    {&gObjectEventGraphicsInfo_PsychicM, sPrismPeopleTable_PsychicM, NULL},
    {&gObjectEventGraphicsInfo_HexManiac, sPrismPeopleTable_HexManiac, NULL},
    {&gObjectEventGraphicsInfo_SchoolKidM, sPrismPeopleTable_SchoolKidM, NULL},
    {&gObjectEventGraphicsInfo_Maniac, sPrismPeopleTable_Maniac, NULL},
    {&gObjectEventGraphicsInfo_PokeManiacFrlg, sPrismPeopleTable_PokeManiacFrlg, NULL},
    {&gObjectEventGraphicsInfo_Fisherman, sPrismPeopleTable_Fisherman, NULL},
    {&gObjectEventGraphicsInfo_Fisher, sPrismPeopleTable_Fisher, NULL},
    {&gObjectEventGraphicsInfo_RunningTriathleteM, sPrismPeopleTable_RunningTriathleteM, NULL},
    {&gObjectEventGraphicsInfo_RunningTriathleteF, sPrismPeopleTable_RunningTriathleteF, NULL},
    {&gObjectEventGraphicsInfo_CrushGirl, sPrismPeopleTable_CrushGirl, NULL},
    {&gObjectEventGraphicsInfo_ReporterM, sPrismPeopleTable_ReporterM, NULL},
    {&gObjectEventGraphicsInfo_ReporterF, sPrismPeopleTable_ReporterF, NULL},
    {&gObjectEventGraphicsInfo_Cameraman, sPrismPeopleTable_Cameraman, NULL},
    {&gObjectEventGraphicsInfo_RooftopSaleWoman, sPrismPeopleTable_RooftopSaleWoman, NULL},
    {&gObjectEventGraphicsInfo_Artist, sPrismPeopleTable_Artist, NULL},
    {&gObjectEventGraphicsInfo_DevonEmployee, sPrismPeopleTable_DevonEmployee, NULL},
    {&gObjectEventGraphicsInfo_RubySapphireLittleBoy, sPrismPeopleTable_RubySapphireLittleBoy, NULL},
    {&gObjectEventGraphicsInfo_WorkerF, sPrismPeopleTable_WorkerF, NULL},
    {&gObjectEventGraphicsInfo_CooltrainerM, sPrismPeopleTable_CooltrainerM, NULL},
    {&gObjectEventGraphicsInfo_CooltrainerF, sPrismPeopleTable_CooltrainerF, NULL},
    {&gObjectEventGraphicsInfo_Captain, sPrismPeopleTable_Captain, NULL},
    {&gObjectEventGraphicsInfo_Rocker, sPrismPeopleTable_Rocker, NULL},
    {&gObjectEventGraphicsInfo_GymGuy, sPrismPeopleTable_GymGuy, NULL},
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
