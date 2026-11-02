# Unreal lane — REFERENCE ONLY, pull-in item 6

Status: REFERENCE ONLY. No Unreal engine code, no NightSkyEngine code,
no Lyra code, no SchwarzerblitzEngine code was pulled in, copied, or
landed by this item. No Unreal Editor was run on this Linux VM, no
uproject was created, and no Aura AI work is claimed here. Aura AI is
Windows/macOS only (see the main agent's Linux research); Unreal Engine
itself does have a Linux build, from mhvnsnt/UnrealEngine (the user's
existing fork, release branch) or Epic's Linux binaries.

## 1. Canonical Unreal target: Manny / Quinn

Physique Lab's canonical Unreal retarget target is already Manny/Quinn
(Lyra's mannequins). One IK Rig + one IK Retargeter per SOURCE rig type
— not one retargeter per model. Source rig types in this project:
Rigify, Daz Genesis via MHX/Diffeomorphic, Mixamo (animation library
only, retarget pass required), VRM 1.0 humanoid, Western Heart
WH-Canonical-22 (see wh-canonical-map.json in this folder).

## 2. Physique Lab universal jobs -> Manny/Quinn bones

From ~/workspace/physique-lab-universal-skeleton.json (Unreal_Manny_Quinn
map), verified against the same map used for VRM and Mixamo:

| Physique Lab job | Manny/Quinn bone |
|---|---|
| hips | pelvis |
| spine | spine_01 |
| chest | spine_03 |
| neck | neck_01 |
| head | head |
| shoulder_L / shoulder_R | clavicle_l / clavicle_r |
| upperArm_L / upperArm_R | upperarm_l / upperarm_r |
| lowerArm_L / lowerArm_R | lowerarm_l / lowerarm_r |
| hand_L / hand_R | hand_l / hand_r |
| upperLeg_L / upperLeg_R | thigh_l / thigh_r |
| lowerLeg_L / lowerLeg_R | calf_l / calf_r |
| foot_L / foot_R | foot_l / foot_r |
| toes_L / toes_R | ball_l / ball_r |

Extra chains (tail, ears, hair, breast, butt, thigh, belly) have NO
Manny/Quinn equivalent. They stay as Physique Lab jiggle chains in the
PWA and in Blender; in Unreal they are driven by the same profile
(stiffness/damping per chain) via Chaos cloth / spring bones, NOT by
retargeting them onto Manny/Quinn bones. Claiming they retarget 1:1
would be false.

## 3. NightSkyEngine — framework reference only

What it is (API/README only, NOT cloned): an Unreal Engine 5.7
fighting-game framework (2D/2.5D), with a GGPO netcode plugin and
CommonLoadingScreen. Reusable PATTERNS for Physique Lab's Unreal lane:
- GGPO-style rollback netcode as the pattern for any future fight
  netcode — not GGPO code copied in, and not wired to the PWA fight lab
  in this item.
- Framework structure (Source/Content/Config/Plugins, a .uproject) as
  the shape a Physique Lab Unreal project would take.
- It is a full UE project, not a PWA lab, and it needs UE 5.7 on a
  capable machine. It does not drop into the phone lab.

## 4. Lyra — retarget reference only

What it is (API/README only, NOT cloned): Epic's UE5 starter game.
Reusable PATTERN: Manny/Quinn themselves, and the Expanse /
Convolution game modes as examples of how a starter project is laid
out. No Lyra code is pulled in — Manny/Quinn are already Physique
Lab's canonical target, so no pull-in is needed beyond the bone table
in section 2.

## 5. SchwarzerblitzEngine — STUDY ONLY, do not wire

2016–2020 3D fighting engine, Windows-only, DirectX .x meshes only,
README calls the code "ugly"/unrefactored, assets non-redistributable.
Verdict from the catalog, kept here: study only. No code, no assets,
no wiring step.

## 6. What "Unreal wired" would actually require (NOT done here)

1. A named .uproject (the user's fork mhvnsnt/UnrealEngine is the
   ENGINE source, not a game project — a game project still needs
   creating, on Windows or via a Linux source build).
2. One IK Rig per source rig type + one IK Retargeter per
   source->Manny/Quinn pair, with the table in section 2.
3. FBX export from Blender (baked keyframes), GLB export to web/phone
   with the SAME bone map, Meshopt only.
4. Jiggle/softbody profiles carried across as data (same stiffness /
   damping / XPBD numbers as the PWA), re-tested in Unreal — not
   assumed to match.
5. Aura AI install on a Windows/macOS machine (no Linux installer
   exists for the main Aura app) — separate from, and later than,
   steps 1–4.

Until steps 1–5 exist, "Unreal lane" in this project means this
reference doc + the bone table, nothing more.
