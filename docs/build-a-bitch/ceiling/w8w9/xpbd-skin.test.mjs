// xpbd-skin.test.mjs — Node tests for the W9 skin projection.
// Synthetic Adri-scale case: a torso skin patch + an arm capsule driven
// INTO it (the defect-3 situation: arm clips through body). Acceptance:
// skin is pushed out (max penetration < 0.2 mm), parts TOUCH and slide
// instead of phasing through; link-pair filtering works (filtered pairs
// never generate a contact).
// Run: node xpbd-skin.test.mjs
import { buildSkinWorld, CapsuleCollider, attachCapsules, vertexBallRadii, neighbourPairs } from './xpbd-skin.mjs';

let failures = 0;
function check(name, cond, detail = '') {
  console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${detail ? ' — ' + detail : ''}`);
  if (!cond) failures++;
}

// Torso patch: 11x11 verts, 10 mm spacing (100x100 mm), in the z=0 plane.
function makePatch() {
  const N = 11, sp = 0.01;
  const pos = new Float32Array(N * N * 3);
  const tris = [];
  for (let iy = 0; iy < N; iy++) for (let ix = 0; ix < N; ix++) {
    const i = iy * N + ix;
    pos[i * 3] = (ix - 5) * sp; pos[i * 3 + 1] = (iy - 5) * sp; pos[i * 3 + 2] = 0;
  }
  for (let iy = 0; iy < N - 1; iy++) for (let ix = 0; ix < N - 1; ix++) {
    const a = iy * N + ix, b = a + 1, c = a + N, d = c + 1;
    tris.push([a, b, d], [a, d, c]);
  }
  return { pos, tris };
}
function capsulePen(world, col) {
  // Deepest penetration of any skin particle into the capsule (m, <=0 = clear).
  let worst = -Infinity;
  const abx = col.b[0] - col.a[0], aby = col.b[1] - col.a[1], abz = col.b[2] - col.a[2];
  const ab2 = abx * abx + aby * aby + abz * abz || 1e-12;
  for (let i = 0; i < world.n; i++) {
    const px = world.pos[i * 3], py = world.pos[i * 3 + 1], pz = world.pos[i * 3 + 2];
    let t = ((px - col.a[0]) * abx + (py - col.a[1]) * aby + (pz - col.a[2]) * abz) / ab2;
    t = Math.max(0, Math.min(1, t));
    const qx = col.a[0] + abx * t, qy = col.a[1] + aby * t, qz = col.a[2] + abz * t;
    const d = Math.hypot(px - qx, py - qy, pz - qz);
    const pen = col.r + world.radius[i] - d;
    if (pen > worst) worst = pen;
  }
  return worst;
}

// --- Test 1: arm capsule presses 30 mm into the torso patch ----------------
{
  const { pos, tris } = makePatch();
  const skin = buildSkinWorld(pos, tris, { edgeStiffness: 0.6, anchorStiffness: 0.02 });
  const col = new CapsuleCollider([-0.06, 0, -0.03], [0.06, 0, -0.03], 0.03, 0.0, 'uarmL');
  attachCapsules(skin, [col]);
  const { world } = skin;
  // Press the capsule from z=-30 mm (clear) to z=+12 mm (42 mm press, 30 mm
  // past first touch) over 60 frames, then hold 30 frames.
  for (let f = 0; f < 90; f++) {
    const z = f < 60 ? -0.03 + (0.042 * f) / 60 : 0.012;
    col.update([-0.06, 0, z], [0.06, 0, z]);
    world.step(1 / 60, 8, 1);
  }
  const pen = capsulePen(world, col);
  // Skin deflection: centre verts should be pushed +Z (out of the way) by ~the press.
  const centre = world.pos[60 * 3 + 2];
  check('W9 acceptance: arm touches torso instead of phasing through (max penetration < 0.2 mm)',
    pen < 0.0002, `deepest penetration ${(pen * 1000).toFixed(2)} mm`);
  check('W9 response: torso skin deflects under the arm (> 8 mm at centre)',
    centre > 0.008, `centre z ${(centre * 1000).toFixed(1)} mm`);
  check('W9 response: capsule made contact (solver saw contacts)', col.contacts > 0, `${col.contacts} contacts on last solve`);
}

// --- Test 2: friction — mu=0 slides under the capsule, mu=0.8 drags skin ---
function dragRun(mu) {
  const { pos, tris } = makePatch();
  const skin = buildSkinWorld(pos, tris, { edgeStiffness: 0.6, anchorStiffness: 0.02 });
  const col = new CapsuleCollider([-0.06, 0, 0.012], [0.06, 0, 0.012], 0.03, mu, 'uarmL');
  attachCapsules(skin, [col]);
  const { world } = skin;
  // Hold the press, slide the capsule +X by 20 mm over 60 frames.
  for (let f = 0; f < 60; f++) {
    const x = 0.02 * (f / 60);
    col.update([-0.06 + x, 0, 0.012], [0.06 + x, 0, 0.012]);
    world.step(1 / 60, 8, 1);
  }
  return world.pos[60 * 3]; // centre vert X displacement
}
{
  const xFree = dragRun(0.0);
  const xGrip = dragRun(0.8);
  check('W9 friction mu=0: skin is NOT dragged by the sliding arm (< 2 mm)', Math.abs(xFree) < 0.002, `centre X ${(xFree * 1000).toFixed(2)} mm`);
  check('W9 friction mu=0.8: skin IS dragged by the arm (> 5 mm)', Math.abs(xGrip) > 0.005, `centre X ${(xGrip * 1000).toFixed(2)} mm`);
}

// --- Test 3: link-pair filtering — filtered pairs never collide -------------
{
  const { pos, tris } = makePatch();
  const skin = buildSkinWorld(pos, tris, { edgeStiffness: 0.6, anchorStiffness: 0.02 });
  const col = new CapsuleCollider([-0.06, 0, 0.012], [0.06, 0, 0.012], 0.03, 0.0, 'farmL');
  // All skin particles are zone 'uarmL'; the filter says uarmL:farmL never collides.
  const zones = new Array(skin.world.n).fill('uarmL');
  attachCapsules(skin, [col], zones, new Set(['farmL:uarmL']));
  const { world } = skin;
  for (let f = 0; f < 30; f++) world.step(1 / 60, 8, 1);
  const pen = capsulePen(world, col);
  check('W9 filtering: filtered pair (uarmL:farmL) generates NO contact (skin stays intersecting)',
    pen > 0.005, `penetration still ${(pen * 1000).toFixed(1)} mm (filter held, by design)`);
}

// --- Test 4: vertex-ball radii + neighbour exclusion sanity ----------------
{
  const { pos, tris } = makePatch();
  const r = vertexBallRadii(pos, tris, 0.5);
  const mean = r.reduce((a, b) => a + b, 0) / r.length;
  check('Vertex-ball radii: mean ~= 0.5 * 10 mm edge length', Math.abs(mean - 0.005) < 0.001, `mean ${(mean * 1000).toFixed(2)} mm`);
  const nb = neighbourPairs(tris);
  check('Neighbour exclusion: 1-ring pairs recorded (non-empty)', nb.size > 100, `${nb.size} pairs`);
}

console.log(failures === 0 ? '\nALL SKIN TESTS PASSED' : `\n${failures} SKIN TEST(S) FAILED`);
process.exit(failures === 0 ? 0 : 1);
