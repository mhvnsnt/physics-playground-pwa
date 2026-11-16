/* Lazy loader for Rapier 3D (vendor/rapier, @dimforge/rapier3d-compat 0.21.0,
 * Apache-2.0, WASM inlined). Only fetched when a lab asks for it (~4 MB),
 * so the PWA shell stays light on mobile. RapierLoader.load() -> Promise<RAPIER>. */
(function (root) {
  'use strict';
  var p = null;
  root.RapierLoader = {
    load: function () {
      if (!p) {
        var url = new URL('vendor/rapier/rapier.mjs', document.baseURI).href;
        p = import(url).then(function (m) {
          var R = m.default || m;
          return Promise.resolve(R.init()).then(function () { root.RAPIER = R; return R; });
        });
        p.catch(function () { p = null; });
      }
      return p;
    },
    ready: function () { return !!root.RAPIER; }
  };
})(typeof self !== 'undefined' ? self : this);
