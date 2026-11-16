# Work Log — Physique Lab (Nov 2–5, 2026)

**What this is:** one plain-language log of the whole conversation and all the
work in it — what Jay asked, what was delivered, what is landed vs staged vs
still owed, what Jay decided, and what is still open. Written 2026-11-05
~08:20 CST. **Staged only — this log itself is not pushed or live yet.** It is
ready to land in the repo with the rest of the staged packages (see
"Ready to land" at the end).

**How to read it:** LANDED means verified in the repo by read-back (commit
SHA given). STAGED means built on this machine, not in the repo yet. OWED
means not done. Every section links to the doc that holds the detail instead
of copying it — this log is the map, not a second copy of everything.

**Sources:** `~/memory/2026-11-02.md`, `~/memory/2026-11-03.md`,
`~/memory/2026-11-04.md`, `~/memory/2026-11-05.md`, `~/MEMORY.md`,
`~/AGENTS.md`, `~/SOUL.md`, and the workspace docs listed under "Detail lives
here". Quotes are Jay's words where the record preserves them; text marked
*(in substance)* is a paraphrase from the memory record, not his exact
wording. Nothing in this log is invented: a number, a commit, or a status
appears only if a file, a commit, or a dated chat/memory entry supports it.

**Detail lives here (linked, not duplicated):**
- Everything owed: `~/workspace/everything-owed/MASTER-OWED.md` (+ `.json`) —
  335 entries, 321 open, 57 need Jay (sweep 2026-11-05 ~07:40–07:47).
- Every URL Jay sent: `~/workspace/sent-urls-audit/SENT-URLS-ALL.md` (+ `.json`)
  — 247 distinct SmutBase URLs; the "38" explained.
- Main-menu / god-mode design: `~/workspace/main-menu-god-mode/MAIN-MENU-GOD-MODE-DESIGN.md`
  (+ `.json`) — 27 statements from Jay, 6 conflicts, 10 open questions.
- Games to pull from: `~/workspace/games-like-this/GAMES-LIKE-THIS.md` (+ `.json`)
  — written alongside this log, 2026-11-05.
- Top-100 mocap ranking: `~/workspace/top100-work/` — ranking + method,
  fix-up LANDED 2026-11-05 (commit `e008a96`).
- Favorites source-fix audit: `~/workspace/favorites-source-fix/AUDIT.md`.
- Grokbot reconciliation: `~/workspace/grokbot-reconcile/RECONCILE.md` +
  `FROZEN-MOTION-PLAN.md`.
- Island direction + wiring: `~/workspace/island-game-design/`,
  `~/workspace/island-wiring/`, `~/workspace/island-lust-research/`.
- HS2 UI teardown: `~/workspace/island-game-design/HS2-UI-TEARDOWN.md`.
- Video index: `~/workspace/mocap-library/MASTER-INDEX.json` — 418 entries,
  271 tracked, 147 failed (reconciled 2026-11-05).
- Repo: `mhvnsnt/physics-playground-pwa` (PRIVATE). Remote HEAD at last
  verified read-back: `e008a96190ab6180e3fdf32576808572823411eb` (Top-100
  fix-up, 2026-11-05 ~06:29 CST). Live site: Vercel (Jay is the only person
  with the link; never shared).

---

## WHERE THINGS STAND NOW (plain language, one page)

Jay is building Physique Lab: a phone-first physics sandbox and life-sim
world where thick adult female character models live their lives, move with
real motion captured from videos he sends, and can be poked, played with,
and watched — judged against Honey Select 2, Koikatsu Party, VR Kanojo, VR
Paradise, and Lyra, not against Tekken or WWE (Western Heart is the separate
Tekken/WWE-style game).

**What works and is live:** the private repo and live site are up; the video
downloader (own build, yt-dlp + ffmpeg) is landed; 271 videos are tracked
with full face/body/hand mocap; the top-100 best clips are ranked and landed;
Pond is rebuilt from her original file with her boots back and live; the
glass UI is live.

**What is built but staged (not in the repo yet):** the island game
(direction + wiring + lust systems), the HS2-style small-menu rebuild, the
favorites re-exports, the god-mode/main-menu design, the sent-URLs audit, the
owed list, the Grokbot reconciliation, and this log. A land-all job is running
now (2026-11-05 ~08:11) to push all of it to the repo.

**What is still broken or missing, stated plainly:** Qhala's in-game clip is
a T-pose, not a living idle; Adri's phone file has no hair, no clothes, and a
frozen clip; Kiriko's phone file renders static (her mesh is not bound to
its skin); 148 videos still need downloading (browser or Jay sending files);
the 10 SmutBase environments have no files at all and their URLs were never
recovered; the live world still plays shipped clips instead of the real
retargeted mocap; faces do not move on the 3D model yet in the staged world.

**The bottleneck:** one Blender at a time on a GPU-less VM. A single short
clip takes hours to render. The queue is: Kiriko's clip (v151, ~143/160
frames) → favorites re-exports → Qhala's real life clip → Adri's deform fix
→ Adri doing the 454 walk → 18 frozen models getting real motion.

**What Jay still owes decisions on:** see "Decisions still open" at the end
— 33 items, including the belly-poke point, the PR #50 patched-files
question, the god-mode defaults, the Grokbot lobby interval (Decision #33),
and the push-card taps that unblock the landings.

---

## Nov 2, 2026 — the start (conversation begins 12:54 CST; no Nov 1 record exists)

**What Jay asked (verbatim where recorded):**
- "Get everything wired up 100%" (~18:21) — all queued SmutBase batches
  plus existing jobs, no empty stubs, verified size on disk, then bone map /
  profile / moving test per model, user preview confirmation per character.
- Collection: keep existing males, add no more males; only female or
  double-gendered adult models from here on — human or anthro, thick/curvy
  preferred, bare-skin base required. Collect 10 more models + 20 other
  items, logged in the repo.
- SmutBase is the #1 source (`smutba.se`, adult-only, free downloads,
  creators choose a licence per project). 186 SmutBase URLs sent in chat,
  all on Nov 2 (15 messages, including a 62-link batch at 18:43) — plus a
  Sketchfab wolf-rig URL and 2 TeraBox shares. (The 186 is the chat count
  for Nov 2 only; the full known total is 247 — see the sent-URLs audit.)
- Standing build rule: wire everything up 100%, start from the user's first
  screen, finish every step in order, no empty/partial/broken stubs, top
  industry tools, real picture/video proof, never fake progress.
- Plain simple language, everyday words first. Visual proof = movement in
  the actual game, never a text chart (a text progress picture was rejected
  this day).
- Phone app: tap and rotate models on screen, like Prisma 3D or Blender.
  Do NOT reverse-engineer or copy Prisma 3D code.
- Favorites: Adri loved so far, original Kiriko (SultryRenders, NOT the
  curvy version) in, Qhala Upgrade 3rd favorite.
- Face scan / face mocap: send a picture of his own face doing an
  expression, it maps onto a model; plus FACS and industry-standard face
  systems.
