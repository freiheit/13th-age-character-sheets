// test_script.js: tests for Code.gs v4 (2026-12-21), a version with no surviving copy.
// Kept for history: it fails against every script in this folder, because cell names changed in v5. Its stand-in
// spreadsheet is a good start for new tests. ../simulator/ runs against v8.
// License: CC BY-NC-SA 4.0. Unofficial fan project; see ../!README.md for the full notice.
// Runs Code.gs against a small stand-in for a spreadsheet. The first battle follows the book's example of play (HH 14-20).
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

const src = fs.readFileSync(`${process.argv[2] || `${__dirname}/Code.gs`}`, 'utf8');

// ---- stand-in spreadsheet: each tab is a map "r,c" -> {v, f} ----
class Sheet {
  constructor(name, frozen) { this.name = name; this.frozen = frozen; this.cells = {}; }
  getName() { return this.name; }
  getFrozenRows() { return this.frozen; }
}
class Range {
  constructor(sheet, r, c, h = 1, w = 1) { Object.assign(this, { sheet, r, c, h, w }); }
  getSheet() { return this.sheet; }
  getRow() { return this.r; }
  getColumn() { return this.c; }
  getNumRows() { return this.h; }
  getNumColumns() { return this.w; }
  getA1Notation() { return `R${this.r}C${this.c}${this.h * this.w > 1 ? `:R${this.r + this.h - 1}C${this.c + this.w - 1}` : ''}`; }
  cell(i, j) { return (this.sheet.cells[`${this.r + i},${this.c + j}`] ||= { v: '', f: '' }); }
  getCell(i, j) { return new Range(this.sheet, this.r + i - 1, this.c + j - 1); }
  getValue() { const x = this.cell(0, 0); return typeof x.v === 'function' ? x.v() : x.v; }
  getFormula() { return this.cell(0, 0).f; }
  getValues() {
    return Array.from({ length: this.h }, (_, i) => Array.from({ length: this.w }, (_, j) => { const x = this.cell(i, j); return typeof x.v === 'function' ? x.v() : x.v; }));
  }
  setValue(v) { const x = this.cell(0, 0); x.v = v; x.f = ''; return this; }
  setFormula(f) { this.cell(0, 0).f = f; return this; }
  setValues(vs) { assert.equal(vs.length, this.h); vs.forEach((row, i) => { assert.equal(row.length, this.w); row.forEach((v, j) => { const x = this.cell(i, j); x.v = v; x.f = ''; }); }); return this; }
}

