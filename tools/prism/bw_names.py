#!/usr/bin/env python3
"""Project Prism P2/P3: the game's species -> Pokemon Showdown's Black/White sprite file names.

Showdown's files (smogon/sprites src/sprites/gen5) are named  s<id>[-o<form>][-b][-f|-g][-s].gif|png
  <id>   the species name in Showdown's ID form (lower case, letters and digits only: "Mr. Mime" -> mrmime)
  -o...  a form (alola, galar, mega, mega_x, galar_zen, ...)      -b back      -f female      -g Gigantamax
  -s     shiny        .gif = animated, .png = still (used only when there is no .gif - as Showdown does)

The game's forms are SPECIES_<BASE>_<FORM> (include/constants/species.h); the base species' name comes from
src/data/pokemon/species_info/*.h (.speciesName). <FORM> becomes "-o" + form in lower case; _GMAX becomes "-g".
Anything that does not match a file is listed as missing (the report), never guessed.

usage: bw_names.py REPO GEN5_DIR OUT_HEADER OUT_REPORT.md
OUT_HEADER: src/platform/prism_bw_names.h - for every species with at least a front file: its file stem
(without "s", "-b", "-f", "-s" and the extension) and whether it is a Gigantamax ("-g").
"""
import os
import re
import sys
import unicodedata


def show_id(name):
    name = name.replace('♀', 'f').replace('♂', 'm')
    name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', name.lower())


