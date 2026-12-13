import re, sys
from PIL import Image
R='/home/claude/wj-prism/'
s=open(R+'src/data/wj_outfits.h').read()
blocks=re.findall(r'\[WJ_OUTFIT_(\w+)\] = \{(.*?)\n    \},', s, re.S)
LC={1:(255,160,40),2:(230,30,30),3:(30,80,255)}
tiles=[]
for name,body in blocks:
    n=name.lower()
    hasback='hasBack = TRUE' in body
    for kind in (['back','front'] if hasback else ['front']):
        m=re.search(r'\.%sLayers = \{([^}]*)\}'%kind, body)
        if not m: continue
        lay=[int(x) for x in m.group(1).split(',')]
        try: im=Image.open(R+'graphics/trainers/wj_outfits/%s_%s.png'%(n,kind))
        except Exception as e: continue
        if im.mode!='P': continue
        rgb=im.convert('RGB'); px=im.load(); out=Image.new('RGB',im.size)
        for y in range(im.height):
            for x in range(im.width):
                i=px[x,y]
                if i==0: out.putpixel((x,y),(255,255,255)); continue
                L=lay[i] if i<16 else 0
                if L in LC: out.putpixel((x,y),LC[L])
                else:
                    r,g,b=rgb.getpixel((x,y)); v=(r+g+b)//3; out.putpixel((x,y),(v,v,v))
        w=im.width
        if kind=='front' and im.height>w: rgb=rgb.crop((0,0,w,w)); out=out.crop((0,0,w,w))
        if kind=='back': rgb=rgb.crop((0,0,64,64)); out=out.crop((0,0,64,64))
        t=Image.new('RGB',(2*rgb.width+4,rgb.height+12),(255,255,255)); t.paste(rgb,(0,12)); t.paste(out,(rgb.width+4,12))
        from PIL import ImageDraw; ImageDraw.Draw(t).text((1,0),n+' '+kind,fill=(0,0,0))
        tiles.append(t.resize((t.width*2,t.height*2),Image.NEAREST))
W=max(t.width for t in tiles); cols=4; rows=(len(tiles)+cols-1)//cols; H=max(t.height for t in tiles)
c=Image.new('RGB',(W*cols,H*rows),(255,255,255))
for i,t in enumerate(tiles): c.paste(t,((i%cols)*W,(i//cols)*H))
c.save(sys.argv[1]); print(c.size, len(tiles))
