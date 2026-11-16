# Diffeomorphic + Wiggle 2 + Blender Studio — results, 2026-11-03

Plain version first. Full numbers are in `results.json` in this folder. Nothing here was pushed to GitHub — the parent does the single repo push.

## 1. Daz ownership — confirmed, but no fresh import was possible yet

Jay confirmed 2026-11-03 ~06:29 that some of the rigs **are** Daz rigs and **are** legally owned. That removes the ownership blocker. Private use only; nothing Daz was redistributed or pushed anywhere by this task.

**But a fresh Diffeomorphic import still could not run, because there is no importable Daz file on this machine.** A full search of the workspace, Downloads and Documents found **zero** `.duf`, `.dsf` or `.dbz` files. The Kiriko and Adri files actually on disk are already-imported `.blend` files (plus their original SmutBase `.rar` downloads, which contain only `.blend` + textures). A `.blend` is what Diffeomorphic *produces*, not what it *reads* — loading one is not a fresh import, and this report does not claim it is.

**Exactly what is needed for a real fresh import:** a Daz Studio export from a legally owned Genesis figure (Daz Studio → File → Export to Blender, which makes a `.duf` + `.dbz` pair), or an already-exported `.duf`/`.dbz` pair, supplied to this machine. Note Daz Studio itself is Windows/Mac only and is not on this Linux machine, so that export step has to happen on Jay's own machine.

**What did work:** Diffeomorphic 5.3.0 (official source, free) **installs and turns on in Blender 5.2.0** — Blender only warns it was written for 5.3.0. All tool groups load and 306 Daz tools register, including Easy Import, Convert to MHX, Convert to Rigify, and Import Body Morphs. So the importer is ready; it is just waiting on an exported figure.

**What the existing Daz-derived files already show** (inspection, not a fresh import):
- Kiriko Blacked `.blend`: Genesis rig (246 bones) **and** a Rigify-converted rig (624 bones); body mesh 20,516 verts with **415 shape keys** (face morphs, expressions, joint corrections). No stored poses/actions in the file.
- Adri `.blend`: Rigify rig (727 bones) plus two hair rigs; body mesh 20,525 verts with **557 shape keys**. Also no stored actions.
- Lesson from the landed rigging research: keep the Rigify rig these files already carry; do not re-rig them. Moving an animation between Genesis and Rigify needs the retarget map (WH-Canonical-22 / 21 bone jobs), and retargeted clips must be labelled retargeted.

## 2. Wiggle 2 bake — unblocked in Blender 5.2 by two routes

Test: a headless 5-bone chain, root swung 40°, baked with `wiggle.bake()`.

| Route | Bake result |
|---|---|
| Blender 5.2 + Wiggle 2 original 2.2.4 (upstream master, Apr 2024) | **FAILED** — reproduced exactly: `'Bone' object has no attribute 'select'`, at line 666, called from the bake step. Nothing baked. |
| Blender 5.2 + Wiggle 2 PR #116 fork file | **FINISHED** — action renamed `WiggleAction`, baked motion still moves with wiggle turned off. Baked path is identical to the 4.2 run, which cross-checks it. Warning: upstream master has **not** merged this fix — a fresh clone of master still has the bug, so the fix must come from the PR/fork file. |
| Blender 4.2.3 + Wiggle 2 original 2.2.4 | **FINISHED** — proven fallback, 600 keyframe points counted on the tip bone. |
| Blender 5.2 + Wiggle Bones 1.1.2 (Hans-xwh fork, free, Blender Extensions) | **FINISHED** — bake works, settled baked pose matches the other working routes. Its live motion differs slightly from original Wiggle 2, and its settings use a new grouped layout, so old scripts need adapting. |

Caveat, stated plainly: the test used flat stiffness 60 / damping 0.4 with no tuning, and the tip swung a lot (about 1.9 m off the stiff path on a 1.5 m chain). So baking *works* now, but the *feel* is untuned — each character still needs its own stiffness/damping tuning and a user preview before its jiggle is called good. Physique Lab's own Verlet/XPBD labs stay as the fallback; no Wiggle 2 bake is claimed on a real character yet, only on this test chain.

## 3. Blender Studio female mesh — usable as an unrigged base only

The Blender Studio bundle in `local-models/primaries/` is a **parts library, not a finished character**: 382 mesh objects, 227 mesh pieces, **zero armatures, zero shape keys, zero materials**. The female realistic body piece is 10,582 verts; the stylized female body is 12,502 verts. Verdict: **usable as a new unrigged base-mesh candidate**, with rigging still to do (assemble the female parts, build a Rigify rig, skin it, add face work and materials). GoldenThumbs in the same folder is the same story, lighter: 623 verts, no rig, no shape keys.

## Files in this folder

- `results.json` — full machine-readable results
- `diffeo_result.json` / `diffeo_result_raw.json` — Diffeomorphic install check
- `wiggle52_orig.json`, `wiggle52_pr116.json`, `wiggle42_orig.json`, `wiggle52_bones.json` — the four bake runs
- `kiriko_inspect.json`, `adri_inspect.json`, `studio_inspect.json`, `golden_inspect.json` — the file inspections
