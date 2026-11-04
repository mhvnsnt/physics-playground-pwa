# Top way to make a rigged, physics-ready adult female game character — photo-to-model comparison

Research only. Web search only, no downloads, no sign-ins, no built likeness of any real person.
Plain technical terms, no graphic detail. Prices and credit counts are from secondary
comparisons checked in November 2026 — re-check the vendor page before buying, they change.

## Verdict first

There is no tool today that turns one photo into a finished, physics-ready hero character
in one click. The honest ranking is:

1. **Fastest usable start: Meshy character creator** — one photo or text prompt to a
   rigged, textured full-body mesh in minutes, FBX/GLB out to Blender/Unreal.
   Good for a preview, a background character, or a proportion reference.
   Not a finished hero: no proper face-slider rig, no jiggle/softbody chains,
   no collision proxies, no phone LOD out of the box.
2. **Best AI mesh quality: Rodin / Hyper3D Gen-2.5** — clean quad topology,
   T-pose or A-pose option, full PBR texture set. Best raw mesh to rebuild from,
   but rigging is a separate step, not native in the same way.
3. **Best high-quality final character: AI mesh as reference only, then rebuild
   on a clean parametric base** — MPFB first, or Daz Genesis via Diffeomorphic
   if legally owned. Shape with sliders, add a Rigify rig, face sliders,
   jiggle/softbody chains one at a time, simple collision shapes, phone version,
   then export to Unreal and to web. Slower, but it is the only route that
   gives the same skeleton, same bone map, same physics profile, and a
   clean, reusable base for every later character.

A print-only file (for example a small print figure, or a bust only) is not a
game character at all: it has no full body, no rig, and no animation. Do not
count it as a replacement for a rigged model.

## 1) AI image-to-3D / text-to-3D tools

### Meshy — fastest full pipeline in one place
- https://www.meshy.ai/3d-tools/realistic-character-generator
- Input: single front-facing photo, or text prompt, or multi-view concept art.
- Output: textured full-body mesh, auto-rigged humanoid (and quadruped in the
  web app), 600+ animation presets, FBX / GLB / OBJ / BLEND / USDZ export,
  plugins for Blender, Unity, Unreal.
- Rig: yes, body rig. Face rig: no complete ARKit-52 / FACS face rig out of
  the box — face blendshapes still need a Blender / VRM step.
- Cost found: free to start, 100 credits/month, free-plan output CC BY 4.0
  (credit Meshy); Pro about $20/month, about 1,000 credits, a textured model
  about 30 credits, rigging free in the web app, metered through the API.
- Limits: single-photo back and sides are inferred, not measured; topology
  and UVs usually still need a cleanup pass for a hero character; free-plan
  terms are not the same as paid ownership.

### Tripo 3D — cheapest credits at volume, good iteration
- https://www.tripo3d.ai/blog/explore/single-view-image-to-3d-limitations-and-fixes
- Input: single image, multi-view, or text. Version 3.0/3.1 adds auto-retopology,
  mesh optimisation, segmentation and texture repaint tools.
- Output: textured mesh, GLB/FBX, with a paid Uni-Rig / auto-rig step.
  Seven skeleton types are reported (biped, quadruped, avian, serpentine and
  others), with bone naming for Mixamo, Unity, Unreal and VRM.
- Rig: yes, but gated. Free plan: no auto-rig; paid tiers from about $12–$20/month
  in different comparisons. Rig cost reported as 20 credits in the web app,
  25 credits through the API, plus 10 per retargeted animation. Free-plan
  models are reported as public and non-commercial.
- Cost found: Pro about $20/month for about 3,000 credits, versus Meshy
  Pro about 1,000 credits for the same price in the same comparison.
- Limits: same single-view problem as every tool — the back is invented;
  generated topology is not always a drop-in replacement for a hand-cleaned
  mesh; a detailed HD generation can use 100+ credits; hair, teeth and
  eyelids often come through fused and need separation.

