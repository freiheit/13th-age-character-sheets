// Tests for the current script. Run: node --test simulator/test.js   (Node.js 20 or later)
// Another script: CODE=path/to/Code.gs node --test simulator/test.js
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { open } = require('./sheet.js');

const folder = path.join(__dirname, '..');
const newest = fs.readdirSync(folder).filter((f) => /^Code-v[\d.]+\.gs$/.test(f)).sort((a, b) => parseFloat(b.slice(6)) - parseFloat(a.slice(6)))[0];
const script = process.env.CODE || path.join(folder, newest);
const sheet = () => open(script);
const ki = (s, left, full = 3) => s.set('TRACK_NAME', 'Ki').set('TRACK_FULL', full).set('TRACK_1', left).set('TRACK_RESETS', 'End of battle');

// ---------- costs ----------

test('a power you cannot afford is refused, on both tabs', () => {
  for (const tab of ['Powers', 'Battle']) {
    const s = ki(sheet(), 0).power(3, 'Zap', '1/arc + 1 Ki').bonus(0, 'Zap', 2, 'AC', 'End of battle');
    s.edit('TURN', false); // any click, to fill the Battle list
    if (tab === 'Powers') s.edit('POW_USES', true, 3);
    else s.edit('LIST_USES', true, s.row('P4'));
    assert.equal(s.get('POW_USES', 3), false, `${tab}: box`);
    assert.equal(s.uses('LIST_USES', s.row('P4'))[0], false, `${tab}: box in the list`);
    assert.equal(s.get('MOD_ON', 0), false, `${tab}: bonus`);
    assert.equal(s.get('TRACK_1'), 0, `${tab}: Ki`);
    assert.match(s.message(), /costs 1 Ki, and you have 0/);
  }
});

test('a refused power stays refused when only some of its uses are left', () => {
  const s = ki(sheet(), 0).power(3, 'Zap', '2/arc + 1 Ki').set('POW_USES', true, 3, 0);
  s.edit('POW_USES', true, 3, 1);
  assert.deepEqual(s.uses('POW_USES', 3).slice(0, 2), [true, false]);
});

test('an affordable power is paid for, and taking it back returns the cost', () => {
  const s = ki(sheet(), 3).power(3, 'Zap', '1/arc + 1 Ki').bonus(0, 'Zap', 2, 'AC', 'End of battle');
  s.edit('POW_USES', true, 3);
  assert.equal(s.get('TRACK_1'), 2);
  assert.equal(s.get('MOD_ON', 0), true);
  assert.match(s.message(), /Spent 1 Ki, 2 left.*On now: Zap \(\+2 AC\), until the end of battle/);
  s.edit('POW_USES', false, 3);
  assert.equal(s.get('TRACK_1'), 3);
  assert.equal(s.get('MOD_ON', 0), false);
});

test('a counter with a blank Full still gives the cost back', () => {
  const s = ki(sheet(), 3, '').power(3, 'Zap', '1/arc + 1 Ki');
  s.edit('POW_USES', true, 3).edit('POW_USES', false, 3);
  assert.equal(s.get('TRACK_1'), 3);
});

test('giving a cost back never goes over Full', () => {
  const s = ki(sheet(), 3, 3).power(3, 'Zap', '1/arc + 2 Ki').set('POW_USES', true, 3);
  s.edit('POW_USES', false, 3);
  assert.equal(s.get('TRACK_1'), 3);
});

test('a power that only costs points is refused without them', () => {
  const s = ki(sheet(), 0).power(3, 'Zap', '1 Ki').edit('TURN', false);
  s.edit('LIST_USES', true, s.row('T4'));
  assert.equal(s.get('TRACK_1'), 0);
  assert.match(s.message(), /costs 1 Ki, and you have 0/);
  assert.equal(s.uses('LIST_USES', s.row('T4'))[0], false);
});

// ---------- boxes in the Battle list ----------

