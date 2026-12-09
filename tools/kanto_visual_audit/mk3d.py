import json,os,sys
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__))
maps=json.load(open(os.path.join(HERE,'audit_maps.json')))
os.makedirs('sheets3d',exist_ok=True)
per=24; a,b=int(sys.argv[1]),int(sys.argv[2])
for s0 in range(a,b,per):
    sh=Image.new('RGB',(6*320,4*195),(0,0,0)); d=ImageDraw.Draw(sh)
    for k,i in enumerate(range(s0,min(s0+per,len(maps)))):
        x,y=(k%6)*320,(k//6)*195
        p='audit3d/a%03d.png'%i
        if os.path.exists(p): sh.paste(Image.open(p).resize((320,180)),(x,y))
        d.text((x+2,y+181),'%d %s'%(i,maps[i][0][4:][:44]),fill=(255,255,0))
    sh.save('sheets3d/s%03d.png'%s0)
