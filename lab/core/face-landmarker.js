/* Physics Playground — MediaPipe Face Landmarker pipe (Top-50 wiring).
 *
 * Vendored @mediapipe/tasks-vision 0.10.34 (Apache-2.0, Google):
 *   docs/build-a-bitch/vendor/mediapipe-tasks-vision/vision_bundle.mjs   (ESM bundle, dynamically imported)
 *   docs/build-a-bitch/vendor/mediapipe-tasks-vision/                    (WASM SIMD runtime — files are FLAT
 *                                                                          in this dir: vision_wasm_internal.js/.wasm
 *                                                                          + vision_wasm_module_internal.js/.wasm;
 *                                                                          there is no wasm/ subdir, so the WASM base
 *                                                                          IS this dir)
 *   docs/build-a-bitch/vendor/mediapipe-tasks-vision/face_landmarker.task (float16 model, ~3.8 MB)
 * Total ~27 MB, deliberately NOT service-worker precached — everything
 * loads lazily on first use and streams from the same origin.
 * (2026-11-22 Lane B: the old vendor/mediapipe/... paths never existed;
 *  the real vendored location is docs/build-a-bitch/vendor/mediapipe-tasks-vision/.)
 *
 * Path bases (do not unify them — they resolve differently):
 *   BUNDLE is module-relative: this file lives in lab/core/, so
 *     import('../../' + BUNDLE) resolves from the repo root.
 *   WASM and MODEL are page-relative: FilesetResolver and the model
 *     asset path resolve from the page URL (index.html at the repo root).
 *
 * The landmarker outputs the 52 ARKit blendshapes, which are exactly the
 * channel names lab/core/face.js (FaceCore) resolves — so tracked weights
 * drop straight into the Face lab's morph/bone drivers with no mapping
 * table. This is also the runtime half of the in-house FACEIT-equivalent
 * pipeline (tools/blender5/face/ authors the same 52 names offline).
 *
 * API (window.FaceLandmarkerPipe):
 *   start()          -> Promise, loads bundle+wasm+model (VIDEO mode)
 *   poll(video)      -> latest {channel: 0..1} map or null (per-frame)
 *   detectImage(img) -> Promise<{channel: 0..1} | null> (IMAGE mode)
 *   stop()           -> forget latest weights (camera tracks are the
 *                       caller's to stop)
 *   ready()          -> bool
 */
(function (root) {
'use strict';
var BUNDLE = 'docs/build-a-bitch/vendor/mediapipe-tasks-vision/vision_bundle.mjs';
var WASM = 'docs/build-a-bitch/vendor/mediapipe-tasks-vision';
var MODEL = 'docs/build-a-bitch/vendor/mediapipe-tasks-vision/face_landmarker.task';

var videoLm = null, videoLoading = null;
var imageLm = null, imageLoading = null;
var lastVideoTime = -1, latest = null;

function create(mp, fs, mode) {
  return mp.FaceLandmarker.createFromOptions(fs, {
    baseOptions: { modelAssetPath: MODEL },
    outputFaceBlendshapes: true,
    runningMode: mode,
    numFaces: 1
  });
}
function loadVideo() {
  if (videoLm) return Promise.resolve(videoLm);
  if (videoLoading) return videoLoading;
  videoLoading = import('../../' + BUNDLE)  /* module-relative: this file lives in lab/core/, the bundle at repo-root docs/ */.then(function (mp) {
    return mp.FilesetResolver.forVisionTasks(WASM).then(function (fs) {
      return create(mp, fs, 'VIDEO');
    });
  }).then(function (lm) { videoLm = lm; return lm; });
  return videoLoading;
}
function loadImage() {
  if (imageLm) return Promise.resolve(imageLm);
  if (imageLoading) return imageLoading;
  imageLoading = import('../../' + BUNDLE)  /* module-relative: this file lives in lab/core/, the bundle at repo-root docs/ */.then(function (mp) {
    return mp.FilesetResolver.forVisionTasks(WASM).then(function (fs) {
      return create(mp, fs, 'IMAGE');
    });
  }).then(function (lm) { imageLm = lm; return lm; });
  return imageLoading;
}
function weightsFrom(result) {
  if (!result || !result.faceBlendshapes || !result.faceBlendshapes.length) return null;
  var w = {};
  result.faceBlendshapes[0].categories.forEach(function (c) {
    if (c.categoryName && c.categoryName !== '_neutral') w[c.categoryName] = c.score;
  });
  return Object.keys(w).length ? w : null;
}

root.FaceLandmarkerPipe = {
  start: loadVideo,
  poll: function (video) {
    if (!videoLm || !video || video.readyState < 2) return latest;
    if (video.currentTime === lastVideoTime) return latest;
    lastVideoTime = video.currentTime;
    try {
      var w = weightsFrom(videoLm.detectForVideo(video, performance.now()));
      if (w) latest = w;
    } catch (e) { /* frame not ready / timestamp order — keep latest */ }
    return latest;
  },
  detectImage: function (img) {
    return loadImage().then(function (lm) {
      return weightsFrom(lm.detect(img));
    });
  },
  stop: function () { lastVideoTime = -1; latest = null; },
  ready: function () { return !!videoLm; }
};
})(typeof self !== 'undefined' ? self : this);
