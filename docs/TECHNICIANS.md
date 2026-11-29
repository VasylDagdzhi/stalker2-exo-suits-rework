# Technicians: who can install an upgrade, and how to keep new upgrades installable

An upgrade node that is on a suit's upgrade screen can still be impossible to install. This happens when no technician has it in their list.

This file explains how the game decides what a technician can install. It also gives the steps that every new or changed upgrade has to go through.

Everything here was checked against the vanilla `NPCPrototypes.cfg.bin` (patch 1.x), OXA Prototype 3.0.9, the Triple Artifact Belt and the merged fix. Use `tools/coverage.py` to recheck after any change.

## 1. The data

A technician is an NPC record (`NPCType = ENPCType::Technician`) in `GameData/NPCPrototypes`. Its `Upgrades` list holds one entry per upgrade:

```
garpia_0 : struct.begin
   Upgrades : struct.begin
      [0] : struct.begin
         UpgradePrototypeSID = Exoskeleton_Neutral_Armor_EXOprotectionPhysical_Left_1_1
         Enabled = true
      struct.end
      ...
```

**Rule:** a technician offers an upgrade only if its `UpgradePrototypeSID` is in that list with `Enabled = true`. Nothing else matters for availability: the suit, the price and the flash drive only matter after that. The technician's `Skills` field is empty on every vanilla technician.

## 2. Vanilla tiers (inheritance)

Vanilla builds the lists as a chain of refkeys. Each tier gets everything the one before it has, plus more:

| Tier | Base record | Upgrades | Inherited by |
|---|---|---|---|
| 1 (start) | `Linza` | 157 | `LinzaM` |
| 2 | `Konder` | 483 | `Hors`, `Stepsel`, `SerzEremeev`, `nikolaic`, `nikolaicM` (via nikolaic), `kovyraska_0`, `multik_0` |
| 3 | `semenyc_0` | 998 | `serzant_ivajlov_0`, `serzant_hmaruk_0`, `Surup` |
| 4 (end) | `garpia_0` | 1311 | `medlak_0`, `PowerPlug_Pripyat`, `serz_ivaj_0`, `supack_technician_banzaj_fourth_0` |
| — | `supack_technician_banzaj_0` | 31 | — |

Early technicians (tier 1–2) have **no** exoskeleton plates or linings in vanilla. That's how the game holds exo upgrades back until later in the story.

## 3. What the installed mods do to the lists

| Source | What it does |
|---|---|
| **OXA Prototype** (`NPCPrototypes_OXA.cfg`) | Replaces the whole list (`{bskipref}`) of 15 technicians with the same 1276 entries: Linza, Konder, Hors, Stepsel, nikolaj, kovyraska_0, multik_0, semenyc_0, serzant_ivajlov_0, serzant_hmaruk_0, serz_ivaj_0, garpia_0, PowerPlug_Pripyat, medlak_0, Surup. Those 15 can install every vanilla exo upgrade. The other technicians keep their vanilla lists. |
| **Quests** | `EQuestNodeType::AddTechnicianSkillOrUpgrade` nodes add `UpgradeSIDs` to a technician during the story. Example: E08_MQ03 adds `FaustPsyResist_Quest_1_1` to Harpia, Shurup, Konder, Kovyraska, Semyonych, Hmaruk, Multik, Linza, Stepsel and the Chemical Plant technician. Quests also fire `OnUpgradeInstallEvent_<upgrade SID>`. **Never rename or copy an upgrade a quest refers to**; the quest stops working. |
| **Triple Artifact Belt** | Adds `AB_Slots1/2` at fixed list indices, both to technician lists and to every armor's upgrade list. The merged fix rewrites the technician part as `[*]` appends, because OXA's longer lists would be overwritten. The armor part is stripped by `tools/strip_belt.py` for the 18 suits whose lists the merged fix owns; those lists carry both belt upgrades themselves. |
| **Merged fix** (`GameData/NPCPrototypes/zzzz_MRG_Technicians.cfg`) | Appends every upgrade it adds (containers, sprint, servos, leg actuators, the Ultimate Varta tree, the belt slots) with `[*]`. |

### Appending correctly

