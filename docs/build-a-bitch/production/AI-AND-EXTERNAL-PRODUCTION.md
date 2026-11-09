# AI and External Production — what can actually make the videos

**Purpose:** the condensed, decision-grade version of two research results from
2026-11-09: (1) the deep-research run on AI rig-driven scene video, and (2) the
commission-platform check. Full sources are cited throughout; the long report
lives at `~/workspace/research_notes/ai-rig-driven-scene-video-research-20261109-1611/report.md`
(workspace, not repo — it is a research record, this doc is the repo-facing
condensation).

**The owner's direction (standing):** the production pipeline is built
**self-hosted** from open code + open weights wired into this repo
(`docs/build-a-bitch/tools/ai-animation/`), executed on the owner's own GPU
routes. Hosted services are optional extras, never a dependency. Nothing in
the pipeline may *require* an account with a hosted video service.

---

## Part 1 — The AI landscape, honestly

### The bottom line

**No push-button AI app exists — hosted or local — that takes a custom rigged
3D character and reliably outputs a specified multi-shot scene video with
consistent identity and exact action.** As of 2026-11-09:

- **No video-generation model accepts a GLB, FBX, Blend, skeleton, or morph
  target as input.** Not one. Their inputs are text, still images, reference
  images, driving videos, and — at best — derived 2D control videos
  (OpenPose / depth / Canny / MLSD / trajectory) rendered from a 3D scene.
- **The tools that accept your actual rig are mocap systems, not
  generators.** DeepMotion (upload a rigged FBX/GLB/VRM, get editable
  animation back), Autodesk Flow Studio (rigged character + filmed plate →
  replacement + USD/FBX), Rokoko Vision, NVIDIA Kimodo (open, text +
  constraints → motion on standard skeletons). They return *animation data*.
  Rendering is still yours.
- **Sora is discontinued** (web/app 2026-04-26, API 2026-09-24 — OpenAI Help
  Centre). Do not plan around it.

### The credible pipeline (hybrid — this is what the repo wires up)

1. **Rig + performance:** your character, animated by keyframes or AI mocap
   (DeepMotion / Rokoko / Flow Studio / Kimodo), cleaned in Cascadeur/Blender.
   Exact action only exists here, in the 3D layer.
2. **Control passes:** render the real camera in Blender/Unreal — beauty/clay
   as driving video, plus OpenPose, depth, Canny, mask passes per shot.
3. **AI repaint per shot:** locally, **Wan-Animate** (character image +
   driving video; animate or replace) and **Wan Fun Control** (pose/depth/
   canny/trajectory conditioning) in ComfyUI, with a character LoRA trained
   on your own renders for identity. Hosted alternatives for polish where
   policy allows: Runway Aleph / Act-Two, Luma Modify, Kling Motion Control,
   Seedance reference-to-video.
4. **Finish:** RIFE/FILM interpolation, SeedVR2 (open) or Topaz upscaling,
   conventional NLE assembly. Multi-shot storytelling is *assembled*, not
   generated (only Kling 3.0's ≤6-cut storyboard and Seedance 2.0's 15 s
   multi-shot attempt it inside one generation, with approximate identity).

Identity in generative steps is "recognisably the same character," never
model-sheet exact; hands, contact, and props break first. That is a property
of the technology in 2026, not of anyone's effort.

### Hardware reality (owner's routes)

- **Kaggle T4 (16 GB) = drafts only:** CogVideoX (quantised — its repo
  explicitly notes free-T4 Colab runs), LTX-Video 2B, Wan TI2V-5B with
  offload/GGUF. Everything 14B-class, LTX-2, Mochi, and HunyuanVideo-1.5 at
  quality settings is impractical on a T4 (Turing, no BF16 acceleration).
