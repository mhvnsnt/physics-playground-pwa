# W17 Mae Knee — Sign Flip (anatomy fix, 2026-11-17)

Owner catch 2026-11-17 ~06:16 EST, parent confirmed on both 120° stills:
Mae's "120° knee fold" put her foot **up in front**, shin folding forward.
A human knee flexes so the shin folds **backward** and the heel goes up
**behind**, toward the buttocks. The v25 knee 120° still shows the correct
direction. Owner: "this is backward to me, that's incorrect to anatomy."

This PR flips Mae's knee (and elbow) sign from anatomy, rebuilds her knee
tools / JCM keys / fans for the corrected direction, re-shoots the Mae knee
video, and fixes the toolkit's sign auto-detection so no future lane can
re-pick a backwards sign.

## Root cause — two independent bugs, both measured

1. **Forward measured 180° wrong.** The W17 face-forward search ran on the
   BODY mesh only. Mae's body mesh has no nose (her face is a separate
   mesh, `MaeOkyra_BaseFace`) — its farthest midline vert is the BACK OF
   THE SKULL at +Y (0.0, 0.163, 2.412), 0.1382 m. The nose (0.0, −0.138,
   2.313), 0.1626 m, is FARTHER but on the face mesh the search never
   looked at. Forward picked +Y; true forward is −Y (proven three ways:
   `foot.l` bone tail points −Y; body-foot toe = farthest `foot.l` vert
   from the ankle, (0.132, −0.037, 0.034), 0.1201 m, anterior
   (−0.339, −0.941); nose on the face mesh, −Y side).
2. **The +Y rotation math was sign-inverted.** The W17 driver rotated by
   −ang instead of +ang (verified: +X forward → −Y, not +Y). For Mae that
   left a 26° residual error; for a ~90°-off model it flips fully.

