# lay.py: layout helpers used by v3-draft-build3.py (2026-12-21). Works on its own with openpyxl.
# Kept for history. Two things to fix before you reuse it: COL_PX gives columns the wrong width (Google uses about 11 px
# per width unit when the workbook's default font is Arial 10), and the colors are older than ../design-tokens.json.
# License: CC BY-NC-SA 4.0. Unofficial fan project; see ../!README.md for the full notice.
"""Small layout helpers on top of openpyxl: a 26px unit grid, named styles, Google-formula wrapping, contrast check."""

from __future__ import annotations

import re

from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

INK, MUTED, WHITE = "1F1F1F", "50555A", "FFFFFF"
TITLE, BAND, LAB = "1F1F1F", "434343", "E1E4E8"
YEL, YEL2 = "FFF9E3", "FFF2CC"
GRN, GRN2, GRNINK = "E6F4EA", "CFE9D6", "2B5F1A"
ORG, ORGINK = "FCE5CD", "8F4700"
BLU = "E8F0FE"
LAV = "EDE7F6"
RED, REDINK = "F9D2CF", "8C0D0D"
OFF, OFFINK = "F3F3F3", "6B6B6B"
LINE = "C9CDD2"

COL_PX = 7.918  # Google's xlsx width unit
USED: dict[tuple[str, str], set] = {}  # (fg, bg) -> {(size, bold, where)}


def px(w):
    return round(w / COL_PX, 3)


def col(u: int) -> str:
    """Unit 1 is column B; column A is a gutter."""
    return get_column_letter(u + 1)


def a1(r, u, absolute=False):
    return f"${col(u)}${r}" if absolute else f"{col(u)}{r}"


def G(formula: str, cached: str | float = "") -> str:
    """Wrap a Google-only formula the way Google's own xlsx export does, so importing it restores the original."""
    body = formula.lstrip("=").replace('"', '""')
    parts, i = [], 0
    while i < len(body):
        j = min(i + 240, len(body))
        # never split a doubled quote
        while j < len(body) and body[j - 1] == '"' and (len(body[i:j]) - len(body[i:j].rstrip('"'))) % 2:
            j -= 1
        parts.append(body[i:j])
        i = j
    joined = '"&"'.join(parts)
    fb = f'"{cached}"' if isinstance(cached, str) else cached
    return f'=IFERROR(__xludf.DUMMYFUNCTION("{joined}"),{fb})'


STYLES = {
    "title": dict(fg=WHITE, bg=TITLE, sz=14, b=True, v="center"),
    "msg": dict(fg=INK, bg=BLU, sz=10, wrap=True, v="center"),
    "band": dict(fg=WHITE, bg=BAND, b=True, v="center"),
    "bandnote": dict(fg=WHITE, bg=BAND, sz=9, v="center", h="right"),
    "label": dict(fg=INK, bg=LAB, b=True, sz=9, v="center", wrap=True),
    "labelc": dict(fg=INK, bg=LAB, b=True, sz=9, v="center", h="center", wrap=True),
    "value": dict(fg=INK, bg=BLU, sz=16, b=True, h="center", v="center"),
    "detail": dict(fg=MUTED, bg=WHITE, sz=9, h="center", v="center"),
    "calc": dict(fg=INK, bg=WHITE, h="center", v="center"),
    "calcl": dict(fg=INK, bg=WHITE, v="center", wrap=True),
    "calcb": dict(fg=INK, bg=BLU, b=True, h="center", v="center"),
    "copy": dict(fg=INK, bg=WHITE, h="left", v="center"),
    "field": dict(fg=INK, bg=WHITE, b=True, v="center", wrap=True),
    "text": dict(fg=INK, bg=WHITE, wrap=True, v="center"),
    "hint": dict(fg=MUTED, bg=WHITE, sz=9, wrap=True, v="center"),
    "yel": dict(fg=INK, bg=YEL, wrap=True, v="center"),
    "yelc": dict(fg=INK, bg=YEL, h="center", v="center"),
    "grn": dict(fg=INK, bg=GRN, h="center", v="center"),
    "grnbig": dict(fg=INK, bg=GRN, sz=14, b=True, h="center", v="center"),
    "org": dict(fg=INK, bg=ORG, sz=14, b=True, h="center", v="center"),
    "orgs": dict(fg=INK, bg=ORG, b=True, h="center", v="center"),
    "orgl": dict(fg=INK, bg=ORG, sz=9, b=True, wrap=True, v="center"),
    "orgbox": dict(fg=ORGINK, bg=ORG, sz=15, h="center", v="center"),
    "grnbox": dict(fg=GRNINK, bg=GRN, sz=14, h="center", v="center"),
    "lavbox": dict(fg=GRNINK, bg=LAV, sz=14, h="center", v="center"),
    "yelbox": dict(fg=GRNINK, bg=YEL, sz=14, h="center", v="center"),
    "strip": dict(fg=INK, bg=GRN, sz=9, wrap=True, v="center"),
    "white": dict(fg=INK, bg=WHITE),
}


def side(style=None, color=LINE):
    return Side(style=style, color=color) if style else Side()


