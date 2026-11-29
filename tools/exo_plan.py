# -*- coding: utf-8 -*-
"""Plan the Panzer-style tree for all ten exoskeletons (review only, nothing is built from this yet).

Decisions (user, 2026-11-29):
  * Same four columns and roles as the Panzer (panzer_nodes.NEW); the modules column is untouched.
  * Same material = same protection: every layer adds the Panzer's ABSOLUTE gain, re-expressed as % of each suit's base.
    No class bonus: heavy exos (Heavy Freedom/Duty/Monolith) are 1st-generation frames on Bulat-class suits, so they
    stay below their faction's regular exo; they keep their big carry (crude, strong servos) and heavier materials.
  * Varta battle exo = a slightly pricier Loners' exo: new base just above the Loners', ends below Panzer and Monolith.
  * «Штурм» ПСЗ-21W (Ultimate) = 3rd-generation prototype: own base above the Monolith exo, reaches every cap, 40 kg
    suit, +125 kg carry, sprint built in, two unique modules, stronger servos, NO blueprints (its tree is our own copy).
  * Three psy tiers on every exo (Psy I/II/III, middle row of the belt and life-support column).
  * Vanilla upgrades are reused for the matching role (saves keep them); a vanilla blueprint requirement cannot be
    cleared by a patch, so a reused vanilla node keeps it; leftovers leave the tree.
Writes exo_plan.json for the review page."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from panzer_nodes import NEW as PZ

SUITS = {  # sid: (class, label, strike base incl. merged fix x1.4)
    'Exoskeleton_Dolg_Armor': ('std', 'Panzer (Duty)', 5.6),
    'Exoskeleton_Neutral_Armor': ('std', 'Exoskeleton (Loners)', 4.55),
    'Exoskeleton_Mercenaries_Armor': ('std', 'Mercenary exoskeleton', 5.6),
    'Exoskeleton_Svoboda_Armor': ('std', 'Freedom exoskeleton', 5.6),
    'Exoskeleton_Monolith_Armor': ('std', 'Monolith exoskeleton', 5.6),
    'BattleExoskeleton_Varta_Armor': ('battle', 'Varta battle exoskeleton', 4.9),
    'HeavyExoskeleton_Svoboda_Armor': ('heavy', 'Heavy Freedom exoskeleton', 4.9),
    'HeavyExoskeleton_Dolg_Armor': ('heavy', 'Heavy Duty exoskeleton', 5.25),
    'HeavyExoskeleton_Monolith_Armor': ('heavy', 'Heavy Monolith exoskeleton', 5.25),
    'HeavyExoskeleton_Varta_Armor': ('gen3', '«Штурм» ПСЗ-21W (Ultimate)', 6.3),
}
BASE_V = {  # Fire, Electro, Chem, Rad, Psy - vanilla, except the two new bases (marked)
    'Exoskeleton_Dolg_Armor': (32.5, 32.5, 36, 60, 20),
    'Exoskeleton_Neutral_Armor': (23, 32.5, 32.5, 60, 50), 'Exoskeleton_Mercenaries_Armor': (30.5, 30.5, 34.5, 60, 20),
    'Exoskeleton_Svoboda_Armor': (36, 36, 32.5, 80, 40), 'Exoskeleton_Monolith_Armor': (39, 39, 39, 80, 40),
    'BattleExoskeleton_Varta_Armor': (26, 31, 33, 65, 45),          # NEW base (vanilla 34 / 34 / 34.5 / 70 / 30, strike 5.6)
    'HeavyExoskeleton_Svoboda_Armor': (29, 36, 29, 70, 40),
    'HeavyExoskeleton_Dolg_Armor': (25, 22, 23, 60, 20), 'HeavyExoskeleton_Monolith_Armor': (26, 36, 26, 80, 20),
    'HeavyExoskeleton_Varta_Armor': (42, 42, 42, 80, 50),           # NEW base (vanilla = Loners' copy 23 / 32.5 / 32.5 / 60 / 50)
}
NEW_BASE = {'BattleExoskeleton_Varta_Armor': 'vanilla: physical 5.6, fire 34, electric 34, chemical 34.5, radiation 70, psy 30',
            'HeavyExoskeleton_Varta_Armor': 'vanilla: a copy of the Loners\' exo (physical 4.55, fire 23, electric 32.5, chemical 32.5, radiation 60, psy 50); durability 845 -> 1200; its three arm-servo upgrades in the modules column are stronger prototype servos'}
PZ_BASE = {'Strike': 5.6, 'Fire': 32.5, 'Electro': 32.5, 'Chem': 36.0, 'Rad': 60.0, 'Psy': 20.0}
CAP = {'Strike': 10, 'Fire': 90, 'Electro': 90, 'Chem': 90, 'Rad': 85, 'Psy': 90}
SUIT_KG = {'std': 30, 'battle': 65, 'heavy': 55, 'gen3': 40}
CARRY = {'std': 60, 'battle': 105, 'heavy': 125, 'gen3': 125}
# material weights: old-generation heavy and battle suits carry thicker, heavier plates (build_exo W_* heavy table);
# the 3rd-generation prototype uses the modern (standard) materials
HEAVY_KG = {8: 10, 4: 5, 5: 6, 1.5: 2, -2: -3, -3: -4, 3: 3, 2: 2, 1: 1, 0.5: 0.5, 2.5: 3}
SPRINT_ELSEWHERE = {'HeavyExoskeleton_Svoboda_Armor': 'this suit already gets sprint from its first leg-actuator upgrade',
                    'HeavyExoskeleton_Dolg_Armor': 'this suit already gets sprint from its first leg-actuator upgrade',
                    'HeavyExoskeleton_Varta_Armor': 'sprint is built into this suit'}

PSY = [  # three psy tiers (absolute gains; Panzer psy base 20 -> 65)
    ('MRG_Psy1', 'PistolGrip', 1, 'None', 'Psy screen I', ['PsyAbs+10'], 0, [], None,
     'Shielded lining in the helmet and collar that blunts weak psy fields (Zone technology, no real equivalent).'),
    ('MRG_Psy2', 'PistolGrip', 2, 'None', 'Psy screen II', ['PsyAbs+15'], 0, ['MRG_Psy1'], None,
     'Tuned emitter in the collar unit that cancels part of the field.'),
    ('PSY_Left_3_2', 'PistolGrip', 3, 'None', 'Psy damper', ['PsyAbs+20'], 0, ['MRG_Psy2'], 3,
     'Full psi-field damper with its own power supply.'),
]
GEN3 = [  # unique modules of the 3rd-generation prototype
    ('MRG_CoolingUnit', 'Body', 3, 'Down', 'Cooling and power unit', ['Stam+20%', 'Cap+10kg'], 0, ['protectionRadiation_Left_2_2'], None,
     'Liquid-cooled undersuit and a second power bus: the wearer tires far less and the drives run at full load longer.'),
    ('MRG_MedModule', 'PistolGrip', 3, 'Down', 'Medical module', ['Health regen 2', 'Bleed-2'], 0, ['MRG_AutoInjector'], None,
     'Automated trauma kit: haemostatic foam injection and a dosing pump. Twice the auto-injector\'s regeneration, bleeding stops much faster.'),
]
TEMPLATE = [n for n in PZ if n[0] != 'PSY_Left_3_2'] + PSY


def match_roles(nodes):
    """vanilla sid suffix (suit prefix stripped) -> role sid, by upgrade kind"""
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
    take('PSY_Left_3_2', [p for p in psy if re.search(r'_3_\d$', p)])
    take('MRG_Psy2', psy)
    take('PSY_Left_3_2', psy)
    left = [k for k in v if k not in used]
    return out, left, v


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    model = json.load(open(os.path.join(here, 'model.json'), encoding='utf-8'))
    plan = {}
    for suit, (cls, label, strike) in SUITS.items():
        nodes = {k.replace(suit + '_', ''): x for k, x in model[suit]['nodes'].items()}
        roles, left, vnodes = match_roles(nodes)
        if cls == 'gen3':
            roles, left = {}, []          # the Ultimate suit's tree is our own copy: every node is ours, no blueprints
        fire, el, chem, rad, psy = BASE_V[suit]
        base = {'Strike': strike, 'Fire': fire, 'Electro': el, 'Chem': chem, 'Rad': rad, 'Psy': psy}
        tpl = TEMPLATE + (GEN3 if cls == 'gen3' else [])
        rows, tot = [], {k: 0 for k in base}
        for sid, part, tier, row, lab, gives, kg, needs, fd, why in tpl:
            skip = sid == 'AddRunEffect_Right_3_1' and suit in SPRINT_ELSEWHERE
            if sid == 'MRG_HeavyDrives' and suit in SPRINT_ELSEWHERE:
                needs = ['EXOregenerationStamina_Right_1_1']
            van = roles.get(sid)
            g2 = []
            for g in gives:
                m = re.match(r'(Strike|Dur|Fire|Electro|Chem|Rad|Psy|Stam)\+(\d+)%$', g)
                a = re.match(r'PsyAbs\+(\d+)$', g)
                if a:
                    p = round(int(a.group(1)) / base['Psy'] * 100)
                    tot['Psy'] += p
                    g2.append(f'Psy+{p}%')
                elif m and m.group(1) in base and m.group(1) != 'Psy':
                    k = m.group(1)
                    p = round(PZ_BASE[k] * int(m.group(2)) / 100 / base[k] * 100)
                    if not skip:
                        tot[k] += p
                    g2.append(f'{k}+{p}%')
                else:
                    g2.append(g)
            kg2 = HEAVY_KG.get(kg, kg) if cls in ('heavy', 'battle') else kg
            vitems = vnodes[van].get('items', []) if van else []
            rows.append({'role': sid, 'part': part, 'tier': tier, 'row': row, 'label': lab, 'gives': g2, 'kg': kg2,
                         'needs': needs, 'fd_panzer': fd if cls != 'gen3' else None, 'vanilla': van,
                         'vanilla_was': (vnodes[van].get('summary') if van else None), 'skip': SPRINT_ELSEWHERE.get(suit) if skip else None,
                         'blueprint': [i.split('_')[-1] for i in vitems], 'why': why, 'unique': sid in [g[0] for g in GEN3]})
        totals = {k: min(CAP[k], round(base[k] * (1 + tot[k] / 100), 2)) for k in base}
        plan[suit] = {'class': cls, 'label': label, 'base': base, 'rows': rows, 'totals': totals,
                      'suit_kg': SUIT_KG[cls], 'carry': CARRY[cls], 'new_base': NEW_BASE.get(suit),
                      'dropped': [(k, vnodes[k].get('summary')) for k in left]}
    json.dump(plan, open(os.path.join(here, 'exo_plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for s, p in plan.items():
        print(f"{s:34} {p['class']:6} {p['totals']}  dropped {[d[0] for d in p['dropped']]}")


if __name__ == '__main__':
    main()