The sign probe then measured foot displacement against a flipped forward
and picked the forward fold as "backward". A 120° fold in the wrong
direction still measures as a 120° fold — the numbers passed and the
stills looked clean. The elbow had the same root cause and was also
backwards (never confirmed correct — only the v25 elbow PR #232 was).

## The fix

- **New toolkit module `anatomy.py`** (toolkit v1.3.4):
  `measure_forward_from_foot` (toe = farthest foot vert from the ankle;
  mesh/world space), `measure_forward_from_head` (body + face meshes),
  `measure_forward` (feet authoritative; head/feet mismatch > 90° trusts
  the feet and is logged loudly), `anatomy_gate` (knee: foot behind the
  joint centre + moved backward; elbow: wrist forward + moved forward;
  floors 0.03 m displacement / 0.01 m gate margin), `detect_bend_sign`
  (anatomy-gated; tries the opposite sign if the displacement winner
  fails the gate; BLOCKED if neither passes), `validate_bend_sign`
  (preset validation beyond ±1).
- **New test `test_anatomy.py` — 11/11 PASS on the Mae GLB.**
  Foot forward ≈ −Y (7.45° off, toe–ankle 0.1867 m); head + face mesh
  agrees 7.45°; body-only head search disagrees 174.42° (the old failure,
  now a regression check); detect knee (Z, +1) / elbow (Z, −1); validate
  rejects the old signs and accepts the new ones; the old displacement-only
  rule with the wrong forward reproduces PR #223's shipped signs exactly.
- **Fixed driver `tools_w17_kneefix_v2.py`**: forward from the feet after
  the bind pose + shape keys are zeroed (was body-only nose search before
  zeroing); rotation sign fixed (+ang, was −ang); post-rotation
  verification — the foot forward must be +Y within 15° or the build is
  BLOCKED (0.0° measured); `measure_sign` replaced by
  `anatomy.detect_bend_sign`.

## Rebuild numbers (Mae only — v25 untouched, already correct)

| | PR #223 (wrong) | v2 (correct) |
|---|---|---|
| Knee sign | Z, −1 | **Z, +1** |
| Elbow sign | Z, +1 | **Z, −1** |
| Knee gate @120° | — | foot 0.4829 m BEHIND knee centre, PASS |
| Elbow gate @90° | — | wrist 0.3261 m FORWARD of centre, PASS |
| Knee Tool1 resid | 0.000776 mm | **0.000537 mm** (4 entries) |
| Elbow Tool1 resid | 0.0008 mm | 0.000963 mm (2 entries) |
| Knee slab front | — | 124.48 mm rest = bent (preserved) |
| Forward | +Y (skull) | −Y (foot), head agrees 7.45°, rotation −172.55°, post-rotation check 0.0° |

Fan drivers retargeted (0) — correct: v1.3.3 `create_fan_driver` already
writes the measured axis (ROT_Z), so the W17 runtime retarget is a no-op.

## Patch re-verification — patches 1–3 SUPERSEDED

Ran the patch lane's own `verify_patch.py` (toolkit path repointed) against
the NEW tools blend at the CORRECTED bend (+120°):

| | Unpatched | Patched (PR #228) | v2 fresh build (no patches) |
|---|---|---|---|
| Gap tight↔base @120° (mean/max) | 0.0256 / 0.0667 m | 0.0011 / 0.0017 m | **0.0010 / 0.0018 m** |
| Base fold displacement @120° | 0.0128 m | ~0.062 m | **0.0730 m** (tight 0.0736 m — cover moves with the base) |

The fresh v1.3.3 build achieves the patched numbers with NO patches: the
layered-all rule IS Patch 1/2's manual weight restore, and the build-time
JCM clearance clamp (78 verts clamped at stage 30) IS Patch 3's manual
clamp. The old patch zones were defined at the wrong bend — they are
retired, not re-derived. Own-eyes on `verify-120.png`: shin folds up
behind the thigh, clean crease, no black wedge.

## Volume gate — honest finding (not a blocker)

The Tool 3 volume gate reads 279.95% (apex polygon) at 120° on the new
build and FAILS. Forensics (probes in this PR) show the gate, not the
build, is wrong for this joint:

- The fans are dead BY DESIGN on Mae (layered-all rule, v1.3.1, measured):
  knee 365/365 mixed verts skipped (230 covered at rest by boot/suit),
  elbow 193/193 (175 covered), 0 verts on all fan groups (probe-confirmed).
  The fans that "passed" the old gate were the black-wedge mechanism (base
  pokes 25.6 mm through the collapsing cover).
- The apex polygon at 120° is contaminated by the folded shin crossing the
  plane — the toolkit's own docstring documents ~265% for this geometry
  (417% here when posing the joint child, the configuration that ships).
- The driver-run volume test poses the WEIGHT child (`c_leg_stretch.l`),
  which never fires the JCM keys (they read `leg_stretch.l` LOCAL ROT_Z;
  the two bones are in separate chains, no constraints) — it measures a
  configuration that never ships. In the shoot configuration (posing the
  joint child) the old build reads 149.62%, not 97%: the old "pass" does
  not survive the correct pose path either.
- The JCM keys DO fire in the shoot configuration (120° key = 1.0 at
  +120°); their effect on the slice metrics is ~0.3 mm² — sub-mm residual
  correction, as designed, not volume restoration.

Acceptance for Mae's knee is therefore: anatomy direction PASS + no wedge
(patch verification above) + JCM resid PASS. The volume gate needs a
toolkit fix (pose the joint child; treat the 120° polygon as contaminated;
layered-joint treatment) — recorded here, not faked as passing.

## Re-shot video — filmstrip-gated (WATCH-THE-WHOLE-VIDEO rule)

`w17-kneefix-mae-okyra-signflip-20261117.mp4` — 1280×720 @ 24 fps,
3.375 s, 81 frames, 324,726 B.
Walk f0000–47 (reused — new walk renders are pixel-identical to the old
shoot's walk frames, mean diff 0.000 on f0000/f0005/f0013; the walk is
independent of the tools blend) + knee f0048–59 + elbow f0060–68 + hand
f0069–80 (all new). Shot in chunks under lane memory contention (full
shoot OOM-killed twice; single-frame processes for the knee, separate
elbow and hand processes — camera verified pixel-identical on re-render).

Full-motion review (own eyes, every 6th frame + full knee/elbow arcs):

- **Knee arc (all 12 frames):** smooth 0→60→90→120°; toes point forward,
  shin folds BACKWARD; at 120° the foot is up behind, heel toward the
  buttocks. Clean crease, no black wedge at any angle. PASS.
- **Elbow arc (all 9 frames):** smooth 0→45→90°; forearm folds IN toward
  the chest (the old drop-down failure is gone). PASS.
- **Whole video (14 frames):** walk full figure textured, no knee
  inversion at sampling; hand hook-take fingers curl. PASS.
- Note: the walk figure is small in frame (~15–20% height) — the harness
  walk camera, identical to the old video, not a regression.

The patch video (`w17-mae-knee-patch-signflip-20261117.mp4`) is the SAME
file (same sha256), disclosed: `shoot_proof_patch3.py` is the identical
81-frame harness (only difference is a resume-skip); a separate run would
produce pixel-identical frames. The patches it was proving are superseded
by the build; this video IS the patch proof at the corrected bend.

## Residuals / next

- **Anatomy-direction audit (owed next):** run the new gate on
  Kiriko / Vielra / Da'Ree / Megami-served knee + elbow (v25 knee +
  elbow already confirmed correct — verify + record only, do not redo).
  `detect_bend_sign` per model; record results, do not re-run v25.
- Volume gate rework (toolkit): pose the joint child in the volume test;
  layered-joint / large-bend treatment for the 120° polygon.
- The tools `.blend` is workdir-held (reproducible from the driver + GLB),
  never in the PR — same as W17.

## Files in this PR

- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/anatomy.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/test_anatomy.py` (new)
- `docs/build-a-bitch/ceiling/w18/tools/corrective_toolkit/__init__.py` (v1.3.4)
- `docs/build-a-bitch/ceiling/w17-kneefix/tools_w17_kneefix_v2.py` (new, fixed driver)
- `docs/build-a-bitch/ceiling/w17-kneefix/mae-okyra-tools.json` (regenerated)
- `docs/build-a-bitch/ceiling/w17-kneefix/mae-okyra-jcm.json` (regenerated)
- `docs/build-a-bitch/ceiling/w17-kneefix/mae-okyra-fans.json` (regenerated)
- `docs/build-a-bitch/ceiling/w17-kneefix/W17-MAE-KNEE-SIGNFLIP-REPORT.md` (this file)
- `docs/build-a-bitch/ceiling/w17-kneefix/mae-knee-signflip/w17-kneefix-mae-okyra-signflip-20261117.mp4`
- `docs/build-a-bitch/ceiling/w17-kneefix/mae-knee-signflip/w17-kneefix-mae-knee-120-signflip-20261117.png`
- `docs/build-a-bitch/ceiling/w17-kneefix/mae-knee-signflip/verify.json` (patch re-verification data)
- `docs/build-a-bitch/ceiling/w17-kneefix/mae-knee-signflip/test_anatomy_results.json`
- `docs/build-a-bitch/ceiling/w17-kneefix/mae-knee-signflip/shoot_knee_v2.py`, `shoot_one_v2.py`, `shoot_hand_v2.py`, `shoot_finish_v2.py`, `verify_patch_v2.py`, `probe_volume.py`, `probe_chain.py` (reproduction + forensics record)
