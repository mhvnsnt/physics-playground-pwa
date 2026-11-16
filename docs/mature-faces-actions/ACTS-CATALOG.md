# Acts catalog — sex faces/looks, solo acts, penetrative acts, oral activities

Staged only. Nothing pushed, no live file touched, no Blender render run.
Adult consensual framing, system-level technical language only. No erotica,
no graphic sexual detail beyond the technical names needed to define a
trackable motion (posture, timing, muscle/face channel).

## Relationship to the sibling catalog

`CATALOG.md` (same folder) already covers 31 entries: 20 face singles,
5 face combos, 6 head/body actions, with measured channel maxima from the
library. This file EXTENDS it and does not repeat it:

- Section (a) extends the face catalog with gaze directions, look
  variants, brow states, tongue variants, and combos with intensity
  and decay. Where an entry already exists in `CATALOG.md`, it is
  referenced (e.g. "extends F8") instead of re-defined.
- Sections (b), (c), (d) are new: solo acts, penetrative acts
  (two-person, system level only), and oral activities (fill/hold/
  release language, including the lemon example in full).
- Model shorthand is the same as `CATALOG.md`: FULL = Qhala (48 mapped /
  4 candidate / 0 unmapped), Adri (47/4/1), Kiriko original full rig
  (47/4/1), Daldri (42/9/1), Kasumi (42/9/1), Pond rebuilt boots file
  (43/8/1); LIMITED = Jessy (10/21/21, morph face, zero tongue bones),
  Rahkasa (12/28/12, zero tongue bones, zero brow bones, zero nose
  bones), Madelyn (9/11/32, tongue chain only + single Mouth bone,
  zero morphs in measured files). Source: `~/workspace/face-tongue-wiring/mappings/SUMMARY.md`.
- Status words mean the same as there: TRACKED = real channel data in
  a library CSV; AUTHORABLE = a model control exists but no tracked
  source segment exists yet; OWED = no tracked source AND no usable
  control/channel (or no dedicated clip at all for body entries).
  Nothing authored is ever written into a CSV as if tracked. A visible
  action in video frames is NOT tracked data until a channel measures it.
- Tracker limits carried over from `CATALOG.md` (measured 2026-11-04):
  no tongue column in any CSV; cheekPuff, noseSneer, cheekSquint read
  0.0 in every video checked; eyeBlink, eyeSquint, eyeLook, brow,
  mouth, jaw channels move and peak above 0.8 in several videos.
  Pose is single-subject (num_poses=1); face is single-subject
  (num_faces=1); hands are 2x21 landmarks.

## Intensity and decay (applies to every combo in this file)

Every combo entry carries an intensity envelope, not a single value:

- **Attack** (0 -> peak, typically 0.2-1.0 s for a reaction, slower for a
  build), **hold** (peak sustained), **decay** (peak -> neutral, the
  tail that makes a face read as real rather than snapping off).
- Intensity is 0-1 on the driver scale (the 2026-11-02 spectrum allows
  1.0-2.0 anime exaggeration only on selected sculpted keys with
  per-model clipping tests — never as a default).
- A combo is labelled per part: e.g. "eye/jaw TRACKED, tongue
  AUTHORABLE" — never "combo TRACKED" when any part lacks data.
- Decay matters most for the post-peak entries (K2, K4): a face that
  snaps from peak to neutral in one frame reads as a glitch, not a
  reaction. Decay of 0.5-2.0 s is the starting range to verify
  against real clips, not a measured constant.

## (a) Sex faces / looks — extension

### G1. Gaze to the side (look left / look right) — AUTHORABLE
- Channels: eyeLookLeft / eyeLookRight (ARKit 52; no FACS number — eye
  movement, paired with lid state).
- Tracker: channels EXIST in the 52-category output, but no side-gaze
  maxima were measured in the sibling audit (it measured lookUp only).
  Do not claim a peak until the backfill-pool maxima are computed for
  these two channels. That computation costs zero new footage and is
  in the top-10 list below.
- Models: FULL mapped for look channels; Jessy via eye bones (gaze);
  Rahkasa eye candidate; Madelyn look mapping to verify.
- Status: **AUTHORABLE** (channel exists; measured segment OWED).

### G2. Gaze down (look down, lids lowered) — AUTHORABLE
- Channels: eyeLookDownLeft/Right + eyeBlink partial (lids lowered,
  not closed) + brow neutral-to-lowered.
- Tracker: channel exists; no down-gaze maxima measured yet — same
  zero-footage computation as G1.
- Models: same as G1.
- Status: **AUTHORABLE** (measured segment OWED).

### G3. Gaze crossed (eyes turned inward) — AUTHORABLE
- Channels: eyeLookInLeft / eyeLookInRight (ARKit inward-gaze pair).
- Tracker: channel exists; no crossed-gaze segment measured anywhere.
  A crossed look is also easy to misread from a 2D tracker when the
  head is turned — frame-check any candidate segment before using it.
- Models: FULL mapped for look channels; LIMITED models via eye bones
  where gaze mapping exists (Jessy), otherwise unverified.
- Status: **AUTHORABLE** (verified segment OWED; frame-check required).

