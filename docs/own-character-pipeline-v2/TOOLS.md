# ORIGINAL-02 tools — top 10 character-creation routes, evaluated

Jay rejected ORIGINAL-01 (skin-modifier figure) as too procedural, too
prototype, too hand-tooled, not realistic or human enough. This table is the
honest evaluation that replaced it. Only free routes were used to build.
No paid tool was bought. No commercial game file, art, or code was copied.
No collected model's mesh, texture, or rig was copied into ORIGINAL-02.

## The build route actually used

**MPFB2 (MakeHuman for Blender)** — see row 1. ORIGINAL-02 is built from
MPFB2's own CC0 base mesh, CC0 system-asset skin/eyes/teeth, and MPFB2's
own game-engine-with-breast rig, in Blender 5.2.0 LTS (already on this VM).

## Top 10 table

| # | Tool | Cost | Licence (tool / output) | What it does better than the skin-modifier build | Verdict for ORIGINAL-02 |
|---|---|---|---|---|---|
| 1 | **MPFB2** — MakeHuman Plugin For Blender, makehumancommunity/mpfb2, commit `6ff1eb3` (cloned 2026-11-04) | Free | Code GPL-3.0; bundled assets + output **CC0 1.0** (per its LICENSE.md §C/§D, read from the clone) | Real scanned-proportion human base mesh (~22k verts), age/gender/weight/muscle macros, hundreds of body + face morph targets, real skin textures, built-in rigs incl. game-engine-with-breast, headless scriptable in Blender | **USED.** Best free Blender-native realistic base. Output is ours, no licence tail. |
| 2 | **MB-Lab** (animate1978/MB-Lab, community fork of ManuelbastioniLAB), v1.8.0 for Blender 4.0 | Free | Code GPL-3.0; generated characters AGPL-3.0 (as derivative of AGPL data) | Photorealistic parametric humans, built-in face rig, preset phenotypes, hair/clothes assets | Evaluated, not used: AGPL on generated characters is a worse licence tail than MPFB2's CC0, and its last release targets Blender 4.0 while this VM runs 5.2. Fallback if MPFB2 had failed. |
| 3 | **MakeHuman standalone** (makehumancommunity) | Free | AGPL-3.0 for the app; output CC0 except automated/mass-export carve-out | Same base mesh family as MPFB2, standalone app | Not used: MPFB2 is the same base without the mass-export carve-out and without leaving Blender. |
| 4 | **MetaHuman Creator** (Epic, inside Unreal Engine 5.6+) | Free under $1M revenue (Unreal licence); above that, Unreal seat/royalty terms | Unreal EULA; MetaHuman characters are Non-Engine Products (no royalty for use in other engines below the threshold) | Highest out-of-the-box photorealism, scan-data faces/bodies, full face rig, Live Link Face | Not the build route here: needs Unreal Engine 5.6 + MetaHuman Core Data + an Epic account, and this project builds in Blender for a phone PWA. Kept as the realism benchmark and a future Unreal route, not installed. |
| 5 | **Daz Studio + Genesis Starter Essentials + Diffeomorphic importer** | App + Starter Essentials free; other content paid | Daz EULA: renders/frames may ship; **shipping the mesh, morphs, or textures in a game needs an Interactive License per product** | Best posed-figure realism, huge morph library, FACS face layer on Genesis 8.1/9 | **NOT used as a base — licence blocker for a phone GLB.** Renders-only route. Also: no Linux Daz build, and the Starter Essentials download needs Jay's own Daz account sign-in (never done here, no password asked). Jay's owned Daz figures may be imported via Diffeomorphic for private renders only. |
| 6 | **HumGen3D / Human Generator** (Blender add-on) | **Paid: $68 personal / $128 commercial lifetime; free trial watermarked** | Proprietary; models/textures may not be shared/sold to unlicensed people | 100+ face/body controls, 37 starting humans, Rigify-compatible, up to 8K textures | **Rejected for this build: not free.** Listed because Jay asked for "10 things" — it is the best paid Blender human tool, but buying it needs Jay's explicit say-so. Not bought, not installed. |
| 7 | **VRoid Studio** (pixiv) | Free | MIT (tool); models created are the creator's to use, including commercially, under their own terms | Best free anime/VTuber character maker, VRM export, hair-drawing tools | Wrong style for this job: anime humanoids only, VRM only, no realistic bodies. Not used for a realistic human base. |
| 8 | **Ready Player Me** | Free for end users; developer SDK free tier, enterprise/commercial pricing on request | Proprietary platform terms | Selfie-to-avatar in minutes, cross-platform GLB, huge wardrobe | Wrong fit: stylised/cartoon-realistic look, shallow body/face control, platform-account route, no Blender-native morph system. Not used. |
| 9 | **UMA** (Unity Multipurpose Avatar, open source) | Free | Open source (Unity ecosystem) | Modular slot-based avatars, runtime wardrobe/DNA | Wrong engine: Unity-only, and Jay's rule is Unreal/Blender, not Unity. Not used. |
| 10 | **GNM Studio / FaceCap** — what "GNM" means in Jay's notes | MIT (per the workspace notes that cite it) | Face tool: 52 morphs, face capture | Face morphs + face capture pipeline | **Clarification, not a body base:** the only "GNM" found in this workspace's notes is "GNM Studio / FaceCap (MIT, 52 morphs)" — a FACE tool. It does not supply a body mesh, so it cannot fix a too-procedural body. It stays in the face stack (with ARKit-52 / MediaPipe), not the body stack. If Jay meant a different GNM, name it and it gets evaluated the same way. |

## What ORIGINAL-02 uses, concretely

- Base mesh: MPFB2 bundled `base.obj` (CC0), morphed by adult macros
  (gender 1.0, age 0.6 young adult, weight 0.65, muscle 0.45, caucasian 1.0)
  plus generic targets (bust circumference, breast volume/distance,
  buttocks volume, hip width, stomach tone, nose volume, lip volume).
- Skin: `makehuman_system_assets` CC0 pack, `young_caucasian_female`
  (SHA-256 `b542127a…0107`, 268 MB zip, downloaded free from
  files.makehumancommunity.org, no sign-in).
- Rig: MPFB2 `game_engine_with_breast` (breast bones included).
- Face: MPFB2's own head/eyes/eyebrows/mouth/nose/ears geometry — a real
  face with nose, brows, eyes, lips, ears — plus a smile shape key swept
  in the idle action. No child-named target file was loaded anywhere in
  the build script (body shape uses adult macros + age-neutral targets).
- Materials: MPFB2 MAKESKIN node tree from the CC0 skin pack; fallback
  (only if skin fails) is a plain Principled skin colour, recorded in
  the build report.
- Motion: authored 48-frame idle (breathing chest, relaxed arms out of
  T-pose, head turn, smile sweep) — authored, labelled as such, never
  claimed as mocap.

## Honest limits of this route

- MPFB2 humans read as "realistic base human", not as a finished hero
  character: skin is a clean studio skin, hair/clothes are separate asset
  packs not yet added, and the face is a base face, not a sculpted likeness.
- The next steps after ORIGINAL-02 are: hair + clothing asset packs
  (CC0, from the same system-assets family), a sculpt pass on the face
  for a distinct identity, and a phone GLB export + side-by-side check.
  Those are Stage 5/7 work, not claimed here.
