# build3.py: the generator for the first draft of template v3 (2026-12-21).
# Kept for history: it cannot run as it is. Missing: Code.gs v4, items.yaml (item index from the book), v2.xlsx (export of template v2) and fill3.py. The live template v3 is the master.
# "(rules text left out)" marks where wording taken or summarized from the rulebooks was removed. Fill it in from your own copy.
# License: CC BY-NC-SA 4.0. 13th Age content belongs to Pelgrane Press. Unofficial fan project; see ../!README.md for the full notice.
"""Build the v3 character sheet workbook. Usage: build3.py OUT.xlsx [character.json]"""

from __future__ import annotations

import json
import re
import subprocess
import sys

import yaml
from openpyxl import Workbook, load_workbook

import lay
from lay import BAND, BLU, GRN, GRN2, GRNINK, INK, LAV, MUTED, OFF, OFFINK, ORG, ORGINK, RED, REDINK, WHITE, YEL2, G, Tab, a1, col

V3 = "."
ABIL = ["STR", "CON", "DEX", "INT", "WIS", "CHA"]
SIGNED = '"+0;-0;+0"'

# ---- lists behind the dropdowns ----
KINDS = ["Spell or power", "Feat or talent", "Magic item", "Condition", "Other"]
TARGETS = ["All attacks", "Melee atk", "Ranged atk", "Spell atk", "Melee dmg", "Ranged dmg", "Spell dmg", "Crit range",
           "All defenses", "AC", "PD", "MD", "Saves", "Disengage", "Init", "Skills", "Max HP", "Recovery", *ABIL]
LASTS = ["End of battle", "End of my next turn", "Start of my next turn", "End of this turn", "While they sustain it",
         "While I sustain it 11+", "While I sustain it 16+", "Easy save 6+", "Normal save 11+", "Hard save 16+", "Until hit",
         "Full heal-up", "Until I switch it off", "Permanent"]
USAGE = ["At-will", "Always on", "1/battle", "2/battle", "Recharge 6+", "Recharge 11+", "Recharge 16+", "Cyclic", "1/arc", "2/arc",
         "3/arc", "4/arc", "5/arc", "1/battle + 1/arc", "1/battle + 2/arc", "1/battle + 3/arc", "Arc/desperate", "Arc/replacement",
         "Chain arc*"]
TYPES = ["Std", "Move", "Quick", "Free", "Int", "Talent", "Class", "Kin", "Feat A", "Feat C", "Feat E"]
TIERS = ["Adventurer", "Champion", "Epic"]
CONDS = [  # name, attack, defense, what it does
    ("Dazed", -4, 0, '(rules text left out)'),
    ("Weakened", -4, -4, '(rules text left out)'),
    ("Hindered", 0, 0, '(rules text left out)'),
    ("Stuck", 0, 0, '(rules text left out)'),
    ("Vulnerable", 0, 0, '(rules text left out)'),
    ("Fear", -4, 0, '(rules text left out)'),
    ("Confused", 0, 0, '(rules text left out)'),
    ("Shocked", 0, 0, '(rules text left out)'),
    ("Stunned", 0, -4, '(rules text left out)'),
    ("Charmed", 0, 0, '(rules text left out)'),
    ("Helpless", 0, -4, '(rules text left out)'),
]
SLOTS = [  # slot, by tier, stat it feeds, wording (# = the number)
    ("Armor", 1, 2, 3, "+# AC"),
    ("Cloak", 1, 2, 3, "+# PD"),
    ("Helmet", 1, 2, 3, "+# MD"),
    ("Melee weapon", 1, 2, 3, "+# to hit and damage with it"),
    ("Ranged weapon", 1, 2, 3, "+# to hit and damage with it"),
    ("Wand", 1, 2, 3, "+# to hit and damage, arcane spells"),
    ("Symbol", 1, 2, 3, "+# to hit and damage, divine spells"),
    ("Staff", 0, 2, 3, "+# to hit and damage, all spells"),
    ("Boots", 1, 2, 3, "+# initiative, disengage, footwork"),
    ("Belt", 1, 2, 3, "+# per level on recoveries"),
    ("Gloves", 2, 4, 6, "+# to checks with your hands"),
    ("Necklace", 1, 2, 3, "Reroll a save in # battles an arc"),
    ("Shield", 1, 2, 3, "Force an AC reroll in # battles an arc"),
    ("Ring", 0, 0, 0, "None"),
    ("Book", 0, 0, 0, "None"),
    ("Wondrous", 0, 0, 0, "None"),
]
POTIONS = ["1 adventurer", "2 adventurer", "1 adventurer and 1 champion", "2 champion", "1 adventurer and 2 champion",
           "1 champion and 1 epic", "2 epic", "1 champion and 2 epic", "3 epic", "4 epic"]
ADVANCES = [  # label, name, what the sheet does, what you do
    ("Ability bonus", None, None, "Add +1 to three abilities (four from 6th level, five from 9th) under Base on the Character tab. Skip that boost when you level up."),
    ("Ability multiplier", "ADV_MULT", '="Damage uses the next tier\'s multiplier: x"&TIER_MULT&" now"', "Nothing. Only does something at 4th and 7th level."),
    ("Class feature", None, None, "Use the next level's row of a level-by-level class feature, such as Sneak Attack or Smite."),
    ("Feat", None, None, "Add the feat to the list on the Battle tab."),
    ("Hit points", "ADV_HP", '="Max HP is "&HP_MAX&IF(ADV_HP,""," now, "&HP_NEXT&" with this")&". Current HP goes up by the same amount."', "Nothing."),
    ("Magic item", "ADV_ITEM", '="You can attune "&ATTUNE_MAX&IF(ADV_ITEM,""," now, "&ATTUNE_MAX+1&" with this")&"."', "Attune an item on the Magic items tab."),
    ("Mental Defense", "ADV_MD", '="MD is "&MD&IF(ADV_MD,""," now, "&MD+1&" with this")&"."', "Nothing."),
    ("Physical Defense", "ADV_PD", '="PD is "&PD&IF(ADV_PD,""," now, "&PD+1&" with this")&"."', "Nothing."),
    ("Power or spell", None, None, "Add it to the list on the Battle tab."),
    ("Skills and initiative", "ADV_SKILLS", '="Initiative is "&TEXT(INIT,"+0;-0;+0")&IF(ADV_SKILLS,""," now, "&TEXT(INIT+1,"+0;-0;+0")&" with this")&". Skill checks change the same way."', "Nothing."),
    ("Talent", None, None, "Add it to the list on the Battle tab."),
]
EVERYONE = [
    ("Std", "Assist", "At-will", '(rules text left out)', "HH 305"),
    ("Move", "Disengage", "At-will", '(rules text left out)', "HH 296"),
    ("Int", "Intercept", "At-will", '(rules text left out)', "HH 295"),
    ("Std", "Rally", "1/battle", '(rules text left out)', "HH 298"),
]

MODS_STRIP, MODS_ON = 10, 8  # bonuses with a tick box on Battle, and always-on ones
POWERS, ITEMS, FOUND, ONEUSE, ATTACKS = 70, 14, 15, 10, 6

GOOGLE = re.compile(r"\b(LET|XLOOKUP|REGEX\w+|FILTER|ARRAYFORMULA|MAXIFS|MINIFS|ISFORMULA|FORMULATEXT|HYPERLINK|TEXTJOIN|JOIN|SEQUENCE)\(")


def F(formula, cached=""):
    """A formula for the xlsx: Google-only functions are wrapped so the import restores them."""
    if not (isinstance(formula, str) and formula.startswith("=")):
        return formula
    return G(formula, cached) if GOOGLE.search(formula) else formula


def script_constant(name):
    """Read a string constant out of Code.gs, so the sheet and the script can't drift apart."""
    js = f"const vm=require('vm'),fs=require('fs');const c=vm.createContext({{}});vm.runInContext(fs.readFileSync('{V3}/Code.gs','utf8')+';globalThis.x={name}',c);process.stdout.write(c.x)"
    return subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout


def d20(expr):
    """d20 roll as text: 'd20+5', or '?p 1d20 +5' when a dice command is set."""
    return f'IF(ROLL="","d20"&TEXT({expr},{SIGNED}),ROLL&" 1d20 "&TEXT({expr},{SIGNED}))'


