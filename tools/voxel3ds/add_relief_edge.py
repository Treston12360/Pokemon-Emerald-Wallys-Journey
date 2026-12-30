#!/usr/bin/env python3
"""Add (or replace) an edge fill in relief.bin, in place.

usage: add_relief_edge.py RELIEF.bin LAYOUT_ID EDGE METATILE [FIRST LAST] [--top PX]
  LAYOUT_ID: the layout's number in data/layouts/layouts.json, counted from 1 (Rustboro = 4).
  EDGE: W, E, N or S.  METATILE: hex or decimal; one id, or four comma-separated (the 2x2 block).
  FIRST LAST: the cells along the edge it covers (default: all of it).
  --flat: its top stays level out to the horizon (not rounded off); --sparse: a wood of it thinned; --scatter: only a few trees.
  --extrude: the cells stand as the map's edge cell on their row/column carried out (edge byte 0x10);
            --inset N with it: copy the cell N cells in from the edge instead (past an end piece).
            --by-slope with it (edge byte 0x20): the four metatiles are the drawing where the carried-out cell lies
            level, falls south, falls west, falls east (Project QA Change 14, Sootopolis's crater).
            --fall with it (edge byte 0x40, needs --top PX): the land goes down a level a cell from the map's edge to PX,
            the sea's level, and ends there; the four metatiles as with --by-slope (an island's or a mountain's side).
  --no-corner (edge byte 0x80): beside the map's own rows or columns alone, not past its corners (there the other edge's fill,
            or what stands there without one; Project QA Change 14, Mt. Chimney's sides under the north's plateau).
  Fills are looked up first match first: a ranged fill must come before a whole-edge one of the same edge
  (this script puts ranged fills first).
  --reach N: only N cells out from the edge (a fill without one covers the cells past it).
  --remove: take the fill of exactly FIRST LAST on that edge out (METATILE is not read, give 0).
  --top PX: where the fill's top stands, pixels over the map's base (default: water at the map's own sea level,
            anything else as the border is). A wood's trees stand two levels under it (the border block is two courses
            high): trees on ground 48 px up take --top 80, on 16 px up --top 48.

An edge fill is what the 3D view shows past a map's edge instead of the map's border block (voxel_relief.c
VoxelRelief_EdgeFill; Emerald 3DS's relief_fixes.json "edges"). Written by the generator; this adds one without
regenerating relief.bin (which needs the splices in README.md). Water metatiles (General 0x170) are flagged water.

Session 014PwRDj, 2026-11-19 (Brennan 14:23, POL-57: Route 121's south coast showed its border's trees standing in
the sea; and 13:30: "Sea all round" Mt Pyre).
"""
import struct, sys

WATER = {0x170, 0x0A1}   # 0x0A1: Mt Pyre's own sea (its border block)
EDGES = {'W': 1, 'E': 2, 'N': 4, 'S': 8}