/** Every box in the list must match the power it stands next to. */
const inStep = (s) => s.list('LIST_SRC').forEach((key, k) => {
  if (/^P/.test(key)) assert.deepEqual(s.uses('LIST_USES', k), s.uses('POW_USES', Number(key.slice(1)) - 1), `boxes next to ${key}`);
});

test('use boxes follow their powers when a counter is changed by hand', () => {
  const s = ki(sheet(), 1).power(0, 'Costly', '1/arc + 1 Ki').power(1, 'Half used', '2/arc').set('POW_SHOW', 'Available').set('POW_USES', true, 1, 0);
  s.edit('POW_SHOW', 'Available');
  inStep(s);
  s.edit('TRACK_1', 0);
  assert.equal(s.row('P1'), -1);
  inStep(s);
  s.edit('TRACK_1', 2);
  assert.equal(s.row('P1'), 0);
  inStep(s);
});

test('use boxes follow their powers when End battle refills a counter', () => {
  const s = ki(sheet(), 0).power(0, 'Costly', '1/arc + 1 Ki').power(1, 'Half used', '2/arc').set('POW_USES', true, 1, 0);
  s.edit('POW_SHOW', 'Available').edit('ACT_END', true);
  assert.equal(s.get('TRACK_1'), 3);
  assert.equal(s.row('P1'), 0);
  inStep(s);
});

test('End battle brings back battle uses and lists recharge rolls', () => {
  const s = sheet().power(0, 'Each battle', '1/battle + 1/arc').power(1, 'Recharging', 'Recharge 11+');
  s.set('POW_USES', true, 0, 0).set('POW_USES', true, 0, 1).set('POW_USES', true, 1, 0).edit('ACT_END', true);
  assert.deepEqual(s.uses('POW_USES', 0).slice(0, 2), [false, true]);
  assert.equal(s.get('POW_USES', 1), true);
  assert.match(s.message(), /Roll to recharge: Recharging 11\+/);
  inStep(s);
});

test('Full heal-up brings everything back', () => {
  const s = ki(sheet(), 0).power(0, 'Arc power', '1/arc').set('POW_USES', true, 0).set('HP_DMG', 9).set('SKULLS', 2).set('REC_LEFT', 1);
  s.edit('ACT_HEALUP', true);
  assert.equal(s.get('POW_USES', 0), false);
  assert.deepEqual([s.get('HP_DMG'), s.get('SKULLS'), s.get('REC_LEFT'), s.get('TRACK_1')], ['', 0, s.get('REC_MAX'), 3]);
  inStep(s);
});

// ---------- hit points ----------

test('damage takes temp HP first, and dropping to 0 adds a Skull', () => {
  const s = sheet().set('HP_TEMP', 5);
  s.edit('HP_DAMAGE', 14);
  assert.deepEqual([s.get('HP_TEMP'), s.get('HP_DMG'), s.get('HP_DAMAGE')], [0, 9, '']);
  s.edit('HP_DAMAGE', 12);
  assert.equal(s.get('SKULLS'), 1);
});

test('healing stops at max HP and starts from 0 when you are down', () => {
  const s = sheet().set('HP_DMG', 25);
  s.edit('HP_HEAL', 5);
  assert.equal(s.get('HP_DMG'), s.get('HP_MAX') - 5);
  s.edit('HP_HEAL', 500);
  assert.equal(s.get('HP_DMG'), '');
});

test('typing over HP sets it, and puts the formula back', () => {
  const s = sheet().edit('HP_CUR', 10);
  assert.equal(s.get('HP_DMG'), s.get('HP_MAX') - 10);
  assert.equal(s.get('HP_CUR'), '=HP_SHOWN'); // the formula itself is only in the sheet
});

