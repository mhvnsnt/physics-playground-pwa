// cc5-correctives.test.mjs — tests for cc5-correctives.mjs (L4, finding C-1).
// Run: node cc5-correctives.test.mjs  (exit 0 = all pass; writes results JSON)
import { readFileSync, writeFileSync } from "node:fs";
import { evaluateCC5Correctives } from "./cc5-correctives.mjs";

const results = { passed: 0, failed: 0, checks: [] };
function check(name, cond, detail = "") {
  results.checks.push({ name, pass: !!cond, detail });
  if (cond) results.passed++;
  else { results.failed++; console.error("FAIL:", name, detail); }
}
const approx = (a, b, eps = 1e-9) => Math.abs(a - b) < eps;

// --- synthetic set: 2 expression slots, 2 pose stages, 1 gap slot -------
const synth = {
  schema: "cc5-correctives/v1",
  model: "synthetic",
  expression_correctives_128: [
    { slot: 1, region: "mouth", driver: { class: "expression_combination", expressions: ["mouthSmileLeft", "mouthSmileRight"], rule: "product" }, slot_weight: 1.0,
      target: { kind: "morph", morph: "SmileFix" }, status: "built_morph" },
    { slot: 2, region: "eye", driver: { class: "expression_combination", expressions: ["eyeBlinkLeft", "eyeBlinkRight"], rule: "product" }, slot_weight: 0.5,
      target: { kind: "bone", bone: "DEF-lid.T.L", mode: "translate", axis: "X", gain_m: 0.0067 }, status: "built_bone" },
    { slot: 3, region: "mouth", driver: { class: "expression_combination", expressions: ["jawOpen", "mouthPucker"], rule: "product" }, slot_weight: 1.0,
      target: null, status: "gap", gap_reason: "no target" },
    { slot: 4, region: "mouth", driver: { class: "expression_combination", expressions: ["mouthSmileLeft", "mouthSmileRight"], rule: "product" }, slot_weight: 1.0,
      target: { kind: "morph", morph: "SmileFix" }, status: "built_morph" },
  ],
  pose_correctives: [
    { morph: "ThighFwd_35", driver_class: "joint_pose", joint: "Thigh", angle_deg: 35, side: "L", status: "built" },
    { morph: "ThighFwd_70", driver_class: "joint_pose", joint: "Thigh", angle_deg: 70, side: "L", status: "built" },
    { morph: "NeckTwist_Manual", driver_class: "joint_pose", joint: "Neck", angle_deg: null, side: null, status: "built" },
  ],
};

// 1. product rule: 0.5 * 0.8 = 0.4 per slot; slots 1 AND 4 both drive
// SmileFix, so the additive sum is 0.4 + 0.4 = 0.8
let r = evaluateCC5Correctives({ expression: { mouthSmileLeft: 0.5, mouthSmileRight: 0.8 } }, synth);
check("product rule 0.5*0.8=0.4 x2 slots -> 0.8", approx(r.morphWeights.SmileFix, 0.8), JSON.stringify(r.morphWeights));
// 2. one driver zero -> corrective off
r = evaluateCC5Correctives({ expression: { mouthSmileLeft: 1, mouthSmileRight: 0 } }, synth);
check("one driver zero -> off", (r.morphWeights.SmileFix ?? 0) === 0);
// 3. slot_weight multiplies (0.5) and bone gain in metres
r = evaluateCC5Correctives({ expression: { eyeBlinkLeft: 1, eyeBlinkRight: 1 } }, synth);
check("slot_weight 0.5 + gain_m", r.boneDrivers.length === 1 && approx(r.boneDrivers[0].value, 0.5 * 0.0067) && r.boneDrivers[0].unit === "m", JSON.stringify(r.boneDrivers));
// 4. additive clamp: slots 1+4 both drive SmileFix at 0.9 -> clamp 1.0
r = evaluateCC5Correctives({ expression: { mouthSmileLeft: 0.9, mouthSmileRight: 1 } }, synth);
check("morph sum clamps at 1.0", approx(r.morphWeights.SmileFix, 1.0), JSON.stringify(r.morphWeights));
// 5. gap slot reported when drivers active, no output produced
r = evaluateCC5Correctives({ expression: { jawOpen: 1, mouthPucker: 1 } }, synth);
check("gap slot reported", r.gaps.some((g) => g.slot === 3) && !r.fired.includes(3), JSON.stringify(r.gaps));
// 6. neutral -> all zeros
r = evaluateCC5Correctives({ expression: {}, joints: {} }, synth);
check("neutral -> zeros", Object.keys(r.morphWeights).length === 0 && r.boneDrivers.length === 0 && r.fired.length === 0 && r.gaps.length === 0);
// 7. pose staged: theta=17.5 -> stage35 ramps 0.5, stage70 off
r = evaluateCC5Correctives({ joints: { thigh_L: 17.5 } }, synth);
check("pose below first stage ramps", approx(r.morphWeights.ThighFwd_35, 0.5) && (r.morphWeights.ThighFwd_70 ?? 0) === 0, JSON.stringify(r.morphWeights));
// 8. pose staged: theta=52.5 -> stage35 holds 1, stage70 ramps 0.5
r = evaluateCC5Correctives({ joints: { thigh_L: 52.5 } }, synth);
check("pose between stages", approx(r.morphWeights.ThighFwd_35, 1) && approx(r.morphWeights.ThighFwd_70, 0.5), JSON.stringify(r.morphWeights));
// 9. pose staged: theta=90 -> both hold 1
r = evaluateCC5Correctives({ joints: { thigh_L: 90 } }, synth);
check("pose above top stage holds", approx(r.morphWeights.ThighFwd_35, 1) && approx(r.morphWeights.ThighFwd_70, 1));
// 10. pose: no joint angle -> nothing; manual (angle-less) entry reported
r = evaluateCC5Correctives({ joints: {} }, synth);
check("angle-less pose entry is manual, not auto-fired", r.manualPose.includes("NeckTwist_Manual") && !("NeckTwist_Manual" in r.morphWeights));
// 11. unknown morph target (inventory check) -> gap
r = evaluateCC5Correctives({ expression: { mouthSmileLeft: 1, mouthSmileRight: 1 } }, synth, new Set(["OtherMorph"]));
check("morph not in inventory -> gap", r.gaps.some((g) => g.slot === 1));

