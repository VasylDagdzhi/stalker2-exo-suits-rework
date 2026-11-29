import sys, os, re, json
sys.path.insert(0, sys.argv[1]); from cfgbin import Bin
G = sys.argv[2]
I = Bin(os.path.join(G, 'ItemPrototypes.cfg.bin')); E = Bin(os.path.join(G, 'EffectPrototypes.cfg.bin')); U = Bin(os.path.join(G, 'UpgradePrototypes.cfg.bin'))
def rec(B, s):
    try: hs = B.find_record(s)
    except KeyError: return None
    for h in hs:
        o = []
        try: B.entry(h, 0, o)
        except Exception: continue
        if o and re.match(r'^\s*' + re.escape(s) + r'\s*:', o[0]): return o
def field(o, k, dflt=''):
    for l in o:
        m = re.match(r'^   ' + k + r' = (.*)$', l)
        if m: return m.group(1)
    return dflt
def lst(o, k):
    r = []; inb = False
    for l in o:
        if re.match(r'^   ' + k + r' : struct.begin', l): inb = True; continue
        if inb and l.startswith('   struct.end'): break
        m = re.match(r'^\s+\[\d+\] = (\S+)$', l)
        if inb and m: r.append(m.group(1))
    return r
def eff(s, d=0):
    o = rec(E, s)
    if not o: return [f'{s}?']
    t = (field(o, 'Type') or '').replace('EEffectType::', '')
    v = field(o, 'ValueMin')
    if t == 'Composite' and d < 2:
        ch = lst(o, 'ApplyExtraEffectPrototypeSIDs')
        return [x for c in ch for x in eff(c, d + 1)] or [f'Composite {v}']
    return [f'{t} {v}']
out = {}
for suit in sys.argv[3:]:
    o = rec(I, suit)
    ups = lst(o, 'UpgradePrototypeSIDs')
    rows = []
    for u in ups:
        uo = rec(U, u)
        if not uo: rows.append((u, '?')); continue
        es = [x for e in lst(uo, 'EffectPrototypeSIDs') for x in eff(e)]
        rows.append((u.replace(suit + '_', ''), field(uo, 'UpgradeTargetPartType').replace('EUpgradeTargetPartType::', ''),
                     field(uo, 'HorizontalPosition'), (field(uo, 'VerticalPosition') or '').replace('EUpgradeVerticalPosition::', ''),
                     field(uo, 'BaseCost'), lst(uo, 'BlockingUpgradePrototypeSIDs'), es))
    out[suit] = rows
    print('=====', suit, field(o, 'Weight'), 'speed', field(o, 'IncreaseSpeedCoef'), 'dur', field(o, 'BaseDurability'))
    for r in rows:
        if len(r) > 2: print(f'  {r[1]:10} {r[2]}{r[3][:1]} {r[4]:>6}  {r[0][:55]:55} {"; ".join(r[6])}' + (f'  [blocks {len(r[5])}]' if r[5] else ''))
        else: print('  ', r)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trees.json'), 'w'), indent=1)
