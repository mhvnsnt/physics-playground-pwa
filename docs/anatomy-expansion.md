# Anatomy expansion — parallels to AnatomyTOOL, horizontal and vertical

Plain version: AnatomyTOOL is one free university body map. This job pulls
in everything else that goes with it — other free body maps like it
(horizontal), and the deeper layers of the same body (vertical) — and
wires them into Physique Lab as numbers and tables, not as a 340 MB mesh
on a phone.

## Horizontal parallels — same kind of thing, different source

| Source | Licence | What was pulled / wired | What is pattern-only |
|---|---|---|---|
| Z-Anatomy (already used) | CC BY-SA 4.0 | Measured file: Z-Anatomy.blend, 2,562 mesh objects, 3,900,989 verts, 7,746,901 polys, Zenodo 4953712, MD5 231a7c2f3b118ce250404a968fbd0525. All layer counts below come from this file. | — |
| BodyParts3D (DBCLS, Japan) | CC BY-SA 2.1 Japan | The atlas Z-Anatomy was cleaned up from. Complete adult male body, every part named by FMA term. | Its own meshes were not re-downloaded here; Z-Anatomy is the measured copy. |
| Open Anatomy Atlas (Cognition Lab, Shiv Nadar University Chennai) | App code: MIT | The viewer that runs on BodyParts3D + Z-Anatomy data: rotate a whole body, peel it back system by system, click a structure to name it, cut CT-like sections, quiz. Wired as the pattern for the new Anatomy Layers lab: pick a layer, see its structures, see which bone they follow. | The app itself was not copied into Physique Lab; only its layer-peeling pattern was rebuilt in our lab code. |
| Visible Human Project (NLM, USA) | Public domain (US government data; no licence required since 2019) | Male: 1,971 axial cryosections, 1.0 mm spacing. Female: 5,189 cryosections, 0.33 mm spacing. Released 1994 (male) / 1995 (female). Wired as the reference for the female lower-limb geometry below. | The 15 GB / 39 GB image sets were NOT downloaded here; only the published geometry counts and the female/male distinction are wired in. |
| Visible Human Female lower-extremity geometry (Univ. of Denver, NIH grant U01 AR072989) | Publicly available, NIH-funded | Per subject, pelvis to ankle: 76 muscles, 28 bones, 16 joint cartilages, 8 ligaments, 2 fat geometries. 260 geometries total across both subjects, no overlap between structures in final form. This is the measured female-specific layer. | Full mesh files were not downloaded here; counts and range are wired in, meshes stay as a future local-only step. |
| HuBMAP / NIH Human Reference Atlas, 3D Reference Organ Set, Female (Visible Human Female), via EasyAnatomyLab | CC BY 4.0 | Female organ list wired as proxies: pelvis, uterus, uterine tubes, ovaries, vagina, ligaments, breasts, bladder, urethra, female skin, fitted to a shared skeleton. | The organ meshes themselves were NOT downloaded or measured here. The female pelvic organs in the lab are therefore labelled PROXY, placed relative to measured male pelvis anchors (bladder 0.885, sacrum 0.904, pelvic floor 0.844), not claimed as measured female mesh centres. |
| NIH 3D (3D Print Exchange) | US government repository, free to download/share/visualise | Listed as a future source for individual biomedical models. No file claimed from it here. | Pattern-only for now. |
| 3D Neurosurgery / 3D anatomy atlas (Drozguraksan team) | CC BY-SA 4.0 (models), CC BY 4.0 (text) | Bone and vessel models from Z-Anatomy, own nerve-root and implant models shared under the same licence. 188 structures, 11 models, cited as a nerve/vessel example. | Not downloaded here; cited, not wired as meshes. |
| Complete Anatomy / Visible Body (3D4Medical / Elsevier) | Commercial, yearly licence | — | PATTERN ONLY. Not copied, not downloaded, no purchase. Their layer-peeling and system-by-system UI is the same pattern as Open Anatomy Atlas, which is the open version actually used. |
| Primal Pictures | Commercial | — | PATTERN ONLY. Not copied, not downloaded, no purchase. |
| AnatomyTOOL Lyon female pelvic organs video | CC BY-NC-ND (video) | Cited for the structure list only (bladder, vagina, uterus, fallopian tubes, ovaries). | NOT used as a mesh source: a NoDerivs video cannot be remixed or built upon for distribution, so it is not wired in as data. |