function makeBook(opts = {}) {
  const battle = new Sheet('Battle', 8), ch = new Sheet('Character', 1), arc = new Sheet('Arc and level', 1), mi = new Sheet('Magic items', 1), calc = new Sheet('Calculations', 0);
  const n = {};
  const add = (name, sheet, r, c, h, w) => (n[name] = new Range(sheet, r, c, h, w));
  // Battle bar
  add('HP_CUR', battle, 3, 2); add('HP_DELTA', battle, 3, 5); add('HP_TEMP', battle, 3, 8); add('REC_LEFT', battle, 3, 17); add('SKULLS', battle, 3, 20);
  add('TRACK_1', battle, 3, 40); add('TRACK_2', battle, 3, 44); add('TRACK_3', battle, 3, 48);
  add('LAST_ACTION', battle, 1, 17);
  ['ACT_START', 'TURN', 'ACT_RECOVERY', 'ACT_RALLY', 'ACT_SPEND', 'ACT_SAVE_MADE', 'ACT_SAVE_FAILED', 'ACT_END'].forEach((k, i) => add(k, battle, 5, 2 + 5 * i));
  add('COND_STRIP', battle, 7, 2, 1, 20); add('ONGOING', battle, 7, 22); add('ONGOING_TYPE', battle, 7, 25); add('ONGOING_SAVE', battle, 7, 28);
  add('BONUS_VALUE', battle, 7, 34); add('BONUS_TO', battle, 7, 37); add('BONUS_UNTIL', battle, 7, 42); add('BONUS_FROM', battle, 7, 48);
  add('MOD_STRIP', battle, 8, 2, 1, 50);
  add('POW_NAME', battle, 21, 5, 32, 1); add('POW_USAGE', battle, 21, 12, 32, 1); add('POW_USES', battle, 21, 17, 32, 7);
  // Character
  add('LEVEL', ch, 5, 20); add('HP_DMG', ch, 24, 48); add('REC_OVER', ch, 26, 30); add('ROLL', ch, 11, 12);
  add('ICON_READY', ch, 16, 46, 5, 3);
  ['MOD_ACTIVE', 'MOD_NAME', 'MOD_VALUE', 'MOD_TARGET', 'MOD_ENDS', 'MOD_KIND', 'MOD_NOTES'].forEach((k, i) => add(k, ch, 42, 2 + 4 * i, 19, 1));
  add('TRACK_FULL', ch, 64, 10, 3, 1); add('TRACK_RESETS', ch, 64, 14, 3, 1);
  // Calculations
  ['HP_MAX', 'STAGGERED_AT', 'HP_DEAD', 'SKULL_MAX', 'REC_MAX', 'REC_AVG', 'REC_ROLL', 'REC_DICE', 'REC_BONUS', 'INIT', 'SAVE_BONUS', 'ICON_POINTS', 'RALLIED'].forEach((k, i) => add(k, calc, 1 + i, 1));
  add('COND_NAME', calc, 20, 1, 5, 1); add('MOD_SKIP', calc, 30, 1, 19, 1); add('MOD_QUICK', calc, 30, 2, 19, 1);
  // Arc and level, Magic items
  add('ACT_HEALUP', arc, 5, 3); add('ACT_LEVELUP', arc, 25, 2); add('ADV_ALL', arc, 12, 2, 11, 1); add('ACTION_LOG', arc, 41, 2, 10, 1);
  add('ITEM_NAME', mi, 10, 8, 19, 1); add('ITEM_USAGE', mi, 10, 28, 19, 1); add('ITEM_USES', mi, 10, 33, 19, 3);
  ['ONEUSE_USE', 'ONEUSE_COUNT', 'ONEUSE_NAME', 'ONEUSE_TIER'].forEach((k, i) => add(k, mi, 32, 2 + 3 * i, 10, 1));

  const sheets = { battle, ch, arc, mi, calc };
  const book = {
    n, sheets,
    getRangeByName: (k) => { if (!n[k]) throw new Error(`no named range ${k}`); return n[k]; },
    getSpreadsheetTimeZone: () => 'UTC',
    get: (k) => n[k].getValue(), set: (k, v) => n[k].setValue(v),
  };
  // defaults: everything blank or false
  const fill = (k, v) => { const r = n[k]; for (let i = 0; i < r.h; i++) for (let j = 0; j < r.w; j++) r.cell(i, j).v = v; };
  for (const k of ['POW_USES', 'ITEM_USES', 'ICON_READY', 'ADV_ALL', 'ONEUSE_USE', 'MOD_SKIP', 'MOD_QUICK']) fill(k, false);
  for (let i = 0; i < 5; i++) n.COND_STRIP.cell(0, i * 4).v = false;
  for (let i = 0; i < 10; i++) { n.MOD_STRIP.cell(0, i * 5).v = false; n.MOD_STRIP.cell(0, i * 5 + 1).v = 'label formula'; n.MOD_ACTIVE.cell(i, 0).v = () => n.MOD_STRIP.cell(0, i * 5).v; }
  ['Dazed', 'Fear', 'Helpless', 'Stunned', 'Weakened'].forEach((c, i) => (n.COND_NAME.cell(i, 0).v = c));
  const d = { TURN: false, RALLIED: false, HP_DMG: '', HP_TEMP: 0, SKULLS: 0, SKULL_MAX: 5, REC_OVER: 0, ROLL: '', SAVE_BONUS: 0, ICON_POINTS: 3, ...opts };
  for (const [k, v] of Object.entries(d)) book.set(k, v);
  n.STAGGERED_AT.cell(0, 0).v = () => Math.floor(book.get('HP_MAX') / 2);
  n.HP_DEAD.cell(0, 0).v = () => -Math.floor(book.get('HP_MAX') / 2);
  book.hp = () => book.get('HP_MAX') - (Number(book.get('HP_DMG')) || 0);
  return book;
}

