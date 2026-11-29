# Exo rework: copy generated configs into MergedFix staging, pack P + B, install (backup first)
$ErrorActionPreference = 'Continue'
$sp  = 'C:\Users\LJner\AppData\Local\Temp\claude\0ed93ef8c287523a\a63642b8-2c0d-43aa-abaa-dfc5ae4125d2\scratchpad'
$old = 'C:\Users\LJner\AppData\Local\Temp\claude\0ed93ef8c287523a\fa87120c-a2d8-4f7a-8e6b-57cb895b406d\scratchpad'
$rp  = 'C:\Users\LJner\Downloads\OXA Prototype Configurator-939-2-10-6e-1776467330\Files\repak.exe'
$rt  = "$old\retoc\retoc.exe"
$bk  = 'C:\Users\LJner\Documents\STALKER2_ModBackups'
$mods = 'C:\Program Files (x86)\Steam\steamapps\common\S.T.A.L.K.E.R. 2 Heart of Chornobyl\Stalker2\Content\Paks\~mods'
if (Get-Process | Where-Object { $_.ProcessName -match 'Stalker2' }) { 'GAME OR EDITOR RUNNING'; exit 1 }
Copy-Item "$sp\exo\out\*" "$bk\_mfp\Stalker2\Content\GameLite\" -Recurse -Force
# old merged-fix Panzer file: its records now live in zzzz_MRG_ExoRework.cfg (2026-11-29)
Remove-Item "$bk\_mfp\Stalker2\Content\GameLite\GameData\UpgradePrototypes\zzzz_MRG_PanzerExo.cfg" -ErrorAction SilentlyContinue
if (Test-Path "$sp\exo\out_mods") { Copy-Item "$sp\exo\out_mods\*" "$bk\_mfp\Stalker2\Mods\" -Recurse -Force }
$mf = "$sp\exo\mergedfix"
if (Test-Path $mf) { Remove-Item $mf -Recurse -Force -Confirm:$false }; New-Item -ItemType Directory -Force $mf | Out-Null
& $rp pack --version V11 --mount-point ../../../ "$bk\_mfp" "$mf\zzzzzzzzzzzz_MergedFix_P.pak"
& $rt pack-raw "$sp\raw_bpr" "$mf\zzzzzzzzzzzz_MergedFixB_P.utoc" | Out-Null
& $rt verify "$mf\zzzzzzzzzzzz_MergedFixB_P.utoc"
$bm = "$bk\MergedFix_before_exo_2026-11-29"
if (-not (Test-Path $bm)) { New-Item -ItemType Directory $bm | Out-Null; Copy-Item "$mods\ZZZ-MergedFix\*" $bm }
Copy-Item "$mf\zzzzzzzzzzzz_MergedFix_P.pak", "$mf\zzzzzzzzzzzz_MergedFixB_P.utoc", "$mf\zzzzzzzzzzzz_MergedFixB_P.ucas" "$mods\ZZZ-MergedFix\" -Force
Get-ChildItem "$mods\ZZZ-MergedFix" -File | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
