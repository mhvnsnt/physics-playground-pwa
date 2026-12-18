/**
 * lab-draw.js — Lab instrument panel (2D canvas module)
 * ======================================================
 * CLEAN-ROOM RE-IMPLEMENTATION — NOT a verbatim port.
 *
 * Provenance (honest record): the film's lab was a 2D DOM overlay
 * (`<div id="lab"><canvas id="labCv">`, `drawLab` lines 593-686 of the
 * Life Cut v2 film `index.html`). That source file is NOT recoverable:
 * the life-cut-v2 workdir is gone from disk and GitHub code search for
 * `drawLab user:mhvnsnt` returns only the two doc mentions
 * (ROOMS-MANIFEST.md, REALISM-STACK.md). No verbatim source exists to
 * port. This module was therefore written from scratch from the manifest
 * description alone: "a 2D-canvas instrument panel (pressure/volume
 * plots, telemetry rows)". It reproduces the DESCRIBED behaviour, not
 * the original code. If the film workdir/repo containing
 * life-cut-v2/www/index.html is ever recovered, a verbatim-port lane
 * should diff this module against the original and reconcile.
 *
 * What it draws (per the manifest description):
 *  - pressure plot: pressure (mmHg) vs time, scrolling trace
 *  - volume plot: volume (mL) vs time, scrolling trace
 *  - telemetry rows: live numeric readouts (pressure, volume, flow,
 *    heart rate, elapsed time)
 *
 * Data: the module draws whatever state it is fed via `update(state)`.
 * The demo page (`lab.html`) feeds it a SYNTHETIC demo waveform
 * (labelled as such on the page) — a slow breathing-like pressure/volume
 * cycle. That demo data is not measured physiology and is never
 * presented as such.
 *
 * No dependencies. Works in any browser; also runnable headless in
 * Node with a canvas shim for proof renders.
 * Licence of this file: same as the repo (see repo LICENSE).
 * L6b closing lane, 2026-11-17. Closes C-63.
 */
(function (global) {
  'use strict';

  var DEFAULTS = {
    width: 960,
    height: 540,
    bg: '#0b0e13',
    panel: '#12161f',
    grid: '#232a38',
    text: '#c8d2e0',
    dimText: '#7d8aa0',
    pressureColor: '#ff5d5d',
    volumeColor: '#4da3ff',
    flowColor: '#7be0a3',
    historySeconds: 30,
    sampleHz: 30,
  };

  function clone(o) {
    var out = {};
    for (var k in o) out[k] = o[k];
    return out;
  }

  // --- synthetic demo waveform (DEMO ONLY, not measured data) ---
  // Slow cycle: pressure rises on "inhale", falls on "exhale"; volume
  // follows with a lag; flow is the derivative; HR drifts gently.
  function demoState(t) {
    var phase = (t / 6.0) * Math.PI * 2; // 6 s cycle
    var pressure = 12 + 8 * Math.sin(phase) + 1.5 * Math.sin(phase * 2.7 + 1.3);
    var volume = 480 + 210 * Math.sin(phase - 0.9) + 30 * Math.sin(phase * 3.1);
    var flow = 210 * Math.cos(phase - 0.9);
    var hr = 72 + 4 * Math.sin(t / 23.0);
    return {
      t: t,
      pressureMmHg: pressure,
      volumeMl: volume,
      flowMlS: flow,
      heartRateBpm: hr,
    };
  }

  function createLab(canvas, opts) {
    var o = clone(DEFAULTS);
    if (opts) for (var k in opts) o[k] = opts[k];
    var ctx = canvas.getContext('2d');
    var W = o.width, H = o.height;
    canvas.width = W;
    canvas.height = H;
    var hist = []; // {t, pressureMmHg, volumeMl, flowMlS, heartRateBpm}
    var maxHist = Math.ceil(o.historySeconds * o.sampleHz);

    function push(state) {
      hist.push(state);
      if (hist.length > maxHist) hist.splice(0, hist.length - maxHist);
    }

    function drawPlot(x, y, w, h, key, label, unit, color, min, max) {
      ctx.fillStyle = o.panel;
      ctx.fillRect(x, y, w, h);
      ctx.strokeStyle = o.grid;
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (var gy = 1; gy < 4; gy++) {
        ctx.moveTo(x, y + (h * gy) / 4);
        ctx.lineTo(x + w, y + (h * gy) / 4);
      }
      ctx.stroke();
      ctx.fillStyle = o.dimText;
      ctx.font = '12px monospace';
      ctx.fillText(label + ' (' + unit + ')', x + 8, y + 16);
      ctx.fillText(max.toFixed(0), x + 8, y + 30);
      ctx.fillText(min.toFixed(0), x + 8, y + h - 8);
      if (hist.length < 2) return;
      var t1 = hist[hist.length - 1].t;
      var t0 = t1 - o.historySeconds;
      ctx.strokeStyle = color;
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (var i = 0; i < hist.length; i++) {
        var s = hist[i];
        var px = x + ((s.t - t0) / o.historySeconds) * w;
        var v = (s[key] - min) / (max - min);
        var py = y + h - 6 - v * (h - 12);
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    }

    function drawTelemetry(x, y, w, h, state) {
      ctx.fillStyle = o.panel;
      ctx.fillRect(x, y, w, h);
      ctx.fillStyle = o.dimText;
      ctx.font = '12px monospace';
      ctx.fillText('TELEMETRY', x + 8, y + 16);
      var rows = [
        ['pressure', state.pressureMmHg.toFixed(1) + ' mmHg', o.pressureColor],
        ['volume', state.volumeMl.toFixed(0) + ' mL', o.volumeColor],
        ['flow', state.flowMlS.toFixed(0) + ' mL/s', o.flowColor],
        ['heart rate', state.heartRateBpm.toFixed(0) + ' bpm', o.text],
        ['elapsed', state.t.toFixed(1) + ' s', o.text],
      ];
      ctx.font = '16px monospace';
      for (var i = 0; i < rows.length; i++) {
        var ry = y + 44 + i * 28;
        ctx.fillStyle = o.dimText;
        ctx.fillText(rows[i][0], x + 8, ry);
        ctx.fillStyle = rows[i][2];
        ctx.fillText(rows[i][1], x + 130, ry);
      }
    }

    function draw(state) {
      push(state);
      ctx.fillStyle = o.bg;
      ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = o.text;
      ctx.font = 'bold 18px monospace';
      ctx.fillText('LAB — instrument panel', 12, 24);
      ctx.fillStyle = o.dimText;
      ctx.font = '12px monospace';
      ctx.fillText('pressure / volume plots + telemetry  ·  clean-room re-implementation (see header)', 12, 42);
      var pad = 12, top = 56;
      var plotW = W - pad * 2, plotH = Math.floor((H - top - pad * 3 - 150) / 2);
      drawPlot(pad, top, plotW, plotH, 'pressureMmHg', 'pressure', 'mmHg', o.pressureColor, 0, 25);
      drawPlot(pad, top + plotH + pad, plotW, plotH, 'volumeMl', 'volume', 'mL', o.volumeColor, 200, 750);
      drawTelemetry(pad, top + (plotH + pad) * 2, plotW, 150, state);
    }

    return { draw: draw, update: draw, demoState: demoState, history: function () { return hist.slice(); } };
  }

  global.LabDraw = { createLab: createLab, demoState: demoState };
})(typeof window !== 'undefined' ? window : globalThis);
