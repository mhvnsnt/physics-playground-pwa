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
- Standing route: share link → canonical reel URL → downloader CLI (`python3 -m yt_dlp`; bare yt-dlp not on PATH). "Cannot parse data" on all forms = FAILED with reel ID + exact error; remaining route = browser download or Jay takeover/upload. Full log: ~/workspace/video-downloader/FB-DOWNLOADER-LOG.md.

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
- 
## Live World UX — never a fullscreen text dump (pinned 2026-11-05)

- People, digest, bonds, moods, and reactions are **cards + live body**, not a terminal log.
- People list lives **inside the left glass rail** (≤320px, same column as the v6 window). Never a second fat column that eats the majority viewport.
- Status / digest grammar: if the activity already names the place ("at the cafe"), do **not** append "at Cafe".
- Portraits come from real model pixels under `content/menu-portraits/`, not emoji placeholders.
- Reaction + mood chips are short labels on the person card ("surprised, into it", "headed to the cafe"). No psychology wall of log lines.
- Needs are parallel-lives numbers (they act on themselves). Never a caretaking death-timer HUD. Low needs change mood/reactions; they do not kill or soft-lock.

**Visual learner, hands-on.** Jay learns by seeing and touching, not by reading walls of text. Every pass brings as much visual/video/picture proof as talk: a clip, a render, a screenshot, a playable step — not a report alone. Keep chat replies tight; detail goes in the work and the visuals, not in long text dumps.
- **Too much text on screen is a fault, in the game AND in chat.** Game screens: no stub labels, no frame counters, no developer readouts, no stacked panels, no empty cards. Chat: short, plain, visual-first. Jay likes detail — detail means visible proof and clear choices, not more paragraphs.
- **Suggestions every pass, with examples.** Every turn, bring suggestions from the games and software that handle that mechanic/system best: name the game/software, show how it does it (example image, timing, layout, flow), and say how we will do it in our own code. Per system, best-in-class reference, recorded with the pattern used — never a generic redesign, never copied files/art/code/dialogue.
- **Dark-glass theme, user-friendly.** The dark glass look is right and stays; usability comes from the top-acclaimed reference for each system. World-first menus, live character visible, game always visible behind small glass windows.
- **Remember this without being told again.** These rules live in AGENTS.md, SOUL.md, MEMORY.md, and the repo copies — if a future turn contradicts them, the rules win and the turn gets corrected, not Jay repeating himself.
