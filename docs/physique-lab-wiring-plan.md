# Physique Lab — Blender / Unity / PWA Wiring Plan

Research and wiring-plan only. No code was written to GitHub, no model files were downloaded, no sign-in was performed.
Scope: user mhvnsnt, personal use only. Model files are NOT for a public repo.
Models: Adri, Kiriko, Lily, Halloween Special, Jessy 2.0, Nasira, Thicc Torin — all pre-approved, SmutBase list-only search, personal / private / non-commercial / non-published use only.
PWA baseline, from parent research: physics-playground-pwa, Physique Lab v18, HEAD 5a24caa.
- Jiggle lab (`lab/lab-jiggle.js`): verlet rope, categories `breast, butt, thigh, belly, hair, tail, skirt`. Defaults stiffness 60, damping 1.4, gravity 1.0, gravity constant -9.8. Size factors: `iterMul = 1/size`, `dampMul = 1/sqrt(size)`, `gravMul = 0.6 + 0.4*size`, size 0.5–2.5.
- Softbody lab (`lab/lab-softbody.js` + `lab/core/xpbd.js`): verlet/XPBD, distance + volume preservation. Defaults stiffness 12, damping 0.12, pressure 0.8. Strain = `|edge - rest| / rest`.
- Profiles (`content/profiles/<character>.json`): `jiggle {stiffness, damping, gravity, sizes}`, `softbody {stiffness, damping, pressure}`, `ragdoll {massScale, friction, restitution}`. Parent research notes these are build-derived defaults, not measured values — watcher / test output must be a suggested patch for review, never an auto-overwrite.
- PWA is static, framework-free, no build step; `sw.js` must be version-bumped when lab files change. Rapier is vendored (`vendor/rapier/rapier.mjs`, ~4.3 MB) but parent audit notes it is precached despite being described as lazy-loaded.
- No `.gitignore` existed at HEAD in the watcher research — adding one is required before any local model work.

## 0. The one rule that governs all three engines

One shared profile, three renderers. Never tune by eye in one engine and copy the numbers blindly to another — the scales differ. Tune in Blender, bake a test, measure frequency / damping / amplitude / settle time in the PWA visual tests, then convert with the table in §3 and re-measure in Unity. A profile is only "locked" when the same impulse gives matching measured values (±20% frequency, ±25% amplitude, ±30% settle, from the earlier visual-test plan) in at least two engines.

What CAN go in a public repo: code, generic preset profiles, and the shared profile schema. What must stay LOCAL, never committed: all SmutBase model files (.blend, .rar, .glb, textures), downloaded video files, cookies, keys. Put model-specific profiles in a local folder if they name fan models; generic Firm / Balanced / Soft presets are safe to share.

## 1. File layout — local first, repo second

Local-only work tree (never committed, gitignored everywhere):
```
local/
  models/
    adri/               # unpacked Adri .blend + textures, local only
    kiriko/
    lily/
    halloween/
    jessy/
    nasira/
    torin/
  exports/
    <character>/        # GLB LODs, baked FBX, test clips
  profiles/
    <character>.physics.json   # shared profile, see §2
    presets/
      firm.json balanced.json soft.json
  tests/
    <character>-pendulum.json  # measured test logs
    <character>-bounce.json
  video-watcher/
    work/               # frames, downloaded video — deleted by default
```

