// Live physics wiring (2026-12-05): measured-profile auto-apply, live
// dials, VRM spring-bone mapping, MediaPipe pose adapter.
// The auto-apply test uses a REAL measured profile (Adri, measured
// 2026-12-05) and the REAL jiggle engine over a bone hierarchy built
// from her own chain names — no stub values.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const THREE = require('../vendor/three/three.min.js');
const JiggleEngine = require('../lab/core/jiggle-engine.js');
const MeasuredProfile = require('../lab/core/measured-profile.js');
const LiveDials = require('../lab/core/live-dials.js');
const VRMSpringBone = require('../lab/core/vrm-springbone.js');
const MediaPipePose = require('../lab/core/mediapipe-pose.js');

const adri = JSON.parse(readFileSync('content/profiles/adri.json', 'utf8'));

function bone(name, x, y, z) {
  const b = new THREE.Bone();
  b.name = name;
  b.position.set(x, y, z);
  return b;
}

/* Build a small rig carrying three of Adri's measured chains, using
 * her real chain bone names from the profile itself. */
function buildRig() {
  const root = new THREE.Group();
  const hips = bone('hips', 0, 1, 0);
  root.add(hips);
  const roots = Object.keys(adri.jiggle_measured.chains).slice(0, 3);
  for (const rootName of roots) {
    const names = adri.jiggle_measured.chains[rootName].bones;
    let parent = hips;
    names.forEach((n, i) => {
      const b = bone(n, 0.03 * (i + 1), -0.02 * i, 0);
      parent.add(b);
      parent = b;
    });
  }
  root.updateMatrixWorld(true);
  return { root, roots };
}

test('measured profile auto-apply: chains get measured stiff/damp, not defaults', () => {
  const { root, roots } = buildRig();
  const engine = JiggleEngine.create(THREE, root);
  assert.ok(engine.chains.length >= roots.length, `chains ${engine.chains.length}`);
  const before = engine.chains.map(c => c.measured);
  assert.ok(before.every(m => m === undefined || m === null), 'no measured values before apply');

  const report = MeasuredProfile.applyToEngine(engine, adri);
  assert.equal(report.summary, true, 'summary (jiggle) applied');
  assert.ok(report.chainsMeasured >= 1, `measured chains ${report.chainsMeasured}`);

  for (const rootName of roots) {
    const chain = engine.chains.find(c => c.bones[0].name === rootName);
    assert.ok(chain, `chain ${rootName} detected`);
    const want = adri.jiggle_measured.chains[rootName];
    assert.ok(chain.measured, `${rootName} has measured values`);
    assert.equal(chain.measured.stiff, want.stiff, `${rootName} stiff is hers`);
    assert.equal(chain.measured.damp, want.damp, `${rootName} damp is hers`);
    assert.equal(chain.measured.maxRad, want.max_rad, `${rootName} cap is hers`);
  }
  // Summary globals came from her profile, not the engine defaults.
  assert.equal(engine.params.stiffness, adri.jiggle.stiffness);
  assert.equal(engine.params.damping, adri.jiggle.damping);
  // And the engine still steps finite with measured values in.
  engine.step(1 / 60);
  for (const c of engine.chains) {
    for (const p of c.pts) assert.ok(Number.isFinite(p.p.x + p.p.y + p.p.z));
  }
});

test('unmeasured profile does not fake measured chains', () => {
  const { root } = buildRig();
  const engine = JiggleEngine.create(THREE, root);
  const report = MeasuredProfile.applyToEngine(engine, { jiggle: { stiffness: 42 } });
  assert.equal(report.chainsMeasured, 0);
  assert.equal(MeasuredProfile.isMeasured({ jiggle: {} }), false);
  assert.equal(MeasuredProfile.summaryText(adri).includes('chains'), true);
});

test('live dials reach the solver params', () => {
  const { root } = buildRig();
  const engine = JiggleEngine.create(THREE, root);
  const dials = LiveDials.create();
  LiveDials.set(dials, 'gravity', 0.25);
  LiveDials.set(dials, 'stiffness', 2);
  LiveDials.set(dials, 'mass', 1.5);
  LiveDials.set(dials, 'squish', 99); // clamps to 2.5
  const written = LiveDials.applyToEngine(engine, dials);
  assert.equal(engine.params.gravity, 0.25, 'gravity dial is on the engine');
  assert.equal(engine.dialScales.stiffness, 2);
  assert.equal(engine.dialScales.mass, 1.5);
  assert.equal(engine.dialScales.squish, 2.5, 'squish clamped to range');
  assert.deepEqual(written, { gravity: 0.25, stiffness: 2, mass: 1.5, squish: 2.5 });
  // Squish multiplies sizes but never past the engine size cap.
  for (const k in engine.effectiveSizes()) {
    assert.ok(engine.effectiveSizes()[k] <= 2.5, `${k} size capped`);
  }
  engine.step(1 / 60); // dialed engine still steps finite
  for (const c of engine.chains) for (const p of c.pts) assert.ok(Number.isFinite(p.p.y));
});