const ctx = vm.createContext({ console, Utilities: { formatDate: () => 'Dec 21 19:00' }, LockService: { getDocumentLock: () => ({ waitLock() {}, releaseLock() {} }) } });
vm.runInContext(`${src}\n;globalThis.onEdit = onEdit; globalThis.pools = pools; globalThis.TICKS = TICKS;`, ctx);

const fire = (book, range, value) => ctx.onEdit({ range, value, source: book });
/** Tick or untick a box the way a person does: the cell changes, then onEdit runs. */
const tick = (book, name, v = true) => { book.n[name].setValue(v); fire(book, book.n[name], v ? 'TRUE' : 'FALSE'); return book.get('LAST_ACTION'); };
const type = (book, name, v) => {
  const r = book.n[name];
  if (typeof v === 'string' && v.startsWith('=')) { r.cell(0, 0).v = Number(v.slice(1)); r.cell(0, 0).f = v; } else r.setValue(v);
  fire(book, r, String(v));
  return book.get('LAST_ACTION');
};
const strip = (book, i, v = true) => { const c = book.n.MOD_STRIP.getCell(1, i * 5 + 1); c.setValue(v); fire(book, c, v ? 'TRUE' : 'FALSE'); };
const bonus = (book, i, name, value, target, ends, on = false) => {
  const s = { MOD_NAME: name, MOD_VALUE: value, MOD_TARGET: target, MOD_ENDS: ends, MOD_KIND: 'Spell or power' };
  for (const [k, v] of Object.entries(s)) book.n[k].getCell(i + 1, 1).setValue(v);
  if (on) strip(book, i, true);
};
const isOn = (book, i) => book.n.MOD_STRIP.getCell(1, i * 5 + 1).getValue();
const power = (book, i, name, usage, used = []) => { book.n.POW_NAME.getCell(i + 1, 1).setValue(name); book.n.POW_USAGE.getCell(i + 1, 1).setValue(usage); used.forEach((c) => book.n.POW_USES.getCell(i + 1, c).setValue(true)); };
const uses = (book, i) => book.n.POW_USES.getValues()[i].map((x) => (x ? 1 : 0)).join('');

let passed = 0;
const test = (name, fn) => { try { fn(); passed++; console.log(`ok   ${name}`); } catch (e) { console.log(`FAIL ${name}\n     ${e.message}`); process.exitCode = 1; } };
const hero = (o = {}) => makeBook({ HP_MAX: 33, REC_MAX: 9, REC_LEFT: 9, REC_AVG: 9, REC_ROLL: '1d10+3', REC_DICE: '1d10', REC_BONUS: 3, INIT: 2, LEVEL: 1, ...o });

test("the book's first battle (HH 14-16)", () => {
  const b = hero({ ROLL: '?p' });
  assert.match(tick(b, 'ACT_START'), /d20\+2 \(\?p 1d20 \+2\)/);
  assert.equal(b.get('ACT_START'), false, 'box unticks itself');
  type(b, 'HP_DELTA', -4); assert.equal(b.hp(), 29); // Bastion
  assert.equal(b.get('HP_DELTA'), '', '±HP clears itself');
  type(b, 'HP_DELTA', -5); assert.equal(b.hp(), 24);
  assert.match(type(b, 'HP_DELTA', -8), /16\/33 HP.*staggered/); // lucky hit
  assert.match(tick(b, 'ACT_RALLY'), /healed 9, now 25\/33 HP\. 8 left/);
  type(b, 'HP_DELTA', -1); type(b, 'HP_DELTA', -8); assert.equal(b.hp(), 16);
  assert.match(tick(b, 'ACT_SPEND'), /no HP added\. 7 left/); // Lay on Hands on the cleric
  assert.equal(b.hp(), 16);
  assert.match(tick(b, 'ACT_END'), /staggered at 16\/33 HP, so you have to heal: 1 recovery gets you above half, 2 to full/);
  tick(b, 'ACT_RECOVERY'); tick(b, 'ACT_RECOVERY');
  assert.equal(b.hp(), 33); assert.equal(b.get('REC_LEFT'), 5, 'four of nine used');
});

