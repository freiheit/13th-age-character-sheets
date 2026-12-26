/**
 * 13th Age 2E character sheet: action tick boxes and the ±HP cell.
 * Paste into Extensions > Apps Script (replace everything), then save.
 * Simple onEdit trigger: no setup beyond saving. Never rolls dice.
 */

const BATTLE_ENDS = ['End of battle', 'Quick rest'];
const ARC_ENDS = ['End of battle', 'Quick rest', 'Full heal-up'];

function onEdit(e) {
  const r = e.range;
  if (r.getNumRows() !== 1 || r.getNumColumns() !== 1) return;
  const ss = e.source;
  const name = (n) => ss.getRangeByName(n);
  const is = (n) => {
    const nr = name(n);
    return nr && nr.getSheet().getSheetId() === r.getSheet().getSheetId() && nr.getA1Notation() === r.getA1Notation();
  };

  if (is('HP_DELTA')) return hpDelta(ss, r);

  const actions = {
    ACT_START: startBattle,
    ACT_END: endBattle,
    ACT_HEALUP: fullHealUp,
    ACT_RECOVERY: spendRecovery,
    ACT_RALLY: rally,
    ACT_LEVELUP: levelUp,
  };
  for (const [key, fn] of Object.entries(actions)) {
    if (!is(key)) continue;
    if (r.getValue() !== true) return;
    const msg = fn(ss);
    r.setValue(false);
    log(ss, msg);
    return;
  }
}

// ---------- helpers ----------

const get = (ss, n) => ss.getRangeByName(n).getValue();
const set = (ss, n, v) => ss.getRangeByName(n).setValue(v);
const num = (v) => (typeof v === 'number' ? v : Number(v) || 0);

function log(ss, msg) {
  const stamp = Utilities.formatDate(new Date(), ss.getSpreadsheetTimeZone(), 'MMM d HH:mm');
  set(ss, 'LAST_ACTION', msg);
  const logR = ss.getRangeByName('ACTION_LOG');
  const old = logR.getValues().map((row) => [row[0]]);
  old.pop();
  old.unshift([stamp + '  ' + msg]);
  logR.setValues(old);
}

/** Untick every checkbox in `boxes` (2D) whose row's `keys` value is in `ends`. */
function clearByKey(ss, boxesName, keysName, ends) {
  const boxes = ss.getRangeByName(boxesName);
  const keys = ss.getRangeByName(keysName).getValues();
  const vals = boxes.getValues().map((row, i) => (ends.includes(String(keys[i][0])) ? row.map(() => false) : row));
  boxes.setValues(vals);
}

/** Power uses: the reset kind comes from Data!D:F via the Usage column. */
function clearPowers(ss, ends) {
  const data = ss.getSheetByName('Data').getRange('D59:F73').getValues();
  const resetOf = Object.fromEntries(data.filter((d) => d[0] !== '').map((d) => [d[0], d[2]]));
  const usage = ss.getRangeByName('POW_USAGE').getValues();
  const boxes = ss.getRangeByName('POW_USES');
  boxes.setValues(boxes.getValues().map((row, i) => (ends.includes(resetOf[usage[i][0]]) ? row.map(() => false) : row)));
}

/** Trackers: columns Tracker | Now | Reset to | Resets on. */
function resetTrackers(ss, ends) {
  const t = ss.getRangeByName('TRACKERS');
  const v = t.getValues();
  const nowCol = t.offset(0, 1, v.length, 1);
  const now = v.map((row) => [ends.includes(String(row[3])) && row[2] !== '' ? row[2] : row[1]]);
  nowCol.setValues(now);
}

function clearConditions(ss) {
  const c = ss.getRangeByName('COND_ON');
  c.setValues(c.getValues().map(() => [false]));
  set(ss, 'ONGOING', 0);
  set(ss, 'ONGOING_TYPE', '');
}

// ---------- ±HP ----------