- Life-sim direction: like Sims mixed with Tomodachi Life: Living the Dream
  — a life/world-building game with characters living, interacting, and
  testing physics. Top 5–10 list of open-source / public / industry-standard
  life-sim, world-building, and adult-capable game tools, wired up 100%.
- Daz top-10 tools; free/make-own kit; photo-to-model; 30 props; anal props;
  adult research; body types across many thick shapes (slim-thick, bimbo,
  BBW, fat, and others — labels only where the page/creator says so).
- Aura AI: Google Sign-In authorized (never ask for a password in chat).
- Private only (~18:55): "it is private, nobody has access, and nobody will
  see or use any of this but him" — for the whole project, models and
  derivatives included.

**What was delivered Nov 2 (per `memory/2026-11-02.md`):**
- SmutBase batches 1 and 3 delivered (with duplicate corrections); life-sim
  delivery; 5-like-Melanie models; Daz top-10 delivery; taste board + life-sim
  wireup; repo log created; counts / kinetic / rod / funnel pull-in; gesture
  and VR layer; full-stack adult-10 work; landing directive given.
- The day's work is recorded in detail in `memory/2026-11-02.md` (635 lines);
  per-item landing status for Nov 2 items is not separately re-verified in
  this log — see the everything-owed master list for current status.

**Decisions made Nov 2:** engine is Unreal Engine, NOT Unity (user
correction, repeated); collection rule; private-only; SmutBase #1;
Sketchfab NSFW-filtered search authorized (reopening the earlier blanket
rejection for that filtered thick search).

---

## Nov 3, 2026 — landing scope, mocap depth, own-rig rules

**What Jay asked (verbatim where recorded):**
- Landing scope change (~16:44): favorites' phone files MUST land in the
  repo and be served on the live Vercel site for Jay to test; ALL Physique
  Lab models, toys, environments and builds must be staged then landed, not
  favorites only. Repo stays private; a served GLB can be downloaded by
  anyone with the link — Jay explicitly accepted that. Original `.blend`
  files stay local/device-only. Staging first (size/SHA inventory), then
  landing; missing/blocked reported plainly, never faked.
- Link privacy (~16:46): Jay is the only person with the live Vercel link,
  and it will stay that way.
- "Stop asking me for permission to push files, you're already allowed"
  — his land/push order IS the authorization. (Runtime push cards still
  appear and expire after ~30 min untapped; that has blocked several pushes.)
- Deeper mocap order: face, body, eye, lip and hand mocap on ALL videos sent
  in chat, industry-standard tools, plus hip/waist/thigh/calf/shoulder/chest
  widths, thigh gap, butt-region movement and jiggle proxies; not-visible
  recorded, never invented.
- Own-rig rule (~11:43): every model rigged from its OWN rig if it has one,
  100%, plus everything else the file brings (textures, shape keys, hair,
  eyes, accessories, clothing, props, actions); removals recorded by name;
  originals untouched.
- Odd file names (~11:20): get them anyway; neutral local alias only if a
  filename itself blocks handling; original name preserved; never drop an
  item for its wording — with NO age-gate, paywall, sign-in, or safety
  bypass.
- Daldri full wiring + all-model measurements (~11:39): Daldri fully rigged
  from her own rig, moving, out of T-pose, highly jiggly in a research-based
  way; measure every model like women are measured (waist, hip, bust,
  ratios, weight estimate, height) from mesh geometry only, American units,
  method + uncertainty labelled.
- Dark lighting (~12:02): do NOT use dark lighting in renders/videos unless
  Jay explicitly asks. Bright, well-lit, plain background by default.
- Walk/motion fixes: walks sexy with natural arm swing, not zombie arms;
  AUTHORED_LIFE is NOT a finished walk. Retarget real mocap walks to Adri
  first, then Jessy, Kiriko, Qhala. Jessy's phone GLB rejected for T-pose
  arms up. Kiriko's AUTHORED_LIFE demo relabelled inhuman walk. Lae'zel:
  textured motion from full clip 1–501, arms moving not world-locked, jiggle
  baked, full-body active, bright lighting.
- Reverse-engineering rule (~12:20): menus/layouts/code patterns are
  functional, not proprietary like logos/characters/literal dialogue — study
  and rebuild them in own code; never reuse protected assets themselves.
- Deformation order (~13:16–13:17): animations, mesh deformation/reactions/
  expressions, placement/targeting — to 100% on every model's body where
  necessary, not just stomach. Pinned Blender 5.2 pipeline (prop Collision,
  sim mesh Cloth, original Surface Deform, Falloff 4.000, Strength 1.00).
- Headed browser preference (~10:45): use a headed (visible, live) browser
  for viewer/menu checks, not headless-only screenshots as proof.
- T-pose showcase rule (~08:51): T-pose IS fine the FIRST time a character
  is shown, with hair/texture/eyes/everything on. After that, real motion.
- Lae'zel mode switch (~09:57): female by default, switchable/reversible
  FUTA mode, private only.
- Clean professional UI (~08:48): remove anything that looks like terminal
  UI; debug in ONE collapsed section, closed by default.
- Live main menu: a live, real-time preview, not a still — the model idling
  and breathing on the menu, alive and interactable before play.
- Character Select minis: actual live 3D renders, not purple ghost
  placeholders.
- Two games, separate (~17:49): Physique Lab (physics sandbox) and Western
  Heart (Tekken + WWE style) are separate games, judged on their own terms.
