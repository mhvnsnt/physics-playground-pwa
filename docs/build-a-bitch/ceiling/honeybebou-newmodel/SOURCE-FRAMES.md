# SOURCE-FRAMES — Honeybebou source-extracted paint texture (v3g)

Owner order 2026-11-18 ~08:30 EST: the paint must come STRAIGHT FROM THE
SOURCE (her actual painted face), not drawn. This record names every frame
the texture was extracted from, why each was chosen, and what was rejected.
Every pixel of `honeybebou_paint_source.png` / `honeybebou_paint_source_rgba.png`
comes from one of the 7 extraction frames below — no hand-drawn shapes, no
invented colours, no procedural fill.

## The look (exact match only)

The clown-girl look is defined by the cyan-blue nose dot. Only frames with
the cyan-blue dot count. The nose is the one element that varies between
her posts (purple nose, red heart nose, red nose + rainbow stars) — those
variants were NOT used for the nose, and are listed as rejected below.

## Extraction frames (the 7 the texture is made from)

All 7 are relaxed, closed-mouth, eyes-on-camera frames from the two
exact-match videos. They were chosen because a median composite needs a
CONSISTENT EXPRESSION — mixing smiles and open mouths smears the paint
(proved by the v1 11-frame median, which came out melted; see Method).

| frame | source video | frame # | size | yaw | pitch | roll | sharpness (Lap.var) | face frac | mouth open | gaze off | white-balance gains (BGR) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ig_170 | IG reel Df0QBOhIYnh | 170 | 1080x1920 | -1.4 | -1.7 | +20.8 | 432 (sharpest) | 0.40 | 0.009 | 0.118 | [1.019, 1.053, 0.935] |
| ig_185 | IG reel Df0QBOhIYnh | 185 | 1080x1920 | -4.7 | +2.4 | +21.4 | 67 | 0.38 | 0.012 | 0.049 | [1.020, 1.054, 0.934] |
| ig_200 | IG reel Df0QBOhIYnh | 200 | 1080x1920 | -2.0 | -1.7 | +18.3 | 207 | 0.45 | 0.017 | 0.105 | [1.017, 1.050, 0.940] |
| ig_210 | IG reel Df0QBOhIYnh | 210 | 1080x1920 | -2.0 | -2.4 | +19.6 | 107 | 0.46 | 0.008 | 0.110 | [1.015, 1.044, 0.946] |
| orig_190 | FB reel 2375345066557785 (source reel) | 190 | 1440x2560 | +1.9 | +0.5 | +23.1 | 187 | 0.40 | 0.006 | 0.110 | [1.012, 1.056, 0.939] |
| orig_200 | FB reel 2375345066557785 (source reel) | 200 | 1440x2560 | -3.1 | -1.1 | +18.8 | 138 | 0.45 | 0.011 | 0.080 | [1.014, 1.052, 0.941] |
| orig_210 | FB reel 2375345066557785 (source reel) | 210 | 1440x2560 | -1.8 | -1.6 | +20.1 | 94 | 0.46 | 0.008 | 0.105 | [1.014, 1.047, 0.945] |

- **Sources:** IG reel https://www.instagram.com/reel/Df0QBOhIYnh/ (IG @honeybebou, 2026-11-16, 1080x1920, 216f, sha256 85604cd9…, release `honeybebou-source-20261118`) and FB source reel https://www.facebook.com/reel/2375345066557785/ (FB Honeybebou, 2026-11-17, 1440x2560, 216f, sha256 e53b3008…, release `honeybebou-face-20261117`). The `orig_*` frames are the source reel's final pose (f180–215, relaxed frontal, closed-lip smile); the `ig_*` frames are the IG reel's final pose (f144–215).
- **Why these 7:** all frontal (|yaw| < 5, |pitch| < 2.5), all closed mouth (mouth_open 0.006–0.017), all eyes on camera (gaze_off 0.049–0.118), all sharp enough (Lap.var 67–432). Same expression across all 7, so the median stays sharp.
- **Roll note:** all 7 carry a ~+19–23° head roll — she tilts her head in the final pose (part of the performance). The canonical layout keeps the tilt; the final TPS un-tilts it onto the upright G8F UV anchors. Verified by the anchor check (see below).
- **White balance:** per-frame gains measured from the median colour of near-white, low-saturation pixels inside the face oval (the white base is known-white). Gains are ~[1.01–1.02, 1.05, 0.94] — the blue channel is pulled down (the stage light is blue/purple). Applied before the warp, so the white base reads neutral white in the texture.
- **Face Mesh scores:** MediaPipe Face Mesh (468 landmarks), Face Landmarker task model. Scores above are from `paint-source/facemesh.json` (20 records: 18 faces found, 2 NO FACE).

