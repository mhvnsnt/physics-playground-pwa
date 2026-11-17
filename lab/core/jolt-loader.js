/* Lazy loader for JoltPhysics.js (vendor/jolt, jolt-physics 1.1.1, MIT,
 * WASM inlined via the wasm-compat flavour). Only fetched when a lab asks
 * for it (~3.2 MB), so the PWA shell stays light on mobile — same pattern
 * as lab/core/rapier-loader.js. JoltLoader.load() -> Promise<Jolt>. */
(function (root) {
  'use strict';
  var p = null;
  root.JoltLoader = {
    load: function () {
      if (!p) {
        var url = new URL('vendor/jolt/jolt-physics.wasm-compat.js', document.baseURI).href;
        p = import(url).then(function (m) {
          var factory = m.default || m;
          return Promise.resolve(factory()).then(function (J) { root.JOLT = J; return J; });
        });
        p.catch(function () { p = null; });
      }
      return p;
    },
    ready: function () { return !!root.JOLT; }
  };
})(typeof self !== 'undefined' ? self : this);
