/* Physics Playground — LAB: Mocap Lab.
 * The owner's flip mocap (MediaPipe Pose -> BVH, ~/mocap-flip study) wired
 * into the Lab: the clip plays on any loaded character through the shared
 * HumanoidCore canonical map, with playback controls, event markers
 * (takeoff f222 / inversion f247 / landing f288 / settle f339) and the two
 * measured spring-fit presets (v1 landmark fit, v2 surface fit) applied to
 * the Jiggle Bones lab through its own applyProfile() entry point.
 * BVH: 19 joints, 513 frames @ 30 fps, centimetres, ZXY eulers (degrees) —
 * see content/mocap/. The parser/poser core is THREE-agnostic (THREE is
 * passed in) and exported as window.MocapCore / module.exports for tests. */
(function () {
'use strict';

/* ================= MocapCore: BVH parse + pose ================= */
function parseBVH(text) {
  var halves = text.split(/\bMOTION\b/);
  if (halves.length < 2) throw new Error('BVH: no MOTION section');
  var tokens = halves[0].replace(/([{}])/g, ' $1 ').split(/\s+/).filter(Boolean);
  var joints = [];       // {name, parent, offset:[x,y,z], channels:[names], chanStart}
  var chanTotal = 0;
  var pos = 0;
  function peek() { return tokens[pos]; }
  function next() { return tokens[pos++]; }
  function parseJoint(parent) {
    var kind = next();                       // ROOT | JOINT
    var name = next();
    var idx = joints.length;
    var joint = { name: name, parent: parent, offset: [0, 0, 0], channels: [], chanStart: -1, endSite: null };
    joints.push(joint);
    if (next() !== '{') throw new Error('BVH: expected { after ' + name);
    while (pos < tokens.length) {
      var t = peek();
      if (t === '}') { next(); break; }
      if (t === 'OFFSET') {
        next();
        joint.offset = [parseFloat(next()), parseFloat(next()), parseFloat(next())];
      } else if (t === 'CHANNELS') {
        next();
        var n = parseInt(next(), 10);
        joint.chanStart = chanTotal;
        for (var i = 0; i < n; i++) joint.channels.push(next());
        chanTotal += n;
      } else if (t === 'ROOT' || t === 'JOINT') {
        parseJoint(idx);
      } else if (t === 'End') {
        next();                              // End
        next();                              // Site
        if (next() !== '{') throw new Error('BVH: expected { after End Site');
        if (next() !== 'OFFSET') throw new Error('BVH: expected OFFSET in End Site');
        joint.endSite = [parseFloat(next()), parseFloat(next()), parseFloat(next())];
        if (next() !== '}') throw new Error('BVH: expected } for End Site');
      } else {
        throw new Error('BVH: unexpected token ' + t);
      }
    }
    return idx;
  }
  while (pos < tokens.length) {
    if (peek() === 'ROOT') parseJoint(-1);
    else next();
  }
  var mlines = halves[1].split(/\r?\n/);
  var frames = 0, frameTime = 1 / 30;
  var dataLines = [];
  mlines.forEach(function (ln) {
    var s = ln.trim();
    if (/^Frames:/.test(s)) frames = parseInt(s.split(':')[1], 10);
    else if (/^Frame Time:/.test(s)) frameTime = parseFloat(s.split(':')[1]);
    else if (s) dataLines.push(s);
  });
  var motion = new Float32Array(frames * chanTotal);
  for (var f = 0; f < frames; f++) {
    var vals = (dataLines[f] || '').split(/\s+/).filter(Boolean);
    for (var c = 0; c < chanTotal; c++) motion[f * chanTotal + c] = parseFloat(vals[c] || 0);
  }
  return { joints: joints, channels: chanTotal, frames: frames, frameTime: frameTime, motion: motion };
}

/* channel helpers */
function chanIndex(parsed, joint, suffix) {
  for (var i = 0; i < joint.channels.length; i++) if (joint.channels[i] === suffix) return joint.chanStart + i;
  return -1;
}
function rotOrder(joint) {
  var o = '';
  joint.channels.forEach(function (ch) { if (/rotation$/.test(ch)) o += ch.charAt(0).toUpperCase(); });
  return o || 'XYZ';
}

/* Build a THREE bone tree (offsets converted cm -> m). */
function buildSkeleton(THREE, parsed) {
  var bones = [];
  var holder = new THREE.Object3D();
  holder.name = 'BVHHolder';
  parsed.joints.forEach(function (j, i) {
    var b = new THREE.Bone();
    b.name = j.name;
    b.position.set(j.offset[0] / 100, j.offset[1] / 100, j.offset[2] / 100);
    bones.push(b);
  });
  parsed.joints.forEach(function (j, i) {
    if (j.parent >= 0) bones[j.parent].add(bones[i]);
    else holder.add(bones[i]);
  });
  var byName = {};
  bones.forEach(function (b) { byName[b.name] = b; });
  return { holder: holder, bones: bones, byName: byName, root: bones[0] };
}

var D2R = Math.PI / 180;
/* Pose the skeleton at a frame (nearest frame index, clamped). */
function poseSkeleton(THREE, parsed, skel, frame) {
  var f = Math.max(0, Math.min(parsed.frames - 1, Math.round(frame)));
  var base = f * parsed.channels, m = parsed.motion;
  parsed.joints.forEach(function (j, i) {
    var bone = skel.bones[i];
    var xi = chanIndex(parsed, j, 'Xposition'), yi = chanIndex(parsed, j, 'Yposition'), zi = chanIndex(parsed, j, 'Zposition');
    if (xi >= 0) bone.position.set(m[base + xi] / 100, m[base + yi] / 100, m[base + zi] / 100);
    var xr = chanIndex(parsed, j, 'Xrotation'), yr = chanIndex(parsed, j, 'Yrotation'), zr = chanIndex(parsed, j, 'Zrotation');
    if (xr >= 0 || yr >= 0 || zr >= 0) {
      bone.rotation.set(
        xr >= 0 ? m[base + xr] * D2R : 0,
        yr >= 0 ? m[base + yr] * D2R : 0,
        zr >= 0 ? m[base + zr] * D2R : 0,
        rotOrder(j)
      );
    }
  });
  skel.holder.updateMatrixWorld(true);
}

/* BVH joint -> HumanoidCore canonical bone (the BVH joint named X carries
 * the orientation of the segment X -> child, so LeftShoulder drives the
 * model's upper arm, LeftElbow its forearm, LeftWrist its hand). */
var JOINT2CANON = {
  Hips: 'hips', Spine: 'spine', Chest: 'chest', Neck: 'neck', Head: 'head',
  LeftShoulder: 'leftUpperArm', LeftElbow: 'leftLowerArm', LeftWrist: 'leftHand',
  RightShoulder: 'rightUpperArm', RightElbow: 'rightLowerArm', RightWrist: 'rightHand',
  LeftUpLeg: 'leftUpperLeg', LeftLeg: 'leftLowerLeg', LeftFoot: 'leftFoot', LeftToeBase: 'leftToes',
  RightUpLeg: 'rightUpperLeg', RightLeg: 'rightLowerLeg', RightFoot: 'rightFoot', RightToeBase: 'rightToes'
};

var MocapCore = { parseBVH: parseBVH, buildSkeleton: buildSkeleton, poseSkeleton: poseSkeleton, JOINT2CANON: JOINT2CANON };
if (typeof module === 'object' && module.exports) module.exports = MocapCore;
if (typeof window !== 'undefined') window.MocapCore = MocapCore;
if (typeof window === 'undefined' || !window.PhysicsLab || !window.HumanoidCore) return;

var Lab = window.PhysicsLab;
var HC = window.HumanoidCore;
var UI = Lab.ui;

var BVH_URL = 'content/mocap/flip.bvh';
var EVENTS_URL = 'content/mocap/events.json';
var FIT_URLS = { v1: 'content/mocap/spring-fit-v1.json', v2: 'content/mocap/spring-fit-v2.json' };

var assetsPromise = null;
function loadAssets() {
  if (!assetsPromise) {
    assetsPromise = Promise.all([
      fetch(BVH_URL).then(function (r) { return r.text(); }),
      fetch(EVENTS_URL).then(function (r) { return r.json(); }),
      fetch(FIT_URLS.v1).then(function (r) { return r.json(); }),
      fetch(FIT_URLS.v2).then(function (r) { return r.json(); })
    ]).then(function (a) {
      return { parsed: MocapCore.parseBVH(a[0]), events: a[1], fits: { v1: a[2], v2: a[3] } };
    });
  }
  return assetsPromise;
}

/* ---------- retarget session ---------- */
var S = null;   // session state, rebuilt on enter()
function newSession(THREE, ctx, assets) {
  var s = {
    THREE: THREE, ctx: ctx, assets: assets,
    skel: MocapCore.buildSkeleton(THREE, assets.parsed),
    frame: 0, playing: false, speed: 1, loop: true,
    preset: null, overlay: false,
    mapped: [],          // {bvh: Bone, bone: Bone, bvhRest: Quaternion, modRest: Quaternion, depth}
    bvhRoot0: new THREE.Vector3(), rootScale: 1,
    basePos: ctx.model && ctx.model.userData.basePos ? ctx.model.userData.basePos.clone() : new THREE.Vector3(),
    overlayLines: null, ui: {}
  };
  /* BVH rest (frame 0) world quats + root pos */
  MocapCore.poseSkeleton(THREE, assets.parsed, s.skel, 0);
  var bvhRest = {};
  s.skel.bones.forEach(function (b) { bvhRest[b.name] = b.getWorldQuaternion(new THREE.Quaternion()); });
  s.skel.root.getWorldPosition(s.bvhRoot0);
  /* model mapping */
  if (ctx.model) {
    ctx.model.updateMatrixWorld(true);
    var humanoid = HC.resolve(ctx.model);
    var hipsBone = humanoid.hips || null;
    var modelHipsY = hipsBone ? hipsBone.getWorldPosition(new THREE.Vector3()).y : 1;
    var bvhHipsY = Math.max(0.2, s.bvhRoot0.y);
    s.rootScale = modelHipsY / bvhHipsY;
    s.skipped = [];
    /* Convention guard — FEET/TOES ONLY. World-delta retargeting maps
     * rotation *changes*, so limb rest directions legitimately differ
     * (clip starts arms-down, models rest in A/T-pose) and must not be
     * compared. Feet are the exception: legs hang in both rests, so a
     * foot whose rest direction (in hips space) disagrees with the
     * mocap foot is using a flipped axis convention (classic BlenRig)
     * and would fold the mesh — leave it to follow its parent. */
    var FOOT = { leftFoot: 1, rightFoot: 1, leftToes: 1, rightToes: 1 };
    var bvhHipsInv = s.skel.byName.Hips.getWorldQuaternion(new THREE.Quaternion()).invert();
    var modHipsInv = hipsBone ? hipsBone.getWorldQuaternion(new THREE.Quaternion()).invert() : null;
    Object.keys(MocapCore.JOINT2CANON).forEach(function (jn) {
      var canon = MocapCore.JOINT2CANON[jn];
      var mb = humanoid[canon], bb = s.skel.byName[jn];
      if (!mb || !bb) return;
      if (FOOT[canon] && modHipsInv) {
        var bd = restDir(THREE, assets.parsed, jn, bb), md = boneDir(THREE, mb);
        if (bd && md) {
          bd = bd.applyQuaternion(bvhHipsInv); md = md.applyQuaternion(modHipsInv);
          if (bd.angleTo(md) > 0.96) { s.skipped.push(canon); return; }
        }
      }
      var depth = 0; for (var p = mb; p; p = p.parent) depth++;
      s.mapped.push({
        joint: jn, canon: canon, bvh: bb, bone: mb,
        bvhRest: bvhRest[jn], modRest: mb.getWorldQuaternion(new THREE.Quaternion()),
        depth: depth
      });
    });
    s.mapped.sort(function (a, b) { return a.depth - b.depth; });
  }
  return s;
}

/* Rest direction of a BVH joint: toward its primary child (the child the
 * exporter used for the segment), or its local +Y for end joints. */
function restDir(THREE, parsed, jointName, bone) {
  var j = null;
  parsed.joints.forEach(function (jj) { if (jj.name === jointName) j = jj; });
  if (!j) return null;
  var a = bone.getWorldPosition(new THREE.Vector3());
  var child = null;
  bone.children.forEach(function (c) { if (c.isBone && !child) child = c; });
  if (child) {
    var b = child.getWorldPosition(new THREE.Vector3());
    return b.sub(a).normalize();
  }
  if (j.endSite) {
    var e = new THREE.Vector3(j.endSite[0] / 100, j.endSite[1] / 100, j.endSite[2] / 100)
      .applyQuaternion(bone.getWorldQuaternion(new THREE.Quaternion()));
    return e.normalize();
  }
  return null;
}
/* Rest direction of a model bone: toward its first bone child, else its
 * world +Y axis (three.js bones point +Y toward their children). */
function boneDir(THREE, bone) {
  var a = bone.getWorldPosition(new THREE.Vector3());
  var child = null;
  bone.children.forEach(function (c) { if (c.isBone && !child) child = c; });
  if (child) {
    var b = child.getWorldPosition(new THREE.Vector3());
    if (b.distanceToSquared(a) > 1e-10) return b.sub(a).normalize();
  }
  return new THREE.Vector3(0, 1, 0).applyQuaternion(bone.getWorldQuaternion(new THREE.Quaternion())).normalize();
}

var _q0 = null, _q1 = null, _q2 = null, _v0 = null;
function applyFrame(s, frame) {
  var THREE = s.THREE;
  if (!_q0) { _q0 = new THREE.Quaternion(); _q1 = new THREE.Quaternion(); _q2 = new THREE.Quaternion(); _v0 = new THREE.Vector3(); }
  MocapCore.poseSkeleton(THREE, s.assets.parsed, s.skel, frame);
  /* bone rotations via world-space deltas from each skeleton's rest pose */
  for (var i = 0; i < s.mapped.length; i++) {
    var mp = s.mapped[i];
    mp.bvh.getWorldQuaternion(_q0);                    // BVH world now
    _q1.copy(_q0).multiply(_q2.copy(mp.bvhRest).invert());  // world delta
    _q0.copy(_q1).multiply(mp.modRest);                // desired model world
    mp.bone.parent.updateWorldMatrix(true, false);
    mp.bone.parent.getWorldQuaternion(_q1);
    mp.bone.quaternion.copy(_q1.invert()).multiply(_q0);
  }
  /* root translation: BVH root delta, scaled to the model's hips height */
  if (s.ctx.model) {
    s.skel.root.getWorldPosition(_v0);
    s.ctx.model.position.set(
      s.basePos.x + (_v0.x - s.bvhRoot0.x) * s.rootScale,
      s.basePos.y + (_v0.y - s.bvhRoot0.y) * s.rootScale,
      s.basePos.z + (_v0.z - s.bvhRoot0.z) * s.rootScale
    );
    s.ctx.model.updateMatrixWorld(true);
  }
  if (s.overlayLines) updateOverlay(s);
}

/* ---------- skeleton overlay (parser proof, independent of retarget) ---------- */
function buildOverlay(s) {
  var THREE = s.THREE;
  var pairs = 0;
  s.assets.parsed.joints.forEach(function (j) { if (j.parent >= 0) pairs++; });
  var geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pairs * 2 * 3), 3));
  var lines = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0x58a6ff }));
  lines.frustumCulled = false;
  /* stand the skeleton on the floor beside the model: the BVH is
   * hip-centred, so lift it by its lowest rest point */
  var minY = Infinity, p0 = new THREE.Vector3();
  s.skel.bones.forEach(function (b) { b.getWorldPosition(p0); if (p0.y < minY) minY = p0.y; });
  lines.position.set(1.05, -minY, 0.45);
  s.ctx.scene.add(lines);
  s.overlayLines = lines;
  updateOverlay(s);
}
function updateOverlay(s) {
  if (!s.overlayLines) return;
  var pos = s.overlayLines.geometry.attributes.position.array;
  var k = 0, p = new s.THREE.Vector3();
  s.assets.parsed.joints.forEach(function (j, i) {
    if (j.parent < 0) return;
    s.skel.bones[j.parent].getWorldPosition(p);
    pos[k++] = p.x; pos[k++] = p.y; pos[k++] = p.z;
    s.skel.bones[i].getWorldPosition(p);
    pos[k++] = p.x; pos[k++] = p.y; pos[k++] = p.z;
  });
  s.overlayLines.geometry.attributes.position.needsUpdate = true;
}
function dropOverlay(s) {
  if (s.overlayLines) { s.ctx.scene.remove(s.overlayLines); s.overlayLines.geometry.dispose(); s.overlayLines = null; }
}