# ---------------------------------------------------------------- Battle
def battle(wb):
    t = Tab(wb, "Battle", color="2E7D32")
    t.ws.freeze_panes = "A9"
    t.h(1, 34)
    t.put(1, 1, 14, F('=IF(NAME="","Your character",NAME)&IF(CLASS="",""," · "&CLASS&" "&LEVEL)'), "title", sz=13, edge=False)
    t.put(1, 15, 50, "Tick Start battle when a fight begins. Type damage or healing into ± HP. What just happened, and what to do next, shows up here.", "msg", edge=False)
    t.name_range("LAST_ACTION", 1, 15)

    cards = [
        ("HP_CUR", 4, '="HP / "&HP_MAX', script_constant("HP_FORMULA"), "value"),
        ("HP_DELTA", 4, "± HP", None, "org"),
        ("HP_TEMP", 3, "Temp HP", 0, "grnbig"),
        ("STATUS", 4, '="Staggered at "&STAGGERED_AT', '=IF(OR(HP_CUR<=HP_DEAD,SKULLS>=SKULL_MAX),"Dead",IF(HP_CUR<=0,"Down",IF(HP_CUR<=STAGGERED_AT,"Staggered","OK")))', "calcb"),
        ("REC_LEFT", 4, '="Recoveries / "&REC_MAX&IF(N(REC_OVER)>0," (-"&REC_OVER&")","")', "=REC_MAX", "grnbig"),
        ("SKULLS", 3, '="Skulls / "&SKULL_MAX', 0, "grnbig"),
        (None, 3, "AC", "=AC", "value"),
        (None, 3, "PD", "=PD", "value"),
        (None, 3, "MD", "=MD", "value"),
        (None, 3, "Initiative", "=INIT", "value"),
        (None, 4, "Disengage", "=DISENGAGE", "value"),
        ("TRACK_1", 4, "=INDEX(TRACK_NAME,1)&\"\"", None, "grnbig"),
        ("TRACK_2", 4, "=INDEX(TRACK_NAME,2)&\"\"", None, "grnbig"),
        ("TRACK_3", 4, "=INDEX(TRACK_NAME,3)&\"\"", None, "grnbig"),
    ]
    t.h(2, 17)
    t.h(3, 32)
    u, at = 1, {}
    for name, w, label, value, style in cards:
        t.put(2, u, u + w - 1, F(label), "labelc")
        fmt = "+0;-0;+0" if label in ("Initiative", "Disengage") else None
        extra = dict(line="medium", lc=ORGINK) if style == "org" else {}
        t.put(3, u, u + w - 1, F(value, 0 if name == "HP_CUR" else ""), style, fmt=fmt, **extra)
        if name:
            t.name_range(name, 3, u)
        at[name or label] = (u, u + w - 1)
        u += w
    cell = lambda n, r=3: a1(r, at[n][0], True)
    span = lambda n, r=3: f"{a1(r, at[n][0])}:{a1(r, at[n][1])}"
    t.ws[a1(3, at["HP_DELTA"][0])].comment = None

    # actions
    t.h(4, 27)
    actions = [
        ("ACT_START", 5, "Start battle"),
        ("TURN", 7, None),
        ("ACT_RECOVERY", 6, '="Recovery +"&INT(REC_AVG/IF(REC_LEFT>0,1,2))'),
        ("ACT_RALLY", 6, '=IF(RALLIED,"Rally again: 11+","Rally +"&INT(REC_AVG/IF(REC_LEFT>0,1,2)))'),
        ("ACT_SPEND", 6, "Spend one, no HP"),
        ("ACT_SAVE_MADE", 7, "Death save made"),
        ("ACT_SAVE_FAILED", 7, "Death save failed"),
        ("ACT_END", 6, "End battle"),
    ]
    u = 1
    for name, w, label in actions:
        turn = name == "TURN"
        t.box(4, u, s="grnbox" if turn else "orgbox", line="medium" if not turn else "thin", lc=ORGINK if not turn else "7A9C80")
        text = f'=IF({a1(4, u, True)},"End my turn","Start my turn")' if turn else F(label)
        t.put(4, u + 1, u + w - 1, text, "strip" if turn else "orgl", b=True)
        t.name_range(name, 4, u)
        at[name] = (u, u + w - 1)
        u += w
    box = lambda n: a1(4, at[n][0], True)

    # conditions
    t.h(5, 24)
    t.put(5, 1, 6, "Conditions", "label")
    for i, (name, *_) in enumerate(CONDS):
        u = 7 + 4 * i
        t.box(5, u)
        t.put(5, u + 1, u + 3, name, "strip")
        t.rule(f"{a1(5, u)}:{a1(5, u + 3)}", f"={a1(5, u, True)}", bg=RED, fg=REDINK, b=True)
    t.name_range("COND_STRIP", 5, 7, 5, 50)

    # ongoing damage and new bonus, read as a sentence
    t.h(6, 24)
    row = [
        (5, "Ongoing damage", "label", None),
        (2, None, "grn", "ONGOING"),
        (3, None, "grn", "ONGOING_TYPE"),
        (4, "Normal 11+", "grn", "ONGOING_SAVE"),
        (5, "New bonus from", "label", None),
        (7, None, "grn", "BONUS_FROM"),
        (2, "to", "labelc", None),
        (6, "All attacks", "grn", "BONUS_TO"),
        (2, "lasts", "labelc", None),
        (8, "End of battle", "grn", "BONUS_UNTIL"),
        (3, "amount", "labelc", None),
        (3, None, "orgs", "BONUS_VALUE"),
    ]
    u = 1
    for w, v, style, name in row:
        t.put(6, u, u + w - 1, v, style, h="left" if name in ("BONUS_FROM", "ONGOING_TYPE") else lay.STYLES[style].get("h"), **(dict(line="medium", lc=ORGINK) if style == "orgs" else {}))
        if name:
            t.name_range(name, 6, u)
            at[name] = (u, u + w - 1)
        u += w

    # bonus strip: 2 rows of 5
    t.h(7, 22, 8)
    for i in range(MODS_STRIP):
        r, u = 7 + i // 5, 1 + 10 * (i % 5)
        t.box(r, u)
        k = i + 1
        label = (
            f'=LET(n,INDEX(MOD_NAME,{k}),v,INDEX(MOD_VALUE,{k}),e,INDEX(MOD_ENDS,{k})&"",'
            f'what,IF(ISNUMBER(v),TEXT(v,{SIGNED})&" "&INDEX(MOD_TARGET,{k}),INDEX(MOD_TARGET,{k})),'
            f'IF(n="",{chr(34) * 2},IF(n=what,n,what&": "&n)&IF(REGEXMATCH(e," save ")," · save "&REGEXEXTRACT(e,"\\d+\\+$"),"")))'
        )
        t.put(r, u + 1, u + 9, F(label), "strip")
    for c in range(5):
        u = 1 + 10 * c
        rng = f"{a1(7, u)}:{a1(8, u + 9)}"
        t.rule(rng, f'=${col(u + 1)}7=""', bg=WHITE, fg=WHITE)
        t.rule(rng, f"=${col(u)}7", bg=GRN2, fg=INK, b=True)
    t.name_range("MOD_STRIP", 7, 1, 8, 50)

    # what the bar shows when things are wrong
    st = cell("STATUS")
    for n in ("HP_CUR", "STATUS"):
        t.rule(span(n), f'=OR({st}="Down",{st}="Dead")', bg=RED, fg=REDINK, b=True)
        t.rule(span(n), f'={st}="Staggered"', bg="FFE08A", fg=INK, b=True)
    t.rule(span("SKULLS"), f"={cell('SKULLS')}>0", bg=RED, fg=REDINK, b=True)
    t.rule(span("REC_LEFT"), f"={cell('REC_LEFT')}<=0", bg=RED, fg=REDINK, b=True)
    t.rule(span("HP_TEMP"), f"={cell('HP_TEMP')}>0", bg=GRN2, fg=INK, b=True)
    for n in ("TRACK_1", "TRACK_2", "TRACK_3"):
        t.rule(span(n), f'={cell(n, 2)}=""', bg=WHITE, fg=WHITE)
    for n in ("ACT_SAVE_MADE", "ACT_SAVE_FAILED"):
        t.rule(span(n, 4), f"={cell('HP_CUR')}>0", bg=OFF, fg=OFFINK)
    t.rule(span("TURN", 4), f"={box('TURN')}", bg="93C47D", fg=INK, b=True)
    o = a1(6, at["ONGOING"][0], True)
    t.rule(f"{a1(6, at['ONGOING'][0])}:{a1(6, at['ONGOING_SAVE'][1])}", f"=N({o})>0", bg=RED, fg=REDINK, b=True)

    # attacks: 6 lines side by side
    t.h(9, 22)
    for half in (1, 26):
        for w, label, off in ((7, "Attack", 0), (4, "To hit", 7), (5, "Damage", 11), (3, "Average", 16), (3, "On a miss", 19), (3, "Crit on", 22)):
            t.put(9, half + off, half + off + w - 1, label, "band", h=None if off == 0 else "center", sz=9, edge=False)
    for i in range(ATTACKS):
        r, h0 = 10 + i % 3, 1 if i < 3 else 26
        t.h(r, 23)
        k = i + 1
        n = f"INDEX(ATK_NAME,{k})"
        blank = lambda x: F(f'=IF({n}="","",{x})')
        hit, dmg, dice = f"INDEX(ATK_HIT_TOTAL,{k})", f"INDEX(ATK_DMG_TOTAL,{k})", f"INDEX(ATK_ROLL,{k})"
        t.put(r, h0, h0 + 6, blank(n), "field", wrap=False)
        t.put(r, h0 + 7, h0 + 10, blank(f'IF(ROLL="",TEXT({hit},{SIGNED}),ROLL&" 1d20 "&TEXT({hit},{SIGNED}))'), "calcb")
        t.put(r, h0 + 11, h0 + 15, blank(f'IF({dice}="",IF({dmg}=0,"see power","see power, "&TEXT({dmg},{SIGNED})),IF(ROLL="",{dice}&TEXT({dmg},"+0;-0;"),ROLL&" "&{dice}&TEXT({dmg}," +0; -0;")))'), "calcb")
        t.put(r, h0 + 16, h0 + 18, blank(f"INDEX(ATK_AVG,{k})"), "calc")
        t.put(r, h0 + 19, h0 + 21, blank(f"INDEX(ATK_MISS_OUT,{k})"), "calc")
        t.put(r, h0 + 22, h0 + 24, blank("CRIT_ON"), "calc")
    t.h(13, 22)
    u = 1
    for lw, vw, label, value in (
        (5, 7, "Initiative", "=" + d20("INIT")),
        (5, 7, "Disengage 11+", "=" + d20("DISENGAGE")),
        (6, 7, "Save 6+, 11+, 16+", "=" + d20("SAVE_BONUS")),
        (5, 8, "Recovery roll", f'=IF(ROLL="",REC_ROLL,ROLL&" "&REC_DICE&TEXT(REC_BONUS," +0; -0;"))'),
    ):
        t.put(13, u, u + lw - 1, label, "label")
        t.put(13, u + lw, u + lw + vw - 1, F(value), "calc")
        u += lw + vw
    t.h(14, 8)

    # the one list of everything you can do
    H, R0 = 15, 16
    R1 = R0 + POWERS - 1
    t.h(H, 25)
    heads = [(1, 3, "Type"), (4, 10, "Power, talent, feat or item"), (11, 14, "Usage"), (15, 16, "Battle"), (17, 21, "Arc"), (22, 24, "Now"), (25, 37, "What it does"), (38, 42, "Highlight:"), (48, 50, "Page")]
    for u0, u1, label in heads:
        t.put(H, u0, u1, label, "band", sz=9, h="center" if label in ("Battle", "Arc", "Now") else "right" if label == "Highlight:" else None, edge=False)
    t.put(H, 43, 47, "Everything", "grn", sz=9, b=True)
    t.name_range("POW_SHOW", H, 43)
    hl = a1(H, 43, True)
    help0 = 53  # hidden helper columns to the right of the grid
    hb, ha, hr, hs, hh = (col(help0 + k) for k in range(5))
    for k, label in enumerate(("Battle uses", "Arc uses", "Recharge", "0 fresh, 1 part, 2 used", "Heading?")):
        t.ws.cell(H, help0 + k + 1).value = label
    for r in range(R0, R1 + 1):
        ty, nm, us, fx = (f"${col(u)}{r}" for u in (1, 4, 11, 25))
        boxes = f"${col(15)}{r}:${col(21)}{r}"
        t.put(r, 1, 3, None, "text", sz=9, h="center")
        t.put(r, 4, 10, None, "field")
        t.put(r, 11, 14, None, "text", sz=9)
        for u in range(15, 22):
            t.box(r, u, s="grnbox" if u < 17 else "lavbox")
        t.put(r, 22, 24, F(f'=IF({hs}{r}=0,"",IF({hr}{r}>0,"Roll "&{hr}{r}&"+",IF({hs}{r}=2,"Used",{hb}{r}+{ha}{r}-COUNTIF({boxes},TRUE)&" left")))'), "calc", sz=9)
        t.put(r, 25, 47, None, "text")
        t.put(r, 48, 50, None, "hint")
        c = lambda k: t.ws.cell(r, help0 + k + 1)
        c(0).value = F(f'=IF(REGEXMATCH({us}&"","^Recharge"),1,IFERROR(VALUE(REGEXEXTRACT({us}&"","(\\d+)/battle")),0))', 0)
        c(1).value = F(f'=IFERROR(VALUE(REGEXEXTRACT({us}&"","(\\d+)/arc")),IF(REGEXMATCH({us}&"","^(Cyclic|Arc|Chain)"),1,0))', 0)
        c(2).value = F(f'=IFERROR(VALUE(REGEXEXTRACT({us}&"","^Recharge (\\d+)")),0)', 0)
        c(3).value = f"=IF({hb}{r}+{ha}{r}=0,0,IF(COUNTIF({boxes},TRUE)=0,0,IF(COUNTIF({boxes},TRUE)>={hb}{r}+{ha}{r},2,1)))"
        c(4).value = f'=AND({nm}<>"",{ty}="",{us}="",{fx}="")'
    for k in range(5):
        t.ws.column_dimensions[col(help0 + k)].hidden = True
    all_, left, right = (f"{a1(R0, x)}:{a1(R1, y)}" for x, y in ((1, 50), (1, 14), (22, 50)))
    battle_boxes, arc_boxes = f"{a1(R0, 15)}:{a1(R1, 16)}", f"{a1(R0, 17)}:{a1(R1, 21)}"
    t.rule(f"{a1(R0, 15)}:{a1(R1, 21)}", f"=${hh}{R0}", bg=BAND, fg=BAND)
    t.rule(battle_boxes, f"=COLUMN()-{15 + 0}>${hb}{R0}", bg=WHITE, fg=WHITE)
    t.rule(arc_boxes, f"=COLUMN()-{17 + 0}>${ha}{R0}", bg=WHITE, fg=WHITE)
    other = f"{left} {right}"
    t.rule(other, f"=${hh}{R0}", bg=BAND, fg=WHITE, b=True)
    t.rule(other, f'=AND({hl}<>"Everything",{hl}<>"",IF({hl}="Not used up",${hs}{R0}=2,${col(1)}{R0}<>{hl}))', fg="8A8A8A")
    t.rule(f"{a1(R0, 22)}:{a1(R1, 24)}", f'=LEFT(${col(22)}{R0},4)="Roll"', bg=ORG, fg=ORGINK, b=True)
    t.rule(f"{a1(R0, 4)}:{a1(R1, 10)}", f"=${hs}{R0}=2", fg=OFFINK, strike=True)
    t.rule(other, f"=${hs}{R0}=2", fg=OFFINK)
    t.name_range("POW_NAME", R0, 4, R1, 4)
    t.name_range("POW_USAGE", R0, 11, R1, 11)
    t.name_range("POW_USES", R0, 15, R1, 21)
    t.name_range("POW_TYPE", R0, 1, R1, 1)
    t.name_range("POW_TEXT", R0, 25, R1, 25)
    t.name_range("POW_PAGE", R0, 48, R1, 48)
    t.h(R1 + 1, 20)
    t.put(R1 + 1, 1, 50, "Need a gap in the middle? Drag an empty row by its number to where you want it.", "hint", edge=False)

    t.drop(a1(6, at["ONGOING_SAVE"][0]), "Data!$P$59:$P$61")
    t.drop(a1(6, at["BONUS_TO"][0]), rng_list("B", TARGETS))
    t.drop(a1(6, at["BONUS_UNTIL"][0]), rng_list("C", LASTS))
    t.drop(a1(H, 43), rng_list("R", HIGHLIGHT))
    t.drop([a1(r, 1) for r in range(R0, R1 + 1)], rng_list("E", TYPES), strict=False)
    t.drop([a1(r, 11) for r in range(R0, R1 + 1)], rng_list("D", USAGE), strict=False)
    return t


