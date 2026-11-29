import json, sys, collections
m = json.load(open(sys.argv[1], encoding='utf-8'))
PARTS = ['Barrel', 'Handguard', 'Body', 'PistolGrip', 'Stock']
for suit, d in m.items():
    N = {k: v for k, v in d['nodes'].items() if not v.get('missing')}
    short = lambda k: k.replace(suit + '_', '')
    occ = collections.defaultdict(list)
    for k, n in N.items():
        occ[(n['part'], n['h'], n['v'])].append(k)
    print('=====', suit)
    for (p, h, v), ks in sorted(occ.items()):
        if len(ks) > 1:
            print(f'  COLLISION {p} H{h} {v}: {[short(k) for k in ks]}')
    for p in PARTS:
        for h in range(3):
            vs = {v for (pp, hh, v) in occ if pp == p and hh == h}
            if False:
                print(f'  MIX {p} H{h}: None with {vs - {"None"}}')
    for k, n in N.items():
        for r in n['req']:
            if r not in N:
                print(f'  REQ-MISSING {short(k)} -> {short(r)}')
                continue
            rn = N[r]
            if rn['part'] != n['part']:
                print(f'  REQ-CROSS-PART {short(k)} ({n["part"]}) -> {short(r)} ({rn["part"]})')
            if rn['h'] >= n['h']:
                print(f'  REQ-NOT-LEFT {short(k)} H{n["h"]} -> {short(r)} H{rn["h"]}')
        if n['h'] > 0 and not n['req']:
            print(f'  FLOATING {short(k)} at {n["part"]} H{n["h"]} {n["v"]} has no requirement')
        if len(n['lines']) != max(1, len(n['req'])):
            print(f'  LINES {short(k)} lines={n["lines"]} req={len(n["req"])}')
        for b in n['block']:
            if b not in N:
                print(f'  BLOCK-MISSING {short(k)} blocks {short(b)}')
            elif k not in N[b]['block']:
                print(f'  BLOCK-ONEWAY {short(k)} blocks {short(b)}')
    free = []
    for p in PARTS:
        for h in range(3):
            vs = {v for (pp, hh, v) in occ if pp == p and hh == h}
            if not vs: free.append(f'{p}{h}:any')
            else:
                for v in ('Top', 'None', 'Down'):
                    if v not in vs: free.append(f'{p}{h}{v[0]}')
    print('  FREE', ' '.join(free))
