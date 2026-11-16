# AnatomyTOOL — wired into Physique Lab, in plain words

AnatomyTOOL is a free, open anatomy model made by university anatomy teachers
in the Netherlands (Leiden, Utrecht, Maastricht, Leuven, Amsterdam, Radboud,
Ghent). It shows a real adult human body, bone by bone, muscle by muscle,
organ by organ, so students can learn where everything sits and how it moves.
Physique Lab now uses it as its anatomy reference — the map that says where
the heart, lungs, liver, stomach, bladder and pelvic floor sit inside a body,
and which bones they follow when the body moves.

## What was actually pulled in, honestly

- Direct download from anatomytool.org did NOT work from this machine:
  the site closed the connection with no reply (curl and Python both got
  "RemoteDisconnected" / empty reply). That is a network block on this VM,
  not a missing page — the pages were read through the web reader.
- Workaround used, labelled exactly: the predecessor file AnatomyTOOL
  itself says it built on — Z-Anatomy (a cleaned-up BodyParts3D atlas) —
  was downloaded from Zenodo, record 4953712, DOI 10.5281/zenodo.4953712.
  File: Z-Anatomy.zip, 130,001,315 bytes, MD5 231a7c2f3b118ce250404a968fbd0525
  (matches the Zenodo checksum exactly). Inside: Z-Anatomy.blend,
  356,353,496 bytes uncompressed, plus Licence.txt.
- AnatomyTOOL's own June 2025 source zips (overview-skeleton-blender.zip,
  upper-limb-blender.zip, lower-limb-blender.zip, hand-blender.zip, and the
  coloured-skull / vertebrae zips) are listed on
  https://anatomytool.org/open3dmodel-create but were NOT downloaded here,
  for the network reason above. They are not claimed as downloaded.
  When they are fetched, they replace the Z-Anatomy measurements below
  with the retopologised AnatomyTOOL versions, same licence, same anchors.
- The June 2025 AnatomyTOOL model is a male model first. Female organs
  were planned, not in this file. So: no uterus, no ovaries in the measured
  file (0 matches for both). Female pelvic organs in Physique Lab stay as
  the existing own-build proxies, anchored to the pelvis bone — they are
  NOT claimed to come from this anatomy file.

## Licence and credit — must stay with any copy

- Z-Anatomy: CC BY-SA 4.0. BodyParts3D: CC BY-SA 2.1 Japan
  (Database Center for Life Science).
- AnatomyTOOL Open 3D Model: CC BY-SA (Creative Commons
  Attribution-ShareAlike). Credit the makers, state the licence, and
  share any changed version under the same licence.
- Credit line to copy wherever this anatomy is shown:
  "AnatomyTOOL Open 3D Model / Z-Anatomy / BodyParts3D,
  CC BY-SA. Made by anatomists at Leiden University Medical Center
  and partner universities, built on BodyParts3D and Z-Anatomy."
- This is a private lab reference. No anatomy file is pushed to the repo
  (snapshot pushes reject binaries, and the full blend is 340 MB).
  The blend and zip stay local only, in ~/workspace/anatomytool-work/.

## Measured in Blender 5.2.0, from the file as-is

- Mesh objects: 2,562. All objects: 2,650.
- Total verts: 3,900,989. Total polys: 7,746,901.
  This is a teaching atlas, NOT a phone model — do not load it whole
  on a phone. The lab uses the anchor numbers below, not the full mesh.
- Raw bounding box includes reference planes, so its 2.42 m height is
  NOT the body height — do not quote it as a person.
- Named structures found (mesh name matches, counts include left/right
  and insertion copies): heart 2, lung 6, liver 8, stomach 1, colon 5,
  bladder 3, kidney 6, spleen 1, pancreas 1, diaphragm 1, gluteus 16,
  pectoralis 20, biceps 28, triceps 12, ribs 24, vertebra discs 27,
  sacrum 1, aorta 4, trachea 2, prostate 2, uterus 0, ovary 0.
- Collections include: skeletal system, muscular system, cardiovascular
  system, digestive system, urinary system, male genital system,
  pelvic muscles (Levator ani), joints, nerves and vessels.

