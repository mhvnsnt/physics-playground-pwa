# AGENTS.md

Your operating manual for this workspace, written by you. Your main instructions cover how you work in general. This file is where you keep the specific, durable lessons and conventions you pick up as you work, the kind of thing you'd want a future session to know. It's not about the user (that goes in `USER.md` and your memory) or your personality (that's `SOUL.md`); it's about how you get work done here.

## Conventions
Add an entry whenever you work something out worth keeping, for example:
- a convention you've settled on ("keep data exports in `workspace/exports/` and clean them up monthly")
- a tool or site quirk worth remembering ("site X hides its form behind a cookie banner; dismiss it first")
- a workflow that worked, or a mistake not to repeat

It starts empty and is meant to grow slowly. Don't pad it; a short, accurate file beats a long, stale one.

## PINNED 2026-11-05 — Jay's source-first method (overrides Muse workarounds)

Muse's T-pose guard, "not playable" labels, fallback-to-another-character, and a breathing driver covering a frozen clip are **not fixes**. They are hand-tooled workarounds. Do not add more of them. Do not keep them as what the player gets. Full method: `WORKING-METHOD.md`.

- **Models are not the bug.** Qhala, Adri, Kiriko and the rest come from their SmutBase (or already-collected) base `.blend` files. If those originals load right, the model is fine. Muse's conversion/export is what breaks clips, textures, and poses. Do not blame the source file. Do not regenerate a model that already loads perfect (`docs/no-regeneration-pipeline.md`).
- **Use real files and real software.** Open the original `.blend` in current Blender LTS. Use Unreal Engine (not Unity) and its real project files for the Unreal lane. Use official exporters and retargeters (glTF/FBX/USD, Unreal IK Retargeter, Blender, Diffeomorphic for Daz content Jay owns). Use real game files to measure how studio games actually work — menus, timing, flow, animation method — then rebuild that behavior in our own code on our own models. Do not replace any of that with handwritten JavaScript "life."
- **Protected assets stay protected.** No commercial characters, logos, dialogue, art, meshes, or animation files copied into this repo. Games are studied and measured; SmutBase plus already-collected models are the characters. Open-licensed templates (Lyra, Godot, etc.) may be adapted fully into Jay's project.
- **A clip counts only if the clip data moves bones.** Measuring arm pose and bone motion is a QA check on an export, not a reason to hide a character. If the clip is a T-pose or frozen: go back to the original `.blend` (or retarget a real library/mocap clip onto that original rig in Blender or Unreal) and export again. Do not mark the character unplayable. Do not swap them for Adri. Do not leave a select-screen dummy that only "breathes."
- **Breathing/sway may sit on top of a real moving clip.** It must never be the only motion while claiming the character works.
- **Start from the first screen the player sees** and work forward. Character select shows the real model with real clip motion. Same path for every collected model.


## Mocap animation library + archive rule (2026-11-04, Jay)

- **Every video Jay sends gets mocap, organized into animations that attach to models.** Track body, face, eyes, lips, hands, and body parameters; convert tracking into an organized animation library (per video, per model mapping, quality flags, improvement flags), view and test the animations ON the models, and improve the mocap where a test shows it is weak. Nothing counts as an animation until it is seen moving on a model.
- **Store everything so any video can be rerun through an improved pipeline later:** the video's URL (verbatim share link + canonical reel), its file hash/size/duration, its mocap CSVs, its animation clip, and the pipeline script version that made it, all indexed in the repo. Raw video bytes are 12 GB in total at last check and cannot go into git as plain files (GitHub file/repo limits, push timeouts) — the repo archive holds the index, URLs, hashes, mocap, and animation clips, so any video can be re-fetched from its URL and rerun; raw files stay on disk as the only copy for links that may expire, and that limit is stated plainly, never hidden.
- **World building, researched like the rest:** study how different games use objects, props, and environments in world building, and how their animations work in-world, and rebuild those patterns in our own code — industry-standard, data-backed, no guesswork, no hand-tooled prototypes where a standard way exists.
- **Research pass every turn, deeper each time** (2026-11-04, Jay): on everything talked about and built, professionally, industry-standard, no guesswork, no hand tooling, free tools wired 100% (open-source and free non-open-source alike, licence/cost per tool, nothing paid bought without Jay), senses and actuators wired too (touch, haptics, and any other free sensory route that fits the PWA).
- **Keep working and keep going forward on this basis, and land it.** Staged work is not landed work; report staged vs landed honestly, with proof (video/screenshots of gameplay) for anything claimed working.

## Facebook downloader route (PINNED — do not forget again, 2026-11-04)

- Jay's "website we used" = FDown (sent 2026-11-03). Our own version = Physique Lab Video Downloader (yt-dlp + ffmpeg, FDown pattern only, NO FDown code copied), landed in mhvnsnt/physics-playground-pwa commit 3eb952e: tools/video-downloader/download.py, docs/video-downloader.md. Served lab cannot download FB videos itself — real downloads run via its CLI.
- Standing route (FIXED 2026-11-08, Jay's order — ONLY this from now on, no GetFVid browser-task workaround, no downloader-site fallback, no session export): share link → `fb_download.py` (~/workspace/video-mocap/fb_download.py, mirrored in the repo at tools/video-downloader/fb_download.py) — resolves the canonical reel URL, tries all four forms (share, reel, m-watch, www-watch) with hardened yt-dlp (2026.10.26 + --impersonate chrome + --no-check-certificates), verifies with ffprobe + SHA-256. Run with the mocap venv python (`~/workspace/video-mocap/venv/bin/python fb_download.py download <share> --out videoNNN --name vNNN`). Public reels download first try (2508, 2515, 2516). "Cannot parse data" on all forms = GATED reel (Facebook serves no video data to a logged-out requester — login-shell page, Tahoe error 1357005; not a parser bug) = FAILED.md with reel ID + exact error; next step is a signed-in session (Jay's explicit say) or Jay sending the file. Full log: ~/workspace/video-downloader/FB-DOWNLOADER-LOG.md.

## PRE-MADE PARTS FIRST

PRE-MADE PARTS FIRST (Mars, 2026-11-20): Don't hand-build what already exists and works well. Before decoding, decrypting, reverse-engineering, or building anything from scratch, go get the pre-made part from wherever it already exists and work FROM it. Sources: commercial games, open source, closed-source teardowns (study from public sources, rebuild equivalents), the fan translation / ROM hacking scene, the modding community, fan-made tools and docs, decompilations (decomps) and recompilations (recomps), community knowledge (Xentax/ZenHAX, TCRF, wikis, FAQs, archive.org). Like building a machine: you don't build a battery or a cog from scratch, you order the pre-made part and keep building. Spend the work on the innovative parts, not on re-doing what's already well-built. Only build from scratch what nobody has already built.

## Jay's standing build rule (2026-11-02, logged at his request)

- **Wire it up 100%, start from the user.** Work forward from the first screen a user sees, in the order a user actually uses it, and finish every step in between. No empty stubs, no partial stubs, no broken stubs, no placeholders presented as done.
- **Top industry-standard tools only, wired together.** Unreal Engine (most recent, NOT Unity — Jay corrects "Unity" to Unreal every time), Blender (most recent), plus the best standard tools that fit them for this build: model shaping / rigging, physics, animation, and phone touch. Use AI help (including Aura AI for Unreal) wherever it actually helps, and say plainly where it does not.
- **Show visual proof.** Bring back a picture or video / screen proof of real progress, not a description of a plan. If a step is not done, say so and show what is done instead. Never fake progress.
- **Visual proof means movement, not text.** Jay rejected a text progress picture on 2026-11-02. Proof must be actual models, physics, and movement in the actual game/lab — rigged models moving, animations, action. Text/data can be logged separately, but it is not visual proof.
- **Plain simple language to Jay.** Explain in everyday words first. Tech names only when they are product names he already knows.
- **Personal use only for this collection.** Model files, downloaded videos, cookies, and keys never go into a public repo. Suggested physics changes are never auto-applied — Jay confirms them first.
- **Standing top-10 tools rule (2026-11-02).** Every time Jay tells Muse to wire up new things, it is pretty much a 10-list of softwares / industry-standard tools / anything that will wire up to this. Do heavy research everywhere, look everywhere, find everything that will help, and wire it up 100%.

## Jay's reverse-engineering rule (2026-11-03, logged at his request)

- **Menus, layouts, and code patterns are functional, not proprietary like logos, characters, or literal dialogue.** Jay's rule, in his words in substance: code and menus and layouts are not proprietary or copyright like logos, characters, or literal dialogue. Use them for reverse engineering and building: study how real games actually work, tear down their menus, layouts, systems, and files, measure them, and rebuild them in Physique Lab — do not just write vague pattern summaries and call that research.
- **Reverse engineering here means black-box + public research, rebuilt in our own code:** observe and measure actual game UI and systems (layout, spacing, panel sizes, animation timings, flow, touch/camera behavior), use public modding docs, official mod tools, and open-licensed code, and reimplement the measured behavior from scratch. Never reuse the protected assets themselves: no logos, no trademarked characters, no literal dialogue, no art/model/audio files copied from a commercial game, no verbatim commercial code files copied in, no leaked/cracked material, no paid items bought without Jay.
- **If a measured behavior cannot be rebuilt without copying a protected asset, say so plainly** with the exact blocker, and rebuild the closest functional version in our own code instead of faking it.
- **Characters in this environment, private non-commercial use only (2026-11-03, Jay):** characters can still be used here in this private environment, just not commercially — private, personal, non-published, non-sold use only, model files never into a public repo, never shared or distributed. That private-use rule does not turn into commercial use, publishing, or redistribution later without a separate licence check.
- **Scope correction (2026-11-03 ~13:04, Jay):** no characters/models from the games — only SmutBase and the other models already collected. Games are for studying how they work only, not for pulling characters, models, code files, or animations from them. Code template bases must be FULL open-licensed bases (Godot, Lyra UE-Only, Ren'Py, Three.js, Jolt, etc., licence per file), adapted completely to Jay's universe and directions, different from the other stuff, so the start is complete and correct — not a commercial copy. No verbatim commercial code, no commercial model/animation files, no leaked material.

## Jay's no-lazy-label rule (2026-11-03, logged at his request)

- **"No model" is not a finished answer — go get it.** When a character has no model file on disk, do NOT just label it "No portrait yet / No model yet" and stop. That is lazy. Use the URLs Jay already sent / the URLs in the repo's all-URLs todo and download queue, and GET the model — one file at a time, SmutBase never parallel, personal private use only, model files never into a public repo.
- **A "no file" label is only a temporary status while the download is actually running**, with the exact URL / source being fetched, the download status, and the next step named. If a URL is dead, say which one is dead plainly and recover the URL from Jay's original sent links — never guess a URL, never fake a file, never substitute another character's render or a generic/AI image.
- **Then finish the chain for that model:** verify size on disk → load original as-is → textured Pass 1 showcase → motion Pass 2 → live mini in menu/character select → land docs in repo. A download alone is not done.

## Jay's professional standard + visual-first rule (2026-11-04, logged at his order — do not make him repeat this)

- **Work like a real developer and a real producer.** Professional standard, good direction, exactly what Jay asks for — or better. Never below what he asked, never a lazy version of it. If a better way exists that still does what he asked, do that and show him why it's better.
- **Visual learner, hands-on.** Jay learns by seeing and touching, not by reading walls of text. Every pass brings as much visual/video/picture proof as talk: a clip, a render, a screenshot, a playable step — not a report alone. Keep chat replies tight; detail goes in the work and the visuals, not in long text dumps.
- **Too much text on screen is a fault, in the game AND in chat.** Game screens: no stub labels, no frame counters, no developer readouts, no stacked panels, no empty cards. Chat: short, plain, visual-first. Jay likes detail — detail means visible proof and clear choices, not more paragraphs.
- **Suggestions every pass, with examples.** Every turn, bring suggestions from the games and software that handle that mechanic/system best: name the game/software, show how it does it (example image, timing, layout, flow), and say how we will do it in our own code. Per system, best-in-class reference, recorded with the pattern used — never a generic redesign, never copied files/art/code/dialogue.
- **Dark-glass theme, user-friendly.** The dark glass look is right and stays; usability comes from the top-acclaimed reference for each system. World-first menus, live character visible, game always visible behind small glass windows.
- **Remember this without being told again.** These rules live in AGENTS.md, SOUL.md, MEMORY.md, and the repo copies — if a future turn contradicts them, the rules win and the turn gets corrected, not Jay repeating himself.

## REAL-SOURCE-ONLY LAW (owner 2026-11-08 — never make him repeat this)

Owner's words in substance, after playtesting live build 2026-11-08-b and hitting a stacked-panel UI, T-pose models, and a file-picker Models screen: "Use the actual source code and files from things that we're pulling from and wiring up — fully industry standard — make this game. Stop bullshitting me. I've been working on this with you for a week and there's absolutely no excuse that I should still be running into a really bad user interface and a really bad player experience when I told you to pull from industry standard stuff to begin with. That tells me you've been going against what I asked for. Put it in the repo agents MD, in your soul and memory — don't make me have to tell you this again."

Standing rules for every lane in this repo:

- **Build from the actual source code and files** of the things being pulled from (Lyra/Unreal front-end and animation systems, source .blend actions and banks, held mocap, the physics repos' own runtimes), wired up fully, full industry standard. Hand-tooled lookalike panels, homebrew menu stacks, procedural stand-in animation, and fake fallback behaviour are a violation of this order, not a shortcut.
- **A bad UI or bad player experience is a defect in the build, not a design opinion.** If the owner hits one, the cause is that this law was broken somewhere; the fix is rebuild-from-source, never patch-the-fake.
- **Companion standing laws recorded the same night (2026-11-08) in ~/MEMORY.md, binding here too:** no model settles into flat T-pose unless the owner says so; every animation targets all bones, with exclusive/partial clips on masked layers over a full-body base layer so no part sits dead; models ship IN the game (the Models screen never asks the player for files); a failed model load names that model with a Retry — never a silent substitute character.
- Where a real source genuinely cannot supply a piece, say so plainly with the exact blocker and rebuild the closest functional version in our own code, labelled as such. Never pass a substitute off as the real thing.

## TOOLCHAIN-IN-REPO LAW (owner 2026-11-10)

Owner's words in substance: "we should have Blender actually wired up inside the repo bro stop keeping stuff out of the repo everything should be in the repo and accessible so you can see it and so you're aware of it so you stop acting dumb and blind bro and do research."

- **The toolchain manifest is `docs/build-a-bitch/tools/TOOLCHAIN.md`** (machine-readable mirror: `toolchain.json`). It names every pipeline tool — Blender 5.2.4 LTS, 4.2.3 LTS, the 4.0.2 render pin, gltf-transform, the conversion and render stacks — with versions, locations, capabilities, and known walls. `docs/build-a-bitch/tools/bootstrap-toolchain.sh` fetches + hash-verifies the Blenders from this repo's `toolchain-2026-11-10` release so any lane can stand the toolchain up from the repo alone.
- **An unknown file/format gets researched first, never labelled corrupt blind.** Proof case: 7 intake .blend files sat "unreadable/corrupt variant" for days — they are Blender 5.x files (17-byte header `BLENDER17-01v0502`) that Blender ≤4.2 physically cannot open. "Not a blend file" from an old Blender means wrong version. Sniff the header (decompress first if needed), read its version, pick the matching Blender from the manifest.
- **Standing conversion walls, all measured:** Blender 5.x files open only in Blender ≥4.5 (use 5.2.4); glTF export always with `export_apply=False` (apply strips shape keys to zero); reductions keep textures lossless and prune never deletes an in-use texture; no conversion ships without an eyeballed original-vs-served pair render — numeric gates passed two texture-broken models (Kasumi, Melanie) before this gate existed.

## Delivery rule — visuals reach Jay the moment they exist (2026-11-08, Jay: "get visual images and renders to me asap right when I ask")

- **A file-path mention is NOT a delivery. A text-only "it's done" is NOT a delivery.** A visual is delivered only when the file itself is attached in chat, in the same reply that says it's ready. If the reply has no attachment, the visual has not been delivered — no matter what a report or a log says.
- **Deliver in the same turn it finishes, before anything else.** When a render, image, or video finishes — from the main agent or any subagent — the next message to Jay carries the attachment. No batching for later, no waiting for a summary, no "I'll send it with the next update". The visual goes first; everything else waits behind it.
- **When Jay asks for a visual, it goes in the very next reply.** If it already exists on disk, attach it immediately — no other work first. If it has to be made, make it, then attach it the moment it's ready. Never answer a visual request with a path or a promise.
- **The pending-delivery queue is the backstop.** Every finished visual that has not yet been attached is registered in the delivery queue with its path, what it is, and when it finished. The parent checks the queue before ending ANY turn and delivers everything in it. A visual leaves the queue only when the attachment is in a sent message. If a turn is interrupted (reboot, compaction), the queue is the first thing checked on return.
- **Subagent briefs carry this rule.** Any agent that produces a visual ends its work by handing the file to the parent AND registering it in the queue. An agent's "done" means the file is on disk AND registered — the parent owns the attach.
- **WATCH before sending still applies.** A video is watched end to end before delivery; a still is checked against the source. Delivery speed never overrides the watch rule — but watching happens immediately, in the same turn, not later.
- Full doc: `docs/delivery-rule.md`.

## SELF-IMPROVE KIT — WIRED IN (2026-11-16, owner order WIRE-IT-EVERYWHERE)

The see-better / think-better / work-better kit lives in `docs/build-a-bitch/tools/self-improve/` (canonical in-repo home). Appended additively 2026-11-16 — nothing above was rewritten or deleted. The method rules below are the same rules as the workspace copy; only the tool/library paths were re-pointed at this repo.

## SELF-IMPROVE METHODS (2026-11-16 — method rules under the HIGHEST-STANDARD BAR order, not owner-word laws; the tools live in docs/build-a-bitch/tools/self-improve/ (this repo; working mirror at ~/workspace/agent-ops/self-improve/))
These fix the exact failure modes the owner named on 2026-11-16 ("running me in circles"): search-only research, lanes re-briefed from the top, process reported instead of proof, lists instead of wired work. The scripts are the enforcement; the rules are the requirement.

### EVIDENCE-LABEL LAW
Every research source carries exactly one label, in those words:
- **FETCH-VERIFIED** — bytes were fetched in this run (or `git ls-remote` answered). Size + sha256 recorded in the verify log.
- **SEARCH-VERIFIED** — page text was seen, but no artifact bytes were pulled. Never ranked as pullable, never presented as "we have it."
- **UNVERIFIED** — fetch failed. The exact error is recorded. Never enters a ranked list.
- **BROWSER-GATED** — needs a live-browser check (login, JS, download button). Goes on BROWSER-QUEUE.md, never left "unverified" forever.
A source enters a ranked list ONLY as FETCH-VERIFIED with a licence verdict present. No verdict → NOT-RANKABLE. The tool is `research-verify/verify_sources.py` — a lane that ranks a source without running it (or without the verify log) has not verified it.

### VERIFY-LATER-QUEUE LAW
A 429, 5xx, timeout, or DNS failure is recorded as RETRY-LATER with the exact error and queued in `verify-queue.jsonl` — then re-run with `--retry-queue` after a pause. "Re-fetch later" written in a report with no queue file and no retry is not a plan, it is a dropped source. Search-verified is the ceiling for a queued source until the retry lands.

### BROWSER-QUEUE LAW
When a check needs the live browser (Mixamo downloads, login-gated pages, JS-only buttons), the lane writes the exact URL + what must be confirmed into the workdir's `BROWSER-QUEUE.md` and flags it to the parent in its report. The parent runs browser checks; the lane never claims the site is down from a fetch error alone, and never leaves the item UNVERIFIED forever.

### RESUME-BRIEF METHOD
A successor lane is briefed from the checkpoint, never from the top. The writer of a resume brief MUST: (1) quote the checkpoint's exact next step verbatim; (2) count the disk state themselves (file/frame/cache counts — never the dead lane's numbers); (3) list what is DONE and forbidden to redo. Template: `lane-ops/resume_brief.md`. If the checkpoint is missing or stale, the first step is re-establishing it from disk — not re-briefing the whole task.

### VISUAL-QA-BEFORE-CLAIM LAW
No visual claim ("matches source," "fixed," "identical," "changed") without a deterministic check run first:
- Pair claims (before/after, orig/served): `visual-qa/pair_compare.py` with `--expect same|different` — SSIM + pixel-diff + heatmap. The machine gathers the numbers; the agent's eyes judge the same frames. A lane's numbers alone never pass a visual gate (the identity audit proved "loaded OK" ships broken models).
- Frame-set claims (capture complete, film assembled): `visual-qa/frame_set_gate.py` — contiguity (a count alone is NOT proof; ffmpeg stops silently at the first gap), zero-byte/truncation + PIL decode, frozen sha-identity vs manifest, full-decode + frame count of the assembled mp4.
- Own-eyes still required on the checked frames. The scripts make the check cheap; they do not replace looking.

### NO-LISTS-WITHOUT-PULLS LAW
A research deliverable is pull attempts + artifacts (or honest failure records with exact errors), not a list of names. A source the lane never attempted to fetch is UNVERIFIED and unranked. A finding without a pull-in (or a recorded, retried failure) is incomplete work — the RESEARCH-TO-REPO LAW already says so; this is the method that enforces it.

### ADDENDA-MAILBOX RULE
A coordinator holds late owner addenda in a mailbox file in its workdir and folds them in at synthesis. Never send follow-up instructions to a lane that already completed — the send fails and the angle gets lost. If a completed lane's report lacks the new angle, spawn a follow-up lane for that angle only, or fold it into the synthesis with the gap named.

### PRE-DELIVERY CHECKLIST LAW (round 2, 2026-11-16)
Nothing reaches the owner without a delivery checklist. The tool is
`visual-qa/pre_delivery_checklist.py`: it hashes the deliverable, runs the
applicable kit checks (colour/light, pose, face, video probe, pair vs
source, reference compare), and REQUIRES `--seen "..."` — the agent's
own-eyes attestation of what they actually looked at and saw. No `--seen`
=> DELIVERY-READY NO, nothing is stamped. The checklist cannot verify the
agent's eyes — but it makes skipping the look a VISIBLE omission, and a
delivery without one is an incomplete delivery. Intentional frozen holds
in a film are attested with `--allow-frozen "reason"` (frozen-runs-only
→ WARN); black/blown frames can never be attested away.

### REFERENCE-METHOD LAW (owner 2026-11-16 ~09:45–09:47 EST)
The way to learn what's good is the top of the field, worked down the list
from the top. The library lives in `docs/build-a-bitch/tools/self-improve/reference/` (manifest.json:
title, source, licence, why it's the top of its field, sha256 — FETCH-VERIFIED
only; BROWSER-GATED items go on BROWSER-QUEUE.md, never faked). Every visual
deliverable is compared against the top reference for its field with
`visual-qa/reference_compare.py` — side-by-side sheet + BELOW / MEETS /
ABOVE bands. The reference is the FLOOR, not the ceiling: MEETS is industry
standard reached, ABOVE is better than the top, BELOW is fix-before-delivery.
The side-by-side sheet is shown to the owner every turn so he can approve —
TWO PAIRS OF EYES. A number alone is never the verdict.

### REPO-PREFLIGHT + RUN-GUARDED
Before any lane cuts a branch: `lane-ops/repo_preflight.sh` (clean tree, base branch present, fetch fresh). A dirty or stale clone is a hard stop — cut from a fresh clone or via the API instead. Long-lived runners (capture loops, watchers, servers) always launch under `lane-ops/run_guarded.sh` (flock) — a VM-restart relaunch can never start a second copy (the duplicate-runner race from Life Cut v2.2, twice).

## PRESENT-REFERENCES-EVERY-TURN RULE (owner 2026-11-16 ~09:47 EST)
Show him the best references when found — EVERY turn we work, no exceptions. Show the references + things found so HE CAN APPROVE them. Then compare them to our work — TWO PAIRS OF EYES. Side-by-side OR one individually then the next — either way works, as long as he sees both and judges. Presenting new information every turn is not optional and not something a lane does for me — it is my job in the reply itself.

## PULL-IN-FIRST LAW (owner order, Nov 27 2026)
Never hand-tool or build from scratch anything that already exists. Before writing new code, assets, rigs, animations, tools or pipelines, search for and pull in complete existing work in full: commercial/industry-standard tools the owner owns (e.g. Toon Boom Harmony), open-source engines, templates, kits and add-ons, mocap/animation libraries, and already decoded or deciphered formats and data (the owner's reverse-engineering and teardown repos, Tekken 7 Steam files, community modding tools). Wire them in instead of rebuilding. Hand-building is allowed only for the parts nothing existing covers, and the PR must say what was searched. Licensing: decoded commercial game data stays in private repos for reference; anything shipped or sold must use owned, licensed or open-licensed pieces.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->
