/**
 * Viewer camera — rebuilt from Prisma 3D / WWE create-a-superstar / three.js
 * OrbitControls (MIT) grammar for our PWA. Patterns only: no commercial assets
 * or proprietary SDK code.
 *
 * Film / industry control map (accessible + mouse/touch):
 *   LMB / 1-finger drag     → orbit (azimuth + elevation, polar-clamped)
 *   RMB / MMB / Shift+drag / 2-finger drag → pan: X = truck, Y = crane
 *   Wheel / pinch             → dolly (exponential)
 *   Shift+wheel               → crane nudge
 *   Alt+wheel                 → truck nudge
 *   Double-click              → reset framing on subject
 *   WASD / QE / R             → crane, truck, orbit, reset
 *   Glass 48px rail + Full/Bust/Face/Lower presets (same camera, eased)
 *
 * Origin notes: see docs/allowed-sources-licenses-2026-11-05.md
 */
(function (root, factory) {
  var api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.ViewerCamera = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var DEG = Math.PI / 180;
  var DEFAULTS = {
    azimuth: 28 * DEG,
    elevation: 10 * DEG,
    distance: 3.6,
    minElev: -25 * DEG,
    maxElev: 80 * DEG,
    minDist: 0.45,
    maxDist: 14,
    panX: 0,
    panY: 0,
    pivotY: 1.0,
    ease: 12,
    presetEase: 7,
    orbitSens: 0.0065,
    panSens: 0.0038,
    dollySens: 0.00135
  };

  /* Part presets — WWE/Prisma "look at body part" by moving camera, not crop. */
  var PART_PRESETS = {
    full:  { pivotY: 0.95, distance: 3.9, elevation: 8 * DEG, panY: 0, label: 'Full' },
    bust:  { pivotY: 1.38, distance: 1.5, elevation: 4 * DEG, panY: 0.04, label: 'Bust' },
    face:  { pivotY: 1.58, distance: 0.78, elevation: 1 * DEG, panY: 0.02, label: 'Face' },
    lower: { pivotY: 0.52, distance: 2.15, elevation: 12 * DEG, panY: -0.06, label: 'Lower' }
  };

  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function dist2(a, b) {
    var dx = a.x - b.x, dy = a.y - b.y;
    return Math.sqrt(dx * dx + dy * dy);
  }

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
      _easeTarget: opts.ease != null ? opts.ease : DEFAULTS.ease,
      _az: null, _el: null, _dist: null, _px: null, _py: null, _pyivot: null
    };
    s._az = s.azimuth; s._el = s.elevation; s._dist = s.distance;
    s._px = 0; s._py = 0; s._pyivot = s.pivot.y;

    function setSubject(pos) {
      if (!pos) return;
      s.pivot.x = pos.x || 0;
      if (pos.y != null) s.pivot.y = pos.y;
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
      /* Softer ease into presets (WWE photo-style settle). */
      s._easeTarget = DEFAULTS.presetEase;
      return { ok: true, preset: id, label: p.label };
    }

    function orbit(dx, dy) {
      s.azimuth -= dx * DEFAULTS.orbitSens;
      s.elevation = clamp(s.elevation + dy * DEFAULTS.orbitSens, s.minElev, s.maxElev);
      s._easeTarget = DEFAULTS.ease;
    }

    function pan(dx, dy) {
      /* Screen-right → truck; screen-up → crane (raise camera / target). */
      var scale = DEFAULTS.panSens * Math.max(0.6, s.distance);
      s.panX += dx * scale;
      s.panY += -dy * scale;
      s.panY = clamp(s.panY, -2.8, 3.8);
      s.panX = clamp(s.panX, -4.0, 4.0);
      s._easeTarget = DEFAULTS.ease;
    }

    function dolly(delta) {
      s.distance = clamp(s.distance * Math.exp(delta * DEFAULTS.dollySens * 80), s.minDist, s.maxDist);
      s._easeTarget = DEFAULTS.ease;
    }

    function nudge(action) {
      var stepOrbit = 10 * DEG, stepPan = 0.16, stepDolly = 0.16;
      switch (action) {
        case 'orbitLeft': s.azimuth += stepOrbit; break;
        case 'orbitRight': s.azimuth -= stepOrbit; break;
        case 'raise': s.panY = clamp(s.panY + stepPan, -2.8, 3.8); break;
        case 'lower': s.panY = clamp(s.panY - stepPan, -2.8, 3.8); break;
        case 'left': s.panX = clamp(s.panX - stepPan, -4.0, 4.0); break;
        case 'right': s.panX = clamp(s.panX + stepPan, -4.0, 4.0); break;
        case 'closer': s.distance = clamp(s.distance - stepDolly, s.minDist, s.maxDist); break;
        case 'further': s.distance = clamp(s.distance + stepDolly, s.minDist, s.maxDist); break;
        case 'reset':
          s.azimuth = DEFAULTS.azimuth; s.elevation = DEFAULTS.elevation;
          s.distance = DEFAULTS.distance; s.panX = 0; s.panY = 0;
          s.pivot.y = DEFAULTS.pivotY;
          s._easeTarget = DEFAULTS.presetEase;
          break;
        default: return { ok: false, reason: 'unknown-nudge' };
      }
      if (action !== 'reset') s._easeTarget = DEFAULTS.ease;
      return { ok: true, action: action };
    }

    function step(dt) {
      dt = dt == null ? 1 / 60 : dt;
      /* Blend ease rate toward target so presets settle softer. */
      s.ease += (s._easeTarget - s.ease) * Math.min(1, dt * 4);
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

    function bindInput(el, opts2) {
      opts2 = opts2 || {};
      var dragging = false, mode = null, last = null, pointers = {};
      var pinch0 = null, lastTap = 0;

      function onDown(e) {
        var now = Date.now();
        if (e.pointerType === 'mouse' && e.button === 0 && now - lastTap < 320) {
          nudge('reset');
          lastTap = 0;
          if (opts2.preventDefault !== false) e.preventDefault();
          return;
        }
        if (e.pointerType === 'mouse' && e.button === 0) lastTap = now;
        else lastTap = 0;

        if (e.pointerType === 'mouse' && (e.button === 2 || e.button === 1)) mode = 'pan';
        else if (e.shiftKey) mode = 'pan';
        else if (e.pointerType === 'mouse' && e.button === 0) mode = 'orbit';
        else mode = 'orbit';
        pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
        dragging = true; last = { x: e.clientX, y: e.clientY };
        pinch0 = null;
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
          var d = dist2(a, b);
          if (pinch0 == null) pinch0 = { d: d, mid: mid };
          else {
            /* Two-finger: pan on mid move, dolly on pinch distance (Prisma mobile). */
            pan(mid.x - pinch0.mid.x, mid.y - pinch0.mid.y);
            var ratio = pinch0.d > 1 ? d / pinch0.d : 1;
            if (Math.abs(ratio - 1) > 0.01) {
              s.distance = clamp(s.distance / ratio, s.minDist, s.maxDist);
              s._easeTarget = DEFAULTS.ease;
            }
            pinch0 = { d: d, mid: mid };
          }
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
        if (!Object.keys(pointers).length) {
          dragging = false; mode = null; last = null; pinch0 = null;
        } else {
          last = null; pinch0 = null;
        }
      }
      function onWheel(e) {
        if (e.shiftKey) {
          /* Crane with Shift+wheel — photo-mode vertical. */
          pan(0, e.deltaY * 0.35);
        } else if (e.altKey) {
          pan(e.deltaY * 0.35, 0);
        } else {
          dolly(e.deltaY);
        }
        e.preventDefault();
      }
      function onKey(e) {
        if (e.target && /input|textarea|select/i.test(e.target.tagName)) return;
        var k = e.key.toLowerCase();
        if (k === 'w') nudge('raise');
        else if (k === 's') nudge('lower');
        else if (k === 'a') nudge('left');
        else if (k === 'd') nudge('right');
        else if (k === 'q') nudge('orbitLeft');
        else if (k === 'e') nudge('orbitRight');
        else if (k === 'r') nudge('reset');
        else if (k === '=' || k === '+') nudge('closer');
        else if (k === '-' || k === '_') nudge('further');
        else if (k === '1') applyPreset('full');
        else if (k === '2') applyPreset('bust');
        else if (k === '3') applyPreset('face');
        else if (k === '4') applyPreset('lower');
        else return;
        e.preventDefault();
      }
      el.addEventListener('pointerdown', onDown);
      el.addEventListener('pointermove', onMove);
      el.addEventListener('pointerup', onUp);
      el.addEventListener('pointercancel', onUp);
      el.addEventListener('wheel', onWheel, { passive: false });
      window.addEventListener('keydown', onKey);
      el.addEventListener('contextmenu', function (ev) { ev.preventDefault(); });
      return function dispose() {
        el.removeEventListener('pointerdown', onDown);
        el.removeEventListener('pointermove', onMove);
        el.removeEventListener('pointerup', onUp);
        el.removeEventListener('pointercancel', onUp);
        el.removeEventListener('wheel', onWheel);
        window.removeEventListener('keydown', onKey);
      };
    }

    function glassButtons() {
      return [
        { id: 'orbitLeft', label: 'Orbit L', action: 'orbitLeft' },
        { id: 'orbitRight', label: 'Orbit R', action: 'orbitRight' },
        { id: 'raise', label: 'Crane ↑', action: 'raise' },
        { id: 'lower', label: 'Crane ↓', action: 'lower' },
        { id: 'left', label: 'Truck ←', action: 'left' },
        { id: 'right', label: 'Truck →', action: 'right' },
        { id: 'closer', label: 'Dolly in', action: 'closer' },
        { id: 'further', label: 'Dolly out', action: 'further' },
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
    RESEARCH: {
      prisma3d: 'Prisma 3D — subject-centric orbit/pan/dolly; part framing by camera move; pinch zoom on mobile',
      wwe: 'WWE create-a-superstar / model viewer — crane raise/lower, truck, orbit, accessible photo presets',
      threeOrbit: 'three.js OrbitControls (MIT) — LMB rotate, RMB/MMB pan, wheel dolly; we rebuild the grammar, do not vendor their class verbatim',
      also: ['inZOI photo', 'Spider-Man/Ghost photo mode', 'Sims live cam', 'Bethesda free-cam', 'GTA director', 'VRChat inspect', 'Blender view navigation (MMB orbit, Shift+MMB pan)']
    }
  };
});
