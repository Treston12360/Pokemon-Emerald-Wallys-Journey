#!/usr/bin/env python3
"""Project ARIA S-ITEMS (ground items) + S-MEGA-KANTO. Run from the repo root; idempotent (it only maps old -> new).

Owner rules (KANTO_TASKS.md S-ITEMS, 2026-11-14): Kanto's ground items fit a Champion - nothing weak (no 20 HP Potions);
useful items may repeat (mints, Bottle Caps, good healing, Full Heals, Rare Candies...). No TM repeats (TMs done earlier).
Hoenn's Poké-Ball-only rule turns any other ball into a plain Poké Ball when picked up, so ball pickups are wasted spots:
they get good held items and training items instead. HMs aren't needed in Kanto: Icefall Cave's HM07 gets a held item.
Owner 2026-11-30: the 11 Mega Stones nobody could get go into the approved item balls (MEGA below); items run overnight,
the full list is in docs/KANTO_ITEM_LIST.md for the owner's review.
Touches: data/scripts/item_ball_scripts_frlg.inc (item balls) and hidden items in data/maps/*_Frlg/map.json.
"""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MEGA = {  # item-ball script -> stone (owner-approved placement 2026-11-30)
    'PokemonMansion_B1F_EventScript_ItemFullRestore': 'ITEM_MEWTWONITE_X',
    'PokemonMansion_3F_EventScript_ItemMaxPotion': 'ITEM_MEWTWONITE_Y',
    'PowerPlant_EventScript_ItemMaxPotion': 'ITEM_ZERAORITE',
    'SeafoamIslands_B4F_EventScript_ItemUltraBall': 'ITEM_HEATRANITE',
    'SeafoamIslands_1F_EventScript_ItemIceHeal': 'ITEM_ABSOLITE_Z',
    'SafariZone_West_EventScript_ItemMaxPotion': 'ITEM_ZYGARDITE',
    'VictoryRoad_2F_EventScript_ItemGuardSpec': 'ITEM_DIANCITE',
    'VictoryRoad_2F_EventScript_ItemFullHeal': 'ITEM_GARCHOMPITE_Z',
    'VictoryRoad_3F_EventScript_ItemMaxRevive': 'ITEM_LUCARIONITE_Z',
    'RocketHideout_B3F_EventScript_ItemBlackGlasses': 'ITEM_DARKRANITE',
    'RocketHideout_B4F_EventScript_ItemMaxEther': 'ITEM_MAGEARNITE',
}
UPGRADE = {
    'ITEM_POTION': 'ITEM_MAX_POTION', 'ITEM_SUPER_POTION': 'ITEM_MAX_POTION', 'ITEM_HYPER_POTION': 'ITEM_FULL_RESTORE',
    'ITEM_ANTIDOTE': 'ITEM_FULL_HEAL', 'ITEM_PARALYZE_HEAL': 'ITEM_FULL_HEAL', 'ITEM_AWAKENING': 'ITEM_FULL_HEAL',
    'ITEM_BURN_HEAL': 'ITEM_FULL_HEAL', 'ITEM_ICE_HEAL': 'ITEM_FULL_HEAL', 'ITEM_LAVA_COOKIE': 'ITEM_FULL_HEAL',
    'ITEM_ETHER': 'ITEM_MAX_ETHER', 'ITEM_ELIXIR': 'ITEM_MAX_ELIXIR', 'ITEM_REVIVE': 'ITEM_MAX_REVIVE',
    'ITEM_REPEL': 'ITEM_MAX_REPEL', 'ITEM_STARDUST': 'ITEM_STAR_PIECE', 'ITEM_TINY_MUSHROOM': 'ITEM_BIG_MUSHROOM',
    'ITEM_PEARL': 'ITEM_BIG_PEARL', 'ITEM_ORAN_BERRY': 'ITEM_SITRUS_BERRY',
}
# wasted spots (balls, Escape Ropes, X items, Dire Hit, Guard Spec, the HM) -> this pool, in order
POOLED = {'ITEM_POKE_BALL', 'ITEM_GREAT_BALL', 'ITEM_ULTRA_BALL', 'ITEM_NET_BALL', 'ITEM_NEST_BALL', 'ITEM_ESCAPE_ROPE',
          'ITEM_X_ATTACK', 'ITEM_X_DEFEND', 'ITEM_X_SPEED', 'ITEM_X_SPECIAL', 'ITEM_X_ACCURACY', 'ITEM_DIRE_HIT',
          'ITEM_GUARD_SPEC', 'ITEM_HM07'}
