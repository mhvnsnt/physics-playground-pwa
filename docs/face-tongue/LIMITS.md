# Limits -- face / tongue wiring (staged, recorded-data only)

Private Physique Lab piece. Nothing in this folder has been pushed to any
repo. No paid tools were bought. No commercial code was copied: the
receiver and mapper are own code, and the ARKit names are the public
standard vocabulary, not copied source.

## What was actually tested

- Recorded data only: `recorded_52_test.json`, 90 frames of SYNTHETIC
  TEST DATA made by `test_data_gen.py` (neutral -> wide jaw open ->
  pucker -> brow raise -> tongueOut ramp -> neutral).
- The test run is `test_receiver.py`, which writes `mapped_controls.json`
  and `TEST-REPORT.md`.
- **No live-phone test happened.** No iPhone, no TrueDepth camera and no
  Live Link Face app were used in this piece, and none is claimed.

## ARKit tongueOut limits (hard limits, not gaps to fill in later)

- `tongueOut` (index 51) is ONE number, 0.0 to 1.0. It means only: how
  far the tongue is stuck out. 0.0 = not out. 1.0 = fully out.
- It does NOT tell you, and this mapper does NOT invent:
  - tongue shape (flat, pointed, grooved, rolled, or any other shape);
  - tongue direction (up, down, left, right, or any angle);
  - tongue curl (tip curled up/down, sides curled, or any curl);
  - tip vs. base movement, tongue width or thickness;
  - whether the tongue touches anything, or with what force.
- In this package the tongue has exactly one control:
  `tongue.extension`. There is deliberately no tongue shape, direction
  or curl control. Any tongue shape beyond a plain extension amount
  would need a different capture source (for example hand-authored
  shape keys driven by the animator, not by ARKit), and that is not
  wired here.
- Do not synthesize shape data from `tongueOut`. A value of 1.0 must
  never be turned into a guessed curl, point, or sideways pose.

## Live Link Face limits

- A real live stream needs a real iPhone with a TrueDepth camera plus
  Apple's Live Link Face app, on the same network as the receiver.
  That hardware and app are **not available on this Linux VM**, which
  is why recorded-data testing is used instead of a live phone test.
- The UDP-style packet parser in `livelink_receiver.py` supports the
  raw 52 x float32 form and the JSON form documented in that file.
  Those forms have NOT been verified against a real iPhone packet:
  a real Live Link Face packet's subject name, timecode and header
  handling still need a phone check before anyone relies on live input.
  Until that check happens, treat the live path as staged, not proven.
- ARKit gives 52 blendshape weights only. It does not give head
  position/rotation, body pose, or audio in this package; a full face
  rig still needs its own head-pose handling, which is out of scope
  here.
- A target model needs shape keys / morphs whose names match (or are
  mapped from) the generic controls in `livelink_receiver.py`. A model
  without matching face controls will simply not move; the mapper
  cannot invent controls a model does not have.

## FACS, EMA and ultrasound

- FACS (Facial Action Coding System) is a coding reference only in
  this package: a way to describe and check facial movements in plain
  terms. It is not a capture device and no FACS capture is wired here.
- EMA (electromagnetic articulography) and ultrasound tongue imaging
  are research-only methods. They are NOT wired here, they need
  specialist lab hardware, and no EMA or ultrasound data is included
  or claimed.

## Other limits

- All 52 values are 0.0-1.0 weights. Values outside that range are
  validation errors in recorded files, not silently fixed.
- The synthetic test proves the mapper on known inputs. It proves
  nothing about real-face tracking accuracy, lighting, occlusion
  (for example a hand over the mouth), or any particular phone model.
- This folder is staged only. Landing it in a repo, a Blender add-on,
  or a Three.js build is a separate step and has not been done here.

## Top 10 free tools for face / tongue capture

Cost is "free" for every row below. "Wired here" means this package
actually uses it; "research-only" / "reference only" means it is
listed for a later decision and is NOT wired in this package.

| # | Tool | Licence / cost | What it does | Status here |
|---|------|----------------|--------------|-------------|
| 1 | Apple ARKit / Live Link Face (iPhone app) | Free app; needs an iPhone with TrueDepth (the phone itself is not free) | Tracks a face with the TrueDepth camera and streams the 52 ARKit blendshape weights over the network | Receiver/mapper pattern wired here in own code; NO live phone test (see above); no Apple code copied |
| 2 | MediaPipe Face Landmarker (Google) | Apache 2.0, free | Finds face landmarks and face-geometry weights from an ordinary webcam video, no iPhone needed | Research-only in this package, not wired here; a candidate webcam fallback |
| 3 | Blender shape keys | GPL (Blender), free | The face controls on a 3D model: each named shape (jaw open, smile, tongue out) is driven by one weight | Wired as the target vocabulary: generic controls map 1:1 onto same-named shape keys |
| 4 | Unreal MetaHuman pattern (mapping pattern only) | Pattern / vocabulary reference only, free to read; no Epic code used | MetaHuman-style face rigs also organise the face into named controls driven by capture weights | Pattern reference only, rebuilt mapping in own code; NO Epic code copied, nothing from MetaHuman wired here |
| 5 | Rokoko face capture (Rokoko Studio) | Free app tier, free | Face capture that is itself ARKit / iPhone-based: it takes the same iPhone stream and forwards it to a rig | Not separately wired here; noted because it rides on the same ARKit stream as row 1, not a second capture method |
| 6 | FACS reference (Ekman & Friesen Facial Action Coding System) | Reference system, free to read about | A standard codebook for naming facial muscle movements, used to describe and check expressions | Coding reference only, not a capture tool, not wired as capture |
| 7 | EMA / ultrasound (research methods) | Research lab hardware, not a free download | EMA tracks small sensors on the tongue; ultrasound images the tongue inside the mouth | Research-only, NOT wired here (see above) |
| 8 | OpenFace (research face-analysis toolkit) | Open-source research toolkit, free for research use | Analyses face video into landmarks, gaze and expression-related measures | Research-only, not wired here |
| 9 | VRM / Perfect Sync vocabulary | Open VRM specification, free | A standard set of named face controls for VRM avatar models, overlapping the ARKit set (blink, mouth shapes, brow) | Vocabulary reference only; generic controls here are compatible in naming, but no VRM model is wired in this package |
| 10 | OpenSeeFace | Open-source, free | CPU face-landmark tracking (Python/C++) for driving avatars from a webcam, used as the tracking engine behind free avatar apps | Verified to exist (public search, 2026-11-04: described as an open-source 3D facial landmark tracking library for avatars, Python-based, CPU tracking). Research-only, not wired here; a genuine webcam fallback candidate |

No paid tool was bought for this package, and no tool above was
invented: row 10 was checked against public search results before
being listed. If any licence or free-tier detail changes, the row
above, not the code, is what needs updating.
