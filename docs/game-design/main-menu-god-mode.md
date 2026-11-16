# Main Menu, God Mode & Character Swap — Design (Jay's words, Nov 2–5, 2026)

**Status:** DESIGN DOC ONLY. Nothing in this file is built, wired, pushed, or live.
It records what Jay already said about the main menu, god mode, and character
swapping across Nov 2–5, 2026, assembled into one design so it can be built
from — and so Grokbot (and any other implementer) works from Jay's words
instead of from memory or guesswork.

**Sources mined:** the main chat (Nov 2–5, 2026), `~/memory/2026-11-02.md`,
`~/memory/2026-11-03.md`, `~/memory/2026-11-04.md`, `~/memory/2026-11-05.md`,
`~/MEMORY.md`, `~/AGENTS.md`, `~/workspace/character-wheel-living-world.md`,
`~/workspace/island-game-design/DESIGN.md`,
`~/workspace/island-game-design/HS2-UI-TEARDOWN.md`,
`~/workspace/island-game-design/HS2-TEARDOWN-HS2.md`,
`~/workspace/island-game-design/HS2-TEARDOWN-OTHERS.md`,
`~/workspace/everything-owed/MASTER-OWED.md`,
`~/workspace/nsfw-games-research/catalog.md`,
`~/workspace/progress-list-2026-11-03.md`.

**How to read the quotes:** text in `"quotes"` is Jay's verbatim wording from
the chat or the memory record. Text marked *(in substance)* is a paraphrase
from the curated memory record — it is NOT his exact wording. Where the
memory record gives a time, it is shown. Where a statement's exact wording
was not preserved, that is stated, not smoothed over.

**Standing rules this design does not override:** plain simple language;
visual proof is movement in the actual game, never a still or a prototype
presented as done; staged is not landed; no commercial game code, models,
art, audio, logos, or dialogue is copied into Physique Lab even privately —
patterns are measured and rebuilt in our own code, open-licensed code only
(see Conflict C5 — Jay and Muse disagree on this point, recorded, not
resolved here).

---

## §1 — What Jay said (newest first)

### S1 — 2026-11-05 ~07:56 CST (the order this doc was written for)

Verbatim, in full:

> "U should be able to see the characters and world from main menu and while
> u sit on main menu and go through the menus all the way to game start it
> will be swapping ever 15 to 3 seconds to a new model living their life in
> the world in full view with the menus small and to the left and barley
> obstruction any views but setiol seeable and glass and easy to use user
> friendly and industry standard just pull from any things like this and
> build it then u start as the omnisniscinet god by default but can choose a
> character with a body from our character models too or be the invisible god
> like Tomodachi living the dream or u can choose to start as a character in
> game or build a bod and customization and gmn and mfpb all combined to
> create ur own character me them then there's a GTA 5 swap like mechanic and
> there's a bunch of other things too I named already that should be wired up
> from real game code and industry standard stuff not hand tooled that u
> already asked for in the code and files and production conversations"

Notes on his wording (not corrections — flags for §5):
- "ever 15 to 3 seconds" — CONFIRMED by Jay 2026-11-05 ~09:49 CST:
  every 15 to 30 seconds (Q1 settled).
- "barley obstruction" = barely obstructing; "setiol" = still;
  "omnisniscinet" = omniscient; "gmn" = GNM; "mfpb" = MPFB.
- "me them" at the end of the character-creation sentence is unclear
  wording — meaning unknown (Q9).

### S2 — 2026-11-05 ~05:59 CST

*(In substance, per the conversation record.)* The island demo has too many
words and menus versus on-screen visual gameplay. Honey Select 2's menus are
really small, collapsible, and the action stays in focus 100% of the time.
This drove the HS2 teardown and the v2 interaction-UI rebuild (see §2b).
Jay also re-asserted at this time that he wants the games' "exact code,
files and systems" from the teardowns — Muse stated the copy limit plainly
in chat and did NOT adopt it (see Conflict C5).

### S3 — 2026-11-04 ~19:00 CST (live-site play verdict, Jay played it himself)

*(In substance.)* Character select is wrong (Qhala in T-pose on a grid,
favorites as text rows, Adri/Kiriko still "Load from this device"), the
world is wrong (Live World v6 is a tiny diorama with no people, Soft Body
lab is a pink blob), characters must not rest in T-pose, the world must be
full-scale with multiple characters, favorites must be loaded in-app.
Rebuild ordered from the top of the roster, select + world first.

### S4 — 2026-11-04 (ORIGINAL-01 own-character rejection)

Verbatim quote, from the memory record (`memory/2026-11-04.md#L1138`):

> "We need to actually use some uh character templates that those look too
> handled and not good enough I think we have better base templates that we
> pulled from the URLs like and then we also have MFPB and um we have Google
> GNM and we have like so many other things that would make better industry
> standard stuff that looks way too procedural way too prototype way too hand
> tooled it doesn't have it really doesn't have enough body going on it
> doesn't look realistic or human enough and I don't know if you used blender
> I know there's better things like 10 things you can wire up to do that
> better bro"

ORIGINAL-01 stays labelled a superseded prototype, never presented as the
template again. Own characters must be built from real industry-standard
base templates instead: the URL-pulled bases, MPFB, and Google GNM, plus
about 10 better industry-standard tools wired up in Blender.

### S5 — 2026-11-04 ~18:30 CST (Live Dev Mode order)

*(In substance.)* Jay asked for a way to edit/code the game from inside the
game, vibe-coding-like but with real coding too, so the game builds while
running and Muse can do work/fixes while the game runs — "or better than
what I'm saying based on research" — then clarified: "U find a way to do it
in the browser."

### S6 — 2026-11-04 (dark-glass direction / theme-vs-usability, stated twice, with 4 phone screenshots)

*(In substance.)* The current game "looks too terminal and technical" and
ugly; menus must be user-friendly windows out of the way so the game is
ALWAYS visible after main menu and game start, and even the main menu should
show the world mostly, more than the menu. Jay then corrected with
screenshots: that dark-glass look WAS right — dark, glass, industry
standard, like the NSFW game targets — and better than the current UI; it
just was not user-friendly enough. Keep the theme, make it user-friendly,
using the top most acclaimed game/software for EVERY mechanic, system, and
part of the game, every turn — each system gets its own best-in-class
reference, recorded with the pattern used, never a generic redesign.

### S7 — 2026-11-04 (FACS order)