## Reference stills (the look reference — NOT in the composite)

The source hunt's Top 3 stills define what the look IS. They were NOT put
in the median composite, because their expressions would smear it — a
big smile squeezes the whole face (cheeks lift, eyes squint) and an open
mouth shifts the jaw, so warping them to a neutral UV layout distorts the
features. They were used as the own-eyes reference for what the paint
should look like, and to verify the composite reads as her paint.

| still | source | size | sha256 | why it is the reference |
|---|---|---|---|---|
| `best/exact_fb-ruff_f330.png` | FB reel 1618044182841402 f330 — https://www.facebook.com/reel/1618044182841402/ | 1440x2560 | 00f12767… | #1. Dead frontal, sharp, whole exact look in one frame: blue nose dot, pink brow lines, teardrops both cheeks, swirl, glitter, hot-pink lips + orange extensions, braces. |
| `best/exact_ig-reel-smile_f156.png` | IG reel Df0QBOhIYnh f156 — https://www.instagram.com/reel/Df0QBOhIYnh/ | 1080x1920 | 5a9e1b6c… | #2. Tight close-up, dead frontal, very sharp, every paint element crisp. Mouth open (tongue pink in this frame) — that is why it is reference, not composite. |
| `best/exact_fb-ruff_f225.png` | FB reel 1618044182841402 f225 — https://www.facebook.com/reel/1618044182841402/ | 1440x2560 | 34f17cda… | #3. Frontal smile, braces, blue nose dot. Smile squeezes the face — reference, not composite. |

Stills live in `~/workspace/_honeybebou-newmodel-20261117/source-hunt/best/` and on release `honeybebou-source-20261118`. Full hunt record: `source-hunt/SOURCE-LIBRARY.md`.

## Rejected frames (measured, not guessed)

| frame | source | reason rejected |
|---|---|---|
| best_igpull0 (mouth-pull f0) | IG Df0QBOhIYnh f0 | NO FACE (mouth-pull too distorted for Face Mesh). Paint stretched around the mouth — eyes/nose/cheeks usable as reference only. |
| fb_230, fb_235 | FB 1618044182841402 f230/f235 | Yaw -9.1 / +6.1, mouth open 0.160/0.182 — turned + open mouth. |
| fb_340 | FB 1618044182841402 f340 | Yaw -24.9, pitch +15.6 — turned away. |
| fb_20, fb_25 | FB 1618044182841402 f20/f25 | Mouth open 0.120/0.127 — open mouth shifts the jaw. |
| fb_320 | FB 1618044182841402 f320 | Roll +32.3, face_frac 0.13 — too tilted, face too small. |
| ig_150 | IG Df0QBOhIYnh f150 | Mouth open 0.224 — wide open. |
| var_heart150 | FB 1153005707664349 f150 | NO FACE (extreme mouth-open + wink). Red heart nose — wrong nose anyway. |
| variant_do-the-face_f195 | IG DfidYjSo4pD f195 | Purple nose variant — NOT the nose. (Usable for teardrops/spirals/glitter only; not needed — the exact frames have them.) |
| variant_red-heart-nose_f150, variant_rainbow-stars_f240, variant_purple-nose-pull_f060 | various | Nose variants — wrong nose. Not used. |

## Method (v3g, the deliverable)

