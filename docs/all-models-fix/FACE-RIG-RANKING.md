# Face-rig ranking — measured from files, 2026-11-04

Private only. Nothing pushed. Counts are from parsed files, not model names or
marketing claims.

## Counting method (auditable)

- **GLB files:** the GLB JSON chunk was parsed directly (joint names live in
  JSON, so meshopt compression does not hide them — only skin *weights* are
  unreadable in meshopt files, which is a separate question). Counted: every
  joint listed in a skin's `joints` array. Two numbers are given where they
  differ:
  - **Unique names:** bone names deduplicated across skins in the file.
  - **Per-skin sum:** face joints counted separately per skin/armature, then
    added. Parallel rigs often reuse the same bone names, so the per-skin sum
    is higher than the unique-name count. Both are reported; the ranking is
    the same under either metric.
- **Original blends:** headless Blender 5.2, read-only (file opened, never
  saved), one script counting every bone in every armature
  (`/tmp/face_blend.py`, same patterns). Originals were only opened where the
  shipped GLB is known to drop a rig (Kiriko, Daldri, Adri, Jessy).
- **Face patterns** (case-insensitive, on the bone name): eye, eyelid, lash,
  iris, brow/eyebrow, nose, nostril, cheek, lip, mouth, jaw, chin, teeth,
  tooth, tongue, ear (as a standalone token, so "heart"/"clear" do not count),
  forehead, temple, face. **Mouth** = the lip/mouth/jaw/chin/teeth subset of
  face. **Tongue** = names containing "tongue" only.
- **Rigify caveat (read this before quoting a number):** Rigify rigs ship
  three layers for one functional bone — DEF (deforming), ORG (original),
  MCH (mechanism) — plus plain control bones. A "697 face bones" count is a
  joint count, not 697 independently animatable face controls. The DEF-only
  face count is given for the top Rigify models as the deforming-bone
  comparison. Daz/Genesis rigs use a different scheme (plain bones +
  `(drv)` driver duplicates), same caveat.
- **Morphs:** GLB "morph" numbers are the maximum morph targets on any one
  primitive in the file, not a total distinct-shape-key count. Original-blend
  shape-key counts are labelled as such. A model can have a rich face via
  morphs with few face bones (Jessy is the example) — that is stated, not
  hidden.
- **Not counted as face bones:** neck, head root, spine, hair rigs, body
  bones, and bones whose names only contain "face" inside another word
  (only one node in the whole set, "Facerig Properties", fell in the
  face-other bucket and does not change any ranking).

## Answer first

### Top 3 most face-boned models (shipped GLB, unique names)

| Rank | Model | Face bones | Mouth | Tongue | Total joints (file) | Source measured |
|---|---|---|---|---|---|---|
| 1 | **Qhala** (Qhala_complete.glb) | **697** | **265** | **94** | 2,237 across 2 skins (1,463 + 774) | `examples/qhala/Qhala_complete.glb` |
| 2 | **Daldri** | **412** | **108** | **13** | 1,047 | `examples/daldri/Daldri.glb` |
| 3 | **Kasumi** | **275** | **72** | **15** | 875 | `examples/kasumi/Kasumi.glb` |

Per-skin sums (same order): Qhala 695 + 613 = **1,308** face joints across
her two rigs (mouth 241 + 241 = 482, tongue 94 + 16 = 110); Daldri 412
(main rig only in the GLB); Kasumi 275 (single rig). Qhala wins by either
count, by a factor of ~3 over #2.

### Original full rigs (where measured — same top 3)

| Model | Original face bones | Mouth | Tongue | Source |
|---|---|---|---|---|
| Qhala | 1,308 across both rigs (see above; GLB complete already ships both) | 482 | 110 | GLB complete, 2 skins |
| Daldri | 402 (main rig) + 87 (metarig) = **489** | 108 + 21 = 129 | 13 + 3 = 16 | `Daldri_Final_2.02` blend, read-only |
| Kiriko (original) | 119 (Genesis) + 134 (Rigify) = **253** | 47 + 47 = 94 | 8 + 19 = 27 | `kiriko_src.blend`, read-only |
| Adri (original) | 133 (main rig; hair rigs 0 face) | 47 | 18 | `adri_src.blend`, read-only |
| Jessy (original) | 6 (eyes only) | 0 | 0 | `Jessy_v2.blend`, read-only |

Note the Kiriko trap: her **shipped** GLB carries only the Genesis rig
(face 123), so she ranks #13 shipped but #4 on her original full rig. The
Rigify 624-bone second rig is the known re-export fault for Kiriko.