*(In substance.)* "And FACS and better 100% wired up and landed" — the Facial
Action Coding System as the master face vocabulary, mapped onto ARKit 52,
MediaPipe's 52 blendshapes, the tracker CSVs, and every collection model's
real face system.

### S8 — 2026-11-03 ~12:14 CST (Menus v4 screenshots rejected)

*(In substance.)* Live real-time render of the world needed, menus/texts
must look better, current shots are all overlapping and look
hand-tooled/prototyping, not a real game; pull code/files from actual games
and teardown files talked about, research what games do exactly, pool pieces
from all of them. Plus: menus/windows need transparent text boxes and UI,
glass transparency, pull top industry-standard open source or non-open-source
or teardown/game research, set up exactly how Jay has been saying.

### S9 — 2026-11-03 ~11:19–11:20 CST (Menus v4 order — the big one)

*(In substance, from the memory record `memory/2026-11-03.md#L533`.)* Jay,
replying to the four Menus v3 screenshots: those aren't good enough; menus
must be WINDOWS not full screens once you are in the game, and the same for
all menus; a full preview window of the world should always be active
somewhere, live and in-game like it is already playing even before you
select your character, then it just bounces to whoever you pick, GTA 5
style; or you can pick to be the omniscient invisible — clarified in a
follow-up message at ~11:20 as "Invisible god" mode (invisible, not a
character, free god camera, direct the world, distinct from first-person
and NOT merged into it); Tomodachi style from first person and play the game
VR / Sims / Tomodachi style mixed with all the adult industry and NSFW and
mature inspirations already studied, with all the other study/finds and
logged pull-in-and-wire items layered in after that, 100%; and make a list
of everything with the percentage of how far we are done into each.

Verbatim fragments preserved in the record: "Invisible god"; "GTA 5 style".

### S10 — 2026-11-03 ~11:14 CST (Adri authored walk rejected)

*(In substance.)* That is a bad walk animation all together, legs are OK but
not good or great, and the arm motions are zombie-like; this is exactly why
he said to pull animations from NSFW games and communities and M-rated
games, and why he gave the mocap study videos — characters must move and
walk sexy, with natural movement, not zombie arms. The AUTHORED_LIFE walk
is NOT a finished walk and must not be presented as one again.

### S11 — 2026-11-03 ~11:05 CST (bare-base variants)

*(In substance.)* Replying to the four portrait cards: these all need to be
fully skinned, textured, their rigs that come with the files attached, and
all their stuff from their files attached, except clothes, to decrease
obstruction. (The assistant read "rugs" in his message as rigs and told him
to correct that reading if wrong; no correction came.)

### S12 — 2026-11-03 ~10:49 CST (menus and animation code pieces)

*(In substance.)* The current screens are all menus and text and ugly
hand-tooled stuff; research how real games do it, wire it up from their code
and files — menus and animations and such, and code, are not proprietary in
pieces like Muse acts like they are — wire them all up industry-standard
style 100% and get it all landed in the repo.

### S13 — 2026-11-03 ~10:47 CST (menu screen-share rule)

Verbatim, from the memory record: "menus take up too much of the screen, we
need to see the game". *(In substance, rest of the order:)* use industry
standard and research examples of how real games and studios do it and our
influences, wired 100%. In-game HUD minimal at edges only and fading when
idle; Settings/Save/Pause/inventory/journal/moves/studio as translucent
panels OVER the live scene; select/maker/main menu dominated by the live
model with slim side/bottom control strips; named pattern examples per game
(Elden Ring, Skyrim, GTA V, Genshin/Star Rail, SF6/Tekken 8, BG3, Sims,
Koikatsu Studio) with a stated screen-share rule and the game/model visible
behind every panel.

### S14 — 2026-11-03 ~10:46 CST (immersive menus rejected, rebuild v3)

*(In substance.)* The menus are ugly, hand-tooled prototype menus are ugly;
build better menus using the real-game teardown files/patterns.

### S15 — 2026-11-03 ~10:45 CST (headed browser)

Verbatim: "U don't need to run headless? U can run in a headed browser and
get the industry standard for that wired up." Standing rule since: use a
headed (visible, live) browser for viewer/menu checks; headless-only harness
screenshots are not final proof.

### S16 — 2026-11-03 ~09:50 CST (immersive menus + horizontal/vertical expansion)

*(In substance.)* Get all of that wired up 100%, everything mentioned and
everything Muse went and got, making sure everything is landing in the repo,
and make sure it is NOT a bunch of super terminal-looking menu screens — it
needs to be immersive like the games we're building from; actually go study
and pull from the code and files for those things to help build what we've
got, so each and every menu feels authored, fully interactive, with art and
everything, fully immersive, and get it done 100%. Then, quoting back the
Top Five examples list, he ordered: go find other things horizontally and
vertically that can be pulled from ANY of these games, anything about them,
also things from Skyrim Special Edition and Grand Theft Auto and other things
that would add to or help our game, and wire all of it 100% in an
industry-standard way where it is all fully altered visually on the hood and
layout and how it all works, visually and interactively for the user, so it
is all user-friendly and immersive. GTA V story systems named as wires to
add, pattern-only: prologue-as-tutorial, protagonist switch, rotating
minimap + GPS, wanted-heat Searching → Cooldown → Clear, diegetic phone,
radial weapon wheel, objective-chain missions with checkpoint retry + replay,
story mode only.

### S17 — 2026-11-03 ~09:35 CST (Lyra start-flow research)

*(In substance.)* Once you select a character in Lyra, what is the start of
Lyra / what is the first thing that happens, how do the other
researched/teardown games start, and how can we wire all that up so we can
see how our game should start. Get all of it done 100%.

### S18 — 2026-11-03 ~09:33–09:34 CST (all models perfect + incomplete-to-100% audit)

*(In substance.)* Get all models textured, rigged, moving, shown and
previewed in chat, and into the menus — models come over perfectly and must
not be presented deconstructed (load originals as-is first, verify, derive
phone copy only). Plus: identify everything else built that is not
finished/incomplete, "from where we are to 100%".

### S19 — 2026-11-03 ~09:32 CST (no purple ghosts)

*(In substance.)* Characters need actual live 3D renders instead of "those
little purple ghost things" on their Character Select cards. The CSS
placeholder figures are NOT acceptable as select art/minis. Character Select
minis must be real live 3D models (loaded GLB, textured, hair/eyes on,
rigged, animated idle), or, if no model file is on disk, a plain "No model
yet" card with NO fake figure at all.

