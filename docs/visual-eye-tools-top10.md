# Top 10 visual / eye tools — look first, tags second

Research only, web search only. No model files downloaded, no sign-in bypass.
Nothing here is claimed as wired into Unreal/Blender until it is actually tested.
Private use only, adult characters only, no files in a public repo, no graphic detail.

Goal, in plain words: give the system eyes. A preview or photo goes in, numbers
come out — silhouette shape, body proportions, face landmark ratios, colour
palette, and a look-similarity score against the taste board. Tags are checked
second, only after the look score.

## The 10, in wiring order

### 1. CLIP / OpenCLIP — image + text in one space, look similarity by meaning
- What it does: turns a picture into a list of numbers (an embedding). Pictures
  that look or mean similar things get numbers that sit close together, so a
  new preview can be ranked against the taste board by distance, with no
  hand-written tags needed.
- Source: https://huggingface.co/blog/not-lain/image-retriever
  and https://roboflow.com/blog/image-search-engine-gaudi2
- Free vs paid / licence: open model, free to run locally. Check the exact
  model card for its licence before shipping anything.
- Input: a preview image, or a reference image from the taste board.
- Output: an embedding vector, and a cosine similarity score 0.0–1.0 against
  each taste-board entry. A score is an estimate, not a verdict.
- Fits: web/phone lab and Blender pipeline (Python). Runs locally preferred.
  Cloud only if you choose a hosted embedding service — then the image leaves
  the device, flag that.
- Limit: CLIP is trained on captions, so it can group by what a picture is
  "about" and blur fine shape differences. Pair it with tool 3, which keeps
  fine shape differences.

### 2. SigLIP 2 — finer image + text matching
- What it does: same idea as CLIP, but with a per-pair training loss that, in
  published comparisons, gives finer matches when many pictures look alike.
  Useful when two candidates share a pose or outfit but differ in build.
- Source: https://trobz.ai/blog/local-image-search-mcp-siglip-aesthetic/
  and https://github.com/ashleydavis/photosphere/blob/HEAD/docs/ai-integration-options.md
- Free vs paid / licence: open model (Google SigLIP family), free to run locally.
  Check the exact model card.
- Input: preview image.
- Output: embedding vector, similarity score 0.0–1.0, and a text-query score
  if a plain-words look description is used as the query.
- Fits: web/phone lab and Blender pipeline (Python). Local preferred.
- Limit: still a caption-trained model. Do not use its text score alone to
  label a body type — use it to rank, then check proportions with tools 4–6.

### 3. DINOv2 — pure look, no words at all
- What it does: learns from pictures alone, with no captions and no text side.
  That is why it is better at "which picture looks like this picture" and at
  keeping differences that a caption would erase — a crop, a recolour, a
  slightly different silhouette.
- Source: https://mixpeek.com/model/facebook/dinov2-base
- Free vs paid / licence: open model from Meta (facebook/dinov2-base, 86.6M
  parameters in the base size, 768-dimension output in the source indexed).
  Check the model card for licence.
- Input: preview image.
- Output: embedding vector, similarity score, and patch-level features that
  can be compared region by region.
- Fits: web/phone lab and Blender pipeline (Python). Local preferred.
- Limit: no text query — query it with an image, not a sentence. Use CLIP/SigLIP
  for text, DINOv2 for image-to-image look.

### 4. MediaPipe Pose + Face Landmarker — body points and face points, on device
- What it does: finds body joints (33 pose points in the sources found) and
  face points (468-point face mesh in the sources found) in a picture, on the
  device, without sending the picture to a cloud. From those points you can
  measure proportions as ratios, not guesses.
- Source: https://github.com/localmode-ai/localmode/blob/HEAD/packages/mediapipe/README.md
- Free vs paid / licence: Google MediaPipe, open source, Apache-2.0 in the
  sources found for the tasks-vision path. Check the exact package version.
- Input: preview image or phone photo, front or side view.
- Output: joint coordinates with a confidence value per point, plus face
  landmark coordinates. From those, the wiring plan derives: shoulder width,
  waist width, hip width, leg length, arm length, and face ratios (eye
  spacing, nose width, jaw width, lip shape) — all as ratios against height,
  so pose distance does not fake a proportion.
