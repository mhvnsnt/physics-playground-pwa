# Source materials to pull in and mocap

Rules that apply to every source below: no guessed URLs, no private-video
bypass, no paywall/sign-in bypass, no scraping, no porn-site downloads.
Landing rule (archive rule): text records, CSVs, clips and docs land in
the repo; raw video bytes (~12 GB total in the library) do NOT go into
git as plain files — the repo holds the index, URLs, hashes, mocap and
clips, so any video can be re-fetched and rerun. Staged docs only here;
nothing in this file was pushed.

## (i) Clips Jay sends — the primary source (already working)

- Route: Jay's normal route — share link → canonical reel → pinned
  `python3 -m yt_dlp` (bare yt-dlp is not on PATH) → FDown browser route
  only when the pinned route fails with "Cannot parse data" on all
  forms. Never a guessed URL, never a private-video tool, never a
  gate bypass.
- What it teaches: the real mature faces themselves — pucker, jaw,
  brow, eye roll, blink, pout, grin, gaze-up — plus the paired body
  actions (hip sway, kneeling, arching, hand placement) in the same
  clip. No academic set teaches the mature combos; only Jay's clips do.
- What it does NOT teach (honest limit): tongue (no CSV column),
  cheek suck/puff/raise and nose wrinkle (dead channels). More clips
  of the same kind do not fix those four — the tracker side must be
  fixed (see (iv)).
- How it lands: per-video folder under `~/workspace/video-mocap/`,
  REPORT.md + motion-notes + CSVs + overlay clip; index entry in
  `~/workspace/mocap-library/MASTER-INDEX.json`; text records land in
  the repo, raw bytes stay on disk.
- What to ask Jay for next (when he asks what to send): clips where
  the face stays frontal and well-lit for 5+ seconds per expression;
  a held cheek-suck/hollow moment (for the mesh-measurement test);
  a kneeling or arching clip where the face is also visible (the
  pairing gap); a clean rhythmic head-bob cycle. Do NOT ask him to
  re-send anything already in the index — duplicate-check share code
  AND reel ID first.

## (ii) Open / academic facial-expression datasets (non-adult, same muscles)

Verified to exist (web-checked 2026-11-04). Each teaches muscle
mechanics, not mature content. Access terms are as stated by the
dataset owners; verify again at pull time — terms change.

### S1. CK+ (Extended Cohn-Kanade) — VERIFIED
- What it is: 593 posed video sequences from 123 subjects (18–50),
  FACS-coded, neutral → peak expression, with emotion labels.
  Lucey et al. 2010, CVPR4HB.
- Licence/route: non-commercial research only; access requires a
  signed user agreement requested by a faculty member at a university
  or college, returned to the University of Pittsburgh contact, then
  download via their hosted Box. Not a public direct download.
- What it teaches: posed AU mechanics — brow (AU1/2/4), nose (AU9),
  lip (AU12/15/17/18/20/22/25/26/27/28 family per the FACS coding),
  jaw — with ground-truth AU labels to calibrate our driver.
  Limitation: POSED, not spontaneous; lab lighting; no tongue, no
  cheek-suck, no mature combos. And the faculty-gated agreement may
  block this project outright — that is a real blocker, not a
  formality. If access is refused, do not route around it.
- How it lands: AU timing/intensity tables + calibration notes land
  as text; subject images do NOT land (agreement forbids
  redistribution, and publication use is limited to listed subjects).

### S2. DISFA (Denver Intensity of Spontaneous Facial Action) — VERIFIED
- What it is: 27 subjects (12 female, 15 male) recorded while watching
  emotive clips; every frame intensity-coded 0–5 by 2 FACS experts
  for 12 AUs: AU1, AU2, AU4, AU5, AU6, AU9, AU12, AU15, AU17, AU20,
  AU25, AU26. 4,845 frames per subject, 1024×768.
  Mavadati et al. 2013, IEEE Trans. Affective Computing.
- Licence/route: research distribution via the University of Denver
  group — request + agreement (verify current terms at pull time;
  this audit did not confirm a public download link, so none is
  claimed).
- What it teaches: SPONTANEOUS intensity curves — how AU6 cheek raise
  and AU9 nose wrinkle actually ramp 0→5 in real faces. That is
  exactly the calibration our dead cheekSquint/noseSneer channels
  need: DISFA's AU6/AU9 intensity labels can validate a mesh-derived
  cheek/nose measurement even though our tracker outputs 0.
  Limitation: its 12 AUs exclude pucker (AU18 is not among the 12),
  teach F1–F5, F8, F9.
- How it lands: intensity-curve tables + validation notes as text;
  subject video stays out of the repo unless the agreement allows it.

### S3. BP4D-Spontaneous — VERIFIED, with a cost blocker
- What it is: 41 subjects (23 female, 18 male, 18–29), spontaneous
  3D + 2D video across 8 emotion-elicitation tasks, frame-level FACS
  coding by certified coders, plus tracked 3D/2D features and head
  pose. Zhang et al. 2014, Image and Vision Computing.
- Licence/route: institutional agreement signed by the recipient AND
  their institution's research-administration director; students are
  not eligible recipients. A published review table lists a $400
  access fee for BP4D-Spontaneous ($1,250 for BP4D+). That fee is NOT
  approved — no paid item without Jay's separate say-so.
- What it teaches: spontaneous FACS + head pose together — the only
  set here that pairs face AUs with head motion (bob, tilt) in 3D.
  Best candidate for validating head-tilt-back and arch-adjacent
  head motion against FACS.
  Limitation: cost + institutional gate may block it entirely; 3D
  data volume is large (~2.6 TB uncompressed for the 4D set family —
  do not pull the full set; a single task subset is the sane scope).
