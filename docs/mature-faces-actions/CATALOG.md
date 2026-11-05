# Mature faces-and-actions mocap catalog

Staged only. Nothing pushed, no live file touched, no Blender render run.
Plain system-level technical language. Adult consensual framing. No erotica.

## How to read this catalog

- **FACS** = Facial Action Coding System code (the muscle action).
- **ARKit 52** = the Apple ARKit blendshape name our driver vocabulary uses
  (see `~/workspace/face-tongue-wiring/ark52.json`).
- **TRACKED** = real data already exists in a CSV in our library
  (a blendshape channel, a pose track, or a hand track with a real peak).
- **AUTHORABLE** = a model control exists (bone or morph) so the action can be
  driven, but no tracked source clip exists yet in our library.
- **OWED** = no tracked source AND no usable control on most models.
  Never faked, never filled from another action.
- **Models shorthand** (verified from `~/workspace/face-tongue-wiring/mappings/`):
  - FULL = Qhala (48 mapped / 4 candidate / 0 unmapped), Adri (47/4/1),
    Kiriko original full rig (47/4/1), Daldri (42/9/1), Kasumi (42/9/1),
    Pond rebuilt boots file (43/8/1).
  - LIMITED = Jessy (10 mapped / 21 candidate / 21 unmapped, morph face,
    zero tongue bones), Rahkasa (12/28/12, zero tongue bones, zero brow
    bones, zero nose bones), Madelyn (9/11/32, tongue chain only + single
    Mouth bone, zero morphs in measured files).
  - "Candidate" means a region control exists but its deformation for that
    ARKit action is unverified — it is NOT a verified drive until a
    deformation test proves it.

## Tracker limits that shape this whole catalog (measured, 2026-11-04)

Checked the blendshape CSVs of videos 143, 147, 149, 151, 156, 157, 158,
162, 168, 170 and all 30 backfill full-face videos (003–127 range):

- **No tongue column in any CSV.** MediaPipe's face tracker returns 52
  categories, but tongue is not among the values our `.task` model outputs.
  Probe of all 457 frames of video 143, and a library-version upgrade test
  (1.2.0 → 1.2.2), both confirmed the limit is the model file, not the
  library version. Tongue motion visible in a video is NOT in its CSV.
  Tongue must come from a different official face model (to test) or an
  authored layer, labelled as such, never written into a CSV as if tracked.
- **cheekPuff = 0.0 in every video checked** (40/40). The column exists,
  the value never moves. Same for **noseSneer (0.0)** and **cheekSquint
  (0.0)**. These three channels are dead in our current tracker output.
  Any entry that depends on them is OWED as a tracked item, even when the
  action is plainly visible in the video frames.
- **eyeBlink, eyeSquint, eyeLook, brow, mouth, jaw channels all move**
  and peak above 0.8 in several videos. Those entries are genuinely
  TRACKED.

## (a) FACE — single actions

### F1. Cheek suck / cheek hollow — OWED
- FACS: AU35 (cheek suck, buccinator). The opposite of AU34 cheek puff:
  cheeks draw inward, hollowing, rather than inflating outward.
  This is the action in Jay's question — the technical term is
  **cheek suck (AU35, buccinator suction / cheek hollow)**.
- ARKit: NO direct channel. cheekPuff is the outward action only; there
  is no negative-cheekPuff channel in the 52. A hollow must be driven as
  an inward cheek-bone/morph move, not as cheekPuff with a minus sign
  (unverified — do not assume the morph inverts cleanly).
- Tracker: NOTHING. cheekPuff reads 0.0 in all 40 videos checked, and no
  mesh-derived hollow measurement exists yet.
- Models: Qhala has a cheekPuff candidate (cheek_forward_master,
  unverified, and it is the puff direction). Adri, Kiriko, Daldri,
  Kasumi, Pond: cheekPuff unmapped. Jessy, Rahkasa, Madelyn: unmapped.
