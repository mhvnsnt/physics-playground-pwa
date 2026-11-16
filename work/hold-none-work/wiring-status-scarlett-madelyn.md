# Wiring status — Scarlett & Madelyn (Physique Lab)

Private, consensual adult NSFW M-rated sandbox, adults only. This job does NOT
push to GitHub. Everything below is a workspace deliverable for the parent to
push. **Nothing in this doc is "landed" until the parent pushes it and then
re-reads the repo HEAD and confirms the exact files are there.** See
"NOT LANDED" at the bottom.

## 1. Measurements (re-measured in Blender 5.2, not copied)

Source files pulled from `mhvnsnt/physics-playground-pwa` `examples/` via the
GitHub connector (private repo — unauthenticated raw fetch 404s; the
connector's download route was used, byte-exact sizes confirmed on download).

| Model | Source file | Source bytes | Meshes | Source verts / tris | Armature / bones | Embedded actions | Embedded images |
|---|---|---|---|---|---|---|---|
| Scarlett | `examples/scarlett/Scarlett.glb` | 20,732,212 | 9 | 88,641 / 145,518 | RIG-SCARLETT / 1,111 | 0 (NONE) | 16, all embedded, all with pixel data |
| Madelyn | `examples/madelyn/Madelyn.glb` | 6,826,020 | 6 | 63,949 / 88,658 | Control Rig / 522 | 1, single keyframe only (static pose, NOT a clip) | 17, all embedded, all with pixel data |

Scarlett body mesh `Scarlett`: 30,037 verts / 37,906 tris, 15 shape keys.
Madelyn `Body`: 40,992 verts / 56,828 tris; `Head`: 1,992 verts / 3,514 tris.
Scarlett's heaviest mesh is hair (93,744 tris) — excluded from the phone GLB.
Madelyn's `Face` (eyes/mouth), hair, and tongue are excluded from the phone GLB.

## 2. Skins — CLAY FALLBACK for both (no repair was possible from usable sources)

- **Scarlett: clay fallback.** Body materials Torso/Face/Legs/Arms/Neck use
  "OsoSnakefolk Skin Pattern2 1001 Mask" as baseColor. That image was extracted
  and viewed: it is a black-and-white snake-scale pattern mask, not skin.
  Torso's normal slot points at an unrelated image. No skin diffuse exists
  among the 16 embedded images (pixel means all near-gray: masks, bumps,
  roughness, overlays).
- **Madelyn: clay fallback.** Body material `body_anthro.001` uses "Blank", a
  fully transparent-black image (pixel mean 0), as baseColor. No skin diffuse
  exists among the 17 embedded images.
- **Usable-source check:** MPFB CC0 skin textures on disk (268 MB system-assets
  zip, e.g. `young_lightskinned_female_diffuse2.png`) were examined and NOT
  used — they are MakeHuman-UV layout and do not map onto Genesis8/Genesis9 or
  this Daz-style rig's UVs; forcing one on would put face features on the wrong
  body parts. No texture was invented. No other artist's texture was copied.
  No on-disk Scarlett/Madelyn source blends or texture packs exist in the
  workspace (searched — nothing found outside this job's own output).
- **Phone GLBs:** body skin materials are flat neutral clay gray (0.8) with
  texture links stripped. Scarlett keeps 2 images (nail normal maps); Madelyn
  keeps 3 (Ears/Scalp/Nails). Original repo GLBs are untouched. If Jay later
  supplies the real skin textures, they re-slot onto Torso/Face/Legs/Arms/Neck
  (Scarlett) and `body_anthro.001` (Madelyn).

## 3. Animations — REAL RETARGETED, first-priority source (not Steam, not authored)

**Per-model source, and why it is better:**

- **Scarlett: REAL RETARGETED.** Clip `Action.001`, frames 1–72, baked from
  `CMU135_04_boxing` embedded in Western Heart model Tobi
  (`examples/tobi/Tobi.glb`, Jay's own repo). Same clip is also embedded in
  Ryusan. It is real CMU mocap as shipped inside Jay's own models — not a
  game file, not rebuilt keyframes, not an authored clip.
- **Madelyn: REAL RETARGETED.** Same clip, same source, same method.
- **Why this source:** re-prioritisation rule is model-embedded first. A full
  inventory of the repo's example models was run (GLB headers parsed):
  Chatur NONE, Megami NONE, Menajerii NONE, Pond NONE, Scarlett NONE,
  Madelyn 1-keyframe static only, Ryusan CMU135_04_boxing, Tobi
  CMU135_04_boxing. Exactly ONE real moving embedded clip exists in the
  whole examples set, and it is the one used. Tobi's 73-bone rig is
  Mixamo-named, so it maps cleanly onto the 21-job map in
  `docs/ik-retarget-map.json`. Local Blender rigs were checked from prior
  inventory: Jessy/HTST actions are all 0-frame; Lae'zel's real 1–501 clip
  exists but its BG3 Female rig naming fits the 21-job map less cleanly than
  Tobi's, so Tobi was the better fit. No Steam game files were chased, no
  Steam Guard code was waited on, no Mixamo download was needed.
- **Method (honest limits):** rotation-only core-bone retarget (Copy Rotation
  constraints in local space, baked with visual keying). Hips translation was
  NOT copied — that avoids meter/cm scale shear between rigs. Driven bones
  are the true weighted deform bones (verified by vertex-weight totals), not
  control bones. Blender render-checked at frames 1/36/72 against the source:
  both characters track the boxing crouch/punch lunge; Scarlett shows minor
  axis twist on limbs, Madelyn's legs read slightly knock-kneed at some
  frames. Coherent and moving — not frozen, not exploded.
- **Original templates (separate deliverable):** `templates/` holds three
  ORIGINAL key/part templates (idle breath sway loop, boxing bounce loop,
  jab one-shot) with timing, key poses, joint chains, and loop structure in
  original terms for Jay to build on top of. They are NOT the CMU clip, NOT
  game moves, NOT Mixamo files.

## 4. Phone GLBs (Meshopt only, never Meshopt+Draco, never two simplifiers)

| File | Bytes | Tris (decoded re-measure) | Bones | Action | Textures | Simplifier |
|---|---|---|---|---|---|---|
| `phone-glbs/scarlett_phone.glb` | 739,108 | 37,985 (< 50k hero limit) | 1,111 | Action.001, 1–72 | 2 (nail normals) | NONE — body-mesh-only was already under 50k |
| `phone-glbs/madelyn_phone.glb` | 947,824 | 48,352 (< 50k hero limit) | 522 | Action.001, 1–72 | 3 | ONE: Decimate 0.80 on Body+Head |

Built in Blender 5.2, compressed with gltfpack `-cc` (Meshopt only). Blender
cannot directly re-import Meshopt GLBs (missing `libmeshoptimizer.so` here),
so verification was done by gltfpack-decoding the phone files and re-measuring
in Blender — tris/bones/action confirmed on the decoded files. The served
viewer must include a Meshopt decoder (three.js/model-viewer MeshoptDecoder);
if a phone GLB fails to load in the served build, check that first.
gltfpack merges identical clay materials and welds verts, so phone prim
counts differ slightly from raw exports — tris totals above are the verified
numbers. Renders: `renders2/` (fitted-camera frames 1/36/72 for Tobi source,
Scarlett, Madelyn).

## 5. Profiles and menu entries (workspace files for the parent to push)

- `content/profiles/scarlett.json` — repo target `content/profiles/scarlett.json`
- `content/profiles/madelyn.json` — repo target `content/profiles/madelyn.json`
- Both use Physique Lab schema style (pond-profile shape): jiggle stiffness
  60, damping 1.4, gravity −9.8; softbody XPBD stiffness 12, damping 0.12,
  pressure 0.8; ragdoll defaults; bone-map notes from the 21-job map; jiggle
  chains detected on each rig. **Profiles are DEFAULTS ONLY — NOT
  auto-applied. Jay confirms per character in a preview first.**
- `menu/scarlett-madelyn-entries.json` — two device-only entries in the exact
  shape of the 10 recent `deviceOnly` entries in `content/models.json`
  (`source: device-only`, `local: true`, `deviceOnly: true`, no repo GLB
  path). Apply by appending to the `models` array in `content/models.json`
  (and `content/models-data.js` if the served build still uses it).
- `templates/scarlett-madelyn-templates.md` + `.json` — repo target
  `docs/animation-templates/` (optional, text files, snapshot-pushable).

## 6. How to test (exact steps, device-only flow)

Parent first: push the UTF-8 files (profiles, menu entries applied to
`content/models.json`, templates, wiring doc if wanted) and then RE-READ the
repo HEAD to confirm each file is actually there at that HEAD. The phone GLBs
are binary and CANNOT go through the UTF-8 snapshot push — they stay local.

1. Parent's final delivery includes a deployable build link — open that link
   on the phone.
2. In the served menu, pick **Scarlett**, then **Madelyn**. Each entry is
   device-only: the viewer will ask to load the phone GLB from this device
   (it must NOT try to fetch a repo path — there is none).
3. Load `scarlett_phone.glb` (739,108 bytes) from this device, then
   `madelyn_phone.glb` (947,824 bytes). Files live in
   `~/workspace/hold-none-work/phone-glbs/`.
4. Expected: clay-gray figure (NOT textured skin — that is the honest clay
   fallback, not a bug), full body for Scarlett, body+head for Madelyn,
   72-frame boxing clip playing (crouch → punch lunge → recover), tap and
   rotate/orbit working like the other device-only entries.
5. Expected NOT to happen yet: jiggle/softbody physics from the profiles
   (defaults only until Jay confirms per character in a preview), textured
   skin, hair/face on the phone versions (excluded for the tri budget).
6. If a phone GLB fails to load at all: check the served viewer includes the
   Meshopt decoder (EXT_meshopt_compression is required by both files).
   If the clip does not play: check the viewer plays the file's single
   animation (`Action.001`).

## 7. NOT DONE (honest list)

- Phone test: NOT done (no phone run in this job).
- Real-model test in the served viewer: NOT done.
- Live-browser registration of the menu entries: NOT done (subagent cannot
  operate the live browser; parent to verify in the deployable build).
- Per-character preview confirmation of physics profiles: NOT done (Jay
  confirms per character in a preview first — profiles are defaults only).
- True skin texture repair: NOT possible from usable sources (see §2) —
  clay fallback shipped instead. Real skin textures still needed from Jay
  or a correctly-UV-mapped source.
- Shape-key playback on Scarlett (15 shape keys on the source body mesh):
  NOT wired or tested.
- Full-quality retarget polish: rotation-only retarget has minor axis twist
  on Scarlett limbs and slightly knock-kneed Madelyn legs at some frames.
  A polished world-space retarget or hand-cleaned pass is still open if Jay
  wants it — the shipped clip is coherent and moving, not perfect.

## 8. NOT LANDED (verification-rule compliance)

Nothing in this job is landed. The parent has not yet pushed these files, and
no file below has been verified back from repo HEAD. Do NOT report any of
these as "in the repo" until the parent pushes and re-reads HEAD:

- NOT LANDED: `content/profiles/scarlett.json` (workspace copy only)
- NOT LANDED: `content/profiles/madelyn.json` (workspace copy only)
- NOT LANDED: menu entries in `content/models.json` (not yet appended to the
  repo file by the parent)
- NOT LANDED: templates in `docs/animation-templates/` (workspace copies only)
- NOT LANDED (and NOT pushable via snapshot at all): `scarlett_phone.glb`,
  `madelyn_phone.glb` — binary files; they remain device-local until the
  parent chooses a Git LFS, release-asset, or direct private upload route,
  and then verifies that route's files back the same way.
- NOT LANDED: any served-build behavior (menu load, clip playback, tap/rotate)
  — requires the parent's deployable build link and a phone run.