HIGHLIGHT = ["Everything", "Not used up", "Std", "Move", "Quick", "Free", "Int"]


def rng_list(column, values, start=59):
    return f"Data!${column}${start}:${column}${start + len(values) - 1}"


# ---------------------------------------------------------------- Character
def character(wb):
    t = Tab(wb, "Character", color="F9A825")
    t.h(1, 34)
    t.put(1, 1, 14, "Character", "title", edge=False)
    t.put(1, 15, 50, "Yellow cells are yours to fill in. Skill checks and icons come first because you use them in play; the rest is setup.", "msg", bg=WHITE, edge=False)

    def fields(r, items, height=26):
        t.h(r, 17)
        t.h(r + 1, height)
        u = 1
        for w, label, name, v, style in items:
            t.put(r, u, u + w - 1, label, "label")
            t.put(r + 1, u, u + w - 1, F(v), style)
            if name:
                t.name_range(name, r + 1, u)
            u += w

    fields(2, [(14, "Name", "NAME", None, "yel"), (12, "Class", "CLASS", "Barbarian", "yel"), (4, "Level", "LEVEL", 1, "yelc"), (6, "Tier", None, "=TIER", "calc"),
               (6, "Armor", "ARMOR", "Light", "yelc"), (4, "Shield", "SHIELD", None, "yelbox"), (4, "Armor to hit", None, "=ARMOR_PENALTY", "calc")])
    t.boxes.append(a1(3, 43))
    t.ws[a1(3, 43)].value = False
    fields(4, [(14, "Kin", "KIN", None, "yel"), (36, "Kin power", "KIN_POWER", None, "yel")])
    fields(6, [(50, "One Unique Thing", "OUT", None, "yel")])
    t.h(8, 10)

    # skill checks: abilities down, backgrounds across
    t.band(9, 1, 50, "Skill checks: d20 + the number where your ability meets your background", '(rules text left out)', split=26)
    t.h(10, 34)
    for u0, u1, label in ((1, 3, "Ability"), (4, 6, "Base"), (7, 8, "Bonus"), (9, 10, "Score"), (11, 12, "Mod"), (13, 15, "Weapon damage"), (16, 20, "No background")):
        t.put(10, u0, u1, label, "labelc" if u0 > 1 else "label", r1=10)
    for i in range(5):
        t.put(10, 21 + 6 * i, 26 + 6 * i, None, "yelc", wrap=True, b=True, sz=9)
        t.put(11, 21 + 6 * i, 26 + 6 * i, None, "yelc")
    t.h(11, 22)
    t.put(11, 1, 15, '="Backgrounds: "&SUM(BG_POINTS)&" of 8 points used, 5 at most in one"', "hint")
    t.put(11, 16, 20, "Points", "label", h="right")
    t.name_range("BG_NAME", 10, 21, 10, 50)
    t.name_range("BG_POINTS", 11, 21, 11, 50)
    A0 = 12
    for i, ab in enumerate(ABIL):
        r = A0 + i
        t.h(r, 24)
        t.put(r, 1, 3, ab, "label", sz=10)
        t.put(r, 4, 6, 10, "yelc")
        t.put(r, 7, 8, f"=T_{ab}", "calc", fmt="+0;-0;0")
        t.put(r, 9, 10, f"={a1(r, 4)}+{a1(r, 7)}", "calc")
        t.put(r, 11, 12, f"=INT(({a1(r, 9)}-10)/2)", "calcb", fmt="+0;-0;+0")
        t.put(r, 13, 15, f"={a1(r, 11)}*TIER_MULT+EPIC_BONUS", "calc", fmt="+0;-0;+0")
        base = f"${col(11)}{r}+LEVEL+SKILL_BONUS"
        roll = lambda x: f'IF(ROLL="",TEXT({x},{SIGNED}),ROLL&" 1d20 "&TEXT({x},{SIGNED}))'
        t.put(r, 16, 20, F("=" + roll(base)), "calc")
        for j in range(5):
            u = 21 + 6 * j
            t.put(r, u, u + 5, F(f'=IF({col(u)}$10="","",{roll(f"{base}+N({col(u)}$11)")})'), "calcb")
        t.name_range(ab, r, 9)
        t.name_range(f"{ab}_MOD", r, 11)
        t.name_range(f"{ab}_DMG", r, 13)
    t.name_range("ABIL_BASE", A0, 4, A0 + 5, 4)
    t.h(18, 18)
    t.put(18, 1, 50, F('=IFERROR("Gloves add another "&TEXT(MAX(FILTER(ITEM_BONUS,ITEM_SLOT="Gloves",ITEM_ATTUNED=TRUE)),"+0")&" to checks you make with your hands. ","")&IFERROR("Boots add another "&TEXT(MAX(FILTER(ITEM_BONUS,ITEM_SLOT="Boots",ITEM_ATTUNED=TRUE)),"+0")&" to footwork.","")'), "hint", edge=False)
    t.h(19, 8)

    # icons | counters, dice, gold
    t.band(20, 1, 25, "Icons")
    t.band(20, 27, 50, "Counters, dice and gold")
    t.h(21, 20)
    for u0, u1, label in ((1, 8, "Icon"), (9, 13, "Relationship"), (14, 15, "Dice"), (16, 18, "Ready"), (19, 25, "Notes"), (27, 34, "Counter"), (35, 37, "Full"), (38, 43, "Goes back to full"), (44, 50, "")):
        t.put(21, u0, u1, label, "labelc" if label in ("Dice", "Ready", "Full") else "label")
    I0 = 22
    for i in range(5):
        r = I0 + i
        t.h(r, 24)
        t.put(r, 1, 8, None, "yel")
        t.put(r, 9, 13, None, "yel")
        t.put(r, 14, 15, None, "yelc")
        for u in (16, 17, 18):
            t.box(r, u)
        t.put(r, 19, 25, None, "yel", sz=9)
    for i in range(3):
        r = I0 + i
        t.put(r, 27, 34, F('=IFERROR(INDEX(CLASS_TABLE,CLASS_ROW,20)&"","")') if i == 0 else None, "yel")
        t.put(r, 35, 37, None, "yelc")
        t.put(r, 38, 43, "Full heal-up", "yel")
    t.put(I0, 44, 50, "Ki, command points, Bravado and so on. They show at the right end of the Battle bar.", "hint", r1=I0 + 2)
    t.put(I0 + 3, 27, 34, "Dice bot command", "label")
    t.put(I0 + 3, 35, 37, None, "yelc")
    t.put(I0 + 3, 38, 50, "Such as ?p. Rolls then show ready to copy, like ?p 1d20 +5. Leave it blank for real dice.", "hint", sz=9)
    t.put(I0 + 4, 27, 34, "Gold", "label")
    t.put(I0 + 4, 35, 37, None, "yelc")
    t.put(I0 + 4, 38, 50, None, "yel")
    t.h(I0 + 3, 32)
    t.name_range("ICON_NAME", I0, 1, I0 + 4, 1)
    t.name_range("ICON_REL", I0, 9, I0 + 4, 9)
    t.name_range("ICON_DICE", I0, 14, I0 + 4, 14)
    t.name_range("ICON_READY", I0, 16, I0 + 4, 18)
    t.name_range("ICON_NOTES", I0, 19, I0 + 4, 19)
    t.name_range("TRACK_NAME", I0, 27, I0 + 2, 27)
    t.name_range("TRACK_FULL", I0, 35, I0 + 2, 35)
    t.name_range("TRACK_RESETS", I0, 38, I0 + 2, 38)
    t.name_range("ROLL", I0 + 3, 35)
    t.name_range("GOLD", I0 + 4, 35)
    t.name_range("GOLD_NOTES", I0 + 4, 38)
    t.rule(f"{a1(I0, 16)}:{a1(I0 + 4, 18)}", f'=${col(1)}{I0}=""', bg=WHITE, fg=WHITE)
    t.h(27, 48)
    t.put(27, 1, 50, "Arc start: roll 1d6 per die. Each 5 or 6 is a connection, so tick a Ready box. If you get none, you still have one, with an icon the GM picks and an automatic twist. "
          "Using one: untick it and roll d20. 1 to 5 brings a twist, or 1 to 10 if you use it in a fight. Any left over are lost when the arc ends (HH 269).", "hint", edge=False)
    t.h(28, 8)

    # attacks
    t.band(29, 1, 50, "Attacks", "These six rows are the attack lines on the Battle tab", split=26)
    t.h(30, 20)
    heads = ((1, 9, "Name"), (10, 13, "Kind"), (14, 16, "To hit"), (17, 19, "Damage"), (20, 23, "Dice"), (24, 26, "Extra to hit"), (27, 29, "Extra damage"), (30, 33, "On a miss"), (34, 50, "Comes to"))
    for u0, u1, label in heads:
        t.put(30, u0, u1, label, "label" if u0 in (1, 34) else "labelc")
    K0 = 31
    defaults = [("Melee attack", "Melee", "STR", "STR", "d8", "Level"), ("Ranged attack", "Ranged", "DEX", "DEX", "d6", "None")]
    for i in range(ATTACKS):
        r, k = K0 + i, i + 1
        t.h(r, 24)
        d = defaults[i] if i < len(defaults) else (None,) * 6
        for (u0, u1), v, st in zip(((1, 9), (10, 13), (14, 16), (17, 19), (20, 23), (24, 26), (27, 29), (30, 33)), (*d[:5], None, None, d[5]), ("yel", "yelc", "yelc", "yelc", "yelc", "yelc", "yelc", "yelc")):
            t.put(r, u0, u1, v, st)
        t.put(r, 34, 50, F(f'=IF(INDEX(ATK_NAME,{k})="","",TEXT(INDEX(ATK_HIT_TOTAL,{k}),{SIGNED})&" to hit, "&IF(INDEX(ATK_ROLL,{k})="","damage from the power",INDEX(ATK_ROLL,{k})&TEXT(INDEX(ATK_DMG_TOTAL,{k}),"+0;-0;")&" (average "&INDEX(ATK_AVG,{k})&")"))'), "calcl", sz=9)
    for name, u in (("ATK_NAME", 1), ("ATK_KIND", 10), ("ATK_HIT", 14), ("ATK_DMG", 17), ("ATK_DICE", 20), ("ATK_PLUS_HIT", 24), ("ATK_PLUS_DMG", 27), ("ATK_MISS", 30)):
        t.name_range(name, K0, u, K0 + ATTACKS - 1, u)
    t.h(37, 32)
    t.put(37, 1, 50, "Dice: d8 means one d8 per level. Type a full roll such as 7d10 if it doesn't grow with your level, or leave it blank when each spell has its own dice. "
          "To hit and Damage can use different abilities, for example a thrown axe: Dex to hit, Str damage.", "hint", edge=False)
    t.h(38, 8)

    # bonuses
    t.band(39, 1, 50, "Bonuses that come and go", "These ten are the bonus boxes on the Battle tab. Anything you add there shows up here", split=20)
    t.h(40, 20)
    heads = ((1, 2, "On"), (3, 14, "Name"), (15, 17, "Amount"), (18, 23, "Applies to"), (24, 31, "Lasts"), (32, 37, "Kind"), (38, 50, "Notes"))
    for u0, u1, label in heads:
        t.put(40, u0, u1, label, "labelc" if u0 in (1, 15) else "label")
    M0 = 41
    div = M0 + MODS_STRIP
    for i in range(MODS_STRIP + 1 + MODS_ON):
        r = M0 + i
        if r == div:
            t.band(r, 1, 50, "Bonuses that are always on: they count as soon as you fill them in", height=22)
            continue
        t.h(r, 23)
        if i < MODS_STRIP:
            b = f"Battle!{a1(7 + i // 5, 1 + 10 * (i % 5), True)}"
            on = f"={b}"
        else:
            on = f'={a1(r, 3)}<>""'
        t.put(r, 1, 2, on, "calc", sz=9)
        t.put(r, 3, 14, None, "yel")
        t.put(r, 15, 17, None, "yelc", fmt="+0;-0;0")
        t.put(r, 18, 23, None, "yel")
        t.put(r, 24, 31, "Permanent" if i > MODS_STRIP else None, "yel" if i < MODS_STRIP else "calcl")
        t.put(r, 32, 37, None, "yel")
        t.put(r, 38, 50, None, "yel", sz=9)
    M1 = M0 + MODS_STRIP + MODS_ON
    for name, u in (("MOD_ACTIVE", 1), ("MOD_NAME", 3), ("MOD_VALUE", 15), ("MOD_TARGET", 18), ("MOD_ENDS", 24), ("MOD_KIND", 32), ("MOD_NOTES", 38)):
        t.name_range(name, M0, u, M1, u)
    for a, b in ((M0, div - 1), (div + 1, M1)):
        t.rule(f"{a1(a, 1)}:{a1(b, 2)}", f"=${col(1)}{a}", bg=GRN2, fg=INK, b=True)
        t.rule(f"{a1(a, 1)}:{a1(b, 2)}", f"=NOT(${col(1)}{a})", bg=WHITE, fg=WHITE)
    t.h(M1 + 1, 32)
    t.put(M1 + 1, 1, 50, "Magic item bonuses to the same thing don't stack (the highest counts), and neither do condition penalties (the worst counts). Everything else adds up. "
          "An amount can be a formula: =WIS_MOD, or =IF(HP_CUR<=STAGGERED_AT,2,1) for a bonus that grows while you're staggered.", "hint", edge=False)
    t.h(M1 + 2, 8)
    g = M1 + 3
    t.band(g, 1, 50, "Gear and notes")
    t.put(g + 1, 1, 50, None, "yel", r1=g + 9, v="top")
    t.h(g + 1, 24, g + 9)
    t.name_range("GEAR", g + 1, 1)

    dd = lambda u, rows, src, strict=True: t.drop([a1(r, u) for r in rows], src, strict)
    t.drop(a1(3, 15), "Data!$A$4:$A$23")
    t.drop(a1(3, 27), '"1,2,3,4,5,6,7,8,9,10"')
    t.drop(a1(3, 37), rng_list("F", ["None", "Light", "Heavy"]))
    dd(9, range(I0, I0 + 5), rng_list("J", RELATIONS))
    dd(38, range(I0, I0 + 3), rng_list("Q", RESETS))
    rows = range(K0, K0 + ATTACKS)
    dd(10, rows, rng_list("S", ["Melee", "Ranged", "Spell"]))
    dd(14, rows, rng_list("H", ABIL))
    dd(17, rows, rng_list("H", ABIL))
    dd(20, rows, rng_list("G", DICE), strict=False)
    dd(30, rows, rng_list("T", MISS), strict=False)
    toggles = range(M0, div)
    both = [*toggles, *range(div + 1, M1 + 1)]
    dd(18, both, rng_list("B", TARGETS))
    dd(24, toggles, rng_list("C", LASTS))
    dd(32, both, rng_list("A", KINDS))
    return t