def main():
    args = sys.argv[1:]
    top = None
    extra = 0
    if '--flat' in args:      # flags 8: its top level out to the horizon (Brennan 2026-11-22 21:54, Fallarbor's woods)
        extra |= 8
        args.remove('--flat')
    if '--scatter' in args:   # flags 1|4: a wood of it keeps only a few trees, the plateau's ground between them
        extra |= 5
        args.remove('--scatter')
    if '--sparse' in args:    # flags 4: a wood of it thinned, open patches between the trees (VoxelMesh_WoodGap)
        extra |= 4
        args.remove('--sparse')
    extrude = 0
    if '--extrude' in args:   # edge byte 0x10 (Project QA Change 13): the cells stand as the map's edge cell carried out
        extrude = 0x10        # - its heights and depth along the edge's line, this fill's drawing (VoxelEdgeFill.extrude)
        args.remove('--extrude')
    if '--by-slope' in args:
        assert extrude, '--by-slope goes with --extrude'
        extrude |= 0x20
        args.remove('--by-slope')
    if '--fall' in args:
        assert extrude and '--top' in args, '--fall goes with --extrude and --top'
        extrude |= 0x60
        args.remove('--fall')
    if '--no-corner' in args:
        extrude |= 0x80
        args.remove('--no-corner')
    remove = '--remove' in args   # take the fill of these cells (exactly FIRST LAST) out again
    if remove:
        args.remove('--remove')
    inset = None
    if '--inset' in args:     # with --extrude: copy the map cell N cells in from the edge (past an end piece)
        i = args.index('--inset')
        inset = int(args[i + 1])
        del args[i:i + 2]
    if '--top' in args:
        i = args.index('--top')
        top = int(args[i + 1])
        del args[i:i + 2]
    reach = 0
    if '--reach' in args:     # top bits 10-14: only this many cells out from the edge (Brennan 2026-11-23 12:18)
        i = args.index('--reach')
        reach = int(args[i + 1])
        del args[i:i + 2]
        assert 1 <= reach <= 31
    path, lid, edge, mts = args[0], int(args[1]), EDGES[args[2].upper()], args[3]
    mt = [int(m, 0) for m in mts.split(',')]
    if len(mt) == 1:
        mt *= 4
    first, last = (int(args[4]), int(args[5])) if len(args) >= 6 else (-1, -1)
    b = bytearray(open(path, 'rb').read())
    assert b[-4:] == b'CUTS'
    tail = len(b) - 8
    i = b.rfind(b'EDGE', 0, tail)
    assert i >= 0, 'no EDGE block'
    count = struct.unpack_from('<H', b, i + 4)[0]
    end = i + 8 + 18 * count
    assert end == tail, 'EDGE block is not last before the trailer'
    flags = (2 if top is not None else 0) | extra
    if inset is not None:
        assert extrude and top is None, '--inset goes with --extrude, without --top'
        top = inset   # (the top field, hasTop clear: VoxelEdgeFill.top is the inset)
    for k in range(4):
        if mt[k] in WATER:
            flags |= 1 << (4 + k)
    if remove:
        gone = [k for k in range(count) if struct.unpack_from('<H', b, i + 8 + 18 * k)[0] == lid
                and (b[i + 10 + 18 * k] & 0x0F) == edge and struct.unpack_from('<hh', b, i + 12 + 18 * k) == (first, last)]
        assert gone, 'no such fill'
        for k in reversed(gone):
            del b[i + 8 + 18 * k:i + 26 + 18 * k]
        struct.pack_into('<H', b, i + 4, count - len(gone))
        # (the trailer's own place is counted from the front: the table it names lies before the fills)
        open(path, 'wb').write(b)
        print('removed', len(gone), 'fill(s) of', lid, args[2], first, last)
        return
    assert (top or 0) < 1024 and (reach == 0 or (top or 0) >= 0)
    rec = struct.pack('<HBBhhH4H', lid, edge | extrude, flags, first, last, ((top or 0) | reach << 10) & 0xFFFF, *mt)
    for k in range(count):
        o = i + 8 + 18 * k
        l, e = struct.unpack_from('<HB', b, o)
        f, la, tp = struct.unpack_from('<hhH', b, o + 4)
        if l == lid and (e & 0x4F) == edge | (extrude & 0x40) and f == first and la == last and (0 if tp & 0x8000 else tp >> 10) == reach:
            b[o:o + 18] = rec
            break
    else:
        # (before the first fill of the same edge whose cells it overlaps: the first match wins, and a narrower fill
        # added over a whole-edge one - Safari Zone NE's woods, Change 13 - must come before it)
        at = end
        for k in range(count):
            o = i + 8 + 18 * k
            l, e = struct.unpack_from('<HB', b, o)
            f, la = struct.unpack_from('<hh', b, o + 4)
            if l == lid and (e & 0x0F) == edge and (f < 0 or first < 0 or (f <= last and first <= la)):
                at = o
                break
        b[at:at] = rec
        struct.pack_into('<H', b, i + 4, count + 1)
    # ranged fills first, those with a reach before them: the game takes the first fill of an edge that covers a cell
    # (voxel_relief.c)
    count = struct.unpack_from('<H', b, i + 4)[0]
    ents = [bytes(b[i + 8 + 18 * k:i + 26 + 18 * k]) for k in range(count)]
    def reach_of(e):
        tp = struct.unpack_from('<H', e, 8)[0]
        return 0 if tp & 0x8000 else tp >> 10
    # (and a side that falls before what lies past its foot)
    ents.sort(key=lambda e: (reach_of(e) == 0, struct.unpack_from('<h', e, 4)[0] < 0 and not e[2] & 0x40))
    b[i + 8:i + 8 + 18 * count] = b''.join(ents)
    open(path, 'wb').write(b)
    print('ok', lid, args[2], [hex(m) for m in mt], first, last, top, 'reach', reach)


if __name__ == '__main__':
    main()
