// Stand-in for Google Sheets, for running Code.gs in Node.js. Cells start from fixture.json.
// Formulas are not recalculated, except the ones that the script depends on within one click: which bonuses are on
// (MOD_ACTIVE), bonuses to max HP, and which rows are in the Battle list. As in Google, those update only on a flush, or a read after a write.
const fs = require('fs');
const path = require('path');
const fixture = fs.readFileSync(path.join(__dirname, 'fixture.json'), 'utf8');

const TEXT_CELLS = ['HP_DAMAGE', 'HP_HEAL']; // formatted as plain text. formatLost = true: =60 becomes a formula anyway
const sameCell = (a, b) => a.tab === b.tab && a.row === b.row && a.col === b.col;
const plain = (s) => String(s).trim().toLowerCase().replace(/([^us])s$/, '$1');

/** A sheet with the script loaded. script is the path to a Code.gs. */
function open(script) {
  const data = JSON.parse(fixture);
  const count = { lookups: 0, reads: 0, writes: 0, recalcs: 0, readsBefore: null }; // lookups: names looked up in Google; readsBefore: reads before the first change shows
  let pending = false; // something was written since the last recalculation

  const area = (name) => {
    const at = data.names[name];
    if (!at) return null;
    const [tab, left, top, right, bottom] = at;
    return new Range(tab, top, left, bottom - top + 1, right - left + 1);
  };
  const recalc = () => {
    if (!pending) return;
    pending = false;
    count.recalcs += 1;
    count.readsBefore ??= count.reads;
    update();
  };

  class Range {
    constructor(tab, row, col, rows, cols) { Object.assign(this, { tab, row, col, rows, cols }); }
    getSheet() { return { getName: () => this.tab }; }
    getRow() { return this.row; }
    getColumn() { return this.col; }
    getNumRows() { return this.rows; }
    getNumColumns() { return this.cols; }
    getCell(r, c) { return new Range(this.tab, this.row + r - 1, this.col + c - 1, 1, 1); }
    offset(r, c, rows = this.rows, cols = this.cols) { return new Range(this.tab, this.row + r, this.col + c, rows, cols); }
    getA1Notation() { return `R${this.row}C${this.col}`; }
    peek() { return Array.from({ length: this.rows }, (_, r) => Array.from({ length: this.cols }, (_, c) => (data.sheets[this.tab][this.row - 1 + r] || [])[this.col - 1 + c] ?? '')); }
    poke(values) {
      if (values.length !== this.rows || values.some((v) => v.length !== this.cols)) throw new Error('The number of rows or columns in the data does not match the range.');
      values.forEach((line, r) => line.forEach((v, c) => { (data.sheets[this.tab][this.row - 1 + r] ??= [])[this.col - 1 + c] = v; }));
    }
    getValues() { count.reads += 1; recalc(); return this.peek(); }
    getValue() { return this.getValues()[0][0]; }
    getFormula() { count.reads += 1; recalc(); const v = this.peek()[0][0]; return String(v).startsWith('=') && (api.formatLost || !TEXT_CELLS.some((n) => sameCell(area(n), this))) ? v : ''; }
    setValues(values) { count.writes += 1; this.poke(values); pending = true; return this; }
    setValue(v) { return this.setValues(Array.from({ length: this.rows }, () => Array(this.cols).fill(v))); }
    setFormula(v) { return this.setValue(v); }
    insertCheckboxes() { return this.setValue(false); }
  }

  const list = (name) => area(name).peek().map((r) => r[0]);
  const get = (name, i = 0) => list(name)[i];
  /** Sets a cell without counting it. col is counted from 0. */
  const set = (name, value, i = 0, col = 0) => { area(name).getCell(i + 1, col + 1).poke([[value]]); return api; };

  const maxHp = get('HP_MAX');

  /** The Battle list's rules, as the formulas on Calculations have them. */
  function update() {
    const strip = area('MOD_STRIP').peek();
    for (let i = 0; i < 10; i++) set('MOD_ACTIVE', strip[Math.floor(i / 5)][(i % 5) * 9] === true, i);
    const max = maxHp + list('MOD_TARGET').reduce((sum, to, i) => sum + (to === 'Max HP' && get('MOD_ACTIVE', i) === true ? get('MOD_VALUE', i) : 0), 0);
    set('HP_MAX', max).set('STAGGERED_AT', Math.floor(max / 2)).set('HP_DEAD', -Math.floor(max / 2));
    const rows = [];
    const uses = (u) => {
      const battle = /^(Recharge|Cyclic)/i.test(u) ? 1 : Number((u.match(/(\d+)\/battle/i) || [])[1]) || 0;
      return battle + (Number((u.match(/(\d+)\/arc/i) || [])[1]) || (/^(Arc|Chain)/i.test(u) ? 1 : 0));
    };
    const usedUp = (src, i, usage) => {
      const total = uses(usage);
      const used = area(`${src}_USES`).peek()[i].slice(0, total).filter((v) => v === true).length;
      return (total > 0 && used >= total) || priced(usage)?.short;
    };
    const priced = (usage) => {
      const cost = usage.match(/(?:^|\+ ?)(\d+) ([^/+]+)$/);
      const track = cost ? list('TRACK_NAME').findIndex((n) => n !== '' && plain(n) === plain(cost[2])) : -1;
      return track < 0 ? null : { short: Number(cost[1]) > Number(get(`TRACK_${track + 1}`)) };
    };
    const linked = (name, i) => get('POW_ATK', i) === '' && list('MOD_NAME').some((n, k) => plain(n) === plain(name) && get('MOD_ENDS', k) !== 'Permanent');
    const all = get('POW_SHOW') !== 'Available';
    list('POW_NAME').forEach((name, i) => {
      const usage = String(get('POW_USAGE', i));
      if (name === '' || get('POW_TYPE', i) === 'Heading' || get('POW_BATTLE', i) !== true) return;
      if (all || !usedUp('POW', i, usage)) rows.push([`${uses(usage) === 0 && (priced(usage) || /^(Opening|Flow|Finishing)$/.test(get('POW_TYPE', i)) || linked(name, i)) ? 'T' : 'P'}${i + 1}`]);
    });
    list('ITEM_NAME').forEach((name, i) => {
      const usage = String(get('ITEM_USAGE', i));
      if (get('ITEM_ATTUNED', i) === true && usage !== '' && (all || !usedUp('ITEM', i, usage))) rows.push([`I${i + 1}`]);
    });
    list('ONEUSE_NAME').forEach((name, i) => { if (name !== '' && Number(get('ONEUSE_COUNT', i)) > 0) rows.push([`O${i + 1}`]); });
    const target = area('LIST_SRC');
    target.poke(Array.from({ length: target.rows }, (_, k) => rows[k] || ['']));
  }

  const env = {
    SpreadsheetApp: { flush: recalc },
    LockService: { getDocumentLock: () => ({ waitLock(ms) { count.waited = ms; }, releaseLock() {} }) },
    Utilities: { formatDate: () => 'Jan 1 00:00' },
  };
  const { onEdit, onOpen, POOLS } = new Function(...Object.keys(env), `${fs.readFileSync(script, 'utf8')}\n;return { onEdit, onOpen: typeof onOpen === 'function' ? onOpen : null, POOLS: pools };`)(...Object.values(env));
  const source = {
    getRangeByName: (name) => { count.lookups += 1; return area(name); },
    getSheetByName: (tab) => ({ getRange: (row, col, rows = 1, cols = 1) => new Range(tab, row, col, rows, cols) }),
    getSpreadsheetTimeZone: () => 'UTC',
  };

  /** A person's edit: puts the value in the cell and runs onEdit. i and col are counted from 0. Pass undefined for the Delete key. */
  const edit = (name, value, i = 0, col = 0) => {
    const text = TEXT_CELLS.includes(name) && value !== undefined && !api.formatLost;
    if (text) value = String(value);
    const range = area(name).getCell(i + 1, col + 1);
    const oldValue = range.peek()[0][0];
    range.poke([[value === undefined ? '' : value]]);
    update(); // Google has recalculated by the time the script starts
    Object.assign(count, { lookups: 0, reads: 0, writes: 0, recalcs: 0, readsBefore: null });
    onEdit({ range, source, oldValue: String(oldValue), value: value === undefined || (!text && String(value).startsWith('=')) ? undefined : typeof value === 'boolean' ? String(value).toUpperCase() : String(value) });
    recalc.call(null);
    return api;
  };

  /** Someone opens the sheet. */
  const reload = () => { Object.assign(count, { lookups: 0, reads: 0, writes: 0, recalcs: 0, readsBefore: null }); onOpen({ source }); return api; };

  /** Fills one power's row and clears its boxes. */
  const power = (i, name, usage, type = 'Std') => {
    set('POW_NAME', name, i).set('POW_USAGE', usage, i).set('POW_TYPE', type, i).set('POW_BATTLE', true, i).set('POW_ATK', '', i);
    for (let c = 0; c < 5; c++) set('POW_USES', false, i, c);
    return api;
  };
  /** Fills one bonus row. on ticks it on both tabs. */
  const bonus = (i, name, value, target, lasts, on = false) => {
    set('MOD_NAME', name, i).set('MOD_VALUE', value, i).set('MOD_TARGET', target, i).set('MOD_ENDS', lasts, i).set('MOD_ON', on, i);
    set('MOD_STRIP', on, Math.floor(i / 5), (i % 5) * 9);
    return api;
  };
  const row = (key) => list('LIST_SRC').indexOf(key);
  const uses = (name, i) => area(name).peek()[i];
  /** Where a name is, the way NAME_MAP has it: tab, row, column, rows, columns. */
  const place = (name) => { const r = area(name); return [r.tab, r.row, r.col, r.rows, r.cols]; };
  const api = { get, set, edit, reload, power, bonus, row, uses, place, list, count, message: () => get('LAST_ACTION'), pools: POOLS };

  // a clean start: no example rows, counters empty
  for (let i = 0; i < list('POW_NAME').length; i++) power(i, '', '', '');
  for (let i = 0; i < 10; i++) bonus(i, '', '', '', '');
  for (let i = 0; i < 3; i++) set('TRACK_NAME', '', i).set('TRACK_FULL', '', i).set(`TRACK_${i + 1}`, '');
  set('POW_SHOW', 'Everything');
  update();
  return api;
}

module.exports = { open };