- **The realistic floor for the hybrid pipeline is a 24 GB modern GPU**
  (RTX 4090 / L4 / A10G class): Wan-A14B FP8, Fun Control (~520 s per
  81-frame 640×640 clip FP8 on a 4090D; ~79–138 s with a 4-step LoRA),
  HunyuanVideo-1.5 comfortable. Official reference-code VRAM for Wan-A14B
  is 80 GB; FP8/GGUF community builds are how 24 GB works at all.
- Clip ceilings: Wan ~5 s segments (720p); Veo 3.1 8 s; Kling ~15 s;
  Seedance 15 s; Act-Two up to 30 s (performance capture only).

### Adult content — policy level, stated once

- **Every major hosted service prohibits sexually explicit content** in its
  terms and moderates inputs *and* outputs (uploaded reference/driving
  material is scanned too); there is no adult opt-in and moderation cannot
  be disabled or allowlisted (Runway's help centre states this explicitly;
  Google's Generative AI Prohibited Use Policy is equivalent in effect).
  Repeated attempts risk the account.
- **Local open models have no service-side gate** — there is no service.
  What binds a local user is the model licence (Wan/Mochi/CogVideoX-2B:
  Apache-2.0; Hunyuan: Tencent Community Licence with territorial
  exclusions incl. EU/UK/KR — documented-not-vendored in this programme
  where restrictive; LTX: community licence with revenue threshold), the
  law, and distribution platforms' rules.
- This document contains no evasion advice, and the programme doesn't need
  any: the self-hosted direction was chosen on capability grounds — it is
  the only route where the rig stays the source of truth.

### Where the wiring lives

`docs/build-a-bitch/tools/ai-animation/` — control-pass tooling, Wan-Animate /
Fun Control / VACE workflow JSONs, interpolation + upscale, Kaggle runners,
licence log. (Status at this writing: relaunch owed — two runs died on
infrastructure failures; see WIRING-MANIFEST §12.)

---

## Part 2 — External production (owner-run commission options)

Researched 2026-11-09 against each platform's own policy pages. These are
options **the owner contacts, briefs, hires, and receives from directly**.
First questions for any artist: commercial game use? private/NDA delivery?
Blender or SFM? can you work from a supplied rigged GLB/FBX? MP4 only or
source/project files? milestone previews?

| Platform | Posture | Notes |
|---|---|---|
| **VGen** (vgen.co) | ✅ Best starting point | Commission marketplace with mature-content labelling; each artist sets an individual will-do / won't-do list; some price NSFW work and private/NDA delivery as add-ons. Search "3D animation", "Blender render", "animation loop". Pool skews VTuber/illustration — thin for full game cinematics, so read portfolios, not just listings. |
| **Artistree.io** | ⚠️ Fictional characters only | Allows NSFW art (6.5% client fee) **but** reportedly restricts content depicting real humans as pornography. Suitable only where no real person's likeness is the subject. |
| **Skeb** | ⚠️ Wrong shape for this work | Supports NSFW and animated commissions (with age verification) per commission guides, but its submit-and-deliver model — little/no communication, no revisions — cannot carry precise scene production. |
| **Fiverr** | ⛔ PROHIBITED | Community Standards ban adult/sexually explicit content, explicitly including non-consensual content and fetish scenarios. |
| **Upwork** | ⛔ PROHIBITED | Terms bar sexually explicit / sex-work-related content. |
| **Ko-fi** | ⛔ PROHIBITED | Bans explicit content **and** using Ko-fi to arrange prohibited content off-platform. |

⚠️ **Account-safety warning:** the three prohibited platforms are traps for
this category of work — a listing, message thread, or off-platform
arrangement can cost the account, not just the gig. Given the owner's
standing instruction that no service gets a card or a risk without his
explicit say, route nothing adult through them.

**Direct artists** (X / Bluesky / Discord / Carrd portfolios) are where the
deeper NSFW Blender/SFM animator pool actually advertises; the working route
is portfolio → won't-do list → private ask → commercial/private terms agreed
in writing before any files move.

---

*Condensed 2026-11-09 by the wiring lane. Platform postures change; re-check
the policy page before any engagement.*