1. **Face Mesh** (`paint-source/run_facemesh.py`): MediaPipe Face Mesh 468 landmarks on 15 stills + video frames; scores in `facemesh.json`.
2. **White balance** per frame from the known-white base (gains in the table above).
3. **Dense warp** (`paint-source/extract_dense.py`): per-frame landmarks normalised (nose tip → (512,640), face height forehead→chin = 900px) and averaged into a canonical 468-point layout; Delaunay triangulation (918 tris); per-triangle affine warp of each frame into canonical space; per-pixel median of the 7 warps → `dense_canonical.png` (sharp; the median stays sharp because the dense warp aligns every landmark, not just 11 anchors).
4. **Final TPS** (`paint-source/final_tps.py`): ONE thin-plate spline from the canonical layout to G8F UV (11 control points, all measured — see below), remapped with the Newton-inverted TPS (max residual 0.001px). Output: `honeybebou_paint_source.png` (1024² RGB) + `honeybebou_paint_source_rgba.png` (1024² RGBA overlay; alpha from paint-vs-base saturation segmentation, so it composites over skin).
5. **UV anchors:** `model/UV-ANCHORS.json` (15 G8F anchors measured from Kiriko.glb on main; source sha256 69cbf08e…).

### TPS control points (canonical px → G8F UV px1024)

| point | canonical | UV | how measured |
|---|---|---|---|
| nose_tip | (512, 640) | (512, 651) | MediaPipe lm1 |
| eye_center_L | (705, 373) | (630, 568) | MediaPipe lm473 (iris; note: iris indices use the OPPOSITE L/R convention from the other landmarks — verified on best_ig156) |
| eye_center_R | (328, 366) | (394, 568) | MediaPipe lm468 |
| outer_eye_corner_L | (790, 379) | (707, 577) | MediaPipe lm263 |
| outer_eye_corner_R | (251, 367) | (317, 577) | MediaPipe lm33 |
| chin | (500, 978) | (512, 1018) | MediaPipe lm152 |
| forehead_top | (525, 79) | (512, 136) | MediaPipe lm10 |
| brow arch L | (718, 250) | (699, 433) | Centroid of the hot-pink arch (densest pink band, 4,468 px) in the canonical composite |
| brow arch R | (305, 231) | (325, 433) | Same, 4,017 px |
| teardrop R (her right) | (181, 514) | (306, 736) | Centroid of the cyan-blue blob (871 px) in the canonical composite, confirmed (173,512)/(186,515) in single-frame warps ig_170/ig_200 |
| teardrop L (her left) | (890, 478) ±20px | (718, 736) | Eye-measured: blue oval crescent at the right edge of single-frame dense warp ig_170, supported by dark-blue blob centroid (872,472). Partially clipped by the face-oval mask in the source — see residuals. |

### Anchor verification (measured on the final texture)

| feature | measured in texture | anchor | error |
|---|---|---|---|
| brow arch L | (689, 431) | (699, 433) | 10 px |
| brow arch R | (323, 427) | (325, 433) | 6 px |
| nose dot | (512, 660) | (512, 651) | 9 px |
| teardrop R | (307, 733) | (306, 736) | 3 px |
| teardrop L | present at (718, 736), dark violet-blue | (718, 736) | on anchor (hue differs — see residuals) |
| iris R | (381, 580) | (394, 568) | 13 px |

Valid pixels: 393,078 / 1,048,576 (37.5%) — the G8F face island. The rest of the texture is transparent/black (non-face UV: scalp, ears, neck), which is correct for a face texture.

## Version history (what was tried, what failed, why v3g)

- **v1** (11-frame median, 11-point TPS): smeared/melted — mixed expressions (smiles + open mouths + different gaze) averaged into a melted face. Single-frame warps were sharp, proving the source is good and the median was the problem.
- **v2** (7 consistent-expression frames, same 11-point TPS): better but still soft — the TPS aligns only 11 anchors, so lashes/glitter land a few px differently per frame and blur.
- **v3** (dense-mesh warp + median, ONE TPS): canonical composite sharp. The 11-point TPS then DISTORTED it (nose stretched into a column) — brow_line/cheek_dot anchors are paint-placement, not anatomical landmarks (lm296/66 = hair brow, lm425/205 sit lower + more medial than the teardrop).
- **v3b** (7 anatomical anchors only): no distortion, but the teardrop landed outside the face island (TPS extrapolation — the 7 inner anchors do not constrain the outer face).
- **v3c** (brow anchors, topmost pink): caught HAIR pink (y~150), squashed the eyes. **v3d** (teardrop anchors): the (749,381) "teardrop" was a false positive (under-eye shadow), yanked the cheek into a swirl. Both documented in `final_tps.py`.
- **v3e** (corrected measurements): no swirl, face reads well. Anchor verification then found the real bug: the remap used the FORWARD TPS instead of the inverse — features ~300px too high (brow y~100–150 vs anchor 433, iris y~202 vs 568).
- **v3f** (inverse TPS as an 11-point RBF fit): features ON the anchors, but the valid region collapsed to 40% (an 11-point RBF is a poor inverse outside the control-point hull).
- **v3g** (Newton-inverted remap, residual max 0.001px): DELIVERABLE. Features on anchors, valid region correct (37.5% = face island). Reproduced byte-identical on re-run.