/* ---------- spring-fit presets -> Jiggle Bones lab ---------- */
function applyPreset(s, which) {
  var fit = s.assets.fits[which];
  if (!fit || !Lab.labs.jiggle || !Lab.labs.jiggle.applyProfile) return false;
  Lab.labs.jiggle.applyProfile({ jiggle: {
    stiffness: fit.params.stiffness, damping: fit.params.damping,
    gravity: fit.params.gravity, sizes: fit.sizes
  } });
  s.preset = which;
  if (s.ui.fitNote) s.ui.fitNote.textContent = fitNote(which, fit);
  return true;
}
function fitNote(which, fit) {
  var per = fit.perRegion || {};
  var parts = ['stiffness ' + fit.params.stiffness + ' · damping ' + fit.params.damping +
    ' · breast ' + fit.sizes.breast + ' · butt ' + fit.sizes.butt + ' · thigh ' + fit.sizes.thigh];
  if (per.thigh_left) parts.push('thigh L ' + per.thigh_left.size + ' / R ' + per.thigh_right.size + ' (v2 surface fit)');
  if (which === 'v2') parts.push('breast 1.86 is an upper bound (includes recovery swing)');
  if (which === 'v1') parts.push('v1: landmark fit, validated in-lab (sim 2.57 Hz / ζ 0.069 vs measured 3.33 Hz / ζ 0.054)');
  return parts.join(' · ');
}

