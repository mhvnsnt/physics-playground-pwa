/**
 * Viewer camera — Prisma 3D / WWE create-a-superstar / model-viewer grammar,
 * rebuilt in our PWA. Patterns only: orbit, crane (raise/lower), truck (side),
 * dolly, part presets. No commercial assets or code.
 *
 * Controls:
 *   one-finger / left-drag  → orbit (azimuth + elevation, polar-clamped)
 *   two-finger / right-drag / WASD → pan: X truck, Y crane
 *   wheel / pinch → dolly
 *   glass 48px buttons + Full/Bust/Face/Lower presets move the SAME camera
 *
 * Works for dedicated VIEW/STUDIO and in-world inspect. Character stays subject.
 */
(function (root, factory) {
  var api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.ViewerCamera = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var DEG = Math.PI / 180;
  var DEFAULTS = {
    azimuth: 25 * DEG,
    elevation: 12 * DEG,
    distance: 3.6,
    minElev: -20 * DEG,
    maxElev: 75 * DEG,
    minDist: 0.55,
    maxDist: 12,
    panX: 0,
    panY: 0,
    pivotY: 1.0,
    ease: 10, // exponential-ish follow rate
    orbitSens: 0.007,
    panSens: 0.004,
    dollySens: 0.0015
  };

  /* Part presets — move camera framing like our Cycles bust/full/face clips. */
  var PART_PRESETS = {
    full:  { pivotY: 0.95, distance: 3.8, elevation: 8 * DEG, panY: 0, label: 'Full' },
    bust:  { pivotY: 1.35, distance: 1.55, elevation: 5 * DEG, panY: 0.05, label: 'Bust' },
    face:  { pivotY: 1.55, distance: 0.85, elevation: 2 * DEG, panY: 0.02, label: 'Face' },
    lower: { pivotY: 0.55, distance: 2.2, elevation: 10 * DEG, panY: -0.05, label: 'Lower' }
  };

  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }

  function create(opts) {
    opts = opts || {};
    var s = {
      azimuth: opts.azimuth != null ? opts.azimuth : DEFAULTS.azimuth,
      elevation: opts.elevation != null ? opts.elevation : DEFAULTS.elevation,
      distance: opts.distance != null ? opts.distance : DEFAULTS.distance,
      panX: 0, panY: 0,
      pivot: { x: 0, y: opts.pivotY != null ? opts.pivotY : DEFAULTS.pivotY, z: 0 },
      minElev: DEFAULTS.minElev, maxElev: DEFAULTS.maxElev,
      minDist: DEFAULTS.minDist, maxDist: DEFAULTS.maxDist,
      ease: opts.ease != null ? opts.ease : DEFAULTS.ease,
      // smoothed (displayed) state
      _az: null, _el: null, _dist: null, _px: null, _py: null, _pyivot: null
    };
    s._az = s.azimuth; s._el = s.elevation; s._dist = s.distance;
    s._px = 0; s._py = 0; s._pyivot = s.pivot.y;

    function setSubject(pos) {
      if (!pos) return;
      s.pivot.x = pos.x || 0;
      s.pivot.y = pos.y != null ? pos.y : s.pivot.y;
      s.pivot.z = pos.z || 0;
    }

    function applyPreset(id) {
      var p = PART_PRESETS[id];
      if (!p) return { ok: false, reason: 'unknown-preset' };
      s.pivot.y = p.pivotY;
      s.distance = p.distance;
      s.elevation = p.elevation;
      s.panY = p.panY;
      s.panX = 0;
      return { ok: true, preset: id, label: p.label };
    }

    function orbit(dx, dy) {
      s.azimuth -= dx * DEFAULTS.orbitSens;
      s.elevation = clamp(s.elevation + dy * DEFAULTS.orbitSens, s.minElev, s.maxElev);
    }

    function pan(dx, dy) {
      /* Screen-right → truck; screen-up → crane (raise). */
      s.panX += dx * DEFAULTS.panSens * s.distance;
      s.panY += -dy * DEFAULTS.panSens * s.distance;
      s.panY = clamp(s.panY, -2.5, 3.5);
      s.panX = clamp(s.panX, -3.5, 3.5);
    }

    function dolly(delta) {
      s.distance = clamp(s.distance * Math.exp(delta * DEFAULTS.dollySens * 80), s.minDist, s.maxDist);
    }

    function nudge(action) {
      var stepOrbit = 12 * DEG, stepPan = 0.18, stepDolly = 0.18;
      switch (action) {
        case 'orbitLeft': s.azimuth += stepOrbit; break;
        case 'orbitRight': s.azimuth -= stepOrbit; break;
        case 'raise': s.panY = clamp(s.panY + stepPan, -2.5, 3.5); break;
        case 'lower': s.panY = clamp(s.panY - stepPan, -2.5, 3.5); break;
        case 'left': s.panX = clamp(s.panX - stepPan, -3.5, 3.5); break;
        case 'right': s.panX = clamp(s.panX + stepPan, -3.5, 3.5); break;
        case 'closer': s.distance = clamp(s.distance - stepDolly, s.minDist, s.maxDist); break;
        case 'further': s.distance = clamp(s.distance + stepDolly, s.minDist, s.maxDist); break;
        case 'reset':
          s.azimuth = DEFAULTS.azimuth; s.elevation = DEFAULTS.elevation;
          s.distance = DEFAULTS.distance; s.panX = 0; s.panY = 0;
          s.pivot.y = DEFAULTS.pivotY;
          break;
        default: return { ok: false, reason: 'unknown-nudge' };
      }
      return { ok: true, action: action };
    }

    function step(dt) {
      dt = dt == null ? 1 / 60 : dt;
      var k = 1 - Math.exp(-s.ease * dt);
      s._az += (s.azimuth - s._az) * k;
      s._el += (s.elevation - s._el) * k;
      s._dist += (s.distance - s._dist) * k;
      s._px += (s.panX - s._px) * k;
      s._py += (s.panY - s._py) * k;
      s._pyivot += (s.pivot.y - s._pyivot) * k;
    }

    function cameraPose() {
      var el = s._el, az = s._az, dist = s._dist;
      var cy = Math.cos(el), sy = Math.sin(el);
      var cx = Math.cos(az), sx = Math.sin(az);
      var tx = s.pivot.x + s._px;
      var ty = s._pyivot + s._py;
      var tz = s.pivot.z;
      return {
        position: {
          x: tx + dist * cy * sx,
          y: ty + dist * sy,
          z: tz + dist * cy * cx
        },
        target: { x: tx, y: ty, z: tz },
        azimuth: az, elevation: el, distance: dist
      };
    }

    function applyToThree(camera, controls) {
      var pose = cameraPose();
      if (camera && camera.position) {
        camera.position.set(pose.position.x, pose.position.y, pose.position.z);
        if (camera.lookAt) camera.lookAt(pose.target.x, pose.target.y, pose.target.z);
      }
      if (controls && controls.target) {
        controls.target.set(pose.target.x, pose.target.y, pose.target.z);
        if (controls.update) controls.update();
      }
      return pose;
    }

    /** Bind pointer/wheel/keys on an element. Returns dispose(). */
    function bindInput(el, opts2) {
      opts2 = opts2 || {};
      var dragging = false, mode = null, last = null, pointers = {};
      function onDown(e) {
        if (e.pointerType === 'mouse' && e.button === 2) mode = 'pan';
        else if (e.pointerType === 'mouse' && e.button === 0) mode = 'orbit';
        else mode = 'orbit';
        pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
        dragging = true; last = { x: e.clientX, y: e.clientY };
        try { el.setPointerCapture(e.pointerId); } catch (err) {}
        if (opts2.preventDefault !== false) e.preventDefault();
      }
      function onMove(e) {
        if (!dragging) return;
        pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
        var ids = Object.keys(pointers);
        if (ids.length >= 2) {
          var a = pointers[ids[0]], b = pointers[ids[1]];
          var mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
          if (last) pan(mid.x - last.x, mid.y - last.y);
          last = mid;
        } else if (last) {
          var dx = e.clientX - last.x, dy = e.clientY - last.y;
          if (mode === 'pan') pan(dx, dy); else orbit(dx, dy);
          last = { x: e.clientX, y: e.clientY };
        }
        if (opts2.preventDefault !== false) e.preventDefault();
      }
      function onUp(e) {
        delete pointers[e.pointerId];
        if (!Object.keys(pointers).length) { dragging = false; mode = null; last = null; }
        else last = null;
      }
      function onWheel(e) {
        dolly(e.deltaY);
        e.preventDefault();
      }
      function onKey(e) {
        var k = e.key.toLowerCase();
        if (k === 'w') nudge('raise');
        else if (k === 's') nudge('lower');
        else if (k === 'a') nudge('left');
        else if (k === 'd') nudge('right');
        else if (k === 'q') nudge('orbitLeft');
        else if (k === 'e') nudge('orbitRight');
        else if (k === 'r') nudge('reset');
        else return;
        e.preventDefault();
      }
      el.addEventListener('pointerdown', onDown);
      el.addEventListener('pointermove', onMove);
      el.addEventListener('pointerup', onUp);
      el.addEventListener('pointercancel', onUp);
      el.addEventListener('wheel', onWheel, { passive: false });
      window.addEventListener('keydown', onKey);
      el.addEventListener('contextmenu', function (e) { e.preventDefault(); });
      return function dispose() {
        el.removeEventListener('pointerdown', onDown);
        el.removeEventListener('pointermove', onMove);
        el.removeEventListener('pointerup', onUp);
        el.removeEventListener('pointercancel', onUp);
        el.removeEventListener('wheel', onWheel);
        window.removeEventListener('keydown', onKey);
      };
    }

    /** Glass rail button descriptors (48px targets). */
    function glassButtons() {
      return [
        { id: 'orbitLeft', label: 'Orbit L', action: 'orbitLeft' },
        { id: 'orbitRight', label: 'Orbit R', action: 'orbitRight' },
        { id: 'raise', label: 'Raise', action: 'raise' },
        { id: 'lower', label: 'Lower', action: 'lower' },
        { id: 'left', label: 'Left', action: 'left' },
        { id: 'right', label: 'Right', action: 'right' },
        { id: 'closer', label: 'Closer', action: 'closer' },
        { id: 'further', label: 'Further', action: 'further' },
        { id: 'reset', label: 'Reset', action: 'reset' }
      ];
    }

    function partButtons() {
      return Object.keys(PART_PRESETS).map(function (id) {
        return { id: id, label: PART_PRESETS[id].label, preset: id };
      });
    }

    return {
      state: s,
      setSubject: setSubject,
      applyPreset: applyPreset,
      orbit: orbit, pan: pan, dolly: dolly, nudge: nudge,
      step: step, cameraPose: cameraPose, applyToThree: applyToThree,
      bindInput: bindInput, glassButtons: glassButtons, partButtons: partButtons,
      PART_PRESETS: PART_PRESETS
    };
  }

  return {
    create: create,
    PART_PRESETS: PART_PRESETS,
    DEFAULTS: DEFAULTS,
    /* Research pull-sources (patterns only, 2026-11-05): */
    RESEARCH: {
      prisma3d: 'Prisma 3D mobile viewer — orbit/pan/dolly around a subject, part framing by moving camera not cropping renders',
      wwe: 'WWE create-a-superstar / model viewer / photo-style cameras — raise/lower crane, truck, orbit around wrestler, accessible presets',
      also: ['HS2 Studio camera', 'VaM scene view', 'inZOI photo', 'Spider-Man/Ghost of Tsushima photo mode', 'Sims live camera', 'Bethesda free-cam', 'GTA director', 'VRChat inspect', 'three.js OrbitControls MIT']
    }
  };
});
