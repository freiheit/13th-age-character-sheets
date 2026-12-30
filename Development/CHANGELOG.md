# Changelog

What changed in the template, its script and the pregens, newest first. Dates are US Pacific time.

The template has versions such as v3. `Code.gs` has its own number, such as script v8. Pregens have none: each keeps the version of the template it was built from. Known bugs that aren't fixed yet are in `BUGS.md`. Entries up to 2026-12-24 were written afterwards, on 2026-12-25, from the project's notes and conversations.

## Unreleased

Nothing yet.

## Template v5.1, 2026-12-29

Still script v10, for the template and all 54 pregens. The *13 True Ways* classes were checked against Pelgrane's [conversion advice for 2E](https://pelgranepress.com/2025/07/31/converting-13-true-ways-classes-to-13th-age-2e/).

**Added**

- Start here links to that conversion advice. The link sits in a new row 61, so the rows below it moved down by one. The other tabs match v5 cell by cell.

**Changed**

- Pregens, Archive and Development are sorted into subfolders: pregens by set, Archive by template version, and old scripts and specs in `Development/History`.

**Fixed**

- An attack row of kind Spell with a damage ability no longer adds the epic bonus (+5, +10 or +15 at levels 8 to 10). That bonus is for weapon damage. It showed up on epic characters of *13 True Ways* classes whose spells add an ability modifier.
- Jedi Monk pregens at levels 8 to 10: *Mind trick* now adds the epic bonus to its damage.

## Template v5, 2026-12-26

With script v10, for the template and all 30 pregens. The layout is the same as v4, so you can copy what you typed from a v4 sheet cell by cell.

**Added**

- Damage and Heal take a sum: `15/2` for half, or `12+5`.

**Changed**

- Fractions are rounded right away: damage down, healing up. Healing without recoveries left used to round down.
- `=12+5` under Damage or Heal now counts as an amount. Only a plain number, such as `=60`, sets your HP.

**Fixed**

- Using a power again while its "End of my next turn" bonus is on starts that bonus's time over. It used to end a turn early.
- Delete on a use box that wasn't ticked no longer gives the cost back or switches off a bonus.
- End battle no longer leaves you down when a bonus to max HP ends with the battle.
- Changing what an active condition is, on the Character tab, moves its tick on Battle.
- Recovery, Rally and healing potions are refused when you're dead.
- A quick second click waits up to 20 seconds for the first one. It used to give up after 8.
- A bonus with nothing under Lasts no longer gives a broken message.

**For people who change the sheet**

- The Damage and Heal cells are formatted as plain text, so `12/2` doesn't become a date. `HP_SHOWN` and `HEAL_NEXT` on Calculations changed.
- 16 more tests, for death saves, dying, End battle and each fix above.

## Template v4, 2026-12-25

With script v9.3, for the template and all 30 pregens. The layout is the same as v3, so you can copy what you typed from a v3 sheet cell by cell.

**Added**

- Start here shows which script version the sheet needs and which one is installed, under Script setup. It turns red when they differ.

**Changed**

- Clicks respond sooner. Timed with a stopwatch, Start battle takes about 3 seconds and End battle about 7. In an earlier draft of v4 that was 7 and 17. v3 wasn't timed.

**Fixed**

- A power or magic item you can't pay for is now refused. Before, the sheet said you were short but still marked it as used and switched on its bonus.
- Use boxes could end up beside the wrong power after a counter was changed by hand, or refilled by End battle or Full heal-up.
- Undoing a power gives its cost back when the counter has nothing under Full. Such a counter has no upper limit.
- The average of an attack type counts every kind of die. For `2d6 + 1d4` it used to count only the 2d6.

**For people who change the sheet**

- Current HP is worked out in one cell, `HP_SHOWN` on Calculations. The script no longer holds a copy of the formula.
- The Usage rule is in one place for powers and one for items, instead of 12 copies. New names: `POW_GREEN`, `POW_BOXES`, `ITEM_GREEN`, `ITEM_BOXES`.
- The script finds cells through a table on Calculations, `NAME_MAP`. If you add a name that the script uses, add a row for it there. "Speed" in the spec says why.
- The script has real tests: `node --test simulator/test.js`. Every script change adds or updates them.
- `TODO.md` lists improvements that aren't bugs.
- `scripts/dump_sheet.py` no longer lists the results of a formula that fills a column as separate numbers.

## Development folder, 2026-12-25

- Added this changelog, `BUGS.md`, `How-it-was-built.md`, `AGENTS.md`, `Template-v3-dump.txt`, the `scripts` folder and the `simulator` folder.

## Template v3, fonts, 2026-12-24

