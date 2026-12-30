"""The Abandoned Ship's and the S.S. Tidal's furniture (InsideShip tile set). Made by make_props.py (see there); ship_places.py finds
where it is drawn."""
from PIL import Image

from props_facility import flat, hexa, rim, rows
from wjkit import Prop, prop, tiles

SETS = ('general', 'inside_ship')
LINE = '#4a4a62'


def chair_back(p, x, z, turn=0):
    """the slatted chair, its back to the south: x its west side, z its front's foot"""
    wood, dark, lite, line = (p.color(v) for v in ('#bd8b39', '#946a39', '#d5bd83', LINE))
    slats = Image.new('RGBA', (12, 12), hexa('#bd8b39'))
    for i in range(12):
        slats.paste(hexa('#946a39' if i % 2 else '#bd8b39'), (i, 2, i + 1, 12))
        slats.paste(hexa('#bd8b39' if i % 2 else '#d5bd83'), (i, 0, i + 1, 2))
    f = p.add(rim(slats, LINE))
    seat = Image.new('RGBA', (12, 7), hexa('#bd8b39'))
    for i in range(0, 12, 2):
        seat.paste(hexa('#d5bd83'), (i, 0, i + 1, 7))
    s = p.add(rim(seat, LINE))
    p.box(x, 3, z - 1.8, x + 12, 15, z, f, line, dark, dark, f)
    p.box(x, 3, z - 8, x + 12, 6.4, z - 1.8, None, s, dark, dark, dark)
    for lx in (x + .3, x + 9.6):
        for lz in (z - 7.8, z - 2.2):
            p.box(lx, 0, lz, lx + 2.1, 3, lz + 2.1, wood, None, dark, dark, dark)


@prop
def ship_desk():
    """299,29A / 2A0,2A2: one whole desk with three drawers, a slatted chair before it.
    Brennan: "split in two needs to be one whole desk", "nothing changed still needs fixed" """
    p = Prop('ship_desk', 2, 2, 0x238)
    H, z0, z1 = 12, 14.6, 24
    top = rows(32, (5, '#cdcd94'), (4, '#eeeebd'))
    t = p.add(rim(top, LINE))
    edge = p.add(rim(rows(32, (3, '#9c9c73')), LINE))
    es = p.add(rim(rows(9, (3, '#9c9c73')), LINE))
    line, olive, moss, pale = (p.color(v) for v in (LINE, '#9c9c73', '#838352', '#cdcdc5'))
    p.box(0, H - 3, z0, 32, H, z1, edge, t, es, es, edge, line)
    # the drawers under it
    box = rim(rows(24, (1, '#9c9c73'), (3, '#cdcdc5')), LINE)
    for x in (7, 8, 15, 16):
        box.paste(hexa(LINE), (x, 0, x + 1, 2))
    box.paste(hexa(LINE), (11, 0, 13, 4))
    b = p.add(box)
    p.box(4, H - 7, z0 + .6, 28, H - 3, z1 - 1.2, b, None, line, line, b, line)
    for x in (.8, 27.6):
        leg = p.add(rim(rows(4, (3, '#838352'), (6, '#9c9c73')), LINE))
        for z in (z0 + .4, z1 - 4):
            p.box(x, 0, z, x + 3.6, H - 3, z + 3.6, leg, None, leg, leg, leg)
    chair_back(p, 10, 31.4)
    return p


@prop
def ship_bin():
    """277, 262, 235, 268, 27F: the round bin. Brennan: "fix model for trashcans looks deformed and partly still attached to the
    ground" """
    p = Prop('ship_bin', 1, 1, 0x238)
    body = Image.new('RGBA', (12, 10), hexa('#9cacd5'))
    for y in range(10):
        for x, v in enumerate('bfefeeeefefb'):
            body.putpixel((x, y), hexa({'b': LINE, 'f': '#9cacd5', 'e': '#737373'}[v]))
    body.paste(hexa('#ffffff'), (1, 0, 11, 1))
    body.paste(hexa(LINE), (0, 9, 12, 10))
    line, white, blue = (p.color(v) for v in (LINE, '#ffffff', '#9cacd5'))
    x, z, R, H = 6.5, 9, 5.7, 10
    p.lathe(x, z, [(R, H, 0), (R, 0, 1)], p.add(body), 16)
    p.lathe(x, z, [(R - .7, H, 0), (R, H, 1)], line, 16, project=False)
    p.lathe(x, z, [(3.5, H, 0), (R - .7, H, 1)], white, 16, project=False)
    p.lathe(x, z, [(2.7, H - 2, 0), (3.5, H, 1)], blue, 16, project=False)
    p.lathe(x, z, [(0, H - 5, 0), (2.5, H - 5, .5), (2.7, H - 2, 1)], line, 16, project=False)
    return p


@prop
def ship_stairs():
    """2A9.. 20E / 215,216 on the Tidal's lower deck: four open iron steps up to the east, on two beams, and the way out in the
    east wall they lead to. Brennan: "need to be 3D" """
    p = Prop('ship_stairs', 2, 1, 0x21D)
    grey, lite, line = (p.color(v) for v in ('#8b8b94', '#cdcdc5', LINE))
    end = 31.9
    for k in range(4):
        x0, y = 11.4 + 6 * k, 3 + 4 * k
        x1 = min(x0 + 5.2, end)
        top = Image.new('RGBA', (5, 16), hexa('#8b8b94'))
        if k == 1:
            top.paste(hexa('#cdcdc5'), (3, 7, 4, 15))
        if k > 1:
            top.paste(hexa('#cdcdc5'), (1, 6, 4, 14))
        p.box(x0, y - 1.6, .5, x1, y, 15.5, line, p.add(rim(top, LINE)), line, None if k == 3 else line, line, line)
    # the two beams under them, from the floor up into the wall
    slope, h = 4 / 6, 2.4
    for z0, z1 in ((2.6, 4.2), (11.8, 13.4)):
        a, b = 14.5, end
        yb = (b - a) * slope
        p.quad((a, 0, z1), (b, yb, z1), (b, yb - h, z1), (a + h / slope, 0, z1), grey)
        p.quad((b, yb, z0), (a, 0, z0), (a + h / slope, 0, z0), (b, yb - h, z0), grey)
        p.quad((a, 0, z0), (b, yb, z0), (b, yb, z1), (a, 0, z1), lite)
    # the way out: a dark opening in the wall, framed
    way = Image.new('RGBA', (16, 30), hexa('#2a2a3c'))
    way.paste(hexa(LINE), (0, 0, 16, 1))
    way.paste(hexa('#948341'), (0, 1, 16, 2))
    for x in (0, 15):
        way.paste(hexa(LINE), (x, 0, x + 1, 30))
    p.quad((end, 30, .3), (end, 30, 15.9), (end, 0, 15.9), (end, 0, .3), p.add(way))
    return p