RELATIONS = ["Positive", "Conflicted", "Negative"]
RESETS = ["Full heal-up", "End of battle", "Never"]
DICE = ["d4", "d6", "d8", "d10", "d12"]
MISS = ["Level", "None", "Half"]


# ---------------------------------------------------------------- Magic items
def magic(wb, found):
    t = Tab(wb, "Magic items", color="6A1B9A")
    t.h(1, 34)
    t.put(1, 1, 14, "Magic items", "title", edge=False)
    t.put(1, 15, 50, F('="Attuned: "&ATTUNE_USED&" of "&ATTUNE_MAX&"."&IF(ATTUNE_USED>ATTUNE_MAX," That\'s too many, so untick one.","")&IF(ITEM_CLASH<>""," Two attuned items share a slot ("&ITEM_CLASH&"), and only one can work.","")&IF(AND(TIER="Adventurer",COUNTIFS(ITEM_TIER,"Epic",ITEM_ATTUNED,TRUE)>0)," Adventurers can\'t attune epic items.","")'), "msg", edge=False)
    t.h(2, 8)
    t.band(3, 1, 50, "You got a new item")
    t.h(4, 36)
    t.put(4, 1, 16, "1. Fill in the next empty row: slot, name, tier. Choosing your own? The item finder at the bottom lists what there is.", "calcl")
    t.put(4, 17, 33, "2. Take a quick rest, then tick Attuned. The standard bonus goes into your numbers by itself.", "calcl")
    t.put(4, 34, 50, "3. If it has a power, add that to the list on the Battle tab, where you can tick off its uses.", "calcl")
    t.h(5, 8)
    t.band(6, 1, 50, "What you have", "One per slot, two rings, any number of wondrous items. One tier above you counts as 2 (GMG 174)", split=14)
    t.h(7, 20)
    for u0, u1, label in ((1, 3, "Attuned"), (4, 9, "Slot"), (10, 20, "Name"), (21, 25, "Tier"), (26, 34, "Standard bonus"), (35, 37, "Page"), (38, 50, "Quirk and notes")):
        t.put(7, u0, u1, label, "labelc" if u0 == 1 else "label")
    R0 = 8
    R1 = R0 + ITEMS - 1
    for r in range(R0, R1 + 1):
        t.h(r, 24)
        k = r - R0 + 1
        t.put(r, 1, 3, False, "yelbox")
        t.boxes.append(a1(r, 1))
        t.put(r, 4, 9, None, "yel")
        t.put(r, 10, 20, None, "yel", b=True)
        t.put(r, 21, 25, None, "yel")
        t.put(r, 26, 34, F(f'=IF(INDEX(ITEM_SLOT,{k})="","",IFERROR(SUBSTITUTE(INDEX(SLOT_TEXT,MATCH(INDEX(ITEM_SLOT,{k}),SLOT_NAME,0)),"#",IF(INDEX(ITEM_TIER,{k})="","?",INDEX(SLOT_BONUS,MATCH(INDEX(ITEM_SLOT,{k}),SLOT_NAME,0),MATCH(INDEX(ITEM_TIER,{k}),TIER_NAMES,0)))),""))'), "calcl", sz=9)
        t.put(r, 35, 37, None, "yel", sz=9)
        t.put(r, 38, 50, None, "yel", sz=9)
    for name, u in (("ITEM_ATTUNED", 1), ("ITEM_SLOT", 4), ("ITEM_NAME", 10), ("ITEM_TIER", 21), ("ITEM_PAGE", 35), ("ITEM_NOTES", 38)):
        t.name_range(name, R0, u, R1, u)
    t.rule(f"{a1(R0, 1)}:{a1(R1, 3)}", f'=${col(4)}{R0}=""', bg=WHITE, fg=WHITE)
    t.rule(f"{a1(R0, 26)}:{a1(R1, 34)}", f"=${col(1)}{R0}", bg=BLU, fg=INK, b=True)
    t.rule(f"{a1(R0, 26)}:{a1(R1, 34)}", f"=NOT(${col(1)}{R0})", fg=OFFINK)

    r = R1 + 1
    t.h(r, 8)
    t.band(r + 1, 1, 50, "One-use items", F('="At level "&LEVEL&" you start each arc with "&INDEX(POTION_QUOTA,LEVEL)&" healing potions (GMG 171)"'), split=20)
    t.h(r + 2, 20)
    for u0, u1, label in ((1, 2, "Use"), (3, 5, "Have"), (6, 16, "Name"), (17, 21, "Tier"), (22, 50, "What it does")):
        t.put(r + 2, u0, u1, label, "labelc" if u0 < 6 else "label")
    O0 = r + 3
    stock = [("Healing potion", "Adventurer", '(rules text left out)'), ("Healing potion", "Champion", '(rules text left out)'),
             ("Healing potion", "Epic", '(rules text left out)'), ("Rune", "Adventurer", '(rules text left out)')]
    for i in range(ONEUSE):
        rr = O0 + i
        t.h(rr, 24)
        n, tier, text = stock[i] if i < len(stock) else (None, None, None)
        t.put(rr, 1, 2, False, "orgbox", line="medium", lc=ORGINK)
        t.boxes.append(a1(rr, 1))
        t.put(rr, 3, 5, 0 if n else None, "grn", b=True)
        t.put(rr, 6, 16, n, "yel", b=True)
        t.put(rr, 17, 21, tier, "yel")
        t.put(rr, 22, 50, text, "yel", sz=9)
    for name, u in (("ONEUSE_USE", 1), ("ONEUSE_COUNT", 3), ("ONEUSE_NAME", 6), ("ONEUSE_TIER", 17), ("ONEUSE_TEXT", 22)):
        t.name_range(name, O0, u, O0 + ONEUSE - 1, u)
    t.rule(f"{a1(O0, 1)}:{a1(O0 + ONEUSE - 1, 2)}", f"=N(${col(3)}{O0})<1", bg=OFF, fg=OFF)

    # finder
    f = O0 + ONEUSE
    t.h(f, 8)
    t.band(f + 1, 1, 50, "Item finder", "Names, usage and page numbers from the Gamemaster's Guide, pages 178 to 190", split=20)
    t.h(f + 2, 26)
    t.put(f + 2, 1, 3, "Slot", "label")
    t.put(f + 2, 4, 11, "Any slot", "grn")
    t.put(f + 2, 12, 17, "Highest tier allowed", "label")
    t.put(f + 2, 18, 23, "Epic", "grn")
    t.put(f + 2, 24, 50, F(f'=FOUND_COUNT&" to choose from"&IF(FOUND_COUNT>{2 * FOUND},". Pick a slot to see them all; here are the first {2 * FOUND}.",".")'), "calcl")
    t.name_range("FIND_SLOT", f + 2, 4)
    t.name_range("FIND_TIER", f + 2, 18)
    t.h(f + 3, 20)
    for h0 in (1, 26):
        for off, w, label in ((0, 11, "Item"), (11, 5, "From tier"), (16, 6, "Usage"), (22, 3, "Page")):
            t.put(f + 3, h0 + off, h0 + off + w - 1, label, "label")
    for i in range(2 * FOUND):
        rr, h0 = f + 4 + i % FOUND, 1 if i < FOUND else 26
        t.h(rr, 22)
        m = found(i)
        for off, w, c in ((0, 11, "NAME"), (11, 5, "TIER"), (16, 6, "USAGE"), (22, 3, "PAGE")):
            t.put(rr, h0 + off, h0 + off + w - 1, f'=IF({m}="","",INDEX(GMG_{c},{m}))', "calcl", sz=9, wrap=False)
    t.drop([a1(x, 4) for x in range(R0, R1 + 1)], "Data!$A$40:$A$55")
    t.drop([a1(x, 21) for x in range(R0, R1 + 1)], rng_list("I", TIERS))
    t.drop([a1(x, 17) for x in range(O0, O0 + ONEUSE)], rng_list("I", TIERS))
    t.drop(a1(f + 2, 4), "Data!$A$39:$A$55")
    t.drop(a1(f + 2, 18), rng_list("I", TIERS))
    return t