### G4. Half-lidded / dazed hold — AUTHORABLE (extends C5)
- Recipe: eyeSquint mid (0.3-0.6) + eyeLookUp partial + jawOpen slack
  (0.1-0.3) + slow blink rate (longer inter-blink intervals than the
  measured baseline from the blink work) + brow relaxed.
- Tracker: squint/blink/look/jaw channels all move, but no HELD
  half-lid segment is isolated in any checked report (sibling C5).
- Intensity/decay: this is a HOLD state, not a peak — it is entered
  slowly (attack 1-2 s) and decays slowly back to neutral or into a
  blink. A half-lid that appears in one frame is a blink, not a hold.
- Models: FULL via squint/blink/look/jaw; Jessy candidate; Rahkasa
  squint candidate; Madelyn squint/blink UNMAPPED — OWED there.
- Status: **AUTHORABLE** (dedicated held clip OWED).

### G5. Flushed cheek raise — OWED (extends F17)
- FACS: AU6 (cheek raiser, orbicularis oculi). ARKit nearest:
  cheekSquintLeft/Right (approximation, labelled).
- Tracker: cheekSquint reads 0.0 in every video checked — dead channel.
  The flush/raise itself is visible in smiling/laughing frames (e.g.
  170) but unmeasured.
- Fix route (same as sibling F1/F2/F16/F17): a 478-mesh cheek-height
  measurement validated against DISFA AU6 intensity curves (see
  `SOURCES-ACTS.md`), or a different official face model. More clips
  alone do not fix this.
- Models: FULL models have cheek-region bones that could approximate
  it (deformation unverified); Jessy/Madelyn cheekSquint UNMAPPED.
- Status: **OWED**.

### G6. Lip part, held — TRACKED (extends F18)
- FACS: AU25 (lips part). Read as jawOpen low-range with mouthClose
  near 0 (no direct ARKit channel).
- Tracker: low-range jawOpen present in every face video; 147's
  closed-pout (jawOpen max 0.05) is the closed end of the scale.
- Models: same as jaw entries (FULL; Jessy via Mouth Open morphs;
  Rahkasa candidate; Madelyn candidate).
- Status: **TRACKED** (derived read, not a direct channel).

### G7. Lip bite, isolated — AUTHORABLE (extends F10)
- FACS: AU32 (lip bite). ARKit nearest: mouthPress + mouthRollLower
  (approximation, labelled).
- Tracker: press/roll move in 151, but no isolated bite segment is
  verified in any report. A bite also needs a teeth-on-lip frame
  check — the channels alone cannot confirm teeth contact.
- Models: FULL via press/roll and jaw; Jessy/Madelyn unmapped for
  press/roll.
- Status: **AUTHORABLE** (dedicated clip OWED; frame-check required).

### G8. Lip suck, sustained — TRACKED (extends F5)
- FACS: AU28 (lip suck). ARKit nearest: mouthRollLower/Upper +
  mouthPressLeft/Right (approximation, labelled).
- Tracker: 151 is the reference — rollLower 0.87 @f116, rollUpper
  0.69 @f122, press 0.73/0.65. Sustained-hold reading: 151's roll
  stays high across its late frames, so a sustained variant is
  readable there; a longer hold (5+ s) is still OWED as a segment.
- Models: FULL mapped (roll/press); Jessy unmapped for roll/press;
  Rahkasa candidate; Madelyn unmapped.
- Status: **TRACKED** (via 151; approximation labelled).

### G9. Tongue out, tip only — AUTHORABLE (extends F8)
- FACS: AU19 (tongue show), tip protrusion only, lips parted.
- ARKit: tongueOut (out-vs-not only — it cannot distinguish tip-only
  from flat-out; the variant is a bone-pose difference, not a
  channel difference).
- Tracker: none (no tongue column anywhere).
- Models: any tongue chain (Qhala tongue00-14 best; Adri 18; Kiriko
  original 19 unique; Daldri 13+3; Kasumi 15; Pond 17; Madelyn 20
  without lip/jaw pairing — partial). Jessy morph candidates
  unverified. Rahkasa OWED (no tongue bones, no tongue morphs).
- Rule (proven in the Qhala face proof): reads on camera only with
  parted jaw/lips; tongue direction local +Y forward, verify per model.
- Status: **AUTHORABLE**.

### G10. Tongue out, flat / extended — AUTHORABLE (extends F8)
- Same channels and tracker limit as G9. Difference is purely in the
  bone pose: full tongue extension forward, jaw open wider
  (jawOpen mid/high, TRACKED channel) so the extension reads.
- Reference frames (visible only): 168 from ~f257, sustained
  open-mouth section. Tongue data: NONE.
- Models: same as G9.
- Status: **AUTHORABLE**.

### G11. Tongue curled / inside-mouth — AUTHORABLE (extends F9)
- FACS: AU36 (tongue bulge) family — tongue curled or pressed inside
  the mouth without leaving it.
- ARKit: NO channel. Bone-pose approximation only (tongue tip
  sideways/curled against cheek or lip).
- Closest visible moment: 158 @f149 (tongue curled inside mouth) —
  visible, unmeasured.
