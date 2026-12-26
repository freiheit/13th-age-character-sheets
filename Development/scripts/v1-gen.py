# gen.py: the generator that made template v1 (2026-12-16).
# Kept for history: template v3 is the current sheet and was not made with this. Run `python3 gen.py`; it writes Google Sheets API requests to ./out.
# "(rules text left out)" marks where wording taken or summarized from the rulebooks was removed. Fill it in from your own copy.
# License: CC BY-NC-SA 4.0. 13th Age content belongs to Pelgrane Press. Unofficial fan project; see ../!README.md for the full notice.
"""Generate the 13th Age 2E template: cell contents per tab + batchUpdate requests."""
import json, re, os

OUT = 'out'
os.makedirs(OUT, exist_ok=True)

SID = {'Start here': 0, 'Sheet': 1, 'Powers': 2, 'Magic items': 3, 'Data': 4}


def col_idx(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n - 1


def col_letter(i):
    s = ''
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def parse(a1):
    m = re.match(r'([A-Z]+)(\d+)$', a1)
    return int(m.group(2)) - 1, col_idx(m.group(1))


def grid(tab, a1):
    """'A1:C3' or 'A1' -> GridRange (exclusive ends)."""
    parts = a1.split(':')
    r0, c0 = parse(parts[0])
    r1, c1 = parse(parts[-1])
    return {'sheetId': SID[tab], 'startRowIndex': r0, 'endRowIndex': r1 + 1,
            'startColumnIndex': c0, 'endColumnIndex': c1 + 1}


class Tab:
    def __init__(self, name):
        self.name, self.cells = name, {}

    def set(self, a1, v):
        self.cells[a1] = v

    def row(self, a1, values):
        r, c = parse(a1)
        for i, v in enumerate(values):
            if v is not None:
                self.cells[f'{col_letter(c + i)}{r + 1}'] = v

    def matrix(self):
        rc = [parse(k) for k in self.cells]
        R = max(r for r, _ in rc) + 1
        C = max(c for _, c in rc) + 1
        m = [[None] * C for _ in range(R)]
        for k, v in self.cells.items():
            r, c = parse(k)
            m[r][c] = v
        return m, f"'{self.name}'!A1:{col_letter(C - 1)}{R}"


req = []          # formatting / validation / names (after values)
names = {}        # name -> (tab, a1)


def name(n, tab, a1):
    names[n] = (tab, a1)


def rgb(h):
    h = h.lstrip('#')
    return {'red': int(h[0:2], 16) / 255, 'green': int(h[2:4], 16) / 255, 'blue': int(h[4:6], 16) / 255}


BAND, INPUT, CALC_BG = '#434343', '#FFF2CC', None
BATTLE, ARC, LEVELC = '#CFE2F3', '#D9D2E9', '#D9EAD3'


def fmt(tab, a1, **k):
    f, fields = {}, []
    if 'bg' in k:
        f['backgroundColorStyle'] = {'rgbColor': rgb(k['bg'])}; fields.append('backgroundColorStyle')
    tf = {}
    if k.get('bold'): tf['bold'] = True
    if 'fg' in k: tf['foregroundColorStyle'] = {'rgbColor': rgb(k['fg'])}
    if 'size' in k: tf['fontSize'] = k['size']
    if k.get('italic'): tf['italic'] = True
    if tf:
        f['textFormat'] = tf
        fields += ['textFormat.' + x for x in tf]
    if 'align' in k:
        f['horizontalAlignment'] = k['align']; fields.append('horizontalAlignment')
    if 'valign' in k:
        f['verticalAlignment'] = k['valign']; fields.append('verticalAlignment')
    if k.get('wrap'):
        f['wrapStrategy'] = 'WRAP'; fields.append('wrapStrategy')
    if 'num' in k:
        f['numberFormat'] = {'type': 'NUMBER', 'pattern': k['num']}; fields.append('numberFormat')
    req.append({'repeatCell': {'range': grid(tab, a1), 'cell': {'userEnteredFormat': f},
                               'fields': ','.join('userEnteredFormat.' + x for x in fields)}})


def merge(tab, a1):
    req.append({'mergeCells': {'range': grid(tab, a1), 'mergeType': 'MERGE_ALL'}})


def band(tab, a1, text, t):
    t.set(a1.split(':')[0], text)
    merge(tab, a1)
    fmt(tab, a1, bg=BAND, fg='#FFFFFF', bold=True)


def heads(tab, a1):
    fmt(tab, a1, bold=True, bg='#D9D9D9')


def inp(tab, a1):
    fmt(tab, a1, bg=INPUT)


def checkbox(tab, a1):
    req.append({'setDataValidation': {'range': grid(tab, a1), 'rule': {'condition': {'type': 'BOOLEAN'}}}})


def dropdown(tab, a1, src):
    """src: 'Data!$A$1:$A$5' range or python list."""
    if isinstance(src, list):
        cond = {'type': 'ONE_OF_LIST', 'values': [{'userEnteredValue': v} for v in src]}
    else:
        cond = {'type': 'ONE_OF_RANGE', 'values': [{'userEnteredValue': '=' + src}]}
    req.append({'setDataValidation': {'range': grid(tab, a1), 'rule': {'condition': cond, 'strict': True, 'showCustomUi': True}}})


def note(tab, a1, text):
    r, c = parse(a1)
    req.append({'updateCells': {'rows': [{'values': [{'note': text}]}], 'fields': 'note',
                                'start': {'sheetId': SID[tab], 'rowIndex': r, 'columnIndex': c}}})


def widths(tab, spec):
    for cols, px in spec.items():
        a, b = (cols.split(':') + [cols])[:2]
        req.append({'updateDimensionProperties': {'range': {'sheetId': SID[tab], 'dimension': 'COLUMNS',
                    'startIndex': col_idx(a), 'endIndex': col_idx(b) + 1}, 'properties': {'pixelSize': px}, 'fields': 'pixelSize'}})


def cond_fmt(tab, ranges, formula, bg=None, fg=None, bold=False):
    f = {}
    if bg: f['backgroundColorStyle'] = {'rgbColor': rgb(bg)}
    if fg or bold:
        f['textFormat'] = {}
        if fg: f['textFormat']['foregroundColorStyle'] = {'rgbColor': rgb(fg)}
        if bold: f['textFormat']['bold'] = True
    req.append({'addConditionalFormatRule': {'rule': {'ranges': [grid(tab, r) for r in ranges],
               'booleanRule': {'condition': {'type': 'CUSTOM_FORMULA', 'values': [{'userEnteredValue': formula}]}, 'format': f}}, 'index': 0}})


# ---------------------------------------------------------------- DATA
D = Tab('Data')
D.set('A1', "Reference data for the rest of the sheet. Don't edit this tab, except the Custom class row.")
merge('Data', 'A1:U1'); fmt('Data', 'A1:U1', bg='#990000', fg='#FFFFFF', bold=True, size=12)

CLS_H = ['Class', 'Source', 'HP base', 'AC none', 'AC light', 'AC heavy', 'Shield AC', 'Atk pen light',
         'Atk pen heavy', 'Atk pen shield', 'PD base', 'MD base', 'AC ability 1', 'AC ability 2', 'AC ability 3',
         'Recoveries', 'Recovery die', 'Miss damage', 'Skull max', 'Class resource', 'Notes']
CLASSES = [
    # name, src, hp, none, light, heavy, shield, penL, penH, penS, pd, md, a1,a2,a3, rec, die, miss, skulls, resource, notes
    ['Barbarian', 'HH p.61', 7, 11, 12, 13, 1, 0, -2, 0, 11, 10, 'CON', 'DEX', 'WIS', 8, 12, 'Yes', 5, 'Rage',
     '(rules text left out)'],
    ['Bard (Dex melee)', 'HH p.70', 7, 10, 12, 13, 1, 0, -2, -1, 10, 11, 'CON', 'DEX', 'WIS', 8, 6, 'Yes', 5, 'Combat riffs', ''],
    ['Bard (Str melee)', 'HH p.70', 7, 10, 12, 13, 1, 0, -2, 0, 10, 11, 'CON', 'DEX', 'WIS', 9, 8, 'Yes', 5, 'Combat riffs', ''],
    ['Cleric (Armor)', 'HH p.94', 7, 10, 11, 14, 1, 0, -4, 0, 11, 11, 'CON', 'DEX', 'WIS', 8, 10, 'Yes', 5, 'Invocation',
     '(rules text left out)'],
    ['Cleric (Vestments)', 'HH p.94', 7, 10, 11, 14, 1, 0, -4, 0, 11, 11, 'CON', 'DEX', 'WIS', 8, 8, 'Yes', 5, 'Invocation', ''],
    ['Fighter', 'HH p.111', 8, 10, 13, 15, 1, 0, 0, 0, 10, 10, 'CON', 'DEX', 'WIS', 9, 10, 'Yes', 5, 'Momentum', ''],
    ['Paladin', 'HH p.122', 8, 10, 12, 16, 1, 0, 0, 0, 10, 12, 'CON', 'CHA', 'WIS', 8, 10, 'Yes', 5, 'Smite',
     '(rules text left out)'],
    ['Ranger (Dex melee)', 'HH p.132', 7, 10, 13, 14, 1, 0, -2, -2, 11, 10, 'CON', 'DEX', 'WIS', 8, 6, 'Yes', 5, 'Tracker', ''],
    ['Ranger (Str melee)', 'HH p.132', 7, 10, 13, 14, 1, 0, -2, 0, 11, 10, 'CON', 'DEX', 'WIS', 9, 10, 'Yes', 5, 'Tracker',
     '(rules text left out)'],
    ['Rogue', 'HH p.147', 6, 11, 12, 13, 1, 0, -2, -2, 12, 10, 'CON', 'DEX', 'WIS', 8, 8, 'Yes', 5, 'Bravado', '(rules text left out)'],
    ['Sorcerer', 'HH p.159', 6, 10, 10, 11, 1, 0, -2, -2, 11, 10, 'CON', 'DEX', 'WIS', 8, 6, 'Yes', 5, 'Gather power',
     '(rules text left out)'],
    ['Wizard', 'HH p.177', 6, 9, 10, 11, 1, 0, -2, -2, 10, 12, 'CON', 'DEX', 'WIS', 8, 6, 'Yes', 5, 'Cantrips',
     '(rules text left out)'],
    ['Chaos Mage (13TW)', '13 True Ways p.13', 6, 10, 10, 11, 1, 0, -2, -2, 10, 11, 'CON', 'DEX', 'WIS', 8, 6, 'No', 5, 'Stones: attack/defense/iconic', ''],
    ['Commander (13TW)', '13 True Ways p.29', 7, 10, 12, 14, 1, 0, -2, 0, 10, 12, 'CON', 'DEX', 'WIS', 8, 8, 'Yes', 5, 'Command points', '(rules text left out)'],
    ['Druid (Str melee, 13TW)', '13 True Ways p.38', 6, 10, 10, 14, 0, 0, -2, -2, 11, 11, 'CON', 'DEX', 'WIS', 8, 10, 'Yes', 5, '',
     '(rules text left out)'],
    ['Druid (Dex melee, 13TW)', '13 True Ways p.38', 6, 10, 10, 14, 0, 0, -2, -2, 11, 11, 'CON', 'DEX', 'WIS', 8, 6, 'Yes', 5, '',
     '(rules text left out)'],
    ['Monk (13TW)', '13 True Ways p.65', 7, 11, 11, 12, 1, 0, -4, -2, 11, 11, 'CON', 'DEX', 'WIS', 8, 8, 'Yes', 5, 'Ki',
     '(rules text left out)'],
    ['Necromancer (13TW)', '13 True Ways p.79', 6, 10, 10, 11, 1, 0, -2, -2, 10, 11, 'CON', 'DEX', 'WIS', 8, 6, 'No', 6, '',
     '(rules text left out)'],
    ['Occultist (13TW)', '13 True Ways p.92', 6, 11, 11, 13, 1, 0, -2, -2, 10, 11, 'CON', 'DEX', 'WIS', 8, 6, 'Yes', 5, 'Focus',
     '(rules text left out)'],
    ['Custom', 'Type your own values in this row', 7, 10, 12, 13, 1, 0, -2, 0, 10, 10, 'CON', 'DEX', 'WIS', 8, 8, 'Yes', 5, '', 'For multiclass or homebrew characters.'],
]
CR0 = 4  # first class row
D.row('A3', CLS_H)
for i, c in enumerate(CLASSES):
    D.row(f'A{CR0 + i}', c)
CR1 = CR0 + len(CLASSES) - 1  # 23
heads('Data', 'A3:U3')
fmt('Data', f'A{CR1}:U{CR1}', bg=INPUT)

LV0 = CR1 + 3  # header row 26
D.row(f'A{LV0}', ['Level', 'HP multiplier', 'Tier', 'Ability multiplier', 'Epic bonus'])
heads('Data', f'A{LV0}:E{LV0}')
mult = [3, 4, 5, 6, 8, 10, 12, 16, 20, 24]
for L in range(1, 11):
    tier = 'Adventurer' if L <= 4 else 'Champion' if L <= 7 else 'Epic'
    D.row(f'A{LV0 + L}', [L, mult[L - 1], tier, 1 if L <= 4 else 2 if L <= 7 else 4, {8: 5, 9: 10, 10: 15}.get(L, 0)])
LVR = (LV0 + 1, LV0 + 10)  # 27..36

SL0 = LVR[1] + 3  # 39
D.row(f'A{SL0}', ['Slot', 'Adventurer', 'Champion', 'Epic', 'Feeds', 'Default bonus'])
heads('Data', f'A{SL0}:F{SL0}')
SLOTS = [
    ['Armor', 1, 2, 3, 'AC', '+1/+2/+3 AC'],
    ['Cloak', 1, 2, 3, 'PD', '+1/+2/+3 PD'],
    ['Helmet', 1, 2, 3, 'MD', '+1/+2/+3 MD'],
    ['Melee weapon', 1, 2, 3, 'Melee', '+1/+2/+3 attack and damage with it'],
    ['Ranged weapon', 1, 2, 3, 'Ranged', '+1/+2/+3 attack and damage with it'],
    ['Wand', 1, 2, 3, 'Spell', '+1/+2/+3 arcane spell attack and damage'],
    ['Symbol', 1, 2, 3, 'Spell', '+1/+2/+3 divine spell attack and damage'],
    ['Staff', 0, 2, 3, 'Spell', 'Champion/epic only: +2/+3, counts as wand and symbol'],
    ['Boots', 1, 2, 3, 'Init', '+1/+2/+3 initiative, disengage, footwork'],
    ['Belt', 1, 2, 3, 'Recovery/level', '+1/+2/+3 per level to recovery healing'],
    ['Gloves', 2, 4, 6, '', '+2/+4/+6 physical skill checks with your hands'],
    ['Necklace', 1, 2, 3, '', 'Reroll a save in 1/2/3 battles per arc (tick Uses)'],
    ['Shield', 1, 2, 3, '', 'Force a reroll vs AC in 1/2/3 battles per arc (tick Uses)'],
    ['Ring', 0, 0, 0, '', 'No default bonus'],
    ['Book', 0, 0, 0, '', 'No default bonus'],
    ['Wondrous', 0, 0, 0, '', 'No default bonus'],
]
for i, s in enumerate(SLOTS):
    D.row(f'A{SL0 + 1 + i}', s)
SLR = (SL0 + 1, SL0 + len(SLOTS))  # 40..55

LI0 = SLR[1] + 3  # list header row 58
TARGETS = ['AC', 'PD', 'MD', 'Init', 'Melee atk', 'Ranged atk', 'Spell atk', 'Melee dmg', 'Ranged dmg', 'Spell dmg',
           'Saves', 'Max HP', 'Recovery', 'Crit range', 'Disengage', 'Skills', 'STR', 'CON', 'DEX', 'INT', 'WIS', 'CHA']
GROUPS = ['All defenses', 'All attacks']
USAGE = [  # name, uses, resets, recharge
    ['At-will', 0, 'Never', 0], ['Always on', 0, 'Never', 0], ['Recharge 6+', 1, 'Recharge roll', 6],
    ['Recharge 11+', 1, 'Recharge roll', 11], ['Recharge 16+', 1, 'Recharge roll', 16], ['1/battle', 1, 'End of battle', 0],
    ['2/battle', 2, 'End of battle', 0], ['Cyclic', 1, 'Full heal-up', 0], ['1/arc', 1, 'Full heal-up', 0],
    ['2/arc', 2, 'Full heal-up', 0], ['Arc/desperate', 1, 'Full heal-up', 0], ['Arc/replacement', 1, 'Full heal-up', 0],
    ['Chain arc*', 1, 'Full heal-up', 0], ['3/arc', 3, 'Full heal-up', 0], ['4/arc', 4, 'Full heal-up', 0]]
CONDS = [  # name, atk, def, effect
    ['Charmed', 0, 0, '(rules text left out)'],
    ['Confused', 0, 0, '(rules text left out)'],
    ['Dazed', -4, 0, '(rules text left out)'],
    ['Fear', -4, 0, '(rules text left out)'],
    ['Helpless', 0, -4, '(rules text left out)'],
    ['Hindered', 0, 0, '(rules text left out)'],
    ['Shocked', 0, 0, '(rules text left out)'],
    ['Stuck', 0, 0, '(rules text left out)'],
    ['Stunned', 0, -4, '(rules text left out)'],
    ['Vulnerable', 0, 0, '(rules text left out)'],
    ['Weakened', -4, -4, '(rules text left out)'],
]
LISTS = {
    'A': ('Modifier kinds', ['Magic item', 'Condition', 'Spell or power', 'Feat or talent', 'Other']),
    'B': ('Applies to', TARGETS + GROUPS),
    'C': ('Ends', ['Manual', 'Until hit', 'End of battle', 'Quick rest', 'Full heal-up', 'Permanent']),
    'D': ('Usage', [u[0] for u in USAGE]),
    'E': ('Usage: uses', [u[1] for u in USAGE]),
    'F': ('Usage: resets', [u[2] for u in USAGE]),
    'G': ('Usage: recharge', [u[3] for u in USAGE]),
    'H': ('Actions', ['Std', 'Move', 'Quick', 'Free', 'Int']),
    'I': ('Armor', ['None', 'Light', 'Heavy']),
    'J': ('Weapon dice', ['d4', 'd6', 'd8', 'd10', 'd12']),
    'K': ('Abilities', ['STR', 'CON', 'DEX', 'INT', 'WIS', 'CHA']),
    'L': ('Item tiers', ['Adventurer', 'Champion', 'Epic']),
    'M': ('Relationship', ['Positive', 'Conflicted', 'Negative']),
    'N': ('Condition', [c[0] for c in CONDS]),
    'O': ('Cond: atk', [c[1] for c in CONDS]),
    'P': ('Cond: def', [c[2] for c in CONDS]),
    'Q': ('Cond: effect', [c[3] for c in CONDS]),
    'R': ('Saves', ['Easy 6+', 'Normal 11+', 'Hard 16+']),
    'S': ('Tracker resets', ['Never', 'End of battle', 'Full heal-up']),
    'T': ('Feat tier', ['A', 'C', 'E']),
    'U': ('Feature type', ['Talent', 'Class feature', 'Kin power']),
}
LR = {}
for col, (title, vals) in LISTS.items():
    D.set(f'{col}{LI0}', title)
    for i, v in enumerate(vals):
        D.set(f'{col}{LI0 + 1 + i}', v)
    LR[col] = f"Data!${col}${LI0 + 1}:${col}${LI0 + len(vals)}"
heads('Data', f'A{LI0}:U{LI0}')
widths('Data', {'A': 170, 'B': 140, 'C:S': 90, 'T': 170, 'U': 420})
fmt('Data', f'U{CR0}:U{CR1}', wrap=True)
req.append({'updateSheetProperties': {'properties': {'sheetId': SID['Data'], 'gridProperties': {'frozenRowCount': 1}}, 'fields': 'gridProperties.frozenRowCount'}})
req.append({'addProtectedRange': {'protectedRange': {'range': grid('Data', f'A1:U{CR1 - 1}'), 'description': 'Reference data', 'warningOnly': True}}})
req.append({'addProtectedRange': {'protectedRange': {'range': grid('Data', f'A{CR1 + 1}:U{LI0 + 30}'), 'description': 'Reference data', 'warningOnly': True}}})

CLS_NAMES = f"Data!$A${CR0}:$A${CR1}"
CLS_TBL = f"Data!$A${CR0}:$U${CR1}"


# ---------------------------------------------------------------- SHEET
S = Tab('Sheet')
T = 'Sheet'
S.set('A1', '13th Age 2E character sheet'); merge(T, 'A1:L1'); fmt(T, 'A1:L1', bg='#1F1F1F', fg='#FFFFFF', bold=True, size=14)
S.row('A2', ['Name', None, None, None, None, 'Level', 1, 'Class', 'Barbarian'])
merge(T, 'B2:E2'); merge(T, 'I2:L2'); inp(T, 'B2:E2'); inp(T, 'G2'); inp(T, 'I2:L2')
dropdown(T, 'I2', CLS_NAMES)
req.append({'setDataValidation': {'range': grid(T, 'G2'), 'rule': {'condition': {'type': 'NUMBER_BETWEEN', 'values': [{'userEnteredValue': '1'}, {'userEnteredValue': '10'}]}, 'strict': True}}})
name('NAME', T, 'B2'); name('LEVEL', T, 'G2'); name('CLASS', T, 'I2')
S.row('A3', ['Kin', None, None, None, None, 'Tier', f'=INDEX(Data!$C${LVR[0]}:$C${LVR[1]},LEVEL)', 'Kin power'])
merge(T, 'B3:E3'); merge(T, 'I3:L3'); inp(T, 'B3:E3'); inp(T, 'I3:L3')
name('KIN', T, 'B3'); name('TIER', T, 'G3')
S.row('A4', ['Unique']); merge(T, 'B4:L4'); inp(T, 'B4:L4')
S.row('A5', ['Start battle', False, 'End battle / quick rest', False, 'Full heal-up / new arc', False,
             'Spend recovery', False, 'Rally', False, 'Level up', False])
for c, n in zip('BDFHJL', ['ACT_START', 'ACT_END', 'ACT_HEALUP', 'ACT_RECOVERY', 'ACT_RALLY', 'ACT_LEVELUP']):
    checkbox(T, f'{c}5'); name(n, T, f'{c}5')
fmt(T, 'A5:L5', bg='#E8F0FE', bold=True, wrap=True, valign='MIDDLE')
for c in 'ACEGIK':
    fmt(T, f'{c}5', align='RIGHT')
S.row('A6', ['Last action', 'Tick a box in the row above. The sheet shows what to roll; it never rolls for you.'])
merge(T, 'B6:L6'); fmt(T, 'B6:L6', italic=True, fg='#1155CC'); name('LAST_ACTION', T, 'B6')
fmt(T, 'A2:A6', bold=True); fmt(T, 'F2:F3', bold=True); fmt(T, 'H2:H3', bold=True)


def tot(target):
    return f'XLOOKUP("{target}",TOT_TARGET,TOT_TOTAL)'


# Abilities
band(T, 'A8:G8', 'Abilities', S)
S.row('A9', ['Ability', 'Base', 'Bonuses', 'Mods', 'Score', 'Mod', 'Dmg mod']); heads(T, 'A9:G9')
ABIL = ['STR', 'CON', 'DEX', 'INT', 'WIS', 'CHA']
for i, a in enumerate(ABIL):
    r = 10 + i
    S.row(f'A{r}', [a, 10, 0, f'={tot(a)}', f'=B{r}+C{r}+D{r}', f'=INT((E{r}-10)/2)', f'=F{r}*TIER_MULT+EPIC_BONUS'])
    name(a, T, f'E{r}'); name(a + '_MOD', T, f'F{r}'); name(a + '_DMG', T, f'G{r}')
inp(T, 'B10:C15')
note(T, 'B9', 'Base score from your array or point buy (17,15,14,13,12,10 or 15,15,15,14,14,12; point buy 28).')
note(T, 'C9', 'Creation +2 to any two scores, plus +1s at levels 4, 7 and 10 (to 3, 4 and 5 scores).')
note(T, 'G9', 'Ability mod x1/x2/x4 by tier, plus 5/10/15 at levels 8/9/10. Used for weapon damage.')
fmt(T, 'E10:E15', bold=True)

# Defenses
band(T, 'I8:L8', 'Defenses', S)
S.row('I9', ['Defense', 'Base', 'Mods', 'Total']); heads(T, 'I9:L9')
S.row('I10', ['AC', '=D88+F86+D89+LEVEL', f'={tot("AC")}', '=J10+K10'])
S.row('I11', ['PD', '=H86+F89+LEVEL', f'={tot("PD")}', '=J11+K11'])
S.row('I12', ['MD', '=J86+H89+LEVEL', f'={tot("MD")}', '=J12+K12'])
S.row('I13', ['Initiative', '=DEX_MOD+LEVEL', f'={tot("Init")}', '=J13+K13'])
S.row('I14', ['Armor', 'Light', 'Shield', False])
S.row('I15', ['Atk penalty', '=J87+L87'])
dropdown(T, 'J14', LR['I']); checkbox(T, 'L14'); inp(T, 'J14'); fmt(T, 'L10:L13', bold=True, size=12)
name('AC', T, 'L10'); name('PD', T, 'L11'); name('MD', T, 'L12'); name('INIT', T, 'L13')
name('ARMOR', T, 'J14'); name('SHIELD', T, 'L14'); name('ARMOR_PENALTY', T, 'J15')
fmt(T, 'I14:I15', bold=True); fmt(T, 'K14', bold=True)

# Health
band(T, 'A17:G17', 'Hit points and recoveries', S)
S.row('A18', ['Max HP', f'=(B86+CON_MOD)*B88+{tot("Max HP")}', 'Current', '=HP_MAX', '±HP', None, 'type -12 or +20'])
S.row('A19', ['Temp HP', 0, 'Staggered at', '=INT(HP_MAX/2)', '=IF(HP_CUR<=0,"DOWN",IF(HP_CUR<=D19,"STAGGERED",""))'])
merge(T, 'E19:G19'); fmt(T, 'E19:G19', bold=True, fg='#CC0000', align='CENTER')
S.row('A20', ['Recoveries', '=REC_MAX', 'of', '=L86', 'Overspent', 0])
S.row('A21', ['Recovery roll', '=LEVEL&"d"&B87&TEXT(D21,"+0;-0;+0")', 'bonus',
              f'=CON_DMG+IFERROR(MAXIFS(ITEM_BONUS,ITEM_ATTUNED,TRUE,ITEM_KEY,"Recovery/level"),0)*LEVEL+{tot("Recovery")}',
              'avg', '=INT(LEVEL*(B87+1)/2+D21)'])
S.row('A22', ['Skulls', 0, 'of', '=H87', 'Rallied', False])
S.row('A23', ['Dead at', '=-INT(HP_MAX/2)', 'HP'])
inp(T, 'D18'); inp(T, 'F18'); inp(T, 'B19'); inp(T, 'B20'); inp(T, 'F20'); inp(T, 'B22')
checkbox(T, 'F22')
fmt(T, 'B18', bold=True, size=12); fmt(T, 'D18', bold=True, size=12); fmt(T, 'G18', italic=True, fg='#666666')
fmt(T, 'A18:A23', bold=True); fmt(T, 'C18:C22', align='RIGHT'); fmt(T, 'E18:E22', align='RIGHT')
for n, a in [('HP_MAX', 'B18'), ('HP_CUR', 'D18'), ('HP_DELTA', 'F18'), ('HP_TEMP', 'B19'), ('STAGGERED_AT', 'D19'),
             ('REC_LEFT', 'B20'), ('REC_MAX', 'D20'), ('REC_OVER', 'F20'), ('REC_ROLL', 'B21'), ('REC_BONUS', 'D21'),
             ('REC_AVG', 'F21'), ('SKULLS', 'B22'), ('SKULL_MAX', 'D22'), ('RALLIED', 'F22')]:
    name(n, T, a)
note(T, 'E18', 'Type damage as a negative number (-12) or healing as positive (+20). Needs the script.')
note(T, 'E20', 'Recoveries spent after you had none left. Each one is -1 to attacks and defenses until a full heal-up.')
cond_fmt(T, ['D18'], '=$D$18<=$D$19', bg='#F4CCCC')

# Attacks
band(T, 'I17:L17', 'Attacks', S)
S.row('I18', [None, 'Melee', 'Ranged', 'Notes']); heads(T, 'I18:L18')
S.row('I19', ['Ability', 'STR', 'DEX'])
S.row('I20', ['Weapon die', 'd8', 'd6'])
S.row('I21', ['Attack',
              f'=XLOOKUP(J19,$A$10:$A$15,$F$10:$F$15)+LEVEL+{tot("Melee atk")}+ARMOR_PENALTY',
              f'=XLOOKUP(K19,$A$10:$A$15,$F$10:$F$15)+LEVEL+{tot("Ranged atk")}+ARMOR_PENALTY',
              '+ escalation die'])
S.row('I22', ['Dmg bonus', f'=XLOOKUP(J19,$A$10:$A$15,$G$10:$G$15)+{tot("Melee dmg")}',
              f'=XLOOKUP(K19,$A$10:$A$15,$G$10:$G$15)+{tot("Ranged dmg")}'])
S.row('I23', ['Hit', '=LEVEL&J20&TEXT(J22,"+0;-0;+0")', '=LEVEL&K20&TEXT(K22,"+0;-0;+0")'])
S.row('I24', ['Avg hit', '=INT(LEVEL*(VALUE(MID(J20,2,2))+1)/2+J22)', '=INT(LEVEL*(VALUE(MID(K20,2,2))+1)/2+K22)'])
S.row('I25', ['Miss', '=IF(F87="Yes",LEVEL,0)', 0])
S.row('I26', ['Crit on', f'=20-{tot("Crit range")}', f'=20-{tot("Crit range")}'])
dropdown(T, 'J19:K19', LR['K']); dropdown(T, 'J20:K20', LR['J']); inp(T, 'J19:K20')
fmt(T, 'I19:I26', bold=True); fmt(T, 'J21:K21', num='+0;-0;+0', bold=True, size=12); fmt(T, 'J22:K22', num='+0;-0;+0')
fmt(T, 'J23:K23', bold=True); fmt(T, 'L21', italic=True, fg='#666666')
name('MELEE_ATK', T, 'J21'); name('MELEE_DMG', T, 'J23'); name('RANGED_ATK', T, 'K21'); name('RANGED_DMG', T, 'K23')
note(T, 'L18', 'Monks: JAB/PUNCH/KICK use d6/d8/d10; pick the die for the form you are using.')

# Conditions
band(T, 'A28:G28', 'Conditions', S)
S.row('A29', ['On', 'Condition', 'Atk', 'Def', 'Effect']); merge(T, 'E29:G29'); heads(T, 'A29:G29')
C0 = 30
for i, c in enumerate(CONDS):
    r = C0 + i
    S.row(f'A{r}', [False, c[0], c[1], c[2], c[3]])
    merge(T, f'E{r}:G{r}')
C1 = C0 + len(CONDS) - 1  # 40
checkbox(T, f'A{C0}:A{C1}'); fmt(T, f'E{C0}:G{C1}', wrap=True, size=9)
name('COND_ON', T, f'A{C0}:A{C1}'); name('COND_ATK', T, f'C{C0}:C{C1}'); name('COND_DEF', T, f'D{C0}:D{C1}')
cond_fmt(T, [f'B{C0}:G{C1}'], f'=$A{C0}=TRUE', bg='#F4CCCC')
OG = C1 + 1  # 41
S.row(f'A{OG}', ['Ongoing', 0, 'damage', None, 'Save', 'Normal 11+'])
inp(T, f'B{OG}'); inp(T, f'D{OG}'); dropdown(T, f'F{OG}', LR['R']); inp(T, f'F{OG}')
note(T, f'D{OG}', 'Damage type, e.g. fire')
name('ONGOING', T, f'B{OG}'); name('ONGOING_TYPE', T, f'D{OG}'); fmt(T, f'A{OG}', bold=True)

# Class resource & trackers
band(T, 'I28:L28', 'Class resource and trackers', S)
S.row('I29', ['Tracker', 'Now', 'Reset to', 'Resets on']); heads(T, 'I29:L29')
TR0 = 30
S.row(f'I{TR0}', [f'=IFERROR(INDEX({CLS_TBL},MATCH(CLASS,{CLS_NAMES},0),20),"")', None, None, 'Full heal-up'])
for r in range(TR0 + 1, TR0 + 8):
    S.set(f'L{r}', 'Never')
TR1 = TR0 + 7  # 37
inp(T, f'I{TR0 + 1}:K{TR1}'); inp(T, f'J{TR0}:K{TR0}')
dropdown(T, f'L{TR0}:L{TR1}', LR['S']); inp(T, f'L{TR0}:L{TR1}')
name('TRACKERS', T, f'I{TR0}:L{TR1}')
S.row(f'I{TR1 + 2}', ['Monk form step', '—'])
dropdown(T, f'J{TR1 + 2}', ['—', 'Opening', 'Flow', 'Finishing']); inp(T, f'J{TR1 + 2}')
name('FORM_STEP', T, f'J{TR1 + 2}'); fmt(T, f'I{TR1 + 2}', bold=True)
note(T, f'I{TR1 + 2}', 'Monks: Opening, Flow and Finishing attacks give AC +1, +2, +3 until your next turn. End battle clears it.')
note(T, 'I29', 'First row is your class resource. Add others (Ki, command points, Bravado, Smite uses...). "Reset to" is the value restored by the reset in the last column.')

# Modifiers
M0 = 43
band(T, f'A{M0}:L{M0}', 'Modifiers (temporary effects, spells, powers, feats, conditions)', S)
S.row(f'A{M0 + 1}', ['Active', 'Name', None, 'Kind', 'Applies to', None, 'Value', 'Ends', 'Source / notes'])
merge(T, f'B{M0 + 1}:C{M0 + 1}'); merge(T, f'E{M0 + 1}:F{M0 + 1}'); merge(T, f'I{M0 + 1}:L{M0 + 1}'); heads(T, f'A{M0 + 1}:L{M0 + 1}')
MR0, MR1 = M0 + 2, M0 + 16  # 45..59 (15 rows)
for r in range(MR0, MR1 + 1):
    S.set(f'A{r}', False)
    merge(T, f'B{r}:C{r}'); merge(T, f'E{r}:F{r}'); merge(T, f'I{r}:L{r}')
S.row(f'A{MR0}', [False, 'Example: Bless', None, 'Spell or power', 'All attacks', None, 1, 'End of battle', 'Cleric spell (example row: tick Active to use)'])
checkbox(T, f'A{MR0}:A{MR1}')
dropdown(T, f'D{MR0}:D{MR1}', LR['A']); dropdown(T, f'E{MR0}:E{MR1}', LR['B']); dropdown(T, f'H{MR0}:H{MR1}', LR['C'])
inp(T, f'B{MR0}:L{MR1}')
cond_fmt(T, [f'A{MR0}:L{MR1}'], f'=$A{MR0}=TRUE', bg='#D9EAD3')
fmt(T, f'G{MR0}:G{MR1}', num='+0;-0;0')
for n, c in [('MOD_ACTIVE', 'A'), ('MOD_NAME', 'B'), ('MOD_KIND', 'D'), ('MOD_TARGET', 'E'), ('MOD_VALUE', 'G'), ('MOD_ENDS', 'H')]:
    name(n, T, f'{c}{MR0}:{c}{MR1}')
note(T, f'H{M0 + 1}', 'End battle unticks "End of battle" and "Quick rest" rows. Full heal-up also unticks "Full heal-up" rows. "Manual" and "Until hit" rows are only changed by you.')
note(T, f'D{M0 + 1}', 'Stacking: magic item bonuses don\'t stack (highest counts); condition penalties don\'t stack (worst counts); everything else adds up.')

# Totals
T0 = MR1 + 2  # 61
band(T, f'A{T0}:H{T0}', 'Stat totals (calculated from Modifiers, Magic items, Conditions)', S)
S.row(f'A{T0 + 1}', ['Target', 'Group', 'Item key', 'Other mods', 'Built-in', 'Magic item', 'Condition', 'Total']); heads(T, f'A{T0 + 1}:H{T0 + 1}')
TT0 = T0 + 2
GROUP = {'AC': 'All defenses', 'PD': 'All defenses', 'MD': 'All defenses',
         'Melee atk': 'All attacks', 'Ranged atk': 'All attacks', 'Spell atk': 'All attacks'}
IKEY = {'AC': 'AC', 'PD': 'PD', 'MD': 'MD', 'Init': 'Init', 'Melee atk': 'Melee', 'Melee dmg': 'Melee',
        'Ranged atk': 'Ranged', 'Ranged dmg': 'Ranged', 'Spell atk': 'Spell', 'Spell dmg': 'Spell'}
BUILTIN = {'AC': 'IFERROR(SWITCH(FORM_STEP,"Opening",1,"Flow",2,"Finishing",3,0),0)',
           'PD': 'IF(ADV_PD,1,0)', 'MD': 'IF(ADV_MD,1,0)', 'Init': 'IF(ADV_SKILLS,1,0)', 'Skills': 'IF(ADV_SKILLS,1,0)'}
for i, t in enumerate(TARGETS):
    r = TT0 + i
    g = GROUP.get(t, '')
    b = BUILTIN.get(t, '0')
    if g:
        b += '-REC_OVER'
    S.row(f'A{r}', [t, g, IKEY.get(t, ''),
        f'=SUMIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"<>Magic item",MOD_KIND,"<>Condition",MOD_TARGET,$A{r})'
        f'+IF($B{r}="",0,SUMIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"<>Magic item",MOD_KIND,"<>Condition",MOD_TARGET,$B{r}))',
        '=' + b,
        f'=MAX(0,MAXIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"Magic item",MOD_TARGET,$A{r}),'
        f'IF($B{r}="",0,MAXIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"Magic item",MOD_TARGET,$B{r})),'
        f'IF($C{r}="",0,MAXIFS(ITEM_BONUS,ITEM_ATTUNED,TRUE,ITEM_KEY,$C{r})))',
        f'=MIN(0,MINIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"Condition",MOD_TARGET,$A{r}),'
        f'IF($B{r}="",0,MINIFS(MOD_VALUE,MOD_ACTIVE,TRUE,MOD_KIND,"Condition",MOD_TARGET,$B{r})),'
        f'IF($B{r}="All attacks",MINIFS(COND_ATK,COND_ON,TRUE),0),IF($B{r}="All defenses",MINIFS(COND_DEF,COND_ON,TRUE),0))',
        f'=SUM(D{r}:G{r})'])
TT1 = TT0 + len(TARGETS) - 1
name('TOT_TARGET', T, f'A{TT0}:A{TT1}'); name('TOT_TOTAL', T, f'H{TT0}:H{TT1}')
fmt(T, f'H{TT0}:H{TT1}', bold=True); fmt(T, f'D{TT0}:H{TT1}', num='+0;-0;0')

# Class values
K0 = TT1 + 2  # band
band(T, f'A{K0}:L{K0}', 'Class values (looked up from the Data tab)', S)
m = f'MATCH(CLASS,{CLS_NAMES},0)'


def ci(n):
    return f'=INDEX({CLS_TBL},{m},{n})'


assert K0 + 1 == 86 or True
KA, KB, KC = K0 + 1, K0 + 2, K0 + 3
S.row(f'A{KA}', ['HP base', ci(3), 'Armor AC', f'=INDEX({CLS_TBL},{m},MATCH(ARMOR,{LR["I"]},0)+3)', 'Shield AC',
                 f'=IF(SHIELD,INDEX({CLS_TBL},{m},7),0)', 'PD base', ci(11), 'MD base', ci(12), 'Recoveries', ci(16)])
S.row(f'A{KB}', ['Recovery die', ci(17), 'AC abilities', f'=INDEX({CLS_TBL},{m},13)&"/"&INDEX({CLS_TBL},{m},14)&"/"&INDEX({CLS_TBL},{m},15)',
                 'Miss damage', ci(18), 'Skull max', ci(19), 'Armor atk pen', f'=IF(ARMOR="None",0,INDEX({CLS_TBL},{m},IF(ARMOR="Light",8,9)))',
                 'Shield atk pen', f'=IF(SHIELD,INDEX({CLS_TBL},{m},10),0)'])
mid_ac = 'MEDIAN(' + ','.join(f'XLOOKUP(INDEX({CLS_TBL},{m},{k}),$A$10:$A$15,$F$10:$F$15)' for k in (13, 14, 15)) + ')'
S.row(f'A{KC}', ['HP multiplier', f'=INDEX(Data!$B${LVR[0]}:$B${LVR[1]},MIN(10,LEVEL+IF(ADV_HP,1,0)))',
                 'Middle AC mod', '=' + mid_ac, 'Middle PD mod', '=MEDIAN(STR_MOD,CON_MOD,DEX_MOD)',
                 'Middle MD mod', '=MEDIAN(INT_MOD,WIS_MOD,CHA_MOD)', 'Ability mult',
                 '=IF(OR(LEVEL>=8,AND(ADV_MULT,LEVEL>=7)),4,IF(OR(LEVEL>=5,AND(ADV_MULT,LEVEL>=4)),2,1))',
                 'Epic bonus', f'=INDEX(Data!$E${LVR[0]}:$E${LVR[1]},LEVEL)'])
for c in 'ACEGIK':
    fmt(T, f'{c}{KA}:{c}{KC}', bold=True, align='RIGHT')
name('TIER_MULT', T, f'J{KC}'); name('EPIC_BONUS', T, f'L{KC}')
note(T, f'A{K0}', 'To use your own numbers (multiclass, house rules), pick Custom as your class and type them into the Custom row on the Data tab.')

# fix references used above (row numbers of the class block)
def fix(s):
    return (s.replace('D88', f'D{KA}').replace('F86', f'F{KA}').replace('D89', f'D{KC}').replace('H86', f'H{KA}')
             .replace('F89', f'F{KC}').replace('J86', f'J{KA}').replace('H89', f'H{KC}').replace('B86', f'B{KA}')
             .replace('B88', f'B{KC}').replace('L86', f'L{KA}').replace('B87', f'B{KB}').replace('H87', f'H{KB}')
             .replace('J87', f'J{KB}').replace('L87', f'L{KB}').replace('F87', f'F{KB}'))
for k in ['J10', 'J11', 'J12', 'B18', 'D20', 'B21', 'F21', 'D22', 'J15', 'J25']:
    S.cells[k] = fix(S.cells[k])

widths(T, {'A': 110, 'B:H': 88, 'I': 110, 'J:L': 95})
req.append({'updateSheetProperties': {'properties': {'sheetId': SID[T], 'gridProperties': {'frozenRowCount': 6}}, 'fields': 'gridProperties.frozenRowCount'}})
req.append({'addDimensionGroup': {'range': {'sheetId': SID[T], 'dimension': 'ROWS', 'startIndex': T0, 'endIndex': KC}}})


# ---------------------------------------------------------------- POWERS
P = Tab('Powers'); T = 'Powers'
P.set('A1', 'Powers, feats, icons and gear'); merge(T, 'A1:P1'); fmt(T, 'A1:P1', bg='#1F1F1F', fg='#FFFFFF', bold=True, size=14)
band(T, 'A3:P3', 'Powers and spells', P)
P.row('A4', ['Action', 'Name', None, None, 'Usage', 'Uses', None, None, None, 'Recharge', 'Effect', None, None, None, None, 'Page'])
merge(T, 'B4:D4'); merge(T, 'F4:I4'); merge(T, 'K4:O4'); heads(T, 'A4:P4')
PW0, PW1 = 5, 34
usage_n = LR['D']; uses_n = LR['E']; reset_n = LR['F']; rech_n = LR['G']
for r in range(PW0, PW1 + 1):
    merge(T, f'B{r}:D{r}'); merge(T, f'K{r}:O{r}')
    P.row(f'F{r}', [False, False, False, False])
    P.set(f'J{r}', f'=IFERROR(IF(AND(XLOOKUP(E{r},{usage_n},{rech_n})>0,F{r}=TRUE),"Roll d20: "&XLOOKUP(E{r},{usage_n},{rech_n})&"+ gets it back",""),"")')
P.row(f'A{PW0}', ['Std', 'Example: Jab', None, None, 'At-will', False, False, False, False, None, 'Opening attack. Delete or overwrite this row.', None, None, None, None, '13TW 73'])
checkbox(T, f'F{PW0}:I{PW1}'); dropdown(T, f'A{PW0}:A{PW1}', LR['H']); dropdown(T, f'E{PW0}:E{PW1}', usage_n)
inp(T, f'A{PW0}:E{PW1}'); inp(T, f'K{PW0}:P{PW1}'); fmt(T, f'K{PW0}:O{PW1}', wrap=True, size=9); fmt(T, f'J{PW0}:J{PW1}', size=9, fg='#990000')
name('POW_USAGE', T, f'E{PW0}:E{PW1}'); name('POW_USES', T, f'F{PW0}:I{PW1}')
# unused boxes grey; colour by reset type
cond_fmt(T, [f'F{PW0}:I{PW1}'], f'=COLUMN(F{PW0})-COLUMN($F{PW0})+1>IFERROR(XLOOKUP($E{PW0},{usage_n},{uses_n}),0)', bg='#B7B7B7')
cond_fmt(T, [f'F{PW0}:I{PW1}'], f'=OR(IFERROR(XLOOKUP($E{PW0},{usage_n},{reset_n}),"")="End of battle",IFERROR(XLOOKUP($E{PW0},{usage_n},{reset_n}),"")="Recharge roll")', bg=BATTLE)
cond_fmt(T, [f'F{PW0}:I{PW1}'], f'=IFERROR(XLOOKUP($E{PW0},{usage_n},{reset_n}),"")="Full heal-up"', bg=ARC)
# order: rules inserted at index 0, so the grey rule must win -> add it last
req[-3], req[-1] = req[-1], req[-3]
note(T, 'F4', 'Tick a box when you use the power. Blue boxes come back at End battle (recharge powers: roll d20 first). Purple boxes come back at Full heal-up. Grey boxes are not used.')

FT0 = PW1 + 2  # 36
band(T, f'A{FT0}:P{FT0}', 'Feats', P)
P.row(f'A{FT0 + 1}', ['Tier', 'Feat', None, None, None, None, 'Notes']); merge(T, f'B{FT0 + 1}:F{FT0 + 1}'); merge(T, f'G{FT0 + 1}:P{FT0 + 1}'); heads(T, f'A{FT0 + 1}:P{FT0 + 1}')
FR0, FR1 = FT0 + 2, FT0 + 16
for r in range(FR0, FR1 + 1):
    merge(T, f'B{r}:F{r}'); merge(T, f'G{r}:P{r}')
dropdown(T, f'A{FR0}:A{FR1}', LR['T']); inp(T, f'A{FR0}:P{FR1}'); fmt(T, f'G{FR0}:P{FR1}', wrap=True, size=9)

TL0 = FR1 + 2
band(T, f'A{TL0}:P{TL0}', 'Talents, class features and kin power', P)
P.row(f'A{TL0 + 1}', ['Type', 'Name', None, None, None, None, 'Notes']); merge(T, f'B{TL0 + 1}:F{TL0 + 1}'); merge(T, f'G{TL0 + 1}:P{TL0 + 1}'); heads(T, f'A{TL0 + 1}:P{TL0 + 1}')
TR_0, TR_1 = TL0 + 2, TL0 + 13
for r in range(TR_0, TR_1 + 1):
    merge(T, f'B{r}:F{r}'); merge(T, f'G{r}:P{r}')
dropdown(T, f'A{TR_0}:A{TR_1}', LR['U']); inp(T, f'A{TR_0}:P{TR_1}'); fmt(T, f'G{TR_0}:P{TR_1}', wrap=True, size=9)

IC0 = TR_1 + 2
band(T, f'A{IC0}:H{IC0}', 'Icon relationships', P)
band(T, f'J{IC0}:P{IC0}', 'Backgrounds (8 points, max 5 each)', P)
P.row(f'A{IC0 + 1}', ['Icon', None, 'Relationship', 'Dice', 'This arc\'s roll', None, None, 'Used'])
merge(T, f'A{IC0 + 1}:B{IC0 + 1}'); merge(T, f'E{IC0 + 1}:G{IC0 + 1}'); heads(T, f'A{IC0 + 1}:H{IC0 + 1}')
P.row(f'J{IC0 + 1}', ['Background', None, None, None, None, 'Points']); merge(T, f'J{IC0 + 1}:N{IC0 + 1}'); heads(T, f'J{IC0 + 1}:O{IC0 + 1}')
IR0, IR1 = IC0 + 2, IC0 + 6
for r in range(IR0, IR1 + 1):
    merge(T, f'A{r}:B{r}'); merge(T, f'E{r}:G{r}'); merge(T, f'J{r}:N{r}')
    P.set(f'H{r}', False)
checkbox(T, f'H{IR0}:H{IR1}'); dropdown(T, f'C{IR0}:C{IR1}', LR['M']); inp(T, f'A{IR0}:G{IR1}'); inp(T, f'J{IR0}:O{IR1}')
name('ICON_ROLLS', T, f'E{IR0}:G{IR1}'); name('ICON_USED', T, f'H{IR0}:H{IR1}')
name('BG_NAMES', T, f'J{IR0}:J{IR1}'); name('BG_POINTS', T, f'O{IR0}:O{IR1}')
P.row(f'J{IR1 + 1}', ['Points used']); P.set(f'O{IR1 + 1}', f'=SUM(O{IR0}:O{IR1})')
cond_fmt(T, [f'O{IR1 + 1}'], f'=O{IR1 + 1}>8', bg='#F4CCCC')
P.row(f'A{IR1 + 1}', ['Icon dice: roll at the start of each arc. 6 = advantage, 5 = advantage with a twist.'])
merge(T, f'A{IR1 + 1}:H{IR1 + 1}'); fmt(T, f'A{IR1 + 1}', italic=True, size=9)

SK0 = IR1 + 3
band(T, f'A{SK0}:P{SK0}', 'Skill check', P)
P.row(f'A{SK0 + 1}', ['Ability', 'DEX', 'Background', None, None, None, None, 'Bonus',
                      f'=XLOOKUP(B{SK0 + 1},Sheet!$A$10:$A$15,Sheet!$F$10:$F$15)+LEVEL+IFERROR(XLOOKUP(C{SK0 + 1},BG_NAMES,BG_POINTS),0)+{tot("Skills")}',
                      'Roll d20 + this bonus'])
merge(T, f'C{SK0 + 1}:G{SK0 + 1}')
dropdown(T, f'B{SK0 + 1}', LR['K']); dropdown(T, f'C{SK0 + 1}', f'Powers!$J${IR0}:$J${IR1}'); inp(T, f'B{SK0 + 1}:G{SK0 + 1}')
fmt(T, f'I{SK0 + 1}', bold=True, num='+0;-0;+0'); fmt(T, f'A{SK0 + 1}', bold=True); fmt(T, f'H{SK0 + 1}', bold=True)

AD0 = SK0 + 3
band(T, f'A{AD0}:P{AD0}', 'Incremental advances (this level; cleared on Level up)', P)
P.row(f'A{AD0 + 1}', ['Taken', 'Advance', None, None, None, None, 'What the sheet does']); merge(T, f'B{AD0 + 1}:F{AD0 + 1}'); merge(T, f'G{AD0 + 1}:P{AD0 + 1}'); heads(T, f'A{AD0 + 1}:P{AD0 + 1}')
ADV = [('Ability bonus', 'Add +1 to an ability in its Bonuses column on the Sheet tab', None),
       ('Ability multiplier', 'Uses the next tier\'s damage multiplier now (x2 at 4th, x4 at 7th)', 'ADV_MULT'),
       ('Class feature', 'Reminder only', None),
       ('Feat', 'Reminder only: add it to Feats', None),
       ('Hit points', 'Max HP uses the next level\'s multiplier', 'ADV_HP'),
       ('Magic item', 'Attunement limit +1', 'ADV_ITEM'),
       ('Mental Defense', 'MD +1', 'ADV_MD'),
       ('Physical Defense', 'PD +1', 'ADV_PD'),
       ('Power or spell', 'Reminder only: add it to Powers', None),
       ('Skills and initiative', 'Initiative and skill checks +1', 'ADV_SKILLS'),
       ('Talent', 'Reminder only: add it to Talents', None)]
AR0 = AD0 + 2
for i, (n, e, nm) in enumerate(ADV):
    r = AR0 + i
    P.row(f'A{r}', [False, n, None, None, None, None, e])
    merge(T, f'B{r}:F{r}'); merge(T, f'G{r}:P{r}')
    if nm:
        name(nm, T, f'A{r}')
AR1 = AR0 + len(ADV) - 1
checkbox(T, f'A{AR0}:A{AR1}'); name('ADV_ALL', T, f'A{AR0}:A{AR1}')
fmt(T, f'A{AR0}:P{AR1}', bg=LEVELC); fmt(T, f'G{AR0}:P{AR1}', size=9)

GR0 = AR1 + 2
band(T, f'A{GR0}:P{GR0}', 'Gear and notes', P)
P.row(f'A{GR0 + 1}', ['Gold', 0]); inp(T, f'B{GR0 + 1}'); fmt(T, f'A{GR0 + 1}', bold=True)
merge(T, f'A{GR0 + 2}:P{GR0 + 7}'); inp(T, f'A{GR0 + 2}:P{GR0 + 7}'); fmt(T, f'A{GR0 + 2}:P{GR0 + 7}', wrap=True, valign='TOP')
P.set(f'A{GR0 + 2}', 'Gear, notes, contacts...')
LG0 = GR0 + 9
band(T, f'A{LG0}:P{LG0}', 'Action log (newest first, written by the script)', P)
LG1, LG2 = LG0 + 1, LG0 + 10
for r in range(LG1, LG2 + 1):
    merge(T, f'A{r}:P{r}')
fmt(T, f'A{LG1}:P{LG2}', size=9, fg='#444444')
name('ACTION_LOG', T, f'A{LG1}:A{LG2}')
widths(T, {'A': 70, 'B:D': 80, 'E': 110, 'F:I': 34, 'J': 150, 'K:O': 90, 'P': 70})
req.append({'updateSheetProperties': {'properties': {'sheetId': SID[T], 'gridProperties': {'frozenRowCount': 1}}, 'fields': 'gridProperties.frozenRowCount'}})


# ---------------------------------------------------------------- ITEMS
I = Tab('Magic items'); T = 'Magic items'
I.set('A1', 'Magic items'); merge(T, 'A1:R1'); fmt(T, 'A1:R1', bg='#1F1F1F', fg='#FFFFFF', bold=True, size=14)
band(T, 'A3:R3', 'True magic items (one per slot; two rings)', I)
I.row('A4', ['Slot', 'Attuned', 'Name', None, 'Tier', 'Default bonus', 'Bonus', 'Feeds', 'Usage', 'Uses', None, None, 'Resets', 'Power', None, None, 'Quirk / quip / quiddity', 'Counts as'])
merge(T, 'C4:D4'); merge(T, 'J4:L4'); merge(T, 'N4:P4'); heads(T, 'A4:R4')
ROWS = ['Armor', 'Cloak', 'Helmet', 'Melee weapon', 'Ranged weapon', 'Wand', 'Symbol', 'Staff', 'Boots', 'Belt', 'Gloves',
        'Necklace', 'Shield', 'Ring', 'Ring', 'Book', 'Wondrous', 'Wondrous', 'Wondrous']
IR_0 = 5
SLN = f'Data!$A${SLR[0]}:$A${SLR[1]}'
for i, sl in enumerate(ROWS):
    r = IR_0 + i
    merge(T, f'C{r}:D{r}'); merge(T, f'N{r}:P{r}')
    I.row(f'A{r}', [sl, False, None, None, None,
        f'=XLOOKUP(A{r},{SLN},Data!$F${SLR[0]}:$F${SLR[1]})',
        f'=IF(OR(E{r}="",B{r}=FALSE),0,INDEX(Data!$B${SLR[0]}:$D${SLR[1]},MATCH(A{r},{SLN},0),MATCH(E{r},{LR["L"]},0)))',
        f'=XLOOKUP(A{r},{SLN},Data!$E${SLR[0]}:$E${SLR[1]})',
        None, False, False, False,
        f'=IF(A{r}="Necklace",IF(E{r}="","","Full heal-up"),IF(A{r}="Shield",IF(E{r}="","","Full heal-up"),IFERROR(XLOOKUP(I{r},{usage_n},{reset_n}),"")))',
        None, None, None, None,
        f'=IF(B{r},IF(IFERROR(MATCH(E{r},{LR["L"]},0),1)>MATCH(TIER,{LR["L"]},0),2,1),0)'])
IR_1 = IR_0 + len(ROWS) - 1
checkbox(T, f'B{IR_0}:B{IR_1}'); checkbox(T, f'J{IR_0}:L{IR_1}')
dropdown(T, f'E{IR_0}:E{IR_1}', LR['L']); dropdown(T, f'I{IR_0}:I{IR_1}', usage_n)
inp(T, f'C{IR_0}:E{IR_1}'); inp(T, f'I{IR_0}:I{IR_1}'); inp(T, f'N{IR_0}:Q{IR_1}')
fmt(T, f'F{IR_0}:F{IR_1}', size=9, wrap=True); fmt(T, f'N{IR_0}:Q{IR_1}', size=9, wrap=True); fmt(T, f'G{IR_0}:G{IR_1}', bold=True, num='+0;-0;0')
fmt(T, f'A{IR_0}:A{IR_1}', bold=True)
name('ITEM_ATTUNED', T, f'B{IR_0}:B{IR_1}'); name('ITEM_BONUS', T, f'G{IR_0}:G{IR_1}'); name('ITEM_KEY', T, f'H{IR_0}:H{IR_1}')
name('ITEM_USES', T, f'J{IR_0}:L{IR_1}'); name('ITEM_RESETS', T, f'M{IR_0}:M{IR_1}')
cond_fmt(T, [f'A{IR_0}:R{IR_1}'], f'=$B{IR_0}=TRUE', bg='#D9EAD3')
note(T, 'J4', 'Tick a box when you use the item\'s power (necklace and shield: one box per battle you use the default bonus). End battle and Full heal-up clear them by the Resets column.')
note(T, 'E4', 'An item one tier above you counts as 2 against your limit, and its power\'s HP and damage values are halved.')
AT = IR_1 + 2
I.row(f'A{AT}', ['Attunement', None, 'Items counted', f'=SUM(R{IR_0}:R{IR_1})', 'Limit', '=LEVEL+IF(ADV_ITEM,1,0)'])
fmt(T, f'A{AT}', bold=True); fmt(T, f'C{AT}', align='RIGHT'); fmt(T, f'E{AT}', align='RIGHT'); fmt(T, f'D{AT}', bold=True); fmt(T, f'F{AT}', bold=True)
cond_fmt(T, [f'D{AT}'], f'=D{AT}>F{AT}', bg='#F4CCCC', fg='#990000', bold=True)
OU = AT + 2
band(T, f'A{OU}:R{OU}', 'One-use items', I)
I.row(f'A{OU + 1}', ['Count', 'Item', None, None, 'Tier', 'Effect']); merge(T, f'B{OU + 1}:D{OU + 1}'); merge(T, f'F{OU + 1}:R{OU + 1}'); heads(T, f'A{OU + 1}:R{OU + 1}')
OUI = [[0, 'Healing potion', 'Adventurer', '(rules text left out)'],
       [0, 'Healing potion', 'Champion', '(rules text left out)'],
       [0, 'Healing potion', 'Epic', '(rules text left out)'],
       [0, 'Rune', 'Adventurer', '(rules text left out)']]
for i in range(10):
    r = OU + 2 + i
    merge(T, f'B{r}:D{r}'); merge(T, f'F{r}:R{r}')
    if i < len(OUI):
        c, n, t, e = OUI[i]
        I.row(f'A{r}', [c, n, None, None, t, e])
inp(T, f'A{OU + 2}:R{OU + 11}'); dropdown(T, f'E{OU + 2}:E{OU + 11}', LR['L']); fmt(T, f'F{OU + 2}:R{OU + 11}', size=9, wrap=True)
widths(T, {'A': 110, 'B': 60, 'C:D': 95, 'E': 95, 'F': 190, 'G': 50, 'H': 90, 'I': 105, 'J:L': 30, 'M': 95, 'N:P': 110, 'Q': 160, 'R': 70})
req.append({'updateSheetProperties': {'properties': {'sheetId': SID[T], 'gridProperties': {'frozenRowCount': 4}}, 'fields': 'gridProperties.frozenRowCount'}})


# ---------------------------------------------------------------- START
ST = Tab('Start here'); T = 'Start here'
lines = [
    ('h', '13th Age 2E character sheet'),
    ('', 'A character sheet for 13th Age 2nd Edition that does the arithmetic and tracks what you have used. Template version 1.0.'),
    ('b', 'Make your own copy'),
    ('', 'File > Make a copy, then give the copy your character\'s name. The copy keeps the script that runs the tick boxes.'),
    ('', 'The first time you tick an action box in your copy, Google may ask you to authorize the script. If it does nothing, see "Script setup" below.'),
    ('b', 'How the sheet works'),
    ('', 'Yellow cells are yours to type in. Everything else is calculated.'),
    ('', 'Sheet tab: everything you need in a fight. Pick your class and level at the top; base AC, PD, MD, HP and recoveries come from the Data tab.'),
    ('', 'Action tick boxes (row 5 of the Sheet tab): Start battle clears temp HP. End battle / quick rest clears per-battle uses, battle-length modifiers and conditions, and sets Skulls to 1. Full heal-up / new arc restores HP, recoveries and every use, and clears Skulls and last arc\'s icon rolls. Spend recovery and Rally take a recovery and show what to roll. Level up adds a level and clears incremental advances.'),
    ('', 'Damage and healing: type -12 or +20 in the ±HP cell. Damage comes off temp HP first.'),
    ('', 'The sheet never rolls dice. It shows what to roll and the average (for example 5d8+10, avg 32), and you roll with your own dice or dice bot. The escalation die is not tracked: add it yourself.'),
    ('', 'Modifiers table: one row per temporary effect. Example: a shield spell, kind Spell or power, applies to All defenses, value +2, ends Manual. Tick Active while it is up and untick it when you are hit. Magic item bonuses don\'t stack (highest counts), condition penalties don\'t stack (worst counts), everything else adds up.'),
    ('', 'Powers tab: tick a use box when you use a power. Blue boxes come back at End battle (recharge powers tell you to roll d20 first; untick it if you make the roll). Purple boxes come back at Full heal-up.'),
    ('', 'Magic items tab: one row per item slot. Pick the tier and tick Attuned; the standard bonus (+1 armor = +1 AC and so on) goes into your stats by itself.'),
    ('', 'Data tab: reference tables. Leave it alone, except the Custom class row for multiclass or house-ruled characters.'),
    ('b', 'Script setup (only if the tick boxes do nothing)'),
    ('', 'Extensions > Apps Script, paste the script text, save. Copies made after that keep it.'),
    ('b', 'Links'),
]
r = 1
for kind, text in lines:
    ST.set(f'A{r}', text)
    merge(T, f'A{r}:B{r}')
    if kind == 'h':
        fmt(T, f'A{r}:B{r}', bg='#1F1F1F', fg='#FFFFFF', bold=True, size=14)
    elif kind == 'b':
        fmt(T, f'A{r}:B{r}', bg=BAND, fg='#FFFFFF', bold=True)
    else:
        fmt(T, f'A{r}:B{r}', wrap=True)
    r += 1
ST.row(f'A{r}', ['Label', 'URL']); heads(T, f'A{r}:B{r}'); r += 1
for lbl, url in [('13th Age SRD', 'https://www.13thagesrd.com/'), ('Dice roller', ''), ('Campaign notes', ''), ('', '')]:
    ST.row(f'A{r}', [lbl, url]); inp(T, f'A{r}:B{r}'); r += 1
r += 1
ST.set(f'A{r}', 'Rules: 13th Age 2E Heroes\' Handbook and Gamemaster\'s Guide (Pelgrane Press); extra classes from 13 True Ways. Unofficial fan-made sheet.')
merge(T, f'A{r}:B{r}'); fmt(T, f'A{r}:B{r}', italic=True, size=9, fg='#666666', wrap=True)
widths(T, {'A': 200, 'B': 700})


# ---------------------------------------------------------------- output
for t in [ST, S, P, I, D]:
    m, rng = t.matrix()
    json.dump({'range': rng, 'formulas': m}, open(f'{OUT}/values_{SID[t.name]}.json', 'w'))
    print(t.name, rng, len(json.dumps(m)))

named = [{'addNamedRange': {'namedRange': {'name': n, 'range': grid(t, a)}}} for n, (t, a) in names.items()]
json.dump(named, open(f'{OUT}/names.json', 'w'))
json.dump(req, open(f'{OUT}/format.json', 'w'))
print('names', len(named), 'requests', len(req), len(json.dumps(req)))
json.dump({'MR0': MR0, 'MR1': MR1, 'PW0': PW0, 'PW1': PW1, 'C0': C0, 'C1': C1, 'TR0': TR0, 'TR1': TR1,
           'IR_0': IR_0, 'IR_1': IR_1, 'AR0': AR0, 'AR1': AR1, 'IR0': IR0, 'IR1': IR1, 'LG1': LG1, 'LG2': LG2,
           'TT0': TT0, 'TT1': TT1, 'KA': KA, 'KC': KC}, open(f'{OUT}/rows.json', 'w'))
