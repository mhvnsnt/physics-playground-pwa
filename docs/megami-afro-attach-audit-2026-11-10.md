# Megami afro attachment + owner-selected face (t72/t73), 2026-11-10: audit, harness, blockers

The owner asked for (t72) "the afro attached and fixed and fitted correct" and (t73) "And with this face", meaning the head the PR #169 v8 lashes were built on.

## 1. Which face/head "this face" is (resolved from evidence)

- PR #169 = **physics-playground-pwa** #169, https://github.com/mhvnsnt/physics-playground-pwa/pull/169. It is NOT Western Heart #169, which is a 2026-10-15 Pantera entrance kit.
  - Merged 2026-11-10 08:42 CST; head `cfa095b6b9433bdd58d3df3887ac22636e21ca5b`, merge `04727eaf8c72a9a6da552eae9b0415fbe726c92f`.
  - "Glam Eyelashes 1 v8 — inner-third density fix (LOCK transfers v7 -> v8)".
- Locked lash file: `docs/build-a-bitch/proving-case/gnm-fit/glam/lashes_glam_v8.glb`, md5 `49b06ba9de7b2fa6da8fffae0ed57032` (matches the PR), sha256 `43edf69f11fa7f344d25a5fb80ea36213fa670ce54cf7a9508d859d08070865b`.
- The head it fits: the **fitted GNM head (Angel proving case)**, not a Megami body.
  - Builder `glam/tools/build_lashes_glam_v8.py` reads `.../tools/gnm/assets/gnm_head_web.bin` under `/home/hatch/workspace/_gnmfit-20261109/` (another machine).
  - Identity = `proving-case/gnm-fit/angel-fernandez-gnm-params-v3.json`, skin = `gnm_skin_bake_v3.png`, glam = PR #145 layer (`glam/lip_plump_offsets.npz`).
  - The proof sheet `glam/proof/proof_lashseat8_front.png` shows a standalone bald head with a neck stub.
- The GNM head mesh is **not in either repo**: `docs/build-a-bitch/tools/gnm/assets/` is gitignored. It is re-derivable from the public google/gnm-v3 weights (Apache-2.0, sha256-gated, see `tools/gnm/README.md`). It is not on this box.
- **No artifact puts THIS head on any Megami body:**
  - COMPOSITE.md §5 lists "integrate onto the shipping body" as a future step.
  - WH's body-integrated GNM face (`megami-angel-gnmface-v2.glb`, corr3_a on body v5, PRs #1701/#1702, open, "do not merge") is a different fit artifact. Its lash merge (`megami-angel-gnmface-v2-lashfix.glb`) carries the **v7** lashes, not v8.
  - PARTS-REGISTRY.md forbids moving lashes from another head by a single transform. So v8 on a spliced body head needs the v8 builder re-run on that head's own margin.

## 2. Which afro exists, and whether it is passable

