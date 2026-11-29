# -*- coding: utf-8 -*-
# Exo trees v3 (exec'd inside build_exo.py after the main suit loop; uses its globals). Every exoskeleton gets the
# Panzer-style tree (panzer_nodes.NEW, + GEN3 on the 3rd-generation «Штурм»), with per-suit percentages and weights from
# exo_plan.suit_plan (same material = same absolute protection; generations decided by the user 2026-11-29).
# Vanilla nodes keep their SIDs (saves keep installs) and are re-placed / re-effected by bpatch; our own refkey nodes are
# edited in place; new nodes are built on the clean template. Ukrainian texts: panzer_texts.UA (shared by every suit).
import sys as _sys
_sys.path.insert(0, HERE)
import exo_plan as _plan
from panzer_nodes import NEW as PZ_NEW, GEN3 as PZ_GEN3
from panzer_texts import UA as PZ_UA

PZ_REF = {'Strike': 'Exoskeleton_Neutral_Armor_protectionPhysical', 'Fire': 'Exoskeleton_Neutral_Armor_protectionThermal',
          'Electro': 'Exoskeleton_Neutral_Armor_protectionElectrical', 'Chem': 'Exoskeleton_Neutral_Armor_protectionChemical1',
          'Rad': 'Exoskeleton_Neutral_Armor_protectionRadiation', 'Psy': 'Exoskeleton_Neutral_Armor_ProtectionPSY',
          'Dur': 'Exoskeleton_Neutral_Armor_wearing4', 'Stam': 'Exoskeleton_Neutral_Armor_regenerationStamina'}
_PZ_DONE = set()
_MODEL = json.load(open(os.path.join(HERE, 'model.json'), encoding='utf-8'))
_EN = {n[0]: (n[4], n[9]) for n in PZ_NEW + PZ_GEN3}


def pz_set(rec, key, val):
    if re.search(r'^   ' + key + r' = ', rec, re.M):
        return set_field(rec, key, val)
    return re.sub(r'^(   SID = [^\n]*\n)', lambda m: m.group(1) + f'   {key} = {val}\n', rec, count=1, flags=re.M)


def _once(sid, fn):
    if sid not in _PZ_DONE:
        fn()
        _PZ_DONE.add(sid)
    return sid


def pz_eff(g):
    m = re.match(r'(Strike|Dur|Fire|Electro|Chem|Rad|Psy|Stam)\+(\d+)%$', g)
    if m:
        sid = f'MRG_P_{m.group(1)}{m.group(2)}'
        return _once(sid, lambda: simple(sid, PZ_REF[m.group(1)], f'{m.group(2)}.0%'))
    m = re.match(r'Cap\+(\d+)kg$', g)
    if m:
        kg = int(m.group(1))
        sid = f'MRG_ExoCap{kg}'
        _once(sid, lambda: carry(sid, kg, 'Exoskeleton_Neutral_Armor_carryingCapacity', 'Exoskeleton_Neutral_Armor_AdditionalInventoryWeight',
                                 'Exoskeleton_Neutral_Armor_PenaltyLessWeight', kg))
        # list the two real effects, not the composite: a Composite prints as a bare grey number in the tooltip
        return [sid + '_Max', sid + '_Comfort']
    if g == 'Sprint':
        return 'AddSprintEffect'
    m = re.match(r'Bleed-(\d)$', g)
    if m:
        sid = f'MRG_ExoBleed{m.group(1)}'
        return _once(sid, lambda: simple(sid, 'ArtifactDegenBleeding2', m.group(1)))
    m = re.match(r'Health regen(?: (\d))?$', g)
    if m:
        n = m.group(1) or '1'
        sid = 'MRG_ExoRegenHP' + ('' if n == '1' else n)
        return _once(sid, lambda: simple(sid, 'Artifact_HeartOfChornobyl_RegenHP', n,
                                         '   LocalizationSID = consumable_regenerationHealth\n   Positive = EBeneficial::Positive\n'))
    raise ValueError(g)


def _flat(it):
    out = []
    for e in it:
        out += e if isinstance(e, list) else [e]
    return out