# ---------------------------------------------------------------- Arc and level
def arc(wb):
    t = Tab(wb, "Arc and level", color="1565C0")
    t.h(1, 34)
    t.put(1, 1, 14, "Arc and level", "title", edge=False)
    t.put(1, 15, 50, "=LAST_ACTION", "msg", edge=False)
    t.h(2, 8)
    t.band(3, 1, 50, "Between arcs")

    def step(r, label, text, height=26):
        t.h(r, height)
        t.put(r, 1, 11, label, "label", sz=10)
        t.put(r, 12, 50, F(text), "calcl")

    t.h(4, 30)
    t.box(4, 1, s="orgbox", line="medium", lc=ORGINK)
    t.put(4, 2, 11, "Full heal-up", "orgl", sz=11)
    t.put(4, 12, 50, "Tick this first. HP, recoveries, Skulls and every use come back, and anything temporary ends.", "calcl")
    t.name_range("ACT_HEALUP", 4, 1)
    step(5, "Icons", '=IF(ICON_POINTS=0,"Set your icon dice on the Character tab.","Roll "&IF(ROLL="",ICON_POINTS&"d6",ROLL&" "&ICON_POINTS&"d6")&". Each 5 or 6 is a connection: tick a Ready box on the Character tab.")')
    step(6, "Healing potions", '="At level "&LEVEL&" you start each arc with "&INDEX(POTION_QUOTA,LEVEL)&". Set the numbers on the Magic items tab."')
    step(7, "New magic items", '="You\'ve attuned "&ATTUNE_USED&" of "&ATTUNE_MAX&". Swap or add items on the Magic items tab."')
    step(8, "Incremental advance", "If the GM gives you one, tick it below. One an arc at most, and each kind once a level.")
    t.h(9, 8)
    t.band(10, 1, 50, "Incremental advances", '=COUNTIF(ADV_ALL,TRUE)&" taken this level. Level up clears them (HH 221)"', split=26)
    t.h(11, 20)
    for u0, u1, label in ((1, 2, "Got it"), (3, 11, "Advance"), (12, 30, "The sheet does this"), (31, 50, "You do this")):
        t.put(11, u0, u1, label, "labelc" if u0 == 1 else "label")
    for i, (label, name, does, you) in enumerate(ADVANCES):
        r = 12 + i
        t.h(r, 34 if len(you) > 75 else 24)
        t.put(r, 1, 2, False, "grnbox")
        t.boxes.append(a1(r, 1))
        t.put(r, 3, 11, label, "field")
        t.put(r, 12, 30, F(does) if does else "Nothing", "calcl", sz=9, **({} if does else dict(fg=OFFINK)))
        t.put(r, 31, 50, you, "calcl", sz=9, **(dict(fg=OFFINK) if you.startswith("Nothing") else {}))
        if name:
            t.name_range(name, r, 1)
    t.name_range("ADV_ALL", 12, 1, 22, 1)
    t.rule(f"{a1(12, 1)}:{a1(22, 11)}", f"=${col(1)}12", bg=GRN2, fg=INK, b=True)
    t.h(23, 8)

    t.band(24, 1, 50, "Full level up")
    t.h(25, 30)
    t.box(25, 1, s="orgbox", line="medium", lc=ORGINK)
    t.put(25, 2, 11, F('=IF(LEVEL>=10,"Level 10 is the top","Level up to "&LEVEL+1)'), "orgl", sz=11)
    t.put(25, 12, 50, "Tick this to add a level. The numbers on the left change by themselves; then work down the list on the right.", "calcl")
    t.name_range("ACT_LEVELUP", 25, 1)
    t.h(26, 20)
    t.put(26, 1, 11, "Changes by itself", "label")
    t.put(26, 12, 17, '="Level "&LEVEL', "labelc")
    t.put(26, 18, 23, F('=IF(LEVEL>=10,"","Level "&LEVEL+1)'), "labelc")
    t.put(26, 25, 50, '="Left for you to do at level "&LEVEL', "label")
    nxt = lambda x: F(f'=IF(LEVEL>=10,"",{x})')
    preview = [
        ("Max HP", "=HP_MAX", nxt("HP_NEXT")),
        ("AC, PD, MD", '=AC&", "&PD&", "&MD', nxt('AC+1&", "&PD+1-N(ADV_PD)&", "&MD+1-N(ADV_MD)')),
        ("Initiative", f"=TEXT(INIT,{SIGNED})", nxt(f"TEXT(INIT+1-N(ADV_SKILLS),{SIGNED})")),
        ("Attacks and skill checks", '="+"&LEVEL&" from level"', nxt('"+"&LEVEL+1&" from level"')),
        ("Weapon dice", "=LEVEL", nxt("LEVEL+1")),
        ("Ability multiplier for damage", '="x"&TIER_MULT&IF(EPIC_BONUS>0," +"&EPIC_BONUS,"")', nxt('"x"&INDEX(LEVEL_TABLE,LEVEL+1,4)&IF(INDEX(LEVEL_TABLE,LEVEL+1,5)>0," +"&INDEX(LEVEL_TABLE,LEVEL+1,5),"")')),
        ("Recovery roll", "=REC_ROLL", nxt(f'LEVEL+1&"d"&CV_REC_DIE&TEXT(CON_MOD*INDEX(LEVEL_TABLE,LEVEL+1,4)+INDEX(LEVEL_TABLE,LEVEL+1,5)+BELT*(LEVEL+1)+T_RECOVERY,{SIGNED})')),
        ("Magic items you can attune", "=ATTUNE_MAX", nxt("LEVEL+1")),
    ]
    todo = [
        '=IF(OR(LEVEL=4,LEVEL=7,LEVEL=10),"Add +1 to "&IF(LEVEL=4,"three",IF(LEVEL=7,"four","five"))&" abilities under Base on the Character tab, unless you took that as an advance.","No ability increase at this level. The next is at "&IF(LEVEL<4,"4th",IF(LEVEL<7,"7th","10th"))&".")',
        '="Pick a feat: "&IF(LEVEL>=8,"adventurer, champion or epic",IF(LEVEL>=5,"adventurer or champion","adventurer"))&". Add it to the list on the Battle tab."',
        F('="Look up level "&LEVEL&" in your class\'s table for new powers, spells or talents: "&REGEXREPLACE(IFERROR(INDEX(CLASS_TABLE,CLASS_ROW,2),"your class chapter"),"p\\.","p. ")&"."'),
        "Update powers whose text has numbers that grow with your level.",
        '=IF(ATTUNE_USED<ATTUNE_MAX,"You have room to attune "&ATTUNE_MAX-ATTUNE_USED&" more magic item"&IF(ATTUNE_MAX-ATTUNE_USED=1,"","s")&".","Your magic item limit is full.")',
        "Skip anything you already took early as an incremental advance.",
        "",
        "",
    ]
    for i, ((label, now, after), do) in enumerate(zip(preview, todo)):
        r = 27 + i
        t.h(r, 30 if i < 3 else 24)
        t.put(r, 1, 11, label, "field")
        t.put(r, 12, 17, F(now), "calc")
        t.put(r, 18, 23, after, "calcb")
        if do:
            t.put(r, 25, 50, F(do), "calcl")
    t.h(35, 8)
    t.band(36, 1, 50, "Log", "The last ten things the tick boxes did, newest first", split=26)
    for r in range(37, 47):
        t.put(r, 1, 50, None, "text", sz=9)
    t.name_range("ACTION_LOG", 37, 1, 46, 1)
    return t