### S20 — 2026-11-03 ~09:31 CST (main menu must be LIVE)

*(In substance.)* The main menu must be a live preview, real-time, like how
it would be in the game — models idling, breathing, alive and moving around
on the menu like they would before you get into the game and interact with
them, NOT a still image. Research games that do live-menu/idle-menu
characters and pull in/wire up how they do it.

### S21 — 2026-11-03 ~09:20 CST (portraits, animation library, menu organization)

*(In substance.)* Get the portraits and more art, poses and animations for
EVERY character and show them here; start attaching animations and building
an animation library; and research how industry-standard/top games organize
their stuff (character select, maker, animation/pose libraries, wardrobe,
emotes, locker, gallery, saves — categories, tabs, filters, favourites,
search, recent, loadouts) because he is not sure how games like this work,
then set up Physique Lab's menus that way and wire it 100%.

### S22 — 2026-11-03 ~09:19 CST (live minis rule)

*(In substance.)* T-pose and pose renders may be saved into the repo as
records, but they are NOT the art for Character Select or the minis.
Character Select and all menu minis must be live, fully rigged, animated
models in actual poses/animations, looking good; and ALL menus (not just
main menu + character select) must be fully authored, none of it hand-tooled
words-and-boxes — pulling in and wiring 100% from all the teardown games,
target games and industry-standard sources.

### S23 — 2026-11-02 (life-sim direction — the foundation)

*(In substance.)* The project is Sims mixed with Tomodachi Life: Living the
Dream (Switch Tomodachi game) — a life/world-building game with characters
living, interacting, and testing physics. He asked for a top 5-10 list of
open-source / public / industry-standard, high-level life-sim,
world-building and adult/NSFW-capable game tools to wire up 100%.

### S24 — 2026-11-02 (character creation pipeline / make-own)

*(In substance.)* He does not know how to make/generate 3D models other
than Tripo 3D, and wants to learn with Blender and the tools being wired up
how to generate/make accurate models with full physics. Tripo 3D is
sketch/reference only, not a final rigged character. Start from MPFB (free,
CC0 core, 13,380 verts, Rigify rigs) or Blender Studio bases or Daz Genesis
via Diffeomorphic if legally owned; shape sliders one at a time front+side;
clean/T-pose; Rigify; one jiggle chain at a time; phone version ≤50k tris /
1K textures; export FBX to Unreal + GLB to web with same bone map.

### S25 — 2026-11-02 (Daz top-10 + photo-to-model + props)

*(In substance.)* Daz 3D and Daz rigs are top level for this; wants the top
10 tools/software that help with Daz-style character work plus other
adult-industry 3D/NSFW tools, pulled in and wired up 100%. Separately: the
top high-quality, easy, fast, almost AI-generated way to make models,
including sending photos and making bare-skinned models straight from photos
in Blender. And: get props for anal/rectal physics, including butt plugs
and anal beads, and props for gaping/stretching physics, all in neutral
technical terms only, and get all of those 100%.

### S26 — 2026-11-02 ~17:14 CST (character-wheel living world — design record)

*(Design doc written from his direction, not a verbatim quote.)* One small
world, several characters in it at the same time. You control one; the
others keep living (walk to places, eat, sleep, wash, play, talk, following
their own daily schedule and needs). Hold a button, a round character wheel
pops up, flick to another character, let go, and the camera flies to them.
The character you were playing keeps their spot, keeps their needs, and
starts living on their own the moment you leave them. Full spec:
`~/workspace/character-wheel-living-world.md`.

### S27 — 2026-11-03 ~09:44 CST (no-lazy-label rule — quoted because it governs the roster the menu shows)

Verbatim: "The ones that have no model use the URLs and go get them, stop
just saying no model bro ur being lazy, remember that and put it in ur
agents MD." Logged in `~/AGENTS.md`. A "No model yet" card is only a
temporary status while the download is actually running — never a finished
answer.

---

## §2 — The design, assembled from his words

Nothing in this section adds a feature Jay did not name. Where the assembly
needs a number or a choice he did not give, it is marked **[TBD — see §5]**
and NOT silently filled in.

### 2a — Main menu = the live world, with auto-rotation

- **You see the characters and the world from the main menu** (S1, S20,
  S6). The main menu is a live, real-time preview — the world already
  playing before you select anything (S9) — not a still image, not a
  button wall over a blank background. The live-site walkthrough of
  2026-11-04 proved the failure mode: a main menu with no live preview and
  no character visible is the bug, not a style choice.
- **While you sit on the main menu and go through the menus all the way to
  game start, it keeps swapping to a new model living their life in the
  world, in full view** (S1). The swap is automatic and continuous across
  every menu screen up to game start — it does not stop at Character
  Select, and it does not wait for you to tap anything.
- **Interval: every 15 to 30 seconds (CONFIRMED by Jay 2026-11-05 ~09:49
  CST — Q1 settled).** Jay's words are "ever 15 to 3 seconds" (S1).
  The rotation must be a single setting, not hard-coded in five
  places, so the confirmed number lands in one edit.
- **What the shown model is doing: living their life in the world** (S1),
  not idling on a pedestal. That means the schedule/needs life from the
  character-wheel design (S26): walking to places, eating, sleeping,
  washing, playing, talking — a real activity in a real place in the world,
  seen in full view. An idle-breath pose is the fallback for a character
  with no life clip yet, and it must be labelled as such, never presented
  as "living her life".
- **Who rotates:** only characters whose model is actually loaded and
  whose life clip exists. An unloaded character shows her honest OWED
  state and is never faked into the rotation (S19, S27, and the island
  DESIGN.md stagger rule: the character-select carousel swaps between
  LOADED characters only). Rotation order follows the favorites order
  first (Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton,
  Jessy, Kasumi, Chun-li Summer), then the rest of the roster — **[TBD —
  Q6]** whether Jay wants favorites-first or full-roster rotation.
- **What rotation is NOT:** it is not a slideshow of stills, not a CSS
  silhouette, not a T-pose showcase. The CSS silhouette prototype was
  REJECTED (2026-11-04) and must never be presented as the game again.
  T-pose is fine only for a first showcase; after that, real motion (S3,
  S22).
- **Rotation stops at Play.** At game start the rotation ends and control
  passes to the start mode Jay picks (§2c). The staged v4 rule stands:
  Play keeps the same model and the same world, no reload.

### 2b — Menu chrome: small, left, glass, barely in the way

