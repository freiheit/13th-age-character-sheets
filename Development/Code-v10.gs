/**
 * 13th Age 2E character sheet: tick boxes, damage and healing, quick bonuses and conditions.
 * Script version 10, 2026-12-26. For template v5 (not for v4 or older sheets).
 * Paste into Extensions > Apps Script (replace everything), then save.
 * Simple triggers, onEdit and onOpen: no setup beyond saving. Never rolls dice.
 *
 * HP is stored as damage taken (HP_DMG, blank = none), so when Max HP goes up, current HP does too.
 * Every cell the script touches is found by its named range, so rows and columns can move. Asking Google for each one is
 * slow, so the Book class below looks them all up at once and reads a tab at a time.
 * Use boxes belong to the Powers and Items tabs, and bonus boxes to the Battle tab. Both also show on a second tab, and
 * the script keeps the copies the same: tick either one.
 */

const SCRIPT_VERSION = 10; // same as in the comment above. Start here shows it next to the version the template needs

const TICKS = {
  ACT_START: startBattle,
  ACT_RECOVERY: recovery,
  ACT_RALLY: rally,
  ACT_SPEND: spendOnly,
  ACT_SAVE_MADE: deathSaveMade,
  ACT_SAVE_FAILED: deathSaveFailed,
  ACT_END: endBattle,
  ACT_ADD: addEffect,
  ACT_HEALUP: fullHealUp,
  ACT_LEVELUP: levelUp,
};

const TABS = ['Battle', 'Powers', 'Items', 'Character', 'Arc and level'];
const SOURCES = { P: 'POW', I: 'ITEM' }; // LIST_SRC on Battle says where a row comes from: P12 is row 12 of the powers
const TAP = 'T'; // T12 is row 12 of the powers too, with one orange box that clears itself (see tapPower)
const ONE_USE = 'O'; // and O3 is row 3 of the one-use items, whose box works like Use on the Items tab
const MOD_STEP = 9; // the bonus block is box + label, 9 columns each, on two rows
const COND_STEP = 5; // the condition block is box + label, 5 columns each, on two rows

// Tick boxes in tables, and what a fresh one starts as.
const TABLE_BOXES = {
  Character: { MOD_ON: false, ATK_BATTLE: true, SHIELD: false },
  Items: { ITEM_ATTUNED: false, ITEM_USES: false, ONEUSE_USE: false },
  Powers: { POW_BATTLE: true, POW_USES: false },
  Battle: { LIST_USES: false },
  'Arc and level': { ADV_ALL: false, TODO_DONE: false },
};

