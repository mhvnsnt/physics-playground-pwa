/* Physics Playground — capture bar for the Lab viewport (lab/core/capture.js).
 * Adds Record (MP4/WebM) and Snapshot (PNG) buttons over the canvas.
 * Hidden automatically on browsers without MediaRecorder / captureStream. */
(function () {
'use strict';
var Lab = window.PhysicsLab, C = window.Capture;
if (!Lab || !Lab.ctx || !C) return;
if (document.querySelector('.cap-bar')) return; // idempotent: never build a second bar
var ctx = Lab.ctx, wrap = ctx.wrap, canvas = ctx.canvas;
var bar = document.createElement('div');
bar.className = 'cap-bar';
var canRecord = !!(C.pickType() !== null && canvas.captureStream);
var rec = null, t0 = 0, timer = 0;

function mk(label, aria, fn) {
  var b = document.createElement('button');
  b.type = 'button'; b.className = 'cap-btn'; b.innerHTML = label; b.setAttribute('aria-label', aria);
  b.addEventListener('click', fn); bar.appendChild(b); return b;
}
var snap = mk('<span class="cap-ico">◉</span><span>Snap</span>', 'Save PNG snapshot', function () {
  ctx.renderer.render(ctx.scene, ctx.camera);   // fresh frame, read before compositor clears it
  canvas.toBlob(function (blob) { if (blob) { C.download(blob, 'playground-' + Date.now()); ctx.toast('Snapshot saved'); } }, 'image/png');
});
snap.dataset.cap = 'snap';
if (canRecord) {
  var recBtn = mk('<span class="cap-dot"></span><span class="cap-lbl">Rec</span>', 'Start recording', function () {
    if (!rec) {
      try { rec = C.start(canvas, { fps: 60 }); } catch (e) { ctx.toast('Recording not supported'); return; }
      t0 = performance.now();
      recBtn.classList.add('is-rec'); recBtn.setAttribute('aria-label', 'Stop recording');
      timer = setInterval(function () {
        var s = Math.floor((performance.now() - t0) / 1000);
        recBtn.querySelector('.cap-lbl').textContent = Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2);
      }, 250);
    } else {
      var r = rec; rec = null; clearInterval(timer);
      recBtn.classList.remove('is-rec'); recBtn.setAttribute('aria-label', 'Start recording');
      recBtn.querySelector('.cap-lbl').textContent = 'Rec';
      r.stop().then(function (blob) {
        Lab.lastCapture = blob;
        C.download(blob, 'playground-clip-' + Date.now());
        ctx.toast('Clip saved (' + Math.round(blob.size / 1024) + ' KB)');
      });
    }
  });
  recBtn.dataset.cap = 'rec';
}
wrap.appendChild(bar);
})();
