/**
 * 13th Age 2E character sheet: action tick boxes and the ±HP cell.
 * Paste into Extensions > Apps Script (replace everything), then save.
 * Simple onEdit trigger: no setup beyond saving. Never rolls dice.
 *
 * Current HP is a formula: stored HP (HP_BASE, blank = full) plus a live preview of
 * whatever is in ±HP. This script only files the ±HP entry into HP_BASE and clears it,
 * so the sheet shows the right number immediately even if the script lags.
 *   ±HP entries: -7 damage, 7 or +7 healing, =22 sets HP to 22.
 */

const BATTLE_ENDS = ['End of battle', 'Quick rest'];
const ARC_ENDS = ['End of battle', 'Quick rest', 'Full heal-up'];
const HP_FORMULA =
  '=IFERROR(LET(b,IF(HP_BASE="",HP_MAX,HP_BASE),n,N(HP_DELTA),isset,AND(ISFORMULA(HP_DELTA),' +
  'NOT(REGEXMATCH(IFERROR(FORMULATEXT(HP_DELTA),""),"^=\\s*[-+]"))),' +
  'IF(isset,n,IF(n<0,b-MAX(0,-n-N(HP_TEMP)),IF(n>0,MIN(HP_MAX,MAX(b,0)+n),b)))),' +
  'IF(HP_BASE="",HP_MAX,HP_BASE))';

const ACTIONS = {
  ACT_START: startBattle,
  ACT_END: endBattle,
  ACT_HEALUP: fullHealUp,
  ACT_RECOVERY: spendRecovery,
  ACT_RALLY: rally,
  ACT_LEVELUP: levelUp,
};