# ---------------------------------------------------------------- Data
def data_tab(wb, v2, items):
    ws = wb.create_sheet("Data")
    head = lambda r, c, v: put(ws, r, c, v, b=True, bg="D9D9D9")

    def put(ws, r, c, v, b=False, bg=None, fg=INK):
        x = ws.cell(r, c)
        x.value = v
        x.font = lay.Font(name="Arial", size=9, bold=b, color=fg)
        x.alignment = lay.Alignment(vertical="center")
        if bg:
            x.fill = lay.PatternFill("solid", fgColor=bg)

    put(ws, 1, 1, "Reference lists for the rest of the sheet. Leave this tab alone, except the Custom / 3rd party row (row 4) for multiclass or homebrew characters.", b=True)
    for r in range(3, 24):
        for c in range(1, 22):
            v = v2.cell(r, c).value
            (head if r == 3 else lambda *a: put(ws, *a, bg="FFF2CC" if r == 4 else None))(r, c, v)
    for c, v in enumerate(("Level", "HP multiplier", "Tier", "Ability multiplier", "Epic bonus", "Healing potions per arc"), 1):
        head(26, c, v)
    for i in range(10):
        for c in range(1, 6):
            put(ws, 27 + i, c, v2.cell(27 + i, c).value)
        put(ws, 27 + i, 6, POTIONS[i])
    for c, v in enumerate(("Any slot", *TIERS, "Standard bonus"), 1):
        head(39, c, v)
    for i, s in enumerate(SLOTS):
        for c, v in enumerate(s, 1):
            put(ws, 40 + i, c, v)
    lists = [("Bonus kinds", KINDS), ("Applies to", TARGETS), ("Lasts", LASTS), ("Usage", USAGE), ("Type", TYPES), ("Armor", ["None", "Light", "Heavy"]), ("Dice", DICE), ("Abilities", ABIL),
             ("Tiers", TIERS), ("Relationship", RELATIONS), ("Condition", [c[0] for c in CONDS]), ("To attacks", [c[1] for c in CONDS]), ("To defenses", [c[2] for c in CONDS]),
             ("Effect", [c[3] for c in CONDS]), ("", []), ("Saves", ["Easy 6+", "Normal 11+", "Hard 16+"]), ("Counter resets", RESETS), ("Highlight", HIGHLIGHT), ("Attack kinds", ["Melee", "Ranged", "Spell"]), ("On a miss", MISS)]
    for c, (label, values) in enumerate(lists, 1):
        if label:
            head(58, c, label)
        for i, v in enumerate(values):
            put(ws, 59 + i, c, v)
    for c, v in enumerate(("Slot", "Item (GMG 178-190)", "From tier", "Usage", "Page"), 24):
        head(3, c, v)
    for i, it in enumerate(items):
        for c, k in enumerate(("slot", "name", "tier", "usage", "page"), 24):
            put(ws, 4 + i, c, it[k])
    last = 3 + len(items)
    for n, ref in {
        "CLASS_TABLE": "$A$4:$U$23", "LEVEL_TABLE": "$A$27:$F$36", "POTION_QUOTA": "$F$27:$F$36", "SLOT_NAME": "$A$40:$A$55", "SLOT_BONUS": "$B$40:$D$55", "SLOT_TEXT": "$E$40:$E$55", "TIER_NAMES": rng_list("I", TIERS)[5:],
        "GMG_SLOT": f"$X$4:$X${last}", "GMG_NAME": f"$Y$4:$Y${last}", "GMG_TIER": f"$Z$4:$Z${last}", "GMG_USAGE": f"$AA$4:$AA${last}", "GMG_PAGE": f"$AB$4:$AB${last}",
    }.items():
        wb.defined_names[n] = lay.DefinedName(n, attr_text=f"Data!{ref}")
    widths = dict(A=150, B=130, C=140, D=120, E=110, F=130, G=80, N=260, T=160, U=320, X=100, Y=230, Z=80, AA=100, AB=50)
    for i in range(1, 29):
        c = lay.get_column_letter(i)
        ws.column_dimensions[c].width = lay.px(widths.get(c, 80))
    ws.freeze_panes = "B2"
    ws.sheet_properties.tabColor = "9E9E9E"
    return ws


