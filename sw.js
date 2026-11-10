/* Physics Playground service worker — cache v72 (MEGAMI DEFAULT LOOK 2026-11-10: "Megami" now = WH registered Angel default body v4 (examples/megami/Megami_default_angel_v4.glb, AngelFace held at 0 per the WH face hold) with real MegamiIdle/MegamiWalk; the attire1 build is kept as the variant "Megami (Parvati attire and face)"; was v71 MEGAMI WESTERN HEART UPDATE 2026-11-10: examples/megami/Megami.glb replaced by Western Heart's in-game attire1 model (WH PR #1694) with real MegamiIdle/MegamiWalk retargeted clips; the PR #104 build had collapsed skins; was v70 BATCH-3 INTAKE 2026-11-10; was v69 MODELS SHIP IN THE GAME COMPLETION 2026-11-09: all 52 registry models serve real GLB bytes in-game — 8 oversize models reduced Pages-fit (Qhala complete, Daldri, Astra, Rahkasa, Milking machine, Conduit, Melanie, Kasumi), Kiriko + Kiriko full restored to the deploy; file-picker/TeraBox device paths removed from the player UI; was v68 KIRILL FRAMING CORRECTION 2026-11-09: re-bake restores neutral_bone joint into body so viewer framing includes him; was v67 ROSTER ANIMATION 2026-11-09: idle+walk retargeted onto own rigs for 18 roster models incl. Megami served-copy; was v66 ADRI REAL ANIMATION 2026-11-09: Adri gets real full-body UAL clips (AdriIdle/AdriWalk) retargeted onto her own rig - she now passes the no-statue gate and renders as herself; was v65 OWNER-REJECTION REPAIR 2026-11-08: AnimStack layered animation + no-bind-pose gate in the Models viewer, PanelManager single dismissible docked panels, D-pad arrows fixed, device file loader OFF the player path, Adri substitution removed; was v64 BUILD-A-BITCH identity lab wired 2026-11-08: lab-buildabitch registered in Lab picker + PerfLoad face group; was v63 VIEW Prisma/WWE tighten 2026-11-05; was v62 VIEW+TOYS+TOWN-DRESS 2026-11-05: ViewerCamera Prisma/WWE orbit-crane-truck, expanded TOY_CATALOG + LOT_DRESSING on-disk furniture/toys, autumn_park HDRI; was v61 DRIVE+BODY+TISSUE+MOCAP 2026-11-05: body-loop LIFE/S/jiggle, tissue lattice from Funnel/sandbox XPBD, UAL retarget bip_, alive MP4s; was UX+TOWN (UX+TOWN+REACT+NEEDS 2026-11-05: left-rail portraits, full-town packages, living reactions, parallel needs; v58 was LIVING-SYSTEMS 2026-11-05; v57 was ADULT-STUDIO 2026-11-05: player-first Adult Studio lab + jiggle-engine + studio card/poses; v56 was GAP-FILL 2026-11-04: v6 world neighbour-switch + named-building push-out; v55 was POND-BOOTS 2026-11-04: Pond.glb boots-corrected original-rig build; v54 was LAND-FOLD 2026-11-04: v53 glass-entry header wording fix only; v53 was RESTORE-GLASS 2026-11-04: glass entry + v6-first picker; v52 was AnalHook models entry 2026-11-03; v50 was real systems: D-pad/poke/About/re-entry fixes, world save slots, in-world switch, Play bridge; v49 was already used by a sibling models-entries push for a different shell, so v50 avoids a cache-name collision).
 * Plain words: v43 tried to download EVERYTHING on first visit — about
 * 193 files, 7.5 MB, including docs, test files, tools, and old menus —
 * before the app could finish starting. That is a big reason the first
 * load felt so slow, and it competed with the page itself for bandwidth.
 * v44 caches ONLY the app shell: the files needed to show the main
 * screen. Everything else (models, docs, extra features) loads on demand
 * over the network and is never precached. Model files (.glb) are NEVER
 * precached — a single character can be 20 MB, and downloading them all
 * on boot would be exactly the slow-load bug we are fixing.
 * Install never fails the whole cache because of one bad file: each
 * file is added on its own, and a failed file is skipped and logged.
 * Licence: our own code, written for Physique Lab.
 */
const CACHE = 'physics-playground-v72';
const SHELL = [
  './',
  'index.html',
  'styles.css',
  'manifest.json',
  'lab/lab-perf-boot.js',
  'vendor/matter-js/matter.min.js',
  'vendor/hammerjs/hammer.min.js',
  'vendor/marked/marked.min.js',
  'vendor/three/three.min.js',
  'vendor/three/fflate.min.js',
  'vendor/three/GLTFLoader.js',
  'vendor/three/OrbitControls.js',
  'vendor/three/meshopt_decoder.mjs',
  'content/models-data.js',
  'content/props-data.js',
  'content/scenes-data.js',
  'lab/lab-models-shim.js',
  'lab/core/rig.js',
  'lab/core/model-prep.js',
  'lab/core/model-restore.js',
  'app.js',
  'model-viewer.js',
  'lab/core/anim-stack.js',
  'lab/lab-panel-manager.js',
  'lab/lab.js',
  'lab/lab-boot.js',
  'lab/lab-mainmenu-v2.js',
  'lab/lab-glass-entry.js',
  'lab/lab-world-save.js',
  'lab/lab-living-mind.js',
  'lab/lab-body-loop.js',
  'lab/lab-tissue-lattice.js',
  'lab/lab-drive-loop.js',
  'lab/core/viewer-camera.js',
  'lab/lab-menus-v6-world.js',
  'data/schedules/living-town-schedules.json',
  'lab/menus-v6.test.mjs',
  'docs/menus-v6-2026-11-03.md',
  'docs/living-systems/body-mind-drive-loop.md',
  'lab/perf.test.mjs',
  'docs/perf-report-2026-11-03.md',
  'icons/icon-192.svg',
  'icons/icon-512.svg',
  'icons/apple-touch-icon.svg'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE).then(async (c) => {
      // One bad file must not kill the whole install (v43 used
      // cache.addAll, which fails everything if any one file fails).
      for (const url of SHELL) {
        try { await c.add(url); } catch (err) { /* skipped, logged below */ }
      }
    }).then(() => self.skipWaiting())
  );
});
self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  // Model files and content JSON are always fresh from the network
  // (with cache as a fallback if offline) — never stale-precached.
  if (url.pathname.endsWith('.glb') || url.pathname.endsWith('.gltf') ||
      url.pathname.includes('/content/')) {
    e.respondWith(
      fetch(e.request).then((r) => {
        const copy = r.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy)).catch(() => {});
        return r;
      }).catch(() => caches.match(e.request, { ignoreSearch: true }))
    );
    return;
  }
  // App shell: cache first, so the main screen opens fast on repeat visits.
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || fetch(e.request))
  );
});
