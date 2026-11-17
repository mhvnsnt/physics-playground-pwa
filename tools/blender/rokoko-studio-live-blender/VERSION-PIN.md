# Rokoko Studio Live for Blender — VERSION PIN (L5a, 2026-11-17)

- **Upstream:** https://github.com/Rokoko/rokoko-studio-live-blender
- **Pinned commit:** `a0741767d1be631dec889c7bf4e164e64b3cd9b6`
  (master HEAD 2026-11-12, release **1.4.4**, merge PR #143)
- **Licence:** LGPL-3.0 (`LICENSE.md` in this directory, verbatim upstream)
- **Blender compatibility (upstream `version_compatibility.json`):**
  1.4.4 → Blender 3.3.0 – 5.2.99. Verified in this lane under Blender 4.0.2
  (see `verify_rokoko_addon.py` + `ROKOKO-VERIFY-*.json`).
- **What it is:** Rokoko's official free Blender addon. Two halves:
  1. **Studio Live** — live-streams Rokoko Studio mocap into Blender
     (`rsl.receiver_start`, UDP). Needs Rokoko Studio + a Rokoko account and
     hardware or a Vision capture — LOGIN-GATED, explicitly NOT run in this
     lane; that belongs to a signed-in capture lane (go-ahead #20 Vision is a
     separate item).
  2. **Retargeting** — `rsl.build_bone_list` + `rsl.retarget_animation`
     (panel `VIEW3D_PT_rsl_retargeting_v2`). Per Rokoko's own retargeting
     guide, retargeting "is not a paid feature and does not need a premium
     account". THIS half is what this lane pulled and verified.
- **Files:** the full upstream tree at the pinned commit (63 files, 2,508,809 B,
  every size verified against the upstream git tree), vendored verbatim except
  this pin file. No Rokoko code was modified.
- **Verification (this lane):** `verify_rokoko_addon.py`, run headless:
  `blender --background --python tools/blender/verify_rokoko_addon.py -- <out.json>`
  It enables the addon, asserts the retargeting panel + operators register,
  builds two test armatures (source animated, target still), runs Build Bone
  List then Retarget Animation, and asserts the target gains a baked action.
  Report: `tools/blender/ROKOKO-VERIFY-20261117.json` (landed with this PR).
- **Live-stream note:** the receiver operator (`rsl.receiver_start`) is
  PRESENT and registered (verified in the operator list), but no live stream
  was exercised — there is no Studio session, suit, or account in this lane.
  A signed-in lane with Studio running can start the receiver against
  `localhost` and watch the viewport move; that is a capture-lane job, not a
  code job.