- Fits: web/phone lab first (browser WebAssembly and Android), Blender
  pipeline second (Python, for measurement only, not for rigging).
  Local preferred — on-device is the privacy point of this tool.
- Limit: a single posed or cropped preview gives noisy points. Use a neutral
  front and side preview where possible, and drop any point whose confidence
  is low instead of inventing a ratio from it.

### 5. RTMPose / OpenPose — pose points when MediaPipe is not enough
- What it does: the same job as tool 4 — body joint points from a picture —
  with a different model family. RTMPose is the faster, newer default in the
  sources found (17 COCO or 26 Halpe body points, 133 whole-body points in
  the full variant, Apache-2.0, CPU-friendly). OpenPose is the older
  reference (up to 135 whole-body points, body + foot + face + hands).
- Source: https://www.edenai.co/post/top-free-video-analysis-tools-apis-and-open-source-models
  and https://viso.ai/deep-learning/openpose/
- Free vs paid / licence: RTMPose Apache-2.0 in the sources found.
  OpenPose is free for non-commercial use in the sources found, and
  commercial use needs a separate CMU licence — flag that before any
  commercial use, and prefer RTMPose/MediaPipe for this private project.
- Input: preview image.
- Output: joint coordinates + confidence, same ratio outputs as tool 4.
- Fits: Blender pipeline and web lab (Python). Local preferred.
- Limit: pose points measure joints, not body width. Widths still need a
  silhouette mask (tool 6) — do not read a body width from joint points alone.

### 6. SAM (Segment Anything) 2 / 3 — cut the figure out, then measure its outline
- What it does: given a point, a box, or (in SAM 3) a short plain-words
  concept, it returns a clean mask — the figure cut out from the background.
  That mask is what silhouette and width measurements are actually made from.
- Source: https://encord.com/blog/segment-anything-model-explained/
  and https://github.com/risenw/segment-3gs/blob/HEAD/docs/research/sam3-realtime-segmentation.md
- Free vs paid / licence: SAM 2 Apache-2.0 in the sources found. SAM 3 is
  under a custom SAM licence in the sources found — read it before shipping,
  and check the gated weights access step.
- Input: preview image + a point/box prompt (or a concept phrase for SAM 3).
- Output: a mask, plus from that mask: silhouette outline, width at each
  height band (shoulder, waist, hip, thigh), total area, and centre line.
  Colour palette is sampled from inside the mask only, as RGB/HSV ranges —
  a palette value, never an ethnicity label, and never a replacement for
  what a creator page says about skin tone.
- Fits: web/phone lab and Blender pipeline (Python). Local preferred;
  SAM 3 video tracking in the sources found wants a CUDA GPU for real time,
  so use still previews first.
- Limit: a mask from a clothed preview measures the outfit, not the body.
  Flag any preview where clothing hides the silhouette, and do not score
  body proportions from it.

### 7. FAISS + Qdrant — the local look library (one slot, two parts)
- What it does: stores all the look numbers from tools 1–3 and returns the
  nearest matches in milliseconds. FAISS is the fast in-process index
  (a library, not a full database). Qdrant is the fuller database around
  the same idea, with saved metadata, filters, and a server.
- Source: https://pypi.org/project/DeepImageSearch/3.0.2/
  and https://www.scaler.com/topics/what-is-qdrant-deep-dive/
  and https://github.com/dhruvmakwana/rag-deep-dive/blob/HEAD/docs/vector-databases.md
- Free vs paid / licence: FAISS MIT, Qdrant Apache-2.0 in the sources found.
  Both free to self-host; Qdrant also sells a managed cloud tier — self-host
  for this project, so no preview leaves the device.
- Input: embedding vectors + metadata (project link, rank, creator page
  wording, measured ratios, silhouette widths, palette range).
- Output: ranked list of taste-board and candidate entries by look score,
  with filters (for example: human vs anthro, rig type) applied before ranking.
- Fits: web/phone lab (Qdrant service or FAISS file) and Blender pipeline.
  Local only in this plan.
- Limit: a vector library does not check anything by itself. Bad inputs
  (cropped, clothed, low-confidence previews) give bad rankings — filter
  those out before indexing.

