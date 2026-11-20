const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function makeElement(tag) {
  const el = {
    tagName: tag,
    children: [],
    attributes: {},
    style: {},
    classList: { add() {}, remove() {} },
    textContent: '',
    value: '',
    disabled: false,
    min: '',
    max: '',
    _handlers: {},
    appendChild(child) { this.children.push(child); return child; },
    addEventListener(type, fn) { this._handlers[type] = fn; },
    setAttribute(k, v) { this.attributes[k] = v; },
    getAttribute(k) { return this.attributes[k]; },
    querySelector() { return null; },
    removeChild(child) {
      const i = this.children.indexOf(child);
      if (i >= 0) this.children.splice(i, 1);
      return child;
    },
  };
  Object.defineProperty(el, 'firstChild', {
    get() { return this.children[0] || null; },
  });
  return el;
}

function loadLab() {
  const code = fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'lab-scaling-world.js'), 'utf8');
  const windowObj = { PhysicsLab: { labs: {} } };
  const sandbox = {
    window: windowObj,
    document: { createElement: (tag) => makeElement(tag) },
    console,
  };
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox);
  return windowObj.PhysicsLab;
}

function freshState() {
  return {};
}

function collectButtons(node, out) {
  if (!node || !node.children) return;
  if (node.tagName === 'button') out.push(node);
  for (const child of node.children) collectButtons(child, out);
}

describe('scaling world lab', () => {
  it('registers the lab with plain title and no pointer handling', () => {
    const Lab = loadLab();
    assert.equal(Lab.labs.scalingworld.title, 'Town & Quests');
    assert.equal(Lab.labs.scalingworld.onPointerDown(), false);
    assert.equal(typeof Lab.labs.scalingworld.buildControls, 'function');
  });

  it('undiscovered lot cannot be fast-travelled to, discovered lot can', () => {
    const Lab = loadLab();
    const L = Lab.ScalingWorldLogic;
    const state = freshState();
    assert.equal(L.canFastTravel(state, 'park'), false);
    assert.equal(L.fastTravel(state, 'park'), false);
    assert.equal(L.discoverLot(state, 'park'), true);
    assert.equal(L.canFastTravel(state, 'park'), true);
    assert.equal(L.fastTravel(state, 'park'), true);
    assert.equal(state.currentLot, 'park');
    assert.equal(L.discoverLot(state, 'not-a-place'), false);
  });

  it('quest stage advances in order and unlocks its reward label', () => {
    const Lab = loadLab();
    const L = Lab.ScalingWorldLogic;
    const state = freshState();
    assert.equal(L.unlockForQuest(state, 'welcome'), null);
    assert.equal(L.questAdvance(state, 'welcome'), 1);
    assert.equal(L.questAdvance(state, 'welcome'), 2);
    assert.equal(L.questAdvance(state, 'welcome'), 3);
    assert.equal(L.unlockForQuest(state, 'welcome'), 'Park Day outfit');
    assert.ok(state.unlocks.includes('Park Day outfit'));
    assert.equal(L.questAdvance(state, 'welcome'), 3);
    assert.equal(L.questAdvance(state, 'nope'), -1);
  });

  it('party add/remove and group activity', () => {
    const Lab = loadLab();
    const L = Lab.ScalingWorldLogic;
    const state = freshState();
    assert.equal(L.partyAdd(state, 'Alex'), true);
    const alone = L.groupActivity(state, 'dance');
    assert.equal(alone.ok, false);
    assert.equal(L.partyAdd(state, 'Sam'), true);
    const together = L.groupActivity(state, 'dance');
    assert.equal(together.ok, true);
    assert.equal(together.message, 'Everyone dances together.');
    assert.equal(L.partyRemove(state, 'Alex'), true);
    assert.deepEqual([...state.party], ['Sam']);
    assert.equal(L.partyRemove(state, 'Nobody'), false);
    assert.equal(L.partyRemove(state, 0), true);
    assert.deepEqual([...state.party], []);
  });

  it('attention rises when loud and cools over time', () => {
    const Lab = loadLab();
    const L = Lab.ScalingWorldLogic;
    assert.ok(L.attentionTick(20, 1, true) > 20);
    assert.ok(L.attentionTick(80, 1, false) < 80);
    assert.equal(L.attentionTick(95, 1, true), 100);
    assert.equal(L.attentionTick(5, 1, false), 0);
    assert.equal(L.attentionTick(50, 0, true), 50);
  });

  it('compass headings map correctly', () => {
    const Lab = loadLab();
    const L = Lab.ScalingWorldLogic;
    assert.equal(L.compassFor(0), 'N');
    assert.equal(L.compassFor(360), 'N');
    assert.equal(L.compassFor(45), 'NE');
    assert.equal(L.compassFor(90), 'E');
    assert.equal(L.compassFor(135), 'SE');
    assert.equal(L.compassFor(180), 'S');
    assert.equal(L.compassFor(225), 'SW');
    assert.equal(L.compassFor(270), 'W');
    assert.equal(L.compassFor(315), 'NW');
  });

  it('gps route goes from one place to another', () => {
    const Lab = loadLab();
    const L = Lab.ScalingWorldLogic;
    assert.deepEqual([...L.gpsRoute('home', 'park')], ['home', 'park']);
    assert.deepEqual([...L.gpsRoute('park', 'park')], ['park']);
    assert.deepEqual([...L.gpsRoute('home', 'nowhere')], []);
  });

  it('buildControls works with Lab.ui missing (plain DOM fallback)', () => {
    const Lab = loadLab();
    assert.equal(Lab.ui, undefined);
    const container = makeElement('div');
    Lab.labs.scalingworld.buildControls(container, {});
    assert.ok(container.children.length > 0);
    const buttons = [];
    collectButtons(container, buttons);
    assert.ok(buttons.length > 0, 'expected at least one button');
  });
});
