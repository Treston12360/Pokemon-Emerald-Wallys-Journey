"""Single pieces for single rooms: benches, bins, signs ... Made by make_props.py (see there); where they stand: places_rooms.json."""
from PIL import Image

from wjkit import Art, Prop, paint, prop, tiles

LINE = '#414a6a'


def hexa(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def plate(w, h, fill, line=LINE, edges='nesw'):
    """a flat picture in one colour with an outline on the edges named"""
    im = Image.new('RGBA', (w, h), hexa(fill))
    for x in range(w):
        if 'n' in edges:
            im.putpixel((x, 0), hexa(line))
        if 's' in edges:
            im.putpixel((x, h - 1), hexa(line))
    for y in range(h):
        if 'w' in edges:
            im.putpixel((0, y), hexa(line))
        if 'e' in edges:
            im.putpixel((w - 1, y), hexa(line))
    return im


@prop
def cable_bench():
    """The green bench along the west wall of the cable car stations (Facility 30B, 313; it stands in rows 1 and 2 of its three). Brennan,
    on what stuck out behind the old one: "portion looks extra"."""
    p = Prop('cable_bench', 1, 3)
    pic = Art('CableCarStation').cut(0, 112, 16, 160)
    c = {k: p.color(v) for k, v in dict(line=LINE, g='#4ab462', h='#6ade73', e='#bdeeb4', d='#398352', leg='#8b94a4', shade='#62627b').items()}
    Z0, Z1 = 19.0, 39.0
    for x in (5, 12):
        for z in (Z0 + 1.5, Z1 - 3.5):
            p.box(x, 0, z, x + 2, 3, z + 2, c['leg'], None, c['shade'], c['shade'], c['shade'])
    p.box(4, 2.6, Z0, 15, 3.6, Z1, c['line'], None, None, c['line'], c['line'], c['line'])
    top = pic.crop((4, 14, 15, 23))                               # one cushion as drawn, a darker rim round it
    for x in range(11):
        for y in range(9):
            if x == 10 or y == 8:
                top.putpixel((x, y), hexa('#4ab462'))
    t = p.add(top)
    south, east = p.add(paint('''
        ggggggggggg
        ggggggggggg
        ddddddddddd''', g='#4ab462', d='#398352')), p.add(paint('''
        ggggggggg
        hhhhhhhhh
        ddddddddd''', g='#6ade73', h='#4ab462', d='#398352'))
    for z in (Z0 + .3, Z0 + 10.2):
        p.box(4, 3.6, z, 14.8, 6.8, z + 9.5, south, t, None, east, south)
    back = p.add(paint('''
        llll
        ehhl
        ehhl
        ehhl
        ehhl
        ehhl
        gggl
        gggl
        llll''', l=LINE, e='#bdeeb4', h='#6ade73', g='#4ab462'))
    front = plate(20, 9, '#6ade73')
    for x in range(1, 19):
        front.putpixel((x, 1), hexa('#bdeeb4'))
        front.putpixel((x, 7), hexa('#4ab462'))
    for y in range(1, 8):
        front.putpixel((10, y), hexa('#4ab462'))
    f = p.add(front)
    p.box(0.2, 3, Z0, 4, 12, Z1, back, p.add(plate(4, 20, '#bdeeb4')), f, f, back)
    p.box(1, 0, Z0 + 1.5, 3, 3, Z0 + 3.5, c['leg'], None, c['shade'], c['shade'], c['shade'])
    p.box(1, 0, Z1 - 3.5, 3, 3, Z1 - 1.5, c['leg'], None, c['shade'], c['shade'], c['shade'])
    return p