Repo-safe additions (code only, to be PR'd with approval, never model files):
```
physics-playground-pwa/
  .gitignore            # NEW: local/, downloads/, *.mp4, *.rar, *.blend (model binaries), cookies, .env
  tools/video-watcher/  # from watcher design: cli.py, download.py, probe.py, watch.py, physics_notes.py, schema.json, validate.py
  lab/lab-video-notes.js
  lab/profiles/         # generic presets only, or keep profiles local — decide at PR time
  docs/VIDEO-WATCHER.md docs/WIRING.md docs/THIRD-PARTY-LICENSES.md
blend-physics-playground/
  scripts/setup_jiggle_bones.py   # already exists — extend to read shared profile JSON
  scripts/export_glb_lod.py       # NEW: GLB + LOD + texture downscale
  scripts/convert_profile.py      # NEW: shared JSON -> Wiggle 2 / MustardUI settings
unity-repo/   # NAME UNKNOWN — see §6, do not guess
  Assets/Characters/<character>/  # local Unity project only, not a public repo commit unless user confirms the repo is private
  Assets/Physics/Profiles/        # shared JSON imported as ScriptableObjects / JSON
  Assets/Physics/SpringBones/     # VgoSpringBone or com.unity.springbone
```

## 2. Shared physics profile — the single source of truth

File: `local/profiles/<character>.physics.json`, schema `physique-lab.shared-profile/1`.
This is an extension of the existing PWA profile, not a replacement. PWA fields are kept verbatim so existing labs still read them; Blender and Unity fields are added alongside.

```json
{
  "schema_version": "physique-lab.shared-profile/1",
  "character_id": "adri",
  "source": {
    "project_url": "https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/",
    "creator": "Adri",
    "licence": "CC BY-NC-ND 4.0",
    "licence_note": "Personal use only. Reported for information, not a blocker for private use. Do not redistribute.",
    "base": "Custom thick, Diffeomorphic-based",
    "blender_version_required": "4.2+",
    "rig_type": "Rigify",
    "scale_m": 1.7,
    "reference_length_px": null
  },
  "jiggle": {
    "stiffness": 60, "damping": 1.4, "gravity": 1.0,
    "sizes": {"breast": 1.5, "butt": 1.5, "thigh": 1.0, "belly": 1.2, "hair": 0.8, "tail": 1.0, "skirt": 1.0}
  },
  "chains": [
    {
      "id": "breast",
      "root_bone": "breast.L",
      "bones": ["breast.L", "breast.L.001"],
      "stiffness_base": 60, "stiffness_tip": 30,
      "damping_base": 1.4, "damping_tip": 0.9,
      "mass": 1.0, "stretch_max": 0.05,
      "max_angle_deg": 45,
      "collider_radius": 0.05,
      "drive_coupling": 1.0,
      "substeps": 2
    }
  ],
  "softbody": {"stiffness": 12, "damping": 0.12, "pressure": 0.8, "volume_target": 1.0},
  "ragdoll": {"massScale": 1.0, "friction": 0.5, "restitution": 0.1},
  "colliders": [
    {"id": "torso", "type": "capsule", "bone": "spine", "radius": 0.12, "length": 0.4}
  ],
  "lod": [
    {"name": "high", "tri_budget": 145000, "texture_max": 2048},
    {"name": "game", "tri_budget": 50000, "texture_max": 1024},
    {"name": "pwa": "tri_budget": 30000, "texture_max": 1024}
  ],
  "visual_test_targets": {
    "frequency_hz": null, "damping_ratio": null, "amplitude_norm": null,
    "settle_time_s": null, "overshoot_pct": null, "volume_change_pct_max": 10
  },
  "applied": false,
  "review_note": "Suggested patch only. Never auto-apply to a shipped profile."
}
```

Required fields for every character: `character_id`, `source.project_url`, `source.licence`, `rig_type`, `jiggle`, `chains[]` (at least one chain, with base AND tip values — never a single softness slider), `softbody`, `colliders[]`, `lod[]`.
Optional / measured later: `visual_test_targets` — filled only from a real pendulum / bounce test, never guessed.

Per-model starting notes (from SmutBase list-only search, verify in-file before intake):
- Adri: Custom thick, Diffeomorphic, Blender 4.2+, Dynamic Physics jiggle option, shape-key + Body Shape morphs. Best first test — jiggle is explicitly named on the page.
- Kiriko: Genesis 8 Female, Rigify, Diffeomorphic morphs, Blender 5.1, .rar 198.97 MB. Definitely in, per user.
- Lily: Genesis 8 Female, Rigify, Diffeomorphic morphs, .rar 1.58 GB — largest file, budget download / unpack time first.
- Halloween Special: Genesis 8 Female, Rigify, Diffeomorphic morphs, .rar 202.07 MB, themed undead/bio base, not a neutral skin base.
- Jessy 2.0: Original character base, chubby, Blender 4.5, Jessy_v2.blend 26.31 MB — smallest, best for a first end-to-end wiring test.
- Nasira: Anthropomorphic moth girl, chubby, Rigify x Rig Generator, MustardUI, Blender 4.5, Nasira.blend 385.39 MB, outfit variants — check base in-file before physics.
- Thicc Torin: Fortnite-exported female, Blender 3.2, Thicc shapekey, Fortnite + IK rig, extra physics bones, .blend 80.36 + 80.35 MB. Lower confidence: bare-skin base file not explicitly confirmed on the page.

## 3. Engine mapping — starting conversions, then calibrate

These are starting points, NOT equivalences. Measure after converting.

| Shared field | PWA (existing) | Blender Wiggle 2 / Jiggle Physics | Unity Spring Bones (Vgo / com.unity.springbone) | VRM / PhysBone (if used) |
|---|---|---|---|---|
| stiffness | jiggle.stiffness, default 60 | Wiggle 2: mass + stiffness, default Wiggle 2 stiffness 400 in its own scale; Jiggle Physics: 0–1 simple parameters, same solver as Unity Jiggle Physics | Stiffness Force 0–4, default 1.0; halve stiffness down a chain (root stiff, tip loose) | VRM stiffness 0–1; PhysBone Pull / Spring |
| damping | jiggle.damping, default 1.4 | Wiggle 2 damping, default 1.0; velocity first: `v *= (1 - damp*dt)` | Drag 0.1–0.5 typical; PhysBone damping / friction | VRM drag = fraction of velocity lost per step; PhysBone damping |
| gravity | jiggle.gravity 1.0, constant -9.8 | Wiggle 2 gravity multiplier, usually Y -10 | Gravity direction (0,-1,0), gravity power | VRM gravity power + direction |
| stretch | softbody strain, PWA size factors | Wiggle 2 stretch 0–1, 0 = length preserved | Angle limits, typically ≤ ±90°, plus length constraint | VRM length constraint (bone keeps length) |
| collider | Rapier / verlet proxies in PWA | Wiggle 2 collision mesh/collection, friction / bounce / stickiness; MustardUI Collision Cage | Spring Bone Hit Radius, typical 0.02; sphere/capsule colliders on body bones | VRM hit radius + sphere/capsule colliders, push-out then restore length |
| volume | softbody pressure 0.8, volume preservation | Blender Soft Body / Cloth + MustardUI Jiggle Cage (Closed for volume parts, Open for cloth-like parts) | Obi Softbody pressure / XPBD volume constraint, or softbody solver volume term | Not native to spring bones — needs a softbody solver, not just springs |

Calibration rule, from the visual-test plan: fit frequency f, damping ratio ζ, and amplitude from a reference trajectory, store that triple as the target, then tune k / c / mass until the sim matches it. Do not tune by eye alone. Detrend primary body motion first, then analyse residual tip displacement. ζ < 1 oscillatory, ζ = 1 critical, ζ > 1 overdamped. Settling = time until trace stays within ±5% of rest (state the band).

## 4. Blender wiring — step by step

1. Intake (local only): unpack .rar/.blend into `local/models/<character>/`. Record Blender version required per model — do NOT force one Blender version for all: Adri 4.2+, Kiriko 5.1, Jessy/Nasira 4.5, Torin 3.2, Lily version to confirm. Use the model's required version, or upgrade-check in a copy.
2. Normalise rig: Diffeomorphic import for Genesis 8 models (import morphs BEFORE converting to Rigify — morphs cannot be added after Rigify conversion, per Diffeomorphic docs). For Rigify models, keep the control rig + DEF bones; for MHX models, use MHX, not Rigify, if Daz poses are to be preserved.
3. MustardUI: enable outfit / morph / physics panels. Use MustardUI Jiggle Cage — Quick for no-body-collision cases, Accurate for advanced collisions; Closed cage for volume parts, Open for cloth-like parts. Use Collision Cage for the body, in its own Collision Collection, to avoid frame-0 self-collision with jiggle cages. Use Bone Physics tool for bone-chain cloth, Hair Cage for dense hair.
4. Wiggle 2: enable at scene, armature, AND bone levels (all three must be on). Select pose bones, enable Bone Tail (parent must NOT be wiggly). Set per-chain base/tip stiffness/damping from the shared profile, with gravity, collision mesh/collection, friction/bounce. Note the known audit gap: blend-physics-playground has TWO Wiggle implementations (ultimate single file + rewrite) and a documented Blender 4.0 `bake()` / `channel_types` break — pick ONE recommended addon in the README, do not install both, and confirm bake works on the named Blender version before relying on it.
5. Gravity colliders: use the existing `tools/bone-physics/` Gravity Collider pattern from blend-physics-playground — cloth-based bone colliders so jiggling parts do not clip the body. Colliders are simplified sphere/capsule proxies on bones, never the render mesh.
6. Bake: Wiggle 2 Bake Wiggle (one-click, preroll to settle, overwrite vs new action, NLA option) or Jiggle Physics bake (required before render — jiggle disables itself during render by design). Baked keyframes are what travel to Unity/PWA; live Wiggle does not.
7. Export: GLB via Blender glTF exporter, with LODs from §2, texture downscale (1K for PWA/game, 2K max for high), Meshopt compression where the PWA already vendors MeshoptDecoder (v18). Check: no model files, textures, or .blend binaries are added to a public repo in this step.

## 5. Unity wiring — step by step

1. Project: Unity repo name is UNKNOWN (see §6). Do not guess it. Once named, open that project in Unity 6 LTS (Spring Bones benefit from Burst in Unity 6, per search) or the version the repo already uses — do not upgrade the project version as a side effect of wiring.
2. Spring Bones: install ONE system and stick to it — VgoSpringBone (UnityChanSpringBone lineage) or `com.unity.springbone` 1.2.0-preview for Unity 6.3, or VRM spring bones via UniVRM if the export is VRM. Do not mix Vgo, official SpringBone, and PhysBone on the same chain.
3. Import: GLB/FBX from Blender §4, with the shared profile imported as JSON (ScriptableObject wrapper or JSON loader — do not hand-copy numbers into Inspector fields without a profile file to diff against).
4. Configure per chain: root bone, stiffness force, drag, gravity direction/power, hit radius, colliders (sphere/capsule on body bones), angle limits. Use the halving rule down a chain as a starting point, then calibrate to the visual-test triple.
5. Softbody: spring bones alone do NOT do volume preservation. For softbody, use a real solver — Obi Softbody/Cloth, or an XPBD implementation — with the shared softbody stiffness/damping/pressure and volume target. For ragdoll, use Unity physics + Animation Matching (e.g. Hairibar.Ragdoll pattern: Target vs Ragdoll hierarchies, alpha = animation/physics blend, damping ratio 0–1) or Unity Ragdoll Wizard, with massScale/friction/restitution from the profile.
6. Aura AI: Aura (tryaura.dev) is an AI agent for Unreal/Unity, NOT a physics engine and NOT a model pipeline. Unity path, per its docs: login at tryaura.dev, select Unity - Windows/macOS, download AuraForUnity (standalone desktop app bridging into the Unity Editor), sign in, pick the Unity project in the project selector. Ask mode cannot change a project. Aura can help analyse code / answer project questions inside the Editor; it does not import SmutBase models, rig them, or set spring bones by itself. It therefore cannot be "logged into" by this subagent (no sign-in allowed here) and cannot substitute for steps 1–5. It is useful only after the Unity project is open locally, with the user signed in on their own machine.
7. Test in Unity: same five visual tests as PWA — pendulum/free-decay, bounce/squash, stretch/recover, contact/no-clipping, multi-frequency — with the same JSON log fields, so PWA vs Unity numbers are comparable.

## 6. PWA Physique Lab wiring — step by step

1. Local import only: reuse the existing `local-models.js` pattern (File System Access / input fallback / IndexedDB). Do not commit model files. Import the GLB LOD from Blender §4 locally, plus the shared profile JSON locally.
2. Lab wiring: jiggle lab auto-detects named bone chains — name chains exactly as in §2 (`breast, butt, thigh, belly, hair, tail, skirt`, plus any model-specific chains, e.g. tail/tongue for Qhala-style anthropomorphic models, documented separately). Softbody lab is currently a standalone blob — do not claim it applies to a loaded character until that path is verified in code; if it does not, the PWA softbody step is a blob calibration test, not a character test.
3. Profile patch flow: watcher / test output → `suggested_profile_patch` with `applied: false` → lab preview import → user-confirmed only → local profile copy. Never auto-overwrite `content/profiles/*.json`.
4. Visual tests: run the five tests from the earlier plan, log `test_id, profile, fps, dt, substeps, k, c, mass, f_measured_hz, amplitude, zeta_est, settling_time_s, overshoot_pct, max_stretch_pct, volume_change_pct, max_penetration, clipping_frames`. Hard fails: NaN/explosion, oscillation >5 s, clipping, volume loss that never recovers.
5. Versioning: bump `sw.js` cache version when any lab file changes, and add a visible build/version stamp in About so live deploy vs HEAD can be checked (parent audit item 2).

## 7. Other industry-standard tools that actually help here

- XPBD / PBD softbody (PWA `lab/core/xpbd.js` already, Obi in Unity, Blender Soft Body/Cloth): timestep-independent stiffness via compliance, distance + volume constraints. Use for belly / soft volume, not for hair/tail chains.
- Verlet integration (PWA jiggle, VRM spring bones, Wiggle 2): `x_new = x + (x - x_prev) + a*dt²`, then length + collision constraints. Cheap, stable at 60 Hz, cannot explode if length is constrained.
- Collision proxies (all engines): sphere/capsule proxies on bones, with push-out + length restore. Never use the render mesh as a collider.
- LOD / decimation: Blender Decimate, glTF-Transform, Meshopt / Draco compression. PWA already vendors MeshoptDecoder — use it, do not add a second compressor. Target: PWA game LOD ≤50k tris, 1K textures; high LOD only for Blender rendering.
- Texture optimisation: Basis Universal / KTX2, 1K game textures, 2K high max. Do not commit 4K/8K Poly Haven-style scans or 1.58 GB archives as-is.
- Animation retargeting: Auto-Rig Pro (Blender, paid — check licence for personal use), Rokoko / Mixamo retarget (Mixamo redistribution terms must be checked; for personal use only, retarget rather than redistribute the raw Mixamo rig), Blender FABRIK (already in PWA Studio v17, `lab/core/rig.js`) + two-bone IK, Diffeomorphic MHX/Rigify pose transfer.
- Morph / shape-key system: Diffeomorphic morphs + MustardUI morph panel + Adri Body Shape morphs. Morphs must be imported before Rigify conversion. Record morph values in the profile (`sizes` + morph sliders), not just in a .blend.
- Video watcher (already designed, not built): yt-dlp + ffmpeg, frames ≤60 fps, physics-notes schema `physique-lab.physics-notes/1`, regions per jiggle category, oscillations with frequency / amplitude / damping ratio (log-decrement) / settle time, events for contact / bounce / reversal / settle, `weight_proxy` only (video cannot measure mass, cap massScale confidence <0.6 without a real rig mass). Public-only, gated = stop, no bypass, no video files in repo.
- Retarget / mocap check before building new tools: Western Heart `tools/mocap/` and `tools/anim-retarget/` were flagged in the parent audit as not yet expanded — check them first to avoid duplicating an existing importer.
- Unity-specific helpers, only if the Unity project uses them: Dynamic Bone (paid asset, spring-bone alternative), MagicaCloth (cloth + bone physics), Obi (softbody/cloth/rope), UniVRM (VRM spring bones + humanoid). Pick one per job, do not stack Dynamic Bone + Spring Bones + PhysBone on the same chain.
- Blender-specific helpers: Jiggle Physics fork of Wiggle 2 (same solver as Unity Jiggle Physics, 0–1 parameters — useful as a cross-engine bridge), Gravity Collider (vendored in blend-physics-playground, GPL-3.0), Corrective Smooth / Shrinkwrap for extreme poses (already noted in MustardUI models).
- NOT helpful / do not add: a second physics engine per engine, a second spring-bone system per chain, a second compressor, or a new profile format. The failure mode in this project so far is duplication (two Wiggle addons, two lab lists, legacy tabs), not missing engines.

## 7b. Video viewer — continuous, not stills (new requirement, 2026-11-02)

Parent memory update, after this plan was drafted: a real video viewer must be wired into the repo / workflow so the user can send videos and Muse can actually watch the whole video continuously at 60 Hz or better, gathering motion data from continuous playback — not just per-frame stills.

What this changes, and what it does not:
- Frame extraction alone is NOT sufficient as the viewer. Extracting stills at 60 fps and analysing them in isolation loses velocity, acceleration, phase, and settle behaviour — the exact quantities the jiggle/softbody profiles need.
- The viewer must maintain temporal state across the whole clip: previous frame, previous velocity, optical-flow field, and trajectory history, updated every frame in playback order.
- PWA viewer (preferred first implementation, no build step): a `<video>` element + canvas overlay in a new lab (`lab/lab-video-viewer.js`), using `requestVideoFrameCallback` (preferred, frame-accurate) with `timeupdate` fallback, playback at source fps capped at 60 Hz for analysis (higher source fps is downsampled, never upsampled for measurement). Overlay shows: trajectory trace, region markers, displacement-vs-time graph updating live, and peak markers as they occur. On pause/seek, state resets — do not carry velocity across a seek.
- Local Python viewer (for calibration): OpenCV `VideoCapture` reading sequentially, never random-access stills. Per frame: optical flow vs previous frame, region tracking, velocity = displacement / dt, acceleration = velocity change / dt, with Kalman / exponential smoothing for noise. Output is the same physics-notes schema, with `fps_analysis` and `frame_step` recorded, plus a `continuous: true` flag.
- What to measure continuously: velocity before/after contact, bounce peak timing, direction reversals, oscillation period from successive peaks in the live trace, damping from successive peak amplitudes (log-decrement), settle time to <10% of largest peak, stretch ratio over time (not a single max still), and sag over time.
- Gating / privacy unchanged: public-only, gated = stop, no bypass, no video files in repo, video plays locally only, frames in `work/` deleted by default. The viewer does not change the Facebook share-link result — that link did not resolve publicly, so it still cannot be the first continuous test; use a synthetic clip or a public non-gated clip first.
- Integration point: viewer output feeds the same shared profile (§2) via `suggested_profile_patch`, with `applied: false`, after the full clip has been watched. Do not patch a profile from a single still or a partial clip.

## 8. Wiring order — do this first, in this order

1. Intake + verify in-file (bare base, adult proportions, rig, Blender version, tri count) — Jessy first (26 MB, smallest), then Adri, then Kiriko. Do not start with Lily (1.58 GB).
2. Blender normalise + Wiggle/MustardUI + bake a pendulum test for Adri.
3. GLB LOD export + PWA local import + visual test 1 (pendulum) + test 2 (bounce).
4. Shared profile lock for Adri (measured triple, not guessed).
5. Repeat 2–4 for Kiriko, then the remaining five, in size order.
6. Unity import for Adri + Kiriko only, with Spring Bones + softbody solver, re-run tests 1–2, compare PWA vs Unity numbers.
7. Video watcher code-only PR (PWA) + synthetic test clip, then one real public clip — only after profiles exist to target.
8. Audit fixes in parent order: README front doors + version stamp, light starter model + status badges, guided Jiggle-first path, profiles for all shipped models + save/export, Blender single-addon + bake fix, Western Heart root routing — so the watcher has a profile format to target.

## 9. What needs user input — do not guess these

1. Unity repo name / URL: user said "you have a unity repo" but did not name it. Parent GitHub search via MCP returned 502s, so the repo cannot be reliably listed from here. Needed: exact `mhvnsnt/<unity-repo>` name, and whether it is private (model files must stay out of a public repo).
2. Aura AI account: user said "just started an aura ai account today you can log into" but gave no email, site confirmation, or project name. This subagent cannot sign in (task forbids it), and Aura for Unity is a local desktop app (AuraForUnity), not a browser-only login — the user must sign in on their own machine, pick the Unity project in AuraForUnity, and confirm the project name. Needed: Aura account identifier (if any) + Unity project name as shown in AuraForUnity, and whether Aura is to be used in Ask mode (answers only, no changes) or Agent mode.
3. Blender version(s): per-model versions conflict (Adri 4.2+, Kiriko 5.1, Jessy/Nasira 4.5, Torin 3.2). Needed: which Blender version(s) the user actually has installed, or confirmation to use per-model versions in copies.
4. SmutBase download account: browsing required no account, downloading was not tested. Needed: whether downloads require an account / free-download cap handling, and confirmation to download locally (total ~3.4 GB unpacked: Adri ~870 MB, Kiriko 199 MB, Lily 1.58 GB, Halloween 202 MB, Jessy 26 MB, Nasira 385 MB, Torin ~161 MB).
5. First test clip for the video watcher: public non-gated URL the user has the right to use, or a synthetic clip, or a canonical URL for the Facebook share link — the share link alone did not resolve publicly in the watcher research, and a gate means stop, not bypass.
6. Profile sharing decision: generic presets only in a public repo, or model-specific profiles kept local? Recommended: local only for fan-model profiles, generic presets public.
7. Torin bare-base confirmation: page does not explicitly confirm a separate bare-skin base file — confirm in-file, or drop Torin from the physics set and keep it as a clothed variant only.