### Best mouth rig

**Qhala, by a wide margin.** Her mouth system is the most segmented in the
set: upper and lower lips in segments 01–05 per side, plus lip midpoints,
mid-handles and bendy handles, jaw, jaw master, chin and chin handles, and
teeth bones — 241 mouth joints per rig (47 DEF deforming mouth bones in the
main rig alone). Next: Lestya (119, a detailed `c_lips_*` system with lip
segments, corners, smile offsets, teeth top/bottom and jawbone) and Daldri
(108; lip arms/offsets, jaw master, chin handles, teeth top/bottom).

### Best (real) tongue rig

**Qhala, again, and it is a real multi-segment chain, not a single bone.**
Main rig tongue: `tongue00`–`tongue14` (15 segments) in DEF, ORG and MCH
layers plus IK chains (`MCH-tongue00.ik` … `MCH-tongue14.ik`), hooks and
psockets — 94 tongue joints in the main rig, 16 more in the second rig.
Next real chains: Adri (18: `tongue01`–`tongue04` + `ik_tongue01`–`04` +
`inv_tongue` set + driver duplicates + `tongue_root`), Pond (17:
`Tongue1/1B/2/2B/3` + `Tuyutongue_A`–`L`), Madelyn (16: `tongue00`,
`tongue05`–`tongue19`, a segmented chain with no lip bones at all),
Kasumi (15: `tongue`, `tongue.001`, `tongue.002`, `tongue_master` + DEF/ORG/
MCH layers + `head tongue a/b`), Daldri (13; main rig `tongue`,
`tongue.001`, `tongue.002` in DEF/ORG/MCH/tweak layers).

### Models with NO tongue bones at all (count 0, explicitly)

Jessy (original and GLB), Lestya, Baigo, Rahkasa, Spooki, Orn,
Tobi, Ryusan, Menajerii, Megami, Chatur (Western Heart baseline rigs, 52–73
bones, no face system beyond eyes at most), Wolf womens (no rig in the
file at all), and all props/environments. YeahGal and YeahBoy have exactly
one single `Tongue` bone each — a placeholder, not a chain.

## Full ranking — shipped GLBs (unique bone names)

Total = unique joint names in the file's skins. DEF = deforming-layer face
bones (Rigify models only; blank where the rig uses another scheme, in
which case the plain bones ARE the deforming bones).

