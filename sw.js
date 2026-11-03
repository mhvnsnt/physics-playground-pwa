/* Physics Playground service worker — offline app shell */
const CACHE = 'physics-playground-v22';
const ASSETS = [
  './',
  'index.html',
  'styles.css',
  'app.js',
  'model-viewer.js',
  'local-models.js',
  'lab/core/xpbd.js',
  'lab/core/rig.js',
  'lab/core/model-prep.js',
  'lab/core/model-restore.js',
  'lab/core/moveset.js',
  'lab/core/capture.js',
  'lab/core/rapier-loader.js',
  'lab/core/face.js',
  'lab/core/humanoid.js',
  'vendor/rapier/rapier.mjs',
  'lab/lab.js',
  'lab/lab-jiggle.js',
  'lab/lab-softbody.js',
  'lab/lab-fluid.js',
  'lab/lab-ragdoll.js',
  'lab/lab-face.js',
  'lab/lab-morph.js',
  'lab/lab-inspect.js',
  'lab/lab-rig.js',
  'lab/lab-moveset.js',
  'lab/lab-fight.js',
  'lab/core/fight-ai.js',
  'lab/lab-capture.js',
  'lab/lab-funnel.js',
  'lab/lab-autonomic.js',
  'lab/lab-collection.js',
  'lab/lab-touch.js',
  'lab/lab-save.js',
  'lab/lab-rapier-bridge.js',
  'lab/lab-exertion.js',
  'lab/lab-bulge.js',
  'lab/lab-glbimport.js',
  'lab/lab-biomech.js',
  'lab/lab-original-viewer.js',
  'content/profiles/laezel.json',
  'content/movesets/index.json',
  'content/movesets/sample-brawler.json',
  'content/movesets/pond.json',
  'content/movesets/ryusan.json',
  'content/movesets/tobi.json',
  'content/movesets/menajerii.json',
  'content/movesets/megami.json',
  'content/movesets/chatur.json',
  'content/profiles/pond.json',
  'content/profiles/ryusan.json',
  'content/profiles/tobi.json',
  'content/profiles/menajerii.json',
  'content/profiles/megami.json',
  'content/profiles/chatur.json',
  'manifest.json',
  'vendor/matter-js/matter.min.js',
  'vendor/hammerjs/hammer.min.js',
  'vendor/marked/marked.min.js',
  'vendor/three/three.min.js',
  'vendor/three/fflate.min.js',
  'vendor/three/FBXLoader.js',
  'vendor/three/GLTFLoader.js',
  'vendor/three/RGBELoader.js',
  'vendor/three/meshopt_decoder.mjs',
  'vendor/three/OrbitControls.js',
  'vendor/SOURCES.md',
  'content/models-data.js',
  'content/props-data.js',
  'content/scenes-data.js',
  'content/models.json',
  'content/drills/01-pose-playground.md',
  'content/drills/02-jiggle-bone-lab.md',
  'content/drills/03-cloth-softbody-rigidbody.md',
  'content/drills/04-ragdoll-lab.md',
  'content/drills/05-binding-lab.md',
  'content/drills/06-rigging-lab.md',
  'content/drills/07-softbody-deformation-lab.md',
  'icons/icon-192.svg',
  'icons/icon-512.svg',
  'icons/apple-touch-icon.svg',
  'lab/core/face-landmarker.js',
  'vendor/zzfx/ZzFX.js',
  'vendor/zzfx/LICENSE',
  'vendor/lil-gui/lil-gui.umd.min.js',
  'vendor/lil-gui/lil-gui.min.css',
  'vendor/lil-gui/LICENSE',
  'content/animations/ual-clips.json',
  'content/props/bookcaseOpen.glb',
  'content/props/chair.glb',
  'content/props/lampRoundTable.glb',
  'content/props/bedDouble.glb',
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting())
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
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || fetch(e.request))
  );
});
