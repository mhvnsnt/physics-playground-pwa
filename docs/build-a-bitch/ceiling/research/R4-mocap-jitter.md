# R4 — MOCAP JITTER + HAND/ARM ACCURACY

- **Lane:** R4, CEILING-100 program (Build-A-Bitch line), defect 4
- **Date:** 2026-11-16
- **Type:** RESEARCH ONLY — zero repo writes, zero PRs, no purchases, no sign-ins, no downloads of paid/cracked tools
- **Scope note (owner 2026-11-16 ~11:20 EST):** Do NOT remake any existing videos — Life Cut films/re-shoots are the queue chat's lane; program proof videos later are FRESH proofs of NEW fixes only. Findings below are written living-log style (what + source + licence + status + gap) so the coordinator can fold them into `docs/build-a-bitch/realism-stack/REALISM-STACK.md`. Scope boundary honoured: R6 (per-model packs), R7 (rooms/props), R8 (clinical depth) are separate lanes — this report stays on mocap jitter + hand/arm accuracy only.
- **Read first (not re-derived):** `~/workspace/_ceiling-100-20261116/CHECKPOINT.md`; `~/workspace/_realism-stack-20261116/lane-ai-mocap-report.md` (AI-mocap ranking — Rokoko Vision #1, Plask #2, DeepMotion #3, MoMask/MDM/MotionGPT local; NOT re-ranked here); `~/workspace/_realism-stack-20261116/wiring-lafan1/` (README + CHECKPOINT, PR #195); `~/workspace/_adri-hook-fix-20261116/HOOK-FIX-REPORT.md` (run 3, PR #196 lineage); `~/workspace/_realism-stack-20261116/wiring-lafan1/main-ref/mocap-cleanup-README.md` + `mocap-PROOF.md` (the repo's own cleanup stack + its proof numbers).

## Evidence labels (same method as the AI-mocap lane)

- **FETCH-VERIFIED** — page/repo bytes fetched in this run, licence seen.
- **SEARCH-VERIFIED** — page text seen via search, no artifact bytes pulled. Never ranked as pullable.
- **UNVERIFIED** — fetch failed, exact error recorded. Never enters a ranked list.
- **LOGIN-GATED** — needs login/paywall; exact URL logged, never faked.
- **NOT-RANKABLE** — exists but no licence verdict (or conflicting facts) — kept out of the ranked list.
- Internal measurements cited from files read in this run are labelled **INTERNAL-MEASURED** with the exact file.

---

## 1. ROOT-CAUSE DIAGNOSIS — stage by stage, with measured evidence

The owner's complaint — "hand and arm placement is really jittery; the mocap skeleton jumps around" — is not one defect. It is at least four different defects stacked on top of each other, and the measured evidence lets us separate them. The two kinds of bad motion must be kept apart, because they need different fixes:

- **Jitter** = continuous, small, high-frequency tremble (shoulders buzzing, fingers trembling in a held pose). Vicon's own explainer names this exactly: "high-frequency, low-amplitude noise on a character that should be still or moving smoothly" (SEARCH-VERIFIED, https://www.vicon.com/resources/blog/what-causes-jittery-skeletons-in-real-time-motion-capture/).
- **Pops / teleports** = single-frame discontinuities, "usually caused by a label swap or a marker reappearing after occlusion" (same source). Our hook data is pops, not jitter — see stage 2 below.

### Stage 0 — CAPTURE (tracking): the jitter is born here, and it is worst at the extremities

**What injects it:** per-frame pose estimation with no temporal memory. Each frame is solved independently, so tracker noise becomes frame-to-frame position noise. The SmoothNet paper states the mechanism precisely: "the output jitters from existing pose estimators are highly-unbalanced with varied estimation errors across frames. Most frames … only suffer from slight jitters. In contrast, for rarely seen or occluded actions, the estimated positions of multiple joints largely deviate from the ground truth values for a consecutive sequence of frames" (FETCH-VERIFIED, https://github.com/cure-lab/SmoothNet README). Three sub-causes, all confirmed in the sources:

1. **Tracking noise** — sensor resolution limits + per-frame inference variability. "Markerless pose estimates are prone to spatial jitter and temporal inconsistencies. Jitter from sensor noise and deep learning inference causes unstable, trembling skeletons" (SEARCH-VERIFIED, MDPI review, https://mdpi-res.com/d_attachment/information/information-17-01006/article_deploy/information-17-01006.pdf).
2. **Occlusion / low-confidence joints** — when a joint is hidden (hand behind body, fingers occluding each other, arm crossing torso), the tracker guesses, and the guess changes every frame. Vicon: "When a marker is hidden … the solver has fewer constraints for that segment and must infer the joint position. If markers drop in and out across consecutive frames, the solve oscillates between two slightly different solutions." For hands specifically: "fingers are the worst of it. They're small, they cluster together, and their markers occlude one another constantly, so hand data often shows up unusable" (SEARCH-VERIFIED, https://fx-broker24.com/what-mocap-actually-captures/).
3. **Depth ambiguity of single-camera video** — one camera cannot triangulate; depth and every occluded joint are estimates. (SEARCH-VERIFIED, Plask-alternatives comparison, https://www.mimem.ai/alternatives/plask: "One camera can't triangulate — depth and every occluded joint have to be estimated.")

**Our measured evidence (INTERNAL-MEASURED):** the repo's own cleanup proof on a real MediaPipe-tracked Adri walk/waddle clip (188 frames @ 29.97 fps, `mocap-PROOF.md`) shows the raw capture jitter in numbers: head-facing jerk RMS **444,452**, chest 16,764, pelvis 11,509, ankle L 652 / R 377, arm directions 11,050–218,169. And the confidence problem is measured too: knee R had **44% of its frames under the visibility threshold**, and the gap-repair stage had to bridge ankle L 37 frames, ankle R 23, knee L 41, knee R 82. That is the capture stage injecting jitter + holes before anything else touches the data.

**Verdict on this stage: PRIMARY SOURCE of continuous jitter. Hands/arms suffer most because they are the smallest, fastest, most-occluded joints — and because every downstream stage amplifies them (see stage 3).**

### Stage 1 — CLEANUP (or its absence): in our shipped pipeline this stage is ZERO, by measurement

**What injects it:** nothing is injected here — the defect is that nothing is *removed* here. The LAFAN1 wiring lane (PR #195) measured its clips and ran **no filtering at all**: "CLEANUP LOAD: ZERO — no One Euro/SavGol/footlock run" (`wiring-lafan1/README.md`, INTERNAL-MEASURED). That was the correct call for LAFAN1 specifically (see below), but it means our shipped pipeline currently has **no cleanup gate at all** — a dirty clip would ship dirty. The cleanup stack exists in the repo (`main-ref/mocap-cleanup-README.md`: gap repair → One Euro → foot lock → measure, in `cleanup_pipeline.py`) but it takes body-solve JSON, not BVH/GLB, so it could not even be applied to the LAFAN1 clips — an input-format gap, not a quality gap.

**Our measured evidence that cleanup works when run (INTERNAL-MEASURED, `mocap-PROOF.md`):** the same Adri waddle clip through gap-repair → One Euro → foot lock: jerk RMS fell **−77% to −84% on every signal** (head 444,452 → 87,270; ankle L 652 → 103; knee L 35 → 7). The bake-off inside that proof also measured the filter choice: One Euro beats Savitzky–Golay on ankles (104/61 vs 144/85) and knees (8/8 vs 15/15); the smoothing spline "barely touches the ankles" because the jitter lives in the spike tail, not the median. And the proof names cleanup's own costs honestly: ankle-lift height retention only **0.26 (L) / 0.56 (R)** — brief shuffle lifts get eaten by filtering — and foot skate went **0.0 → 0.035/0.047 m/s** because the filter smears motion across plant edges.

**Verdict on this stage: NOT a jitter source — it is the missing cure. Every clip that skips it carries its capture jitter forward untouched. The fix is a mandatory gate, not an optional polish.**

### Stage 2 — CONVERSION / SOLVE (template → final arm): this is where our POPS live — measured, and it is NOT tracking noise

**What injects it:** a defect in the lost template→final arm conversion, not in the tracking. The hook-fix report states it plainly (INTERNAL-MEASURED, `HOOK-FIX-REPORT.md`): "Base arm data teleports: wrist jumps 50–100 mm/frame in clusters (f198–208, f263–284, f301–328, f341–348) while source tracking is steady — a defect in the lost template→final arm conversion, not in the tracking."

**Measured evidence (INTERNAL-MEASURED, same file):** run 3 repaired **65 frames in 7 clusters** ((159,161), (197,209), (262,273), (279,285), (300,304), (318,328), (341,354)) by interpolation with Gram–Schmidt re-orthonormalisation. Wrist-jump on the hook beat: before median 3.63 / p95 **47.90** / max **99.95 mm**; after median 2.97 / p95 18.27 / max 29.32 mm. The residual max (29.32 mm) was inspected per-frame and is sustained directional motion (f159–162 repair-slope; f356–369 PULL→CUP return transit at ~19–21 mm/frame for 14 frames, direction consistent) — not pops. Note: the brief's "40–77 mm in single frames" understates the report; the report's numbers are 50–100 mm/frame in clusters, p95 47.90, max 99.95 — use the report's numbers.

**Why this matters for the root cause:** a filter cannot fix this stage. One Euro's own documentation warns it "reads a clip-switch pop as very fast motion, so it opens up and lets most of the jump through" (SEARCH-VERIFIED, https://www.animforgesystems.com/blog/one-euro-filter.html). Pops must be *detected and repaired* (visibility/confidence-gated interpolation, §2) before any filter runs — filtering first just smears the teleport into a fast swoop.

**Verdict on this stage: PRIMARY SOURCE of the visible "jumps around" — the pops the owner sees. Distinct from stage-0 jitter; needs detection + repair, not smoothing.**

### Stage 3 — RETARGET: a known amplifier in our pipeline, measured at 1.3–1.6×

**What injects it:** two mechanisms, both confirmed in sources and both measured in our pipeline:

1. **Bone-length / proportion mismatch.** Retargeting a source skeleton onto a character rig with different proportions "forces IK solutions to compensate, and small source errors become large target errors at the end of a limb" (SEARCH-VERIFIED, Vicon). "If the model's segment lengths, joint centers, or marker offsets do not match the performer, the solver must distribute the error across the chain every frame, and the distribution changes as the pose changes. That produces jitter concentrated at the extremities, most visibly in the hands and feet" (same source). Our targets make this worse than average: Adri 727 joints, Kiriko 246 Genesis-8 joints with extra spine/twist bones the Mixamo skeleton lacks; the LAFAN1 source is 22 joints. The retarget must also decide what to do with twist/finger/toe bones the source never had.
2. **Rest-pose mismatch + procedural invention.** The upstream `retarget_inject.py` AMP slerp-amplified "any primary swinging <~23° total — walk neck 13° → **1.6×**, chest 9.7° → 1.4×, spine2 → 1.3× on Megami" (INTERNAL-MEASURED, `wiring-lafan1/README.md`). That is a filter-shaped defect in reverse: a retargeter *adding* motion that was never captured. It was caught by measurement, disabled (`retarget_inject_noamp.py`, AMP_KEYS={}), and re-verified at 0.000 deviation — but the upstream tool still carries it, so any lane reusing `retarget_inject.py` as-is re-injects it. Separately, the same tool appended **68 SECONDARY_EXPAND channels on Kiriko** (twist/finger/toe propagation incl. a sin-phase finger curl — procedural, not mocap), which had to be stripped to 20 primary channels.

**What did NOT inject jitter here (INTERNAL-MEASURED):** the LAFAN1 source itself is clean — raw BVH walk jerk 1,165,715 deg/s³, HF ratio 0.0695, foot skate walk 0.049 / run 0.068/0.056 / dance 0.035/0.039 m/s, "already at the cleaned level" vs the stack's raw-tracker band (0.10–0.50 m/s). Gait timing (FFT of L–R foot-height difference) was IDENTICAL source vs both targets on all 4 clips. So for optical mocap, retarget is currently a *faithful* stage once AMP is off — the amplification risk is real and measured, but it is a tool defect to keep disabled, not an inherent property.

**Verdict on this stage: AMPLIFIER, not originator. With AMP on: 1.3–1.6× amplification of small swings + invented finger curl. With AMP off and secondaries stripped: faithful (0.000 deviation). The rule is: never run the upstream retargeter unmodified; the no-AMP + primary-only configuration is the retarget of record.**

### Stage 4 — BAKE / EXPORT: no jitter measured here, but two silent losses

- **Root translation dropped:** the retarget is in-place; the game must drive the character at foot-derived speeds (walk ~1.1–1.3, run ~2.0–2.2, sprint ~3.7–4.2 m/s), NOT source root speeds, or feet slide (INTERNAL-MEASURED, `wiring-lafan1/README.md`). Slide reads as jitter-adjacent foot vibration if driven wrong.
- **Hand data dropped entirely:** see §3 — the shipped clips carry zero finger joints. Nothing is jittery about the fingers in the shipped clips because there are no fingers in the shipped clips.

### Root-cause summary table

| Stage | Role in our jitter | Measured evidence |
|---|---|---|
| 0 Capture (tracking) | PRIMARY source of continuous jitter; worst at hands/arms (small, fast, occluded) | Adri waddle raw jerk: head 444,452; arms 11k–218k; knee R 44% frames low-confidence (`mocap-PROOF.md`) |
| 1 Cleanup | Missing cure, not a source — shipped pipeline runs ZERO filtering; cleanup stack can't take BVH/GLB input | LAFAN1: "CLEANUP LOAD: ZERO" (`wiring-lafan1/README.md`); proof: One Euro −77…−84% jerk when run |
| 2 Conversion/solve | PRIMARY source of pops/teleports — lost template→final arm conversion, NOT tracking | Wrist jumps 50–100 mm/frame, 65 frames / 7 clusters repaired; p95 47.90 → 18.27 mm (`HOOK-FIX-REPORT.md`) |
| 3 Retarget | AMPLIFIER 1.3–1.6× when AMP on; faithful (0.000) when AMP off + secondaries stripped | Neck 13° → 1.6×; 68 procedural secondary channels incl. sin-phase finger curl (`wiring-lafan1/README.md`) |
| 4 Bake/export | No jitter measured; root dropped (drive-speed matter) + hand data dropped entirely | Foot-derived drive speeds recorded per clip; 20 primary channels only, 0 finger joints |

**Answer to key question (a):** our jitter is (1) capture noise worst at the extremities, (2) conversion pops in the arm solve, (3) retarget amplification when the upstream tool runs unmodified — in that order of visibility. There is no single root cause; the root fix is a gated pipeline (§5) that repairs pops *before* filtering, filters with the right filter per joint, and retargets with AMP off and primary channels only.

---

## 2. CLEANUP METHODS — which filter for which joint

### The filter decision, from our own bake-off first

Our own proof (`mocap-PROOF.md`, INTERNAL-MEASURED) already ran the bake-off, and it should not be re-run from zero:

- **One Euro — the shipped default.** Beats Savitzky–Golay on ankles (104/61 vs 144/85) and knees (8/8 vs 15/15); quaternion filtering of orientations beat component-wise filtering (head jerk 87k vs 109k best filter-only, 444k raw). Use for: **all body joints, all orientations (as quaternions, never Euler components), wrists/arms included**.
- **Savitzky–Golay — the offline alternative.** Zero-phase (no lag), preserves peak shape better than a moving average (SEARCH-VERIFIED, SciPy docs, https://docs.scipy.org/doc/scipy-1.14.0/reference/generated/scipy.signal.savgol_filter.html). Loses to One Euro on ankles/knees in our bake-off. Use for: **offline re-processing of a whole clip where zero phase matters and the signal is already pop-free**; or as the second opinion in the bake-off. Never as the first filter on dirty data.
- **Smoothing spline (global fit) — measured negative result.** "Barely touches the ankles (652/377 ≈ raw)" because its noise floor is estimated from the median second difference and this jitter lives in the spike tail. Keep available, do not ship as the smoother.
- **Kalman filter — textbook predictor–corrector, NOT separately verified in this run.** The standard choice when you have a motion model and want prediction + measurement fusion (and it is what a live/real-time path would use instead of One Euro). It is background knowledge, not a ranked candidate here: our pipeline is offline/baked, where One Euro + SmoothNet cover the need. A build lane that wants a Kalman stage must verify `filterpy` (BSD) or equivalent before ranking it.

### One Euro — what it is and its limit

First-order low-pass with adaptive cutoff: `cutoff = minCutoff + beta × |smoothed speed|`. At low speed it smooths hard (kills still-pose tremble); as speed rises it opens up (no lag on fast motion). Casiez, Roussel & Vogel, CHI 2012 (SEARCH-VERIFIED, paper PDF https://3dvar.com/Casiez20121.pdf). **Its hard limit, stated by its own explainers: it lets pops through** — a teleport reads as very fast motion, so the filter opens and passes most of the jump. That is why pop-repair must precede it. Tuning is two-stage per the authors: beta = 0, lower minCutoff until still-jitter is acceptable; then raise beta until fast-motion lag is acceptable.

### Physics-based cleanup — Cascadeur AutoPhysics: what it actually does

AutoPhysics does **not** simulate the shot and hand you an uneditable result. It **adjusts your existing keyframes so the character's centre of mass and ballistic arcs behave correctly between contacts, while leaving your timing intact** (SEARCH-VERIFIED, https://aisotools.com/blog/cascadeur-review-2026). Concretely: weight/balance/trajectory correction, secondary motion, ragdoll for impacts/falls, plus animation unbaking — baked every-frame mocap curves are converted back into editable keyframes, which is the most useful feature for mocap cleanup (same source). It also has finger AutoPosing and a knee-pop smoothing filter. **What it does NOT do:** it does not de-jitter per-frame tracker noise (that is a filter's job), and it does not generate motion from nothing. Licence/pricing (already FETCH-VERIFIED by the AI-mocap lane, not re-fetched): free $0 full toolset but **`.casc` export only, non-commercial** — first shippable tier is Indie $19/mo / $96/yr (commercial only if revenue/funding <$100k/yr). So Cascadeur is a **methods reference + paid-gated cleanup pass**, never the free default.

### Pose-prior cleanup — which systems use a learned motion prior to reject jumps

- **HuMoR (Rempe et al., ICCV 2021, Oral).** A conditional VAE that learns the distribution of pose *transitions* from AMASS, used at test time as a motion prior (TestOpt optimisation) to recover plausible pose/shape from noisy and partial observations — explicitly robust to noise and occlusions (SEARCH-VERIFIED, https://geometry.stanford.edu/projects/humor/). This is the canonical "prior rejects jumps" design: a frame that would require an implausible transition gets pulled back toward the plausible-motion manifold. Code exists on the author's GitHub profile ("Code for ICCV 2021 paper HuMoR", Python, 563★, 74 forks — SEARCH-VERIFIED via https://github.com/davrempe profile page). **Licence NOT verified** — the repo path tried (`github.com/davisrempe/HuMoR`) returned **HTTP 404**, so the exact repo URL + licence are UNVERIFIED → **NOT-RANKABLE** until a build lane confirms both. Ranked as a method, not as a pullable repo.
- **HMP — Hand Motion Priors (WACV).** The hand-specific version of the same idea: a generative hand motion prior trained on AMASS, latent optimisation recovers hand pose from video, "robust to occlusion and produce[s] temporally stable results" (SEARCH-VERIFIED, https://storage.googleapis.com/lacuna-pdfs-lunar-airport-385023/pdfs/34/a9/34a94c0e23907a6c11fe8bfcbe748513068133894aff0f795c38d64bba023a31.pdf). Code at https://hmp.is.tue.mpg.de per the paper — **not fetched in this run → NOT-RANKABLE**, method only.
- **WHAM (CVPR 2024) + GVHMR (SIGGRAPH Asia 2024).** These fix jitter at the *source* by re-tracking world-grounded instead of polishing noise: WHAM's contact-aware trajectory refinement "lets WHAM capture human motion … without foot sliding" and its ablation shows removing trajectory refinement raises foot sliding 6.5 → 4.4 mm while jitter *rises* 18.8 → 22.5 (SEARCH-VERIFIED, CVPR paper via https://openaccess.thecvf.com/content/CVPR2024/papers/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.pdf) — i.e. contact refinement trades a little smoothness for a lot of contact accuracy; GVHMR's gravity-view coordinates cut WHAM's jitter 3.8 → 1.9 and foot sliding 7.5 → 1.9 on RICH (SEARCH-VERIFIED, GVHMR paper). Both are already in the repo's cleanup stack as GPU adapters (NOT YET RUN). Licence: WHAM "code available for research purposes" (research-only per MPI — NOT commercial); GVHMR GitHub reports **NOASSERTION** on licence (a LICENSE file exists but is unclassified — SEARCH-VERIFIED, https://hysenlabs.com/projects/zju3dv-gvhmr). Both → **NOT-RANKABLE for shipping**; usable as research/re-track stages with the licence logged.
- **SmoothNet (ECCV 2022).** The learned de-jitter network: temporal-only, plug-and-play after any pose estimator, learns long-range temporal relations per joint without considering noisy inter-joint correlations (FETCH-VERIFIED, https://github.com/cure-lab/SmoothNet). Results on its README: accel (jitter metric) falls e.g. AIST++ SPIN 33.19 → 4.17, Human3.6M FCN 19.17 → 1.03, 3DPW EFT 32.71 → 6.07 — roughly **5–19× accel reduction**, while also *improving* MPJPE on most rows. Window 32 frames by default (near-online); pretrained checkpoints for windows 8/16/32/64 on **Google Drive (Drive-gated — not verified downloadable in this run)**. Supports CPU inference. Already an adapter in the repo cleanup stack. **Licence: Apache-2.0, FETCH-VERIFIED** (repo page, 429★, 37 commits, not archived).

---

## 3. HAND TRACKING ACCURACY — what density do we have vs what is available

### Our current hand data: ZERO finger joints in shipped clips

- LAFAN1 source skeleton: **22 joints, no fingers** — the wrist is the last joint in each arm chain. Retarget maps 20/20 ORDER bones; hands are single rigid endpoints.
- Megami (served GLB rig: 52 bones): **0 finger bones** — the retarget produced 0 secondary channels for her for exactly this reason. (Note: her Parvati *source* blend counts 469 bones / 474 morphs — morph gap closed 2026-11-16, landed in release `megami-source-parvati-20261116` + PRs #194/#197 — but the *served* Megami.glb rig is the 52-bone one, and that is what shipped clips retarget onto.)
- Kiriko (246 joints): she *has* finger bones, but the only finger data the upstream retargeter ever gave her was **68 procedural SECONDARY_EXPAND channels incl. a sin-phase finger curl** — invented, not captured — and those were stripped. Her shipped clips (`*_primary.glb`, 20 channels) carry **no finger animation at all**.
- The hook fix is the exception that proves the rule: Adri's hand in the hook beat was repaired frame-by-frame by hand-solve (wrist + palm interpolation, fingertip seated onto the cheek per frame) — a bespoke per-clip repair, not a hand-tracking pipeline.

**So the honest statement of our hand density today is: 0 joints per finger in every shipped mocap clip; the wrist is the only hand data point.** Any claim of "hand mocap" in the current pipeline is false until a hand source is wired.

### The density ladder (verified)

| Source | Joints / DOF per hand | How it tracks | Verified |
|---|---|---|---|
| MediaPipe Hand Landmarker | **21 landmarks** (wrist + 4 per finger: CMC/MCP/IP/TIP thumb, MCP/PIP/DIP/TIP × 4 fingers), 3D in metres (worldLandmarks) | 2-stage ML: BlazePalm detection → landmark regression CNN, 30+ fps, on-device | FETCH-VERIFIED — Google docs https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker + repo https://github.com/google-ai-edge/mediapipe (Apache-2.0, 37,717★) |
| MANO (parametric hand model) | **16 joints** (wrist + 3 per finger) driving a 778-vert mesh; 21 keypoints incl. 5 fingertips for kinematics | Model, not a tracker — the *representation* hand trackers fit into | SEARCH-VERIFIED (multiple sources agree: 16 joints, 48 pose params) |
| SMPL-H / SMPL-X | **15 finger joints per hand** (52 total joints body+hands) | Full-body model with MANO hands | SEARCH-VERIFIED |
| Plask (V1 engine) | Full hand + finger capture (joint count not published) | Video AI, V1 only — **V2 has no hand capture** | SEARCH-VERIFIED (https://www.aiwizard.ai/plask: "Hand animation can be switched on to capture fingers in V1"; "Hand and finger tracking only works with the V1 extraction model") |
| DeepMotion Animate 3D | Hand tracking (joint count not published), +0.5 credit/s | Video AI, face+hand optional add-ons | SEARCH-VERIFIED (own docs via skill file; free = personal/non-commercial) |
| Rokoko Vision | **NO finger tracking** (body only; fingers need Smartgloves hardware) | Video AI | FETCH-VERIFIED by AI-mocap lane (rokoko.com) |
| Rokoko Smartgloves II | **39 DOF output pose per hand** (45 with Coil Pro); 7 sensors/glove, 250 Hz IMU, 83.33 Hz output, wrist accuracy 0.47 mm at fingertip distance | IMU + EMF sensor fusion, no cameras | SEARCH-VERIFIED — store https://store.rokoko.com/products/smartgloves-ii + datasheet https://sdk.rokoko.com/datasheets/Smartgloves_II_Technical_Specifications_v1.0.0_External.pdf; **$1,995** — hardware, methods only, no purchase |
| Manus Meta Gloves Prime IMU / Metagloves Pro | **16 IMU sensors/glove** (per-phalanx + metacarpal abduction); Metagloves Pro **25-DOF anatomical hand, EMF, mm-level, drift-free** | IMU / EMF data gloves | SEARCH-VERIFIED — https://mocaponline.com/blogs/mocap-news/mocap-gloves-finger-tracking-guide; **~$4,500+/pair** (Metagloves Pro €4,500) — hardware, methods only, no purchase |

### What is the top FREE hand-accuracy standard?

**MediaPipe Hand Landmarker — 21 landmarks per hand, Apache-2.0, on-device, already in the PP codebase (PRs #70–87 used MediaPipe).** It is the only free source that gives *dense, per-finger, per-frame* hand data with a published topology (4 landmarks per finger incl. tip) and a licence that allows shipping. Its limits, stated plainly: it is a per-frame 2D→3D regressor, so its raw output has exactly the stage-0 jitter this report diagnoses (worst on fast finger motion and self-occlusion — e.g. a fist, or fingers curled into a cheek, which is precisely our hook beat); it gives *positions*, not joint rotations, so a solve step (positions → MANO/SMPL-H joint angles → target rig) is required; and its depth (z) is the weakest axis. The fix for its jitter is the same pipeline as the body: confidence-gated repair → One Euro on quaternions → prior (HMP/SmoothNet) → plant/IK. **No free video system beats it on density today; the paid/cloud systems (Plask V1, DeepMotion) match it at best and hide their joint counts.**

The hardware gloves are the accuracy ceiling (Smartgloves II 39 DOF @ 83 Hz, 0.47 mm wrist accuracy; Manus 25 DOF EMF, mm-level, drift-free) — but they are $1,995–$4,500+ hardware, so per program law they are **methods reference only**: what they teach us is the *density target* (≥15 finger joints/hand, per-phalanx tracking, metacarpal abduction/spread) and the *sampling target* (≥83 Hz output), not a purchase.

---

## 4. RANKED TABLE — cleanup / hand-tracking candidates

Rank is by: free + pullable today, then measured jitter reduction, then hand density. A source enters the ranked list only as FETCH-VERIFIED with a licence verdict. Everything else is listed below the line with its exact status.

| Rank | Candidate | What it does | Licence | Pullability | Evidence |
|---|---|---|---|---|---|
| **1** | **One Euro filter (Casiez et al. 2012) — our own implementation in `cleanup_pipeline.py` / `filters.py`** | Adaptive low-pass; the shipped default. Our bake-off winner on ankles/knees; head jerk −80% | Public algorithm (paper); our code, no licence gate | **FETCH-VERIFIED** — already in repo; paper at https://3dvar.com/Casiez20121.pdf | INTERNAL-MEASURED bake-off + SEARCH-VERIFIED paper |
| **2** | **MediaPipe Hand Landmarker (21 pts/hand) + Pose** | Top FREE hand-accuracy standard; dense finger data where we currently have zero; already in PP (PRs #70–87) | **Apache-2.0** | **FETCH-VERIFIED** — https://github.com/google-ai-edge/mediapipe (37,717★); docs https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker | Repo page fetched this run |
| **3** | **SmoothNet (ECCV 2022)** | Learned temporal-only de-jitter; accel 5–19× down (e.g. 33.19→4.17), MPJPE also improves; CPU inference; window 32 | **Apache-2.0** | **FETCH-VERIFIED** — https://github.com/cure-lab/SmoothNet (429★); checkpoints Drive-gated (not verified downloadable) | Repo page fetched this run |
| **4** | **Savitzky–Golay (`scipy.signal.savgol_filter`) + smoothing spline** | Zero-phase offline smoothing; second opinion in the bake-off; spline = measured negative result, keep available | **BSD (SciPy)** | **FETCH-VERIFIED** — SciPy docs https://docs.scipy.org/doc/scipy-1.14.0/reference/generated/scipy.signal.savgol_filter.html; already in repo `filters.py` | Docs fetched via search; code already in repo |
| **5** | **GVHMR (SIGGRAPH Asia 2024)** | Re-track world-grounded (gravity-view) instead of polishing noise; jitter 3.8→1.9, foot slide 7.5→1.9 vs WHAM on RICH; GPU (Kaggle/Colab) | **Licence UNRESOLVED** (GitHub NOASSERTION; LICENSE file unclassified) | **NOT-RANKABLE** for shipping — research/re-track use only until licence confirmed | SEARCH-VERIFIED paper + licence status |
| **6** | **Rokoko Studio cleanup filters (smoothing, Locomotion, Treadmill, knee-pop, foot lock)** | In-app cleanup for Rokoko Vision clips: foot-lock keys, hip lock, knee-pop smoothing; free Starter includes clean-up filters | Proprietary (Rokoko); free-tier output commercial-usable per FAQ (AI-mocap lane) | **SEARCH-VERIFIED** — https://www.rokoko.com/pricing + support docs; needs account + login → **LOGIN-GATED** for the actual run | Pricing/support pages via search; account required |
| **7** | **Cascadeur AutoPhysics + unbaking** | Physics-corrects keyframes (CoM/ballistics, timing intact); unbakes mocap to editable keys; finger AutoPosing | Proprietary (Nekki); free = `.casc` only, **non-commercial** | **NOT shippable free** — first shippable tier Indie $96/yr; methods reference + paid-gated pass | SEARCH-VERIFIED this run; FETCH-VERIFIED by AI-mocap lane (cascadeur.com/plans) |

### Below the ranked list — methods, hardware, or unverified (do NOT rank, do NOT present as pullable)

| Item | Status | Exact reason |
|---|---|---|
| HuMoR (ICCV 2021) | **NOT-RANKABLE** | Method verified (Stanford project page, SEARCH-VERIFIED); code exists on author profile (563★) but the repo path tried returned **HTTP 404** (`github.com/davisrempe/HuMoR`) and **licence unverified** — exact URL + licence must be confirmed by a build lane before any pull |
| HMP hand motion prior (WACV) | **NOT-RANKABLE** | Method verified from the paper (SEARCH-VERIFIED); code URL https://hmp.is.tue.mpg.de **not fetched in this run**; licence unknown |
| WHAM (CVPR 2024) | **NOT-RANKABLE for shipping** | Paper + method SEARCH-VERIFIED; "code available for research purposes" — **research-only per MPI**, not a shippable licence |
| Plask hand capture (V1) | **SEARCH-VERIFIED, LOGIN-GATED** | Hand/finger capture exists but **V1 engine only** (V2 has none); needs account; free tier commercial scope gated per ToS (AI-mocap lane §7) — use as a capture source via the AI-mocap lane's Spec B, not as a cleanup tool |
| DeepMotion hand tracking | **SEARCH-VERIFIED, LOGIN-GATED** | Hand tracking +0.5 credit/s, with motion smoothing + foot lock + hand-to-ground contact in-app; free = **personal/non-commercial only** — practice/polish until a paid month is approved |
| Rokoko Smartgloves II | **Methods only** | 39 DOF/hand, 250 Hz IMU, 0.47 mm wrist accuracy (SEARCH-VERIFIED, own datasheet) — **$1,995 hardware**, no purchase per program law; the density/sampling target, not a buy |
| Manus gloves (Prime IMU / Metagloves Pro) | **Methods only** | 16 IMU/glove, 25-DOF EMF, mm-level drift-free (SEARCH-VERIFIED) — **~$4,500+/pair hardware**, no purchase; the per-phalanx + abduction density target |
| Kalman filter | **Not ranked** | Textbook predictor–corrector; not separately verified in this run; our pipeline is offline/baked where One Euro + SmoothNet cover the need — a build lane wanting it must verify an implementation (e.g. `filterpy`, BSD) first |
| Move.ai hand/finger tracking | **NOT-RANKABLE** | Per AI-mocap lane §7: pricing 404s, free tier ~0 credits — do not wire until its browser checks land |

### Living-log fold-in (what + source + licence + status + gap — for REALISM-STACK.md)

- **One Euro quaternion filtering** — what: adaptive low-pass on joint quaternions, shipped default in repo cleanup stack. Source: Casiez et al. CHI 2012 + `mocap-PROOF.md` bake-off. Licence: public algorithm. Status: runs, −77…−84% jerk measured. Gap: never run on a shipped clip (LAFAN1 ran zero filtering); no gate enforces it.
- **Pop repair before filtering** — what: confidence/visibility-gated detection + Hermite interpolation of wrist/arm teleports (65 frames / 7 clusters in hook run 3). Source: `HOOK-FIX-REPORT.md`. Licence: our code. Status: proven once, bespoke per clip. Gap: not a reusable stage — the template→final arm conversion that *caused* the pops is lost/unfixed; repair is per-clip surgery, not a pipeline stage.
- **SmoothNet de-jitter** — what: temporal-only learned refinement, accel 5–19× down. Source: https://github.com/cure-lab/SmoothNet. Licence: Apache-2.0. Status: adapter in repo cleanup stack, NOT YET RUN. Gap: pretrained checkpoints Drive-gated (download unverified); needs a GPU/CPU run + bake-off vs One Euro on our own clips.
- **MediaPipe Hands 21-pt** — what: top free hand standard, 4 landmarks/finger. Source: https://github.com/google-ai-edge/mediapipe. Licence: Apache-2.0. Status: in PP already (PRs #70–87) for body/face; hands never wired into mocap. Gap: positions→joint-angles solve unwritten; no finger bones driven in any shipped clip (0 finger joints today).
- **GVHMR / WHAM re-track** — what: world-grounded re-tracking instead of polishing noise. Source: zju3dv/GVHMR; wham.is.tue.mpg.de. Licence: GVHMR unresolved (NOASSERTION); WHAM research-only. Status: adapters in repo, NOT YET RUN. Gap: licence blocks shipping; GPU stage only.
- **Cascadeur AutoPhysics** — what: physics-corrects keyframes, unbakes mocap to editable keys. Source: cascadeur.com. Licence: free non-commercial, `.casc` only. Status: methods reference; Bannon already uses it for cleanup. Gap: first shippable tier Indie $96/yr; does not de-jitter tracker noise.
- **Retarget AMP defect** — what: upstream `retarget_inject.py` AMP amplifies small swings 1.3–1.6× and invents 68 procedural secondary channels incl. sin-phase finger curl. Source: `wiring-lafan1/README.md`. Licence: our repo tool. Status: fixed in-lane (no-AMP + primary-only, 0.000 deviation). Gap: upstream tool still carries AMP — any lane reusing it unmodified re-injects the defect; needs the no-AMP configuration made the default, not a per-lane patch.

---

## 5. #1 RECOMMENDED PIPELINE — capture → filter → plant → IK → retarget → bake → gate

**Principle:** repair pops *before* filtering (a filter lets pops through); filter orientations as quaternions (never Euler components); re-track instead of polishing when a clip is bad enough; retarget with AMP off and primary channels only; gate every clip with numbers before it ships. Adri is proof case #1; the same pipeline then runs on every model unchanged.

| Stage | Tool / method | Concrete choice | Why (evidence) |
|---|---|---|---|
| **0. Capture** | Rokoko Vision (#1 per AI-mocap lane) for body; **MediaPipe Hand Landmarker for hands, same take, same camera** | Shoot performer video once; run Vision for body, MediaPipe Hands (21 pts/hand) for fingers in parallel; record per-joint confidence with every frame | Vision has no finger tracking (its own docs concede it); MediaPipe is the only free dense hand source (Apache-2.0, FETCH-VERIFIED). Single-camera depth ambiguity stays — log it, don't pretend it away. Plask V1 is the fallback hand source (LOGIN-GATED, free-tier commercial scope gated); DeepMotion hand is practice-only (non-commercial free tier) |
| **1. Detect + repair pops** | Confidence/visibility-gated repair — **build ourselves** (own-build, in original code) | Flag frames where \|Δwrist\| > 25 mm/frame or tracker confidence < threshold; bridge ≤12-frame holes with C1 Hermite splines matched to boundary velocity (repo `gapfill.py` already does this); holes >12 frames go to diffusion inbetweening (BAMDI-class adapter) or re-track, never invented silently; re-orthonormalise bases (Gram–Schmidt) after repair | Hook run 3 proved the method (65 frames / 7 clusters, p95 47.90 → 18.27 mm). One Euro lets pops through by design. The 12-frame limit is the repo stack's own measured rule (a 34-frame hole was REFUSED, not invented — `mocap-PROOF.md`) |
| **2. Filter** | **One Euro on quaternions** (repo `filters.py`, shipped default) | Per-joint tuning: slow joints (head/spine/pelvis) low minCutoff; fast joints (wrists, fingers) higher beta so fast motion doesn't lag; fingers get their own gentler pass (their motion is small-amplitude — over-filtering eats it, same failure as the ankle-lift retention 0.26 in the proof) | Our bake-off winner (ankles 104/61 vs SavGol 144/85; head 87k vs 109k filter-only). Quaternion filtering measured best; component-wise filtering made head jerk *worse* (+28% under the naive metric) |
| **3. Learned de-jitter (optional, measured)** | **SmoothNet** (Apache-2.0) as a second stage, bake-off vs One Euro alone | Run on the same clip; keep whichever wins on jerk RMS + HF ratio + amplitude retention; CPU-feasible | Accel 5–19× down in its paper (e.g. 33.19→4.17); plug-and-play after any estimator; already an adapter in the repo stack. Checkpoints Drive-gated — verify download first |
| **4. Re-track bad clips (not polish)** | **GVHMR** (GPU, Kaggle/Colab) when a clip's confidence holes are long or its jitter survives stages 1–3 | Re-track the video world-grounded instead of filtering harder; WHAM as the alternate reference design for contact-aware trajectory refinement | Fixes jitter at the source (gravity-view coordinates; jitter 3.8→1.9 vs WHAM). Licence unresolved/research-only — re-tracked clips stay in the research lane until the licence is confirmed; do not ship from this stage yet |
| **5. Plant + IK** | **Contact-aware foot lock + hand plant** (repo `footlock.py`, extended to hands — own-build) | Detect plant frames from contact/velocity; pin planted feet (and planted hands — e.g. palm on cheek, hand on floor) with 3-frame ramps; solve the arm chain with two-bone IK to the planted wrist so the elbow doesn't swim; verify with foot/hand skate metric | Foot lock is WHAM-style contact refinement applied post-hoc; our proof shows the lock's value is for solves that don't already lock (raw tracker skates 10–50 cm/s). The hook beat is a *hand plant* (fingertip on cheek) — the same machinery as a foot plant, applied to the hand. This stage does not exist for hands yet — it must be built |
| **6. Retarget** | **Repo `retarget_inject.py` with AMP disabled + primary channels only** (`retarget_inject_noamp.py` + `strip_secondary.py` as the configuration of record) | Never run the upstream tool unmodified; map 20/20 ORDER bones; strip procedural secondaries (twist/finger/toe incl. sin-phase finger curl); drive finger bones from the MediaPipe solve (MANO 16-joint or SMPL-H 15-joint-per-hand mapping), never from procedural curl | Measured: AMP on = neck 1.6×, chest 1.4×; AMP off = 0.000 deviation. Secondaries stripped = pure retargeted mocap per REAL-SOURCE-ONLY |
| **7. Bake** | Blender 5.2.4 → GLB with animation (existing toolchain) | Bake the cleaned, retargeted clip; keep FBX/BVH as the repo source clip; drive root at **foot-derived** speeds, not source root speeds | In-place retarget drops root translation; wrong drive speed = foot slide that reads as jitter |
| **8. Gate** | **`jitter_metrics.py` + `measure_glb.py` on every clip, before/after numbers, amplitude guard** | Gate thresholds from the stack's own proof bands: cleaned clip foot skate ≤0.035/0.047 m/s (raw tracker 0.10–0.50); jerk RMS + HF ratio (>6 Hz) reported per joint; amplitude retention (p5–p95) ≥0.90 for root/body, with ankle/hand-lift retention reported separately (the proof's 0.26 lift retention is the known over-smoothing tripwire); wrist-jump p95 reported (hook bar: ≤~18 mm); **own-eyes video vs source** — a metric pass never replaces looking | "A cleanup that can't show its numbers didn't happen" (repo stack README). The LAFAN1 lane proved the gate works: it measured first, ran zero filtering because the numbers didn't warrant it, and caught the AMP defect by measurement |

### What is free/open and pullable TODAY

- **Pullable now:** One Euro (public algorithm, in repo); MediaPipe Hands/Pose (Apache-2.0, FETCH-VERIFIED); SmoothNet (Apache-2.0, FETCH-VERIFIED, checkpoints Drive-gated); SciPy Savitzky–Golay (BSD, in repo); Rokoko Vision + Studio free tier (commercial-usable output, LOGIN-GATED — account needed); LAFAN1 (CC BY-NC-ND, internal proof only — already pulled).
- **Methods reference / paid-gated:** Cascadeur AutoPhysics (free non-commercial, `.casc` only; Indie $96/yr to ship); Plask V1 hands + DeepMotion hands (LOGIN-GATED, free-tier commercial scope gated/non-commercial); Rokoko Smartgloves II + Manus gloves (hardware $1,995–$4,500+, methods only — the density/sampling target).
- **Must be built ourselves (own-build, original code):**
  1. **Pop detection + repair as a reusable pipeline stage** (hook run 3 proved it once, bespoke; make it a stage with the 25 mm/frame + confidence thresholds and the ≤12-frame Hermite rule).
  2. **MediaPipe Hands → joint-angle solve** (21 positions → MANO 16-joint / SMPL-H angles → target rig finger bones), including the wrist-to-hand handoff (body wrist from Pose/Vision, fingers from Hands, one consistent hand frame).
  3. **Hand planting + arm IK** (extend `footlock.py`'s contact logic to hands; two-bone arm IK to a planted wrist).
  4. **Cleanup input adapter for BVH/GLB** (the stack takes body-solve JSON only — LAFAN1 clips couldn't even enter it).
  5. **Retarget default = no-AMP + primary-only** (make the fixed configuration the default so no lane can re-inject AMP or procedural finger curl by reusing the upstream tool).
  6. **Fix or replace the lost template→final arm conversion** (the actual cause of the wrist teleports — repairing its output per clip is surgery on a symptom; the conversion itself is the defect to kill).

### What this pipeline does NOT do (stated limits)

- It does not fix a bad performance — if the performer flails, no filter makes it clean.
- One Euro + SmoothNet cannot recover a finger that was never visible — occluded fingers stay a prior's guess (HuMoR/HMP) or a re-shoot.
- GVHMR/WHAM re-tracking is GPU + licence-limited; it is the quality ceiling for bad clips, not the daily path.
- Hand planting only works where contact is real (palm on cheek, hand on floor) — a free-floating hand has nothing to plant against, and IK without a target is just the filter again.

---

## 6. ANSWERS TO THE KEY QUESTIONS

**(a) Root cause of OUR jitter, stage by stage:** capture noise (worst at hands/arms — small, fast, occluded; Adri waddle raw head jerk 444,452, knee R 44% low-confidence frames) → conversion pops (wrist teleports 50–100 mm/frame, 65 frames / 7 clusters, from the lost template→final arm conversion, NOT tracking) → retarget amplification (AMP 1.3–1.6× + 68 invented procedural channels incl. sin-phase finger curl when the upstream tool runs unmodified) → no cleanup gate (LAFAN1 shipped with ZERO filtering because the numbers didn't warrant it — correct for that clip, but there is no gate that would have caught a dirty one).

**(b) The concrete cleanup+retarget pipeline that fixes it:** §5 above — detect+repair pops (Hermite ≤12f, Gram–Schmidt) → One Euro on quaternions (per-joint tuning; fingers gentler) → SmoothNet bake-off → re-track with GVHMR only for clips that survive dirty → foot lock + hand plant + arm IK → retarget AMP-off + primary-only with MediaPipe-driven fingers → bake GLB → gate on jitter_metrics + own-eyes video. Each stage's tool is named in the table.

**(c) Free/open and pullable TODAY vs must-build:** pullable — One Euro, MediaPipe Hands/Pose (Apache-2.0), SmoothNet (Apache-2.0), SciPy SavGol (BSD), Rokoko Vision free tier (LOGIN-GATED). Must-build — pop-repair stage, Hands→joint-angle solve, hand plant + arm IK, BVH/GLB cleanup adapter, no-AMP retarget default, and killing the lost arm conversion that causes the teleports. Methods-only — Cascadeur AutoPhysics, Smartgloves II, Manus gloves, HuMoR/HMP (licence/URL unverified), WHAM (research-only), GVHMR (licence unresolved).

---

## 7. VERIFY LOG (this run)

- FETCH-VERIFIED: https://github.com/cure-lab/SmoothNet (Apache-2.0, 429★, 37 commits, commit c03e93e8a14f55b9aa087dced2751a7a5e2d50b0, crawled 2026-11-16 16:19 UTC); https://github.com/google-ai-edge/mediapipe (Apache-2.0, 37,717★, commit 5e4020b58bfff07fae0b67d5479adc6992c1cb60, crawled 2026-11-16 16:20 UTC).
- SEARCH-VERIFIED (page text seen): One Euro paper https://3dvar.com/Casiez20121.pdf; One Euro explainer https://www.animforgesystems.com/blog/one-euro-filter.html; SciPy savgol https://docs.scipy.org/doc/scipy-1.14.0/reference/generated/scipy.signal.savgol_filter.html; SmoothNet paper https://arxiv.org/abs/2112.13715; HuMoR project https://geometry.stanford.edu/projects/humor/; HMP paper (Google storage PDF, link in §2); WHAM paper https://openaccess.thecvf.com/content/CVPR2024/papers/Shin_WHAM_Reconstructing_World-grounded_Humans_with_Accurate_3D_Motion_CVPR_2024_paper.pdf; GVHMR paper https://borowiecki.dev/pdf/2409.06662 + licence status https://hysenlabs.com/projects/zju3dv-gvhmr (NOASSERTION); Vicon jitter causes https://www.vicon.com/resources/blog/what-causes-jittery-skeletons-in-real-time-motion-capture/; MDPI markerless review https://mdpi-res.com/d_attachment/information/information-17-01006/article_deploy/information-17-01006.pdf; Cascadeur AutoPhysics https://aisotools.com/blog/cascadeur-review-2026; MediaPipe Hand Landmarker docs https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker; Plask V1 hands https://www.aiwizard.ai/plask + https://www.mimem.ai/alternatives/plask; DeepMotion hand/face/foot-lock https://creati.ai/ai-tools/wan-animate/alternatives/wan-animate-vs-deepmotion-animate-3d-comprehensive-feature-performance-comparison/; Rokoko Studio filters https://www.rokoko.com/pricing; Smartgloves II https://store.rokoko.com/products/smartgloves-ii + datasheet https://sdk.rokoko.com/datasheets/Smartgloves_II_Technical_Specifications_v1.0.0_External.pdf; Manus gloves https://mocaponline.com/blogs/mocap-news/mocap-gloves-finger-tracking-guide.
- UNVERIFIED (exact error): `github.com/davisrempe/HuMoR` → **HTTP 404** (browser.open, 2026-11-16) — HuMoR repo URL + licence unconfirmed; code existence confirmed only via the author's GitHub profile page (https://github.com/davrempe). HMP code URL https://hmp.is.tue.mpg.de not fetched. SmoothNet pretrained checkpoints on Google Drive — download not verified (Drive-gated). Kalman filter implementation not verified (not ranked).
- INTERNAL-MEASURED (files read this run): `wiring-lafan1/README.md` + `CHECKPOINT.md` (AMP 1.3–1.6×, 68 secondaries, foot skate 0.035–0.068 m/s, zero filtering, gait FFT identical); `HOOK-FIX-REPORT.md` (wrist jumps 50–100 mm/frame, 65 frames / 7 clusters, p95 47.90 → 18.27 mm); `main-ref/mocap-PROOF.md` (One Euro −77…−84% jerk, bake-off numbers, 12-frame Hermite limit, 44% low-confidence knee R, ankle-lift retention 0.26/0.56); `main-ref/mocap-cleanup-README.md` (10-pick stack, pipeline order, licences); `lane-ai-mocap-report.md` (Rokoko #1 / Plask #2 / DeepMotion #3, Cascadeur/Move.ai status — not re-derived).
- BROWSER-GATED (for the parent, not this lane): Rokoko Vision/Studio account + free-tier run; Plask V1 hand-capture confirmation + live ToS commercial scope; DeepMotion pricing table ($ amounts, JS-rendered); SmoothNet checkpoint Drive download; HuMoR repo URL + licence confirmation.

## 8. NEXT STEPS FOR THE BUILD LANE (not this lane — research only, no repo writes made)

1. Make the no-AMP + primary-only retarget the default (own-build item 5) before any new clip is retargeted — one unmodified upstream run re-injects 1.6× neck amplification + invented finger curl.
2. Build the pop-repair stage + BVH/GLB cleanup adapter (own-build items 1, 4) so every clip passes through gap-repair → One Euro → measure, with numbers before/after.
3. Wire MediaPipe Hands alongside the body tracker on the next Adri take (own-build item 2) — first clip with real finger joints; compare its hand density (21 pts) against the current zero.
4. Run SmoothNet on a real dirty clip and bake it off against One Euro alone (checkpoints Drive-gated — verify download first).
5. Confirm HuMoR repo URL + licence and GVHMR licence before either is pulled; until then they stay methods-only.
6. Prove with a FRESH proof video (new fix only — never re-render an existing film) of Adri: same take, before/after the gated pipeline, wrist-jump p95 + jerk + own-eyes verdict.