- How it lands: only if Jay approves the fee AND the agreement allows
  this project; otherwise it stays a reference, not a pull.

### S4. MediaPipe official face model (tongue option) — TO TEST, not available
- What it is: the open option already identified in the face+tongue
  wiring job — a different official `face_landmarker.task` model
  whose category list includes tongueOut. Newer MediaPipe docs list
  tongueOut among the 52 categories.
- Status: UNVERIFIED whether any downloadable official .task file
  actually outputs tongueOut on our videos. The 1.2.0 → 1.2.2 library
  upgrade did NOT change the category list — the model file is the
  variable, not the library. Test before claiming: run the candidate
  .task on video 168's f257+ section and check for a tongueOut column
  with non-zero values. If it fails, tongue stays AUTHORABLE.
- Licence/route: MediaPipe / Google official model distribution
  (Apache-2.0 for the library; model terms per the model card —
  verify at pull time).
- How it lands: the .task file itself is a tool, not content — it
  lands under tools/ like the current tracker models, with its
  licence note.

## (iii) Open-licensed animation / expression packs (rig side)

Licence verified at pull time, per file — never from memory. Packs
below are body/rig sources; none of them ships face blendshapes for
our models, so they cover the B-group (head/body), not the F-group.

### S5. CMU Graphics Lab Motion Capture Database — free, body actions
- What it is: the long-running CMU mocap set (used already for the
  walk-v2 retargets: CMU 137_38 "Sexy Lady Walk"). Free for research
  and general use per its site terms — verify at pull time.
- What it teaches: clean body cycles — walk, sway, kneel, arch,
  head motion — retargetable onto our rigs (same pipeline as walk
  v2). It does NOT teach faces.
- Limit: older optical data, no face, no fingers at our fidelity.
  Use for B1–B5 timing reference, not as a face source.

### S6. Quaternius animation packs — CC0 / QAL, verify per pack
- What it is: rigged, animated low-poly character packs (Universal
  Animation Library, Ultimate Animated Character Pack). Older packs
  carry CC0 1.0 licence files; newer distribution uses the Quaternius
  Asset Licence (free for personal/commercial projects, no
  attribution, but no reselling/redistributing the assets as assets).
  The two statements conflict across pages — follow the licence
  file INSIDE the pack downloaded, and record it.
- What it teaches: reusable body cycles on a humanoid rig for
  timing/reference (same role as CMU, plus ready-made GLB/FBX).
- Limit: stylised low-poly, no face blendshapes, no mature content.
  Body timing only. Do not present a Quaternius clip as a face source.

### S7. Mixamo — free to use, NOT redistributable (boundary)
- What it is: Adobe's free humanoid auto-rig + stock motion library
  (free with an Adobe account). Royalty-free use in a project is
  allowed; redistributing the raw clips is NOT.
- Status: usable as a timing reference inside our pipeline, but its
  clips cannot land in the repo. That makes it a weaker source than
  CMU/Quaternius for this project, where landing matters. Listed
  here so it is not mistaken for an open-licensed pack.
- Limit: bipedal humanoids only, no face, account required.

## UNVERIFIED — listed, not available

- EmotioNet: mentioned in the literature as a large AU-labelled set.
  Access, licence and AU list NOT verified in this pass — do not
  cite it as available until checked.
- AffectNet: emotion-labelled (not FACS-coded) — not a substitute for
  AU calibration; not pursued for this catalog.
- Any "adult expression dataset": none verified, none listed, none
  pulled. If one is proposed later, it needs the same licence +
  consent verification as any other source before it is named here.

## Top 5 sources worth pulling first (honest limits attached)

1. **Jay's next clips (his normal route)** — the only source for the
   mature combos themselves. Limit: tongue + cheek + nose channels
   stay dead until the tracker side is fixed; ask for frontal,
   well-lit, held expressions + a face-visible kneeling/arching clip.
2. **DISFA (S2)** — best calibration for the two dead channels it
   covers (AU6 cheek raise, AU9 nose wrinkle) with real intensity
   curves. Limit: research agreement; excludes pucker, funnel,
   tongue, cheek suck.
3. **MediaPipe candidate face model (S4)** — the only route that
   could turn tongue from AUTHORABLE to TRACKED. Limit: unverified;
   a failed test leaves tongue authored, and that must be reported
   as a failed test, not retried silently.
4. **CMU mocap (S5)** — free body cycles for B1–B5 timing, same
   retarget pipeline as walk v2. Limit: body only, no face.
5. **CK+ (S1)** — posed AU ground truth for driver calibration
   (brow, lip, jaw families). Limit: faculty-gated agreement may
   block it; posed, not spontaneous; no tongue/cheek-suck.
   BP4D (S3) would rank above CK+ on content (spontaneous + head
   pose) but drops out of the top 5 on cost + institutional gate
   until Jay approves the fee and the agreement fits.

## Blocked, plainly

- Cheek suck / puff / raise and nose wrinkle cannot be fixed by more
  clips alone — the tracker outputs 0 for those channels on every
  video checked. The fix is a different face model (S4) or a
  mesh-derived measurement validated against DISFA (S2).
- Tongue cannot be fixed by more clips alone — no CSV column exists.
  Same fix route (S4) or authored layer, labelled.
- BP4D's fee and institutional agreement are blockers until Jay
  approves the fee and an eligible recipient exists.
- CK+/DISFA agreements may exclude this project — if refused, the
  fallback is Jay's clips + CMU + Quaternius only, and the catalog
  statuses stay as written.
