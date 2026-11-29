# -*- coding: utf-8 -*-
# Artifact-slot classes + weight caps (exec'd inside build_exo.py after the item patches; uses its globals).
#   exoskeletons 5 slots, heavy (ПСЗ-9/12 and equivalents) 4, basic sealed (SEVA, ССП-99) 3 - all radiation-protected,
#   basic military (ПСЗ-5/7) 3 unprotected, light suits untouched. Protection = the vanilla container effect
#   ArtifactSlotBlockEffect3_SlotN put on the suit itself; container upgrades leave the suits' trees.
DLX = Bin(os.path.join(HERE, 'dlc102.bin'))


def is_container(u):
    if u.startswith(SKIP):
        return False
    if '_MRG_RadContainer_' in u:
        return True
    d = upg(u)
    return d['exists'] and any(t in ('ArtifactSlots', 'ArtifactSlotBlock') for t in eff_types(d.get('EffectPrototypeSIDs', [])))


GENERATED = set(re.findall(r'^(\w+) : struct\.begin \{refurl', ''.join(UPG), re.M))   # nodes defined in this build


def clean_list(L):
    out = [u for u in L if u.startswith(SKIP) or u in GENERATED and 'RadContainer' not in u
           or (upg(u)['exists'] and not is_container(u))]
    out = list(dict.fromkeys(out))                               # no duplicates
    out = [u for u in out if not u.startswith(SKIP)] + [u for u in out if u.startswith(SKIP)]
    for ab in ('AB_Slots1', 'AB_Slots2'):                       # every owned list carries the belt upgrades (strip_belt.py)
        if ab not in out:
            out.append(ab)
    return out


def list_block(name, L):
    return f'   {name} : struct.begin {{bskipref}}\n' + ''.join(f'      [{i}] = {x}\n' for i, x in enumerate(L)) + '   struct.end\n'


def set_list_bskip(rec, name, L):
    body = list_block(name, L)
    if re.search(r'^   ' + name + r' : struct\.begin', rec, re.M):
        return re.sub(r'^   ' + name + r' : struct\.begin.*?^   struct\.end\n', lambda _: body, rec, count=1, flags=re.M | re.S)
    return re.sub(r'^struct\.end\n?$', lambda _: body + 'struct.end\n', rec, count=1, flags=re.M)


def set_or_add(rec, key, val):
    if re.search(r'^   ' + key + r' = ', rec, re.M):
        return set_field(rec, key, val)
    return re.sub(r'^(\w+ : struct\.begin[^\n]*\n)', lambda m: m.group(1) + f'   {key} = {val}\n', rec, count=1)


CLASS_REPORT = []
# 1. exoskeleton lists we own: containers out, 5 protected slots (effects added by item_eff_list)
for s in STD + BATTLE + HEAVY:
    src = 'armor_txt' if s == PZ else 'suit_txt'
    t = globals()[src]
    rec = block(t, s).group(0)
    L = clean_list(lst(rec, 'UpgradePrototypeSIDs'))
    nrec = set_or_add(set_list_bskip(rec, 'UpgradePrototypeSIDs', L), 'ArtifactSlots', 5)
    globals()[src] = t.replace(rec, nrec)
    CLASS_REPORT.append((s, 5, True, len(L)))
rec = block(ult_txt, ULT).group(0)
L = [u for u in clean_list(lst(rec, 'UpgradePrototypeSIDs')) if 'RadContainer' not in u and 'container' not in u.lower()]
ult_txt = ult_txt.replace(rec, set_or_add(set_list_bskip(rec, 'UpgradePrototypeSIDs', L), 'ArtifactSlots', 5))
CLASS_REPORT.append((ULT, 5, True, len(L)))

# 2. other classed suits
OWNED_SUIT = set(m.group(1) for m in re.finditer(r'^(\w+) : struct\.begin \{bpatch\}', suit_txt, re.M))
class_txt, class_dlx = [HDR + '// Artifact-slot classes (user, 2026-11-29): slots built into the suit, radiation protection built in for\n'
                              '// sealed / heavy suits; container upgrades removed from their trees.\n'], [HDR]


def vanilla_rec(s):
    return vrec(IB, s) or vrec(DLX, s)