```
garpia_0 : struct.begin {bpatch}
   Upgrades : struct.begin {bpatch}
      [*] : struct.begin
         UpgradePrototypeSID = HeavyExoskeleton_Dolg_Armor_MRG_Servo2
         Enabled = true
      struct.end
   struct.end
struct.end
```

- **One file owns all appends.** Two files that both append `[*]` to the same technician overwrite each other; only one file's entries survive. Keep every append for base-game technicians in `zzzz_MRG_Technicians.cfg`. DLC1 technicians (`DLC01_*`) go in `DLCGameData/DLC1/NPCPrototypes/zzzz_MRG_BeltTech_DLC1.cfg`.
- **Never use fixed indices** (`[158] = …`) on a list that OXA replaces. The index points into OXA's list and overwrites one of its entries.
- **Inherited technicians:** a technician that inherits a list (e.g. `Hors` from `Konder`) still gets its own `[*]` block. Don't rely on the parent's appends reaching the child.

## 4. Rule used for exo upgrades

`build_exo.py` computes each technician's effective list:

> OXA list (if OXA replaces it), otherwise the vanilla list, plus the merged fix's appends.

A technician gets a suit's new upgrades if it can already install **any** upgrade of that suit. The belt slots are added for every such technician, because the belt sits on every suit. Banzai (early) gets everything.

Result of this build (see the technician table on the [review page](https://claude.ai/artifact/QQ8ujxh37j9wSfKdzgFD3U)):
- The 15 OXA technicians and Banzai (later) can install **every** upgrade on all 10 exos.
- Nikolaj was missing the belt slots on every suit; they are now added.
- LinzaM, Sergeant Eremeev and Banzai (early) keep the vanilla early-game limit. They install containers, servos, leg actuators and sprint, but no plates or linings. On the Ultimate Heavy Varta they can do the whole cloned tree, because the clone gives them its full set.
- nikolaic / nikolaicM only have the belt slots and Faust (vanilla tier 2 without OXA).
- DLC1 technicians: their configs are not in this game install, so they were not checked.

## 5. Checklist for a new or changed upgrade

1. **Unique SID.** Don't reuse a vanilla or quest SID for a different upgrade.
2. **Put it on the suit:** add it to the suit's `UpgradePrototypeSIDs` in the one file that owns that list (section 6 of `ARMOR_GUIDE.md`). A DLC suit is patched under its DLC path.
3. **Free spot:** column, tier and row must be unused on that suit. Run `tools/verify.py` (reports `COLLISION`). There are 3 rows per tier: `Top`, `None` (middle) and `Down`.
4. **Requirements:** each required upgrade must be on the same suit, in the same column, one tier to the left. Use one `ConnectionLines` entry per requirement: `Down` for a top-row node, `Top` for a bottom-row node, `Middle` for a middle-row node.
5. **Technicians:** append the SID to every technician that services the suit, in `zzzz_MRG_Technicians.cfg`. `build_exo.py` does this through `NEW_SIDS`.
6. **Check:** run `tools/coverage.py`. It prints `NO-TECH` for any node no technician can install, and `UNREACHABLE` for nodes whose requirements block each other.
7. **Texts:** add `sid_upgrades_<x>_name` / `_description` (UA + EN) to `tools/exo_upgrade_keys.json` and rebuild the text chunk.
8. **In game:** open the suit at Harpia or Shurup and check that the node shows, can be bought, and that its line points at the right node.

## 6. "Needs" with two required upgrades

Several vanilla nodes list two required upgrades that block each other. Examples:
- Heavy Duty electrical II needs chemical I and fire I, and chemical I and fire I are an either/or pair.
- Heavy Freedom fire + chemical II needs electrical I and fire I.
- Heavy Duty psy III needs radiation II and titanium II.

Vanilla uses this shape for "either path leads here". So the game most likely reads a list of requirements as **any one of these**. If it read them as "all of these", those six nodes could never be installed.

*Unverified in game.* Test: on a Heavy Duty exo, buy chemical I only, then check whether electrical II unlocks. If it doesn't, the game reads requirements as "all of these". In that case, rewire each of those nodes to a single requirement.
