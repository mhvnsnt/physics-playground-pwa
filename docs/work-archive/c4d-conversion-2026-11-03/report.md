# LANE 7 — Cinema 4D conversion research and routes

Date: 2026-11-03. Scope expansion from Jay 2026-11-03 ~11:16: Cinema 4D parts are IN, not out.
The old exclusion ("Cinema4D, not Blender lane") is OVERRIDDEN by this scope expansion.
Private use only. No repo push by this lane. No binaries staged here — docs only.
No live-browser download was done by this lane, nothing was paid for, no paywall/sign-in/CAPTCHA bypass.

## 1. Every C4D item found in workspace docs

Searched: `~/workspace/finish-everything/props/environments-manifest.json`,
`~/workspace/gap-to-100-audit-2026-11-03.md`, `~/workspace/gap-to-100-audit.md`,
`~/workspace/teardown-top3.md`, `~/workspace/guys-futas-props-inventory/inventory.json`,
`~/workspace/all-downloads-100-push/docs/all-urls-todo.*`, and a workspace-wide
grep for `cinema`, `mucki`, `.c4d` (excluding agent tool-output logs and proactivity
transcripts, which only quote the same manifests).

Result: **exactly ONE item is named as Cinema 4D anywhere in the workspace docs.**

### Item C4D-1: Mucki's House

- **Name (verbatim from docs):** "Mucki's House (Cinema4D, not Blender)"
- **Source URL:** NOT RECOVERED. No URL for Mucki's House exists in any workspace
  doc searched. Nothing is guessed here — see queue entry in §6 for the parent to
  recover it from Jay's original sent links / chat history.
- **Size:** unknown (never downloaded).
- **Licence:** unknown (never downloaded; SmutBase creators choose a licence per
  project, so it must be read off the project page at download time).
- **Status:** NOT_DOWNLOADED, not wired. No `.c4d` file is on disk anywhere in
  `~/workspace` (filesystem search for `*.c4d` returned zero files).
- **Where it is recorded (verbatim fragments):**
  - `finish-everything/props/environments-manifest.json`: verified fragment
    `"Mucki's House (Cinema4D, not Blender)"`, status `NOT_DOWNLOADED`, wired `false`.
  - `gap-to-100-audit-2026-11-03.md` (P24): "Mucki's House is Cinema4D, excluded
    from the Blender lane" — that exclusion is now overridden by Jay's 2026-11-03
    ~11:16 scope expansion.
  - `gap-to-100-audit.md` (E3) and `teardown-top3.md` (E3): same fragment.

### Adjacent items that are NOT C4D — do not conflate

- **Infected_Heart maps subset** (Boxing Ring / Concert Stage / Sandy Beach /
  Stony Beach): named in the same manifest fragments, but NO doc says these are
  `.c4d`. Their file format is unknown until downloaded. They are NOT part of
  this C4D lane; they keep their own download-and-check step.