test('live dials clock: freeze, step-once, slow motion', () => {
  const dials = LiveDials.create({ frozen: true });
  assert.equal(LiveDials.stepDt(dials, 1 / 60), 0, 'frozen stops time');
  dials.stepOnce = true;
  assert.equal(LiveDials.stepDt(dials, 1 / 60), LiveDials.STEP_DT, 'step-once gives one fixed step');
  assert.equal(LiveDials.stepDt(dials, 1 / 60), 0, 'and freezes again');
  const slow = LiveDials.create({ timeScale: 0.25 });
  assert.equal(LiveDials.stepDt(slow, 0.04), 0.01, 'slow motion scales dt');
});

test('VRM spring-bone mapping round-trips her measured chains', () => {
  const vrm = VRMSpringBone.profileToVRM(adri);
  const springs = vrm.extensions.VRMC_springBone.springs;
  const n = Object.keys(adri.jiggle_measured.chains).length;
  assert.equal(springs.length, n, 'one spring per measured chain');
  // Pulled adapter rules (docs/game-pulls/measured-to-vrm-springbone.json):
  // stiffness direct carry, dragForce by the damping-ratio formula,
  // cap rides the VRMC_springBone_limit cone extension.
  const s0 = springs[0];
  const c0 = adri.jiggle_measured.chains[s0.name];
  assert.equal(s0.joints[0].stiffness, c0.stiff, 'stiffness is a direct carry');
  assert.ok(Math.abs(s0.joints[0].dragForce - c0.damp / (2 * Math.sqrt(c0.stiff))) < 1e-9, 'dragForce formula');
  if (c0.max_rad) {
    assert.equal(s0.joints[0].extensions.VRMC_springBone_limit.limit.cone.angle, c0.max_rad, 'cap on the limit extension');
  }
  const back = VRMSpringBone.vrmToOverrides(vrm);
  for (const rootName of Object.keys(adri.jiggle_measured.chains)) {
    const want = adri.jiggle_measured.chains[rootName];
    assert.ok(back[rootName], `${rootName} survives the round trip`);
    assert.ok(Math.abs(back[rootName].stiff - want.stiff) < 0.01, `${rootName} stiff ${back[rootName].stiff} vs ${want.stiff}`);
    assert.ok(Math.abs(back[rootName].damp - want.damp) < 0.05, `${rootName} damp`);
    if (want.max_rad) assert.ok(Math.abs(back[rootName].maxRad - want.max_rad) < 1e-9, `${rootName} cap`);
  }
  // Colliders: XPBD capsules become VRMC capsule colliders.
  const withCol = VRMSpringBone.profileToVRM(adri, { capsules: [{ node: 'hips', offset: [0, 0, 0], radius: 0.14, tail: [0, 0.2, 0] }] });
  const col = withCol.extensions.VRMC_springBone.colliders[0];
  assert.equal(col.shape.capsule.radius, 0.14);
  assert.deepEqual(col.shape.capsule.tail, [0, 0.2, 0]);
});

test('MediaPipe adapter lands in canonical joint space', () => {
  const lm = [];
  for (let i = 0; i < 33; i++) lm.push({ x: 0.5, y: 0.5, z: 0 });
  lm[0] = { x: 0.5, y: 0.1, z: 0 };            // nose, high in image = low y
  lm[11] = { x: 0.4, y: 0.3, z: 0 }; lm[12] = { x: 0.6, y: 0.3, z: 0 };
  lm[23] = { x: 0.45, y: 0.6, z: 0 }; lm[24] = { x: 0.55, y: 0.6, z: 0 };
  const pose = MediaPipePose.frameFromLandmarks(lm);
  assert.ok(pose, 'frame built');
  assert.ok(pose.joints.head[1] > pose.joints.hips[1], 'head above hips after y-flip');
  assert.equal(pose.joints.hips[1], -0.6, 'hips y is negated MediaPipe y');
  const seg = pose.bones.find(b => b.from === 'hips' && b.to === 'spine');
  assert.ok(seg && Math.abs(Math.hypot(...seg.dir) - 1) < 1e-6, 'bone dirs are unit');
  assert.equal(MediaPipePose.frameFromLandmarks([lm[0]]), null, 'short input rejected');
});
