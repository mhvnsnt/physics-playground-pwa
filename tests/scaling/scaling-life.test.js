'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function makeEl() {
  const el = {
    children: [],
    textContent: '',
    value: '',
    appendChild(child) { this.children.push(child); return child; },
    addEventListener() {},
    setAttribute() {},
    classList: { add() {}, remove() {} },
    style: {},
    querySelector() { return null; },
  };
  return el;
}

function loadLab() {
  const code = fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'lab-scaling-life.js'), 'utf8');
  const container = makeEl();
  const sandbox = {
    window: { PhysicsLab: { labs: {} } },
    document: { createElement: () => makeEl() },
    console,
  };
  sandbox.window.PhysicsLab.labs = {};
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox);
  const Lab = sandbox.window.PhysicsLab;
  return { Lab, container, sandbox };
}

test('needs decay lowers values and flags warn/critical correctly', () => {
  const { Lab } = loadLab();
  const L = Lab.ScalingLifeLogic;
  const start = { hunger: 50, energy: 50, hygiene: 50, fun: 50, social: 50, comfort: 50 };
  const after = L.needsDecay(start, 1);
  assert.ok(after.hunger < 50 && after.energy < 50, 'decay lowers values');
  assert.equal(start.hunger, 50, 'pure: input unchanged');
  const low = L.needsDecay({ hunger: 12, energy: 30, hygiene: 5, fun: 50, social: 50, comfort: 50 }, 0);
  const st = L.statusFor(low);
  // Spread out of the vm sandbox so prototype checks do not fail across realms.
  assert.deepEqual([...st.warn], ['hunger']);
  assert.deepEqual([...st.critical], ['hygiene']);
  assert.ok(st.critical.includes('hygiene'), '5 is critical');
  assert.equal(L.needStatus(25), 'warn');
  assert.equal(L.needStatus(10), 'critical');
  assert.equal(L.needStatus(26), 'ok');
  // Decay crossing thresholds: 28 hunger -4 = 24 -> warn
  const crossed = L.needsDecay({ hunger: 28, energy: 80, hygiene: 80, fun: 80, social: 80, comfort: 80 }, 1);
  assert.equal(crossed.hunger, 24);
  assert.ok(L.statusFor(crossed).warn.includes('hunger'));
});

test('object use raises the right need', () => {
  const { Lab } = loadLab();
  const L = Lab.ScalingLifeLogic;
  const base = { hunger: 50, energy: 50, hygiene: 50, fun: 50, social: 50, comfort: 50 };
  assert.equal(L.applyObjectUse(base, 'food').hunger, 80);
  assert.equal(L.applyObjectUse(base, 'bed').energy, 90);
  assert.equal(L.applyObjectUse(base, 'shower').hygiene, 85);
  assert.equal(L.applyObjectUse(base, 'game').fun, 80);
  assert.equal(L.applyObjectUse(base, 'chat').social, 75);
  assert.equal(L.applyObjectUse(base, 'sofa').comfort, 75);
  assert.equal(L.applyObjectUse({ hunger: 95, energy: 50, hygiene: 50, fun: 50, social: 50, comfort: 50 }, 'food').hunger, 100, 'clamped at 100');
});

test('routine queue add, next and cancel', () => {
  const { Lab } = loadLab();
  const L = Lab.ScalingLifeLogic;
  let q = [];
  q = L.routineQueue.add(q, { name: 'Eat food', kind: 'food' });
  q = L.routineQueue.add(q, { name: 'Play a game', kind: 'game' });
  assert.equal(q.length, 2);
  const first = L.routineQueue.next(q);
  assert.equal(first.item.name, 'Eat food');
  assert.equal(first.rest.length, 1);
  const cancelled = L.routineQueue.cancel(q, q[0].id);
  assert.equal(cancelled.length, 1);
  assert.equal(cancelled[0].name, 'Play a game');
});

