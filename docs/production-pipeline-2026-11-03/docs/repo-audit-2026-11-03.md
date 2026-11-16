# Repo audit — 2026-11-03 (verified via GitHub connector, not taken on trust)

GitHub connection: connected, authenticated as `mhvnsnt` (id 197314870).
Read access through the connector proves read access only. It does NOT
prove Admin permission, and no permission level is claimed here.

## 1. Physique Lab — mhvnsnt/physics-playground-pwa (THIS project)

- Private, static PWA. Live domain (parent-verified):
  https://physics-playground-pwa.vercel.app
- HEAD, verified by `list_commits` 2026-11-03:
  - Full SHA: `002fb48bb3256eb17cab0642190d04b75031bcca`
  - Abbreviated: `002fb48b`
  - Branch: main (default branch returned by list_commits)
  - Message: "Live fix 2026-11-03: bright working main menu, no emoji,
    no broken avatar, WebGL loss handling, cache v46"
  - Date: 2026-11-03T21:08:13Z
  - Author/committer: mhvnsnt
- Previous HEADs, same check (newest first after 002fb48b):
  `e29d9341177be75cba7494fa25749843f3903775` (Perf merged with Menus v6,
  cache v45), `310554915af3264476b77dc80ece27ed2fb50012` (Menus v6, cache
  v44), `461b0c3ad130b8d00112f49487e772bc62abb6ad` (landing follow-up),
  `ff7ff54cc2769333caa64bfb22583295c54a3bda`, `ba62f2e54abdce88129448b10d852290031c1570`
  (Menus v5, cache v43).
- **Resolves the report's confusion:** the report said it could not locate
  abbreviated commit `002fb48b` in the TRIPPEDD repo. That is expected —
  `002fb48b` is a Physique Lab commit, not a TRIPPEDD commit. Searching
  the wrong repo naturally does not find it. Its full SHA and branch are
  resolved above, in the correct repo.
- Local sync record confirming the same commit:
  `~/workspace/live-fix-push.muse-github-snapshot-sync.json`
  (owner mhvnsnt, repo physics-playground-pwa, branch main, commit
  002fb48bb3256eb17cab0642190d04b75031bcca, 7 paths: index.html,
  lab/lab-boot.js, lab/lab-mainmenu-v2.js, lab/lab.js, model-viewer.js,
  styles.css, sw.js).

## 2. TRIPPEDD — mhvnsnt/TRIPPEDD-Production-studios- (SEPARATE project)

- Exists and IS accessible through this GitHub connection (direct
  `list_commits` succeeded). The earlier `search_repositories` call for
  "TRIPPEDD" returned a 502 Server Error from GitHub's search API — that
  is a search-API failure, not proof the repo does not exist. Do not
  repeat that mistake: direct repo access is the evidence.
- HEAD, verified by `list_commits` 2026-11-03:
  - Full SHA: `592d1b89e8605fb4e6c1db4235ce34c0c715614b`
  - Message: "Merge pull request #300 from mhvnsnt/cjwg/fla-phase3-4-20261102
    — Wizard Gang FLA program Phases 3–4: Ashes scene proof complete +
    puppets for the full cast (WG102–WG109)"
  - Date: 2026-11-03T03:09:27Z (merge commit; the underlying phase commit
    is 2026-11-03T00:48:57Z).
- Wizard Gang / Ashes / puppets claim: VERIFIED in the commit messages.
  Phase 3: finish_proof.py output, WG101 ARRIVAL scene MP4 (72/72 frames).
  Phase 4: generalized builder (`tools/build_puppet.py` + `characters/*.json`)
  built WG102–WG109 (Static, Cipher, Sombra Negra, Kiko, Theory, Onyx,
  Echo, Hollow) from each character's own real part layers; all 9 puppets
  validate clean via the XFL parser. Gaps logged in that commit, nothing
  fabricated: Sombra/Hollow have no separated arms in source, Kiko has no
  separated eye layers, no cast source has legs/elbows.
- **Admin permission: NOT verified.** These tools prove read access only.
  The report's "Admin permission reported" is not confirmed by this audit.
  The autonomous JIT bridge question (does it need Admin write?) is
  therefore still open and must stay fail-closed.
