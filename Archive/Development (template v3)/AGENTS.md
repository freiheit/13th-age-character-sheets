# AGENTS.md

A Google Sheets character sheet for 13th Age 2nd Edition: formulas, plus one Apps Script file. This folder documents it and holds the code. **The live template is the master**; it is not generated from anything here. Where a file and the sheet disagree, the sheet is right.

## Read first

| Before you | Read |
|---|---|
| change a formula, a named range or the script | `Spec-v3.md` |
| change colors, fonts, layout or wording | `Design-system.md`, `design-tokens.json` |
| fix or report a bug | `BUGS.md` |
| add or drop a feature | `Requirements.md`, including "Decided against" |
| look for one formula, dropdown or conditional format | `Template-v3-dump.txt` (search it, it's long) |
| build tabs from a file, or replace tabs in a live sheet | `How-it-was-built.md` |

`Code-v8.gs` is the current script. The other `Code-v*.gs`, `Spec-v1-original.md` and most of `scripts/` are history; only `scripts/dump_sheet.py` is for daily use.

## Commands

Run from this folder. Needs Node.js 16+ and Python 3 with `openpyxl`.

```
node simulator/count-calls.js [Code.gs]          # what each click reads and writes
node simulator/reproduce-bugs.js [Code.gs]       # shows the bugs in BUGS.md
python3 scripts/dump_sheet.py sheet.xlsx > a.txt # text version of a download, for diff
python3 scripts/dump_sheet.py --self-check
```

The simulator prints results and never fails, so read its output. It doesn't recalculate formulas.

## Rules

- **Work in a copy.** File > Make a copy brings the script along. Released versions stay as they are: small changes make v3.1, new features or any script change make v4.
- **Look for hand edits** before you write to a sheet someone uses.
- **Named ranges are the interface** between the sheet and the script. Address cells by name in both. When you move a cell, move its name.
- **The sheet shows what to roll and the average.** Rolling and the escalation die belong to the table.
- **Build for any class.** Ki is one example of a counter, not a special case.
- **2E rules win.** Check numbers in the 2E books or the 2E SRD; 13thagesrd.com covers 1E.
- **Keep book text out of this folder**: no rules text, item descriptions or book extracts. Give a name and a page number. `(rules text left out)` in the old scripts marks where some was removed on purpose.
- **Keep the license and credits** (CC BY-NC-SA 4.0). The 13th Age Community Use permission is personal to freiheit, so your own version needs its own notice. See `!README.md`.

## Traps

- `HP_FORMULA` in the script must equal the formula in `HP_CUR`.
- Current HP is calculated from damage taken (`HP_DMG`). Write to `HP_DMG`.
- A message from the script must not start with `+` or `-`: Sheets would read it as a formula.
- `onEdit` is a simple trigger. It can't open dialogs or use services that need permission, and it runs only for edits made by a person, not through the API.
- Conditions sit in strips of 5 columns and bonuses in strips of 9 (`COND_STEP`, `MOD_STEP`).

## Done means

1. The four checks under "Checking a change" in `Spec-v3.md` pass.
2. A `dump_sheet.py` diff of before and after shows only what you meant to change.
3. A changed script has a new version and date in its header and is saved as `Code-vN.gs`.
4. `CHANGELOG.md` has an entry for what changed, a fixed bug is gone from `BUGS.md` and a new one is in it, and `Spec-v3.md` and `!README.md` match the new state.
5. If you couldn't click the tick boxes in Google yourself, say so and list what a person should try.

---

Licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. Unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
