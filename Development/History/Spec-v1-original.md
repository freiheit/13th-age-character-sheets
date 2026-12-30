# Original spec (template v1), superseded

This is the plan approved before anything was built, kept for history. Much of it changed by v3, including the tabs, the names and the script. For how the sheet works now, read `Spec-v3.md` (in *Archive/Template v3/Development*).

Dec 16, 2026 · freiheit, with help from Claude

## Summary

One Google Sheets template that works for any 13th Age 2E character: stats are looked up from a visible `Data` tab, every value a formula might need has a named range, temporary and magic bonuses go in one Modifiers table, and checkbox-driven Apps Script handles HP changes and rests.

**Decisions already made**

- Apps Script with `onEdit` checkbox triggers (works in the phone app, no per-player authorization); the sheet still calculates without it.
- Classes: 2E core (9, with variants), the six 13 True Ways classes (Chaos Mage, Commander, Druid, Monk, Necromancer, Occultist), plus a Custom row. No third-party classes.
- Layout for laptop and tablet; visual reference is the official 2E pregen sheet (Miguel Friginal, same designer as the book’s Appendix E sheet).
- `Data` tab is visible, last, with a do-not-edit banner and warning-only protection.
- Labels follow 2E terms: kin, arc, full heal-up, quick rest.

**Order after approval:** build the template → test against the 11 Pelgrane pregen builds → review → move existing characters over.

## 2E rules the sheet implements

Every rule below was read in the 2E Heroes’ Handbook (HH) and, where possible, checked against the Pelgrane pregens.

| Rule | What the sheet does | HH page |
| --- | --- | --- |
| Ability mod = (score − 10) / 2, rounded down | Mod column, one formula | 25 |
| Kin give no ability bonus; +2 to any two scores at creation; +1 to 3/4/5 scores at levels 4/7/10 | Base score + creation bonus + level bonus columns | 24, 221 |
| AC/PD/MD = class base + middle of three mods + level | Middle via `MEDIAN`; which three abilities comes from `Data` (paladin AC uses Con/Cha/Wis) | 26, 125 |
| Initiative = Dex mod + level | Formula plus modifiers | 27 |
| HP = (class base + Con mod) × 3/4/5/6/8/10/12/16/20/24 | Multiplier looked up by level, or by level + 1 with the HP incremental advance | 26, 221 |
| Weapon damage and recoveries: ability mod ×1 / ×2 at 5th / ×4 at 8th, plus 5/10/15 at 8th/9th/10th | Tier multiplier and epic bonus as named ranges | 59, 304 |
| Miss damage = level (classes that have it) | From `Data` | 302 |
| Magic item bonuses don’t stack (highest wins); condition penalties don’t stack (worst wins); same-named effects don’t stack; everything else stacks | Modifiers stacking formula | 303, 310 |
| Staggered at ≤ half HP; dead at −half max HP or 5 Skulls; death save 16+ recovers, 20 acts | HP block and Skull track | 304–305 |
| Rally: standard action + recovery; second rally needs a quick-action 11+ save | Rally checkbox per battle | 298 |
| No recoveries left: half healing and a cumulative −1 to attacks and defenses | Overspent-recovery counter feeds modifiers | 304 |
| Temp HP don’t stack (higher wins); reset at battle end and at initiative | Temp HP cell cleared by the script | 313 |
| Quick rest: per-battle uses back, recharge rolls, Skulls down to 1. Full heal-up: everything back | Reset checkboxes | 305–307 |
| Icon dice: 1d6 per point at arc start, 5–6 = connection | Rolled at full heal-up, with a used checkbox | 269 |
| Max attuned magic items = level (+1 with incremental advance) | Count check on the item list | 220–221 |
| Escalation die: +1 each round from round 2, max +6, heroes only | Not tracked: attack cards show the bonus before the escalation die, which the player or dice bot adds | 292 |

**Book misprints and pregen differences (resolved)**

- Sorcerer stats table repeats the HP formula in its recovery-dice row; the level table and starting stats say d6. Using d6.
- Ranger Str-melee recovery die: the class text and stats table say d10, the starting-stats table says d8. Using d10 (the Woodland Warrior pregen agrees).
- Barbarian heavy crossbow cell repeats the light crossbow; transcribed as printed and flagged.
- Fanatic Barbarian pregen PD is 1 too low at levels 5 and 10; level 1 matches the book’s base 11. Using the book.
- Pregen level-10 recovery `10d12+47` is correct: Con ×4 + 15 + Strong Recovery feat (+12).

