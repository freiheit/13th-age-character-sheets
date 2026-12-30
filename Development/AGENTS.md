# AGENTS.md

A Google Sheets character sheet for 13th Age 2nd Edition: formulas, plus one Apps Script file. This folder documents it and holds the code. **The live template is the master**; it is not generated from anything here. Where a file and the sheet disagree, the sheet is right.

## Read first

| Before you | Read |
|---|---|
| change a formula, a named range or the script | `Spec-v5.1.md` |
| change colors, fonts, layout or wording | `Design-system.md`, `design-tokens.json` |
| fix or report a bug, or look for something to improve | `BUGS.md`, `TODO.md` |
| add or drop a feature | `Requirements.md`, including "Decided against" |
| look for one formula, dropdown or conditional format | `Template-v5.1-dump.txt` (search it, it's long) |
| build tabs from a file, or replace tabs in a live sheet | `How-it-was-built.md` |

`Code-v10.gs` is the current script. Everything in `History/` is old: earlier scripts, the first spec and the old build scripts.

## Commands

Run from this folder. Needs Node.js 20+ and Python 3 with `openpyxl`.

```
node --test simulator/test.js                    # tests the newest Code-vN.gs
CODE=path/to/Code.gs node --test simulator/test.js
python3 scripts/dump_sheet.py sheet.xlsx > a.txt # text version of a download, for diff
python3 scripts/dump_sheet.py --self-check
```

The tests run the script against a stand-in for Google Sheets that recalculates only a few formulas, so they can't catch a mistake in the sheet's own formulas.

## Rules

- **Every script change adds or updates its tests** in `simulator/test.js`. For a bug, write the test first and see it fail. All tests must pass before a release.
- **Work in a copy.** File > Make a copy brings the script along. Released versions stay as they are: small changes make v5.2, new features or any script change make v6.
- **Look for hand edits** before you write to a sheet someone uses.
- **Named ranges are the interface** between the sheet and the script. Address cells by name in both. When you move a cell, move its name. A name the script uses also needs a row in `NAME_MAP` (Calculations).
- **The sheet shows what to roll and the average.** Rolling and the escalation die belong to the table.
- **Build for any class.** Ki is one example of a counter, not a special case.
- **2E rules win.** Check numbers in the 2E books or the 2E SRD; 13thagesrd.com covers 1E.
- **Keep book text out of this folder**: no rules text, item descriptions or book extracts. Give a name and a page number. `(rules text left out)` in the old scripts marks where some was removed on purpose.
- **Keep the license and credits** (CC BY-NC-SA 4.0). The 13th Age Community Use permission is personal to freiheit, so your own version needs its own notice. See `README.md`.

## Traps

- Asking Google for one named range takes about 0.16 seconds, so the script never does that in a loop. Use the `Book` class.
- A read after a write makes Google recalculate the whole sheet. Read first, then write. The tests set a limit for each click.
- Usage is counted in `POW_GREEN`, `POW_BOXES`, `ITEM_GREEN` and `ITEM_BOXES`. Use those names instead of reading the Usage text again.
- Current HP is calculated from damage taken (`HP_DMG`). Write to `HP_DMG`.
- Damage and Heal are plain text cells, so `12/2` isn't read as a date. The script reads them with `total`, and the `HP_SHOWN` formula has to follow the same rules.
- A message from the script must not start with `+` or `-`: Sheets would read it as a formula.
- `onEdit` is a simple trigger. It can't open dialogs or use services that need permission, and it runs only for edits made by a person, not through the API.
- Conditions sit in strips of 5 columns and bonuses in strips of 9 (`COND_STEP`, `MOD_STEP`).

## Done means

1. The checks under "Checking a change" in `Spec-v5.1.md` pass.
2. A `dump_sheet.py` diff of before and after shows only what you meant to change.
3. A changed script has a new version in its header, in `SCRIPT_VERSION` and in `SCRIPT_NEEDED` on Start here, a new date in its header, and is saved as `Code-vN.gs`. The script it replaces moves to `History/`.
4. `CHANGELOG.md` has an entry for what changed, a fixed bug is gone from `BUGS.md` and a new one is in it, and `Spec-v5.1.md` and `README.md` match the new state.
5. If you couldn't click the tick boxes in Google yourself, say so and list what a person should try.
6. A new template version has a GitHub release. A workflow publishes it (last section of `CHANGELOG.md`).

---

Licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. Unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