function hpDelta(ss, r) {
  const raw = String(r.getValue()).trim();
  if (raw === '') return;
  const d = Number(raw.replace(/\s/g, ''));
  if (!Number.isFinite(d) || d === 0) {
    r.clearContent();
    return;
  }
  let cur = num(get(ss, 'HP_CUR'));
  const max = num(get(ss, 'HP_MAX'));
  let msg;
  if (d < 0) {
    let dmg = -d;
    const temp = num(get(ss, 'HP_TEMP'));
    const fromTemp = Math.min(temp, dmg);
    set(ss, 'HP_TEMP', temp - fromTemp);
    dmg -= fromTemp;
    cur -= dmg;
    msg = `Took ${-d} damage` + (fromTemp ? ` (${fromTemp} from temp HP)` : '') + `: ${cur}/${max}`;
    const dead = -Math.floor(max / 2);
    if (cur <= dead) msg += ' DEAD (at or below ' + dead + ')';
    else if (cur <= 0) msg += ' DOWN: death saves (16+)';
    else if (cur <= Math.floor(max / 2)) msg += ' staggered';
  } else {
    cur = Math.min(Math.max(cur, 0) + d, max);
    msg = `Healed ${d}: ${cur}/${max}`;
  }
  set(ss, 'HP_CUR', cur);
  r.clearContent();
  log(ss, msg);
}

// ---------- actions ----------

function startBattle(ss) {
  set(ss, 'HP_TEMP', 0);
  set(ss, 'RALLIED', false);
  return `Battle started. Roll d20+${get(ss, 'INIT')} for initiative.`;
}

function endBattle(ss) {
  clearPowers(ss, ['End of battle', 'Recharge roll']);
  clearByKey(ss, 'MOD_ACTIVE', 'MOD_ENDS', BATTLE_ENDS);
  clearByKey(ss, 'ITEM_USES', 'ITEM_RESETS', ['End of battle']);
  clearConditions(ss);
  resetTrackers(ss, ['End of battle']);
  set(ss, 'SKULLS', Math.min(num(get(ss, 'SKULLS')), 1));
  set(ss, 'RALLIED', false);
  set(ss, 'HP_TEMP', 0);
  set(ss, 'FORM_STEP', '—');
  return 'Battle over: per-battle uses, battle modifiers and conditions cleared. Recharge powers were unticked; roll their recharge and re-tick any you fail.';
}

function fullHealUp(ss) {
  endBattle(ss);
  set(ss, 'HP_CUR', get(ss, 'HP_MAX'));
  set(ss, 'HP_TEMP', 0);
  set(ss, 'REC_LEFT', get(ss, 'REC_MAX'));
  set(ss, 'REC_OVER', 0);
  set(ss, 'SKULLS', 0);
  const pu = ss.getRangeByName('POW_USES');
  pu.setValues(pu.getValues().map((row) => row.map(() => false)));
  const iu = ss.getRangeByName('ITEM_USES');
  iu.setValues(iu.getValues().map((row) => row.map(() => false)));
  clearByKey(ss, 'MOD_ACTIVE', 'MOD_ENDS', ARC_ENDS);
  ss.getRangeByName('ICON_ROLLS').clearContent();
  const used = ss.getRangeByName('ICON_USED');
  used.setValues(used.getValues().map(() => [false]));
  resetTrackers(ss, ['End of battle', 'Full heal-up']);
  return 'Full heal-up: HP, recoveries and all uses restored. Roll your icon dice for the new arc.';
}

function takeRecovery(ss) {
  const left = num(get(ss, 'REC_LEFT'));
  if (left > 0) {
    set(ss, 'REC_LEFT', left - 1);
    return '';
  }
  set(ss, 'REC_OVER', num(get(ss, 'REC_OVER')) + 1);
  return ' Out of recoveries: -1 to attacks and defenses until full heal-up, and heal half.';
}

function spendRecovery(ss) {
  const extra = takeRecovery(ss);
  return `Recovery: roll ${get(ss, 'REC_ROLL')} (avg ${get(ss, 'REC_AVG')}), then type it in ±HP.${extra}`;
}

function rally(ss) {
  const again = get(ss, 'RALLIED') === true;
  set(ss, 'RALLIED', true);
  const extra = takeRecovery(ss);
  return (again ? 'Second rally this battle: roll 11+ first. ' : '') +
    `Rally: roll ${get(ss, 'REC_ROLL')} (avg ${get(ss, 'REC_AVG')}), then type it in ±HP.${extra}`;
}

function levelUp(ss) {
  const lvl = num(get(ss, 'LEVEL'));
  if (lvl >= 10) return 'Already level 10.';
  set(ss, 'LEVEL', lvl + 1);
  const adv = ss.getRangeByName('ADV_ALL');
  adv.setValues(adv.getValues().map(() => [false]));
  const msgs = { 4: ' Add +1 to three abilities.', 7: ' Add +1 to four abilities.', 10: ' Add +1 to five abilities.' };
  return `Now level ${lvl + 1}. Incremental advances cleared; add your new feat, powers and talents.` + (msgs[lvl + 1] || '');
}
