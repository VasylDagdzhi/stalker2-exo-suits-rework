# -*- coding: utf-8 -*-
# Panzer v2 (exec'd inside build_exo.py after the main suit loop; uses its globals).
# Tree from panzer_nodes.NEW, Ukrainian texts from panzer_texts.UA. Vanilla nodes keep their SIDs (saves keep installs)
# and are re-placed / re-effected by bpatch; our own nodes are edited in place; new nodes are built on the clean template.
import sys as _sys
_sys.path.insert(0, HERE)
from panzer_nodes import NEW as PZ_NEW
from panzer_texts import UA as PZ_UA

PZ_REF = {'Strike': 'Exoskeleton_Neutral_Armor_protectionPhysical', 'Fire': 'Exoskeleton_Neutral_Armor_protectionThermal',
          'Electro': 'Exoskeleton_Neutral_Armor_protectionElectrical', 'Chem': 'Exoskeleton_Neutral_Armor_protectionChemical1',
          'Rad': 'Exoskeleton_Neutral_Armor_protectionRadiation', 'Psy': 'Exoskeleton_Neutral_Armor_ProtectionPSY',
          'Dur': 'Exoskeleton_Neutral_Armor_wearing4', 'Stam': 'Exoskeleton_Neutral_Armor_regenerationStamina'}
_PZ_DONE = set()
PZ_NOBLOCK = f'{PZ}_MRG_RadContainer_5'     # defined, but no longer in the Panzer's list -> can never be installed
# TEMPORARY (2026-11-29): clean re-test of whether ArmorItemWeight can ADD suit weight. One variant per tier-1 node; install
# one, read the suit weight, undo (G). Aramid backer keeps the carry-limit penalty as the reference. Set WTEST = {} to end it.
WTEST = {'EXOprotectionPhysical_Left_1_1': 'MRG_WTest_Plus8kg', 'protectionThermal_Left_1_2': 'MRG_WTest_Plus10pct'}
simple('MRG_WTest_Plus8kg', 'Exoskeleton_Neutral_Armor_reductionWeight', '8', '   Positive = EBeneficial::Negative\n')
simple('MRG_WTest_Plus10pct', 'Exoskeleton_Neutral_Armor_reductionWeight', '10.0%', '   Positive = EBeneficial::Negative\n')


def pz_set(rec, key, val):
    if re.search(r'^   ' + key + r' = ', rec, re.M):
        return set_field(rec, key, val)
    return re.sub(r'^(   SID = [^\n]*\n)', lambda m: m.group(1) + f'   {key} = {val}\n', rec, count=1, flags=re.M)


def pz_eff(g):
    m = re.match(r'(Strike|Dur|Fire|Electro|Chem|Rad|Psy|Stam)\+(\d+)%$', g)
    if m:
        sid = f'MRG_P_{m.group(1)}{m.group(2)}'
        if sid not in _PZ_DONE:
            simple(sid, PZ_REF[m.group(1)], f'{m.group(2)}.0%')
            _PZ_DONE.add(sid)
        return sid
    m = re.match(r'Cap\+(\d+)kg$', g)
    if m:
        kg = int(m.group(1))
        sid = f'MRG_ExoCap{kg}'
        if sid not in _PZ_DONE:
            carry(sid, kg, 'Exoskeleton_Neutral_Armor_carryingCapacity', 'Exoskeleton_Neutral_Armor_AdditionalInventoryWeight',
                  'Exoskeleton_Neutral_Armor_PenaltyLessWeight', kg)
            _PZ_DONE.add(sid)
        # list the two real effects, not the composite: a Composite prints as a bare grey number in the tooltip,
        # AdditionalInventoryWeight prints as the vanilla green "max carry weight" line; PenaltyLessWeight has no label
        return [sid + '_Max', sid + '_Comfort']
    if g == 'Sprint':
        return 'AddSprintEffect'
    if g == 'Bleed-1':
        if 'MRG_ExoBleed1' not in _PZ_DONE:
            simple('MRG_ExoBleed1', 'ArtifactDegenBleeding2', '1')
            _PZ_DONE.add('MRG_ExoBleed1')
        return 'MRG_ExoBleed1'
    if g == 'Health regen':
        if 'MRG_ExoRegenHP' not in _PZ_DONE:
            simple('MRG_ExoRegenHP', 'Artifact_HeartOfChornobyl_RegenHP', '1',
                   '   LocalizationSID = consumable_regenerationHealth\n   Positive = EBeneficial::Positive\n')
            _PZ_DONE.add('MRG_ExoRegenHP')
        return 'MRG_ExoRegenHP'
    raise ValueError(g)


