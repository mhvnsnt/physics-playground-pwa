> **UPDATE 2026-11-15 (land-all):** The 6 Set B study/UAL phone GLBs below (Qhala_ual_phone, Pond_ual_phone, Pond_study_phone, Adri_study_phone, Kiriko_study_phone, Kiriko_study_v5) were landed onto main from Grokbot's branch blobs, verified by blob SHA. The 22 Set A injected character GLBs remain HELD — main already has its own versions at those 22 paths, and landing the branch-patched files would overwrite them; the binary-patch disclosure (PR #50 body + models.json) is still owed. The 6 landed files are pure additions (their paths did not exist on main).

---

# HELD FOR JAY’S CALL — binary-patched GLBs on Grokbot’s branch

Branch `feat/source-first-roster-and-dcc`, head `bbb03a97675ea1dcc36d38395e07f9257ff434e4`.
Verified from real GLB bytes 2026-11-05. **None of these files were pulled into the staged tree.**
No binaries were downloaded to this workspace for them; only paths, sizes, blob SHAs, and clip names are recorded here.

## Why they are held

- Every file below was changed by `tools/roster/retarget_inject.py` — a **binary GLB patch** (new animation accessors appended to the shipped file), not a Blender re-export from the original blend.
- The patch is **undisclosed in PR #50’s body** and in `content/models.json`. Disclosure exists only in `docs/roster-truth-2026-11-05.json` (`previous_verdict` on 21 entries) and the all-urls-todo progress section — and that JSON is now **stale** (see below). `sync_catalogs.py` does not carry `previous_verdict` forward, so regenerating the catalogs drops the disclosure.
- The **Walk loop is undisclosed everywhere** — not in the roster-truth JSON, not in the todo, not in the PR body, not in models.json. It arrived with the living-lobby commit `7d48d2c`.
- **Madelyn was injected despite the todo note saying she was “deliberately NOT injected”** — her branch GLB carries Walk + Idle while the roster-truth JSON still says NO_CLIPS at main’s byte size.
- **The roster-truth JSON is stale**: it records pre-lobby-commit measurements (Adri 85,128,300 B vs branch 85,146,976 B; Qhala “226” vs models.json select_note “230” — two different joint-count meters, both recorded, neither silently resolved).
- The staged living-lobby code (`staged/fixed/lab/lab-menus-v6-world.js`) **references these files** (LIFE_ROSTER + schedules). Until Jay decides, those roster entries will hit the loader’s error path (logged, retried, then the cycle moves on) — the code does not crash, but the characters will not appear live. That is the honest state, not a silent fallback to breathing.
- Jay’s options (unchanged): **(a)** fix PR #50’s description to disclose the patch, **(b)** revert the patched files out of PR #50, **(c)** leave PR #50 alone for now. The frozen-motion plan (18 targets, real tracked-mocap retargets via Blender re-export) waits on this decision — if #50 merges, 21 of its targets already carry an injected UAL idle on the branch.

## Set A — the 22 injected character GLBs (42 UAL clips)

Idle_Loop on all 22; Walk_Loop on 20 (KirillVolkov and MrSmith are Idle-only). Original frozen clips were dropped via `--drop-frozen`.

