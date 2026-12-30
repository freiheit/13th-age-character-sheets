# Spec: template v5.1 with script v10

How the released template works, as of 2026-12-29. The live template is the master: if this page and the sheet disagree, the sheet is right.

## Tabs

| Tab | Holds |
|---|---|
| Start here | What to do for each task, the color key, links, credits |
| Character | Abilities, class, attack types, backgrounds, icons, counters, bonuses, notes |
| Items | 14 magic items, 10 one-use items, gear and gold, item finder |
| Powers | 82 rows for powers, spells, talents and feats |
| Battle | Everything used in a fight. Rows 1 to 8 stay in view |
| Arc and level | Full heal-up, incremental advances, level up, the log |
| Data | Class, level and item slot tables, item index, dropdown lists |
| Calculations | Every total, and the cells the script keeps for itself |

Players type on the first six tabs. On Data only the Custom / 3rd party row is meant to be edited.

## How a number is built

- **Ability mod** is (score - 10) / 2, rounded down. The damage version multiplies it by tier and adds the epic bonus. An attack row of kind Spell leaves the epic bonus out, because that bonus is for weapon damage.
- **Class values** (`CV_…`) are looked up on Data from `CLASS`, `ARMOR` and `SHIELD`.
- **Bonuses** are added up in one table on Calculations, one row per target (AC, PD, Melee atk, Saves and so on). Each total has four parts:
  - bonuses the player has on, which add up
  - what is built in, such as an incremental advance
  - the best magic item bonus
  - the worst condition penalty
- "All defenses" and "All attacks" feed each of their parts.
- **Averages** of attack types count every kind of die and flat number in the roll, so `2d6 + 1d4` averages 9.5, before rounding.
- **HP** is stored as damage taken (`HP_DMG`), so when max HP rises, current HP rises too. `HP_SHOWN` on Calculations works out current HP, and `HP_CUR` on Battle shows it. It also previews whatever is typed under Damage or Heal, sums included, which is why the number changes before the script has run. Those two cells are plain text, so `12/2` isn't read as a date.
- **Rounding:** damage rounds down and healing rounds up, as soon as there is a fraction: 15 halved is 7 damage, or 8 healing.

## The Battle list

The list is built by formulas on Calculations (`SRC_…` and `LIST_…`) from attack types, powers, magic items, one-use items and the actions everyone has. Nothing is typed there.

`LIST_SRC` says where each row comes from. The script uses it to send a tick back to the right row:

| Key | Source |
|---|---|
| `P12` | Row 12 of Powers |
| `I3` | Row 3 of the magic items |
| `T12` | Row 12 of Powers, with one orange box that clears itself |
| `O3` | Row 3 of the one-use items |

Use boxes belong to Powers and Items, and bonus boxes to Battle. Each also shows on a second tab, and the script keeps the pairs the same.

How many boxes a Usage gives is worked out in one place for each tab. `POW_GREEN` and `ITEM_GREEN` count the uses that come back each battle, `POW_BOXES` and `ITEM_BOXES` count all of them. The list and the script's checks build on those. The conditional formats on Battle don't: see `TODO.md`.

## What the words in a cell do

**Usage**

| Usage | Boxes and reset |
|---|---|
| `At-will`, `Always on` | None |
| `1/battle`, `2/battle`, `Cyclic` | Back at End battle |
| `Recharge 6+`, `11+`, `16+` | End battle lists the roll. The player unticks it on a success |
| `1/arc` to `5/arc` | Back at Full heal-up |
| `1/battle + 2/arc` | One box of the first kind, two of the second |
| `Arc/desperate` | Back at Full heal-up. The sheet also says when a failed death save or last recovery regains it |
| `1 Ki`, `2 Command points`, `1/arc + 1 Ki` | Spends that many from the counter with the same name. If you're short, the tick is refused and nothing changes |

**Type**

- Std, Move, Quick, Free and Int are actions. Talent, Class and Feat are for sorting.
- On hit, On miss, On crit, Even hit, Even miss, Odd hit, Odd miss and Nat 16+ go on the row right under an attack, for what it can lead to.
- Opening, Flow and Finishing are a monk's attack cycle. Ticking one gives +1, +2 or +3 AC until your next turn and says what can come next.

**Lasts** says when a bonus or condition switches itself off:

| When | Values |
|---|---|
| End of your turn | End of this turn, End of my next turn |
| Start of your turn | Start of my next turn |
| Next opening or finishing attack | End of attack cycle |
| End battle | End of battle, and anything above that is still on |
| Full heal-up | Full heal-up |
| When you untick it, or the battle ends | Saves, sustained effects, Until I'm hit, Until I hit |
| Only when you untick it | Until I switch it off |
| Never | Permanent |

