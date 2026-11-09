/* Physics Playground — PanelManager: the real-game front-end panel rule.
 *
 * Pattern: the single-menu flow of the game's own bright menu
 * (lab/lab-mainmenu-v2.js show(): exactly one screen visible at a time)
 * extended to every in-world panel, per the owner's orders of
 * 2026-11-08 (REJECTED playtest: stacked hand-tooled panels covering
 * the whole screen; REAL-SOURCE-ONLY LAW, repo AGENTS.md) and his
 * standing layout law (no panel ever covers the character preview;
 * portrait-first; the 3D view stays visible and interactive).
 *
 * Rules enforced for every registered panel:
 *  1. ONE panel open at a time — opening one closes all others.
 *  2. Dismissible three ways: its own close control ([data-pl-close]
 *     or the panel's existing Close button), tapping the 3D world
 *     outside the panel, and the device Back gesture/button
 *     (history popstate) — the same Back path the bright menu uses.
 *  3. Panels are docked sheets, never full-screen: portrait CSS caps
 *     them at the bottom 45% of the screen (styles.css .pl-sheet),
 *     the character and world stay visible above them.
 * HUD bars (switch bar, god hand, minimap) are not panels and are
 * never touched by this manager.
 */
(function (root) {
'use strict';
if (root.PanelManager) return; /* loaded twice (boot + PerfLoad group): first instance wins */
var panels = [], current = null, stackPushed = false;

function isOpen(el) { return el && !el.classList.contains('is-hidden') && el.style.display !== 'none'; }
function showEl(el) { el.classList.remove('is-hidden'); el.style.display = ''; el.classList.add('pl-sheet'); }
function hideEl(el) { el.style.display = 'none'; }

function closeAll(except) {
  panels.forEach(function (p) { if (p !== except && isOpen(p)) hideEl(p); });
  if (current && current !== except) current = null;
}
function open(el) {
  if (!el) return;
  register(el);
  closeAll(el);
  showEl(el);
  current = el;
  try {
    if (!stackPushed) { root.history.pushState({ plPanel: true }, ''); stackPushed = true; }
  } catch (e) {}
}
function close(el) {
  el = el || current;
  if (!el) return;
  hideEl(el);
  if (current === el) current = null;
}
function toggle(el) { isOpen(el) ? close(el) : open(el); }
function register(el) {
  if (!el || panels.indexOf(el) >= 0) return;
  panels.push(el);
  el.querySelectorAll('[data-pl-close]').forEach(function (b) {
    b.addEventListener('click', function () { close(el); });
  });
}
function registerById(id) { var el = document.getElementById(id); if (el) register(el); return el; }

/* Outside tap: a pointer landing on a canvas (the 3D world) closes
 * the open panel — the world stays the primary surface. */
document.addEventListener('pointerdown', function (e) {
  if (!current) return;
  if (e.target && (e.target.tagName === 'CANVAS')) close(current);
}, true);

/* Device Back: close the open panel instead of leaving the app. */
root.addEventListener('popstate', function () {
  stackPushed = false;
  if (current) close(current);
});

root.PanelManager = { open: open, close: close, closeAll: closeAll, toggle: toggle,
                      register: register, registerById: registerById,
                      current: function () { return current; } };
})(typeof self !== 'undefined' ? self : this);
