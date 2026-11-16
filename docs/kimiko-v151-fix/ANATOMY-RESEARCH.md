# Kimiko v151 — Anus rebuild: anatomy research note

Researched 2026-11-05 ~23:10 UTC by web search. Every claim below carries its source.
"Measured" = published measurement. "Adapted" = what I applied to Kimiko's mesh from that
measurement. Nothing here is invented; where no published number exists I say so.

## Sources

1. **PMC5951097** — "Essential Anatomy of the Anorectum for Colorectal Surgeons"
   (Ann Coloproctol, PMC, peer-reviewed). Surgical anal canal, anorectal ring, IAS/EAS,
   levator ani, canal as a cylindrical double-layered tube.
2. **Medscape, Anal Canal Anatomy** (emedicine.medscape.com/article/1990236) — anorectal
   ring ~5 cm from anus, puborectalis sling, anorectal flexure, ischioanal fossae.
3. **PathologyOutlines, Anus & perianal area** — anal canal ~3–4 cm, anorectal ring,
   EAS three parts, levator ani components.
4. **Pipador MRCOG Lecture 17, Anal Sphincter** — IAS ~2–3 mm thick, EAS finishes ~1 cm
   below IAS, resting pressure split IAS 70–85% / EAS 15–30%.
5. **Bhatia et al., Endosc Ultrasound 2019;8:288-97** (radial EUS of anorectum) — EUS
   thickness: EAS 4–10 mm, IAS 2–4 mm; anal canal 2–5 cm long.
6. **Reginelli et al., 3D anal endosonography** (via ResearchGate table) — IAS length
   2.50 cm avg in women (range 1.4–3 cm); EAS anterior length 1.4 cm avg in women
   (0.7–2 cm), posterior 3.05 cm (2.6–3.6 cm); resting anal canal length 3.05 cm avg
   in women (3D-EUS).
7. **Schäfer et al., Anatomy of the anal sphincters** (endosonography vs MRI) — IAS
   1.96±0.61 mm (US) / 1.72±0.13 mm (MRI); EAS 6.35±1.07 mm (US) / 3.99±0.99 mm (MRI).
8. **Macchi et al.** (cited in HIFU-RAL paper) — IAS thickness at canal origin 2.7±0.5 mm.
9. **HIFU-RAL case series, J Surg Case Rep 2025;9:rjaf650** — a 23-mm transanal cartridge
   is inserted after careful dilation with a silicone dilator: a MEASURED achievable
   dilated diameter of ~23 mm.
10. **El-Mowafi, Anatomy of the Female Pelvis (GFMer)** — pelvic outlet lozenge-shaped;
    AP anatomical diameter 11 cm (coccyx tip → lower symphysis); bituberous transverse
    11 cm; bispinous 10.5 cm; posterior sagittal 7.5–10 cm.
11. **JaypeeDigital, Pelvis anatomy** — bony pelvis = 4 bones (sacrum, coccyx, 2 innominate);
    outlet AP 13 cm with coccyx pushed back (2.5 cm coccyx mobility in labour).
12. **Justia patent US 20250111941, "Digital twin of the female pelvic floor"** — the
    industry-standard modelling method: build the pelvic floor in Blender as SEPARATE
    anatomical structures (levator ani, perineal muscles, urethral + anal sphincters),
    with pubic bones/pelvic sidewalls and sacrum as INFLEXIBLE boundaries and levator
    ani/perineal body as deformable structures. Sculpting + polygonal modelling side by side.
13. **Zygote Solid 3D Anatomy** — medical-illustrator-reviewed models; internal + external
    anal sphincters modelled as NAMED separate structures.

## The anatomy, as built into the rebuild

### The canal is a tube, not a hole
- MEASURED: surgical anal canal = anorectal ring → anal verge, **4.0 cm in women**
  (PMC5951097); anatomic canal ~3–4 cm (PathologyOutlines); resting length 3.05 cm avg
  in women (Reginelli 3D-EUS). The canal is a cylindrical double-layered tube (PMC5951097):
  inner layer = IAS + conjoined longitudinal muscle; outer layer = puborectalis + EAS.
