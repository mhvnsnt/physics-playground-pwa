/* Physics Playground — LAB: Video Study Showcase.
 * Surfaces the owner's six-video study (tools/video-study extraction in
 * data/video-study/) inside the app: per-video capability, scene map,
 * transcript summary, on-screen text volume, CLIP tag vocabulary and pose
 * coverage — plus the flip study's skeleton overlay, replayed live from
 * its extracted 2D landmark data (content/mocap/overlay-2d.json), and a
 * jump into the Mocap Lab, which is where V5's data ended up as a
 * playable system. The videos themselves are the owner's uploads and are
 * NOT committed (the repo .gitignore bans video files); the showcase
 * embeds only extracted data. */
(function () {
'use strict';
if (typeof window === 'undefined' || !window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var INDEX_URL = 'data/video-study/index.json';
var dataPromise = null;
function loadData() {
  if (!dataPromise) {
    dataPromise = fetch(INDEX_URL).then(function (r) { return r.json(); }).then(function (idx) {
      return Promise.all(idx.videos.map(function (v) {
        return Promise.all([
          fetch('data/video-study/' + v.id + '/pose.json').then(function (r) { return r.json(); }).catch(function () { return null; }),
          fetch('data/video-study/' + v.id + '/transcript.txt').then(function (r) { return r.text(); }).catch(function () { return ''; }),
          fetch('data/video-study/' + v.id + '/ocr.json').then(function (r) { return r.json(); }).catch(function () { return null; })
        ]).then(function (a) {
          return { v: v, pose: a[0], transcript: a[1], ocr: a[2] };
        });
      }));
    });
  }
  return dataPromise;
}

function shortTitle(v) {
  var cap = v.capability || v.id;
  var cut = cap.split(':')[0];
  return v.id.toUpperCase() + ' — ' + (cut.length > 64 ? cut.slice(0, 64) + '…' : cut);
}
function tagChips(v) {
  var seen = {}, out = [];
  (v.scenes || []).forEach(function (s) {
    if (s.top_tag && !seen[s.top_tag]) { seen[s.top_tag] = 1; out.push(s.top_tag); }
  });
  return out.slice(0, 5);
}
function ocrCount(ocr) {
  if (!ocr) return 0;
  if (Array.isArray(ocr.lines)) return ocr.lines.length;
  if (Array.isArray(ocr)) return ocr.length;
  if (ocr.unique_lines) return ocr.unique_lines.length || ocr.unique_lines;
  return 0;
}

function buildUI(el, items) {
  el.innerHTML = '';
  UI.note(el, 'Six reference videos, studied end-to-end by the video-study stack (pose, face, OCR, CLIP tags, transcripts, scene detection). Extracted data lives in data/video-study/ — this is the in-app index. The flip (V5) is playable in the Mocap Lab.');
  items.forEach(function (it) {
    var v = it.v;
    var card = document.createElement('div');
    card.className = 'showcase-card';
    var h = document.createElement('div');
    h.className = 'lab-sub';
    h.textContent = shortTitle(v);
    card.appendChild(h);
    var meta = [];
    if (v.creator) meta.push(v.creator);
    if (v.meta) meta.push(Math.round(v.meta.duration_s) + 's · ' + v.meta.width + '×' + v.meta.height + ' · ' + v.meta.fps + ' fps');
    if (v.scenes) meta.push(v.scenes.length + ' scenes');
    if (it.pose) meta.push('pose ' + it.pose.frames_detected + '/' + it.pose.frames_total + ' frames (' + Math.round(it.pose.detection_share * 100) + '%)');
    var oc = ocrCount(it.ocr);
    if (oc) meta.push(oc + ' on-screen text lines');
    UI.note(card, meta.join(' · '));
    if (v.feeds) UI.note(card, 'Feeds: ' + v.feeds);
    var tags = tagChips(v);
    if (tags.length) {
      var tr = UI.row(card, 'chip-row');
      tags.forEach(function (t) { var s = document.createElement('span'); s.className = 'lab-val'; s.textContent = t; tr.appendChild(s); });
    }
    if (it.transcript) {
      var tr2 = it.transcript.trim().replace(/\s+/g, ' ');
      UI.note(card, 'Transcript: ' + (tr2.length > 220 ? tr2.slice(0, 220) + '…' : tr2));
    }
    if (v.id === 'v5') {
      var cv = document.createElement('canvas');
      cv.width = 288; cv.height = 512;
      cv.style.width = '100%'; cv.style.borderRadius = '10px'; cv.style.marginTop = '6px';
      cv.style.background = '#0b0f14';
      card.appendChild(cv);
      var pr = UI.row(card);
      var pbtn = UI.button(pr, '▶ Overlay', function (on, btn) {
        lab._player.playing = !lab._player.playing;
        btn.textContent = lab._player.playing ? '❚❚ Overlay' : '▶ Overlay';
      });
      var flab = document.createElement('span');
      flab.className = 'lab-val'; flab.textContent = 'overlay: loading…';
      pr.appendChild(flab);
      lab._player = { canvas: cv, label: flab, btn: pbtn, data: null, frame: 0, playing: true, last: null };
      fetch('content/mocap/overlay-2d.json').then(function (r) { return r.json(); }).then(function (d) {
        lab._player.data = d;
        drawOverlay(lab._player, 0);
      }).catch(function () { flab.textContent = 'overlay data failed to load'; });
      UI.note(card, 'Skeleton overlay replayed from the mocap study\'s own landmark data — the same tracking that produced the BVH in the Mocap Lab (397 detected of 513 frames; gaps hold the last pose). No video file: the repo keeps uploads out, data only.');
      var br = UI.row(card);
      UI.button(br, 'Open in Mocap Lab', function () {
        if (window.__labTest && window.__labTest.enter) window.__labTest.enter('mocap');
      });
    }
    el.appendChild(card);
  });
  var lh = document.createElement('div');
  lh.className = 'lab-sub'; lh.textContent = 'What the study taught the Lab';
  el.appendChild(lh);
  UI.note(el, 'V3\'s transcript is a complete soft-body jiggle recipe (belly vertex group → separate → grid fill → pin group → cloth) — the method behind the Funnel/Softbody labs. V1 exposed the Live2D parameter set that the Face Parameters panel is built from. V5\'s spring measurements became the Mocap Lab\'s v1/v2 jiggle presets. Full notes: data/video-study/LEARNINGS.md in the repo.');
}

/* MediaPipe BlazePose connection pairs for the overlay replay. */
var CONNECTIONS = [[0,1],[1,2],[2,3],[3,7],[0,4],[4,5],[5,6],[6,8],[9,10],[11,12],[11,13],[13,15],[15,17],[15,19],[15,21],[17,19],[12,14],[14,16],[16,18],[16,20],[16,22],[18,20],[11,23],[12,24],[23,24],[23,25],[24,26],[25,27],[26,28],[27,29],[28,30],[29,31],[30,32],[27,31],[28,32]];
var EVENTS = { 222: 'takeoff', 247: 'inversion', 288: 'landing', 339: 'settle' };
function drawOverlay(P, f) {
  if (!P.data || !P.canvas) return;
  var d = P.data, ctx2 = P.canvas.getContext('2d');
  var fr = d.frames[f];
  if (fr) P.last = fr;
  var pts = fr || P.last;
  ctx2.fillStyle = '#0b0f14'; ctx2.fillRect(0, 0, P.canvas.width, P.canvas.height);
  if (!pts) { P.label.textContent = 'overlay: frame ' + f + ' (no detection)'; return; }
  var sx = P.canvas.width / d.w, sy = P.canvas.height / d.h;
  ctx2.strokeStyle = '#58a6ff'; ctx2.lineWidth = 2; ctx2.beginPath();
  CONNECTIONS.forEach(function (c) {
    ctx2.moveTo(pts[c[0]] * sx, pts[33 + c[0]] * sy);
    ctx2.lineTo(pts[c[1]] * sx, pts[33 + c[1]] * sy);
  });
  ctx2.stroke();
  ctx2.fillStyle = '#f778ba';
  for (var i = 0; i < 33; i++) { ctx2.beginPath(); ctx2.arc(pts[i] * sx, pts[33 + i] * sy, 2.2, 0, 6.2832); ctx2.fill(); }
  P.label.textContent = 'overlay frame ' + f + ' / ' + (d.frames.length - 1) + (EVENTS[f] ? ' · ' + EVENTS[f] : '') + (fr ? '' : ' (held)');
}

var lab = {
  title: 'Video Study',
  hint: '<b>Six studied videos</b> — extracted pose, face, text and tags, with the flip overlay replayed from data. Data: <b>data/video-study/</b>.',
  update: function (t, dt) {
    var P = lab._player;
    if (!P || !P.data || !P.playing) return;
    P.acc = (P.acc || 0) + dt;
    var step = 1 / (P.data.fps || 30);
    while (P.acc >= step) {
      P.acc -= step;
      P.frame = (P.frame + 1) % P.data.frames.length;
      drawOverlay(P, P.frame);
    }
  },
  enter: function (ctx) {
    var el = lab._controlsEl;
    if (el) UI.note(el, 'Loading study index…');
    loadData().then(function (items) {
      if (lab._controlsEl) buildUI(lab._controlsEl, items);
      lab._items = items;
    }).catch(function () { if (lab._controlsEl) UI.note(lab._controlsEl, 'Study index failed to load.'); });
  },
  exit: function () { if (lab._player) lab._player.playing = false; },
  buildControls: function (el) { lab._controlsEl = el; el.innerHTML = ''; }
};
lab._state = function () {
  return { videos: lab._items ? lab._items.length : 0, loaded: !!lab._items,
    overlayFrames: lab._player && lab._player.data ? lab._player.data.frames.length : 0 };
};
Lab.labs.showcase = lab;
})();