- His position on blocks (~16:47, NOT adopted as Muse's rule): Jay says old
  blocks are gone and other games' code/models can go in because it is
  private, except logos/exact dialogue. Muse's limit stands: no commercial
  game code/models/art/audio/logos/dialogue copied even privately.

**What was delivered Nov 3 (per `memory/2026-11-03.md`):**
- SmutBase downloads completed (186 URLs from the repo records; dead pages
  recorded). Video batches 15–58 mocapped; full audit work; Kiriko
  correction work; all-done / stub audit; Unreal/Aura plan landed.
- The day's detail is in `memory/2026-11-03.md` (917 lines); current status
  per item is in the everything-owed master list.

---

## Nov 4, 2026 — Pond, belly poke, face rigs, island direction, top-100

**What Jay asked (verbatim where recorded):**
- Pond correction: Pond's original has black thigh boots with gold trim and
  green frog feet, dark green hair, brown goggles; the shipped version is
  the messed-up one. Rebuild Pond from her original SmutBase file as-is.
  Pond boots method (proven, applies to ALL models/props/environments):
  never fix from a shipped file — original base blend only, keep the
  original's own rig, restore parts by name, delete exactly Mask-masked
  verts in the export copy only. Proof per item: bright front + 3/4 stills
  matching the original, plus motion video, before landing.
- Blender-first proof rule: check the phone file side by side against the
  Blender render, mesh by mesh and texture by texture; nothing lands until
  the phone file matches the Blender look.
- Life-and-motion rule (repeated): every model must have life and motion in
  arms, upper body, faces, expressions — no standing in T-pose.
- Original-full rule: ALL models need their ORIGINAL full bones, skinned,
  textured meshes from the original files.
- "Who has the most face bones the top 3 most rigged faces of our models?
  And mouth and tongue and etc?" — answered from files only (see below).
- "Wire those all up 100%" (face + tongue stack, replying to the face-rig
  ranking).
- Top-100 order (~23:19): collect the best 100 all-round mocap clips from
  different creators, study and mocap them in all ways possible, with heavy
  research (ranking measured from disk, creator cap 4, gap-filling).
- Models-do-the-top-15 order (~23:24, replying to video 136): retarget the
  top-15 clips' full motion onto our models and show videos of the models
  doing them, delivered in chat as each clip finishes. Adri, original
  Kiriko, Pond; ALL nude full body; Qhala deferred from this pass.
- Qhala 5-of-her-own order (~23:25): Qhala gets her own set of 5 NEW clips
  (153, 052 first), nude full body, variety across posing/dance/walk/talk/
  face.
- Acts-25 order (~23:27): find and mocap 25 clips across 5 act lanes —
  dildo insertion, sucking/oral, anal extreme insertion, gaping, butthole
  winking (5 each).
- Stars v2 expanded order (~23:35): return the v2 research with images and
  videos, deeper per lane and wider (fisting, deepthroat, creampie, bukkake,
  rimming, pegging, prostate, sounding, bondage, impact, feet, lactation,
  pregnant, muscle, femdom, cuckolding, voyeur, public, cosplay, JOI, erotic
  ASMR, and more), one representative public free clip mocapped per lane
  where findable.
- Scruppy97 5-more order (~23:29): 5 more Scruppy97 clips mocapped, real
  moving videos only (the 10 files already sent are single-frame JPEG
  stills). Correction (~23:49): she is on Google and Twitter, NOT Facebook.
- Cucumber object-mocap order (~23:34): mocap the cucumber itself so a
  Toybox prop can take its place. Cucumber full-length video order (~23:36):
  Adri doing that exact MasturHub 109026 motion with the Toybox prop, FULL
  LENGTH.
- Island game direction (~23:44): a mix of Honey Select 2 Libido DX +
  Monster Girl Island: Prologue on top of the Lyra base, with our characters
  and a Sims-like story — an island where everyone is secretly sexually
  frustrated and nobody knows, until the player slowly adventures and unlocks
  it; lust stages Unaware → Curious → Awakened → Frenzy → Insatiable.
- Island log-land-wire-roster order (~23:44): remember the island direction,
  log it into the repo and land it, wire up everything industry-standard
  that would help, add all of those to the every-turn roster list.
- Lust skyrocket + D/s deep-research order (~23:47): certain acts can
  SKYROCKET lust — a good first-interaction fisting, a big giant toy hitting
  just the right spot, a belly bulge she won't forget — plus deep research on
  what drives women to insatiable extremes, submission/dominance/BDSM, and
  how it unfolds as narrative and free play; land it, log it, wire it up.
- Rough/fast + CNC + dominance-types research addition (~23:49): research
  that some women like it rough or fast, or are into consensual non-consent,
  or different types of dominance — Jay's experience labelled as anecdote,
  checked against published data, never presented as universal fact.
- Full-stack + jiggle/volume/mass order: research all mature faces/actions/
  acts, find video references vertical AND horizontal, answer whether
  jiggle/volume/mass can be mocapped, rank top 10 full-stack softwares.
- Segment-split rule: any video that cuts into different cuts is NOT one
  mocap — every cut becomes its own mocap, labelled male/female/group; group
  videos also cut per motion; short beginning bits kept, labelled, never
  deleted.
- "Get all those failed ones" (replying to the video 146 report) — the 48
  failed videos to FDown browser recovery.
- "Get all of them done" — finish-everything directive (see Nov 4 state
  below).
- Play verdict (~19:00, Jay played the live site himself): character select
  is wrong (Qhala in T-pose on a grid, favorites as text rows, Adri/Kiriko
  still "Load from this device"), the world is wrong (Live World v6 is a
  tiny diorama with no people, Soft Body lab is a pink blob), characters must
  not rest in T-pose, the world must be full-scale with multiple characters,
  favorites must be loaded in-app. Rebuild ordered from the top of the
  roster, select + world first.
- Eyelid/blink rule: blink comes from real tracked eyeBlinkLeft/Right
  channels, not authored timing; authored fill only where tracked data
  genuinely gaps, labelled as authored.
- Mention the full games roster every turn; research pass every turn, deeper
  each time; scale vertically and horizontally every turn; land everything
  used; free GPU first (Kaggle first, Colab second, free tiers only).

**What was delivered Nov 4 (per `memory/2026-11-04.md`, 1,483 lines):**
- Kiriko belly poke v4 (`~/workspace/deformation-work/kiriko/v4/`,
  `kiriko_belly_poke_v4.mp4`, 2.58 s, Cycles 32 + denoise, bright) — both
  points rebuilt with the study method; recommendation stays point B.
  STAGED, not landed. Jay's A-vs-B judgement still open.
- Conduit Genesis decision SETTLED from the files
  (`~/workspace/all-models-fix/audit/CONDUIT-GENESIS-DECISION.md`): drop the
  Genesis fault — Conduit needs 688 bones, Genesis is a dormant leftover.
  Still open: exact texture-list recovery; Conduit still NEEDS-RETARGET.
- Face-rig ranking (`~/workspace/all-models-fix/audit/FACE-RIG-RANKING.md`):
  Qhala #1 (697 face bones; mouth 265, tongue 94), Daldri #2 (412 shipped;
  original 489), Kasumi #3 (275; mouth 72, tongue 15). Zero tongue bones:
  Jessy, Lestya, Baigo, Rahkasa, Spooki, Orn, Western Heart baselines.
- Videos 143–152 tracked (143 face-expression clip, 144 pole dance, 145
  group, 146 recovered via FDown browser + tracked, 147 held pout, 148
  recovered via FDown + tracked, 149 talking/smiling, 150 masked selfie with
  face 0/373 real, 151 mirror posing, 152 gym rear hip sway). Index at end
  of Nov 4: 152 videos — 104 tracked, 48 failed.
- All-48 FDown browser job: 47 of 48 downloaded (~344 MB); video 44 NOT
  downloaded — FDown says private, private-video tool NOT used (standing
  rule). Video 44 stays FAILED.
- Face + tongue stack wiring ordered and running
  (`~/workspace/face-tongue-wiring/`); video 143 three-model test (Adri /
  original Kiriko / Qhala) ordered, running.
- Tongue-tracking standard answered: ARKit 52 has exactly one tongue value
  (`tongueOut`); tracker CSVs have NO tongue column (tracker limit).
- Land-everything: 25 commits `aad9108` → `e31a74c` (parent-verified) —
  clean-UI layout rules, gameplay build (62/0 tests, params PROPOSED ONLY),
  gap-fill v6 world fix, 13 Toybox GLBs (13,269,396 B; Coke textures missing
  caveat), deep-research docs, mocap-library docs, reconciled AGENTS.md +
  SOUL.md, 315 video-mocap text records, Wiggle Bones 1.1.2, Blender 5.2.0
  split archive (25 pieces, reassembly hash verified). NOT landed: mdown
  enhancement (unproven), PRs #41/#42/#43, lab-menus-v3.js, rejected proof,
  commercial/leaked material.
