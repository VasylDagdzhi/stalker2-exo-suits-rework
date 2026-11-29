"""coverage.py <model.json> <techs.json> <vanilla NPCPrototypes.cfg.bin> <tools> <MergedFix technicians cfg> <out json>
Effective technician lists = OXA list (techs.json, when non-empty) or vanilla list, + our [*] appends.
Prints unreachable nodes (requirement closure contains an either/or pair) and nodes no technician can install."""
import json, sys, re, collections, os
MOD, TJ, NPC, TOOLS, TECHCFG, OUT = sys.argv[1:7]
sys.path.insert(0, TOOLS)
from cfgbin import Bin
m = json.load(open(MOD, encoding='utf-8'))
oxa = json.load(open(TJ, encoding='utf-8'))
B = Bin(NPC)
def rec(s):
    try: hs = B.find_record(s)
    except KeyError: return None
    for h in hs:
        o = []
        try: B.entry(h, 0, o)
        except Exception: continue
        if o and o[0].strip().startswith(s + ' '): return '\n'.join(o)
van = {}
for s in list(B.index):
    t = rec(s)
    if t and re.search(r'^   NPCType = ENPCType::Technician', t, re.M) or (t and re.search(r'^   Upgrades : struct.begin', t, re.M) and s not in ('empty', 'TechnicianNPC', 'AllTechnicianNPC')):
        van[s] = set(u for u, e in re.findall(r'UpgradePrototypeSID = (\S+)\n\s+Enabled = (\w+)', t) if e == 'true')
txt = open(TECHCFG, encoding='utf-8-sig').read()
add = {k: set(re.findall(r'UpgradePrototypeSID = (\S+)', b)) for k, b in re.findall(r'^(\w+) : struct\.begin \{bpatch\}\n(.*?)^struct\.end', txt, re.M | re.S)}
techs = {}
for t in set(van) | set(oxa) | set(add):
    if t in ('empty', 'TechnicianNPC', 'AllTechnicianNPC'): continue
    base = set(oxa[t]) if oxa.get(t) else van.get(t, set())
    techs[t] = base | add.get(t, set())
res = {}
for suit, d in m.items():
    N = {k: v for k, v in d['nodes'].items() if not v.get('missing')}
    out = {}
    for k, n in N.items():
        clos, st = set(), list(n['req'])
        while st:
            r = st.pop()
            if r in clos or r not in N: continue
            clos.add(r); st += N[r]['req']
        bad = [(a, b) for a in clos | {k} for b in N.get(a, {}).get('block', []) if b in clos | {k}]
        who = sorted(t for t, l in techs.items() if k in l)
        out[k] = {'unreachable': bad, 'techs': who}
        if bad: print('UNREACHABLE', suit, k, bad)
        if not who and 'Faust' not in k: print('NO-TECH', suit, k)
    res[suit] = out
json.dump({'techs': {t: len(l) for t, l in techs.items()}, 'nodes': res}, open(OUT, 'w', encoding='utf-8'), indent=1)
for suit, out in res.items():
    allt = collections.Counter(t for v in out.values() for t in v['techs'])
    full = sorted(t for t, c in allt.items() if c == sum(1 for k in out if 'Faust' not in k))
    print(f'{suit}: {len(out)} nodes; technicians with the FULL tree: {full}')
    part = {t: c for t, c in allt.items() if t not in full}
    if part: print('   partial:', part)