- **Small and to the LEFT** (S1), barely obstructing any views but still
  seeable, glass, easy to use, user-friendly, industry standard (S1, S6,
  S13). The world stays in focus 100% of the time (S2).
- **Measured targets (from the HS2 teardown,
  `island-game-design/HS2-UI-TEARDOWN.md` — public footage only, no
  commercial code/art copied):**
  - HS2 dialogue box: 60% W × 13–15% H, bottom-centre, ~8% of screen;
    max 23 words of dialogue.
  - HS2 action buttons: 14.5% W × 3.9% H, top-left stack, max 5.
  - HS2 model/world focus in dialogue: ~92%.
  - Koikatsu: 4 talk words, 11 dialogue words, box 63% W × 25% H.
  - VR Kanojo: 5 words (YES/NO + bubble), 0 dialogue words in-game
    (voice only), focus 100% (no UI in 5 of 9 moments).
  - VR Paradise: 7 words, 0 dialogue box, buttons 30% W × 14–15% H ×2,
    focus 100% (no UI in 4 of 7 moments).
  - The staged v2 island-interaction rebuild (2026-11-05) applied this:
    panel 92% W × 78% H → 68% W × 46% H docked bottom-right; words
    Talk 57→12, Act 337→18, Gift 135→10, Studio 47→11; dialogue strip
    60% W × 9.8% H bottom-centre, 12 words, tap to dismiss; collapsed by
    default to a right-edge tab 64×48 px showing name + stage dot only;
    Stop fixed bottom-left 44×44 px, icon only. **Conflict C1: that v2
    panel is docked bottom-RIGHT; S1 says menus to the LEFT. The v2
    placement must move or Jay must confirm it.**
- **Dark-glass theme (kept, per S6):** blur ~16px, saturate 160%, fill
  rgba(10,16,28,0.55), radius 20px, 48px touch targets (from the standing
  UI rules). HUD at the edges only, fading when idle (S13). Debug detail
  in ONE collapsed section, closed by default, never the main view.
- **Menus are WINDOWS, not full screens, once you are in the game — and
  the same for all menus** (S9). Every menu is a small glass window over
  the always-visible live world; closing a menu returns to the same world,
  model, and camera. The staged Menus v4 landing (HEAD aa5ecbde, cache
  v42) built all 27 menus as windows (max 86% W × 78% H) — that size is
  now TOO BIG against S1/S2/S13 and is superseded by the HS2-measured
  small-panel targets above (see Conflict C6).
- **Live minis, not pictures** (S19, S22): Character Select and all menu
  minis are live, fully rigged, animated models in actual poses/animations
  (breath 14–18/min, blink, gaze, sway; tap = poke + jiggle lag/settle;
  drag = orbit; pinch = zoom; double-tap = frame; same model into Play
  with no reload). No purple ghosts, no CSS mannequins, no generic
  silhouettes. No model file on disk = plain "No model yet" card, no fake
  figure (S19, S27).

### 2c — Start modes: god by default, three other ways in

Jay's 07:56 statement (S1) names four ways to start. They are all real
modes, not skins of one mode:

1. **Omniscient god — THE DEFAULT.** You start as the omniscient god:
   invisible, not a character, free god camera, direct the world (S1, S9).
   You watch the characters live their lives and you direct them. This is
   the mode the game opens into.
2. **Embodied character — choose a character with a body from the
   character models.** You start AS one of the roster models, in her body,
   in the world (S1). Picking her bounces the camera to her GTA-style
   (S9; staged v4: 900 ms camera bounce, same world, no reload).
3. **Invisible god — like Tomodachi Life: Living the Dream.** You are the
   invisible god of the island/town: the characters live, you watch and
   nudge and direct, you are never a body in the world (S1, S9, S23).
   Distinct from first-person and NOT merged into it (S9). **[TBD — Q8:**
   S1 names "omniscient god" (default) AND "invisible god like Tomodachi"
   as separate items in one list. Are they the same mode or two? The v4
   landing has ONE "Invisible God" mode. Jay must say whether omniscient
   god and invisible god are one mode with two names or two modes.]
