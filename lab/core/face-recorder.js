/* Physics Playground — face performance recorder (own-build, MIT).
 *
 * "Record once" for the MediaPipe accuracy harness: one performance
 * yields BOTH the 52 ARKit tracks (MediaPipe Face Landmarker video
 * side) and the landmark tracks, on the same clock, plus the
 * OpenFaceFX audio side when a mic / media element is live.
 *
 * Usage (in a lab page that already loads face-landmarker.js,
 * face.js and openfacefx.js):
 *   const rec = FaceRecorder.attach({ video: videoEl, landmarker: FaceLandmarkerPipe,
 *                                     hub: liveHub (optional), fps: 30 });
 *   await FaceLandmarkerPipe.start();
 *   rec.start();
 *   ... performance plays ...
 *   const take = rec.stop({ model: 'Vielra', performance: 'hello-world-line-1' });
 *   FaceRecorder.download(take, 'take-vielra-hello-world.json');
 *
 * Output shape (the harness input):
 *   { meta: { kind, fps, frames, duration, model, performance, ... },
 *     fps, arkit52: [ { t, weights: { <52 ARKit>: 0..1 } } ],
 *     landmarks: [ { t, audio: { viseme, level } | null,
 *                    landmarks: <probe result or null> } ] }
 * `landmarks` entries are whatever the landmarker probe returns per
 * frame (faceGeometry / transformation matrices / 478-pt mesh when the
 * caller wires `landmarkProbe`; null when the running landmarker only
 * exposes blendshapes, as lab/core/face-landmarker.js does today —
 * the harness compares the 52 tracks in that case and reports the
 * landmark channel as unavailable, never as zero error).
 *
 * UMD + Node (Node exposes the pure helpers; the DOM attach needs a
 * browser and throws there otherwise).
 */
(function (root, factory) {
  var mod;
  if (typeof module === 'object' && module.exports) {
    module.exports = factory(null, null);
  } else {
    mod = factory(root.FaceLandmarkerPipe || null, root.OpenFaceFX || null);
    root.FaceRecorder = mod;
  }
}(typeof self !== 'undefined' ? self : this, function (FaceLandmarkerPipe, OpenFaceFX) {
'use strict';

function attach(opts) {
  opts = opts || {};
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    throw new Error('FaceRecorder.attach needs a browser (video element + rAF)');
  }
  var video = opts.video;
  if (!video) throw new Error('FaceRecorder.attach needs opts.video');
  var landmarker = opts.landmarker || FaceLandmarkerPipe;
  if (!landmarker) throw new Error('FaceRecorder.attach needs FaceLandmarkerPipe (lab/core/face-landmarker.js)');
  var fps = opts.fps || 30;
  var recorder = OpenFaceFX
    ? OpenFaceFX.createRecorder({ landmarker: landmarker, hub: opts.hub || null,
                                  fps: fps, landmarkProbe: opts.landmarkProbe || null })
    : null;
  if (!recorder) throw new Error('FaceRecorder.attach needs OpenFaceFX (lab/core/openfacefx.js)');
  var raf = null, running = false, samples = 0;
  function loop() {
    if (!running) return;
    recorder.sample(video);
    samples++;
    raf = requestAnimationFrame(loop);
  }
  return {
    start: function () {
      if (running) return;
      running = true; samples = 0;
      if (landmarker.start) landmarker.start();
      raf = requestAnimationFrame(loop);
    },
    stop: function (meta) {
      running = false;
      if (raf != null) cancelAnimationFrame(raf);
      var take = recorder.finish(meta);
      take.meta.samples = samples;
      return take;
    },
    isRunning: function () { return running; },
    frameCount: function () { return recorder.frameCount(); }
  };
}

function download(take, filename) {
  var blob = new Blob([JSON.stringify(take)], { type: 'application/json' });
  var a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename || ('face-take-' + Date.now() + '.json');
  document.body.appendChild(a); a.click();
  setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  return a.download;
}

/* Pure helper (Node-testable): validate a recorded take's shape before
 * the harness ever sees it — missing channels, NaNs, clock gaps. */
function validateTake(take) {
  var problems = [];
  if (!take || !Array.isArray(take.arkit52) || !take.arkit52.length) {
    problems.push('no arkit52 frames');
    return { ok: false, problems: problems };
  }
  var n = take.arkit52.length;
  var channels = Object.keys(take.arkit52[0].weights || {});
  if (channels.length !== 52) problems.push('first frame has ' + channels.length + ' channels, expected 52');
  var prevT = null, maxGap = 0;
  take.arkit52.forEach(function (fr, i) {
    if (typeof fr.t !== 'number' || isNaN(fr.t)) problems.push('frame ' + i + ': bad t');
    if (prevT != null) maxGap = Math.max(maxGap, fr.t - prevT);
    prevT = fr.t;
    channels.forEach(function (ch) {
      var v = fr.weights[ch];
      if (typeof v !== 'number' || isNaN(v)) problems.push('frame ' + i + ' ' + ch + ': bad value');
      else if (v < 0 || v > 1) problems.push('frame ' + i + ' ' + ch + ': out of range ' + v);
    });
  });
  var fps = take.fps || 30;
  if (maxGap > 2.5 / fps) problems.push('max clock gap ' + maxGap.toFixed(3) + 's exceeds 2.5 frames at ' + fps + ' fps');
  return { ok: problems.length === 0, problems: problems.slice(0, 20),
           frames: n, channels: channels.length, maxGap: +maxGap.toFixed(4) };
}

return { attach: attach, download: download, validateTake: validateTake };
}));
