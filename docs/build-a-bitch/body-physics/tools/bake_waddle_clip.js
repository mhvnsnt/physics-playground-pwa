#!/usr/bin/env node
/* Bake the cleaned waddle solve to a THREE AnimationClip (+ camera sidecar).
 *
 * Stream D, OWNER-FIXES 2026-11-17. The waddle proof needs the CLEANED
 * solve (waddle.cleaned.json, W5/PR #203) as a clip the web harness can
 * play with BodyPhysics live — NOT another Node-rasterizer re-shoot
 * (Stream E owns that; this lane's proof is the WEB runtime).
 *
 *   node tools/bake_waddle_clip.js \
 *     --repo /path/to/physics-playground-pwa \
 *     --solve ~/workspace/_ceiling-100-20261116/build/w5-mocap-pipeline/out/waddle.cleaned.json \
 *     --glb examples/adri/Adri.glb \
 *     --out out/adri-waddle-20261117.animclip.json \
 *     --camera-out out/adri-waddle-20261117.camera.json
 *
 * Inputs (real sources, never invented):
 *   - the cleaned solve (188 frames, fps 29.97, frames with root[] +
 *     pelvis/chest/head LUF bases + limb directions),
 *   - the Adri GLB from the repo,
 *   - the repo's OWN pose solver
 *     docs/build-a-bitch/tools/performance-retarget/body-gait/src/pose5.js
 *     (+ glb.js / math3.js alongside it) — the solver that already
 *     retargets this exact solve onto this exact rig. This tool adds
 *     only the frame loop + the clip assembly; it does NOT re-implement
 *     the retarget (no hand-tooling, no second solver).
 *
 * Outputs:
 *   1. <out> — a THREE.AnimationClip JSON (AnimationClip.parse reads it
 *      in the harness): one QuaternionKeyframeTrack per bone the solver
 *      moved (captured by diffing local p/q against the rest pose, so
 *      the track list follows the solver version instead of a hardcoded
 *      bone list), times in seconds at the solve fps. The clip is named
 *      "adri-waddle-20261117" and is 188 frames @ 29.97 fps.
 *      NOTE on the brief's "GLB AnimationClip" wording: the clip DATA is
 *      this JSON — the native THREE clip format, loadable by the harness
 *      as-is. A GLB container adds nothing the harness needs (the clip
 *      binds to the Adri GLB by bone NAME); if a .glb file is wanted,
 *      wrap it with the repo's glb writer if one exists — the harness
 *      accepts the JSON directly, so no container step gates the proof.
 *   2. <camera-out> — per-frame {root, yaw, az}: root[] straight from
 *      the solve (the harness sets model.position per frame, exactly as
 *      pose2's wrap.p = f.root), yaw = unwrapped + 4-frame-smoothed
 *      pelvis yaw, az = yaw + PI - 0.62 (Stream E v1 camera spec,
 *      render_e.js L247-262). The harness camera uses az + radius 3.18 m
 *      + target [root.x, 0.92, root.z], so the proof camera IS Stream E's
 *      camera — same view, comparable numbers.
 *
 * Solver interface (VERIFIED against the repo copy 2026-11-17 via gh api:
 *   pose5.js exports createPose5(G, anim) -> { poseFrame, resimTo,
 *   warmUp, log, segLen, cam }; module.exports = { createPose5 }.
 *   glb.js exports loadGLB(path) -> G with G.byName (bone name -> node
 *   {p, q, s}) and G.wrap. If the solver shape changes, this tool throws
 *   naming the mismatch instead of guessing.
 *
 * The solve itself is the performance baseline: Stream E's measured
 * render (roll 9.9 deg, sway 6.89 cm, bounce 3.70 cm, glute lateral
 * total 9.08 cm) is what the layer must PRESERVE, not re-tune. This
 * tool changes no pose numbers — it only re-expresses them as a clip.
 */
'use strict';
const fs = require('fs');
const path = require('path');

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  if (i >= 0 && process.argv[i + 1]) return process.argv[i + 1];
  return def;
}

const REPO = arg('repo', path.resolve(__dirname, '..', '..', '..', '..'));
const SOLVE = arg('solve', null);
const GLB = arg('glb', 'examples/adri/Adri.glb');
const OUT = arg('out', null);
const CAMOUT = arg('camera-out', null);
if (!SOLVE || !OUT || !CAMOUT) {
  console.error('usage: node bake_waddle_clip.js --repo <repo> --solve <waddle.cleaned.json> --glb <Adri.glb> --out <clip.json> --camera-out <camera.json>');
  process.exit(2);
}

const solve = JSON.parse(fs.readFileSync(SOLVE, 'utf8'));
if (!solve.frames || !solve.frames.length) throw new Error('solve has no frames: ' + SOLVE);
const fps = solve.fps || 29.97;
const NF = solve.frames.length;
console.log(`solve: ${NF} frames @ ${fps} fps (f_cal ${solve.f_cal})`);

// ---- repo solver (pose5 lineage) + GLB loader. Paths are repo paths;
//      the requires below resolve them relative to --repo. ----
const gaitDir = path.join(REPO, 'docs', 'build-a-bitch', 'tools',
  'performance-retarget', 'body-gait', 'src');
