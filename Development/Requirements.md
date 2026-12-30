# Requirements

What the 13th Age 2E character sheet has to do, as of template v5.1 (2026-12-29). Collected from the design discussions and from using the sheet in play.

## Goal

One Google Sheets template that anyone can copy and use for any 13th Age 2nd Edition character, at any level, plus example characters built from it.

## Rules it follows

- The 2E *Heroes' Handbook* and *Gamemaster's Guide* win wherever sources differ.
- The free [13th Age 2E SRD](https://pelgranepress.com/files/13th_Age/13th_Age_2e_System_Reference_Document_V2_0_Letter.pdf) (version 2.0) is a reference for the same rules. Link to it, but don't copy its text into a sheet. The books win.
- Extra classes come from *13 True Ways*: chaos mage, commander, druid, monk, necromancer, occultist.
- No third-party classes and no built-in multiclassing. A Custom row on the Data tab covers both by hand.
- Use 2E terms: kin, arc, full heal-up, quick rest, Skulls.

## What it must do

**Numbers**

- Work out defenses, HP, recoveries, initiative, attacks and damage from class, level and ability scores, at every tier.
- Apply the stacking rules: the best magic item bonus counts, the worst condition penalty counts, everything else adds up.
- Give every important value a name (`STR_MOD`, `LEVEL`, `HP_CUR`), so players can write their own formulas.
- Let a bonus be a formula, such as "+2 while staggered".

**Dice**

- Show what to roll and the average. Never roll.
- Don't track the escalation die, and don't put it in the rolls. The table or a dice bot does that.
- Don't assume any particular dice bot.

**In a fight**

- Everything needed in a battle is on one tab, Battle.
- Damage and healing are two cells that take a plain number. `=60` in either sets HP to 60.
- Every recovery or rally can use the average or a rolled total.
- Attacks, powers and magic item powers are one list, each with its roll and its use boxes. It can be filtered.
- Bonuses, penalties and conditions can be added in one line and end by themselves when their time is up.
- What an attack leads to (on a hit, on a miss, on an even roll) gets its own row under the attack.
- Class resources work the same way for any class. Ki is one example: a power whose usage says `1 Ki` spends one.

**Between fights**

- Per-battle uses come back with End battle, per-arc uses with Full heal-up.
- Recharge powers are listed with the roll they need, for the player to roll.
- Level up and incremental advances change the numbers and say what is left to do by hand.
- Magic items have a slot, tier and standard bonus, and count against the attunement limit. An item finder lists names, slots, tiers and pages, without rules text.
- Gear, one-use items and gold have a place.

**Common tasks it is tested against**

1. A battle: start, turns, end
2. A skill check outside a battle
3. Starting and ending an arc
4. A full level up
5. An incremental advance
6. Getting a magic item, given or chosen

## How it must look and read

- The sheet explains itself. If a player needs outside instructions, the sheet is wrong.
- Color says who changes a cell and when. See `Design-system.md`.
- The tabs used in play fit a laptop that shows about 1,040 px, without sideways scrolling.
- The part of Battle that stays in view is under about 180 px tall.
- A narrow empty column at the edge can be widened for notes.
- Long text wraps. Short fixed choices such as Adventurer may be cut off instead.
- Everything the player types is on the first tabs. Data and Calculations are visible, last, and marked as not for editing.

## How the script must behave

- The numbers keep working without the script. It only handles tick boxes, typed damage and healing, and resets.
- No setup beyond copying the sheet. No permissions beyond the sheet itself.
- As much as possible is a formula, so the display updates at once and the script only tidies up after it.
- Find every cell by its named range, so rows and columns can move.
- Every change bumps the version and date in the header comment.

## Decided against

| Idea | Why not |
|---|---|
| Rolling dice in the sheet | Other players can't see it |
| Escalation die tracker | A die on the table or a bot already does it |
| Skill check table (ability by background) | Too much space for its value |
| Enforcing "1 ki a turn" | The sheet says so and trusts the player |
| A separate Actions tab | Battle actions moved to Battle, arc and level actions to Arc and level |

## Working rules

- Plan big changes first, and draft them in the Testing folder.
- Check for hand edits before changing a sheet. Afterwards check formulas, named ranges and key numbers.
- Make new sheets by copying the template, so the script comes along.
- Move old versions to Archive, in one folder per template version. Don't delete them.
- Every release gets an entry in `CHANGELOG.md`.
- Pregens credit and link their Pelgrane post.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