test('a recovery heals the average, or a roll once', () => {
  const s = sheet().set('HP_DMG', 20).set('HEAL_ROLL', 3).set('REC_LEFT', 8);
  s.edit('ACT_RECOVERY', true);
  assert.deepEqual([s.get('HP_DMG'), s.get('REC_LEFT'), s.get('ACT_RECOVERY')], [17, 7, false]);
  assert.match(s.get('HEAL_ROLL'), /REC_AVG/);
});

test('Damage and Heal take a sum: damage rounds down, healing rounds up', () => {
  const typed = [
    ['HP_DAMAGE', '15/2', 7], ['HP_DAMAGE', '=15/2', 7], ['HP_DAMAGE', '7.9', 7], ['HP_DAMAGE', '7,9', 7], ['HP_DAMAGE', '3 + 4', 7], ['HP_DAMAGE', '=3+9/2', 7],
    ['HP_DAMAGE', '+7', 7], ['HP_DAMAGE', '-7', 7], ['HP_DAMAGE', '=12.5+0', 12], ['HP_HEAL', '15/2', 2], ['HP_HEAL', '=15/2', 2], ['HP_HEAL', '7.1', 2],
  ];
  for (const formatLost of [false, true]) {
    for (const [cell, text, dmg] of typed) {
      const s = sheet().set('HP_DMG', cell === 'HP_HEAL' ? 10 : 0);
      s.formatLost = formatLost;
      s.edit(cell, text);
      assert.deepEqual([s.get('HP_DMG'), s.get(cell)], [dmg, ''], `${cell} ${text}`);
    }
  }
});

test('=12 sets HP, in either cell', () => {
  for (const cell of ['HP_DAMAGE', 'HP_HEAL']) {
    for (const formatLost of [false, true]) {
      const s = sheet();
      s.formatLost = formatLost;
      s.edit(cell, '=12');
      assert.equal(s.get('HP_DMG'), s.get('HP_MAX') - 12);
      assert.match(s.message(), /^HP set to 12/);
    }
  }
});

test('something that is not an amount changes nothing and says so', () => {
  for (const text of ['12-4', 'lots', '15/0', '9999', '/2']) {
    const s = sheet().edit('HP_DAMAGE', text);
    assert.equal(s.get('HP_DMG'), '', text);
    assert.match(s.message(), /^Type how much damage you take/, text);
  }
});

test('halved healing rounds up, and halved ongoing damage rounds down', () => {
  const s = sheet().set('HP_DMG', 20).set('REC_LEFT', 0).set('HEAL_ROLL', 7).edit('ACT_RECOVERY', true);
  assert.equal(s.get('HP_DMG'), 16);
  s.set('ONGOING', 2.5).set('TURN', true).edit('TURN', false);
  assert.equal(s.get('HP_DMG'), 18);
});

// ---------- death and dying ----------

const down = (s) => s.set('HP_DMG', s.get('HP_MAX') + 2).set('SKULLS', 1);
const killed = (s) => s.set('HP_DMG', s.get('HP_MAX') - s.get('HP_DEAD'));

