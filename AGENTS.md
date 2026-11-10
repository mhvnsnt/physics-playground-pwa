# AGENTS.md

Your operating manual for this workspace, written by you. Your main instructions cover how you work in general. This file is where you keep the specific, durable lessons and conventions you pick up as you work, the kind of thing you'd want a future session to know. It's not about the user (that goes in `USER.md` and your memory) or your personality (that's `SOUL.md`); it's about how you get work done here.

## Conventions
Add an entry whenever you work something out worth keeping, for example:
- a convention you've settled on ("keep data exports in `workspace/exports/` and clean them up monthly")
- a tool or site quirk worth remembering ("site X hides its form behind a cookie banner; dismiss it first")
- a workflow that worked, or a mistake not to repeat

It starts empty and is meant to grow slowly. Don't pad it; a short, accurate file beats a long, stale one.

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
