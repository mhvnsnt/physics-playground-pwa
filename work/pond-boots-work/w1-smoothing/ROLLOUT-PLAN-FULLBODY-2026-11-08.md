# Full-body life rollout plan — all models after Pond (v10)

Date: 2026-11-08. Pond W1 is the PILOT. Nothing below starts until Pond's
v10 clip is rendered, watched end to end, and passes its bars. One model
at a time, pilot first — the 333 rule (§8 of the 333 report) still applies.
No batch is called fixed until watched smooth. No bar-lowering.

## Focus order (Jay's order, unchanged)

1. **Pond — PILOT (this pass).** W1 hip-thrust clip, v10.
2. **Adri — next.** The face advantage: 146 face keys incl. the full FACS
   set (the only model with one; ~143 face bones). Her face map is the
   richest — build her face layers first, body layers second.
3. **Kimiko (original Kiriko) — next.** 16 face keys, Genesis 246-bone rig.
   Face is bone-heavy (44 face channels in the v9 mapping) — her gaze/
   blink path is bone-driven, not key-driven; measure the bone axes first.
4. **Qhala — PARKED.** 26 keys + 689 face bones (densest face rig), but
   Jay parked her while Pond takes the focus order. Do not start her
   until Jay un-parks her.

After the focus four: the T1/T2/T3 clip queues from 333-EVEN-BETTER-REPORT
§8 (T1 clean 10 overlay-only; T1 mixed 12 single-meter fixes; thin/gated
RTMW batch; 887 completion; 483 fragments; 503 re-track; T2 FAIL 8 +
MARGINAL 22; T3 FAIL 44; T4 MARGINAL 21; PASS 140 overlay-only). Each clip
gets the v10 life layers scaled to what its source actually shows — a
still clip gets a small breath, a dance gets the full spring-bone pass.

## Per-model pre-flight (measure FIRST, before any build)

Every model gets this checklist, from its own original file, read-only,
before its life build starts. Nothing is assumed from Pond.

| # | Measure | Why | Pond's answer (reference) |
|---|---|---|---|
| 1 | Face keys: full list + which are driver-driven + dead keys | The face map is per-model; a dead key keyed at 1.0 is a silent no-op | 53 keys; Blink driver-driven; eye-blink-left/right DEAD (move nothing) |
| 2 | eyes-look-* displacement (probe: set key 1.0, measure iris verts) | Decides whether gaze is key-driven or a rest-pose property | OWED for Pond (probe_fullbody_v10.py does it) |
| 3 | Bone names: finger chains, breast bones (or none), hair bones, chest/spine, pelvis/thigh, foot/toe, jaw | The v10 scripts abort on a missing bone — the map must match the rig | Pond: 32 finger bones exist; breast bones TBD by probe; hair bones TBD |
| 4 | Existing drivers + custom props on the "properties" bone | The ONE life system rule: never a second set of life props/drivers | Pond: pelvic build creates life_* + pelvic_* (verify-or-create in life_layers_v10.py) |
| 5 | Ground levels per clip (ground.json: floor + raised surfaces + contact states) | The floor/step props are placed from these, per clip | W1: step top 0.4578, floor L 0.6231 / R 0.6397 |
| 6 | Existing Wiggle/Cloth/SoftBody in the bake | Never double-apply a sim (live sim + baked keys = double motion) | Pond v7: none (probe verifies) |
| 7 | Breathing rate + amplitude from the SOURCE clip (residual FFT after thrust removal, longer still window preferred) | Amplitude is TUNED until measured — the W1 lesson | W1: ~15/min ±8, amplitude NOT separable — TUNED 0.12 |
| 8 | Hand/face detection rates in the clip's CSVs | Decides hold-vs-aim coverage and which face frames exist | W1: hands 99/236, face 5/236 |
| 9 | Phone GLB morph count | Phone strips morphs on most models — re-export from the original is needed for phone face animation | Adri/Kimiko/Lae'zel/Conduit/Chun-li/Melanie/Kasumi = 0 morphs on phone |

## Per-model build order (same pilot order as Pond)

1. Elbow pole twist correction (retarget level).
2. Finger keys (bone-aim + joint-angle curl log; hold on undetected frames).
3. Breathing/heartbeat NLA (shared life props; COMBINE; amplitude TUNED until measured).
4. Wiggle Bones on chest + hair (bake via own capture loop; VRM + lab numbers side by side).
5. Belly + glute cloth regions (floor/bench contact first; character-vs-character as corrective keys on a contact event — never a live two-body sim).
6. Face semantic map (probe the look keys first; build ONLY the missing keys the clip actually needs).
7. Muscle corrective keys (BlenRig pattern; sculpted approximation, not a sim).

## What each model needs measured first (known gaps)

- **Adri:** FACS set is the advantage — but her phone GLB has 0 morphs, so the
  phone face path needs a re-export from her original first. Measure her
  blink/lip/jaw bone axes (her face is bone-heavy too: ~143 face bones).
  Her walk clip (454) is a separate lane — its retarget comes before its
  life layers.
- **Kimiko:** 16 keys only — most ARKit channels will be UNMAPPED. Her face
  life is bone-driven (Genesis face bones); the probe must measure which
  bones move lids/lips/jaw and on which axes before any key is written.
  The 333 v9 bake is her base — v10 layers go on top of a verified v9.
- **Qhala (parked):** 689 face bones is the densest face rig in the roster —
  her face probe is the biggest job of the three. Parked until Jay says go.
- **Daldri:** 4 face keys (Smile/Lip bite/Lipples/New face) + 12 eye keys +
  420 face bones — bone-driven face. Her likeness program (ICT-FaceKit fit
  PASSED §6, mean 2.103%) runs first; life layers wait for the likeness.
- **Jessy / Kasumi / Lae'zel / Conduit / Chun-li / Melanie:** per the
  shape-key survey (2026-11-08): Jessy 11 keys, Kasumi 0 keys + 291 bones
  (bone-only), Lae'zel 51 keys + 48 actions, Conduit/Chun-li 40 eJCM each,
  Melanie per her survey entry. Each gets the pre-flight table above before
  any build. No model is assumed to work like Pond.

## What the rollout does NOT do

- No batch called fixed until watched smooth (stills are not proof).
- No bar-lowering: a clip that fails the gate fails; it gets a better track
  or a retarget fix, not a lower bar.
- No live two-body soft-tissue sim anywhere (no free tool exists — research
  §7). Character-vs-character contact is corrective keys on a contact
  event, stated plainly.
- No breathing amplitude presented as measured until it is measured from a
  source clip (longer still window or chest-landmark track). TUNED is the
  label until then.
- No other model's RENDERS start until Pond v10 is verified. Research and
  pre-flight probes can be prepared in parallel; Blender renders are serial
  behind the lock.