- **The other 8 of the 10 SmutBase environments:** the full 10-environment list
  is NOT in any workspace doc (the environments manifest says so explicitly:
  "full list is in parent chat/MEMORY, NOT re-verified here. Do not invent
  names."). So no further C4D item can be confirmed from docs. If the parent
  recovers the full list and any other entry turns out to be `.c4d`, it joins
  this lane under the same routes below.

## 2. What can actually read / export .c4d — verified, not assumed

### 2a. Cinema 4D itself (the only full-fidelity route)

Maxon's own supported-formats page (read 2026-11-03) lists these 3D formats as
native read/write in current Cinema 4D: **FBX (.fbx), glTF/GLB (.gltf/.glb),
Alembic (.abc), USD (.usd/.usda/.usdc/.usdz), Collada (.dae), Wavefront OBJ
(.obj), STL (.stl), 3D Studio (.3ds), DXF (.dxf)**. So all four formats the task
asked to verify are confirmed native C4D exports — **glTF needs no plugin in
current Cinema 4D** (older versions did need one; current Maxon docs list it as
native R/W).

- **Licence/cost:** Cinema 4D is subscription-only (Maxon/Maxon One); no free
  plan. A **14-day free trial via the Maxon App** is the legitimate free route
  (Maxon's own trial page; third-party pricing roundups agree: 14-day trial,
  then subscription). No purchase is made by this lane.
- **Linux blocker — exact:** Cinema 4D's GUI application is **Windows and macOS
  only**. Maxon's trial FAQ says trials work on macOS and Windows. There is NO
  native Linux GUI build; on Linux Maxon only ships a command-line renderer
  for render farms, which cannot open a scene and export it. **So the C4D
  export step cannot run on this Linux VM (7.7 GB RAM, no GPU, Ubuntu).**
  It needs a Windows or Mac machine with Cinema 4D (trial or licensed), or
  Jay's own machine if he has one. This is a hard platform blocker, not a
  missing-plugin problem.

### 2b. Blender — no native .c4d import (verified on this VM)

- Blender 5.2.0 on this VM (at `~/workspace/blender/blender-5.2.0-linux-x64`)
  was checked headless: its import operators include FBX and glTF but **no
  `.c4d` operator exists**, and Blender ships no C4D importer. The `.c4d`
  format is proprietary/closed, which is why no stock Blender build reads it.
- Blender CAN import everything C4D exports (FBX, glTF/GLB, OBJ, Alembic, USD,
  Collada, STL), so once a C4D export exists, Blender is the rest of the chain.

### 2c. Assimp — does NOT read .c4d in a normal build (verified, with the nuance)

- Stock Assimp (BSD-licensed, free) has **no C4D importer in its default build**.
  Its own README lists C4D only under "supported by dependency on non-free code
  or external SDKs (not built by default)" — the Maxon Melange SDK — and even
  then only "importing geometry + node hierarchy are currently supported".
  Melange is proprietary, not shipped with Assimp, and its licence is not
  GPL-compatible, which is why Blender never bundled it either.
- Assimp is also **not installed on this VM** (`assimp` binary absent, no
  Python `assimp` module). Even if installed, stock Assimp would refuse a
  `.c4d` file. **Do not claim Assimp converts .c4d — it does not, in practice.**

### 2d. Third-party Blender add-ons / converters — assessed, not recommended as primary

| Tool | What it claims | Licence / cost | Verdict for this lane |
|---|---|---|---|
| C4D2Blender (Superhive/Blender Market) | Transfers a scene C4D → Blender, restores modifiers/materials, fixes scale | Paid marketplace add-on | Needs Cinema 4D on the C4D side anyway; paid, so NOT bought under this lane's no-purchase rule. |
| Super3D Format Bridge (Superhive) | Lists `.c4d` import; uploads the file to a cloud conversion service, returns OBJ | Paid, per-user licence | NOT recommended: it uploads Jay's file to a third-party service (bad for private adult content) and collapses everything to OBJ (see loss table). |
| SyncTools "Maxon Cinema 4D File Import-Export" (Gumroad) | Direct `.c4d` import in Blender without C4D open, incl. animations/materials/Redshift | Paid ($12 listed) | NOT bought under the no-purchase rule; claims unverified by this lane (no file to test on, no purchase). Listed only so the parent can evaluate it later. |
| "import_c4d" / "official C4D importer" blog claims | Various SEO articles claim a built-in Blender C4D importer exists | n/a | **False as far as this VM proves**: no such importer ships in Blender 5.2. Do not rely on these articles. |
| Free online converters (general) | Upload `.c4d`, download another format | Varies, usually ad-supported | NOT recommended for the same privacy reason as Super3D, and quality is unverified. Not used. |

**Bottom line:** there is no free, legitimate, Linux-native `.c4d` reader that
this lane can verify. The honest route is C4D itself on Windows/Mac, exporting
to an interchange format, then Blender on Linux.

## 3. Per-item conversion route, losses, and Blender rebuild

### C4D-1 — Mucki's House (a house/environment, not a character)

A house is the BEST case for conversion: environments need static geometry,
materials, and placement — not rigs, morphs, or animation. Losses below are
therefore mostly recoverable or irrelevant for a house.

**Route 1 (best, legitimate): Cinema 4D on Windows/Mac → glTF/GLB export → Blender → phone GLB.**
1. Download the original (parent live-browser step, §6) — keep the original
   untouched; all work in a working copy.
2. Open in Cinema 4D (14-day Maxon trial or a licensed copy; Windows or Mac).
   Before export: bake/convert procedural C4D materials to image textures,
   "Current State to Object" any parametric objects (generators, MoGraph
   cloners — a house may use cloners for fences/windows), and embed or
   collect all texture files with the export.
3. Export **glTF 2.0 / GLB** (native in current C4D) — best for Physique Lab's
   phone pipeline, since the lab already consumes GLB.
4. Import the GLB into Blender 5.2 on this VM, fix scale (C4D defaults to
   centimetres; check against a character, e.g. 1.7 m tall doorway test),
   re-point any missing texture paths, add collision boxes and placement
   markers, then export the phone GLB.

**Route 2 (fallback): C4D → FBX export → Blender.**
Same steps, FBX instead of glTF. FBX keeps hierarchy and any simple keyframe
animation better than glTF; but FBX materials need more manual rebuild in
Blender (see loss table). Use if the glTF export drops something the FBX keeps.

**Route 3 (last resort, static only): C4D → OBJ (+ MTL + textures) → Blender.**
OBJ is the most compatible but the lossy-est. Use only if FBX/glTF exports fail.

**Route 4 (if no C4D access at all): rebuild, do NOT substitute.**
If neither a trial nor a licensed C4D copy is available, the item is NOT
dropped and NOT replaced with a different house. The fallback is an original
own-build house in Blender in the same role (rooms a character can stand in),
labelled as an own-build, while Mucki's House stays queued for a future C4D
export. A substitute house presented as Mucki's House would be a fake file.

### Loss table — what each format loses, and how to rebuild it in Blender

| Data | glTF/GLB from C4D | FBX from C4D | OBJ from C4D | Rebuild in Blender |
|---|---|---|---|---|
| Static geometry + hierarchy | Kept | Kept | Kept (hierarchy flattened to groups) | Re-group objects into room collections; rename clearly. |
| UVs + image textures | Kept (PBR metallic/roughness) | Kept, often needs path fixes | Kept via MTL + texture files | Re-link images in Shader Editor; re-bake if a texture is procedural-only. |
| Procedural C4D materials / shaders (noise, gradients, Redshift/Octane nodes) | LOST (baked only if you bake first) | LOST (same) | LOST | Bake procedural materials to image textures in C4D BEFORE export; if missed, rebuild with Blender Principled BSDF + image textures. |
| C4D lights | Mostly kept in glTF (punctual lights extension, if exported) | Kept | LOST | Re-light in Blender: sun + room point lights; bake or use the lab's own lighting. |
| C4D cameras | Kept | Kept | LOST | Recreate camera positions by eye; not critical for a walkable house. |
| Rigs / bones / skinning | n/a for a house; glTF keeps simple skeletons if present | Keeps skeletons | LOST entirely | For a house: not needed. For any rigged C4D part found later: re-rig in Blender (armature + weight paint) — do not expect an auto-transfer. |
| Morphs / shape keys / pose morphs | glTF keeps morph targets if exported | Partial (blend shapes sometimes) | LOST | Rebuild as Blender shape keys by hand; for a house, irrelevant. |
| Keyframe animation | Kept (simple transforms) | Kept (best of the three) | LOST (OBJ is a single static frame; animated OBJ = a file per frame) | Re-key in Blender's Graph Editor; for a house, only needed for doors/moving parts — animate those as separate objects. |
| Alembic (.abc) note | n/a | n/a | n/a | Alembic keeps per-frame baked mesh deformation — good for animated cloth/softbody, but it bakes to heavy vertex caches, loses rig editability, and is a poor phone format. Only use if a C4D part is deforming animation that nothing else carries. |
| MoGraph / parametric generators / cloners | LOST unless baked to polygons first | LOST unless baked first | LOST unless baked first | In C4D, "Current State to Object" before export. If missed, rebuild the repeated element (fence slats, window frames) with Blender Array modifiers. |
| Scale / units | Check: C4D cm vs Blender m | Check | Check | Apply scale on import; verify doorway/character proportions before phone export. |

## 4. Conversion test on disk — NOT POSSIBLE, honestly reported

**No `.c4d` file is on disk** (workspace-wide `*.c4d` search: zero files), so no
conversion could be run and none is claimed. What WAS tested on this VM:

- Blender 5.2.0 headless import-operator check: FBX and glTF operators present,
  **no `.c4d` operator** — confirms §2b.
- Assimp availability check: not installed — confirms §2c's "not available here".
- The FBX/GLB → Blender → phone-GLB tail of the pipeline is already proven by
  other lanes (e.g. Qhala phone GLB), so once a C4D export lands, the Blender
  side is routine. The unproven link is ONLY the `.c4d` → interchange step,
  which needs Windows/Mac C4D.

No fake converted file has been created. When the real file arrives, the test
to run (in a working copy, original untouched) is: import GLB/FBX into Blender
headless, count meshes/materials/images, render one still, export phone GLB,
and record sizes — the same measurement pattern other lanes use.

## 5. VM feasibility summary

| Step | Runs on this Linux VM (7.7 GB RAM, no GPU)? |
|---|---|
| Read `.c4d` directly | NO — no native Linux C4D GUI, no stock Assimp reader, no Blender importer. |
| C4D export step | NO — needs Windows/Mac + C4D (trial or licence). |
| Blender import of FBX/GLB/OBJ + rebuild + phone GLB export | YES — Blender 5.2 already on disk; CPU rendering only, so keep preview renders small (as other lanes do). |
| Paid add-ons / cloud converters | NOT used — no purchases, no third-party uploads of private content. |

## 6. Queue entry for parent live-browser download (verbatim URL only — none exists)

- **Item:** Mucki's House (Cinema 4D house/environment).
- **URL:** NOT RECOVERED — no URL appears in any workspace doc searched (§1).
  Parent action: recover the URL from Jay's original sent links / chat history
  (the environments list was approved in chat, but the link itself was not
  carried into any manifest). Do NOT guess a SmutBase URL.
- **Context for recovery:** it sits in the SmutBase environments set alongside
  the Infected_Heart maps subset (Boxing Ring / Concert Stage / Sandy Beach /
  Stony Beach). It is the only environment in that set flagged as Cinema 4D.
- **After download:** verify size on disk, read the project licence off the
  source page, then run Route 1 (§3) — C4D export on Windows/Mac, then Blender
  on this VM. Record meshes/materials/textures kept vs lost per the loss table.
- **Standing limits carried forward:** no commercial game files/code/art
  copied/decrypted/extracted, no leaked/ROM material, no paywall/sign-in
  bypass, no CAPTCHA solver, no paid purchases, no guessed URLs, no faked
  files, model files never into a public repo, originals untouched (working
  copies only).

## Sources (public web, read 2026-11-03)

- Maxon supported file formats page — C4D native R/W list incl. FBX, glTF/GLB,
  Alembic, USD, OBJ, Collada: https://www.maxon.net/en/cinema-4d/features/supported-file-formats?_gl=1%2Awskde8%2A_up%2AMQ..&gclid=CjwKCAiA-vOsBhAAEiwAIWR0TYfhP0l3JMHuM-fteUTSfLxnm5TdBosz7KVsoWqCFh8fC1Y6WYYKvRoCsTkQAvD_BwE
- Assimp README (upstream) — C4D only via non-free Melange SDK, not built by
  default, geometry + node hierarchy only.
- Maxon trial page — trials via Maxon App, macOS and Windows:
  https://www.maxon.net/en/free-maxon-one-trial-start-trial
- Blender 5.2.0 on this VM — headless operator check (§4).
