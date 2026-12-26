# "13th Age" design system

A copy, taken 2026-12-24, of the design system the sheet follows for looks and wording. The machine-readable values are in `design-tokens.json`. File paths such as `components/bundle.css` refer to the original, which also has web previews that are not copied here.

An unofficial character sheet for 13th Age 2nd Edition that does the arithmetic and tracks what you have used. It lives in Google Sheets, so everything here can be built from merged cells, tick boxes, dropdowns and conditional formatting. Use the same rules for anything that sits beside it: a web page, a handout, a bot's help text.

Color tells the player what to do with a cell. That rule comes before every other choice in this system.

## The color rule

| Fill | What it says | Typical cells |
|---|---|---|
| `yellow` | Fill this in while building the character | Name, scores, gear, power text, notes |
| `orange` | Tick or type it. The sheet works it out and it clears itself after a few seconds | Damage, Heal, Start battle, Rally, a potion, a power that costs 1 Ki |
| `green` | Set or count it in play. It stays as you left it | Temp HP, recoveries, conditions, use boxes |
| `blue` | Read this first | HP, defenses, modifiers, skill checks |
| `white` | The sheet works it out. Don't type here | Tier, score, damage bonus |
| `red` | Warning | Staggered, a ticked condition, no recoveries left |

- Ask "who changes this, and when?" to pick the fill. Never pick it because a tab looks plain.
- Something that is on gets a stronger shade of its own color: `green` becomes `green-on`, with bold text.
- `purple` belongs to use boxes that come back only at a full heal-up. `green` boxes come back after each battle.
- `turn` appears only while it is the player's turn. `filter` appears only while Show in list hides rows. `alarm` appears only at Down or Dead.
- Never let color be the only signal. A used-up power is grayed and struck through, a warning cell also says Staggered, a changed defense carries an arrow (AC ▲2).
- Keep `line` and `stripe` meaningless. They help the eye follow a row and nothing more.

## Text and contrast

- Set text in `ink` on every light fill, and in `white` on `ink`, `band`, `group` and `alarm`.
- Every text pair named in the token notes reaches 4.5:1. Check any new pair before using it.
- `off-ink` sits just above that floor, closest on `orange` at 4.7:1. Don't lighten it.
- `green-line` on `green` is just under 3:1, so a green cell needs its fill as well as its edge.
- There is one theme. The sheet has no dark mode; don't invent one from these values.

## Type

Metamorphous for tab titles, in bold, and section bands, in regular. Verdana for cells that hold a number or a roll. Arial for everything else. Metamorphous echoes the lettering of the 13th Age books. In Sheets, add it from More fonts in the font menu. Verdana has large, open digits that are all one width, and it comes with Windows, macOS and iPadOS. Arial, or a close match, shows up on every device.

Sizes are points in Sheets and pixels on the web: 9pt is 12px, 10pt is 13.333px, 11pt is 14.667px, 12pt is 16px, 14pt is 18.667px, 16pt is 21.333px. Tick boxes are 14pt, and 15pt on `orange`.

- Write in `text-body`. Use `text-strong` for names in a list and `group` headings.
- Set a tab's name in `text-title`, or `text-name` for the character who titles Battle. Set a section band's name in `text-band`.
- Nothing else uses Metamorphous, `group` headings and column heads included: its strokes are too thin below 11pt, and its digits sit unevenly.
- Label with `text-label`: small and bold, sentence case, on `label`.
- Set a cell in Verdana when its whole value is a number, a modifier or a roll: 160, +9, x1, d20+18. Use `text-number`, or `text-number-plain` where it isn't a key number. A Google Sheets cell keeps one font, so go by what the cell is for: an amount stays in Verdana while it shows "e.g. +2" or "avg 96".
- Anything else with words in it stays in Arial, and so do labels and page references: Recharge 11+, 10 of 10, Roll 10d8+51, HH 294, and "+1 to hit, 1d8+4" under Comes to. Verdana is about a quarter wider, so check the fit before you use it in a narrow cell.
- Leave hidden helper columns, Data and Calculations in Arial, numbers included: players don't read them.
- Type Damage, Heal and Temp HP in `text-entry`. Save `text-stat` for the Battle bar. It is what a player finds from across the table.
- Put help in `text-small` and `muted`. Nothing is smaller than 9pt.
- Emphasis is weight. No italics, capitals for effect, or fourth typeface.