### 8. Blender MeasureIt — exact numbers on the 3D model itself
- What it does: shows exact vertex-to-vertex and object-to-object
  measurements in the Blender viewport, so a model's proportions can be
  checked against the preview ratios from tools 4–6, on the real mesh.
- Source: https://docs.blender.org/manual/fr/3.3/addons/3d_view/measureit.html
- Free vs paid / licence: Blender built-in add-on, free with Blender.
- Input: a Blender model file (local, private).
- Output: measured lengths in model units, saved alongside the taste profile.
- Fits: Blender pipeline only. Local.
- Limit: measures the model, not the preview. A preview score and a model
  measurement that disagree means the preview was misleading — trust the
  model measurement, and re-check the preview.

### 9. Blender Silhouette Viewer + silhouette overlap check — does the shape read?
- What it does: a live silhouette preview in Blender, so the outline can be
  judged while sculpting or posing, plus a simple overlap check: render the
  model from front/side, cut out its silhouette, and compare it with the
  reference silhouette by overlap (IoU) and by width per height band.
- Source: https://superhivemarket.com/products/silhouette-viewer?search_id=50466076
  (paid add-on, $2.24 shown in that source, Blender 4.5+)
  and https://github.com/doublemover/blendslop/blob/HEAD/blender_blocking/E2E_TESTING_FEASIBILITY.md
  (open silhouette-compare method, IoU threshold example 0.7 in that document)
  and https://github.com/elithril/blender-kiln/blob/HEAD/README.md
  (fidelity-check method: render at the reference camera, measure silhouette
  per height band)
- Free vs paid / licence: the overlap method itself is free to implement in
  Blender/Python. The Silhouette Viewer add-on is paid as shown — check
  before buying; it is a preview aid, not a requirement.
- Input: Blender model + reference silhouette mask from tool 6.
- Output: silhouette overlap score 0.0–1.0, width-per-band differences, and
  a front/side comparison image for the user to eyeball.
- Fits: Blender pipeline only. Local.
- Limit: silhouette overlap rewards a matching outline and hides interior
  detail. Use it with tools 4 and 8, never alone, and never on a clothed
  preview as if it were a body measurement.

### 10. PureRef / BeeRef — the reference board the human actually looks at
- What it does: a floating canvas that stays on top of Blender/Unreal, where
  the taste board previews are arranged by rank — top favorite first, then
  top picks, then honorary mentions — with notes on what to match. The
  system ranks by numbers; the human checks by eye on this board.
- Source: https://www.kosmik.app/blog/pureref-alternatives
  and https://www.refern.app/alternatives/best-pureref-alternatives-linux
- Free vs paid / licence: PureRef is pay-what-you-want (download for $0 in
  that source, $5 suggested), closed source. BeeRef is the open-source
  alternative in that source (GPL, Windows/macOS/Linux, v0.3.3 in May 2024
  in that source). Eagle App is a one-time $34.95 purchase in that source
  for a library + tagging workflow, if a library is wanted instead of a
  canvas. Check current prices before buying.
- Input: preview links/notes only — do NOT copy another artist's model files
  or preview images into a public repo. Keep the board local/private.
- Output: an arranged board, with the user's own notes on each entry
  ("match this silhouette", "not this pose", etc.).
- Fits: desktop beside Blender/Unreal. Local files preferred; cloud-sync
  boards (Kosmik, Milanote in that source) would move previews off-device —
  avoid those for private references.
- Limit: a board is a human check, not a measurement. It does not score,
  and it does not replace tools 1–9. Its job is to stop a good-looking
  number from passing a bad-looking model, and vice versa.

## Wiring plan — preview in, look scores out, tags second

### Step 0 — private only, before any tool runs
- All previews, photos, and measurements live in private/local storage only,
  never in a public repo. Add the folder to `.gitignore` first.
- The taste board file (`taste-board.md`) holds links and plain-words look
  notes only. No preview images are copied into a repo.
- The taste profile file (`taste-profile.json`, template in this delivery)
  holds numbers only: ratios, widths, palette ranges, and similarity scores,
  plus the project link for each entry. No image bytes in the profile.

### Step 1 — take in a preview, the same way every time
1. Take the front preview first, then the side preview if one exists.
   Record: source link, view (front/side), clothed or bare-base check,
   cropped yes/no, pose (neutral vs posed).