# picture / icon for brand-new nodes, borrowed from a Panzer node of the same kind
PZ_IMG = {'MRG_Aramid': 'EXOprotectionPhysical_Left_1_1', 'MRG_SidePlates': 'EXOprotectionPhysical_Left_3_1',
          'MRG_Membrane': 'protectionThermal_protectionChemica_Left_3_1', 'MRG_HeatCoat': 'protectionThermal_Left_1_2',
          'MRG_Seals': 'protectionChemical_protectionElectrical_Left_3_2', 'MRG_Faraday': 'protectionElectrical_Left_1_1',
          'MRG_Rebreather': 'protectionRadiation_Left_2_2', 'MRG_HeavyDrives': 'Backpack_Right_2_1', 'MRG_HipPack': 'Backpack_Right_2_1',
          'MRG_Hemostatic': 'EXOMaxDurability_Left_2_1', 'MRG_HipActuators': 'EXOregenerationStamina_Right_1_1',
          'MRG_AutoInjector': 'EXOregenerationStamina_Right_1_1', 'MRG_Psy1': 'PSY_Left_3_2', 'MRG_Psy2': 'PSY_Left_3_2',
          'MRG_CoolingUnit': 'EXOregenerationStamina_Right_1_1', 'MRG_MedModule': 'EXOMaxDurability_Left_2_1'}
for _role, (_lab, _why) in _EN.items():
    KEYS_OUT[f'sid_upgrades_MRG_Pz_{_role}_name'] = [PZ_UA[_role][0], _lab]
    KEYS_OUT[f'sid_upgrades_MRG_Pz_{_role}_description'] = [PZ_UA[_role][1], _why]

TREE_SUITS = list(_plan.SUITS)                                  # every exoskeleton, the Panzer first
REBUILT = tuple(s + '_' for s in TREE_SUITS)
TREE_SIDS = {}


