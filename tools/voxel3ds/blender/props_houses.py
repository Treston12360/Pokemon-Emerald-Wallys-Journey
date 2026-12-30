"""The houses' furniture: cabinets, shelves, chests of drawers. Made by make_props.py (see there); where each stands is worked out from
the maps by furniture_places.py, for every room that has it drawn.

Brennan, on the back walls of the houses: "shelving and cabinet needs to be 3D", "needs to be 3D". The old ones were their drawing folded
once over a box 7 px deep, or only painted on the wall. These are the drawing's own pixels again, but built: glass doors and compartments
set back, books that stand in them, drawers and knobs that stand out, a top that laps over.
"""
from PIL import Image

from wjkit import Prop, paint, prop, tiles

SETS = ('building', 'generic_building')
WALL = 32                                      # the back wall's foot, px from the model's first row (its rows 0 and 1 are the wall)
DEEP = 10                                      # (people stand right before them, in the row their feet are drawn in)


def drawing(spec):
    """the drawing of a piece, its own pixels only: the wall and the floor at its corners taken for its outline"""
    im = tiles(SETS, spec)
    wall = {im.getpixel((0, 8)), im.getpixel((0, 0)), im.getpixel((im.width - 1, 8))}
    for y in range(11, im.height):
        for x in list(range(2)) + list(range(im.width - 2, im.width)):
            if im.getpixel((x, y)) in wall:
                im.putpixel((x, y), hexa('#414a6a'))
    return im