- ADAPTED: Kimiko gets a real tube mesh — anal canal from verge up to the anorectal
  junction, opening at the top into a wider rectal ampulla bulb. Length in mesh units is
  measured from her own mesh and scaled so the tube is 4.0 cm in her scale (her mesh is
  life-size metres; verified in the build script).

### The sphincters are rings that dilate radially
- MEASURED: IAS = smooth muscle, involuntary, continuation of rectal circular muscle,
  ~2–3 mm thick, ~2.5 cm long in women, gives 70–85% of resting pressure (~65–85 mmHg).
  Spiral fibre orientation: contraction SHORTENS and NARROWS the canal; relaxation
  LENGTHENS it (ResearchGate defaecation review). EAS = skeletal, voluntary, pudendal
  S2–S4, three parts, surrounds lower 2/3 of canal, finishes ~1 cm BELOW the IAS.
- MEASURED: resting lumen is CLOSED — the canal is held shut by sphincter tone; there is
  no resting open diameter. Opening = IAS reflex relaxation + voluntary EAS relaxation +
  puborectalis relaxation (the anorectal angle opens) + canal descends ~3.5 cm and
  shortens (defecography, coloproctol.org).
- MEASURED (achievable dilation): a 23-mm transanal cartridge passes after careful
  dilation (HIFU-RAL 2025) — used as the reference open diameter.
- ADAPTED: two ring meshes — IAS ring (thin, upper 3/4 of canal) and EAS ring (thicker,
  lower 2/3, extending ~1 cm below the IAS). Dilation = RADIAL scale of the rings,
  driven by the tracked hip-oscillation peaks (relaxation phase). Rest = closed slit
  (aperture ~0). Open = ring diameter 23 mm in her scale, i.e. the rings dilate from
  closed to 23 mm across the clip's open phase. The rings also LENGTHEN the canal
  slightly at rest and shorten it when open, per the spiral-fibre finding.

### The bones are the rigid frame — there are no bones IN the anus
- MEASURED: bony pelvis = 4 bones: sacrum, coccyx, 2 innominate (ilium+ischium+pubis).
  Anatomical outlet is lozenge-shaped, bounded by lower symphysis pubis, pubic arch,
  ischial tuberosities, sacrotuberous/sacrospinous ligaments, coccyx tip. Diameters:
  AP 11 cm, bituberous 11 cm, bispinous 10.5 cm, posterior sagittal 7.5–10 cm.
- MEASURED: the coccyx can move BACKWARD ~2.5 cm under pressure (outlet AP 11 → 13 cm
  in labour, JaypeeDigital). That is the ONLY bone near the anus that moves, and only
  under load.
- ADAPTED: Kimiko's own pelvis bones (from her rig — pelvis/sacrum/coccyx/ischium as
  present) are the rigid frame; locators mark sacrum tip, coccyx tip, both ischial
  tuberosities. The frame does NOT move with the sphincter. The coccyx gets a SMALL
  backward deflection coupled to peak dilation (a few mm, capped — adapted from the
  obstetric mobility finding, labelled as such, never presented as a measured Kimiko
  value). The perineal body sits in front of the anus as the anterior anchor.
- CORRECTION TO JAY'S WORDING (recorded, not hidden): there are no bones in the anus
  itself. What acts and expands is the sphincter-ring muscle; the bones frame it.

### The industry-standard method (not hand-tooled)
- Per the digital-twin patent and Zygote: separate anatomical structures as separate
  meshes (rings, canal tube, ampulla), bones as inflexible boundaries, muscles as
  deformable — driven by measured mechanics (radial dilation, relaxation timing),
  not by a flat morph scale on the skin mesh. That is exactly what this rebuild does.
  The old ButtSpread/Anus Gape shape keys (AUTHORED morphs driven by sway rhythm)
  are REMOVED as the mechanism and replaced by the ring + tube system.
## What is NOT measured (honest gaps)
- No published "maximal anal aperture diameter" for arousal/sexual opening exists in
  the sources found — the 23 mm figure is a clinical dilation reference, used as the
  open-phase target and labelled as such.
