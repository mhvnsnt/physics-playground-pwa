# W16 — Mae Okyra measure → mapping → first clip (CEILING Phase 3)

**Lane:** W16 · **Date:** 2026-11-16 · **Workdir:** `~/workspace/_ceiling-100-20261116/build/w16-mae-okyra/`
**Target:** `mhvnsnt/physics-playground-pwa` · **Status:** LANDED (PR number filled on merge — see footer)
**Model:** Mae Okyra, #4 in the standing top five (PR #204) — Blender blend author-original, Genesis 8 lineage

## Licence — READ FIRST

**Mae Okyra is CC BY-NC-ND 4.0** (baloonyboi via SmutBase). **LAFAN1 is CC BY-NC-ND 4.0**
(Ubisoft La Forge Animation Dataset, SIGGRAPH 2020, Harvey et al.).

**ND VERDICT (this lane, recorded):** the retargeted clip GLB (`LAFAN1_walk1_MaeOkyra_v3.glb`,
6,654,552 B) is a derivative of TWO CC BY-NC-ND works (Mae's mesh + LAFAN1 motion). The ND
term forbids distributing adapted material, so **the derivative GLB does NOT ship in this PR** —
it is held at the workdir (`out/LAFAN1_walk1_MaeOkyra_v3.glb`, sha256 below) for the owner's own
use, same as W11 held Adri's GLBs. What ships in this PR is NOT a derivative: measurement
tables, morph audit, mapping table (facts about the files), our own retargeter code, metrics,
and verification stills (documentation of the work, per repo precedent). The measurement /
audit / mapping work is not gated by the licence — licence never gates studying a method.
Any decision to distribute the derivative GLB is the owner's, not this lane's.

## What was done

1. **MEASURED** Mae Okyra from her own source files in-repo (served GLB on main + source
   blend from release `model-intake-20261108`), same instrument as the top-five ranking
   (`measure_glb.py` / Blender 5.2.3 headless / GLB JSON-chunk name extraction /
   camelCase-aware classification). Her joint count was UNMEASURED before this lane — now closed.
2. **AUDITED** her 969 morphs into expression / body / corrective roles (W15 category scheme).
3. **BUILT** the per-model ARKit-52 mapping table (52 entries, face + motion driving).
4. **PRODUCED her FIRST driven clip**: LAFAN1 walk1 retargeted through the W5 gated pipeline
   (PR #203), with two retargeter fixes this lane had to build to make it work at all
   (mean-frame reference + twin drive — see §Retarget). Proved with a fresh own-eyes VIDEO
   vs the source clip.
5. **DRIVE-TESTED the face mapping** in Blender — and found a real defect in the served file
   (see §Face drive test).

## Measurement (served GLB = `examples/maeokyra/MaeOkyra.glb` on main)

| Item | Value |
|---|---|
| Served GLB | 6,563,484 B, sha256 `35c3d900cdce5bb7685b82a11a3f1bda294d88059559a6c7175d215099c8c262`, git blob `be10172707cb7a42b5864ab1875e0b2359fcb527` |
| Geometry | 95,512 verts / 178,268 tris / 26 meshes / 2 skins / 8 images / 9 materials / 0 animations |
| Generator | glTF-Transform v4.5.1, `EXT_meshopt_compression` |
| Morphs raw | **969** (BaseFace.001 174 = 58 names × 3 prims; BaseModel 245; BaseModel_Inner 550 = 275 names × 2 prims) |
| Morphs unique | **341** (served is a strict SUBSET of source; 0 served-only names) |
| Joint count | **2,033** joint slots across 2,175 nodes — FaceitRig 527 (face rig) + rig 1,506 (body Rigify control rig) |
| Source blend | `MaeOkyra_1.blend`, release `model-intake-20261108`, 290,401,487 B, sha256 `a6d13fd761a60ebd02ffaad18206ba02260d9f5b32ae7199d39daa7c9cc51ee3` (DELETE after lane per one-store rule — release is the store) |
| Source shape keys | 6 meshes, 1,227 key blocks; unique names 393. 52 source-only keys dropped in the served export (Basis, `Armature`, BicepCurb_L/R, CTRL/PBM Gens variants, Hip Adjuster L/R, unnamed `Key 17/271/272/273/274/277/278/281/282`, PBMBreastsImplantsL/R). KEKey.006/.007 orphans in NEITHER list — Blender deletes them on load (confirmed 5.2.3 + 4.2.23). Source actions: 0. |
| Weighted census (Blender, weight>0) | BaseModel 21,423 verts / 379 groups; BaseFace 3,861 verts / 788 groups (97 DEF). DEF_HipDeform_L/R 5,146/5,135 verts; BreastCage 3,881 + BreastCage_L/R 1,983 each; Pectoral chains 67 groups; Ass_L/R 14 bones; GluteHole 8 bones. NO hand-finger bones at all (hands end at hand.l/hand.r + twists). NO `breast`-named bones (breast zone is BreastCage-driven). Toes DO have full `_def` chains. |
| Face bones | FaceitRig 516/527 face; DEF face bones 103; distinct DEF face controls **21** (brow.B/T, cheek.B/T, chin, eye, eye_iris, eye_master, face, forehead, jaw, jaw_master, lid.B/T, lip.B/T, nose, teeth.B/T, temple, tongue) |
| Skin mapping | Skin 0 FaceitRig → BaseFace + Eye only; skin 1 rig → all body meshes |
| Rest pose | Root (root.x) world Y 1.601 m, head.x 2.262 m, foot.l/r 0.072 m — character ~2.26 m tall in this rig |
| GLB import check | Blender 5.2.3 imports the meshopt GLB fine. Export difference recorded: BaseModel 291 vertex groups in GLB vs 379 in blend (88 dropped); BreastCage has 0 weight in the GLB (was 3,881 in blend) |

`measure_glb.py` `bin_usage` FAILED (meshopt, same caveat as Da'Ree) — per-joint weight counts
unreadable from raw BIN; closed instead by the Blender source audit above.

## Morph audit (unique 341 — `morph-audit-mae.json`)

| Role | Count | Notes |
|---|---|---|
| expression | 14 | Fac_Eye_* 9 + BatEar / BatEar_Down / ElfEar / FireEmblemFace / LokiFace 5 |
| expression / mouth-adjacent | 25 | Fac_Mth_* visemes: Aa/Ee/Ii/Oo/Uu + Laugh1–3 + L/R variants |
| corrective | 54 | pJCM* — DAZ Genesis 8 pose JCMs, full set (abdomen, chest, collar, forearm, hand, head/neck, pelvis, shin, shoulder, thigh) |
| body | 223 | FBM/PBM/SCL DAZ body-shape 147 + CTRL body-control 14 + body-zone 12 + other-body 50 |
| unclassified / orphan | 25 | Reverted / DoNotTouch artifacts, kept in file, never driven |
| **Total** | **341** | 14+25+54+223+25 ✓ |

ARKit-52 by exact name: **0/52**. Face is BONE-driven (FaceitRig) + viseme/eye morphs;
brow/cheek have NO morphs (bones only). Genesis 8 lineage confirmed by FBM/PBM/pJCM naming.
FaceIt note: her face rig is FaceIt-generated (FaceIt is a paid $78 Blender add-on —
methods reference only, per hard rules).

## ARKit-52 mapping table (`arkit52-mae-mapping.json`)

52 entries, all morph refs verified to exist in the served unique set, all bone refs verified
to exist in the FaceitRig skin. 26/52 entries have a morph; 26 are bone-only. 21 distinct
morphs used. Examples: jawOpen → Fac_Mth_Down + Fac_Mth_Aa1 + DEF-jaw_master/DEF-jaw;
eyeBlink L/R → Fac_Eye_Close (bilateral morph; bone carries the side) + DEF-lid.T/B;
mouthSmile → Fac_Mth_Laugh1/2 + DEF-lip.T + DEF-cheek.T; tongueOut → DEF-tongue +
DEF-tongue.001–.004, no tongue morph. PARTIAL entries (no morph, bone only, flagged):
mouthFrown L/R, mouthPress L/R, mouthRollLower/Upper, noseSneer L/R.

**Status after the drive test (see §Face drive test): PARTIALLY VERIFIED.** The table now
carries a `verification` block: the served Fac_* morphs are BROKEN (BaseFace.001 defect) and
must NOT be driven; bone drive is the working path. Jaw bone-verified; smile partial;
blink/tongue not verified.

## Pulled in vs built ourselves (D-MAP §7 format)

**Pulled in (licence logged):**
- Mae Okyra source package (CC BY-NC-ND 4.0, baloonyboi via SmutBase) — already in-repo;
  NO pull needed. Her perfect pack is her OWN source package.
- LAFAN1 walk1 clip (CC BY-NC-ND 4.0) — already in-repo via PR #195 / `wiring-lafan1/`;
  source Mixamo GLB reused, not re-exported. Internal motion-matching DB / proof ONLY.
- W5 gated pipeline (PR #203, our own code on main): `bvh_glb_adapter.py`, `pop_repair.py`,
  `cleanup_pipeline.py`, `jitter_metrics.py`, `retarget_noamp.py`, `footlock.py`.
- three.js r147 viewer + meshopt decoder (MIT, from main) for the mesh renders.

**Built ourselves (this lane, original code):**
- `measure_mae.py` / `extract_mae.py` / `classify_mae*.py` / `audit_mae_blend2.py` /
  `probe_map.py` / `diag_feet.py` / `stick_mae.py` / `verify_v3.py` / `face_drive.py` /
  `face_probe*.py` / `morph_delta*.py` — GLB measurement, morph census, audit, mapping,
  stick figures, gait FFT, foot-height plots, face drive-test stills, morph-delta metrology.
  (Workdir only — not PR payload, except the JSONs below.)
- **`retarget_noamp.py` — `--frame mean` + `--twins` (SHIPS in this PR).** See §Retarget.
- `twins-mae.json` — the 8-node twin table for Mae's Rigify FK branches (ships in this PR).

**Why built:** the stock W5 retargeter could not retarget Mae at all (see §Retarget — two
measured failures, both fixed here with proof). Nothing was bought, nothing paid, nothing
cracked. Paid tools are methods reference only. FaceIt is methods reference only.

## W5 gate (LAFAN1 walk1, before retarget)

`bvh_glb_adapter.py` BVH → body-solve JSON → `cleanup_pipeline.py` (pop repair BEFORE
filtering, mandatory order) → metrics + gate. Same source clip as W11's run (identical
numbers — same clip, same gate).

| Check | Result |
|---|---|
| Foot skate raw → cleaned (m/s, L/R) | 0.045/0.048 → 0.0/0.0 — PASS (thresholds 0.035/0.047) |
| Root amplitude | 0.9997 — PASS (≥0.90) |
| Ankle amplitude | ~0.998/0.999 (reported, not gated) |
| Wrist-jump p95 vs 18 mm hook bar | 61.6 mm — FAIL, honestly gated |

The wrist-p95 bar is a held-hand-plant bar; it does not apply to a free-swinging walk arm.
Same honest-gate framing as W5 PROOF.md §3 / W11: pop repair flagged frames but
return-verification rejected them as genuine swing. Gate files: `gate/walk.bodysolve.json`,
`gate/walk.cleaned.json`, `gate/walk.cleaned.json.metrics.json` (workdir).

## Retarget — stock failed twice, fixed here

Source: `LAFAN1_walk1_mixamo.glb` (22-joint Mixamo skeleton), animation `STUDY_v5_bvh`
(180 frames @ 30 fps, 6.0 s). Retarget AMP-off + primary-only throughout; no invented motion.

### Failure 1 — stock world frame (v1, held at workdir as the before-state)

`retarget_noamp.py` stock, 20/20 mapped, 20 channels. Result: figure laid **~90° on its
side** (stick figure + mesh render, own eyes); foot world Y 1.58/1.24 m vs rest 0.072 m;
gait FFT **1.33 Hz vs source 0.66 Hz** (exactly 2×).

**Root cause (measured, `diag_frame.py`):** the LAFAN1→Mixamo source GLB's rest skeleton is
degenerate in POSITION space — every rest bone direction (hips→spine, thigh, upperarm, …)
is +X in world space — so the position-based A-alignment aligns every target bone to +X
and the world-frame delta lands in the wrong frame. Adri survived it (her rest world
orientations happen to absorb it); Mae did not.

### Failure 2 — rest-frame transfer (v2, held at workdir)

`Q = Rt·inv(Rs)·Ws`, 20 primaries + 8 twins. Result: torso upright but limbs in a **full
split** (foot Y 1.37–1.66 m). The source rest→frame-0 delta carries a ~90–126° "uncollapse"
rotation that must not be transferred. FAILED, kept as evidence.

### Fix — mean-frame reference + twin drive (v3, THE clip)

**`--frame mean`:** per-bone frame map `M = Rt·inv(Wmean)` where Wmean is the source bone's
sign-aligned quaternion mean over the clip; `Q = M·Ws`. The clip's mean pose (a walking
stance) is the reference the degenerate rest cannot be. **Proved on both rigs:** Mae feet
land at 0.07–0.37 m, and the same mode reproduces Adri's validated walk (feet 0.07–0.29 m,
upright alternating gait).

**`--twins FILE`:** Mae's Rigify rig deforms through PARALLEL mechanism branches — the mapped
stretch bone (`thigh_stretch.l`) carries the mesh weights but the FK chain the foot/hand
hangs from (`c_thigh_fk.l` / `c_leg_fk.l` / `foot.l`, `arm.l` / `forearm.l` / `hand.l`) is a
separate branch the stock retarget never animates. Each twin receives the SAME source
world-delta with its OWN rest orientation, computed in-role order inside the per-frame loop
(so a twin's parent world is already animated when a later twin/primary needs it — e.g.
`hand.l`'s parent `forearm.l` is a twin computed earlier in the same frame). Twins receive
no invented motion. Deliberately NOT twinned: `thigh.l` / `leg.l` (no weights, no weighted
descendants — driving them changes nothing visible); `leg_fk.l` (child of `c_leg_fk.l` —
driving it too would double-rotate the foot). Twist bones stay at rest — recorded gap, not
driven (twist-follow would be derived motion).

Both changes are strictly additive: **default `world` frame reproduces Adri bit-identically
— regression re-run, rotation channels identical to W11's file (verified, atol 1e-6); only
the animation extras gained `frame`/`twins` keys.**

### v3 result — `LAFAN1_walk1_MaeOkyra_v3.glb` (HELD at workdir per ND verdict)

6,654,552 B, sha256 `0c9525eb75fc211a69dd3ffc9ec4e2d75f12e4232c7821b65f0938c750e09db2` (recorded in `verify-v3.json`; verify against the workdir file). Animation `LAFAN1_walk1_MaeOkyra`, 28 channels (20 primaries + 8 twins), secondary 0,
AMP OFF. 28/28 channels moving. Duration 6.000 s exact.

| Check | Source | Mae v3 | Verdict |
|---|---|---|---|
| Gait FFT peak | 0.66 Hz | 0.66 Hz | PASS (v1 was 1.33 Hz) |
| Foot min height L/R | 0.07 / 0.07 m | 0.072 / 0.074 m | PASS |
| Foot height range L/R | 0.07–0.24 / 0.07–0.25 m | 0.07–0.37 / 0.07–0.35 m | PASS (lift scales with her 2.26 m frame) |
| Bone-orientation excursion from clip mean (all 20 bones) | — | matches source to **0.0°** | PASS |
| Hips→foot angular swing | 30.1° | 30.2° | PASS |
| Shin segment swing | 34.1° | 28.5° | proportion effect, not rotation loss (rotations match to 0.0°) |
| Drive speed @ 1.32 steps/s | 1.08 m/s | 1.91 m/s | scale effect of her 1.53 m legs at the same angular swing, not an error |
| Foot plant % | — | 22% / 25% | plausible walk |

## Face drive test — mapping verification + a real defect found

Blender 5.2.3 headless, imported served GLB (`out/mae_import.blend`), Workbench close-up
stills + one Eevee neutral. Four expressions tested from `arkit52-mae-mapping.json`.

### THE DEFECT: served face morphs come from the wrong source mesh

All six tested Fac_* morphs on the served file have max deltas of **~0.25 m**, all
predominantly −Z; driving any of them at gain ≥0.5 smears the lower face into a vertical
column (see `probe_morphonly50/100.png`).

| Morph | Served import max delta | Source blend `BaseFace` (58 keys) | Source blend `BaseFace.001` (59 keys) |
|---|---|---|---|
| Fac_Mth_Down | 0.247 m | 0.010 m | 0.248 m |
| Fac_Mth_Aa1 | 0.260 m | 0.023 m | 0.260 m |
| Fac_Eye_Close | 0.272 m | 0.034 m | 0.272 m |
| Fac_Mth_Laugh1 | 0.259 m | 0.021 m | 0.259 m |

The served GLB's face morphs come from **`BaseFace.001`** (a FaceIt working duplicate whose
morphs are relative to a displaced Basis), not **`BaseFace`** (sane 0.01–0.03 m deltas).
**Consequence:** morph refs in the mapping table are correct NAMES but the served VALUES are
unusable. Face driving must be BONE-ONLY on the served file until a re-export uses BaseFace.
**Fix owed:** re-export the served GLB face morphs from BaseFace (58 keys). Out of scope for
W16 (needs the source-blend export pipeline + ND-licence check for a re-exported derivative).

### Bone-drive verdicts (all morphs at 0 — bone only)

| Expression | Verdict | Evidence |
|---|---|---|
| jawOpen | **BONE-VERIFIED** | DEF-jaw_master + DEF-jaw rotate +X (lateral axis); 0.7 rad = clear open mouth (`probe3_jaw07.png`). −X closes (no visible change from rest). 0.35 rad = slight parting. |
| eyeBlink L/R | **NOT VERIFIED** | DEF-lid.T/B.L at rx ±0.3 and rz 0.6/−0.3: no readable blink (`probe2_lidPlus.png`, `probe3_blinkRz.png`). Lid bones are ~1 cm stubs with odd axes; rest lids already heavy/narrow. |
| mouthSmile L/R | **PARTIAL** | DEF-lip.T.L rx 0.25–0.5 lifts the corner slightly (`probe2_smilePlus.png`). DEF-cheek.T.L rx 0.5 CREASES the cheek (`probe3_smile05.png`) — wrong axis for a smile lift; use lip only, or find the cheek axis. |
| tongueOut | **NOT VERIFIED** | DEF-tongue + DEF-tongue.001 at rx 0.5–0.8 with jaw open 0.7: no tongue visible (`probe2_tongueOpen.png`, `probe3_tongue07.png`). DEF-tongue bones are ~1 cm stubs; likely needs the FaceIt tweak chain (`WGT-RIG-FaceitMetaRig_tweak_tongue.*` in the source blend) or a translation drive. No tongue morph exists. |

Side note (process): the first Eevee face-drive run hung 14+ min on a single still (2× the
neutral's CPU, no output) and was killed — MY lane's own stuck job, reproducible from the
script, nothing irreplaceable lost. Re-ran in Workbench (~90 s for all 5 stills). The Eevee
neutral (readable, correct framing) is kept as `face_neutral.png` from the first run.

## Proof video — own eyes

**`~/workspace/your_files/mae-okyra-walk1-proof-w16-20261116.mp4`** — 23.0 s, 1280×720,
sha256 `b3eeddf65f96635e6f515399846d126a0cb1e93adc1d439dc1e137708116293a`.
Title (2 s) → walk capture, 90 frames @ 15 fps (6 s) → stick figure source vs Mae (3 s) →
mesh sheet (3 s) → foot-height curves (3 s) → face drive-test sheet (3 s) → verdict card (3 s).
Frames extracted from the assembled video and checked with own eyes: mid-walk frame shows
Mae mid-stride, one foot forward/lifted, upright, feet on the grid; stick rows show the
source walk vs Mae upright with feet on the ground line and alternating stride.

## Files in this PR

| Repo path | Contents |
|---|---|
| `docs/build-a-bitch/ceiling/w16/W16-REPORT.md` | This report |
| `docs/build-a-bitch/ceiling/w16/measure-mae-served.json` | Served-GLB measurement (verts, morphs, joints) |
| `docs/build-a-bitch/ceiling/w16/morph-audit-mae.json` | Morph audit (341 unique, roles + counts) |
| `docs/build-a-bitch/ceiling/w16/arkit52-mae-mapping.json` | ARKit-52 mapping table (52 entries, incl. verification block) |
| `docs/build-a-bitch/ceiling/w16/twins-mae.json` | Twin-drive table (8 nodes, 8 roles) |
| `docs/build-a-bitch/ceiling/w16/verify-v3.json` | v3 verification metrics (FFT, feet, excursions, drive speed) |
| `docs/build-a-bitch/ceiling/w16/walk1_Mae_v3_stick.png` | Stick figure: source vs Mae |
| `docs/build-a-bitch/ceiling/w16/walk1_Mae_v3.png` | Mesh sheet (5 fractions) |
| `docs/build-a-bitch/ceiling/w16/walk1_Mae_v3_feet.png` | Foot-height curves |
| `docs/build-a-bitch/ceiling/w16/face_sheet.png` | Face drive-test sheet (neutral / jaw / blink / smile) |
| `docs/build-a-bitch/tools/mocap-cleanup/retarget_noamp.py` | Updated retargeter: `--frame {world,mean}` + `--twins` (default world unchanged; Adri regression verified bit-identical) |

Held at the workdir (NOT in this PR, ND verdict above): the retargeted clip GLB
`out/LAFAN1_walk1_MaeOkyra_v3.glb` (6,654,552 B), the v1/v2 before-state GLBs, the source
blend `MaeOkyra_1.blend` (delete after lane — release is the store), the gate JSONs, and
the full verification stills set.

## Gaps / owed (recorded, not hidden)

- **Re-export face morphs from BaseFace** (not BaseFace.001) — needs the source-blend export
  pipeline + ND-licence check for a re-exported derivative. Until then, face drive is
  bone-only on the served file.
- **Blink / tongue**: DEF lid/tongue bones do not produce the motion as specified; the lid
  axis and the tongue drive (FaceIt tweak chain?) are open questions for a face lane.
- **Cheek axis for smile**: DEF-cheek.T.L creases at rx 0.5 — the correct smile axis is untested.
- **Twist bones** stay at rest in this clip (twist-follow would be derived motion).
- **W5 seam (pre-existing):** cleaned JSON is NOT baked back into a GLB — no JSON→GLB writer
  exists; this lane retargeted from the raw source GLB after the gate showed the clip already
  at cleaned level, same as W5/W11 precedent.
- **FaceIt note:** the face rig is FaceIt-generated (paid add-on) — methods reference only.

## Footer

- Lane: W16 (CEILING Phase 3) · 2026-11-16 · workdir
  `~/workspace/_ceiling-100-20261116/build/w16-mae-okyra/`
- PR: #217 — branch `w16-mae-okyra`, merged 2026-11-16T22:44:33Z, merge commit cb769ee04c
- Proof video: `~/workspace/your_files/mae-okyra-walk1-proof-w16-20261116.mp4`
  (sha256 `b3eeddf65f96635e6f515399846d126a0cb1e93adc1d439dc1e137708116293a`)
- Retargeted clip GLB (held, workdir): `out/LAFAN1_walk1_MaeOkyra_v3.glb`
