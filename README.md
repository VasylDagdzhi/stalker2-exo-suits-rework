# S.T.A.L.K.E.R. 2 — Exoskeleton rework (servo-powered suits)

A config rework of all 10 player exoskeletons in S.T.A.L.K.E.R. 2: Heart of Chornobyl:
- Every suit has a realistic weight, and servos give a carry bonus that pays for that weight.
- Every suit has the same material-based upgrade tree (the Panzer layout).
- Suits are sorted into generations, so heavy exos are old, crude frames and «Штурм» is a modern prototype.
- Each suit also gets three hand-servo tiers, three leg-actuator tiers and three psy tiers.

It ships inside the author's merged compatibility patch `~mods\ZZZ-MergedFix`, which loads after OXA Prototype, the Triple Artifact Belt, BPR and the New Armor Mod. Those mods change only protection and upgrade lists; none of them touches exo weight or carry values.

> **Status (2026-11-29): v3 installed and partly tested in game.**
> - Confirmed in game:
>   - suit-weight upgrades add real kilograms to the suit;
>   - weight and carry labels read correctly;
>   - Harpia (Yaniv) can install every upgrade;
>   - the fully upgraded «Штурм» reaches 305 kg maximum weight and shows the yellow overload zone.
> - Still to check:
>   - «Штурм»: built-in sprint, 40 kg weight, durability 1200, no blueprints, its two modules;
>   - the three psy tiers on every suit;
>   - heavy exos ending below their faction's regular exo.
>
> **Temporary test setup:** every exo upgrade costs 150 coupons and Gabela (Yaniv) sells every exo. Both are reverted when testing ends (see [Test setup](#temporary-test-setup)).

Review pages, private to the author's account:
- [All ten exos by generation](https://claude.ai/artifact/Bd9bNQ7dWKS7rbRci6hxMk) (copy: [docs/exo_others_plan.html](docs/exo_others_plan.html))
- [Panzer tree](https://claude.ai/artifact/RpSyfNM6SqDAutrRuMpCw4) (copy: [docs/panzer_rework.html](docs/panzer_rework.html))
- [v2 grid review](https://claude.ai/artifact/QQ8ujxh37j9wSfKdzgFD3U) (copy: [docs/exo_schema_review.html](docs/exo_schema_review.html)), historical

How each capability works in the engine, with its test status: [docs/UPGRADE_SYSTEM.md](docs/UPGRADE_SYSTEM.md).

## The ten suits

### Generations

| Generation | Suits | Idea |
|---|---|---|
| Standard (2nd gen) | Exoskeleton (Loners), Mercenary, Freedom, Monolith, Panzer (Duty) | The reference frame. |
| Battle | Varta battle exo | A slightly pricier Loners' exo: heavier frame, stronger servos, ends below the Panzer and Monolith. |
| Heavy (1st gen) | Heavy Freedom, Heavy Duty, Heavy Monolith | Old frames on Bulat-class suits. Big crude servos (+125 kg) and heavier plates, but **no protection bonus**: each ends below its faction's regular exo, as in vanilla. |
| 3rd-gen prototype | «Штурм» ПСЗ-21W (Ultimate edition) | Light frame, strongest servos, own base protection, reaches every cap. |

### Weight, carry and protection

**Columns:**
- **Suit:** the bare suit's weight.
- **Upgraded:** the weight with every upgrade installed. Plates add weight, titanium and carbon remove some.
- **Servo carry:** added to both the maximum weight (vanilla 80 kg) and the no-penalty weight (vanilla 50 kg).
- **Max weight full:** the maximum weight with every upgrade installed, before artifacts and backpacks.

| Suit | Suit | Upgraded | Servo carry | Max weight full | Base strike / fire / electro / chem / rad / psy | Fully upgraded |
|---|---|---|---|---|---|---|
| Panzer (Duty) | 30 kg | 56.5 kg | +60 | 230 kg | 5.6 / 32.5 / 32.5 / 36 / 60 / 20 | 10 / 84.5 / 84.5 / 90 / 84 / 65 |
| Exoskeleton (Loners) | 30 kg | 56.5 kg | +60 | 230 kg | 4.55 / 23 / 32.5 / 32.5 / 60 / 50 | 9.0 / 75 / 84.5 / 86 / 84 / 90 |
| Mercenary | 30 kg | 56.5 kg | +60 | 230 kg | 5.6 / 30.5 / 30.5 / 34.5 / 60 / 20 | 10 / 82 / 83 / 88 / 84 / 65 |
| Freedom | 30 kg | 56.5 kg | +60 | 230 kg | 5.6 / 36 / 36 / 32.5 / 80 / 40 | 10 / 88 / 88 / 86 / 85 / 85 |
| Monolith | 30 kg | 56.5 kg | +60 | 230 kg | 5.6 / 39 / 39 / 39 / 80 / 40 | 10 / 90 / 90 / 90 / 85 / 85 |
| Varta battle | 65 kg | 94.5 kg | +105 | 275 kg | **4.9 / 26 / 31 / 33 / 65 / 45** (new) | 9.4 / 78 / 83 / 87 / 85 / 90 |
| Heavy Freedom | 55 kg | 84.5 kg | +125 | 295 kg | 4.9 / 29 / 36 / 29 / 70 / 40 | 9.4 / 81 / 88 / 83 / 85 / 85 |
| Heavy Duty | 55 kg | 84.5 kg | +125 | 295 kg | 5.25 / 25 / 22 / 23 / 60 / 20 | 9.7 / 77 / 74 / 77 / 84 / 65 |
| Heavy Monolith | 55 kg | 84.5 kg | +125 | 295 kg | 5.25 / 26 / 36 / 26 / 80 / 20 | 9.7 / 78 / 88 / 80 / 85 / 65 |
| «Штурм» ПСЗ-21W | 40 kg | 66.5 kg | +125 | 305 kg | **6.3 / 42 / 42 / 42 / 80 / 50** (new) | 10 / 90 / 90 / 90 / 85 / 90 |

Strike values include the merged patch's ×1.4. The protection caps are strike 10, radiation 85 and 90 for everything else. The no-penalty weight is 30 kg below the maximum weight.

Vanilla values for comparison:
- Suits weighed 10.5–20 kg and gave +8 to +22 kg; the Heavy Duty gave nothing.
- The Varta battle exo had 5.6 / 34 / 34 / 34.5 / 70 / 30.
- «Штурм» was a copy of the Loners' exo, with durability 845.

**«Штурм» extras:**
- durability 1200;
- sprint built into the suit;
- stronger prototype hand servos (sway −45%, recoil −37%, spread −10% in total);
- two unique modules (see the tree below);
- no blueprints: every node is its own copy, so no flash drives are needed.

## The upgrade tree (all ten suits)

There are four columns, plus the vanilla modules column (Stock). There are no either/or locks. Every value comes from a real material; the reasons are in [tools/panzer_nodes.py](tools/panzer_nodes.py) and the [Panzer page](docs/panzer_rework.html).

Protection gains are the Panzer's **absolute** gains, re-expressed as a percentage of each suit's own base. The same material gives the same protection on every suit. Weights in brackets apply to battle and heavy suits, which carry thicker, heavier plates.

**Chest plates (Barrel)**

| Tier | Top | Bottom |
|---|---|---|
| 1 | Steel inserts: strike +15%, durability +20%, +8 kg (+10) | Aramid backer: strike +5%, fire +5%, +1.5 kg (+2) |
| 2 | Side plates: strike +15%, durability +10%, +5 kg (+6) | Titanium frame: durability +20%, −2 kg (−3) |
| 3 | Ceramic face: strike +45%, durability +10%, +4 kg (+5) | Carbon housings: −3 kg (−4) |

**Outer shell / NBC (Handguard)**

| Tier | Top (fire) | Middle (chemical) | Bottom (electrical) |
|---|---|---|---|
| 1 | Nomex layer: fire +35%, +0.5 kg | Butyl membrane: chem +40%, +1 kg | Dielectric liner: electro +40%, +1 kg |
| 2 | Heat coating: fire +70%, +0.5 kg | Sealed joints: chem +50%, rad +5%, +0.5 kg | Faraday mesh: electro +80%, +1 kg |
| 3 | Fire + chem shell: fire +50%, chem +10%, +1.5 kg (+2) | Rebreather: chem +40%, rad +20%, +2.5 kg (+3) | Conductive chem shell: electro +40%, chem +10%, +1.5 kg (+2) |

**Power and frame (Body)**

| Tier | Top | Middle | Bottom |
|---|---|---|---|
| 1 | Power cell: stamina +10%, carry +10 kg | — | Radiation shield I: rad +10%, +3 kg |
| 2 | Back frame: carry +25 kg | Sprint drive | Radiation shield II: rad +5%, +2 kg |
| 3 | Titanium skeleton: durability +20%, carry +15 kg, −2 kg (−3) | Heavy drives: carry +20 kg | «Штурм» only: **Cooling and power unit**: stamina +20%, carry +10 kg |

On the Heavy Freedom and Heavy Duty, the sprint drive is left out, because their first leg actuator already gives sprint, and the heavy drives follow the power cell instead. On «Штурм» sprint is built into the suit.

**Belt and life support (PistolGrip)**

| Tier | Top | Middle | Bottom |
|---|---|---|---|
| 1 | Hip power pack: carry +10 kg | Psy screen I: psy +10 | Hemostatic liner: bleeding −1 |
| 2 | Hip actuators: carry +10 kg | Psy screen II: psy +15 | Auto-injector: slow health regeneration |
| 3 | — | Psy damper: psy +20 | «Штурм» only: **Medical module**: health regeneration ×2, bleeding −2 |

Psy gains are absolute points: +45 in total on every suit, capped at 90.

**Totals of the tree:**
- durability +80%;
- carry +90 kg on both limits, +100 kg on «Штурм»;
- +26.5 kg of suit weight, +29.5 kg on battle and heavy suits.

### Modules column (Stock)

- **Hand servos, three tiers:**
  - standard: sway −10/−10/−10%, recoil −10/−8/−7%, spread 0/−5/−5%;
  - «Штурм» prototype servos: sway −15/−15/−15%, recoil −15/−12/−10%, spread 0/−5/−5%.
- **Leg actuators, three tiers:** movement speed +5%, +5%, +8%, for +18% in total. On the Heavy Freedom and Heavy Duty, the sprint node also acts as tier I.
- Faust and the artifact belt slots stay where they were.

Tier costs are 7,500 / 15,000 / 30,000 coupons (150 each during testing).

### Vanilla nodes and blueprints

Where a vanilla upgrade matches a role, it is reused in place, so existing saves keep it. A patch cannot clear a vanilla blueprint requirement, so a reused node keeps its flash drive:
- Mercenary and Freedom: 6 nodes;
- Panzer and Heavy Freedom: 4 nodes;
- Heavy Duty: 3 nodes;
- Loners' and Varta battle: 2 nodes;
- Monolith and Heavy Monolith: none.

New nodes are named `<suit>_MRG_<role>`, because a vanilla-style name can collide with a stray vanilla record. Vanilla nodes without a role leave the tree.

**Planned for a later iteration:** each of the 10 suits gets its own documents and schematics instead of flash drives, placed in dedicated stashes with their own loot.

## Artifact slots belong to the suit

Slots and their radiation protection are built in by suit class (the vanilla `ArtifactSlotBlockEffect3_SlotN` effects sit on the suit). The container upgrades left those suits' trees.

| Class | Slots | Radiation-protected |
|---|---|---|
| Exoskeletons, including ПСЗ-21W «Штурм» | 5 | yes |
| Heavy (ПСЗ-9, ПСЗ-12, ПСЗ-20W, Берил-5М, Циркон, Корунд, ССП-100) | 4 | yes |
| Basic sealed (СЕВА family, ССП-99, New Armor Mod suits) | 3 | yes |
| Basic military (ПСЗ-5, ПСЗ-7, Х7) | 3 | no |
| Light suits and jackets | vanilla | vanilla |

## Engine facts this rework relies on

The full reference is in [docs/UPGRADE_SYSTEM.md](docs/UPGRADE_SYSTEM.md).

**Suit weight is additive.** `ArmorItemWeight` adds plain kilograms to the suit: +8 takes the suit from 30 to 38 kg. The engine shows every weight value as a reduction ("−8 кг"), so weight lines are flagged `Positive` (green) and carry their own label "Вага костюма +8 кг". With the red `Negative` flag the engine puts a stray "−" before "кг".

**A Composite wrapper drops the weight.** Wrapping `ArmorItemWeight` in a Composite effect loses the weight entirely.

**Carry labels embed the number.** The tooltip prints the value without a unit, so the label itself carries it ("Збільшення максимальної ваги +10 кг").

**Weight caps limit the total.** `ObjEffectMaxParams` caps the total of every weight bonus: suit, upgrades, artifacts and backpacks. Vanilla capped the maximum weight at +140 kg (80 + 60) and the no-penalty weight at +90 kg. Both caps are now **+400 kg**; at 250 the fully upgraded «Штурм» was clipped and never showed the yellow zone.

**Patches never remove list entries.** `{bpatch}` lists replace entries by index and keep vanilla's tail. Leftover requirements are padded with the last entry, and leftover blocks point at a dummy node that is never listed. Leftover effects are padded with the hidden `MRG_NoEffect`.

**Technician lists are numbered explicitly.** `[*]` writes from index 0 and overwrote OXA's entries; that is why Harpia refused upgrades. New entries are numbered from each technician's effective list length (`techs.json`). See [docs/TECHNICIANS.md](docs/TECHNICIANS.md).

**Not possible with config files:**
- slowdown that depends on the suit's durability;
- a different decay rate for each protection type.

## Temporary test setup

While testing:
- every exo upgrade costs 150 coupons, from `UpgradePrototypes/zzzz_MRG_ExoTestCost.cfg` in the staging folder;
- Gabela sells all ten exos.

To revert after testing:
1. Delete `zzzz_MRG_ExoTestCost.cfg` from the staging folder.
2. Restore the trader stock from `_exo_test_backup`.
3. Repack.

## Repository layout

| Path | What |
|---|---|
| [docs/UPGRADE_SYSTEM.md](docs/UPGRADE_SYSTEM.md) | How the upgrade system works: every capability with its status (GAME / DATA / OPEN), caps, technician rule, weight and label rules, building trees for several suits. |
| [docs/ARMOR_GUIDE.md](docs/ARMOR_GUIDE.md) | Reusable guide for armor capabilities: data model, effect types, units, the grid, override rules, packing, engine limits, recipes, test checklist, symptom table. |
| [docs/TECHNICIANS.md](docs/TECHNICIANS.md) | How technicians decide what they can install, OXA's replaced lists, how to append, the checklist for every new upgrade. |
| [docs/exo_others_plan.html](docs/exo_others_plan.html), [docs/panzer_rework.html](docs/panzer_rework.html), [docs/exo_schema_review.html](docs/exo_schema_review.html) | Offline copies of the review pages. |
| `tools/build_exo.py` | Main generator: suit weights, servo carry, caps, hand servos, leg actuators, «Штурм» base, durability and sprint, technician lists. Reads the pristine MergedFix configs and writes the reworked ones; all values are constants at the top. Runs `build_trees.py`. |
| `tools/build_trees.py` | Builds the four-column tree on all ten suits: reuses matching vanilla nodes (padding requirements, blocks and effects), creates `MRG_` nodes and effects, writes the texts. |
| `tools/exo_plan.py` | Plans each suit's tree: generations, base protection, role matching to vanilla nodes, percentages per suit. Writes `generated/exo_plan.json`. |
| `tools/panzer_nodes.py`, `tools/panzer_texts.py` | The tree template: every node with column, tier, row, effects, weight, requirements and real-world reason; the Ukrainian texts. |
| `tools/build_classes.py` | Artifact-slot classes, built-in radiation protection, container removal. Needs the Deluxe DLC item data as `dlc102.bin`. |
| `tools/strip_belt.py` | Keeps the Triple Artifact Belt's fixed-index entries from overwriting rebuilt suit lists. |
| `tools/build_verify.sh` | Full build plus checks: build → `schema.py` → `verify.py` (grid, requirements, blocks) → `coverage.py` (technicians). The paths at the top point at the author's folders. |
| `tools/schema.py`, `verify.py`, `coverage.py`, `gen_html.py`, `proposal.py` | Layout model, overlap and link checks, technician coverage, the v2 review page and proposal. |
| `tools/exo_others_page.py`, `tools/panzer_page.py` | Draw the review pages. |
| `tools/add_keys_exo.py`, `exo_upgrade_keys.json`, `exo_generated_keys.json` | Add the UA/EN texts of the new nodes and effects to the text (LocalizationDatabase) chunk. |
| `tools/pack_exo.ps1` | Copies the generated configs into the MergedFix staging folder, packs the P pak (repak) and the B text container (retoc), backs up and installs. Removes the retired `zzzz_MRG_PanzerExo.cfg`. |
| `tools/cfgbin.py`, `locres.py`, `autodb.py` | Readers for vanilla `.cfg.bin` configs, `.locres` text and the LocalizationDatabase chunk. |
| `tools/rec.py`, `dump2.py`, `tree.py`, `grid.py`, `modgrep.py`, `exestr.py` | Investigation helpers. |
| `generated/` | The generated configs as packed into `zzzzzzzzzzzz_MergedFix_P.pak` (`GameLite/`, `Mods/`), `built.json` (the effective model after the build) and `exo_plan.json`. |
| `reference/` | Dumps used for the design: vanilla weights and carry, vanilla trees, thresholds, grids before and after, node effects, technician coverage. |

The merged patch's other contents (OXA copies, trader stock, the other suits) are not in this repository; only the files this rework touches are.

## Rebuild

```powershell
python -I tools\build_exo.py <_mfp_before_exo>\Stalker2\Content\GameLite <out> <vanilla GameData> tools <techs.json>
```

The arguments are:
1. The MergedFix config tree before the rework. The generator edits files in place, so it must run on that pristine copy.
2. An output folder.
3. Vanilla `GameData`, holding the `.cfg.bin` files unpacked from `pakchunk0`.
4. The tools folder.
5. `techs.json`: the effective technician upgrade lists (OXA technicians 1276 entries).

Or run the build and every check together with `bash tools/build_verify.sh`. Then add the texts:

```powershell
python tools\add_keys_exo.py <text chunk before> <text chunk out>
```

Then pack and install:

```powershell
powershell -File tools\pack_exo.ps1
```

`pack_exo.ps1` refuses to run while the game or the Zone Kit editor is running.

## Undo

1. Copy the backed-up files (`Documents\STALKER2_ModBackups\MergedFix_before_exo_2026-11-29\*`) into `~mods\ZZZ-MergedFix`.
2. Restore `_mfp_before_exo` as the staging folder.

## Credits

Vanilla game data by GSC Game World, reused by reference. Built for the author's mod collection: OXA Prototype, Triple Artifact Belt, New Armor Mod, BPR Equipment Expanded and PointOfNoReturn Backpacks. For personal use.