- Titles use Metamorphous, and cells that hold a number or a roll use Verdana, on the template and all 30 pregens. The rest stays Arial. No formulas or numbers changed.
- Three long character names on Battle use a smaller title size so they fit.
- The sheets were declared published. From here on, a published version is never edited in place: small changes become v3.1, and new features or any script change become v4.

## Template v3, 2026-12-23

The first release of v3, with script v8. Changes compared with v2:

**Added**

- A Battle tab with everything used in a fight, and an Arc and level tab for full heal-ups, incremental advances, level up and the log.
- One Battle list of attacks, powers, magic item powers and basic actions, each with its roll, average and use boxes. It can be filtered.
- Bonuses, penalties and conditions with a timer. They end by themselves at the right moment.
- My turn: works out ongoing damage, saves to roll and what ends.
- Counters for any class resource. A power whose usage says `1 Ki` spends one.
- Rows under an attack for what happens on a hit, a miss, or an odd or even roll.
- The monk's opening, flow and finishing attack cycle, with its AC bonus.
- Attack types: set the numbers once, use them in many powers.
- An item finder with names, tiers, usage and pages.

**Changed**

- Separate Damage and Heal cells replace the ±HP cell. Recoveries can heal the average or a total you rolled.
- HP is stored as damage taken, so a higher max HP also raises current HP.
- Powers, talents and feats are on their own Powers tab. Magic items, one-use items and gear are on Items.
- New colors, sizes and layout from the design system. The tabs used in play fit about 1,040 px.

**Removed**

- The Actions tab and the skill check table.

**Fixed**

- Always-on bonuses written as formulas gave `#REF!`.

**Also that day**

- All 22 pregens were rebuilt on v3. Template v2 and its pregens moved to Archive.
- The Jedi Monk was rebuilt for every level from 1 to 10, which makes 30 pregens. Some of its talents and forms come from a third-party book, credited on the sheets.
- Links to the 2E SRD and the 13th Age Community Use notice were added.
- This Development folder opened.

### Drafts of v3

| Date | Script | What changed |
|---|---|---|
| 2026-12-21 | v4 | First draft: Battle, Arc and level, one list, timed bonuses. 194 named ranges, 44 script tests |
| 2026-12-22 | v5 | Powers and Items tabs, bonuses linked to powers, attack types, skill check table dropped. 65 tests |
| 2026-12-22 | v6 | Top of Battle redesigned after comparing three layouts. Damage and Heal apart, rolled healing, timed conditions. 241 named ranges, 70 tests |
| 2026-12-22 | v7 | Counters paid from Usage, on-hit and on-miss rows, attack cycle. "+esc" removed from rolls |
| 2026-12-22 | v8 | A result row no longer counts its attack twice. 81 tests |

## Template v2 fixes, 2026-12-22

Made in place, in the template and the 22 pregens:

- Boots now count toward Disengage.
- Cyclic spells come back after each battle.
- The icon roll, Vulnerable and Stunned texts follow the 2E rules.
- Single sheets: the Bulwark Paladin's per-arc uses, and attacks and damage on the level 10 wizard and rogue.

## Template v2, 2026-12-17

Script v2, then v3 the same day. Built from a copy restyled by hand.

- Colors say who changes a cell: yellow, green, orange, blue. A key was added to Start here.
- Current HP became a formula that shows the result while you type. `=22` sets HP to 22.
- Use boxes are green when they come back each battle and purple when they need a full heal-up.
- Level is a dropdown. Money got its own box. Ability base and bonuses became one Base score.
- The barbarian's Rage tracker was removed, since only one class used it.
- Script v3 fixed a flash of `#N/A` while HP updated.
- First pregens: 17 Pelgrane builds at level 1, a Jedi Monk at levels 1 and 5, and a barbarian, a rogue and a wizard at level 10 with magic items.
- The project got its CC BY-NC-SA 4.0 license.

## Template v1, 2026-12-16

Script v1. The first version, planned from a 13th Age 1E Google sheet and the 2E books.

- Tabs: Start here, Sheet, Powers, Magic items, Data. 91 named ranges.
- Later that night: Sheet became Character, an Actions tab was added, and conditions were cut to the five that change a number.

## How to add an entry

1. While you work, list each change under **Unreleased**.
2. On release, turn that list into a section named after the version and date, with the script version. Leave an empty Unreleased section on top.
3. When a release fixes a bug from `BUGS.md`, put it under Fixed and take it out of that file.
4. Use the groups Added, Changed, Removed and Fixed. Say what a player notices.
5. To check that nothing is missing, compare the old and new template with `scripts/dump_sheet.py`.
6. For a new template version, a GitHub Actions workflow publishes a [GitHub release](https://github.com/freiheit/13th-age-character-sheets/releases) when the template's new `.url` file reaches the main folder on `main`. It takes the notes from the version's section here, so merge that section first and keep the heading in the same form.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
