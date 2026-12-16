# HANDOFF — Physics Playground PWA

**Last updated: 2026-11-23 (America/New_York).**
**Repo:** `mhvnsnt/physics-playground-pwa` (PRIVATE), default branch `main`, main tip 6da2bf7 (#301, 2026-11-22).
**Purpose of this file:** any agent that picks up work here reads this FIRST, then the linked docs. It states what we've done, where we're at, and what we're working toward — so the owner can say "go to this repo, pick up the work" and you just know. Update this file in the same PR whenever the state changes (add, don't delete).

## 1. What this repo is

Physics Playground — mobile physics lab PWA (touch demos, drills, 3D model viewer) and the home of the owner's digital-humans work. The vision (owner, 2026-11-16): Physics Playground is the BEST ADULT DIGITAL HUMANS — best stuff wired in, nothing hand-tooled. Models are built to full human realism: full taxonomy, actual source code/files, wired in — every intake brings ALL its source data.

Top five models, ranked by rig/facial capability (resolved 2026-11-16 by measured data, PR #204, `docs/build-a-bitch/TOP-FIVE-RANKING.md`): 1. ADRI (727 joints, 557 shape keys, 52 blendshapes — source blend only; served GLB 0 morphs, the gap to fix first) · 2. KIRIKO (Genesis 8, 246 joints, full DAZ face rig) · 3. VIELRA (1,965 morphs served) · 4. MAE OKYRA (969 morphs served) · 5. MEGAMI (469 bones / 474 morphs, GNM face + face/glam hub, real moveset of 304 moves). Alternate #5: DA'REE (1,399 bones, 108 morphs, real animation clip).

## 2. Where we're at

### DONE
- **Nov 22 landing wave (verified on main 2026-11-23, main tip 6da2bf7).** #299 CMU 143_01 Run retarget onto Kiriko_full (1bcc190) · #300 orangeduck MotionMatching TS port: database + search + inertialization (ad610cc) · #301 Rokoko Vision Spec A wired into tools/ai-animation — runbook, config, retarget driver, evidence (6da2bf7). #302 was this HANDOFF.md landing (352dd79). Open PRs: 26 as of 2026-11-23, including #294 / #290 / #293 owner-held (see §6).
- **Adri Round 7 V3 LANDED — PARTIAL (2026-11-21, PR #287 merged, 05572f6).** "Round 7 (V3): Adri anus — hole closed, bore still hard (PARTIAL)". The hole is closed; the bore still reads hard, not soft tissue — the soft-tissue follow-up is still owed, shown to him as pictures first. This supersedes the "Round 7 ordered" line that was in IN PROGRESS.
- **Megami combine-proof render FINISHED (2026-11-23 sweep).** The proof render is done — the "zero frames exist yet after the box ran out of memory six times" state is OVER. The release is `megami-final-combine-20261120` on **mhvnsnt/western-heart** (not this repo — verified 404 on this repo's releases): created 2026-11-19, 19 assets — `megami-final-combine-v1.glb` + `v2.glb`, `COMBINE-REPORT.md`, `PROOF-REPORT.md`, `megami-v2-turnaround.mp4`, 13 proof images, plus `model-rigged-parvati.glb` and `megami-final-combine-switching.json`. The Megami combine itself (v2, V25 head only, v8 lashes) was built and verified 26 of 26 before the render. Also on this repo: release `megami-afro-v4-render-20261122` (2026-11-22).
- **PULL-100% lanes (2026-11-22).** Lane G: vendor WebGL-Fluid-Simulation + Motion-Matching (PR #298 merged, aae9e3b). Lane B L3a: vendored face tools wired, MediaPipe paths fixed, WebGL loads (PR #296 merged, eda981e).
- **Adri-first mechanics proven on Adri (Honeybebou split, settled):** eye + iris mocap with per-eye vergence; tongue biology with fattening, thinning, widening under live physics; two-hand hook into both mouth corners with lateral stretch; universal contact so no body part ever phases through another. Example videos shot on Adri.
- **Adri tongue thinning landed** — mean ~−34%, zero clipping frames.
- **Round 6 V2 landed (2026-11-20).** The X is gone; the opening is preserved exactly at 1.00 / 19.40 / 34.17 mm as baseline v1.
- **Adri crotch pieces restored in skin, never white again.**
- **Releases (2026-11-21/22):** `owner-fixes-stream-a-orig-glbs-20261117`, `owner-fixes-stream-a-fixed-glbs-20261117`, `somnia-roll-study-20261121`.

### IN PROGRESS
- **Round 7 follow-up — bore reads like soft tissue (still owed).** R7 V3 landed PARTIAL (#287, see DONE): hole closed, bore still hard. Upgrade in the top industry-standard way from pulled-in systems, never from scratch or hand-tooled; the same system then rolls across the rest of the body. The hand-tooled gradient that made the X is NOT trusted — any soft-tissue fix comes from real references and pulled-in systems, shown to him as pictures first.
- **Anus verdict (supersedes the 2026-11-17 approved-as-is state, owner Round 4, 2026-11-19):** moved lower, meshing and tearing must go, textures and gradients need a big upgrade to real anatomical ones, it reads low-poly, the opening itself is close. Big focus on all models, perfected on Adri first, then every model, with the whole intestinal tract after the orifice. Round 4 moved it lower and cleared the tearing; the inside is still faceted, gradient follow-up owed.
- **Honeybebou parked.** Everything saved in the repo and on release. The new Genesis 8 Female Honeybebou model carries the LOOK (green tongue on top with pink edges, face paint, curly hair, collar, braces); Adri's tongue stays pink.
- **Megami final combine v2 built and verified 26 of 26** (V25 head only, v8 lashes) — and the proof render is now DONE (see DONE above: release `megami-final-combine-20261120` on western-heart, 19 assets). The old "proof still deferred / zero frames after six OOMs" state is superseded.
- **Qhala → Live World v6 readiness-gated flow (v47)** — open PRs #42/#43/#45 carry it; deploy + CI fixes (public-dist allowlist, boot-overlay e2e entry, cache v57) in #45.

### BLOCKED
- **PR #246 is NOT merge-ready.** Its test passes on re-run while its e2e fails the stats-shown smoke check. No e2e re-runs until the Scarlett viseme failure is understood: main and #294 fail the same Scarlett check while Madelyn passes it on the same run.
- **The instruction-gate does not run in this repo at all** — it is a western-heart gate. Do not cite it as a signal here.
- **Megami proof frames blocked on memory** (box OOM six times rendering). Needs a GPU route (Kaggle / Colab / Lightning / Oracle — check his compute first, never claim "no GPU") or a lighter render path. **Update 2026-11-23: the proof render FINISHED — see DONE (release `megami-final-combine-20261120` on western-heart). This block is closed; the remaining Megami question is his verdict on the proof, not the render.**

## 3. What we're working toward

**The bar (owner):** MAKE IT HUMAN — full human realism on ALL models. REALISM LIVING LOG bar: finger hooks cheek and stretches it; fart/butthole opens; actually shits/pisses/throws up and you can TELL; titties/asses jiggle; they run and dance. None works correctly yet — that is the work.

**Proof bar (binding):** textures on, full figure in frame with the head never cropped, 720p minimum at 24fps minimum, parent own-eyes gate, and proof shots that show the body unobstructed where clothes cover the proven zone.

**Collection rule:** existing male models stay; new pulls are female or dual-gender only.

**The goal in order:** Adri first, then down the top-five list; Round 7 soft-tissue system proven on Adri, then rolled across every model; Megami proof frames; Live World v6 readiness-gated flow landed.

## 4. Standing rules that apply here

- **Branch → PR → merge, always.** Never push to main directly. Add-only, zero-conflict PRs, no force pushes. Merge calls stay his — #290 and #293 came back all green and still wait on him.
- **Checkpoint-and-save law:** CHECKPOINT.md first, update after every step; the repo is the save; resume, never restart.
- **No-temp-storage law:** nothing in /tmp or any wipeable location, ever. Everything goes straight into the repo or a durable folder the second it exists.
- **No-gaps / solve-it law:** a gap or block is never the end of the work — route-switch until it's done or every reasonable route is exhausted with exact errors recorded.
- **Real-source-only:** every part comes from the actual source code and files, wired up fully. No hand-tooled lookalikes. Hand animation is allowed ONLY where real data genuinely cannot reach, only after real study, never cheap or lazy, and labeled hand-made.
- **No-downgrade / topology-floor:** topology is the FLOOR — nothing decimated, proxied, or stripped. Best free jiggle first (RitTools, JiggleGen, Goo Physics, Softbody PRO) + build our own, on every model natively, ported live to web.
- **Anatomy sim:** realistic anatomy, BACKEND scientific/physics-based, FRONTEND fun/immersion.
- **Check his compute first:** Kaggle GPU (30 hrs/wk), Colab, Lightning AI, Oracle. "No GPU on this box" is never an excuse — route the work there.
- **Madelyn share links are CLOSED, not open.** Both links were canceled and verified canceled on his order; the file is untouched in TeraBox. Do not re-share.
- **Sign-in standing approval:** Google/Gmail (fmmg.mars@gmail.com) and GitHub (mhvnsnt) are blanket-approved forever. Never ask him to do sign-in steps himself.

## 5. Key files and paths

| What | Where |
|---|---|
| Top-five ranking (measured data) | `docs/build-a-bitch/TOP-FIVE-RANKING.md` (PR #204) |
| Realism stack / living log | `docs/build-a-bitch/realism-stack/` |
| Adri-first work + Honeybebou split | Adri model / Honeybebou docs in repo (see README) |
| Releases | `owner-fixes-stream-a-orig-glbs-20261117`, `owner-fixes-stream-a-fixed-glbs-20261117`, `somnia-roll-study-20261121` |
| Open PRs | #19 NO-DATA-LOSS rules + deletion guard (owner law) · #20 AGENTS.md anti-clobber laws · #41 DRAFT CI: startup-aware E2E entry + deploy allowlist · #42 DRAFT GAMEPLAY: Qhala → Live World v6 (v47) · #43 DRAFT bright-menu Qhala handoff · #44 first-launch start-flow research (Chimera Phase 1) · #45 fix deploy + CI · #46 asset pipeline + model status · #47 HANDOFF.md (code-grounded) + REFERENCES.md + AGENTS.md pointers · #48 land player-first Adult Studio (Studio → Madelyn + jiggle + maker) |

**Note on PR #47:** it proposes a code-grounded HANDOFF.md. THIS file is the owner-ordered (2026-11-22) root pickup doc. Do not run two competing HANDOFF.md efforts — reconcile #47 with this file (fold its code-grounded detail in as a linked doc, or close it) rather than duplicating.

## 6. Open decisions needing the owner

- **PR #290 and #293 merges:** both came back all green. Merge calls stay his — put to him once, plainly. Do not merge in a lane.
- **PR #246:** held until the Scarlett viseme failure is understood. Not a merge question yet — a diagnosis question, and the diagnosis is lane work, not his call.
- **PR #48 (Adult Studio) and #42/#43 (Qhala → Live World v6):** land, or hold? His call.
- **PR #47 vs this file:** reconcile or close — needs his eye only if the code-grounded detail changes what this file says. Otherwise fold it in as a linked doc.

## 7. How to pick up

1. Read this HANDOFF.md first, then `docs/build-a-bitch/TOP-FIVE-RANKING.md` and the realism-stack docs.
2. Check what other agents are already doing before starting anything (never start a duplicate session).
3. Resume from the stated next step — never restart, never re-derive finished work. Adri first, then down the list.
4. Land work branch → PR → merge, add-only. After a merge, read back every payload file from main before reporting it done — no sampling.
5. Update this HANDOFF.md in the same PR when the state changes. Proof is visual and own-eyes: textures on, full figure, head never cropped, 720p/24fps minimum. Never claim a fix without an own-eyes comparison vs the original.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->
