"""Turn an .xlsx download of the sheet into plain text, so two versions can be compared with diff.

    pip install openpyxl
    python3 dump_sheet.py template.xlsx > template.txt          # everything, for your own use
    python3 dump_sheet.py template.xlsx --public > template.txt  # leaves out the Data tab's contents and long texts
    python3 dump_sheet.py --self-check

Lists named ranges, then for each tab: sizes, merged cells, dropdowns, conditional formats, formulas and texts.
A formula filled down a column is listed once, as "E4:E30", written as it stands in the first cell.
Not included: colors, fonts, borders and protected ranges. For colors and fonts see ../Design-system.md.

License: CC BY-NC-SA 4.0. Unofficial 13th Age fan project; see ../!README.md for the full notice.
"""

import re
import sys

from openpyxl import Workbook, load_workbook
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.formula import ArrayFormula

LONG = 60  # --public shortens texts longer than this
WRAPPED = re.compile(r'IFERROR\(__xludf\.DUMMYFUNCTION\(((?:"(?:[^"]|"")*"&?)+)\),')


def unwrap(formula):
    """Google exports its own functions as IFERROR(__xludf.DUMMYFUNCTION("..."),last value). Return the real formula."""
    m = WRAPPED.search(formula)
    if not m:
        return formula
    parts = re.findall(r'"((?:[^"]|"")*)"', m[1])
    return "=" + "".join(parts).replace('""', '"')


def formula_of(cell):
    """The cell's formula, "" for a cell that only holds another formula's spilled result, None for no formula."""
    v = cell.value
    if isinstance(v, ArrayFormula):
        v = v.text if v.text.startswith("=") else "=" + v.text
    elif cell.data_type != "f":
        return None
    v = unwrap(v)
    return "" if v.strip('="') == "COMPUTED_VALUE" else v


def filled_down(formulas, column):
    """Group {row: formula} into (first row, last row, formula) where each row is the one above it filled down."""
    groups = []
    for row, f in sorted(formulas.items()):
        if groups and groups[-1][1] == row - 1:
            first, _, original = groups[-1]
            if Translator(original, f"{column}{first}").translate_formula(f"{column}{row}") == f:
                groups[-1][1] = row
                continue
        groups.append([row, row, f])
    return groups


def sizes(dimensions, attribute):
    return ", ".join(
        f"{k}{'-' + get_column_letter(d.max) if getattr(d, 'max', None) and d.max != d.min else ''}={round(getattr(d, attribute), 2)}"
        for k, d in dimensions.items()
        if getattr(d, attribute)
    )


def shown(text, public):
    text = str(text).replace("\n", "\\n")
    return f"(text of {len(text)} characters)" if public and len(text) > LONG else text


def dump(wb, public=False):
    out = ["# Named ranges"]
    out += [f"{n}\t{d.attr_text.replace('$', '')}" for n, d in sorted(wb.defined_names.items())]
    for ws in wb:
        out += ["", f"# Tab: {ws.title}", f"Frozen from: {ws.freeze_panes or 'nothing'}"]
        out += [f"Column widths: {sizes(ws.column_dimensions, 'width')}", f"Row heights: {sizes(ws.row_dimensions, 'height')}"]
        out += ["", "## Merged cells", " ".join(sorted(map(str, ws.merged_cells.ranges)))]
        out += ["", "## Dropdowns and checks"]
        out += sorted(f"{v.sqref}\t{v.type}\t{v.formula1}" for v in ws.data_validations.dataValidation)
        out += ["", "## Conditional formats, first match wins"]
        rules = [(r.priority, str(c.sqref), r) for c in ws.conditional_formatting for r in c.rules]
        out += [f"{where}\t{r.type}\t{' ; '.join(r.formula)}" for _, where, r in sorted(rules, key=lambda x: x[:2])]
        formulas, texts = [], []
        spilled = set()  # Google exports some formulas as an array formula, with its results as plain numbers below it
        for c in (c for row in ws.iter_rows() for c in row if isinstance(c.value, ArrayFormula)):
            spilled |= {x.coordinate for row in ws[c.value.ref] for x in row} - {c.coordinate} if ":" in c.value.ref else set()
        for column in ws.iter_cols():
            letter, found = get_column_letter(column[0].column), {}
            for c in column:
                if c.value is None or c.coordinate in spilled:
                    continue
                f = formula_of(c)
                if f is None:
                    texts.append((c.row, c.column, f"{c.coordinate}\t{shown(c.value, public)}"))
                elif f:
                    found[c.row] = f
            for a, b, f in filled_down(found, letter):
                formulas.append(f"{letter}{a}{f':{letter}{b}' if b > a else ''}\t{f}")
        out += ["", "## Formulas", *formulas, "", "## Texts and numbers"]
        if public and ws.title == "Data":
            out.append(f"({len(texts)} cells left out: tables built from the rulebooks)")
        else:
            out += [t for *_, t in sorted(texts)]
        notes = [f"{c.coordinate}\t{shown(c.comment.text, public)}" for row in ws.iter_rows() for c in row if c.comment]
        out += ["", "## Notes", *notes]
    return "\n".join(out) + "\n"


def self_check():
    assert unwrap('=IFERROR(__xludf.DUMMYFUNCTION("JOIN("","&""",A1:A3)"),"x")') == '=JOIN(",",A1:A3)'
    assert unwrap("=SUM(A1:A2)") == "=SUM(A1:A2)"
    wb = Workbook()
    ws = wb.active
    for r in (1, 2, 3):
        ws[f"B{r}"] = f"=A{r}*$C$1"
    ws["B4"] = "=A9"
    ws["A1"] = "x" * 100
    ws["D1"], ws["D2"] = ArrayFormula("D1:D2", "=A1:A2"), 0
    text = dump(wb, public=True)
    assert "B1:B3\t=A1*$C$1\nB4\t=A9" in text and "A1\t(text of 100 characters)" in text, text
    assert "D1\t=A1:A2" in text and "D2" not in text, text
    print("self-check passed")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--self-check" in sys.argv:
        self_check()
    elif len(args) == 1:
        sys.stdout.write(dump(load_workbook(args[0]), public="--public" in sys.argv))
    else:
        sys.exit(__doc__)