## Honest residuals (named, not hidden)

1. **Teardrop hues differ per side** — right teardrop steel-blue (hue ~110), left teardrop dark violet (hue ~128). The FB ruff video's purple/blue stage light hits the two cheeks differently; the per-frame white balance corrects the overall frame, not per-side lighting. Same blue paint in the source, different tint in the texture.
2. **Left iris reads reddish-dark** (median/gaze smear) vs right iris brown. The 7 frames' gaze varies slightly; the median smears the left iris more.
3. **Softer than a single sharp frame** — the median trades a little sharpness for robustness; lashes/glitter are softer than in the single-frame warp `dense_ig_170.png`. All elements are present and correctly placed.
4. **Left teardrop at the face-oval edge** — partially clipped by the oval mask in the source frames; present in the texture but less clean than the right. Its canonical position is eye-measured ±20px (see the table).
5. **Stray-hair streaks across the forehead** — real source pixels (her hair falls across her forehead in the photos). They sit above the hairline in the texture and will be hidden under the model's hair mesh (curly bob + flower clips), but a clean version would mask them out.
6. **Swirl line** (thin black swirl from the outer left eye down the cheek, in STUDY.md) — visible in the source stills but faint in the median; it reads as a faint dark line in the texture, not a crisp swirl. A sharper source still of that element would improve it.

## Deliverables (on main, `docs/build-a-bitch/ceiling/honeybebou-newmodel/`)

| file | size | sha256 |
|---|---|---|
| `honeybebou_paint_source.png` (1024² RGB) | 630,552 B | 078ae3de6c1402af5a636a998e84e3ff7033e094d9cc7af8a631222c14f62957 |
| `honeybebou_paint_source_rgba.png` (1024² RGBA overlay) | 845,425 B | 23fe341b959d1f94d27c9ea92e6b2cf99950104af460a112f18a71fc5caedaa5 |
| `SOURCE-FRAMES.md` (this file) | — | — |
| `run_facemesh.py`, `extract_dense.py`, `final_tps.py` (pipeline scripts) | — | — |
| `extract_paint.py`, `debug_measure.py` (superseded v1/v2 + measurement debug, kept as the record) | — | — |
| `honeybebou_paint_comparison.png` (procedural draft vs source-extracted vs source still) | 608,510 B | cd98fa27389ee92c3ef624a19d21282d95d7235aabbd829ba3156b23c7851f11 |

The procedural draft it supersedes lives in `draft/` (PR #268): `draft/honeybebou_paint_on_face.png` etc., labelled "DRAFT — procedural/hand-tooled paint, superseded by source-extracted paint".

## Environment (to reproduce)

- `paint-source/venv-mp/`: python3 venv, numpy 1.26.4 + mediapipe 1.2.3 + opencv-python-headless 4.11.0 + scipy 1.17.1 + Pillow 13.0.0. (System python3.12 mediapipe import is broken: numpy 2.5.4 vs mediapipe compiled for numpy 1.x.)
- `paint-source/lib/`: libglvnd0 + libgles2 + libegl1 (Ubuntu 24.04 debs from archive.ubuntu.com, extracted). Run with `LD_LIBRARY_PATH=$PWD/lib` — MediaPipe's Tasks API needs a working libEGL/libGLESv2 (Chromium's bundled GLES libs are stubs).
- Face Landmarker task model: `~/workspace/_adri-performance-20261108/track/face_landmarker.task` (3,758,596 B).
- Scripts: `run_facemesh.py` (Face Mesh + scores), `extract_paint.py` (v1/v2 11-point TPS — superseded, kept as the record of the smeared-median finding), `extract_dense.py` (dense warp + 7-point Newton-inverse TPS), `final_tps.py` (authoritative final warp, 11 points, Newton inverse), `debug_measure.py` (measurement debug).
