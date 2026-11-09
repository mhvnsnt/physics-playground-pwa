# ASSET-HUNT — production fluid / anatomy / effect assets for the biology materials + emission-pattern systems

Hunt date: 2026-11-09. Owner order (2026-11-09 ~13:13 CST): *"we had gut stuff from SmutBase and other things like saliva and cum and etc packs and stuff that should help with all this and should be in the repos — and you can find more stuff online to help with any of this on sites like SmutBase and etc that we don't have or may need."*

Method: (1) Blender 5.2.3 headless inspection of every held SmutBase source blend (objects, verts, materials, shape keys, images, modifiers, particles), (2) glTF JSON-chunk parse of the held source GLBs, (3) code search + tree listing of both repos and their release manifests, (4) web hunt (SmutBase/Open3DLab, itch.io, GitHub, Daz, Nexus, NIH). Licence for every item is logged as found. Per the owner's 2026-11-09 ~13:14 CST ruling, licence status does not gate pulling; provenance is still recorded here for the record and any future commercial release.

**Headline verdict:** the "gut stuff" the owner remembers is real — but it is **belly inflation / bulge MORPHS**, not gut meshes and not fluid packs. No held blend contains a single fluid mesh, liquid material, saliva asset, intestine/stomach/bladder mesh, or fluid simulation setup. What we hold that serves these systems is morphs (inflation, bulge, urethra, tongue), eye-moisture materials, one genital add-on material set, and a solid stack of in-repo fluid/wetness CODE. The fluid-geometry and internals gaps are listed in §4 with the procedural routes that fill them.

---

## 1. HELD inventory

### 1a. SmutBase source blends — inspected 2026-11-09 (Blender 5.2.3, `xvfb-run -a`)

Store of record: WH release `smutbase6-fidelity-sources-20261106` (whole-file SHA-256 in its MANIFEST; the four files below were re-downloaded and inspected at those exact sizes). Provenance: SmutBase community ports, collected by the owner; per-file author/licence terms were not recorded at intake — **licence: unrecorded (community port, presumed non-commercial per SmutBase norms)**.

| Blend | Body mesh | Fluid/internals-relevant contents | State |
|---|---|---|---|
| `chatur-rahkasa.blend` (58,612,487 B) | `RahkasaBody` 29,489 v, 99 shape keys | **THE "GUT STUFF":** `Inflation Shapes` family — `BellyStuffed`, `BellyBalloon`, `BellyBulgeStruggle1–6`, plus `BellyPregnant`, `BellyDefine/Chubby/Undefined`, `BulgeGroin1`, `BulgeGroin2`, `VagOpen/VagOpen2/VagOpen3`, `VagPuffy`, `VagLipsPuffy`, `VagClitBigger`, `AnusOpen`, full breast-shape family. Separate `NSFWNipples` mesh (169 v). Materials: 6 (`Rahkasa_Body/Head/Eyes/Hair`, AO) — no fluid/wet material. 9 packed textures. | Blend only; shipped Chatur/Rahkasa GLB carries 98 body morph targets with targetNames (per `docs/face-tongue/mappings/rahkasa.md`, verified from file) — inflation family survives in the GLB target set |
| `pond-tsuyu.blend` (43,866,066 B) | `tsuyu` 20,911 v | Bulge keys on body + `suit` (12,403 v): `BellyInflate`, `PenisShapeBelly`, `PussySpread`, `AnusSpread`, `NipplePenetration.L/R`. **`Penis` mesh 5,120 v with emission-morph set: `Urethra0–3`, `PenisForward`, `PenisBackwards`, `BallsGrowth`.** `Bulge` mesh 4,144 v (suit-bulge prop). `mouth_template` 1,706 v, `face_template` 80 v. Tongue only as keys (`tongue-out`, `tongue-out2`). 11 materials, 11 packed textures. | Blend only (source); rebuilt Pond GLB on PP/WH mains per fidelity programme |
| `ryusan-mina.blend` (33,814,160 B) | `Mina` 20,719 v | Same SFM-port lineage as Pond: same `BellyInflate` + `PenisShapeBelly` keys, same `Penis` mesh (5,120 v, identical `Urethra0–3` set), `mouth_template` 1,706 v, `Fur` 2,417 v. 7 materials. | Blend only (source) |
| `tobi-mirko.blend` (32,437,164 B) | `Mirko` 21,706 v | Same lineage again: `Penis` 5,120 v + `Urethra0–3`, `Bulge` 4,144 v, `mouth_template` 1,706 v; body keys are face/genital only (no belly-inflate keys on this one). 10 materials, packed textures incl. `mirko penis`. | Blend only (source) |

