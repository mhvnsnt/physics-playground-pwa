(function () {
  'use strict';
  var root = (typeof window !== 'undefined') ? window : globalThis;
  if (!root.PhysicsLab || !root.PhysicsLab.labs) return;
  var Lab = root.PhysicsLab;

  function clamp(n, lo, hi) {
    n = Number(n);
    if (isNaN(n)) n = lo;
    return Math.min(hi, Math.max(lo, n));
  }
  function isNum(v) { return typeof v === 'number' && isFinite(v); }
  function deepEqual(a, b) {
    if (isNum(a) && isNum(b)) return Math.abs(a - b) < 0.000001;
    if (a === b) return true;
    if (!a || !b || typeof a !== 'object' || typeof b !== 'object') return false;
    var ka = Object.keys(a), kb = Object.keys(b);
    if (ka.length !== kb.length) return false;
    for (var i = 0; i < ka.length; i++) {
      if (!deepEqual(a[ka[i]], b[ka[i]])) return false;
    }
    return true;
  }
  function sortedKeys(kfs) {
    return (kfs || []).slice().sort(function (a, b) { return a.t - b.t; });
  }

  var Logic = {
    searchPoses: function (poses, query) {
      var q = String(query || '').trim().toLowerCase();
      if (!q) return (poses || []).slice();
      return (poses || []).filter(function (p) {
        return String(p.name || '').toLowerCase().indexOf(q) !== -1 ||
          String(p.character || '').toLowerCase().indexOf(q) !== -1;
      });
    },
    loopCheck: function (pose) {
      if (!pose) return { ok: false, poseMatch: false, velocityMatch: false };
      var poseMatch = deepEqual(pose.firstPose, pose.lastPose);
      var velocityMatch = deepEqual(pose.firstVelocity, pose.lastVelocity);
      return { ok: poseMatch && velocityMatch, poseMatch: poseMatch, velocityMatch: velocityMatch };
    },
    favouriteToggle: function (favs, id) {
      var list = (favs || []).slice();
      var i = list.indexOf(id);
      if (i === -1) list.push(id); else list.splice(i, 1);
      return list;
    },
    loadoutSave: function (loadouts, name, poseIds) {
      var list = (loadouts || []).slice();
      list.push({ name: String(name || 'Untitled loadout'), poseIds: (poseIds || []).slice() });
      return list;
    },
    timelineValue: function (keyframes, t, curve) {
      var ks = sortedKeys(keyframes);
      if (!ks.length) return 0;
      if (t <= ks[0].t) return ks[0].value;
      if (t >= ks[ks.length - 1].t) return ks[ks.length - 1].value;
      for (var i = 0; i < ks.length - 1; i++) {
        var a = ks[i], b = ks[i + 1];
        if (t >= a.t && t <= b.t) {
          var f = (t - a.t) / (b.t - a.t || 1);
          if (curve === 'stepped') return a.value;
          if (curve === 'smooth') f = f * f * (3 - 2 * f);
          return a.value + (b.value - a.value) * f;
        }
      }
      return ks[ks.length - 1].value;
    },
    captureSettings: function (opts) {
      var o = opts || {};
      var lights = o.lights || {};
      return {
        hudHidden: !!o.hudHidden,
        focal: clamp(o.focal === undefined ? 50 : o.focal, 18, 200),
        lights: {
          key: clamp(lights.key === undefined ? 80 : lights.key, 0, 100),
          fill: clamp(lights.fill === undefined ? 40 : lights.fill, 0, 100),
          rim: clamp(lights.rim === undefined ? 60 : lights.rim, 0, 100)
        },
        curve: (o.curve === 'smooth' || o.curve === 'stepped') ? o.curve : 'linear'
      };
    },
    cardSave: function (card) {
      var copy = {};
      Object.keys(card || {}).forEach(function (k) { copy[k] = card[k]; });
      copy.version = (Number(card && card.version) || 0) + 1;
      return copy;
    },
    cardValidate: function (card, knownAssets) {
      var known = knownAssets || [];
      var ids = [];
      if (card) {
        if (card.assetIds) ids = ids.concat(card.assetIds);
        if (card.assets) ids = ids.concat(card.assets);
        if (typeof card.outfit === 'string' && card.outfit) ids.push(card.outfit);
        if (typeof card.pose === 'string' && card.pose) ids.push(card.pose);
        if (typeof card.modelId === 'string' && card.modelId) ids.push(card.modelId);
      }
      var missing = [];
      ids.forEach(function (id) {
        var found = false;
        for (var i = 0; i < known.length; i++) {
          var k = known[i];
          if (k === id || (k && (k.id === id || k.name === id))) { found = true; break; }
        }
        if (!found && missing.indexOf(id) === -1) missing.push(id);
      });
      return { ok: missing.length === 0, missing: missing };
    },
    propRecord: function (p) {
      var o = p || {};
      var kind = o.physicsKind;
      if (['rigid', 'soft', 'cloth', 'fluid'].indexOf(kind) === -1) kind = 'rigid';
      return {
        name: String(o.name || 'Untitled prop'),
        attachBone: String(o.attachBone || 'spine'),
        scale: clamp(o.scale === undefined ? 1 : o.scale, 0.1, 5),
        physicsKind: kind
      };
    },
    envPreset: function (name) {
      var presets = {
        bedroom: { name: 'bedroom', scale: 1, lights: { key: 70, fill: 50, rim: 30 }, cameraStart: { x: 0, y: 1.6, z: 3 } },
        studio: { name: 'studio', scale: 1, lights: { key: 90, fill: 60, rim: 70 }, cameraStart: { x: 0, y: 1.6, z: 2.5 } },
        beach: { name: 'beach', scale: 1.2, lights: { key: 100, fill: 70, rim: 40 }, cameraStart: { x: 0, y: 1.8, z: 4 } },
        club: { name: 'club', scale: 1, lights: { key: 60, fill: 30, rim: 90 }, cameraStart: { x: 0, y: 1.7, z: 3.5 } }
      };
      var p = presets[String(name || '').toLowerCase()];
      if (p) return p;
      return { name: String(name || 'studio'), scale: 1, lights: { key: 80, fill: 40, rim: 60 }, cameraStart: { x: 0, y: 1.6, z: 3 } };
    }
  };
  Lab.ScalingStudioLogic = Logic;

  var SAMPLE_POSES = [
    { id: 'pose-wave', name: 'Friendly Wave', character: 'Sample Character', source: 'AUTHORED', frames: 60, fps: 30, bones: ['spine', 'arm_R', 'hand_R'], characters: 1, firstPose: { spine: 0, arm_R: 10 }, lastPose: { spine: 0, arm_R: 10 }, firstVelocity: { spine: 0, arm_R: 0 }, lastVelocity: { spine: 0, arm_R: 0 } },
    { id: 'pose-sit', name: 'Relaxed Sit', character: 'Sample Character', source: 'AUTHORED', frames: 90, fps: 30, bones: ['spine', 'leg_L', 'leg_R'], characters: 1, firstPose: { spine: 5 }, lastPose: { spine: 5 }, firstVelocity: { spine: 1 }, lastVelocity: { spine: 2 } },
    { id: 'pose-dance', name: 'Dance Hold', character: 'Two Characters', source: 'AUTHORED', frames: 120, fps: 30, bones: ['spine', 'arm_L', 'arm_R'], characters: 2, firstPose: { spine: 0 }, lastPose: { spine: 0 }, firstVelocity: { spine: 0 }, lastVelocity: { spine: 0 } },
    { id: 'pose-hug', name: 'Friendly Hug', character: 'Two Characters', source: 'AUTHORED', frames: 60, fps: 30, bones: ['spine', 'arm_L', 'arm_R'], characters: 2, firstPose: { spine: 0 }, lastPose: { spine: 0 }, firstVelocity: { spine: 0 }, lastVelocity: { spine: 0 } }
  ];
  var SAMPLE_PROPS = [
    Logic.propRecord({ name: 'Chair', attachBone: 'none', scale: 1, physicsKind: 'rigid' }),
    Logic.propRecord({ name: 'Soft Cushion', attachBone: 'spine', scale: 1, physicsKind: 'soft' }),
    Logic.propRecord({ name: 'Backdrop Curtain', attachBone: 'none', scale: 1.2, physicsKind: 'cloth' })
  ];

  function doc() { return root.document; }
  function mk(tag, text) {
    var el = doc().createElement(tag);
    if (text !== undefined && text !== null) el.textContent = text;
    try { if (el.style) el.style.margin = '4px'; } catch (e) {}
    return el;
  }
  function btn(label, onClick) {
    var b;
    if (Lab.ui && typeof Lab.ui.button === 'function') {
      try { b = Lab.ui.button(label, onClick); if (b && b.addEventListener) { return b; } } catch (e) {}
    }
    b = mk('button', label);
    b.addEventListener('click', onClick);
    return b;
  }
  function sliderInput(min, max, value, onInput) {
    var s;
    if (Lab.ui && typeof Lab.ui.slider === 'function') {
      try { s = Lab.ui.slider(min, max, value, onInput); if (s && s.addEventListener) return s; } catch (e) {}
    }
    s = mk('input');
    s.type = 'range'; s.min = String(min); s.max = String(max); s.value = String(value);
    s.addEventListener('input', function () { onInput(Number(s.value)); });
    return s;
  }
  function textInput(value, placeholder, onInput) {
    var s = mk('input');
    s.type = 'text'; s.value = value || '';
    if (placeholder) s.placeholder = placeholder;
    s.addEventListener('input', function () { onInput(s.value); });
    return s;
  }
  function section(title) {
    var d = mk('div');
    var h = mk('h3', title);
    d.appendChild(h);
    return d;
  }
  function readout(text) { return mk('p', text); }

  Lab.labs.scalingstudio = {
    title: 'Pose & Photo Studio',
    hint: 'Pick a pose, set the camera and lights, then save your character. Adults only.',
    buildControls: function (el, ctx) {
      var state = {
        query: '', source: 'ALL', favourites: [], recent: [], loadouts: [],
        selected: SAMPLE_POSES[0], keyframes: [{ t: 0, value: 0 }, { t: 1, value: 1 }],
        playT: 0, curve: 'linear', hudHidden: false, focal: 50,
        lights: { key: 80, fill: 40, rim: 60 },
        card: { height: 50, build: 50, smile: 50, outfit: '', pose: 'pose-wave', face: 50, version: 0 },
        props: SAMPLE_PROPS.slice(), propSet: 'None', env: Logic.envPreset('studio')
      };
      function note(text) { return readout(text); }

      // Pose library
      var poseSec = section('Pose library');
      var search = textInput('', 'Search poses by name', function (v) { state.query = v; renderPoses(); });
      poseSec.appendChild(search);
      var sourceSel = mk('select');
      ['ALL', 'REAL', 'RETARGETED', 'AUTHORED'].forEach(function (s) {
        var o = mk('option', s); o.value = s; sourceSel.appendChild(o);
      });
      sourceSel.addEventListener('change', function () { state.source = sourceSel.value; renderPoses(); });
      poseSec.appendChild(sourceSel);
      var poseList = mk('div');
      poseSec.appendChild(poseList);
      var poseRead = readout('Pick a pose to see its details.');
      poseSec.appendChild(poseRead);
      function renderPoses() {
        var filtered = Logic.searchPoses(SAMPLE_POSES, state.query);
        if (state.source !== 'ALL') filtered = filtered.filter(function (p) { return p.source === state.source; });
        poseList.textContent = '';
        // Clear by rebuilding: stub children are plain, so reset via textContent and re-append.
        filtered.forEach(function (p) {
          var row = mk('div');
          row.appendChild(mk('span', p.name + ' — ' + p.character + ' [' + p.source + '] ' + p.frames + ' frames'));
          row.appendChild(btn('Use', function () {
            state.selected = p;
            state.recent = [p.id].concat(state.recent.filter(function (x) { return x !== p.id; })).slice(0, 5);
            var lc = Logic.loopCheck(p);
            poseRead.textContent = 'Selected: ' + p.name + '. Loops cleanly: ' + (lc.ok ? 'yes' : 'no — first and last do not match') + '. Bones: ' + p.bones.join(', ') + '.';
          }));
          row.appendChild(btn(state.favourites.indexOf(p.id) !== -1 ? 'Saved ♥' : 'Save ♥', function () {
            state.favourites = Logic.favouriteToggle(state.favourites, p.id);
            renderPoses(); updateFavRead();
          }));
          poseList.appendChild(row);
        });
        if (!filtered.length) poseList.appendChild(note('No poses match that search. Try a different word.'));
      }
      var favRead = readout('Saved poses: none yet.');
      function updateFavRead() {
        favRead.textContent = state.favourites.length ? 'Saved poses: ' + state.favourites.join(', ') + '.' : 'Saved poses: none yet.';
      }
      poseSec.appendChild(favRead);
      poseSec.appendChild(btn('Save loadout', function () {
        var name = 'Loadout ' + (state.loadouts.length + 1);
        state.loadouts = Logic.loadoutSave(state.loadouts, name, state.favourites);
        favRead.textContent = 'Saved loadout "' + name + '" with ' + state.favourites.length + ' pose(s). Total loadouts: ' + state.loadouts.length + '.';
      }));
      poseSec.appendChild(btn('Show recent', function () {
        favRead.textContent = state.recent.length ? 'Recent poses: ' + state.recent.join(', ') + '.' : 'No recent poses yet. Use a pose first.';
      }));
      var twoSec = section('Two-character poses — labels only');
      twoSec.appendChild(note('These are names only. No clip file is included here, and no clip is invented. Add your own clip file name in the studio form to link one.'));
      SAMPLE_POSES.filter(function (p) { return p.characters === 2; }).forEach(function (p) {
        var row = mk('div');
        row.appendChild(mk('span', p.name + ' [' + p.source + '] — label only, no clip file attached.'));
        row.appendChild(btn('Use label', function () { state.selected = p; poseRead.textContent = 'Selected two-character label: ' + p.name + '. No clip file attached yet.'; }));
        twoSec.appendChild(row);
      });
      renderPoses();

      // Timeline + camera + lights
      var tlSec = section('Photo and video studio — pose first, camera second, lights last');
      var curveSel = mk('select');
      ['linear', 'smooth', 'stepped'].forEach(function (c) { var o = mk('option', c); o.value = c; curveSel.appendChild(o); });
      curveSel.addEventListener('change', function () { state.curve = curveSel.value; updateTl(); });
      tlSec.appendChild(mk('span', 'Movement style: ')); tlSec.appendChild(curveSel);
      var tlRead = readout('Timeline at 0: value 0.');
      function updateTl() {
        var v = Logic.timelineValue(state.keyframes, state.playT, state.curve);
        tlRead.textContent = 'Timeline at ' + state.playT.toFixed(2) + ' (' + state.curve + '): value ' + v.toFixed(2) + '. Keyframes: ' + state.keyframes.length + '.';
      }
      tlSec.appendChild(tlRead);
      tlSec.appendChild(btn('Add keyframe', function () {
        var t = state.keyframes.length ? Math.min(1, state.keyframes[state.keyframes.length - 1].t + 0.25) : 0;
        state.keyframes.push({ t: t, value: state.keyframes.length });
        updateTl();
      }));
      tlSec.appendChild(btn('Play one step', function () {
        state.playT = state.playT + 0.25; if (state.playT > 1) state.playT = 0; updateTl();
      }));
      var hudRead = readout('Photo capture: screen controls shown.');
      tlSec.appendChild(btn('Hide controls for photo', function () {
        state.hudHidden = !state.hudHidden;
        var s = Logic.captureSettings({ hudHidden: state.hudHidden, focal: state.focal, lights: state.lights, curve: state.curve });
        hudRead.textContent = s.hudHidden ? 'Photo capture: screen controls hidden.' : 'Photo capture: screen controls shown.';
      }));
      tlSec.appendChild(hudRead);
      var focalRead = readout('Camera zoom: 50.');
      tlSec.appendChild(mk('span', 'Camera zoom: '));
      tlSec.appendChild(sliderInput(18, 200, 50, function (v) { state.focal = v; focalRead.textContent = 'Camera zoom: ' + v + '.'; }));
      tlSec.appendChild(focalRead);
      ['key', 'fill', 'rim'].forEach(function (kind) {
        var r = readout(kind + ' light: ' + state.lights[kind] + '.');
        tlSec.appendChild(mk('span', kind + ' light: '));
        tlSec.appendChild(sliderInput(0, 100, state.lights[kind], function (v) { state.lights[kind] = v; r.textContent = kind + ' light: ' + v + '.'; }));
        tlSec.appendChild(r);
      });
      updateTl();

      // Character card
      var cardSec = section('Character card — private, on this device only');
      cardSec.appendChild(note('A card saves numbers and asset names only. It does not put a model file in a public gallery. Nothing here is shared.'));
      var cardRead = readout('Card not saved yet. Version 0.');
      function cardSlider(label, key) {
        cardSec.appendChild(mk('span', label + ': '));
        cardSec.appendChild(sliderInput(0, 100, state.card[key], function (v) { state.card[key] = v; cardRead.textContent = label + ' set to ' + v + '. Not saved yet.'; }));
      }
      cardSlider('Height', 'height'); cardSlider('Build', 'build'); cardSlider('Smile', 'smile'); cardSlider('Face', 'face');
      var outfitIn = textInput('', 'Outfit name', function (v) { state.card.outfit = v; });
      var poseIn = textInput('pose-wave', 'Pose name', function (v) { state.card.pose = v; });
      cardSec.appendChild(outfitIn); cardSec.appendChild(poseIn);
      cardSec.appendChild(btn('Save card', function () {
        state.card = Logic.cardSave(state.card);
        cardRead.textContent = 'Card saved. Version ' + state.card.version + '. Height ' + state.card.height + ', build ' + state.card.build + '.';
      }));
      cardSec.appendChild(btn('Check missing items', function () {
        var known = ['pose-wave', 'pose-sit'];
        var check = Logic.cardValidate({ assetIds: [state.card.pose], outfit: state.card.outfit }, known);
        if (check.ok) cardRead.textContent = 'All named items found. Nothing missing.';
        else cardRead.textContent = 'Missing item: ' + check.missing.join(', ') + '. Nothing was swapped in silently.';
      }));
      cardSec.appendChild(cardRead);

      // Props
      var propSec = section('Props and toys');
      var propList = mk('div');
      var propRead = readout('Prop set: None.');
      function renderProps() {
        propList.textContent = '';
        state.props.forEach(function (p) {
          var row = mk('div');
          row.appendChild(mk('span', p.name + ' — attaches to ' + p.attachBone + ', size ' + p.scale + ', moves like ' + p.physicsKind + '.'));
          propList.appendChild(row);
        });
      }
      renderProps();
      propSec.appendChild(propList);
      propSec.appendChild(btn('Use studio prop set', function () { state.propSet = 'Studio set'; propRead.textContent = 'Prop set: Studio set (' + state.props.length + ' props).'; }));
      propSec.appendChild(btn('Use bedroom prop set', function () { state.propSet = 'Bedroom set'; propRead.textContent = 'Prop set: Bedroom set (' + state.props.length + ' props).'; }));
      propSec.appendChild(propRead);

      // Environments
      var envSec = section('Places');
      var envRead = readout('Place: studio. Size 1. Lights key 90, fill 60, rim 70. Camera starts at 0, 1.6, 2.5.');
      ['bedroom', 'studio', 'beach', 'club'].forEach(function (name) {
        envSec.appendChild(btn(name, function () {
          state.env = Logic.envPreset(name);
          var e = state.env;
          envRead.textContent = 'Place: ' + e.name + '. Size ' + e.scale + '. Lights key ' + e.lights.key + ', fill ' + e.lights.fill + ', rim ' + e.lights.rim + '. Camera starts at ' + e.cameraStart.x + ', ' + e.cameraStart.y + ', ' + e.cameraStart.z + '.';
        }));
      });
      envSec.appendChild(envRead);

      el.appendChild(poseSec); el.appendChild(twoSec); el.appendChild(tlSec);
      el.appendChild(cardSec); el.appendChild(propSec); el.appendChild(envSec);
    },
    onPointerDown: function () { return false; }
  };
})();
