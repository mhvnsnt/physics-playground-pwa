/* Physique Lab gameplay flow — Lyra-inspired readiness gates, browser-native runtime.
 * Own PWA code. Adopts patterns, not Unreal source: experience readiness,
 * data-backed character selection, explicit load failures, and one handoff
 * from character preparation to the active world.
 */
(function () {
  'use strict';

  function fail(message) { return Promise.reject(new Error(message)); }
  function goLabTab() {
    var tab = document.querySelector('.tab-btn[data-tab="tab-lab"]');
    if (!tab) throw new Error('The Lab tab is not present in the app shell.');
    tab.click();
  }
  function runtime() {
    if (!window.PhysicsLabRuntime) throw new Error('The Lab runtime is not initialized yet.');
    return window.PhysicsLabRuntime;
  }
  function selectedModel(character) {
    if (!character || !character.servedName) {
      throw new Error('This character is device-only. Load it locally first; it cannot be fetched from the public model catalog.');
    }
    return character.servedName;
  }
  function prepareCharacter(character) {
    var modelName;
    try { modelName = selectedModel(character); goLabTab(); }
    catch (e) { return fail(e.message); }
    if (!window.PerfLoad) return fail('The feature loader is unavailable.');
    return window.PerfLoad.loadGroup('lab-menus').then(function () {
      var rt = runtime();
      rt.refreshPicker();
      var state = rt.getState();
      if (state.activeLab) rt.exitLab();
      if (state.registeredLabs.indexOf('menusv6') < 0 ||
          !document.querySelector('#labPicker [data-lab="menusv6"]')) {
        throw new Error('Live World v6 did not register in the Lab picker after feature loading.');
      }
      return rt.selectModelByName(modelName);
    }).then(function (loaded) {
      if (!loaded || !loaded.ok || loaded.name !== modelName) {
        throw new Error('The selected character did not finish loading into the Lab scene.');
      }
      return { ok: true, character: character.name, model: modelName, prepared: true };
    });
  }
  function waitForWorldReady(modelName) {
    return new Promise(function (resolve, reject) {
      var started = Date.now();
      function check() {
        var lab = window.PhysicsLab && window.PhysicsLab.labs && window.PhysicsLab.labs.menusv6;
        var state = lab && lab._state ? lab._state() : null;
        if (state && state.renderState === 'ready' &&
            state.playerModelAttached && state.playerModelName === modelName &&
            state.frameCount > 0 && state.npcs && state.npcs.length > 0) {
          resolve(state);
          return;
        }
        if (Date.now() - started > 10000) {
          reject(new Error('World readiness timed out: expected a rendered town, figures, and the selected rigged character attached to the player.'));
          return;
        }
        window.requestAnimationFrame(check);
      }
      window.requestAnimationFrame(check);
    });
  }
  function openWorld(character) {
    return prepareCharacter(character).then(function () {
      var rt = runtime();
      var entered = rt.enterLab('menusv6');
      if (!entered.ok) throw new Error('Live World v6 could not be entered: ' + entered.reason);
      var v6 = window.PhysicsLabMenusV6;
      if (!v6) throw new Error('Live World v6 controls did not mount.');
      v6.setModelLoaded(character.servedName, true);
      var picked = v6.pickCharacter(character.name);
      if (!picked || !picked.ok) throw new Error('The selected character could not be bound to the world camera.');
      return waitForWorldReady(character.servedName);
    }).then(function (state) {
      return {
        ok: true,
        world: 'Live World v6',
        character: character.name,
        model: state.playerModelName,
        playerModelAttached: state.playerModelAttached,
        npcCount: state.npcs.length,
        renderedFrames: state.frameCount,
        player: state.player
      };
    });
  }

  window.PhysiqueLabGameFlow = {
    prepareCharacter: prepareCharacter,
    openWorld: openWorld
  };
})();