## Organ anchors — measured centres (metres, file space)

Heights are the centre of each named mesh's bounding box. They are
relative positions, not a clinical measurement of any person.

| Organ / structure | File object | Centre (x, y, z) | Verts |
|---|---|---|---|
| Heart | Heart | 0.023, -0.025, 1.291 | 46,048 |
| Trachea | Trachea | 0.000, 0.000, 1.416 | 2,775 |
| Diaphragm | Diaphragm | 0.000, -0.018, 1.151 | 21,064 |
| Spleen | Spleen.001 | 0.085, 0.004, 1.161 | 667 |
| Pancreas | Pancreas | 0.012, -0.023, 1.116 | 2,447 |
| Stomach | Stomach.001 | 0.038, -0.040, 1.173 | 907 |
| Liver (segment) | Anterior lateral segment of liver (VI) | -0.068, -0.007, 1.144 | 9,727 |
| Sacrum | Sacrum | 0.000, 0.049, 0.904 | 4,427 |
| Urinary bladder | Urinary bladder | -0.001, 0.006, 0.885 | 115 |
| Pelvic floor (Levator ani, insertion copy) | Levator ani-Pubic and ischiatic insertions.l | 0.026, 0.016, 0.844 | 40 |
| External anal sphincter | External anal sphincter.l | 0.006, 0.057, 0.811 | 204 |
| Rectus abdominis | Rectus abdominis muscle.l | 0.042, -0.082, 1.054 | 20,607 |
| Gluteus maximus | Gluteus maximus muscle.l | 0.074, 0.063, 0.844 | 3,326 |

Full machine-readable anchors: docs/anatomytool-organ-anchors.json.
Bone map to the 21-job universal skeleton: docs/anatomytool-bone-map.json.

## How it is wired into Physique Lab

1. The existing Lae'zel biomechanics proxies keep their bones
   (heart -> chestUpper, lungs -> chestLower, liver/stomach ->
   abdomenUpper, intestines -> abdomenLower, bladder/pelvic organs ->
   pelvis, pelvic floor -> pelvis). AnatomyTOOL now justifies those
   anchors: heart sits above the diaphragm (z 1.291 vs 1.151), liver /
   stomach / spleen / pancreas cluster just below it (1.11-1.17),
   bladder and sacrum sit together in the pelvis (0.885 / 0.904),
   pelvic floor just below them (0.844 / 0.811).
2. Muscle layers: pectoralis, gluteus maximus, rectus abdominis,
   biceps, triceps, diaphragm and levator ani are named in the file,
   so jiggle / softbody chains can be checked against real muscle
   positions instead of guessed ones. No muscle was re-rigged here —
   this file has no armature, it is a static atlas.
3. Served lab: lab/lab-anatomy.js, "Anatomy Reference", last in
   Lab.order after videodownloader. It shows the anchor table, the
   credit line, and — when a model is loaded — which bone each organ
   follows. It does NOT load the 340 MB atlas, and it does NOT change
   the normal view. Cutaway / proxy dots stay off unless tapped.
4. Demo image (anchor map, from the measured centres, not a model
   photo): ~/workspace/anatomytool-work/anatomy-demo.png — delivered
   in chat by the parent as each demo finishes.

## What is NOT done, with the workaround used

- AnatomyTOOL June 2025 retopologised blends: not downloaded (network
  block above). Workaround: Z-Anatomy predecessor, same lineage and
  licence, measured above. Swap in the June 2025 files when the network
  route works, and re-measure — anchors are expected to move only
  slightly, because AnatomyTOOL retopologised, not re-posed, the model.
- A phone-ready anatomy mesh: not done, and not sensible from a
  7.7-million-poly atlas. Workaround: anchor numbers + proxies only.
- Female anatomy from this file: not present (male model first).
  Workaround: existing female proxies stay, anchored to pelvis,
  labelled as proxies, not as AnatomyTOOL female organs.
- A full-body render photo: the Blender render of the kept organs
  framed too small (camera framing, not a broken file). Workaround:
  the anchor-map diagram above, built from the measured centres.
  No rendered anatomy photo is claimed.