def hexa(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def framed(p, w, h, fill, line='#414a6a'):
    im = Image.new('RGBA', (w, h), hexa(fill))
    for x in range(w):
        im.putpixel((x, 0), hexa(line))
        im.putpixel((x, h - 1), hexa(line))
    for y in range(h):
        im.putpixel((0, y), hexa(line))
        im.putpixel((w - 1, y), hexa(line))
    return p.add(im)


def body(p, x0, x1, H, side, front, holes=(), inside=None, low=0, line='#414a6a'):
    """the case itself: from the wall DEEP px out, H high (from `low` up), its front the picture with its openings"""
    s = framed(p, DEEP, H - low, side, line)
    p.box(x0, low, WALL, x1, H, WALL + DEEP, None, None, s, s.flip(), None)
    p.face(front, x0, low, WALL + DEEP, holes, inside)


def lid(p, x0, x1, H, pic, edge, over=0.7, thick=1.4, line='#414a6a'):
    """its top: a board that laps over a little; pic: the drawn top, stretched to the depth"""
    e = p.color(edge)
    t = pic.resize((pic.width, DEEP + 1), Image.NEAREST)
    p.box(x0 - over * .5, H, WALL, x1 + over * .5, H + thick, WALL + DEEP + over, e, p.add(t), e, e)


def books(p, im, x0, foot, back, front):
    """what stands in a compartment, as drawn: every run of colour in the picture `im` (its ground dark) a book"""
    dark = hexa('#414a6a')
    x = 0
    while x < im.width:
        col = [im.getpixel((x, y)) for y in range(im.height)]
        if all(c == dark for c in col):
            x += 1
            continue
        n = x + 1
        while n < im.width and [im.getpixel((n, y)) for y in range(im.height)] == col:
            n += 1
        ys = [y for y, c in enumerate(col) if c != dark]
        piece = im.crop((x, ys[0], n, ys[-1] + 1))
        lean = 0.0 if (x * 7) % 3 else 0.6                       # (not all of them pushed in as far)
        top = tuple(min(255, int(v * 1.12) + 12) for v in col[ys[0]][:3])
        side = tuple(int(v * .82) for v in col[ys[0]][:3])
        p.box(x0 + x, foot, back, x0 + n, foot + len(ys), front - lean, p.add(piece), p.color(top), p.color(side), p.color(side))
        x = n


@prop
def house_cabinet():
    """The yellow cabinet with two sliding glass doors over two brown drawers (Building/GenericBuilding 366,367 / 36E,36F / 376,377)."""
    p = Prop('house_cabinet', 2, 3)
    pic = drawing('366,367;36E,36F;376,377')
    front = pic.crop((0, 20, 32, 40))
    front.paste(hexa('#414a6a'), (0, 19, 32, 20))
    glass = [(3, 2, 16, 10, 1.0), (17, 2, 29, 10, 2.0)]
    drawers = [(3, 13, 15, 17, 0.8), (17, 13, 29, 17, 0.8)]
    body(p, 0, 32, 20, '#b05a2a', front, glass + drawers, p.color('#8b4a2a'))
    lid(p, 0, 32, 20, pic.crop((0, 12, 32, 19)), '#f6b431')
    knob = p.add(pic.crop((12, 34, 14, 36)))
    knob2 = p.add(pic.crop((18, 34, 20, 36)))
    for x, k in ((12, knob), (18, knob2)):
        p.box(x, 4, WALL + DEEP - .8, x + 2, 6, WALL + DEEP + .9, k, p.color('#d5cd62'), p.color('#947329'), p.color('#947329'))
    for x in (6, 26):                          # the doors' grips
        p.box(x, 13, WALL + DEEP - 2, x + 1, 15, WALL + DEEP + .4, p.color('#414a6a'), p.color('#62627b'), p.color('#414a6a'), p.color('#414a6a'))
    return p


def bookshelf(name, spec, frame, inside, stripes=True):
    p = Prop(name, 2, 3)
    pic = drawing(spec)
    front = pic.crop((0, 18, 32, 40))
    front.paste(hexa('#414a6a'), (0, 21, 32, 22))
    dark = Image.new('RGBA', (26, 7), hexa('#414a6a'))
    body(p, 0, 32, 22, inside, front, [(3, 2, 29, 9, 8, dark), (3, 11, 29, 18, 8, dark)], p.color(inside))
    Z = WALL + DEEP
    books(p, pic.crop((3, 21, 29, 26)), 3, 13, Z - 7.5, Z - 1.6)
    books(p, pic.crop((3, 30, 29, 35)), 3, 4, Z - 7.5, Z - 1.6)
    lid(p, 0, 32, 22, pic.crop((0, 12, 32, 18)), '#acdee6' if stripes else frame)
    return p


@prop
def house_shelf():
    """The teal bookshelf with its two rows of books (379,37A / 381,382 / 389,38A)."""
    return bookshelf('house_shelf', '379,37A;381,382;389,38A', '#629c8b', '#4a7b73')


@prop
def house_shelf_green():
    """The same shelf in green (2C8,2C9 / 276,277 / 2D8,2D9)."""
    p = bookshelf('house_shelf_green', '2C8,2C9;276,277;2D8,2D9', '#6a8b31', '#41622a')
    return p


@prop
def house_chest():
    """The chest with three rows of drawers on short legs (364,365 / 36C,36D / 374,375), 23 px wide."""
    p = Prop('house_chest', 2, 3)
    pic = drawing('364,365;36C,36D;374,375')
    front = pic.crop((1, 18, 24, 36))
    body(p, 1, 24, 22, '#8b6a29', front, low=4)
    lid(p, 1, 24, 22, pic.crop((1, 11, 24, 18)), '#bdac52')
    Z = WALL + DEEP
    side, top = p.color('#947329'), p.color('#d5cd62')
    for x0, y0, x1, y1 in ((4, 20, 9, 23), (10, 20, 15, 23), (16, 20, 21, 23), (4, 26, 12, 28), (13, 26, 21, 28), (4, 31, 12, 33), (13, 31, 21, 33)):
        p.box(x0, 40 - y1, Z, x1, 40 - y0, Z + .9, p.add(pic.crop((x0, y0, x1, y1))), top, side, side, None, p.color('#414a6a'))
    line = p.color('#414a6a')
    leg = p.color('#8b6a29')
    for x in (1, 21):
        for z in (WALL + 1, Z - 3):
            p.box(x, 0, z, x + 3, 4, z + 3, leg, None, line, line)
    p.box(4, 3, Z - 1, 21, 4, Z, line, None, None, None, None, line)
    p.quad((1, 4, Z), (24, 4, Z), (24, 4, WALL), (1, 4, WALL), line)
    return p


@prop
def house_drawer_green():
    """The green one: a compartment with books over a drawer (349 / 351)."""
    p = Prop('house_drawer_green', 1, 3)
    pic = drawing('-;349;351')
    front = pic.crop((0, 24, 16, 40))
    front.paste(hexa('#414a6a'), (0, 15, 16, 16))
    body(p, 0, 16, 16, '#527329', front, [(3, 3, 13, 7, 7, Image.new('RGBA', (10, 4), hexa('#414a6a')))], p.color('#41622a'))
    Z = WALL + DEEP
    books(p, pic.crop((3, 27, 13, 31)), 3, 9, Z - 6.5, Z - 1.2)
    p.box(3, 3, Z, 13, 6, Z + 1, p.add(pic.crop((3, 34, 13, 37))), p.color('#e6de83'), p.color('#ac8b39'), p.color('#ac8b39'), None, p.color('#414a6a'))
    p.box(7, 5, Z + 1, 9, 6, Z + 1.8, p.color('#414a6a'), p.color('#62627b'), p.color('#414a6a'), p.color('#414a6a'))
    lid(p, 0, 16, 16, pic.crop((0, 17, 16, 23)), '#83ac4a')
    return p


@prop
def house_drawer_brown():
    """The small brown one with two drawers (348 / 350)."""
    p = Prop('house_drawer_brown', 1, 3)
    pic = drawing('-;348;350')
    front = pic.crop((0, 25, 16, 39))
    body(p, 0, 16, 15, '#8b6a29', front, low=1)
    Z = WALL + DEEP
    side = p.color('#8b8b8b')
    for y in (27, 33):
        p.box(3, 40 - y - 3, Z, 13, 40 - y, Z + 1, p.add(pic.crop((3, y, 13, y + 3))), p.color('#dedeac'), side, side, None, p.color('#414a6a'))
        p.box(7, 40 - y - 2, Z + 1, 10, 40 - y - 1, Z + 1.8, p.add(pic.crop((7, y + 1, 10, y + 2))), p.color('#e6def6'), side, side)
    lid(p, 0, 16, 15, pic.crop((0, 18, 16, 24)), '#bdac52')
    line = p.color('#414a6a')
    for x in (0, 12):
        for z in (WALL + 1, Z - 3):
            p.box(x, 0, z, x + 4, 1, z + 3, line, None, line, line)
    p.quad((0, 1, Z), (16, 1, Z), (16, 1, WALL), (0, 1, WALL), line)
    return p


@prop
def house_table_striped():
    """The table of five planks (36A,36B / 372,373). Brennan, between the first two planks of the old one: "looks see through line needs
    to be a brown line like the rest of the table"."""
    p = Prop('house_table_striped', 2, 2)
    pic = drawing('36A,36B;372,373')
    line = hexa('#414a6a')
    top = pic.crop((1, 1, 31, 24))
    for x in range(30):
        top.putpixel((x, 0), line)
        top.putpixel((x, 22), line)
    for y in range(23):
        top.putpixel((0, y), line)
        top.putpixel((29, y), line)
    front = Image.new('RGBA', (30, 4), line)
    for x in range(1, 29):                     # the planks' ends, in the drawing's two browns, a dark line between them
        k = x + 1
        c = line if k in (6, 12, 19, 25) else hexa('#ac8b39' if 6 < k < 12 or 19 < k < 25 else '#947329')
        for y in range(3):
            front.putpixel((x, y), c)
    side = framed(p, 23, 4, '#947329')
    dark = p.color('#414a6a')
    p.box(1, 3, 8, 31, 7, 31, p.add(front), p.add(top), side, side.flip(), None, dark)
    leg = framed(p, 4, 3, '#ac8b39')
    for x in (2, 26):
        for z in (9, 26):
            p.box(x, 0, z, x + 4, 3, z + 4, leg, None, leg, leg)
    return p