| artifact | where | state |
|---|---|---|
| `customization/parts/megami-hair/megami-hair-angel-afro/megami-hair-angel-afro.glb` (81,320,784 B) | WH main, last change 0c30e05 (PR #1689 build12) | **pre-fit**. Measured below: cap rim gap p50 35.4 / max 110.6 mm; the mass covers the face |
| FIT5 (dome fit + repaired mass) | WH hair lane, "on disk" (REPORT-ADDENDUM-lane12) | not in any repo or release |
| v6 line (9 refits, best v6d 3.11 / bad 1) | WH PR #1714 (open) | **"NO AFRO FILE SHIPS"**: growth gate fails at the temple fans |
| relaunched lane checkpoint (214 → 162 mm mass, rebuilt cap, 22 verts inside) | owner's paste, t72 | not pushed to any WH/PPP branch, PR or release (checked 2026-11-10 ~08:55 CST: `ls-remote` heads, PR list, releases), and not on this box |

So **no gate-passing afro is available.** The active hair lane owns the correction. This lane does not fit, offset, resize or ship any afro.

## 3. Measurements (reproducible: `tools/hair-fit/afro_attach_audit.py`)

Placement = WH stage's rigid head-joint delta (−0.0001, −0.1491, +0.0011) m. Body = WH Angel default v4 at AngelBody = 1. Results in `docs/megami-afro-attach-audit-proof-2026-11-10/audit-build12-on-v4.json`.

- Skull half-extents from the head-region bbox centre: x 61.7, y 62.7, z 76.1 mm (the checkpoint says "~65–80 mm").
- Afro mass outer extent from the same centre: front 191.6, back 208.4, left 212.9, right 206.0, crown 201.1 mm. The checkpoint's "~214 mm every direction" is consistent; the 1–2 cm spread depends on which centre is used.
- Cap rim (lowest 3% per 15° sector, n = 127) gap to the body: p50 35.4 mm, max 110.6 mm.
- Hair on the inner side of the body surface (nearest-vertex normal test, a coarse instrument): cap 32 / 4,680, mass **6,698 / 1,016,713**, of which neck 1,955 and shoulder/chest 4,743, all in bind pose. The owner note's "~21,000 body penetrations" comes from the hair lane's instrument and is not reproduced here; it is not reconciled to this number.
- Shoulder-contact proxy through MegamiWalk (runtime harness, 20,335 sampled mass verts inside capsules Neck→Left/RightArm, r 0.055 m): **321–369 per frame across 13 frames**, never zero.
- **90 vs 185 mm (reconciled from WH REPORT-ADDENDUM-lane12.md):** these are two different measures.
  - ~165–190 mm is the vertical distance between the authored temple rim verts (h −0.118…−0.144) and her true temple hairline (h +0.047/+0.055) from her own AngelHairScalpCap.
  - ~90 mm is the extra rim PATH length at the temples that a placement-only refit would have to stretch.

## 4. Runtime harness (playable-path attachment, inspection only)

`tools/runtime-census/hair-attach-harness.html` + `.mjs` loads a body GLB plus a hair part.

- The part is re-parented under the body's **Head bone**, so it follows the head through the clip. It is head-rooted, not a world-space overlay.
- It never moves or resizes hair geometry.
- Close views: front (hairline), side (temple/ear), back (nape), 3/4, and shoulder at walk time t. There is a `sweep` for the shoulder-contact proxy and `hide` to drop her source bun (three.js names it `Hair001`).
- Frames are in `docs/megami-afro-attach-audit-proof-2026-11-10/`:
  - `afro-build12-attach-sheet.png` (labelled FAIL / NOT SHIPPED): front, side, back, 3/4, shoulder-walk, plus the no-part default.
  - `default-hairpart-hidden-bald-front.png`: the bare scalp the part must seat on.
  - In every afro frame the curl mass covers the face and the temples down to the chin and sits through both shoulders. This is the helmet the owner described.

## 5. What would make it shippable (dependencies, in order)

1. A hair-lane afro that passes the WH HAIR-FIT-STANDARD gate. The failing gate today is the temple-fan growth term; the next is the checkpoint's offset-surface cap re-run. The gate must pass on the body it is fitted to: the checkpoint says v5. The v5 handoff keeps v4's curves above y 0.905, so the head is expected to be identical, but this lane has not verified that by vertex compare.
2. Shoulder/chest collision + scalp-rooted secondary motion, also from the hair lane. When the lane ships, re-run `afro_attach_audit.py` and the harness `sweep` here; both must show zero inside / zero shoulder hits.
3. For "this face": a splice of the GNM v3 + glam head onto the chosen Megami body, then the v8 builder re-run on that head's own margin. The lash spec stays frozen (curl 45 / 27–28, flush counts, lowers byte-preserved). Missing artifacts: the GNM head mesh (`gnm_head_web.bin`, off-repo) and the spliced body+head GLB (does not exist).
4. Only then: a registry entry/part wiring in the Models viewer. `tests/megami-model.test.mjs` now asserts `AngelAfro` is absent from the shipped default until that happens.

The default look (WH Angel default **v4** body, AngelFace = 0) and the "Megami (Parvati attire and face)" variant are unchanged.
