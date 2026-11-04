(function () {
  'use strict';
  if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function dist3(a, b) {
    var dx = (a.x || 0) - (b.x || 0), dy = (a.y || 0) - (b.y || 0), dz = (a.z || 0) - (b.z || 0);
    return Math.sqrt(dx * dx + dy * dy + dz * dz);
  }
  function poseDist(a, b) {
    if (!a || !b || a.length !== b.length) return Infinity;
    var s = 0, i;
    for (i = 0; i < a.length; i++) { s += (a[i] - b[i]) * (a[i] - b[i]); }
    return Math.sqrt(s);
  }
  function normWeights(w) {
    var s = 0, i, out = [];
    for (i = 0; i < w.length; i++) s += w[i];
    if (!s) { for (i = 0; i < w.length; i++) out.push(1 / w.length); return out; }
    for (i = 0; i < w.length; i++) out.push(w[i] / s);
    return out;
  }

  var Logic = {
    DEFAULTS: {
      jiggle: { stiffness: 60, damping: 1.4, gravity: -9.8 },
      xpbd: { stiffness: 12, damping: 0.12, pressure: 0.8 }
    },
    bvhScale: function (cm) {
      if (Array.isArray(cm)) return cm.map(function (v) { return v * 0.01; });
      return cm * 0.01;
    },
    clothStep: function (p, dt, opts) {
      if (p && typeof p === 'object' && dt && typeof dt === 'object') { opts = dt; dt = 1 / 60; }
      dt = dt || 1 / 60; opts = opts || {};
      var st = opts.stiffness !== undefined ? opts.stiffness : 60;
      var da = opts.damping !== undefined ? opts.damping : 1.4;
      var g = opts.gravity !== undefined ? opts.gravity : -9.8;
      if (p.pinned) return { x: p.x, y: p.y, z: p.z, px: p.px, py: p.py, pz: p.pz, pinned: true };
      var damp = Math.exp(-da * dt);
      var nx = p.x + (p.x - p.px) * damp;
      var ny = p.y + (p.y - p.py) * damp + g * dt * dt;
      var nz = p.z + (p.z - p.pz) * damp;
      if (opts.anchor) {
        var k = Math.min(0.9, st * dt * dt);
        nx += (opts.anchor.x - nx) * k; ny += (opts.anchor.y - ny) * k; nz += (opts.anchor.z - nz) * k;
      }
      return { x: nx, y: ny, z: nz, px: p.x, py: p.y, pz: p.z, pinned: false };
    },
    hairSpring: function (p, head, opts) {
      opts = opts || {}; var dt = opts.dt || 1 / 60;
      var st = opts.stiffness !== undefined ? opts.stiffness : 60;
      var da = opts.damping !== undefined ? opts.damping : 1.4;
      var g = opts.gravity !== undefined ? opts.gravity : -9.8;
      var rest = opts.rest !== undefined ? opts.rest : 0.3;
      var radius = opts.radius !== undefined ? opts.radius : 0.1;
      var stepped = Logic.clothStep(p, dt, { stiffness: st, damping: da, gravity: g });
      var vx = stepped.x - head.x, vy = stepped.y - head.y, vz = stepped.z - head.z;
      var d = Math.sqrt(vx * vx + vy * vy + vz * vz) || 0.0001;
      var ux = vx / d, uy = vy / d, uz = vz / d;
      var use = d;
      if (use < radius) use = radius;
      if (use > rest) use = rest;
      return { x: head.x + ux * use, y: head.y + uy * use, z: head.z + uz * use, px: p.x, py: p.y, pz: p.z };
    },
    fluidStep: function (s, dt, opts) {
      dt = dt || 1 / 60; opts = opts || {};
      var target = opts.targetVolume !== undefined ? opts.targetVolume : (s.volume || 0);
      var visc = opts.viscosity !== undefined ? opts.viscosity : 0.5;
      var flow = opts.flow !== undefined ? opts.flow : 0;
      var vel = (s.velocity !== undefined ? s.velocity : (s.vel || 0));
      var nv = vel * (1 - Math.min(0.9, visc * dt)) + flow * dt;
      var nvol = (s.volume || 0) + (target - (s.volume || 0)) * Math.min(1, dt * 2) + flow * dt * 0.1;
      if (nvol < 0) nvol = 0;
      return { volume: nvol, velocity: nv, vel: nv };
    },
    xpbdStep: function (s, dt, opts) {
      dt = dt || 1 / 60; opts = opts || {};
      var vol = (typeof s === 'number') ? s : (s.volume || 0);
      var target = opts.targetVolume !== undefined ? opts.targetVolume : vol;
      var st = opts.stiffness !== undefined ? opts.stiffness : 12;
      var pr = opts.pressure !== undefined ? opts.pressure : 0.8;
      var gap = target - vol;
      var corr = gap * Math.min(1, st * dt) * pr;
      return { volume: vol + corr, correction: corr, pressureApplied: pr, gap: gap };
    },
    blend1D: function () {
      var args = Array.prototype.slice.call(arguments);
      if (args.length === 1 && Array.isArray(args[0])) {
        var w = normWeights(args[0]); return { weights: w, sum: w.reduce(function (a, b) { return a + b; }, 0) };
      }
      if (args.length === 2 && Array.isArray(args[0]) && Array.isArray(args[1])) {
        var nw = normWeights(args[1]); var val = 0, i;
        for (i = 0; i < args[0].length; i++) val += args[0][i] * nw[i];
        return { value: val, weights: nw, sum: nw.reduce(function (a, b) { return a + b; }, 0) };
      }
      if (args.length === 3 && args.every(function (v) { return typeof v === 'number'; })) {
        return args[1] + (args[2] - args[1]) * args[0];
      }
      return { weights: [], sum: 0 };
    },
    blend2D: function (speed, direction) {
      if (Array.isArray(speed)) {
        var nw = normWeights(speed); return { weights: nw, sum: nw.reduce(function (a, b) { return a + b; }, 0) };
      }
      var sp = clamp(speed || 0, 0, 1), dir = clamp(direction || 0, -1, 1);
      var ad = Math.abs(dir);
      var walk = (1 - sp) * (1 - ad), run = sp * (1 - ad);
      var left = Math.max(0, -dir), right = Math.max(0, dir);
      var tot = walk + run + left + right || 1;
      return { walk: walk / tot, run: run / tot, strafeLeft: left / tot, strafeRight: right / tot, weights: [walk / tot, run / tot, left / tot, right / tot] };
    },
    nearestClip: function (query, clips) {
      if (!clips || !clips.length) return null;
      var best = null, bestD = Infinity, i, d;
      for (i = 0; i < clips.length; i++) {
        if (query && query.pose && clips[i].pose) d = poseDist(query.pose, clips[i].pose);
        else if (query && clips[i].speed !== undefined) d = Math.sqrt(Math.pow((query.speed || 0) - clips[i].speed, 2) + Math.pow((query.direction || 0) - (clips[i].direction || 0), 2));
        else d = Infinity;
        if (d < bestD) { bestD = d; best = clips[i]; }
      }
      if (!best) return null;
      return { name: best.name || best.label || 'clip', label: best.name || best.label || 'clip', clip: best, distance: bestD };
    },
    retargetBone: function (name, rotation, locationCm) {
      if (name && typeof name === 'object') { locationCm = name.location; rotation = name.rotation; name = name.bone || name.name; }
      var isRoot = /^(root|hips?|pelvis)$/i.test(String(name || ''));
      var loc = [0, 0, 0];
      if (isRoot && Array.isArray(locationCm)) loc = Logic.bvhScale(locationCm);
      var rot = Array.isArray(rotation) ? rotation.slice() : rotation;
      return { bone: name, rotation: rot, location: loc, locationSource: isRoot ? 'root/hip' : 'none', rotationApplied: true };
    },
    twoBoneIK: function (root, target, l1, l2) {
      if (target && typeof target === 'object' && l1 !== undefined && l2 === undefined && root && typeof root.x === 'number') {
        l2 = l1; l1 = target; target = root; root = { x: 0, y: 0, z: 0 };
      }
      if (arguments.length === 3) { l2 = l1; l1 = target; target = root; root = { x: 0, y: 0, z: 0 }; }
      root = root || { x: 0, y: 0, z: 0 };
      var dx = target.x - root.x, dy = target.y - root.y, dz = target.z - root.z;
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      var maxR = l1 + l2, minR = Math.abs(l1 - l2);
      var reachable = d <= maxR && d >= minR && d > 0.000001;
      var cd = clamp(d, Math.max(minR, 0.000001), maxR);
      if (d < 0.000001) { dx = 1; dy = 0; dz = 0; d = 0; }
      var ux = dx / (Math.sqrt(dx * dx + dy * dy + dz * dz) || 1);
      var uy = dy / (Math.sqrt(dx * dx + dy * dy + dz * dz) || 1);
      var uz = dz / (Math.sqrt(dx * dx + dy * dy + dz * dz) || 1);
      var cosA = clamp((l1 * l1 + cd * cd - l2 * l2) / (2 * l1 * cd), -1, 1);
      var cosE = clamp((l1 * l1 + l2 * l2 - cd * cd) / (2 * l1 * l2), -1, 1);
      var aA = Math.acos(cosA), aE = Math.acos(cosE);
      var shoulderDeg = aA * 180 / Math.PI;
      var elbowDeg = 180 - aE * 180 / Math.PI;
      var aAlong = l1 * Math.cos(aA), h = l1 * Math.sin(aA);
      var ref = Math.abs(uy) < 0.9 ? { x: 0, y: 1, z: 0 } : { x: 1, y: 0, z: 0 };
      var px = uy * ref.z - uz * ref.y, py = uz * ref.x - ux * ref.z, pz = ux * ref.y - uy * ref.x;
      var pl = Math.sqrt(px * px + py * py + pz * pz) || 1; px /= pl; py /= pl; pz /= pl;
      var elbow = { x: root.x + ux * aAlong + px * h, y: root.y + uy * aAlong + py * h, z: root.z + uz * aAlong + pz * h };
      var end = reachable ? { x: target.x, y: target.y, z: target.z } : { x: root.x + ux * maxR, y: root.y + uy * maxR, z: root.z + uz * maxR };
      return { reachable: reachable, distance: d, clampedDistance: cd, shoulderAngleDeg: shoulderDeg, elbowAngleDeg: elbowDeg, elbow: elbow, end: end, target: target, lengths: { upper: l1, forearm: l2 } };
    },
    footPlant: function (foot, groundY) {
      groundY = groundY !== undefined ? groundY : 0;
      var fx = foot.x || 0, fy = foot.y || 0, fz = foot.z || 0;
      if (fy <= groundY) {
        return { x: foot.px !== undefined ? foot.px : fx, y: groundY, z: foot.pz !== undefined ? foot.pz : fz, planted: true, slide: 0 };
      }
      var slide = 0;
      if (foot.px !== undefined) slide = Math.sqrt(Math.pow(fx - foot.px, 2) + Math.pow(fz - (foot.pz || 0), 2));
      return { x: fx, y: fy, z: fz, planted: false, slide: slide };
    },
    loopCheck: function (first, last, threshold) {
      threshold = threshold !== undefined ? threshold : 0.05;
      if (!first || !last || !first.pose || !last.pose || !first.velocity || !last.velocity) {
        return { loops: false, loop: false, poseGap: Infinity, velocityGap: Infinity, reason: 'needs pose and velocity to check a loop' };
      }
      var pg = poseDist(first.pose, last.pose), vg = poseDist(first.velocity, last.velocity);
      var ok = pg <= threshold && vg <= threshold;
      return { loops: ok, loop: ok, poseGap: pg, velocityGap: vg, poseOk: pg <= threshold, velocityOk: vg <= threshold, reason: ok ? 'loop closes' : 'pose or velocity gap too large' };
    }
  };
  window.PhysicsLab.ScalingPhysicsLogic = Logic;

  function el(tag, text) {
    var n = document.createElement(tag);
    if (text !== undefined && text !== null) { try { n.textContent = text; } catch (e) {} }
    return n;
  }
  function uiButton(text, fn) {
    try {
      if (Lab.ui && typeof Lab.ui.button === 'function') {
        var b = Lab.ui.button(text, fn);
        if (b && b.appendChild) return b;
      }
    } catch (e) {}
    var btn = el('button', text);
    try { btn.addEventListener('click', fn); } catch (e) {}
    return btn;
  }
  function uiChip(text) {
    try {
      if (Lab.ui && typeof Lab.ui.chip === 'function') {
        var c = Lab.ui.chip(text);
        if (c && c.appendChild) return c;
      }
    } catch (e) {}
    var s = el('span', text);
    try { s.style.display = 'inline-block'; s.style.margin = '2px'; s.style.padding = '2px 6px'; s.style.border = '1px solid #888'; s.style.borderRadius = '10px'; } catch (e) {}
    return s;
  }
  function sliderRow(labelText, min, max, step, value, onInput) {
    try {
      if (Lab.ui && typeof Lab.ui.slider === 'function') {
        var n = Lab.ui.slider(labelText, { min: min, max: max, step: step, value: value, onInput: onInput, onChange: onInput });
        if (n && n.appendChild) return { wrap: n };
      }
    } catch (e) {}
    var wrap = el('div');
    var lab = el('label', labelText + ': ' + value);
    var inp = document.createElement('input');
    try { inp.type = 'range'; inp.min = String(min); inp.max = String(max); inp.step = String(step); inp.value = String(value); } catch (e) {}
    try {
      inp.addEventListener('input', function () {
        var v = parseFloat(inp.value);
        try { lab.textContent = labelText + ': ' + v; } catch (e2) {}
        if (onInput) onInput(v);
      });
    } catch (e) {}
    wrap.appendChild(lab); wrap.appendChild(inp);
    return { wrap: wrap, input: inp, label: lab };
  }
  function section(titleText) {
    var s = el('div');
    s.appendChild(el('h3', titleText));
    return s;
  }
  function readout(text) {
    var p = el('p', text);
    return p;
  }

  Lab.labs.scalingphysics = {
    title: 'Soft Body & Motion',
    hint: 'Soft wobble, cloth, hair and movement blending, in plain words. Jiggle means how much it wobbles and settles. No model is needed here: these are numbers and previews only.',
    buildControls: function (cont, ctx) {
      if (!cont || !cont.appendChild) return;
      var S = {
        clothPin: 70, clothFree: 30, hair: 50,
        fluidVolume: 1, fluidViscosity: 0.5, fluidFlow: 0.2,
        tissueVolume: 1, tissuePressure: 0.8,
        speed: 0.3, direction: 0, cm: 100,
        footSlide: 0.12, jitter: 0.08,
        targetX: 0.35, targetY: 0.45, planted: false, pose: 'standing'
      };
      var R = {};
      function setText(key, text) { if (R[key]) { try { R[key].textContent = text; } catch (e) {} } }
      function fmt(n) { return Math.round(n * 100) / 100; }
      function refresh() {
        var blend = Logic.blend2D(S.speed, S.direction);
        setText('blend', 'Mix: walk ' + Math.round(blend.walk * 100) + '%, run ' + Math.round(blend.run * 100) + '%, step left ' + Math.round(blend.strafeLeft * 100) + '%, step right ' + Math.round(blend.strafeRight * 100) + '%');
        var ik = Logic.twoBoneIK({ x: 0, y: 0, z: 0 }, { x: S.targetX, y: S.targetY, z: 0 }, 0.3, 0.3);
        var sh = Math.min(170, Math.max(0, ik.shoulderAngleDeg)), eb = Math.min(145, Math.max(0, ik.elbowAngleDeg));
        setText('ik', 'Arm angles: shoulder ' + fmt(sh) + ' degrees (limit 0 to 170), elbow ' + fmt(eb) + ' degrees (limit 0 to 145). Target ' + (ik.reachable ? 'reachable' : 'out of reach, stretched to full length') + '.');
        setText('feet', 'Feet: ' + (S.planted ? 'planted on the ground' : 'not planted yet') + ' — pose: ' + S.pose + '. Foot slide: ' + fmt(S.footSlide) + ' m. Jitter: ' + fmt(S.jitter) + '.');
        setText('retarget', 'BVH size: ' + S.cm + ' cm = ' + fmt(Logic.bvhScale(S.cm)) + ' m. Scale is 0.01. Turns go to every bone. Position goes only to the root and hips.');
        var cloth = Logic.clothStep({ x: 0, y: 1, z: 0, px: 0, py: 1.01, pz: 0, pinned: false }, 1 / 60, { stiffness: 60, damping: 1.4, gravity: -9.8 });
        var hair = Logic.hairSpring({ x: 0, y: 0.3, z: 0, px: 0, py: 0.31, pz: 0 }, { x: 0, y: 0, z: 0 }, { rest: 0.3, radius: 0.1 });
        var fluid = Logic.fluidStep({ volume: S.fluidVolume, velocity: 0 }, 1 / 60, { targetVolume: S.fluidVolume, viscosity: S.fluidViscosity, flow: S.fluidFlow });
        var tissue = Logic.xpbdStep({ volume: S.tissueVolume }, 1 / 60, { targetVolume: S.tissueVolume, pressure: S.tissuePressure });
        setText('preview', 'Preview numbers: cloth free edge height ' + fmt(cloth.y) + ', hair tip distance ' + fmt(Math.sqrt(hair.x * hair.x + hair.y * hair.y + hair.z * hair.z)) + ', fluid amount ' + fmt(fluid.volume) + ', soft-tissue amount ' + fmt(tissue.volume) + '.');
      }

      var s1 = section('Soft body: cloth, hair, fluid and soft tissue');
      s1.appendChild(readout('Live defaults, kept as they are: jiggle stiffness 60, damping 1.4, gravity -9.8. Soft-tissue stiffness 12, damping 0.12, pressure 0.8.'));
      s1.appendChild(readout('Jiggle means how much it wobbles and settles. Stiffness means how firm it is. Damping means how fast the wobble calms down.'));
      s1.appendChild(sliderRow('Cloth pinned edge (how firmly the top edge is held)', 0, 100, 1, S.clothPin, function (v) { S.clothPin = v; refresh(); }).wrap);
      s1.appendChild(sliderRow('Cloth free hem (how freely the bottom edge swings)', 0, 100, 1, S.clothFree, function (v) { S.clothFree = v; refresh(); }).wrap);
      s1.appendChild(sliderRow('Hair spring (how springy each hair strand is)', 0, 100, 1, S.hair, function (v) { S.hair = v; refresh(); }).wrap);
      s1.appendChild(sliderRow('Fluid amount', 0, 2, 0.05, S.fluidVolume, function (v) { S.fluidVolume = v; refresh(); }).wrap);
      s1.appendChild(sliderRow('Fluid thickness (viscosity)', 0, 2, 0.05, S.fluidViscosity, function (v) { S.fluidViscosity = v; refresh(); }).wrap);
      s1.appendChild(sliderRow('Fluid flow', 0, 2, 0.05, S.fluidFlow, function (v) { S.fluidFlow = v; refresh(); }).wrap);
      s1.appendChild(sliderRow('Soft-tissue amount (volume target)', 0, 2, 0.05, S.tissueVolume, function (v) { S.tissueVolume = v; refresh(); }).wrap);
      s1.appendChild(sliderRow('Soft-tissue pressure', 0, 2, 0.05, S.tissuePressure, function (v) { S.tissuePressure = v; refresh(); }).wrap);
      R.preview = readout('Preview numbers: —'); s1.appendChild(R.preview);
      cont.appendChild(s1);

      var s2 = section('Movement blending');
      s2.appendChild(sliderRow('Speed (walk to run)', 0, 1, 0.01, S.speed, function (v) { S.speed = v; refresh(); }).wrap);
      s2.appendChild(sliderRow('Direction (left step to right step)', -1, 1, 0.01, S.direction, function (v) { S.direction = v; refresh(); }).wrap);
      R.blend = readout('Mix: —'); s2.appendChild(R.blend);
      cont.appendChild(s2);

      var s3 = section('Motion matching (labels only)');
      var clips = [
        { name: 'Idle', pose: [0, 0, 0] }, { name: 'Walk', pose: [0.5, 0, 0] },
        { name: 'Run', pose: [1, 0, 0] }, { name: 'Step left', pose: [0, -1, 0] },
        { name: 'Step right', pose: [0, 1, 0] }
      ];
      s3.appendChild(readout('On thin clip data, state machine + warping beats motion matching (per Epic\'s own guidance). These clips are label records only. No clip file is claimed here.'));
      var sel = document.createElement('select');
      clips.forEach(function (c) {
        var o = document.createElement('option');
        try { o.textContent = c.name + ' (label only)'; o.value = c.name; } catch (e) {}
        sel.appendChild(o);
      });
      s3.appendChild(sel);
      R.match = readout('Nearest clip: —'); s3.appendChild(R.match);
      s3.appendChild(uiButton('Find nearest clip', function () {
        var name = null; try { name = sel.value; } catch (e) {}
        var q = clips[0]; clips.forEach(function (c) { if (c.name === name) q = c; });
        var hit = Logic.nearestClip({ pose: q.pose }, clips);
        setText('match', 'Nearest clip: ' + hit.name + ' (distance ' + fmt(hit.distance) + ') — label only, no file.');
      }));
      cont.appendChild(s3);

      var s4 = section('Motion capture retargeting');
      s4.appendChild(sliderRow('BVH size in cm', 0, 200, 1, S.cm, function (v) { S.cm = v; refresh(); }).wrap);
      R.retarget = readout('BVH size: —'); s4.appendChild(R.retarget);
      var bones = ['Hips', 'Spine', 'Chest', 'Neck', 'Head', 'Left shoulder', 'Left upper arm', 'Left forearm', 'Left hand', 'Right shoulder', 'Right upper arm', 'Right forearm', 'Right hand', 'Left thigh', 'Left shin', 'Left foot', 'Left toes', 'Right thigh', 'Right shin', 'Right foot', 'Right toes'];
      var boneBox = el('div', 'Bone map, 21 jobs:');
      bones.forEach(function (b) { boneBox.appendChild(uiChip(b)); });
      s4.appendChild(boneBox);
      s4.appendChild(readout('Sources are labelled REAL, RETARGETED or AUTHORED only. No clip is invented. Rest pose is matched first, then turns go to every bone and position goes only to the root and hips.'));
      R.loop = readout('Loop check: not run yet. A loop needs both pose and velocity to match.'); s4.appendChild(R.loop);
      s4.appendChild(uiButton('Clean foot slide', function () { S.footSlide = Math.max(0.01, S.footSlide * 0.1); refresh(); }));
      s4.appendChild(uiButton('Clean jitter', function () { S.jitter = Math.max(0.005, S.jitter * 0.1); refresh(); }));
      s4.appendChild(uiButton('Check loop', function () {
        var r = Logic.loopCheck({ pose: [0, 0.5, 0], velocity: [0.1, 0, 0] }, { pose: [0.01, 0.5, 0], velocity: [0.09, 0, 0] });
        setText('loop', 'Loop check: ' + (r.loops ? 'closes' : 'does not close') + ' — pose gap ' + fmt(r.poseGap) + ', velocity gap ' + fmt(r.velocityGap) + '. ' + r.reason + '.');
      }));
      cont.appendChild(s4);

      var s5 = section('Arms, legs and feet (IK)');
      s5.appendChild(sliderRow('Reach target sideways', 0, 0.6, 0.01, S.targetX, function (v) { S.targetX = v; refresh(); }).wrap);
      s5.appendChild(sliderRow('Reach target height', 0, 0.6, 0.01, S.targetY, function (v) { S.targetY = v; refresh(); }).wrap);
      R.ik = readout('Arm angles: —'); s5.appendChild(R.ik);
      R.feet = readout('Feet: —'); s5.appendChild(R.feet);
      s5.appendChild(uiButton('Plant feet', function () {
        var f = Logic.footPlant({ x: 0.2, y: 0, z: 0 }, 0);
        S.planted = f.planted; refresh();
      }));
      s5.appendChild(uiButton('Sit (plant both feet)', function () { S.pose = 'sitting'; S.planted = true; S.targetY = 0.25; refresh(); }));
      s5.appendChild(uiButton('Fall and land on feet', function () { S.pose = 'landed on feet'; S.planted = true; S.targetY = 0.45; refresh(); }));
      cont.appendChild(s5);

      refresh();
    },
    onPointerDown: function () { return false; }
  };
})();
