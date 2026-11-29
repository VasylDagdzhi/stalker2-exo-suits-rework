# S.T.A.L.K.E.R. 2 — Exoskeleton rework (servo-powered suits)

A config rework of all 10 player exoskeletons in S.T.A.L.K.E.R. 2: Heart of Chornobyl. The suits get realistic weights, servo carry bonuses that pay for the suit's own weight, material-based upgrades, one hand-servo package and a three-tier leg-actuator speed line.

It ships inside the author's merged compatibility patch `~mods\ZZZ-MergedFix`, which loads after OXA Prototype, the Triple Artifact Belt, BPR and the New Armor Mod. These mods only change protection and upgrade lists; none of them touches exo weight or carry values.

> **Status (2026-11-29):** installed, not yet tested in game. See the test checklist in [docs/ARMOR_GUIDE.md](docs/ARMOR_GUIDE.md#9-in-game-test-checklist).

## What it changes

### Suits

| Group | Suits | Suit weight | Servo carry bonus (both limits) | Net gain |
|---|---|---|---|---|
| Standard | Exoskeleton (Neutral), Mercenary, Freedom, Monolith, Panzer (Duty) | 30 kg | +60 kg | +30 kg |
| Battle | Varta battle exo | 65 kg | +105 kg | +40 kg |
| Heavy | Heavy Freedom, Heavy Monolith, Heavy Duty, Heavy Varta (Ultimate edition) | 55 kg | +125 kg | +70 kg |

"Both limits" means the bonus is added to the no-penalty weight (vanilla 50 kg) and to the maximum weight (vanilla 80 kg).

Vanilla values, for comparison: suits weighed 10.5–20 kg and gave +8 to +22. The Heavy Duty exo gave nothing at all.

### Upgrades (same rules on every suit)

The first column is the standard value; the second is the value for the battle and heavy suits.

| Node | Material | Effect | Weight, standard | Weight, battle/heavy |
|---|---|---|---|---|
| First armor plate node | Steel | protection as before, durability +20% | +8 kg | +10 kg |
| Later armor plate nodes | Ceramic composite | protection +20%, durability +10% | +4 kg | +5 kg |
| Durability nodes | Titanium frame parts | durability as before | −2 kg | −3 kg |
| Weight-reduction nodes | Carbon-fibre servo housings | — | −3 kg | −4 kg |
| Fire lining | Aramid | as before | +0.5 kg | +0.5 kg |
| Chemical lining | Butyl rubber membrane | as before | +1 kg | +1 kg |
| Electrical lining | Dielectric / Faraday mesh | as before | +1 kg | +1 kg |
| Combined linings | — | as before | +1.5 kg | +1.5 kg |
| Radiation lining | Lead-polymer | as before | +3 kg first, +2 kg next | same |
| Psy | electronics | as before | 0 | 0 |
| Capacity / backpack nodes | — | +15 kg on both limits (was +10%) | — | — |
| Stamina nodes | servo tuning | stamina regeneration only (the old −1 kg removed) | — | — |

**Hand servos (all 10 suits):** weapon sway −30%, recoil −25%, spread −10%. The tooltip shows "Accuracy +25%".

**Leg actuators (new Stock-column line):**
- Tier I: +5% movement speed.
- Tier II: +5% more, 10% in total.
- Tier III: +8% more, 18% in total.

On the Heavy Freedom and Heavy Duty exos, the sprint node also acts as tier I.

**Ultimate Heavy Varta exo:** it gets its own copy of the Neutral exo tree (`HeavyExoskeleton_Varta_Armor_*`) with heavy-suit values. Vanilla shared the Neutral nodes, so this suit used to change whenever the Neutral exo changed.

### Not possible with config files

- **Durability-based slowdown.** Effects can't read the suit's durability.
- **Different decay rate per protection type.** The engine uses one global coefficient for all protection types.

Details are in the guide.

## Repository layout

| Path | What |
|---|---|
| [docs/ARMOR_GUIDE.md](docs/ARMOR_GUIDE.md) | **Reusable guide** for adding or changing armor capabilities: game data model, effect types, units, the upgrade grid, override rules, technicians, texts, packing, engine limits, recipes, test checklist and a symptom table. |
| `tools/build_exo.py` | Generator. Reads the pristine MergedFix config files, writes the reworked ones. All values are constants at the top. |
| `tools/add_keys_exo.py`, `tools/exo_upgrade_keys.json` | Adds the UA/EN texts of the new upgrade nodes to the text (LocalizationDatabase) chunk. |
| `tools/pack_exo.ps1` | Copies the generated configs into the MergedFix staging folder, packs the P pak and the B text container, backs up and installs. The paths at the top point at the author's folders. |
| `tools/cfgbin.py`, `locres.py`, `autodb.py` | Readers for vanilla `.cfg.bin` configs, `.locres` text and the LocalizationDatabase chunk. |
| `tools/rec.py`, `dump2.py`, `tree.py`, `grid.py`, `modgrep.py`, `exestr.py` | Investigation helpers: print any record; exo weight/carry dump; upgrade trees with effect values; upgrade grid positions; grep mod configs; search the game binary for names. |
| `generated/` | The generated config files exactly as packed into `zzzzzzzzzzzz_MergedFix_P.pak` (under `Stalker2/Content/GameLite`). |
| `reference/` | Dumps used for the design: vanilla weights and carry, vanilla upgrade trees, weight thresholds, the upgrade grid before and after, the per-node effect changes. |

The merged patch's other contents (OXA copies, trader stock, the other suits) are not in this repository; only the files this rework touches are.

## Rebuild

```powershell
python -I tools\build_exo.py <_mfp_before_exo>\Stalker2\Content\GameLite <out> <vanilla GameData> tools <techs.json>
```

The arguments are:
1. The MergedFix config tree before the rework. The generator must run on that pristine copy, because it edits files in place.
2. An output folder.
3. Vanilla `GameData`, holding the `.cfg.bin` files unpacked from `pakchunk0`.
4. The tools folder.
5. `techs.json`: the OXA technician upgrade lists, one SID list per technician.

```powershell
python tools\add_keys_exo.py <text chunk before> <text chunk out>
```

```powershell
powershell -File tools\pack_exo.ps1
```

`pack_exo.ps1` refuses to run while the game or the Zone Kit editor is running.

## Undo

1. Copy the backed-up files (`Documents\STALKER2_ModBackups\MergedFix_before_exo_2026-11-29\*`) into `~mods\ZZZ-MergedFix`.
2. Restore `_mfp_before_exo` as the staging folder.

## Credits

Vanilla game data by GSC Game World, reused by reference. Built for the author's mod collection: OXA Prototype, Triple Artifact Belt, New Armor Mod, BPR Equipment Expanded and PointOfNoReturn Backpacks. For personal use.