| Rank | Model (file) | Total | Face | Mouth | Tongue | DEF face | Morph max/prim | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | Qhala complete | 2,237 (2 skins) | 697 | 265 | 94 | 147 (main rig) | 36 | Two rigs; per-skin face 695 + 613 |
| 2 | Daldri | 1,047 | 412 | 108 | 13 | 82 | 26 | GLB = main rig only; original + metarig = 489 face |
| 3 | Kasumi | 875 | 275 | 72 | 15 | 71 | 0 | Single rig, exact 875 in original too |
| 4 | Lestya | 779 | 264 | 119 | 0 | — | 2 | Detailed lips, no tongue |
| 5 | Astra (fixed, staged) | 1,219 | 258 | 69 | 13 | 76 | 241 | Staged fix; shipped Astra.glb: 239 face |
| 6 | KirillVolkov / Wolf werewolf / Studio Female / GoldenThumbs | 706–743 | 232 | 63 | 13 | 71 | 0–2 | Same Daz-style face rig family |
| 10 | Baigo | 651 | 198 | 91 | 0 | — | 6 | Lips, no tongue |
| 11 | Lae'zel (female GLB) | 418 | 182 | 69 | 4 | — | 0 | `.Control` face rig + beard_* face bones; original 675 MB blend NOT opened (unverified original count) |
| 12 | Adri | 727 | 137 | 47 | 18 | — | 0 | Original rig face 133; + 135 face shape keys on main mesh |
| 13 | MrSmith | 609 | 134 | 52 | 8 | — | 137 | Male, included for completeness |
| 14 | Conduit | 688 | 131 | 51 | 8 | — | 0 | Daz Genesis face rig; Genesis 535 second rig dropped per file evidence (see Conduit decision) |
| 14 | Chun-li Summer | 684 | 131 | 51 | 8 | — | 0 | Same Daz face rig as Conduit, identical counts |
| 16 | Kiriko (shipped) | 246 | 123 | 47 | 8 | — | 0 | Genesis only; original full rig face 253 (see above) |
| 16 | BioFemale | 246 | 123 | 47 | 8 | — | 410 | Same Genesis face rig; morph-heavy body |
| 18 | Pond (boots fix) | 224 | 101 | 24 | 17 | — | 66 | Original 224-bone rig; morphs 66 body + 9 suit (audit) |
| 19 | Spooki (fixed) | 284 | 100 | 32 | 0 | — | 0 | Eyelash-heavy (61 eye bones incl. lash controls), no tongue |
| 20 | Succubus | 586 | 82 | 30 | 10 | — | 163 | |
| 21 | Scarlett | 251 | 68 | 21 | 15 | — | 14 | |
| 22 | Build-A-Bod | 174 | 65 | 26 | 4 | — | 0 | |
| 23 | Melanie | 487 | 48 | 12 | 3 | — | 0 in GLB | GLB carries 0 morph targets; original blend reported 113 keys total (audit) — face split unverified |
| 24 | Rahkasa | 976 | 40 | 12 | 0 | — | 98 | Morph-driven face (98 morphs), few face bones, no tongue |
| 25 | Essi | 542 | 38 | 14 | 4 | — | 80 | |
| 26 | Poppy | 464 | 30 | 11 | 4 | — | 87 | |
| 27 | Madelyn | 170 | 18 | 0 | 16 | — | 92 | Tongue chain only; lips/jaw bone count 0, face via 92 morphs |
| 28 | Orn | 482 | 14 | 2 | 0 | — | 18 | |
| 29 | Jessy 2.0 | 559 | 6 | 0 | 0 | 2 (eyes) | 45 | Face is morph-driven: 14 face shape keys on body; original blend confirms 6 face bones, 0 mouth, 0 tongue |
| 30 | YeahGal / YeahBoy | 74 | 5 | 0 | 1 | — | 13 | Eyes + iris + single Tongue bone |
| 31 | Piranha Plant | 117 | 1 | 0 | 0 | — | 16 | Not a human face model |
| — | Tobi / Ryusan / Menajerii / Megami / Chatur | 52–73 | 0 | 0 | 0 | — | 0 | Western Heart baseline rigs, no face system |
| — | Wolf womens | 0 joints | 0 | 0 | 0 | — | 0 | File is mesh-only; original unrigged (audit) |
| — | Milking Machine v1.03 | 38 | 0 | 0 | 0 | — | 14 | Prop, not a character |

## Morphs vs bones — the other way faces get rich

- **Jessy** is the clearest case: 6 face bones but 14 face shape keys on her
  body mesh (plus 12 on her bra) — expressions come from morphs, not bones.
- **Rahkasa:** 40 face bones but 98 morph targets — morph-led face.
- **Madelyn:** 18 face bones (2 eye-adjust + 16 tongue) but 92 morphs — the
  lips/jaw expression is morph-driven, the tongue is bone-driven.
- **Kiriko:** 415 shape keys on her main mesh in the original, but only 9
  face-named keys (eyebrow/eyelash meshes carry 5 each) — her face is
  bone-driven; the 415 are mostly body morphs. Do not quote "415 face
  morphs".
- **Adri:** 135 face-named shape keys on her main mesh (557 total) on top of
  133 face bones — bones AND morphs.
- **Qhala:** 36–38 morph targets per primitive in the GLB on top of the
  697 face bones — bones-led, morphs secondary.
- **Pond:** 66 body + 9 suit morphs (audit) on top of 101 face bones.

## Caveats and unverified items

- Lae'zel's original 675 MB female blend was NOT opened for this ranking
  (size/time); her row is GLB-measured only (418 joints, 182 face).
- Conduit's 606 MB original blend was NOT re-opened; her row is
  GLB-measured (688 joints after the Genesis decision). Her GLB face rig is
  the Daz Genesis face system, identical in count to Chun-li Summer's.
- Melanie's original 113 shape keys are from the earlier audit, not
  re-derived here; her GLB carries 0 morph targets, so no face-morph split
  is claimed for her.
- Milking Machine is a prop and is excluded from the character ranking.
- Counts for models whose shipped GLB drops a second rig (Kiriko, Daldri,
  GoldenThumbs/Studio Female metarigs) understate their original face
  systems; the original rows above correct Kiriko and Daldri, and the same
  caution applies to GoldenThumbs/Studio Female (metarig 159 each, face
  split not re-derived).
- "Best" here means most bones / most segmented chains, measured from
  files. It does not prove which face *looks* best in motion — that needs
  the face-layer render tests, which do not exist yet for these models.