## Tabs and layout

The sheet has five tabs, starting with a Start here tab. Everything needed in a fight is on tab 1, so a tablet player rarely switches tabs; magic items get a tab of their own; `Data` comes last. The layout no longer follows the pregen pages.


Tab 0 · Start here · how to make your own copy, how the sheet works, and editable links (rules, dice roller, campaign)\
Tab 1 · Sheet (everything needed in a fight)\
Identity · name, kin, class (dropdown), level, one unique thing\
Abilities · score, mod, damage mod · brackets mark AC/PD/MD picks\
Defenses · AC, PD, MD, initiative · including active modifiers\
Health and recoveries · max, current, temp, ±HP cell · staggered, recoveries, Skulls\
Attacks · melee and ranged cards · hit, miss, crit range, average\
Conditions · 11 checkboxes + ongoing dmg · each writes a Modifiers row\
Actions (script) · start battle, end battle, · full heal-up (new arc)\
Usage tracker · at-will and recharge · per battle · per arc · checkboxes coloured by what refreshes them\
Class resource · Rage, Ki, Bravado, Smite · max looked up from Data\
Modifiers · active · name · kind · applies to · value · ends · feeds every stat above under the 2E stacking rules\
Tab 2 · Powers and gear\
Powers and spells · action · name · effect · usage · use checkboxes · recharge result · page\
Feats and talents · feats by tier (A/C/E) · talents, class features\
Icons and backgrounds · relationship, dice, roll · used box; backgrounds, 8 pts\
Incremental advances · 11 options per level · cleared on level up\
Gear, notes, action log\
Tab 3 · Magic items\
Item slots · one row per slot: armor, cloak, helmet, weapons, wand, rings… · default bonus from slot + tier, written to Modifiers\
Attunement · items vs LEVEL, +1 tier = 2 · red when over the limit\
One-use items · potions, runes and other consumables, each with a count\
Tab 4 · Data (last, visible, warning-protected) · class, level and item-slot tables, dropdown lists; every lookup on tabs 1–3 reads from here

New regions: the script’s action checkboxes, the Modifiers table and the item slots. Styling borrows from the pregens: section headers in dark bands, input cells shaded, calculated cells plain, and the four refresh colours on use checkboxes. Frozen headers keep names visible on a tablet.

**Tab 0 · Start here** holds:

- **Make your own copy:** File → Make a copy, keeping the script; plus a share link ending in `/copy`, which opens straight to the copy prompt.
- **How the sheet works:** shaded cells are yours to type in; the action tick boxes and what each resets; the Modifiers table with Halo as the example; the sheet shows dice and averages but never rolls; leave the Data tab alone.
- **Links:** a small Label | URL table with a few empty rows for the GM or player to fill in (rules reference, dice roller, campaign notes).
- **Version and credits:** template version, change notes, and the 13th Age 2E sources used.

## Named ranges

Every value another formula might need gets an UPPER\_SNAKE name, so a power can read `=LEVEL & "d6+" & STR_DMG` instead of `$G$2`. Sheet layout can move without breaking formulas.

| Group | Names | Notes |
| --- | --- | --- |
| Identity | `NAME`, `LEVEL`, `CLASS_ID`, `KIN` | `CLASS_ID` is the `Data` row key, from a dropdown |
| Tier | `TIER` (1–3), `TIER_MULT` (1/2/4), `EPIC_BONUS` (0/5/10/15) | `TIER_MULT` honours the ability-multiplier incremental advance |
| Abilities | `STR` `CON` `DEX` `INT` `WIS` `CHA` (final scores) and `STR_MOD` … `CHA_MOD` | Final = base + creation +2 + level bonuses + ability modifiers |
| Damage mods | `STR_DMG` … `CHA_DMG` | = mod × `TIER_MULT` + `EPIC_BONUS` |
| Defenses | `AC`, `PD`, `MD`, `INIT` | Include active modifiers |
| Attacks | `MELEE_ATK`, `MELEE_DMG`, `MELEE_MISS`, `RANGED_ATK`, `RANGED_DMG` | `*_DMG` is a dice string, e.g. `5d8+10` |
| Health | `HP_MAX`, `HP_CUR`, `HP_TEMP`, `STAGGERED`, `DEAD_AT`, `SKULLS` | `STAGGERED` is TRUE/FALSE |
| Recoveries | `REC_MAX`, `REC_LEFT`, `REC_DIE`, `REC_ROLL`, `REC_AVG` | `REC_ROLL` e.g. `5d12+8` |
| Class | `CLASS_HP_BASE`, `CLASS_RES_*` | e.g. `CLASS_RES_KI_MAX` for a monk |
| Tables | `TBL_MODS`, `TBL_POWERS`, `TBL_ITEMS`, `DATA_CLASSES`, `DATA_LEVELS` | Whole-table ranges for lookups and the script |