- Models: same as G9; deformation unverified everywhere.
- Status: **AUTHORABLE** (deformation test owed; Rahkasa OWED).

### G12. Eye roll, slow — TRACKED (extends F11)
- Channels: eyeLookUpLeft/Right + eyeWide (lid raise as the eye turns
  up) + brow state per clip.
- Tracker: 168 (lookUp 0.84 @f179, sustained section from ~f257),
  022/056/092 (0.98 in the backfill pool). A slow roll reads as a
  ramp in lookUp over 0.5-1.5 s, distinct from the snap variant (G13).
- Caveat (sibling): 170's channel under-reads a visible full roll
  (0.38 vs frames) — frame-check slow-roll candidates.
- Models: FULL mapped; Jessy via eye bones; Rahkasa eye candidate;
  Madelyn look mapping to verify.
- Status: **TRACKED**.

### G13. Eye roll, sustained / snapped — TRACKED (extends F11)
- Same channels as G12. Sustained = lookUp held high for 1+ s with
  jaw open (168 ~f257+ is the reference: lookUp + jawOpen 0.91
  @f332, tongue visible-but-untracked alongside). Snapped = lookUp
  jumping to peak in under ~0.3 s — no verified snap segment is
  isolated in the checked reports; the sustained form is the tracked
  one, the snap timing is AUTHORABLE.
- Models: same as G12.
- Status: **TRACKED (sustained); snap timing AUTHORABLE**.

### G14. Brow raised, pleading / open — TRACKED (extends F14)
- FACS: AU1+2 (inner + outer brow raise). ARKit: browInnerUp,
  browOuterUpLeft/Right.
- Tracker: the most saturated channel family in the library — 156
  (1.00), 143/157/162 (0.99), 147 held (0.91).
- Models: FULL mapped; Daldri/Kasumi via brow candidates; Jessy
  browInnerUp UNMAPPED (outer candidates only); Rahkasa brow bones
  NONE — OWED on Rahkasa; Madelyn brow candidates.
- Status: **TRACKED**.

### G15. Brow lowered / furrowed — TRACKED, rare (extends F15)
- FACS: AU4 (brow lowerer). ARKit: browDownLeft/Right.
- Tracker: real but rare — 168 (0.42/0.54), 157 (0.57/0.42); most
  clips sit near zero.
- Models: FULL mapped; Jessy candidate; Rahkasa NONE — OWED on
  Rahkasa; Madelyn candidate.
- Status: **TRACKED (rare — 168/157 only)**.

### G16. Brow relaxed / slack — AUTHORABLE
- Definition: brow channels near zero WHILE jaw is open and eyes are
  up or half-lidded — i.e. the brow is deliberately NOT raised. It
  is a negative state (absence of AU1/2/4), so it is read from the
  brow channels staying low during a peak elsewhere, not from a
  brow channel of its own.
- Tracker: brow-low-during-peak segments exist inside 168's
  sustained section, but the "relaxed" reading must be checked
  frame by frame — 168 also carries browDown peaks 0.42/0.54, so
  "relaxed" cannot be assumed for the whole section (sibling C1
  caveat, repeated here because it bites twice).
- Models: any model with brow controls (FULL; Daldri/Kasumi
  candidates; Jessy outer only; Rahkasa OWED — no brow bones at all,
  so "relaxed" vs "lowered" is indistinguishable there).
- Status: **AUTHORABLE** (verified relaxed-during-peak segment OWED).

### K1. Pleasure-build combo (ramp) — AUTHORABLE
- Recipe: browInnerUp rising + eyeLookUp rising + jawOpen rising
  from closed toward mid + mouthSmile or pucker per clip + blink
  rate slowing as intensity rises. Intensity envelope: attack
  2-5 s (the build), hold at peak, then K2.
- Tracker: every channel in the recipe except tongue is TRACKED in
  isolation (143, 156, 168), but no single clip is verified as a
  clean build ramp from neutral to peak — the channels peak in
  different clips. A build assembled from mixed clips is authored,
  labelled as such.
- Models: FULL; LIMITED per-channel (Jessy browInnerUp unmapped,
  Madelyn look/blink unmapped — their builds are partial).
- Status: **AUTHORABLE** (clean single-clip build ramp OWED).

### K2. Peak + decay combo (release tail) — AUTHORABLE
- Recipe: all channels at peak (eyeLookUp high, jawOpen high,
  brow per clip, squint/blink state per clip) then decay over
  0.5-2.0 s back toward neutral, with blink rate recovering first
  and jaw closing last (order to verify against a real peak clip —
  stated as a starting hypothesis, not a measured constant).
- Tracker: peak frames exist (168 @f332 jawOpen 0.91; 143 @f367
  0.87); a verified peak-to-neutral decay TAIL in one continuous
  clip is not isolated in the checked reports.
- Models: same as K1.
- Status: **AUTHORABLE** (decay tail segment OWED).

### K3. Teasing look — AUTHORABLE
- Recipe: gaze to the side (G1) + mouthSmile one-sided or pucker
  held + browInnerUp raised + head tilt (B1 family, side tilt).
  Intensity low-mid (0.3-0.6), held, no peak.