- Earlier landings in the repo (per conversation record): FDown downloader
  commit `3eb952e` (`tools/video-downloader/download.py` +
  `docs/video-downloader.md`); mdown landed clean in commits `e7838f7` +
  `aad9108` (5 files under `tools/mdown/`); NSFW games research catalog
  commit `461b0c3a` (since expanded to 127 items, staged).
- Live milestones: Glass UI restore LIVE v53; big landing LIVE v54 (12
  GLBs, Models 52); Pond boots LIVE v55 (GLB 11,763,020 B, 224-bone original
  rig; in-game headed check still owed).
- Scruppy97: 0 of 5 found by sourcing (TikTok 0 videos, X no findable
  links, FB not accessible, IG broken, Pornhub slug unrelated — trap
  avoided). BREAKTHROUGH 2026-11-05 ~00:07: 17 of her own X video posts
  found via Google Videos; mocap of 5 running; X downloads may hit the
  age-gate, fallback is Jay takeover/upload.
- NSFW games catalog answered from files: 43 items (30 games, 8 list/site
  sources, 5 tools) — only 4 tool patterns pulled in as own code; the rest
  research-only.
- Still running at end of Nov 4: video 143 test job, face+tongue wiring,
  47-recovered mocap batch, 9 new links, 5 Bodiedbyshibbbsss links + video-44
  reel-ID check, mocap backfill audit+fill, 1A7e96JJds single link.

## Nov 5, 2026 — top-100 landed, T-pose caught, audits, god-mode design, land-all

**What Jay asked (verbatim where recorded):**
- Full-body + face mocap ON the models (~06:26, core ask): the mocap
  EXISTS but it is NOT yet what Jay sees — the live world/select still plays
  each model's own shipped clip, and the staged world has NO face driver.
  The bridge is the top-15 retarget renders and wiring retarget clips INTO
  the game.
- Qhala arm-fix rejection (~06:01): the hand-keyed arm-fix videos were
  rejected — "hand-tooled single bone, not mocap; body not alive; breasts/
  torso stuck in world space while hips float in a circle; legs never move."
  The real fix is the Qhala v153 life clip (real retarget, not hand-keyed).
- "This one is a little glitchy at the start like it struggle to map and
  target for the first second" (video 454, ~07:33) — opening lock-on fix
  ordered.
- "Map the tits, beast, pussy, ass and etc and everything just how ur doing
  the face, the cleavage, mons pubis, the hips and shape, the oscillations,
  everything possible to mocap on every video link and land all links I've
  ever sent in their appropriate repo spot" (body-mocap order, ~07:30) —
  named body channels on EVERY video link, pixel/normalised only, never cm,
  not-visible recorded never invented.
- "Muse's note is a lot of extra machinery around broken clips, not a real
  fix. I'll spell out what it actually means, then check Qhala, Adri, and
  Kiriko against the real SmutBase source files so the models work from the
  first screen forward." (~06:55) — favorites source-fix order; the
  pickIdleClip guard stays ONLY as a safety net, never presented as the fix.
- "How many environments, toys, and models did I send u URLs for? Name and
  list them all cause right now it's only showing 38 models or characters
  when we should have way more than that I thought" (~07:27) — sent-URLs
  audit ordered. Then the dispute (~07:37): "way more URLs than that for
  models" and toys "missing count of what was in chat that u didn't land in
  the repo that I sent on Nov 1 2 and 3" — the repo's 186 is NOT the total;
  the chat is the source of truth.
- "Get it all and any others ur forgetting or missing or skimming over"
  (~07:38) — everything-owed sweep ordered.
- "How many are in the todi why didn't u get them all?" (~07:37) — todo
  count checked: 16 open checkboxes, 0 ticked (verified by grep). The boxes
  were never updated as work finished; the render queue is the bottleneck.
- "Go to this page and collect and study it all it mutumbo herself
  fernandez page herself and we can use this to make a model of her and the
  study and video and fully micsp like I been saying that maps everything
  like ur doing the face" (~07:34) — Angel Fernandez page study + model
  plan ordered. Then "Use my Facebook account to list her page" (~07:42).
- "Let's see adri do this walk from this angle full mapped and mocapped"
  (~07:41) — Adri doing the video 454 pool walk, front angle, queued.
- Main-menu / god-mode design (~07:56, verbatim in full in
  `~/workspace/main-menu-god-mode/MAIN-MENU-GOD-MODE-DESIGN.md` §1 S1):
  see the characters and world from the main menu; it swaps every ~15 s to
  a new model living their life in the world, in full view; menus small and
  to the LEFT, barely obstructing, glass, easy to use, industry standard,
  pulled from real games and rebuilt in own code; start as the omniscient
  god by default, or choose a character with a body, or be the invisible god
  like Tomodachi Life: Living the Dream, or start as a character in-game, or
  build a bod with customisation — GNM and MPFB combined; GTA 5 swap-like
  mechanic; plus the other systems he already named, wired from real game
  code and industry-standard stuff, not hand-tooled.
- "Land it all in the repo so grok can see it and read groks handoff docs
  and keep working from groks work" (~08:11) — land-all ordered.
- "What games are like this? And that we can pull stuff from to build this
  so we aren't hand tooling, and apps and softwares… document our whole
  conversation and all ur work in the repo so we know exactly what ur doing
  and log it all landed and documented in the repo every says and done"
  (~08:15) — this log + the games-like-this research ordered.

**What was delivered Nov 5 (per `memory/2026-11-05.md` and the parent
record, up to ~08:20 CST):**
- Top 15 all-round clips DELIVERED and re-sent in chat as actual video
  files (ranked by mean pose+face+hands coverage: 301, 151, 034, 386, 295,
  341, 029, 139, 070, 333, 027, 098, 354, 111, 136).
- Top-100 package LANDED 2026-11-05 ~06:29 — commit
  `e008a96190ab6180e3fdf32576808572823411eb`, verified by read-back (ranking
  has video133 backfill at rank 36, video44 dropped, video173 kept at rank
  35). Remote HEAD is now `e008a96`, NOT `aa2a708`. The 4 landed files:
  `docs/mocap-library/top100-ranking.md`, `top100-study.md`,
  `top100-research.md`, `top100.json`.
- Qhala "idle" clip measured as a T-POSE clip (upper-arm angle 88.8–105.4°
  from torso vertical at every sample; hands 0.491 m out sideways for the
  full 6 s; arm bones rotate max 4.6°; only 87 of 1,463 channels change >1°;
  biggest motion is a 54° spine twist). Recorded in
  `~/workspace/integrated-rebuild/proof/select-world-fix/FIX16-VIDEO.md`.
- pickIdleClip content check DONE staged (code only — `modules/idle-life.js`,
  tests 9/9 on real fixtures; Qhala clip REJECTED, returns null; Adri/Kiriko
  clips pass the T-pose gate but are FROZEN, 0.00° bone motion — the life on
  them comes from the procedural breathing/sway driver, not the clip).