4. **Build-a-bod — build your own character with customisation.** GNM and
   MPFB all combined to create your own character (S1, S4, S24). Then you
   start as that character ("or u can choose to start as a character in
   game" — S1 — covers both roster characters and your built character).
   - **MPFB (MakeHuman for Blender) contributes the BODY:** free, GPL
     code, CC0 core, 13,380 verts, Rigify rigs, body sliders, thick
     presets. This is the body base and the rig. Source: life-sim /
     character research, 2026-11-02 (`~/workspace/life-sim-character-research.md`).
   - **GNM ("Google GNM", Jay's term) contributes the FACE / head:**
     two records exist and they may not be the same thing — see Conflict
     C4. (i) The 2026-11-04 roster expansion identified Jay's "Google
     GNM" as **GNM Studio / FaceCap (MIT, 52 morphs)** — a free reference
     implementation for face morphs. (ii) Western Heart has
     `tools/gnm/` — **Google GNM, Apache-2.0, parametric head, no skin
     texture/hair itself, weights fetch-on-demand** — plus a GNM-derived
     face-morph manifest (20 named semantic face params plus presets).
     Either way, GNM is the FACE side: parametric head / face morphs.
   - **What "combined" means (PROPOSED assembly — not Jay's words, not
     yet established):** MPFB body + Rigify rig as the base; GNM
     parametric head / face morphs for the face, mapped to the shared
     52-slider face language (ARKit 52); Daz Genesis via Diffeomorphic as
     an alternate base for figures Jay legally owns; shape sliders one at
     a time, front + side; phone version ≤50k tris / 1K textures; export
     FBX to Unreal + GLB to web with the same bone map. The combination
     method is NOT yet established — the ORIGINAL-02 rebuild job
     (e3680b10, spawned 2026-11-04) was ordered to audit the base
     templates on disk first, research the top 10 free character-creation
     routes (MPFB2, MB-Lab, Daz free bases via Diffeomorphic for owned
     figures only, MetaHuman, Human Generator/HumGen3D, MakeHuman, VRoid,
     Ready Player Me/Avaturn, UMA, GNM once identified), licence/cost per
     tool, then build ORIGINAL-02 from a real human base. No results from
     that job were on record at the last flush — **[TBD — Q3]**.
   - **What the maker must NOT be:** ORIGINAL-01 (procedural,
     prototype-like, hand-tooled, not enough body, not realistic/human
     enough) is REJECTED as a template (S4). The maker starts from real
     base templates, never from a hand-built procedural body.

### 2d — GTA 5 swap mechanic

- **What GTA 5 does (pattern only, from public research — no Rockstar
  code, files, art, or characters copied):** story mode opens with a
  prologue that is also the tutorial; the player switches protagonists
  (character switch when prompted / via the switch menu); switching
  moves control between characters who are all living in the same world;
  the game adds a rotating minimap + GPS, wanted-heat
  Searching → Cooldown → Clear, a diegetic phone, a radial weapon wheel,
  and objective-chain missions with checkpoint retry + replay (S16).
- **How it maps to Physique Lab (already designed, 2026-11-02,
  `~/workspace/character-wheel-living-world.md` — DESIGN ONLY, not wired):**
  - **The wheel (primary):** hold a dedicated button 250 ms → radial
    wheel opens (world keeps living, controlled character idles in
    place); characters in a circle, centre shows the controlled
    character, each slice shows portrait/name + a needs status dot
    (green fine / amber a need under 40 / red a need under 25);
    drag/tilt to a slice, release to switch; camera flies old → new
    over ~0.8 s (ease in-out), or a 0.3 s fade if far; input ignored
    during the flight except wheel-cancel. Release with no slice = cancel.
  - **UPDATE 2026-11-05 (Grokbot, relayed by Jay): the swap is changing
    from a hold-to-open wheel to a RELAXED WINDOW of the people already
    in the world — browse and pick without keeping a button down. No
    hold required.** The hold-wheel spec above stays as the record of
    the earlier design; the window replaces it as the direction. (Also
    easier for Jay: no button to keep held.)
  - **Refinement 2026-11-05 ~09:55 (relayed by Jay):** opening the
    window lets you LOOK at someone first; switching into their body
    stays a SEPARATE confirm. Browsing never switches you by accident
    — look first, confirm to become them.
  - **The list (fallback, always available):** vertical list, one row per
    character (name, current activity, location, lowest need + value);
    tap a row = same switch flow. Also the roster screen.
  - **The rule that makes it a swap and not a teleport:** NO despawning
    on switch, NO freezing NPCs, NO teleporting NPCs to the player. Every
    roster character is always in the world, always ticking. The outgoing
    character's AI takes over immediately from its schedule/needs; the
    incoming character is where its life took it, not where you left it.
  - **Life underneath:** 5 needs (hunger, energy, hygiene, fun, social),
    0–100, decay per game-hour (hunger 3, energy 2, hygiene 1, fun 2,
    social 2); schedule blocks (morning kitchen/eat, midday work, evening
    lounge/play, night bedroom/sleep); a critical need (<25) overrides the
    schedule; Smart Objects with use points (bed, shower/bath, kitchen
    counter/table, chair/sofa, stage, desk, mirror/dresser, doors) with
    walk-to + use loop + need gain; shared objects queue, never two
    characters on one use point.
  - **Save:** schema `physique-lab.roster-save/1` — whole roster in one
    save (position, facing, pose, activity, place, needs, relationships
    −100 to +100, physics profile name, `jiggle_confirmed` false until Jay
    confirms in preview). Save on switch, activity change, every 60 s of
    game time, on app close. Never save only the controlled character.
    Roster size first version: 4–8 characters, measured on phone
    performance.
  - **Status of the wheel:** DESIGN ONLY. The 5 completion items are
    PARTIAL or BLOCKED (Lyra movement retarget PARTIAL; wheel UI + switch
    camera PARTIAL; persistent living-NPC system PARTIAL; roster/save
    BLOCKED — schema done, code missing; world base PARTIAL — spec done,
    geometry/paths not built). The Menus v4 landing (2026-11-03) shipped
    the simpler piece: picking a character bounces the camera GTA-style
    in 900 ms to that character in the same world with no reload.
  - **God-mode × swap:** the wheel and the god modes are the same control
    system from two sides. As god you direct characters; as a character
    you swap between them. Switching never despawns anyone, in either
    mode. **[TBD — Q10:** can the god switch INTO a character mid-life
    (take over a living NPC) and back out to god, or is god ↔ character a
    one-way choice at game start? S1 lists them as start choices; S9's
    "bounces to whoever you pick" suggests switching is always available.]

### 2e — The other systems Jay already named (all belong here)

These are the "bunch of other things" from S1 — everything he named in
the last 4 days that this design has to wire up, each with its quote
source and its status. Nothing here is new work invented for this doc.

| # | System (Jay's name for it) | Source | Status (2026-11-05) |
|---|---|---|---|
| E1 | Live Dev Mode — edit/code the game from inside the game, in the browser, game builds while running | S5 (2026-11-04 18:30) | PARTIAL — 17/17 tests staged in `integrated-rebuild/`; Dev panel itself NOT built; live-browser run owed. MASTER-OWED: `land-live-dev-mode` |
| E2 | FACS face vocabulary, 100% wired | S7 (2026-11-04) | STAGED — tables + converter + unit tests on real video-143 frames; proof stills owed (`~/workspace/facs-wiring/`) |
| E3 | Animation library + portraits + organized menus (select, maker, animation, pose, wardrobe, emotes, collection, saves — categories, tabs, filters, favourites, search, recent, loadouts) | S21 (2026-11-03 09:20) | LANDED structure (HEAD aa9af386, cache v40) — but preview figures are labelled CSS stand-ins, NOT real 3D renders, and NOT the final art-led rebuild |
| E4 | Lyra start flow → OUR start flow: Boot → live Menu → live Select → Play → Tutorial Sandbox → First Goal → Free play | S17 (2026-11-03 09:35) | LANDED (HEAD 97713d0, cache v35) as `lab/lab-gamestart.js` + `docs/game-start-flows.md`. Lyra itself: no character select, no campaign — you select a MODE, not a character |
| E5 | qwenGPU — exact-computation checker for small calculations | 2026-11-03 09:39 | LANDED docs-only (HEAD 35a1510). Merged model NOT run (needs ~16 GB RAM; VM is 7.7 GB). Future slow checker only |
| E6 | Bare-base variants — fully skinned, textured, own rigs, everything from the files except clothes | S11 (2026-11-03 11:05) | Per-model, in the all-models-fix queue. Pond method is now the standard (original base blend only, keep original rig, restore parts by name) |
| E7 | Real walks — sexy, natural arm swing, not zombie arms; retarget real mocap walks + open-licensed community packs | S10 (2026-11-03 11:14) | Walk v2: CMU 137_38 retargets for Adri + Jessy done; Jay hasn't judged. Kiriko + Qhala v2 owed |
| E8 | Progress list with percentages for everything | S9 (2026-11-03 11:19) | DELIVERED 2026-11-03 (`~/workspace/progress-list-2026-11-03.md`); SUPERSEDED by `~/workspace/everything-owed/MASTER-OWED.md` (335 entries, 2026-11-05) |
| E9 | Photo-to-model route (photos as reference, rebuild on a clean base) | S25 (2026-11-02) | RESEARCH ONLY (`~/workspace/photo-to-model-top-way.md`). No likeness built |
| E10 | Make-own character pipeline (MPFB start, Tripo sketch only) | S24 (2026-11-02) | Pipeline spec delivered; ORIGINAL-02 rebuild job (e3680b10) running at last flush, no results on record |
| E11 | Daz top-10 tools (Daz Studio, Genesis 8/9, Diffeomorphic, Daz-to-Unreal bridge, MPFB, GoE, Marvelous Designer, ActionForge…) | S25 (2026-11-02) | RESEARCH + wiring plan (`~/workspace/daz-3d-top-10-tools.md`). Diffeomorphic blocker removed for Jay's legally owned rigs (private only) |
| E12 | Life-sim top-10 tools (Unreal Mass + StateTree + Smart Objects, Yarn Spinner, Ink, Level Instances + PCG…) | S23 (2026-11-02) | RESEARCH delivered (`~/workspace/life-sim-character-research.md`). Core pattern: clock → schedule → needs decay → walk to usable object → use it → relationship/mood/face change → save small records |
| E13 | Props — 30 SmutBase props + anal/rectal props (plugs, beads, gaping/stretching), neutral technical terms | S25 (2026-11-02) | LIST ONLY for the 30; Toybox 14 on disk, 13 EXPORTED-STAGED (landing + proof owed, not first exports); AnalHook landed |
| E14 | Island direction + HS2 teardown + v2 interaction UI (small, collapsible, minimal words) | S2 (2026-11-05 05:59) | STAGED only (`~/workspace/island-game-design/`, `~/workspace/integrated-rebuild/modules/island-interaction-ui.js` v2). Headed in-world check still owed before landing |
| E15 | No-lazy-label rule (a "No model yet" card is never a finished answer) | S27 (2026-11-03 09:44) | IN `~/AGENTS.md`. Governs every roster slot the menu shows |
| E16 | Headed browser for viewer/menu checks (industry-standard headed setup, not headless-only) | S15 (2026-11-03 10:45) | STANDING RULE. Headless harness screenshots are not proof |
| E17 | Menus v4 (windows, live world preview, GTA bounce, Invisible God) + Menus v6 (playable 7-lot world, NPCs, gold player figure) | S9 (2026-11-03 11:19) | LANDED v4 (HEAD aa5ecbde, cache v42) + v6 (HEAD 31055491, cache v44). BUT the live site on 2026-11-04 served an OLDER sandbox UI, not the dark-glass v3 look — the live/staged gap is itself an open item |
| E18 | GTA V story systems (prologue-as-tutorial, protagonist switch, minimap/GPS, heat, phone, radial wheel, mission retry) | S16 (2026-11-03 09:50) | PATTERN-ONLY wires named in the immersive-menus job. Wheel spec is §2d; the rest (minimap, heat, phone, missions) are named, not built |

---

## §3 — Reference table: game/pattern → what it does → how we rebuild it

All of these are PATTERN sources only. No game file, art, model, animation,
audio, line of dialogue, or verbatim code from any of them goes into
Physique Lab — privately or otherwise. Open-licensed material is used with
its licence noted per file.

| Game / pattern | What it does (measured, public footage/docs only) | How we rebuild it in our own code |
|---|---|---|
| Honey Select 2 | Menus really small and collapsible; action in focus 100% (S2). Dialogue box 60% W × 13–15% H, ~8% of screen, max 23 words; action buttons 14.5% W × 3.9% H, top-left stack, max 5; model/world focus ~92% | Left-docked small glass panels; dialogue strip 60% W × ~10% H, ≤12 words; max 5 actions per tab; stage shown as a dot, not a number |
| Koikatsu Party | Maker first; live character in the maker; talk UI 4 words, dialogue box 63% W × 25% H, 3 buttons ~11% W × 4% H | Maker with the live character visible while you shape her; live minis in select; talk UI kept to a few words |
| VR Kanojo | 5 words (YES/NO + bubble), 0 dialogue words in-game (voice only), face circles ~9% W, focus 100% | Minimal-words rule; voice-led where a voice exists; face/choice UI that never covers the model |
| VR Paradise | 7 words, 0 dialogue box, buttons 30% W × 14–15% H ×2, focus 100% | Big-button minimal pattern for simple choices |
| GTA V (story) | Prologue that is also the tutorial; protagonist switch between characters living in the same world; rotating minimap + GPS; wanted-heat Searching → Cooldown → Clear; diegetic phone; radial wheel; objective missions with checkpoint retry | Character wheel (§2d) + camera fly; prologue-as-tutorial for first play; minimap/GPS, heat, phone, missions named as pattern wires (E18) |
| Tomodachi Life: Living the Dream | Invisible god over islanders living their lives; you watch, nudge, direct; you are never a body in the world | Invisible god mode (§2c-3) — free god camera, direct the world, distinct from first-person |
| The Sims 4 | Create-a-Sim FIRST before any life; pick world/lot; Live Mode, clock runs, needs decay; first goal is the Aspiration's first step + keeping needs up | Maker-first option; life-sim needs/schedule (§2d); first sandbox goal finishable in minutes, then the world opens |
| Fortnite | Lobby with the locker character idling live; mode card + Ready; Spawn Island; Battle Bus | Live lobby character on the main menu (S20) — the model idles live before you press anything |
| Genshin / Honkai: Star Rail | Live-idle menu + team pick + quest marker | Live menu rotation (§2a) + roster/team pick; quest/first-goal markers |
| Street Fighter 6 / Tekken 8 | Live idle + pose showcase select; fight first after select; frame data 60 fps / 1 frame = 16.7 ms | Live select minis in real poses; fight stays secondary/tertiary, never a main-menu primary |
| Baldur's Gate 3 | Maker-first; Nautiloid tutorial; camp; party goal | Maker-first option; camp/world base as a living place; party = roster |
| Skyrim Special Edition | Compass strip; three-pool HUD; four-tab menu; categorised inventory + favourites; staged quest journal + world map + fast travel; eye/orbit camera | HUD/menus pattern (S13, S16): compass strip, bars, tabbed menus, journal/map/fast-travel as named wires |
| Lyra (Epic sample game) | Frontend main menu over a frontend level (Play / Settings / Quit, widgets on a stack); mode select, NOT character select; Experience loads async, gameplay starts only on OnExperienceLoaded; spawn manager picks a free Player Start; first goal is the mode goal | OUR start flow (E4): Boot → live Menu → live Select → Play → Tutorial Sandbox → First Goal → Free play. Lyra's flow is the pattern; our character select is our own addition |
| Elden Ring | Creation first; Church of Anticipation / Grafted Scion; optional Cave of Knowledge tutorial; Limgrave opens; Torrent first big unlock | Creation-first option; optional tutorial sandbox, skippable, never blocking free play |
| Cyberpunk 2077 | Lifepath + deep maker; lifepath prologue teaches move/shoot/drive before Night City opens | Maker depth + prologue-as-tutorial |
| Koikatsu Studio | Empty viewport → add characters → pose / FK-IK / gaze → face → stage/props → lights → cameras → timeline → save scene/pose/face separately | Studio mode pattern (already a menu in the app) |
| MPFB (MakeHuman for Blender) | Free body base: sliders, Rigify rigs, 13,380 verts, CC0 core, GPL code | Body side of build-a-bod (§2c-4) |
| GNM (Google GNM / GNM Studio / FaceCap) | Parametric head / face morphs (20 semantic params in WH's manifest; 52 morphs in the FaceCap reference) — see Conflict C4 | Face side of build-a-bod (§2c-4) |
| Unreal Mass + StateTree + Smart Objects | NPC crowds with schedules; state trees drive behaviour; Smart Objects are usable things in the world | Living-NPC runtime pattern for §2d (clock → schedule → needs → walk to object → use → save) |
| Yarn Spinner / Ink / Dialogic 2 | Dialogue as data (nodes/graphs), not hard-coded lines | Talk/Act dialogue layer for the island + NPC talk loops (no dialogue copied from any game) |

---

## §4 — Conflicts (both sides recorded, NOT silently resolved)

### C1 — Menu side: LEFT (Jay, 2026-11-05) vs BOTTOM-RIGHT (staged v2 UI)
- Jay (S1, 2026-11-05 ~07:56): "with the menus small and to the left".
- Staged v2 island-interaction UI (2026-11-05, `modules/island-interaction-ui.js`):
  panel docked **bottom-right**, 68% W × 46% H; dialogue strip bottom-centre.
- Earlier record: the live site's main menu had a **left** overlay panel
  (2026-11-04 walkthrough); the 2026-11-03 10:47 direction said "slim
  side/bottom control strips" (ambiguous — side OR bottom).
- **Flag:** the v2 panel placement must move to the left, or Jay must
  confirm bottom-right. Do not land v2 as-is against his latest word.

### C2 — Rotation interval: "15 to 3 seconds" — SETTLED
- Jay's verbatim words (S1): "swapping ever 15 to 3 seconds".
- CONFIRMED by Jay 2026-11-05 ~09:49 CST: every 15 to 30 seconds. Q1 settled.

### C3 — Default start: GOD FIRST (2026-11-05) vs CHARACTER FIRST (2026-11-03)
- Jay (S1, 2026-11-05): "u start as the omnisniscinet god by default".
- Jay (S9, 2026-11-03): the world "just bounces to whoever you pick, GTA 5
  style; or you can pick to be the omniscient invisible" — character-pick
  first, god as the alternative.
- The landed Game Start lab (E4) also runs character-first: Boot → live
  Menu → live Select → Play.
- **Flag:** the default flipped between Nov 3 and Nov 5. Jay must confirm
  god-by-default (Q2). Until then, build the mode switch so the default is
  one setting, not hard-coded.

### C4 — GNM referent: two records, possibly two things
- Record (i): the 2026-11-04 roster expansion identified Jay's "Google
  GNM" as **GNM Studio / FaceCap (MIT, 52 morphs)**.
- Record (ii): Western Heart has `tools/gnm/` — **Google GNM, Apache-2.0,
  parametric head, no skin texture/hair itself, weights fetch-on-demand** —
  plus a GNM-derived face-morph manifest (20 named semantic face params).
- **Flag:** these may be two different referents merged under one name.
  The build-a-bod face side must not be built until Jay (or the ORIGINAL-02
  job) confirms which GNM he means. See Q3. Licence also differs
  (MIT vs Apache-2.0) — record per file at pull time, never guess.

### C5 — "Real game code" vs the copy limit (Jay vs Muse — recorded, not adopted)
- Jay (S12, 2026-11-03 ~10:49; S1, 2026-11-05): "research how real games
  do it, wire it up from their code and files — menus and animations and
  such, and code, are not proprietary in pieces like Muse acts like they
  are"; "wired up from real game code and industry standard stuff not hand
  tooled". He re-asserted on 2026-11-05 ~05:59 that he wants the games'
  "exact code, files and systems" from the teardowns.
- Muse's limit (stands; Jay's contrary position is recorded as his, NOT
  adopted as Muse's rule): no commercial game code, models, art, audio,
  logos, or dialogue is copied into Physique Lab even privately; no
  leaked/cracked material; no paid items without Jay's separate approval.
  Agreed formulation used in this doc: **how it works** (ideas, behaviour,
  flow, timing, systems) can be studied closely and rebuilt in own code;
  literal copies stay out. Open-licensed code bases (Godot, Lyra UE-Only,
  Ren'Py, Three.js, Jolt) are used with licence per file.
- **Flag:** any implementer (including Grokbot) working from this doc must
  not treat Jay's "from real game code" as permission to lift commercial
  files. If a measured behaviour cannot be rebuilt without copying a
  protected asset, say so plainly with the exact blocker and rebuild the
  closest functional version in our own code instead of faking it.

### C6 — Menu size: v4 windows (86% W) vs HS2-measured small panels (~8% screen)
- Menus v4 landed all 27 menus as windows max 86% W × 78% H (HEAD
  aa5ecbde, cache v42).
- Jay's direction since (S2, S13, S1): menus really small, collapsible,
  action in focus 100%, game always visible, menus barely obstructing.
- **Flag:** the v4 window size is superseded by the HS2-measured targets
  in §2b. The v4/v6 menus still in the repo need resizing to the small
  left-docked glass panels — that resize is owed work, not a re-decision.

---

## §5 — Open questions for Jay (numbered, short — do NOT guess these)

- **Q1 — Rotation interval: SETTLED — every 15 to 30 seconds**
  (confirmed by Jay 2026-11-05 ~09:49 CST; his words were "15 to 3 seconds").
- **Q2 — Default start:** omniscient god by default (your Nov 5 word), or
  character-pick first with god as an option (your Nov 3 word + the Game
  Start lab flow)?
- **Q3 — GNM + MPFB:** which GNM do you mean — GNM Studio / FaceCap
  (MIT, 52 morphs) or the Google GNM parametric head in Western Heart's
  `tools/gnm/` (Apache-2.0)? And how should they combine — MPFB body +
  GNM face, or something else?
- **Q4 — Menu side:** left (your Nov 5 word) or bottom-right (the staged
  v2 panel)? Should the v2 panel move to the left?
- **Q5 — Rotation scope:** does the auto-swap run through ALL menus up to
  game start (your Nov 5 word), or only on the main menu? Does it stop the
  moment you press Play?
- **Q6 — Rotation roster:** favorites order first, or the full roster? Only
  characters with real life clips, or any loaded character (idle fallback
  labelled)?
- **Q7 — "Living their life":** should the rotated model be shown doing a
  real world activity (eating, working, playing — schedule life), or is an
  idle/breathing showcase enough for the first version?
- **Q8 — God modes:** are "omniscient god" (default) and "invisible god
  like Tomodachi" the same mode with two names, or two separate modes?
- **Q9 — "me them":** at the end of your Nov 5 character-creation sentence
  you wrote "create ur own character me them" — what did "me them" mean?
- **Q10 — God ↔ character switching:** can the god take over a living NPC
  mid-life and switch back to god, or is god vs character a choice made
  once at game start?

---

## §6 — Repo landing plan (for the parent — DO NOT push from this job)

- **Target paths in `mhvnsnt/physics-playground-pwa` (PRIVATE repo):**
  - `docs/game-design/main-menu-god-mode.md` (this doc)
  - `docs/game-design/main-menu-god-mode.json` (machine-readable companion)
  - `docs/game-design/` is a NEW directory under `docs/` — precedent:
    `docs/island-game-direction.md` and `docs/island-wiring/` landed the
    same way (island land push, 47 files); `docs/mocap-library/` and
    `docs/island-lust-research/` are the other design-doc homes.
- **Staged snapshot:** `~/workspace/main-menu-god-mode-land-push/` — the
  two files above under `docs/game-design/` plus `LANDING-MANIFEST.md`
  with a SHA-256 inventory. Text only, no binaries, no model files.
- **Push route:** parent runs `github push-files` when Jay is present to
  tap the card (cards expire after ~30 min untapped — the Top-100 fix-up
  push is the proof this works when he is present; the island + lust
  pushes are still staged for the same reason). Verify by read-back after
  the push (HEAD commit + remote file SHAs) and never claim landed before
  that verification.
- **MASTER-OWED gap found while writing this doc:** `MASTER-OWED.md`
  (335 entries, 2026-11-05) has NO entries for the menu rotation, the god
  modes, the character wheel, or the GNM+MPFB maker. This design creates
  four new owed items for the next sweep merge: (1) main-menu auto-rotation
  build, (2) god modes build (omniscient default + invisible god +
  embodied character), (3) GTA-style wheel + living-NPC system build,
  (4) GNM+MPFB maker build (blocked on Q3).
- **For Grokbot / implementers:** this doc is the source of truth for
  Jay's words on this design. Build against it, not against remembered
  summaries. The conflicts in §4 are flagged, not resolved — do not pick
  a side silently. The PR #50 "measured roster" work and the 84-GLB
  motion work should treat the rotation roster (§2a) and the wheel (§2d)
  as the consumers of whatever clips they produce: a clip only counts as
  "living" when it is measured moving on the model (arm angles, hip/leg
  motion, face moving where tracked), never when it is named like a life
  clip.

---

## Appendix — File index (where the mined material lives)

- `~/workspace/character-wheel-living-world.md` — GTA wheel + living-NPC
  design, 2026-11-02 (DESIGN ONLY; 5 completion items PARTIAL/BLOCKED).
- `~/workspace/island-game-design/HS2-UI-TEARDOWN.md` — measured menu
  sizes for HS2 / Koikatsu / VR Kanojo / VR Paradise (public footage
  only); `HS2-TEARDOWN-HS2.md`, `HS2-TEARDOWN-OTHERS.md`.
- `~/workspace/island-game-design/DESIGN.md` — island direction v0.1
  (Boot → menu → character select → play → live world; GLB stagger rule).
- `~/workspace/progress-list-2026-11-03.md` — the percentages list Jay
  ordered on 2026-11-03 ~11:19 (superseded by MASTER-OWED.md).
- `~/workspace/everything-owed/MASTER-OWED.md` — 335 entries, 2026-11-05
  (no menu/god/wheel/maker entries yet — see §6).
- `~/workspace/life-sim-character-research.md` — life-sim top 10 + MPFB
  character pipeline, 2026-11-02.
- `~/workspace/photo-to-model-top-way.md` — photo-to-model route, 2026-11-02.
- `~/workspace/daz-3d-top-10-tools.md` — Daz top-10, 2026-11-02.
- `~/workspace/facs-wiring/` — FACS tables + converter + tests (staged).
- `~/workspace/integrated-rebuild/modules/island-interaction-ui.js` —
  v2 small-panel UI (staged; docked bottom-right — see Conflict C1).
- `~/workspace/integrated-rebuild/modules/island-interaction.js` —
  interaction systems (stages, Talk/Act/Gift/Studio), unchanged by v2.
- Memory records: `~/memory/2026-11-02.md` (L226, L236, L364, L424),
  `~/memory/2026-11-03.md` (L394, L402, L426, L432, L509, L533, L602, L787,
  L856, L862, L894), `~/memory/2026-11-04.md` (L36, L430, L817, L841, L987,
  L996, L1029, L1044, L1136, L1138, L1155, L1407), `~/memory/2026-11-05.md`
  (L12, L14, L52, L58, L66), `~/MEMORY.md` (L68, L89, L93, L114).
