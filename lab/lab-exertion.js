/* Physique Lab — Exertion & Intimacy Meter (served lab).
 * Plain words, non-graphic: one meter, 0 to 1, for a consensual adult
 * NSFW sandbox, adults only, private use only. It rises with input
 * (work, play, intimacy in the scene) and falls back on rest. It also
 * shows heat (37 to 40.5 C), a shine number, a hideable graph, and an
 * optional exertion sound that is OFF by default.
 * Formula: dS/dt = -alpha*S + beta*I*(1-S). Heat = 37 + 3.5*S^2.
 * This lab does not claim the pointer, so the camera keeps working.
 * It does not describe or simulate any specific act.
 */
(function () {
  'use strict';
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function createMeter(alpha, beta) {
    var s = 0;
    return {
      get saturation() { return s; },
      get heat() { return 37 + 3.5 * s * s; },
      step: function (input, dt) {
        s = clamp(s + (-alpha * s + beta * clamp(input, 0, 1) * (1 - s)) * dt, 0, 1);
        return s;
      },
      reset: function () { s = 0; }
    };
  }
  function sheenAmount(saturation, heat) {
    return clamp(saturation, 0, 1) * clamp((heat - 37) / 3, 0, 1);
  }
  if (typeof window !== 'undefined' && window.PhysicsLab) {
    var Lab = window.PhysicsLab;
    var meter = createMeter(0.10, 0.50);
    var input = 0.3, alpha = 0.10, beta = 0.50, showGraph = true;
    var series = [], graphEl = null, meterEl = null, audioOn = false, audioCtx = null, osc = null, gainNode = null;
    function pushSeries() { series.push(meter.saturation); while (series.length > 300) series.shift(); }
    function drawGraph() {
      if (!graphEl || !showGraph) return;
      var ctx2d = graphEl.getContext ? graphEl.getContext('2d') : null;
      if (!ctx2d) return;
      var w = graphEl.width, h = graphEl.height;
      ctx2d.clearRect(0, 0, w, h);
      ctx2d.beginPath();
      series.forEach(function (v, i) {
        var x = series.length === 1 ? 0 : (i / (series.length - 1)) * w;
        var y = h - v * h;
        if (i === 0) ctx2d.moveTo(x, y); else ctx2d.lineTo(x, y);
      });
      ctx2d.stroke();
    }
    function refresh() {
      if (meterEl) meterEl.textContent = 'Meter: ' + meter.saturation.toFixed(2) + '  Heat: ' + meter.heat.toFixed(1) + ' C  Shine: ' + sheenAmount(meter.saturation, meter.heat).toFixed(2);
      drawGraph();
    }
    Lab.labs = Lab.labs || {};
    Lab.labs.exertion = {
      title: 'Exertion & Intimacy Meter',
      hint: 'Adults only, consensual NSFW sandbox, private use. A meter, a graph, and an optional sound — all numbers, no graphic detail.',
      enter: function () { meter.reset(); series = []; },
      exit: function () { if (osc) { try { osc.stop(); } catch (e) {} } osc = null; audioCtx = null; audioOn = false; },
      update: function (dt) {
        meter.step(input, dt || 0.016);
        pushSeries();
        // Audio, only if the user turned it on in controls.
        if (audioOn && osc && gainNode) {
          try {
            osc.frequency.value = 90 + 40 * meter.saturation;
            var chest = 0.85 + 0.15 * Math.sin(Date.now() / 1000);
            gainNode.gain.value = clamp((chest - 0.85) / 0.3, 0, 1) * meter.saturation * 0.3;
          } catch (e) {}
        }
        refresh();
      },
      onPointerDown: function () { return false; }, // camera keeps the pointer
      buildControls: function (el) {
        if (Lab.ui && Lab.ui.note) Lab.ui.note(el, 'Adults only, consensual NSFW sandbox, private use only. All characters are adults. This is a meter and a graph — turn input up, watch it rise, let it fall on rest.');
        if (Lab.ui && Lab.ui.slider) {
          Lab.ui.slider(el, 'Scene input', 0, 1, 0.05, input, function (v) { input = v; });
          Lab.ui.slider(el, 'Decay (alpha)', 0, 0.5, 0.01, alpha, function (v) { alpha = v; meter = createMeter(alpha, beta); });
          Lab.ui.slider(el, 'Response (beta)', 0, 1, 0.05, beta, function (v) { beta = v; meter = createMeter(alpha, beta); });
        }
        if (Lab.ui && Lab.ui.button) {
          Lab.ui.button(el, 'Show / hide graph', function (on) { showGraph = on; if (graphEl) graphEl.style.display = showGraph ? '' : 'none'; }, true);
          Lab.ui.button(el, 'Exertion sound: off (tap to turn on)', function (on) {
            audioOn = on;
            if (on && typeof window !== 'undefined' && window.AudioContext) {
              try { audioCtx = new window.AudioContext(); osc = audioCtx.createOscillator(); gainNode = audioCtx.createGain(); gainNode.gain.value = 0; osc.type = 'sawtooth'; osc.connect(gainNode); gainNode.connect(audioCtx.destination); osc.start(); } catch (e) { audioOn = false; }
            } else if (!on && osc) { try { osc.stop(); } catch (e) {} osc = null; }
          }, true);
          Lab.ui.button(el, 'Reset meter', function () { meter.reset(); series = []; refresh(); });
        }
        if (typeof document !== 'undefined') {
          meterEl = document.createElement('p'); meterEl.className = 'lab-note'; el.appendChild(meterEl);
          graphEl = document.createElement('canvas'); graphEl.width = 320; graphEl.height = 100; el.appendChild(graphEl);
        }
        refresh();
      },
      _meter: meter, _sheenAmount: sheenAmount, _createMeter: createMeter
    };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { createMeter: createMeter, sheenAmount: sheenAmount };
})();