### Rodin / Hyper3D Gen-2.5 — best raw mesh quality
- https://hyper3d.ai/use-cases/character-design
- Input: single photo, multi-view, or text. Multi-image fusion is a strength.
- Output: textured mesh with clean quad topology, full PBR set (base colour,
  normal, metallic, roughness, ambient occlusion, opacity, emissive, height),
  GLB / FBX / OBJ / USDZ / STL, polygon budget control, T-pose or A-pose option.
- Rig: not native in the same way as Meshy/Tripo in the sources found.
  One comparison says auto-rigging was still coming soon, another says a
  newer command-line tool can rig and animate. Treat rigging as a separate
  step (Mixamo / AccuRIG / Rigify) until the current Rodin page is re-checked.
- Cost found: generate free, pay to download; Creator plan about $30/month
  ($24 yearly in one source), about 50 credits a run, 4K texture add-on extra.
- Limits: 2–5 minute generation in tests, raw topology still needs cleanup
  for a hero asset, and a high triangle count (up to 2M) is the opposite of
  a phone version — it must be decimated to a hero limit.

### Hunyuan3D 2.0 / 2.1 (Tencent) — best open-source texture
- Source comparison: https://github.com/dbdnjstjr32-oss/image-to-3d-studio/blob/HEAD/docs/MODEL_COMPARISON.md
- Input: single image in 2.1; a multi-view variant (2mv) takes labelled
  front/back/left/right views.
- Output: mesh plus PBR texture, reported as best-in-class texture painting
  at maximum settings in that comparison.
- Rig: no. Face rig: no.
- Cost / hardware: open weights and training code under the Hunyuan Community
  licence, but that comparison flags territorial restrictions (EU, UK and
  South Korea excluded at the time of writing) and use conditions — verify
  jurisdiction and use before enabling it. About 10 GB VRAM for shape,
  21 GB for texture painting, 3–8 minutes in one comparison.
- Blender/Unreal fit: export a mesh, then rig in Blender as in section 3.

### TRELLIS / TRELLIS.2 (Microsoft Research) — best open-source image fidelity
- Source comparison: https://github.com/dbdnjstjr32-oss/image-to-3d-studio/blob/HEAD/docs/MODEL_COMPARISON.md
- Input: single image, or up to about 16 views in TRELLIS.2.
- Output: clean, remeshed, PBR-textured GLB in one pipeline, up to 1536³
  effective resolution in that comparison.
- Rig: no. Face rig: no.
- Cost / hardware: MIT licence, no territorial or commercial limits in that
  comparison. About 16 GB VRAM in fp16/low-resolution, about 24 GB at full
  settings, 1–3 minutes.
- Blender/Unreal fit: best open-source mesh to rebuild from, then rig in Blender.

### InstantMesh — fast open-source baseline, now superseded
- Input: single image, multi-view diffusion in the background.
- Output: textured mesh, about 1 minute, about 12–16 GB VRAM in comparisons.
- Rig: no. Face rig: no. Texture is partial compared with Hunyuan/TRELLIS.
- Verdict: useful for a quick test or a low-cost local run, but the June 2026
  comparison above lists it as superseded by TRELLIS.2 and Hunyuan3D-2.1
  for quality work.

### TripoSR — lightest open-source fallback
- MIT licence, code and pretrained model, about 3.5 GB VRAM, under 0.5 seconds
  on an A100 in one report. Output is a mesh from a NeRF-style reconstruction
  with vertex colours, not a UV-textured mesh. Shape only, no rig, no face rig.
  Useful to test the idea on a weak machine, not for a final character.

### Other names found in the same comparisons
- Ludo: browser workflow, rigged animated characters, 3 rig types, engine
  bone naming, about $20/month in one comparison — not independently
  verified here, re-check before use.
- 3D AI Studio: 20+ engines behind one subscription in one comparison —
  not independently verified here.
- Kaedim: human-checked assets for studios, from about $400/month in one
  comparison — studio price, not a beginner route.
- MetaHuman From Custom Mesh (Unreal): the exception for faces. Load a sculpt,
  scan or AI mesh, auto-solve, and it fits standard MetaHuman topology to
  your shape, giving a real face rig. Unreal-only, needs a MetaHuman project,
  and a Blender DNA step for Blender work is paid in one source. This is
  the closest thing to a face rig from an AI mesh, but it does not give
  body jiggle/softbody or a phone version by itself.