def build_tree(suit):
    p = _plan.suit_plan(suit, _MODEL)
    pre = suit + '_'
    noblock = f'{suit}_MRG_RadContainer_5'                       # defined, never in the suit's list -> never installed
    rows = {r['role']: r for r in p['rows']}

    def sidof(role):
        # a role a suit fills with a NEW node gets an MRG_ name: role names are vanilla-style, and a vanilla record of that
        # name can exist outside the suit's tree (found 2026-11-29: Loners' electro+chem merged with a stray vanilla block)
        v = rows[role]['vanilla']
        return pre + (v if v else role if role.startswith('MRG_') else 'MRG_' + role)
    sids, newsids = [], []
    UPG.append(f'// {suit} ({p["class"]}): exo tree v3 - new nodes (vanilla nodes are re-placed in the bpatch block above)\n')
    for r in p['rows']:
        if r['skip']:
            continue
        role = r['role']
        sid = sidof(role)
        effs = _flat(pz_eff(g) for g in r['gives']) + ([weff(r['kg'])] if r['kg'] else [])
        reqs = [sidof(n) for n in r['needs']]
        if suit == PZ:
            items = [f'Blueprint_{PZ}_Upgrade_{r["fd_panzer"]}'] if r['fd_panzer'] else []
        elif p['class'] == 'gen3':
            items = []                                          # user: no blueprints on the 3rd-generation suit
        elif role == 'MRG_Rebreather' and not r['vanilla']:
            items = rows['protectionThermal_protectionChemica_Left_3_1']['items']
        else:
            items = r['items']
        t = r['tier']
        cost = TIER_COST[t - 1]
        tkey = f'sid_upgrades_MRG_Pz_{role}'
        row = r['row']
        part = r['part']
        lns = [lines_for(row)] * len(reqs) if reqs else ['None']
        d = upg(sid)
        if sid in TXT and 'refkey=' in TXT[sid].split(chr(10))[0]:     # our own node definition: edit in place
            rec = TXT[sid]
            x = pz_set(pz_set(rec, 'Text', tkey + '_name'), 'Hint', tkey + '_description')
            x = pz_set(x, 'UpgradeTargetPart', 'EUpgradeTargetPartType::' + part)
            x = pz_set(pz_set(x, 'HorizontalPosition', t - 1), 'VerticalPosition', 'EUpgradeVerticalPosition::' + row)
            x = pz_set(x, 'BaseCost', cost)
            x = set_list(x, 'EffectPrototypeSIDs', effs)
            x = set_list(x, 'RequiredUpgradePrototypeSIDs', reqs) if reqs else re.sub(
                r'^   RequiredUpgradePrototypeSIDs : struct\.begin.*?^   struct\.end\n', '', x, flags=re.M | re.S)
            x = set_list(x, 'ConnectionLines', ['EConnectionLineState::' + y for y in lns])
            for nm in ('shared_txt', 'panzer_txt'):
                globals()[nm] = globals()[nm].replace(rec, x)
            TXT[sid] = x
        elif d['exists'] and r['vanilla']:                      # vanilla node: one bpatch record (merged with BP)
            body = (f'   Text = {tkey}_name\n   Hint = {tkey}_description\n   UpgradeTargetPart = EUpgradeTargetPartType::{part}\n'
                    f'   HorizontalPosition = {t - 1}\n   VerticalPosition = EUpgradeVerticalPosition::{row}\n   BaseCost = {cost}\n')
            # a patch replaces list entries by index but never removes one (found in game 2026-11-29): pad requirement
            # and effect lists over the vanilla length, point vanilla blocks at a never-installed SID
            vr = vrec(UB, sid) or ''
            vreq, vblk, veff = lst(vr, 'RequiredUpgradePrototypeSIDs'), lst(vr, 'BlockingUpgradePrototypeSIDs'), lst(vr, 'EffectPrototypeSIDs')
            if len(veff) > len(effs):
                _once('MRG_NoEffect', lambda: simple('MRG_NoEffect', 'Exoskeleton_Neutral_Armor_reductionWeight', '0',
                                                     '   LocalizationSID = Empty\n   ShowUpgradeEffect = false\n   ShowUpgradeEffectValue = false\n'))
                effs = effs + ['MRG_NoEffect'] * (len(veff) - len(effs))
            body += '   EffectPrototypeSIDs : struct.begin {bskipref}\n' + ''.join(f'      [{i}] = {e}\n' for i, e in enumerate(effs)) + '   struct.end\n'
            if vreq and not reqs:
                raise SystemExit(f'{sid}: vanilla requirements cannot be cleared by bpatch')
            if reqs and len(vreq) > len(reqs):
                reqs = reqs + [reqs[-1]] * (len(vreq) - len(reqs))
                lns = [lines_for(row)] * len(reqs)
            if vblk:
                body += '   BlockingUpgradePrototypeSIDs : struct.begin {bskipref}\n' + ''.join(
                    f'      [{i}] = {noblock}\n' for i in range(len(vblk))) + '   struct.end\n'
            if reqs:
                body += '   RequiredUpgradePrototypeSIDs : struct.begin {bskipref}\n' + ''.join(f'      [{i}] = {y}\n' for i, y in enumerate(reqs)) + '   struct.end\n'
            vitems = lst(vr, 'RequiredItemPrototypeSIDs')
            if vitems and not items:
                raise SystemExit(f'{sid}: vanilla blueprint cannot be cleared by bpatch')
            if items:
                body += '   RequiredItemPrototypeSIDs : struct.begin {bskipref}\n' + ''.join(f'      [{i}] = {y}\n' for i, y in enumerate(items)) + '   struct.end\n'
            body += lines_block(lns)
            BP[sid].append(body)
        else:                                                    # new node on the clean template
            src = upg(f'{PZ}_{PZ_IMG.get(role, role)}')
            f = {'Text': tkey + '_name', 'Hint': tkey + '_description', 'Image': src['Image'], 'Icon': src['Icon'],
                 'IsModification': src.get('IsModification', 'false')}
            UPG.append(node(sid, f, part, t - 1, row, effs, reqs=reqs, items=items, cost=cost))
            newsids.append(sid)
        sids.append(sid)
        REPORT.append(f'{suit:34} {role:52} {", ".join(effs)}  [{part} {t}{row[0]}]')
    TREE_SIDS[suit] = sids
    return sids, newsids


for _s in TREE_SUITS:
    _sids, _new = build_tree(_s)
    if _s == ULT:
        continue                                                 # the Ultimate list is assembled in build_exo (Stock line)
    # keep the suit's Stock-column nodes (leg actuators / servos / heavy sprint) and the shared quest + belt nodes
    _stock = [x for x in LISTS[_s] if x.startswith(_s + '_MRG_') and re.search(r'_MRG_(HandServos|Sprint)$', x)]
    LISTS[_s] = _sids + _stock + ['FaustPsyResist_Quest_1_1', 'AB_Slots1', 'AB_Slots2']
    NEW_SIDS[_s] = NEW_SIDS[_s] + _new
# the merged fix's old Panzer file priced every Panzer node at 150 (and loads after this file): drop that for the v3 nodes
for sid in TREE_SIDS[PZ]:
    m = block(panzer_txt, sid)
    if m:
        panzer_txt = panzer_txt.replace(m.group(0), m.group(0).replace('   BaseCost = 150\n', ''))
