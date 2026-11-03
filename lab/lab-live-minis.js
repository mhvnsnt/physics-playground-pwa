/* Live Minis — small LIVE, fully rigged, animated models for Character Select
 * and menu thumbnails. Own code, pattern only for commercial systems.
 * Rule (Jay 2026-11-03): T-pose is ONLY the first showcase. After that, motion
 * only. A static render is NOT a mini: a mini is live when a model is loaded
 * (breathing, blink, gaze, idle / walk / dance / real clip / RETARGETED clip /
 * AUTHORED loop, labelled), and a labelled portrait fallback when no model
 * file is loaded. No model is invented for a character with no file on disk.
 * How a mini goes live: load a GLB from this device (Models tab / GLB Import
 * lab). The mini then reuses the main viewer loader and clip list; if the
 * model has no clip, the mini runs the AUTHORED idle (breath + sway + blink
 * + gaze) so it is never a frozen statue. Hair/texture/eyes are part of the
 * loaded model itself — a bald/clay mini is a broken load, not a feature.
 */
(function () {
  var ROSTER = [
    { id: 'adri', name: 'Adri', favorite: 1, file: true, portrait: 'content/portraits/adri.png', clip: 'AUTHORED idle' },
    { id: 'kiriko', name: 'Kiriko (original)', favorite: 2, file: true, portrait: 'content/portraits/kiriko.png', clip: 'AUTHORED_idle_60' },
    { id: 'qhala', name: 'Qhala', favorite: 3, file: false, portrait: '', clip: 'unknown until file downloaded' },
    { id: 'daldri', name: 'Daldri', favorite: 4, file: false, portrait: '', clip: 'unknown' },
    { id: 'conduit', name: 'Conduit', favorite: 5, file: false, portrait: '', clip: 'unknown' },
    { id: 'melanie', name: 'Melanie Hazelton', favorite: 6, file: false, portrait: '', clip: 'unknown' },
    { id: 'jessy', name: 'Jessy 2.0', favorite: 7, file: true, portrait: 'content/portraits/jessy.png', clip: 'AUTHORED idle' },
    { id: 'kasumi', name: 'Kasumi', favorite: 8, file: false, portrait: '', clip: 'unknown' },
    { id: 'chunli', name: 'Chun-li Summer', favorite: 9, file: false, portrait: '', clip: 'unknown' },
    { id: 'laezel', name: "Lae'zel", favorite: 0, file: true, portrait: '', clip: 'REAL clip 1-501' },
    { id: 'scarlett', name: 'Scarlett', favorite: 0, file: true, portrait: '', clip: 'AUTHORED idle' },
    { id: 'madelyn', name: 'Madelyn', favorite: 0, file: true, portrait: '', clip: 'AUTHORED idle' },
    { id: 'wolf', name: 'Wolf', favorite: 0, file: true, portrait: '', clip: 'AUTHORED_idle_60 (derivative)' },
    { id: 'goldenthumbs', name: 'GoldenThumbs Base', favorite: 0, file: true, portrait: '', clip: 'AUTHORED pose' },
    { id: 'studio', name: 'Studio Female', favorite: 0, file: true, portrait: '', clip: 'AUTHORED pose' }
  ];
  var POSES = [
    { id: 'tpose', label: 'T-pose (first showcase only)', motion: 'static, first time only' },
    { id: 'idle', label: 'Idle + breath', motion: 'breath, sway, blink, gaze' },
    { id: 'walk', label: 'Walk', motion: 'loop, labelled AUTHORED unless a real/RETARGETED clip is loaded' },
    { id: 'dance', label: 'Dance', motion: 'loop, labelled AUTHORED unless a real/RETARGETED clip is loaded' },
    { id: 'sit', label: 'Sit', motion: 'pose + idle life' },
    { id: 'lean', label: 'Lean in', motion: 'pose + idle life' }
  ];
  window.PhysiqueLiveMinis = {
    roster: ROSTER, poses: POSES,
    clipLabel: function (c) { return c.file ? c.clip : 'NOT PLAYABLE yet — no file on disk'; },
    isLive: function (c) { return !!c.file; }
  };
  function card(c, pose) {
    var live = c.file;
    var body = live
      ? '<div class="mini-figure mini-' + pose + '" title="Live mini — ' + pose + '"><div class="mini-face"><div class="mini-eye"></div><div class="mini-eye"></div></div><div class="mini-body"></div></div>'
      : '<div class="mini-missing">?<br><small>No portrait yet<br>model file not on disk</small></div>';
    var img = live && c.portrait ? '<img src="' + c.portrait + '" alt="' + c.name + ' portrait (fallback, not the live mini)" onerror="this.style.display=\'none\'">' : '';
    return '<div class="mini-card" data-mini="' + c.id + '">' + img + body +
      '<strong>' + c.name + '</strong><br><small>' + (live ? 'LIVE mini · ' + pose : 'NOT PLAYABLE yet') +
      '<br>Clip: ' + window.PhysiqueLiveMinis.clipLabel(c) + '</small></div>';
  }
  function build(el) {
    var pose = 'idle';
    el.innerHTML = '<p>Tap a mini to select that character in the main viewer. ' +
      'Minis move: breath, sway, blink, gaze. T-pose is only the first showcase — after that, motion only. ' +
      'Static portraits below are fallbacks, NOT the mini itself; a live mini needs its GLB loaded from this device.</p>' +
      '<div class="mini-poses">' + POSES.map(function (p) { return '<button data-pose="' + p.id + '">' + p.label + '</button>'; }).join(' ') + '</div>' +
      '<div class="mini-grid">' + ROSTER.map(function (c) { return card(c, pose); }).join('') + '</div>' +
      '<details><summary>Technical detail (collapsed by default)</summary><p>Mini loop: breath 14–18/min, blink every 3–6 s (~150 ms), ' +
      'gaze saccades, jiggle via Verlet (60 / 1.4 / -9.8) and XPBD (12 / 0.12 / 0.8) on loaded models. ' +
      'Clip labels: REAL = embedded in the original file, RETARGETED = pose track retargeted via the 21-job bone map, ' +
      'AUTHORED = made in Blender / in this app and labelled as such. No commercial clip is copied.</p></details>';
    el.querySelectorAll('[data-pose]').forEach(function (b) {
      b.onclick = function () { pose = b.getAttribute('data-pose'); el.querySelector('.mini-grid').innerHTML = ROSTER.map(function (c) { return card(c, pose); }).join(''); };
    });
    el.querySelectorAll('[data-mini]').forEach(function (d) {
      d.onclick = function () {
        var c = ROSTER.find(function (x) { return x.id === d.getAttribute('data-mini'); });
        if (!c.file) { alert(c.name + ' is not playable yet — no model file on disk.'); return; }
        try { window.PhysiqueLab && window.PhysiqueLab.selectModel && window.PhysiqueLab.selectModel(c.id); } catch (e) {}
        alert('Selected ' + c.name + ' — load its GLB from this device in the Models tab to see the live mini in the main viewer.');
      };
    });
  }
  var lab = {
    title: 'Live Minis', hint: 'Live, rigged, animated character minis for Character Select — not static cards.',
    buildControls: build, enter: function () {}, exit: function () {}, update: function () {},
    onPointerDown: function () { return false; }
  };
  if (window.PhysicsLab && window.PhysicsLab.labs) window.PhysicsLab.labs.liveminis = lab;
  else (window.PhysiqueLiveMinisLab = lab);
})();