Powers and spells reference these names in their damage cells, so a monk’s flurry attack reads `=LEVEL & "d6+" & STR_DMG` and updates on level-up.

## Modifiers model

One table holds every bonus and penalty, from Halo to a +1 robe to a cleric’s *bless*. Each row is ticked on or off; each stat sums the active rows that target it under the 2E stacking rules.

| Column | Type | Example (Halo, a kin power) |
| --- | --- | --- |
| Active | checkbox | ☑ |
| Name | text | Halo |
| Kind | dropdown: Magic item / Condition / Spell or power / Feat or talent / Other | Spell or power |
| Applies to | dropdown: AC, PD, MD, All defenses, Melee atk, Ranged atk, All atks, Melee dmg, Ranged dmg, Saves, Init, Max HP, Recovery roll, Disengage, Crit range, a single ability score, Skills | All defenses |
| Value | number | +2 |
| Ends | dropdown: Until hit / End of battle / Quick rest / Full heal-up / Permanent / Manual | Until hit |
| Source | text | Kin power (holy one) |

**Stacking formula for each stat**

```latex
\text{total} = \sum \text{other kinds} + \max(\text{magic item bonuses}) + \min(\text{condition penalties})
```

Rows with the same Name count once. “All defenses” and “All atks” rows feed each of their parts.

**Worked example, a 5th-level monk:** Robes of Iron Will (+1, Magic item, AC) and a second row (+1, Magic item, MD) give AC 21 and MD 18 as today. Tick Halo and AC/PD/MD each rise by 2; untick it when he’s hit. If a cleric’s *shield of faith* (+1 AC, Spell) is also active, AC adds it, because spell and item bonuses stack.

**Ends** drives the resets: the End battle checkbox unticks End of battle rows (Until hit and Manual rows, like Halo, are only ticked by the player), the Full heal-up checkbox unticks Quick rest / Full heal-up rows. Permanent rows (magic items) never reset. The Magic items tab writes each attuned item’s default bonus here automatically, so an item’s bonus is entered once.

## Magic items tab

Magic items get their own tab, pre-filled with one row per 2E item slot (GM Guide p.176–177). The player fills in name, tier and power; the default bonus is looked up from slot + tier and written to Modifiers, so it is never typed twice.

| Slot | Rows | Default bonus (adventurer / champion / epic) | Feeds |
| --- | --- | --- | --- |
| Armor, robe, shirt | 1 | +1 / +2 / +3 AC | `AC` |
| Cloak, mantle | 1 | +1 / +2 / +3 PD | `PD` |
| Helmet, circlet, crown | 1 | +1 / +2 / +3 MD | `MD` |
| Melee weapon | 1 | +1 / +2 / +3 attack and damage | melee attack card |
| Ranged weapon | 1 | +1 / +2 / +3 attack and damage | ranged attack card |
| Wand (arcane) | 1 | +1 / +2 / +3 arcane spell attack and damage | spell rows marked arcane |
| Symbol (divine) | 1 | +1 / +2 / +3 divine spell attack and damage | spell rows marked divine |
| Staff | 1 | — / +2 / +3, counts as wand and symbol | both |
| Boots | 1 | +1 / +2 / +3 initiative and disengage | `INIT` |
| Belt, girdle | 1 | +1 / +2 / +3 healing per level on recoveries | recovery average |
| Gloves | 1 | +2 / +4 / +6 physical skill checks with hands | note on skill helper |
| Necklace, pendant | 1 | reroll a save in 1 / 2 / 3 battles per arc | arc checkboxes |
| Shield | 1 | force a reroll vs AC in 1 / 2 / 3 battles per arc | arc checkboxes |
| Ring | 2 | none | — |
| Book, scroll | 1 | none | — |
| Wondrous item | 3 (add more) | none | — |

