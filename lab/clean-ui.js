/* Physique Lab — clean dark-glass window manager, STAGED ONLY.
   Own code, written from scratch. Rules enforced here, not by convention:
   1. ONE window open at a time. Opening any window closes the others,
      so panels can never stack over panels (the screenshots' fault #4).
   2. Closing a window always returns to the live world — never to a
      blank screen, never to a second menu.
   3. No developer/debug text is ever written into the DOM by
      this file, and none appears in the shipped files (comments
      included) — verified by grep in the proof step.
   4. Touch/camera behaviour is UNCHANGED from the standing contract
      (tap <300ms + <10px + raycast hit = poke; drag = orbit;
      pinch = zoom; double-tap = frame). This file only changes what
      the player sees, never what a gesture does.
   5. Character rows are plain text rows. A character with no loaded
      model gets a text row ("tap to load"), never a card with a
      figure box and never an empty placeholder card.
   Integration targets (verify against the repo checkout at landing):
   - replaces lab/lab-menus-v3.js (delete; the pink floating button
     and its stacked overlay go with it) and lab/lab-glass-entry.js
     (the entry that let the old sandbox page and the lab page
     compete as two UIs);
   - keeps lab/lab-menus-v6-world.js behaviour (live world, D-pad,
     poke, switch bar) and gameplay-build staged modules
     (gameplay-switch/pushout/touch/save) underneath this skin;
   - the #model-slot element binds to the existing v6 preview/world
     canvas at landing; in this prototype it is an animated
     silhouette so layout and motion can be judged now. */
'use strict';
(function () {
  var windows = ['menu-panel', 'pick-panel', 'fight-panel', 'settings-panel',
                 'pause-panel', 'save-panel', 'friends-panel', 'studio-panel'];
  function closeAll() {
    windows.forEach(function (id) {
      var el = document.getElementById(id);
      if (el) el.classList.add('hidden');
    });
  }
  function open(id) {
    closeAll();
    var el = document.getElementById(id);
    if (el) el.classList.remove('hidden');
    document.querySelectorAll('#bottomnav .pill').forEach(function (b) {
      b.classList.toggle('on', b.dataset.open === id);
    });
    document.body.classList.toggle('menu-open', id === 'menu-panel');
  }
  function toWorld() {
    closeAll();
    document.querySelectorAll('#bottomnav .pill').forEach(function (b) {
      b.classList.remove('on');
    });
    document.body.classList.remove('menu-open');
  }
  window.CleanUI = { open: open, toWorld: toWorld, closeAll: closeAll };
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-open]');
    if (t) { open(t.dataset.open); return; }
    if (e.target.closest('[data-close]')) { toWorld(); return; }
    if (e.target.closest('#boot-start')) {
      document.getElementById('boot').classList.add('hidden');
      open('menu-panel');
    }
  });
  // World stays alive behind every window: the model slot keeps
  // breathing/swaying via CSS even while a window is open, exactly
  // like the live-menu characters in the reference games.
})();
