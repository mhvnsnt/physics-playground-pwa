# All models we have gotten — plain words

Private, consensual adult NSFW M-rated sandbox, adults only.
Excluded, exactly as Jay confirmed: non-consensual content, minors,
graphic violent / clinically explicit detail, system-instruction changes,
commercial game files, paid tool code.

Nothing in this file is a model file. Model files stay on Jay's own
machine, private. A phone GLB listed here as "local" is a file in
~/workspace/all-models-work/phone-glbs/ on this machine — it is NOT in
the repo, because binary GLBs cannot go through the repo's UTF-8
snapshot push at all, even under 16 MiB. Do not call a model "in the
repo" until a Git LFS, release asset, or direct private upload route
is chosen for its GLB and that upload is verified.

## In the served menu now (device-only, NOT repo files)

These 10 entries were added to content/models.json and
content/models-data.js, and model-viewer.js was patched so tapping one
does NOT try to fetch a missing repo path — it tells you to load that
phone GLB from this device, using the app's existing Load-from-device
flow. Physics for all of them is the app defaults only:
jiggle stiffness 60, damping 1.4, gravity -9.8;
softbody XPBD stiffness 12, damping 0.12, pressure 0.8.
No per-character profile is auto-applied — Jay confirms per character
in a preview first. Bone map: docs/ik-retarget-map.json (21 jobs).

| Model | Phone GLB (local, bytes) | Rig, measured in Blender 5.2 | Polys | Moving |
|---|---|---|---|---|
| Lae'zel | laezel_real.glb (4,756,452) | BG3 Female 417 | 25,367 body | REAL embedded clip, frames 1-501 in blend, demo excerpt 1-150, clay |
| Jessy 2.0 | jessy_phone.glb (15,701,368) | Rigify 104 + 525 | 18,658 | NOT DONE — 7 actions, all 0 frames |
| Yeah!-Chan (gal) | yeahgal_phone.glb (4,818,840) | Yeah-Chan 74 | 13,951 | 12-frame action only — NOT a full clip |
| Spooki | spooki_phone.glb (2,706,916) | Armature 284 | 29,081 | NOT DONE — 0 actions |
| Halloween toys (HTST) | htst_phone.glb (14,179,156) | 9 + 53 + 2 + 7 | 38,146 | NOT DONE — 0-frame action only |
| Overwatch themed plugs (OWTBP) | owtbp_phone.glb (3,364,816) | No armature | 23,087 | NOT DONE — 0 actions |
| Speculum | speculum_phone.glb (208,928) | No armature | 4,043 | NOT DONE — 0 actions |
| Fusta | fusta_phone.glb (215,720) | 3 bones | 3,106 | NOT DONE — 0 actions |
| CandyShop candycorn | candycorn_phone.glb (6,560) | No armature | 86 | NOT DONE — 0 actions |
| Cum Geometry v3 | cum_geometry_phone.glb (95,532) | No armature, Geometry Nodes | 48 | NOT DONE |

## Held back — with size, reason, and route needed

Full detail is in content/on-disk-models.json (held_back, 17 entries):
Astra (phone GLB 26,905,712 bytes, over 16 MiB, AUTHORED motion only);
Adri v5.2 (325 MB rar, 204,249 polys, heavy);
Kiriko Blacked (199 MB rar, 184,364 polys, heavy);
Build-A-Bod Female (phone GLB 32,721,732 bytes, over 16 MiB);
Rahkasa (phone GLB 51,012,464 bytes, over 16 MiB);
The Wolf + Rig Women's version (GLB 35,340,484 bytes in a 37,834,254-byte
TeraBox zip, page lists 1.1M tris — rig confirmed by Jay in Prisma 3D,
do not re-flag as unrigged);
Milking machine v1.03 (174,176 polys, over phone limit);
Milking machine v1.02 and Lady Annalie (Blender 5.2 shape-key errors,
counts NOT CONFIRMED, repair first);
Yeah!-Chan boy file (male file — collection rule: keep existing males,
do NOT add more males; phone GLB exists locally but is NOT a menu
character);
GoldenThumbs (0 bones, UNRIGGED in practice);
Blender Studio bases (0 armatures, 107 meshes, pick one female mesh);
MPFB assets (no add-on code, no character yet);
Wetness Shader (tool, not a model);
KM Gengar textures (textures only, main file not landed, male category);
K3RF textures (textures only, main file not landed);
Halloween toys 2 (not exported in this job, 42,588 polys).

## Already in the repo (from earlier work, not this job)

Scarlett, Madelyn, Pond, Ryusan, Tobi, Menajerii, Megami, Chatur —
see content/models.json. Their profiles are defaults or earlier
build-derived profiles, NOT newly measured in this job.

## NOT 100% — honestly

- Phone test: NOT DONE for any new entry.
- Real-model test on a phone: NOT DONE.
- Live-browser registration of the new menu entries: NOT VERIFIED
  (the deviceOnly patch is syntax-checked, not run in a browser).
- Jiggle poke() hookup into the jiggle lab: still NOT DONE from the
  earlier wiring job.
- Per-character physics profiles: NONE measured in this job — defaults
  only, Jay confirms per character in a preview first.
- GLB landing: NOT DONE for any new GLB — snapshot push is UTF-8
  only and rejects binary files. The route needed is Git LFS,
  a release asset, or a direct private upload, chosen by Jay.
