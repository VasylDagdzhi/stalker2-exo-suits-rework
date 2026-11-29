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
| `ArmorItemWeight` | plain kg, vanilla `-1` | negative lowers suit weight. Positive: first test also *lowered* weight; clean re-test running (Steel inserts `+8`, Nomex `+10%`) | OPEN |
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
line shows as green "Збільшення максимальної ваги 10" (GAME 2026-11-29).

## 5. Caps (`ObjEffectMaxParams`)

| Effect | Vanilla | Ours | Status |
|---|---|---|---|
| `AdditionalInventoryWeight` | 140 | 250 | DATA (the "140 kg barrier") |
| `PenaltyLessWeight` | 90 | 250 | DATA |
| Strike | — | 10 (merged fix) | DATA |
| Burn / Shock / Chem / PSY | 90 | 90 | DATA |
| Radiation | 85 | 85 | DATA |

## 6. Technicians

- A technician installs a node only if it is in their `Upgrades` list with `Enabled = true` — DATA.
- Vanilla lists grow by tier: Linza 157 → Konder 483 → Semenyc 998 → Harpia 1311 — DATA.
- OXA replaces 15 lists (`{bskipref}`, Harpia 1276 entries); our additions append with `[*]` in `zzzz_MRG_Technicians.cfg`, which loads after OXA's `NPCPrototypes_OXA.cfg` — GAME (servos, belt slots installed at Harpia, 2026-11-20).
- **Only ONE file may append to a given technician.** Two files that each append with `[*]` overwrite each other: both land on the slot right after OXA's last entry, and the later file wins. Seen 2026-11-20: the belt's tech file and our servo file both appended to Harpia → belt refused; merged into one block per technician → user confirmed it works — GAME.
  - So every technician addition (exo, belt, M134, M200, …) goes into the single generated `zzzz_MRG_Technicians.cfg` (DLC technicians: `zzzz_MRG_BeltTech_DLC1.cfg`), and mods that ship their own technician patch get it removed from their pak (belt `zz_AB_Tech*.cfg`, minigun's NPCPrototypes file).
  - Verified 2026-11-29: no other mod pak patches a technician (OXA, MergedFix, MutWave's NPC file has only story NPCs); Harpia's block = 204 appended SIDs, all defined, no duplicates with OXA, nothing lost from the pre-exo block.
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
