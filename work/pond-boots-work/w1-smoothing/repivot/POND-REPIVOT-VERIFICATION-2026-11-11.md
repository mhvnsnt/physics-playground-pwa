# Pond torso re-pivot — verification (2026-11-11)

**Deliverable blend:** `models-do-top15/out/v471-pond-v10-repivot.blend`
**SHA-256:** `c59fe7494cf0cde0af68905abe53fc328dc479dd1046b60f8cc82a75b728a5b5`
**Active action (USE THIS for the re-render):** `RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot`
**Base (untouched):** `v471-pond-v10-life-elbow.blend` (SHA `dcac63a6…`, re-verified after every rebuild)

## ⚠️ Re-render warning — read this first

- The re-render MUST use the **repivot blend** above, active action `…_sharefix_smooth_repivot`.
- Do NOT use `v471-pond-v10-repivot-elbow.blend` (SHA `23f04697…`). The elbow re-run was attempted twice on the re-pivoted motion and BOTH attempts regressed the L elbow vs the preserved fix (see §5). That file is superseded — do not render from it.
- Do NOT set the active action back to the original v7 (`RETARGETED_TOP15_v471_pond_v10_sharefix_smooth`) by name — that loses the re-pivot (and the elbow fix).
- The repivot blend already contains the elbow fix: it is a copy of the elbow-fixed action with only the Root + leg bones changed. The elbow is preserved, not re-derived (see §5).

## 1. The defect (measured)

The back bob is a retarget artifact, not in the source. Source shoulders move 39 px total (~157 mm at the correct 3.98 mm/px scale), ~16 px (~63 mm) tops→bottoms; the bake's shoulders moved 1,068 mm total, 641 mm tops→bottoms (~10–15×). The bake's pelvis was inverted vs the source (250 mm higher at the bottoms; source hips rise at the tops). Cause: the torso rotates about the Root ORIGIN (at the feet in rest pose) — pelvis-mid distance from origin stays 2.08, shoulder-mid 3.22–3.24. Tip swing (Root euler[1] −76.5°..−55.4°, 21°) + sit-up (spine.001 euler[0] 1.4°..26.4°) swing the shoulders 1,104 mm in Z. In the source the sit-up pivots on the shoulder contact (shoulders stay on the bench).

## 2. Method (validated, then built)

- **Scale (corrected, proven by two independent calibrations agreeing):** image→world k = 5.10 units per normalized unit (3.98 mm/px). Torso length (model 1.139 units / median CSV torso 0.2232 normalized = 5.1024) and step/floor (0.841 world units / 0.1649 normalized = 5.1001). The elbow report's "2.7 mm/px" was WRONG (off 1.48×).
- **δ (shoulder joint to back skin), spine-weighted:** 0.269 (weight >0.3 to spine/spine.001–.005, shoulder band Z 3.0–3.4, |X| <0.35). The 184 far-back verts in the shoulder band are all vertex group `suit hide`. Working δ = 0.20 in the brief was UNVERIFIED and is superseded.
- **Step top Z = 0.640** (measured from mesh bbox); the old 0.9199 was a wrong origin-at-bottom calc. Floor_W1 Z = −0.2009. S* median Z = 0.640 + 0.269 = 0.909.
- **Per frame, Root euler X = Δ(f); Root euler (Δ, tip, 90°) ZYX** — proven by conjugation Ry(Δ)·Rz(90°) = Rz(90°)·Rx(Δ); Δ = wrap(a_star − a_cur), slope dg/dtip = −1.00 (grid error ≤0.25°); tip_new = tip − Δ. Root location T(f) = S*(f) − R_new·S_local(f) pins shoulder-mid to source-mapped shoulder trajectory S*(f) = (X0 + K·sh_x, Z0 − K·sh_y), X0 = −4.261, Z0 = 3.258. Pelvis P*(f) = S*(f) − L(f)·û(f), û from source torso direction, L = current chord length (median 1.167, range 1.148–1.173). Spine euler keys UNCHANGED (sit-up + bend stay as keyed).
- **Δ:** min −2.36° max 15.67° median 8.45°. tip_new min −88.10° max −63.84° median −73.33° (was −76.50..−55.40). Chord 1.149–1.174 median 1.167.
- **Legs re-solved (two-bone IK):** hip→ankle-target distance max 1.399 (L) / 1.274 (R), min 1.071/0.883 — all within reach. Ankle targets from source-mapped CSV; planted feet pinned to floor + ankle height with ~3-frame fades, X locked to segment average (foot lock). Heel contact segments (source): L planted 137 frames in 3 segments (1868–1882, 1926–1985, 2028–2089); R planted 145 frames in 3 segments (1868–1935, 1981–2034, 2081–2103). Locks: L X −0.647 / −0.639 / −0.682; R X −0.818 / −0.825 / −0.919.