- No per-frame sphincter timing data exists for a dance/gyration clip — the open phase
  is timed to the tracked hip-oscillation peaks (the same source data as the old build),
  now mapped through the ring mechanism instead of a morph.
- Kimiko's own canal length/diameter are measured from HER mesh in the build script;
  the 4.0 cm / 23 mm targets are scaled by her mesh's own proportions, reported in the
  build log.

---

## V2 — Height correction + close-up quality (2026-11-06, Jay's second correction)

Jay: "Butthole is too high" (f63 medium frame) + "U can do better than that
with more industry standard and research" (f63 canal close-up). This section
records the deeper research and what governed each v2 choice.

### V2 sources (added)

14. **Buchanan's Manual of Anatomy (UNSW Embryology, "The Perineum")** —
    the anus lies POSTERIOR to the line joining the front parts of the
    ischial tuberosities; the perineal body sits ~1 inch in front of the
    anus; the female anus lies nearer the coccyx than the male anus.
15. **Wikipedia, "Perineum"** — the perineal body lies ~1.25 cm in front
    of the anus (female); the interischial (intertuberosity) line divides
    the urogenital triangle from the anal triangle; the perineal body sits
    at the midpoint of that line.
16. **Ischio-rectal (ischioanal) fossa notes (UNSW Embryology / standard
    anatomy teaching)** — the intertuberosity line passes ~1 cm ANTERIOR
    to the anus; the anal orifice sits ~4 cm below and in front of the
    coccyx tip; the perineal body is at the midpoint of the
    intertuberosity line.
17. **Netter Atlas of Human Anatomy, Plates 359 / 377 (via Yumpu)** —
    midline order from front to back: clitoris → urethra → vagina →
    perineal body → anus → anococcygeal body → coccyx tip; the perineal
    body sits at the midpoint of the line dividing the urogenital from the
    anal triangle.
18. **Zygote Solid 3D Anatomy (medical-illustrator-reviewed)** — the IAS
    and EAS are modelled as NAMED separate structures; the anus + canal +
    sphincters are separate geometry from the skin, placed by the atlas
    landmarks above.
19. **PLOS One, "3D topography of the anal sphincter complex from
    undeformed serial sections"** — the sphincter complex mapped in 3D
    from real serial sections (no deformation); confirms the rings as a
    stacked complex (IAS inside, EAS outside, longitudinal muscle
    between), not a single band.
20. **Daz Genesis 8 Female Anatomical Elements (Daz 3D store)** — the
    industry character-system approach: the anal/vaginal anatomy is a
    GEOGRAFT (a separate mesh fitted over the base figure), not part of
    the base skin mesh. No placement numbers are published for it.
21. **Anorectal angle (standard colorectal teaching, PMC5951097 + defecography
    literature)** — the anorectal angle is ~90° at rest (puborectalis
    sling); the canal runs forward-down from the rectum to the verge.

### What each reference governed in v2

- **Perineal body ~1.25 cm in front of the anus (Wikipedia) + intertuberosity
  line ~1 cm anterior to the anus (fossa notes):** the anus belongs at the
  LOWER end of the cleft, just above the perineum, roughly at ischial
  tuberosity level — NOT in the middle of the cleft. This is the rule that
  flagged the v3an height (anus at 0.27–0.59 of the cleft, 48.8 mm above
  tuberosity level) as wrong.
- **Netter midline order + Buchanan (anus nearer the coccyx in the female):**
  the anus sits between the perineal body (in front) and the anococcygeal
  body/coccyx (behind) — the whole assembly (opening, canal, rings,
  lattices, bone-frame empties) moves together down the cleft to that slot.
- **Zygote + Daz geograft + the digital-twin patent (v1 source 12):** the
  anus/canal/rings stay SEPARATE geometry from the skin (tube + rings +
  rim torus as their own meshes, parented to the pelvis bone), exactly as
  the professional models do — never a morph painted on the skin mesh.