- **Oct 31 date for the retargeting fixes: NOT independently verified.**
  What IS verified at HEAD is the method itself (below). Do not cite an
  Oct 31 date as verified until a commit on that date is fetched.

## 3. Retargeting tools in TRIPPEDD — VERIFIED at HEAD

- Location: `tools/characterizer/` — README (`tools/characterizer/README.md`,
  SHA 58947b06ebd49a95362685eaa1d95eed1bf73807) and
  `tools/characterizer/characterizer/core.py`.
- Code search at HEAD: 15 hits for "retarget", 2 hits for "conjugated"
  in the characterizer README + core.py.
- What it does (from its own README, quoted in substance):
  - Named bone-mapping profiles (JSON) map a canonical role template
    (`hips`, `spine`, `chest`, `upper_arm.L`, …) onto the bone names a
    skeleton family actually uses.
  - "Build Retarget Constraints" creates a live `CHR_*` COPY_ROTATION set
    on the target (+ COPY_LOCATION on hips/root).
  - "Bake Retarget to New Action (NLA Track)" samples the source pose
    frame by frame through rest-pose offset correction:
    `delta = rest_source⁻¹ @ pose_source`,
    `pose_target = rest_target @ delta`, root/hips displacement scaled by
    the target/source leg-length ratio, into a NEW action on a fresh
    `Characterizer` NLA track. Source action is only read, never modified
    (test proves this by signature compare).
  - **Constraint-driven rigs:** keying deform bones while constraints are
    live compounds the pose, so the bake resolves each mapped bone to
    the bone that actually has to be keyed. Profile `constraint_strategy`:
    `auto`/`drivers` (mapped bone with an active same-armature driver
    constraint, influence ≥ 0.5, is keyed through its driver/FK bone;
    other live pose-overriding constraints are muted and left muted, and
    recorded on the baked action as `characterizer_muted_kept`) or `mute`
    (all live pose constraints muted, deform bones keyed directly).
  - **Frame-conjugated retargeting:** non-root rotations transfer as each
    source bone's local basis rotation conjugated into the target bone's
    rest frame: `q′ = A·q·A⁻¹`, `A = F_target_rest⁻¹ @ F_source_rest`.
    Conjugation preserves the rotation angle while remapping its axis —
    this is the fix that prevents mathematically valid-looking results
    that actually bend knees backwards or rotate shoulders wrong.
  - Root motion is measured relative to the source pose at the first
    baked frame, not the source rest pose (BVH roots rest at the capture
    origin, so a rest-relative reference would teleport the target).
- Licence / reuse fit: the README states clean-room behaviour studied
  from public Autodesk HumanIK documentation only, all code original
  `bpy`, no paid tool's code, no Rokoko plug-in code (only its bone-list
  UX concept). That fits reuse inside Jay's own projects, BUT: check the
  repo's LICENSE file before copying any file into Physique Lab, record
  the licence per file, and keep attribution. Do not copy TRIPPEDD
  characters, puppets, or FLA assets into Physique Lab — only the
  retargeting method/tool, adapted per character, and only if it fits
  the target rig (Rigify FK names for Adri/Jessy/Kiriko, measured
  `bip_` names for Qhala — never assumed).
- Verdict: REUSE the characterizer method for Adri/Jessy (and then
  Kiriko/Qhala) instead of inventing another untested retargeter.
  It directly addresses the two failure modes in the rejected walks:
  knees bending wrong and shoulders rotating wrong, and constraint
  compounding on Rigify/Genesis rigs.

## 4. What the audit does NOT prove

- It does not prove the live Vercel domain serves 002fb48b — that needs
  the deployment-freshness check (see website-recovery doc, and the
  2026-11-03 ~15:22 headed re-check update).
- It does not prove any animation, render, or video is good — those need
  the quality gates + visual inspection in the animation/rendering docs.
- It does not prove TRIPPEDD Admin access, an Oct 31 fix date, or that
  any TRIPPEDD asset is licensed for Physique Lab beyond the clean-room
  statement above. All three stay unverified until fetched.