# ---------------------------------------------------------------- Calculations
class Calc:
    """Plain list of named numbers, one row each, plus the stat totals table."""

    def __init__(self, wb):
        self.wb, self.ws = wb, wb.create_sheet("Calculations")
        self.ws.sheet_properties.tabColor = "9E9E9E"
        self.ws.sheet_view.showGridLines = False
        for i, w in enumerate((8, 170, 110, 190, 90, 90, 90, 90, 90, 30, 170, 110, 260, 30, 110, 60, 60, 60, 260, 30, 80, 80, 80), 1):
            self.ws.column_dimensions[lay.get_column_letter(i)].width = lay.px(w)

    def put(self, r, c, v, b=False, bg=None, fg=INK, fmt=None):
        x = self.ws.cell(r, c)
        x.value = F(v, 0) if isinstance(v, str) else v
        x.font = lay.Font(name="Arial", size=9, bold=b, color=fg)
        x.alignment = lay.Alignment(vertical="center")
        if bg:
            x.fill = lay.PatternFill("solid", fgColor=bg)
        if fmt:
            x.number_format = fmt

    def name(self, n, r, c, r1=None, c1=None):
        L = lay.get_column_letter
        end = f":${L(c1 or c)}${r1 or r}" if (r1 or c1) else ""
        self.wb.defined_names[n] = lay.DefinedName(n, attr_text=f"Calculations!${L(c)}${r}{end}")

    def head(self, r, c, labels):
        for i, v in enumerate(labels):
            self.put(r, c + i, v, b=True, bg="D9D9D9")