## 3. Two bugs found and fixed during the build (both measured, both with a named cause)

### 3a. Foot euler missing the rest-local factor (orientation)
The foot bone's pose euler is applied AFTER its rest-local orientation (world = parent @ rest_local @ R(euler)), the same as the quaternion bones. The first build omitted `rest_local_inv[foot]` from the foot euler, so the planted feet were tilted ~58° (sole normal (−0.33, −0.78, −0.53) instead of straight down). Fixed by including `rest_local_inv[ft]` in the euler computation. After the fix the planted feet are flat: local Z (sole) = (0, 0, −1), local Y (toe) = (1, 0, 0), horizontal.

### 3b. Effective thigh length (position) — the sole-contact fix
The shin bone's rest head sits ~0.164 m BELOW the thigh tail / Knee.L head, along the thigh. The IK chain is therefore hip → shin head → ankle, not hip → knee → ankle. The first build used the rest thigh length (0.8401) and placed the ankles 0.06–0.13 m too high (ankle Z 0.249–0.313 vs target 0.186), so the boot soles floated 0.09–0.14 m above the floor even though the feet were flat. Diagnosed by solving the evaluated ankle position for the two segment lengths (shin came out exactly 0.9112, thigh came out 1.004, not 0.8401) and confirmed in the rest pose (shin head Z 1.076 vs Knee head Z 1.241). Fixed by using the effective thigh length L1_eff = 1.0042 (rest 0.8401 + shin-head offset along thigh 0.1642), computed per side from the rest pose. After the fix the ankles land on target (Z 0.185 vs 0.186) and the soles are on the floor (§4).

## 4. Verification — all gates (on the deliverable repivot blend)

### Re-pivot — PASS
- Shoulder err vs S*: max 0.0000 median 0.0000. Pelvis err vs P*: max 0.0000 median 0.0000.
- Shoulder Z range 0.154 (source 0.154), tops 0.949 (source 0.949), bottoms 0.885 (source 0.885); X range 0.376. Shoulder Z median 0.909.
- Pelvis Z range 0.426 (source hip 0.329), tops 0.550 (source hip 0.549), bottoms 0.332 (source hip 0.375); X range 0.241.
- Root boundary: f1867 tip −72.7° loc (0.1022, −0.0174) matches v7; f2104 tip −25.6° loc (0.1492, 0.0369) matches v7 — re-pivot is window-only (f1868–2103).

### Sole contact (boots — the contact surface, not the bare foot inside them) — PASS
- L planted: min 0.012 / max 0.023 / median 0.016 m above floor (n=21).
- R planted: min 0.003 / max 0.009 / median 0.005 m above floor (n=22).
- Floor Z = −0.2009. Bar ~0.05 m. The bare-foot method overstated float; the boots method on the pre-correction build read L −0.026..0.088 / R 0.017..0.176. The boot sole plane was measured by PCA on the lowest 3% of boot verts in the foot-bone local frame: sole normal (0, 0, 1) both sides, ankle height 0.387 both sides. Planted ankle Z = −0.2009 + 0.387 = 0.1863.

### Pelvic gates — PASS (identical to the follow-up)
- Rest: labia 0.2615 mm / anus 0.3901 mm. f1868: labia 0.1121 mm / anus 0.2222 mm. All ≤0.5 mm bar.
- True jiggle: max 2.499 mm on all four WIG _02 bones (bar 1–4 mm).
- Presets: open labia 20.22 mm, penetration anus 92.48 mm — identical to follow-up.

### Belly jiggle — PASS
- Driver 0 at f1868/f2103, −1.0 at peaks 1902/1954/2005/2057. Evaluated-mesh displacement at f1902 (driver ON vs muted, Wiggle off, stomach Z<2.6): max 2.996 mm, p90 2.402, median 0.272 (bar 1–4, n=1,439). Determinism ON-vs-ON-again 0.000 mm. Suit key −1.0 at f1902.

### Elbow — PASS (both sides, preserved — see §5)
- L: side min 91.4° med 130.9° max 153.2°, 0 frames <90°, 112 frames outside 130–170 (all >90°). Interior med 119.1° vs source 119.6°, med|diff| 11.8°, 0 frames |diff| >30°. Forearm dir err med 13.1° p90 96.2° (known residual from the original elbow build — L forearm leaves the image plane on some frames, worst f1868–1879, while 3D measures good; watch in re-render). S→W err med 3.2° p90 23.8°. Smoothness max d(offset dir) 4.1°/frame, d(interior) 12.8°/frame.
- R: side min 122.7° med 142.8° max 153.5°, 0 frames <90°, 31 frames outside 130–170. Interior med 68.0° vs source 76.4°, med|diff| 15.1°, 0 frames |diff| >30°. Forearm dir err med 5.3° p90 11.6°. S→W err med 4.6° p90 20.2°. Smoothness 4.5 / 15.7 °/frame.
- Elbow boundary f1867/f2104 identical new vs v7 (window-only).

