# -*- coding: utf-8 -*-
"""schema.py <MergedFix GameLite> <vanilla GameData> <tools> <out json>
Builds the effective upgrade model of all 10 player exoskeletons from vanilla + MergedFix files:
nodes with part/H/V, requirements, blockers, items, effects (type/value) and a short label."""
import os, sys, re, json
MFP, VG, TOOLS, OUT = sys.argv[1:5]
sys.path.insert(0, TOOLS)
from cfgbin import Bin
UB = Bin(os.path.join(VG, 'UpgradePrototypes.cfg.bin'))
EB = Bin(os.path.join(VG, 'EffectPrototypes.cfg.bin'))
PARTS = ['Barrel', 'Handguard', 'Body', 'PistolGrip', 'Stock']


def vrec(B, s):
    try:
        hs = B.find_record(s)
    except KeyError:
        return None
    for h in hs:
        o = []
        try:
            B.entry(h, 0, o)
        except Exception:
            continue
        if o and o[0].strip().startswith(s + ' '):
            return '\n'.join(o)


def rd(rel):
    p = os.path.join(MFP, *rel.split('/'))
    return open('\\\\?\\' + os.path.abspath(p), encoding='utf-8-sig').read().replace('\r\n', '\n') if os.path.exists(p) else ''


def fld(t, k):
    m = re.search(r'^   ' + k + r' = (.*)$', t, re.M)
    return m.group(1).strip() if m else None


def lst(t, k):
    m = re.search(r'^   ' + k + r' : struct\.begin[^\n]*\n(.*?)^   struct\.end', t, re.M | re.S)
    return re.findall(r'\] = (\S+)', m.group(1)) if m else None


def records(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'^(\w+) : struct\.begin.*?^struct\.end\n', text, re.M | re.S)}


UTXT = {}
for rel in ('GameData/UpgradePrototypes/zzzz_MRG_SharedUpgrades.cfg', 'GameData/UpgradePrototypes/zzzz_MRG_PanzerExo.cfg',
            'GameData/UpgradePrototypes/zzzz_MRG_ExoRework.cfg'):
    for k, v in records(rd(rel)).items():
        UTXT.setdefault(k, []).append(v)
BELT = os.environ.get('BELT_UPG')
if BELT:
    for k, v in records(open(BELT, encoding='utf-8-sig').read().replace(chr(13), '')).items():
        UTXT.setdefault(k, []).append(v)
ETXT = {}
for rel in ('GameData/EffectPrototypes/zzzz_MRG_Effects.cfg', 'GameData/EffectPrototypes/zzzz_MRG_ExoEffects.cfg'):
    ETXT.update(records(rd(rel)))

KEYS = ('Text', 'BaseCost', 'UpgradeTargetPart', 'HorizontalPosition', 'VerticalPosition', 'HiddenWihoutItem')
LISTS = ('EffectPrototypeSIDs', 'RequiredUpgradePrototypeSIDs', 'RequiredItemPrototypeSIDs', 'BlockingUpgradePrototypeSIDs', 'ConnectionLines')


def upg(sid):
    d, srcs = {}, []
    base = vrec(UB, sid)
    txts = UTXT.get(sid, [])
    if base is None and txts:
        r = re.search(r'refkey=(\w+)', txts[0].split('\n')[0])
        if r:
            base = vrec(UB, r.group(1))
            if base:   # template-built node: inherited lists are empty in the template
                base = re.sub(r'^   (RequiredUpgradePrototypeSIDs|ConnectionLines|EffectPrototypeSIDs) : struct\.begin.*?^   struct\.end\n', '', base, flags=re.M | re.S)
    for src in [base] + txts:
        if not src:
            continue
        for k in KEYS:
            v = fld(src, k)
            if v is not None:
                d[k] = v.split('::')[-1]
        for k in LISTS:
            v = lst(src, k)
            if v is not None:
                d[k] = [x.split('::')[-1] for x in v]
    d['exists'] = bool(base or txts)
    return d


def eff(sid, depth=0):
    t = ETXT.get(sid) or vrec(EB, sid)
    if t is None:
        return [(sid, '?', None)]
    ty = (fld(t, 'Type') or '').split('::')[-1]
    val = fld(t, 'ValueMin')
    if ETXT.get(sid) and not ty:                       # refkey'd MRG effect: type from the parent
        r = re.search(r'refkey=(\w+)', t.split('\n')[0])
        if r:
            pt = ETXT.get(r.group(1)) or vrec(EB, r.group(1))
            ty = (fld(pt, 'Type') or '').split('::')[-1]
            ch = lst(t, 'ApplyExtraEffectPrototypeSIDs') or lst(pt, 'ApplyExtraEffectPrototypeSIDs')
        else:
            ch = None
    else:
        ch = lst(t, 'ApplyExtraEffectPrototypeSIDs')
    if ty == 'Composite' and ch and depth < 2:
        out = []
        for c in ch:
            out += eff(c, depth + 1)
        return out
    return [(sid, ty, val)]


