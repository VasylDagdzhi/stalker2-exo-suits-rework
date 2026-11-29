#!/usr/bin/env bash
# full exo build + checks (2026-11-29): build_exo -> effective model (schema) -> verify (grid/reqs/blocks) -> technician coverage
D=/c/Users/LJner/AppData/Local/Temp/claude/0ed93ef8c287523a/a63642b8-2c0d-43aa-abaa-dfc5ae4125d2/scratchpad/exo
F=/c/Users/LJner/AppData/Local/Temp/claude/0ed93ef8c287523a/fa87120c-a2d8-4f7a-8e6b-57cb895b406d/scratchpad
B=/c/Users/LJner/Documents/STALKER2_ModBackups
cd $D || exit 1
rm -rf out out_mods newtree; mkdir -p out
PYTHONIOENCODING=utf-8 python build_exo.py "$(cygpath -m $B/_mfp_before_exo/Stalker2/Content/GameLite)" "$(cygpath -m $D/out)" "$(cygpath -m $F/vanilla/Stalker2/Content/GameLite/GameData)" "$(cygpath -m $F/tools)" "$(cygpath -m $F/techs.json)" 2>&1 | grep -i "error\|traceback\|systemexit\|nodes changed" || exit 1
cp -r $B/_mfp_before_exo/Stalker2/Content/GameLite newtree; cp -r out/* newtree/; rm -f newtree/GameData/UpgradePrototypes/zzzz_MRG_PanzerExo.cfg
BELT_UPG="$(cygpath -m $D/unp/ArtifactBeltStalker2-Windows-OverrideContent/Stalker2/Content/GameLite/GameData/UpgradePrototypes/AB_Upgrades.cfg)" python schema.py "$(cygpath -m $D/newtree)" "$(cygpath -m $F/vanilla/Stalker2/Content/GameLite/GameData)" "$(cygpath -m $F/tools)" built.json > /dev/null
PYTHONIOENCODING=utf-8 python - <<'EOF'
import json,os,re
m=json.load(open('built.json',encoding='utf-8'))
for s,d in m.items():
    for sid,h in (('AB_Slots1',1),('AB_Slots2',2)):
        n=d['nodes'].get(sid)
        if n and not n.get('missing'): n.update(part='Stock',h=h,v='Top',lines=['None'] if h==1 else ['Down'])
    if len(d['list'])!=len(set(d['list'])): print('DUP LIST',s)
    miss=[k for k,v in d['nodes'].items() if v.get('missing')]
    if miss: print('MISSING',s,miss)
json.dump(m,open('built.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
for root in ('out','out_mods'):
  for dp,dn,fn in os.walk(root):
    for f in fn:
        t=open(os.path.join(dp,f),encoding='utf-8').read()
        if len(re.findall(r'struct\.begin',t))!=len(re.findall(r'struct\.end',t)): print('UNBALANCED',f)
print('model ok')
EOF
echo "--- verify (expected lines filtered)"
PYTHONIOENCODING=utf-8 python verify.py built.json | grep -v "FREE\|blocks .*MRG_RadContainer_5\|FLOATING AB_Slots1\|=====" 
echo "--- coverage"
PYTHONIOENCODING=utf-8 python coverage.py built.json "$(cygpath -m $F/techs.json)" "$(cygpath -m $F/vfull/Stalker2/Content/GameLite/GameData/NPCPrototypes.cfg.bin)" "$(cygpath -m $F/tools)" "$(cygpath -m $D/newtree/GameData/NPCPrototypes/zzzz_MRG_Technicians.cfg)" coverage.json | grep -c "UNREACHABLE"