for s, (n, prot) in SLOT_CLASS.items():
    if s in CLASS_SEALED_NAM:
        continue
    v = vanilla_rec(s)
    if v is None:
        print('CLASS: no record for', s)
        continue
    effs = [e for e in lst(v, 'EffectPrototypeSIDs') if e not in SLOT_BLOCK] + (SLOT_BLOCK[:n] if prot else [])
    if s in OWNED_SUIT:                                          # heavy suits whose list the merged fix already owns
        rec = block(suit_txt, s).group(0)
        L = clean_list(lst(rec, 'UpgradePrototypeSIDs'))
        suit_txt = suit_txt.replace(rec, set_or_add(set_list_bskip(rec, 'UpgradePrototypeSIDs', L), 'ArtifactSlots', n))
        m = block(armor_txt, s)
        if m:
            armor_txt = armor_txt.replace(m.group(0), set_list_bskip(m.group(0), 'EffectPrototypeSIDs', effs))
        else:
            armor_txt += f'\n{s} : struct.begin {{bpatch}}\n' + list_block('EffectPrototypeSIDs', effs) + 'struct.end\n'
    else:
        L = clean_list(lst(v, 'UpgradePrototypeSIDs'))
        r = f'{s} : struct.begin {{bpatch}}\n   ArtifactSlots = {n}\n' + (list_block('EffectPrototypeSIDs', effs) if effs else '') + \
            list_block('UpgradePrototypeSIDs', L) + 'struct.end\n\n'
        (class_dlx if s in CLASS_HEAVY_DLX + CLASS_SEALED_DLX else class_txt).append(r)
    CLASS_REPORT.append((s, n, prot, len(L)))

# 3. New Armor Mod suits (their records live in the merged fix's NAM copy): resolve the list they inherit from the
#    Ecologist (ССП-99) and its index overrides, then write it out in full
nam_txt = open(os.path.join(SRC, '..', '..', *P_NAM.split('/')), encoding='utf-8-sig').read().replace('\r\n', '\n')
eco = vrec(IB, 'Anomaly_Scientific_Armor')
for s in CLASS_SEALED_NAM:
    m = re.search(r'^' + s + r' : struct\.begin.*?^struct\.end\n', nam_txt, re.M | re.S)
    rec = m.group(0)
    base = dict(enumerate(lst(eco, 'UpgradePrototypeSIDs')))
    mm = re.search(r'^   UpgradePrototypeSIDs : struct\.begin[^\n]*\n(.*?)^   struct\.end\n', rec, re.M | re.S)
    if mm:
        for i, x in re.findall(r'\[(\d+)\] = (\S+)', mm.group(1)):
            base[int(i)] = x
    L = clean_list([base[i] for i in sorted(base)])
    n, prot = SLOT_CLASS[s]
    effs = [e for e in lst(eco, 'EffectPrototypeSIDs') if e not in SLOT_BLOCK] + (SLOT_BLOCK[:n] if prot else [])
    r = set_or_add(rec, 'ArtifactSlots', n)
    r = set_list_bskip(r, 'UpgradePrototypeSIDs', L)
    r = set_list_bskip(r, 'EffectPrototypeSIDs', effs)
    nam_txt = nam_txt.replace(rec, r)
    CLASS_REPORT.append((s, n, prot, len(L)))

# 4. weight caps
max_txt = rd(P_MAX)
for eff_type, (idx, val) in CARRY_CAPS.items():
    entry = (f'      [{idx}] : struct.begin {{bpatch}}\n         EffectSID = EEffectType::{eff_type}\n         MaxValue = {val}\n      struct.end\n')
    max_txt = max_txt.replace('   MaxEffectValues : struct.begin {bpatch}\n', '   MaxEffectValues : struct.begin {bpatch}\n' + entry, 1)

# 5. Panzer: Handguard (outer shell) marker moved off the Barrel marker to the left shoulder (tune from a screenshot)
m = block(armor_txt, PZ)
armor_txt = armor_txt.replace(m.group(0), re.sub(r'^struct\.end\n?$', lambda _: (
    '   SectionSettings : struct.begin {bpatch}\n      [1] : struct.begin {bpatch}\n         LeftPosition = -80.0\n'
    '         TopPosition = -100.0\n      struct.end\n   struct.end\nstruct.end\n'), m.group(0), count=1, flags=re.M))
print('classes:', len(CLASS_REPORT))
