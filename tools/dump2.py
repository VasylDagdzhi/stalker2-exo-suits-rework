import sys, os, re
T = sys.argv[1]; sys.path.insert(0, T)
from cfgbin import Bin
G = sys.argv[2]
I = Bin(os.path.join(G, 'ItemPrototypes.cfg.bin')); E = Bin(os.path.join(G, 'EffectPrototypes.cfg.bin')); U = Bin(os.path.join(G, 'UpgradePrototypes.cfg.bin'))
def rec(B, s):
    try: hs = B.find_record(s)
    except KeyError: return None
    for h in hs:
        out = []
        try: B.entry(h, 0, out)
        except Exception as e: continue
        if out and re.match(r'^\s*' + re.escape(s) + r'\s*:', out[0]): return out
    return None
def eff(s, ind=''):
    o = rec(E, s)
    if not o: print(ind, s, 'NOT FOUND'); return
    keep = [l.strip() for l in o if re.search(r'^\s*(Type|ValueMin|ValueMax|bIsPermanent|Duration|refkey|\[\d+\]|Value)\b', l.strip()) or 'refkey' in l]
    print(ind, s, ' | '.join(keep)[:400])
    for l in o:
        m = re.match(r'^\s*\[\d+\] = (\S+)$', l)
        if m and m.group(1) != s and ind == '': eff(m.group(1), ind + '    ')
sids = ['BattleExoskeleton_Varta_Armor', 'Exoskeleton_Dolg_Armor', 'Exoskeleton_Mercenaries_Armor', 'Exoskeleton_Monolith_Armor', 'Exoskeleton_Neutral_Armor', 'Exoskeleton_Svoboda_Armor', 'HeavyExoskeleton_Dolg_Armor', 'HeavyExoskeleton_Monolith_Armor', 'HeavyExoskeleton_Svoboda_Armor']
for s in sids:
    o = rec(I, s)
    w = [l.strip() for l in o if l.startswith('   Weight =') or l.startswith('   Cost =') or l.startswith('   IncreaseSpeedCoef')]
    print('=====', s, w, o[0].strip()[:150])
    for l in o:
        m = re.match(r'^      \[0\] = (\S+WeightEffect\S*)$', l)
        if m: eff(m.group(1))
    # upgrades touching weight
    ups = [re.match(r'^\s*\[\d+\] = (\S+)$', l).group(1) for l in o if re.match(r'^\s*\[\d+\] = ' + s + r'_\S+$', l)]
    for u in ups:
        uo = rec(U, u)
        if not uo: continue
        effs=[]; inb=False
        for l in uo:
            if 'EffectPrototypeSIDs' in l: inb=True; continue
            if inb and 'struct.end' in l: inb=False
            m=re.match(r'^\s*\[\d+\] = (\S+)$', l)
            if inb and m: effs.append(m.group(1))
        effs = [e for e in effs if re.search(r'(eight|arrying|apacity)', e)]
        for e in effs: print('  UPG', u, end=' :: '); eff(e, '   ')
