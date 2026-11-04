(function () {
  'use strict';
  if (typeof window === 'undefined' || !window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;

  // ---- Pure logic first: no DOM, no camera, no audio files. ----
  var BLENDSHAPES = [
    // Eyes (14)
    'eyeBlinkLeft', 'eyeLookDownLeft', 'eyeLookInLeft', 'eyeLookOutLeft',
    'eyeLookUpLeft', 'eyeSquintLeft', 'eyeWideLeft',
    'eyeBlinkRight', 'eyeLookDownRight', 'eyeLookInRight', 'eyeLookOutRight',
    'eyeLookUpRight', 'eyeSquintRight', 'eyeWideRight',
    // Jaw (4)
    'jawForward', 'jawLeft', 'jawRight', 'jawOpen',
    // Mouth (23)
    'mouthClose', 'mouthFunnel', 'mouthPucker', 'mouthLeft', 'mouthRight',
    'mouthSmileLeft', 'mouthSmileRight', 'mouthFrownLeft', 'mouthFrownRight',
    'mouthDimpleLeft', 'mouthDimpleRight', 'mouthStretchLeft', 'mouthStretchRight',
    'mouthRollLower', 'mouthRollUpper', 'mouthShrugLower', 'mouthShrugUpper',
    'mouthPressLeft', 'mouthPressRight', 'mouthLowerDownLeft', 'mouthLowerDownRight',
    'mouthUpperUpLeft', 'mouthUpperUpRight',
    // Brows (5)
    'browDownLeft', 'browDownRight', 'browInnerUp',
    'browOuterUpLeft', 'browOuterUpRight',
    // Cheeks + nose (5)
    'cheekPuff', 'cheekSquintLeft', 'cheekSquintRight',
    'noseSneerLeft', 'noseSneerRight',
    // Tongue (1)
    'tongueOut'
  ];

  function clamp01(v) {
    v = Number(v);
    if (isNaN(v)) return 0;
    if (v < 0) return 0;
    if (v > 1) return 1;
    return v;
  }

  function createFaceState() {
    var values = {};
    BLENDSHAPES.forEach(function (n) { values[n] = 0; });
    return { values: values };
  }

  function setBlendshape(state, name, value) {
    if (!state || !state.values || BLENDSHAPES.indexOf(name) === -1) return false;
    state.values[name] = clamp01(value);
    return true;
  }

  function getBlendshape(state, name) {
    if (!state || !state.values) return 0;
    return clamp01(state.values[name] || 0);
  }

  // Blink: next blink is due in 3 to 6 seconds. randomValue is 0 to 1.
  function blinkNextDelay(randomValue) {
    var r = Number(randomValue);
    if (isNaN(r) || r < 0) r = 0;
    if (r > 1) r = 1;
    return 3000 + r * 3000;
  }
  function blinkDue(elapsedMs, delayMs) {
    return Number(elapsedMs) >= Number(delayMs);
  }
  // A blink close lasts about 150 ms. Returns true while the eyes are closed.
  function blinkClosed(elapsedSinceBlinkStartMs) {
    return Number(elapsedSinceBlinkStartMs) >= 0 && Number(elapsedSinceBlinkStartMs) < 150;
  }

  // Gaze: small jumps (saccades). x/y stay in -1 to 1.
  function gazeSaccade(gaze, dx, dy) {
    var g = gaze || { x: 0, y: 0 };
    function clamp11(v) { v = Number(v); if (isNaN(v)) return 0; return Math.max(-1, Math.min(1, v)); }
    return { x: clamp11(g.x + dx), y: clamp11(g.y + dy) };
  }

  // Feeling strength fades to 0 within decaySeconds (linear fade).
  function emotionDecay(intensity, dtSeconds, decaySeconds) {
    var start = clamp01(intensity);
    var dt = Number(dtSeconds);
    var decay = Number(decaySeconds);
    if (isNaN(dt) || dt < 0) dt = 0;
    if (isNaN(decay) || decay <= 0) return 0;
    if (dt >= decay) return 0;
    return Math.max(0, start * (1 - dt / decay));
  }

  var PHONEME_TO_VISEME = {
    P: 'PP', B: 'PP', M: 'PP',
    F: 'FF', V: 'FF',
    TH: 'TH', DH: 'TH',
    T: 'DD', D: 'DD', N: 'DD', L: 'DD',
    K: 'kk', G: 'kk', NG: 'kk',
    CH: 'CH', JH: 'CH', SH: 'CH', ZH: 'CH',
    S: 'SS', Z: 'SS',
    R: 'RR', W: 'RR',
    AA: 'aa', AE: 'aa', AH: 'aa', AO: 'oh', AW: 'oh', AY: 'aa', OH: 'oh', OO: 'ou',
    EH: 'E', EY: 'E', IH: 'ih', IY: 'ih',
    OW: 'oh', UH: 'oh', UW: 'ou', ER: 'E'
  };
  function phonemeToViseme(phoneme) {
    if (!phoneme) return 'silence';
    var key = String(phoneme).toUpperCase().trim();
    return PHONEME_TO_VISEME[key] || 'silence';
  }

  // Dialogue: nodes, not a wall of text. A clip is a label record only,
  // never a claimed audio file.
  function dialogueNode(id, type, fields) {
    var node = { id: id, type: type };
    var f = fields || {};
    Object.keys(f).forEach(function (k) { node[k] = f[k]; });
    return node;
  }

  var SAMPLE_NODES = [
    dialogueNode('hello', 'line', {
      speaker: 'Friend', text: 'Hello! Good to see you.',
      voiceClip: 'clip: hello greeting (label only, no audio file)',
      next: 'choice1'
    }),
    dialogueNode('choice1', 'choice', {
      speaker: 'Friend', text: 'How do you answer?',
      choices: [
        { label: 'Say hello back', flag: 'greeted', relationshipChange: 1, next: 'warm' },
        { label: 'Just nod', flag: 'nodded', relationshipChange: 0, next: 'calm' }
      ]
    }),
    dialogueNode('warm', 'line', {
      speaker: 'Friend', text: 'Great, let us keep talking.',
      voiceClip: 'clip: warm reply (label only, no audio file)', next: null
    }),
    dialogueNode('calm', 'line', {
      speaker: 'Friend', text: 'No rush. Take your time.',
      voiceClip: 'clip: calm reply (label only, no audio file)', next: null
    })
  ];

  function createDialogueState(nodes) {
    var map = {};
    (nodes || SAMPLE_NODES).forEach(function (n) { map[n.id] = n; });
    return { nodes: map, currentId: 'hello', flags: {}, relationship: 0, history: [] };
  }

  function dialogueChoose(state, nodeId, choiceIndex) {
    if (!state || !state.nodes) return state;
    var node = state.nodes[nodeId];
    if (!node || !node.choices) return state;
    var choice = node.choices[choiceIndex];
    if (!choice) return state;
    if (choice.flag) state.flags[choice.flag] = true;
    if (choice.relationshipChange) state.relationship += choice.relationshipChange;
    state.history.push(nodeId + ' -> ' + choice.label);
    state.currentId = choice.next || null;
    return state;
  }

  // Camera: live is true ONLY when a real stream is actually running.
  // This lab never starts a stream, so live is always false here.
  function cameraState(input) {
    var inp = input || {};
    var on = !!inp.on;
    var permission = inp.permission || 'not asked';
    var streamActive = !!inp.streamActive;
    var live = on && streamActive;
    var label;
    if (!on) {
      label = 'camera off — camera permission not asked';
    } else if (!live) {
      label = 'camera on requested — not live yet. It needs your phone camera permission and stays on your device. No video leaves this device.';
    } else {
      label = 'camera tracking live on this device only';
    }
    return { on: on, permission: permission, streamActive: streamActive, live: live, label: label };
  }

  Lab.ScalingFaceLogic = {
    BLENDSHAPES: BLENDSHAPES,
    clamp01: clamp01,
    createFaceState: createFaceState,
    setBlendshape: setBlendshape,
    getBlendshape: getBlendshape,
    blinkNextDelay: blinkNextDelay,
    blinkDue: blinkDue,
    blinkClosed: blinkClosed,
    blinkTimer: blinkDue,
    gazeSaccade: gazeSaccade,
    emotionDecay: emotionDecay,
    PHONEME_TO_VISEME: PHONEME_TO_VISEME,
    phonemeToViseme: phonemeToViseme,
    dialogueNode: dialogueNode,
    SAMPLE_NODES: SAMPLE_NODES,
    createDialogueState: createDialogueState,
    dialogueChoose: dialogueChoose,
    cameraState: cameraState
  };
  var Logic = Lab.ScalingFaceLogic;

  // ---- Controls: plain words, real buttons, no model needed. ----
  var GROUPS = {
    'Eyes': ['eyeBlinkLeft', 'eyeBlinkRight', 'eyeWideLeft', 'eyeWideRight', 'eyeSquintLeft', 'eyeSquintRight', 'eyeLookUpLeft', 'eyeLookUpRight', 'eyeLookDownLeft', 'eyeLookDownRight', 'eyeLookInLeft', 'eyeLookInRight', 'eyeLookOutLeft', 'eyeLookOutRight'],
    'Brows': ['browDownLeft', 'browDownRight', 'browInnerUp', 'browOuterUpLeft', 'browOuterUpRight'],
    'Mouth': ['mouthSmileLeft', 'mouthSmileRight', 'mouthFrownLeft', 'mouthFrownRight', 'mouthPucker', 'mouthFunnel', 'mouthClose', 'mouthLeft', 'mouthRight', 'mouthDimpleLeft', 'mouthDimpleRight', 'mouthStretchLeft', 'mouthStretchRight', 'mouthRollLower', 'mouthRollUpper', 'mouthShrugLower', 'mouthShrugUpper', 'mouthPressLeft', 'mouthPressRight', 'mouthLowerDownLeft', 'mouthLowerDownRight', 'mouthUpperUpLeft', 'mouthUpperUpRight'],
    'Jaw': ['jawOpen', 'jawForward', 'jawLeft', 'jawRight'],
    'Cheeks': ['cheekPuff', 'cheekSquintLeft', 'cheekSquintRight', 'noseSneerLeft', 'noseSneerRight'],
    'Tongue': ['tongueOut']
  };
  var MAIN_SLIDERS = ['eyeBlinkLeft', 'eyeBlinkRight', 'eyeWideLeft', 'eyeWideRight', 'browInnerUp', 'jawOpen', 'mouthSmileLeft', 'mouthSmileRight', 'mouthFrownLeft', 'mouthFrownRight', 'mouthPucker', 'mouthFunnel', 'cheekPuff', 'tongueOut'];

  function mk(tag, text) {
    var el = document.createElement(tag);
    if (text !== undefined && text !== null) el.textContent = text;
    return el;
  }
  function plainButton(label, onClick) {
    if (Lab.ui && typeof Lab.ui.button === 'function') {
      try { var r = Lab.ui.button(label, onClick); if (r) return r; } catch (e) {}
    }
    var b = mk('button', label);
    if (b.addEventListener) b.addEventListener('click', onClick);
    return b;
  }
  function plainSlider(labelText, value, onChange) {
    if (Lab.ui && typeof Lab.ui.slider === 'function') {
      try { var r = Lab.ui.slider(labelText, 0, 1, value, onChange); if (r) return r; } catch (e) {}
    }
    var wrap = mk('div');
    var lab = mk('label', labelText + ': ');
    var input = document.createElement('input');
    input.type = 'range'; input.min = '0'; input.max = '1'; input.step = '0.01';
    input.value = String(value);
    var show = mk('span', String(value));
    function fire() {
      var v = clamp01(parseFloat(input.value));
      show.textContent = v.toFixed(2);
      onChange(v);
    }
    if (input.addEventListener) {
      input.addEventListener('input', fire);
      input.addEventListener('change', fire);
    }
    wrap.appendChild(lab); wrap.appendChild(input); wrap.appendChild(show);
    return wrap;
  }
  function plainRow(children) {
    if (Lab.ui && typeof Lab.ui.row === 'function') {
      try { var r = Lab.ui.row(children); if (r) return r; } catch (e) {}
    }
    var row = mk('div');
    children.forEach(function (c) { if (c) row.appendChild(c); });
    return row;
  }

  Lab.labs.scalingface = {
    title: 'Face & Voice',
    hint: 'Move the face with simple sliders, try a short chat, and turn phone face tracking on or off. Works with no model loaded — these are face numbers only.',
    buildControls: function (el, ctx) {
      var face = createFaceState();
      var gaze = { x: 0, y: 0 };
      var autoBlink = false;
      var nextBlinkMs = blinkNextDelay(0.5);
      var emotion = { strength: 0.5, decaySeconds: 1 };
      var dialogue = createDialogueState(SAMPLE_NODES);
      var subtitles = true;
      var camera = { on: false, permission: 'not asked', streamActive: false };

      var readout = mk('div', '');
      var blinkReadout = mk('div', '');
      var gazeReadout = mk('div', '');
      var emotionReadout = mk('div', '');
      var visemeReadout = mk('div', 'Mouth shape: silence — pick a sound below.');
      var dialogueText = mk('div', '');
      var dialogueChoices = mk('div', '');
      var flagsReadout = mk('div', '');
      var historyList = mk('ul', '');
      var cameraReadout = mk('div', '');

      function refreshFace() {
        var parts = BLENDSHAPES.map(function (n) { return n + ': ' + face.values[n].toFixed(2); });
        readout.textContent = 'All 52 face sliders: ' + parts.join(', ');
      }
      function refreshBlink() {
        blinkReadout.textContent = 'Next blink in about ' + (nextBlinkMs / 1000).toFixed(1) +
          ' seconds (blinks come every 3 to 6 seconds, eyes closed about 150 ms). Auto blink: ' + (autoBlink ? 'on' : 'off') + '.';
      }
      function refreshGaze() {
        gazeReadout.textContent = 'Looking: left/right ' + gaze.x.toFixed(2) + ', up/down ' + gaze.y.toFixed(2) + '.';
      }
      function refreshEmotion() {
        emotionReadout.textContent = 'Feeling strength: ' + emotion.strength.toFixed(2) + ', fade time: ' + emotion.decaySeconds.toFixed(1) + ' seconds.';
      }
      function refreshCamera() {
        cameraReadout.textContent = cameraState(camera).label;
      }
      function refreshDialogue() {
        var node = dialogue.currentId ? dialogue.nodes[dialogue.currentId] : null;
        dialogueText.textContent = subtitles
          ? (node ? (node.speaker ? node.speaker + ': ' : '') + node.text + (node.voiceClip ? ' [' + node.voiceClip + ']' : '') : 'Chat finished. Press Restart chat to play it again.')
          : 'Subtitles off — chat text hidden.';
        while (dialogueChoices.firstChild) dialogueChoices.removeChild(dialogueChoices.firstChild);
        if (node && node.type === 'choice' && node.choices) {
          node.choices.forEach(function (choice, i) {
            dialogueChoices.appendChild(plainButton(choice.label, function () {
              dialogueChoose(dialogue, node.id, i);
              refreshDialogue();
            }));
          });
        } else if (node && node.next) {
          dialogueChoices.appendChild(plainButton('Continue', function () {
            dialogue.history.push(node.id + ' -> continue');
            dialogue.currentId = node.next;
            refreshDialogue();
          }));
        } else if (!node) {
          dialogueChoices.appendChild(plainButton('Restart chat', function () {
            dialogue = createDialogueState(SAMPLE_NODES);
            refreshDialogue();
          }));
        }
        flagsReadout.textContent = 'Flags set: ' + Object.keys(dialogue.flags).join(', ') +
          ' — Friendship: ' + dialogue.relationship + '.';
        while (historyList.firstChild) historyList.removeChild(historyList.firstChild);
        dialogue.history.forEach(function (h) { historyList.appendChild(mk('li', h)); });
      }

      el.appendChild(mk('h3', 'Face sliders'));
      el.appendChild(mk('p', 'These are the 52 standard face sliders. The main ones are below. Press "Show all face sliders" to reach the rest, grouped by eyes, brows, mouth, jaw, cheeks, and tongue.'));
      MAIN_SLIDERS.forEach(function (name) {
        el.appendChild(plainSlider(name, 0, function (v) { setBlendshape(face, name, v); refreshFace(); }));
      });
      var allBox = mk('div');
      try { allBox.style.display = 'none'; } catch (e) {}
      Object.keys(GROUPS).forEach(function (group) {
        allBox.appendChild(mk('h4', group));
        GROUPS[group].forEach(function (name) {
          if (MAIN_SLIDERS.indexOf(name) !== -1) return;
          allBox.appendChild(plainSlider(name, 0, function (v) { setBlendshape(face, name, v); refreshFace(); }));
        });
      });
      el.appendChild(plainButton('Show all face sliders', function () {
        try { allBox.style.display = (allBox.style.display === 'none' ? 'block' : 'none'); } catch (e) {}
      }));
      el.appendChild(allBox);
      el.appendChild(readout);

      el.appendChild(mk('h3', 'Blink and gaze'));
      el.appendChild(plainRow([
        plainButton('Blink now', function () {
          setBlendshape(face, 'eyeBlinkLeft', 1); setBlendshape(face, 'eyeBlinkRight', 1);
          refreshFace();
          nextBlinkMs = blinkNextDelay(0.5); refreshBlink();
        }),
        plainButton('Auto blink on/off', function () { autoBlink = !autoBlink; refreshBlink(); }),
        plainButton('New blink timing', function () { nextBlinkMs = blinkNextDelay(Math.random()); refreshBlink(); })
      ]));
      el.appendChild(blinkReadout);
      el.appendChild(plainRow([
        plainButton('Look left', function () { gaze = gazeSaccade(gaze, -0.3, 0); refreshGaze(); }),
        plainButton('Look right', function () { gaze = gazeSaccade(gaze, 0.3, 0); refreshGaze(); }),
        plainButton('Look up', function () { gaze = gazeSaccade(gaze, 0, 0.3); refreshGaze(); }),
        plainButton('Look down', function () { gaze = gazeSaccade(gaze, 0, -0.3); refreshGaze(); }),
        plainButton('Look centre', function () { gaze = { x: 0, y: 0 }; refreshGaze(); }),
        plainButton('Quick glance', function () { gaze = gazeSaccade(gaze, (Math.random() - 0.5) * 0.6, (Math.random() - 0.5) * 0.4); refreshGaze(); })
      ]));
      el.appendChild(gazeReadout);

      el.appendChild(mk('h3', 'Feeling strength'));
      el.appendChild(plainSlider('Feeling strength', emotion.strength, function (v) { emotion.strength = v; refreshEmotion(); }));
      el.appendChild(plainSlider('Fade time (seconds, 0.5 to 2)', 0.33, function (v) {
        // Slider is 0-1; map it onto 0.5-2 seconds.
        emotion.decaySeconds = 0.5 + v * 1.5; refreshEmotion();
      }));
      el.appendChild(plainButton('Let feeling fade', function () {
        emotion.strength = emotionDecay(emotion.strength, 0.5, emotion.decaySeconds);
        refreshEmotion();
      }));
      el.appendChild(emotionReadout);

      el.appendChild(mk('h3', 'Lip sync: pick a sound'));
      el.appendChild(mk('p', 'Pick a sound and see the mouth shape it maps to. This uses our own sound-to-mouth-shape list.'));
      var phonemes = ['P', 'F', 'TH', 'T', 'S', 'K', 'CH', 'AA', 'EH', 'IH', 'OH', 'UW'];
      var phRow = [];
      phonemes.forEach(function (p) {
        phRow.push(plainButton(p, function () {
          visemeReadout.textContent = 'Sound ' + p + ' -> mouth shape: ' + phonemeToViseme(p) + '.';
        }));
      });
      el.appendChild(plainRow(phRow));
      el.appendChild(visemeReadout);

      el.appendChild(mk('h3', 'Short chat'));
      el.appendChild(mk('p', 'Sample chat only — the lines below are samples, not a real story. Choices set flags and change the friendship number.'));
      el.appendChild(plainButton('Subtitles on/off', function () { subtitles = !subtitles; refreshDialogue(); }));
      el.appendChild(dialogueText);
      el.appendChild(dialogueChoices);
      el.appendChild(flagsReadout);
      el.appendChild(mk('p', 'Chat history (you can read it again):'));
      el.appendChild(historyList);

      el.appendChild(mk('h3', 'Phone face tracking'));
      el.appendChild(mk('p', 'If you turn this on, it asks for your phone camera permission and stays on your device only. No video leaves this device. This lab does not start the camera by itself.'));
      el.appendChild(plainButton('Camera tracking on/off', function () {
        camera.on = !camera.on;
        if (camera.on) camera.permission = 'asked — waiting for permission';
        else camera.permission = 'not asked';
        camera.streamActive = false;
        refreshCamera();
      }));
      el.appendChild(cameraReadout);

      refreshFace(); refreshBlink(); refreshGaze(); refreshEmotion(); refreshDialogue(); refreshCamera();
    },
    onPointerDown: function () { return false; }
  };
})();
