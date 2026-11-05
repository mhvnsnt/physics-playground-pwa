# Sources for the acts catalog — where to actually find these

Companion to `ACTS-CATALOG.md`. Staged only. Nothing pushed, no live
file touched, no download run by this job.

Relationship to the sibling `SOURCES.md` (same folder): that file
already covers Jay-sent clips as the primary source, open/academic
face datasets S1-S4 (CK+, DISFA, BP4D-Spontaneous, MediaPipe candidate
face model), and rig-side packs S5-S7 (CMU, Quaternius, Mixamo). Those
entries are NOT repeated here — they are referenced by code (S1-S7).
This file adds only what the acts catalog needs: public social
trends, the library audit per acts group, the extra motion sources
for body rhythm, and the exact clip specs Jay should send for the gaps.

Rules that apply to every source below (same as sibling SOURCES.md):
no guessed URLs, no private-video bypass, no paywall/sign-in bypass,
no scraping, no porn-site downloads. A source is listed as available
only if it is public, freely accessible, and verified — otherwise it
is marked UNVERIFIED/OWED. The real download route stays Jay's: a clip
he sends goes through the pinned yt-dlp/FDown route with
duplicate-check by share code AND reel ID first. This job researches
and catalogs; it does not bulk-download.

## (i) Public social trends and challenges (trend described, no URLs)

No specific video URL is pasted anywhere in this section. Trend
names are search terms Jay can use to find a clip and send its exact
link; a trend's existence does not make any particular video
available, and no video is claimed until Jay sends its link and it
passes duplicate-check.

### T1. The lemon challenge family — VERIFIED as a trend
- What it is: a long-running TikTok/Facebook/Shorts trend family
  under names like #lemonchallenge and "try not to make a face":
  a person bites into a raw lemon (wedge, slice, or whole small
  lemon) and tries not to react. The reaction — squint, pucker,
  nose wrinkle, head shake — is the content. Verified by web search
  2026-11-04: multiple trend write-ups and challenge videos exist
  across TikTok, YouTube Shorts, and Facebook; the "try not to
  grimace" framing recurs across all of them.
- What it teaches for this catalog: O4 (sour-face bite reaction)
  directly — squint + pucker + jaw clench + brow lower + head
  shake, with the "try not to react" suppression layer (face
  channels rising while the head stays still).
- What it does NOT teach: the mouth-fill-and-drop variant. The
  challenge family as found is bite-and-react, not fill-and-drop.
- Limit: trend videos are usually frontal phone selfies — good
  for the face layer, poor for body rhythm. And every trend video
  still needs Jay's exact link; none is downloaded from a search
  result by this job.

### T2. Jay's mouth-fill-and-drop variant — OWED, pending Jay's link
- What Jay described: a bunch of lemons held in the mouth at once,
  then all let fall out. That is O1 (fill) -> O2 (hold) -> O3
  (release/drop) in `ACTS-CATALOG.md`.
- Verification status: this specific variant was NOT verified as a
  public trend video in the search pass for this file. It may exist
  as a capacity/stuffing variant of the lemon family, or it may be
  a clip Jay already found. Either way, the honest status is OWED
  until Jay sends the exact link he found — at which point it gets
  duplicate-checked (share code AND reel ID), downloaded via the
  pinned route, and tracked as O1-O3 with a hand-keyed object
  timing track (see ACTS-CATALOG.md object note).
- Do NOT substitute: a bite-and-react lemon video (T1) is not a
  fill-and-drop video. If Jay's link turns out to be T1-style,
  it lands as O4, not O1-O3, and O1-O3 stay OWED.

### T3. Mouth-capacity / stuffing challenges (search terms only) — UNVERIFIED
- Search terms Jay can try: "mouth full of lemons challenge",
  "how many lemons in mouth", "mouth stuffing challenge",
  "chubby bunny"-style mouth-fill challenges (the marshmallow
  variant is the well-known family; a lemon variant would be its
  cousin). These are SEARCH TERMS, not verified videos — no
  specific video is claimed here, and the marshmallow family is
  named only because its fill/hold/release structure is identical
  to O1-O3 (fill -> hold with cheeks inflated -> release), which
  is why the O9 transfer rule exists.
- If a stuffing video is found and sent, it lands as O9 (general
  multi-object fill) with the lemon variant (O1-O3) still preferred
  as the first mocapped case, since that is the clip Jay named.

### T4. Sour / try-not-to-react challenges generally — VERIFIED family
- The broader family (sour candy, vinegar, lemon juice) shares
  O4's channel recipe: squint + pucker + nose wrinkle + jaw clench.
  Useful as backup O4 sources if lemon-specific clips are thin.
  Same rule: Jay sends the exact link; nothing is pulled from a
  search result by this job.

## (ii) Clips Jay already sent — audit per acts group

Read from REPORT.md files and sibling COVERAGE.md. No coverage is
claimed without a REPORT/CSV behind it. "Posing/dance" clips are
never counted as act coverage.