| Path | Size (B) | Blob SHA | Injected clips |
|---|---|---|---|
| `examples/adri/Adri.glb` | 85,146,976 | `e78b07fab73b93702db1f8a708838936174caa27` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/biofemale/BioFemale.glb` | 10,297,452 | `d61e9c2a8cd259f6c9caf10b4298ded9d6df678d` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/chatur/Chatur.glb` | 2,410,004 | `3eef3eecc1f2da125a6f521240dea6e3efd6dc26` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/chunli-summer/ChunliSummer.glb` | 18,777,132 | `e0bde756c25776f977c0a5556d0fe57e1a0c003a` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/conduit/Conduit.glb` | 44,853,548 | `a091ca68c73fae97b2aec832541f041913c643ee` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/daldri/Daldri.glb` | 31,788,856 | `eb83661e3daa1769f881f4913d43cfef34352438` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/essi/Essi.glb` | 12,589,812 | `ae2354c843445aecd546be313f9e6ca13a6566fa` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/jessy/jessy_phone.glb` | 15,749,312 | `8de6715c1d847be78d958a73771dd3d517acc90e` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/kasumi/Kasumi.glb` | 45,057,008 | `22cbaf75e2f5a5330309900814bc917c808fb1f1` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/kiriko/Kiriko.glb` | 27,111,508 | `0fb4154b9ea2d1f42d66dd8537e215b7dabf07da` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/kiriko/Kiriko_full.glb` | 39,381,700 | `3e78bcccfd47a3a8b8bcdf81a281a8ec076639d1` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/kirillvolkov/KirillVolkov.glb` | 7,537,700 | `f2a0bc55656b96b9fa1cb086f3a5285442845d5d` | Idle_Loop__retarget_ual |
| `examples/madelyn/Madelyn.glb` | 3,875,600 | `60eb562222a7d41b5f573655b166c7046a6707c1` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/megami/Megami.glb` | 19,559,508 | `bca913d9ba9fde7220c4f8b6536bdf403f14e35d` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/menajerii/Menajerii.glb` | 13,944,840 | `d5c601ccffe34a25870b2d9af5d0ff98881e9198` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/mrsmith/MrSmith.glb` | 10,692,012 | `6d08eabbe276828e21c562f2ff57458eb6fcc0f9` | Idle_Loop__retarget_ual |
| `examples/orn/Orn.glb` | 20,039,456 | `ad0e680b43c356906b1d9255a11011897526bb64` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/poppy/Poppy.glb` | 11,202,508 | `c68155ea592991fe0f657b86602a2de5a6c8fac4` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/rahkasa/Rahkasa.glb` | 51,061,116 | `4ea8c302e0d46969aa16e34d801bfcb1dcdc13ab` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/scarlett/Scarlett.glb` | 19,959,560 | `ddcda1bc35f4efd60dc2685ce614cb9fc17dc046` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/succubus/Succubus.glb` | 12,127,864 | `5799235a36b04b32c42e9fefe80843a3ffe7efb0` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/wolf-werewolf/wolf_werewolf_phone.glb` | 6,472,840 | `c3a923de71cdeb361bf2c74dfe107d574ed1f3bb` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |

## Set B — the 6 study / UAL phone GLBs (10 more UAL clips)

Built by the same binary-injection method (`bvh_to_mixamo_glb.py` + `retarget_inject.py` secondary expand). The LIFE_ROSTER points at 4 of them (Qhala_ual, Adri_study, Kiriko_study, Pond_study). `Adri_study_phone.glb` carries **no** UAL clip (STUDY only) but is still a binary injection, not a Blender re-export — same method question, so it is held too. `Kiriko_study_v5.glb` (27,751,884 B) is also **over the 25 MiB Cloudflare Pages cap**.

| Path | Size (B) | Blob SHA | Clips |
|---|---|---|---|
| `examples/qhala/Qhala_ual_phone.glb` | 3,596,404 | `43bf787379418740113f635237360b78bbaad211` | Walk_Loop__retarget_ual, Dance_Loop__retarget_ual, Idle_Loop__retarget_ual |
| `examples/pond/Pond_ual_phone.glb` | 11,811,548 | `1912ed1dc513fd882c9089e1b5e665a82bee445a` | Walk_Loop__retarget_ual, Idle_Loop__retarget_ual, PondStep |
| `examples/pond/Pond_study_phone.glb` | 6,317,196 | `c71f4f33b6fd7a98d983d9241a5284e92c5f5787` | PondStep, STUDY_v5_bvh, Walk_Loop__retarget_ual |
| `examples/adri/Adri_study_phone.glb` | 3,244,124 | `110c8a342c175d1e2442ae745f47eac538b3f046` | STUDY_v5_bvh |
| `examples/kiriko/Kiriko_study_phone.glb` | 23,009,588 | `0978a2ba933627a6b52529312536b97db372d9f4` | Dance_Loop__retarget_ual, STUDY_v5_bvh |
| `examples/kiriko/Kiriko_study_v5.glb` | 27,751,884 | `bc36c280fd8d12729248e305aa79fcf098ea636c` | Dance_Loop__retarget_ual, STUDY_v5_bvh, Walk_Loop__retarget_ual, Idle_Loop__retarget_ual |

## Totals (byte-verified)

- **28 files held, 52 injected UAL clips** (Idle 25 files, Walk 24 files, Dance 3 files).
- Grokbot’s doc `docs/muse-20pct-vs-repo-truth-2026-11-05.md` says “UAL already on 23 example GLBs” — that count matches **neither** the 22-file injected set **nor** the 28-file total. Most likely origin: 21 JSON-recorded + Qhala_ual + Pond_ual = 23, forgetting Madelyn was injected and the study phones exist. Do not cite “23”.
- `Qhala_complete.glb` is **untouched** on the branch (last commit `6c6fbb73c` 2026-11-04) — it is NOT in either held set. Its T-pose clip stays as measured.
- Also held separately (not GLBs): the **#49 source-first pin** (`AGENTS.md` / `SOUL.md` / `WORKING-METHOD.md` on the branch) and the **teardown-on-Pages deploy change** — see `CONFLICTS.md` C6/C7.