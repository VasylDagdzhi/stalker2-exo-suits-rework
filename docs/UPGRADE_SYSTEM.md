# How the STALKER 2 upgrade system works — capability reference

Reference for adding or changing armor upgrades. Every statement has a status:

- **GAME** — confirmed in game (date, what was seen)
- **DATA** — read from vanilla / mod config data, not yet seen in game
- **OPEN** — unknown or contradicting results; needs a test before relying on it

Related: [ARMOR_GUIDE.md](ARMOR_GUIDE.md) (recipes, symptom table), [TECHNICIANS.md](TECHNICIANS.md) (who can install what).

---

## 1. The pieces

| Piece | Where | What it holds |
|---|---|---|
| Item (suit) | `ItemPrototypes/ArmorPrototypes` | `UpgradePrototypeSIDs` (the suit's tree), `EffectPrototypeSIDs` (built-in effects), `Weight`, `ArtifactSlots`, `Protection`, `SectionSettings` |
| Upgrade node | `UpgradePrototypes` | position, cost, effects, requirements, blocks, blueprint items, picture, texts |
| Effect | `EffectPrototypes` | `Type` (what it changes), `ValueMin/Max`, label, colour, visibility |
| Technician | `NPCPrototypes` (`garpia_0`, `Linza`, …) | `Upgrades` list of `{UpgradePrototypeSID, Enabled}`, `ThreshHoldItemCondition` |
| World NPC | `ObjPrototypes` (`CorpusGarpia`) | `NPCPrototypeSID` → the technician record (`CorpusGarpia` → `garpia_0`) — DATA |
| Caps | `ObjEffectMaxParamsPrototypes` | maximum total value per effect type |

## 2. Upgrade node fields

| Field | Meaning | Status |
|---|---|---|
| `UpgradeTargetPart` | column: `Barrel`, `Handguard`, `Body`, `PistolGrip`, `Stock` (armor reuses weapon names) | GAME |
| `HorizontalPosition` | tier 0–2 (shown as I–III) | GAME |
| `VerticalPosition` | row `Top` / `None` / `Down`; all three rows of a tier can be used at once | GAME |
| `ConnectionLines` | one line per requirement: `Top`→`Down`, `Down`→`Top`, `None`→`Middle` | GAME |
| `RequiredUpgradePrototypeSIDs` | must be installed first (red "Необхідні покращення") | GAME |
| `RequiredItemPrototypeSIDs` | blueprint item in inventory (red "Необхідні предмети") | GAME |
| `BlockingUpgradePrototypeSIDs` | cannot be installed while the listed node is installed (either/or) | GAME (combo linings) |
| `BaseCost` | price before technician/trade modifiers | GAME |
| `HiddenWihoutItem` | node invisible until its item is owned (vanilla Faust) | GAME |
| `IsModification` | true on all exo nodes, vanilla and ours; effect unknown | OPEN |
| `Text` / `Hint` | text keys `sid_upgrades_<x>_name` / `_description` | GAME |
| `Image` / `Icon` | card picture / small icon | GAME |

## 3. Item fields that matter for upgrades

| Field | Meaning | Status |
|---|---|---|
| `UpgradePrototypeSIDs` | the tree; a node not in this list is never shown | GAME |
| `ArtifactSlots` | slot count on the suit | GAME |
| `SectionSettings[n]` `LeftPosition`/`TopPosition` | NOT the marker position. Moving them produced an unusable yellow marker near the neck (2026-11-29). Marker spots come from the model. | GAME |
| `EffectPrototypeSIDs` | built-in effects; `ArtifactSlotBlockEffect3_SlotN` here does **not** protect slots | GAME |

## 4. Effects — what each type does

| Type | Value format | Behaviour | Status |
|---|---|---|---|
| `AdditionalInventoryWeight` | plain kg (`60`) | raises max carry. Panzer: base 80 + suit 60 = 140 | GAME (2026-11-29: 30 kg suit, 140 max, +60 bonus) |
| `PenaltyLessWeight` | plain kg | raises the weight you carry without the slowdown | DATA |
| `Composite` | display value only | applies `ApplyExtraEffectPrototypeSIDs`; the tooltip prints the bare number in grey, no unit | GAME |
| `ArmorItemWeight` | plain kg, **additive** | `+8` made the Panzer 30 → 38 kg and the load 70.8 → 78.8 (max carry unchanged); vanilla `-1` lightens. The engine's preview under the price shows `-8.00кг` and the item card a grey `(22,0 кг)` for `+8` — both treat every value as a reduction and can't be changed by config. Its tooltip line is formatted by the engine as a reduction even with a custom label: "Вага костюма +8 кг" with the value hidden rendered as "Вага костюма +8 -кг". A `Composite` wrapper does NOT work: the suit stayed 30 kg and the label still read "+8 -кг" — `ArmorItemWeight` must be listed directly in the upgrade. Current: direct effect, own label, value hidden. **`Positive = Negative` (red) makes the engine put a `-` before the last word of the label and before the preview number** ("Вага костюма 8 -кг", "-8.00кг"); with `Positive` the same kind of label reads clean ("Вага костюма +1,5 кг", preview "1.50кг"), so all weight lines are `Positive` (green) — CONFIRMED in game 2026-11-29 | GAME |
| `MovementSpeedEffect` | `5%` | speed | DATA |
| `RegenStamina` | `10%` | stamina regeneration | GAME (tooltip) |
| protection types (Strike/Burn/Shock/Chem/Rad/PSY) | `%` of the suit's **base** value | added protection | DATA |
| `MaxDurability` | `%` | durability | DATA |
| `DegenBleeding` | plain | bleeding reduction | DATA |
| `RegenHealth` | plain | health regeneration (`Artifact_HeartOfChornobyl_RegenHP` = 10) | GAME (tooltip) |
| `ArtifactSlotBlock` | — | radiation-protected slot; works only as an upgrade, not as a built-in item effect | GAME |

Display fields:

- `LocalizationSID` = label text (`increase_max_inventory_weight`, `armor_reductionWeight`, `Empty` = no label).
- `Positive` = colour: `Positive` green, `Negative` red, `None` grey.
- `ShowUpgradeEffect` / `ShowUpgradeEffectValue` = show the line / show its number.

Tooltip lesson (GAME 2026-11-29): list the real effects in the upgrade (e.g. `_Max` visible + `_Comfort` with empty
label) instead of a `Composite`, or the line is grey and has no unit. An effect whose `LocalizationSID` is `Empty`
(vanilla `PenaltyLessWeight`) prints the raw key `sid_effects__name` when listed in an upgrade: give it
`ShowUpgradeEffect = false` and `ShowUpgradeEffectValue = false` (GAME 2026-11-29). The `AdditionalInventoryWeight`
line shows as green "Збільшення максимальної ваги 10" (GAME 2026-11-29), with no unit.
- Effect labels are text keys `sid_effects_<LocalizationSID>_name` (an `Empty` label printed `sid_effects__name`).
  A custom label is a new `LocalizationSID` plus that key in our text chunk: carry uses `MRG_carry_kg` →
  "Збільшення максимальної ваги, кг 10" (GAME 2026-11-29: works, but the number comes after the label).
- Units: the tooltip prints `<label> <number>` and adds no unit for plain-kg effects. To show "+10 кг", put the number
  in the label (one `LocalizationSID` per value, `MRG_carry_<kg>kg`) and set `ShowUpgradeEffectValue = false`
  (built 2026-11-29, untested).

## 5. Caps (`ObjEffectMaxParams`)

**The caps limit the TOTAL value, not the bonus** (GAME 2026-11-29): with the carry caps at 250 the fully upgraded «Штурм»
(base 80 + 225 bonus) showed "Максимум 250", and its no-penalty weight (50 + 225) was clipped to 250 too, so the
carry bar had no yellow zone. The vanilla 140 cap was exactly the Panzer's 80 + 60, the "140 kg barrier".

| Effect | Vanilla | Ours | Status |
|---|---|---|---|
| `AdditionalInventoryWeight` (max carry, total) | 140 | 400 | GAME (250 was too low) |
| `PenaltyLessWeight` (no-penalty carry, total) | 90 | 400 | GAME (250 was too low) |
| Strike | 4.5 | 10 (merged fix) | DATA |
| Burn / Shock / Chem / PSY | 90 | 90 | DATA |
| Radiation | 85 | 85 | DATA |

## 6. Technicians

- A technician installs a node only if it is in their `Upgrades` list with `Enabled = true` — DATA.
- Vanilla lists grow by tier: Linza 157 → Konder 483 → Semenyc 998 → Harpia 1311 — DATA.
- OXA replaces 15 lists (`{bskipref}`, Harpia 1276 entries); our additions append with `[*]` in `zzzz_MRG_Technicians.cfg`, which loads after OXA's `NPCPrototypes_OXA.cfg` — GAME (servos, belt slots installed at Harpia, 2026-11-20).
- **`[*]` does NOT append to a technician's list — it writes from index 0 upward** (fix CONFIRMED in game 2026-11-29: Harpia installs the vanilla Panzer upgrades again) and overwrites OXA's first entries
  (found 2026-11-29). Harpia: our 204 `[*]` entries replaced OXA [0..203], which hold the vanilla Panzer upgrades
  (151–168) → she refused exactly those; the older 120-entry block stopped short of them, so they worked before. The
  2026-11-20 "two files overwrite each other" symptom was the same thing (both files started at 0) — GAME + DATA.
  - Rule: number appended entries explicitly from the technician's effective list length: OXA's 1276 where OXA replaces
    the list, otherwise the vanilla length (Linza 157, Konder-line 483, Semenyc-line 998, Harpia-line 1311, Banzai 31).
    `build_exo.py` does this for every technician (`_TECH_LEN` from `techs.json`).
  - Every technician we patched lost its first N OXA upgrades (all items, not only exos) until this fix.
  - Keep all technician additions in one generated file anyway, so the numbering is computed in one place.
  - The DLC1 belt file (`zzzz_MRG_BeltTech_DLC1.cfg`) still uses `[*]`; DLC1 data is not in this install, so it has no effect now — renumber it when DLC1 is installed.
- Quests add nodes at runtime with `AddTechnicianSkillOrUpgrade` (vanilla uses it only for Faust) — DATA.
- `ThreshHoldItemCondition = 0.8` on every vanilla technician; refusal reason for low durability is a separate message (`TechnicianCantUpgradeItemDurabilityTooLow`) — DATA.
- Refusal messages in the engine (`EUpgradeTooltipTechnicianProblem`): `TechnicianCantUpgradeItem` ("Технік не може покращити цей предмет"), `…DurabilityTooLow`, `…NotEnoughMoney` — DATA.
- **OPEN (2026-11-29):** Harpia shows `TechnicianCantUpgradeItem` on Panzer nodes that are in all three of her lists (vanilla, OXA, ours), e.g. Steel inserts and the power cell. Cause unknown.

## 7. Patch rules (config loading)

- **One file per upgrade record** (user rule, 2026-11-29): every Panzer upgrade record now lives in
  `zzzz_MRG_ExoRework.cfg`; the merged fix's old `zzzz_MRG_PanzerExo.cfg` (which loaded after it and patched the same
  nodes) is gone. Only the temporary `zzzz_MRG_ExoTestCost.cfg` (BaseCost 150 only) still overlaps.