test('an advance that raises Max HP raises current HP too (HH 19, 221)', () => {
  const b = hero(); type(b, 'HP_DELTA', -4); assert.equal(b.hp(), 29);
  b.set('HP_MAX', 44); assert.equal(b.hp(), 40);
});

test('going down, a failed death save, a potion, then a rally (HH 19)', () => {
  const b = hero({ REC_LEFT: 2 }); b.set('HP_MAX', 44);
  assert.match(type(b, 'HP_DELTA', -49), /-5\/44 HP\. You're down, and that's a Skull \(1 of 5\)/);
  assert.match(tick(b, 'ACT_SAVE_FAILED'), /Skull 2 of 5/);
  ['ONEUSE_COUNT', 'ONEUSE_NAME', 'ONEUSE_TIER'].forEach((k, i) => b.n[k].getCell(1, 1).setValue([1, 'Healing potion', 'Adventurer'][i]));
  const u = b.n.ONEUSE_USE.getCell(1, 1); u.setValue(true); fire(b, u, 'TRUE');
  assert.equal(b.hp(), 14, 'heals from 0: 9 + 5'); assert.equal(b.n.ONEUSE_COUNT.getCell(1, 1).getValue(), 0); assert.equal(u.getValue(), false);
  assert.match(tick(b, 'ACT_RALLY'), /now 23\/44 HP\. 0 left\. That was your last one/);
});

test('potion healing stops at the cap', () => {
  const b = hero({ HP_MAX: 200, REC_AVG: 40 }); type(b, 'HP_DELTA', -150);
  ['ONEUSE_COUNT', 'ONEUSE_NAME', 'ONEUSE_TIER'].forEach((k, i) => b.n[k].getCell(3, 1).setValue([2, 'Healing potion', 'Adventurer'][i]));
  const u = b.n.ONEUSE_USE.getCell(3, 1); u.setValue(true); fire(b, u, 'TRUE'); assert.equal(b.hp(), 80);
});

test('death save made: up from 0 with a recovery; ignored while standing', () => {
  const b = hero(); assert.match(tick(b, 'ACT_SAVE_MADE'), /not down/); assert.equal(b.get('REC_LEFT'), 9);
  type(b, 'HP_DELTA', -40); assert.match(tick(b, 'ACT_SAVE_MADE'), /up at 9\/33/); assert.equal(b.get('REC_LEFT'), 8);
});

test('fifth Skull and minus half HP both kill', () => {
  const b = hero({ SKULLS: 4 }); type(b, 'HP_DELTA', -34); assert.match(b.get('LAST_ACTION'), /kills you/);
  const c = hero(); assert.match(type(c, 'HP_DELTA', -49), /kills you/);
});

test('temp HP soaks damage first', () => {
  const b = hero({ HP_TEMP: 6 }); assert.match(type(b, 'HP_DELTA', -10), /6 of it from temp HP: 29\/33/); assert.equal(b.get('HP_TEMP'), 0);
});

test('=60 style entries set HP; =-5 is damage; text is explained', () => {
  const b = hero(); type(b, 'HP_DELTA', '=20'); assert.equal(b.hp(), 20);
  type(b, 'HP_DELTA', '=-5'); assert.equal(b.hp(), 15);
  assert.match(type(b, 'HP_DELTA', 'twelve'), /Type a number/); assert.equal(b.get('HP_DELTA'), ''); assert.equal(b.hp(), 15);
  type(b, 'HP_DELTA', 100); assert.equal(b.hp(), 33); assert.equal(b.get('HP_DMG'), '');
});

