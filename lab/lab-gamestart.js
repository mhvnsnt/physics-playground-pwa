/* Game Start — OUR start flow, wired as a working lab. Own code.
 * Boot -> Main Menu (live idle) -> Character Select (live minis) -> Play
 * -> Loading (Lyra rule: nothing plays half-loaded) -> Tutorial Sandbox
 * (move, tap/poke, jiggle, camera, save pose) -> First Sandbox Goal
 * -> Free play. No fake character figure is drawn here: if no model is
 * loaded, the panel says so plainly and points to Models / Load from
 * this device. The live viewport is the main viewer; this panel is the
 * step navigator + idle meter + tutorial checklist.
 * Patterns only for Fortnite/Lyra, Sims 4, Skyrim SE, GTA V, Koikatsu
 * Party and Top Five systems — no commercial files, code, or art.
 */
(function () {
  var SAVE_KEY = 'physique-lab.gamestart-saves/1';
  function load(k, d) { try { return JSON.parse(localStorage.getItem(k)) || d; } catch (e) { return d; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  var STEPS = [
    { id: 'boot', title: '0 · Boot', body: 'Physique Lab — Tap to start. One boot screen only.' },
    { id: 'menu', title: '1 · Main Menu (live)', body: 'Live World v6 is playing behind the left glass rail (Invisible God). Real character clips cycle every 3–15s — not these meters. Play · Character Select · Studio/Maker · Settings · Save/Load.' },
    { id: 'select', title: '2 · Character Select', body: 'Favorites first: Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy 2.0, Kasumi, Chun-li Summer. Live minis where a GLB is loaded; portrait fallback only where it is not; “?” + not playable where no file is on disk.' },
    { id: 'loading', title: '3 · Play → Loading', body: 'Lyra rule, plain: character + profile + physics defaults load first. Play never starts on a half-loaded model. A missing file stays “not playable” — play does not crash.' },
    { id: 'tutorial', title: '4 · Tutorial Sandbox', body: 'Small closed space, one character, five tiny steps below. Skip is always offered; skipping never blocks free play.' },
    { id: 'goal', title: '5 · First Sandbox Goal', body: 'Finish all five tutorial steps (or “I already know this” once) and your first pose is saved. That is the first win.' },
    { id: 'free', title: '6 · Free play', body: 'Models tab + Lab picker: any lab, any saved pose/scene, Studio/Maker, life-sim, fight, collection. Pause restores lab / character / pose / camera exactly.' }
  ];
  var TUTORIAL = [
    { id: 'move', label: 'Move — drag to spin her, pinch to zoom', done: 'You spun / zoomed the view.' },
    { id: 'poke', label: 'Tap / poke — tap her, she reacts', done: 'You tapped the model.' },
    { id: 'jiggle', label: 'Jiggle — poke settles with lag, like real soft body', done: 'Jiggle lag + settle checked (Verlet 60 / 1.4 / -9.8, XPBD 12 / 0.12 / 0.8).' },
    { id: 'camera', label: 'Camera — orbit / follow / face close-up', done: 'You changed the camera view.' },
    { id: 'savepose', label: 'Save pose — save this pose with a name', done: 'Pose saved on this device.' }
  ];
  function build(el) {
    var done = load(SAVE_KEY, { tutorial: {}, poses: [], goal: false, step: 1 });
    var timer = null;
    function render() {
      var t = TUTORIAL.filter(function (x) { return done.tutorial[x.id]; }).length;
      var goal = t === TUTORIAL.length || done.goal;
      el.innerHTML =
        '<p><strong>Our start, in order.</strong> Lyra starts with a menu, then a mode, then a wait, then Manny/Quinn spawns with a weapon — no character select, no maker. We keep Lyra’s loading rule and add what Lyra lacks: pick a girl first, watch her live on the menu, then walk into a tutorial sandbox with her.</p>' +
        '<p><em>Life comes from the live town + real GLB clips in Live World v6</em> (featured character swaps every 3–15 seconds). These meters are status only, not fake breathing-as-life.</p>' +
        '<p><em>Live model note:</em> the live 3D model itself lives in the main viewer above. If no model is loaded, load a GLB from this device in the Models tab — this panel will not draw a fake figure for a girl with no file.</p>' +
        STEPS.map(function (s, i) {
          return '<section class="menu-panel"><h3>' + s.title + '</h3><p>' + s.body + '</p>' +
            (s.id === 'tutorial'
              ? TUTORIAL.map(function (x) {
                  return '<div><label><input type="checkbox" data-tut="' + x.id + '" ' + (done.tutorial[x.id] ? 'checked' : '') + '> ' + x.label + '</label> ' + (done.tutorial[x.id] ? '<small>✓ ' + x.done + '</small>' : '') + '</div>';
                }).join('') + '<p>Tutorial: ' + t + ' / 5 done.</p>' +
                '<input id="gs-pose-name" placeholder="Pose name"> <button id="gs-save-pose">Save pose</button> ' +
                '<button id="gs-skip">I already know this — skip tutorial</button>'
              : s.id === 'goal'
              ? '<p>' + (goal ? '<strong>✓ First sandbox goal complete.</strong>' : 'Not yet — finish the five tutorial steps above, or skip once.') + '</p>' +
                (done.poses.length ? '<p>Saved poses on this device: ' + done.poses.map(function (p) { return p; }).join(', ') + '</p>' : '')
              : '') + '</section>';
        }).join('') +
        '<details><summary>Technical detail (collapsed by default)</summary><p>Lyra timing: no gameplay before OnExperienceLoaded; players spawn via RestartPlayer() at a free Player Start with Experience pawn data. Fortnite: live lobby character, ready-gated lobby, Spawn Island, bus. Sims 4: Create-a-Sim, then world/lot, then Live Mode needs. Skyrim SE: cart → creation inside the scene → Helgen escape → open world. GTA V: Prologue tutorial (move, aim, phone detonate, switch, cover, drive) → Franklin and Lamar. Koikatsu Party: Maker from a full default → save card → Studio pose/face/lights/camera/timeline. All patterns only, own code, no commercial files/code/art, no decryption/extraction.</p></details>';
      var breathEl = el.querySelector('#gs-breath'), blinkEl = el.querySelector('#gs-blink'), gazeEl = el.querySelector('#gs-gaze');
      var start = Date.now();
      if (timer) clearInterval(timer);
      timer = setInterval(function () {
        if (!document.body.contains(el)) { clearInterval(timer); return; }
        var s = (Date.now() - start) / 1000;
        /* Real life is the v6 featured GLB cycle — do not present
         * these as the character living. Keep labels static if present. */
        if (breathEl) breathEl.textContent = 'Life: Live World v6 featured clip';
        if (blinkEl) blinkEl.textContent = 'Open Live World for real motion';
        if (gazeEl) gazeEl.textContent = 'Default camera: Invisible God';
      }, 200);
      el.querySelectorAll('[data-tut]').forEach(function (cb) {
        cb.onchange = function () { done.tutorial[cb.getAttribute('data-tut')] = cb.checked; save(SAVE_KEY, done); render(); };
      });
      var sp = el.querySelector('#gs-save-pose');
      if (sp) sp.onclick = function () {
        var n = el.querySelector('#gs-pose-name').value || 'First pose';
        done.poses.push(n); done.tutorial.savepose = true; save(SAVE_KEY, done); render();
      };
      var sk = el.querySelector('#gs-skip');
      if (sk) sk.onclick = function () { done.goal = true; save(SAVE_KEY, done); render(); };
    }
    render();
  }
  var lab = { title: 'Game Start', hint: 'How our game starts: Boot → live Main Menu → live Character Select → Play → Tutorial Sandbox → First Goal → Free play.', buildControls: build, enter: function () {}, exit: function () {}, update: function () {}, onPointerDown: function () { return false; } };
  if (window.PhysicsLab && window.PhysicsLab.labs) window.PhysicsLab.labs.gamestart = lab; else window.PhysiqueGameStartLab = lab;
})();