**Columns on each row:** Attuned ☑ · Name · Tier (A/C/E) · Default bonus (calculated) · Power (text) · Usage (dropdown: always on, at-will, recharge 6+/11+/16+, 1/battle, 2/battle, 1/arc, 2/arc, arc/desperate) · Uses ☑ · Resets (calculated from Usage: never / end of battle with a d20 check / quick rest / full heal-up / last recovery or failed death save) · Quirk, quip or quiddity.

Of the GM Guide’s example items, most powers are 1/arc, recharge 11+, arc/desperate or once per battle, so the Uses and Resets columns cover them. The rest-and-reset checkboxes clear item uses the same way as power uses.

**Attunement check:** items count 1, an item one tier above the hero counts 2, limit = `LEVEL` (+1 with the magic item incremental advance). Over the limit, the count turns red. A higher-tier item’s power shows a reminder that HP and damage values are halved.

**One-use items:** a small table below for potions (healing: recovery + 1d8 / 2d8 / 4d8, cap 30 / 60 / none), runes (+1 / +2 / +3 for one battle, d20 effect written in) and other consumables, each with a count.

## Trackers

Everything that gets used up is a row of checkboxes colour-coded by what refreshes it, matching the pregen legend: new level, incremental advance, new arc, end of battle.

**Powers and spells table** (page 2, one row per power)

| Column | Notes |
| --- | --- |
| Action | Std / Move / Quick / Free / Int |
| Name, Effect, Page | Free text; damage cells may use named ranges |
| Usage | At-will, Recharge 6+/11+/16+, 1/battle, 2/battle, 1/arc, 2/arc, Cyclic, arc/desperate, arc/replacement, arc\* (chain) |
| Uses | Up to 4 checkboxes, count set by Usage |
| Recharge result | Filled by the End battle script: “rolled 14 — back” |

**Resource pools:** recoveries, Skulls, Ki, Bravado, Rage (on/off), Momentum (on/off), Smite, Lay on Hands, Tracker/Skulduggery/Social Skills, cantrips, command points (commander, back to 1 each battle), monk form step (opening → flow → finisher, writing AC +1/+2/+3 to Modifiers). Each pool’s maximum comes from `Data` plus the class formula, e.g. paladin Smite = 1/battle + Cha mod per arc.

**Conditions panel:** checkboxes for dazed, weakened, stunned, helpless, fear, hindered, shocked, stuck, vulnerable, charmed, confused, plus ongoing damage (amount, type, save). Ticking one writes a Condition row into Modifiers, so the −4s never stack. All clear at End battle.

**HP block:** max, current, temp, staggered marker, dead threshold, recoveries left and average recovery, plus a ±HP entry cell with a short log of the last 10 changes.

**Incremental advances:** the 11 options from HH p.221 as checkboxes for the current level: ability bonus, class feature, feat, hit points, magic item slot, +1 MD, +1 PD, power or spell, +1 skills and initiative, talent, ability multiplier. Each ticked box changes its numbers at once. All clear on level-up, after the script copies the level.

**Icon relationships:** icon, relationship (+/±/−), dice, this arc’s roll, used checkbox. A roll with no 5 or 6 shows “GM picks an icon, automatic twist”.

**Other:** backgrounds with points (8, max 5 each), feats with tier (A/C/E/Z), skill check helper (level + chosen ability + background).

## Script actions

A simple `onEdit` trigger (about 250 lines) watches a few cells. The script never rolls dice: it shows what to roll and the average, and the player rolls elsewhere. Each action checkbox unticks itself when done and writes one line to a small action log, so a mis-click can be seen and undone by hand.

