(function () {
  'use strict';
  if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;

  // Pure logic: no DOM here, so it can be tested on its own.
  // A save is one character plus its sliders, pose, and settings, with a time.
  // Pose, face, scene, and character saves are always separate records,
  // never merged into one big blob.
  function cleanCopy(value) {
    if (value === null || typeof value !== 'object') return value;
    try { return JSON.parse(JSON.stringify(value)); } catch (e) { return value; }
  }

  function nextVersion(data, previous) {
    if (previous && previous.slot && data && data.slot === previous.slot) {
      return (previous.version || 1) + 1;
    }
    if (previous && previous.kind && data && data.kind === previous.kind &&
        previous.name && data.name && previous.name === data.name) {
      return (previous.version || 1) + 1;
    }
    return 1;
  }

  function makeKind(kind, data, previous) {
    data = data || {};
    return {
      format: 'physique-lab.save/1',
      kind: kind,
      version: nextVersion(data, previous),
      slot: data.slot || (kind + '-1'),
      name: data.name || data.pose || data.face || data.scene || data.character || kind,
      character: data.character || '',
      pose: data.pose || '',
      face: data.face || '',
      scene: data.scene || '',
      sliders: cleanCopy(data.sliders || {}),
      settings: cleanCopy(data.settings || {}),
      time: data.time || Date.now()
    };
  }

  var Logic = {
    FORMAT: 'physique-lab.save/1',

    makeSave: function (data, previous) {
      data = data || {};
      return {
        format: 'physique-lab.save/1',
        kind: 'character',
        version: nextVersion(data, previous),
        slot: data.slot || 'slot-1',
        character: data.character || '',
        sliders: cleanCopy(data.sliders || {}),
        pose: data.pose || '',
        face: data.face || '',
        scene: data.scene || '',
        settings: cleanCopy(data.settings || {}),
        time: data.time || Date.now()
      };
    },

    savePose: function (data, previous) { return makeKind('pose', data, previous); },
    saveFace: function (data, previous) { return makeKind('face', data, previous); },
    saveScene: function (data, previous) { return makeKind('scene', data, previous); },
    saveCharacter: function (data, previous) { return makeKind('character', data, previous); },

    // Lists, by name, every saved thing this save points to that is not
    // in knownAssets. It never silently swaps in something else.
    validateSave: function (save, knownAssets) {
      var missing = [];
      var errors = [];
      if (!save || typeof save !== 'object') {
        return { ok: false, missing: missing, errors: ['Save is empty.'] };
      }
      if (save.format !== 'physique-lab.save/1') {
        errors.push('Save format is not physique-lab.save/1.');
      }
      if (!save.character && !save.name) {
        errors.push('Save has no character name.');
      }
      var refs = [];
      ['character', 'pose', 'scene'].forEach(function (key) {
        if (typeof save[key] === 'string' && save[key]) refs.push(save[key]);
      });
      if (Array.isArray(save.assets)) {
        save.assets.forEach(function (name) { if (name) refs.push(name); });
      }
      if (Array.isArray(knownAssets)) {
        refs.forEach(function (name) {
          if (knownAssets.indexOf(name) === -1 && missing.indexOf(name) === -1) {
            missing.push(name);
          }
        });
      }
      return { ok: missing.length === 0 && errors.length === 0, missing: missing, errors: errors };
    },

    filterCollection: function (items, filter, query) {
      var list = Array.isArray(items) ? items.slice() : [];
      var f = String(filter || 'All').toLowerCase().replace(/[\s_-]+/g, '');
      if (f === 'favorites') list = list.filter(function (i) { return !!i.favorite; });
      else if (f === 'served') list = list.filter(function (i) { return !!i.served; });
      else if (f === 'deviceonly' || f === 'device') list = list.filter(function (i) { return !!i.deviceOnly; });
      else if (f === 'notyetdownloaded' || f === 'notdownloaded') list = list.filter(function (i) { return !i.downloaded; });
      var q = String(query || '').trim().toLowerCase();
      if (q) {
        list = list.filter(function (i) {
          return String(i.name || '').toLowerCase().indexOf(q) !== -1;
        });
      }
      return list;
    },

    recentList: function (saves, limit) {
      var list = Array.isArray(saves) ? saves.slice() : [];
      list.sort(function (a, b) {
        var ta = new Date(a.time || 0).getTime() || 0;
        var tb = new Date(b.time || 0).getTime() || 0;
        return tb - ta;
      });
      return list.slice(0, limit || 5);
    },

    firstGoalSteps: [
      { id: 'move', label: 'Move around' },
      { id: 'poke', label: 'Poke the character' },
      { id: 'jiggle', label: 'See a jiggle' },
      { id: 'camera', label: 'Move the camera' },
      { id: 'save-pose', label: 'Save a pose' }
    ],

    firstGoalComplete: function (ticked) {
      var done = [];
      if (ticked && typeof ticked.forEach === 'function') ticked.forEach(function (v) { done.push(v); });
      else if (Array.isArray(ticked)) done = ticked;
      return Logic.firstGoalSteps.every(function (s) { return done.indexOf(s.id) !== -1; });
    },

    milestoneCheck: function (events) {
      var e = Array.isArray(events) ? events : [];
      function has() {
        for (var i = 0; i < arguments.length; i++) {
          if (e.indexOf(arguments[i]) !== -1) return true;
        }
        return false;
      }
      return [
        { id: 'first-pose', label: 'First pose saved', earned: has('pose-saved', 'first-pose') },
        { id: 'first-scene', label: 'First scene saved', earned: has('scene-saved', 'first-scene') },
        { id: 'first-character', label: 'First character collected', earned: has('character-collected', 'first-character', 'character-saved') }
      ];
    }
  };

  window.PhysicsLab.ScalingSaveLogic = Logic;

  // ---- Panel (plain words, real buttons) ----
  function el(tag, text) {
    var n = document.createElement(tag);
    if (text !== undefined && text !== null) n.textContent = text;
    return n;
  }

  function makeButton(label, onClick) {
    var ui = Lab.ui;
    if (ui && typeof ui.button === 'function') {
      try {
        var made = ui.button(label, onClick);
        if (made && (made.appendChild || made.addEventListener)) return made;
      } catch (e) { /* fall through to plain button */ }
    }
    var b = el('button', label);
    b.type = 'button';
    if (onClick) b.addEventListener('click', onClick);
    return b;
  }

  function makeInput(placeholder) {
    var ui = Lab.ui;
    if (ui && typeof ui.input === 'function') {
      try {
        var made = ui.input(placeholder);
        if (made && made.appendChild) return made;
      } catch (e) { /* fall through */ }
    }
    var input = el('input');
    input.type = 'text';
    input.placeholder = placeholder;
    return input;
  }

  function makeRow() {
    var ui = Lab.ui;
    if (ui && typeof ui.row === 'function') {
      try {
        var made = ui.row();
        if (made && made.appendChild) return made;
      } catch (e) { /* fall through */ }
    }
    return el('div');
  }

  Lab.labs.scalingsave = {
    title: 'Saves & Collection',
    hint: 'Keep your characters and scenes safe, and find them again fast.',

    buildControls: function (container, ctx) {
      ctx = ctx || {};
      var saves = [];
      var collection = Array.isArray(ctx.collection) ? ctx.collection.slice() : [];
      var knownAssets = Array.isArray(ctx.knownAssets) ? ctx.knownAssets : [];
      var ticked = [];
      var events = [];
      var currentKind = 'pose';
      var currentFilter = 'All';
      var searchText = '';

      try { container.innerHTML = ''; } catch (e) { /* stub container */ }

      var note = el('p', 'Saves are quick — the aim is under 200 ms per save. ' +
        'Pose, face, scene, and character saves are kept apart, so you can load one without touching the others.');
      container.appendChild(note);

      var status = el('p', 'No saves yet. Fill in the boxes below and press Save.');
      container.appendChild(status);

      // Save form.
      var formTitle = el('h3', 'Save something');
      container.appendChild(formTitle);
      var nameInput = makeInput('Character name');
      var poseInput = makeInput('Pose name');
      var faceInput = makeInput('Face name');
      var sceneInput = makeInput('Scene name');
      container.appendChild(nameInput);
      container.appendChild(poseInput);
      container.appendChild(faceInput);
      container.appendChild(sceneInput);

      // Save-kind tabs: each kind is saved and shown separately.
      var kindRow = makeRow();
      var kindButtons = {};
      ['pose', 'face', 'scene', 'character'].forEach(function (kind) {
        var btn = makeButton(kind[0].toUpperCase() + kind.slice(1), function () {
          currentKind = kind;
          renderSaveList();
        });
        kindButtons[kind] = btn;
        kindRow.appendChild(btn);
      });
      container.appendChild(kindRow);
      var kindNote = el('p', 'Saving as: pose.');
      container.appendChild(kindNote);

      var saveListBox = el('div');
      var saveListTitle = el('h3', 'Your saves');
      container.appendChild(saveListTitle);
      container.appendChild(saveListBox);

      function tickStep(id) {
        if (ticked.indexOf(id) === -1) ticked.push(id);
        renderGoal();
      }

      function recordEvent(name) {
        if (events.indexOf(name) === -1) events.push(name);
        renderMilestones();
      }

      function saveNow() {
        var data = {
          character: nameInput.value || 'Unnamed character',
          pose: poseInput.value || '',
          face: faceInput.value || '',
          scene: sceneInput.value || '',
          slot: currentKind + '-' + (saves.filter(function (s) { return s.kind === currentKind; }).length + 1),
          time: Date.now()
        };
        var maker = {
          pose: Logic.savePose, face: Logic.saveFace,
          scene: Logic.saveScene, character: Logic.saveCharacter
        }[currentKind] || Logic.saveCharacter;
        var record = maker(data);
        saves.push(record);
        // Saves live in memory here, and in local storage only if it is there.
        try {
          if (typeof localStorage !== 'undefined' && localStorage) {
            localStorage.setItem('physique-lab-saves', JSON.stringify(saves));
          }
        } catch (e) { /* storage missing: memory copy still works */ }
        if (currentKind === 'pose') { recordEvent('pose-saved'); tickStep('save-pose'); }
        if (currentKind === 'scene') recordEvent('scene-saved');
        if (currentKind === 'character') {
          recordEvent('character-collected');
          if (!collection.some(function (c) { return c.name === record.character; })) {
            collection.push({ name: record.character, favorite: false, served: false, deviceOnly: true, downloaded: true });
          }
        }
        status.textContent = 'Saved ' + currentKind + ': ' + record.name + ' (version ' + record.version + ').';
        renderSaveList();
        renderCollection();
        renderRecent();
      }

      var saveButton = makeButton('Save', saveNow);
      container.appendChild(saveButton);

      function renderSaveList() {
        kindNote.textContent = 'Saving as: ' + currentKind + '. Showing ' + currentKind + ' saves only.';
        try { saveListBox.innerHTML = ''; } catch (e) { /* stub */ }
        var shown = saves.filter(function (s) { return s.kind === currentKind; });
        if (!shown.length) {
          saveListBox.appendChild(el('p', 'No ' + currentKind + ' saves yet.'));
          return;
        }
        shown.forEach(function (record) {
          var row = makeRow();
          row.appendChild(el('span', record.name + ' — version ' + record.version));
          row.appendChild(makeButton('Load', function () {
            nameInput.value = record.character || record.name || '';
            poseInput.value = record.pose || '';
            faceInput.value = record.face || '';
            sceneInput.value = record.scene || '';
            status.textContent = 'Loaded ' + record.kind + ': ' + record.name + '.';
          }));
          row.appendChild(makeButton('Check', function () {
            var check = Logic.validateSave(record, knownAssets);
            if (check.ok) {
              status.textContent = 'Checked ' + record.name + ': all good.';
            } else if (check.missing.length) {
              status.textContent = 'Checked ' + record.name + ': missing ' + check.missing.join(', ') + '. Nothing was swapped in.';
            } else {
              status.textContent = 'Checked ' + record.name + ': ' + check.errors.join(' ');
            }
          }));
          row.appendChild(makeButton('Delete', function () {
            saves = saves.filter(function (s) { return s !== record; });
            status.textContent = 'Deleted ' + record.name + '.';
            renderSaveList();
            renderRecent();
          }));
          saveListBox.appendChild(row);
        });
      }

      // Collection browser.
      container.appendChild(el('h3', 'Your collection'));
      var searchInput = makeInput('Search your collection');
      searchInput.addEventListener('input', function () {
        searchText = searchInput.value || '';
        renderCollection();
      });
      container.appendChild(searchInput);
      var filterRow = makeRow();
      ['All', 'Favorites', 'Served', 'Device-only', 'Not yet downloaded'].forEach(function (f) {
        filterRow.appendChild(makeButton(f, function () {
          currentFilter = f;
          renderCollection();
        }));
      });
      container.appendChild(filterRow);
      var collectionBox = el('div');
      container.appendChild(collectionBox);

      function renderCollection() {
        try { collectionBox.innerHTML = ''; } catch (e) { /* stub */ }
        var shown = Logic.filterCollection(collection, currentFilter, searchText);
        if (!shown.length) {
          collectionBox.appendChild(el('p', 'Nothing here yet for this view. Save a character to add it here.'));
          return;
        }
        shown.forEach(function (item) {
          var row = makeRow();
          row.appendChild(el('span', item.name + (item.favorite ? ' ★' : '')));
          row.appendChild(makeButton(item.favorite ? 'Unfavourite' : 'Favourite', function () {
            item.favorite = !item.favorite;
            renderCollection();
          }));
          collectionBox.appendChild(row);
        });
      }

      // Recent list.
      container.appendChild(el('h3', 'Recent saves'));
      var recentBox = el('div');
      container.appendChild(recentBox);
      function renderRecent() {
        try { recentBox.innerHTML = ''; } catch (e) { /* stub */ }
        var recent = Logic.recentList(saves, 5);
        if (!recent.length) {
          recentBox.appendChild(el('p', 'No recent saves yet.'));
          return;
        }
        recent.forEach(function (r) {
          recentBox.appendChild(el('p', r.kind + ': ' + r.name + ' — version ' + r.version));
        });
      }

      // First-goal checklist.
      container.appendChild(el('h3', 'First goal: try everything once'));
      var goalBox = el('div');
      container.appendChild(goalBox);
      var goalNote = el('p', 'Tick off all five steps, then free play opens up.');
      container.appendChild(goalNote);
      function renderGoal() {
        try { goalBox.innerHTML = ''; } catch (e) { /* stub */ }
        Logic.firstGoalSteps.forEach(function (step) {
          var row = makeRow();
          var done = ticked.indexOf(step.id) !== -1;
          row.appendChild(el('span', (done ? '✓ ' : '○ ') + step.label));
          row.appendChild(makeButton(done ? 'Done' : 'Tick off', function () { tickStep(step.id); }));
          goalBox.appendChild(row);
        });
        goalNote.textContent = Logic.firstGoalComplete(ticked)
          ? 'Free play unlocked — all five steps done. Go and play freely.'
          : 'Tick off all five steps, then free play opens up.';
      }

      // Milestones, lit up only by real events in this panel.
      container.appendChild(el('h3', 'Milestones'));
      var milestoneBox = el('div');
      container.appendChild(milestoneBox);
      function renderMilestones() {
        try { milestoneBox.innerHTML = ''; } catch (e) { /* stub */ }
        Logic.milestoneCheck(events).forEach(function (m) {
          milestoneBox.appendChild(el('p', (m.earned ? '✓ ' : '○ ') + m.label));
        });
      }

      renderSaveList();
      renderCollection();
      renderRecent();
      renderGoal();
      renderMilestones();
    },

    onPointerDown: function () { return false; }
  };
})();