/* ---------- the lab ---------- */
var lab = {
  title: 'Mocap Lab',
  hint: '<b>Play</b> runs the flip on your character · jump to <b>takeoff / inversion / landing</b> · spring presets feed the <b>Jiggle Bones</b> lab.',
  enter: function (ctx) {
    var THREE = ctx.THREE;
    if (!ctx.model) { ctx.toast('Load a model first'); return; }
    loadAssets().then(function (assets) {
      if (!Lab.labs.mocap._active) return;
      S = newSession(THREE, ctx, assets);
      ctx.scene.add(S.skel.holder);
      S.skel.holder.visible = false;
      applyFrame(S, 0);
      buildUI(S);
      ctx.toast('Mocap: ' + assets.parsed.frames + ' frames · ' + S.mapped.length + ' bones mapped');
    }).catch(function () { ctx.toast('Mocap data failed to load'); });
  },
  exit: function () {
    lab._active = false;
    if (S) {
      dropOverlay(S);
      if (S.ctx.scene && S.skel) S.ctx.scene.remove(S.skel.holder);
      S = null;
    }
    if (Lab.restoreModel) Lab.restoreModel();
  },
  buildControls: function (el) {
    el.innerHTML = '';
    UI.note(el, 'Loading mocap data…');
    lab._controlsEl = el;
  },
  update: function (dt) {
    if (!S || !S.playing) return;
    S.frame += dt * (1 / S.assets.parsed.frameTime) * S.speed;
    var max = S.assets.parsed.frames - 1;
    if (S.frame > max) {
      if (S.loop) S.frame = 0;
      else { S.frame = max; S.playing = false; syncPlayUI(S); }
    }
    applyFrame(S, S.frame);
    syncFrameUI(S);
  }
};
lab._active = false;
var _baseEnter = lab.enter;
lab.enter = function (ctx) { lab._active = true; _baseEnter(ctx); };