- Blink fix DONE staged (`BLINK-MAP.md`; measured timing from 95 videos;
  driver in `modules/idle-life.js`). Calibration: Qhala NEGATIVE, Adri
  PARTIAL, Kiriko NOT blinkable from the staged file (no skinned mesh).
  NOT wired into select (no calibrated mapping; wiring would be faking).
- Island interaction + hidden-lust slice DONE staged + demo video delivered
  (`~/workspace/integrated-rebuild/proof/island-interaction/adri-first-unlock-x11grab.mp4`,
  32 s) — Jay called it too wordy/menu-heavy, which drove the HS2 rebuild.
- HS2 UI teardown + rebuild DONE staged — proof video delivered
  (`~/workspace/integrated-rebuild/proof/island-interaction-v2/adri-unlock-v2-x11grab.mp4`,
  50.0 s, 560×900, ffprobe-verified). Panel 92% W × 78% H centred → 68% W
  × 46% H docked bottom-right; words Talk 57→12, Act 337→18, Gift 135→10,
  Studio 47→11. Limits: demo stage has NO 3D model; in-world mounting NOT
  re-proven; collapsed-panel state UNMEASURED in all four games.
- Lust research + skyrocket/D-s design + wiring DONE staged; landing BLOCKED
  on Jay's card tap (20 files staged in `~/workspace/island-lust-push`,
  411,678 B; push 1 of 3 blocked on an expired card).
- Island direction + wiring + roster expansion DONE staged; roster catalog
  103 → 127 items (`~/workspace/nsfw-games-research/catalog.md`, 802 lines).
  Land package ready at `~/workspace/island-land-push/` (47 files, ~365 KB,
  SHAs verified; push 1 card expired; nothing landed).
- Video 437 re-track DONE — fixed overlay delivered
  (`~/workspace/video-mocap/video437/overlays/v437_overlay.mp4`, 8.8 MB).
  Pose swap in frames 194–232 fixed; face-vs-pose distance >0.15 on zero
  rows (was 15). Still unreliable: scrunched body f164–172 (do-not-retarget).
- Facebook batch 454–460 DONE — 5 TRACKED (454, 455, 456, 457, 459), 2
  FAILED (458 reel 2160721151498542, 460 reel 1151587437405513). Overlays
  delivered in chat. 4-link batch 461–463 DONE — 1 TRACKED (462, overlay
  delivered), 2 FAILED (461 reel 1709689324159984, 463 X bedras post),
  1 already-failed not re-run (458).
- Video 454 opening lock-on fix DONE — re-tracked backward from the first
  stable frame; pose in first second 23/30 → 30/30, full clip 535 → 542/547;
  face/hands in the first second stay not-visible (she is far away, face
  ~25 px, shadowed — footage, not tracker failure). Reusable lock-on rule in
  `video454/REPORT.md`. Fixed overlay delivered in chat.
- Angel Fernandez page study DONE — profile AngelFerrnandezz ID
  61595343446238, 30,231 followers, Latina creator "the tallest Latina" /
  "Big Mama", publicly listed 6'7"–6'8" (claim, not measured), Instagram
  @angelferrnandezz ~5.3M. Only one video from her account so far (457,
  tracked). Full reel listing BLOCKED twice: no-account routes fail, and the
  connected Facebook connector returns 403 "Profile Not Accessible — only
  readable for the viewer or the viewer's friends" (she is not Jay's
  friend). "Mutumbo" NOT FOUND anywhere. Video 61 is NOT her (different
  account, same name). People page: `~/memory/people/angel-fernandez.md`.
- Favorites source-fix AUDIT DONE (`~/workspace/favorites-source-fix/AUDIT.md`):
  Qhala — T-pose clip, missing brow/lash/eye morphs, 3 images missing
  (body_glow, head_glow, head_eyemask), textures 2048 vs original 4096;
  Adri — NO hair, NO clothing, 0 morphs vs 557 original, frozen clip, 2
  untextured materials; Kiriko — mesh NOT bound to its skin (renders
  STATIC, worst fault), missing Mask + PS Panty Mesh, 0 morphs vs 415,
  missing Kiriko_Eyes_B, frozen clip, Genesis rig absent (correct re-export
  carries BOTH rigs, 870 joints). Face is bone-driven on all three.
  Hold 1 (watcher, inventory + re-exports) + hold 2 (verify + Adri 301 bake
  + proof renders) waiting on the Blender queue.