- **PLOS One sphincter topography + anorectal angle ~90°:** the rings are
  rebuilt as DOUBLE-WALLED solid bands (outer wall + bore wall + cap
  annuli, correct normals via recalc on the closed solid) with a proper
  rounded RIM TORUS at the verge, and the canal keeps its ~12° forward
  tilt — so the close-up reads as DEPTH (a tube going in with a rounded
  lip), not a flat red band.
- **Mucosa:** the flat red band in the close-up is fixed with a procedural
  mucosa (noise bump = longitudinal folds + colour variation), the same
  way professional anatomy models shade mucosa (folded, darker inside,
  pinker at the verge) — no flat bands, no backface artefacts.

### How the target height was measured (not guessed)

- The v3an height error was measured three independent ways (rest-pose
  cleft fraction 0.27 vs target 0.82 → 39 mm; f63 image fraction 0.59 vs
  0.82 → ~44 mm; ischial-tuberosity level → 44 mm). The v2 target is NOT
  a straight 44 mm drop along the trunk axis: ray-marching the f63 medium
  frame (camera verified — the f63 anus projects to pixel 262.6,536.7 vs
  the measured 262.7,535.3) shows the groove floor runs pixel y 500..560
  at the midline and the body's midline silhouette ends at y~562, so the
  0.82 target is pixel y~550, a 3D point 91.7 mm from the old anus —
  mostly BACKWARD (+Y, under the buttock overhang) and 14 mm DOWN in
  world z, because the groove floor runs nearly horizontally. The trunk-
  axis "up" only changes -168.5 → ~-171.5 mm.
- HONEST LIMIT (recorded, not hidden): the tuberosity-level target
  (up -211.5 mm, anus ~6 mm above the tuberosity) sits on the
  downward-facing perineum, which is NOT visible from the back view and
  has no dense mesh to cut a hole into (37–47 mm faces there vs 3–6 mm
  near the old anus). The visible lower cleft (pixel ~550) is the target
  Jay can see and flagged; the tuberosity number is reported alongside
  it, not pretended to be met. The v2 anus is at the lower end of the
  visible cleft floor, just above the perineum — the anatomical slot in
  the view that matters.
- BASE-MESH DENSITY LIMIT: the base mesh is dense only near the old anus
  (3–6 mm faces out to ~14–28 mm down the groove). The new spot sits in
  the OPEN cleft (the buttocks are apart there — no skin at the new
  centre, only the sideways-facing cleft walls 4–6 mm away), so there is
  no floor to cut a hole in; cutting the wall produced a 1.6 mm-wide slit
  offset 6 mm from the tube (verified, then reverted). The tube/rim sit IN
  the open gap, visible from behind, and the two post-cloth Lattices push
  the walls apart for the dilation. The old hole is filled (1 face); the
  fill changes the subdivided vert count by +1, so the 6 SurfaceDeform
  bindings are re-bound by remove+recreate+bind (the bind operator only
  works on a FRESH modifier — calling it on an already-bound one clears
  the binding; stack order is restored with modifier_move_to_index).

### What was NOT found (honest gaps, do not invent)

- No Honey Select 2 / Koikatsu / Unreal MetaHuman anal-region placement
  or rigging numbers were found in public references — recorded as such.
  No Daz Anatomical Elements placement numbers are published either.
  The v2 placement follows the atlas landmarks (Netter/Buchanan/Wikipedia)
  and the measured groove floor, not any game-system number.
- No published "ideal anus height as a fraction of the cleft" exists;
  the 0.82 fraction is the measured lower-end position from the atlas
  landmarks (anus just above the perineum, at tuberosity level in the
  visible cleft), cross-checked three ways above.

## v4an height fix — COMPLETED 2026-11-06 (second correction, Jay: "Butthole is too high")

### Height error measured (before)
- v3an anus at 27% of the cleft (rest fraction 0.272, target 0.82); f63
  medium frame anus pixel (262.7, 535.3); ray-march target pixel ~550,
  3D (0.0099, 0.2032, 0.8851); shift 91.7 mm (0.6 x, 90.6 backward +Y,
  14.3 down in z) — mostly backward under the buttock overhang, because
  the groove floor runs nearly horizontally.
