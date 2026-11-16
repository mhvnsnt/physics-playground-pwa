/* In-world neighbour switch — staged state machine.
 * Matches the gap-fill staged v6 behaviour: a switch bar shows
 * "Playing as X · Switch to Y"; switchToCharacter runs a 900 ms
 * easeInOutCubic camera blend (the pickCharacter fly plan) and
 * records world.lastSwitch. Tapping a neighbour only sets the
 * switch TARGET (tappedNeighbour); the body swap happens through
 * switchToCharacter, never by mutating the scene graph directly
 * from a tap handler. Pure logic here; the DOM/scene wiring in
 * lab-menus-v6-world.js calls these functions. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplaySwitch = api;
})(typeof self !== 'undefined' ? self : this, function () {
  const BLEND_MS = 900;
  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }
  function createSwitchState(initialPlayer, neighbours) {
    let player = initialPlayer;
    let target = null;
    let lastSwitch = null;
    return {
      getPlayer: () => player,
      getTarget: () => target,
      getLastSwitch: () => lastSwitch,
      // Nearest neighbour by distance (caller supplies positions).
      nearestNeighbour: (pos, positions) => {
        let best = null, bestD = Infinity;
        for (const n of neighbours) {
          if (n === player) continue;
          const p = positions[n]; if (!p) continue;
          const d = Math.hypot(p.x - pos.x, p.y - pos.y);
          if (d < bestD) { bestD = d; best = n; }
        }
        return best;
      },
      tapNeighbour: (name) => { if (neighbours.includes(name) && name !== player) target = name; return target; },
      // Performs the switch; onBlend(t01) is called by the caller
      // during the 900 ms blend. Returns the switch record.
      switchToCharacter: (name, nowMs) => {
        if (!neighbours.includes(name) || name === player) return null;
        const from = player;
        player = name; target = null;
        lastSwitch = { from, to: name, atMs: nowMs, blendMs: BLEND_MS };
        return lastSwitch;
      },
      switchLabel: () => `Playing as ${player}` + (target ? ` · Switch to ${target}` : ''),
    };
  }
  return { BLEND_MS, easeInOutCubic, createSwitchState };
});