function buildUI(s) {
  var el = lab._controlsEl;
  if (!el) return;
  el.innerHTML = '';
  var ui = s.ui;
  var parsed = s.assets.parsed, ev = s.assets.events;
  UI.note(el, 'Flip mocap: ' + parsed.frames + ' frames @ ' + Math.round(1 / parsed.frameTime) + ' fps · ' +
    parsed.joints.length + ' joints · ' + s.mapped.length + ' bones retargeted onto ' +
    (s.ctx.modelEntry ? s.ctx.modelEntry.name : 'the model') + '. The clip is hip-centred (the export carries rotation, no root travel), so she flips in place. Drag the timeline or jump to an event.' +
    (s.skipped && s.skipped.length ? ' Left undriven (rest-axis convention differs from the mocap rig; they follow their parent): ' + s.skipped.join(', ') + '.' : ''));

  var r1 = UI.row(el);
  ui.playBtn = UI.button(r1, '▶ Play', function () {
    s.playing = !s.playing;
    syncPlayUI(s);
  });
  UI.button(r1, 'Restart', function () { s.frame = 0; applyFrame(s, 0); syncFrameUI(s); });

  ui.frameSlider = UI.slider(el, 'Frame', 0, parsed.frames - 1, 1, 0, function (v) {
    s.playing = false; syncPlayUI(s);
    s.frame = v; applyFrame(s, v);
    if (ui.frameVal) ui.frameVal.textContent = frameLabel(s);
  });
  ui.frameVal = UI.note(el, frameLabel(s));

  var r2 = UI.row(el);
  [['Takeoff', ev.takeoff_frame], ['Inversion', ev.inversion_frame], ['Landing', ev.landing_frame], ['Settle', ev.settle_frame]].forEach(function (mk) {
    UI.button(r2, mk[0] + ' f' + mk[1], function () {
      s.playing = false; syncPlayUI(s);
      s.frame = mk[1]; applyFrame(s, mk[1]); syncFrameUI(s);
    });
  });

  UI.slider(el, 'Speed', 0.1, 2, 0.05, 1, function (v) { s.speed = v; });
  var r3 = UI.row(el);
  UI.button(r3, 'Loop: on', function (on, b) { s.loop = on; b.textContent = on ? 'Loop: on' : 'Loop: off'; }, true)
    .setAttribute('aria-pressed', 'true');
  UI.button(r3, 'BVH skeleton: off', function (on, b) {
    s.overlay = on;
    b.textContent = on ? 'BVH skeleton: on' : 'BVH skeleton: off';
    if (on) { if (!s.overlayLines) buildOverlay(s); s.overlayLines.visible = true; }
    else if (s.overlayLines) s.overlayLines.visible = false;
  }, true);

  var h = document.createElement('div'); h.className = 'lab-sub'; h.textContent = 'Spring fit → Jiggle Bones'; el.appendChild(h);
  UI.note(el, 'Measured from the flip video (study 1 landmarks / study 2 surface flow). Applying a preset sets stiffness, damping and region sizes in the Jiggle Bones lab — open it and tap the model to feel the difference.');
  var r4 = UI.row(el, 'chip-row');
  ui.chipV1 = UI.chip(r4, 'Fit v1 (landmarks)', false, function () { selectPreset(s, 'v1'); });
  ui.chipV2 = UI.chip(r4, 'Fit v2 (surface)', false, function () { selectPreset(s, 'v2'); });
  ui.fitNote = UI.note(el, 'No preset applied yet.');
  syncFrameUI(s);
}
function selectPreset(s, which) {
  if (applyPreset(s, which)) {
    s.ui.chipV1.classList.toggle('is-active', which === 'v1');
    s.ui.chipV2.classList.toggle('is-active', which === 'v2');
    s.ctx.toast('Spring ' + which + ' applied to Jiggle Bones');
  }
}
function frameLabel(s) {
  var ev = s.assets.events, f = Math.round(s.frame);
  var tag = '';
  if (f === ev.takeoff_frame) tag = ' — takeoff';
  else if (f === ev.inversion_frame) tag = ' — inversion peak';
  else if (f === ev.landing_frame) tag = ' — landing impact';
  else if (f === ev.settle_frame) tag = ' — settled';
  else if (f > ev.takeoff_frame && f < ev.landing_frame) tag = ' — airborne';
  return 'Frame ' + f + ' / ' + (s.assets.parsed.frames - 1) + tag;
}
function syncFrameUI(s) {
  if (s.ui.frameSlider) s.ui.frameSlider.set(Math.round(s.frame));
  if (s.ui.frameVal) s.ui.frameVal.textContent = frameLabel(s);
}
function syncPlayUI(s) {
  if (s.ui.playBtn) s.ui.playBtn.textContent = s.playing ? '⏸ Pause' : '▶ Play';
}

lab._state = function () {
  if (!S) return { loaded: false };
  return {
    loaded: true, frames: S.assets.parsed.frames, joints: S.assets.parsed.joints.length,
    frame: Math.round(S.frame), playing: S.playing, mapped: S.mapped.length,
    skipped: S.skipped || [], preset: S.preset, overlay: !!S.overlayLines && S.overlayLines.visible
  };
};
/* proof/test hook: pose an exact frame (and optionally enable the overlay) */
lab.pose = function (frame, overlay) {
  if (!S) return false;
  S.playing = false;
  S.frame = frame;
  applyFrame(S, frame);
  if (overlay !== undefined) {
    S.overlay = !!overlay;
    if (overlay) { if (!S.overlayLines) buildOverlay(S); S.overlayLines.visible = true; }
    else if (S.overlayLines) S.overlayLines.visible = false;
  }
  syncFrameUI(S);
  return true;
};
lab.applyPresetByName = function (which) { return S ? (selectPreset(S, which), true) : false; };
Lab.labs.mocap = lab;
})();