HELD = ['ITEM_LIFE_ORB', 'ITEM_CHOICE_BAND', 'ITEM_CHOICE_SPECS', 'ITEM_CHOICE_SCARF', 'ITEM_FOCUS_SASH',
        'ITEM_ASSAULT_VEST', 'ITEM_ROCKY_HELMET', 'ITEM_EXPERT_BELT', 'ITEM_WEAKNESS_POLICY', 'ITEM_HEAVY_DUTY_BOOTS',
        'ITEM_EVIOLITE', 'ITEM_LIGHT_CLAY']
CYCLE = ['ITEM_ABILITY_CAPSULE', 'ITEM_BOTTLE_CAP', 'ITEM_EXP_CANDY_XL', 'ITEM_ADAMANT_MINT', 'ITEM_PP_MAX',
         'ITEM_MODEST_MINT', 'ITEM_BOTTLE_CAP', 'ITEM_JOLLY_MINT', 'ITEM_EXP_CANDY_XL', 'ITEM_TIMID_MINT',
         'ITEM_ABILITY_PATCH', 'ITEM_BOLD_MINT', 'ITEM_CALM_MINT', 'ITEM_GOLD_BOTTLE_CAP', 'ITEM_IMPISH_MINT',
         'ITEM_CAREFUL_MINT']
_pool = []
def pooled():
    if not _pool:
        _pool.extend(HELD + CYCLE * 4)
    return _pool.pop(0)

LOG = []

def new_item(old, where):
    if old in UPGRADE:
        n = UPGRADE[old]
    elif old in POOLED:
        n = pooled()
    else:
        return old
    LOG.append((where, old, n))
    return n

def item_balls():
    p = os.path.join(ROOT, 'data/scripts/item_ball_scripts_frlg.inc')
    out, label = [], None
    for line in open(p).read().split('\n'):
        m = re.match(r'^(\w+)::', line)
        if m: label = m.group(1)
        m = re.match(r'^(\tfinditem )(ITEM_\w+)(.*)$', line)
        if m and label:
            old = m.group(2)
            if label in MEGA:
                if old != MEGA[label]:
                    LOG.append((label, old, MEGA[label]))
                n = MEGA[label]
            else:
                n = new_item(old, label)
            line = m.group(1) + n + m.group(3)
        out.append(line)
    open(p, 'w').write('\n'.join(out))

def hidden_items():
    for p in sorted(glob.glob(os.path.join(ROOT, 'data/maps/*_Frlg/map.json'))):
        d = json.load(open(p)); changed = False
        for b in d.get('bg_events', []):
            if b.get('type') == 'hidden_item' and b.get('item', 'ITEM_NONE') != 'ITEM_NONE':
                n = new_item(b['item'], '%s hidden (%d,%d)' % (os.path.basename(os.path.dirname(p)), b['x'], b['y']))
                if n != b['item']:
                    b['item'] = n; changed = True
        if changed:
            open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')

def write_list():
    nice = lambda s: s.replace('ITEM_', '').replace('_', ' ').title()
    rows = ['| Where | Was | Now |', '|---|---|---|'] + ['| %s | %s | %s |' % (w, nice(o), nice(n)) for w, o, n in LOG]
    open(os.path.join(ROOT, 'docs/KANTO_ITEM_LIST.md'), 'w').write(
        '# Kanto ground items (S-ITEMS + S-MEGA-KANTO) - for the owner to review\n\n'
        'Generated by `tools/aria_kanto_items.py` (2026-11-30, overnight per the owner). Rules: KANTO_TASKS.md S-ITEMS.\n'
        'Weak items become their strongest version; ball pickups (turned into Poké Balls by the Poké-Ball-only rule),\n'
        'Escape Ropes, X items and the leftover HM become competitive held items first, then Ability Capsules, mints,\n'
        'Bottle Caps, Exp. Candy XL and PP Max. The 11 Mega Stones are in the owner-approved spots. TMs, Rare Candies,\n'
        'vitamins, key items, evolution items, valuables and berries other than Oran are unchanged. Not touched yet:\n'
        'what Kanto marts sell.\n\n%d changes:\n\n' % len(LOG) + '\n'.join(rows) + '\n')

if __name__ == '__main__':
    item_balls(); hidden_items()
    if LOG: write_list()   # a re-run changes nothing and keeps the list
    print(len(LOG), 'changes')