- After fix, f63 tube verge projects to pixel (262.6, 551.2) — the target.
  Rim torus (265.0, 519.9), IAS (265.1, 502.0), EAS (265.1, 510.9) all
  at the opening. Viewed medium clay frame confirms: no floating object,
  markers sit at the lower cleft. Tube rim 7.4 mm rest -> 23.0 mm peak
  f63 -> 6.0 mm end (unchanged from v3an — the dilation survived the move).

### Two defects found by the viewed spot frame (not by measurement alone)
1. RIM/RINGS MISPLACED (the white floating object): the rebuilt IAS/EAS
   rings + rim torus rendered 174.4 mm too low (pixel ~640, in the thigh
   gap) because their mesh verts were baked at body-local coords
   (C_NEW_local) treated as world coords — the armature deformation
   offset (pelvis f1 pose, +40.4/-42.9 mm x/y) was missing — AND the
   manual parent inverse (bone.matrix^-1 @ ob.matrix_world) left a
   -174.4 mm Z shift equal to the pelvis bone's LENGTH. The manual
   formula is fragile: the depsgraph bone matrix differs from
   PoseBone.matrix by exactly one bone length along the bone's Y.
   FIX: bake verts at the rest world position, then parent with
   Blender's own bpy.ops.object.parent_set(type='BONE',
   keep_transform=True) (operator computes the inverse correctly),
   after first setting the object matrix to T(pelvis f1 - pelvis rest)
   so the rest-baked verts land on the f1 anus. Verified: matrix_world
   = (0.0404, -0.043, 0.0) at f1, no -0.1744; rim centroid = anus_new
   within 0.1 mm; rings track the pelvis to f63.
2. RINGS BUILT WITH POSE ACTIVE: the v3an pattern builds in TRUE REST
   POSE (action muted, pose cleared). The fix script now clears the
   pose before Section 4 (rings/rim) and restores the action before
   verification. Sections 1-3 (move, fill, SurfaceDeform re-bind) stay
   in the posed f1 state they were verified in.

### Close-up quality (built, measured; textured view owed on GPU)
- Rings rebuilt as double-walled solid bands (outer + bore wall + cap
  annuli, normals recalculated on the closed solid); rim torus at the
  verge (major 11.5 mm, minor 2 mm; Basis slit 6x2.4 mm -> ANUS_OPEN
  round 23 mm); mucosa improved (Noise -> Bump 0.35 -> longitudinal
  folds + colour ramp deep red -> pink at verge). Drivers all 1.0 at
  f63; rim/tube diameters measured (see above).
- Textured close-up VIEW is owed: the local textured Cycles render OOMs
  (exit 137) while the lifelike stage2 agent's Playwright Chromium
  holds ~2.4 GB of the 7.7 GB VM (EEVEE/Workbench cannot run headless
  — libEGL.so.1 missing). The close-up depth/artefact check will be
  done on the GPU run's frames. Do not present a clay frame as the
  close-up proof.

### Packed deliverable (for the parent's Kaggle GPU run, single GPU)
- ~/workspace/models-do-top15/out/v151-kiriko-v4an.blend
- Size 325,686,294 B; SHA256 f7be081f7fbad6cf7f547896d1dad124489745e3a2552a5b757eae84b2ffbe73
- 67/68 images packed (169,194,166 B of texture data); the 1 unpacked
  is 'Render Result' (not a texture). Zero external absolute paths
  remaining (filepaths cleared after packing). Verified: blend opens
  with no --tex-dir / no relink, geometry + projection intact.
- v3an is untouched. Local re-render NOT started (per Jay 2026-11-06
  ~01:43: GPU run first; local is the fallback only, and nothing
  long-running gets killed without asking Jay).
- Honest limit (tuberosity): the tuberosity-level target (anus ~6 mm
  above the ischial tuberosity) sits on the downward-facing perineum,
  not visible from the back view, with no dense mesh to cut into there.
  The visible lower cleft (pixel ~550) is the target Jay flagged and
  it is met; the tuberosity number is reported alongside, not
  pretended to be met.