- Status: **OWED** — needs a mesh-based hollow measurement (478-landmark
  cheek depth) or a new cheek control, then a deformation test.

### F2. Cheek puff — OWED
- FACS: AU34 (cheek puff, air held in cheeks).
- ARKit: cheekPuff.
- Tracker: column exists, value 0.0 in all 40 videos checked. OWED tracked.
- Models: Qhala candidate only (unverified). All other 8 models unmapped.
- Status: **OWED** (Qhala candidate only, deformation unproven).

### F3. Lip pucker — TRACKED
- FACS: AU18 (lip pucker, orbicularis oris).
- ARKit: mouthPucker.
- Tracker: peaks 0.96–1.00 in videos 143, 156, 158, 162, 168, 170, 022,
  039, 043, 050, 125. Best: 143 (0.98 @f442), 168 (0.98 @f35).
- Models: FULL all drive it; Jessy via morphs (candidate); Rahkasa
  candidate; Madelyn unmapped.
- Status: **TRACKED**.

### F4. Lip funnel — TRACKED
- FACS: AU22 (lip funnel, lips pushed forward and open).
- ARKit: mouthFunnel.
- Tracker: 143 (0.76 @f44), 156 (0.79 @f703), 162 (0.74 @f252), 157
  (0.68 @f280). Weaker than pucker but real.
- Models: FULL mapped; Adri/Kiriko/Daldri/Kasumi/Pond via funnel
  candidates (unverified deformation); Jessy candidate; Rahkasa
  candidate; Madelyn unmapped.
- Status: **TRACKED** (deformation test still owed on candidate models).

### F5. Lip suck / lip press-roll — TRACKED
- FACS: AU28 (lip suck, lips drawn inward over teeth).
- ARKit: nearest = mouthRollLower / mouthRollUpper + mouthPressLeft/Right
  (approximation — no exact AU28 channel; label it as such).
- Tracker: 151 is the reference — mouthRollLower 0.87 @f116,
  mouthRollUpper 0.69 @f122, mouthPress 0.73/0.65. Elsewhere press peaks
  are low (0.02–0.23), so 151 carries this entry.
- Models: FULL mapped (roll/press); Jessy unmapped for roll/press;
  Rahkasa candidate; Madelyn unmapped.
- Status: **TRACKED** (via 151; approximation labelled).

### F6. Jaw drop — TRACKED
- FACS: AU26 (jaw drop, lips parted, jaw lowered).
- ARKit: jawOpen (small-to-mid range).
- Tracker: 143 (0.87 @f367), 168 (0.91 @f332), 170 (0.77 @f327),
  050 (0.86), 125 (0.87), 022 (0.82).
- Models: FULL mapped; Jessy via Mouth Open morphs; Rahkasa candidate;
  Madelyn candidate (jawOpen).
- Status: **TRACKED**.

### F7. Jaw stretch (wide open) — TRACKED
- FACS: AU27 (mouth stretch, jaw dropped to maximum).
- ARKit: jawOpen (high range) + mouthStretchLeft/Right.
- Tracker: 143 jawOpen 0.87 + stretch 0.95; 168 jawOpen 0.91; 162
  jawOpen 0.76. The wide-open frames are the same peaks as F6 at the
  top of the range — F6 and F7 are one channel read at two intensities.
- Models: same as F6.
- Status: **TRACKED**.

### F8. Tongue out — AUTHORABLE
- FACS: AU19 (tongue show / tongue protrusion).
- ARKit: tongueOut (exactly one tongue value in the 52).
- Tracker: NONE. No tongue column in any CSV, even for videos where the
  tongue is plainly visible (143, 147, 158, 162, 168 from ~f257).
- Models: Qhala tongue00–14 (94 bones, best chain), Adri 18 bones,
  Kiriko original 19 unique, Daldri 13 + 3 metarig, Kasumi 15, Pond 17,
  Madelyn 20 bones (but no lip/jaw bones to pair with it). Jessy: zero
  tongue bones, morph candidates Longue / Longue :3 unverified.
  Rahkasa: zero tongue bones AND zero tongue morphs — OWED on Rahkasa.