- Tracker: smile/pucker/brow parts TRACKED (143, 147, 151, 156);
  side-gaze part AUTHORABLE (G1 measurement owed); the four-part
  combination in one clip is not verified.
- Models: FULL; Jessy browInnerUp unmapped (partial); Rahkasa eye
  candidate + smile candidate (partial).
- Status: **AUTHORABLE**.

### K4. Dazed-after combo (post-peak tail) — AUTHORABLE
- Recipe: G4 half-lidded hold + jaw slack + gaze unfocused (look
  channels mid, drifting) + slow blink recovery. Intensity decays
  from peak (K2) into this hold, then to neutral. This is the tail
  after K2, not a standalone peak.
- Tracker: no verified post-peak dazed tail in any checked report.
- Models: same as G4 (Madelyn squint/blink unmapped — OWED there).
- Status: **AUTHORABLE** (dedicated tail clip OWED).

## (b) Solo acts — body-pose + hand entries

Definition used here: a solo act is a single subject performing a
rhythmic, self-directed act, tracked as body pose + hands + face
together. Nothing in this section describes anatomy in explicit
detail; the trackable quantities are posture, rhythm (cycle rate
from hip-centre or hand oscillation), hand placement (hand landmarks
relative to torso landmarks), head state, and face pairing.

### S1. Solo act, seated — OWED (dedicated clip)
- Posture: seated, hips low, knees bent/apart per clip, torso upright
  to reclined. Pose channels: hip/knee/ankle + shoulder/hip centres.
- Rhythm: cyclic hip-centre or torso oscillation; cycle rate is
  read from the hip-centre y/x time series (peak-to-peak timing),
  never from a single frame.
- Hand placement: hand landmarks relative to torso landmarks, as a
  timing signal (when the hand moves, the rhythm phase changes).
  Occlusion warning: a hand resting against the torso occludes
  torso landmarks and can drop the hand track — expect hand gaps
  exactly where the act is most active. Gaps are framing/occlusion,
  never filled.
- Head/face pairing: head tilt back (B2) + face combo (K1/K2) — the
  pairing is the point of the entry; a body-only solo clip without
  a face layer is half an entry.
- Library check: NO dedicated solo-act clip is verified in any
  checked report. Seated posing clips (145's seated subject, 179's
  seated woman) are posing, not acts — never presented as act
  coverage. Kneeling stretch clips (169, 142) are stretches, not acts.
- Models: all rigged models (hip/spine chain + hand/finger bones;
  verify hand bones per model before driving).
- Status: **OWED** (dedicated clip; see clip spec in SOURCES-ACTS.md).

### S2. Solo act, reclined / lying — OWED (dedicated clip)
- Posture: reclined or lying, hips/knees per clip. Tracker note: the
  upright filter used in several reports does NOT apply here — a
  horizontal-adapted filter is required (as used for videos 132/135/
  142), and torso_lean_deg is NOT interpretable for a reclined
  subject (its formula returns ~±178 for a near-vertical shoulder-hip
  line in side view; for a reclined subject it is meaningless as a
  lean — use hip-centre travel and limb angles instead).
- Rhythm, hand placement, head/face pairing: same as S1.
- Library check: no reclined solo-act clip verified. 135/138/142 are
  stretch/range-of-motion clips, not acts.
- Models: same as S1.
- Status: **OWED**.

### S3. Solo act, kneeling — OWED (dedicated clip)
- Posture: kneeling (hips back toward heels or upright kneel),
  arms/hands per clip. Pose channels as S1; kneeling posture itself
  IS tracked in the library (169 kneeling hip-mobility stretch,
  pose 452/452; 142 kneeling stretch) — but those are stretches with
  face 0/452, not acts, and the face layer is missing.
- What is OWED here is the act + face pairing in kneeling, not the
  kneeling posture itself.
- Models: same as S1.
- Status: **OWED** (kneeling posture TRACKED; kneeling act + face OWED).

### S4. Hand-placement timing (cross-cutting) — AUTHORABLE
- Channels: hands 2x21 landmarks + pose wrist/elbow/shoulder.
  What is tracked is WHEN and WHERE hands move relative to the
  torso (phase timing), not what they touch — contact itself is
  never claimed from landmark proximity alone (2D proximity is not
  contact; a hand near a torso landmark in a 2D frame may be inches
  away in depth).
- Library check: hand tracks exist in posing clips (151: 160/160;
  183: 352/352 overhead reach; 145: 186/193) and in face close-ups
  hands are mostly out of frame (143: 6/457). Hand timing in a solo
  or two-person act context is not verified anywhere.
- Models: all models with hand/finger bones (verify per model).
- Status: **AUTHORABLE** (act-context hand timing OWED).

### S5. Head tilt back + face pairing (solo/two-person) — AUTHORABLE
- Channels: pose head pitch (nose vs ears) in full-body clips;
  face-mesh orientation in close-ups; face combo K1/K2 alongside.
- Library check: no verified tilt-back segment exists in the checked
  reports (sibling B2 — 143 tilts side to side, not back). The
  pairing (tilt back + peak face) is therefore OWED twice over.
- Models: all with neck/head bones.
- Status: **AUTHORABLE** (dedicated clip OWED).

