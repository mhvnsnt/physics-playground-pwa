/* tongue_step.js — Lane 3 (Honeybebou new-model program) — THE BRIDGE.
 *
 * FILLS the stub seam (hook-test lane, 2026-11-17): window.__tongueStep is
 * called by the harness AFTER fsmpHandle.step() and BEFORE the cheek
 * skinning + render, once per frame. This file applies the BAKED
 * XPBD-corrected tongue bone poses (tongue_corrected.json) — per-frame
 * tongue01-04 parent-local positions + local quaternions, fitted in Node
 * by least squares to the LIVE XPBD tet-tongue surface (see
 * honeybebou-tongue-drive.mjs + the lane report for the live solve).
 *
 * WHAT IS LIVE VS BAKED (stated plainly):
 *  - LIVE (computed in Node over all 216 frames): the XPBD tet-tongue
 *    solve — volume constraint (hydrostat), transverse/vertical fibre
 *    protrusion activation (driveTongueProtrusion), SDF teeth contact +
 *    lip capsules with saliva friction mu=0.04, seeded from the kinematic
 *    v3 bone pose. Per-frame clearance / contacts / tip travel / width /
 *    volume are measured in that solve (xpbd_eval_honey.json).
 *  - BAKED (this file): the per-frame bone poses fitted to the live
 *    surface (fit residual reported per frame in the JSON). The
 *    classic-script harness has no live LBS seedPositions path and no
 *    ESM import of the XPBD core, so the render plays back the fitted
 *    poses. The fit residual (max mm) is the honesty metric: if it is
 *    small, the rendered tongue IS the simulated tongue.
 *  - KINEMATIC SEED: the v3 TW drivers (tongueOut/txTongueLateral)
 *    provide the seed pose only. The XPBD solve + volume constraint +
 *    contacts produce the rendered shape; the seed is the pose target,
 *    not the physics.
 *  - The FSMP bone layer carries the pose into the render: the harness
 *    driveTongue() pins tongue01-04 pre-step; this step overrides the
 *    post-step bone transforms with the corrected poses. Rotations stay
 *    kinematic (fixed in the fit); only translations carry the XPBD
 *    correction (max correction mm is in the JSON).
 *
 * The step also publishes window.__tongueMeasure per frame (clearance,
 * contacts, tip travel, width, volume drift from the live solve) and
 * window.__tongueApplied (the bone world position actually written, for
 * the capture to verify the override landed). If the JSON fails to load,
 * window.__tongueStepError is set and the harness renders the v3
 * kinematic tongue — never a silent fake.
 */
(function () {
  var corr = null;
  var failed = null;
  window.__tongueCorrectedLoaded = false;
  window.__tongueStepError = null;
  window.__tongueMeasure = null;
  window.__tongueApplied = null;

  fetch('tongue_corrected.json')
    .then(function (r) {
      if (!r.ok) throw new Error('tongue_corrected.json HTTP ' + r.status);
      return r.json();
    })
    .then(function (j) {
      corr = j;
      window.__tongueCorrectedLoaded = true;
    })
    .catch(function (e) {
      failed = String(e && e.message ? e.message : e);
      window.__tongueStepError = failed;
    });

  window.__tongueStep = function (frameIndex, ch) {
    if (failed) return;
    if (!corr || !corr.frames || !corr.frames[frameIndex]) return;
    if (typeof bones === 'undefined') {
      window.__tongueStepError = 'bones not reachable from tongue_step.js';
      return;
    }
    var fr = corr.frames[frameIndex];
    var names = ['tongue01', 'tongue02', 'tongue03', 'tongue04'];
    for (var k = 0; k < names.length; k++) {
      var n = names[k];
      var b = bones[n];
      var bp = fr.bones && fr.bones[n];
      if (!b || !bp) continue;
      b.position.set(bp.p[0], bp.p[1], bp.p[2]);
      b.quaternion.set(bp.q[0], bp.q[1], bp.q[2], bp.q[3]);
      // FIX (C, Lane B) — per-bone transverse scale (local X/Z, Y untouched):
      // the solved tet's measured width ratio at this station, as a LOCAL
      // scale (world ratio / parent world ratio). Absent on old JSONs — then
      // the render is the Lane 3 behaviour (no thinning channel).
      if (fr.scales && fr.scales[n]) {
        var sc = fr.scales[n];
        b.scale.set(sc[0], sc[1], sc[2]);
      }
    }
    // Verify the write landed: world position of tongue03 after the set.
    var t3 = bones['tongue03'];
    if (t3) {
      t3.updateWorldMatrix(true, false);
      var v = new THREE.Vector3();
      t3.getWorldPosition(v);
      window.__tongueApplied = {
        frame: frameIndex,
        tongue03World: [+v.x.toFixed(5), +v.y.toFixed(5), +v.z.toFixed(5)],
      };
    }
    window.__tongueMeasure = {
      frame: frameIndex,
      minClearAfterMm: fr.minClearAfterMm !== undefined ? fr.minClearAfterMm : null,
      minClearBeforeMm: fr.minClearBeforeMm !== undefined ? fr.minClearBeforeMm : null,
      contacts: fr.contacts !== undefined ? fr.contacts : null,
      tipCorrectionMm: fr.tipCorrectionMm !== undefined ? fr.tipCorrectionMm : null,
      tipDispMm: fr.tipDispMm || null,
      tipDispMagMm: fr.tipDispMagMm !== undefined ? fr.tipDispMagMm : null,
      widthFreeMm: fr.widthFreeMm !== undefined ? fr.widthFreeMm : null,
      volDriftVsBindPct: fr.volDriftVsBindPct !== undefined ? fr.volDriftVsBindPct : null,
      fitResidualMaxMm: fr.fitResidualMaxMm !== undefined ? fr.fitResidualMaxMm : null,
      fitResidualMeanMm: fr.fitResidualMeanMm !== undefined ? fr.fitResidualMeanMm : null,
      corrMaxMm: fr.corrMaxMm !== undefined ? fr.corrMaxMm : null,
      widthRatio: fr.widthRatio || null,
      scales: fr.scales || null,
    };
  };
})();