## Vertical expansion — deeper layers of the same body

All counts below are measured from the Z-Anatomy file, unless a row says
otherwise. Collection totals include insertion copies, so they are
collection entries, not unique muscles or bones.

### Skeleton
- Ribs: 24 named meshes. Vertebra discs: 27 named discs. Sacrum: 1 mesh.
- Bone-named collection entries: 349. Joint collection entries: 455.
- Follows: pelvis, spine (abdomenLower), chest (chestUpper), head, limbs.

### Muscles
- Gluteus: 16. Pectoralis: 20. Biceps: 28. Triceps: 12.
- Muscle collection entries: 1,025 (includes insertions).
- Jiggle / softbody check muscles: pectoralis major, gluteus maximus,
  rectus abdominis, diaphragm, levator ani, biceps, triceps.
- No muscle was re-rigged: the atlas has no armature, it is a static atlas.

### Organs
- Heart 2, lung 6, liver 8, stomach 1, colon 5, bladder 3, kidney 6,
  spleen 1, pancreas 1, diaphragm 1, aorta 4, trachea 2, prostate 2.
- Uterus 0, ovary 0 in this male-first file. See Female below.

### Blood vessels (vascular)
- Cardiovascular collection: 434 entries.
- Aorta: 4 named meshes (ascending, thoracic, abdominal).
- Artery / vein collection entries: 29.

### Nerves and brain (nervous)
- Cerebrum collection entries: 75.
- Z-Anatomy adds brain nuclei and nerves by description (Open Anatomy
  Atlas); no separate nerve count was measured in this file, so none
  is invented here.

### Lymphatic, skin and fat
- Lymphatics: added in Z-Anatomy by description; no separate count
  measured in this file.
- Fat: 2 geometries per subject, pelvis to ankle, Visible Human
  Female lower-extremity set (see above).
- Skin: surface layer in the atlas; the phone lab uses the character's
  own skin mesh, not the atlas skin.

### Female layer — the gap, filled honestly
- The Z-Anatomy file is male-first: 0 uterus, 0 ovary. That gap is NOT
  papered over.
- Measured female-specific data wired in: Visible Human Female lower
  extremity, pelvis to ankle — 76 muscles, 28 bones, 16 cartilages,
  8 ligaments, 2 fat geometries per subject.
- Female pelvic organ list wired as PROXIES, anchored to the pelvis
  bone, placed relative to measured pelvis anchors: bladder 0.885,
  sacrum 0.904, pelvic floor 0.844. Uterus sits between bladder and
  sacrum, above the pelvic floor; ovaries lateral to it; tubes, vagina,
  breasts and female skin follow the same proxy rule. These are NOT
  claimed as measured female mesh centres.
- Source for the proxy list: HuBMAP / NIH Human Reference Atlas,
  Visible Human Female organ set, CC BY 4.0.

## Softwares / projects / tools that go with it