### Faces/looks group (a) — covered, see sibling COVERAGE.md
- Gaze/look/brow/jaw/pucker/smile/blink: 143, 156, 157, 158, 162,
  168, 170, 147, 151 + the 30 backfill full-face videos (003-127
  range). Side/down/crossed gaze maxima NOT yet computed — that
  is top-10 item 1, zero new footage.
- Gaps in group (a): cheek actions (F1/F2/F17/G5 — dead channels),
  nose wrinkle (F16 — dead channel), tongue in any form (visible
  in 168 ~f257+, 143, 147, 158, 162 @f323; measured in 0 videos),
  lip bite isolated (G7), held half-lid (G4), head tilt back (S5).

### Solo acts group (b) — NOT covered (posing/stretch only)
- 169 (kneeling hip-mobility stretch, pose 452/452, face 0/452)
  and 142 (kneeling stretch): kneeling POSTURE tracked, face
  missing, act missing. These are the closest structural
  references for S3's posture half only.
- 145 (two women, hotel bedroom): seated/standing posing, lead
  subject only, face 3/193 — posing, not an act.
- 151 (mirror posing + pout + hip sway, pose/hands 160/160):
  hand-placement timing reference (S4's channel half) in a posing
  context, not an act context.
- Verdict: group (b) is OWED as acts. No solo-act clip is verified
  anywhere in the checked reports.

### Penetrative acts group (c) — NOT covered
- 137 (two women facing each other dancing, pose 182/182 lead
  only, face 0/182): the closest STRUCTURAL reference for P1/P3
  (two subjects, rhythm, side profile) — and it is a dance, not
  an act. Rhythm reference only.
- 179 (two women, living room, pose 336/336 Woman B only, face
  0/336): group posing reference; second subject untracked.
- 183 (three women, overhead reach, pose 348/352 WITH
  subject-switching): the cautionary example for P6 — a track
  that switches subjects must never be presented as one person's
  motion.
- 145 (two women, posing): see above.
- Verdict: group (c) is OWED entirely. No penetrative-act clip is
  verified in the library, and none of the group clips above may
  be described as act coverage.

### Oral activities group (d) — NOT covered as activities
- Closest mouth-mechanics references (NOT oral-activity coverage):
  151 (lip roll 0.87 / press 0.73 — the lip-seal half of O2),
  143/156/162 (pucker/funnel — the lip-shape half of O6/O7),
  168 (jawOpen 0.91 — the jaw-drop half of O3).
- No fill, hold, release, chew, straw-suck, blow, or lick segment
  is verified in any checked report. Group (d) is OWED as
  activities; its channel halves already exist in the face
  catalog, which is why O1-O9 are AUTHORABLE rather than fully
  OWED — except O6, whose defining channel (cheek suck) is dead.

## (iii) Open / academic motion and expression sources (beyond sibling S1-S7)

Sibling S1-S4 (face) and S5-S7 (rig/body) stand. The additions below
are body-motion sources for the rhythm/posture halves of groups
(b) and (c). None of them teaches faces, and none teaches acts —
they teach the mechanics (cycle timing, weight shift, posture)
that act tracks are built from. Verify licence at pull time, per
file — never from memory.

### S8. AMASS (Archive of Motion Capture as Surface Shapes) — VERIFIED existence, licence to verify at pull
- What it is: a large unified archive of optical mocap datasets
  (including CMU and others) standardised into the SMPL body model,
  published by the Max Planck Institute (Mahmood et al. 2019).
  It exists and is widely cited; this pass did NOT verify its
  current download terms, so no download route is claimed here.
- What it teaches: clean body cycles (walk, sway, kneel, reach,
  weight shift) in a standardised parametric body — the best
  available reference for P4 (weight-shift cycle) and P5 (rhythm
  timing) shapes, and for S1-S3 posture families.
- Limit: no face, no hands at our fidelity, no acts, and the
  licence/terms must be verified before any pull. If its terms
  exclude this project, it stays a reference — same rule as
  sibling S1-S3.

### S9. 478-mesh cheek/nose measurement (build, not a dataset) — TO BUILD
- What it is: a measurement derived from our OWN existing data —
  the 478-landmark face mesh already in every full-face CSV.
  Cheek-bulge proxy = left-right cheek landmark spread over time;
  nose-wrinkle proxy = nose-bridge/nose-side landmark displacement
  over time. Neither proxy exists yet; both must be built and
  validated (against DISFA AU6/AU9 intensity curves, sibling S2)
  before any value from them is called tracked.
- Why it outranks a new dataset: it unlocks F1/F2/F16/F17, G5,
  O1-O3 cheek parts, O6, and O7 from footage we ALREADY own, with
  zero new clips and zero new agreements.
- Limit: until validated, every proxy value is AUTHORABLE at best
  and must be labelled as a proxy, never as a tracker channel.

### Explicitly NOT sources for the acts groups
- Any "adult motion dataset": none verified, none listed, none
  pulled. If one is proposed later, it needs the same licence +
  consent verification as any other source before it is named.
- Sibling S5-S7 (CMU, Quaternius, Mixamo) cover body timing only
  and are NOT face or act sources — repeated here so the acts
  groups are not mistakenly marked covered by them.
- Trend-search results (T1-T4): search results are leads for Jay
  to send a link from, never download targets for this job.

## (iv) What is OWED and what Jay needs to send (exact clip kinds)

General clip spec (applies to every gap clip): single subject
unless the gap says two-person; face frontal and well-lit for any
face-layer gap; 5+ seconds per held expression or phase; one
continuous take per phase where possible (cuts are allowed — each
cut becomes its own labelled mocap under the segment-split rule —
but a clean take tracks cleaner); phone held steady; no mask,
no heavy filter, no face turned away for the face layer.

### Gap 1 — Cheek suck, held (F1; unlocks O6) — send 1 short clip
- Frontal, well-lit, face filling the frame. Subject hollows the
  cheeks in and holds 5+ s, releases, repeats 2-3 times. No talking
  during holds (talking jaw motion pollutes the cheek reading).
- Why: negative-direction test for the S9 cheek proxy (O1 tests
  inflation; this tests hollow). Without it, F1 and O6 stay OWED.

### Gap 2 — Lemon fill/hold/release (O1-O3; validates O9) — send 1 clip
- Frontal, well-lit, face filling the frame, steady camera.
  Phase 1: lemons enter one by one (jaw opens, cheeks inflate).
  Phase 2: hold full 3+ s (jaw plateau, lips sealed). Phase 3: jaw
  drops and all lemons fall out (release + fall stagger visible).
  If Jay's found clip matches this, send THAT link — do not
  re-shoot or substitute a bite-and-react clip (T1), which lands
  as O4 instead.
- Why: the only phase set where jaw, lips, cheeks, head, and
  object timing all change within seconds; validates the whole
  fill/hold/release model and the S9 cheek proxy at once.

### Gap 3 — Real tongue motion (F8/G9-G11/O8) — send 1 clip, or reuse 168
- Sustained tongue-out with parted jaw, frontal, well-lit, 5+ s.
  168 ~f257+ already shows this in frames — what is needed is
  either (a) a successful candidate-face-model test on those
  frames (sibling S4, zero new footage), or (b) a fresh clip if
  the model test fails and a new angle/lighting is needed.
- Why: tongue is the only face channel family with zero data in
  every video; every tongue entry in both catalogs depends on it.

### Gap 4 — Solo act, seated, face visible (S1/S4/S5/K1/K2) — send 1 clip
- Single subject, seated, frontal-or-3/4 camera, face visible
  throughout, well-lit, 20+ s of rhythmic act. The face-visible
  requirement is the whole point — a body-only solo clip repeats
  the 169 result (pose 452/452, face 0/452) and adds nothing.
- Why: one clip covers S1 + S4 + S5 (if the head tilts back) +
  the K1/K2 face pairing. Highest act coverage per clip.

### Gap 5 — Two-person rhythm, side view (P3/P4/P5) — send 1 clip
- Two subjects, side view, both fully visible, steady camera,
  20+ s of rhythmic act. Accept in advance: face layer will be
  ~0 from this angle (side profile defeats the face tracker, as
  in 137) and the track will be lead-subject-only (P6 rule) —
  pair it with a separate frontal face clip (K1/K2) instead of
  expecting one angle to do everything.
- Why: side view gives the cleanest rhythm axis (hip-centre
  travel) and the weight-shift cycle (P4) that transfers across
  all postures.

### Gap 6 — Kneeling + face pairing (S3's missing half) — send 1 clip
- Kneeling subject, camera angle where the face is visible
  (3/4 or frontal, not top-down, not rear), well-lit, act + face
  together. Kneeling posture alone is already TRACKED (169/142)
  and must not be re-sent as if it were new.
- Why: closes S3; can also carry S5 if the head tilts back.

### Gap 7 — Lip bite, isolated (G7) — send 1 short clip
- Frontal, well-lit, 5-10 s: teeth on lip, held, released, repeated.
  Frame-checkable (channels alone cannot confirm teeth contact).
- Why: the only face single in either catalog with no isolated
  segment anywhere.

### Gap 8 — Head tilt back (S5/B2) — ride inside Gap 4, 5, or 6
- No separate shoot needed if the head tilts back inside another
  gap clip — but its report must say which clip it rode in, not
  count it as a separate shoot.

### What NOT to re-send
- Anything already in the index (duplicate-check share code AND
  reel ID first — Jay re-sends often).
- Posing/dance/group clips as act coverage (137/145/179/183 are
  references, not acts).
- Bite-and-react lemon clips as fill-and-drop clips (T1 vs T2 —
  different entries, different status).
- Body-only clips for face gaps (the 169 lesson: pose without
  face is half an entry).

## Landing note (archive rule, same as sibling SOURCES.md)

Text records, CSVs, timing tracks, clips and docs land in the repo;
raw video bytes do NOT go into git as plain files. Object timing
tracks (O1-O3, O9) land as separate timing files, never merged into
body CSVs, and every hand-keyed row carries its frame range and a
HAND-KEYED label. Nothing in this file was pushed; staged docs only.