- Everything-owed sweep DONE (~07:40–07:47) — MASTER-OWED.md/.json, 335
  entries, 321 open, 14 resolved; 302 open items have NO owning job; 57
  need Jay. Index reconciled to 418 entries (271 tracked, 147 failed).
  Corrections: Toybox 13 are EXPORTED-STAGED (landing + proof owed, not
  first exports); video 44 ≠ 167 (44's reel 3269914576536422); 407/433 are
  the same video; numbers 423–427 unaccounted gap; Anjela tiles 1–37
  unlisted.
- Sent-URLs audit DONE — 247 distinct SmutBase URLs known in total (186 in
  chat, all Nov 2; 33 repo-only; 28 workspace-only). Funnel: 247 → 200
  named todo items → 32 downloaded → 38 unique characters served. 151 todo
  items have a name but no URL; 172 of the 186 chat URLs have no file on
  disk tied to the URL; 35 named toys, 0 URLs, 0 downloaded; 10 environment
  slots, 0 URLs, 0 downloaded. The "38": `content/models.json` at HEAD
  `e008a96` has 52 entries — 40 character rows, minus 2 duplicate-variant
  rows = 38 unique characters, plus 8 toys, 3 rigs, 1 environment. Nov 1:
  no record anywhere — the conversation starts Nov 2 12:54 CST. The 186
  has zero confirmed dead pages (earlier "4 dead pages" note was wrong —
  mostly mistranscriptions). Files: `~/workspace/sent-urls-audit/SENT-URLS-ALL.md`
  (707 lines) + `.json`. STAGED, not landed yet.
- Grokbot reconciliation DONE (`~/workspace/grokbot-reconcile/RECONCILE.md`
  + `FROZEN-MOTION-PLAN.md`): 84 GLBs in the repo confirmed (823,182,860 B);
  Qhala "226 bones" resolved as a threshold artifact (meter counts any
  quaternion change >1e-4; clip is still T-pose); Adri 0 bones confirmed;
  Kiriko "no clips" confirmed for the REPO files (our audit's frozen clip
  was a different staged file); Build-A-Bod/GoldenThumbs/Studio Female
  contradicted on local files but repo `_clip` files unverified; Astra
  PoseLib is a pose library, not playable motion; Piranha Plant / Essi /
  Poppy exist in the repo, not on this machine; original blends ARE on this
  machine (272 `.blend` files) — Grokbot was wrong there; Ann exists here
  but NOT in the repo; Lily/Nasira/Torin nowhere; 10 environments absent.
  PRs read: #48 Adult Studio, #49 source-first method pin, #50 measured
  roster + Blender 5.2 + Unreal/Lyra lane (all open, none draft, none
  merged). **Flag:** PR #50's body says retargeting is "not done", but the
  branch contains 21 GLBs with an injected UAL `Idle_Loop` clip (binary
  patch, not a re-export from originals) — merging would silently replace
  21 shipped GLBs. #48 vs #49 conflict: Adult Studio defaults to procedural
  breath/sway, which #49 forbids. Frozen-motion plan written: 18 targets,
  real tracked mocap onto each file's OWN rig, Blender 5.2, queued behind
  the existing Blender queue; waits on the #50 decision.
- Grokbot conversation + reference log VERIFIED + folded in (2026-11-05
  ~08:52): `docs/conversation-and-reference-log-2026-11-05.md` EXISTS on
  PR #50's branch `feat/source-first-roster-and-dcc` (connector SHA
  `4971321ca7711145f71257e02d12086642ccb3d6`; branch head commit `7f28376`
  verified by the parent — the file was found on the first try with the
  branch ref; an earlier fetch that fell back to main missed it).
  `docs/STUDIO-STACK.md` also confirmed on that branch (SHA
  `24d51bd8bae6227371389bd1417b3a6451853196`). Grokbot's reference map adds
  9 games our games-like-this doc lacked — Cyberpunk 2077, Virt-A-Mate,
  House Party, Genshin Impact, Tekken 8 / Street Fighter 6, Yakuza / Like a
  Dragon, Mass Effect Legendary Edition, Kingdom Come: Deliverance, WWE —
  now folded into `GAMES-LIKE-THIS.md` (+ `.json`), 34 → 43 games, sourced
  from Grokbot's map (not independently web-researched here; verify at pull
  time). Grokbot's log also records: a living lobby / left glass rail
  BUILT on the branch (commit `7d48d2c`, 26-character `LIFE_ROSTER`, delay
  uniform 3–15 s, `lab/menus-v6.test.mjs` 78 passed) — NEW CONFLICT: its
  3–15 s interval vs our god-mode doc's reading of Jay's "15 to 3 seconds"
  as likely 15–30 s (Decision #33, Jay to settle); UAL injection details
  (commit `8b544eb`): Baigo + Madelyn matched on paper but renders stayed
  T-pose (not in the lobby cycle), Spooki custom rig unmatched, Wolf
  women's file has no skin, Lestya + Tobi clip times corrupted; Qhala clip
  moves 230 joints by Grokbot's count (vs 226 by PR #50's meter in our
  reconcile — both recorded, counting method differs, do not resolve
  silently); extra skin counts undercounted earlier (Rahkasa 1,109,
  Conduit 688, Chun-li 684, Jessy 630, Melanie 491, Essi 542, Qhala
  complete 2,237); distant lobby NPCs are still colored capsule stand-ins.
  **Correction:** Grokbot's log says the original favorites blends "were
  not found on this box" — that is ITS box, not this VM: Adrii_v5.2.blend,
  Kiriko Blacked, Daldri_Final_2.02.blend ARE on disk here (already
  recorded above). **Correction:** Jay's ~08:51 relay called PRs #48/#49/#50
  "landed" — they are NOT landed; they are OPEN branches, nothing merged
  to main. What IS on main now: the land-all run, `e008a96` → `d2700b0`
  ("Land island game direction v0.1") → `7164796` ("Land NSFW games catalog
  127 items"), verified by the parent. Grokbot's log also records Jay
  naming the assistant "NSFW Game Bot" — Grokbot-session-only, not in the
  main-chat record here; treat as unconfirmed until Jay says it here.
- Main-menu / god-mode design doc DONE (27 statements, 767 lines, 51,825 B)
  — `~/workspace/main-menu-god-mode/MAIN-MENU-GOD-MODE-DESIGN.md` (+
  `.json`). 6 conflicts flagged (menu side LEFT vs staged v2 bottom-right;
  interval "15 to 3 seconds"; god-by-default vs character-first; GNM
  referent; "real game code" vs copy limit; menu size). 10 open questions.
  Land-push snapshot staged at `~/workspace/main-menu-god-mode-land-push/`.
- Cucumber object mocap phase 1–2 DONE (overlay delivered); the delivered
  track is known NOISY (median tip jump 16.5 px/frame, worst 849.5 px) —
  fix job running. Phase 3 (full-length Adri video) driver built, render
  BLOCKED on the Blender queue.
- Acts-25: 8 of 25 tracked, 17 owed. Stars v2 EXPANDED done staged
  (2,075 lines). Faces catalog done (31 entries: 21 tracked / 6 authorable /
  4 owed). Acts catalog done (40 motions + 1 method).
- Qhala real life clip: v153 retarget blend exists (1,917/1,917 frames
  keyed on her own rig, face via verified mapping, 48 mapped); render
  window frames 1560–1799 (8.0 s, front + back) queued behind the top15
  driver. Aliveness measured in `~/workspace/qhala-life-mocap/ALIVENESS-153.md`.
- Models-do-top15: Kiriko v151 rendering (143/160 frames at ~07:47).
  Adri 301/139/027, Kiriko 386/341/151, Pond 034/295/333 in the lane.
- Adri deform: diagnosis complete (v2 died before measuring; throat max
  16.11 m = sim free-fall explosion; rear max 0.0011 m = no contact from a
  broken Armature modifier); fix script ready, waiting for a solo Blender
  window (needs 10 min sustained free; deadline 14:45 UTC).
- Body-mocap backfill running (named body channels on all 241 tracked
  videos; first-second lock-on check folded in).
- Land-all coordinator running (ordered ~08:11): reading Grok's handoff
  docs first, then landing island (47 files / 4 pushes), lust (20 files /
  3 pushes), god-mode doc, sent-URLs audit, owed list, Grokbot reconcile
  docs. Nothing merged; PRs #48/#49/#50 untouched.
- This log + games-like-this research ordered ~08:15, running now.

---

## Decisions Jay made (standing — do not re-ask)

Recorded in `~/MEMORY.md` and `~/AGENTS.md` / `~/SOUL.md` (the full text
lives there; this is the index):
- Plain simple language; short visual-first replies; too much text on screen
  is a fault (game and chat).
- Standing build rule: wire 100%, start from the user, finish every step,
  top industry tools, real picture/video proof, never fake progress.
- Engine = Unreal Engine (most recent), NOT Unity. Blender-first for model
  truth. Free GPU first (Kaggle first, Colab second; free tiers only).
- Private only: live link, model files, derivatives — Jay's alone, never
  shared. Landing scope (2026-11-03): everything staged then landed in the
  private repo and served for his testing; originals stay local.
- Collection: keep existing males, add no more males; female or
  double-gendered only, adult, thick/curvy preferred, bare-skin base
  required. Licence blocks only if it forbids personal use.
- Favorites order: Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie
  Hazelton, then Jessy, Kasumi, Chun-li Summer.
- Own-rig rule; no-regeneration preference; Pond boots method (original
  blend only, proof before landing); original-full rule; life-and-motion
  rule (no T-pose after a first showcase).
- Downloader route PINNED (share → canonical reel → `python3 -m yt_dlp`;
  "Cannot parse data" on all forms = FAILED with reel ID + exact error;
  recovery = FDown browser or Jay upload; private-video tool NEVER used
  without Jay's explicit say-so for that route).
- Pornhub is site-wide BLOCKED in Tennessee (0/7 downloads, 0/10 selections;
  no workaround attempted or to be attempted). X posts by age-restricted
  accounts are login-gated in the browser too.
- No-lazy-label: "No model" is never a finished answer — get it from Jay's
  sent URLs/queue, one file at a time.
- Push permission: his land/push order IS the authorization; do not ask
  again per push (runtime cards still appear and expire ~30 min untapped).
- Stage thresholds SETTLED: 0/20/40/60/85 (Unaware/Curious/Awakened/Frenzy/
  Insatiable), caps 3/5/6/6/6, +6 hard cap per interaction.
- UI: dark glass, small windows over an always-visible live world, HUD at
  edges only, debug in ONE collapsed section closed by default, no stub
  text, no empty cards. Fighting secondary/tertiary. CSS silhouette
  prototype REJECTED.
- Mocap library rule: every video Jay sends → duplicate-check share code
  AND reel ID first → pinned yt-dlp route → full deeper mocap (body, face,
  eyes, lips, hands, body params; not-visible recorded never invented; no
  cm; group = lead-subject-only) + segment rule (each cut = own mocap).
- Body-mocap order (2026-11-05): map the body like the face — breasts,
  buttocks, mons pubis, cleavage, hips and shape, oscillations, everything
  possible — as named channels on EVERY video link.
- Lock-on rule (2026-11-05): first-second lock-on check on every video
  (pose + face frames 0–29 vs clip average; drop >3 frames = re-track
  opening warm-start; never fill genuinely-not-visible frames).
- Copy limit (Muse's rule, stands; Jay's contrary position recorded as
  his): no commercial game code/models/art/audio/logos/dialogue copied even
  privately; patterns measured and rebuilt in own code; open-licensed code
  only, licence per file.
- Daz ownership: some rigs are Jay's legally owned Daz rigs; Diffeomorphic
  blocker removed for those (private only). Aura AI: Google Sign-In.
  CAPTCHA question CLOSED (never ask again; no third-party solver/stealth
  bypass).
- Measurements: mesh geometry only, American units, method + uncertainty
  labelled, never guessed, never presented as real-person medical data.

## Decisions still open (Jay owes these — do not nag, do not guess)

From `~/workspace/everything-owed/MASTER-OWED.md` (25 decision entries) plus
the Nov 5 additions:
1. Kiriko belly poke: Point B (researched) vs Point A (his 50-px-down point).
2. PR #19 vs #20: 5 conflict settlements + ~510 MB Cloudflare size warning
   before PR #41 merges + post-close reasons for #42/#43.
3. "ChatGPT front end" source — audit found zero ChatGPT commits; Jay must
   name the preview/branch if he saw one.
4. CokeBottle/CokeCan textures (`CokeTexture2K.png`,
   `CokeTextureLabel2K.png` exist nowhere on disk).
5. Morph subsets for Chun-li Summer (1,646 keys — figure uncorroborated) or
   accept curated subsets; Melanie's 18 missing images unrecoverable.
6. Staged belly/physics parameters preview approval — proposed only, never
   auto-applied.
7. mdown FDown-server-step inspection (browser watch vs leave as-is).
8. Video 44 route: FDown says private; private-video tool never used without
   Jay's say-so, or Jay uploads the real 44 himself (his earlier upload was
   proven to be video 173).
9. Video 165 identity (animated drama — really 165, or quarantine +
   re-attempt?) + video 167 route (360p browser attempt vs Jay takeover).
10. Adri render route — partially eased (noegl env workaround proven);
    remaining blocker is a SOLO Blender window. Kaggle upload of private
    blends still NOT approved.
11. Rig-motion proof questions: Qhala drive-rig choice; authored-vs-original
    motion for Kiriko/Daldri (0 original actions each); Pond IK arms;
    Kasumi memory risk.
12. A self-recorded play video from Jay is the only route to a video of the
    LIVE site specifically.
13. FDown 33 (Anjela tiles 1–37) retry timing. Base-slice judgement: single-
    character slice as stepping stone (asked, unanswered).
14. Integrated rebuild judgements before landing: roster wording for
    no-served-file characters ("On the way" list); 5-second webm video saver
    length/format.
15. ORIGINAL-02 direction: which original character to build next (likeness
    gate applies).
16. Face+tongue package landing scope; live-phone Live Link check needs
    Jay's iPhone in a headed session; Madelyn's 92-morph file not on disk.
17. Lake: what is it — character, environment, or world place? (no asset
    located anywhere.)
18. Reel 391 + TeraBox folder: Jay takeover or phone upload (both browser
    routes exhausted).
19. Stars owed lanes: Jay to send links + vomiting lane needs his correction
    or a performer name/link; triple-anal performer unconfirmed (Adriana
    Chechik candidate).
20. Melanin Beauties: whether to browser-pass the page to list its reels
    (page says no real women — generated-imagery flag).
21. Push cards — Jay must tap while present: island package, lust push 1 of
    3 (and this log's landing run). Top-100 is DONE — do not re-run it.
22. Scruppy97 route: Jay browser takeover on her X posts vs Jay sends files
    directly (both downloader routes exhausted; options widget shown, no tap
    yet).
23. Acts-25 owed 17: Jay sends files/links, or clips come from other free
    routes (Pornhub Tennessee-blocked; CLI gated) — Jay's call on source.
24. 407/433 duplicate: full v407.mp4 absent, only excerpt survives — recover
    the full file from the byte-identical v433 copy? (parent decision flagged,
    not yet put to Jay.)
25. HS2 gameplay video: Jay was asked (2026-11-05 05:59) to send the HS2
    gameplay footage he watched so the teardown measures that exact footage
    — awaited.
26. Qhala select button: disable her hardcoded select button until her real
    clip lands, or leave it loading her in bind pose + breathing? (Options
    widget shown, no tap yet.)
27. "Mutumbo" identity: is Mutumbo Angel Fernandez's first name, or a
    different page/person? Not in any file.
28. Insatiable number visibility: DESIGN.md §4 shows the full lust number in
    the player UI at Insatiable; the v2 UI keeps it in collapsed debug only.
    One-line change if Jay wants it visible.
29. Adri/Kiriko frozen clips: whether to add a "clip has any motion" gate
    (largely superseded by the favorites source-fix: re-export + real mocap,
    not another gate).
30. PR #50 (NEW, 2026-11-05): the branch contains 21 GLBs with an injected
    UAL idle clip that the PR body never discloses — fix the body to disclose
    the patch, revert the 21 patched files out of the PR, or leave PR #50
    alone? (Options widget shown, no tap yet.) Do NOT merge #50 before this
    is decided.
31. PR #49 adoption (NEW, 2026-11-05): the source-first method pin would
    override local AGENTS.md/SOUL.md and constrain the favorites QA-guard
    approach — accept deliberately or not at all.
32. God-mode design (NEW, 2026-11-05): rotation interval ("15 to 3
    seconds" — 15 s? 15–30 s?); god-by-default vs character-first; which GNM
    + how MPFB+GNM combine; menu side left vs staged v2 bottom-right;
    rotation through ALL menus or main menu only; rotation roster
    (favorites-first or full, real-clips-only or idle fallback?); "living
    their life" = real schedule activity or idle showcase for v1?;
    omniscient god vs invisible god — same mode or two?; "me them" meaning;
    can god take over a living NPC mid-life and back, or is god-vs-character
    a one-time start choice?
33. Grokbot's living lobby (NEW, 2026-11-05): Grokbot BUILT the menu
    rotation on PR #50's branch with a 3–15 s swap delay (commit `7d48d2c`,
    26-character LIFE_ROSTER) — but our god-mode doc reads Jay's "15 to 3
    seconds" as likely 15–30 s. Which interval does Jay want — 3–15 s (as
    built) or 15–30 s (as read)? Do not merge the lobby code before this is
    settled.

---

## Current queues (as of 2026-11-05 ~08:20 CST)

**Blender queue — ONE Blender at a time (parallel Blenders get SIGKILLed):**
1. models-do-top15 driver — Kiriko v151 rendering (~143/160 frames at
   ~07:47; driver alive between chunks).
2. Favorites source-fix hold 1 — watcher1 alive, first claim on the next
   free slot (inventory + Pond-method re-exports of Qhala/Adri/Kiriko).
3. Qhala real life clip — v153 retarget exists; render window f1560–1799
   (8.0 s, front + back) waiting.
4. Adri deform fix — fix script ready; needs 10 min sustained free; deadline
   14:45 UTC.
5. Favorites hold 2 — verify hold-1 exports, bake Adri 301 from her
   original, motion GLBs + proof renders.
6. Adri doing the 454 walk — front angle, full body + face; queued 07:41.
7. Frozen-motion plan — 18 targets (Kiriko, Qhala, Adri, Daldri, Conduit,
   Kasumi, Chun-li Summer, Jessy, Rahkasa, Spooki, Ann, Build-A-Bod,
   GoldenThumbs, Studio Female, Astra, Madelyn, Scarlett, Pond); waits on
   the #50 decision (Decision #30 above).

**Landing queue (land-all coordinator running since ~08:11, agent c03416e9):**
island package (47 files / 4 pushes) → lust (20 files / 3 pushes) →
god-mode design doc (2 files) → sent-URLs audit (2 files) → owed list (2
files) → Grokbot reconcile docs → this log + games-like-this (updated
versions: 43 games after the Grokbot fold-in, to be added to the run).
Each push needs Jay's card tap while present (~30 min expiry); verify by
read-back before calling anything landed. Top-100 is DONE (e008a96) — do
not re-run it. Main HEAD is now `7164796` ("Land NSFW games catalog 127
items") on top of `d2700b0` on top of `e008a96` — the land-all run IS
landing to main (verified by the parent 2026-11-05 ~08:52). PRs #48/#49/#50
remain OPEN branches — nothing from them is on main.

**Jobs running (Nov 5, ~08:20):** body-mocap backfill (named body channels
on all 241 tracked videos + lock-on checks); models-do-top15 renders;
Qhala life waiter; Adri deform waiter; favorites hold 1 watcher + hold 2
waiter; Adri 454 walk waiter; land-all coordinator; cucumber track fix;
games-like-this research + this work log (this job).

**PRs open (unmerged, unreviewed unless noted):** #19, #20 (AGENTS.md),
#41, #42, #43 (drafts; #42/#43 recommend close-with-reason, owner-only),
#44, #45, #46, #47 (drafts), #48 Adult Studio, #49 source-first pin,
#50 measured roster + Blender/Unreal lane. Do NOT merge or close any of
these in a log/land run — each needs its own decision (see Decisions still
open).

**Counts that are current (verified):** video index 418 entries (271 tracked,
147 failed); 247 distinct SmutBase URLs known; 38 unique characters served
(52 models.json entries, 40 character rows − 2 duplicate variants); 84 GLBs
in the repo (823,182,860 B); 335 owed entries (321 open, 57 need Jay, 302
with no owning job); 205 retarget GLBs in the mocap library (Kiriko 82,
Adri 60, Lae'zel 63); top-100 cutoff rank 100 = video134 at 5.30%.

---

## Ready to land (this job's output)

- `~/workspace/work-log/WORK-LOG.md` (+ `WORK-LOG.json`) — this file.
- `~/workspace/games-like-this/GAMES-LIKE-THIS.md` (+ `GAMES-LIKE-THIS.json`)
  — written alongside this log.
- Suggested repo paths: `docs/work-log/WORK-LOG.md` + `.json`,
  `docs/games-like-this/GAMES-LIKE-THIS.md` + `.json` (new dirs under
  `docs/`, precedent: `docs/island-game-direction.md`, `docs/island-wiring/`,
  `docs/game-design/`). Staged only — the parent adds these to the land-all
  run; nothing in this job pushed anything.

## What this log does NOT do

- It does not re-decide anything: conflicts are listed, not resolved
  (god-mode conflicts, the #50 patch question, the "real game code" vs copy
  limit).
- It does not claim anything landed without a verified read-back: staged
  items say STAGED; landed items carry a commit SHA.
- It does not replace the source docs it links: the everything-owed master
  list, the sent-URLs audit, the god-mode design, the top-100 ranking, the
  favorites audit, and the Grokbot reconciliation are the authorities for
  their own subjects. When this log and a source doc disagree, the source
  doc wins and this log needs a correction.
- Nov 1: there is no record of any Nov 1 conversation or URLs anywhere
  (no daily note, no message before Nov 2 12:54 CST). If Jay sent links on
  Nov 1, they are in no record this log could reach — that gap is stated
  here, not filled in.

- Nov 5 ~09:52: THE FORGOTTEN GAME — ANSWERED. Grokbot (relayed by Jay): the one that most rings the bell is **Black & White (with Townsmen VR)** — pick someone up, play with them, then shrink down to their eyes: the missing bridge from invisible god to first-person. Second Life is the persistent-world cousin; inZOI and VRChat overlap the Unreal + mocap + social VE lane already pointed at; AI Town was already on the tools list (memory + planning instead of looping the idle). Grokbot confirms the top five is right; Honey Select still only fills maker + scene posing. First-person physics = one grammar from four (Alyx gravity gloves, Boneworks weight, Garry's Mod physics gun, Blade & Sorcery): tap to touch, drag to grab, flick to throw or pull, hold to freeze and pose. GTA hold-button wheel + flying camera still owed (in-world Switch bar exists, not the full swap). Stardew time-keyed schedule table is the most buildable next system. Folded into GAMES-LIKE-THIS.md + .json (forgotten_one_confirmed). Decision #32 CLOSED.
