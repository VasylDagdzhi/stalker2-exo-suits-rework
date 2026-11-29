# -*- coding: utf-8 -*-
"""proposal.py <model.json> <out proposed.json> <out changes.json>
Applies the servo-tier / belt / collision layout proposal to the current model."""
import json, sys, copy, collections
m = json.load(open(sys.argv[1], encoding='utf-8'))
P = copy.deepcopy(m)
PARTS = ['Barrel', 'Handguard', 'Body', 'PistolGrip', 'Stock']
ROWS = ['Top', 'None', 'Down']
OLD_BODY_SERVO = {'BattleExoskeleton_Varta_Armor': 'BattleExoskeleton_Varta_Armor_accuracy_Left_3_1',
                  'HeavyExoskeleton_Monolith_Armor': 'HeavyExoskeleton_Monolith_Armor_accuracy_Right_3_1',
                  'Exoskeleton_Dolg_Armor': 'Exoskeleton_Dolg_Armor_accuracy_Right_3_2'}
SERVO = [('I', ['Sway-10%', 'Recoil-10%']), ('II', ['Sway-10%', 'Recoil-8%', 'Spread-5%']), ('III', ['Sway-10%', 'Recoil-7%', 'Spread-5%'])]
CHANGES = collections.defaultdict(list)


def lines(v, n):
    return [{'Top': 'Down', 'Down': 'Top', 'None': 'Middle'}[v]] * n if n else ['None']


def node(part, h, v, label, summary, req=(), cost=None, new=False):
    return {'part': part, 'h': h, 'v': v, 'req': list(req), 'block': [], 'items': [], 'lines': lines(v, len(req)),
            'cost': cost, 'hidden': False, 'effects': [], 'summary': summary, 'label': label, 'new': new}


for suit, d in P.items():
    N = d['nodes']
    pre = suit + '_'
    # 1. belt upgrades (shared by every armor) -> Stock top row tiers 2/3
    for sid, h, req in (('AB_Slots1', 1, []), ('AB_Slots2', 2, ['AB_Slots1'])):
        N[sid] = node('Stock', h, 'Top', 'Belt slots ' + ('I' if h == 1 else 'II'), ['+artifact belt cells'], req)
        N[sid]['moved'] = True
    CHANGES[suit].append('Belt slots I/II (Triple Artifact Belt): Body tier 1/2 bottom -> Stock tier 2/3 top (all armors)')
    # 2. hand-servo line: Stock middle row
    sids = []
    for i, (tier, summ) in enumerate(SERVO):
        if i == 0 and suit not in OLD_BODY_SERVO:
            sid = pre + 'MRG_HandServos'                        # existing node becomes tier I (saves keep it)
        else:
            sid = pre + f'MRG_Servo{i + 1}'
        N[sid] = node('Stock', i, 'None', f'Hand servos {tier}', summ, [sids[-1]] if sids else [], [7500, 15000, 30000][i], new=sid not in m[suit]['nodes'])
        if sid in m[suit]['nodes']:
            N[sid]['moved'] = True
        sids.append(sid)
    CHANGES[suit].append('Hand servos split into 3 tiers on the Stock middle row (I: sway -10%, recoil -10%; II: sway -10%, recoil -8%, '
                         'spread -5%; III: sway -10%, recoil -7%, spread -5%; totals unchanged)')
    if suit in OLD_BODY_SERVO:
        old = OLD_BODY_SERVO[suit]
        N.pop(old)
        d['list'] = [x for x in d['list'] if x != old]
        CHANGES[suit].append(f'Old single servo node {old.replace(pre, "")} removed from the Body column (replaced by the Stock line)')
    for s in sids:
        if s not in d['list']:
            d['list'].append(s)
    # 3. vanilla same-slot collisions: move the node that has fewer dependents to a free row of the same tier/column
    def occ():
        o = collections.defaultdict(list)
        for k, n in N.items():
            if not n.get('missing'):
                o[(n['part'], n['h'], n['v'])].append(k)
        return o
    o = occ()
    for (p, h, v), ks in sorted(o.items()):
        if len(ks) < 2:
            continue
        deps = {k: sum(1 for n in N.values() if k in n.get('req', [])) for k in ks}
        mover = sorted(ks, key=lambda k: (deps[k], 'Right' in k))[0]
        free = [r for r in ROWS if not occ().get((p, h, r))]
        if not free:
            CHANGES[suit].append(f'UNRESOLVED collision {p} tier {h + 1} {v}: {[k.replace(pre, "") for k in ks]}')
            continue
        nv = 'Down' if 'Down' in free else free[0]
        N[mover]['v'] = nv
        N[mover]['lines'] = lines(nv, len(N[mover]['req']))
        N[mover]['moved'] = True
        CHANGES[suit].append(f'{N[mover]["label"]} ({mover.replace(pre, "")}) moved {p} tier {h + 1} {v} -> {nv}: it overlapped '
                             f'{[N[k]["label"] for k in ks if k != mover]}')
    # 4. connection-line count fixes
    for k, n in N.items():
        if not n.get('missing') and len(n['lines']) != max(1, len(n['req'])):
            CHANGES[suit].append(f'{n["label"]} ({k.replace(pre, "")}): connection lines {n["lines"]} fixed to match {len(n["req"])} requirement(s)')
            n['lines'] = lines(n['v'], len(n['req']))
json.dump(P, open(sys.argv[2], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
json.dump(CHANGES, open(sys.argv[3], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for s, c in CHANGES.items():
    print('==', s)
    for x in c:
        print('   ', x)