### Life layers — mostly PASS, one flag
- NLA influences: WiggleBake 1.0 REPLACE, LifeBreath 1.0 COMBINE, LifeHeartbeat 1.0 COMBINE, JiggleBake_BreastHair 1.0 REPLACE.
- Face keys present: MouthPucker 1,200 verts 4.472 mm, MouthPress 1,200 verts 2.0 mm, MouthShrugLower 708 verts 3.0 mm, MouthShrugUpper 492 verts 3.0 mm.
- Muscle: BicepBulge_L varies 0.412–1.000, BicepBulge_R 0.229–1.000, GluteBulge_L 0.0–0.788, GluteBulge_R 0.0–0.736.
- **⚠️ FLAG — ThighBulge_L/R are 1.000 constant at all 7 sampled frames** (1868, 1895, 1920, 1974, 1998, 2050, 2103), vs original elbow build min 0.619 / 0.611. Likely cause: the leg-IK thigh rotation saturates the ROTATION_DIFF driver (the driver maps thigh rotation to 0–1 and the re-pivoted thigh sits at its max). Not yet diagnosed by direct driver evaluation. The re-render will show whether the thighs look over-bulged. This is a cosmetic flag, not a motion blocker, but it is a re-pivot regression and must be watched.
- Sit-up torso angle: tops 20.0/24.1°, bottoms 26.4/30.8° — vs life report tops 18.7–21.8°, bottoms 39.9–41.8°. Bottoms REDUCED, expected in part because the Root tip now absorbs chord rotation; the re-render judges it.
- Breast/hair jiggle — carried over (not re-measured by a direct method): strip `JiggleAction_BreastHair` (44 fcurves) + breast/hair bones untouched by the re-pivot (only Root + leg bones changed; Root is a rigid whole-body transform), so the relative jiggle is identical to the life-elbow build by construction (breast 2.492/2.510 mm, hair 3.000/2.999/2.999 mm). The rest-strip ON-vs-rest method reads the gravity sag (~88 mm), not the jiggle, and is not used.

### Integrity — PASS
- v7 fcurves 371 (untouched). Active action `…_sharefix_smooth_repivot` 371 fcurves. Elbow base action `…_sharefix_smooth_elbow` 371 fcurves. Shape keys 86. ElbowFixAction absent (baked in). The repivot action is a copy of the elbow-fixed action with only Root + leg bones changed.

## 5. Elbow re-run — attempted twice, BOTH regressed the L elbow; the preserved fix is the deliverable

The task ordered the arm correction re-run on the re-pivoted motion. It was attempted twice, and both attempts made the L elbow worse than the fix already preserved in the repivot blend:

