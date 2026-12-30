# Brief: rearranging the top of the Battle tab

Written 2026-12-22 for the redesign that became template v3. Three layouts were tried and the best parts of two were combined. The result is described in `Spec-v3.md` (in *Archive/Template v3/Development*).

During a fight the player looks at one tab, Battle. Its top part holds everything you change in a fight. Under it is a long list of what the character can do. This brief covers the top part only.

## What had to change

- Too much was squeezed into six rows. More visual separation was needed, and the list below can be filtered, so the top could afford more height.
- `-dmg / +heal` should be two entries, so nobody has to type `+` or `-`. Both still accept `=10` to set an exact value.
- There was no way to rally with a rolled amount of healing.
- "Spend recovery only" needed a way to adjust the amount.
- "New bonus from" works for conditions too, and should say so.
- The tab must stay 50 units wide for a small laptop.

## The pieces

| Piece | What it does |
|---|---|
| Name and message | Who you are, and one line saying what just happened and what to do next |
| HP | The number read most often |
| Damage, Heal | Type a number and press Enter: HP changes and the cell empties itself |
| Temp HP | Typed over by hand |
| State | "Staggered at 132" over OK, Staggered, Down or Dead |
| Skulls | Failed death saves |
| Defenses, initiative, disengage | Read only |
| Up to three counters | Class resources such as Ki. Unused ones are blank |
| Start battle, My turn, End battle | My turn is ticked and unticked every round, the others once a fight |
| Recoveries and the roll | Shows the average until you type what you rolled |
| Recovery, Rally | Spend a recovery and heal the amount shown |
| Spend one | Spend a recovery without healing |
| Death save made or failed | Gray above 0 HP |
| Eleven conditions | Red when ticked |
| Ongoing damage | Amount, type and save |
| New bonus or condition | One sentence: from, amount, to, until, then Add it |
| Ten bonus boxes | One for each bonus or timed condition |
| List heads and filter | The last row before the list |

## Limits set by Google Sheets

- One grid, 50 units of 20 px. Row heights are shared by the whole row.
- Frozen rows are always rows 1 to N.
- Nothing can appear, disappear or move while playing. A piece can only change color, or blank out by matching its background.
- No shadows, rounded corners, icons or borders that change.
- Height is scarce: a small laptop shows about 560 px of a tab. Whatever is frozen is gone from the list for the whole fight.

## Situations to try a layout against

1. Start a battle, tick My turn, untick it at the end of the turn.
2. A hit for 23. An ally heals you for 14. The GM says "set yourself to 60".
3. Rally with 83 rolled on the dice.
4. After the fight, two recoveries at the average.
5. An enemy dazes you, save ends (11+). You make the save two turns later.
6. An ally gives +2 to all attacks until the end of the battle.
7. Ongoing 10 fire damage starts, then you save.
8. You drop to -6: read what to do, fail one death save, make the next.
9. "What's your PD?"
10. Spend 1 ki, find a quick action in the list, tick it used.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