function onEdit(e) {
  const r = e.range;
  if (r.getNumRows() !== 1 || r.getNumColumns() !== 1) return;
  const sheet = r.getSheet().getName();
  if (sheet !== 'Character' && sheet !== 'Actions') return; // cheap exit for everything else
  const ss = e.source;
  const a1 = r.getA1Notation();
  const is = (n) => {
    const nr = ss.getRangeByName(n);
    return nr && nr.getSheet().getName() === sheet && nr.getA1Notation() === a1;
  };

  if (e.value === 'TRUE') {
    for (const [key, fn] of Object.entries(ACTIONS)) {
      if (!is(key)) continue;
      const msg = fn(ss);
      r.setValue(false);
      log(ss, msg);
      return;
    }
    return;
  }
  if (sheet !== 'Character') return;
  if (is('HP_DELTA')) return hpDelta(ss, r);
  if (is('HP_CUR')) return hpOverwrite(ss, r);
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

/** Usage name -> reset kind, from Data!D:F. */
function resetMap(ss) {
  const data = ss.getSheetByName('Data').getRange('D59:F73').getValues();
  return Object.fromEntries(data.filter((d) => d[0] !== '').map((d) => [d[0], d[2]]));
}

/** Untick the checkbox block `boxesName` on rows whose `usageName` resets on one of `ends`. */
function clearByUsage(ss, boxesName, usageName, ends, resetOf) {
  const usage = ss.getRangeByName(usageName).getValues();
  const boxes = ss.getRangeByName(boxesName);
  boxes.setValues(boxes.getValues().map((row, i) => (ends.includes(resetOf[usage[i][0]]) ? row.map(() => false) : row)));
}

function clearModifiers(ss, ends) {
  const act = ss.getRangeByName('MOD_ACTIVE');
  const keys = ss.getRangeByName('MOD_ENDS').getValues();
  act.setValues(act.getValues().map((row, i) => (ends.includes(String(keys[i][0])) ? [false] : row)));
}

/** Trackers: columns Tracker | Now | Reset to | Resets on. */
function resetTrackers(ss, ends) {
  const t = ss.getRangeByName('TRACKERS');
  const v = t.getValues();
  const now = v.map((row) => [ends.includes(String(row[3])) && row[2] !== '' ? row[2] : row[1]]);
  t.offset(0, 1, v.length, 1).setValues(now);
}

function clearConditions(ss) {
  const c = ss.getRangeByName('COND_ON');
  c.setValues(c.getValues().map(() => [false]));
  set(ss, 'ONGOING', 0);
  set(ss, 'ONGOING_TYPE', '');
}

// ---------- HP ----------

function hpDelta(ss, r) {
  const formula = r.getFormula();
  const val = r.getValue();
  if (val === '' || val === null) return;
  const max = num(get(ss, 'HP_MAX'));
  const baseRaw = get(ss, 'HP_BASE');
  const base = baseRaw === '' ? max : num(baseRaw);
  const temp = num(get(ss, 'HP_TEMP'));
  const n = Number(val);
  if (!Number.isFinite(n)) {
    r.clearContent();
    return;
  }

  let cur = base;
  let newTemp = temp;
  let msg;
  if (formula && !/^=\s*[-+]/.test(formula)) {
    cur = n;
    msg = `HP set to ${cur}/${max}`;
  } else if (n < 0) {
    const fromTemp = Math.min(temp, -n);
    newTemp = temp - fromTemp;
    cur = base - (-n - fromTemp);
    msg = `Took ${-n} damage` + (fromTemp ? ` (${fromTemp} from temp HP)` : '') + `: ${cur}/${max}`;
    const dead = -Math.floor(max / 2);
    if (cur <= dead) msg += ' DEAD (at or below ' + dead + ')';
    else if (cur <= 0) msg += ' DOWN: death saves (16+)';
    else if (cur <= Math.floor(max / 2)) msg += ' staggered';
  } else if (n > 0) {
    cur = Math.min(Math.max(base, 0) + n, max);
    msg = `Healed ${n}: ${cur}/${max}`;
  } else {
    r.clearContent();
    return;
  }

  set(ss, 'HP_BASE', cur >= max ? '' : cur); // blank = full, so it follows Max HP on level-up
  if (newTemp !== temp) set(ss, 'HP_TEMP', newTemp);
  // Only clear if nobody typed a new entry while this ran.
  if (r.getFormula() === formula && r.getValue() === val) r.clearContent();
  log(ss, msg);
}

/** Someone typed over the Current HP formula: treat it as "set HP", then restore the formula. */
function hpOverwrite(ss, r) {
  const v = r.getValue();
  if (typeof v === 'number') {
    const max = num(get(ss, 'HP_MAX'));
    set(ss, 'HP_BASE', v >= max ? '' : v);
    log(ss, `HP set to ${v}/${max}`);
  }
  r.setFormula(HP_FORMULA);
}

// ---------- actions ----------

function startBattle(ss) {
  set(ss, 'HP_TEMP', 0);
  set(ss, 'RALLIED', false);
  return `Battle started. Roll d20+${get(ss, 'INIT')} for initiative.`;
}

function endBattle(ss) {
  const resetOf = resetMap(ss);
  const ends = ['End of battle', 'Recharge roll'];
  clearByUsage(ss, 'POW_USES', 'POW_USAGE', ends, resetOf);
  clearByUsage(ss, 'ITEM_USES', 'ITEM_USAGE', ends, resetOf);
  clearModifiers(ss, BATTLE_ENDS);
  clearConditions(ss);
  resetTrackers(ss, ['End of battle']);
  set(ss, 'SKULLS', Math.min(num(get(ss, 'SKULLS')), 1));
  set(ss, 'RALLIED', false);
  set(ss, 'HP_TEMP', 0);
  return 'Battle over: per-battle uses, battle modifiers and conditions cleared. Recharge powers were unticked; roll their recharge and re-tick any you fail.';
}

function fullHealUp(ss) {
  endBattle(ss);
  set(ss, 'HP_BASE', '');
  set(ss, 'HP_TEMP', 0);
  set(ss, 'REC_LEFT', get(ss, 'REC_MAX'));
  set(ss, 'REC_OVER', 0);
  set(ss, 'SKULLS', 0);
  for (const n of ['POW_USES', 'ITEM_USES']) {
    const b = ss.getRangeByName(n);
    b.setValues(b.getValues().map((row) => row.map(() => false)));
  }
  clearModifiers(ss, ARC_ENDS);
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
  if (lvl >= 10) return 'Already level 10. Zenith: use the incremental advances.';
  set(ss, 'LEVEL', lvl + 1);
  const adv = ss.getRangeByName('ADV_ALL');
  adv.setValues(adv.getValues().map(() => [false]));
  const msgs = { 4: ' Add +1 to three abilities.', 7: ' Add +1 to four abilities.', 10: ' Add +1 to five abilities.' };
  return `Now level ${lvl + 1}. Incremental advances cleared; add your new feat, powers and talents.` + (msgs[lvl + 1] || '');
}