// "Lasts" values that are over once the battle is.
const BATTLE_LONG = /^(End of|Start of|Until I'm hit|Until I hit|While|Easy save|Normal save|Hard save)/;
const PICK = 'pick one'; // what the dropdown for a new bonus or condition shows until you choose

// HP now. The formula itself is on Calculations; the script only points back to it when someone types over HP.
const HP_FORMULA = '=HP_SHOWN';

// What the Rolled cell holds until you type a roll in it.
const ROLL_FORMULA = '="avg "&REC_AVG';

let startedAt = 0; // when this run began, before any waiting

/** Notes the script's version when someone opens the sheet. Start here compares it with the one the template needs. */
function onOpen(e) {
  const cell = e.source.getRangeByName('SCRIPT_INSTALLED');
  if (cell.getValue() !== SCRIPT_VERSION) cell.setValue(SCRIPT_VERSION);
}

function onEdit(e) {
  if (!e) return; // someone pressed Run in the editor
  startedAt = Date.now();
  const tab = e.range.getSheet().getName();
  if (!TABS.includes(tab)) return;
  const book = new Book(e.source);
  e = { source: book, value: e.value, oldValue: e.oldValue, range: new Area(book, tab, e.range.getRow(), e.range.getColumn(), e.range.getNumRows(), e.range.getNumColumns()) };
  const r = e.range.getCell(1, 1); // an edit in a merged cell can arrive as the whole block
  if (e.value === undefined) mendBoxes(e, r, tab);
  const value = edited(e, r);
  const upTo = (name) => {
    const n = e.source.getRangeByName(name); // what's right of the use boxes doesn't change the Battle list
    return r.getColumn() < n.getColumn() + n.getNumColumns();
  };
  const relevant = {
    'Arc and level': () => value === true,
    Character: () => ['MOD_ON', 'MOD_TARGET', 'ATK_NAME', 'ATK_BATTLE', 'TRACK_NAME'].some((n) => touched(e, n) !== null),
    Powers: () => rowIn(e, 'POW_NAME') >= 0 && upTo('POW_USES'),
    Items: () =>
      (rowIn(e, 'ITEM_NAME') >= 0 && upTo('ITEM_USES')) ||
      ['ONEUSE_COUNT', 'ONEUSE_NAME', 'ONEUSE_TIER'].some((n) => touched(e, n) !== null) ||
      (value === true && touched(e, 'ONEUSE_USE') !== null),
  };
  if (relevant[tab] && !relevant[tab]()) return; // cheap exit for typing anywhere else

  let lock = null;
  try {
    lock = LockService.getDocumentLock();
    lock.waitLock(20000); // Google stops the script after 30 seconds
  } catch (err) {
    lock = null; // carry on: a missed lock is better than a dead tick box
  }
  try {
    book.forget(); // an earlier click may have finished while this one waited
    route(e, r, tab, value);
  } finally {
    SpreadsheetApp.flush(); // so that a quick second click reads the new values, not the old ones
    if (lock) lock.releaseLock();
  }
}

/** What was typed or clicked. The event still has it if a second quick edit has already changed the cell. */
function edited(e, r) {
  if (e.value === undefined) return r.getValue();
  const text = String(e.value).toUpperCase();
  return text === 'TRUE' || text === 'FALSE' ? text === 'TRUE' : e.value;
}

/** The Delete key takes a tick box away along with its tick, so put back the ones this edit emptied. */
function mendBoxes(e, r, tab) {
  for (const [name, start] of Object.entries(TABLE_BOXES[tab])) {
    const t = touched(e, name);
    if (!t) continue;
    const part = e.source.getRangeByName(name).offset(t.row, t.col, t.rows, t.cols);
    const was = part.getValues();
    if (!was.some((row) => row.includes(''))) continue;
    part.insertCheckboxes(); // unticks them all
    // a cleared row starts afresh, but Delete on a Battle box alone only unticks it
    const names = start && e.source.getRangeByName(name.replace('BATTLE', 'NAME')).offset(t.row, 0, t.rows, 1).getValues();
    part.setValues(was.map((row, i) => row.map((v) => (v === '' ? start && names[i][0] === '' : v === true))));
  }
  const single = ['TURN', ...Object.keys(TICKS)].some((name) => sameCell(e.source, name, r));
  const strip = tab === 'Battle' && (stripIndex(e.source, 'COND_STRIP', COND_STEP, r) >= 0 || stripIndex(e.source, 'MOD_STRIP', MOD_STEP, r) >= 0);
  if ((single || strip) && r.getValue() === '') r.insertCheckboxes();
}

/** Is this the (first) cell of a named range? */
function sameCell(ss, name, r) {
  const n = ss.getRangeByName(name);
  return n !== null && n.getSheet().getName() === r.getSheet().getName() && n.getRow() === r.getRow() && n.getColumn() === r.getColumn();
}

/** The part of a named range that an edit covers, counted from 0, or null. Pasting and deleting can cover many cells. */
function touched(e, name) {
  const n = e.source.getRangeByName(name);
  if (n.getSheet().getName() !== e.range.getSheet().getName()) return null;
  const part = (from, size, start, count) => [Math.max(from, start), Math.min(from + size, start + count)];
  const [top, bottom] = part(e.range.getRow(), e.range.getNumRows(), n.getRow(), n.getNumRows());
  const [left, right] = part(e.range.getColumn(), e.range.getNumColumns(), n.getColumn(), n.getNumColumns());
  if (top >= bottom || left >= right) return null;
  const single = bottom - top === 1 && right - left === 1;
  return { row: top - n.getRow(), rows: bottom - top, col: left - n.getColumn(), cols: right - left, single };
}

/** Which row of a named range an edit is in, or -1. */
function rowIn(e, name) {
  const n = e.source.getRangeByName(name);
  const row = e.range.getRow() - n.getRow();
  return row + e.range.getNumRows() > 0 && row < n.getNumRows() ? Math.max(row, 0) : -1;
}

function route(e, r, tab, value) {
  const ss = e.source;
  const is = (n) => sameCell(ss, n, r);
  const wasOff = value !== true && e.value === undefined && String(e.oldValue).toUpperCase() !== 'TRUE'; // Delete on a box without a tick
  const s = new State(ss);

  if (tab === 'Character') {
    const on = touched(e, 'MOD_ON');
    if (on) return bonusOnCharacter(s, on, value);
    const target = touched(e, 'MOD_TARGET');
    if (target) return targetChanged(s, target, e.oldValue);
    return refreshList(ss); // a new attack type or counter name can move rows of the Battle list
  }
  if (tab === 'Powers' || tab === 'Items') {
    const oneUse = tab === 'Items' && touched(e, 'ONEUSE_USE');
    if (oneUse && oneUse.single && value === true) { // not when a whole row is pasted
      s.readAhead();
      const msg = useItem(s, oneUse.row);
      r.setValue(false);
      finish(s, msg);
    }
    const src = tab === 'Powers' ? 'POW' : 'ITEM';
    const use = touched(e, `${src}_USES`);
    if (use && use.single && !wasOff) {
      s.readAhead();
      const refused = value === true && tooDear(s, src, use.row);
      if (refused) r.setValue(false);
      const linked = refused ? say(s, refused) : useMarked(s, src, use.row, value);
      if (linked) finish(s, linked);
    }
    return refreshList(ss);
  }

  if (tab === 'Battle') {
    if (is('HEAL_ROLL')) return rollEntry(s);
    if (['POW_SHOW', 'TRACK_1', 'TRACK_2', 'TRACK_3'].some(is)) return refreshList(ss); // rows can come and go
    const use = touched(e, 'LIST_USES');
    const hp = ['HP_DAMAGE', 'HP_HEAL', 'HP_CUR'].find(is);
    if (use && use.single && wasOff) return refreshList(ss);
    if (!use && !hp && typeof value !== 'boolean') return;
    if (use || hp || is('TURN')) s.readAhead();
    if (use) return useInBattle(s, use, value);
    if (hp === 'HP_CUR') return hpOverwrite(s, r);
    if (hp) return hpEntry(s, r, value, hp === 'HP_HEAL');
    if (is('TURN')) {
      if (wasOff) return;
      s.set('TURN', value); // a quick Start battle just before this may have cleared it
      return finish(s, value ? turnStart(s) : turnEnd(s));
    }
    const bonus = stripIndex(ss, 'MOD_STRIP', MOD_STEP, r);
    if (bonus >= 0) {
      setBonus(ss, bonus, value); // both boxes: an earlier run may have just cleared this one
      return bonusSwitched(s, bonus, value);
    }
    const cond = stripIndex(ss, 'COND_STRIP', COND_STEP, r);
    if (cond >= 0) return conditionSwitched(s, cond, value);
  }

  if (value !== true) return;
  for (const [name, action] of Object.entries(TICKS)) {
    if (!is(name)) continue;
    const starting = action === startBattle; // it needs little, so it can show its message sooner
    if (starting) s.readLog();
    else s.readAhead();
    let msg;
    try {
      msg = action(s);
    } finally {
      r.setValue(false); // after the action's reads: a read that follows a write makes Google recalculate first
    }
    if (msg) finish(s, msg);
    if (starting) refreshList(ss); // in case rows were deleted or sorted since the last edit; the message shows first
    return;
  }
}

// ---------- reading and writing ----------

/**
 * Stands in for the spreadsheet. In Google, finding a named range takes about 0.16 seconds and so does reading one,
 * however large. So the places of all names come from one table on Calculations (NAME_MAP), and the first read on a tab
 * reads all of it. What was read is kept until something is written, or until forget().
 */
class Book {
  constructor(ss) {
    this.ss = ss;
    this.tabs = {};
  }

  getRangeByName(name) {
    if (!this.places) this.findPlaces();
    if (!(name in this.places)) { // not in the table: ask Google
      const n = this.ss.getRangeByName(name);
      this.places[name] = n && [n.getSheet().getName(), n.getRow(), n.getColumn(), n.getNumRows(), n.getNumColumns()];
    }
    return this.places[name] && new Area(this, ...this.places[name]);
  }

  /** NAME_MAP has a row for each name: name, tab, row, column, rows, columns. */
  findPlaces() {
    this.places = {};
    const map = this.getRangeByName('NAME_MAP');
    if (!map) return; // an older sheet
    for (const [name, ...place] of map.getValues()) if (name !== '' && place[1] > 0) this.places[name] = place;
  }

  getSpreadsheetTimeZone() {
    return this.ss.getSpreadsheetTimeZone();
  }

  /** The real cells, for writing. */
  cells(tab, row, col, rows, cols) {
    return this.ss.getSheetByName(tab).getRange(row, col, rows, cols);
  }

  read(tab, row, col, rows, cols) {
    let all = this.tabs[tab];
    if (!all || all.length < row + rows - 1 || all[0].length < col + cols - 1) {
      const here = Object.values(this.places || {}).filter((p) => p && p[0] === tab);
      const bottom = Math.max(row + rows - 1, ...here.map((p) => p[1] + p[3] - 1));
      const right = Math.max(col + cols - 1, ...here.map((p) => p[2] + p[4] - 1));
      all = this.cells(tab, 1, 1, bottom, right).getValues();
      this.tabs[tab] = all;
    }
    return all.slice(row - 1, row + rows - 1).map((line) => line.slice(col - 1, col + cols - 1));
  }

  forget() {
    this.tabs = {};
  }
}

/** Stands in for a range of a Book. */
class Area {
  constructor(book, tab, row, col, rows, cols) {
    Object.assign(this, { book, tab, row, col, rows, cols });
  }

  /** The real cells. Reading from here gets what's in them this moment. */
  get now() {
    return this.book.cells(this.tab, this.row, this.col, this.rows, this.cols);
  }

  getSheet() { return { getName: () => this.tab }; }
  getRow() { return this.row; }
  getColumn() { return this.col; }
  getNumRows() { return this.rows; }
  getNumColumns() { return this.cols; }
  getCell(row, col) { return this.offset(row - 1, col - 1, 1, 1); }
  offset(row, col, rows, cols) { return new Area(this.book, this.tab, this.row + row, this.col + col, rows, cols); }
  getValues() { return this.book.read(this.tab, this.row, this.col, this.rows, this.cols); }
  getValue() { return this.getValues()[0][0]; }

  setValues(v) { this.write((cells) => cells.setValues(v)); }
  setValue(v) { this.write((cells) => cells.setValue(v)); }
  setFormula(v) { this.write((cells) => cells.setFormula(v)); }
  insertCheckboxes() { this.write((cells) => cells.insertCheckboxes()); }

  write(change) {
    change(this.now);
    this.book.forget(); // formulas may show something else now
  }
}

const BONUS_COLUMNS = ['MOD_NAME', 'MOD_VALUE', 'MOD_TARGET', 'MOD_ENDS', 'MOD_KIND', 'MOD_NOTES']; // first and last ones outermost

/**
 * Reads each named cell once and holds writes until save(), so the sheet changes in one go. A read that follows a write
 * makes Google recalculate and the Book read its tab again, so do the reading first. Read after a write only to get a
 * new result.
 */
class State {
  constructor(ss) {
    this.ss = ss;
    this.cells = {};
    this.lists = {};
    this.changed = {};
  }

  get(n) {
    if (!(n in this.cells)) this.cells[n] = this.ss.getRangeByName(n).getValue();
    return this.cells[n];
  }

  num(n) {
    const v = this.get(n);
    return typeof v === 'number' ? v : Number(v) || 0;
  }

  set(n, v) {
    this.cells[n] = v;
    this.changed[n] = v;
  }

  /** First column of a named range as a list. */
  list(n) {
    if (!(n in this.lists)) this.lists[n] = this.ss.getRangeByName(n).getValues().map((row) => row[0]);
    return this.lists[n];
  }

  /** The condition boxes. */
  get conditions() {
    if (!this.strip) this.strip = this.ss.getRangeByName('COND_STRIP').getValues();
    return this.strip;
  }

  /** Reads what nearly every action needs, before anything is written. Also puts right a bonus box that was missed. */
  readAhead() {
    this.readLog();
    [...BONUS_COLUMNS, 'MOD_ACTIVE', 'MOD_SKIP', 'MOD_QUICK', 'COND_NAME'].forEach((n) => this.list(n));
    this.conditions; // eslint-disable-line no-unused-expressions
    ['HP_MAX', 'HP_DMG', 'SKULLS', 'SKULL_MAX'].forEach((n) => this.get(n));
    matchBonusBoxes(this.ss);
  }

  readLog() {
    this.log = this.ss.getRangeByName('ACTION_LOG').getValues().map((row) => [row[0]]);
  }

  save() {
    for (const [n, v] of Object.entries(this.changed)) {
      const r = this.ss.getRangeByName(n);
      if (v === ROLL_FORMULA) r.setFormula(v);
      else r.setValue(v);
    }
    this.changed = {};
  }

  /** Saves, lets the formulas catch up, and forgets what was read before. */
  refresh() {
    this.save();
    SpreadsheetApp.flush();
    this.cells = {};
    this.lists = {};
    this.strip = null;
  }

  /** Damage-based HP. Reads Max HP, not HP_CUR, because HP_CUR previews whatever is in Damage or Heal. */
  get hp() {
    return this.num('HP_MAX') - this.num('HP_DMG');
  }

  set hp(v) {
    const dmg = this.num('HP_MAX') - Math.min(v, this.num('HP_MAX'));
    this.set('HP_DMG', dmg === 0 ? '' : dmg);
  }

  get hpText() {
    return `${this.hp}/${this.num('HP_MAX')} HP`;
  }

  get dead() {
    return this.hp <= this.num('HP_DEAD') || this.num('SKULLS') >= this.num('SKULL_MAX');
  }
}

/** Shows a message at the top of the Battle tab. */
function say(s, msg) {
  s.ss.getRangeByName('LAST_ACTION').setValue(msg);
}

/** Writes everything that changed, shows the message and logs it. */
function finish(s, msg) {
  s.save();
  say(s, msg);
  const stamp = Utilities.formatDate(new Date(), s.ss.getSpreadsheetTimeZone(), 'MMM d HH:mm');
  s.log = [[`${stamp}  ${msg}`], ...s.log.slice(0, -1)];
  s.ss.getRangeByName('ACTION_LOG').setValues(s.log);
}

const signed = (n) => (n < 0 ? String(n) : `+${n}`);
const plus = (n) => (n ? signed(n) : ''); // for "d20" and "d20+1"
const sentence = (parts) => parts.filter(Boolean).join(' ');
const recoveries = (n) => `${n} ${n === 1 ? 'recovery' : 'recoveries'}`;

// Strips are rows of box + label pairs, "step" columns apart. Boxes count left to right, then down.
const perRow = (strip, step) => Math.floor(strip.getNumColumns() / step);

/** Which box of a strip was edited, or -1. */
function stripIndex(ss, name, step, r) {
  const strip = ss.getRangeByName(name);
  const row = r.getRow() - strip.getRow();
  const off = r.getColumn() - strip.getColumn();
  if (row < 0 || row >= strip.getNumRows() || off < 0 || off >= strip.getNumColumns() || off % step !== 0) return -1;
  return row * perRow(strip, step) + off / step;
}

function stripBox(ss, name, step, i) {
  const strip = ss.getRangeByName(name);
  const n = perRow(strip, step);
  return strip.getCell(Math.floor(i / n) + 1, (i % n) * step + 1);
}

/** The names of the conditions that are ticked. */
function activeConditions(s) {
  const strip = s.conditions;
  const n = perRow(s.ss.getRangeByName('COND_STRIP'), COND_STEP);
  return s
    .list('COND_NAME')
    .map((name, i) => ({ name, i, on: strip[Math.floor(i / n)][(i % n) * COND_STEP] === true }))
    .filter((c) => c.on);
}

// ---------- counters and attack cycles ----------

const TRIGGER = /^(on|even|odd|nat)\b/i; // a power's Type when it's what an attack leads to: On hit, Even miss, Nat 16+
const CYCLE_AC = { Opening: 1, Flow: 2, Finishing: 3 }; // a monk's standard attacks, and the AC each gives until your next turn
const CYCLE_NEXT = {
  '': 'Start your cycle with an opening attack.',
  Opening: 'Next in your cycle: a flow attack, or another opening.',
  Flow: 'Next in your cycle: a finishing attack, or an opening.',
  Finishing: 'Next in your cycle: an opening attack.',
};
const CYCLE_ENDS = 'End of attack cycle';

const singular = (name) => String(name).trim().toLowerCase().replace(/([^us])s$/, '$1');

/** What a usage such as "1 Ki" or "1/arc + 2 Command points" costs: which counter, and how many. Null if it's free. A blank Full is no limit. */
function price(s, usage) {
  const m = String(usage).match(/(?:^|\+ ?)(\d+) ([^/+]+)$/);
  if (!m) return null;
  const i = s.list('TRACK_NAME').findIndex((name) => name !== '' && singular(name) === singular(m[2]));
  return i < 0 ? null : { cell: `TRACK_${i + 1}`, name: s.list('TRACK_NAME')[i], full: Number(s.list('TRACK_FULL')[i]) || Infinity, n: Number(m[1]) };
}

/** Why a power or item can't be used now, or '' if there are points enough. Ask before anything is marked. */
function tooDear(s, src, row) {
  const cost = price(s, s.list(`${src}_USAGE`)[row]);
  if (!cost || s.num(cost.cell) >= cost.n) return '';
  return `${s.list(`${src}_NAME`)[row]} costs ${cost.n} ${cost.name}, and you have ${s.num(cost.cell)}.`;
}

/** Pays for a use that tooDear() allows, or gives the points back when it's taken back. Returns what to tell the player. */
function pay(s, cost, used) {
  if (!cost) return '';
  const left = s.num(cost.cell);
  const now = used ? left - cost.n : Math.max(left, Math.min(left + cost.n, cost.full));
  s.set(cost.cell, now);
  return used ? `Spent ${cost.n} ${cost.name}, ${now} left.` : `${cost.name} back to ${now}.`;
}

/** The opening, flow or finishing attack that a power row is, or that it follows. -1 if neither. */
function cycleRow(s, i) {
  const types = s.list('POW_TYPE').map(String);
  let k = i;
  while (k > 0 && TRIGGER.test(types[k])) k -= 1;
  return types[k] in CYCLE_AC ? k : -1;
}

/**
 * A monk's opening, flow or finishing attack: AC until the next turn, and what lasted for the cycle ends.
 * Its own box counts it once a turn. A result, such as On hit, only counts it if that attack isn't counted yet. My turn
 * may be off by then, because a player who clicks quickly can untick it before the script gets to the result.
 */
function cycleAttack(s, i, isResult) {
  const type = String(s.list('POW_TYPE')[i]);
  const name = s.list('POW_NAME')[i];
  const myTurn = s.get('TURN') === true;
  const last = s.get('CYCLE_AT');
  if (last === `${type} ${i} now` && (myTurn || isResult)) return '';
  if (last === `${type} ${i}` && !myTurn && isResult) return ''; // ticked after the turn
  const ac = `${type} attack`;
  const over = switchOff(s, (b) => (type !== 'Flow' && b.until === CYCLE_ENDS) || /^(Opening|Flow|Finishing) attack$/.test(b.name));
  clearQuick(s);
  const counted = fileBonus(s, { name: ac, value: CYCLE_AC[type], target: 'AC', until: 'Start of my next turn', kind: 'Other' });
  s.set('CYCLE_AT', `${type} ${i} now`);
  const ended = over.filter((b) => !/^(Opening|Flow|Finishing) attack$/.test(b));
  return sentence([
    `${ac}: ${name}.`,
    counted ? `+${CYCLE_AC[type]} AC until the start of your next turn.` : `Add ${CYCLE_AC[type]} to AC yourself until your next turn: all ten bonus boxes are taken.`,
    ended.length && `Ended: ${ended.join(', ')}.`,
    CYCLE_NEXT[type],
  ]);
}

/** Where a monk is in the cycle, for the start of a turn. Nothing for anyone else. */
function cycleHint(s) {
  if (!s.list('POW_TYPE').some((t) => t in CYCLE_AC)) return '';
  return CYCLE_NEXT[String(s.get('CYCLE_AT')).split(' ')[0]] || '';
}

/** The orange box next to a power: pays for it, counts a monk's attack, and switches on the bonus with its name. */
function tapPower(s, i) {
  const name = s.list('POW_NAME')[i];
  const refused = tooDear(s, 'POW', i);
  if (refused) {
    say(s, refused);
    return '';
  }
  const cost = price(s, s.list('POW_USAGE')[i]);
  const attack = cycleRow(s, i); // ticking what an attack led to counts the attack too, if you hadn't yet
  const parts = [attack >= 0 && cycleAttack(s, attack, attack !== i), cost && `${name}: ${pay(s, cost, true).replace(/^S/, 's')}`];
  if (attack !== i) parts.push(linkedBonus(s, 'POW', i, true) || (activeBonuses(s).some((b) => singular(b.name) === singular(name)) && `${name} is already on.`));
  return sentence(parts);
}

/** How many battle and arc uses a usage gives, and its recharge number. Cyclic is once per battle (HH 181). */
function pools(usage) {
  const u = String(usage);
  const recharge = u.match(/^Recharge\D*(\d*)/i);
  const battle = u.match(/(\d+)\/battle/i);
  const arc = u.match(/(\d+)\/arc/i);
  return {
    recharge: recharge ? Number(recharge[1]) || 11 : 0,
    battle: recharge || /^Cyclic/i.test(u) ? 1 : battle ? Number(battle[1]) : 0,
    arc: arc ? Number(arc[1]) : /^(Arc|Chain)/i.test(u) ? 1 : 0,
  };
}

// ---------- use boxes ----------

/** Runs fn(name, usage, boxes) for each power and magic item. boxes is that row's ticks, battle uses first; fn may change them. */
function eachUse(s, fn) {
  for (const src of Object.values(SOURCES)) {
    const range = s.ss.getRangeByName(`${src}_USES`);
    const boxes = range.getValues();
    const before = JSON.stringify(boxes);
    const names = s.list(`${src}_NAME`);
    s.list(`${src}_USAGE`).forEach((usage, i) => fn(names[i], usage, boxes[i]));
    if (JSON.stringify(boxes) !== before) range.setValues(boxes);
  }
}

/** A use box in the Battle list: pass it on to the power or item it belongs to. */
function useInBattle(s, t, value) {
  const { ss } = s;
  const keys = ss.getRangeByName('LIST_SRC').getValues();
  const boxes = ss.getRangeByName('LIST_USES').getValues();
  // Using something up can take its row off the list (Show: Available, or your last potion). A second tick that was
  // already on its way then points at the row that moved up, so leave it out rather than mark the wrong thing. It shows
  // in two ways: an earlier run has redrawn the box since the click, or the list moved only a moment ago.
  const canMove = s.get('POW_SHOW') === 'Available' || String(keys[t.row][0]).charAt(0) === ONE_USE;
  const redrawn = t.single && canMove && boxes[t.row][t.col] !== value;
  if (redrawn || startedAt < s.num('LIST_MOVED') + 1500) {
    refreshList(ss);
    return say(s, "The list had just moved, so that last tick wasn't counted. Tick it again.");
  }
  const told = [];
  for (let k = t.row; k < t.row + t.rows; k++) {
    const key = String(keys[k][0]);
    const i = Number(key.slice(1));
    if (key.charAt(0) === ONE_USE && t.single && t.col === 0 && value === true) told.push(useItem(s, i - 1));
    if (key.charAt(0) === TAP && t.single && t.col === 0 && value === true) told.push(tapPower(s, i - 1));
    const src = SOURCES[key.charAt(0)];
    if (!src) continue;
    const refused = t.single && value === true && tooDear(s, src, i - 1);
    if (refused) {
      say(s, refused); // refreshList below unticks the box
      continue;
    }
    const p = pools(s.list(`${src}_USAGE`)[i - 1]);
    const target = ss.getRangeByName(`${src}_USES`);
    for (let c = t.col; c < t.col + t.cols; c++) {
      if (c >= p.battle + p.arc || c >= target.getNumColumns()) continue; // no box shows there
      target.getCell(i, c + 1).setValue((t.single ? value : boxes[k][c]) === true);
      if (t.single) told.push(useMarked(s, src, i - 1, value));
    }
  }
  if (told.some(Boolean)) finish(s, sentence(told));
  const after = refreshList(ss);
  if (after.some(([key], k) => key !== keys[k][0])) ss.getRangeByName('LIST_MOVED').setValue(Date.now());
}

/** A use that was ticked or taken back: its points, and the bonus with its name. */
function useMarked(s, src, row, used) {
  const usage = s.list(`${src}_USAGE`)[row];
  const regained = !used && pools(usage).recharge; // unticked because it recharged: the points are gone
  return sentence([!regained && pay(s, price(s, usage), used === true), linkedBonus(s, src, row, used)]);
}

/**
 * Bonuses can have the same name as a power or item. Marking a use switches them on, and taking back the only use
 * switches them off again. Returns what to tell the player.
 */
function linkedBonus(s, src, row, used) {
  const plain = (v) => String(v).trim().toLowerCase();
  const name = plain(s.list(`${src}_NAME`)[row]);
  const slots = stripSize(s.ss);
  const same = [...s.list('MOD_NAME').keys()].filter((k) => k < slots && name !== '' && plain(s.list('MOD_NAME')[k]) === name);
  const isOn = (k) => s.list('MOD_ACTIVE')[k] === true;
  const change = same.filter((k) => isOn(k) !== (used === true));
  const again = same.filter((k) => used && isOn(k) && s.list('MOD_SKIP')[k] !== true && outlivesTurn(s, k)); // its time starts over
  again.forEach((k) => bonusSwitched(s, k, true));
  const describe = (k) => {
    const { bonus, until } = bonusText(s, k);
    return used ? `${bonus}, ${lasts(until)}` : bonus;
  };
  const renewed = again.length > 0 && `On again: ${again.map(describe).join('; ')}.`;
  if (!change.length) return renewed || '';
  if (!used) {
    const usage = String(s.list(`${src}_USAGE`)[row]);
    if (/desperate/i.test(usage) || (pools(usage).recharge && s.get('IN_BATTLE') !== true)) return ''; // regained, not taken back
    if (s.ss.getRangeByName(`${src}_USES`).getValues()[row].includes(true)) return ''; // another use still counts
  }
  const told = change.map((k) => {
    setBonus(s.ss, k, used === true);
    bonusSwitched(s, k, used === true);
    return describe(k);
  });
  return sentence([`${used ? 'On now' : 'Off again'}: ${told.join('; ')}.`, renewed]);
}

/** Makes the boxes in the Battle list match the ones on the Powers and Items tabs. Returns where each row comes from. */
function refreshList(ss) {
  SpreadsheetApp.flush(); // the list may have just gained, lost or moved a row
  const list = ss.getRangeByName('LIST_USES');
  const now = list.getValues();
  const from = {};
  for (const [key, src] of Object.entries(SOURCES)) from[key] = ss.getRangeByName(`${src}_USES`).getValues();
  const keys = ss.getRangeByName('LIST_SRC').getValues();
  let same = true;
  const want = keys.map(([key], k) => {
    const own = (from[String(key).charAt(0)] || [])[Number(String(key).slice(1)) - 1] || [];
    return now[k].map((v, c) => {
      const on = own[c] === true;
      if (on !== (v === true)) same = false;
      return on;
    });
  });
  if (!same) list.setValues(want);
  return keys;
}

// ---------- hit points ----------

/** Takes n damage, temp HP first. Returns what to tell the player. */
function takeDamage(s, n, what) {
  const before = s.hp;
  const temp = Math.ceil(s.num('HP_TEMP'));
  const soaked = Math.min(temp, n);
  if (soaked) s.set('HP_TEMP', temp - soaked);
  s.hp = before - (n - soaked);

  const parts = [`Took ${n}${what ? ` ${what}` : ''} damage${soaked ? `, ${soaked} of it from temp HP` : ''}: ${s.hpText}.`];
  const dropped = before > 0 && s.hp <= 0;
  if (dropped) s.set('SKULLS', s.num('SKULLS') + 1);
  if (s.dead) {
    parts.push(`That kills you${s.num('SKULLS') >= s.num('SKULL_MAX') ? `: ${s.num('SKULLS')} Skulls` : ': half your max HP below 0'}.`);
  } else if (dropped) {
    parts.push(`You're down, and that's a Skull (${s.num('SKULLS')} of ${s.num('SKULL_MAX')}).`);
    parts.push('Roll a death save at the start of each of your turns: 16+ gets you up.');
  } else if (before > s.num('STAGGERED_AT') && s.hp <= s.num('STAGGERED_AT')) {
    parts.push("You're staggered.");
  }
  return sentence(parts);
}

/** Heals n, starting from 0 if you are down (HH 305). */
function heal(s, n) {
  s.hp = Math.max(s.hp, 0) + n;
}

/** What an amount such as "23", "15/2" or "=12+5" comes to. NaN for anything else. */
function total(text) {
  if (!/^=?[-+]?\d*[.,]?\d+([+/]\d*[.,]?\d+)*$/.test(text)) return NaN;
  const divide = (term) => term.split('/').map(Number).reduce((a, b) => a / b);
  return text.replace('=', '').replace(/,/g, '.').split('+').map(divide).reduce((a, b) => a + b);
}

/**
 * An amount typed in Damage or Heal. "=60" in either one sets your HP to 60. Damage rounds down and healing rounds up.
 * Both cells are plain text, or Sheets would turn 12/2 into a date.
 */
function hpEntry(s, r, typed, healing) {
  if (typed === '' || typed === null) return;
  const inCell = () => String(r.now.getFormula() || r.now.getValue());
  const entry = String(r.now.getFormula() || typed); // even in a plain text cell, =60 can arrive as a formula
  const text = entry.replace(/\s/g, '');
  const n = total(text);
  const exact = Math.abs(n); // the cell says which way it goes, so -12 under Damage is 12 damage too
  const amount = healing ? Math.ceil(exact) : Math.floor(exact);

  let msg;
  if (!Number.isFinite(n) || amount > 2000) { // 2000: without the plain text format, 12/2 turns into a date
    msg = `Type how much ${healing ? 'you heal, such as 14' : 'damage you take, such as 23 or 15/2'}. =60 sets your HP to 60.`;
  } else if (/^=\d+([.,]\d+)?$/.test(text)) {
    s.hp = Math.floor(n);
    msg = `HP set to ${s.hpText}.`;
  } else if (amount > 0 && healing) {
    heal(s, amount);
    msg = `Healed ${amount}: ${s.hpText}.`;
  } else if (amount > 0) {
    msg = takeDamage(s, amount);
    const untilHit = activeBonuses(s).filter((b) => b.until === "Until I'm hit").map((b) => b.name);
    if (untilHit.length) msg += ` If that was a hit, untick ${untilHit.join(' and ')}.`;
  }

  // Empty the cell, unless the next number is already in it.
  if (inCell() === entry) r.setValue('');
  if (msg) finish(s, msg);
}

/** Someone typed over HP now: treat it as "set HP", then put the formula back. */
function hpOverwrite(s, r) {
  const v = r.getValue();
  r.setFormula(HP_FORMULA);
  if (typeof v !== 'number') return;
  s.hp = Math.floor(v);
  finish(s, `HP set to ${s.hpText}.`);
}

// ---------- recoveries ----------

/** Uses up one recovery. Healing is halved, rounded up, once you have none left (HH 304). */
function useRecovery(s) {
  const left = s.num('REC_LEFT');
  if (left > 0) {
    s.set('REC_LEFT', left - 1);
    const note = left === 1 ? `That was your last recovery.${desperate(s)}` : `${recoveries(left - 1)} left.`;
    return { share: 1, note };
  }
  s.set('REC_OVER', s.num('REC_OVER') + 1);
  return { share: 0.5, note: 'You had no recoveries left: half healing, and -1 to attacks and defenses until a full heal-up.' };
}

/** Arc/desperate powers come back when you fail a death save or spend your last recovery. */
function desperate(s) {
  const spent = [];
  eachUse(s, (name, usage, boxes) => {
    if (usage === 'Arc/desperate' && boxes.includes(true)) spent.push(name);
  });
  return spent.length ? ` Once per arc this regains ${spent.join(' and ')}: untick ${spent.length > 1 ? 'them' : 'it'}.` : '';
}

/** What you rolled for healing, or null to use the average. */
function rolled(s) {
  const n = s.get('HEAL_ROLL');
  return typeof n === 'number' && n > 0 ? Math.ceil(Math.min(n, 2000)) : null;
}

/** Spends a recovery and heals: what's typed in Rolled, or the average plus "extra". Then Rolled goes back to the average. */
function healWithRecovery(s, extra, cap) {
  const roll = rolled(s);
  const used = useRecovery(s);
  const full = roll === null ? s.num('REC_AVG') + (extra || 0) : roll;
  const amount = Math.ceil(Math.min(cap || Infinity, full) * used.share);
  heal(s, amount);
  if (roll !== null) s.set('HEAL_ROLL', ROLL_FORMULA);
  return { amount, note: used.note, how: roll === null ? '' : ` from your roll of ${roll}` };
}

/** A number typed in Rolled waits for the next box you tick. */
function rollEntry(s) {
  const v = s.get('HEAL_ROLL');
  if (rolled(s) !== null) return say(s, `Your next recovery uses your roll of ${rolled(s)}. Now tick Recovery, Rally or Death save made.`);
  s.set('HEAL_ROLL', ROLL_FORMULA);
  s.save();
  if (v !== '' && !String(v).startsWith('avg')) say(s, `Type the total you rolled, such as ${s.num('REC_AVG')}. Leave it alone to use the average.`);
}

const DEAD = "You're dead. If someone brings you back, set your HP and Skulls yourself.";

function recovery(s) {
  if (s.dead) return DEAD;
  const h = healWithRecovery(s);
  return `Recovery: healed ${h.amount}${h.how}, now ${s.hpText}. ${h.note}`;
}

function rally(s) {
  if (s.dead) return DEAD;
  const again = s.get('RALLIED') === true;
  s.set('RALLIED', true);
  const h = healWithRecovery(s);
  return sentence([
    `Rallied: healed ${h.amount}${h.how}, now ${s.hpText}. ${h.note}`,
    again && "You'd already rallied this battle, so this one needed a quick action and an 11+ save.",
  ]);
}

function spendOnly(s) {
  const used = useRecovery(s);
  return `Spent a recovery. ${used.note} If it heals you, roll ${s.get('REC_ROLL')} and type the total under Heal.`;
}

// ---------- death saves ----------

function deathSaveMade(s) {
  if (s.dead) return DEAD;
  if (s.hp > 0) return "You're not down, so there's no death save to make.";
  const h = healWithRecovery(s);
  return `You're up at ${s.hpText}. ${h.note} On a 16 to 19 that was your whole turn; on a 20+ take your turn as normal.`;
}

function deathSaveFailed(s) {
  if (s.dead) return DEAD;
  if (s.hp > 0) return "You're not down, so there's no death save to fail.";
  s.set('SKULLS', s.num('SKULLS') + 1);
  const skulls = s.num('SKULLS');
  const max = s.num('SKULL_MAX');
  if (skulls >= max) return `Death save failed: ${skulls} Skulls. That kills you.`;
  return `Death save failed: Skull ${skulls} of ${max}. Your turn ends.${desperate(s)}`;
}

// ---------- bonuses ----------

/** Bonuses and timed conditions that are on, from the strip rows and the always-on rows. */
function activeBonuses(s) {
  const conditions = s.list('COND_NAME');
  return s
    .list('MOD_ACTIVE')
    .map((v, i) => {
      const [own, target] = [s.list('MOD_NAME')[i], s.list('MOD_TARGET')[i]];
      const condition = conditions.includes(target); // "Dazed", or "Dazed from Hag" if you said who
      const name = condition ? sentence([target, own && own !== target && `from ${own}`]) : own || target;
      return { i, on: v === true, name, target, condition, until: String(s.list('MOD_ENDS')[i]) };
    })
    .filter((b) => b.on && b.name !== '');
}

const stripSize = (ss) => {
  const strip = ss.getRangeByName('MOD_STRIP');
  return strip.getNumRows() * perRow(strip, MOD_STEP);
};

/** Switches off bonuses and timed conditions that match. Returns their names. */
function switchOff(s, matches) {
  const slots = stripSize(s.ss);
  const off = [];
  for (const b of activeBonuses(s)) {
    if (b.i >= slots || !matches(b)) continue;
    setBonus(s.ss, b.i, false);
    bonusSwitched(s, b.i, false);
    off.push(b.name);
  }
  return off;
}

/** "Shield of Faith (+2 AC)" and how long it lasts. */
function bonusText(s, i) {
  const [value, target, until] = ['MOD_VALUE', 'MOD_TARGET', 'MOD_ENDS'].map((n) => s.list(n)[i]);
  const what = [typeof value === 'number' ? signed(value) : '', target].filter(Boolean).join(' ');
  return { bonus: `${s.list('MOD_NAME')[i]}${what ? ` (${what})` : ''}`, until: String(until) };
}

/** Ticks or unticks a bonus on both tabs. */
function setBonus(ss, i, on) {
  stripBox(ss, 'MOD_STRIP', MOD_STEP, i).setValue(on);
  ss.getRangeByName('MOD_ON').getCell(i + 1, 1).setValue(on);
}

/** The On boxes on the Character tab. The numbers follow the boxes on Battle, so tick those too. */
function bonusOnCharacter(s, t, value) {
  const boxes = s.ss.getRangeByName('MOD_ON').getValues();
  for (let i = t.row; i < t.row + t.rows; i++) {
    const on = (t.single ? value : boxes[i][0]) === true;
    setBonus(s.ss, i, on);
    bonusSwitched(s, i, on);
  }
}

/** Puts the On boxes on the Character tab right if an earlier, very quick tick was missed. */
function matchBonusBoxes(ss) {
  const list = ss.getRangeByName('MOD_ON');
  const now = list.getValues();
  const strip = ss.getRangeByName('MOD_STRIP').getValues();
  const n = strip[0].length / MOD_STEP;
  const want = now.map((row, i) => [strip[Math.floor(i / n)][(i % n) * MOD_STEP] === true]);
  if (want.some(([on], i) => on !== (now[i][0] === true))) list.setValues(want);
}

function setFlag(s, name, i, v) {
  if (s.list(name)[i] === v) return;
  s.list(name)[i] = v;
  s.ss.getRangeByName(name).getCell(i + 1, 1).setValue(v);
}

const ADDED = 'Added in play'; // the note on a row that came from "New bonus or condition"

/** Empties rows that were added in play and are now off. */
function clearQuick(s) {
  const quick = s.list('MOD_QUICK');
  const slots = stripSize(s.ss);
  for (let i = 0; i < slots; i++) {
    if (quick[i] !== true || s.list('MOD_ACTIVE')[i] === true) continue;
    setFlag(s, 'MOD_QUICK', i, false);
    if (!String(s.list('MOD_NOTES')[i]).startsWith(ADDED)) continue; // you've since put your own bonus there
    writeBonus(s, i, {});
  }
}

/** Fills a whole bonus row in one go. A column that isn't given is emptied. */
function writeBonus(s, i, row) {
  const names = BONUS_COLUMNS;
  const at = names.map((n) => s.ss.getRangeByName(n));
  const left = at[0].getColumn();
  const cells = Array(at[at.length - 1].getColumn() - left + 1).fill('');
  names.forEach((n, k) => {
    s.list(n)[i] = row[n] ?? '';
    cells[at[k].getColumn() - left] = row[n] ?? '';
  });
  at[0].offset(i, 0, 1, cells.length).setValues([cells]);
}

/** "End of my next turn" has to survive the end of this one if it starts during your turn. */
const outlivesTurn = (s, i) => s.get('TURN') === true && s.list('MOD_ENDS')[i] === 'End of my next turn';

/** After a bonus box changes: note whether it outlives this turn, and tick or untick the condition it stands for. */
function bonusSwitched(s, i, on) {
  s.list('MOD_ACTIVE')[i] = on;
  setFlag(s, 'MOD_SKIP', i, on && outlivesTurn(s, i));
  matchCondition(s, s.list('MOD_TARGET')[i]);
}

/** Ticks or unticks a condition's box to match the bonus rows that stand for it. */
function matchCondition(s, target) {
  const cond = s.list('COND_NAME').indexOf(target);
  if (cond >= 0) setCondition(s, cond, activeBonuses(s).some((b) => b.target === target));
}

/** Changes on the Character tab to what a bonus changes. Rows that are off have no condition box to move. */
function targetChanged(s, t, oldTarget) {
  const active = [...Array(t.rows).keys()].map((k) => t.row + k).filter((i) => s.list('MOD_ACTIVE')[i] === true);
  if (!active.length) return;
  matchCondition(s, oldTarget); // not known when several rows change at once
  active.forEach((i) => matchCondition(s, s.list('MOD_TARGET')[i]));
}

function setCondition(s, cond, on) {
  const n = perRow(s.ss.getRangeByName('COND_STRIP'), COND_STEP);
  const row = s.conditions[Math.floor(cond / n)];
  const col = (cond % n) * COND_STEP;
  if ((row[col] === true) === on) return;
  row[col] = on;
  stripBox(s.ss, 'COND_STRIP', COND_STEP, cond).setValue(on);
}

/** A condition box ticked by hand. Unticking one also stops its timer, if it has one. */
function conditionSwitched(s, cond, on) {
  const name = s.list('COND_NAME')[cond];
  if (on) say(s, `${name}: ${s.list('COND_EFFECT')[cond]}.`);
  else switchOff(s, (b) => b.target === name);
}

/** Puts a bonus or timed condition in the first free slot and switches it on. False if all ten are taken. */
function fileBonus(s, { name, value, target, until, kind }) {
  const slots = stripSize(s.ss);
  const free = (v, k) => v === '' && s.list('MOD_VALUE')[k] === '' && s.list('MOD_TARGET')[k] === '';
  let i = s.list('MOD_NAME').findIndex((v, k) => k < slots && free(v, k));
  if (i < 0) i = s.list('MOD_NAME').findIndex((v, k) => k < slots && s.list('MOD_QUICK')[k] === true && s.list('MOD_ACTIVE')[k] !== true && String(s.list('MOD_NOTES')[k]).startsWith(ADDED));
  if (i < 0) return false;
  writeBonus(s, i, { MOD_NAME: name, MOD_VALUE: value, MOD_TARGET: target, MOD_ENDS: until, MOD_KIND: kind, MOD_NOTES: `${ADDED}: this row empties itself` });
  setFlag(s, 'MOD_QUICK', i, true);
  setBonus(s.ss, i, true);
  bonusSwitched(s, i, true);
  return true;
}

/** New bonus or condition: filed in the first free slot, switched on, and timed. Something missing is only asked for, not logged. */
function addEffect(s) {
  const target = String(s.get('BONUS_TO') || PICK);
  if (target === PICK) return say(s, 'Pick what it changes first, such as AC or Dazed, then tick Add it.');
  const cond = s.list('COND_NAME').indexOf(target);
  const val = s.get('BONUS_VALUE'); // 0 shows the words "e.g. +2"
  const n = Number(val);
  if (cond < 0 && (val === '' || !n || typeof val === 'boolean')) return say(s, `Type how much it changes ${target} first, such as 2 or -4, then tick Add it.`);
  const until = String(s.get('BONUS_UNTIL') || 'End of battle');

  const from = String(s.get('BONUS_FROM') || '').trim();
  const what = cond >= 0 ? target : `${signed(n)} ${target}`;
  const filed = fileBonus(s, {
    name: from || (cond >= 0 ? target : `${target} ${signed(n)}`), // not "+2 AC": Sheets reads text that starts with + as a formula
    value: cond >= 0 ? '' : n,
    target,
    until,
    kind: cond >= 0 ? 'Condition' : 'Spell or power',
  });
  if (!filed) return say(s, 'All ten bonus boxes are taken. Clear a row under Bonuses on the Character tab, then tick Add it again.');
  for (const [field, empty] of [['BONUS_VALUE', 0], ['BONUS_FROM', 0], ['BONUS_TO', PICK], ['BONUS_UNTIL', 'End of battle']]) s.set(field, empty);
  // a message can't start with + or -, or it turns into a formula
  if (cond >= 0) return `${target}${from ? ` from ${from}` : ''}, ${lasts(until)}: ${s.list('COND_EFFECT')[cond]}.`;
  return `On now: ${from ? `${from} (${what})` : what}, ${lasts(until)}.`;
}

/** A "Lasts" value as the end of a sentence. */
function lasts(until) {
  const n = until.match(/(\d+\+)$/);
  if (/ save /.test(until)) return `until you save (${n[1]})`;
  if (until.startsWith('While I')) return `while you sustain it (${n[1]} each turn)`;
  if (until.startsWith('While they')) return 'while they sustain it';
  if (until === CYCLE_ENDS) return 'until after your next opening or finishing attack';
  if (until === "Until I'm hit") return "until you're hit";
  if (until === 'Until I hit') return 'until you hit';
  if (until === 'Until I switch it off' || until === '') return 'until you untick it';
  if (until === 'Permanent') return 'for good';
  return `until the ${until.replace(' my ', ' your ').replace(/^(.)/, (c) => c.toLowerCase())}`;
}

// ---------- your turn ----------

function turnStart(s) {
  const down = s.hp <= 0;
  const parts = ['Your turn.'];
  if (s.dead) return sentence([...parts, DEAD]);
  const off = switchOff(s, (b) => b.until === 'Start of my next turn');
  if (off.length) parts.push(`Ended: ${off.join(', ')}.`);
  if (down) parts.push(`You're down: roll a death save, d20${plus(s.num('SAVE_BONUS'))}. On a 16+ tick Death save made, otherwise Death save failed.`);
  if (activeConditions(s).some((c) => c.name === 'Stunned')) parts.push(`Stunned: roll d20${plus(s.num('SAVE_BONUS'))}, and on a 16+ you still get one action.`);

  const on = activeBonuses(s);
  const songs = on.filter((b) => b.until.startsWith('While I'));
  if (songs.length && down) {
    parts.push(`You can't sustain ${songs.map((b) => b.name).join(', ')} while you're down, so untick it.`);
  } else if (songs.length) {
    parts.push(`Roll to sustain ${songs.map((b) => `${b.name} ${b.until.match(/\d+\+$/)[0]}`).join(', ')}. If you fail or stop, untick it under Bonuses.`);
  }

  const ask = on.filter((b) => b.until === 'While they sustain it').map((b) => b.name);
  if (ask.length) parts.push(`Ask if ${ask.join(' and ')} is still going. If not, untick it under Bonuses.`);
  clearQuick(s);
  if (!down) parts.push(cycleHint(s));
  const ongoing = ongoingDamage(s);
  parts.push(ongoing > 0 ? `When you're done, untick My turn: you take ${ongoingText(s)} damage, then roll saves.` : "Untick My turn when you're done.");
  return sentence(parts);
}

const ongoingDamage = (s) => Math.floor(s.num('ONGOING')); // half of it, for one, rounds down
const ongoingText = (s) => [ongoingDamage(s), 'ongoing', s.get('ONGOING_TYPE') || ''].filter(Boolean).join(' ');

/** End of turn, in the book's order (HH 292): ongoing damage, saves, then effects that end now. */
function turnEnd(s) {
  const parts = ['Turn over.'];
  const saves = [];

  const ongoing = ongoingDamage(s);
  if (ongoing > 0) {
    parts.push(takeDamage(s, ongoing, `ongoing ${s.get('ONGOING_TYPE') || ''}`.trim()));
    saves.push(`ongoing damage (${String(s.get('ONGOING_SAVE') || '11+').replace('Save ', '')})`);
  }

  const on = activeBonuses(s);
  on.filter((b) => / save /.test(b.until)).forEach((b) => saves.push(`${b.name} (${b.until.replace(' save', '')})`));
  activeConditions(s).filter((c) => !on.some((b) => b.target === c.name)).forEach((c) => saves.push(`${c.name} (if a save ends it)`)); // the ones without a timer
  if (saves.length) parts.push(`Roll a save, d20${plus(s.num('SAVE_BONUS'))}, for: ${saves.join(', ')}. For each one you make, untick it or delete the ongoing damage.`);

  const skip = s.list('MOD_SKIP');
  const waiting = on.filter((b) => b.until === 'End of my next turn' && skip[b.i] === true).map((b) => b.i);
  const off = switchOff(
    s,
    (b) => b.until === 'End of this turn' || (b.until === 'End of my next turn' && !waiting.includes(b.i)),
  );
  waiting.forEach((i) => setFlag(s, 'MOD_SKIP', i, false));
  const cycle = String(s.get('CYCLE_AT'));
  if (cycle) s.set('CYCLE_AT', cycle.endsWith(' now') ? cycle.slice(0, -4) : ''); // a turn without an attack starts the cycle over
  if (off.length) parts.push(`Ended: ${off.join(', ')}.`);
  clearQuick(s);
  return sentence(parts);
}

// ---------- battles ----------

function startBattle(s) {
  s.set('HP_TEMP', 0); // temp HP goes when you roll initiative (HH 313)
  s.set('RALLIED', false);
  s.set('TURN', false);
  s.set('IN_BATTLE', true);
  s.set('CYCLE_AT', '');
  return `Battle started. Roll initiative: d20${signed(s.num('INIT'))}. Tick My turn each time it comes up.`;
}

/** Unticks battle uses and lists the recharge powers still to roll for. The Battle list needs a refresh afterwards. */
function resetBattleUses(s) {
  const rolls = [];
  eachUse(s, (name, usage, boxes) => {
    const p = pools(usage);
    if (p.recharge) {
      if (boxes[0] === true) rolls.push(`${name} ${p.recharge}+`);
    } else {
      for (let c = 0; c < p.battle && c < boxes.length; c++) boxes[c] = false;
    }
  });
  return rolls;
}

/** Trackers: "resets on" and "reset to" are on the Character tab, the count is on Battle. */
function resetTrackers(s, moments) {
  s.list('TRACK_RESETS').forEach((when, i) => {
    const full = s.list('TRACK_FULL')[i];
    if (moments.includes(String(when)) && full !== '') s.set(`TRACK_${i + 1}`, full);
  });
}

function clearConditions(s) {
  const timed = activeBonuses(s).map((b) => b.target); // one that lasts longer than the battle stays
  activeConditions(s).filter((c) => !timed.includes(c.name)).forEach((c) => setCondition(s, c.i, false));
  s.set('ONGOING', 0); // the cells show "amount" and "type" while they hold 0
  s.set('ONGOING_TYPE', 0);
}

/** Everything that ends with a battle. Shared by End battle and Full heal-up. */
function battleOver(s) {
  switchOff(s, (b) => BATTLE_LONG.test(b.until));
  clearQuick(s);
  clearConditions(s);
  resetTrackers(s, ['End of battle']);
  s.set('RALLIED', false);
  s.set('TURN', false);
  s.set('IN_BATTLE', false);
  s.set('CYCLE_AT', '');
  s.set('HP_TEMP', 0);
}

/** How many recoveries it takes to reach a target at average healing, which halves once you run out. */
function recoveriesTo(s, target) {
  let hp = Math.max(s.hp, 0);
  let left = s.num('REC_LEFT');
  let used = 0;
  while (hp < target && used < 99) {
    hp += Math.ceil(s.num('REC_AVG') * (left > 0 ? 1 : 0.5));
    left -= 1;
    used += 1;
  }
  return used;
}

function endBattle(s) {
  const parts = ['Battle over.'];
  const { dead } = s;
  const down = s.hp <= 0;
  battleOver(s);
  if (!dead) s.set('SKULLS', Math.min(s.num('SKULLS'), 1));
  const rolls = resetBattleUses(s);
  s.refresh(); // a bonus to Max HP or recoveries may have just ended
  refreshList(s.ss); // after the counters are refilled: that can bring rows back
  if (s.hp <= 0 && !dead) {
    const h = healWithRecovery(s);
    parts.push(`${down ? 'You were down' : 'A bonus to max HP ended and put you down'}, so you get up as if you'd made the death save: ${s.hpText}. ${h.note}`);
  }

  const still = activeBonuses(s).filter((b) => b.i < stripSize(s.ss)).map((b) => b.name);
  if (still.length) parts.push(`Still on: ${still.join(', ')}.`);
  if (rolls.length) parts.push(`Roll to recharge: ${rolls.join(', ')}. Untick each one you regain${s.get('POW_SHOW') === 'Available' ? ' (set Show in list to Everything to see them)' : ''}.`);
  if (dead) {
    parts.push("You're dead, so your HP and Skulls stay as they are.");
  } else if (s.hp <= s.num('STAGGERED_AT')) {
    parts.push(`You're staggered at ${s.hpText}, so use at least one recovery. It takes ${recoveriesTo(s, s.num('STAGGERED_AT') + 1)} to get above half, ${recoveriesTo(s, s.num('HP_MAX'))} to reach full.`);
  } else if (s.hp < s.num('HP_MAX')) {
    parts.push(`You're at ${s.hpText}: ${recoveries(recoveriesTo(s, s.num('HP_MAX')))} to full, if you want.`);
  }
  return sentence(parts);
}

// ---------- arcs and levels ----------

function fullHealUp(s) {
  battleOver(s);
  switchOff(s, (b) => b.until === 'Full heal-up');
  clearQuick(s);
  s.set('HP_DMG', '');
  s.set('REC_LEFT', s.num('REC_MAX'));
  s.set('REC_OVER', 0);
  s.set('SKULLS', 0);
  eachUse(s, (name, usage, boxes) => boxes.fill(false));
  const ready = s.ss.getRangeByName('ICON_READY');
  ready.setValues(ready.getValues().map((row) => row.map(() => '')));
  resetTrackers(s, ['End of battle', 'Full heal-up']);
  const dice = s.num('ICON_POINTS');
  s.save();
  refreshList(s.ss); // after the counters are refilled: that can bring rows back
  return sentence([
    'Full heal-up: HP, recoveries and every use are back, and your Skulls are gone.',
    dice > 0 && `Roll ${dice}d6 for icons: for each 5 or 6, add 1 under Ready on the Character tab.`,
  ]);
}

const ABILITY_LEVELS = [4, 7, 10];

function levelUp(s) {
  const lvl = s.num('LEVEL') + 1;
  if (lvl > 10) return "You're already level 10. Use the incremental advances instead.";
  s.set('LEVEL', lvl);
  const adv = s.ss.getRangeByName('ADV_ALL');
  const ticks = adv.getValues();
  const early = s.list('ADV_LABEL').filter((label, i) => ticks[i][0] === true);
  adv.setValues(ticks.map(() => [false]));

  // the to-do list: abilities, feat, class table, numbers in power texts, magic items
  const done = [!ABILITY_LEVELS.includes(lvl) || early.includes('Ability bonus'), early.includes('Feat'), false, false, false];
  s.ss.getRangeByName('TODO_DONE').setValues(done.map((v) => [v]));
  s.set('TAKEN_EARLY', early.filter((x) => ['Class feature', 'Power or spell', 'Talent'].includes(x)).join(', '));
  return sentence([
    `You're level ${lvl}, and the numbers are up to date.`,
    early.length > 0 && `You'd already taken these as advances, so skip them: ${early.join(', ')}.`,
    'Tick off the to-do list below as you go.',
  ]);
}

// ---------- one-use items ----------

const POTIONS = { Adventurer: { dice: '1d8', avg: 5, cap: 30 }, Champion: { dice: '2d8', avg: 9, cap: 60 }, Epic: { dice: '4d8', avg: 18, cap: Infinity } };

/** Uses one of a one-use item. A healing potion also spends a recovery and heals. */
function useItem(s, i) {
  const name = String(s.list('ONEUSE_NAME')[i] || '').trim();
  if (!name) return 'That row is empty, so there was nothing to use.';
  const count = Number(s.list('ONEUSE_COUNT')[i]) || 0;
  if (count < 1) return `You have no ${name} left.`;
  const healing = /healing potion/i.test(name);
  const potion = healing && POTIONS[s.list('ONEUSE_TIER')[i]];
  if (healing && !potion) return 'Pick a tier for that potion first. Nothing was used.';
  if (potion && s.dead) return DEAD;
  s.ss.getRangeByName('ONEUSE_COUNT').getCell(i + 1, 1).setValue(count - 1);

  if (!potion) return sentence([`Used ${name}: ${count - 1} left.`, linkedBonus(s, 'ONEUSE', i, true)]);
  const h = healWithRecovery(s, potion.avg, potion.cap); // a roll covers the recovery and the potion's dice
  return `Drank a healing potion: healed ${h.amount}${h.how || ` (a recovery plus ${potion.dice})`}, now ${s.hpText}. ${h.note} You have ${count - 1} more of that potion.`;
}
