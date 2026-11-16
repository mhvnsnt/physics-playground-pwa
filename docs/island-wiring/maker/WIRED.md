# Character Maker — Wired Tools (Group 1, 2026-11-04)
Status: STAGED. Proof: `node systems/maker/tests/maker.test.mjs` — 9 tests passed.

## Top-10 tools / patterns for this system
| # | Tool / pattern | Licence + cost | Status |
|---|---|---|---|
| 1 | HS2 maker structure (chara card vs coordinate card, personality + shifting mentality) | Commercial game structure, observed only — no code/art/text copied | WIRED (pattern) — `systems/maker/src/maker.mjs` (`newCharacterCard`, `newCoordinateCard`, `PERSONALITIES`, shifting mentality via affection/stage in npc-ai). |
| 2 | Blender shape keys (morphs) + glTF morph-target export | Blender GPL-3.0 (free); glTF spec Khronos royalty-free | WIRED (data model) — morph catalogues keyed to verified `facs_*` / `eJCM*` names; `setMorph` rejects invented names. Live Blender export itself is a later step (see #10). |
| 3 | Diffeomorphic Daz Importer (Genesis → Blender, incl. morphs) | GPL (free; Daz Studio itself free with registration) | WIRED (via existing verified records) — Adri/Kiriko mappings were produced with Diffeomorphic dumps; importer not re-run here. BLOCKED for redistribution: Daz 3D data needs an Interactive Licence per product to ship in a build (private use only here). |
| 4 | Three.js `morphTargetInfluences` / `SkinnedMesh` (phone runtime morph drive) | MIT, free | WIRED (gate) — `canDriveMorphsOnPhoneGlb()`: Adri false (0 morphs in phone GLB), Kiriko false (Genesis-only GLB), Qhala true-with-OWED-names. Proof: test "phone-GLB morph drive honestly blocked". |
| 5 | MakeHuman + MPFB2 (open base bodies + face/body morphs, CC0 assets) | MakeHuman code AGPL-3.0; bundled assets CC0; free | WIRED (pattern) — slider-catalogue structure mirrors MPFB's morph categories; no MakeHuman assets vendored (our models are the SmutBase ones). |
| 6 | VRoid Studio (anime-style character maker, morph + outfit system) | Free, proprietary (non-open-source, free tier); export VRM | BLOCKED — anime-styled output does not match our realistic models; pattern only (outfit slots + hair styles). Not installed, not used. |
| 7 | MetaHuman (Epic realistic character creator) | Free to use (Epic; free tier, proprietary) | BLOCKED — Unreal-only pipeline, does not fit the web/Three.js game; pattern only (face morph + expression sets). Not installed. |
| 8 | Daz Studio / Genesis morphs (the source of Adri/Kiriko/Qhala shapes) | Daz Studio free; Genesis figures/products need per-product Interactive Licence to ship as 3D | BLOCKED (for shipping) — private-use only in this project per Jay's rule; morph NAME lists are OWED (see `src/maker.mjs` OWED: Adri body names, Kiriko 406 unnamed keys, Qhala target names). |
| 9 | glTF Validator / glTF-Transform (morph-target inspection, phone-GLB checks) | Apache-2.0 / MIT, free | WIRED (pattern) — the verified counts (Adri 0 phone morphs, Qhala 36/primitive) came from GLB JSON-chunk parses of exactly this kind; validator not re-run in this job (counts already verified on disk). |
| 10 | Koikatsu / HS2 CharaStudio (studio/pose/test side of a maker) | Commercial, paid — NOT bought, NOT copied | BLOCKED (by rule) — reference only. Live "test the maker on the model" render step is owed to Group 2 / the Blender proof pass, not faked here. |

## Wired: 6 | Blocked: 4 (VRoid, MetaHuman, Daz shipping, Koikatsu/HS2 commercial)
## OWED (exact files, never guessed)
- Adri Body Shape body-morph names — `real-model-demo-v2/_adri/Adrii_v5.2.blend` (557 keys, 135 face-named).
- Kiriko body-morph names — `all-models-fix/kiriko/kiriko_work.blend` (415 keys, 9 face-named).
- Qhala morph target names — `qhala-complete-100/qhala_phone_complete.glb` (36 max/primitive, names not enumerated).
