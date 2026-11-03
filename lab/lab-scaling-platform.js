(function () {
  'use strict';
  if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;

  // Own code only. This loader loads only Physique Lab's own add-ons.
  // It is not a loader for other games. Open code pulled in later is
  // used only under its own licence, with credit, and the licence is
  // checked at pull time.
  var ALLOWED_ADDS = ['pose', 'prop', 'lab', 'slider'];
  var KNOWN_ASSETS = ['sample-pose', 'sample-prop', 'sample-lab'];

  var SAMPLE_MANIFEST = {
    name: 'Sample pose pack',
    version: '1.0',
    adds: 'pose',
    assets: ['sample-pose'],
    notes: 'A sample made for this lab only.'
  };
  var SAMPLE_MANIFEST_TEXT = JSON.stringify(SAMPLE_MANIFEST, null, 2);

  function isObject(value) {
    return value !== null && typeof value === 'object' && !Array.isArray(value);
  }

  function cleanText(value) {
    if (typeof value !== 'string') return '';
    return value.trim();
  }

  function toAssetSet(knownAssets) {
    var set = {};
    var list = [];
    if (Array.isArray(knownAssets)) list = knownAssets;
    else if (knownAssets && typeof knownAssets === 'object') list = Object.keys(knownAssets);
    for (var i = 0; i < list.length; i++) {
      if (typeof list[i] === 'string' && list[i].trim()) set[list[i].trim()] = true;
    }
    return set;
  }

  function parseManifest(jsonText) {
    if (typeof jsonText !== 'string' || !jsonText.trim()) {
      return { ok: false, error: 'That box is empty. Paste an add-on list and try again.' };
    }
    try {
      var parsed = JSON.parse(jsonText);
      return { ok: true, manifest: parsed };
    } catch (e) {
      return { ok: false, error: 'Could not read that add-on text. Check the brackets and quotes and try again.' };
    }
  }

  function validateManifest(manifest) {
    var errors = [];
    if (!isObject(manifest)) {
      return { ok: false, errors: ['That add-on list is not a proper list.'] };
    }
    if (!cleanText(manifest.name)) errors.push('Add-on name is missing.');
    if (!cleanText(manifest.version)) errors.push('Add-on version is missing. Version is required.');
    var adds = manifest.adds;
    if (typeof adds === 'string') adds = [adds];
    if (!Array.isArray(adds) || adds.length === 0) {
      errors.push('Say what the add-on adds: pose, prop, lab, or slider.');
    } else {
      for (var i = 0; i < adds.length; i++) {
        if (ALLOWED_ADDS.indexOf(adds[i]) === -1) {
          errors.push('Unknown add-on kind: ' + String(adds[i]) + '. Use pose, prop, lab, or slider.');
        }
      }
    }
    if (manifest.assets !== undefined) {
      if (!Array.isArray(manifest.assets)) {
        errors.push('The assets list must be a list of names.');
      } else {
        for (var j = 0; j < manifest.assets.length; j++) {
          if (typeof manifest.assets[j] !== 'string' || !manifest.assets[j].trim()) {
            errors.push('One asset name is empty.');
          }
        }
      }
    }
    return { ok: errors.length === 0, errors: errors };
  }

  function missingAssetReport(pluginName, missing) {
    var list = missing;
    var name = pluginName;
    if (Array.isArray(pluginName)) {
      list = pluginName;
      name = 'This add-on';
    }
    if (typeof list === 'string') list = [list];
    if (!Array.isArray(list) || list.length === 0) return 'No missing items.';
    var label = cleanText(name) || 'This add-on';
    return label + ' was not loaded. Missing item: ' + list.join(', ') + '. Add that item first, then load again.';
  }

  function loadPlugin(manifest, knownAssets) {
    try {
      var check = validateManifest(manifest);
      var name = isObject(manifest) ? (cleanText(manifest.name) || 'Unnamed add-on') : 'Unnamed add-on';
      var version = isObject(manifest) ? cleanText(manifest.version) : '';
      var adds = isObject(manifest) ? manifest.adds : undefined;
      if (!check.ok) {
        return { loaded: false, name: name, version: version, adds: adds, missing: [], errors: check.errors, report: check.errors.join(' ') };
      }
      var known = toAssetSet(knownAssets);
      var assets = Array.isArray(manifest.assets) ? manifest.assets : [];
      var missing = [];
      for (var i = 0; i < assets.length; i++) {
        var asset = cleanText(assets[i]);
        if (asset && !known[asset]) missing.push(asset);
      }
      if (missing.length > 0) {
        return { loaded: false, name: name, version: version, adds: adds, missing: missing, errors: [], report: missingAssetReport(name, missing) };
      }
      return { loaded: true, name: name, version: version, adds: adds, missing: [], errors: [], report: name + ' loaded.' };
    } catch (e) {
      return { loaded: false, name: 'Unnamed add-on', version: '', adds: undefined, missing: [], errors: ['Something went wrong while loading. Nothing was changed.'], report: 'Something went wrong while loading. Nothing was changed.' };
    }
  }

  function vrmChecklist(info) {
    var details = isObject(info) ? info : {};
    var items = [
      { item: 'Humanoid bone map', present: !!details.hasHumanoidMap, note: 'The shared bone names a VRM avatar carries.' },
      { item: 'Expressions', present: !!details.hasExpressions, note: 'Face shapes the avatar can show.' },
      { item: 'First-person settings', present: !!details.hasFirstPerson, note: 'What the avatar hides or shows in first-person view.' },
      { item: 'Same 21-job bone map as Physique Lab', present: !!details.matchesLabBoneMap, note: 'What Physique Lab would need to move the avatar the same way.' }
    ];
    return {
      tested: false,
      loading: 'untested',
      status: 'VRM loading UNTESTED. Interchange documented only. No VRM file has been tested here yet.',
      carries: ['Humanoid bone map', 'Expressions', 'First-person settings'],
      needs: ['The same 21-job bone map used here'],
      items: items,
      ready: false,
      note: 'A VRM avatar is made to move between VRM apps without re-rigging. That move has not been tested in Physique Lab yet, so do not count on loading a VRM file here until a real file is tested.'
    };
  }

  function makeWorld(name) {
    var clean = cleanText(name) || 'My first world';
    return { name: clean, objects: [], lights: [], rules: [], brightness: 50, privateOnly: true };
  }

  function worldAddObject(world, item) {
    var base = isObject(world) ? world : makeWorld('');
    var next = {
      name: base.name,
      objects: Array.isArray(base.objects) ? base.objects.slice() : [],
      lights: Array.isArray(base.lights) ? base.lights.slice() : [],
      rules: Array.isArray(base.rules) ? base.rules.slice() : [],
      brightness: typeof base.brightness === 'number' ? base.brightness : 50,
      privateOnly: true
    };
    var entry = null;
    if (typeof item === 'string') entry = { kind: 'object', name: cleanText(item) };
    else if (isObject(item)) entry = { kind: cleanText(item.kind) || 'object', name: cleanText(item.name) };
    if (!entry || !entry.name) return next;
    if (entry.kind === 'light') next.lights.push(entry.name);
    else if (entry.kind === 'rule') next.rules.push(entry.name);
    else next.objects.push(entry.name);
    return next;
  }

  Lab.ScalingPlatformLogic = {
    parseManifest: parseManifest,
    validateManifest: validateManifest,
    loadPlugin: loadPlugin,
    missingAssetReport: missingAssetReport,
    vrmChecklist: vrmChecklist,
    makeWorld: makeWorld,
    worldAddObject: worldAddObject,
    sampleManifest: SAMPLE_MANIFEST,
    sampleManifestText: SAMPLE_MANIFEST_TEXT,
    knownAssets: KNOWN_ASSETS.slice()
  };

  // ---- Panel controls: plain words, real buttons, no model needed ----
  function hasUi() {
    return !!(Lab.ui && typeof Lab.ui === 'object');
  }

  function makeEl(tag) {
    if (typeof document !== 'undefined' && document && typeof document.createElement === 'function') {
      return document.createElement(tag);
    }
    return { appendChild: function () {}, addEventListener: function () {}, setAttribute: function () {}, classList: { add: function () {} }, style: {} };
  }

  function textEl(tag, text) {
    var el = makeEl(tag);
    el.textContent = text;
    return el;
  }

  function tryUi(fn) {
    try {
      var result = fn();
      if (result && (typeof result.appendChild === 'function' || typeof result.addEventListener === 'function')) return result;
    } catch (e) {}
    return null;
  }

  function makeRow() {
    if (hasUi() && typeof Lab.ui.row === 'function') {
      var row = tryUi(function () { return Lab.ui.row(); });
      if (row) return row;
    }
    var div = makeEl('div');
    return div;
  }

  function makeButton(label, onClick) {
    if (hasUi() && typeof Lab.ui.button === 'function') {
      var fromUi = tryUi(function () { return Lab.ui.button(label, onClick); });
      if (fromUi) return fromUi;
    }
    var btn = makeEl('button');
    btn.textContent = label;
    if (typeof btn.addEventListener === 'function') btn.addEventListener('click', onClick);
    else btn.onclick = onClick;
    return btn;
  }

  function makeChip(text) {
    if (hasUi() && typeof Lab.ui.chip === 'function') {
      var chip = tryUi(function () { return Lab.ui.chip(text); });
      if (chip) return chip;
    }
    var span = makeEl('span');
    span.textContent = text;
    return span;
  }

  function makeSlider(labelText, value, onChange) {
    if (hasUi() && typeof Lab.ui.slider === 'function') {
      var fromUi = tryUi(function () { return Lab.ui.slider(labelText, 0, 100, value, onChange); });
      if (fromUi) return fromUi;
    }
    var wrap = makeEl('div');
    var label = textEl('label', labelText);
    var input = makeEl('input');
    input.type = 'range';
    input.min = '0';
    input.max = '100';
    input.value = String(value);
    if (typeof input.addEventListener === 'function') {
      input.addEventListener('input', function () { onChange(Number(input.value)); });
      input.addEventListener('change', function () { onChange(Number(input.value)); });
    }
    wrap.appendChild(label);
    wrap.appendChild(input);
    return wrap;
  }

  function makeField(labelText, initial) {
    var wrap = makeEl('div');
    wrap.appendChild(textEl('label', labelText));
    var input = makeEl('input');
    input.type = 'text';
    input.value = initial || '';
    wrap.appendChild(input);
    return { wrap: wrap, input: input };
  }

  function makeArea(labelText, initial) {
    var wrap = makeEl('div');
    wrap.appendChild(textEl('label', labelText));
    var area = makeEl('textarea');
    area.value = initial || '';
    area.rows = 8;
    wrap.appendChild(area);
    return { wrap: wrap, input: area };
  }

  Lab.labs.scalingplatform = {
    title: 'Add-ons & Worlds',
    hint: 'Add your own extras and build a private place to play in.',
    buildControls: function (el, ctx) {
      var loaded = [];
      var worlds = [];
      var currentWorld = makeWorld('My first world');
      var brightness = 50;

      var intro = textEl('p', 'This loader is our own code. It only loads add-ons made for Physique Lab. It does not load add-ons for other games. Everything here works with no model loaded.');
      el.appendChild(intro);

      // --- Add-on loader ---
      el.appendChild(textEl('h3', 'Add-on loader'));
      el.appendChild(textEl('p', 'Paste an add-on list below. It needs a name, a version, and what it adds: pose, prop, lab, or slider. If an item it needs is missing, you will see that item by name, and nothing will crash.'));
      var manifestField = makeArea('Add-on list', '');
      el.appendChild(manifestField.wrap);
      var reportBox = textEl('p', 'No add-on loaded yet.');
      var loadedBox = makeEl('div');
      function renderLoaded() {
        while (loadedBox.firstChild) loadedBox.removeChild(loadedBox.firstChild);
        if (loaded.length === 0) {
          loadedBox.appendChild(textEl('p', 'Loaded add-ons: none yet.'));
          return;
        }
        loadedBox.appendChild(textEl('p', 'Loaded add-ons:'));
        for (var i = 0; i < loaded.length; i++) {
          loadedBox.appendChild(makeChip(loaded[i].name + ' v' + loaded[i].version));
        }
      }
      function showReport(text) {
        reportBox.textContent = text;
      }
      function doLoad(text) {
        var parsed = parseManifest(text);
        if (!parsed.ok) {
          showReport(parsed.error);
          return;
        }
        var result = loadPlugin(parsed.manifest, KNOWN_ASSETS);
        if (result.loaded) {
          loaded.push(result);
          renderLoaded();
        }
        showReport(result.report);
      }
      var loadRow = makeRow();
      loadRow.appendChild(makeButton('Load this add-on', function () { doLoad(manifestField.input.value); }));
      loadRow.appendChild(makeButton('Use sample add-on', function () {
        manifestField.input.value = SAMPLE_MANIFEST_TEXT;
        showReport('Sample add-on is in the box. Press Load this add-on to load it.');
      }));
      loadRow.appendChild(makeButton('Show a missing-item example', function () {
        var example = JSON.stringify({ name: 'Sample chair pack', version: '1.0', adds: 'prop', assets: ['blue-chair-model'] }, null, 2);
        manifestField.input.value = example;
        doLoad(example);
      }));
      el.appendChild(loadRow);
      el.appendChild(reportBox);
      el.appendChild(loadedBox);
      renderLoaded();
      el.appendChild(textEl('p', 'Sample, for reference only: Sample pose pack, version 1.0, adds a pose, needs sample-pose. That sample loads cleanly. If you pull in open code from elsewhere, check its licence at pull time and give credit.'));

      // --- VRM panel ---
      el.appendChild(textEl('h3', 'VRM avatars: how they move between apps'));
      el.appendChild(textEl('p', 'VRM loading UNTESTED. Interchange documented only. No VRM file has been tested here yet, so do not count on loading a VRM file in this lab until a real file is tested.'));
      var vrm = vrmChecklist({});
      el.appendChild(textEl('p', 'A VRM file is a kind of avatar file built on glTF. It carries a humanoid bone map, expressions, and first-person settings. That is why a VRM avatar can move between VRM apps without being re-rigged.'));
      el.appendChild(textEl('p', 'What Physique Lab would need to load one here: the same 21-job bone map used in this lab, matching expressions, and matching first-person settings.'));
      var vrmBox = makeEl('div');
      for (var v = 0; v < vrm.items.length; v++) {
        vrmBox.appendChild(textEl('p', vrm.items[v].item + ' — not tested yet. ' + vrm.items[v].note));
      }
      el.appendChild(vrmBox);

      // --- Private world builder ---
      el.appendChild(textEl('h3', 'Private world builder'));
      el.appendChild(textEl('p', 'Private only. No public server. No public gallery. A world here is a place you make, with objects, lights, and rules, for you to visit. It is not shared.'));
      var worldName = makeField('World name', 'My first world');
      el.appendChild(worldName.wrap);
      var objectField = makeField('Add an object', 'Chair');
      el.appendChild(objectField.wrap);
      var lightField = makeField('Add a light', 'Warm lamp');
      el.appendChild(lightField.wrap);
      var ruleField = makeField('Add a rule', 'Keep it calm');
      el.appendChild(ruleField.wrap);
      var currentBox = makeEl('div');
      var worldsBox = makeEl('div');
      var savedNote = textEl('p', 'No world saved yet.');
      function renderCurrent() {
        while (currentBox.firstChild) currentBox.removeChild(currentBox.firstChild);
        currentBox.appendChild(textEl('p', 'Now building: ' + currentWorld.name));
        currentBox.appendChild(textEl('p', 'Objects: ' + (currentWorld.objects.length ? currentWorld.objects.join(', ') : 'none yet')));
        currentBox.appendChild(textEl('p', 'Lights: ' + (currentWorld.lights.length ? currentWorld.lights.join(', ') : 'none yet')));
        currentBox.appendChild(textEl('p', 'Rules: ' + (currentWorld.rules.length ? currentWorld.rules.join(', ') : 'none yet')));
        currentBox.appendChild(textEl('p', 'Brightness: ' + brightness));
      }
      function renderWorlds() {
        while (worldsBox.firstChild) worldsBox.removeChild(worldsBox.firstChild);
        if (worlds.length === 0) {
          worldsBox.appendChild(textEl('p', 'Saved worlds: none yet.'));
          return;
        }
        worldsBox.appendChild(textEl('p', 'Saved worlds:'));
        for (var w = 0; w < worlds.length; w++) {
          worldsBox.appendChild(makeChip(worlds[w].name + ' (' + worlds[w].objects.length + ' objects, ' + worlds[w].lights.length + ' lights, ' + worlds[w].rules.length + ' rules)'));
        }
      }
      var worldRow = makeRow();
      worldRow.appendChild(makeButton('Add object', function () {
        if (!cleanText(objectField.input.value)) { savedNote.textContent = 'Type an object name first.'; return; }
        currentWorld = worldAddObject(currentWorld, { kind: 'object', name: objectField.input.value });
        currentWorld.name = cleanText(worldName.input.value) || currentWorld.name;
        objectField.input.value = '';
        renderCurrent();
        savedNote.textContent = 'Object added.';
      }));
      worldRow.appendChild(makeButton('Add light', function () {
        if (!cleanText(lightField.input.value)) { savedNote.textContent = 'Type a light name first.'; return; }
        currentWorld = worldAddObject(currentWorld, { kind: 'light', name: lightField.input.value });
        currentWorld.name = cleanText(worldName.input.value) || currentWorld.name;
        lightField.input.value = '';
        renderCurrent();
        savedNote.textContent = 'Light added.';
      }));
      worldRow.appendChild(makeButton('Add rule', function () {
        if (!cleanText(ruleField.input.value)) { savedNote.textContent = 'Type a rule first.'; return; }
        currentWorld = worldAddObject(currentWorld, { kind: 'rule', name: ruleField.input.value });
        currentWorld.name = cleanText(worldName.input.value) || currentWorld.name;
        ruleField.input.value = '';
        renderCurrent();
        savedNote.textContent = 'Rule added.';
      }));
      worldRow.appendChild(makeButton('Save this world', function () {
        currentWorld.name = cleanText(worldName.input.value) || currentWorld.name;
        currentWorld.brightness = brightness;
        worlds.push(currentWorld);
        renderWorlds();
        savedNote.textContent = 'Saved world: ' + currentWorld.name + '. Private only.';
      }));
      el.appendChild(worldRow);
      el.appendChild(makeSlider('World brightness', brightness, function (value) {
        brightness = value;
        renderCurrent();
      }));
      el.appendChild(currentBox);
      el.appendChild(savedNote);
      el.appendChild(worldsBox);
      renderCurrent();
      renderWorlds();
    },
    onPointerDown: function () { return false; }
  };
})();
