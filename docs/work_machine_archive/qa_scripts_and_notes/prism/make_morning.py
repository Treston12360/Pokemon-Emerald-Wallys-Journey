import os, shutil
from PIL import Image, ImageDraw, ImageFont
M='morning'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
def closeup(a,b,box,out,la='NOW',lb='BLACK-WHITE'):
    A=Image.open(a).convert('RGB').crop(box); B=Image.open(b).convert('RGB').crop(box)
    W=A.width*2+24; H=A.height+44
    s=Image.new('RGB',(W,H),(250,250,246)); d=ImageDraw.Draw(s)
    s.paste(A,(0,44)); s.paste(B,(A.width+24,44))
    d.text((8,8),la,font=F,fill=(20,20,20)); d.text((A.width+32,8),lb,font=F,fill=(20,20,20))
    s.save(out)
items=[
 # name, before, after, [close-up boxes]
 ('01_wild_pikachu_female_and_shiny_zangoose','wild_p0/shots/wild.png','wild_p1/shots/wild.png',[(1150,120,1700,520),(250,330,850,760)]),
 ('02_double_battle','double_p0/shots/double.png','doublechk_p1/shots/double.png',[(1000,0,1920,420),(0,320,920,760)]),
 ('03_trainer_roxanne','roxanne_p0/shots/roxanne_b.png','roxanne_p1/shots/roxanne_b.png',[(1000,0,1700,520)]),
 ('04_trainer_gabby_and_ty','gabby_p0/shots/gabby_b.png','gabby_p1/shots/gabby_b.png',[(1000,0,1700,520)]),
 ('05_trainer_drake','drake_p0/shots/drake_b.png','drake_p1/shots/drake_b.png',[(1000,0,1700,520)]),
 ('06_trainer_calvin','calvin_p0/shots/calvin_b.png','calvin_p1/shots/calvin_b.png',[(1000,0,1700,520)]),
 ('07_trainer_tabitha','tabitha_p0/shots/tabitha_b.png','tabitha_p1/shots/tabitha_b.png',[(1000,0,1700,520)]),
 ('08_trainer_wally','wally_p0/shots/wally_b.png','wally_p1/shots/wally_b.png',[(1000,0,1700,520)]),
 ('09_menus_pokedex_list','menus5_p0/shots/d1_dex.png','menus5_p1/shots/d1_dex.png',[(880,140,1440,780)]),
 ('10_menus_pokedex_entry','menus5_p0/shots/d2_dexentry.png','menus5_p1/shots/d2_dexentry.png',[(0,60,760,560)]),
 ('11_menus_pokedex_caterpie','menus5_p0/shots/d3_dex_caterpie.png','menus5_p1/shots/d3_dex_caterpie.png',[(880,140,1440,780)]),
 ('12_menus_summary','menus5_p0/shots/d7_summary.png','menus6_keep/shots/e3_summary.png',[(1100,100,1920,760)]),
 ('13_menus_summary_page2','menus5_p0/shots/d8_summary2.png','menus6_keep/shots/e4_summary2.png',[(1100,100,1920,760)]),
 ('15_double_overlap_fix','double_p1/shots/double.png','doublechk_p1/shots/double.png',[(1000,0,1920,420)]),
 ('16_wrong_form_fix_galar_darmanitan','galardarm_old/shots/galardarm.png','galardarm_new/shots/galardarm.png',[(1100,60,1760,520)]),
 ('17_wrong_form_fix_minior_meteor','minior_old/shots/minior.png','minior_new/shots/minior.png',[(1100,60,1760,520)]),
 ('18_wrong_form_fix_spiky_pichu','pichu_old/shots/pichu.png','pichu_new/shots/pichu.png',[(1100,60,1760,520)]),
 ('19_3d_battle_wild_brennans_settings','wild3d_p0/shots/wild3d.png','wild3d_p1/shots/wild3d.png',[(1150,120,1700,520),(250,330,850,760)]),
 ('20_1440p_double_battle','double1440_p0/shots/double.png','double1440_p1/shots/double.png',[(1333,0,2560,560)]),
 ('21_1440p_wild_battle','wild1440_p0/shots/wild.png','wild1440_p1/shots/wild.png',[(1533,160,2267,693)]),
 ('22_3d_battle_roxanne_brennans_settings','roxanne3d_p0/shots/roxanne3d_b.png','roxanne3d_p1/shots/roxanne3d_b.png',[(1000,0,1700,520)]),
 ('23_menus_evolution_start','evo_p0/shots/e04.png','evo_p1/shots/e04.png',[(560,0,1360,560)]),
 ('24_menus_evolution_silhouettes','evo_p0/shots/e28.png','evo_p1/shots/e28.png',[(560,0,1360,560)]),
 ('25_menus_evolution_end','evo_p0/shots/e42.png','evo_p1/shots/e42.png',[(560,0,1360,560)]),
 ('14_options_row_fix','menus5_p1/shots/d6_row_bw.png','menus6_keep/shots/e2_row_bw.png',[(0,700,1920,1080)]),
]
for name,a,b,boxes in items:
    if not (os.path.exists(a) and os.path.exists(b)):
        print('missing',name,a,b); continue
    shutil.copy(a,os.path.join(M,name+'_before.png')); shutil.copy(b,os.path.join(M,name+'_after.png'))
    for i,box in enumerate(boxes):
        fix='_fix' in name
        closeup(a,b,box,os.path.join(M,name+'_closeup%s.png'%('' if len(boxes)==1 else str(i+1))),*(('BEFORE THE FIX','AFTER THE FIX') if fix else ()))
print('ok')