| Control | What happens |
| --- | --- |
| ±HP cell (type −12 or +20) | Damage comes off temp HP first, then current HP; healing starts from 0 if below 0; logged; cell clears |
| Spend recovery ☑ | Recoveries −1 and shows the roll to make with its average (e.g. 5d8+10, avg 32); the player types the result into the ±HP cell. Out of recoveries: says to halve it and adds the −1 penalty row |
| Rally ☑ | Same as spend recovery; second rally in a battle reminds about the 11+ save |
| Start battle ☑ | Shows d20 + `INIT` to roll, clears temp HP |
| End battle / quick rest ☑ | Clears per-battle uses and battle-length modifiers and conditions, marks each spent recharge power or item “roll d20, N+ to get it back” with a tick box to restore it, Skulls to 1, Bravado to 0 |
| Full heal-up / new arc ☑ | HP to max, recoveries and all uses back, Skulls to 0, arc modifiers off, clears last arc’s icon rolls for new ones |
| Level up ☑ | Level +1, clears incremental advances, reminds you to pick the new feat and any talent |

**Install:** you paste the script once into the template (Extensions → Apps Script → save). Copies made with File → Make a copy keep it. Simple triggers need no authorization prompt, but they can’t open dialogs, so results show in the action log and in cell notes.

## Data tab

The last tab holds every lookup table, with a banner in row 1 (“Reference data for the rest of the sheet — don’t edit”) and warning-only protection. It replaces the current `OR(O2="Class",…)` chains with `XLOOKUP(CLASS_ID, …)`.

**`DATA_CLASSES`: one row per class or variant**

| Column | Example: Barbarian | Example: Monk (13 True Ways) |
| --- | --- | --- |
| class\_id | barbarian | monk |
| Name, Source | Barbarian, HH | Monk, 13 True Ways |
| HP base | 7 | 7 |
| AC none / light / heavy / shield bonus | 10 / 12 / 13 / +1 | 11 / 11 / 12 / +1 |
| Armor attack penalty light / heavy / shield | 0 / 0 / 0 | 0 / −4 / −2 |
| PD, MD base | 11, 10 | 11, 11 |
| AC, PD, MD abilities | Con·Dex·Wis, Str·Con·Dex, Int·Wis·Cha | default |
| Recoveries, recovery die | 8, d12 | 8, d8 |
| Key abilities | Str, Con | Dex (attack), Str (damage), Wis (ki) |
| Weapon dice: small / light / heavy, one-hand and two-hand, ranged | d4/d6/d8, d6/d8/d10, … | JAB d6, PUNCH d8, KICK d10 per level |
| Miss damage | level | level |
| Class resource (name, max formula) | Rage — on/off | Ki: 1 + Wis mod at 1st, +1 at 2nd and 5th |
| Talents / feats per level | from the class level table | from the class level table |
| Notes | heavy crossbow cell misprint | 1E class, read from 13 True Ways |

The Custom row has blank cells that the player fills on the main sheet.

**`DATA_LEVELS`: one row per level, 1–10**: HP multiplier, ability damage multiplier, epic bonus, ability-score increases, feats by tier.

**`DATA_ITEM_SLOTS`:** slot, number of rows, default bonus by tier, and the stat it feeds (the table in the Magic items section).

**Lists for the dropdowns:** conditions with their penalties, usage patterns, action types, modifier kinds and targets, kins and their powers, weapon categories.

**Coverage:** 12 core variants are extracted and checked. The six 13 True Ways classes have been read from that book and go in at build time. The druid gets two rows, Str and Dex, because its recovery die is d10 with Strength. Any column a class doesn’t use stays blank.

## Testing and decisions

**Test plan:** a small Python model of the same rules computes AC, PD, MD, HP, recoveries, initiative and attack and damage strings for each of the 11 pregen builds at levels 1, 5 and 10 (33 cases). The finished sheet is filled with each build and its outputs compared with the model and the printed pregen. Known pregen errors (Barbarian PD) are expected differences. Script actions are tested by hand once, on a laptop and a tablet.

**Questions, all decided**

- Decided — layout: free to depart from the pregen pages. Five tabs: Start here, Sheet, Powers and gear, Magic items, Data.
- Decided — dice: the sheet never rolls. It shows what to roll and the average; the player rolls elsewhere and types results in. The sheet is private to its player.
- Decided — script: pasted once into the template; copies keep it.
- Decided — multiclassing: not built in. A multiclass player picks the Custom class row and types their own base HP, AC, PD, MD and recovery die.
- Decided — Halo: a plain on/off tick in Modifiers. No automatic untick.
- Decided — necromancer: dead at 6 Skulls instead of 5. The Skull maximum comes from the Data row.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