2. If the preview is cropped, clothed in a way that hides the silhouette,
   or posed so joints are hidden, flag it and do NOT score body proportions
   from it. A whole-body look score from CLIP/DINOv2 may still be recorded,
   marked as preview-only and low confidence.
3. Never send a private photo to a cloud tool by default. Tools 1–9 in this
   plan all run locally; a cloud step needs explicit approval and a
   deletion check first.

### Step 2 — measure, in this order
1. SAM (tool 6) cuts the figure out → silhouette mask.
2. MediaPipe / RTMPose (tools 4–5) give joint points → ratios against height,
   dropping any point with low confidence.
3. From the mask, width per height band (shoulder, waist, hip, thigh) and
   total area, plus a palette range sampled inside the mask.
4. CLIP / SigLIP 2 / DINOv2 (tools 1–3) give embedding vectors for the preview.
5. FAISS / Qdrant (tool 7) ranks the preview against every taste-board entry
   by embedding distance, and separately by ratio distance (how far each
   measured ratio is from each taste-board entry's measured ratios, once
   those are measured — until then, ratio distance stays empty).
6. Blender checks (tools 8–9) run only on a real model file, never on a preview:
   MeasureIt for exact lengths, silhouette overlap for front/side shape.

### Step 3 — save, in one private file per candidate
For each candidate, save (see `taste-profile.json`):
- project link, creator page wording (verbatim, not relabelled),
- preview view + quality flags (cropped, clothed, posed, confidence),
- measured ratios (or null if not measurable),
- silhouette widths per band (or null),
- palette range (or null),
- CLIP score, SigLIP score, DINOv2 score against each taste-board rank,
- combined look score = average of the available embedding scores, weighted
  by preview confidence — never a single tool alone,
- tag check, second: does the creator page use thick/curvy/fit/muscular,
  human/anthro, rig type? Recorded as page wording, not as a look verdict.
- human check: board position on the PureRef/BeeRef board, and the user's
  yes/no after seeing the preview.

### Step 4 — use look first in the next search
1. Rank new candidates by combined look score against the top 6, with
   Adri weighted highest, then Kiriko, Qhala, Daldri, Conduit, Melanie —
   weights are the user's rank order, not equal votes.
2. Only then filter by tags: adult female, human or anthro, rig/morph
   quality, bare base checkable, SmutBase first where the user set it.
3. A candidate that scores high on look but fails the model check (no bare
   base, no rig, thin in the model, blocky) is dropped, and the reason is
   recorded. A candidate that scores low on look but has perfect tags is
   not promoted over a high-look candidate — that is the whole point of
   this correction.
4. Every new pick the user confirms is added to the taste board as a
   confirmed pick, with its measured ratios, so the board gets sharper
   over time instead of staying frozen at these 9 entries.

### Step 5 — what "wired up" means for these tools (not yet done)
A tool counts as wired up only when: it runs locally on a preview the user
actually sent or linked, its output lands in `taste-profile.json` for that
candidate, and the ranking it produces is shown to the user before any
model is bought, downloaded, or built from it. Research and a tool list
alone are not wiring. Blender/Unreal install is still a separate blocker
for tools 8–9, and a phone/web build of tools 1–4 still needs a tested
WebAssembly/Python path before it is called phone-ready.

## Limits — read before trusting a score

- A preview image is not a model file. A look score from a preview is an
  estimate. The model check (rig, bare base, triangle count, physics) still
  decides.
- Embedding scores are sensitive to pose, outfit, lighting, and crop.
  Two previews of the same model in different poses can score differently.
  That is why ratios + silhouette + human board check are required alongside
  embeddings, and why low-confidence previews are flagged, not averaged away.
- Colour/palette is a value, not an identity label. Do not label a person's
  ethnicity or a character's skin tone from a sampled colour, and do not
  override a creator page's own wording with a sampled value.
- Visual tools do not create consent. A close look match to a real person
  does not approve building, publishing, or sharing that person's likeness.
  A real-person likeness needs that person's documented approval for that
  specific person and use, before publishing or sharing, even if the look
  score is high. Private testing and public sharing are different decisions.
- No tool in this list copies, re-uploads, or redistributes another artist's
  model files or preview images. Links and numbers only, private storage only.
