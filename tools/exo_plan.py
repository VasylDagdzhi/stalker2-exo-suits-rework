# -*- coding: utf-8 -*-
"""Plan the Panzer-style tree for the other nine exoskeletons (review only, nothing is built from this yet).

Rules (2026-11-29):
  * Same four columns and roles as the Panzer (panzer_nodes.NEW); the modules column is untouched.
  * Same material = same protection: every layer adds the Panzer's ABSOLUTE gain, re-expressed as % of each suit's base.
    Thicker heavy-class versions (Varta battle exo + heavy exos) add 25% more and already weigh more (W_* heavy table).
  * Vanilla upgrades are reused for the matching role (saves keep them); vanilla blueprint requirements cannot be cleared
    by a patch, so a reused node keeps its blueprint; leftovers leave the tree.
Writes exo_plan.json for the review page."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from panzer_nodes import NEW as PZ

SUITS = {  # sid: (class, label, strike base incl. merged fix)
    'Exoskeleton_Neutral_Armor': ('std', 'Exoskeleton (Loners)', 4.55),
    'Exoskeleton_Mercenaries_Armor': ('std', 'Mercenary exoskeleton', 5.6),
    'Exoskeleton_Svoboda_Armor': ('std', 'Freedom exoskeleton', 5.6),
    'Exoskeleton_Monolith_Armor': ('std', 'Monolith exoskeleton', 5.6),
    'BattleExoskeleton_Varta_Armor': ('battle', 'Varta battle exoskeleton', 5.6),
    'HeavyExoskeleton_Svoboda_Armor': ('heavy', 'Heavy Freedom exoskeleton', 4.9),
    'HeavyExoskeleton_Dolg_Armor': ('heavy', 'Heavy Duty exoskeleton', 5.25),
    'HeavyExoskeleton_Monolith_Armor': ('heavy', 'Heavy Monolith exoskeleton', 5.25),
    'HeavyExoskeleton_Varta_Armor': ('heavy', '«Штурм» ПСЗ-21W (Ultimate)', 4.55),
}
BASE_V = {  # vanilla Fire, Electro, Chem, Rad, Psy (ItemPrototypes)
    'Exoskeleton_Neutral_Armor': (23, 32.5, 32.5, 60, 50), 'Exoskeleton_Mercenaries_Armor': (30.5, 30.5, 34.5, 60, 20),
    'Exoskeleton_Svoboda_Armor': (36, 36, 32.5, 80, 40), 'Exoskeleton_Monolith_Armor': (39, 39, 39, 80, 40),
    'BattleExoskeleton_Varta_Armor': (34, 34, 34.5, 70, 30), 'HeavyExoskeleton_Svoboda_Armor': (29, 36, 29, 70, 40),
    'HeavyExoskeleton_Dolg_Armor': (25, 22, 23, 60, 20), 'HeavyExoskeleton_Monolith_Armor': (26, 36, 26, 80, 20),
    'HeavyExoskeleton_Varta_Armor': (23, 32.5, 32.5, 60, 50),
}
PZ_BASE = {'Strike': 5.6, 'Fire': 32.5, 'Electro': 32.5, 'Chem': 36.0, 'Rad': 60.0, 'Psy': 20.0}
CAP = {'Strike': 10, 'Fire': 90, 'Electro': 90, 'Chem': 90, 'Rad': 85, 'Psy': 90}
MULT = {'std': 1.0, 'battle': 1.25, 'heavy': 1.25}
# material weights per class (build_exo W_* tables: index 0 standard, 1 heavy/battle) - Panzer node kg are the std values
HEAVY_KG = {8: 10, 4: 5, 5: 6, 1.5: 2, -2: -3, -3: -4, 3: 3, 2: 2, 1: 1, 0.5: 0.5, 2.5: 3}

ROLE_OF = {n[0]: n for n in PZ}


def role_key(n):
    return n[0].replace('MRG_', '') if n[0].startswith('MRG_') else n[4]


def match_roles(nodes):
    """vanilla sid suffix (suit prefix stripped) -> Panzer role sid, by upgrade kind"""
    v = {k: x for k, x in nodes.items() if not k.startswith(('MRG_', 'AB_', 'FaustPsy')) and x.get('part')}
    def by(pat):
        return sorted([k for k in v if re.search(pat, k)], key=lambda k: (v[k]['h'], k))
    out, used = {}, set()
    def take(role, cands):
        for c in cands:
            if c not in used:
                out[role] = c; used.add(c); return
    phys = by(r'^EXOprotectionPhysical_')
    take('EXOprotectionPhysical_Left_3_1', [p for p in phys if re.search(r'_3_\d$', p)])
    take('EXOprotectionPhysical_Left_1_1', phys)
    dur = by(r'^EXOMaxDurability_')
    take('EXOMaxDurability_Left_2_1', dur)
    take('EXOMaxDurability_Left_2_2', dur)
    take('reductionWeight_Left_2_2', by(r'^reductionWeight_'))
    take('protectionThermal_protectionChemica_Left_3_1', by(r'^protection(Thermal_protectionChemica|Chemical_protectionTherma)_'))
    take('protectionChemical_protectionElectrical_Left_3_2', by(r'^protectionChemical_protectionElectrical_'))
    take('protectionThermal_Left_1_2', by(r'^protectionThermal_Left_'))
    take('protectionElectrical_Left_1_1', by(r'^protectionElectrical_'))
    take('MRG_Membrane', by(r'^protectionChemical_Left_'))
    take('EXOregenerationStamina_Right_1_1', by(r'^EXOregenerationStamina_'))
    rad = by(r'^protectionRadiation_')
    take('protectionRadiation_Left_1_2', rad)
    take('protectionRadiation_Left_2_2', rad)
    take('Backpack_Right_2_1', by(r'^(carryingCapacity|Backpack|pockets)_'))
    take('AddRunEffect_Right_3_1', by(r'^AddRunEffect_'))
    psy = by(r'^PSY_')
    take('PSY_Left_3_2', [p for p in psy if re.search(r'_3_\d$', p)] + psy)
    left = [k for k in v if k not in used]
    return out, left, v


def pct(kind, gain_abs, base, mult):
    return round(gain_abs * mult / base * 100)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    model = json.load(open(os.path.join(here, 'model.json'), encoding='utf-8'))
    plan = {}
    for suit, (cls, label, strike) in SUITS.items():
        nodes = {k.replace(suit + '_', ''): x for k, x in model[suit]['nodes'].items()}
        roles, left, vnodes = match_roles(nodes)
        fire, el, chem, rad, psy = BASE_V[suit]
        base = {'Strike': strike, 'Fire': fire, 'Electro': el, 'Chem': chem, 'Rad': rad, 'Psy': psy}
        mult = MULT[cls]
        rows, tot = [], {k: 0 for k in base}
        for n in PZ:
            sid, part, tier, row, lab, gives, kg, needs, fd, why = n
            van = roles.get(sid)
            g2 = []
            for g in gives:
                m = re.match(r'(Strike|Dur|Fire|Electro|Chem|Rad|Psy|Stam)\+(\d+)%$', g)
                if m and m.group(1) in base:
                    k = m.group(1)
                    gain = PZ_BASE[k] * int(m.group(2)) / 100
                    p = pct(k, gain, base[k], mult)
                    tot[k] += p
                    g2.append(f'{k}+{p}%')
                else:
                    g2.append(g)
            kg2 = HEAVY_KG.get(kg, kg) if cls != 'std' else kg
            vitems = vnodes[van].get('items', []) if van else []
            rows.append({'role': sid, 'part': part, 'tier': tier, 'row': row, 'label': lab, 'gives': g2, 'kg': kg2,
                         'needs': needs, 'fd_panzer': fd, 'vanilla': van,
                         'vanilla_was': (vnodes[van].get('summary') if van else None),
                         'blueprint': [i.split('_')[-1] for i in vitems], 'why': why})
        totals = {k: min(CAP[k], round(base[k] * (1 + tot[k] / 100), 2)) for k in base}
        plan[suit] = {'class': cls, 'label': label, 'base': base, 'rows': rows, 'totals': totals,
                      'dropped': [(k, vnodes[k].get('summary')) for k in left]}
    json.dump(plan, open(os.path.join(here, 'exo_plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for s, p in plan.items():
        reused = sum(1 for r in p['rows'] if r['vanilla'])
        bps = [(r['label'], r['blueprint']) for r in p['rows'] if r['blueprint']]
        print(f"{s:34} {p['class']:6} reused {reused:2} dropped {[d[0] for d in p['dropped']]}")
        print('   totals', p['totals'], ' blueprints', bps)


if __name__ == '__main__':
    main()
