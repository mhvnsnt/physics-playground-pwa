/* Physics Playground — cutscene/FMV capture. Records any <canvas> (and an
 * optional WebAudio/MediaStream track) to WebM/MP4 via MediaRecorder, plus
 * PNG stills. Browser-native, no deps. Usage:
 *   var rec = Capture.start(canvas, { fps: 60 }); ... rec.stop().then(Capture.download) */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.Capture = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';
var TYPES = ['video/mp4;codecs=avc1', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'];
function pickType() {
  if (typeof MediaRecorder === 'undefined') return null;
  for (var i = 0; i < TYPES.length; i++) if (MediaRecorder.isTypeSupported(TYPES[i])) return TYPES[i];
  return '';
}
function start(canvas, opts) {
  opts = opts || {};
  var type = pickType();
  if (type === null) throw new Error('MediaRecorder not supported');
  var stream = canvas.captureStream(opts.fps || 60);
  if (opts.audio) opts.audio.getAudioTracks().forEach(function (t) { stream.addTrack(t); });
  var rec = new MediaRecorder(stream, { mimeType: type || undefined, videoBitsPerSecond: opts.bitrate || 12e6 });
  var chunks = [];
  rec.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
  rec.start(250);
  return {
    type: type,
    stop: function () {
      return new Promise(function (res) {
        rec.onstop = function () { res(new Blob(chunks, { type: (type || 'video/webm').split(';')[0] })); };
        rec.stop();
      });
    }
  };
}
function download(blob, name) {
  var ext = /mp4/.test(blob.type) ? 'mp4' : /png/.test(blob.type) ? 'png' : 'webm';
  var a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = (name || 'capture-' + Date.now()) + '.' + ext;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000);
}
/* needs renderer created with preserveDrawingBuffer or call right after render() */
function still(canvas) { return new Promise(function (res) { canvas.toBlob(res, 'image/png'); }); }
return { start: start, download: download, still: still, pickType: pickType };
}));