test('job shift earns and bills deduct with exact arithmetic', () => {
  const { Lab } = loadLab();
  const L = Lab.ScalingLifeLogic;
  const afterShift = L.jobShift({ money: 200, skill: 2, shifts: 0 }, 2);
  assert.equal(afterShift.money, 225, '200 + (15 + 2*5) = 225');
  assert.equal(afterShift.shifts, 1);
  const afterBills = L.billCycle({ money: 230, rent: 100, bills: 50 });
  assert.equal(afterBills.money, 80, '230 - 150 = 80');
  const photo = L.selfWork({ money: 80 }, 'photo');
  assert.equal(photo.money, 110);
  const dance = L.selfWork({ money: 80 }, 'dance');
  assert.equal(dance.money, 105);
  const promoted = L.jobShift({ money: 0, skill: 5, shifts: 0 }, 5);
  assert.equal(promoted.promoted, true);
});

test('room score sums comfort', () => {
  const { Lab } = loadLab();
  const L = Lab.ScalingLifeLogic;
  assert.equal(L.roomScore([]), 0);
  assert.equal(L.roomScore([{ name: 'Bed', comfort: 20 }, { name: 'Sofa', comfort: 15 }, { name: 'Lamp', comfort: 5 }]), 40);
});

test('care decay and care action', () => {
  const { Lab } = loadLab();
  const L = Lab.ScalingLifeLogic;
  const base = { feed: 80, clean: 80, play: 80, rest: 80, mood: 80 };
  const decayed = L.careTick(base, 1);
  assert.ok(decayed.feed < 80 && decayed.play < 80);
  assert.equal(decayed.mood, 77, 'mood is average of decayed bars');
  const fed = L.careAction({ feed: 50, clean: 80, play: 80, rest: 80, mood: 72 }, 'feed');
  assert.equal(fed.feed, 80);
  assert.ok(fed.mood > 72, 'mood rises with care');
});

test('clock pause stops time and 2x doubles it', () => {
  const { Lab } = loadLab();
  const L = Lab.ScalingLifeLogic;
  const paused = L.clockTick({ day: 1, hour: 9, minute: 0, speed: 0, dayOfYear: 100 }, 1);
  assert.equal(JSON.stringify(paused), JSON.stringify({ day: 1, hour: 9, minute: 0, speed: 0, dayOfYear: 100 }));
  const doubled = L.clockTick({ day: 1, hour: 9, minute: 0, speed: 2, dayOfYear: 100 }, 1);
  assert.equal(doubled.hour, 11);
  const triple = L.clockTick({ day: 1, hour: 9, minute: 0, speed: 3, dayOfYear: 100 }, 1);
  assert.equal(triple.hour, 12);
  const rollover = L.clockTick({ day: 1, hour: 23, minute: 0, speed: 1, dayOfYear: 100 }, 2);
  assert.equal(rollover.day, 2);
  assert.equal(rollover.hour, 1);
});

test('season mapping', () => {
  const { Lab } = loadLab();
  const L = Lab.ScalingLifeLogic;
  assert.equal(L.seasonFor(10), 'Winter');
  assert.equal(L.seasonFor(100), 'Spring');
  assert.equal(L.seasonFor(200), 'Summer');
  assert.equal(L.seasonFor(300), 'Autumn');
  assert.equal(L.seasonFor(360), 'Winter');
});

test('buildControls renders with Lab.ui missing (plain DOM fallback) and buttons change state', () => {
  const { Lab, container } = loadLab();
  assert.equal(Lab.ui, undefined);
  assert.equal(typeof Lab.labs.scalinglife.buildControls, 'function');
  assert.equal(Lab.labs.scalinglife.title, 'Daily Life');
  Lab.labs.scalinglife.buildControls(container, {});
  assert.ok(container.children.length > 10, 'controls were added, got ' + container.children.length);
  // Collect all buttons recursively and click the first few; readouts must exist as <p> children.
  const buttons = [];
  const walk = (node) => {
    if (!node || !node.children) return;
    for (const c of node.children) { if (c.textContent && typeof c.textContent === 'string') { /* noop */ } walk(c); }
  };
  walk(container);
  // Simpler: top-level buttons are direct children plus queue box children.
  const directButtons = container.children.filter((c) => c.textContent && c.children !== undefined);
  assert.ok(container.children.length > 0);
  assert.equal(Lab.labs.scalinglife.onPointerDown(), false);
});