def calculations(wb):
    k = Calc(wb)
    k.put(1, 2, "Calculations: nothing to fill in here. Look here to see where a number comes from.", b=True)
    k.head(3, 2, ("Your numbers add up like this", "Also counts", "Item slots", "Bonuses", "Built in", "Magic item", "Conditions", "Total"))
    rows = [
        ("AC", "All defenses", "Armor", "=0-REC_OVER"),
        ("PD", "All defenses", "Cloak", "=N(ADV_PD)-REC_OVER"),
        ("MD", "All defenses", "Helmet", "=N(ADV_MD)-REC_OVER"),
        ("Init", None, "Boots", "=N(ADV_SKILLS)"),
        ("Melee atk", "All attacks", "Melee weapon", "=0-REC_OVER"),
        ("Ranged atk", "All attacks", "Ranged weapon", "=0-REC_OVER"),
        ("Spell atk", "All attacks", "Wand|Symbol|Staff", "=0-REC_OVER"),
        ("Melee dmg", None, "Melee weapon", 0),
        ("Ranged dmg", None, "Ranged weapon", 0),
        ("Spell dmg", None, "Wand|Symbol|Staff", 0),
        ("Saves", None, None, 0),
        ("Max HP", None, None, 0),
        ("Recovery", None, None, 0),
        ("Crit range", None, None, 0),
        ("Disengage", None, "Boots", 0),
        ("Skills", None, None, "=N(ADV_SKILLS)"),
        *[(a, None, None, 0) for a in ABIL],
    ]
    tot = {}
    for i, (target, group, slots, built) in enumerate(rows):
        r = 4 + i
        k.put(r, 2, target, b=True)
        k.put(r, 3, group)
        k.put(r, 4, slots)
        k.put(r, 5, f'=SUMIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"<>Magic item",MOD_KIND,"<>Condition",MOD_TARGET,$B{r})+IF($C{r}="",0,SUMIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"<>Magic item",MOD_KIND,"<>Condition",MOD_TARGET,$C{r}))')
        k.put(r, 6, built)
        k.put(r, 7, f'=MAX(0,MAXIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"Magic item",MOD_TARGET,$B{r}),IF($C{r}="",0,MAXIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"Magic item",MOD_TARGET,$C{r})),IF($D{r}="",0,IFERROR(MAX(FILTER(ITEM_BONUS,REGEXMATCH(ITEM_SLOT&"","^("&$D{r}&")$"))),0)))')
        cond = {"All attacks": "MINIFS(COND_ATK,COND_ON,TRUE)", "All defenses": "MINIFS(COND_DEF,COND_ON,TRUE)"}.get(group, "0")
        k.put(r, 8, f'=MIN(0,{cond},MINIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"Condition",MOD_TARGET,$B{r}),IF($C{r}="",0,MINIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"Condition",MOD_TARGET,$C{r})))')
        k.put(r, 9, f"=SUM(E{r}:H{r})", b=True)
        tot[target] = f"$I${r}"
    for ab in ABIL:
        r = int(tot[ab][3:])
        k.name(f"T_{ab}", r, 9)
    k.name("T_RECOVERY", int(tot["Recovery"][3:]), 9)
    k.name("SKILL_BONUS", int(tot["Skills"][3:]), 9)
    k.name("SAVE_BONUS", int(tot["Saves"][3:]), 9)
    k.name("DISENGAGE", int(tot["Disengage"][3:]), 9)
    k.name("TOT_TARGET", 4, 2, 3 + len(rows))
    k.name("TOT_TOTAL", 4, 9, 3 + len(rows))

    # named single numbers
    cv = lambda c: f"=INDEX(CLASS_TABLE,CLASS_ROW,{c})"
    mid = lambda c: f"INDEX(ABIL_MODS,MATCH(INDEX(CLASS_TABLE,CLASS_ROW,{c}),ABIL_NAMES,0))"
    singles = [
        ("From your class", None, None),
        ("Row in the class table", "CLASS_ROW", "=MATCH(CLASS,INDEX(CLASS_TABLE,0,1),0)"),
        ("HP base", "CV_HP_BASE", cv(3)),
        ("Armor AC", "CV_ARMOR_AC", '=INDEX(CLASS_TABLE,CLASS_ROW,IF(ARMOR="Heavy",6,IF(ARMOR="Light",5,4)))'),
        ("Shield AC", "CV_SHIELD_AC", "=IF(SHIELD,INDEX(CLASS_TABLE,CLASS_ROW,7),0)"),
        ("Armor and shield, to hit", "ARMOR_PENALTY", '=IF(ARMOR="Heavy",INDEX(CLASS_TABLE,CLASS_ROW,9),IF(ARMOR="Light",INDEX(CLASS_TABLE,CLASS_ROW,8),0))+IF(SHIELD,INDEX(CLASS_TABLE,CLASS_ROW,10),0)'),
        ("PD base", "CV_PD_BASE", cv(11)),
        ("MD base", "CV_MD_BASE", cv(12)),
        ("Middle ability mod for AC", "CV_MID_AC", f"=MEDIAN({mid(13)},{mid(14)},{mid(15)})"),
        ("Middle ability mod for PD", "CV_MID_PD", "=MEDIAN(STR_MOD,CON_MOD,DEX_MOD)"),
        ("Middle ability mod for MD", "CV_MID_MD", "=MEDIAN(INT_MOD,WIS_MOD,CHA_MOD)"),
        ("Recoveries", "REC_MAX", cv(16)),
        ("Recovery die", "CV_REC_DIE", cv(17)),
        ("Miss damage", "CV_MISS", cv(18)),
        ("Skulls that kill you", "SKULL_MAX", cv(19)),
        ("From your level", None, None),
        ("Tier", "TIER", "=INDEX(LEVEL_TABLE,LEVEL,3)"),
        ("HP multiplier", "CV_HP_MULT", "=INDEX(LEVEL_TABLE,MIN(10,LEVEL+N(ADV_HP)),2)"),
        ("Ability multiplier for damage", "TIER_MULT", "=IF(OR(LEVEL>=8,AND(ADV_MULT,LEVEL>=7)),4,IF(OR(LEVEL>=5,AND(ADV_MULT,LEVEL>=4)),2,1))"),
        ("Epic bonus to damage", "EPIC_BONUS", "=INDEX(LEVEL_TABLE,LEVEL,5)"),
        ("Magic items you can attune", "ATTUNE_MAX", "=LEVEL+N(ADV_ITEM)"),
        ("Magic items attuned", "ATTUNE_USED", "=SUM(ITEM_COST)"),
        ("Icon dice", "ICON_POINTS", "=SUM(ICON_DICE)"),
        ("Results", None, None),
        ("Max HP", "HP_MAX", f"=(CV_HP_BASE+CON_MOD)*CV_HP_MULT+{tot['Max HP']}"),
        ("Max HP next level", "HP_NEXT", f"=(CV_HP_BASE+CON_MOD)*INDEX(LEVEL_TABLE,MIN(10,LEVEL+1),2)+{tot['Max HP']}"),
        ("Staggered at", "STAGGERED_AT", "=INT(HP_MAX/2)"),
        ("Dead at", "HP_DEAD", "=-INT(HP_MAX/2)"),
        ("AC", "AC", f"=CV_ARMOR_AC+CV_SHIELD_AC+CV_MID_AC+LEVEL+{tot['AC']}"),
        ("PD", "PD", f"=CV_PD_BASE+CV_MID_PD+LEVEL+{tot['PD']}"),
        ("MD", "MD", f"=CV_MD_BASE+CV_MID_MD+LEVEL+{tot['MD']}"),
        ("Initiative", "INIT", f"=DEX_MOD+LEVEL+{tot['Init']}"),
        ("Crit on", "CRIT_ON", f'=IF({tot["Crit range"]}=0,"20",20-{tot["Crit range"]}&"+")'),
        ("Belt, per level", "BELT", '=IFERROR(MAX(FILTER(ITEM_BONUS,ITEM_SLOT="Belt")),0)'),
        ("Recovery bonus", "REC_BONUS", "=CON_DMG+BELT*LEVEL+T_RECOVERY"),
        ("Recovery dice", "REC_DICE", '=LEVEL&"d"&CV_REC_DIE'),
        ("Recovery roll", "REC_ROLL", f"=REC_DICE&TEXT(REC_BONUS,{SIGNED})"),
        ("Recovery average", "REC_AVG", "=ROUND(LEVEL*(CV_REC_DIE+1)/2+REC_BONUS,0)"),
        ("Two attuned in one slot", "ITEM_CLASH", '=IFERROR(INDEX(FILTER(ITEM_SLOT,ITEM_ATTUNED=TRUE,ITEM_SLOT<>"Wondrous",COUNTIFS(ITEM_SLOT,ITEM_SLOT,ITEM_ATTUNED,TRUE)>IF(ITEM_SLOT="Ring",2,1)),1),"")'),
        ("Kept by the script", None, None),
        ("Damage taken", "HP_DMG", None),
        ("Recoveries overspent", "REC_OVER", 0),
        ("Rallied this battle", "RALLIED", False),
    ]
    k.head(3, 11, ("Named numbers", "Value", "Use the name in your own formulas"))
    for i, (label, name, v) in enumerate(singles):
        r = 4 + i
        if name is None:
            k.head(r, 11, (label, "", ""))
            continue
        k.put(r, 11, label)
        k.put(r, 12, v, b=True)
        k.put(r, 13, name, fg=MUTED)
        k.name(name, r, 12)
    # abilities as lists, for lookups
    r = 4 + len(rows) + 2
    k.head(r, 2, ("Abilities", "Mod", "Damage"))
    for i, ab in enumerate(ABIL):
        k.put(r + 1 + i, 2, ab)
        k.put(r + 1 + i, 3, f"={ab}_MOD")
        k.put(r + 1 + i, 4, f"={ab}_DMG")
    k.name("ABIL_NAMES", r + 1, 2, r + 6)
    k.name("ABIL_MODS", r + 1, 3, r + 6)
    k.name("ABIL_DMGS", r + 1, 4, r + 6)
    # attack lines
    r += 9
    k.head(r, 2, ("Attack lines", "To hit", "Dice", "Damage +", "Average", "On a miss"))
    for i in range(ATTACKS):
        q, n = r + 1 + i, i + 1
        g = lambda c: f"INDEX({c},{n})"
        total = lambda what: f'INDEX(TOT_TOTAL,MATCH({g("ATK_KIND")}&" {what}",TOT_TARGET,0))'
        k.put(q, 2, f'={g("ATK_NAME")}&""')
        k.put(q, 3, f'=IF(B{q}="",0,IFERROR(INDEX(ABIL_MODS,MATCH({g("ATK_HIT")},ABIL_NAMES,0)),0)+LEVEL+IFERROR({total("atk")},0)+ARMOR_PENALTY+N({g("ATK_PLUS_HIT")}))')
        k.put(q, 4, f'=IF(REGEXMATCH({g("ATK_DICE")}&"","^d\\d+$"),LEVEL&{g("ATK_DICE")},{g("ATK_DICE")}&"")')
        k.put(q, 5, f'=IF(B{q}="",0,IFERROR(INDEX(ABIL_DMGS,MATCH({g("ATK_DMG")},ABIL_NAMES,0)),0)+IFERROR({total("dmg")},0)+N({g("ATK_PLUS_DMG")}))')
        k.put(q, 6, f'=IF(D{q}="","",IFERROR(ROUND(VALUE(REGEXEXTRACT(D{q},"^(\\d+)d"))*(VALUE(REGEXEXTRACT(D{q},"d(\\d+)"))+1)/2+E{q},0),""))')
        k.put(q, 7, f'=IF({g("ATK_MISS")}="Level",IF(CV_MISS="Yes",LEVEL,0),IF(OR({g("ATK_MISS")}="",{g("ATK_MISS")}="None"),0,IF({g("ATK_MISS")}="Half","half",{g("ATK_MISS")})))')
    for name, c in (("ATK_HIT_TOTAL", 3), ("ATK_ROLL", 4), ("ATK_DMG_TOTAL", 5), ("ATK_AVG", 6), ("ATK_MISS_OUT", 7)):
        k.name(name, r + 1, c, r + ATTACKS)
    # magic items
    r += ATTACKS + 2
    k.head(r, 2, ("Magic item rows", "Bonus", "Counts against your limit"))
    for i in range(ITEMS):
        q, n = r + 1 + i, i + 1
        tier = f"MATCH(INDEX(ITEM_TIER,{n}),TIER_NAMES,0)"
        k.put(q, 2, f'=INDEX(ITEM_NAME,{n})&""')
        k.put(q, 3, f"=IF(INDEX(ITEM_ATTUNED,{n}),IFERROR(INDEX(SLOT_BONUS,MATCH(INDEX(ITEM_SLOT,{n}),SLOT_NAME,0),{tier}),0),0)")
        k.put(q, 4, f"=IF(INDEX(ITEM_ATTUNED,{n}),IF(IFERROR({tier},1)>MATCH(TIER,TIER_NAMES,0),2,1),0)")
    k.name("ITEM_BONUS", r + 1, 3, r + ITEMS)
    k.name("ITEM_COST", r + 1, 4, r + ITEMS)
    # conditions
    k.head(3, 15, ("Condition", "On", "Attacks", "Defenses", "Effect"))
    for i, _ in enumerate(CONDS):
        q = 4 + i
        k.put(q, 15, f"=Data!$K${59 + i}")
        k.put(q, 16, f"=Battle!{a1(5, 7 + 4 * i, True)}")
        k.put(q, 17, f"=Data!$L${59 + i}")
        k.put(q, 18, f"=Data!$M${59 + i}")
        k.put(q, 19, f"=Data!$N${59 + i}")
    for name, c in (("COND_NAME", 15), ("COND_ON", 16), ("COND_ATK", 17), ("COND_DEF", 18), ("COND_EFFECT", 19)):
        k.name(name, 4, c, 3 + len(CONDS))
    # script flags for the bonus rows
    n = MODS_STRIP + 1 + MODS_ON
    k.head(18, 15, ("Bonus row", "Skip", "Quick"))
    for i in range(n):
        k.put(19 + i, 15, i + 1)
        k.put(19 + i, 16, False)
        k.put(19 + i, 17, False)
    k.name("MOD_SKIP", 19, 16, 18 + n)
    k.name("MOD_QUICK", 19, 17, 18 + n)
    # item finder
    k.head(3, 21, ("Finder rows", "Matches"))
    hit = '(FIND_SLOT="Any slot")+(GMG_SLOT=FIND_SLOT)+(GMG_SLOT="Any weapon")*REGEXMATCH(FIND_SLOT,"weapon")+(GMG_SLOT="Ammunition")*(FIND_SLOT="Ranged weapon")'
    k.put(4, 21, f"=IFERROR(FILTER(ROW(GMG_NAME)-3,{hit},MATCH(GMG_TIER,TIER_NAMES,0)<=MATCH(FIND_TIER,TIER_NAMES,0)),\"\")")
    k.put(4, 22, "=COUNT($U$4:$U$200)")
    k.name("FOUND_COUNT", 4, 22)
    return k


def tidy_items(items):
    """Sort the items by slot, then name. The original also tidied names from the book; that list was removed."""
    order = {s[0]: k for k, s in enumerate(SLOTS)} | {"Any weapon": 3.5, "Ammunition": 4.5}
    return sorted(items, key=lambda i: (order[i["slot"]], i["name"].lower()))


def build(path, char=None):
    wb = Workbook()
    wb.remove(wb.active)
    items = tidy_items(yaml.safe_load(open(f"{V3}/items.yaml")))
    tabs = [battle(wb), character(wb), magic(wb, lambda i: f"Calculations!$U${4 + i}"), arc(wb)]
    data_tab(wb, load_workbook(f"{V3}/v2.xlsx")["Data"], items)
    calculations(wb)
    from fill3 import sample, from_v2

    (from_v2 if char else sample)(wb, char)
    wb.save(path)
    names = {}
    for n, d in wb.defined_names.items():
        tab, ref = d.attr_text.rsplit("!", 1)
        c = wb[tab.strip("'")][ref.replace("$", "")]
        first, last = (c[0][0], c[-1][-1]) if isinstance(c, tuple) and isinstance(c[0], tuple) else (c[0], c[-1]) if isinstance(c, tuple) else (c, c)
        names[n] = [tab.strip("'"), first.row, first.column, last.row - first.row + 1, last.column - first.column + 1]
    json.dump(dict(names=names, boxes={t.name: t.boxes for t in tabs}, conds=[c[0] for c in CONDS]), open(f"{V3}/layout.json", "w"))
    return wb, tabs


if __name__ == "__main__":
    build(sys.argv[1], json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None)
    bad = [x for x in lay.contrast_report() if x[0] < x[1] and x[2] != x[3]]
    print("contrast problems:", bad or "none")