## 2) Photo-to-character workflow — what helps, what does not

### What actually helps
- Neutral standing pose, full body in frame, plain background, even lighting,
  no occlusion of hands or feet, same pose and lighting across views.
- Front + side + back in the same session. Front alone leaves depth ambiguous;
  front + side removes most of the depth ambiguity; back removes the invented
  back. Returns shrink fast after three views until full photogrammetry.
- Face front + three-quarter + side, neutral expression first, then a small
  set of clear expressions for face-slider reference.
- Proportions as ratios, not guesses: height as the unit, then shoulder width,
  waist width, hip width, chest width, belly depth, thigh width, upper-arm
  width, leg length, neck length, eye spacing, nose width, lip shape, jaw width.
  Write the ratios down and match them with sliders on a clean base.
- A scale reference in frame, and real measurements where you have them.
  A corrected arm span tracks and animates better than a beautiful mesh
  that was never scaled.

### What does NOT help, however good the photo looks
- A single posed, cropped, or action photo. The model has no depth data from
  one flat image, so it must guess depth, scale, and every hidden surface.
  Tripo's own guide puts it plainly: single-view generation fundamentally
  struggles with depth ambiguity and hidden geometry, the back is a complete
  fabrication, and assuming symmetry is dangerous.
- Loose clothing, occlusion, clutter, or different poses between views.
  The model will fuse, flatten, or invent the missing parts.
- A single photo, whatever its content, as a bare base. One photo shows
  one front surface only. It does not give: a clean topology with the same
  vertex count on every shape, separate hair/eyes/teeth/eyelids, a clean
  seamless skin texture, a UV layout that survives posing, a skeleton, or
  a face rig. A photo texture is a projection with lighting and shadows
  baked in — it falls apart at seams and on inferred geometry. It is not
  a clean bare base texture, and it must not be pasted on as one.
- Back/side guessing in general: published single-image human work notes
  over-smooth surfaces and blurry textures, particularly lacking detail
  at the back, and proxy-mesh fitting (SMPL / SMPL-X / FLAME) can fail
  under extreme or highly articulated poses.

### The true full-scan alternative, for contrast
- Photogrammetry: 50–150 overlapping photos circling the subject at three
  heights, or 60–150 images in one guide, 45–120 minutes to a riggable mesh
  on a phone workflow, plus retopology. Tools: RealityScan (Epic, free under
  $1M revenue in one source), Meshroom (open source, needs a GPU for full
  quality), Polycam / RealityScan Mobile on a phone.
- A multi-camera scan booth: 60–120 synchronised cameras, 10–30 minutes,
  very high accuracy, but cost and access, and still needs retopology.
- This is measured data, not guessed data — which is exactly why it is
  slower and harder than a one-photo AI guess, and why one photo can
  never honestly be called a scan.

## 3) Best combined pipeline — fastest to highest quality

### Tier 0 — fastest, minutes, preview only
1. Meshy (or Tripo) from one clean front photo or a text description.
2. Auto-rig in the same tool, export FBX/GLB.
3. Preview in Blender/Unreal, check front, side, back, hands, feet.
4. Use as a background character, a pose reference, or a proportion check.
   Do not call this a hero, do not add physics chains to it and expect
   them to behave — the topology, weights and face are not built for it.

### Tier 1 — fast + decent, first character about 1–3 hours, faster after
1. Generate with Rodin (best mesh) or Meshy/Tripo, in T-pose or A-pose,
   with a quad budget that Blender can edit.
2. Put that mesh side-by-side in Blender with a clean MPFB base.
3. Match the AI mesh's proportions with MPFB sliders, one slider at a time,
   front AND side, writing values down. Save the combination as the
   project's own preset name (body-type preset names are yours, not a
   creator label, unless a creator page actually uses that wording).
4. Clean the MPFB mesh: apply scale/rotation, remove duplicate vertices,
   no holes, feet on the ground, same facing every time.
5. Rigify rig, weight-paint test at every joint limit, fix shoulders/hips.
6. Face: ARKit-52 shape keys on the MPFB base, tested at 0 / 0.5 / 1.0.
7. One jiggle chain first, measured (bounce frequency, settle time, no
   clipping), then the rest, one chain at a time, never stacked systems.
