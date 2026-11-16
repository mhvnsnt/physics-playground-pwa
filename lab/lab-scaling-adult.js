/* Physique Lab - Relationships & Scenes (adult / mature, system numbers only).
   Adults only, consensual framing. No model, texture, clip, outfit or
   voice line is claimed to exist. Everything works with no model loaded:
   numbers, states and saved steps only. No commercial file, code or art
   is copied here; behaviour is rebuilt in our own code. */
(function () {
  'use strict';
  if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;

  function clamp(v, lo, hi) {
    v = Number(v);
    if (!isFinite(v)) v = 0;
    return v < lo ? lo : (v > hi ? hi : v);
  }
  function clamp01(v) { return clamp(v, 0, 1); }
  function trackValue(t) {
    if (t && typeof t === 'object') return Number(t.value) || 0;
    return Number(t) || 0;
  }

  // ---- Pure logic: no DOM, no model needed ----
  var Logic = {
    trackMove: function (track, delta) {
      var next = clamp(trackValue(track) + (Number(delta) || 0), -100, 100);
      if (track && typeof track === 'object') track.value = next;
      return next;
    },
    trackDecay: function (track, daysSinceContact, graceDays) {
      var v = trackValue(track);
      var days = Number(daysSinceContact) || 0;
      var grace = Number(graceDays) || 0;
      if (days <= grace) return v;
      var excess = days - grace;
      var next = v > 0 ? Math.max(0, v - excess) : Math.min(0, v + excess);
      if (track && typeof track === 'object') track.value = next;
      return next;
    },
    consentSet: function (state, value) {
      var ok = ['given', 'paused', 'withdrawn', 'not set'];
      if (ok.indexOf(value) === -1) return state;
      return value;
    },
    consentCanProceed: function (state) {
      // Only 'given' lets an interaction go ahead. Paused, withdrawn
      // and not set all block it. Stop / pause controls are separate
      // and are never blocked by this check.
      return state === 'given';
    },
    outfitSave: function (outfits, name, coords) {
      if (!outfits || typeof outfits !== 'object') outfits = {};
      if (!name) return outfits;
      var copy = {};
      Object.keys(coords || {}).forEach(function (k) { copy[k] = clamp01(coords[k]); });
      outfits[name] = copy;
      return outfits;
    },
    outfitSwap: function (outfits, name) {
      if (!outfits || !outfits[name]) return null;
      var copy = {};
      Object.keys(outfits[name]).forEach(function (k) { copy[k] = outfits[name][k]; });
      return copy;
    },
    sceneAddStep: function (scene, step) {
      if (!step) return scene;
      if (Array.isArray(scene)) { scene.push(step); return scene; }
      if (!scene.steps) scene.steps = [];
      scene.steps.push(step);
      return scene;
    },
    scenePlayStep: function (scene, index) {
      var steps = Array.isArray(scene) ? scene : (scene && scene.steps) || [];
      var i = Number(index) || 0;
      if (i < 0 || i >= steps.length) return null;
      return steps[i];
    },
    pokeResponse: function (intensity) {
      var s = clamp01(intensity);
      return {
        intensity: s,
        lagMs: Math.round(60 + s * 60),
        settleMs: Math.round(300 + s * 400)
      };
    },
    frameAdvantage: function (attackerRecovery, defenderHitstun) {
      return (Number(defenderHitstun) || 0) - (Number(attackerRecovery) || 0);
    },
    isCombo: function (nextStartup, hitstun) {
      return (Number(nextStartup) || 0) < (Number(hitstun) || 0);
    },
    campTalk: function (state, memberId) {
      if (!state || typeof state !== 'object') state = {};
      if (!state.talked) state.talked = {};
      state.talked[memberId] = (state.talked[memberId] || 0) + 1;
      return { memberId: memberId, talks: state.talked[memberId] };
    }
  };
  window.PhysicsLab.ScalingAdultLogic = Logic;

  // ---- Controls ----
  Lab.labs.scalingadult = {
    title: 'Relationships & Scenes',
    hint: 'Friendship and romance, outfits, scenes, gentle touch, practice fights and camp life. Works with no model loaded.',
    buildControls: function (el, ctx) {
      if (!el || !el.appendChild) return;
      var useUi = Lab.ui && typeof Lab.ui.slider === 'function' &&
        typeof Lab.ui.button === 'function' && typeof Lab.ui.row === 'function';
      if (useUi) {
        // Lab.ui present in the real app: still fall through to the plain
        // controls below so every button is wired the same way. The plain
        // path is the tested path and works with or without Lab.ui.
      }
      function mk(tag, text) {
        var n = document.createElement(tag);
        if (text !== undefined && text !== null) n.textContent = text;
        return n;
      }
      function btn(label, fn) {
        var b = mk('button', label);
        if (b.addEventListener) b.addEventListener('click', fn);
        return b;
      }
      function numInput(value, min, max, step) {
        var i = mk('input');
        i.type = 'number';
        i.value = String(value);
        if (min !== undefined) i.min = String(min);
        if (max !== undefined) i.max = String(max);
        if (step !== undefined) i.step = String(step);
        return i;
      }
      function rangeInput(value, min, max, step) {
        var i = mk('input');
        i.type = 'range';
        i.value = String(value);
        i.min = String(min); i.max = String(max); i.step = String(step);
        return i;
      }
      function textInput(value) {
        var i = mk('input');
        i.type = 'text';
        i.value = value || '';
        return i;
      }
      function section(title) {
        var h = mk('h3', title);
        el.appendChild(h);
        return h;
      }
      function para(text) {
        var p = mk('p', text);
        el.appendChild(p);
        return p;
      }
      function row() {
        var d = mk('div');
        el.appendChild(d);
        return d;
      }
      try { el.innerHTML = ''; } catch (e) { /* stub containers have no innerHTML */ }

      // State
      var consent = 'not set';
      var friendship = 0, romance = 0;
      var morphs = { 'Body shape': 0.5, 'Height': 0.5, 'Hair length': 0.5, 'Eye size': 0.5 };
      var outfits = {};
      var favourites = [];
      var outfitsByActivity = {};
      var sceneSteps = [];
      var savedScenes = [];
      var playIndex = 0;
      var gazeOn = false;
      var pokeIntensity = 0.5;
      var collected = 0;
      var talks = {};

      // --- Consent: ALWAYS at the top ---
      section('Consent — always shown');
      var consentReadout = para('Consent: not set. Nothing romantic or touch-based runs until consent is given.');
      var consentRow = row();
      function setConsent(v) {
        consent = Logic.consentSet(consent, v);
        consentReadout.textContent = 'Consent: ' + consent +
          (consent === 'given' ? '. Interactions may go ahead.' :
           consent === 'paused' ? '. Paused. Nothing new starts.' :
           consent === 'withdrawn' ? '. Withdrawn. Nothing new starts.' :
           '. Not set. Nothing new starts until consent is given.');
      }
      ['given', 'paused', 'withdrawn', 'not set'].forEach(function (v) {
        consentRow.appendChild(btn('Consent: ' + v, function () { setConsent(v); }));
      });
      // Stop always works, even when consent is withdrawn or not set.
      consentRow.appendChild(btn('Stop', function () {
        consent = 'paused';
        consentReadout.textContent = 'Consent: paused. Stopped. Nothing new starts.';
      }));
      para('Stop and pause are always available. They are never blocked.');

      // --- Relationships ---
      section('Friendship and romance');
      para('Friendship and romance are two separate scores, each from -100 to +100.');
      var friendReadout = para('Friendship: 0');
      var romanceReadout = para('Romance: 0');
      var friendSlider = rangeInput(0, -100, 100, 1);
      var romanceSlider = rangeInput(0, -100, 100, 1);
      var fRow = row(); fRow.appendChild(mk('span', 'Friendship ')); fRow.appendChild(friendSlider);
      var rRow = row(); rRow.appendChild(mk('span', 'Romance ')); rRow.appendChild(romanceSlider);
      if (friendSlider.addEventListener) friendSlider.addEventListener('input', function () {
        friendship = Logic.trackMove(friendship, 0);
        friendship = clamp(Number(friendSlider.value) || 0, -100, 100);
        friendReadout.textContent = 'Friendship: ' + friendship;
      });
      if (romanceSlider.addEventListener) romanceSlider.addEventListener('input', function () {
        romance = clamp(Number(romanceSlider.value) || 0, -100, 100);
        romanceReadout.textContent = 'Romance: ' + romance;
      });
      var relRow = row();
      relRow.appendChild(btn('Give a gift (+10 friendship)', function () {
        friendship = Logic.trackMove(friendship, 10);
        friendSlider.value = String(friendship);
        friendReadout.textContent = 'Friendship: ' + friendship;
      }));
      relRow.appendChild(btn('Kind choice (+10 romance)', function () {
        if (!Logic.consentCanProceed(consent)) {
          romanceReadout.textContent = 'Romance: ' + romance + ' — blocked: consent is ' + consent + '. Set consent to given first.';
          return;
        }
        romance = Logic.trackMove(romance, 10);
        romanceSlider.value = String(romance);
        romanceReadout.textContent = 'Romance: ' + romance;
      }));
      relRow.appendChild(btn('Go on a date (timed, +10 each)', function () {
        if (!Logic.consentCanProceed(consent)) {
          romanceReadout.textContent = 'Romance: ' + romance + ' — date blocked: consent is ' + consent + '.';
          return;
        }
        friendship = Logic.trackMove(friendship, 10);
        romance = Logic.trackMove(romance, 10);
        friendSlider.value = String(friendship);
        romanceSlider.value = String(romance);
        friendReadout.textContent = 'Friendship: ' + friendship + ' (date done)';
        romanceReadout.textContent = 'Romance: ' + romance + ' (date done)';
      }));
      relRow.appendChild(btn('Time passes: 7 days, grace 3 days', function () {
        friendship = Logic.trackDecay(friendship, 7, 3);
        romance = Logic.trackDecay(romance, 7, 3);
        friendSlider.value = String(friendship);
        romanceSlider.value = String(romance);
        friendReadout.textContent = 'Friendship: ' + friendship + ' (after waiting)';
        romanceReadout.textContent = 'Romance: ' + romance + ' (after waiting)';
      }));
      para('Jealousy and rivalry, anniversaries and choice flags are tracked as plain notes below.');
      var flagsReadout = para('Notes: no rivalry noted, no anniversary yet, no special choice flagged.');
      var flagRow = row();
      flagRow.appendChild(btn('Mark an anniversary', function () {
        flagsReadout.textContent = 'Notes: anniversary marked. Friendship ' + friendship + ', romance ' + romance + '.';
      }));
      flagRow.appendChild(btn('Note a rivalry', function () {
        flagsReadout.textContent = 'Notes: rivalry noted between party members. Scores unchanged.';
      }));

      // --- Maker / wardrobe ---
      section('Outfits — one slider, one shape');
      para('Each slider below is one named shape, from 0 to 1. Numbers only when no model is loaded.');
      var morphSliders = {};
      Object.keys(morphs).forEach(function (name) {
        var s = rangeInput(morphs[name], 0, 1, 0.01);
        morphSliders[name] = s;
        var d = row(); d.appendChild(mk('span', name + ' ')); d.appendChild(s);
        if (s.addEventListener) s.addEventListener('input', function () {
          morphs[name] = clamp01(Number(s.value) || 0);
        });
      });
      var outfitName = textInput('Everyday look');
      var outfitReadout = para('Outfit: none saved yet. Current shapes are numbers only.');
      var outfitRow = row();
      outfitRow.appendChild(mk('span', 'Outfit name ')); outfitRow.appendChild(outfitName);
      outfitRow.appendChild(btn('Save outfit', function () {
        var name = outfitName.value || 'Unnamed outfit';
        Logic.outfitSave(outfits, name, morphs);
        outfitReadout.textContent = 'Outfit saved: ' + name + '. Saved outfits: ' + Object.keys(outfits).join(', ') + '.';
      }));
      outfitRow.appendChild(btn('Swap to saved outfit', function () {
        var name = outfitName.value || '';
        var got = Logic.outfitSwap(outfits, name);
        if (!got) { outfitReadout.textContent = 'No saved outfit called "' + name + '". Save one first.'; return; }
        morphs = got;
        Object.keys(morphSliders).forEach(function (k) { if (got[k] !== undefined) morphSliders[k].value = String(got[k]); });
        outfitReadout.textContent = 'Outfit swapped to: ' + name + ' (no reload needed).';
      }));
      outfitRow.appendChild(btn('Favourite this outfit', function () {
        var name = outfitName.value || '';
        if (favourites.indexOf(name) === -1) favourites.push(name);
        outfitReadout.textContent = 'Favourites: ' + favourites.join(', ') + '.';
      }));
      var activityInput = textInput('Party');
      var activityReadout = para('Outfit per activity: none set yet.');
      var actRow = row();
      actRow.appendChild(mk('span', 'Activity ')); actRow.appendChild(activityInput);
      actRow.appendChild(btn('Set outfit for this activity', function () {
        var act = activityInput.value || 'Everyday';
        outfitsByActivity[act] = outfitName.value || '';
        activityReadout.textContent = 'Outfit per activity: ' + act + ' uses "' + outfitsByActivity[act] + '".';
      }));
      actRow.appendChild(btn('Show outfit for this activity', function () {
        var act = activityInput.value || 'Everyday';
        activityReadout.textContent = 'Outfit for ' + act + ': ' + (outfitsByActivity[act] || 'none set yet') + '.';
      }));

      // --- Scene authoring ---
      section('Make a scene');
      para('Place characters, props and lights, pick poses and clips by name, set a camera path, save it, then step through it. Playback steps through saved steps and labels only — it never claims a clip plays when no clip is loaded.');
      var stepName = textInput('Character at centre');
      var sceneReadout = para('Scene steps: none yet.');
      var sceneRow = row();
      sceneRow.appendChild(mk('span', 'Step label ')); sceneRow.appendChild(stepName);
      function addStep(kind) {
        var label = stepName.value || kind;
        Logic.sceneAddStep(sceneSteps, kind + ': ' + label);
        playIndex = 0;
        sceneReadout.textContent = 'Scene steps (' + sceneSteps.length + '): ' + sceneSteps.join(' | ') + '.';
      }
      sceneRow.appendChild(btn('Add character step', function () { addStep('Character'); }));
      sceneRow.appendChild(btn('Add prop step', function () { addStep('Prop'); }));
      sceneRow.appendChild(btn('Add light step', function () { addStep('Light'); }));
      sceneRow.appendChild(btn('Add camera path step', function () { addStep('Camera path'); }));
      var playRow = row();
      playRow.appendChild(btn('Save scene', function () {
        savedScenes.push(sceneSteps.slice());
        sceneReadout.textContent = 'Scene saved (' + savedScenes.length + ' saved). Steps: ' + sceneSteps.join(' | ') + '.';
      }));
      playRow.appendChild(btn('Play next step', function () {
        var step = Logic.scenePlayStep(sceneSteps, playIndex);
        if (!step) { sceneReadout.textContent = 'No more steps. Saved steps: ' + sceneSteps.length + '.'; playIndex = 0; return; }
        sceneReadout.textContent = 'Step ' + (playIndex + 1) + ' of ' + sceneSteps.length + ': ' + step + '.';
        playIndex += 1;
      }));
      playRow.appendChild(btn('Start playback again', function () {
        playIndex = 0;
        sceneReadout.textContent = 'Playback back at step 1. Press Play next step.';
      }));

      // --- VR presence / touch ---
      section('Touch and looking at you');
      var gazeReadout = para('Gaze: character is not looking at you yet.');
      var pokeReadout = para('Poke: no poke yet. Lag and settle shown in milliseconds.');
      var pokeSlider = rangeInput(0.5, 0, 1, 0.01);
      var pokeRow = row(); pokeRow.appendChild(mk('span', 'Poke strength ')); pokeRow.appendChild(pokeSlider);
      if (pokeSlider.addEventListener) pokeSlider.addEventListener('input', function () {
        pokeIntensity = clamp01(Number(pokeSlider.value) || 0);
      });
      var touchRow = row();
      touchRow.appendChild(btn('Look at me', function () {
        gazeOn = !gazeOn;
        gazeReadout.textContent = gazeOn ? 'Gaze: character looks at you and follows your view.' : 'Gaze: character looks away.';
      }));
      touchRow.appendChild(btn('Poke', function () {
        if (!Logic.consentCanProceed(consent)) {
          pokeReadout.textContent = 'Poke blocked: consent is ' + consent + '. Set consent to given first, or use Stop.';
          return;
        }
        var r = Logic.pokeResponse(pokeIntensity);
        pokeReadout.textContent = 'Poke strength ' + r.intensity + ': reacts after ' + r.lagMs + ' ms, settles after ' + r.settleMs + ' ms. Hands can grab props (numbers only, no model loaded).';
      }));
      para('On your phone: tap = poke, drag = turn around the character, pinch = zoom, double-tap = frame the character.');
      para('VR note: WebXR VR is a future lane only. VR does NOT work on the phone now, and this screen does not claim it does.');

      // --- M-rated action / fight layer (labelled sample only) ---
      section('Practice fight — sample only');
      para('Sample only. This is not a real move from any game, and no real move name is used here.');
      var startupInput = numInput(5, 0, 60, 1);
      var activeInput = numInput(3, 0, 60, 1);
      var recoveryInput = numInput(12, 0, 60, 1);
      var hitstunInput = numInput(20, 0, 120, 1);
      var nextStartupInput = numInput(8, 0, 60, 1);
      var fightReadout = para('Frames at 60 per second: 1 frame = 16.7 ms. Advantage and combo not checked yet.');
      var fightRow = row();
      fightRow.appendChild(mk('span', 'Startup ')); fightRow.appendChild(startupInput);
      fightRow.appendChild(mk('span', ' Active ')); fightRow.appendChild(activeInput);
      fightRow.appendChild(mk('span', ' Recovery ')); fightRow.appendChild(recoveryInput);
      var fightRow2 = row();
      fightRow2.appendChild(mk('span', 'Hitstun ')); fightRow2.appendChild(hitstunInput);
      fightRow2.appendChild(mk('span', ' Next startup ')); fightRow2.appendChild(nextStartupInput);
      var fightBtnRow = row();
      fightBtnRow.appendChild(btn('Check advantage and combo', function () {
        var adv = Logic.frameAdvantage(Number(recoveryInput.value) || 0, Number(hitstunInput.value) || 0);
        var combo = Logic.isCombo(Number(nextStartupInput.value) || 0, Number(hitstunInput.value) || 0);
        fightReadout.textContent = 'Sample: startup ' + startupInput.value + ', active ' + activeInput.value +
          ', recovery ' + recoveryInput.value + ' frames. Advantage: ' + adv + ' frames. Combo if next startup is less than hitstun: ' +
          (combo ? 'yes, combo' : 'no, not a combo') + '. 1 frame = 16.7 ms at 60 per second. Input is buffered for about 5 frames.';
      }));

      // --- Camp / party ---
      section('Camp and party');
      para('A camp hub where party members wait, walk up and talk, and a quest marker sends you out. The party slowly collects things over time.');
      var questReadout = para('Quest marker: go to the garden outside camp.');
      var campReadout = para('Party: no one talked to yet. Collected: 0.');
      var campRow = row();
      ['Alex', 'Sam', 'Jo'].forEach(function (name) {
        campRow.appendChild(btn('Talk to ' + name, function () {
          var holder = { talked: talks };
          var r = Logic.campTalk(holder, name);
          talks = holder.talked;
          campReadout.textContent = 'Talked to ' + name + ' ' + r.talks + ' time(s). Collected: ' + collected + '.';
          questReadout.textContent = 'Quest marker: ' + name + ' talked to you. Next: go to the garden outside camp.';
        }));
      });
      var campRow2 = row();
      campRow2.appendChild(btn('Wait an hour — party collects', function () {
        collected += 1;
        campReadout.textContent = 'Party collected over time. Collected: ' + collected + '.';
      }));
      campRow2.appendChild(btn('Check quest marker', function () {
        questReadout.textContent = 'Quest marker: go to the garden outside camp. Party members are idling at camp.';
      }));
    },
    onPointerDown: function () { return false; }
  };
})();
