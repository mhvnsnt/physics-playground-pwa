# Top 10 full-stack tools/projects — ranked for OUR pipeline

How to read the scores: FULL = the tool does it natively. PROXY = it
yields an estimate that must keep its proxy label. MODEL = exact only
for the 3D model, never for a video person. — = not its job. A score
was only given where the capability was verified (web check
2026-11-04 against the project's own licence/pricing pages, or our
own workspace records). Anything unverified is marked "verify at pull
time" — never scored on assumption. Full registry with wiring notes:
`config/tools.json`. Blocked items: `config/blocked.json`.

## The ranking

| # | Tool | Licence | Cost | Face | Body | Hands | Soft-body/jiggle | Volume/mass | Retarget | Phone |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MediaPipe suite (Pose + Face + Hands + Segmentation) | Apache-2.0 | $0, no account | FULL (478 mesh + 52) | FULL (33) | FULL (2x21) | PROXY | PROXY | via own scripts | YES (JS/Wasm, Android, iOS) |
| 2 | Blender 5.2 LTS + Wiggle Bones + cloth/soft-body | GPL (Cycles Apache-2.0; Wiggle GPL-3.0) | $0, no account | FULL (shape keys, bones) | FULL (armature, IK) | FULL (finger bones) | FULL (spring bones + cloth + soft-body) | MODEL (mesh volume exact for the model) | FULL (own-rig rule) | via GLB export |
| 3 | Three.js phone PWA stack | MIT | $0 | FULL (GLB morphs) | FULL (GLB clips) | via GLB rig | Runtime (own Verlet/XPBD code) | MODEL only | plays baked clips | YES — this IS the phone build |
| 4 | Unreal Engine + Chaos cloth + MetaHuman / Live Link Face | Epic EULA (source-available) | $0 for this private project (5% royalty only after $1M gross); Epic account sign-in for download | FULL (MetaHuman, Live Link 52) | FULL (Chaos, Control Rig) | FULL | FULL (Chaos cloth) | MODEL only | FULL (IK Retargeter) | via Unreal mobile (heavier than PWA) |
| 5 | MMPose / RTMPose + RTMW whole-body | Apache-2.0 | $0, no account | via RTMW 133-pt (face points) | FULL (17; 133 whole-body) | FULL (RTMW) | PROXY | PROXY | via own scripts | CPU server/edge |
| 6 | Depth Anything V2 SMALL only | Apache-2.0 (Small only) | $0 | — | depth map only | — | — | PROXY (relative depth, not metres) | — | via ONNX (~99 MB) |
| 7 | Godot + Jolt Physics | MIT / MIT | $0 | via morphs | FULL | via rig | Jolt soft-body (reference) | MODEL only | via retarget tools | YES (mobile export) |
| 8 | OpenCV + ffmpeg + PySceneDetect | Apache-2.0 / LGPL-2.1+ / BSD-3-Clause (verify PySceneDetect at pull time) | $0 | — | — | — | — | — | — | plumbing only |
| 9 | CMU Motion Capture Database + Quaternius packs | CMU free (verify at pull time); Quaternius CC0 (older) / Quaternius Asset Licence (newer — follow the file INSIDE the pack) | $0 | — | FULL cycles | limited | — | — | YES (walk-v2 pipeline) | via retargeted GLB |
| 10 | MPFB2 CC0 base + GNM Studio/FaceCap ARKit-52 approach | CC0 (MPFB2 base + system assets) / MIT (GNM) | $0 | FULL (1,258 morphs + 52-shape vocabulary) | FULL (57-bone game rig incl. breast + fingers) | FULL (fingers) | via Wiggle Bones | MODEL only | own-character base only (likeness gate) | via GLB export |

## Why this order (one line each)

1. **MediaPipe** — it is already the capture core on 200+ videos; it
   is the only free tool that gives face + body + hands + segmentation
   in one pass, on CPU, on a phone. Its limits (no tongue, dead cheek/
   nose channels, single-subject, no true depth) are the pipeline's
   limits, and they are stated everywhere rather than worked around
   by pretending another tool fixes them.
2. **Blender + Wiggle Bones** — the only place retarget, jiggle
   bones, cloth/soft-body, and proof rendering all happen on one
   model with its own rig. Its output (renders, .blend files) is the
   creator's own property under the GPL terms.