function reqRepo(file) {
  const p = path.join(gaitDir, file);
  if (!fs.existsSync(p)) throw new Error('repo module missing: ' + p +
    ' (clone incomplete? check the repo tree first)');
  return require(p);
}
const glbMod = reqRepo('glb.js');
const poseMod = reqRepo('pose5.js');
if (typeof glbMod.loadGLB !== 'function')
  throw new Error('repo glb.js has no loadGLB() — refusing to guess the GLB API');
const createPose = poseMod.createPose5 || poseMod.createPose || null;
if (typeof createPose !== 'function')
  throw new Error('repo pose5.js exports neither createPose5 nor createPose — ' +
    'got: ' + Object.keys(poseMod).join(', ') +
    ' (confirm the solver entry point, do not guess)');

const glbPath = path.isAbsolute(GLB) ? GLB : path.join(REPO, GLB);
const G = glbMod.loadGLB(glbPath);
const pose = createPose(G, solve);
if (typeof pose.poseFrame !== 'function')
  throw new Error('pose solver has no poseFrame(i) — got: ' + Object.keys(pose).join(', '));

// ---- rest pose snapshot (local p/q per bone) ----
const restPQ = {};
for (const name of Object.keys(G.byName)) {
  const n = G.byName[name];
  if (n && n.p && n.q) restPQ[name] = { p: n.p.slice(), q: n.q.slice() };
}

// ---- camera sidecar: yaw from pelvis facing, unwrap + 4-frame smooth,
//      az = yaw + PI - 0.62 (Stream E v1 spec, render_e.js L247-262). ----
const yawRaw = solve.frames.map(f => Math.atan2(f.pelvis.F[0], f.pelvis.F[2]));
const yawUn = [yawRaw[0]];
for (let i = 1; i < yawRaw.length; i++) {
  let d = yawRaw[i] - yawRaw[i - 1];
  while (d > Math.PI) d -= 2 * Math.PI;
  while (d < -Math.PI) d += 2 * Math.PI;
  yawUn.push(yawUn[i - 1] + d);
}
const yawSm = yawUn.map((_, i) => {
  let s = 0, n = 0;
  for (let k = Math.max(0, i - 3); k <= i; k++) { s += yawUn[k]; n++; }
  return s / n;
});
const camera = {
  spec: 'Stream E v1 back-3/4 follow: az = smoothed pelvis yaw + PI - 0.62, radius 3.18 m, target [root.x, 0.92, root.z]',
  fps, frames: NF,
  yawSweepDeg: +((yawUn[yawUn.length - 1] - yawUn[0]) * 180 / Math.PI).toFixed(1),
  framesOut: solve.frames.map((f, i) => ({
    root: f.root.slice(),
    yaw: +yawSm[i].toFixed(6),
    az: +(yawSm[i] + Math.PI - 0.62).toFixed(6),
  })),
};
console.log('yaw sweep deg:', camera.yawSweepDeg, '(Stream E measured -187.1)');

// ---- frame loop: drive the solver, capture moved bones ----
const EPS = 1e-9;
const tracks = {}; // bone name -> {times:[], quats:[]}
const movedBones = new Set();
for (let i = 0; i < NF; i++) {
  pose.poseFrame(i);
  const t = i / fps;
  for (const name of Object.keys(restPQ)) {
    const n = G.byName[name];
    const r = restPQ[name];
    let moved = false;
    for (let k = 0; k < 4; k++) if (Math.abs(n.q[k] - r.q[k]) > EPS) { moved = true; break; }
    if (!moved) for (let k = 0; k < 3; k++) if (Math.abs(n.p[k] - r.p[k]) > EPS) { moved = true; break; }
    if (!moved) continue;
    movedBones.add(name);
    if (!tracks[name]) tracks[name] = { times: [], quats: [], pos: [], posMoved: false };
    tracks[name].times.push(t);
    tracks[name].quats.push(n.q[0], n.q[1], n.q[2], n.q[3]);
    tracks[name].pos.push(n.p[0], n.p[1], n.p[2]);
    for (let k = 0; k < 3; k++) if (Math.abs(n.p[k] - r.p[k]) > EPS) tracks[name].posMoved = true;
  }
  if (i % 30 === 0) console.log('baked frame', i + '/' + NF);
}

// ---- assemble the THREE.AnimationClip JSON ----
const clipTracks = [];
for (const name of Object.keys(tracks).sort()) {
  const tr = tracks[name];
  clipTracks.push({
    name: name + '.quaternion',
    type: 'quaternion',
    times: tr.times,
    values: tr.quats,
  });
  if (tr.posMoved) {
    clipTracks.push({
      name: name + '.position',
      type: 'vector',
      times: tr.times,
      values: tr.pos,
    });
  }
}
const clip = {
  name: 'adri-waddle-20261117',
  duration: (NF - 1) / fps,
  fps,
  tracks: clipTracks,
};

fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true });
fs.writeFileSync(OUT, JSON.stringify(clip));
fs.mkdirSync(path.dirname(path.resolve(CAMOUT)), { recursive: true });
fs.writeFileSync(CAMOUT, JSON.stringify(camera));
console.log(`wrote ${OUT} (${fs.statSync(OUT).size} bytes): ${clipTracks.length} tracks, ${movedBones.size} bones, ${NF} frames`);
console.log(`wrote ${CAMOUT} (${fs.statSync(CAMOUT).size} bytes): ${camera.framesOut.length} camera frames`);
console.log('bones moved:', [...movedBones].sort().join(', '));
if (pose.log) console.log('solver log frames:', pose.log.length);
