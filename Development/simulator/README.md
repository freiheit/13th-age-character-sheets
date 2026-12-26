# Tests for Code.gs

Runs the sheet's script in Node.js against a stand-in for Google Sheets.

| File | What it does |
|---|---|
| `test.js` | The tests: costs, use boxes, HP, bonuses, conditions, End battle, Full heal-up, and how often each click recalculates |
| `sheet.js` | The stand-in sheet, with helpers such as `edit`, `power` and `bonus` |
| `fixture.json` | The template's cells that the script uses, with the condition rules text left out |
| `make-fixture.py` | Builds `fixture.json` again from an .xlsx download of the template |

## Run it

Needs Node.js 20 or later. From the folder above:

```
node --test simulator/test.js
```

It tests the newest `Code-vN.gs` there. For another file: `CODE=path/to/Code.gs node --test simulator/test.js`.

A test marked `todo` shows a known bug from `BUGS.md`, and doesn't count as a failure.

## When you change something

- **The script:** add or update a test for it. For a bug, write the test first and see it fail.
- **The template's cells or names:** download it as .xlsx, run `pip install openpyxl`, then `python3 simulator/make-fixture.py template.xlsx`.

## Limits

- Only a few formulas are recalculated: which bonuses are on, max HP with its bonuses, and which rows are in the Battle list. Other cells keep the values they had when the template was downloaded.
- The tests count recalculations. Nothing here measures time.
- Always finish with a real fight in a copy of the sheet.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
