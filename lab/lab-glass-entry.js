/* Physique Lab — Glass entry (RESTORE-GLASS, live at v53 2026-11-04; LAND-FOLD 2026-11-04: header wording corrected — the file IS pushed, the old 'NOT pushed' note was stale).
 * Problem it fixes: today a phone can land on the bare old shell
 * (Models/Lab/Library/Archive/About tab bar, "Pick a model, then a lab",
 * "Labs are still loading, Retry") and, from an older cached build, on
 * Menus v3's stub scene — while the upgraded glass front end (Live World
 * v6: blur 16px, saturate 160%, fill rgba(10,16,28,0.55), radius 20px,
 * 48px targets, 8px gaps, max 86% x 78%, 300ms transitions) sits behind
 * a Lab picker that lists it last, and the world behind the menus is
 * not the front end the player sees.
 *
 * This file does one job: make the Lab tab enter Live World v6, once
 * per session, so glass windows sit over the always-active world
 * (town, lots, neighbours, player) instead of over a bare shell or a
 * stub canvas. It never draws a figure, never fakes a model, and never
 * changes any model's served/device status.
 * Licence: our own code, written for Physique Lab.
 */
(function () {
  'use strict';
  var entered = false;
  var STUB_SELECTORS = ['.v3-launch', '#v3-root'];

  function goLabTab() {
    var btn = document.querySelector ? document.querySelector('[data-tab="tab-lab"]') : null;
    if (btn && btn.click) { btn.click(); return true; }
    var tab = document.getElementById('tab-lab');
    if (tab) {
      var panels = document.querySelectorAll ? document.querySelectorAll('.tab-panel') : [];
      for (var i = 0; i < panels.length; i++) panels[i].classList.remove('is-active');
      tab.classList.add('is-active');
      return true;
    }
    return false;
  }

  function tryEnterV6() {
    /* YANK-BACK FIX 2026-11-17 (L1c): never force menusv6 over a lab
     * that is already active. This function's retry chain (attempt 0-6
     * + loadGroup.then + setTimeout 400) can fire seconds after the
     * Lab-tab click — by then the player (or the test hook) may have
     * deliberately entered another lab (e.g. FSMP mid-attach). The
     * file's standing intent is "a player who deliberately picks
     * another lab afterwards is not forced back" — the delayed
     * retries violated it. If any lab is active, report success so
     * the retry chain stops, and leave that lab alone. */
    try {
      if (window.__labTest && typeof window.__labTest.active === 'function' && window.__labTest.active()) return true;
    } catch (e) {}
    try {
      var labs = window.PhysicsLab && window.PhysicsLab.labs;
      if (!labs || !labs.menusv6) return false;
      if (typeof window.PhysicsLab.enter === 'function') {
        window.PhysicsLab.enter('menusv6'); return true;
      }
    } catch (e) {}
    try {
      if (window.__labTest && typeof window.__labTest.enter === 'function') {
        window.__labTest.enter('menusv6'); return true;
      }
    } catch (e) {}
    return false;
  }

  function enterGlassWorld() {
    if (entered) return true;
    entered = true;
    hideLegacyV3();
    goLabTab();
    function attempt(n) {
      if (tryEnterV6()) return;
      if (window.PerfLoad && window.PerfLoad.loadGroup) {
        try {
          window.PerfLoad.loadGroup('lab-menus').then(function () {
            window.PerfLoad.loadGroup('physics').then(function () {
              if (window.PerfLoad.refreshLabPicker) window.PerfLoad.refreshLabPicker();
              setTimeout(tryEnterV6, 400);
            });
          });
        } catch (e) {}
      }
      if (n < 6) setTimeout(function () { attempt(n + 1); }, 600);
    }
    attempt(0);
    return true;
  }

  function hideLegacyV3() {
    /* Menus v3 is superseded and NOT WIRED as a player menu. If an old
     * cached build already injected its pink launch button or stub
     * root, remove the button and keep the root closed, so it can
     * never cover the glass world. The #menus-v3 hash path in
     * lab-menus-v3.js is the only way it opens, and it is labelled
     * NOT WIRED there. */
    try {
      STUB_SELECTORS.forEach(function (sel) {
        var els = document.querySelectorAll ? document.querySelectorAll(sel) : [];
        for (var i = 0; i < els.length; i++) {
          if (els[i].className === 'v3-launch') els[i].remove();
          else if (els[i].id === 'v3-root') els[i].classList.remove('is-open');
        }
      });
    } catch (e) {}
  }

  window.PhysiqueLabGlassEntry = {
    enterGlassWorld: enterGlassWorld,
    hideLegacyV3: hideLegacyV3,
    entered: function () { return entered; }
  };

  /* Lab tab = glass world, once per session. Clicking the Lab tab in
   * the old shell today shows the picker and, until lazy scripts
   * arrive, "Labs are still loading". With this hook, the first Lab
   * tab click also enters menusv6, so the player sees the world
   * with glass windows over it, not the picker alone. A player who
   * deliberately picks another lab afterwards is not forced back:
   * `entered` is set on first entry only. */
  document.addEventListener('click', function (e) {
    var btn = e.target && e.target.closest ? e.target.closest('[data-tab="tab-lab"]') : null;
    if (!btn || entered) return;
    setTimeout(enterGlassWorld, 50);
  }, true);

  if (document.readyState === 'loading' && document.addEventListener) {
    document.addEventListener('DOMContentLoaded', hideLegacyV3);
  } else {
    hideLegacyV3();
  }
})();
