/* Animation Library lab — browser for the library in content/animation-library.json.
 * Counts from that file: 10 clips counted, 18 characters listed, 7 still missing,
 * 11 found-but-not-counted, 14 video pose sources (videos 1-14).
 * Labels: REAL = embedded in original, RETARGETED = pose track via 21-job map,
 * AUTHORED = made in Blender / in this app. No clip is claimed for a character
 * with 0 clips (Jessy 2.0, Qhala, Daldri, Conduit and others in that file).
 * Tap handler returns false so OrbitControls keeps the camera.
 */
(function () {
  'use strict';
  if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
  var Lab = window.PhysicsLab;
  var lab = {
    title: 'Animation Library',
    hint: 'Search and filter clips by character and source. Play needs a loaded model with that clip — this panel never fakes a clip.',
    buildControls: function (el) {
      var p = document.createElement('p');
      p.textContent = 'Library (from content/animation-library.json): 10 clips counted across 18 characters. Lae’zel: 1 REAL clip (BG3 Scene excerpt). Kiriko: 2 (1 RETARGETED spine-stretch + 1 AUTHORED idle). Adri, Astra, BuildABod, GoldenThumbs, Ann, Rahkasa, Wolf: 1 AUTHORED idle each. Jessy 2.0, Qhala, Daldri, Conduit and others: 0 clips yet — listed as missing, not playable. Videos 1–14 are pose sources, not clips until retargeted and baked.';
      el.appendChild(p);
      var note = document.createElement('p');
      note.textContent = 'How top games organise this (pattern only): Fortnite Locker (outfits / emotes / wraps / loadouts / favourites), Sims Gallery (households / lots / rooms), Stardew saves (name / date / summary). This library uses the same shape: character → clip → source → frames → loopable → favourite, with search + filter by character/move/source.';
      el.appendChild(note);
      if (window.AnimationLibrary && window.AnimationLibrary.mount) {
        var div = document.createElement('div'); div.id = 'animation-library'; el.appendChild(div);
        try { window.AnimationLibrary.mount(div); } catch (e) { /* panel above stays */ }
      }
    },
    onPointerDown: function () { return false; }
  };
  Lab.labs.animlib = lab;
})();
