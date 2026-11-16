/* Physique Lab Video Downloader — served lab page.
 * Name: Physique Lab Video Downloader, everywhere.
 * Honest limit, stated in the lab itself: a browser page cannot run
 * yt-dlp, so this lab does NOT download Facebook directly. The real
 * download runs with the CLI: tools/video-downloader/download.py
 * (paste link -> canonical -> HD/SD -> MP4 -> ffprobe -> notes).
 * This lab is the companion: pick a locally downloaded MP4, play it,
 * see its real duration/resolution, and download a
 * physique-lab.physics-notes/1 JSON scaffold for it (pose landmarks
 * stay pending until a pose tracker runs — nothing is invented).
 */
(function () {
  'use strict';
  if (!window.PhysicsLab) return;
  var Lab = window.PhysicsLab;
  Lab.labs.videodownloader = {
    title: 'Physique Lab Video Downloader',
    hint: 'Physique Lab Video Downloader: download with the CLI, then play and note a local MP4 here.',
    enter: function (ctx) { ctx.setHint(this.hint); },
    exit: function () {},
    update: function () {},
    onPointerDown: function () { return false; },
    buildControls: function (el, ctx) {
      var wrap = document.createElement('div');
      wrap.innerHTML =
        '<p><b>Physique Lab Video Downloader</b> — our own original tool, ' +
        'not FDown and not any downloader site. The browser cannot run ' +
        'yt-dlp, so downloads run with the CLI:</p>' +
        '<pre>python3 tools/video-downloader/download.py download &lt;link&gt; --out work --name my-video\n' +
        'python3 tools/video-downloader/download.py notes work/my-video.mp4 --out work/my-video.notes.json</pre>' +
        '<p>Then pick that MP4 below to play it and make a notes file.</p>';
      var input = document.createElement('input');
      input.type = 'file'; input.accept = 'video/mp4,video/*';
      var info = document.createElement('p');
      info.textContent = 'No file picked yet.';
      var video = document.createElement('video');
      video.controls = true; video.style.maxWidth = '100%';
      var btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'btn'; btn.textContent = 'Download notes JSON';
      btn.onclick = function () {
        if (!video.src) { ctx.toast('Pick an MP4 first.'); return; }
        var notes = {
          schema: 'physique-lab.physics-notes/1',
          tool: 'Physique Lab Video Downloader',
          source_file: input.files[0] ? input.files[0].name : '',
          duration_s: video.duration || 0,
          width: video.videoWidth || 0,
          height: video.videoHeight || 0,
          pose_tracking: 'pending-mediapipe',
          landmarks: null,
          note: 'Timing scaffold only from the picked file. No pose landmarks claimed until a pose tracker runs.'
        };
        var blob = new Blob([JSON.stringify(notes, null, 2)], { type: 'application/json' });
        var a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = (input.files[0] ? input.files[0].name.replace(/\.[^.]+$/, '') : 'video') + '.notes.json';
        a.click();
      };
      input.onchange = function () {
        if (!input.files[0]) return;
        video.src = URL.createObjectURL(input.files[0]);
        video.onloadedmetadata = function () {
          info.textContent = input.files[0].name + ' — ' +
            video.duration.toFixed(2) + 's, ' + video.videoWidth + 'x' + video.videoHeight +
            ', ' + (input.files[0].size / 1048576).toFixed(2) + ' MiB';
        };
      };
      wrap.appendChild(input); wrap.appendChild(info); wrap.appendChild(video);
      wrap.appendChild(document.createElement('br')); wrap.appendChild(btn);
      el.appendChild(wrap);
    }
  };
})();