def _flat(it):
    out = []
    for e in it:
        out += e if isinstance(e, list) else [e]
    return out


# picture / icon for brand-new nodes, borrowed from a vanilla node of the same kind
PZ_IMG = {'MRG_Aramid': 'EXOprotectionPhysical_Left_1_1', 'MRG_SidePlates': 'EXOprotectionPhysical_Left_3_1',
          'MRG_Membrane': 'protectionThermal_protectionChemica_Left_3_1', 'MRG_HeatCoat': 'protectionThermal_Left_1_2',
          'MRG_Seals': 'protectionChemical_protectionElectrical_Left_3_2', 'MRG_Faraday': 'protectionElectrical_Left_1_1',
          'MRG_Rebreather': 'protectionRadiation_Left_2_2', 'MRG_HeavyDrives': 'Backpack_Right_2_1', 'MRG_HipPack': 'Backpack_Right_2_1',
          'MRG_Hemostatic': 'EXOMaxDurability_Left_2_1', 'MRG_HipActuators': 'EXOregenerationStamina_Right_1_1',
          'MRG_AutoInjector': 'EXOregenerationStamina_Right_1_1'}
UPG.append('// Panzer v2 (Exoskeleton_Dolg_Armor): new nodes. Vanilla Panzer nodes are re-placed in the bpatch block above.\n')
PZ_SIDS, PZ_NEWSIDS = [], []
for s_, part, t, row, lab, gives, kg, req, fd, why in PZ_NEW:
    sid = f'{PZ}_{s_}'
    effs = _flat(pz_eff(g) for g in gives) + ([weff(kg)] if kg else [])
    if s_ in WTEST:                                              # TEMPORARY suit-weight re-test (see WTEST)
        effs = _flat(pz_eff(g) for g in gives) + [WTEST[s_]]
    reqs = [f'{PZ}_{r}' for r in req]
    items = [f'Blueprint_{PZ}_Upgrade_{fd}'] if fd else []
    cost = TIER_COST[t - 1]
    tkey = f'sid_upgrades_MRG_Pz_{s_}'
    KEYS_OUT[tkey + '_name'] = [PZ_UA[s_][0], lab]
    KEYS_OUT[tkey + '_description'] = [PZ_UA[s_][1], why]
    lns = [lines_for(row)] * len(reqs) if reqs else ['None']
    d = upg(sid)
    if sid in TXT and 'refkey=' in TXT[sid].split(chr(10))[0]:     # our own node definition (sprint drive): edit in place
        rec = TXT[sid]
        r = pz_set(pz_set(rec, 'Text', tkey + '_name'), 'Hint', tkey + '_description')
        r = pz_set(r, 'UpgradeTargetPart', 'EUpgradeTargetPartType::' + part)
        r = pz_set(pz_set(r, 'HorizontalPosition', t - 1), 'VerticalPosition', 'EUpgradeVerticalPosition::' + row)
        r = pz_set(r, 'BaseCost', cost)
        r = set_list(r, 'EffectPrototypeSIDs', effs)
        r = set_list(r, 'RequiredUpgradePrototypeSIDs', reqs) if reqs else re.sub(
            r'^   RequiredUpgradePrototypeSIDs : struct\.begin.*?^   struct\.end\n', '', r, flags=re.M | re.S)
        r = set_list(r, 'ConnectionLines', ['EConnectionLineState::' + x for x in lns])
        for nm in ('shared_txt', 'panzer_txt'):
            globals()[nm] = globals()[nm].replace(rec, r)
        TXT[sid] = r
    elif d['exists']:                                            # vanilla node: one bpatch record (merged with BP)
        body = (f'   Text = {tkey}_name\n   Hint = {tkey}_description\n   UpgradeTargetPart = EUpgradeTargetPartType::{part}\n'
                f'   HorizontalPosition = {t - 1}\n   VerticalPosition = EUpgradeVerticalPosition::{row}\n   BaseCost = {cost}\n'
                '   EffectPrototypeSIDs : struct.begin {bskipref}\n' + ''.join(f'      [{i}] = {e}\n' for i, e in enumerate(effs)) + '   struct.end\n')
        # a patch replaces list entries by index but never removes one: vanilla entries past the end of our list survive
        # (found in game: Ti skeleton kept vanilla's 2nd requirement, the tier-3 combo linings kept their either/or block).
        # So requirement lists are padded with our last entry, and vanilla blocks are pointed at a never-installed SID.
        vr = vrec(UB, sid) or ''
        vreq, vblk = lst(vr, 'RequiredUpgradePrototypeSIDs'), lst(vr, 'BlockingUpgradePrototypeSIDs')
        veff = lst(vr, 'EffectPrototypeSIDs')
        if len(veff) > len(effs):                                # overwrite leftover vanilla effects with a hidden zero
            if 'MRG_NoEffect' not in _PZ_DONE:
                simple('MRG_NoEffect', 'Exoskeleton_Neutral_Armor_reductionWeight', '0',
                       '   LocalizationSID = Empty\n   ShowUpgradeEffect = false\n   ShowUpgradeEffectValue = false\n')
                _PZ_DONE.add('MRG_NoEffect')
            effs = effs + ['MRG_NoEffect'] * (len(veff) - len(effs))
            body = re.sub(r'   EffectPrototypeSIDs : struct\.begin \{bskipref\}\n.*?   struct\.end\n',
                          lambda _: '   EffectPrototypeSIDs : struct.begin {bskipref}\n' + ''.join(
                              f'      [{i}] = {e}\n' for i, e in enumerate(effs)) + '   struct.end\n', body, count=1, flags=re.S)
        if reqs and len(vreq) > len(reqs):
            reqs = reqs + [reqs[-1]] * (len(vreq) - len(reqs))
            lns = [lines_for(row)] * len(reqs)
        if vblk:
            body += '   BlockingUpgradePrototypeSIDs : struct.begin {bskipref}\n' + ''.join(
                f'      [{i}] = {PZ_NOBLOCK}\n' for i in range(len(vblk))) + '   struct.end\n'
        if reqs:
            body += '   RequiredUpgradePrototypeSIDs : struct.begin {bskipref}\n' + ''.join(f'      [{i}] = {x}\n' for i, x in enumerate(reqs)) + '   struct.end\n'
        if d.get('RequiredUpgradePrototypeSIDs') and not reqs:
            raise SystemExit(f'{sid}: vanilla requirements cannot be cleared by bpatch')
        if items:
            body += '   RequiredItemPrototypeSIDs : struct.begin {bskipref}\n' + ''.join(f'      [{i}] = {x}\n' for i, x in enumerate(items)) + '   struct.end\n'
        elif d.get('RequiredItemPrototypeSIDs'):
            raise SystemExit(f'{sid}: vanilla flash drive cannot be cleared by bpatch')
        body += lines_block(lns)
        BP[sid].append(body)
    else:                                                        # new node on the clean template
        src = upg(f'{PZ}_{PZ_IMG[s_]}')
        f = {'Text': tkey + '_name', 'Hint': tkey + '_description', 'Image': src['Image'], 'Icon': src['Icon'],
             'IsModification': src.get('IsModification', 'false')}
        UPG.append(node(sid, f, part, t - 1, row, effs, reqs=reqs, items=items, cost=cost))
        PZ_NEWSIDS.append(sid)
    PZ_SIDS.append(sid)
    REPORT.append(f'{PZ:34} {s_:52} {", ".join(effs)}  [{part} {t}{row[0]}]')
# the merged fix's old Panzer file priced every Panzer node at 150 (and loads after this file): drop that for the v2 nodes
for sid in PZ_SIDS:
    m = block(panzer_txt, sid)
    if m:
        panzer_txt = panzer_txt.replace(m.group(0), m.group(0).replace('   BaseCost = 150\n', ''))
LISTS[PZ] = PZ_SIDS + ['FaustPsyResist_Quest_1_1', 'AB_Slots1', 'AB_Slots2']
NEW_SIDS[PZ] = NEW_SIDS[PZ] + PZ_NEWSIDS