test('out of recoveries: half healing and a penalty', () => {
  const b = hero({ REC_LEFT: 0 }); type(b, 'HP_DELTA', -20); tick(b, 'ACT_RECOVERY'); assert.equal(b.hp(), 17); assert.equal(b.get('REC_OVER'), 1);
});

test("another player's +2 AC until end of battle", () => {
  const b = hero(); bonus(b, 0, 'Shield spell', 2, 'All defenses', 'Until hit');
  b.set('BONUS_TO', 'AC'); b.set('BONUS_UNTIL', 'End of battle'); b.set('BONUS_FROM', 'Shield of Faith');
  assert.match(type(b, 'BONUS_VALUE', 2), /^Shield of Faith \(\+2 AC\) is on until the end of battle\.$/);
  assert.equal(b.n.MOD_NAME.getCell(2, 1).getValue(), 'Shield of Faith'); assert.equal(isOn(b, 1), true); assert.equal(b.get('BONUS_VALUE'), ''); assert.equal(b.get('BONUS_FROM'), '');
  assert.equal(b.get('BONUS_TO'), 'AC', 'keeps the last choice');
  tick(b, 'ACT_END'); assert.equal(isOn(b, 1), false); assert.equal(b.n.MOD_NAME.getCell(2, 1).getValue(), '', 'slot freed'); assert.equal(b.n.MOD_NAME.getCell(1, 1).getValue(), 'Shield spell', 'own bonus kept');
});

test('unnamed bonus gets a plain name; a second one takes the next slot', () => {
  const b = hero(); b.set('BONUS_TO', 'All attacks'); b.set('BONUS_UNTIL', 'While they sustain it');
  assert.match(type(b, 'BONUS_VALUE', 1), /^\+1 All attacks is on while they sustain it\.$/);
  b.set('BONUS_UNTIL', 'Normal save 11+'); assert.match(type(b, 'BONUS_VALUE', -2), /^-2 All attacks is on until you save \(11\+\)\.$/); assert.equal(isOn(b, 1), true);
});

test('for one turn: cast on your own turn it lasts through your next one', () => {
  const b = hero(); b.set('BONUS_TO', 'AC'); b.set('BONUS_UNTIL', 'End of my next turn');
  tick(b, 'TURN'); type(b, 'BONUS_VALUE', 4); tick(b, 'TURN', false); assert.equal(isOn(b, 0), true, 'survives the turn it was cast');
  tick(b, 'TURN'); assert.match(tick(b, 'TURN', false), /Ended: \+4 AC/); assert.equal(isOn(b, 0), false);
});

test("for one turn: given to you on someone else's turn it ends with your next one", () => {
  const b = hero(); b.set('BONUS_TO', 'AC'); b.set('BONUS_UNTIL', 'End of my next turn');
  type(b, 'BONUS_VALUE', 4); tick(b, 'TURN'); assert.equal(isOn(b, 0), true); tick(b, 'TURN', false); assert.equal(isOn(b, 0), false);
});

test('start-of-turn bonuses last through the enemies and end when your turn starts', () => {
  const b = hero(); bonus(b, 2, 'Wind Father', 4, 'PD', 'Start of my next turn');
  tick(b, 'TURN'); strip(b, 2); tick(b, 'TURN', false); assert.equal(isOn(b, 2), true);
  assert.match(tick(b, 'TURN'), /Ended: Wind Father/); assert.equal(isOn(b, 2), false);
});

