/* Physique Lab — models-data compatibility shim (2026-11-03).
 * Plain words: the served models file is a plain list, but the Lab tab
 * reads it as a named list (".models"). That mismatch left the Lab tab
 * with only Warrior and Rogue, even though the Models tab (which also
 * fetches models.json) showed all 32. This shim, loaded right after
 * content/models-data.js and BEFORE lab.js, makes both shapes work:
 * if MODELS_DATA is a bare list, wrap it as {models: list} and keep
 * the list itself readable. No model list is reordered or faked here.
 * The source of truth stays content/models.json. */
(function () {
  'use strict';
  var d = window.MODELS_DATA;
  if (Array.isArray(d)) {
    window.MODELS_DATA = { models: d.slice(), list: d.slice() };
  } else if (d && Array.isArray(d.models)) {
    window.MODELS_DATA.list = d.models.slice();
  }
  window.__modelsShim = {
    count: (window.MODELS_DATA && window.MODELS_DATA.models) ? window.MODELS_DATA.models.length : 0,
    shape: Array.isArray(d) ? 'bare-array-wrapped' : 'object'
  };
})();
