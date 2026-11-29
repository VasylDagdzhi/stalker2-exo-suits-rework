# -*- coding: utf-8 -*-
"""strip_belt.py <belt GameLite dir (unpacked OverrideContent)> <MergedFix GameLite dir>
The Triple Artifact Belt adds AB_Slots1/2 to every armor by FIXED list index ([23] = AB_Slots1 ...). Its patch applies
after the merged fix in game, so on suits whose whole UpgradePrototypeSIDs list the merged fix replaces ({bskipref}),
those indices overwrite our nodes (servo/speed tiers vanished, belt shown twice). The merged-fix lists already contain
both belt upgrades, so the belt's records for those suits are removed here. Other armors keep the belt's own patch."""
import os, re, sys
BELT, MFP = sys.argv[1:3]
owned = set()
for dp, dn, fn in os.walk(MFP):
    for f in fn:
        if not f.endswith('.cfg') or 'ArmorPrototypes' not in dp:
            continue
        t = open(os.path.join(dp, f), encoding='utf-8-sig').read().replace('\r\n', '\n')
        for m in re.finditer(r'^(\w+) : struct\.begin \{bpatch\}\n(.*?)^struct\.end', t, re.M | re.S):
            if re.search(r'^   UpgradePrototypeSIDs : struct\.begin \{bskipref\}', m.group(2), re.M):
                if 'AB_Slots1' not in m.group(2) or 'AB_Slots2' not in m.group(2):
                    sys.exit(f'{m.group(1)}: our list lacks the belt upgrades - refusing to strip')
                owned.add(m.group(1))
print('suits whose list the merged fix owns:', len(owned))
removed = []
for dp, dn, fn in os.walk(BELT):
    for f in fn:
        if not (f.startswith(('AB_Armor', 'zz_AB_Armor')) and f.endswith('.cfg')):
            continue
        p = os.path.join(dp, f)
        raw = open(p, encoding='utf-8-sig').read()
        crlf = '\r\n' in raw
        t = raw.replace('\r\n', '\n')
        def drop(m):
            if m.group(1) in owned:
                removed.append(m.group(1))
                return ''
            return m.group(0)
        t2 = re.sub(r'^(\w+) : struct\.begin \{bpatch\}\n.*?^struct\.end\n?', drop, t, flags=re.M | re.S)
        if t2 != t:
            t2 = '// merged fix: records for suits whose full upgrade list the merged fix owns were removed (they already carry AB_Slots1/2)\n' + t2
            open(p, 'w', encoding='utf-8', newline='').write(t2.replace('\n', '\r\n') if crlf else t2)
            print('edited', os.path.relpath(p, BELT))
print('removed belt records:', len(removed), sorted(removed))