| Rule | Status |
|---|---|
| Files load in name order; a later `{bpatch}` overrides earlier ones field by field | GAME |
| `{bskipref}` list replaces entries **by index**; vanilla entries past the end survive | GAME (Ti skeleton kept a 2nd requirement; combo linings kept their block; back frame kept `reductionWeight5`) |
| An empty `{bskipref}` list clears nothing | GAME |
| Fix: pad requirement lists with the last entry; point leftover blocks at a defined but never-listed SID; pad effects with a hidden zero effect | built 2026-11-29 |
| `refkey` records inherit every field of the referenced record, lists included | GAME |
| Other mods that add list entries by fixed index (Triple Artifact Belt) overwrite ours → `strip_belt.py` | GAME |

## 8. Not possible with configs

- Movement speed from suit durability (no provider reads armor durability).
- Protection that decays per type (one global `ArmorDurabilityParamsCoef`).
- Built-in radiation-protected artifact slots (parked until the equipment-slot work).

## 9. Building trees for several suits (v3, 2026-11-29)

- `tools/build_trees.py` builds every exo from one role list (`panzer_nodes.NEW`, + `GEN3` for the «Штурм»), with per-suit
  numbers from `tools/exo_plan.py` (same material = same absolute protection, as % of each suit's base).
- A vanilla node with prerequisites cannot fill a role without any: a patch cannot clear vanilla requirements. The planner
  skips such matches (the node fills the tier-2 role of its layer, or leaves the tree).
- A new node gets an `MRG_` name when its role name is vanilla-style: a vanilla record of that name can exist outside the
  suit's tree and the two merge (found on the Loners' exo: a stray vanilla block and blueprint appeared).
- Base protection of a suit is changed by a `{bpatch}` `Protection` block on the item (Varta battle exo, «Штурм»);
  `BaseDurability` likewise. `AddSprintEffect` on the item's own effect list = sprint built in (untested).
- `tools/build_verify.sh`: build + effective model + grid/requirement checks + technician coverage in one run.