## Grid

- Build on 20px columns (`unit`) with a 6px `gutter` on the left. A tab is 50 units, 1006px, so a small laptop shows it without sideways scrolling. Powers is the exception: fewer, wider columns with the same total.
- Merge across whole units. Each field takes as many units as its longest real value needs.
- Wrap text, except in a field with a few set choices that you can tell apart by how they start, such as Adventurer, Champion and Epic. Cut those off instead (clip): "Adventure" reads better than "Adventure" over "r". Keep wrapping where the end matters, as in Recharge 11+ and Recharge 16+.
- Height is scarce: a small laptop shows about 560px of a tab. Put a label on top of its value, keep rows at the `row-…` heights, and separate sections with one `spacer`.
- Freeze what every round needs, and no more. On Battle that is the message, HP, healing, defenses and counters, about 175px. Conditions, bonuses and the list scroll.
- Corners are square and there are no shadows. Cells get an `edge-thin` border; things that act when touched get `edge-medium`.
- Turn gridlines off, except on Start here and Data.

## Tabs

Order the tabs the way a character is built and then played: Start here, Character, Items, Powers, Battle, Arc and level, Data, Calculations. Each uses its `tab-…` color. Everything needed in a fight is on Battle.

A tab's color hints at what you do there: yellow Character to fill in, orange Battle to act, purple Arc and level for the full heal-up. Items and Powers have colors only to tell them apart. Use the strong `tab-…` values on tabs and the pale fills in cells, never the other way around.

## Words

Write the way a friend at the table would explain it. Short sentences, "you" for the player, "the sheet" for the software.

- Start with the action: "Tick this first." "Fill in the next empty row, then tick Attuned."
- Say what will happen, not how it works: "The box empties itself."
- Use 2nd Edition terms: kin, arc, full heal-up, quick rest, staggered, Skulls, escalation die.
- Sentence case everywhere, headings and buttons included.
- Show a real example instead of describing a format: "Type a number, or =60 to set HP to 60."
- Say what is left to do: "2 of 5 done", "8 of 8 points", "1 left".
- Put the label's limit in the label: "HP / 264", "Skulls / 5".
- Shorten only what players already shorten: AC, PD, MD, HP, Std, Int. Cite pages as HH 294 or GMG 171.
- No emoji, exclamation marks or in-world flavor. The player brings the flavor.

The sheet never rolls dice. Show the roll and its average, and leave the escalation die to the player: a roll is d20+18, with nothing after it.

## Icons and logo

There is no logo and no icon set. Set the name in plain Arial bold. The only marks are the tick box, the arrows ▲ and ▼ for a number that bonuses have changed, and the small black corner Google Sheets puts on a cell with a hover note.

Don't use Pelgrane Press logos or art. Credit the rules this way: "Rules: 13th Age 2E Heroes' Handbook and Gamemaster's Guide, with extra classes from 13 True Ways (Pelgrane Press). Unofficial fan-made sheet." The sheet's design, formulas and scripts are CC BY-NC-SA 4.0; 13th Age content belongs to Pelgrane Press.

Every shared sheet and README also carries this notice, word for word except for the project's name:

> This character sheet uses trademarks and/or copyrights owned by Fire Opal Media Inc., which are used under the Fire Opal Media Inc., [13th Age Community Use Policy](https://pelgranepress.com/2020/11/09/13th-age-community-use-policy/). We are expressly prohibited from charging you to use or access this content. This character sheet is not published, endorsed, or specifically approved by Fire Opal Media.

Wherever a sheet or page lists rules links, include the free [13th Age 2E SRD](https://pelgranepress.com/files/13th_Age/13th_Age_2e_System_Reference_Document_V2_0_Letter.pdf) with the 2E books. Always say which edition an SRD is for: 13thagesrd.com is the "13th Age 1E SRD". Link to the SRD, but don't copy its text into a sheet: it comes under the Open Game License, which has its own notice.

## Building with it

- In Google Sheets, take hex values, point sizes and row heights from the tokens. Each component's notes give the conditional formatting it needs.
- On the web, load `components/bundle.css` after the tokens. Wrap cells in `.sheet`, set `--n` to the number of units, give each `.cell` a `--w` in units and an `--h` row height, and add one fill class such as `yellow`. There is no script.

## Color values

| Token | Value | Use |
|---|---|---|
| `ink` | #1f1f1f | All body text, on every light fill in the system. Also the fill of the tab title block. |
| `muted` | #50555a | Help text and page references on `white` and `stripe`; the outline of set-up tick boxes on `yellow`. |
| `white` | #ffffff | Worked-out cells: the sheet fills these in, nobody types here. Text on `ink`, `band`, `group` and `alarm`. |
| `band` | #434343 | Section bands and the column heads of the lists on Powers and Battle. Text on it is `white`. |
| `group` | #5b6167 | Heading rows inside a long list, and the headings of the cards and blocks on Battle, one step lighter than `band`. Name in `white`, source note in `label`. |
| `label` | #e1e4e8 | Column heads and field labels, with `ink` text. Also the quiet text on `group`. |
| `line` | #c9cdd2 | Thin border on every cell. Decorative (1.6:1 on `white`): never the only sign that a cell is editable. |
| `stripe` | #f1f3f5 | Every other row of the Battle list, to help the eye follow a row. Means nothing by itself. |
| `yellow` | #fff1cc | You fill this in while building the character: build, gear, notes. Changes rarely. `ink` text. |
| `green` | #e6f4ea | You toggle or count this during a battle or arc, and it stays as you set it. `ink` text, `green-ink` tick boxes. |
| `green-on` | #cfe9d6 | The same cell while it is on: a ticked bonus, temp HP above 0, an effect running now. Always with bold text. |
| `green-ink` | #2b5f1a | Tick box outline and tick on `green` and `purple`. |
| `green-line` | #7a9c80 | Edge of green cells that hold a number or choice, on `white`. Just under 3:1 against `green`, so keep the fill too. |
| `orange` | #fce5cd | You tick or type this, the sheet works it out, and it clears itself: damage, action boxes, one-use items. `ink` text. |
| `orange-ink` | #8f4700 | Tick box and 2px edge on `orange`; the words `Roll` and `1 left` when a row needs a roll now. |
| `blue` | #e8f0fe | The most important numbers to read, and the message line on Items. Read-only. `ink` text, bold. |
| `purple` | #ede7f6 | Use boxes that come back only at a full heal-up. `green` ones come back after each battle. |
| `red` | #f9d2cf | Warning: staggered, a ticked condition, ongoing damage, Skulls above 0, no recoveries left. `red-ink` text, bold. |
| `red-ink` | #8c0d0d | Text and tick box on `red`. |
| `alarm` | {red-ink} | Fill for Down and Dead only, with bold `white` text. The one solid red in the system. |
| `turn` | #93c47d | It is your turn: the message line and the My turn box. `ink` text, bold. Nothing else uses it. |
| `filter` | #ffe08a | The Show in list picker while it hides rows, so a short list is never mistaken for the whole one. `ink` text, bold. |
| `off` | #f3f3f3 | An action that does nothing right now, such as death saves above 0 HP. `off-ink` text. |
| `off-ink` | #666666 | Text of anything used up or not available, on `off`, `white` and `stripe`, and the sample text in an empty `green` entry. Used-up names are also struck through. |
| `tab-character` | #fbc02d | Sheet tab color for Character, where you fill yourself in. The strong version of `yellow`. |
| `tab-items` | #1565c0 | Sheet tab color for Items. It only tells the tab apart; it does not mean what `blue` means in a cell. |
| `tab-powers` | #00838f | Sheet tab color for Powers. Teal means nothing elsewhere in the system. |
| `tab-battle` | #c75300 | Sheet tab color for Battle, where you act. The strong version of `orange`. |
| `tab-arc` | #6a1b9a | Sheet tab color for Arc and level, where you tick Full heal-up. The strong version of `purple`. |
| `tab-system` | #9e9e9e | Sheet tab color for Data and Calculations, which players leave alone. |

## Component notes

### ActionBox

A tick box with a label that makes the sheet do something. This system's button.

Provide a short verb phrase and, where there is one, the amount with its unit: "Recovery +96 HP".

- The box has a medium `orange-ink` edge. The label beside it is `orange` with `text-label`.
- Say the result in the label when it has a number, and keep it current. Once a roll of 83 is typed over the average, "Recovery +96 HP" becomes "Recovery +83 HP".
- When it can't be used, turn both cells `off` and keep the label, so nothing shifts.
- After it has worked, say so in place: "Start battle" becomes "Battle started".
- My turn is the one that stays on. It is `green` when off and `turn` when on, and its label changes to "My turn: untick to end".
- Make the row `row-stat` tall when a label may need two lines: "Rally +96 HP, on 11+". Don't shorten it until it's unclear.
- Say what the tick did in the title row's message.

### BattleBar

The top of the Battle tab, assembled from the other components: a part that stays in view and a part that scrolls away with the list.

Provide the character's live state. Nothing here is set up on this tab.

Always in view, 176px, as cards in three columns of 20, 14 and 14 units:

1. TitleRow, with Start battle, End battle and My turn. Next to it, the defenses and disengage.
2. Hit points: HP, Damage, Heal, Temp HP and the state, then Skulls and the death saves.
3. Healing: Recoveries and the healing roll, then Recovery and Rally, by average or by roll, and "Spend one, no/roll healing".
4. Initiative and class counters, then the picker that filters the list.

Scrolls away with the list, one block for each job, its name on the left:

5. ConditionRow, with ongoing damage at its right end.
6. SentenceEntry for a new bonus or condition.
7. BonusRow.
8. The BattleList header.

- Keep in view what a round needs: what to do next, HP and what changes it, defenses, counters. Let the rest scroll, because every fixed pixel is gone from the list for the whole fight.
- Keep the fixed part under about 180px. A small laptop shows about 560px of a tab, a low window 440px.
- Head each card and block on `group` (see SectionBand). Put one empty `unit` between cards and one `spacer` between rows of them.
- Never move a cell between states. Gray it out, or leave its place empty.

### BattleList

Everything the character can do in a fight, one row each, grouped and never typed here.

Provide type, name, use boxes, usage, roll, what it does and page. Rows come from Character, Items and Powers.

- Header on `band`. It scrolls away with the list, because HP and healing need the fixed space more. Group rows on `group`, with the source in `label` ("From the Powers tab").
- Name in `text-strong`, roll in `text-number` with damage on a second line: d20+18 over 10d6+50. Type and usage in `text-small`.
- What an attack can lead to goes right under it, one row each. Type says when (On hit, On miss, Even hit), and the name starts with ↳.
- Alternate `white` and `stripe`. No borders.

| State | Look |
|---|---|
| Ready | `ink` |
| Used up, or not enough points for it | Whole row `off-ink`, name struck through |
| On now | Type, name and usage on `green-on`, usage says On now |
| Needs a recharge roll | Usage on `orange` in `orange-ink`, says Roll 11+ |

The box says what a tick does:

| Box | What it's for |
|---|---|
| `green` | A use that comes back after each battle |
| `purple` | A use that comes back at a full heal-up |
| `orange` | Clears itself: a one-use item, a power that costs points ("1 Ki, 5 left"), a monk's attack, or anything that switches on the bonus with its name |
| `off` | Not enough points left to pay for it |

- Show no box where there is nothing to track.
- Keep used-up rows in place. Players look for a power where it was last time.
- The picker, Show in list, sits in the part of BattleBar that stays in view. While it hides rows, it turns `filter`.
- Leave empty cells empty: no dashes or zeros.

### BonusRow

Bonuses and timed conditions the player switches on and off in a fight, described by what they do first.

Provide the effect, how long it lasts and the name: "+2 defenses, until I'm hit: Halo".

- Five to a row, 9 units each, in two rows. Ten in all, the same ten as on the Character tab.
- Make the rows `row-stat` tall, so a name can wrap to a second line.
- Off is `green`; on is `green-on` and bold.
- An unused place is plain `white` with nothing in it.
- A condition with an end gets a box too: "Dazed, save 11+: Hag". Unticking it ends the condition.
- A bonus without a number is a reminder. It shows how long it lasts and its name: "until my turn: Moon in Storming Sky".
- Put the effect first. A very long name still gets cut off, and by then it has said what matters.

In Sheets: `=$H$16=""` hides an unused place and comes before `=$G$16`, which gives `green-on`.

### BonusTable

Where bonuses are set up: a tick box, then one row of details.

Provide name, amount, what it applies to, how long it lasts and what kind it is.

- The On boxes are `green` with a medium `green-line` edge, because they are used in play. The rest of the row is `yellow`.
- While a bonus is on, its name turns `green-on` and bold.
- Bonuses that always count go in a second table with the word On in place of a tick box.
- Pick from a dropdown for Applies to, Lasts and Kind. The stacking rules depend on them.
- Say how bonuses stack under the table.

In Sheets: `=$B33=TRUE` over the box and the name.

### Cell

The basic unit: a merged run of grid columns whose fill says who changes it and when.

Provide the value, a width in units, and one fill.

- Pick the fill from the color rule. One cell has one fill.
- Center short values and numbers. Left-align names and sentences.
- Pick from a dropdown wherever there is a fixed list, and keep the fill of whoever changes it.
- Leave `white` cells for formulas. An empty white cell looks like "don't type here", which is right only if that is true.

In Sheets: border every cell in `line`. Use `green-line` on `green` cells that hold a number or choice, and a medium `orange-ink` edge on `orange`.

On the web: `.cell` plus `yellow`, `orange`, `green`, `green on`, `blue`, `red`, `alarm` or `off`. Add `mid` to center, `soft` for a gray edge.

### ConditionRow

All eleven conditions, always in the same place, red when they apply.

Provide nothing: the list is fixed by the rules.

- Six in the first row, five in the second. Each is a tick box and its name, 5 units wide, in `text-small`, in a `row` tall enough to hit mid-fight.
- Untouched ones are `green`. A ticked one turns `red`, bold, in `red-ink`.
- Keep the order fixed. Players learn the position.
- Apply the penalty to the numbers above it, and let the arrows there show it.
- A condition added with SentenceEntry ticks its box here, and unticks it when its time is up.
- Ongoing damage sits at the right end: amount, type and save. It is `green` with sample words until it has an amount, then `red`.

In Sheets: one rule for each condition, such as `=$G$10` over its box and its name.

### Field

A small label on top of its value. The building block for names, choices and key numbers.

Provide the label, the value, its width and its fill.

- Label in `text-label` on `label`, `row-label` tall. Value under it, `row-value` tall.
- Left-align the pair for text, center it for numbers and short choices.
- Set a row of fields edge to edge, so labels line up as one strip.
- Key numbers are `blue` and `text-number`. Numbers nobody looks up in play stay `white`.
- For the larger version in the Battle bar, use Stat.

### HelpNote

Help next to the thing it explains, in two strengths: always visible, or on hover.

Provide one to three short sentences.

- Under a table: `text-small` in `muted`, as wide as the table. For what most people need once.
- Hover note: on a column head, marked by the black corner. For what a few people need, or need again.
- Lead with what to do. Then the exception, with a real case: "A monk needs three rows."
- Never put a rule that changes a number only in a hover note. Touch screens make them hard to open.
- Cite the page for a game rule: (HH 269).

### InputTable

A table that mixes what you type with what comes out of it, left to right.

Provide the columns, and for each one whether it is typed, worked out or a key number.

- Column heads in `text-label` on `label`, `row-head` tall, or two lines where the words need it.
- Row names on `label` when they are fixed, such as STR. `yellow` when the player names them.
- Run from entry to result: `yellow` base, `white` steps, `blue` for the number to use.
- Explain a column with a hover note on its head, and the whole table with one HelpNote under it.
- Leave a few empty `yellow` rows, so it is clear where the next one goes.

### SectionBand

A dark strip that names a section, with room for one short note on the right.

Provide the section name and, if it helps, a note or a running count.

- Name on the left in `text-band`, note on the right in `text-body`. Both `white` on `band`.
- Use the note for a count ("8 of 8 points") or the one thing people get wrong ("One row for each set of numbers, not one for each power").
- Make the band exactly as wide as the table under it. Side-by-side sections are one `unit` apart.
- Inside a long list use the lighter `group` row instead (see BattleList). Its name stays in `text-strong`.
- On Battle, head the cards and blocks with `group` too, and keep `band` for the list's own header. A card's heading is `row-head` tall with its note in `text-small`. A block's heading stands to its left, 5 units wide.

### SentenceEntry

Several small entries that read as one sentence, for adding something in a hurry.

Provide a label for each entry, a sample for each, and one box that finishes it.

- Order it as spoken: from (who), amount (+2), to what (AC, or a condition such as Dazed), until (how long).
- Put each label on top of its entry. Entries are `green`: nothing happens until the tick.
- End with one ActionBox, such as Add it. It switches the entry on and empties the row for the next one.
- When something is missing, keep what's there and ask for it in the title row's message: "Pick what it changes first, such as AC or Dazed, then tick Add it."
- Say it when an entry can stay empty: "For a condition, leave the amount empty."
- Show an example in `off-ink` until there is a value: "e.g. +2", "pick one".
- Start a dropdown on its most common answer, such as End of battle. Where there is none, start on "pick one", so nothing is added by accident.

### Stat

A number the player checks every round, big enough to find at a glance.

Provide the label, the current value and any limit or change to show in the label.

- Value in `text-stat`, `row-stat` tall. Words such as OK or Staggered use `text-strong`.
- Put the label on top of the number. In a row of action boxes it goes to the left: Skulls / 5.
- Put the maximum in the label: "HP / 264".
- Show the effect of bonuses in the label with an arrow: "AC ▲2". The value already includes it.
- `blue` if the sheet works it out, `green` if the player counts it, `orange` for Damage and Heal.
- Give Damage and Heal a cell each, so the player types a plain number. `=60` in either one sets HP to 60. Both empty themselves.
- The healing roll is a smaller `green` entry next to Recoveries. Its label says what to roll ("Roll 10d8+51") and it shows "avg 96" in `off-ink` until the player types a total. The cell is in Verdana either way. Once that is used, it goes back to the average.
- `red` for a warning: staggered, Skulls above 0, recoveries at 0. `alarm` only for Down and Dead. The state is always spelled out too.
- Temp HP turns `green-on` while it is above 0.

In Sheets: `=$P$7="Staggered"` gives `red`; `=OR($P$7="Down",$P$7="Dead")` gives `alarm` and must come first.

### StepList

A list of what the player still has to do, worked out for this character.

Provide the steps and which are done.

- Count progress in the heading: "2 of 5 done".
- Write each step as one instruction, with the tab it happens on: "Add it to the Powers tab."
- When a step doesn't apply, say so and tick it: "No ability increase at this level. The next is at 7th."
- A done step turns `off-ink` and is struck through. It stays in the list.
- Beside it, show what the sheet changes by itself, before and after.

### TickBox

One tick, one meaning, and the color says when it comes back.

| Fill | Box color | Meaning |
|---|---|---|
| `green` | `green-ink` | Comes back after each battle, or stays until you untick it |
| `purple` | `green-ink` | Comes back at a full heal-up |
| `orange` | `orange-ink` | Does something once, then clears itself |
| `yellow` | `muted` | Set-up: shield, Attuned, show on Battle |
| `off` | `off-ink` | Nothing to do right now |

- Give each use its own box: 1/battle + 2/arc is one green box and two purple ones.
- Show only as many boxes as there are uses. Hide the rest by matching text and fill to the row.
- Make the box 14pt, or 15pt on `orange`, and give it a full `unit` of width.
- Put a word next to it, or a column head above it.

On the web: `<input type="checkbox" class="tick">` inside a cell, with a `label` or `aria-label`. The drawing stands in for the box Google Sheets draws itself.

### TitleRow

The first row of every tab: its name on `ink`, then one line that says what to do here.

Provide the tab's name and one message.

- Set the name in `text-title`. Give it about 10 units and the message the rest.
- Let the message change with the state: how to start on an empty sheet, what just happened after a tick, what ending your turn will do.
- On Battle, the name becomes the character and level in `text-name`, and the message goes under it, tall enough for three lines. It turns `turn` green during your turn.
- Turn the message `red` when the sheet has been broken, such as a deleted row, and say how to undo it.

In Sheets: `=LEFT($H$2,9)="Your turn"` fills the message with `turn`.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