### S6. Breathing rhythm (chest proxy) — OWED
- Channels: NONE direct. The proxy would be chest-scale change from
  the segmentation mask (mask width at chest height over time) or
  shoulder-raise oscillation from pose landmarks. Neither proxy is
  built or validated in this library; breathing rate must NOT be
  quoted from any existing CSV.
- Why it matters here: solo and two-person acts both carry a
  breathing-rate ramp (faster at peak, slower in decay) that sells
  the K1 -> K2 envelope. Until the proxy is built and validated
  against a clip with visible breathing, it stays OWED.
- Models: any model with a chest/spine chain could drive a
  breathing scale once the proxy exists.
- Status: **OWED** (proxy unbuilt, unvalidated).

## (c) Penetrative acts — two-person, system level only

System level means: relative posture of two bodies, rhythm/timing,
weight shift, and phase — never anatomical detail, never invented
contact, never filled-in occlusion. If a frame does not show a
quantity, that quantity is NOT VISIBLE for that frame.

### The two-person tracking rule (non-negotiable, from the library)

- The pose tracker is single-subject (num_poses=1) and the face
  tracker is single-subject (num_faces=1). A two-person clip yields
  ONE pose track and ONE face track: the lead subject only.
- Lead-subject-only is the rule UNLESS a clean per-person cut
  exists: if the clip cuts between subjects (segment-split rule:
  cuts = separate mocaps, labelled), each cut segment gets its own
  lead track. A continuous two-person shot never yields two clean
  person tracks from this tracker.
- Subject-switching is the hard failure mode, proven in the library:
  video 183 (three women, overhead reach) — the pose track switches
  subjects mid-clip (hip-centre x range 0.195-0.770) and must NOT be
  presented as one person's motion. Video 179 (two women) stays on
  one subject (hip-centre x median 0.86, Woman B standing) — but the
  second woman is simply NOT tracked. Video 145 (two women) stays on
  the foreground woman (hip-centre x 0.11-0.29, all 193 frames) with
  face only 3/193. Video 137 (two women dancing) — pose 182/182 lead
  only, face 0/182 (side profile, turned toward each other).
- Occlusion: in any two-person act, one body routinely occludes the
  other's landmarks. Occluded landmarks drop (visibility < 0.5) and
  are NOT interpolated across long gaps. A hip-centre track that
  jumps between two bodies is a switching artefact, not motion.
- Camera angle is destiny: a side view gives the cleanest rhythm
  (hip-centre travel along one axis); a front view gives the
  cleanest face layer but the worst depth separation between two
  bodies; a rear view gives posture but usually face 0. No single
  angle gives face + rhythm + separation at once — a usable act
  reference needs either two angles (separate clips) or an
  accepted face-less rhythm track plus a separate face clip.
- Contact timing as a timing signal: the ONLY contact-adjacent
  quantity this tracker can honestly produce is phase timing —
  when hip-centre oscillation peaks, when weight shifts, when a
  hand track starts/stops. Proximity of two landmark sets in a 2D
  frame is NOT contact, and contact is never written into a track
  from proximity. Any "contact timing" row in a future act track
  must be hand-keyed from frames and labelled HAND-KEYED, with the
  frame range cited.

### P1. Two-person act, facing posture — OWED
- Relative posture: two subjects facing each other, upright to
  reclined per clip. Trackable: lead subject's hip-centre rhythm
  (cycle rate, amplitude in normalised units — NOT anatomical
  units), weight shift (hip-centre travel), head state, face layer
  if the lead faces the camera.
- Library check: NO facing-posture penetrative clip verified. 137
  (two women facing each other dancing) is a dance, not an act —
  rhythm reference only, never act coverage. 145's two women never
  face each other in an act posture.
- Models: two rigged models in one scene (retarget per subject from
  the lead track only; the second subject's motion is OWED unless
  a per-person cut exists).
- Status: **OWED**.

### P2. Two-person act, rear posture — OWED
- Relative posture: one subject behind the other. Trackable: lead
  subject's hip-centre rhythm + weight shift; the rear subject's
  posture is usually the occluded one — expect landmark drops.