**Negative results, all four blends (verified by full object/material/modifier census):**
- Fluid / liquid / saliva / semen meshes or materials: **none**
- Gut / intestine / stomach / bladder / uterus / organ meshes: **none**
- Mantaflow domains, fluid modifiers, particle systems: **none**
- X-ray / internals variants: **none**

### 1b. Megami / Menajerii commission packages — WH release `megami-menajerii-smutbase-20261023`

Provenance: owner's paid commissions (ParvatiCommission / VixenCommission); terms as recorded at intake = owner's commission, full use in his projects. The .blend split-parts (Parvati ≈596 MB, Vixen ≈985 MB) were **not** re-downloaded for this hunt (bandwidth); the GLB JSON chunks were parsed instead — object/material census is complete from the glTF chunk, vert-level detail is GLB-grade, not blend-grade.

| Asset | Contents relevant here | State |
|---|---|---|
| `parvati-full.glb` (191,604,148 B declared; local copy truncated at 99,973,212 B — use the release copy) | Daz Genesis 8 Female export, 25 meshes / 69 materials / 66 images. Materials include **`GP_Torso-1`, `GP_Torso_Back-1`** (third-party genital add-on material set), `EyeMoisture-3/-4`, `Lips-2`, `Teeth-2`. **No fluid, saliva, or internals meshes**; meshes are Daz `geometry-*` body/clothing parts. | Release; PP rebuild supersedes it (below) |
| `examples/megami/Megami.glb` (PP main, PR #104) | **474 Daz morph targets** on the HD body — incl. **29 `ZTongue` targets** (Length, Base InOut, Curl, Twist, Width, Thickness, Ridge, Forked…) and the single belly-capacity morph `GP_Penetration Bulge`. Tongue is morph-driven (no tongue bones). Recorded limits stand: no blink morphs; belly capacity thin (one morph, ≈1.3 cm). | **In repo, drivable** — the strongest held mouth/tongue asset |
| `vixen-full.glb` (629,742,368 B declared; local copy truncated) | 29 meshes / 69 materials / 0 embedded images. Same Daz material family (`GP_Torso-1`, `EyeMoisture-2`). No fluid/internals meshes. | Release; Menajerii rebuilds on WH main |

### 1c. Held CODE + anatomy assets (already in the repos)

| Asset | Location | What it serves | Licence (as recorded) |
|---|---|---|---|
| Mantaflow FLIP fluid stack (`fluid_setup.py`, `bake_fluid.py`, `presets.json`) | PP `tools/blender5/fluids/` | Offline liquid bakes (fill / pour / splash presets) → mesh sequences for emission/stream geometry | In-house build on Blender's built-in solver (GPL Blender, own code) |
| Particle fluid lab (400-particle pool, Water/Slime viscosity toggle, splash rings, splat/wetness port of WaterDropletSystem) | PP `lab/lab-fluid.js` | Runtime emission particles + surface wetness in the PWA | In-house |
| Exertion sheen / wetness material (`sheen(saturation, heat)` → roughness↓ clearcoat↑) | PP `local/friend-ideas/wetness-material.js` | Sweat/wet-look shading driven by biology state | In-house |
| Z-Anatomy atlas (BodyParts3D-derived full-body anatomy .blend, 356 MB uncompressed; Zenodo 4953712, MD5-verified at intake) | Recorded in PP `docs/anatomytool.md`; file held from the AnatomyTOOL lane | Organ PLACEMENT map (heart, lungs, liver, stomach, bladder, pelvic floor anchors). **Male model: NO uterus, NO ovaries** (0 matches at intake) — female pelvic organs remain own-build proxies + HuBMAP HRA | CC BY-SA 4.0 (BodyParts3D: CC BY-SA 2.1 JP) |
| HuBMAP HRA female organ set | PP `docs/build-a-bitch/` (PR #78) | Female anatomy of record for the biology system | CC BY 4.0 |
| Biology materials runtime (55 mechanism-traced palette entries, `materials.mjs`, `fluid-appearance.mjs`) | PP `docs/build-a-bitch/biology-runtime/` (PRs #133/#136) | The COLOUR/CONSISTENCY brain the pulled geometry plugs into | In-house |
| MPFB2 pack catalogue | PP `docs/build-a-bitch/MPFB2-LICENCE-LOG.md` (PR #77) | 39 CC0 packs catalogued (≈1,495 MB), 25 CC-BY packs flagged; **no fluid/internals packs among them** — bodies, clothes, targets only | CC0 (catalogued packs) |

---

## 2. FOUND ONLINE (not held)

| Candidate | Source | Licence (as stated at source) | Price | Fitness note |
|---|---|---|---|---|
| **SmutBase project catalogue** (smutba.se — fluid/wet/genital add-on projects exist across the catalogue; e.g. the SpikeDK genital-asset project surfaced in search) | smutba.se/project/… | Per-project author terms; site norms = free download, typically non-commercial; **site ToS forbids scraping** | Free (account + site's own download flow) | **BLOCKER (tooling, not licence):** this lane's page-fetch tool refuses the smutba.se domain outright, and downloads run through the site's account flow — pulling SmutBase items needs the browser lane with the owner's saved login. No specific fluid pack could be verified by name from outside the site's search; treat all SmutBase fluid-pack claims as UNVERIFIED until the browser lane looks inside. |
| SPlisHSPlasH (SPH fluid solver, RWTH Aachen) | github.com/InteractiveComputerGraphics/SPlisHSPlasH | MIT | Free | High-end offline particle fluid (Blender/ParaView export path) — the heavy artillery behind the Mantaflow stack for hero emission bakes. Catalogued, not vendored (C++ library; wire as a tool, not an asset). |
| Kibbitz — Particle Textures (202 textures + flipbooks; liquids set: drops, puddles, splats, bubbles 128–512 px, white/tintable) | kibbitz.itch.io/particle-textures | itch.io seller terms (use in projects; no redistribution of source files) | Paid (price on page; not pulled) | Direct fit for emission sprite/flipbook work in the PWA (squirt/stream splats, vomit splats, sweat drops). **Owner's call** — small-ticket. |
| SEAMPROOF — Water and Splash VFX Pack (10 effects, 4K sprite sheets + alpha WebM; free single-effect trial) | seamproof.itch.io/water-splash-vfx | Commercial use included, attribution optional, no resell/redistribution as a pack | $7.49 | Crown-splash/jet/droplet-ripple sheets are emission-shaped; trial effect is free via the site's own flow (browser lane). |
| bubbabba — Liquid VFX (105 pixel-art liquid effects × 7 liquids incl. blood/ink/honey) | bubbabba.itch.io/liquid-vfx | Use + edit in free/commercial games; no resell/redistribution, no AI training, no NFT | $4.95 | 2D/pixel style — wrong register for the realistic build; catalogued for completeness. |
| Vefects — Realistic Water VFX (Godot, 82 refractive effect scenes: streams, leaks, splashes, puddles) | vefects.itch.io/realistic-water-vfx-godot | Seller terms on page | $41.39 | Godot-native; PP is three.js — shader ideas portable, scenes not. Catalogue only. |
| Daz — Wet Body Iray Bundle (Genesis 2/3 F; geometry shells + 12 Iray decals: drips, wet skin) | daz3d.com/wet-body-iray-bundle-for-genesis-3-2-female-s | Daz standard licence (interactive licence extra) | $40.95 | The commercial wet-look benchmark for Daz figures (our bodies ARE Daz-lineage). Daz-Studio-only format; useful as reference/benchmark, not a three.js asset. Owner's call. |
| Nexus Mods — "Sporty Sexy Sweat" (Skyrim SE specular wet-skin texture set, CBBE/UNP/BHUNP) | nexusmods.com/skyrimspecialedition/mods/68204 | Mod author terms on page | Free (Nexus account download) | Specular-map approach validates our sheen module's direction; textures are body-map-specific (Skyrim UVs) — technique reference, not a drop-in. Download needs Nexus login (browser lane). |
| NIH 3D (successor to NIH 3D Print Exchange) + HuBMAP HRA reference objects via NIH | 3d.nih.gov | CC / public domain per model | Free | Extra organ STL library (hearts, Visible Human HRA objects). Our anatomy of record already covers the need (Z-Anatomy + HuBMAP); catalogue as the overflow source for specific organs. |

---

## 3. PULLED in this hunt (landed with this doc)

Both pulls are small, complete, and vendored byte-identical under `docs/build-a-bitch/assets-hunt/vendor/` (store badges/screenshots excluded, noted per repo):

| Pull | Upstream | Pinned commit | Licence | Serves |
|---|---|---|---|---|
| WebGL-Fluid-Simulation (Pavel Dobryakov) — GPU stable-fluids splat solver, single `script.js` | github.com/PavelDoGreat/WebGL-Fluid-Simulation | `a2d292931f19d9b3b9f564e23e6c32729d2121c3` (2024-11-12) | MIT (LICENSE vendored) | The emission-pattern lane's stream/splat rendering prototype: dye-advection splats are exactly how squirt/vomit/stream events should read at PWA scale |
| three-fluid-sim (Andrés Valencia Téllez) — three.js TypeScript fluid passes (advection, divergence, Jacobi, boundary, touch force/colour) | github.com/amsXYZ/three-fluid-sim | `1a03b276289d82f243db3cf780205da7661201ea` (2020-02-12) | MIT (LICENSE vendored) | Same solver family pre-factored into three.js passes — the integration-shaped version for the PWA's three.js stack |

SHA-256 (key files): wfs `script.js` `291d86de38ea23b8fb63d1879afeea77e9a4556900bbd67e13bc1d5ea007ce4e`; tfs `src/index.ts` `e7434175f98879f20f942e57ad3f85d50415ffc2ae290fe74ca2335f2bc9574d` · `src/passes/AdvectionPass.ts` `e27eaff495f469f80316312485623494aaa01fa8e40d67b5e59a7d845e3790dc`. Full per-file hashes are reproducible from the landed blobs; upstream commits above pin the source exactly.

**Not pulled, with reason:** Parvati/Vixen commission .blends (≈1.6 GB split parts — already stored in the WH release; re-pull only when a lane needs blend-grade inspection) · SPlisHSPlasH (tool wiring, not an asset) · all paid itch.io/Daz items (no-purchase rule — owner's call) · SmutBase site items (domain blocked to this lane's fetcher + account download flow — browser-lane job).

---

## 4. GAPS — what no held or cleanly-pullable source provides

These stay gaps in the catalogue and feed the procedural-generation plans; nothing here is faked or relabelled.

1. **Saliva geometry** (strands, drool strings, mouth-webbing): no held asset, no verified SmutBase pack identified from outside, no clean generic pack found. → Procedural route: catenary strand meshes + the vendored fluid passes for breakup; materials colours already exist in `materials.mjs`.
2. **Semen / emission fluid meshes** (stream, pool, drip, splat geometry): none held. The held `Urethra0–3` morphs (Pond/Ryusan/Tobi) shape the SOURCE, not the fluid. → Procedural: Mantaflow pour/stream bakes (held stack) + WebGL-fluid splats (pulled above).
3. **Female internals meshes** (vagina/uterus/bladder/rectum as fitted game meshes): Z-Anatomy is male (no uterus/ovaries); HuBMAP HRA is the anatomical reference of record, not a fitted game mesh; SmutBase blends hold NONE. → Own-build fitted proxies anchored to HRA measurements (existing programme), never relabelled medical.
4. **Gut / intestine meshes**: absent everywhere held. What exists is Chatur's **inflation morph family** (§1a) — surface deformation, not internals. Any "guts" presentation is a build job, not a pull.
5. **Sweat droplet / wetness decal sets for Daz-lineage UVs**: commercial benchmark exists (Daz Wet Body, $40.95, Daz-only format); our runtime answer is the held sheen module + materials palettes. No free drop-in found.
6. **X-ray / internals body variants** of the roster models: none held, none found as packs. → Build from Z-Anatomy/HRA anchors if wanted.

---

*Catalogue discipline: game assets are catalogued as game assets; HuBMAP HRA (CC BY 4.0) remains the anatomy of record; no SMPL-family body bases were pulled or catalogued as usable (pipeline exclusion). Prices verified at source pages on 2026-11-09; paid items were catalogued only, never bought.*
