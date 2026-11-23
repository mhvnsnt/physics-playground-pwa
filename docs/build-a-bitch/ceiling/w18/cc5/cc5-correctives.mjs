// cc5-correctives.mjs — additive evaluator for cc5-correctives/v1 sets.
// L4 (CEILING-completion 2026-11-17), finding C-1.
//
// Two driver classes (see docs/build-a-bitch/ceiling/w18/cc5/CC5-MAPPING.md):
//   1. expression_combination — a corrective-expression slot fires on the
//      COMBINATION of two expression sliders (CC5 manual). Weight =
//      w(driver[0]) * w(driver[1]) * slot_weight. Both drivers must be
//      active; one at zero means the corrective is off.
//   2. joint_pose — a pose corrective (DAZ pJCM / XtPM FIX JCM) fires on a
//      joint angle. Staged interpolation, same rule as the w17 JCM
//      manifests: stages sorted by angle; below the first stage the weight
//      ramps 0 -> 1 from 0 deg to the stage angle; between stages the lower
//      stage holds 1 while the next ramps in; above the top stage the top
//      holds 1 and every lower stage holds 1.
// Targets: morph (additive weight, clamped 0..1) or bone (a driver value:
//   translate -> metres from gain_m; rotate -> radians from gain_rad;
//   Mae's unitless gain -> unitless value). Slots with no target are
//   reported in `gaps` when their drivers are active — never silently
//   dropped, never faked as built.
//
// Inputs:
//   inputs = { expression: { <ARKit-52 slot>: 0..1 }, joints: { "<Joint>" or
//              "<Joint>_<L|R>": degrees } }   (joint keys matched
//              case-insensitively; side suffix optional when the entry has
//              no side)
//   set = parsed cc5-correctives/v1 JSON object
//   inventory = optional Set of morph names on the model (unknown morph
//              targets are reported as gaps)
// Output:
//   { morphWeights, boneDrivers, fired, gaps, manualPose }
//     morphWeights: { morphName: 0..1 }
//     boneDrivers: [{ bone, mode, axis, value, unit, slot, driver }]
//     fired: [slot numbers that produced output]
//     gaps: [{ slot, reason }] — active drivers with no usable target
//     manualPose: [morph names] — pose entries with no angle (cannot be
//              driven from a joint angle; fire only by explicit request)
export function evaluateCC5Correctives(inputs, set, inventory = null) {
  const expression = (inputs && inputs.expression) || {};
  const joints = (inputs && inputs.joints) || {};
  const morphWeights = {};
  const boneDrivers = [];
  const fired = [];
  const gaps = [];
  const manualPose = [];

  const clamp01 = (v) => Math.min(1, Math.max(0, v));

  function addMorph(morph, w, slot) {
    if (inventory && !inventory.has(morph)) {
      gaps.push({ slot, reason: `morph target ${morph} not in model inventory` });
      return;
    }
    morphWeights[morph] = clamp01((morphWeights[morph] || 0) + w);
  }

  function addBone(target, w, slot, driverLabel) {
    const out = {
      bone: target.bone, mode: target.mode || "translate",
      axis: target.axis || "X", slot, driver: driverLabel,
    };
    if (target.mode === "rotate") {
      out.value = w * (target.gain_rad ?? target.gain ?? 1);
      out.unit = "rad";
    } else if (target.gain_m !== undefined) {
      out.value = w * target.gain_m;
      out.unit = "m";
    } else {
      out.value = w * (target.gain ?? 1);
      out.unit = "unitless";
    }
    boneDrivers.push(out);
  }

  function applyTarget(target, w, slot, driverLabel) {
    if (!target) {
      gaps.push({ slot, reason: "no target on this model" });
      return;
    }
    if (target.kind === "morph") addMorph(target.morph, w, slot);
    else if (target.kind === "bone") addBone(target, w, slot, driverLabel);
    else gaps.push({ slot, reason: `unknown target kind ${target.kind}` });
  }

  // --- 1. expression-combination slots -----------------------------------
  for (const s of set.expression_correctives_128 || []) {
    const [a, b] = s.driver.expressions;
    const wa = clamp01(expression[a] ?? 0);
    const wb = clamp01(expression[b] ?? 0);
    const w = wa * wb * (s.slot_weight ?? 1);
    if (w <= 0.001) continue;
    if (s.status === "gap" || !s.target) {
      gaps.push({ slot: s.slot, reason: s.gap_reason || "gap slot with active drivers" });
      continue;
    }
    applyTarget(s.target, w, s.slot, `${a}*${b}`);
    fired.push(s.slot);
  }

  // --- 2. joint-pose correctives (staged interpolation) --------------------
  const groups = new Map(); // key: joint|side -> [{entry, angle}]
  for (const p of set.pose_correctives || []) {
    if (p.angle_deg === null || p.angle_deg === undefined) {
      manualPose.push(p.morph);
      continue;
    }
    const key = `${String(p.joint).toLowerCase()}|${p.side || ""}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(p);
  }
  const jointLookup = {};
  for (const [k, v] of Object.entries(joints)) jointLookup[k.toLowerCase()] = v;

  for (const [key, entries] of groups) {
    const [joint, side] = key.split("|");
    let theta = jointLookup[`${joint}_${side.toLowerCase()}`];
    if (theta === undefined) theta = jointLookup[joint];
    if (theta === undefined || theta <= 0) continue;
    const stages = [...entries].sort((x, y) => x.angle_deg - y.angle_deg);
    for (let i = 0; i < stages.length; i++) {
      const cur = stages[i];
      const prev = i > 0 ? stages[i - 1] : null;
      let w = 0;
      if (theta >= cur.angle_deg) w = 1;
      else if (prev && theta > prev.angle_deg) {
        w = (theta - prev.angle_deg) / (cur.angle_deg - prev.angle_deg);
      } else if (!prev) {
        w = theta / cur.angle_deg;
      }
      if (w <= 0.001) continue;
      addMorph(cur.morph, clamp01(w), `pose:${cur.morph}`);
      fired.push(`pose:${cur.morph}`);
    }
  }

  return { morphWeights, boneDrivers, fired, gaps, manualPose };
}

export const CC5_CORRECTIVES_SCHEMA = "cc5-correctives/v1";