test("a bard's song: your own asks for the roll, someone else's asks if it's still going", () => {
  const b = hero({ ROLL: '?p' }); bonus(b, 0, 'Song of Spilt Blood', 1, 'All attacks', 'While I sustain it 11+', true); bonus(b, 1, 'Song of Aid', 2, 'AC', 'While they sustain it', true);
  const m = tick(b, 'TURN'); assert.match(m, /Roll to sustain Song of Spilt Blood 11\+ \(\?p 1d20\)/); assert.match(m, /Check it's still going: Song of Aid/);
  tick(b, 'TURN', false); assert.equal(isOn(b, 0) && isOn(b, 1), true);
});

test('end of turn runs in the book order: ongoing damage, saves, then what ends', () => {
  const b = hero({ ONGOING: 5, ONGOING_TYPE: 'fire', ONGOING_SAVE: 'Normal 11+', ROLL: '?p', SAVE_BONUS: 1 });
  b.n.COND_STRIP.getCell(1, 1).setValue(true); bonus(b, 0, 'Weakness', -2, 'All attacks', 'Hard save 16+', true); bonus(b, 1, 'Aim', 2, 'All attacks', 'End of this turn', true);
  tick(b, 'TURN'); const m = tick(b, 'TURN', false);
  assert.equal(b.hp(), 28);
  assert.ok(m.indexOf('5 ongoing fire damage') < m.indexOf('Roll a save') && m.indexOf('Roll a save') < m.indexOf('Ended: Aim'), m);
  assert.match(m, /\(\?p 1d20 \+1\) for: ongoing damage \(Normal 11\+\), Weakness \(Hard 16\+\), Dazed \(if a save ends it\)/);
});

test('ongoing damage can drop you, which is a Skull too', () => {
  const b = hero({ ONGOING: 10, ONGOING_TYPE: '' }); type(b, 'HP_DELTA', -25); tick(b, 'TURN'); tick(b, 'TURN', false); assert.equal(b.get('SKULLS'), 1); assert.match(tick(b, 'TURN'), /You're down: roll a death save/);
});

test('damage reminds you about "until hit" bonuses', () => {
  const b = hero(); bonus(b, 0, 'Shield spell', 2, 'All defenses', 'Until hit', true); assert.match(type(b, 'HP_DELTA', -3), /If that was a hit, switch off Shield spell/); assert.equal(isOn(b, 0), true);
});

test('Smite: battle use comes back after a battle, arc uses at the heal-up', () => {
  const b = hero(); power(b, 0, 'Smite', '1/battle + 2/arc', [1, 3]); power(b, 1, 'Lay on Hands', '1/arc', [3]); power(b, 2, 'Fireball', 'Recharge 11+', [1]); power(b, 3, 'Bastion', '2/battle', [1, 2]);
  const m = tick(b, 'ACT_END'); assert.equal(uses(b, 0), '0010000'); assert.equal(uses(b, 1), '0010000'); assert.equal(uses(b, 3), '0000000');
  assert.equal(uses(b, 2), '1000000', 'recharge stays used until you roll'); assert.match(m, /Roll to recharge: Fireball 11\+\. Untick each one you regain/);
  tick(b, 'ACT_HEALUP'.replace('ACT_HEALUP', 'ACT_END'));
  b.n.ACT_HEALUP.setValue(true); fire(b, b.n.ACT_HEALUP, 'TRUE'); assert.equal(uses(b, 0), '0000000'); assert.equal(uses(b, 2), '0000000');
});

test('End battle: conditions, temp HP, trackers, Skulls and rally reset; permanent things stay', () => {
  const b = hero({ HP_TEMP: 5, SKULLS: 3, RALLIED: true, ONGOING: 5, TURN: true }); b.n.COND_STRIP.getCell(1, 17).setValue(true);
  ['TRACK_FULL', 'TRACK_RESETS'].forEach((k, i) => { b.n[k].getCell(1, 1).setValue([0, 'End of battle'][i]); b.n[k].getCell(2, 1).setValue([7, 'Full heal-up'][i]); });
  b.set('TRACK_1', 4); b.set('TRACK_2', 2); bonus(b, 0, 'Stance', 1, 'AC', 'Until I switch it off', true); bonus(b, 1, 'Blessing', 1, 'MD', 'Full heal-up', true);
  const m = tick(b, 'ACT_END');
  assert.equal(b.get('HP_TEMP'), 0); assert.equal(b.get('SKULLS'), 1); assert.equal(b.get('RALLIED'), false); assert.equal(b.get('TURN'), false); assert.equal(b.get('ONGOING'), ''); assert.equal(b.n.COND_STRIP.getCell(1, 17).getValue(), false);
  assert.equal(b.get('TRACK_1'), 0); assert.equal(b.get('TRACK_2'), 2); assert.match(m, /Still on: Stance, Blessing/);
  assert.equal(b.n.MOD_STRIP.getCell(1, 2).getValue(), 'label formula', 'labels are never overwritten');
  b.n.ACT_HEALUP.setValue(true); fire(b, b.n.ACT_HEALUP, 'TRUE'); assert.equal(isOn(b, 1), false); assert.equal(isOn(b, 0), true); assert.equal(b.get('TRACK_2'), 7); assert.equal(b.get('SKULLS'), 0);
});

test('ending a battle while down gets you up as if you had saved (HH 306)', () => {
  const b = hero(); type(b, 'HP_DELTA', -36); assert.match(tick(b, 'ACT_END'), /You were down, so you get up/); assert.equal(b.hp(), 9);
});

test('full heal-up asks for the icon dice', () => {
  const b = hero({ ROLL: '?p' }); type(b, 'HP_DELTA', -20); b.set('REC_LEFT', 2); b.n.ACT_HEALUP.setValue(true); fire(b, b.n.ACT_HEALUP, 'TRUE');
  assert.equal(b.hp(), 33); assert.equal(b.get('REC_LEFT'), 9); assert.match(b.get('LAST_ACTION'), /Roll 3d6 for icons \(\?p 3d6\)/);
});

test('level up raises the level and clears early advances', () => {
  const b = hero(); b.n.ADV_ALL.getCell(5, 1).setValue(true); b.n.ACT_LEVELUP.setValue(true); fire(b, b.n.ACT_LEVELUP, 'TRUE'); assert.equal(b.get('LEVEL'), 2); assert.equal(b.n.ADV_ALL.getCell(5, 1).getValue(), false);
  b.set('LEVEL', 10); b.n.ACT_LEVELUP.setValue(true); fire(b, b.n.ACT_LEVELUP, 'TRUE'); assert.equal(b.get('LEVEL'), 10);
});

test('arc/desperate powers come back on a failed death save', () => {
  const b = hero(); power(b, 0, 'Fez of Nope', 'Arc/desperate', [3]); type(b, 'HP_DELTA', -34); assert.match(tick(b, 'ACT_SAVE_FAILED'), /regains Fez of Nope: untick it/);
});

test('typing in a power row or the Character tab does nothing', () => {
  const b = hero(); fire(b, b.n.POW_USES.getCell(1, 1), 'TRUE'); fire(b, b.n.LEVEL, '3'); assert.equal(b.get('LAST_ACTION'), '');
});

test('full bonus strip says so', () => {
  const b = hero(); for (let i = 0; i < 10; i++) bonus(b, i, `B${i}`, 1, 'AC', 'Until I switch it off'); b.set('BONUS_TO', 'AC'); assert.match(type(b, 'BONUS_VALUE', 1), /slots are taken/);
});

test('usage text is read correctly', () => {
  const p = (u) => { const x = ctx.pools(u); return [x.battle, x.arc, x.recharge].join(); };
  assert.equal(p('1/battle + 3/arc'), '1,3,0'); assert.equal(p('Recharge 16+'), '1,0,16'); assert.equal(p('Cyclic'), '0,1,0'); assert.equal(p('Arc/desperate'), '0,1,0'); assert.equal(p('At-will'), '0,0,0'); assert.equal(p(''), '0,0,0');
});

test('typing over HP now sets HP and puts the formula back', () => {
  const b = hero(); type(b, 'HP_CUR', 12); assert.equal(b.hp(), 12); assert.match(b.n.HP_CUR.getFormula(), /^=IFERROR\(LET/);
});

console.log(`\n${passed} passed`);
