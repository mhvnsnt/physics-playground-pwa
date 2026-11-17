# W17 — Physics roll-out to Kiriko / Megami / Vielra / Mae Okyra / Da'Ree (CEILING)

CEILING Phase 3 W17. The landed Adri systems (W5 clips + W11 gate, W6 hands,
W7 cheek replay + W8/W9 XPBD tongue/skin presets, Tools 1+3 corrective sets)
rolled out to the other five top-ranked models. Native topology is the floor
throughout — nothing decimated, proxied, or stripped. Video/GLB bytes are
held at the W17 workdir, never in git.

PR: #221 — https://github.com/mhvnsnt/physics-playground-pwa/pull/221

## Coverage matrix (model × system)

| Model | (a) clips W5+W11 | (b) hands W6 | (c) presets W7/W8/W9 | (d) Tools 1+3 |
|---|---|---|---|---|
| Kiriko | 4 as-shipped (PR #195) | 15ch, FK err 0.0° | 14/14 caps, tongue MEASURED, cheek 1,005v | resid 0.000478 mm; knee PASS, elbow PASS |
| Megami served | 4 as-shipped (PR #195) | BLOCKED (only Thumb1 + Pinky1-3 weighted) | 4/14 caps (upper body BLOCKED); tongue BLOCKED; cheek BLOCKED | resid 0.000134 mm; knee/elbow unmeasurable (dress/fold slice, on==off) |
| Megami v25 | walk1 new (this lane) | 15ch, FK err 0.0° | 13/14 caps (hips BLOCKED-degenerate); tongue MEASURED; cheek BLOCKED (face-search gap) | resid 0.000358 mm; knee/elbow on==off (shirt slice) |
| Vielra | walk1 new (this lane) | 15ch, FK err 0.0° | 13/14 caps (neck BLOCKED, no DEF-spine.007); tongue MEASURED; cheek 752v | resid 0.000366 mm; knee PASS, elbow PASS |
| Mae Okyra | walk1 v3 (W16) | 15ch, FK err 0.001° max | 14/14 caps; tongue MEASURED (asset HELD, ND); cheek 64v | resid 0.000776 mm; knee PASS, elbow PASS |
| Da'Ree | walk1 new (this lane) | 12ch (pinky BLOCKED — no pinky bones); FK err 0.0° | 13/14 caps (neck BLOCKED); tongue MEASURED; cheek 273v body-only | resid 124.5 mm (bind mismatch, see gap); knee PASS, elbow over-fill |

## (a) Clips — W5 gate + W11 fresh-GLB fidelity

- Item: LAFAN1 walk1/run1/sprint1/dance1 → Kiriko + Megami served / W5+W11 layer.
  Pulled in: LAFAN1 source BVHs + Mixamo mapping, PR #195 clips (as-shipped).
  Why this split: the clips already existed and passed the W5 gate; W17
  re-verified them fresh (gait FFT matches source on all 8 clips, excursion
  deviation 0.0) rather than rebuilding.
  Proof video: see per-model proof videos below.
  Remaining gap: W5 overall pass:false solely on the wrist-p95 hook bar
  (free-swinging clips) + sprint skate null (flight phase) — W5 PROOF.md s3 /
  W11 framing; skate + amplitude checks all pass.
- Item: LAFAN1 walk1 → Vielra / Da'Ree / Megami v25 (new this lane).
  Built ourselves: `retarget/retarget_noamp.py` `--frame mean` + per-model
  FK twins JSON (v25: 12 FK twins). No pullable source existed for these
  targets — the retargeter is original lane code.
  Why this split: the source BVH is pulled in; the retarget to each new
  skeleton is built, because no published retarget covers these rigs.
  Gate: gait FFT 0.663 = source, excursion deviation 0.0 (v25 gate:
  `gate/megami-v25-walk1.json`; overall_pass false solely on the
  source-skate ceiling check — the source is in-place, skate 1.02 m/s,
  a known W5 framing; the in-place target value is reported, not scored).
  Remaining gap: only walk1 built for these three models; run1/sprint1/
  dance1 not yet retargeted.
- Item: LAFAN1 walk1 v3 → Mae Okyra. Pulled in from W16 (mean-frame + twin
  drive, `W16 verify-v3.json`); FFT 0.66 = source, excursion diff 0.0°.

## (b) Hands — W6 hook-take curls

- Item: hook_hands_w6 (391f, 30 fps) → Kiriko / v25 / Vielra / Mae / Da'Ree.
  Built ourselves: `hands_w17.py` solved the hook-take curls onto each
  rig's finger bones (15ch, 12ch Da'Ree). FK verification 0.0° on joints
  1–2 and joint 0 (Mae 0.001°).
  Why this split: the take is a MediaPipe Hands capture (pulled in); the
  per-rig solve is original code — no published solve exists for these rigs.
  Proof video: hand segment of each per-model proof video.
  Remaining gap: Megami served BLOCKED — only Thumb1 + Pinky1-3 are
  weighted, so no hook take can be solved onto it. Da'Ree pinky BLOCKED —
  the served rig has no pinky bones (12ch instead of 15ch).

## (c) Presets — W7 cheek replay + W8/W9 XPBD tongue/skin

- Item: XPBD skin capsules + tongue tets + cheek patches → all 6 models.
  Built ourselves: `presets_w17.py` + `assemble_presets_w17.py` (original
  lane code; capsule/tet construction from each model's own weights).
  Why this split: the XPBD method is the Adri W8/W9 method (pulled-in
  knowledge); the per-model capsules/tets are measured from each model's
  own mesh and weights, so they must be built per model.
  Capsules (assembled): Kiriko 14/14, served 4/14, v25 13/14, Vielra 13/14,
  Mae 14/14, Da'Ree 13/14. Zones: Kiriko 5, served 3, v25 4, Vielra 6,
  Mae 3, Da'Ree 6.
  Tongue tets (convex-hull volume of the weight region): Kiriko 376 nodes /
  180 tets / 363.8 cm³; v25 364 / 558 / 698.3 cm³; Vielra 3,958 / 10,740 /
  60.6 cm³; Mae 634 / 504 / 187.5 cm³ (asset HELD at the workdir, ND);
  Da'Ree 240 / 240 / 341.5 cm³ (Adri: 30.5 cm³). Served BLOCKED (no tongue
  bones). Node tests NOT run per model — Adri's VERIFIED status does not
  transfer.
  Cheek patches (body-mesh-only, own-frame): Kiriko 1,005v, v25 2,012v,
  Vielra 752v, Da'Ree 7,888v contaminated by necklace/dress (273v body-only
  in preset), Mae 64v. v25 cheek BLOCKED in the preset run (nose-tip found
  no verts in the head band — face-search gap, not a patch gap).
  Remaining gap: served upper body BLOCKED — the served WH rig spine chain
  doesn't align with the mesh. v25 hips BLOCKED-degenerate
  (spine.twk→spine.twk: pelvis/DEF-spine carry <5 verts ≥0.1; spine.twk is
  already the spine link's boneA, reusing it would duplicate the capsule).
  Vielra + Da'Ree neck BLOCKED (Vielra: no DEF-spine.007).
  FEBio bake stays Adri-only and BLOCKED everywhere — not re-attempted.

## (d) Tools 1+3 — corrective sets + joint fans

- Item: Tool 1 corrective shape keys + Tool 3 joint fans → all 6 models.
  Built ourselves: `tools_w17.py` + the W18 corrective toolkit (original
  lane code; the toolkit's `capture_corrective_on_axis` mutes shape-key
  drivers itself — an outer mute added this lane was redundant).
  Why this split: the corrective method is the Adri Tools 1+3 method; the
  keys/fans are measured per model from each model's own deformation.
  Results (latest runs, shape-key fix applied — zero all non-Basis keys
  for the build, restore after):
  - Kiriko: resid 0.000478 mm; elbow 95.31% vs off 105.22% PASS; knee
    sweep on-closer at 30/60/90 but 120° polygon merges (818%).
  - Megami served: resid 0.000134/0.000092 mm; knee 239.71% + elbow
    221.66% on==off (dress/fold-dominated slice, unmeasurable by this
    metric).
  - Megami v25: resid 0.000358 mm; knee 276.62% + elbow 1.3% on==off
    (shirt-dominated slice).
  - Vielra: resid 0.000366 mm; knee 100.09% vs 220.5% PASS, elbow
    108.38% vs 140.45% PASS.
  - Mae Okyra: resid 0.000776/0.0008 mm; knee 97.34% vs 51.64% PASS,
    elbow 96.59% vs 77.99% PASS.
  - Da'Ree: resid 124.5 mm — CAUSE MEASURED AND CLOSED: rest/bind
    mismatch (DAZ export bind mismatch). Probe: armature modifier
    `preserve_volume=False` (linear skinning); rest basis-vs-evaluated
    max diff = 124.6479 mm with pose ZEROED, so the mesh's stored verts
    differ from the armature's rest-pose deformation before any joint
    moves. Shape keys falsified as the cause (zeroing changed nothing).
    Keys stand as built (6 JCM entries, ramp no-pop, `w17_note` that
    they reproduce targets to within the rig's own model error).
    Knee 99.47% vs 117.93% PASS; elbow 114.39% vs 101.06% (over-fill,
    built not pass). Fan drivers PROVEN firing (fan_090 = −60° at −120°
    child).
  JCM entries: 6 per model.
  Remaining gap: Da'Ree's 124.5 mm floor is a property of the shipped
  GLB, not of the keys — it can only move if the bind is re-exported.
  Also: the Mae + v25 KNEE poses in the tools blends do not drive the
  visible leg (children c_leg_fk.l / shin.fk.L are FK controls on
  IK-driven legs — the leg is identical at 0° and 120° in the proof
  video). The knee fans/keys are measured and ship, but the visual knee
  proof fails for those two models; the fix is a tools re-point to the
  DEF shin + re-run, which is follow-up work, not this lane.

## Proof videos (own-eyes)

Per model, `~/workspace/your_files/w17-proof-<model>-20261116.mp4`
(640x480, 6 fps): walk 24f + knee 4f + elbow 3f + hand 6f (served 31f,
hand honestly skipped). Final videos are re-shoot #6 (camera set: walk
dist 1.7x height; joints pivot-target dist 1.3 front + own-side, knee in
side profile; hand 0.45 front + own-side + per-frame tracking).

Own-eyes verdicts, final (re-shoot #6 contact sheets + frame comparisons):

| Model | walk | knee | elbow | hand |
|---|---|---|---|---|
| Kiriko | PASS (full body, mid-stride) | PASS (clear 120° fold in profile) | PASS (90° bend, forearm horizontal) | PASS-weak (fist at full hook; the curl shows mid-take — f78 probe shows the finger) |
| Megami served | FAIL (source GLB mesh explosion — see gap) | FAIL (flat grey dress interior) | FAIL (black + cloth swirl) | honestly skipped (W6 blocked) |
| Megami v25 | PASS | FAIL (shin.fk.L doesn't drive the visible leg — f0024 vs f0027 identical) | PASS | PASS (curled fingers) |
| Vielra | PASS (small in frame) | PASS (clear fold in profile) | PASS | PASS (curled fingers) |
| Mae Okyra | PASS (small + 2 stray cubes) | FAIL (c_leg_fk.l doesn't drive the visible leg — IK legs) | PASS | PASS (fixed in #6 — clear hand, separated fingers) |
| Da'Ree | PASS (small) | WEAK PASS (foot swings out from under the dress; the joint itself is dress-covered) | PASS | PASS (fist, curled knuckles) |

The camera history is traceable: re-shoot #1 walk too close (cropped
tall models) → dist 1.7x; elbows shot from behind (hair) → front side;
Kiriko hand black (the take moves the hand 0.33 m; static camera filmed
empty space) → per-frame tracking; elbow target was the transition-zone
centroid, not the pivot → child bone head at rest; the elbow hid behind
the torso from the wrong side → camera on the joint's own side; the hand
camera looked through the body → front + own-side, dist 0.45; Mae hand
black (section 3 picked the FaceitRig first) → fans.json armature pick;
knee fold hidden behind the thigh from the front → side profile.

Remaining video gaps (rig/source defects, not camera — follow-up work,
not this lane): served walk mesh explosion (474 morphs mis-evaluate
under the walk action; Bra bbox x[-2.07,1.19] y[-1.86,1.96] z[-1.01,2.71]
on a ~1.85 m body) + outfit occlusion of the served joints; Mae + v25
knees (FK-control children c_leg_fk.l / shin.fk.L don't drive the
visible leg — legs are IK-driven; the DEF shin is the bone that would,
which needs a tools re-point + re-run); Da'Ree knee joint dress-covered.

## Blocks recorded, not re-attempted

- W10 FSMP: EXCLUDED (parent licence decision owed).
- W12/W13: login-gated DAZ base — gate recorded, not redone.
- W14: Megami target-build decision — recorded, not redone.
- FEBio bake: Adri-only, BLOCKED everywhere.
- Megami served hands / tongue / cheek: BLOCKED (see above).
- v25 hips capsule + cheek: BLOCKED (see above).
- Vielra / Da'Ree neck capsules: BLOCKED (see above).

## Licence notes (carried into the PR)

- Mae Okyra: CC BY-NC-ND 4.0. ND term: derivative GLBs and the tongue-tet
  asset are HELD at the workdir, never in the PR (PR #217 precedent);
  the assembled Mae preset carries `asset: None`.
- Vielra: CC0.
- Da'Ree: CC BY-SA 4.0.
- Kiriko / Megami: licences unrecorded — recorded as such.
- All other payload files are original lane code / measured data.

## Payload (this PR)

- `docs/build-a-bitch/ceiling/w17/W17-REPORT.md` (this file)
- `docs/build-a-bitch/squishyfx/presets/{kiriko,megami-served,megami-v25,vielra,mae-okyra,daree}.json` (moved from repo-root squishyfx/presets/ in the path-fix PR — same bytes)
  (kiriko/megami-* overwrite the existing SquishyFX presets, extending them)
- `docs/build-a-bitch/ceiling/w17/<model>-{jcm,fans}.json` × 6 models (12 files)
- `docs/build-a-bitch/ceiling/w8w9/<model>-tongue-tet.json` — kiriko, v25,
  vielra, daree only (NOT Mae — held; NOT served — no tongue)
- `docs/build-a-bitch/ceiling/w17/w17-gate-table.json` +
  `gate/megami-v25-walk1.json`
- NO GLB / video bytes in the PR (held at the workdir).
