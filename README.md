# S.T.A.L.K.E.R. 2 — Exoskeleton rework (servo-powered suits)

A config rework of all 10 player exoskeletons in S.T.A.L.K.E.R. 2: Heart of Chornobyl. The suits get realistic weights, servo carry bonuses that pay for the suit's own weight, material-based upgrades, one hand-servo package and a three-tier leg-actuator speed line.

It ships inside the author's merged compatibility patch `~mods\ZZZ-MergedFix`, which loads after OXA Prototype, the Triple Artifact Belt, BPR and the New Armor Mod. These mods only change protection and upgrade lists; none of them touches exo weight or carry values.

> **Status (2026-11-29):** v2 installed (servo tiers, vanilla layout fixes, technician fixes), not yet tested in game. See the test checklist in [docs/ARMOR_GUIDE.md](docs/ARMOR_GUIDE.md#9-in-game-test-checklist).
>
> **Upgrade schema of all 10 exos:** [review page (artifact)](https://claude.ai/artifact/QQ8ujxh37j9wSfKdzgFD3U), private to the author's account. A copy is at [docs/exo_schema_review.html](docs/exo_schema_review.html). It shows ASCII layouts per suit (installed and before), every node with its slot, effects, requirements, exclusions and cost, the either/or table, the overlaps that were fixed, and technician coverage.

- Review page, all ten exos by generation (Panzer-style trees): https://claude.ai/artifact/Bd9bNQ7dWKS7rbRci6hxMk (copy: docs/exo_others_plan.html)
- [docs/UPGRADE_SYSTEM.md](docs/UPGRADE_SYSTEM.md): how the upgrade system works, every capability with its test status

## v3 (2026-11-29): Panzer rework, artifact-slot classes, weight caps

Installed, not yet tested in game. While testing, every exo upgrade temporarily costs 150 coupons and Gabela (Yaniv) stocks all exos.

**Panzer (Duty exo) v2.** A new tree in four columns:
- chest plates (steel → side plates → ceramic face; aramid → titanium frame → carbon housings);
- outer shell / NBC (fire, chemical and electrical lines, ending in composites and a rebreather);
- power and frame (power cell, back frame, sprint drive, titanium skeleton, heavy drives, radiation shields, psy damper);
- belt and life support (hip power pack, hip actuators, hemostatic liner, auto-injector).

The modules column (Faust, belt slots, arm servos, leg actuators) stays. There are no either/or locks. Every value is tied to a real material; see [docs/panzer_rework.html](docs/panzer_rework.html) and the [Panzer page](https://claude.ai/artifact/RpSyfNM6SqDAutrRuMpCw4). The Handguard marker moved off the Barrel marker; its exact position still needs a screenshot to tune.

Fully upgraded, the Panzer reaches:
- **Protection:** strike 10 (the cap), thermal 84, electrical 84, chemical 90 (the cap), radiation 84, psy 36.
- **Carrying:** +116.5 kg carry bonus, 196.5 kg maximum weight, 166.5 kg no-penalty weight.

**Artifact slots belong to the suit.** Slots are built in by class, and so is the radiation protection (the vanilla `ArtifactSlotBlockEffect3_SlotN` effects sit on the suit). The container upgrades left those suits' trees.

| Class | Slots | Radiation-protected |
|---|---|---|
| Exoskeletons, including ПСЗ-21W «Штурм» | 5 | yes |
| Heavy (ПСЗ-9, ПСЗ-12, ПСЗ-20W, Берил-5М, Циркон, Корунд, ССП-100) | 4 | yes |
| Basic sealed (СЕВА family, ССП-99, New Armor Mod suits) | 3 | yes |
| Basic military (ПСЗ-5, ПСЗ-7, Х7) | 3 | no |
| Light suits and jackets | vanilla | vanilla |

**Weight caps raised.** The game capped weight bonuses from all sources at +140 kg on maximum weight and +90 kg on no-penalty weight; that is where the 140 kg barrier came from. Both caps are now +250 kg (`ObjEffectMaxParams`).

## What it changes (v1/v2)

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

**Weight of heavy materials** (steel and ceramic plates, linings): the game can only *reduce* a suit's weight through upgrades, so these upgrades take the same kilograms off both carry limits instead. The tooltip shows "Weight +N" in red. The suit's weight number stays the same, but the load you can carry drops by exactly that much.

**Hand servos (all 10 suits, three tiers on the Stock middle row):**
- Tier I: sway −10%, recoil −10%.
- Tier II: sway −10%, recoil −8%, spread −5%.
- Tier III: sway −10%, recoil −7%, spread −5%.

The totals are sway −30%, recoil −25%, spread −10%. Each tier needs the one before. On the Varta battle, Heavy Monolith and Panzer exos, the old single servo node in the Body column was removed.

**Vanilla fixes (v2):**
- **Overlapping nodes:** moved to the free row of the same tier on the Mercenary, Monolith, Varta, Heavy Freedom and Panzer exos.
- **Artifact belt slots:** moved off the vanilla nodes they covered, to Stock tiers 2–3 top, on every armor.
- **Heavy Freedom:** the one-way block (radiation III / psy III) is now mutual.
- **Heavy Duty:** the row typo is fixed.
- **Ghost entries:** dropped from the suit lists.
- **Panzer:** the ceramic-plate line count is fixed.
- **Technicians:** Nikolaj can now install the belt slots.

See [docs/TECHNICIANS.md](docs/TECHNICIANS.md).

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
| [docs/TECHNICIANS.md](docs/TECHNICIANS.md) | How technicians decide what they can install: vanilla tiers, OXA's replaced lists, quest-added upgrades, how to append, the checklist for every new upgrade, and the "needs" semantics. |
| [docs/exo_schema_review.html](docs/exo_schema_review.html) | Offline copy of the [review page](https://claude.ai/artifact/QQ8ujxh37j9wSfKdzgFD3U). |
| `tools/schema.py`, `verify.py`, `coverage.py`, `gen_html.py`, `proposal.py` | Layout model of all 10 suits, overlap/link checks, technician coverage, the ASCII review page, and the v2 layout proposal. |
| `tools/build_panzer.py`, `panzer_nodes.py`, `panzer_texts.py` | Panzer v2 tree: every node with column, tier, row, effects, weight, requirements, flash drive and the real-world reason (`panzer_nodes.py`); Ukrainian texts (`panzer_texts.py`); the build step that re-places vanilla nodes and creates new ones (`build_panzer.py`, run inside `build_exo.py`). |
| `tools/build_classes.py` | Artifact-slot classes, built-in radiation protection, container removal, weight caps, Panzer marker. Needs the Deluxe DLC item data extracted next to it as `dlc102.bin` (`repak get pakchunk102-Windows.pak .../Deluxe/ItemPrototypes.cfg.bin`). |
| `tools/panzer_page.py` | Draws the Panzer page. |
| `tools/build_exo.py` | Generator. Reads the pristine MergedFix config files, writes the reworked ones. All values are constants at the top. |
| `tools/add_keys_exo.py`, `tools/exo_upgrade_keys.json` | Adds the UA/EN texts of the new upgrade nodes to the text (LocalizationDatabase) chunk. |
| `tools/pack_exo.ps1` | Copies the generated configs into the MergedFix staging folder, packs the P pak and the B text container, backs up and installs. The paths at the top point at the author's folders. |
| `tools/cfgbin.py`, `locres.py`, `autodb.py` | Readers for vanilla `.cfg.bin` configs, `.locres` text and the LocalizationDatabase chunk. |
| `tools/rec.py`, `dump2.py`, `tree.py`, `grid.py`, `modgrep.py`, `exestr.py` | Investigation helpers: print any record; exo weight/carry dump; upgrade trees with effect values; upgrade grid positions; grep mod configs; search the game binary for names. |
| `generated/` | The generated config files as packed into `zzzzzzzzzzzz_MergedFix_P.pak`: `GameLite/` (under `Stalker2/Content/GameLite`) and `Mods/` (the merged New Armor Mod copy, under `Stalker2/Mods`). |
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
