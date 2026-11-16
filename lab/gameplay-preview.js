/* Character select + live preview — staged.
 * Research (area-c): one selectedModelId source of truth; ONE
 * persistent preview scene, swap only the GLB group (never rebuild
 * the scene per character); Play keeps the SAME model, camera blend
 * 0.25–0.5 s. Touch mapping comes from gameplay-touch.js:
 * tap+hit=poke, drag=orbit, pinch=zoom, double-tap=frame.
 * This module holds the state; the Three.js scene code calls it. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplayPreview = api;
})(typeof self !== 'undefined' ? self : this, function () {
  function createPreview(models) {
    let selected = null, sceneBuilds = 0, groupSwaps = 0, lastPlay = null;
    return {
      getSelected: () => selected,
      getSceneBuilds: () => sceneBuilds,
      getGroupSwaps: () => groupSwaps,
      getLastPlay: () => lastPlay,
      // First selection builds the scene once; later selections swap the group.
      select: (modelId) => {
        if (!models.includes(modelId)) return { ok: false, reason: 'unknown-model' };
        if (selected === null) sceneBuilds += 1; else groupSwaps += 1;
        selected = modelId;
        return { ok: true, selected, sceneBuilds, groupSwaps };
      },
      // Play keeps the same model; camera blend 0.25–0.5 s.
      play: (blendS) => {
        if (selected === null) return { ok: false, reason: 'no-selection' };
        const b = blendS === undefined ? 0.4 : blendS;
        lastPlay = { model: selected, blendS: b, sameModel: true };
        return { ok: true, ...lastPlay };
      },
    };
  }
  return { createPreview };
});