- Rule (proven in the Qhala face proof): tongueOut reads on camera only
  with a parted jaw/lips at the same time; tongue direction is local +Y
  forward per model (verify per model — the first Qhala probe drove it
  backward into the throat).
- Status: **AUTHORABLE** (7/9 models; Rahkasa OWED; Jessy unverified).

### F9. Tongue bulge (tongue pressing inside the cheek/lip) — AUTHORABLE
- FACS: AU36 (tongue bulge — tongue pushed against cheek or lip,
  visible as a bulge without leaving the mouth).
- ARKit: NO channel. tongueOut is out-vs-not only; it cannot express
  a bulge.
- Tracker: none (no tongue data at all).
- Models: any model with a tongue chain can approximate it by moving
  the tongue tip sideways against the cheek/lip (Qhala, Adri, Kiriko,
  Daldri, Kasumi, Pond, Madelyn). Deformation unverified everywhere.
- Status: **AUTHORABLE** (deformation test owed; Rahkasa OWED).

### F10. Lip bite — AUTHORABLE
- FACS: AU32 (lip bite, teeth on lip).
- ARKit: nearest = mouthPress + mouthRollLower (approximation).
- Tracker: no dedicated bite clip; press/roll channels move in 151
  but a bite is not isolated there.
- Models: FULL via press/roll and jaw; Jessy/Madelyn unmapped for
  press/roll.
- Status: **AUTHORABLE** (approximation labelled; dedicated clip OWED).

### F11. Eye roll up — TRACKED
- FACS: eye movement, upper-lid/iris up (no single AU number; paired
  with AU5 upper-lid raise in the ahegao combo).
- ARKit: eyeLookUpLeft / eyeLookUpRight.
- Tracker: 168 (0.84 @f179, and sustained from ~f257 with jaw open),
  170 (0.38 @f250 — eyes rolled fully up in frame checks, channel
  under-reads vs the visible roll), 022 (0.98), 056 (0.98), 092 (0.98),
  050 (0.73), 125 (0.80). Note the 170 gap: the channel can under-read
  a full visible roll, so frame checks still matter.
- Models: FULL mapped; Jessy via eye bones (gaze); Rahkasa via eye
  bones (candidate for look); Madelyn unmapped for look channels
  (eye bones exist, look mapping unlisted — verify).
- Status: **TRACKED**.

### F12. Blink / eye squeeze — TRACKED
- FACS: AU45 (blink), AU43 (eye closure), AU7 (lid tightener).
- ARKit: eyeBlinkLeft/Right, eyeSquintLeft/Right.
- Tracker: blink peaks 0.55–0.93 in every face video checked
  (143: 0.80; 156: 0.90; 168: 0.84; 022: 0.92; 100: 0.93).
  Squint peaks 0.5–0.81 (168: 0.81; 158: 0.78).
- Models: FULL mapped; Jessy candidate (blink/squint morphs);
  Rahkasa candidate (squint, no blink bone listed); Madelyn UNMAPPED
  for blink/squint — OWED on Madelyn.
- Status: **TRACKED** (per the 2026-11-04 blink rule, game blink timing
  must come from these measured blink episodes, not invented timing).
  Half-lid/dazed variants sit under C5.

### F13. Eye wide — TRACKED (weak)
- FACS: AU5 (upper lid raise, eyes widened).
- ARKit: eyeWideLeft/Right.
- Tracker: present but weaker than other eye channels — 162 (0.72
  @f285 right), 143 (0.25), 168 (0.20), 170 (0.11). The channel moves;
  do not over-claim its range.
- Models: FULL mapped; Jessy candidate; Rahkasa candidate; Madelyn
  unmapped.
- Status: **TRACKED (weak channel)**.