class Tab:
    def __init__(self, wb, name, units=50, unit=26, gutter=8, color=None):
        self.wb, self.ws, self.name = wb, wb.create_sheet(name), name
        self.boxes: list[str] = []
        self.rows_px: dict[int, float] = {}
        ws = self.ws
        ws.sheet_view.showGridLines = False
        if color:
            ws.sheet_properties.tabColor = color
        if units:
            ws.column_dimensions["A"].width = px(gutter)
            for u in range(1, units + 1):
                ws.column_dimensions[col(u)].width = px(unit)
            ws.column_dimensions[col(units + 1)].width = px(gutter)
        self.units = units

    # ---- cells ----
    def put(self, r, u0, u1=None, v=None, s="text", r1=None, note=None, edge=True, fmt=None, **ov):
        u1, r1 = u1 or u0, r1 or r
        st = {**dict(sz=10, b=False, i=False, h=None, v="center", wrap=False), **STYLES[s], **ov}
        font = Font(name="Arial", size=st["sz"], bold=st["b"], italic=st["i"], color=st["fg"], strike=False)
        fill = PatternFill("solid", fgColor=st["bg"])
        al = Alignment(horizontal=st["h"], vertical=st["v"], wrap_text=st["wrap"], indent=st.get("indent", 0))
        ln, lc = st.get("line", "thin"), st.get("lc", LINE)
        for rr in range(r, r1 + 1):
            for u in range(u0, u1 + 1):
                c = self.ws.cell(rr, u + 1)
                c.font, c.fill, c.alignment = font, fill, al
                if edge:
                    c.border = Border(
                        left=side(ln if u == u0 else None, lc),
                        right=side(ln if u == u1 else None, lc),
                        top=side(ln if rr == r else None, lc),
                        bottom=side(ln if rr == r1 else None, lc),
                    )
        top = self.ws.cell(r, u0 + 1)
        if v is not None:
            top.value = v
        if fmt:
            top.number_format = fmt
        if note:
            from openpyxl.comments import Comment

            top.comment = Comment(note, "sheet")
        if u1 > u0 or r1 > r:
            self.ws.merge_cells(start_row=r, start_column=u0 + 1, end_row=r1, end_column=u1 + 1)
        USED.setdefault((st["fg"], st["bg"]), set()).add((st["sz"], st["b"], f"{self.name}!{a1(r, u0)}", s))
        return a1(r, u0)

    def box(self, r, u, v=False, s="grnbox", **ov):
        self.put(r, u, u, v, s, **ov)
        self.boxes.append(a1(r, u))

    def h(self, r, pixels, r1=None):
        for rr in range(r, (r1 or r) + 1):
            self.ws.row_dimensions[rr].height = pixels * 0.75
            self.rows_px[rr] = pixels

    def band(self, r, u0, u1, text, note=None, split=None, height=24):
        """Dark section heading, with an optional right-hand hint that starts at unit `split`."""
        if note:
            split = split or (u0 + u1) // 2
            self.put(r, u0, split - 1, text, "band", edge=False)
            self.put(r, split, u1, note, "bandnote", edge=False)
        else:
            self.put(r, u0, u1, text, "band", edge=False)
        self.h(r, height)

    def ref(self, r, u, r1=None, u1=None):
        q = f"'{self.name}'" if re.search(r"\W", self.name) else self.name
        end = f":{a1(r1 or r, u1 or u, True)}" if (r1 or u1) else ""
        return f"{q}!{a1(r, u, True)}{end}"

    # ---- workbook-level things ----
    def name_range(self, n, r, u, r1=None, u1=None):
        q = "'" + self.name + "'"
        end = f":{a1(r1 or r, u1 or u, True)}" if (r1 or u1) else ""
        self.wb.defined_names[n] = DefinedName(n, attr_text=f"{q}!{a1(r, u, True)}{end}")

    def drop(self, cells, source, strict=True):
        dv = DataValidation(type="list", formula1=source, allow_blank=True)
        dv.showErrorMessage = strict
        for c in cells if isinstance(cells, (list, tuple)) else [cells]:
            dv.add(c)
        self.ws.add_data_validation(dv)

    def rule(self, rng, formula, bg=None, fg=None, b=None, strike=None):
        font = Font(color=fg, bold=b, strike=strike) if (fg or b or strike) else None
        fill = PatternFill("solid", bgColor=bg) if bg else None
        self.ws.conditional_formatting.add(rng, FormulaRule(formula=[formula.lstrip("=")], font=font, fill=fill))
        if fg and bg and fg != bg:
            USED.setdefault((fg, bg), set()).add((10, bool(b), f"{self.name}!{rng}", "rule"))


# ---- contrast ----
def lum(h):
    v = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def ratio(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def contrast_report():
    rows = []
    for (fg, bg), uses in USED.items():
        boxes = all("box" in u[3] for u in uses)
        need = 3.0 if boxes else 4.5
        rows.append((round(ratio(fg, bg), 1), need, fg, bg, "tick box" if boxes else "text", min(u[0] for u in uses), next(iter(uses))[2]))
    return sorted(rows)