- Camera note: a rear view typically gives face 0 for both subjects
  (as in 152's rear-view gym clip, face 4/210). A rear-posture act
  reference therefore normally ships WITHOUT a face layer; the face
  must come from a separate frontal clip (K1/K2), labelled as a
  separate source.
- Library check: NO rear-posture penetrative clip verified.
- Models: same as P1.
- Status: **OWED**.

### P3. Two-person act, side posture — OWED
- Relative posture: both subjects in side profile to the camera.
  Trackable: cleanest rhythm axis (hip-centre travel along the
  frame's horizontal axis) + limb angles; face layer usually 0
  (side profile defeats the face tracker, as in 137: face 0/182).
- Library check: NO side-posture penetrative clip verified. 137 is
  the closest structural reference (side profile, two subjects,
  rhythm) and it is a dance.
- Models: same as P1.
- Status: **OWED**.

### P4. Weight-shift cycle (cross-cutting, any posture) — OWED
- Quantity: hip-centre travel over time (x and y series from the
  lead pose track) + shoulder-centre travel, read as a cycle:
  shift -> peak -> return. Cycle rate and amplitude (normalised
  units) are the deliverable; no anatomical units, no contact claim.
- Why it is its own entry: weight shift is the quantity that
  survives occlusion best (hip centre is the most robust landmark
  set) and it transfers across P1/P2/P3 and across solo acts (S1-S3).
  A clean weight-shift cycle from a two-person clip is reusable
  even when the face layer and the second subject are missing.
- Library check: weight-shift cycles exist in dance/posing clips
  (152 hip sway f70-209; 333 hip sway; 153 dance sway) but NOT in
  a verified two-person act clip.
- Models: any rigged model (hip/spine chain).
- Status: **OWED** (act-context cycle; dance-context cycles TRACKED
  but not act coverage).

### P5. Rhythm / phase timing (cross-cutting, any posture) — OWED
- Quantity: cycle rate (cycles per second from hip-centre or
  hand-track oscillation peaks), phase (which part of the cycle
  the clip is in at each frame), and phase changes (tempo shifts).
  Delivered as a timing track (frame -> phase 0-1), not as motion.
- Library check: rhythm timing exists for dance/posing (152, 333,
  153) but NOT for a verified act clip. Tempo-shift segments
  (slow -> fast) are OWED in every context.
- Models: timing track drives any rigged model's hip/spine cycle.
- Status: **OWED** (act-context timing).

### P6. Two-person handling method (not a motion entry) — METHOD
- This entry is a procedure, not a trackable motion, and is not
  counted in the motion totals below.
- Procedure for any future two-person clip: (1) split by cut first
  (segment-split rule — each cut is its own mocap, labelled with
  its subjects); (2) verify lead-subject stability by hip-centre x
  range (a range spanning the frame, as in 183, means switching —
  reject the track as single-subject motion and keep it only as a
  group layer); (3) record face coverage per segment (face 0
  segments ship without a face layer, never with a borrowed one);
  (4) hand-key any contact-timing rows from frames, labelled
  HAND-KEYED with frame ranges; (5) never average two subjects'
  measurements (the 171 two-part-compilation rule, applied to
  two-person clips generally).

## (d) Oral activities — fill / hold / release language

All oral entries share one mechanic: the mouth fills, holds, and
releases. The phases are the same whether the mouth holds lemons,
food, drink, or air — so mechanics transfer across variants without
needing an explicit source clip for every variant. What differs per
variant is which channels move and which are dead.

Object note (applies to O1-O3, O9): MediaPipe tracks people, not
objects. There is NO object track in any CSV. Object-fall timing
(when a lemon leaves the mouth, when it passes a frame line) must
be keyed from frames by hand and stored as a SEPARATE timing track
(frame -> event), never merged into a body CSV and never presented
as a body measurement.

### O1. Lemon fill — mouth filling with multiple lemons — AUTHORABLE
- Phases: jaw opens (jawOpen ramp, TRACKED channel), objects enter
  one by one (each entry = a hand-keyed event on the timing track),
  cheeks inflate (cheekPuff AU34 — DEAD channel, 0.0 everywhere)
  and jaw stays open (jawOpen high, TRACKED).
- Measurable now: jawOpen ramp + timing-track entry events.
  NOT measurable now: cheek inflation (dead channel) and object
  count in the mouth (no object track — count is hand-keyed from
  frames, labelled as such).
- Mesh proxy to build (not existing): cheek-bulge proxy from the
  478-mesh — cheek landmark spread (left-right cheek landmark
  distance) over time. Until it is built and validated, cheek
  inflation in O1 is AUTHORABLE via cheek-region bones (FULL models
  have cheek bones; deformation unverified) — never read from
  cheekPuff.
- Models: FULL via jaw + cheek bones; Jessy via Mouth Open morphs
  (cheek unmapped); Rahkasa via mouth bones (cheek bones exist,
  puff direction unverified); Madelyn jaw candidate only.
- Status: **AUTHORABLE** (jaw + timing tracked/keyed; cheek proxy OWED).

### O2. Lemon hold — mouth held full — AUTHORABLE
- Phases: jaw held open at a fixed angle (jawOpen plateau, TRACKED
  channel), lips sealed around the contents (mouthClose high +
  mouthPress, TRACKED channels in 151's range), cheeks held
  inflated (cheekPuff — DEAD; mesh proxy OWED as in O1), minimal
  head motion, breathing through the nose (no channel — see S6).
- Duration note: a hold is only a hold if it lasts 2+ s at a stable
  jawOpen plateau. Shorter plateaus are transitions, not holds.
- Models: same as O1.
- Status: **AUTHORABLE** (jaw/lip parts tracked; cheek proxy OWED).

### O3. Lemon release / drop — all lemons fall out — AUTHORABLE
- Phases: jaw drops (jawOpen jump to high, TRACKED channel; AU26/27
  family), lip seal releases (mouthClose -> 0, TRACKED), cheeks
  collapse (cheekPuff collapse — DEAD channel; mesh proxy OWED),
  objects fall (hand-keyed timing track: release frame, then one
  event per object passing a fixed frame line — the fall STAGGER
  between objects is the interesting timing quantity, not a body
  measurement), head may tilt forward (pose head pitch, TRACKED
  channel in full-body framing).
- The release is the highest-value phase in the whole oral group:
  it is the only phase where jaw, lips, cheeks, head, and object
  timing all change within a few frames, so it validates the
  fill/hold/release model in one segment.
- Models: same as O1.
- Status: **AUTHORABLE** (jaw/lip/head tracked; cheek proxy + object
  timing hand-keyed, labelled).

### O4. Sour-face bite reaction (lemon bite, try-not-to-react) — AUTHORABLE
- Recipe: nose wrinkle (AU9, noseSneer — DEAD channel) + eye
  squint (eyeSquint, TRACKED: 168 0.81, 158 0.78) + lip pucker
  (mouthPucker, TRACKED: up to 0.98) + jaw clench (AU31 — no direct
  ARKit channel; read as jawOpen near 0 with mouthPress high,
  TRACKED channels) + brow lower (browDown, TRACKED rare: 168/157)
  + head shake (pose head yaw oscillation, TRACKED channel in
  full-body framing).
- The "try not to react" variant adds a suppression layer: squint
  and pucker RISE while the subject holds the head still — the
  tension between rising face channels and still head is the
  readable signal, not any single channel.
- Tracker gap: nose wrinkle is the defining channel of a sour face
  and it is dead — a sour-face clip without a mesh nose measurement
  is AUTHORABLE for the nose part, TRACKED for squint/pucker/jaw.
- Models: FULL (nose part via Pond noseSneer candidates only,
  unverified; all other models nose unmapped); squint/pucker/jaw
  per sibling mappings.
- Status: **AUTHORABLE** (nose part OWED; squint/pucker/jaw TRACKED).

### O5. Chew cycle — AUTHORABLE
- Phases: jaw opens and closes rhythmically (jawOpen oscillation,
  TRACKED channel), lips sealed or parted per bite (mouthClose,
  TRACKED), cheeks moving with the bite (cheek region — dead
  channel / mesh proxy OWED).
- Tracker: jaw oscillation exists in talking clips, but no isolated
  chew cycle (regular, food-driven, 1-2 cycles/s) is verified in
  any checked report. Talking jaw motion is NOT chew data.
- Models: all with jaw control (FULL; Jessy Mouth Open morphs;
  Rahkasa jaw candidate; Madelyn jaw candidate).
- Status: **AUTHORABLE** (isolated chew segment OWED).

### O6. Suck through a straw / bottle — OWED (defining channel dead)
- Recipe: cheek suck sustained (AU35 — OWED, see sibling F1:
  no channel, no mesh measurement yet) + lip funnel/seal around
  the straw (mouthFunnel, TRACKED: 143 0.76, 156 0.79) + lip suck
  (AU28, TRACKED via 151 roll/press) + jaw near-closed (jawOpen
  low, TRACKED).
- Why OWED and not AUTHORABLE: the defining action IS the cheek
  suck. The funnel and lip parts are tracked, but without a cheek
  measurement the suck itself has no data — presenting this as
  AUTHORABLE would hide that its core is missing. Once the mesh
  cheek measurement exists (O1 proxy), this entry upgrades to
  AUTHORABLE.
- Models: funnel/lip parts per sibling mappings; cheek part OWED
  on all models (cheekPuff unmapped except Qhala candidate,
  unverified, and it is the puff direction).
- Status: **OWED**.

### O7. Blow (air out through pursed lips) — AUTHORABLE
- Recipe: cheek puff (AU34 — DEAD channel; mesh proxy OWED) +
  lip funnel (mouthFunnel, TRACKED) + jaw near-closed (jawOpen
  low, TRACKED) + head steady.
- This is the mirror of O6: O6 sucks in (AU35), O7 blows out
  (AU34). Both share the funnel + jaw parts; they differ only in
  the cheek direction, which is exactly the channel that is dead.
  Until the mesh cheek measurement exists, O6 and O7 are
  distinguishable only by their (hand-keyed) context label, not by
  any channel — say so plainly when presenting either.
- Models: funnel/jaw per sibling mappings; cheek part as O1.
- Status: **AUTHORABLE** (cheek part OWED; context-labelled).

### O8. Lick (tongue out, moving) — AUTHORABLE
- Recipe: tongue out (tongueOut — no channel, bone pose only) +
  tongue tip moving side to side / up-down (tongue bone chain
  animation, AUTHORABLE) + lips parted (jawOpen low-mid, TRACKED)
  + gaze toward the target (G1/G2, AUTHORABLE).
- Tracker: no tongue data in any form (see sibling F8). A lick
  clip gives reference FRAMES only.
- Models: tongue-chain models only (Qhala best; Adri; Kiriko
  original; Daldri; Kasumi; Pond; Madelyn partial without lip/jaw
  pairing). Jessy morph candidates unverified. Rahkasa OWED.
- Status: **AUTHORABLE**.

### O9. Multi-object mouth fill, general (any small objects) — AUTHORABLE
- Generalisation of O1-O3: the fill/hold/release phase model
  applies to any small round objects held in the mouth and dropped
  (lemons are Jay's example, not the only case). Phases, channels,
  gaps, and the separate hand-keyed object timing track are
  identical to O1-O3.
- Transfer rule: a validated O1-O3 timing model (jaw ramp +
  plateau + drop + object stagger) transfers to O9 without a new
  source clip per object type — but the transfer must be labelled
  as a transfer, and the first O9 variant actually mocapped should
  be the lemon one, since that is the clip Jay named.
- Models: same as O1.
- Status: **AUTHORABLE** (same gaps as O1-O3).

## Counts

| Group | Entries | TRACKED | AUTHORABLE | OWED | Notes |
|---|---|---|---|---|---|
| (a) Faces/looks extension | 20 (G1-G16 + K1-K4) | 6 (G6, G8, G12, G13, G14, G15) | 13 | 1 (G5) | G13 counts as TRACKED for sustained form; snap timing AUTHORABLE |
| (b) Solo acts | 6 (S1-S6) | 0 | 1 (S4) | 5 (S1, S2, S3, S5, S6) | Kneeling posture itself is TRACKED (169/142); the act + face pairing is OWED |
| (c) Penetrative acts | 6 (P1-P6) | 0 | 0 | 5 (P1-P5) | P6 is a METHOD entry, not a motion — excluded from motion totals |
| (d) Oral activities | 9 (O1-O9) | 0 | 8 | 1 (O6) | Oral TRACKED parts (jaw/lip/funnel) live inside AUTHORABLE entries; no oral entry is fully TRACKED because the cheek channel is dead |
| **Total motions** | **40** | **6** | **22** | **12** | Plus 1 method entry (P6). Combined with sibling CATALOG.md (31 entries: 21 TRACKED, 6 AUTHORABLE, 4 OWED), the full mature catalog is **71 entries: 27 TRACKED, 28 AUTHORABLE, 16 OWED** |

## What to mocap first — top 10 (most coverage, least new footage)

1. **Gaze-channel measurement pass on existing CSVs (zero new
   footage).** Compute eyeLookLeft/Right/Down/In/Out maxima across
   the 30 backfill full-face videos + named face videos. Upgrades
   G1/G2/G3 from AUTHORABLE toward TRACKED and feeds K3. Cost: one
   script run.
2. **Mesh cheek/nose measurement build (zero new footage).**
   Cheek-bulge proxy (cheek landmark spread) + nose-wrinkle proxy
   from the 478-mesh, validated against DISFA AU6/AU9 intensity
   curves (see SOURCES-ACTS.md). Unlocks F1/F2/F16/F17, G5, O1-O3
   cheek parts, O6, O7 — the single highest-leverage fix in the
   whole catalog, sibling + this file combined.
3. **Lemon fill/hold/release clip from Jay (one clip).** Covers
   O1, O2, O3, and validates O9's transfer model, plus gives the
   cheek proxy its first real test (fill = inflation, hold =
   plateau, release = collapse). Clip spec in SOURCES-ACTS.md.
4. **Held cheek-suck clip from Jay (one short clip).** Frontal,
   well-lit, 5+ s of sustained hollow. Gives the cheek proxy a
   negative-direction test (O1 tests inflation; this tests hollow)
   and is the only route to F1/G-suck coverage.
5. **Sustained tongue-out clip with parted jaw (one clip, or reuse
   168 ~f257+ frames as reference).** Tests the candidate official
   face model for a tongueOut column (sibling S4). If the model
   test fails, tongue stays AUTHORABLE and that failure is reported
   as a failed test, not retried silently.
6. **Solo-act clip from Jay, seated, frontal, face visible
   (one clip).** Covers S1 + S4 + S5 + K1/K2 pairing in one shoot.
   The face-visible requirement is the whole point — a body-only
   solo clip repeats the 169 mistake (pose 452/452, face 0/452).
7. **Two-person rhythm clip from Jay, side view, both subjects
   visible (one clip).** Covers P3 + P4 + P5 in one shoot. Side view
   is chosen because it gives the cleanest rhythm axis; accept
   that its face layer will be ~0 and pair it with a separate
   frontal face clip (K1/K2) rather than pretending one angle does
   everything.
8. **Kneeling + face pairing clip from Jay (one clip).** Covers
   S3's missing half (kneeling posture already TRACKED via 169/142;
   the act + face pairing is what is OWED) and S5 if the head tilts
   back.
9. **Lip-bite isolated clip from Jay (one short clip).** Covers G7
   (frame-checkable teeth-on-lip) and strengthens G8's sustained
   hold reading. Short: 5-10 s, frontal, well-lit.
10. **Head-tilt-back clip from Jay (can ride inside clip 6, 7, or
    8).** Covers S5/B2, the only head action with no verified
    segment anywhere. If it arrives inside another clip, it costs
    nothing extra — say so in its report rather than counting it
    as a separate shoot.

Honest limits attached to the whole top 10: items 1-2 need no new
footage but do need real work (a script run, a proxy build +
validation) — they are not free. Items 3-9 need Jay's clips, each
duplicate-checked by share code AND reel ID before download, via
the pinned route. Item 5's model test may fail. No item in this
list produces a two-person second-subject track — P6's
lead-subject-only rule survives all ten.