test('a death save made gets you up from 0 with a recovery', () => {
  const s = down(sheet()).set('REC_LEFT', 8).edit('ACT_SAVE_MADE', true);
  assert.deepEqual([s.get('HP_DMG'), s.get('REC_LEFT'), s.get('SKULLS')], [s.get('HP_MAX') - s.get('REC_AVG'), 7, 1]);
  assert.match(s.message(), /^You're up at/);
});

test('failed death saves add Skulls until the last one kills you', () => {
  const s = down(sheet()).power(0, 'Last gasp', 'Arc/desperate').set('POW_USES', true, 0);
  s.edit('ACT_SAVE_FAILED', true);
  assert.equal(s.get('SKULLS'), 2);
  assert.match(s.message(), /Skull 2 of .*regains Last gasp: untick it/);
  s.set('SKULLS', s.get('SKULL_MAX') - 1).edit('ACT_SAVE_FAILED', true);
  assert.match(s.message(), /That kills you/);
});

test('the last recovery regains Arc/desperate powers', () => {
  const s = sheet().power(0, 'Last gasp', 'Arc/desperate').set('POW_USES', true, 0).set('REC_LEFT', 1).edit('ACT_RECOVERY', true);
  assert.match(s.message(), /last recovery.*regains Last gasp/);
});

test('damage kills you at half your max HP below 0, not before', () => {
  const s = sheet();
  s.edit('HP_DAMAGE', s.get('HP_MAX') - s.get('HP_DEAD') - 1);
  assert.match(s.message(), /You're down/);
  s.edit('HP_DAMAGE', 1);
  assert.match(s.message(), /That kills you: half your max HP below 0/);
});

test('someone dead gets no death save, recovery, rally or potion', () => {
  const potion = (s) => s.set('ONEUSE_NAME', 'Healing potion').set('ONEUSE_TIER', 'Adventurer').set('ONEUSE_COUNT', 2);
  for (const box of ['ACT_SAVE_MADE', 'ACT_SAVE_FAILED', 'ACT_RECOVERY', 'ACT_RALLY', 'ONEUSE_USE']) {
    const s = killed(potion(sheet())).set('REC_LEFT', 8);
    const before = ['HP_DMG', 'SKULLS', 'REC_LEFT', 'RALLIED', 'ONEUSE_COUNT'].map((n) => s.get(n));
    s.edit(box, true);
    assert.deepEqual(['HP_DMG', 'SKULLS', 'REC_LEFT', 'RALLIED', 'ONEUSE_COUNT'].map((n) => s.get(n)), before, box);
    assert.match(s.message(), /^You're dead/, box);
  }
});

test('End battle gets you up if you are down, and leaves one Skull', () => {
  const s = down(sheet()).set('SKULLS', 3).set('REC_LEFT', 8).edit('ACT_END', true);
  assert.deepEqual([s.get('HP_DMG'), s.get('REC_LEFT'), s.get('SKULLS')], [s.get('HP_MAX') - s.get('REC_AVG'), 7, 1]);
  assert.match(s.message(), /You were down, so you get up/);
});

test('End battle leaves someone dead as they are', () => {
  const s = killed(sheet()).set('SKULLS', 2).edit('ACT_END', true);
  assert.deepEqual([s.get('HP_DMG'), s.get('SKULLS')], [s.get('HP_MAX') - s.get('HP_DEAD'), 2]);
  assert.match(s.message(), /You're dead/);
});

test('End battle gets you up after a bonus to max HP has ended', () => {
  for (const [hurt, says] of [[20, /ended and put you down/], [45, /You were down/]]) { // 21 max HP, 41 with the bonus
    const s = sheet().bonus(0, 'Stone', 20, 'Max HP', 'End of battle', true).set('HP_DMG', hurt + 5).set('REC_LEFT', 8).edit('ACT_END', true);
    assert.equal(s.get('HP_MAX') - s.get('HP_DMG'), s.get('REC_AVG'), `${hurt} damage`);
    assert.match(s.message(), says);
  }
});

// ---------- bonuses ----------

test('using a power again restarts its "End of my next turn" bonus', () => {
  const s = sheet().power(0, 'Guard', 'At-will').bonus(0, 'Guard', 2, 'AC', 'End of my next turn').edit('TURN', true);
  s.edit('LIST_USES', true, s.row('T1')).edit('TURN', false).edit('TURN', true);
  s.edit('LIST_USES', true, s.row('T1'));
  assert.match(s.message(), /On again: Guard \(\+2 AC\), until the end of your next turn/);
  s.edit('LIST_USES', true, s.row('T1'));
  assert.match(s.message(), /already on/);
  s.edit('TURN', false);
  assert.equal(s.get('MOD_ON'), true);
  s.edit('TURN', true).edit('TURN', false);
  assert.equal(s.get('MOD_ON'), false);
});

test('Delete on a use box that was not ticked gives nothing back', () => {
  for (const tab of ['Powers', 'Battle']) {
    const s = ki(sheet(), 1).power(3, 'Zap', '1/arc + 1 Ki').bonus(0, 'Zap', 2, 'AC', 'End of battle', true).edit('POW_SHOW', 'Everything');
    const del = () => (tab === 'Powers' ? s.edit('POW_USES', undefined, 3) : s.edit('LIST_USES', undefined, s.row('P4')));
    del();
    assert.deepEqual([s.get('TRACK_1'), s.get('MOD_ON'), s.get('POW_USES', 3)], [1, true, false], tab);
    s.set('POW_USES', true, 3).set('LIST_USES', true, s.row('P4'));
    del();
    assert.deepEqual([s.get('TRACK_1'), s.get('MOD_ON'), s.get('POW_USES', 3)], [2, false, false], `${tab}: it was ticked`);
  }
});

test('changing what an active condition is moves its tick', () => {
  const s = sheet().set('BONUS_TO', 'Dazed').edit('ACT_ADD', true);
  const ticked = () => s.list('COND_NAME').filter((name, i) => s.uses('COND_STRIP', Math.floor(i / perStrip(s)))[(i % perStrip(s)) * 5] === true);
  s.edit('MOD_TARGET', 'Weakened');
  assert.deepEqual(ticked(), ['Weakened']);
  s.edit('MOD_TARGET', 'AC');
  assert.deepEqual(ticked(), []);
  s.bonus(1, 'Later', '', 'Dazed', 'End of battle').edit('MOD_TARGET', 'Stunned', 1);
  assert.deepEqual(ticked(), [], 'a row that is off');
});
const perStrip = (s) => Math.floor(s.place('COND_STRIP')[4] / 5);

test('Add it files the bonus, switches it on, and clears the form', () => {
  const s = sheet().set('BONUS_FROM', 'Shield').set('BONUS_VALUE', 2).set('BONUS_TO', 'AC').set('BONUS_UNTIL', 'End of this turn');
  s.edit('ACT_ADD', true);
  assert.deepEqual(['MOD_NAME', 'MOD_VALUE', 'MOD_TARGET', 'MOD_ENDS', 'MOD_KIND'].map((n) => s.get(n)), ['Shield', 2, 'AC', 'End of this turn', 'Spell or power']);
  assert.deepEqual([s.get('MOD_ON'), s.get('MOD_STRIP'), s.get('MOD_QUICK')], [true, true, true]);
  assert.deepEqual([s.get('BONUS_VALUE'), s.get('BONUS_TO'), s.get('ACT_ADD')], [0, 'pick one', false]);
  s.set('TURN', true).edit('TURN', false);
  assert.deepEqual(['MOD_NAME', 'MOD_VALUE', 'MOD_TARGET', 'MOD_ENDS', 'MOD_KIND', 'MOD_NOTES'].map((n) => s.get(n)), ['', '', '', '', '', ''], 'the row empties itself');
  assert.match(s.message(), /Ended: Shield/);
});

test('Add it skips rows in use and leaves them alone', () => {
  const s = sheet().bonus(0, 'Mine', 1, 'PD', 'Permanent').set('MOD_NOTES', 'keep me').set('BONUS_VALUE', 2).set('BONUS_TO', 'AC');
  s.edit('ACT_ADD', true);
  assert.deepEqual([s.get('MOD_NAME', 0), s.get('MOD_NOTES', 0), s.get('MOD_NAME', 1)], ['Mine', 'keep me', 'AC +2']);
});

test('a condition with a timer ticks its box, and ends with it', () => {
  const s = sheet().set('BONUS_TO', 'Dazed').set('BONUS_UNTIL', 'Start of my next turn').edit('ACT_ADD', true);
  const box = s.list('COND_NAME').indexOf('Dazed');
  assert.equal(s.uses('COND_STRIP', 0)[box * 5], true);
  s.edit('TURN', true);
  assert.equal(s.uses('COND_STRIP', 0)[box * 5], false);
});

test('unticking a condition stops its timer', () => {
  const s = sheet().set('BONUS_TO', 'Dazed').edit('ACT_ADD', true).edit('COND_STRIP', false);
  assert.equal(s.get('MOD_ON'), false);
});

test('"End of my next turn" outlives the turn it starts in', () => {
  const s = sheet().set('TURN', true).set('BONUS_VALUE', 1).set('BONUS_TO', 'AC').set('BONUS_UNTIL', 'End of my next turn').edit('ACT_ADD', true);
  s.edit('TURN', false);
  assert.equal(s.get('MOD_ON'), true);
  s.edit('TURN', true).edit('TURN', false);
  assert.equal(s.get('MOD_ON'), false);
});

test('a bonus box on either tab changes both', () => {
  const s = sheet().bonus(2, 'Song', 1, 'AC', 'End of battle');
  s.edit('MOD_ON', true, 2);
  assert.equal(s.uses('MOD_STRIP', 0)[18], true);
  s.edit('MOD_STRIP', false, 0, 18);
  assert.equal(s.get('MOD_ON', 2), false);
});

test('a bonus with no Lasts gets a whole message', () => {
  const s = sheet().power(3, 'Zap', '1/battle').bonus(0, 'Zap', 2, 'AC', '').edit('POW_USES', true, 3);
  assert.match(s.message(), /until you untick it\./);
});

// ---------- the rest ----------

test('a monk attack gives AC once a turn and moves the cycle on', () => {
  const s = sheet().power(0, 'Open Palm', 'At-will', 'Opening').set('TURN', true).edit('POW_SHOW', 'Everything');
  s.edit('LIST_USES', true, s.row('T1')).edit('LIST_USES', true, s.row('T1'));
  assert.deepEqual([s.get('MOD_NAME', 0), s.get('MOD_VALUE', 0), s.get('MOD_NAME', 1)], ['Opening attack', 1, '']);
  s.edit('TURN', false).edit('TURN', true);
  assert.equal(s.get('MOD_ON', 0), false);
  assert.match(s.message(), /Next in your cycle: a flow attack/);
});

test('a healing potion spends a recovery and one potion', () => {
  const s = sheet().set('ONEUSE_NAME', 'Healing potion').set('ONEUSE_TIER', 'Adventurer').set('ONEUSE_COUNT', 2).set('HP_DMG', 20).set('REC_LEFT', 8);
  s.edit('ONEUSE_USE', true);
  assert.deepEqual([s.get('ONEUSE_COUNT'), s.get('REC_LEFT'), s.get('HP_DMG')], [1, 7, 20 - s.get('REC_AVG') - 5]);
});

test('Level up adds a level and clears the advances', () => {
  const s = sheet().set('LEVEL', 1).set('ADV_ALL', true, 0).edit('ACT_LEVELUP', true);
  assert.deepEqual([s.get('LEVEL'), s.get('ADV_ALL', 0)], [2, false]);
});

test('Usage gives the right number of boxes', () => {
  const p = (u) => { const { battle, arc, recharge } = sheet().pools(u); return [battle, arc, recharge]; };
  assert.deepEqual(['At-will', '1/battle', '2/arc', '1/battle + 2/arc', 'Recharge 16+', 'Cyclic', 'Arc/desperate', '1 Ki', ''].map(p),
    [[0, 0, 0], [1, 0, 0], [0, 2, 0], [1, 2, 0], [1, 0, 16], [1, 0, 0], [0, 1, 0], [0, 0, 0], [0, 0, 0]]);
});

test('the log keeps ten lines, newest first', () => {
  const s = sheet();
  for (let i = 1; i <= 12; i++) s.edit('HP_HEAL', i);
  assert.match(s.get('ACTION_LOG', 0), /Healed 12/);
  assert.match(s.get('ACTION_LOG', 9), /Healed 3\b/);
});

// ---------- speed: how often a click makes Google recalculate ----------

const clicks = {
  Damage: [1, (s) => s.edit('HP_DAMAGE', 5)],
  Recovery: [2, (s) => s.edit('ACT_RECOVERY', true)],
  'My turn on': [2, (s) => s.bonus(0, 'Shield', 1, 'AC', 'Start of my next turn', true).edit('TURN', true)],
  'My turn off': [2, (s) => s.bonus(0, 'Bless', 1, 'AC', 'End of this turn', true).set('TURN', true).edit('TURN', false)],
  'Add it': [2, (s) => s.set('BONUS_VALUE', 2).set('BONUS_TO', 'AC').edit('ACT_ADD', true)],
  'Start battle': [2, (s) => s.edit('ACT_START', true)],
  'End battle': [4, (s) => s.bonus(0, 'Song', 1, 'AC', 'End of battle', true).edit('ACT_END', true)],
  'Full heal-up': [4, (s) => s.bonus(0, 'Song', 1, 'AC', 'End of battle', true).edit('ACT_HEALUP', true)],
};
for (const [name, [most, click]] of Object.entries(clicks)) {
  test(`${name} recalculates at most ${most} times`, () => {
    const { recalcs } = click(sheet()).count;
    assert.ok(recalcs <= most, `${recalcs} times`);
  });
}

// Each lookup or read takes Google about a fifth of a second, however much it covers.
for (const [name, [, click]] of Object.entries(clicks)) {
  test(`${name} looks up one name and reads at most 13 times`, () => {
    const { lookups, reads } = click(sheet()).count;
    assert.equal(lookups, 1);
    assert.ok(reads <= 13, `${reads} reads`);
  });
}

test('the script still works without the table of names, only slower', () => {
  const s = sheet();
  for (let i = 0; i < s.list('NAME_MAP').length; i++) s.set('NAME_MAP', '', i);
  s.edit('HP_DAMAGE', 5);
  assert.match(s.message(), /^Took 5 damage/);
});

test('the table of names has the right places', () => {
  const s = sheet();
  s.list('NAME_MAP').forEach((name, i) => assert.deepEqual(s.uses('NAME_MAP', i).slice(1), s.place(name), name));
});

test('a quick second click waits for the first, but not past the 30 seconds Google allows', () => {
  const { waited } = sheet().edit('TURN', true).count;
  assert.ok(waited >= 15000 && waited <= 22000, `${waited} ms`);
});

test('Start battle shows its message after two reads', () => {
  const s = sheet();
  s.edit('ACT_START', true);
  assert.ok(s.count.readsBefore <= 2, `${s.count.readsBefore} reads`);
  assert.match(s.message(), /^Battle started/);
  assert.equal(s.get('ACT_START'), false);
  assert.equal(s.get('IN_BATTLE'), true);
});

test('Start battle still puts the use boxes right', () => {
  const s = sheet().power(0, 'Smite', '1/battle').set('POW_USES', true, 0, 0).edit('ACT_START', true);
  assert.equal(s.uses('LIST_USES', s.row('P1'))[0], true);
});

test('Add it writes the bonus row in one go', () => {
  const { writes } = clicks['Add it'][1](sheet()).count;
  assert.ok(writes <= 11, `${writes} writes`);
});

// ---------- script version ----------

test('opening the sheet notes the script version, once', () => {
  const s = sheet().set('SCRIPT_INSTALLED', '');
  assert.equal(s.reload().get('SCRIPT_INSTALLED'), s.get('SCRIPT_NEEDED'));
  assert.equal(s.count.writes, 1);
  assert.equal(s.reload().count.writes, 0);
});

test('the comment at the top of the script has the version the template needs', () => {
  const header = fs.readFileSync(script, 'utf8').match(/Script version ([\d.]+)/)[1];
  assert.equal(Number(header), sheet().get('SCRIPT_NEEDED'));
});