3. **Three.js PWA** — the delivery target Jay actually plays on his
   phone. It does not capture or retarget; it plays baked clips and
   runs runtime jiggle. Ranking it third is a statement about the
   project (phone first), not about its mocap power.
4. **Unreal + Chaos + MetaHuman** — Jay's chosen engine (NOT Unity,
   corrected every time) and the strongest full game stack on paper:
   face streaming, cloth, retargeting, all native. It ranks below the
   PWA only because no Unreal build exists on this VM and the shipped
   game is the PWA; its patterns are rebuilt in our own code.
5. **RTMPose/RTMW** — the best free second opinion on MediaPipe:
   Apache-2.0, 133 whole-body points, CPU-friendly. It is NOT
   installed yet — the install script provides it, and its first job
   is a cross-check on videos 152 and 143, reported against
   MediaPipe numbers, never a silent replacement.
6. **Depth Anything V2 Small** — the only free, permissively
   licensed monocular depth input. It ranks low because its output
   is relative, not metric, and it feeds only the volume proxy.
   Base/Large/Giant are CC-BY-NC-4.0 and are BLOCKED (the depth
   script and install script both refuse them).
7. **Godot + Jolt** — the open engine + physics reference lane.
   Godot is MIT, Jolt is MIT, both free. It is a reference lane
   only: Jay's engine is Unreal and the shipped game is the PWA;
   Godot patterns are rebuilt in own code, never a second game.
8. **OpenCV + ffmpeg + PySceneDetect** — plumbing, not mocap. It
   ranks here because nothing else on the list works without it:
   decode, AV1->H.264 working copies, ffprobe verification, and the
   segment-split rule (cuts = separate mocaps) all run on it.
9. **CMU + Quaternius** — the free body-cycle library. Walk v2
   already proved the retarget path (CMU 137_38 "Sexy Lady Walk"
   for Adri + Jessy, rendered). No faces, no mature acts, older
   optical data — timing reference, not a face source.
10. **MPFB2 + GNM** — the own-character base (CC0, 19,158 verts,
    1,258 morphs, 57-bone rig) plus the MIT 52-shape face vocabulary.
    It ranks last because it builds NEW characters; it does not
    capture anyone. ORIGINAL-01 (the first pipeline's output) was
    REJECTED by Jay as too procedural and must never be presented
    as template again; v2 is the live line.

## What "full-stack" honestly means here

No single tool on this list does face + body + hands + soft-body +
volume/mass + retarget + phone by itself. The closest single
purchases (Rokoko suit + Studio, Xsens) are paid and blocked (see
blocked.json). The full stack IS the combination: MediaPipe captures,
Blender retargets/bakes/proves, Three.js plays on the phone, Unreal
patterns guide the engine lane, Depth Small hints at depth, CMU/
Quaternius supply body cycles, MPFB2 supplies new-character bases.
That combination is the wiring in PIPELINE.md — and its gaps (tongue,
cheek/nose, second subject, true volume/mass) are the pipeline's
gaps, listed in every doc, not hidden by a "full-stack" label.

## Blocked, plainly (full list in config/blocked.json)

- **SMPL / SMPL-X and every SMPL-based HMR (WHAM, TRAM, TokenHMR,
  SMPLer-X, 4D-Humans):** code is MIT, the MODEL licence is research-
  only and explicitly prohibits pornographic use. It cannot be the
  body model for this adult project. Study the approach, rebuild the
  equivalent in our own rigs, never ship SMPL-X output for adult
  content.
- **Rokoko paid tiers + Smartsuit Pro II:** Basic $10–12/mo, Plus
  $20–28/mo, Pro $50–70/mo, suit ~$2,495–2,995. Starter is free but
  only 30 s/month of Vision AI — too small to be a pipeline stage,
  and it needs a Rokoko account. Not wired, not bought, without
  Jay's separate OK.
- **OpenPose:** non-commercial research licence only. Superseded by
  MediaPipe and RTMPose (both Apache-2.0).
- **Depth Anything V2 Base/Large/Giant:** CC-BY-NC-4.0. Only Small
  (Apache-2.0) is used; both scripts refuse the others.
- **Mixamo clips:** free to use, NOT redistributable — they cannot
  land in the repo, so they fail the land-everything rule.
- **BP4D:** $400 fee + institutional agreement — fee NOT approved.
- **CK+ / DISFA:** faculty/institution-gated agreements — pull only
  if the agreement allows this project; if refused, do not route
  around it. Fallback: Jay's clips + CMU + Quaternius.