A blank Lasts works like Until I switch it off.

A bonus with the **same name** as a power or item switches on when that power is used.

## Counters

Three class resources, set up on Character: a name, how many when full, and when they refill (Full heal-up, End of battle or Never). They show on Battle as `TRACK_1` to `TRACK_3`. A counter with nothing under Full has no upper limit.

## The script

A simple `onEdit` trigger. It needs no installation beyond being in the sheet, and it can't open dialogs, so it answers in the message line on Battle (`LAST_ACTION`) and in the log on Arc and level.

**What sets it off**

| Edit | What it does |
|---|---|
| Damage or Heal | Files the number, temp HP first, then empties the cell. `15/2` and `12+5` count as one amount, with or without `=` in front. `=60` sets HP. Dropping to 0 adds a Skull |
| Rolled healing | Waits for the next recovery, then goes back to the average |
| Recovery, Rally, Spend one | Spends a recovery. The first two heal, and are refused when you're dead. With none left, healing is halved and a penalty counts |
| Death save made or failed | Heals with a recovery, or adds a Skull. Does nothing above 0 HP |
| Start battle | Clears temp HP and says what to roll for initiative |
| My turn on | Ends "Start of my next turn" effects and asks about sustained ones |
| My turn off | Ongoing damage, then saves to roll, then effects that end |
| Add it | Files a new bonus or condition in the first free of ten slots |
| A condition or bonus box | Switches it and its timer |
| A use box | Marks the power or item, pays its cost, switches on its bonus |
| End battle | Resets battle uses and conditions, brings Skulls down to 1, lists recharge rolls and recoveries needed |
| Full heal-up | Everything back, and says how many icon dice to roll |
| Level up | Level +1, clears incremental advances, fills the to-do list |
| Using a one-use item | Count -1. A healing potion also spends a recovery |

**Its version**

Start here shows the script version the template needs (`SCRIPT_NEEDED`, typed in) next to the one that is installed. `onOpen` notes the installed one in `SCRIPT_INSTALLED` each time someone who can edit opens the sheet. Scripts before 9.1 don't do that. If someone replaces a newer script with one of those, the old number stays.

**How it is written**

- `onEdit` leaves early for edits that don't matter, waits up to 20 seconds for a document lock, and calls `route`.
- `Book` gets the places of all names from `NAME_MAP` and reads a whole tab at once (see Speed).
- `State` reads each named cell once and holds writes until `save`, so the sheet changes in one go.
- **Read first, then write.** Google recalculates the whole sheet when a read follows a write. `readAhead` reads what nearly every action needs. Read after a write only when you need a new result. The tests set a limit for each click.
- `tooDear` checks the cost of a power or item before anything is marked.
- `refreshList` runs after the counters change, because the list hides powers you can't pay for, so rows can move.
- `finish` saves, shows the message and writes the log.
- `mendBoxes` puts back tick boxes that the Delete key removed.
- A list row can move after it is used up. A second tick that arrives just after that is refused rather than given to the wrong row.

**Speed**

Measured inside Google on 2026-12-25. Your times will differ, but the order of size should hold.

| Call | Time |
|---|---|
| `getRangeByName` | About 0.16 seconds each, 0.35 to 0.45 right after a write |
| `getValue` or `getValues` | About 0.2 seconds each, however many cells |
| Recalculating after a write | About 0.3 seconds |
| `sheet.getRange`, `offset`, `getCell`, `setValue` | Almost nothing |

So most of the wait was looking up names one by one. `NAME_MAP` (on Calculations) holds the place of every name the script uses: name, tab, row, column, rows, columns. The numbers are formulas, so they follow when cells move. A name that isn't in the table still works, only slower.

**If you change the layout**

- Move cells freely, as long as the named range moves with them.
- The condition and bonus boxes are read as strips: a box plus its label every `COND_STEP` (5) or `MOD_STEP` (9) columns. Change the constant if you change the width.
- The names in `TICKS`, `TABLE_BOXES` and `TABS` must exist in the sheet.
- When someone types over current HP, the script puts `=HP_SHOWN` back. Change the HP formula on Calculations only.
- A message must not start with + or -, or Sheets reads it as a formula.

## Checking a change

1. The script tests pass: `node --test simulator/test.js`.
2. No formula errors on any tab.
3. Every named range still points at the right cell.
4. HP, defenses, recoveries, ability mods and attacks of a known character are unchanged.
5. In a copy: Start battle, 14 under Damage, then 15/2, Recovery, a timed bonus, My turn on and off, End battle, Full heal-up.

## Named ranges

All 253 in the template, by tab, with the cells they cover.