8. Collision: capsules/spheres on bones only, never the render mesh.
9. Phone version from the same skeleton: hero 50k triangles or less,
   1K textures, same shape-key names where possible.
10. Export twice from the same file: FBX to Unreal (baked keyframes,
    IK Retargeter to Manny/Quinn once per source rig type), GLB to web/phone
    (same bone map, Meshopt only, no second compressor).

### Tier 2 — highest quality, half a day to days per hero
Tier 1 plus: hand sculpting on the clean base for face and body details
the sliders cannot reach, hand-fixed weight painting, per-model clipping
tests at every face and body slider extreme, per-chain stiffness/damping/
mass/stretch-limit values measured in a lab preview (not copied from
another character), and walk/jump/bounce/dance tests logged before the
character is called done. Daz Genesis via Diffeomorphic (only if legally
owned, morphs imported BEFORE Rigify) can replace MPFB as the base in
this tier, with the same rig, face, physics and export steps after it.

### Beginner order (first week, in order)
1. Three MPFB characters differing only in sliders, export GLB.
2. Rigify one, pose it, fix hip/shoulder weights, export FBX to Unreal.
3. Five face + five body shape keys, tested at 0 / 0.5 / 1.0.
4. One jiggle chain, measured, then add the rest.
5. Rebuild one AI mesh's proportions on an MPFB base and keep the MPFB
   version as the game character. The AI mesh stays as reference only.

### Time / effort tradeoff, in plain words
- AI mesh alone: minutes, but you pay later in cleanup, rigging, face work,
  physics and phone optimisation — or you accept a soft, guessed back and
  a face that cannot express properly.
- AI mesh + MPFB rebuild: a few hours the first time, then much faster,
  because the base, rig, face and physics profile are reused.
- Hand-built hero on a clean base: slowest, but the only route where every
  slider, chain and collision shape is measured and reusable for the
  next character.

## 4) Privacy workflow — photos and references

- Private/local storage only, never in a public repo. Suggested layout,
  with a code name where possible: `private-refs/<character-code>/front.jpg,
  side.jpg, back.jpg, face-front.jpg, face-side.jpg, notes.txt` — ratios
  and landmarks in `notes.txt`, not a person's name in the filename
  unless that is unavoidable for the private client file.
- Add that folder to `.gitignore` before any photo or model file lands
  near a repo. Model files, photos, cookies and keys never go into a
  public repo — the same rule as for every other model file in this project.
- Local-first processing: use a local open-source model (TRELLIS, Hunyuan3D,
  TripoSR) or Blender on your own machine where possible. A cloud AI
  generator means the photo leaves your device — read its terms, check
  whether it stores, trains on, or deletes the upload, and delete the
  upload when you are done. Do not upload a photo to a third-party face
  service by default.
- Permission: only use photos you have permission to use for this purpose.
  For a real person, a private build stays private, and publishing, selling
  or sharing that person's likeness needs that person's documented approval
  for that specific person and that specific use. A verbal claim of approval
  is not documentation, and it is not treated as verification here.
- Adult only, no exceptions. Nothing in this pipeline is for a minor, and
  no reference set for a minor is to be collected or stored.
- References guide slider values and sculpting only. They are not pasted
  as a texture, not an AI training set by default, and not a finished
  character by themselves.

## Sources used
- Meshy character creator: https://www.meshy.ai/3d-tools/realistic-character-generator
- Tripo single-view limits: https://www.tripo3d.ai/blog/explore/single-view-image-to-3d-limitations-and-fixes
- Rodin character design: https://hyper3d.ai/use-cases/character-design
- Open-source comparison (TRELLIS.2 / Hunyuan3D-2.1 / TripoSR):
  https://github.com/dbdnjstjr32-oss/image-to-3d-studio/blob/HEAD/docs/MODEL_COMPARISON.md
- MPFB: https://3dxdev.com/tools/mpfb/
- Single-image human avatar limits (MPI): https://is.mpg.de/ps/talks/full-body-avatars-from-single-images-and-textual-guidance
