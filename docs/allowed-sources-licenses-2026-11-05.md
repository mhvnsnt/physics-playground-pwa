# Allowed sources — origin + license (t42u) — 2026-11-05 America/Chicago

Jay: take professional / industry-standard work from **allowed** sources. Rebuild HS2 / Koikatsu / VaM / paid-game systems as **our code** (patterns only). Do **not** copy Lyra Content into the PWA. Do **not** rip paid game files.

## Pull YES (used or ready)

| Source | What we take | Where it lives | License / terms |
|---|---|---|---|
| **three.js** (r147 vendored) | WebGL scene, loaders, math; OrbitControls **grammar** rebuilt in ViewerCamera | `vendor/three/`, `lab/core/viewer-camera.js` | MIT |
| **Jolt Physics** | Rigid / soft interaction patterns already wired in labs | lab physics paths | MIT-family (project’s vendored build) |
| **meshopt / glTF-Transform** | Phone GLB size / compression pipeline | tools / docs roster phone path | Apache-2.0 / MIT (per package) |
| **Quaternius Universal Animation Library** | Idle / Walk / Dance clips retargeted onto **our** skins | `content/animations/ual_standard.glb`, `tools/roster/retarget_inject.py` | CC0 |
| **Stanford Generative Agents** (Park et al. arXiv:2304.03442) | Memory retrieval scoring, daily plan slots | `lab/lab-living-mind.js` | Published paper — design pull; our JS implementation |
| **a16z AI Town** | Thin schedule + memory pattern (not wholesale vendor) | living schedules in menus-v6 | MIT-family upstream — we reimplemented thin |
| **Funnel-and-rod** (Jay’s repo) | SoftFunnel XPBD-feel, plasticity/tear, autonomic | `lab/lab-funnel.js`, `lab/lab-tissue-lattice.js`, `lab/lab-autonomic.js` | Jay-owned — see `docs/FUNNEL-PORT-MAP.md` |
| **Physics-sandbox-playground** (Jay’s) | XPBDSolver defaults, deformable mesh ideas | `lab/lab-tissue-lattice.js` | Jay-owned — see header + `docs/physics-sandbox-kinetic-pullin.md` |
| **ffmpeg / MediaPipe** | Alive clips, face landmarker path | `tools/portraits/*`, `lab/core/face-landmarker.js` | LGPL/GPL ffmpeg binary on box; MediaPipe Apache-2.0 |
| **In-repo toys / props / HDRI** | Phone toys, Poly Haven CC0 furniture/HDRIs | `examples/toys`, `examples/props`, `content/props`, `content/environments` | Per-file (CC0 Poly Haven; toys device/collection) |

## Patterns ONLY (no file copies)

Honey Select 2, Koikatsu Party, VR Kanojo, VR Paradise, VaM, WWE/Prisma **UX**, Witcher/KCD/Mass Effect/etc. dialogue & schedule **feel**, Unreal Lyra **ideas** — never Lyra `Content/` binaries in this PWA.

## Explicitly skipped this pass

- **SmutBase / Adrii_v5.2** download — waiting on Jay **Route traffic through this computer** (Cloudflare bot wall from cloud IP). No age-gate bypass.
- PR #48/#49/#50 merge, production `--branch main`, `Qhala_complete.glb` overwrite, BioMechania.

## ViewerCamera (t42 tighten)

Rebuilt control map aligned to Prisma 3D + WWE photo/model viewers + three.js OrbitControls MIT grammar: orbit, crane, truck, dolly, pinch, Shift/Alt+wheel, presets 1–4, double-click reset. Labels use film terms (Crane / Truck / Dolly).