### Start here

`SCRIPT_NEEDED` C46

### Character

`NAME` B3, `CLASS` P3, `LEVEL` AB3, `ARMOR` AK3, `SHIELD` AQ3, `KIN` B5, `KIN_POWER` P5, `OUT` B7, `ABIL_BASE` E13:E18, `STR` K13, `STR_MOD` N13, `STR_DMG` T13, `BG_NAME` X13:X18, `BG_POINTS` AG13:AG18, `ICON_NAME` AK13:AK18, `ICON_REL` AQ13:AQ18, `ICON_DICE` AU13:AU18, `ICON_READY` AW13:AW18, `CON` K14, `CON_MOD` N14, `CON_DMG` T14, `DEX` K15, `DEX_MOD` N15, `DEX_DMG` T15, `INT` K16, `INT_MOD` N16, `INT_DMG` T16, `WIS` K17, `WIS_MOD` N17, `WIS_DMG` T17, `CHA` K18, `CHA_MOD` N18, `CHA_DMG` T18, `ATK_BATTLE` B23:B28, `ATK_NAME` D23:D28, `ATK_KIND` K23:K28, `ATK_HIT` O23:O28, `ATK_DMG` R23:R28, `ATK_DICE` U23:U28, `ATK_PLUS_HIT` X23:X28, `ATK_PLUS_DMG` Z23:Z28, `ATK_MISS` AC23:AC28, `TRACK_NAME` AN23:AN25, `TRACK_FULL` AT23:AT25, `TRACK_RESETS` AV23:AV25, `MOD_ON` B33:B42, `MOD_NAME` D33:D51, `MOD_VALUE` P33:P51, `MOD_TARGET` S33:S51, `MOD_ENDS` Y33:Y51, `MOD_KIND` AG33:AG51, `MOD_NOTES` AM33:AM51, `NOTES` B55:B69

### Items

`ITEM_ATTUNED` B6:B19, `ITEM_SLOT` E6:E19, `ITEM_NAME` J6:J19, `ITEM_TIER` R6:R19, `ITEM_USAGE` AB6:AB19, `ITEM_USES` AF6:AH19, `ITEM_TEXT` AI6:AI19, `ITEM_PAGE` AX6:AX19, `ITEM_GREEN` BB6:BB19, `ITEM_BOXES` BC6:BC19, `ITEM_BONUS` BD6:BD19, `ITEM_COST` BE6:BE19, `ONEUSE_USE` B23:B32, `ONEUSE_COUNT` D23:D32, `ONEUSE_NAME` G23:G32, `ONEUSE_TIER` N23:N32, `ONEUSE_TEXT` R23:R32, `GEAR_COUNT` AF23:AF32, `GEAR` AI23:AI32, `FIND_SLOT` E35, `FIND_TIER` S35

### Powers

`POW_BATTLE` B3:B84, `POW_TYPE` C3:C84, `POW_NAME` D3:D84, `POW_USAGE` E3:E84, `POW_USES` F3:J84, `POW_ATK` K3:K84, `POW_TEXT` L3:L84, `POW_PAGE` M3:M84, `POW_GREEN` O3:O84, `POW_BOXES` P3:P84

### Battle

`ACT_START` W1, `ACT_END` AE1, `TURN` B2, `LAST_ACTION` H2, `ACT_SPEND` AF6, `HP_CUR` B7, `HP_DAMAGE` G7, `HP_HEAL` J7, `HP_TEMP` M7, `STATUS` P7, `REC_LEFT` W7, `HEAL_ROLL` AB7, `TRACK_1` AQ7, `TRACK_2` AT7, `TRACK_3` AW7, `SKULLS` E8, `ACT_SAVE_MADE` G8, `ACT_SAVE_FAILED` O8, `ACT_RECOVERY` W8, `ACT_RALLY` AD8, `POW_SHOW` AP8, `COND_STRIP` G10:AJ11, `ONGOING` AL11, `ONGOING_TYPE` AP11, `ONGOING_SAVE` AU11, `BONUS_FROM` G14, `BONUS_VALUE` P14, `BONUS_TO` V14, `BONUS_UNTIL` AD14, `ACT_ADD` AL14, `MOD_STRIP` G16:AY17, `LIST_USES` N20:R119, `LIST_SRC` BC20:BC119

### Arc and level

`ACT_HEALUP` B4, `ADV_ALL` B12:B22, `ADV_LABEL` D12:D22, `ADV_MULT` B13, `ADV_HP` B16, `ADV_ITEM` B17, `ADV_MD` B18, `ADV_PD` B19, `ADV_SKILLS` B21, `ACT_LEVELUP` B25, `TODO_DONE` Z27:Z31, `ACTION_LOG` B37:B46

