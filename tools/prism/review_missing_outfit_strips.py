# Project Prism day-37 review sheet: each visible outfit's Black-White walking next to today's strips that have no
# Black-White version (Prism_OwGfxInfo returns NULL for them). Writes /home/claude/review37/fix/missing37_*.png.
from PIL import Image, ImageDraw, ImageFont
R='/home/claude/pokemon-emerald-wallys-journey/graphics/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
TEN=['ethan','lyra','lucas','dawn','hilbert','hilda','nate','rosa','elio','selene']
MISS={w:['acro_bike','watering','decorating'] for w in TEN}
MISS['calem']=['surfing','field_move','acro_bike','watering','decorating']
MISS['serena']=['mach_bike','surfing','field_move','acro_bike','watering','decorating']
LAB={'mach_bike':'Mach Bike','acro_bike':'Acro Bike','surfing':'surfing','field_move':'field move','watering':'watering','decorating':'decorating'}
PICK={'mach_bike':[0,1,2],'acro_bike':[0,1,2,9,10],'surfing':[0,2,4],'field_move':[0,1,2,3,4],'watering':[0,2,4],'decorating':[0]}
K=4
def today(w,s):
    im=Image.open(R+'object_events/pics/people/wj_outfits/%s/%s.png'%(w,s)).convert('RGBA')
    fw=16 if s=='decorating' else 32
    # transparent = palette index 0 colour
    p=Image.open(R+'object_events/pics/people/wj_outfits/%s/%s.png'%(w,s)); pal=p.getpalette()[:3]
    px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x,y][:3]==tuple(pal): px[x,y]=(0,0,0,0)
    return [im.crop((i*fw,0,i*fw+fw,32)) for i in PICK[s] if i*fw<im.width]
def bw(w):
    im=Image.open(R+'prism/ow/%s/normal.png'%w).convert('RGBA'); fs=im.height
    return [im.crop((i*fs,0,i*fs+fs,fs)) for i in (0,1,2)]
def row(w):
    secs=[('Black-White now (walking)',bw(w),(214,240,224))]+[('today\'s '+LAB[s]+' (no Black-White)',today(w,s),(255,255,255)) for s in MISS[w]]
    H=32*K+64
    tmp=ImageDraw.Draw(Image.new('RGB',(1,1)))
    widths=[max(sum(f.width*K+4 for f in fr)+8, int(tmp.textlength(lab,font=FS))+6) for lab,fr,bg in secs]
    W=10+sum(wd+16 for wd in widths)+10
    t=Image.new('RGB',(W,H),(240,242,238)); d=ImageDraw.Draw(t)
    d.text((10,4),w.capitalize(),fill=(10,20,16),font=F)
    x=10
    for (lab,fr,bg),wd in zip(secs,widths):
        d.rectangle((x,48,x+wd,H-4),fill=bg); d.text((x+2,30),lab,fill=(140,30,30) if 'today' in lab else (15,107,68),font=FS)
        xx=x+4
        for f in fr:
            g=f.resize((f.width*K,f.height*K),Image.NEAREST); t.paste(g,(xx,H-6-g.height),g); xx+=g.width+4
        x+=wd+16
    return t
rows=[row(w) for w in TEN+['calem','serena']]
for part,(a,b) in enumerate([(0,6),(6,12)]):
    sub=rows[a:b]; W=max(r.width for r in sub)+20; H=60+sum(r.height+10 for r in sub)
    S=Image.new('RGB',(max(W,1300),H),(250,250,250)); d=ImageDraw.Draw(S)
    d.text((10,14),'Player outfits: the pictures with no Black-White version yet (today\'s shows in the game) - %d of 2'%(part+1),fill=(15,107,68),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22))
    y=56
    for r in sub: S.paste(r,(10,y)); y+=r.height+10
    S.save('/home/claude/review37/fix/missing37_%d.png'%(part+1)); print(S.size)
