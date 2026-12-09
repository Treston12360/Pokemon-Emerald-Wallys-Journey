# Render a 2D view (W x H map pixels) around a tile, as the game's raw BGR555 field picture would be
# (layers 0+1 only, no sprites, no animations, no seasonal recolor). For the Gamma 2D washout sweep.
import struct, json, sys, os, re, glob
from PIL import Image
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))+'/'
LAY={l['id']:l for l in json.load(open(R+'data/layouts/layouts.json'))['layouts'] if l}
_cache={}
def tsdir(label):
    n=re.sub(r'(?<!^)(?=[A-Z])','_',label.replace('gTileset_','')).lower().replace('__','_')
    c=[x for x in glob.glob(R+'data/tilesets/*/'+n) if os.path.isdir(x)]
    if not c:
        # look the label up in headers.h -> graphics paths
        h=open(R+'src/data/tilesets/headers.h').read()
        m=re.search(r'const struct Tileset '+re.escape(label)+r'\s*=\s*\{(.*?)\};',h,re.S)
        tiles=re.search(r'\.tiles\s*=\s*(\w+)',m.group(1)).group(1)
        g=open(R+'src/data/tilesets/graphics.h').read()
        p=re.search(re.escape(tiles)+r'\[\]\s*=\s*INCGFX_U32\("([^"]+)"',g).group(1)
        c=[R+os.path.dirname(p)]
    d=c[0].replace(R,'')
    return d+'/tiles.png', [d+'/palettes/%02d.pal'%i for i in range(16)], d+'/metatiles.bin'
def loadpal(f):
    try: L=open(R+f).read().split()[3:]
    except Exception: return [(0,0,0)]*16
    return [tuple(int(v)>>3 for v in L[j*3:j*3+3]) for j in range(16)]
def tiles_of(path):
    if path not in _cache:
        im=Image.open(R+path)
        if im.mode!='P': im=im.convert('P')
        _cache[path]=im
    return _cache[path]
def render(mapname, px, py, VW=384, VH=216):
    m=json.load(open(R+f'data/maps/{mapname}/map.json'))
    lay=LAY[m['layout']]
    frlg=lay.get('layout_version')=='frlg'
    NT=640 if frlg else 512; NM=640 if frlg else 512; NP=7 if frlg else 6
    pt,ppal,pm=tsdir(lay['primary_tileset']); st,spal,sm=tsdir(lay['secondary_tileset'])
    pal=[loadpal(ppal[i]) if i<NP else loadpal(spal[i]) for i in range(16)]
    tp=tiles_of(pt); ts=tiles_of(st)
    tpd=tp.load(); tsd=ts.load()
    mp=open(R+pm,'rb').read(); ms=open(R+sm,'rb').read()
    blk=open(R+lay['blockdata_filepath'],'rb').read(); W=lay['width']; H=lay['height']
    bor=open(R+lay['border_filepath'],'rb').read()
    BW=lay.get('border_width',2); BH=lay.get('border_height',2)
    bg=pal[0][0]
    out=[bg]*(VW*VH)
    # top-left map pixel of the view: player tile centre at view centre
    x0=px*16+8-VW//2; y0=py*16+8-VH//2
    tx0=x0//16; ty0=y0//16; tx1=(x0+VW-1)//16; ty1=(y0+VH-1)//16
    for ty in range(ty0,ty1+1):
      for tx in range(tx0,tx1+1):
        if 0<=tx<W and 0<=ty<H:
            mt=struct.unpack_from('<H',blk,(ty*W+tx)*2)[0]&0x3ff
        else:
            mt=struct.unpack_from('<H',bor,(((ty%BH)*BW)+(tx%BW))*2)[0]&0x3ff
        b,o=(mp,mt) if mt<NM else (ms,mt-NM)
        if (o*8+8)*2>len(b): continue
        e=[struct.unpack_from('<H',b,(o*8+k)*2)[0] for k in range(8)]
        for layer in (0,1):
          for k in range(4):
            v=e[layer*4+k]; n=v&0x3ff
            if n<NT: img,dat,bn=tp,tpd,n
            else: img,dat,bn=ts,tsd,n-NT
            tw=img.width//8; sx=(bn%tw)*8; sy=(bn//tw)*8
            if sy>=img.height: continue
            hf=(v>>10)&1; vf=(v>>11)&1; p=pal[(v>>12)&15]
            for j in range(8):
              yy=ty*16+(k//2)*8+j-y0
              if yy<0 or yy>=VH: continue
              for i in range(8):
                xx=tx*16+(k%2)*8+i-x0
                if xx<0 or xx>=VW: continue
                c=dat[sx+(7-i if hf else i), sy+(7-j if vf else j)] & 15
                if c==0:
                    if layer==1: continue
                    col=bg
                else: col=p[c]
                out[yy*VW+xx]=col
    return out
def save_raw(out, path):
    with open(path,'wb') as f:
        f.write(b''.join(struct.pack('<H', r | (g<<5) | (b<<10)) for (r,g,b) in out))
def to_img(out, VW, VH):
    im=Image.new('RGB',(VW,VH)); im.putdata([(r<<3,g<<3,b<<3) for (r,g,b) in out]); return im
if __name__=='__main__':
    o=render(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    save_raw(o, sys.argv[4]); to_img(o,384,216).save(sys.argv[4]+'.png')
