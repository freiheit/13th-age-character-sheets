# Development files

How the 13th Age 2E character sheet was designed and scripted, for anyone who wants to clone it and take it their own way. To just play, you don't need any of this: copy the template in the folder above.

## What's here

| File | What it is |
|---|---|
| `CHANGELOG.md` | What changed in each version |
| `BUGS.md` | Known bugs that aren't fixed yet, and how to work around them |
| `TODO.md` | Improvements that aren't bugs |
| `How-it-was-built.md` | How to recreate the sheet: steps, the Data tab's layout, and what went wrong along the way |
| `AGENTS.md` | Short instructions for AI coding assistants that work on the sheet |
| `Requirements.md` | What the sheet has to do, and the design decisions behind it |
| `Spec-v5.1.md` | How the current template works: tabs, calculations, named ranges, script |
| `Design-system.md`, `design-tokens.json` | Colors, text sizes, grid and wording rules |
| `Code-v10.gs` | **The current script**, the one in templates v5 and v5.1 |
| `Template-v5.1-dump.txt` | Template v5.1 as text: formulas, named ranges, dropdowns, conditional formats, sizes |
| `scripts/` | `dump_sheet.py` turns a downloaded sheet into text, so you can compare two versions. It made `Template-v5.1-dump.txt` |
| `simulator/` | Tests for the script. They run on your computer, without Google. See the README in it |
| `History/` | Earlier scripts, the first spec and the old build scripts (below) |

**In `History/`:**

| File | What it is |
|---|---|
| `Code-v1.gs` to `Code-v9.3.gs` | Earlier scripts |
| `Spec-v1-original.md` | The first spec. Much of it has changed since |
| `Battle-tab-brief.md` | The brief used to redesign the top of the Battle tab |
| `v1-gen.py` | Built template v1. Runs, and writes Google Sheets API requests |
| `v3-draft-build3.py`, `lay.py` | Built the first draft of v3. Doesn't run any more: four of its input files are missing |
| `v3-draft-test_script.js` | Tests for script v4. They fail on the scripts here, but the approach is reusable |

Specs and dumps of retired templates are in *Archive*, in the folder of their template version.

## Script versions

| Version | Date | For | What changed |
|---|---|---|---|
| 1 | 2026-12-16 | Template v1 | First script: action boxes and the ±HP cell |
| 2 | 2026-12-17 | Template v2 | Current HP became a formula. *No copy kept* |
| 3 | 2026-12-17 | Template v2 | Fixed a flash of #N/A while HP updated. The file has no version line |
| 4 | 2026-12-21 | Template v3, first draft | Rewritten for the Battle tab. *No copy kept* |
| 5 | 2026-12-22 | Template v3, draft | Separate Powers tab, bonuses linked to powers |
| 6 | 2026-12-22 | Template v3, draft | Separate Damage and Heal cells, rolled healing, timed conditions |
| 7 | 2026-12-22 | Template v3, draft | Ki and similar counters, on-hit rows, attack cycles. *No copy kept* |
| 8 | 2026-12-22 | Template v3 | A result row no longer counts its attack twice |
| 9 | 2026-12-25 | Draft of template v4 | Refuses powers you can't pay for, keeps use boxes by their power, fewer recalculations. First version with tests. *No copy kept*, never released |
| 9.1 | 2026-12-25 | Draft of template v4 | Notes its version when the sheet is opened, for Start here. *No copy kept*, never released |
| 9.2 | 2026-12-25 | Draft of template v4 | Start battle shows its message sooner. *No copy kept*, never released |
| 9.3 | 2026-12-25 | Template v4 | Much faster clicks: finds cells through `NAME_MAP` and reads a tab at a time |
| 10 | 2026-12-26 | **Templates v5 and v5.1** | Damage and Heal take `15/2` and `12+5`. Rounds damage down and healing up. Fixes for timed bonuses, death, End battle and quick clicks |

A script only works with the template it was written for, because it finds cells by their named ranges.

## Make your own version

1. Open template v5.1 and choose **File > Make a copy**. The script comes along.
2. Read `Spec-v5.1.md`, then open **Extensions > Apps Script** in your copy to change the script.
3. Bump the version and date at the top of the script (the comment and `SCRIPT_VERSION`), and the number under Script setup on Start here, each time you change it.
4. Share what you make under the same license, credit this sheet, and keep the Pelgrane Press notice.
5. This sheet uses 13th Age names under the 13th Age Community Use Policy (linked below). That permission is personal to freiheit and doesn't pass on with the CC license. If you publish your own version, follow the policy yourself: keep it free, include the notice with your project's name in it, and tell Pelgrane Press or Fire Opal Media about it.

## What's left out

- **Rulebook material.** No Pelgrane PDFs, pregen sheets or text extracted from the books. You need your own copies: [13th Age 2E](https://pelgranepress.com/13th-age-second-edition/) and [13 True Ways](https://pelgranepress.com/product/13-true-ways/). The rules of the nine core classes are also in the free [13th Age 2E SRD](https://pelgranepress.com/files/13th_Age/13th_Age_2e_System_Reference_Document_V2_0_Letter.pdf), which comes under the Open Game License.
- **Rules text in the old scripts.** Descriptions of conditions, potions and class features are replaced by "(rules text left out)". So are the contents of the Data tab and long texts in `Template-v5.1-dump.txt`. The template itself has them.
- **Files that no longer exist**: scripts v2, v4 and v7, the final set of script tests, and the program that filled in the pregens.

---

This character sheet project uses trademarks and/or copyrights owned by Fire Opal Media Inc., which are used under the Fire Opal Media Inc., [13th Age Community Use Policy](https://pelgranepress.com/2020/11/09/13th-age-community-use-policy/). We are expressly prohibited from charging you to use or access this content. This character sheet project is not published, endorsed, or specifically approved by Fire Opal Media.

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
