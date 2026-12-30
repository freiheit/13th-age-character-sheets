# Simulator for Code.gs v8

Runs the sheet's script in Node.js against a stand-in for Google Sheets. It was written to audit v8, not as a finished test suite.

| File | What it does |
|---|---|
| `count-calls.js` | Counts reads, writes and likely recalculations for common clicks. "v8" is the released script, "new" is an unreleased experiment |
| `reproduce-bugs.js` | Shows known v8 problems with counters and with a blank Lasts |
| `fixture.json` | The template's cells that the script uses, with the condition rules text left out |
| `make-fixture.py` | Builds `fixture.json` again from an .xlsx download of the template |

## Run it

Needs Node.js 16 or later, and `Code-v8.gs` in the folder above.

```
node count-calls.js
node reproduce-bugs.js
```

To use another script file, add its path: `node reproduce-bugs.js path/to/Code.gs`. `count-calls.js` edits the v8 text to make its experiment, so it stops with an error if a later script has changed those lines.

To rebuild the fixture: download the template as .xlsx, run `pip install openpyxl`, then `python3 make-fixture.py template.xlsx`.

## Limits

- Formulas are not recalculated. Cells keep the values they had when the template was downloaded.
- "recalcs" is an estimate: a read or flush that follows a write counts as one. Nothing here measures time.
- The scripts print results. They don't pass or fail.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
