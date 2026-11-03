/* Western Heart Dev Sandbox — local-only model loader (Models screen).
 * Pick files or a whole folder (File System Access API when available,
 * <input> fallback otherwise) or drag-drop. Multi-file glTF/FBX resolve their
 * .bin/textures by file name. Everything is read in-browser and kept ONLY in
 * this device's IndexedDB ("wh-local-models"); nothing is uploaded or committed. */
(function () {
'use strict';
var V = window.__viewerTest; if (!V || !V.addLocal) return;
var MODEL_RE = /\.(glb|gltf|fbx)$/i, ASSET_RE = /\.(glb|gltf|fbx|bin|png|jpe?g|webp|ktx2|tga|bmp)$/i;
var $ = function (id) { return document.getElementById(id); };
var urls = [];  /* object URLs of the active set, revoked on switch */
var current = null; /* { name, files: [{ name, blob }] } */

/* ---------- IndexedDB (device-only persistence) ---------- */
var dbp = null;
function db() {
  if (dbp) return dbp;
  dbp = new Promise(function (res, rej) {
    if (!window.indexedDB) { rej(new Error('no IndexedDB')); return; }
    var r = indexedDB.open('wh-local-models', 1);
    r.onupgradeneeded = function () { r.result.createObjectStore('models', { keyPath: 'name' }); };
    r.onsuccess = function () { res(r.result); }; r.onerror = function () { rej(r.error); };
  });
  return dbp;
}
function tx(mode, fn) {
  return db().then(function (d) { return new Promise(function (res, rej) {
    var t = d.transaction('models', mode), st = t.objectStore('models'), out = fn(st);
    t.oncomplete = function () { res(out && out.result !== undefined ? out.result : out); }; t.onerror = function () { rej(t.error); };
  }); });
}
var LocalStore = {
  put: function (rec) { return tx('readwrite', function (s) { s.put(rec); }); },
  all: function () { return tx('readonly', function (s) { return s.getAll(); }); },
  get: function (name) { return tx('readonly', function (s) { return s.get(name); }); },
  del: function (name) { return tx('readwrite', function (s) { s.delete(name); }); }
};

/* ---------- build a viewer entry from a file set ---------- */
function entryFor(rec) {
  var main = rec.files.filter(function (f) { return f.name === rec.main; })[0];
  var map = {};
  rec.files.forEach(function (f) { var u = URL.createObjectURL(f.blob); urls.push(u); map[f.name.split('/').pop().toLowerCase()] = u; });
  return { name: rec.name, file: rec.main, url: map[main.name.split('/').pop().toLowerCase()], files: map, local: true, license: 'local (device only)' };
}
function show(rec, noSelect) {
  if (!noSelect) { urls.forEach(URL.revokeObjectURL); urls = []; current = rec; }
  if (noSelect) { V.addLocal({ name: rec.name, file: rec.main, local: true, lazy: true }, true); return; }
  V.addLocal(entryFor(rec));
  $('llCurName').textContent = rec.name + ' · ' + rec.files.length + ' file' + (rec.files.length > 1 ? 's' : '');
  $('llCurrent').classList.remove('is-hidden');
}
function ingest(list) {
  var files = Array.prototype.filter.call(list, function (f) { return ASSET_RE.test(f.name); });
  var mains = files.filter(function (f) { return MODEL_RE.test(f.name) && !/\.bin$/i.test(f.name); });
  if (!mains.length) { toast('No .glb / .gltf / .fbx found'); return Promise.resolve(); }
  /* prefer .glb > .gltf > .fbx; the rest of the set are its dependencies */
  mains.sort(function (a, b) { var r = function (f) { return /\.glb$/i.test(f.name) ? 0 : /\.gltf$/i.test(f.name) ? 1 : 2; }; return r(a) - r(b); });
  var main = mains[0];
  var rec = { name: main.name.replace(/\.[^.]+$/, ''), main: main.webkitRelativePath || main.name, added: Date.now(),
    files: files.map(function (f) { return { name: f.webkitRelativePath || f.name, blob: f }; }) };
  rec.main = rec.files.filter(function (f) { return f.blob === main; })[0].name;
  show(rec);
  try { window.dispatchEvent(new CustomEvent('physique:local-model-ready', { detail: { name: rec.name } })); } catch (e) {}
  return LocalStore.put(rec).then(function () { toast(rec.name + ' saved on this device'); }).catch(function () { toast('Loaded (could not save locally)'); });
}
function toast(m) { var t = $('modelToast'); if (!t) return; t.textContent = m; t.classList.add('show'); clearTimeout(toast._t); toast._t = setTimeout(function () { t.classList.remove('show'); }, 1800); }

/* ---------- pickers ---------- */
$('llFiles').addEventListener('click', function () {
  if (window.showOpenFilePicker) {
    window.showOpenFilePicker({ multiple: true, types: [{ description: '3D models + textures', accept: { 'application/octet-stream': ['.glb', '.gltf', '.fbx', '.bin', '.png', '.jpg', '.jpeg', '.webp', '.ktx2', '.tga'] } }] })
      .then(function (hs) { return Promise.all(hs.map(function (h) { return h.getFile(); })); }).then(ingest)
      .catch(function (e) { if (e && e.name !== 'AbortError') $('llInput').click(); });
  } else $('llInput').click();
});
$('llFolder').addEventListener('click', function () {
  if (window.showDirectoryPicker) {
    window.showDirectoryPicker().then(function (dir) {
      var out = [];
      function walk(d, pre) {
        var it = d.values(), ps = [];
        function next() { return it.next().then(function (r) {
          if (r.done) return Promise.all(ps);
          var h = r.value;
          if (h.kind === 'file' && ASSET_RE.test(h.name)) ps.push(h.getFile().then(function (f) { Object.defineProperty(f, 'webkitRelativePath', { value: pre + f.name }); out.push(f); }));
          else if (h.kind === 'directory' && pre.split('/').length < 4) ps.push(walk(h, pre + h.name + '/'));
          return next();
        }); }
        return next();
      }
      return walk(dir, dir.name + '/').then(function () { return ingest(out); });
    }).catch(function (e) { if (e && e.name !== 'AbortError') $('llDirInput').click(); });
  } else $('llDirInput').click();
});
['llInput', 'llDirInput'].forEach(function (id) { $(id).addEventListener('change', function (e) { ingest(e.target.files); e.target.value = ''; }); });
var drop = $('llDrop'), wrap = $('viewerWrap');
[drop, wrap].forEach(function (el) {
  el.addEventListener('dragover', function (e) { e.preventDefault(); drop.classList.add('is-over'); });
  el.addEventListener('dragleave', function () { drop.classList.remove('is-over'); });
  el.addEventListener('drop', function (e) { e.preventDefault(); drop.classList.remove('is-over'); if (e.dataTransfer && e.dataTransfer.files.length) ingest(e.dataTransfer.files); });
});

/* ---------- current-model actions ---------- */
function normalizeModelName(value) { return String(value || '').toLowerCase().replace(/[^a-z0-9]/g, ''); }
function importRecordToLab(rec, alias, cb) {
  if (!rec || !window.PhysicsLab || !PhysicsLab.importFile) { if (cb) cb(false, 'lab-unavailable'); return false; }
  var main = rec.files.filter(function (f) { return f.name === rec.main; })[0];
  if (!main || !/\.glb$/i.test(main.name)) { if (cb) cb(false, 'unsupported-file'); return false; }
  var name = alias || rec.name;
  var fileName = name + '.glb';
  var f = new File([main.blob], fileName, { type: main.blob.type || 'model/gltf-binary' });
  var entry = PhysicsLab.importFile(f, { name: name, replace: true, localOnly: true, onLoaded: function (ok, obj, modelEntry) { if (cb) cb(!!ok, ok ? 'loaded' : 'load-failed', obj, modelEntry); } });
  return !!entry;
}
function importCurrentToLab(alias, cb) {
  if (current) return importRecordToLab(current, alias, cb);
  if (cb) cb(false, 'no-current');
  return false;
}
function importStoredMatching(pattern, alias, cb) {
  var q = String(pattern || '').toLowerCase();
  return LocalStore.all().then(function (all) {
    var normalized = normalizeModelName(q);
    var rec = all.filter(function (x) { return normalizeModelName(x.name).indexOf(normalized) >= 0; })[0];
    if (!rec) { if (cb) cb(false, 'not-found'); return false; }
    current = rec;
    return importRecordToLab(rec, alias, cb);
  }).catch(function () { if (cb) cb(false, 'storage-error'); return false; });
}
window.PhysiqueLabLocalModels = {
  currentName: function () { return current && current.name; },
  isCurrentMatch: function (pattern) { return !!current && normalizeModelName(current.name).indexOf(normalizeModelName(pattern)) >= 0; },
  importCurrentToLab: importCurrentToLab,
  importStoredMatching: importStoredMatching,
  store: LocalStore
};
$('llToLab').addEventListener('click', function () {
  if (!current || !window.PhysicsLab || !PhysicsLab.importFile) return;
  var main = current.files.filter(function (f) { return f.name === current.main; })[0];
  var f = main.blob instanceof File ? main.blob : new File([main.blob], current.main.split('/').pop());
  var lt = document.querySelector('.tab-btn[data-tab="tab-lab"]'); if (lt) lt.click();
  PhysicsLab.importFile(f, { localOnly: true });
});
$('llForget').addEventListener('click', function () {
  if (!current) return;
  var n = current.name;
  LocalStore.del(n).then(function () { V.removeLocal(n); current = null; $('llCurrent').classList.add('is-hidden'); toast(n + ' removed from this device'); });
});
/* chips for saved models open lazily from IndexedDB */
document.getElementById('modelList').addEventListener('click', function (e) {
  var chip = e.target.closest('.model-chip'); if (!chip || !chip.querySelector('.is-device')) return;
  var name = chip.querySelector('.mc-name').textContent;
  if (current && current.name === name) return;
  LocalStore.all().then(function (all) { var r = all.filter(function (x) { return x.name === name; })[0]; if (r) show(r); });
}, true);
LocalStore.all().then(function (all) { all.sort(function (a, b) { return a.added - b.added; }).forEach(function (r) { show(r, true); }); }).catch(function () {});
window.__localModels = { ingest: ingest, store: LocalStore };
})();