- **Attempt 1 (Y=0, the original build as written):** L interior med 159.6° vs source 119.6°, med|diff| 11.9°, **74 frames |diff| >30°** (worst f1876–1883: bake ~155–158° vs source ~66–70°). R stayed good (interior med 76.7° vs 76.4°, 0 frames >30°). Side: 0 frames <90° both sides.
- **Attempt 2 (Y-preserving — keep the forearm's out-of-plane tilt from the re-pivoted torso):** L interior med 141.6° (better than 159.6° but still 22° off), med|diff| 16.5°, and the side regressed: **3 frames <90°** on L, 25 frames outside 130–170 on R. Worse overall than attempt 1.

**Root cause (measured):** the re-pivot is a rigid Root transform, so it PRESERVES the elbow fix — the repivot blend (no re-run) has L interior 119.0° vs source 119.6°, 0 frames >30°, 0 frames <90° (identical to the original elbow build). The elbow build re-aims the forearm to a 2D source direction with the target forced into the world XZ plane (Y=0). That mapping was correct for the original torso orientation, but the re-pivot rotated the torso, so the same 2D target now corresponds to a different 3D forearm direction — re-aiming straightens the L elbow by ~35°. Re-applying a 2D correction after a 3D torso rotation double-applies it. The re-run is unnecessary (the fix is already in the repivot action) and harmful. **The repivot blend is the deliverable; the repivot-elbow blend (SHA `23f04697…`) is superseded and must not be rendered from.**

## 6. Glute cloth sim — assessment only (not built)

- Glute-region mesh verts (rest box Z 1.8–2.4, Y < −0.15, |X| <0.4; n=1,629): min Z across clip 0.220, max 0.611, median 0.433; clearance above floor min 0.420; **below step top 0.029** (step top 0.640) — the glutes now come within 29 mm of the step top at their highest, so cloth squashing against a surface becomes geometrically possible for the first time (previously only sag).
- Known dead ends stand — Surface Deform bind >8 min killed, ptcache.bake fails in background mode, Mask-modifier sim mesh evaluates 5,730 verts not 18,727 — do not retry as-is. What it would need: a sim mesh that survives the Mask modifiers (or a Mask-free duplicate), a bind that completes, and a collision surface at the step top. No build attempted.

## 7. Open items for the re-render / next pass

1. **ThighBulge saturation (§4)** — diagnose the ROTATION_DIFF driver on the re-pivoted thigh; watch whether the thighs look over-bulged in the render.
2. **L forearm image-plane excursion (pre-existing)** — forearm dir err p90 96.2°, worst f1868–1879; 3D measures good; watch in the render.
3. **Sit-up bottoms reduced** (26.4/30.8° vs 39.9–41.8°) — the re-render judges whether the sit-up still reads.
4. **Breast/hair jiggle** — carried over by construction; a direct re-measurement is owed if proof (not carry-over) is wanted.
5. **Sit-up derivation (open, not re-derived)** — the +25° sit-up on spine.001 was derived from the RAW CSV's shoulder-hip Y-gap swing; the SMOOTHED CSV's gap swing is only 0.0208 normalized and its torso is 286 px, not 150 px. The re-pivot KEEPS the sit-up as keyed and fixes the chord via the Root; the re-render judges it. Do not remove it on paper.

## 8. Files

- Deliverable: `models-do-top15/out/v471-pond-v10-repivot.blend` (SHA `c59fe749…`)
- Superseded (do NOT render): `models-do-top15/out/v471-pond-v10-repivot-elbow.blend` (SHA `23f04697…`)
- Verification report (this file): `pond-boots-work/w1-smoothing/repivot/POND-REPIVOT-VERIFICATION-2026-11-11.md`
- Verification JSON (deliverable): `pond-boots-work/w1-smoothing/repivot/verify_repivot_base_report.json`
- Verification JSON (superseded elbow re-run): `pond-boots-work/w1-smoothing/repivot/verify_repivot_report.json`
- Build: `pond-boots-work/w1-smoothing/repivot/build_repivot.py` (Root chord-solve + leg IK, effective thigh length 1.0042)
- Checks/probes: `check_repivot.py`, `probe_foot.py`, `probe_ankle.py`, `probe_boots.py`, `probe_sole_dir.py`, `probe_facing.py`, `probe_delta.py`, `probe_delta2.py`, `probe_delta3.py`, `probe_scale.py`, `probe_elbow_interior.py`, `probe_elbow_repivot.py`, `debug_ik.py`, `diag_chord.py`, `diag_chord2.py`, `test_euler.py`, `actionlib.py`
- Elbow re-run scripts (superseded, kept for the record): `build_repivot_elbow.py` (patched to preserve out-of-plane tilt — attempt 2), `fix_repivot_elbow_v2.py`, `verify_repivot.py`
- Data: `delta.json`, `world_current.json`, `map.json`, `mesh_measure.json`, `diag_chord.json`, `diag_chord2.json`, `build_repivot_report.json`

## 9. Measurement notes (standing, from this build)

- `pose_position` must be forced to `"POSE"` before reading pose data (the followup blend ships at `REST`).
- Wiggle sim modifies the evaluated pose only, never the original pose-bone properties.
- The 3 glTF Mask modifiers remove 2,184 verts (20,911 → 18,727 evaluated).
- The evaluated mesh is NON-DETERMINISTIC with the Wiggle sim on — disable Wiggle first for mesh measurements.
- Blender 5.2 layered Action API: no `action.fcurves`; walk `action.layers → strips → channelbags → fcurves`.
- Euler fcurves store RADIANS, not degrees.
- A pose bone's rotation (quaternion or euler) is applied AFTER its rest-local orientation: world = parent @ rest_local @ R(pose). Any world-rotation target must include the `rest_local_inv` factor — omitting it tilts the bone by its rest orientation (this bit the foot euler).
- A child bone's head is NOT necessarily at its parent's tail: the shin bone's rest head sits 0.164 m below the thigh tail / Knee head along the thigh. A two-bone IK must use the effective segment length (hip → shin head), not the rest bone length, or the end effector lands ~0.16 m off along the parent direction.
- `/tmp` DOES NOT PERSIST between turns. All scripts/data live under `~/workspace/pond-boots-work/w1-smoothing/repivot/`.