def suit_lists():
    out = {}
    for rel in ('GameData/ItemPrototypes/ArmorPrototypes/zzzz_MRG_SuitRework.cfg', 'GameData/ItemPrototypes/ArmorPrototypes/zzzz_MRG_Armor.cfg',
                'DLCGameData/Ultimate/ItemPrototypes/ArmorPrototypes/zzzz_MRG_Armor.cfg'):
        for k, v in records(rd(rel)).items():
            if 'Exoskeleton' in k and k.endswith('_Armor'):
                l = lst(v, 'UpgradePrototypeSIDs')
                if l:
                    out[k] = l
    return out


SH = {'ProtectionStrike': 'Strike', 'ProtectionBurn': 'Fire', 'ProtectionShock': 'Electro', 'ProtectionChemical': 'Chem',
      'ProtectionRadiation': 'Rad', 'ProtectionPSY': 'Psy', 'MaxDurability': 'Dur', 'RegenStamina': 'Stam', 'MovementSpeed': 'Speed',
      'IdleSwayXModifier': 'Sway', 'IdleSwayYModifier': None, 'Dispersion': 'Spread', 'Recoil': 'Recoil'}


def summarize(effs):
    parts, kg = [], 0.0
    for sid, ty, val in effs:
        if ty == 'ArmorItemWeight':
            kg += float(val)
        elif ty == 'AdditionalInventoryWeight':
            parts.append(f'Cap+{str(val).rstrip("%")}{"kg" if "%" not in str(val) else "%"}')
        elif ty in ('PenaltyLessWeight',) or SH.get(ty, 1) is None:
            continue
        elif ty == 'FlagEffect':
            parts.append('Sprint' if 'Sprint' in sid else ('FaustPsy' if 'Faust' in sid else sid))
        elif ty in ('ArtifactSlotBlock', 'ArtifactSlots'):
            parts.append('Container' if ty == 'ArtifactSlotBlock' else 'Slot+')
        elif ty in SH:
            v = str(val).replace('.0%', '%')
            parts.append(f'{SH[ty]}{"" if v.startswith("-") else "+"}{v}')
        else:
            parts.append(ty)
    if kg:
        parts.append(f'{kg:+g}kg')
    return parts


def label(sid, d, effs):
    tys = [t for _, t, _ in effs]
    s = sid
    if 'Faust' in s: return 'Faust psy (quest)'
    if 'RadContainer' in s or 'ArtifactSlotBlock' in tys: return 'Rad container'
    if 'ArtifactSlots' in tys: return 'Artifact slot'
    if 'Speed' in s and 'MRG_' in s: return 'Leg actuators ' + {'1': 'I', '2': 'II', '3': 'III'}.get(s[-1], '')
    if 'AB_Slots' in s: return 'Belt slots'
    if 'Recoil' in tys or 'IdleSwayXModifier' in tys: return 'Hand servos'
    if 'FlagEffect' in tys and any('Sprint' in x for x, _, _ in effs): return 'Sprint' + (' + legs I' if 'MovementSpeed' in tys else '')
    if 'ProtectionStrike' in tys:
        return 'Ceramic plates' if any(x == 'MRG_ExoStrike20' for x, _, _ in effs) else 'Steel plates'
    if 'AdditionalInventoryWeight' in tys: return 'Capacity'
    if 'MaxDurability' in tys: return 'Titanium parts'
    if 'RegenStamina' in tys: return 'Servo tuning'
    if tys == ['ArmorItemWeight']: return 'Carbon housings'
    prot = [SH[t] for t in tys if t.startswith('Protection')]
    if prot: return ' + '.join(dict.fromkeys(prot)) + (' lining' if len(prot) == 1 and prot[0] not in ('Psy',) else '')
    return s


model = {}
for suit, ul in suit_lists().items():
    nodes = {}
    for u in ul:
        d = upg(u)
        if not d['exists']:
            nodes[u] = {'missing': True}
            continue
        effs = [x for e in d.get('EffectPrototypeSIDs', []) for x in eff(e)]
        nodes[u] = {'part': d.get('UpgradeTargetPart'), 'h': int(d.get('HorizontalPosition', 0)), 'v': d.get('VerticalPosition', 'None'),
                    'req': d.get('RequiredUpgradePrototypeSIDs', []), 'block': d.get('BlockingUpgradePrototypeSIDs', []),
                    'items': d.get('RequiredItemPrototypeSIDs', []), 'lines': d.get('ConnectionLines', []), 'cost': d.get('BaseCost'),
                    'hidden': d.get('HiddenWihoutItem') == 'true', 'effects': d.get('EffectPrototypeSIDs', []),
                    'summary': summarize(effs), 'label': label(u, d, effs)}
    model[suit] = {'list': ul, 'nodes': nodes}
json.dump(model, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for s, m in model.items():
    print(s, len(m['list']), 'nodes', sum(1 for n in m['nodes'].values() if n.get('missing')), 'missing')
