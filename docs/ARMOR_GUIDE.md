# Armor capability guide (S.T.A.L.K.E.R. 2 configs)

This guide covers how body armor, its effects and its upgrade trees work in the game data. It also covers how to change them safely through a later-loading config pak, and what the engine cannot do.

Everything here was checked against the game's own configs (patch 1.x, `pakchunk0`, Ultimate DLC `pakchunk104`) and the game binary during the exo rework. Items marked *unverified* still need an in-game test.

Contents:
1. Where the data lives
2. The armor record
3. Effects: types, units, composites, text
4. Weight and carrying
5. Upgrade nodes and the upgrade grid
6. Overriding records safely (bpatch, bskipref, refkey, load order)
7. Technicians, texts, packing
8. Engine limits (what configs cannot do)
9. In-game test checklist
10. Recipes
11. Symptom → cause → fix

---

## 1. Where the data lives

### Vanilla configs

The configs are binary `.cfg.bin` files in `pakchunk0-Windows.pak` under `Stalker2/Content/GameLite/GameData/`.

| File | Contents |
|---|---|
| `ItemPrototypes.cfg.bin` | armor items (records `TemplateArmor`, `Exoskeleton_*_Armor`, …) |
| `EffectPrototypes.cfg.bin` | every effect |
| `UpgradePrototypes.cfg.bin` | every upgrade node |
| `ObjWeightParamsPrototypes.cfg.bin` | carry weight thresholds (`DefaultWeightParams`) |
| `BoolProviderPrototypes.cfg.bin` / `FloatProviderPrototypes.cfg.bin` | conditions and value providers for effects |
| `CoreVariables.cfg` (text) | global balance numbers (deflection, durability coefficient, …) |
| `NPCPrototypes` | technicians and the upgrades they can install |

DLC suits live in their own paks. For example, `HeavyExoskeleton_Varta_Armor` is in `pakchunk104` → `DLCGameData/Ultimate/ItemPrototypes.cfg.bin`. That record refkeys `Exoskeleton_Neutral_Armor` in the base game.

**Reading them:** use `tools/rec.py <tools> <file.cfg.bin> <SID>...`, which prints the record as text.

- `cfgbin.Bin(path).find_record(sid)` + `.entry()` dumps a record.
- `.S` is the string table.
- Enum values (e.g. every `EEffectType::*`) can be listed from the string table.

### Mods

Mod configs are text `.cfg` files inside `.pak` files.

- `repak list` / `repak get` extract them. Pass **Windows** paths (`cygpath -w`) from Git Bash.
- `tools/modgrep.py` greps the extracted tree.

Before changing an armor, grep every installed mod for its SID to see who else patches it.

During this rework, the only patches on exos were:
- **OXA:** protection values.
- **Triple Artifact Belt:** upgrade list (`AB_Slots1/2`).
- **MergedFix:** strike ×1.4, artifact containers, sprint and servos.

## 2. The armor record

Fields of `TemplateArmor` (every armor inherits them) that matter for capabilities:

| Field | Meaning |
|---|---|
| `Weight` | Item weight in kg. Counts in the inventory while worn (`IgnoreEquippedWeight = false`). |
| `BaseDurability` | Durability points; exos 845, battle/heavy exos 1170. |
| `Protection { Strike Radiation Burn Shock ChemicalBurn PSY Fall }` | Player protection. `ProtectionNPC` is the same block for NPCs wearing it. |
| `EffectPrototypeSIDs` | Effects active while worn, e.g. the carry bonus composite, `ArmorConditionalEffect` (blocks sprint unless the suit has `AddSprintEffect`), `GameplayGasImmune`. |
| `UpgradePrototypeSIDs` | Every upgrade node this suit can show. |
| `ArtifactSlots` | Number of artifact slots. |
| `IncreaseSpeedCoef` | 0 on every vanilla armor (unused lever, *unverified*). |
| `bPreventFromLimping`, `bBlockHead`, `NoiseCoef`, `ArmorSoundType`, `StaggerEffectPrototypeSID` | Other per-suit switches. |
| `SectionSettings` | Positions of the five upgrade sections on the upgrade screen picture. |

Vanilla exo values (see `reference/vanilla_exo_weight_and_carry.txt`):

