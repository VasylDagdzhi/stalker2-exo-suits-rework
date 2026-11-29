import sys, os, re, json
T, G, MFP = sys.argv[1:4]
sys.path.insert(0, T); from cfgbin import Bin
U = Bin(os.path.join(G, 'UpgradePrototypes.cfg.bin'))
def vrec(s):
    try: hs = U.find_record(s)
    except KeyError: return None
    for h in hs:
        o = []
        try: U.entry(h, 0, o)
        except Exception: continue
        if o and o[0].strip().startswith(s + ' '): return o
# text records from MergedFix
TXT = {}
for rel in ('GameData/UpgradePrototypes/zzzz_MRG_SharedUpgrades.cfg', 'GameData/UpgradePrototypes/zzzz_MRG_PanzerExo.cfg', 'GameData/UpgradePrototypes/zzzz_MRG_ExoRework.cfg'):
    if not os.path.exists(os.path.join(MFP, rel)): continue
    t = open(os.path.join(MFP, rel), encoding='utf-8-sig').read()
    for m in re.finditer(r'^(\w+) : struct\.begin(.*?)^struct\.end', t, re.M | re.S):
        TXT.setdefault(m.group(1), []).append(m.group(0).splitlines())
def lists_in(t, key):
    m = re.search(r'^   ' + key + r' : struct\.begin.*?\n(.*?)^   struct\.end', t, re.M | re.S)
    return re.findall(r'\] = (\S+)', m.group(1)) if m else None
def info(s):
    o = vrec(s); txt = TXT.get(s)
    d = {}
    def grab(lines, inherit=False):
        j = '\n'.join(lines)
        for k in ('UpgradeTargetPart', 'HorizontalPosition', 'VerticalPosition', 'BaseCost'):
            m = re.search(r'^   ' + k + r' = (\S+)', j, re.M)
            if m: d[k] = m.group(1).split('::')[-1]
        for k in ('RequiredUpgradePrototypeSIDs', 'BlockingUpgradePrototypeSIDs', 'EffectPrototypeSIDs', 'RequiredItemPrototypeSIDs'):
            v = lists_in(j, k)
            if v is not None: d[k] = v
        m = re.search(r'^   ConnectionLines : struct\.begin.*?\n(.*?)^   struct\.end', j, re.M | re.S)
        if m: d['lines'] = re.findall(r'::(\w+)', m.group(1))
        m = re.search(r'refkey=(\w+)', lines[0]); 
        if m: d['ref'] = m.group(1)
    if o: grab(o)
    if txt:
        for L in txt:
            if 'ref' in str(L[0]) or True:
                if 'refkey' in L[0]:
                    r = re.search(r'refkey=(\w+)', L[0]).group(1)
                    if not o: 
                        ro = vrec(r)
                        if ro: grab(ro)
                grab(L)
    return d
SUITS = {}
for rel in ('GameData/ItemPrototypes/ArmorPrototypes/zzzz_MRG_SuitRework.cfg', 'GameData/ItemPrototypes/ArmorPrototypes/zzzz_MRG_Armor.cfg'):
    t = open(os.path.join(MFP, rel), encoding='utf-8-sig').read()
    for m in re.finditer(r'^(\w*Exoskeleton\w*_Armor) : struct\.begin(.*?)^struct\.end', t, re.M | re.S):
        l = lists_in(m.group(0), 'UpgradePrototypeSIDs')
        if l: SUITS[m.group(1)] = l
out = {}
for suit, ups in SUITS.items():
    out[suit] = {u: info(u) for u in ups}
    print('=====', suit)
    for u, d in sorted(out[suit].items(), key=lambda x: (x[1].get('UpgradeTargetPart', ''), x[1].get('HorizontalPosition', ''))):
        print(f"  {d.get('UpgradeTargetPart','?'):10} {d.get('HorizontalPosition','?')} {d.get('VerticalPosition','?'):5} {u.replace(suit+'_',''):52} req={[r.replace(suit+'_','') for r in d.get('RequiredUpgradePrototypeSIDs',[])]} lines={d.get('lines')}")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grid.json'), 'w'), indent=1)
