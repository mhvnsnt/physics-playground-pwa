'use strict';
const assert = require('node:assert');
const { Team, validateMember } = require('./team-community.js');

let passed = 0;
function check(name, fn) { fn(); passed++; console.log(`ok - ${name}`); }
const adult = (id) => ({ id, name: id, adultsOnly: true });

check('first member becomes leader on accept', () => {
  const t = new Team({ id: 't1', name: 'Garden Crew', kind: 'community' });
  assert.strictEqual(t.invite(adult('ana')).ok, true);
  const r = t.acceptInvite('ana');
  assert.strictEqual(r.role, 'leader');
});

check('invite is not membership until accepted', () => {
  const t = new Team({ id: 't1', name: 'Crew' });
  t.invite(adult('ana')); t.acceptInvite('ana');
  t.invite(adult('bo'), 'ana');
  assert.strictEqual(t.members.has('bo'), false);
  assert.strictEqual(t.acceptInvite('bo').role, 'newcomer');
  assert.strictEqual(t.members.has('bo'), true);
});

check('non-adult member is rejected', () => {
  assert.ok(validateMember({ id: 'x', name: 'X' }).length > 0);
  const t = new Team({ id: 't1', name: 'Crew' });
  assert.strictEqual(t.invite({ id: 'x', name: 'X' }).ok, false);
});

check('member cannot invite, leader can', () => {
  const t = new Team({ id: 't1', name: 'Crew' });
  t.invite(adult('ana')); t.acceptInvite('ana');
  t.invite(adult('bo'), 'ana'); t.acceptInvite('bo');
  assert.strictEqual(t.invite(adult('cy'), 'bo').ok, false);
  assert.strictEqual(t.invite(adult('cy'), 'ana').ok, true);
});

check('leader can change roles, member cannot', () => {
  const t = new Team({ id: 't1', name: 'Crew' });
  t.invite(adult('ana')); t.acceptInvite('ana');
  t.invite(adult('bo'), 'ana'); t.acceptInvite('bo');
  assert.strictEqual(t.setRole('bo', 'deputy', 'bo').ok, false);
  assert.strictEqual(t.setRole('bo', 'deputy', 'ana').ok, true);
  assert.strictEqual(t.members.get('bo').role, 'deputy');
});

check('leader leaving hands leadership on', () => {
  const t = new Team({ id: 't1', name: 'Crew' });
  t.invite(adult('ana')); t.acceptInvite('ana');
  t.invite(adult('bo'), 'ana'); t.acceptInvite('bo');
  t.leave('ana');
  assert.strictEqual(t.members.get('bo').role, 'leader');
});

check('leaving is always free, removing yourself needs leave', () => {
  const t = new Team({ id: 't1', name: 'Crew' });
  t.invite(adult('ana')); t.acceptInvite('ana');
  t.invite(adult('bo'), 'ana'); t.acceptInvite('bo');
  assert.strictEqual(t.removeMember('ana', 'ana').ok, false);
  assert.strictEqual(t.leave('bo').ok, true);
});

check('shared goal finishes and levels the team up', () => {
  const t = new Team({ id: 't1', name: 'Crew' });
  t.invite(adult('ana')); t.acceptInvite('ana');
  t.addGoal({ id: 'g1', title: 'Plant the garden', target: 3 }, 'ana');
  t.contribute('g1', 'ana', 2);
  const r = t.contribute('g1', 'ana', 1);
  assert.strictEqual(r.goal.done, true);
  assert.strictEqual(r.level, 2);
  assert.strictEqual(t.contribute('g1', 'ana', 1).ok, false);
});

check('non-member cannot contribute or post', () => {
  const t = new Team({ id: 't1', name: 'Crew' });
  t.invite(adult('ana')); t.acceptInvite('ana');
  t.addGoal({ id: 'g1', title: 'Do a thing', target: 2 }, 'ana');
  t.addSpace({ id: 'hall', name: 'Hall' }, 'ana');
  assert.strictEqual(t.contribute('g1', 'outsider', 1).ok, false);
  assert.strictEqual(t.postToSpace('hall', 'outsider', 'hi').ok, false);
  assert.strictEqual(t.postToSpace('hall', 'ana', 'hello everyone').ok, true);
  assert.strictEqual(t.spaces.get('hall').posts.length, 1);
});

check('rivalry needs both teams, and either side can end it', () => {
  const a = new Team({ id: 'a', name: 'A' });
  const b = new Team({ id: 'b', name: 'B' });
  assert.strictEqual(a.scoreRivalry('b', 5).ok, false, 'proposed is not active');
  a.proposeRivalry('b');
  assert.strictEqual(b.acceptRivalry('a').ok, true);
  // B's own record is active; A activates its side by accepting too in this
  // rules layer (each team holds its own record of the shared contest).
  a.acceptRivalry('b');
  assert.strictEqual(a.scoreRivalry('b', 5).score, 5);
  assert.strictEqual(a.endRivalry('b').ok, true);
  assert.strictEqual(a.scoreRivalry('b', 1).ok, false);
});

check('team cannot rival itself; full team blocks new accepts', () => {
  const t = new Team({ id: 't1', name: 'Crew', maxMembers: 1 });
  t.invite(adult('ana')); t.acceptInvite('ana');
  assert.strictEqual(t.proposeRivalry('t1').ok, false);
  t.invite(adult('bo'), 'ana');
  assert.strictEqual(t.acceptInvite('bo').ok, false);
});

check('save and load round-trip keeps members, goals, spaces', () => {
  const t = new Team({ id: 't1', name: 'Crew' });
  t.invite(adult('ana')); t.acceptInvite('ana');
  t.addGoal({ id: 'g1', title: 'Do a thing', target: 2 }, 'ana');
  t.addSpace({ id: 'hall', name: 'Hall' }, 'ana');
  const back = Team.fromJSON(JSON.parse(JSON.stringify(t.toJSON())));
  assert.strictEqual(back.members.get('ana').role, 'leader');
  assert.strictEqual(back.goals[0].title, 'Do a thing');
  assert.strictEqual(back.spaces.get('hall').name, 'Hall');
});

console.log(`\nteam-community tests: ${passed} passed, 0 failed`);