### F14. Brow raise, inner + outer — TRACKED
- FACS: AU1 (inner brow raise) + AU2 (outer brow raise).
- ARKit: browInnerUp, browOuterUpLeft/Right.
- Tracker: near saturation in many videos — 143 (0.99), 147 (0.91
  inner, held), 156 (1.00), 157 (0.99), 162 (0.99), 022 (0.99), 117
  (1.00). This is the most saturated channel family in the library.
- Models: FULL mapped; Daldri/Kasumi via brow candidates; Jessy
  browInnerUp UNMAPPED (outer candidates only); Rahkasa brow bones
  NONE — OWED on Rahkasa; Madelyn brow candidates.
- Status: **TRACKED**.

### F15. Brow lower — TRACKED (rare)
- FACS: AU4 (brow lowerer, frown brows).
- ARKit: browDownLeft/Right.
- Tracker: real but rare — 168 (0.42/0.54), 157 (0.57/0.42), 143
  (0.01), 147 (0.01). Most clips sit near zero; 168/157 carry it.
- Models: FULL mapped; Jessy candidate (browDown); Rahkasa NONE —
  OWED on Rahkasa; Madelyn candidate.
- Status: **TRACKED (rare — 168/157 only)**.

### F16. Nose wrinkle — OWED
- FACS: AU9 (nose wrinkler, levator labii).
- ARKit: noseSneerLeft/Right.
- Tracker: 0.0 in all 40 videos checked (one 0.03 blip in 056).
  Dead channel in our tracker output.
- Models: Pond noseSneer candidates only (unverified). All other
  8 models unmapped (Rahkasa/Madelyn/Jessy: no nose bones at all).
- Status: **OWED** (Pond candidate only, deformation unproven).

### F17. Cheek raise — OWED
- FACS: AU6 (cheek raiser, orbicularis oculi — the smile-flush /
  cheek-lift action).
- ARKit: cheekSquintLeft/Right (nearest; AU6 has no exact ARKit
  channel — label the approximation).
- Tracker: 0.0 in all 40 videos checked. Dead channel.
- Models: Qhala/Adri/Kiriko/Daldri/Kasumi/Pond have cheek-region
  bones that could approximate it (unverified); Jessy/Madelyn
  cheekSquint UNMAPPED.
- Status: **OWED** (approximation route exists on FULL models only,
  deformation unproven).

### F18. Lips part — TRACKED
- FACS: AU25 (lips part, mouth slightly open, teeth may show).
- ARKit: no direct channel — read as jawOpen low-range with
  mouthClose near 0.
