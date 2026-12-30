# How it was built

What you need to know to make a sheet like this from scratch, or to change this one a lot. For small changes, copy the template and read `Spec-v5.1.md` instead.

## The short version

Copying the template is far easier than rebuilding it, and the copy brings the script along. No script here rebuilds the released sheet: v3 was generated once as a draft, then changed in place many times. The live template is the master.

## What you need

- Your own copies of the *Heroes' Handbook* and *Gamemaster's Guide* (2E), and *13 True Ways* for its six classes. The free [13th Age 2E SRD](https://pelgranepress.com/files/13th_Age/13th_Age_2e_System_Reference_Document_V2_0_Letter.pdf) covers the nine core classes.
- A Google account. Python 3 with `openpyxl` (and `PyYAML` for the old v3 generator). Node.js for the script simulator.
- This one was built by freiheit with Claude (Anthropic), which changed the sheets through the Google Sheets and Drive connectors. Everything it did can also be done by hand or with the Google Sheets API.

## The steps

1. **Decide what the sheet is for.** `Requirements.md` has the result, `History/Spec-v1-original.md` the first plan. The most useful early choices: never roll dice, never track the escalation die, keep a whole fight on one tab.
2. **Collect the numbers from the books.** Two separate passes pulled out the class tables, and the differences were checked against the page. The printed tables have a few misprints, so compare them with the class text too.
3. **Fill in the Data tab** (layout below).
4. **Build the layout and formulas.** Name every cell that a formula or the script uses. `Template-v5.1-dump.txt` lists all the formulas, names, dropdowns and conditional formats.
5. **Add the script.** Paste `Code-v10.gs` under Extensions > Apps Script. It finds cells only by name.
6. **Check against known characters.** Pelgrane's free [pregenerated 2E builds](https://pelgranepress.com/?s=%2213th%20Age%202e%20Pregenerated%20Character%20Builds%22) come with filled-in sheets at several levels. Differences are usually yours, but not always: a few printed numbers don't match the 2E formulas.
7. **Play with it.** The Battle tab was redesigned after three trial layouts went through the same ten tasks. `History/Battle-tab-brief.md` has the tasks.

## The Data tab

Its contents come from the books, so they aren't in this folder. They are in the template. The layout:

| Range | Table | Columns |
|---|---|---|
| A3:U23 | Classes, with the Custom row first | Name, source page, HP base, AC for no, light and heavy armor, shield AC, three attack penalties, PD and MD base, the three abilities AC picks its middle one from, recoveries, recovery die, whether a miss does damage, Skulls that kill, class resource, notes |
| A26:F36 | Levels 1 to 10 | HP multiplier, tier, ability multiplier, epic bonus, healing potions per arc |
| H26:M31 | Actions everyone has | Action, name, usage, roll, what it does, page |
| A39:E55 | Magic item slots | Bonus at each tier, and its wording with `#` for the number |
| A58:V74 | Dropdown lists | One list per column. Conditions also have their attack and defense penalty |
| X3:AB151 | Item index | Slot, name, lowest tier, usage, page |

## Building from a file

`History/v1-gen.py` and `History/v3-draft-build3.py` show two ways:

- **Google Sheets API requests** (v1). Exact, but slow to change.
- **An .xlsx made with openpyxl, uploaded to Drive as a Google Sheet** (v2 and the v3 draft). Faster to redo.

Things that went wrong with the .xlsx way:

- **Google-only functions** such as `REGEXMATCH` and `FILTER` must be wrapped the way Google exports them. See `G()` in `History/lay.py`.
- **Tick boxes** made in Excel are ignored. Add them after the upload, through the API or with Insert > Checkbox.
- **Column widths** depend on the workbook's default font. With plain Arial 10, one width unit is about 11 px. With a wrong default font, untouched cells also hide what you type in them.
- **Conditional formats** come out in a different order. Check which one wins where they overlap.

## Changing a sheet that is in use

- To keep the link and the script, copy the new tabs into the live file, turn the formulas back from text, then remove the old tabs. Check that every named range moved along.
- Look for changes other people made before you overwrite anything.
- Download the sheet as .xlsx before and after. Run `scripts/dump_sheet.py` on both and compare the results with `diff`. Only what you meant to change should differ.
- A new template version means new copies for existing characters. That's why script changes are saved for whole version numbers.

## Testing the script

Apps Script can't easily be tested inside Google, so the tests ran in Node.js against a stand-in for the spreadsheet. `simulator/test.js` has the tests for the current script. `History/v3-draft-test_script.js` is an older set. The final set of 81 tests for v8 was not kept.

The stand-in recalculates only the few formulas the script depends on within a click, and can't show how fast Google is. Always finish with a real fight in a copy, following "Checking a change" in `Spec-v5.1.md`.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