def main(repo, gen5, out_h, out_md, aliases=False):
    text = open(os.path.join(repo, 'include/constants/species.h'), encoding='utf-8').read()
    consts = []   # (name, value) in order
    for m in re.finditer(r'^\s+(SPECIES_[A-Z0-9_]+)\s*=\s*(\d+),', text, re.M):
        consts.append((m.group(1), int(m.group(2))))
    names = {}
    info_dir = os.path.join(repo, 'src/data/pokemon/species_info')
    for fn in sorted(os.listdir(info_dir)):
        cur = None
        for line in open(os.path.join(info_dir, fn), encoding='utf-8'):
            m = re.match(r'\s+\[(SPECIES_[A-Z0-9_]+)\]\s*=', line)
            if m:
                cur = m.group(1)
            m = re.search(r'\.speciesName\s*=\s*_\("([^"]*)"\)', line)
            if m and cur and cur not in names:
                names[cur] = m.group(1)
    files = set(os.listdir(gen5))

    def has(stem, back=False, g=False, shiny=False):
        s = 's' + stem + ('-b' if back else '') + ('-g' if g else '') + ('-s' if shiny else '')
        if s + '.gif' in files:
            return 'gif'
        if s + '.png' in files:
            return 'png'
        return None

    # Checked by eye (tools/prism/bw_check_sheet.py, 2026-12-01): the name rule below gave these the wrong picture.
    #  DARMANITAN_GALAR_STANDARD: the plain file is Unova's Darmanitan; Galar's is darmanitan-ogalar.
    #  MINIOR_METEOR_RED: the plain file is Minior's red core; the meteor shell is minior-ometeor.
    #  PICHU_SPIKY_EARED: Showdown has no spiky-eared Pichu (the plain file is the ordinary one) -> missing (ask).
    FIXED = {'SPECIES_DARMANITAN_GALAR_STANDARD': 'darmanitan-ogalar', 'SPECIES_MINIOR_METEOR_RED': 'minior-ometeor',
             'SPECIES_PICHU_SPIKY_EARED': None}
    # Question 3(a) to Brennan (2026-12-01 night, docs/PRISM_TASKS.md): forms whose own picture IS in Showdown under
    # another name (checked by eye: Q3_found_under_other_names.png). NOT used until he says yes - then run with
    # --aliases (5th argument) and commit the header. The game also uses one picture for the pattern/cloak forms.
    Q3A = {'MINIOR_CORE_RED': 'minior', 'XERNEAS_ACTIVE': 'xerneas', 'MIMIKYU_TOTEM_DISGUISED': 'mimikyu-ototem',
           'OGERPON_TEAL': 'ogerpon', 'TERAPAGOS_NORMAL': 'terapagos', 'DUDUNSPARCE_TWO_SEGMENT': 'dudunsparce',
           'GIMMIGHOUL_CHEST': 'gimmighoul', 'SINISTCHA_UNREMARKABLE': 'sinistcha', 'PALAFIN_ZERO': 'palafin',
           'TATSUGIRI_CURLY': 'tatsugiri', 'SQUAWKABILLY_GREEN': 'squawkabilly', 'MAUSHOLD_THREE': 'maushold',
           'OINKOLOGNE_M': 'oinkologne', 'ZYGARDE_10_AURA_BREAK': 'zygarde-o10',
           'ZYGARDE_10_POWER_CONSTRUCT': 'zygarde-o10', 'ZYGARDE_50_POWER_CONSTRUCT': 'zygarde',
           'ROCKRUFF_OWN_TEMPO': 'rockruff-odusk', 'GRENINJA_BOND': 'greninja', 'VIVILLON_MEADOW': 'vivillon',
           'MOTHIM_SANDY': 'mothim', 'MOTHIM_TRASH': 'mothim'}
    for col in ('ORANGE', 'YELLOW', 'GREEN', 'BLUE', 'INDIGO', 'VIOLET'):
        Q3A['MINIOR_CORE_' + col] = 'minior-o' + col.lower()
        Q3A['MINIOR_METEOR_' + col] = 'minior-ometeor'
    for cream in ('RUBY_CREAM', 'MATCHA_CREAM', 'MINT_CREAM', 'LEMON_CREAM', 'SALTED_CREAM', 'RUBY_SWIRL',
                  'CARAMEL_SWIRL', 'RAINBOW_SWIRL'):
        Q3A['ALCREMIE_STRAWBERRY_' + cream] = 'alcremie-o' + cream.lower()
    for c, _v in consts:
        for base in ('SCATTERBUG', 'SPEWPA'):
            if c.startswith('SPECIES_' + base + '_'):
                Q3A[c[len('SPECIES_'):]] = base.lower()
    if aliases:
        FIXED.update({'SPECIES_' + k: v for k, v in Q3A.items()})

    def resolve(c, v):
        """the file stem and Gigantamax flag for SPECIES_<c>, or None (tries the longest names first)"""
        # the pictures Showdown has none for (tools/prism/missing_fill.py -> pc_data/prism/pokemon, copied into the
        # same folder by bw_fetch.sh): s x~<constant in lower case>
        if has('x~' + c[len('SPECIES_'):].lower()):
            return 'x~' + c[len('SPECIES_'):].lower(), False
        if c in FIXED:
            return (FIXED[c], False) if FIXED[c] is not None and has(FIXED[c]) else None
        parts = c[len('SPECIES_'):].lower().split('_')
        if parts[-1] == 'gmax':
            for k in range(len(parts) - 1, 0, -1):
                b = '_'.join(parts[:k])
                if has(b, g=True):
                    return b, True
            return None
        # the whole name as a species of its own (nidoran_f, mr_mime, tapu_bulu, porygon_z, ...)
        if has('_'.join(parts)):
            return '_'.join(parts), False
        # a form: <base>-o<form>, the base as long as possible
        for k in range(len(parts) - 1, 0, -1):
            b, form = '_'.join(parts[:k]), '_'.join(parts[k:])
            if has(b + '-o' + form):
                return b + '-o' + form, False
        # a national species whose game name carries its first form (arceus_normal, flabebe_red, mothim_plant):
        # Showdown's plain file is that form
        if v <= 1025:
            for k in range(len(parts) - 1, 0, -1):
                b = '_'.join(parts[:k])
                if has(b):
                    return b, False
        return None

    rows, missing = [], []
    # not in the game: no picture wanted (Brennan 2026-12-02 22:38: "remove shadow lugia as he is not available.")
    LEFT_OUT = {'SPECIES_LUGIA_SHADOW'}
    for c, v in consts:
        if v == 0 or c in ('SPECIES_EGG', 'SPECIES_NONE') or c.endswith('_START') or c.endswith('_END') or c in LEFT_OUT:
            continue
        r = resolve(c, v)
        if r is None:
            missing.append((c, v, '-'))
            continue
        stem, g = r
        front = has(stem, g=g)
        rows.append((c, v, stem, g, front, has(stem, True, g), has(stem, g=g, shiny=True),
                     has(stem, True, g, True), not g and ('s' + stem + '-f.gif' in files or 's' + stem + '-f.png' in files)))

    with open(out_h, 'w') as f:
        f.write('// Generated by tools/prism/bw_names.py - do not edit.\n')
        f.write("// Project Prism: each species' Pokemon Showdown Black/White sprite name (file s<name>[-b][-f|-g][-s].gif|png).\n")
        f.write('// flags: 1 Gigantamax ("-g" instead of a form), 2 has a female picture ("-f").\n')
        f.write('static const struct { u16 species; u8 flags; const char *name; } sPrismBwNames[] = {\n')
        for c, v, stem, g, *_rest in rows:
            fem = _rest[-1]
            f.write('    {%s, %d, "%s"},\n' % (c, (1 if g else 0) | (2 if fem else 0), stem))
        f.write('};\n')

    anim = sum(1 for r in rows if r[4] == 'gif')
    with open(out_md, 'w') as f:
        f.write('# Black/White sprite coverage (tools/prism/bw_names.py)\n\n')
        f.write('Pokemon Showdown smogon/sprites src/sprites/gen5 against the game\'s %d species and forms.\n\n'
                % (len(rows) + len(missing)))
        f.write('- With a front picture: **%d** (%d animated, %d still -> breathing)\n' % (len(rows), anim, len(rows) - anim))
        f.write('- Back picture missing for: %d; shiny front missing: %d; shiny back missing: %d\n'
                % (sum(1 for r in rows if not r[5]), sum(1 for r in rows if not r[6]), sum(1 for r in rows if not r[7])))
        f.write('- **No Black/White picture found: %d** (these keep the game\'s own sprite; list below)\n\n' % len(missing))
        f.write('| Species constant | # | Looked for |\n|---|---|---|\n')
        for c, v, w in missing:
            f.write('| %s | %d | %s |\n' % (c, v, w))
    print('rows', len(rows), 'animated', anim, 'missing', len(missing))


if __name__ == '__main__':
    main(*sys.argv[1:5], aliases=len(sys.argv) > 5 and sys.argv[5] == '--aliases')
