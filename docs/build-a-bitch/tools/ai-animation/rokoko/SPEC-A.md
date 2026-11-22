# Rokoko Spec A — Vision (video-to-motion + text-to-motion)

**Rank 1 of 6 AI-mocap systems. Wire FIRST.** The only one whose FREE tier is
both commercial-usable and exports FBX with a Mixamo skeleton preset.

Source: `lane-ai-mocap-report.md` (2026-11-16, owner order 2026-11-16 ~09:44 EST
— "wire Spec A first"), verified live by `verify-ai-mocap/verify-log.md`
(run 2026-11-16T14:46:01Z). Evidence: [`evidence/VERIFY-LOG.md`](evidence/VERIFY-LOG.md),
[`evidence/VERIFY-MANIFEST.md`](evidence/VERIFY-MANIFEST.md). Machine-readable
config: [`rokoko.json`](rokoko.json).

## Why this one first

| Question | Answer |
|---|---|
| Free tier | Starter **$0**: 30 s/mo video, unlimited text-to-motion, 5 Studio imports/mo, FBX export, Mixamo preset |
| Commercial use on free | **Yes.** Rokoko Create FAQ + Services Terms: all generated data usable commercially; Rokoko claims no ownership; you retain all rights to your content |
| Export on free | FBX (all plans). BVH needs Basic+. CSV needs Pro. |
| Skeleton preset | **Mixamo** — the PP standard (58-joint `mixamorig`) |
| Face / fingers | **No.** No face tracking, no finger tracking |
| Account / login | **Required** — account + sign-in to use Create and Studio |

## The 6 steps

1. **Sign up + install.** Sign up at [rokoko.com](https://www.rokoko.com/)
   (Starter $0). Install Rokoko Studio (free, Windows/macOS).
2. **Shoot the takes.** Performer video on a phone, clean background, full body
   in frame. Two takes of ~12 s each fit the Starter cap (30 s/mo): **one run
   loop, one dance phrase.**
3. **Process in Create.** Rokoko Create (browser) → Vision AI video processing
   → generate. **Text-to-motion prompts for gap-fillers** (unlimited clips,
   5 Studio imports/mo on Starter).
4. **Clean + export in Studio.** Cleanup filters — smoothing; **Treadmill
   filter** to lock hips; **Locomotion filter** for foot lock — then skeleton
   preset **Mixamo**, export **.FBX**.
5. **Blender 5.2.4.** Import the FBX → verify on a Mixamo-rigged proxy →
   retarget to Adri/Kiriko (section 5 below) → export **GLB with animation**
   for the three.js PWA. **Keep the FBX as the repo source clip.**
   Driver: [`retarget_vision_fbx.py`](retarget_vision_fbx.py) — the exact
   operator calls the vendored addon already proved in
   `tools/blender/verify_rokoko_addon.py` (PR #245).
6. **Commercial check.** Free-tier output is commercial-usable per the Rokoko
   FAQ — keep a screenshot/note of the FAQ line with the clip. Custom
   Adri/Kiriko character import needs **Basic** ($10/mo annual) — until then,
   Mixamo preset + retarget in Blender.

## Tiers (2026-11-16)

| Tier | Price | Video/mo | Text-to-motion | Studio imports/mo | Exports | Custom character |
|---|---|---|---|---|---|---|
| Starter | $0 | 30 s | unlimited | 5 | FBX | no |
| Basic | $10/mo annual ($12 monthly) | 600 s | unlimited | 100 | FBX, BVH | **yes — import + retarget** |
| Plus | $20/mo annual ($28 monthly) | 3,000 s | unlimited | 1,000 | FBX, BVH | yes + live stream, custom skeleton presets |
| Enterprise | from $100/mo annual ($150 monthly) | 15,000 s | unlimited | 10,000 | FBX, BVH, CSV | yes |

Cloud storage: 1 month (Starter) / 3 months (Basic) / 6 months (Plus) / 12 months
(Enterprise).

## 5. Retarget notes (Adri / Kiriko)

- **Mixamo is the PP standard.** The Vision FBX arrives on the 58-joint
  `mixamorig` skeleton. The driver retargets it onto the character's own
  rig through the vendored Rokoko addon.
- **Kiriko — DAZ Genesis 8 (246 joints). NO native preset exists in any
  system.** Bridge: export Kiriko FBX from DAZ Studio, then retarget in
  Blender via Rokoko Studio custom-character import (**Basic+**) OR Blender
  built-in retargeting / Auto-Rig Pro. Verify **joint-by-joint, own-eyes**.
  **Twist distribution is the known loss point.** Never decimate / proxy /
  re-topo Kiriko (259,879 verts).
- **Adri — 727 joints, 557 shape keys in the source blend only, served GLB
  0 morphs.** Retarget onto the **deform skeleton / Mixamo-named proxy —
  never onto the 727-joint control rig.**
- **Order: Adri first, then Kiriko** (per the lane report §10).

## Source labels

- Vision video→motion clips are **RETARGETED** — tracked/captured motion,
  not generated. (PIPELINE.md Stage 3; export label rules.)
- Text-to-motion clips from Create are **GENERATED** — synthesized motion;
  label `GENERATED` on every exported clip. The bake and measurement rules
  are identical.

## What is wired here vs what is not

- **Wired in this folder:** the runbook (this file), the machine config
  (`rokoko.json`), the step-5 driver (`retarget_vision_fbx.py`), the verify
  evidence + manifest, and the pipeline wiring in `PIPELINE.md` /
  `LICENSES.md` / `README.md`.
- **Already on main (PR #245):** the Rokoko Studio Live Blender addon
  vendored verbatim at `tools/blender/rokoko-studio-live-blender/`
  (release 1.4.4, LGPL-3.0), verified under Blender 4.0.2 —
  `tools/blender/ROKOKO-VERIFY-20261117.json` (pass: true; Build Bone List
  19/19 pairs; Retarget Animation FINISHED; target action 79 fcurves,
  76 moving, frames 1–24). Live Studio stream NOT verified (no Studio /
  account — receiver operator registered only).
- **Not yet run:** the end-to-end Vision run — steps 1–4 need a Rokoko
  account + the two phone takes; step 5 needs the driver run on the real
  Vision FBX. See [`PROOF.md`](PROOF.md) for the exact follow-up command.

## Neighbours (other specs — NOT this folder)

Spec B Plask (rank 2), Spec C DeepMotion Animate 3D (rank 3 — Freemium is
personal/non-commercial only), Spec D text-to-motion local family (rank 4 —
MoMask ported to `tools/mocap/` in PR #245; first run OOM-killed 2026-11-17,
re-run is a separate, memory-gated follow-up — **not** this PR), Cascadeur
(rank 5, cleanup/physics complement). Full survey in
`lane-ai-mocap-report.md` (release `realism-stack-20261116-delta`).