| Suit | Weight (kg) | Built-in carry |
|---|---|---|
| Most exos | 10.5 | +8 to +22 |
| Neutral exo and Ultimate Varta | 15 | +20 |
| Heavy exos | 20 | +15 / +18 / none (the Heavy Duty exo) |

## 3. Effects

### Types

`EEffectType` has about 160 values. The ones relevant to armor:

| Area | Types |
|---|---|
| Protection | `ProtectionStrike`, `ProtectionBurn`, `ProtectionShock`, `ProtectionChemical`, `ProtectionRadiation`, `ProtectionPSY` |
| Suit | `MaxDurability`, `ArmorItemWeight` (changes the suit's own weight), `ArtifactSlots`, `ArtifactSlotBlock` (radiation-protected container) |
| Carrying | `AdditionalInventoryWeight` (raises max weight), `PenaltyLessWeight` (raises the no-penalty weight) |
| Movement | `MovementSpeed` (the game's "Add Run" effect `MovementSpeedEffect` = 50%), `VelocityChange` (slows: bleeding, anomalies, barbed wire), `VelocityChangeNoCap` (overweight slowdowns) |
| Stamina | `RegenStamina`, `MaxStamina`, `SPDrain` |
| Weapon handling (worn suit applies them to all weapons) | `IdleSwayXModifier`, `IdleSwayYModifier`, `Dispersion`, `Recoil`, `AimingTime`, `AimingMovementSpeed`, `ReloadingTime` |
| Logic | `Composite` (applies `ApplyExtraEffectPrototypeSIDs`), `Conditional` (`ConditionSID` → `TrueEffectSID` / `FalseEffectSID`), `FlagEffect` (e.g. `AddSprintEffect`) |

### Values and units

- `ValueMin` / `ValueMax` hold the value.
- A trailing `%` marks a relative value: protection `15.0%`, durability `20.0%`, speed `5%`. Negative percentages are improvements for sway, spread and recoil (`IdleSwayXPos20Effect` = `-20%`, `RecoilPos20Effect` = `-20%`).
- `ArmorItemWeight` is plain kg: vanilla `-1`. **It can only reduce weight.** Vanilla never uses a positive value, and in game a positive value (`+3`) also *lowered* the suit weight (user test, 2026-11-29). To make an upgrade heavier, take the same kg off both carry limits instead (`AdditionalInventoryWeight` and `PenaltyLessWeight` at `-N`, as vanilla `SleepinessNegativeCarryweightEffect` does), wrapped in a composite labelled `general_weight` with `Positive = EBeneficial::Negative`. The suit weight number then stays the same, but the load you can carry drops by exactly that much.
- Artifact carry bonuses are plain kg (`ArtifactAdditionalInventoryWeight1` = `3`), and so are the backpack mod's (`6`).
- Vanilla exo carry bonuses are written as **`20.0%`**. This rework uses plain kg like the artifacts. *Unverified:* confirm with the inventory max-weight readout (section 9).

Ready-made handling effects (reuse them, or refkey them and change the value):

| Family | Existing values |
|---|---|
| `IdleSwayX/YPos*Effect` | 10, 15, 20 |
| `DispersionPos*Effect` | 5, 10, 15, 20, 25, 30 |
| `RecoilPos*Effect` | 5, 7, 10, 12, 15, 20 |
| `MaxDispersionPos*Effect` | 10, 15, 20, 25, 30, 40, 50 |

### Composites and tooltips

- A `Composite`'s own `ValueMin` is only what the tooltip shows. The real work is done by its children. Vanilla "Accuracy +20%" was actually sway −15% and spread −15%.
- Tooltip name key = `sid_effects_<LocalizationSID>_name`. `LocalizationSID = Empty` hides the line.

Useful existing names:

| LocalizationSID | Tooltip text |
|---|---|
| `armor_protectionPhysical` | Physical protection |
| `armor_wearing` | Max durability |
| `armor_reductionWeight` | Weight reduction |
| `general_weight` | Weight (use it for weight *increases*, with `Positive = EBeneficial::Negative`) |
| `increase_max_inventory_weight` | Maximum weight |
| `Armor_carryingCapacity` | Carrying capacity increase |
| `armor_accuracy` | Accuracy |
| `armor_sprint` | Sprint |
| `increase_movement_speed` | Speed increase (exists in UA and EN, unused by vanilla) |

### Conditions

`Conditional` effects take a `BoolProvider`. The available provider types are `And`, `Or`, `Not`, `Constant`, `FactionRelation`, `GlobalVar`, `ObjParam`, `PlayerRank`, `PlayerUnderRoof`, `TargetHasEffectBoolProvider`, `TargetInShelter`, `TargetRank`, `TargetRelation` and `TraderRegeneration*`.

- `ObjParam` can only read `IsAimingOut`, `IsDetectorInHands`, `IsNightVisionEnabled` and `IsOffsetAimingEnabled`.
- Float providers can only read `AimAlpha`, `OffsetAimAlpha` and `Wetness`, plus `PlayerVital` and `Weather`.

**Nothing reads armor durability** (section 8).

## 4. Weight and carrying

`DefaultWeightParams` (`reference/vanilla_weight_thresholds.txt`):

| Setting | Value |
|---|---|
| `MaxInventoryMass` | 80 |
| `InventoryPenaltyLessWeight` | 49.99 |

Penalty steps by carried weight:

| From | Speed | Stamina regen | Jogging |
|---|---|---|---|
| 50 kg | −15% | −10% | — |
| 60 kg | −30% | reduced | — |
| 70 kg | −50% | reduced | blocked |
| 80 kg | −50% | reduced | blocked |

At "Overweight" (above the max), walking is blocked too.

- Worn armor counts toward carried weight. A suit's real gain is its carry bonus minus its own weight.
- **Realistic sizing used here:**
  - Powered load carriers weigh about 24 kg before armor.
  - Ceramic plates are about 2.5–3.5 kg each; steel plates are heavier.
  - Lead linings are heavy.
  - Real exos are rated for about 90 kg of payload.

## 5. Upgrade nodes and the grid

### Node fields

| Field | Meaning |
|---|---|
| `Text` / `Hint` | Text keys (`sid_upgrades_<x>_name` / `_description`). |
| `Image` / `Icon` | Pictures shown for the node. |
| `BaseCost` | Price. Vanilla tiers are 7500 / 15000 / 30000. |
| `IsModification` | Upgrade flag copied from vanilla nodes; servo and sprint nodes use `true`. |
| `UpgradeTargetPart` | The column: `Barrel`, `Handguard`, `Body`, `PistolGrip`, `Stock`. |
| `HorizontalPosition` | 0, 1 or 2 (tiers, left to right). |
| `VerticalPosition` | `Top`, `Down` or `None` (middle). |
| `EffectPrototypeSIDs` | What the node gives. |
| `RequiredUpgradePrototypeSIDs` | The nodes it needs first. |
| `BlockingUpgradePrototypeSIDs` | Nodes it locks out (either/or choices). |
| `RequiredItemPrototypeSIDs` | Items it needs, e.g. the suit's flash drive `Blueprint_<suit>_Upgrade_N`. |
| `ConnectionLines` | One `EConnectionLineState` per required node. |

### Grid rules

These rules come from the vanilla layouts (`reference/upgrade_grid_*.txt`):

- Each tier has **three rows**: `Top`, `None` (middle) and `Down`. Vanilla uses all three in one tier, e.g. Neutral exo Body tier 2 has radiation on top, sprint in the middle and psy at the bottom. So a column holds at most 9 nodes.
- Two nodes on the same column + tier + row are drawn on top of each other. Vanilla has several of these (section 11), and the artifact belt added two more on every armor.
- Root nodes sit at H 0 with `ConnectionLines [None]`. A root at H 1 or 2 works but has no line into it (the belt slots).
- A node's line value follows its **own** row: `Top` node → `Down`, `Down` node → `Top`, `None` node → `Middle`. There is one entry per required node.
- Requirements in vanilla always point one tier to the left in the same column. The exception is psy III on some suits, which also needs a tier-1 node.
- In vanilla, the `Stock` column only holds the Faust psy quest node at 0 `Top`; no other armor upgrade in the game or in the installed mods uses it.
- The Faust node is one shared record on every armor. Quests add it to technicians and fire on its install by SID, so **it cannot be moved or copied**.

The rework's Stock column (v2):

| Row | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| Top | Faust psy (quest) | Belt slots I (all armors) | Belt slots II |
| Middle | Hand servos I | Hand servos II | Hand servos III |
| Bottom | Leg actuators I (Heavy Freedom/Duty: sprint + legs I) | Leg actuators II | Leg actuators III |

The full layout of every suit is on the [review page](https://claude.ai/artifact/QQ8ujxh37j9wSfKdzgFD3U). A copy is in [exo_schema_review.html](exo_schema_review.html).

### Verification tools

Run these after every layout change:
- `tools/schema.py` builds the effective model of all 10 suits: vanilla + MergedFix files, with the belt records via `BELT_UPG=<AB_Upgrades.cfg>`.
- `tools/verify.py` reports overlaps, missing records, one-way or broken blocks, line counts and free slots.
- `tools/coverage.py` reports technician coverage and unreachable nodes (see [TECHNICIANS.md](TECHNICIANS.md)).
- `tools/gen_html.py` draws the ASCII schemas and the review page.

### Classifying nodes by effect

Node names are not reliable. Some "durability" nodes also gave −1 kg; Backpack and pockets nodes are capacity nodes. Classify by effect types instead, as `plan_suit()` in `build_exo.py` does:

| Effect types on the node | Treated as |
|---|---|
| `ProtectionStrike` | plate |
| `AdditionalInventoryWeight` | capacity |
| `MaxDurability` (no strike) | durability |
| `RegenStamina` | stamina |
| only `ArmorItemWeight` | weight reduction |
| only linings | lining |

Two vanilla gaps to know about:
- Some nodes listed on suits have no record at all: `Exoskeleton_Neutral_Armor_protectionChemical_protectionTherma_Left_3_2` and `HeavyExoskeleton_Monolith_…_Left_3_2`. Skip them.
- Several upgrades share effect records across suits. For example, Heavy Freedom uses `Exoskeleton_Svoboda_Armor_reductionWeight`. Never edit a shared vanilla effect: give the node its own effect.

## 6. Overriding records safely

- **Patch:** `<SID> : struct.begin {bpatch}` changes only the fields you write.
- **Replace a whole list:** inside a bpatch, write `List : struct.begin {bskipref} [0] = … struct.end`. The list then has exactly your entries. This is used for suit `UpgradePrototypeSIDs`, item `EffectPrototypeSIDs` and node `EffectPrototypeSIDs`.
- **New records:** `{refurl=../UpgradePrototypes.cfg;refkey=<vanilla SID>}`, `{refurl=../EffectPrototypes.cfg;refkey=…}`.

**Pitfall:** inherited list entries survive an empty `{bskipref}` list in a refkey'd record. Build new upgrade nodes on a clean template with empty lists. This rework uses `Exoskeleton_Dolg_Armor_protectionRadiation_Left_1_2`, which has no requirements, items or blockers and a single effect.

- **Load order:** config files are applied in name order, so `zzzz_MRG_*` wins over `zz_AB_*` and OXA.
- Two different files may bpatch different fields of the same record; that works in game.
- Two files that both **replace** the same list overwrite each other, and so do two files that append `[*]` to the same technician list. Keep one owner per list.
- **Patch vs. new record:** a DLC suit is patched under its own DLC path, e.g. `DLCGameData/Ultimate/ItemPrototypes/ArmorPrototypes/…`. Upgrade and effect records it uses can live in base `GameData`.
- **Saves:** items in a save may keep values from the build they were created with. Test with freshly generated suits.

## 7. Technicians, texts, packing

### Technicians

- An upgrade only installs at a technician whose `Upgrades` list contains its SID.
- OXA replaces the technician lists (1276 entries), so new SIDs are appended with `[*] : struct.begin UpgradePrototypeSID = … Enabled = true struct.end`.
- Keep all of these appends in the single file `GameData/NPCPrototypes/zzzz_MRG_Technicians.cfg`.
- Rule used: a technician gets a suit's new nodes if they already service any node of that suit. Banzai (`supack_technician_banzaj_0`) gets everything.

### Texts

- UA and EN go into the merged LocalizationDatabase chunk (`raw_bpr/chunks/b6e756fdecdd1e6000000001`) with `add_keys_exo.py`.
- Then pack it as `zzzzzzzzzzzz_MergedFixB_P` with `retoc pack-raw`.
- **Keep nothing else in `raw_bpr/chunks`.** A stray backup file there makes `pack-raw` fail ("expected 12 byte hex string") and leaves a 0-byte `.utoc` that would get installed.

### Packing

```powershell
repak pack --version V11 --mount-point ../../../ <staging> zzzzzzzzzzzz_MergedFix_P.pak
```

The game must be closed. Vortex hardlinks `~mods`, so never edit installed mod files in place; copy new files over them.

## 8. Engine limits (what configs cannot do)

1. **Effects that depend on armor durability.** No `BoolProvider` / `FloatProvider` reads the worn suit's durability. The game binary has no durability-to-movement setting, only `ArmorDurabilityParamsCoef`, the HUD durability colours, `LowDurabilityThreshold` and the sell/disassembly limits. A slowdown by durability needs Blueprint logic that polls the suit and applies effects, like the backpack mod's world subsystem. That can't be authored headlessly, and the quest/GlobalVar approach failed earlier.
2. **Per-protection-type durability decay.** Durability scales all protections together through one global `CoreVariables` value, `ArmorDurabilityParamsCoef = 0.7` (the helmet equivalent is `HelmetDurabilityParamsCoef = 0.7`). Its exact formula is *unverified*. You can make the loss stronger or weaker for every armor at once, not per type or per suit.
3. **A fourth upgrade tier.** The grid has H 0–2 in five columns. Anything more needs fewer nodes elsewhere.
4. **Upgrade names on existing vanilla nodes.** They use vanilla text keys shared by many suits. Renaming one renames it everywhere; use a new key instead.

## 9. In-game test checklist

1. **Carry units:** standard exo on, then off. The inventory max weight should read 140 with it on and 80 with it off. If it reads about 80.6, the game took the values as fractions; switch to the vanilla `NN.0%` style.
2. **Suit weight:** the tooltip and inventory should show 30 / 65 / 55 kg. Use freshly generated suits (trader restock or a new spawn).
3. **Upgrade screen:** the Stock column should show Faust and the belt slots on top, hand servos I–III in the middle and leg actuators I–III at the bottom. On the Heavy Freedom/Duty exos, the bottom row starts with sprint. Compare with the [review page](https://claude.ai/artifact/QQ8ujxh37j9wSfKdzgFD3U).
7. **"Needs" semantics:** on a Heavy Duty exo, buy chemical I only and check that electrical II unlocks. See [TECHNICIANS.md § 6](TECHNICIANS.md#6-needs-with-two-required-upgrades).
4. **Speed tiers:** time a fixed run with tier 0 and with tier III. If nothing changes, `MovementSpeed` is not the right type; try `VelocityChange` with the same percentages.
5. **Weight effects:** installing a steel plate raises the suit weight by 8 or 10 kg, and carbon housings lower it.
6. **Technicians:** a technician who serviced the suit before (e.g. Harpia, Shurup) should offer the new nodes. Check the Ultimate Heavy Varta tree.

## 10. Recipes

### Change suit weight or carry

In `build_exo.py`, edit `SUIT_W` / `CARRY` (per group) or the `GROUP` mapping. Rerun the generator and the pack script.

### Change a material's weight or effect

Edit the `W_*` constants, `W_LINING`, or the branches in `plan_suit()`.

For new effect values, add a `simple()` line refkeying a vanilla effect of the same type (e.g. `Exoskeleton_Neutral_Armor_wearing4` for durability).

### Add a new upgrade line to every suit

1. Pick free grid slots per suit (run `tools/grid.py`) and a `LAYOUT` type.
2. Build the nodes with `node()`. It uses the clean template, sets lines from the row, and adds a cost per tier.
3. Add the SIDs to `NEW_SIDS[suit]`. The suit lists and the technicians are then updated automatically.
4. Add UA/EN text keys to `tools/exo_upgrade_keys.json` and run `add_keys_exo.py`.

### Give another armor (non-exo) the same treatment

Add it to a group in `build_exo.py`. If its list lives in another file, extend `LISTS`. Check that its first plate node is the right "steel" tier.

### Give a DLC suit its own tree

Clone the tree it borrows, as `cmap` does for the Ultimate Varta:
- Remap requirements and blockers to the clones.
- Keep the flash-drive items.
- Write the full `UpgradePrototypeSIDs` list in the DLC path patch, including `FaustPsyResist_Quest_1_1` and `AB_Slots1/2` at the end.

### Change hand-servo strength

Edit the `MRG_Servo*` values and the `MRG_Panzer_HandServos` children in `build_exo.py`.

## 11. Symptom → cause → fix

| Symptom | Cause | Fix |
|---|---|---|
| New upgrade node missing on the screen | SID not in the suit's `UpgradePrototypeSIDs` list, or two files replace the list | One file owns the list (`zzzz_MRG_SuitRework.cfg`, `zzzz_MRG_Armor.cfg` for the Panzer, the DLC path for Ultimate). |
| "Cannot upgrade" at the technician | SID not in that technician's list | Append it in `zzzz_MRG_Technicians.cfg` (one file for all appends). |
| New node needs old removed nodes | Inherited requirement lists from a refkey'd source | Build on the clean template. |
| Belt or other mod's upgrade vanished from a suit | Our `{bskipref}` list replaced theirs | Include `AB_Slots1`, `AB_Slots2` (and any other mod's SIDs) at the end of our list. |
| Texts show raw keys | Key not in the B container, or a 0-byte `.utoc` installed | Rerun `add_keys_exo.py` and pack with a clean `raw_bpr/chunks`, then check the `.utoc` size is greater than 0. |
| Old suit keeps old weight | Value stored in the save item | Test with a newly generated suit. |
| "Adds weight" upgrade lowers the suit weight | Positive `ArmorItemWeight` is applied as a reduction | Use the carry-limit penalty composite (`weff()` in `build_exo.py`). |
| Carry bonus far too big or tiny | Unit mismatch (`%` vs plain kg) | See checklist item 1. |
| Ultimate Heavy Varta changes when the Neutral exo is edited | It shares the Neutral nodes | Use its own cloned tree (this rework). |
| Belt upgrade shown twice (buying one marks both), and a servo/speed tier missing | The Triple Artifact Belt adds AB_Slots1/2 by **fixed list index** (`[23] = AB_Slots1`) and its patch applies after the merged fix in game. On suits whose whole list we replace, those indices overwrite our nodes (found in game 2026-11-29 on the Heavy Freedom exo; it also doubled the belt on 5 non-exo heavy suits). | `tools/strip_belt.py` removes the belt's records for every suit whose list the merged fix owns (our lists already carry both belt upgrades); repack the belt OverrideContent pak (mount `../../../Stalker2/Content/GameLite/`). Rerun after any belt update or after adding a suit to our lists. |
| Faust psy upgrade not shown | Vanilla sets `HiddenWihoutItem = true`: it only shows while you carry the quest's flash drive `Blueprint_FaustPsyResist_Quest_1_1`, or on the suit it is installed on. | The rework sets `HiddenWihoutItem = false` (bpatch on the shared record): the node is always visible and stays locked until you have the flash drive (`RequiredItemPrototypeSIDs`). Never move or copy this record (quests use its SID). |
| Two upgrade icons on top of each other, one can't be clicked | Two nodes on the same column + tier + row. Vanilla: Mercenary, Monolith, Varta, Heavy Freedom, Panzer (Body column); artifact belt slots on every armor (Body tiers 1–2, bottom) | Move one node to the free row of the same tier (bpatch `VerticalPosition` + `ConnectionLines`); belt slots moved to Stock tiers 2–3, top (v2). |
| Node never appears | `VerticalPosition` value misspelled (vanilla Heavy Duty fire lining had `top`), or the list entry has no record (vanilla "ghost" entries) | Write the enum exactly (`Top` / `None` / `Down`); drop ghost entries from the suit list. |
| Buying A doesn't lock B, but buying B locks A | One-way block (vanilla Heavy Freedom radiation III / psy III) | Give both nodes the other in `BlockingUpgradePrototypeSIDs`. |
| Node on screen but no technician offers it | SID missing from every technician's `Upgrades` | See [TECHNICIANS.md](TECHNICIANS.md); run `tools/coverage.py`. |

## 12. Scales, caps and slots (found during v3)

### Effect caps
`ObjEffectMaxParamsPrototypes` / `DefaultEffectMaxParamsSID` caps the **sum** of each effect type from all sources:

| Effect | Vanilla cap | After the rework |
|---|---|---|
| Strike protection | 4.5 | 10 (merged fix) |
| Burn, Shock, Chemical, PSY protection | 90 | 90 |
| Radiation protection | 85 | 85 |
| `AdditionalInventoryWeight` (max weight) | +140 | +250 |
| `PenaltyLessWeight` (no-penalty weight) | +90 | +250 |
| `RegenStamina` | 30 | 30 |
| `DegenBleeding` | 5 | 5 |

The "140 kg barrier" players hit is this cap. Bigger suit or upgrade bonuses can't pass it without raising the cap.

### How upgrade percentages apply
A `ValueMin = 15.0%` protection upgrade scales the **suit's own base value**: +15% thermal on a 32.5 base is about +5. It must be relative: +15 points of strike would exceed the cap of 10 on its own. To make an upgrade matter, size it against the base, e.g. a Panzer heat coating at +70%.

### Strike against enemy weapons
NPC weapons pierce at 1–3 (PKP and M701 sniper: 3, Gauss: 4); AP ammo adds to that. A suit's strike value of 10 (the cap) stops almost everything at the plate. The Panzer base is 5.6 (4.0 × 1.4 from the merged fix).

### Artifact slots on the suit
- `ArtifactSlots` (on the item) sets the count, up to 5.
- `ArtifactSlotBlockEffect3_Slot1..5` blocks artifact radiation (`ArtifactAddRadiation1..4`) for one slot. Vanilla only puts it on container upgrades, but it is an ordinary permanent effect, so the rework puts it in the suit's `EffectPrototypeSIDs`. *Unverified in game.*
- Removing container upgrades from a suit means owning its full `UpgradePrototypeSIDs` list. Every owned list must carry `AB_Slots1/2`, and `tools/strip_belt.py` must be rerun (34 suits are owned now).

### New Armor Mod suits
They refkey the Еколог (`Anomaly_Scientific_Armor`) and override a few list positions. To own such a list, resolve it (inherited list plus index overrides) and write it out in full, which `build_classes.py` does.

### Bleeding and health effects
- Bleeding: `DegenBleeding`, artifact values 0.5–4; tooltip `general_protectionBleed`.
- Health regeneration: `RegenHealth`. The Heart of Chornobyl artifact gives 10; the auto-injector uses 1.

## Patches never remove list entries (found in game 2026-11-29)

A `{bpatch}` list with `{bskipref}` replaces entries **by index** but does not drop vanilla entries past the end of the
new list, and an empty list clears nothing. Re-used vanilla nodes therefore keep hidden leftovers:

- Panzer Ti skeleton kept vanilla's 2nd requirement (Nomex) after we wrote one requirement.
- The tier-3 combo linings kept their vanilla either/or block although an older file "cleared" it with an empty list.

Rules: pad requirement lists to the vanilla length by repeating the last entry; point vanilla blocks at a SID that is
defined but never in the suit's list (`*_MRG_RadContainer_5`); always read the vanilla record (`vrec`) when re-using a node.

The same applies to `EffectPrototypeSIDs`: the Panzer back frame kept vanilla's hidden `reductionWeight5`. Effect lists of
re-used vanilla nodes are padded with `MRG_NoEffect` (hidden, value 0).

**Open re-test (2026-11-29):** whether `ArmorItemWeight` can add weight. Temporary `WTEST` in `build_panzer.py`: Panzer
Steel inserts = `+8` (plain), Nomex = `+10.0%`, Aramid = carry-limit penalty (reference).


## Correction (2026-11-29): `ArmorItemWeight` is additive

The earlier note that a positive `ArmorItemWeight` lowers the weight was a misreading of the engine's preview line
(`-8.00кг` under the price, which shows every value as a reduction). In the item card the suit went 30 → 38 kg and
the load +8 kg. Heavy materials are plain positive `ArmorItemWeight` again; the carry-limit penalty composite is gone.