- Tracker: low-range jawOpen is present in every face video (147
  jawOpen max only 0.05 — a held closed-pout clip — vs 143's 0.87).
  The part-vs-closed distinction is readable from jawOpen +
  mouthClose together.
- Models: same as F6.
- Status: **TRACKED** (derived read, not a direct channel).

### F19. Smile / grin — TRACKED
- FACS: AU12 (lip corner puller) + AU6 for a full grin.
- ARKit: mouthSmileLeft/Right.
- Tracker: 143 (0.95 @f174), 156 (0.96), 158 (0.97 @f21),
  022 (0.99), 050 (0.98), 100 (0.96).
- Models: FULL mapped; Jessy candidate; Rahkasa candidate; Madelyn
  candidate.
- Status: **TRACKED**.

### F20. Frown — TRACKED
- FACS: AU15 (lip corner depressor).
- ARKit: mouthFrownLeft/Right.
- Tracker: 157 is the reference (0.85/0.83 @f442, mask clip, end
  frames); 143 (0.45/0.47); elsewhere low. Real but clip-thin.
- Models: FULL mapped; Jessy candidate; Rahkasa candidate; Madelyn
  candidate.
- Status: **TRACKED (thin — 157 carries it)**.

## (a) FACE — combos

### C1. Ahegao-style combo — AUTHORABLE
- Recipe (2026-11-03, as specified): tongueOut + eyeLookUp + jawOpen
  + brow relaxed (brow channels low, not raised).
- Tracker: eyeLookUp + jawOpen ARE tracked (168 from ~f257 is the
  reference: jawOpen 0.91 @f332, eyeLookUp 0.84 @f179, tongue visibly
  out in frames but NOT in any CSV). The combo as a whole cannot be
  called TRACKED because its defining element (tongue) has no data.
- Models: any model with tongue chain + eye look + jaw (FULL models;
  Madelyn tongue without jaw is partial; Rahkasa OWED — no tongue).
- Status: **AUTHORABLE** (eye/jaw parts tracked, tongue part authored,
  labelled per part — never present the combo as fully tracked).

### C2. Pout — TRACKED
- Recipe: mouthPucker held + browInnerUp raised + jawOpen near closed.
- Tracker: 147 is the textbook clip (pucker 0.77 sustained, browInnerUp
  0.91, jawOpen max 0.05 — mouth mostly closed in the pout). 151 late
  frames (pucker 0.94) and 143 end frames (pucker 0.98 @f442) second it.
- Models: FULL; Jessy candidate; Rahkasa candidate; Madelyn partial
  (pucker unmapped).
- Status: **TRACKED**.

### C3. Grin / laugh — TRACKED
- Recipe: mouthSmile high + jawOpen mid/high + eyeSquint + brow raise.
- Tracker: 170 (smile 0.69, jawOpen 0.77, squint 0.67, browOuter 0.87,
  laughing in frame checks), 143 (smile 0.95, jawOpen 0.87),
  022 (smile 0.99, jawOpen 0.82).
- Models: FULL; Jessy candidate; Rahkasa candidate (squint only);
  Madelyn partial (squint unmapped).
- Status: **TRACKED**.

### C4. Gaze-up (eyes up, mouth slack) — TRACKED
- Recipe: eyeLookUp high + jawOpen low/mid + brow neutral-to-raised.
- Tracker: 168 (eyeLookUp 0.84, jawOpen 0.91 in the sustained section),
  022 (eyeLookUp 0.98), 151 (eyeLookUp 0.62 @f70).
- Models: FULL; Jessy via eye bones; Rahkasa eye candidate; Madelyn
  look mapping to verify.
- Status: **TRACKED** (eye+jaw parts; tongue NOT part of this combo).

### C5. Dazed / half-lidded — AUTHORABLE
- Recipe: eyeSquint mid + eyeLookUp partial + jawOpen slack + slow
  blink rate. No single clip isolates a held half-lid state; squint
  and blink channels move in many clips but the held dazed state is
  not a tracked segment anywhere.
- Models: FULL via squint/blink/look/jaw; Jessy candidate;
  Rahkasa squint candidate; Madelyn squint/blink UNMAPPED — OWED there.
- Status: **AUTHORABLE** (composite; dedicated held clip OWED).

## (b) HEAD / BODY actions that pair with faces

Each lists which tracker channels capture it and which do not.

### B1. Rhythmic head bob / nod — TRACKED
- Channels: pose head landmarks (nose/eyes/ears) + face-mesh head
  orientation. In face close-ups the head moves read through the mesh
  and the pose head points; in full-body clips through pose.
- Evidence: 143 head tilting side to side throughout (mesh 457/457);
  talking clips 149/157 carry nod/bob in head motion. No clip isolates
  a clean rhythmic bob cycle — the motion exists inside talking clips.
- Face does NOT capture it: blendshapes carry no head-rotation
  channel; do not read bob out of brow/mouth channels.
- Models: all models with a head/neck bone chain (all FULL + LIMITED
  except Madelyn's single-control head — verify).
- Status: **TRACKED (inside talking clips; clean isolated cycle OWED)**.

### B2. Head tilt back — AUTHORABLE
- Channels: pose head pitch (nose vs ears) in full-body clips;
  face-mesh orientation in close-ups. No verified tilt-back segment
  exists in the checked reports — 143 tilts side to side, not back.
- Models: all with neck/head bones.
- Status: **AUTHORABLE** (pose channel exists; dedicated clip OWED).

### B3. Arching (back arch) — TRACKED
- Channels: pose spine/hip/shoulder landmarks + body-params
  (torso lean read from pose; note the known formula artefact: raw
  torso_lean_deg near ±178 in some reports is a wrap artefact, NOT
  a lean — never use it as an arch parameter).
- Evidence: video 135 (arching range-of-motion clip, from the
  131–142 batch notes); 152 bent-over-to-standing gym sequence
  (pose 207/210) carries arch-adjacent motion.
- Models: all rigged models (spine chain).
- Status: **TRACKED (135; arch + face pairing clip OWED)**.

### B4. Hip sway / grind — TRACKED
- Channels: pose hip/knee/ankle landmarks + body-params (hip width,
  sway proxies). Face channels do NOT capture it.
- Evidence: 152 gym rear-view hip sway/bounce f70–209 (pose 207/210);
  151 mirror posing with hip sway + pout (pose 160/160, hands
  160/160); 333 bedroom hip sway; 153 living-room dance hip sway;
  161 patio posing + short walk toward camera.
- Models: all rigged models (hip/spine chain).
- Status: **TRACKED**.

### B5. Kneeling posture — TRACKED
- Channels: pose (knees low, hips low, ankles) + body-params.
- Evidence: 169 kneeling hip-mobility stretch (face 0 — body-only
  clip); 142 kneeling hip-mobility stretch. Face channels do not
  apply (face not frontal in these).
- Models: all rigged models (leg chains).
- Status: **TRACKED (body-only; kneeling + face pairing OWED)**.

### B6. Hand placement (hands near face / hair / body) — TRACKED
- Channels: hands 2×21 landmarks. NOT face channels.
- Evidence: 151 hands 160/160 (phone + free arm); 143 hands only
  6/457 (brief touches at face/hair); 158 hand at hair edge every
  frame check; 162 hand at side of head early frames.
- Limit: in face close-ups hands are mostly OUT of frame — absence
  is framing, not a tracking failure. Do not fill gaps.
- Models: all models with hand/finger bones (FULL rigs; Jessy hand
  bones via rig — verify per model before driving).
- Status: **TRACKED**.

## Counts

- Total entries: **31** (20 face singles + 5 face combos + 6 head/body).
- **TRACKED: 21** — F3, F4, F5, F6, F7, F11, F12, F13, F14, F15, F18,
  F19, F20, C2, C3, C4, B1, B3, B4, B5, B6.
- **AUTHORABLE: 6** — F8, F9, F10, B2, C1, C5.
- **OWED: 4** — F1 (cheek suck), F2 (cheek puff), F16 (nose wrinkle),
  F17 (cheek raise).
- The OWED four share one root cause: the tracker channels they need
  (cheekPuff, noseSneer, cheekSquint) read 0.0 in every video checked,
  and no mesh-derived measurement for them exists yet. Fixing the
  tracker/model side (different official face model, or a 478-mesh
  cheek/nose measurement) clears all four at once — that is the single
  highest-leverage fix in this catalog.
- Model gaps that stay OWED regardless of tracker: tongue on Rahkasa
  (no bones, no morphs), brow on Rahkasa (no brow bones), blink/squint
  on Madelyn (unmapped), pucker on Madelyn (unmapped).

## What "mocap" means per entry (never blur these)

- A blendshape CSV row is tracked data. A bone rotation authored in
  Blender is authored data. A combo that mixes both is labelled per
  part. Nothing authored is ever written into a CSV as if tracked.
- A visible action in video frames is NOT tracked data until a channel
  measures it. Tongue in 168's frames, cheek hollow in any frame, and
  nose wrinkle in any frame are all currently visible-but-untracked.