### Data

`CLASS_TABLE` A4:U23, `GMG_SLOT` X4:X151, `GMG_NAME` Y4:Y151, `GMG_TIER` Z4:Z151, `GMG_USAGE` AA4:AA151, `GMG_PAGE` AB4:AB151, `LEVEL_TABLE` A27:F36, `POTION_QUOTA` F27:F36, `EV_TYPE` H27:H31, `EV_NAME` I27:I31, `EV_USAGE` J27:J31, `EV_ROLL` K27:K31, `EV_TEXT` L27:L31, `EV_PAGE` M27:M31, `SLOT_NAME` A40:A55, `SLOT_BONUS` B40:D55, `SLOT_TEXT` E40:E55, `LASTS` C59:C74, `TIER_NAMES` I59:I61, `LASTS_SHORT` O59:O74

### Calculations

`TOT_TARGET` B4:B25, `TOT_TOTAL` I4:I25, `TOT_CHANGE` J4:J25, `COND_NAME` O4:O14, `COND_ON` P4:P14, `COND_ATK` Q4:Q14, `COND_DEF` R4:R14, `COND_EFFECT` S4:S14, `FOUND_COUNT` V4, `SRC_POS` Y4:Y203, `SRC_KEY` Z4:Z203, `SRC_TYPE` AA4:AA203, `SRC_NAME` AB4:AB203, `SRC_USAGE` AC4:AC203, `SRC_ROLL` AD4:AD203, `SRC_TEXT` AE4:AE203, `SRC_PAGE` AF4:AF203, `SRC_KIND` AG4:AG203, `SRC_BATTLE` AH4:AH203, `SRC_TOTAL` AI4:AI203, `SRC_USED` AJ4:AJ203, `SRC_STATE` AK4:AK203, `SRC_ON` AL4:AL203, `SRC_NOW` AM4:AM203, `SRC_GROUP` AN4:AN203, `SRC_SHOWN` AO4:AO203, `SRC_KEEP` AP4:AP203, `LIST_POS` AQ4:AQ103, `SRC_TRIGGER` AS4:AS203, `SRC_ACTION` AT4:AT203, `SRC_PRICE` AU4:AU203, `SRC_LEFT` AV4:AV203, `CLASS_ROW` L5, `CV_HP_BASE` L6, `CV_ARMOR_AC` L7, `CV_SHIELD_AC` L8, `ARMOR_PENALTY` L9, `CV_PD_BASE` L10, `CV_MD_BASE` L11, `CV_MID_AC` L12, `CV_MID_PD` L13, `SAVE_BONUS` I14, `CV_MID_MD` L14, `REC_MAX` L15, `T_RECOVERY` I16, `CV_REC_DIE` L16, `CV_MISS` L17, `DISENGAGE` I18, `SKULL_MAX` L18, `SKILL_BONUS` I19, `MOD_SKIP` P19:P37, `MOD_QUICK` Q19:Q37, `MOD_ACTIVE` R19:R37, `MOD_ALWAYS` S19:S37, `T_STR` I20, `TIER` L20, `T_CON` I21, `CV_HP_MULT` L21, `T_DEX` I22, `TIER_MULT` L22, `T_INT` I23, `EPIC_BONUS` L23, `T_WIS` I24, `ATTUNE_MAX` L24, `T_CHA` I25, `ATTUNE_USED` L25, `ICON_POINTS` L26, `HP_MAX` L28, `ABIL_NAMES` B29:B34, `ABIL_MODS` C29:C34, `ABIL_DMGS` D29:D34, `HP_NEXT` L29, `STAGGERED_AT` L30, `HP_DEAD` L31, `AC` L32, `PD` L33, `MD` L34, `INIT` L35, `CRIT_ON` L36, `BELT` L37, `ATK_HIT_TOTAL` C38:C43, `ATK_ROLL` D38:D43, `ATK_DMG_TOTAL` E38:E43, `ATK_AVG` F38:F43, `ATK_MISS_OUT` G38:G43, `REC_BONUS` L38, `REC_DICE` L39, `REC_ROLL` L40, `REC_AVG` L41, `ITEM_CLASH` L42, `HP_DMG` L44, `REC_OVER` L45, `ATK_SHOW` D46:D51, `ATK_SHOW_PLAIN` E46:E51, `ATK_TEXT` G46:G51, `IN_BATTLE` L46, `RALLIED` L47, `LIST_MOVED` L48, `TAKEN_EARLY` L49, `HEAL_NEXT` L50, `CYCLE_AT` L51, `HP_SHOWN` L52, `SCRIPT_INSTALLED` L53

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