// --- real sets: structure + verified inventories ---------------------------
const READ = "/tmp/l4-read/";
for (const model of ["vielra", "mae-okyra"]) {
  const set = JSON.parse(readFileSync(`./${model}-cc5-correctives.json`, "utf8"));
  check(`${model}: schema`, set.schema === "cc5-correctives/v1");
  check(`${model}: 128 expression slots`, set.expression_correctives_128.length === 128);
  check(`${model}: slot numbers 1..128`, set.expression_correctives_128.every((s, i) => s.slot === i + 1));
  check(`${model}: region budgets 64/32/32`,
    set.expression_correctives_128.filter((s) => s.region === "mouth").length === 64 &&
    set.expression_correctives_128.filter((s) => s.region === "eye").length === 32 &&
    set.expression_correctives_128.filter((s) => s.region === "brow_cheek_nose").length === 32);
  check(`${model}: coverage sums to 128`, Object.values(set.coverage).reduce((a, b) => a + b, 0) === 128);
  check(`${model}: every slot has a driver rule`, set.expression_correctives_128.every((s) => s.driver.rule === "product" && s.driver.expressions.length === 2));
  // evaluator runs on a realistic input and produces no gaps
  const out = evaluateCC5Correctives(
    { expression: { mouthSmileLeft: 1, mouthSmileRight: 1, jawOpen: 0.5, eyeBlinkLeft: 0.6, browInnerUp: 0.8 },
      joints: { thigh_L: 35, thigh_R: 20 } }, set);
  check(`${model}: evaluator runs, no gaps on sample input`, out.gaps.length === 0 && out.fired.length > 0, `fired=${out.fired.length} gaps=${JSON.stringify(out.gaps)}`);
}
// Vielra: every bone target exists in her GLB nodes (sha-verified file)
const vset = JSON.parse(readFileSync("./vielra-cc5-correctives.json", "utf8"));
const vnodes = new Set(JSON.parse(readFileSync(READ + "vielra_node_names.json", "utf8")));
check("vielra: all bone targets exist in GLB nodes",
  vset.expression_correctives_128.every((s) => !s.target || s.target.kind !== "bone" || vnodes.has(s.target.bone)));
// Mae: every morph target exists in her verified inventory; pose morphs are her pJCMs
const mset = JSON.parse(readFileSync("./mae-okyra-cc5-correctives.json", "utf8"));
const maeAudit = JSON.parse(readFileSync(READ + "docs_build-a-bitch_ceiling_w16_morph-audit-mae.json", "utf8"));
const maeMorphs = new Set([...maeAudit.expression, ...maeAudit["expression/mouth-adjacent"], ...maeAudit.corrective, ...maeAudit.body]);
check("mae: all morph targets exist in verified inventory",
  mset.expression_correctives_128.every((s) => !s.target || s.target.kind !== "morph" || maeMorphs.has(s.target.morph)) &&
  mset.pose_correctives.every((p) => maeMorphs.has(p.morph)));
check("mae: 54 pose correctives = her 54 pJCMs", mset.pose_correctives.length === 54 && mset.pose_correctives.every((p) => p.morph.startsWith("pJCM")));
check("vielra: 2 pose correctives = her 2 ThighBwd FIX JCMs", vset.pose_correctives.length === 2 && vset.pose_correctives.every((p) => p.morph.includes("ThighBwd") && p.morph.endsWith("_FIX")));
// Mapping file cross-check
const mapping = JSON.parse(readFileSync("./vielra-mae-cc5-mapping.json", "utf8"));
check("mapping: schema cc5-mapping/v1", mapping.schema === "cc5-mapping/v1");
check("mapping: corrective counts match set files",
  mapping.models.vielra.corrective_128.built_bone === vset.coverage.built_bone &&
  mapping.models["mae-okyra"].corrective_128.built_morph === mset.coverage.built_morph &&
  mapping.models["mae-okyra"].corrective_128.built_bone === mset.coverage.built_bone);

writeFileSync("./cc5-correctives.test.results.json", JSON.stringify(results, null, 1));
console.log(`CC5 evaluator tests: ${results.passed} passed, ${results.failed} failed (${results.checks.length} checks)`);
if (results.failed > 0) process.exit(1);