| Tool | Licence (checked) | How it is wired in |
|---|---|---|
| OpenSim (Stanford / NIH Simbios) | Apache 2.0 (opensim-core) | Biomechanics pattern: musculoskeletal models, joint degrees of freedom, muscle-driven movement, joint loads. Published example model (Raabe et al.): 21 segments, 30 degrees of freedom, 324 musculotendon actuators — cited as an example, NOT a Physique Lab measurement. Physique Lab keeps its own Verlet/XPBD jiggle + softbody labs; OpenSim numbers are the reference for joint/muscle ranges, not a copied solver. |
| FEBio (Univ. of Utah / Columbia) | Source: MIT (from v2.9, 2019); downloadable binaries carry a more restrictive licence, registration required | Finite-element soft-tissue pattern: nonlinear large-deformation biosolid mechanics, hyperelastic materials. Wired as a reference only — no FEBio binary was downloaded or bundled here, and the restrictive binary licence is why the source licence alone is not quoted as a free binary. |
| SOFA framework | LGPL v2.1 | Real-time soft-body simulation pattern, plugin architecture. Wired as a reference only — no SOFA code was bundled here. |
| GIBBON (MATLAB toolbox) | Free / open source | Segmentation, meshing and finite-element interface pattern, including its FEBio interface. Reference only. |
| Blender anatomy tools | Blender (GPL) | The atlas itself is a .blend; all measurements here were taken in Blender 5.2.0, file as-is, no re-rigging. |
| Diffeomorphic (import_daz) | Free, as used in the earlier AnatomyTOOL job | Anatomy-to-rig bridge pattern: Genesis figures already in .blend form are Diffeomorphic output, not fresh .duf imports. No new Diffeomorphic import is claimed here. |
| MakeHuman / MPFB | Free / CC0 core | Parametric human base pattern, already local in primaries. No new MPFB anatomy mesh is claimed here. |
| Open Anatomy Atlas app | MIT (app code) | Layer-peeling viewer pattern, rebuilt in lab-anatomy-layers.js. See Horizontal table. |
| 3D Slicer | Free / open source (BSD-style) | Medical-image segmentation / model-to-model distance pattern, cited from FEBio workflows. Reference only. |

## What was wired into Physique Lab

- New served lab: lab/lab-anatomy-layers.js, "Anatomy Layers", after
  "Anatomy Reference" in Lab.order. Clean layer buttons (Skeleton,
  Muscles, Organs, Blood vessels, Nerves & brain, Lymphatic & skin/fat,
  Female pelvis) and a clean table per layer. No terminal debug view.
  Tap handler returns false, so camera drag/rotate keeps working.
- Docs: docs/anatomy-expansion.md (this file),
  docs/anatomy-layers.json (machine-readable layers + counts),
  docs/anatomy-sources.json (per-source licence + status).
- Bone map: the 21-job universal skeleton is unchanged in structure;
  this expansion adds layer counts and female proxies to it, it does
  not invent new bone names. Female pelvic proxies follow the pelvis
  bone, breasts follow chestUpper, as labelled in the lab.
- Diagram: ~/workspace/anatomy-expansion-work/anatomy-layers-diagram.png
  — layers from outside in (skin/fat, muscle, skeleton, vascular,
  nervous, organs, female pelvis proxy), with measured counts.
  Delivered in chat by the parent, not as a viewer link.

## What is NOT done, with the workaround used

1. AnatomyTOOL June 2025 retopologised blends: still not downloaded
   (network block in the earlier job). Workaround: Z-Anatomy
   predecessor, same lineage, measured above.
2. Female pelvic organ meshes: not downloaded or measured. Workaround:
   proxy placements relative to measured pelvis anchors + the
   measured Visible Human Female lower-limb counts, all labelled.
3. Full female torso mesh: not present in any open source found here
   as a single measured file; the HuBMAP female organ set is a list
   fitted to a shared skeleton, not a standalone measured torso.
   Workaround: proxies + lower-limb counts, as above.
4. OpenSim / FEBio / SOFA solvers: not bundled or run here.
   Workaround: their patterns and published numbers are referenced,
   Physique Lab's own Verlet/XPBD labs stay the phone solver.
5. Live-browser / real-phone check of the new lab: generic subagents
   cannot operate a live browser. Workaround: JS syntax check + JSON
   validation + served-file patch verification; parent delegates a
   live check after publishing if wanted. No deployed URL is guessed.
