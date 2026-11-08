# Physique Lab — Island Game Design

**Status: DESIGN ONLY, staged. No code built, no game file touched, nothing landed.**
**Date:** 2026-11-04. **Direction (Jay's words, in substance):** a mix of Honey Select 2 Libido DX and Monster Girl Island: Prologue, on top of the Lyra base — with OUR characters and a Sims-like story. An island where everyone is secretly horny and sexually frustrated, nobody knows it, and the player slowly adventures and unlocks it. Each character's lust gets deeply activated through acts and interactions, slowly, until she is insatiable.

**How to read this doc:** plain words first, numbers where a number decides something. Anything marked **OWED** is not measured, not built, or not in a file yet — the build agent must not fake it, fill it in, or present it as done. Personalities in §3 are **assigned game-design roles** (authored for this game), not facts measured from the model files. Only the rig/face facts next to each name are measured.

**Sources used:** `~/workspace/mature-faces-actions/ACTS-CATALOG.md` (40 motions: 6 TRACKED / 22 AUTHORABLE / 12 OWED + 1 method), `~/workspace/mature-faces-actions/CATALOG.md` (31 face/body entries: 21 TRACKED / 6 AUTHORABLE / 4 OWED), `~/workspace/nsfw-games-research/catalog.md` (103-item roster), `~/workspace/integrated-rebuild/` (`index.html`, `world.html`, `modules/roster-data.js`, `modules/idle-life.js`). Pattern sources are studied and rebuilt in our own code — never copied assets, code, dialogue, or characters. All characters are adult; private non-commercial use only.

---

## 1. Mix table — what comes from where, and how it works in OUR code

| System | Comes from | How it works in OUR code (concrete) |
|---|---|---|
| Boot → menu → character select → play → live world | Lyra (base flow) | Keep the staged flow exactly as it is in `integrated-rebuild/index.html`: tap-to-start boot over the live world, one small menu panel at the edge, live 3D character select (carousel, one tap swaps, no reload), then play. The island is a new world inside this flow, not a new flow. |
| Character maker (body, face, outfit, hair) | Honey Select 2 Libido DX | Extend the staged Studio/Maker panel (`studio-panel`: Body / Face / Outfit / Pose buttons). Sliders drive OUR models' own controls only: Adri's Body Shape morph system; Qhala's 1,463-bone rig face controls; Kiriko's bone-driven face. No HS2 sliders, values, or presets copied. Maker edits save to the save slot, not to the original model file. |
| Personalities — each girl reacts her own way | Honey Select 2 Libido DX | One personality record per character (§3). It is data, not dialogue: a table of reaction weights (shy/forward, teasing/serious, how fast she warms up) that picks which face combo (C2 pout, C3 grin, K3 teasing look) and which idle speed she uses at each lust stage. No copied lines; all talk text is written fresh for this game. |
| Situations / positions | Honey Select 2 Libido DX | Situations are built from OUR acts catalog only (§5). A situation = a place on the island + a pose/posture + an act from the catalog + a face combo. Nothing is a situation until its act entry is at least AUTHORABLE; OWED acts (all of P1–P5, S1–S3) cannot be a required unlock. |
| Studio / photo mode — free camera, lights, posing | Honey Select 2 Libido DX | §7. Own code on top of the staged Three.js world: orbit camera, light sliders, pose picker, save-a-photo. Same engine as the game, not a separate app. |
| Open-world island to walk around | Monster Girl Island: Prologue | §2. One connected island, five areas, walk paths between them, no loading screen per area. Built in our own Three.js world (`world.html` pattern: one canvas, drag to look, pinch to zoom), not MGI's map or art. |
| Map screen (player + girls + shops + events) | Monster Girl Island: Prologue | §2, map spec. Phone-style map: tap the map button (M key on keyboard, map button on phone), island drawing with live dots. Dots move because characters follow their daily schedules (§6). |
| Walk / run toggle | Monster Girl Island: Prologue | D-pad already in the staged build; add a run toggle (Left Ctrl on keyboard, hold-to-run button on phone). Walk = normal speed, run = ~1.8× walk, drains the Stamina bar already on the HUD. |
| Shops and events | Monster Girl Island: Prologue | §2. Shops sell gifts and outfits for the gift/talk loop (§5–§6). Events are timed spots on the map (a girl is at the lake at sunset, a shop sale on a day). Shops and events are our own places and our own characters — no MGI shop or event copied. |
| Monster-girl characters (elves, kitsune, mermaids, androids) | Monster Girl Island: Prologue | Our anthro models fill this side: Pond (frog girl — green frog feet, dark green hair) is the first anthro islander. Human models are the village side. No MGI character, species design, or name is reused; a model only counts as an islander once her own file is in the build (§9). |
| Daily life — routines, needs, relationships, schedules | The Sims | §6. Each character has a day plan (where she is, when), needs that rise and fall (energy, mood, comfort, lust — lust is the hidden one, §4), and a relationship meter with the player that gates what she will do. The world keeps running while menus are open (Sims Live Mode pattern: one small panel, world visible behind it). |
| Learn from its failure, don't copy it | Monster Girl Island: Prologue (abandoned/unfinished) | MGI was left unfinished. Our guardrail: ship one complete loop first (meet Adri → first stage change, §8) before adding a second area or a second character's later stages. No area, shop, or stage is added half-built. Staged vs landed is reported honestly, always. |
| Menus, HUD, input, camera | Lyra + staged build | Keep what exists: top bar (Pause, clock Day N · time, Menu, Settings, Save), HUD bars (Health / Magic / Stamina), compass strip, D-pad, bottom nav (Home / Pick / Studio / Activities). Island additions (map button, run toggle, lust hints) join the existing HUD as small edge items — never a full-screen wall of text. Fight stays a secondary activity under Activities, never a main-menu item. |

---

## 2. Island map

The island is one connected place the player walks across. No fast-travel at first — walking is how the player meets people. Five areas, in a ring so the player can always find their way back to the village.

### Areas

| Area | What it is | Who is usually there | Event spots |
|---|---|---|---|
| **Village** | Home base. Houses, the square, the notice board. | Everyone passes through; Adri lives here. | Notice board (daily jobs / hints), village square (group event spot). |
| **Lake** | Calm water, dock, reeds. Quiet talk spot. | Qhala, Melanie Hazelton. | Dock at sunset (timed talk event), lakeside bench. |
| **Forest** | Trees, paths, clearings. The wild side of the island. | Pond, Kasumi. | Forest clearing (Pond's spot), old shrine path. |
| **Beach** | Sand, shore, rock pools. Open sky, bright light. | Kiriko Original, Jessy. | Rock pools (daytime event), beach fire (evening event). |
| **Hills / Lookout** | High ground, the old lookout, wind and a big view. | Daldri, Conduit, Chun-li Summer. | Lookout at sunrise (timed event), hill path (walk-and-talk route). |

### Shops (all in the Village unless said)

- **General store** — gifts (small: flowers, snacks; big: keepsakes). Gifts are the gift interaction (§5). Stock changes daily.
- **Clothing shop** — outfits for the maker (§1). Outfits are our own; buying one unlocks it in Studio for that character.
- **Café** — sit-and-talk spot. Talking here counts double for the first talk of the day (§8 numbers).
- **Beach stall** (Beach) — seasonal gifts, only open in the daytime.

### How the player moves

- **Walk:** D-pad / arrow keys / on-screen stick. Normal speed. Default.
- **Run:** Left Ctrl (keyboard) or hold the run button (phone). ~1.8× walk speed, drains Stamina (HUD bar already exists); when Stamina hits 0 the player drops back to walk until it recovers.
- **Paths:** dirt paths join Village → Lake, Village → Forest, Village → Beach, Beach → Hills, Forest → Hills. Walking a path takes roughly 30–60 seconds of real time; running halves it. No loading screens between areas — one world, the camera follows.
- **Compass:** the staged compass strip stays ("▲ N · 0° · Home ◆ Practice cave ▲ ● You are here") and gains island markers (Lake, Forest, Beach, Hills) as the player discovers them. Undiscovered areas show as "?" until first visited.

### Map screen spec

- **Open:** map button in the top bar (phone) or M key (keyboard). Pauses the world clock while open (Sims-style: life waits while you plan).
- **Shows, live:** (1) player dot ("You are here"), (2) a dot per character, in her colour, at her real current spot from her schedule (§6) — a dot is never faked; if a character's schedule is OWED, her dot shows "?" until her schedule is authored, (3) shop markers (open shops lit, closed shops dim), (4) event markers (a star on any timed event happening now or within the next in-game hour).
- **Tap a marker:** shows that place/character's name and one plain line ("Qhala is at the Lake until sunset"), plus a "Walk there" button that draws the path on the map and points the compass at it. Tapping does not teleport the player.
- **Fog:** areas the player has never visited are dimmed, not hidden — the shape of the island is always visible so the player never feels lost.

---

## 3. Character roster — personality + hidden-lust profile per character

**Read first:** personalities below are assigned design roles for this game — they are choices for the build agent, not claims about the model files. What IS measured is listed under "File facts" per character. Where a personality needs a face or motion the catalog says is OWED, that tell is marked OWED and the character uses the nearest TRACKED tell until it exists. Favorites order: Adri, original Kiriko, Qhala, Daldri, Conduit, Melanie Hazelton, Jessy, Kasumi, Chun-li Summer. Pond is listed fourth in build order (after the top three) because she is the first anthro islander.

**Tells key (applies to every character):** at each stage her idle motion, expressions, and reactions visibly change. The face codes are from the catalogs: F = single face, C = face combo, G = look, K = build/peak combo, B = head/body action. TRACKED tells work now; AUTHORABLE tells need an authored layer (labelled as authored); OWED tells do not exist yet.

### Adri — first favorite, the warm one
- **File facts:** thick, Diffeomorphic-based, Body Shape morph system, Dynamic Physics jiggle option. Face mapping 47 mapped / 4 candidate / 1 unmapped (FULL). Tongue chain 18 bones. Phone GLB `Adri_phone.glb` 81.4 MB, 727 joints, clip `AUTHORED_idle_60` — PROVISIONAL (side-by-side Blender proof owed before landing).
- **Personality (plain words):** warm, open, easy to talk to. She likes the player quickly and shows it. She is the tutorial character: the first person the player really meets.
- **Starting stage:** Unaware (0–19), but warms fast — her unlock costs are the lowest (§8).
- **What unlocks each stage:** talk and gifts mostly; she does not need acts to reach Awakened. Curious: 3 talks + 1 gift. Awakened: +4 talks, +2 gifts, 1 shared act. Frenzy: +6 acts/interactions, 1 studio session. Insatiable: +8 acts, all in later stages, plus her final event (OWED — event not written yet).
- **Tells:** Unaware — normal idle (`AUTHORED_idle_60`), smile F19, blink on measured timing (median 2.17 s between blinks). Curious — smile comes quicker, gaze holds a beat longer (G1 side-gaze, AUTHORABLE), pout C2 when teased. Awakened — hip sway B4 (TRACKED) in idle, lip part F18, brow raise F14 when the player gets close. Frenzy — pleasure-build K1 (AUTHORABLE: brow + look-up + jaw rising over 2–5 s), half-lidded hold G4 (AUTHORABLE), breathing faster (S6 proxy OWED — until then, chest scale is NOT claimed; use faster idle speed instead). Insatiable — peak + decay K2 (AUTHORABLE), dazed-after K4 (AUTHORABLE), seeks the player out on her schedule instead of waiting to be found.

### Original Kiriko — second favorite, the cool one
- **File facts:** creator SultryRenders. Genesis + Rigify rigs, bone-driven face. Face mapping 47/4/1 (FULL). Tongue chain 19 unique bones. Phone GLB `Kiriko_phone.glb` 43.5 MB, 624 joints, clip `AUTHORED_idle_60` — PROVISIONAL (joint count conflicts with earlier audit figures 123/253 — re-verify against the original blend before landing).
- **Personality (plain words):** cool, calm, hard to read. She watches before she trusts. Slow to warm up, and when she does it means more.
- **Starting stage:** Unaware. Her unlock costs are the highest of the first three — she is the slow-burn route.
- **What unlocks each stage:** Curious: 5 talks (gifts alone do not move her). Awakened: +5 talks, 1 gift she actually likes (OWED — liked-gift list per character not written yet), 1 shared act. Frenzy: +8 acts/interactions. Insatiable: +10 acts plus her final event (OWED).
- **Tells:** Unaware — still idle, small smile F19 only, gaze straight ahead. Curious — brow raise F14 (TRACKED, her main tell — she raises one brow when interested), teasing look K3 (AUTHORABLE). Awakened — eye roll G12 (TRACKED) when flustered (her tell is that she looks away UP, not down), lip bite G7 (AUTHORABLE). Frenzy — K1 build, jaw drop F6 (TRACKED), head tilt back B2/S5 (AUTHORABLE). Insatiable — K2 + K4, gaze-up combo C4 (TRACKED), she starts talks herself.

### Qhala — third favorite, the bright one
- **File facts:** creator AnnoAD. 1,463-bone original rig, best face rig in the collection. Face mapping 48/4/0 (FULL — the most complete). Tongue chain tongue00–14 (best chain). Phone GLB `Qhala_complete.glb` 29.5 MB, 3 clips incl. `QHala_AUTHORED_LIFE_v01` — the proven staged file, NOT provisional. She is the load-order first (§9).
- **Personality (plain words):** bright, curious, full of energy. She asks questions, she laughs easily, and she notices everything. Her face shows every feeling first.
- **Starting stage:** Unaware. Medium unlock costs.
- **What unlocks each stage:** Curious: 3 talks + 1 gift. Awakened: +4 talks, +1 gift, 1 shared act. Frenzy: +6 acts/interactions, 1 studio session. Insatiable: +8 acts plus her final event (OWED).
- **Tells:** Unaware — grin/laugh combo C3 (TRACKED), lively idle, fast blinks on measured timing. Curious — eye wide F13 (TRACKED, weak channel — use small), brow raise F14 at full strength. Awakened — lip pucker F3 (TRACKED, peaks to 0.98), hip sway B4, hand-to-hair B6 (TRACKED). Frenzy — K1 build (her brow + look-up channels are the strongest measured in the library), tongue out G9/G10 (AUTHORABLE — tongue reads only with parted jaw, per the proven Qhala rule), eye roll sustained G13 (TRACKED). Insatiable — K2 + K4, dazed hold G4; because her face rig is the most complete, she is the reference character for testing every new face tell before it goes to anyone else.

### Pond (Tsuyu Asui) — first anthro islander, the calm frog girl
- **File facts:** creator leonite. Original 224-bone rig, black thigh boots with gold trim, green frog feet, dark green hair, brown goggles. Face mapping 43/8/1 (FULL). Tongue chain 17 bones. Rebuilt boots file exists (Pond boots proof, 2026-11-04). NOT in the staged roster table (`roster-data.js` lists 9 favorites; Pond has no phone GLB in `integrated-rebuild/models/`) — phone GLB OWED, verify from the rebuilt boots file before she can be selected.
- **Personality (plain words):** calm, steady, dry sense of humour. She says plain things in a flat voice and means them. She lives in the Forest and the Lake edge; she is the island's quiet watcher.
- **Starting stage:** Unaware. Medium-slow costs; she trusts actions more than words.
- **What unlocks each stage:** Curious: 4 talks. Awakened: +3 talks, +2 gifts, 1 shared act (a walk, not a sit-down talk — Forest path). Frenzy: +7 acts/interactions. Insatiable: +9 acts plus her final event (OWED).
- **Tells:** Unaware — flat, steady idle; blink on measured timing; almost no brow movement. Curious — gaze down G2 (AUTHORABLE), small smile F19. Awakened — lip part F18 held, brow relaxed G16 (AUTHORABLE — read as brow staying low while jaw opens), hip sway B4. Frenzy — K1 build (slow attack — hers builds slower than anyone's, 4–5 s), tongue out G9 (AUTHORABLE; 17-bone chain), head tilt back B2 (AUTHORABLE). Insatiable — K2 + K4; her stillness breaks — she moves first, she seeks the player. Nose wrinkle F16 is OWED on all models except a Pond candidate (unverified) — do not use it as a tell until the deformation test passes.

### Daldri — fourth favorite, the strong one
- **File facts:** creator Daldri. Face mapping 42/9/1 (FULL). Tongue chain 13 + 3 metarig bones. GLB on disk has 0 animation clips — idle clip OWED from the rig-motion pass; not playable in the staged build.
- **Personality (plain words):** strong, direct, physical. She likes doing things over talking about them. She respects effort and notices when the player keeps showing up.
- **Starting stage:** Unaware. Medium costs; acts count more for her than talks do.
- **What unlocks each stage:** Curious: 3 talks + 1 shared act. Awakened: +3 talks, +3 acts. Frenzy: +7 acts/interactions. Insatiable: +9 acts plus her final event (OWED).
- **Tells:** Unaware — strong upright idle, frown F20 (TRACKED, thin — 157 carries it) when thinking, not when angry. Curious — brow lower G15 (TRACKED, rare — her thinking face), gaze to the side G1. Awakened — lip suck G8 (TRACKED via 151), hip sway B4, arch B3 (TRACKED). Frenzy — K1 build, jaw drop F6, head tilt back B2. Insatiable — K2 + K4. Cheek raise F17 / flushed cheek G5 OWED (cheekSquint reads 0.0 everywhere) — her "flushed" tell must wait for the mesh cheek measurement (§9 gaps), never faked with a smile.

### Conduit — fifth favorite, the strange one
- **File facts:** creator lacoux3d. GLB on disk has 0 animation clips — idle clip OWED; not playable in the staged build. No face-mapping numbers recorded in the catalogs for Conduit — face coverage OWED, measure before assigning face tells.
- **Personality (plain words):** strange, quiet, a little apart from everyone else. She lives up on the Hills and watches the island. She is hard to find and harder to read — the discovery character.
- **Starting stage:** Unaware. Slow costs; finding her is half the unlock (she is often not where the map says — her schedule is the puzzle).
- **What unlocks each stage:** Curious: find her 3 times + 2 talks. Awakened: +4 talks, +1 gift, 1 shared act. Frenzy: +7 acts/interactions. Insatiable: +9 acts plus her final event (OWED).
- **Tells:** Unaware — still, distant idle. Curious — gaze to the side G1, brow raise F14. Awakened — lip part F18, gaze down G2. Frenzy — K1 build, half-lidded G4. Insatiable — K2 + K4. **OWED gate:** until her face mapping is measured, her tells use only the generic idle-life driver (breathing, sway, blink) plus whatever face controls are verified — no face tell is assigned from an unmeasured rig.

### Melanie Hazelton — sixth favorite, the proper one
- **File facts:** creator MsLewd. Only action found is `LBF RIGAction`, content unverified — identification + idle clip OWED; not playable in the staged build.
- **Personality (plain words):** proper, polite, put-together on the outside. She keeps everything tidy — including feelings she does not admit to. The gap between her manners and what she wants is the whole route.
- **Starting stage:** Unaware. Medium costs; talks and gifts move her most.
- **What unlocks each stage:** Curious: 4 talks + 1 gift. Awakened: +4 talks, +2 gifts, 1 shared act. Frenzy: +6 acts/interactions. Insatiable: +8 acts plus her final event (OWED).
- **Tells:** Unaware — neat idle, polite smile F19, pout C2 when embarrassed. Curious — brow raise F14, lip bite G7 (AUTHORABLE). Awakened — lip suck G8, gaze down G2, hand-to-face B6. Frenzy — K1 build, jaw drop F6, eye roll G12. Insatiable — K2 + K4. **OWED gate:** no idle clip exists, so she cannot appear in the world at all until the `LBF RIGAction` identification + idle clip are done — she is not a dot on the map before then.

### Jessy — seventh favorite, the playful one
- **File facts:** creator SussyNSFW. Face mapping 10 mapped / 21 candidate / 21 unmapped (LIMITED), morph face, zero tongue bones. Phone GLB REJECTED on record (T-pose arms) — re-pose fix from the original blend OWED. Brow inner-up unmapped; roll/press unmapped.
- **Personality (plain words):** playful, teasing, always joking. She flirts as a joke first — and the joke stops being a joke as she warms up.
- **Starting stage:** Unaware. Low-medium costs; she is easy to talk to, slower to trust.
- **What unlocks each stage:** Curious: 3 talks. Awakened: +4 talks, +1 gift, 1 shared act. Frenzy: +6 acts/interactions. Insatiable: +8 acts plus her final event (OWED).
- **Tells:** Unaware — grin C3, lively idle, teasing look K3 (partial — brow inner-up unmapped on Jessy, so her K3 uses smile + side-gaze + head tilt only). Curious — pout C2 (TRACKED), lip pucker F3 (morph candidate). Awakened — lip part F18 (via Mouth Open morphs), hip sway B4. Frenzy — jaw drop F6, eye roll G12 (via eye bones), head tilt back B2. Insatiable — K2 + K4 with the jaw/eye parts only. **Hard limits (never faked):** no tongue tells at all (zero tongue bones — G9–G11, O8, C1 are OWED on Jessy, never substituted with a morph); no cheek tells; no brow-inner tells. Her Frenzy/Insatiable reads through jaw, eyes, hips, and idle speed instead.

### Kasumi — eighth favorite, the graceful one
- **File facts:** creator Arhoangel. Face mapping 42/9/1 (FULL). Tongue chain 15 bones. GLB on disk has 0 animation clips — idle clip OWED; not playable in the staged build.
- **Personality (plain words):** graceful, quiet, careful with every move. She is polite to everyone and close to almost no one. She opens up slowly and completely.
- **Starting stage:** Unaware. Medium-slow costs.
- **What unlocks each stage:** Curious: 4 talks + 1 gift. Awakened: +4 talks, +1 gift, 1 shared act. Frenzy: +7 acts/interactions. Insatiable: +9 acts plus her final event (OWED).
- **Tells:** Unaware — graceful idle, small smile F19, measured blink. Curious — brow raise F14, gaze to the side G1. Awakened — lip part F18, lip suck G8, hip sway B4. Frenzy — K1 build, tongue out G9 (AUTHORABLE), eye roll G12. Insatiable — K2 + K4. Her tells are the smallest in the cast — the player has to watch closely, which is the point of her route.

### Chun-li Summer — ninth favorite, the bright athlete
- **File facts:** creator lacoux3d. GLB on disk has 0 animation clips — idle clip OWED; not playable in the staged build. No face-mapping numbers recorded in the catalogs for Chun-li Summer — face coverage OWED, measure before assigning face tells.
- **Personality (plain words):** bright, strong, always moving. She trains on the Beach in the morning and she is competitive about everything, including flirting. High energy, direct.
- **Starting stage:** Unaware. Low-medium costs; shared acts (training, walks) move her fastest.
- **What unlocks each stage:** Curious: 3 talks + 1 shared act. Awakened: +3 talks, +3 acts. Frenzy: +7 acts/interactions. Insatiable: +9 acts plus her final event (OWED).
- **Tells:** Unaware — energetic idle, grin C3, fast movement. Curious — eye wide F13, brow raise F14. Awakened — lip pucker F3, hip sway B4, hand-to-hair B6. Frenzy — K1 build, jaw drop F6. Insatiable — K2 + K4. **OWED gate:** same as Conduit — until her face mapping is measured, only the generic idle-life driver plus verified controls.

---

## 4. The hidden-lust system

One meter per character, 0–100. It is called **lust** in this doc and in the code (`lust` 0–100, integer). It is **hidden from the player at first and revealed progressively** — the player should feel the change before they can see a number.

### Stages and thresholds

| Stage | Lust | What it means (plain words) |
|---|---|---|
| **Unaware** | 0–19 | She does not know she wants anything. She is just living her life. |
| **Curious** | 20–39 | Something is stirring. She thinks about the player more than she admits. |
| **Awakened** | 40–59 | She knows. She wants, and she starts to show it. |
| **Frenzy** | 60–84 | Wanting is most of what she thinks about. She seeks the player out. |
| **Insatiable** | 85–100 | End state. She always wants more, and she says so. This is the top — there is no stage after it. |

### What the player sees (progressive reveal)

- **Unaware:** nothing about lust is shown. No meter, no hint, no word. The player only sees her normal behaviour.
- **Curious:** one plain hint appears in her talk panel, e.g. "She seems restless lately." No number, no meter, no stage name.
- **Awakened:** the stage name appears ("Awakened") in her character card, still no number.
- **Frenzy:** a meter bar appears (no number on it). Her map dot changes colour so the player can find her.
- **Insatiable:** the full number appears (e.g. "Lust 91") and her card shows the stage name in full. Only then is the system fully visible.

### Rules (non-negotiable)

- **Slow and earned, never instant.** No single interaction moves the meter more than +6. No gift, act, or event jumps a stage on its own. A stage change always needs repeated contact over more than one in-game day (§8 numbers).
- **Decay:** lust falls slowly when the player ignores a character: −1 per in-game day with no interaction, never below the bottom of her current stage (a stage, once earned, is kept — she does not forget, she just cools down inside the stage).
- **One meter per character.** There is no shared "island lust" meter. The island secret is that EVERYONE has one — the player discovers that one character at a time.
- **Needs gate:** if a character's other needs are low (tired, unhappy — §6), lust gains are halved. She has to be looked after, not just used. This is the Sims half of the mix doing its job.
- **Stop/consent controls always on top.** Every act and interaction screen has a visible Stop button that ends the scene at once and returns to the world. No scene continues past a stop. This is a standing rule from the research catalog, not optional.

---

## 5. Act / interaction system

Four interaction types. Every one is chosen from a small panel while the world keeps running behind it (Sims Live Mode pattern: one small panel, world visible, never a full-screen menu).

### Interaction types

| Type | What the player does | Lust effect | Notes |
|---|---|---|---|
| **Talk** | Pick a topic, she answers. | +1 to +2 per talk (first talk of the day +2, later talks +1). | Topics are written fresh for this game. Talk is the only interaction that works at Unaware for every character. |
| **Act** | Do a shared act together — a walk, a dance, a pose, a scene from the acts catalog. | +2 to +6, by act and by stage (§5 mapping below). | Acts need the right stage: early acts at Curious, deeper acts at Awakened and up. An act the character is not ready for is refused gently and gives +0 — never forced. |
| **Gift** | Give something from the shops (§2). | +1 (small gift) to +3 (a gift she likes). | Liked-gift list per character is OWED — until it is written, every gift gives +1 and no gift gives +3. Never guess what she likes. |
| **Studio** | Open Studio mode with her (§7): pose her, change her outfit, take a photo. | +2 per session, only from Awakened up. | Studio before Awakened gives +0 (she is not comfortable posing yet) — the button is there but she declines politely. |

### Which acts map to which stage progress

Acts come from `ACTS-CATALOG.md` (40 motions) and `CATALOG.md` (31 entries). The rule: **a stage can only be progressed by acts that are at least AUTHORABLE; TRACKED acts are the reliable core; OWED acts are never required for a stage.**

| Stage progress | Acts that drive it (catalog IDs) | Status rule |
|---|---|---|
| Unaware → Curious | Talk-driven only, plus face tells as flavour: smile F19, brow raise F14, pout C2 (all TRACKED). No body act required. | TRACKED only. |
| Curious → Awakened | Hip sway B4, hand placement B6, gaze looks G1/G2, teasing look K3, lip pucker F3, lip part F18/G6 (all TRACKED or AUTHORABLE). Shared acts: walk together, dance (rhythm from B4). | TRACKED + AUTHORABLE. |
| Awakened → Frenzy | Pleasure-build K1, eye roll G12/G13, jaw drop F6, lip suck G8, lip bite G7, arch B3, head tilt back B2/S5 (TRACKED + AUTHORABLE). Solo acts S1–S3 are OWED — they are NOT in this row; the player cannot be asked to do them until a dedicated clip exists. | TRACKED + AUTHORABLE. |
| Frenzy → Insatiable | Peak + decay K2, dazed-after K4, half-lidded hold G4, tongue work G9–G11 / F8 / C1 (AUTHORABLE, tongue chain required — Jessy excluded, see §3), oral fill/hold/release O1–O3/O9 (AUTHORABLE, jaw + hand-keyed timing; cheek proxy OWED). Two-person acts P1–P5 are OWED — they are NOT required for Insatiable; the Frenzy → Insatiable path must be completable with K2/K4 + solo AUTHORABLE acts alone until a two-person clip is tracked. | AUTHORABLE-led; OWED acts excluded from requirements. |
| Insatiable (staying there) | Any act at +1 to +2 (maintenance). Decay (§4) is the only pressure. | Any TRACKED/AUTHORABLE act. |

### Timing / rhythm rules (from the catalogs — these are measured or stated starting values, not guesses)

- **Build (K1):** attack 2–5 s from neutral to peak, hold at peak, then K2. Adri builds in ~2–3 s, Pond and Kiriko in ~4–5 s (their personalities are slower). Never a 0-second jump to peak.
- **Peak + decay (K2):** decay 0.5–2.0 s back toward neutral; blink rate recovers first, jaw closes last (starting hypothesis from the catalog — verify against a real peak clip before tuning it, do not hard-code it as fact).
- **Blink:** from measured data — closure median 0.167 s, between-blink interval median 2.17 s (IQR 1.27–4.20 s), 76% single / 17% double / 8% triple+. Blink timing comes from this measured pattern (`idle-life.js` blink driver), never invented. During Frenzy/Insatiable, blink rate slows (longer gaps) — that is the G4/K4 dazed read.
- **Rhythm (acts):** cycle rate read from hip-centre oscillation peaks (P4/P5 method). A rhythm act shows its tempo: slow → fast shifts are the escalation inside one act. Tempo-shift segments are OWED in every context — until one is tracked, tempo is set by the authored act (labelled authored) and does not change mid-act.
- **Two-person rule (P6 method, non-negotiable):** the tracker is single-subject — one pose track, one face track, lead subject only. A continuous two-person shot never yields two clean tracks. Split by cut first; verify lead stability by hip-centre x range; hand-key any contact-timing rows from frames, labelled HAND-KEYED with frame ranges; never average two subjects' measurements.
- **Face + body pairing:** a body act without its face layer is half an entry (S1 rule). Every act in the game ships with its face combo listed; if the face layer is OWED for that act, the act ships face-less and says so, never with a borrowed face.

---

## 6. Life-sim layer (Sims pattern, rebuilt in our code)

### Daily routines
Each character has a day plan: home → work/spot → meal → leisure spot → home. The plan is a list of (place, start time, end time) — the NPC life driver already in `idle-life.js` (`createNPCLife`: dwell at a spot, walk waypoints, dwell again) is the code shape for this; the schedule table is the data it reads. **OWED:** no character's schedule table is written yet. Until it is, a character stands at her home area (Village for Adri, Lake for Qhala, Beach for Kiriko, Forest for Pond) and does not roam — she is never placed somewhere her schedule does not say.

### Needs (0–100 each, plain words)
- **Energy** — falls through the day, restored by rest/sleep. Low energy halves lust gains (§4).
- **Mood** — rises with talks, gifts, and fun; falls when ignored. Low mood halves lust gains.
- **Comfort** — food, rest, a nice place. Falls slowly; restored at home, the café, or the lake.
- **Lust** — §4. Hidden at first, rises only through the player. It is a need the player discovers, not one the character talks about at Unaware.
- Needs tick on the in-game clock (already in the staged HUD: "Day 3 · 9:01"). One in-game day is the unit for decay and for "first talk of the day" bonuses.

### Relationship meter (separate from lust)
- **Relationship 0–100**, visible from the start as hearts (Stardew pattern from the catalog: one heart row per person, capped milestones, readable at a glance, no numbers wall). Relationship rises with ANY kind contact (talk, gift, act, studio); lust rises only with the right kind at the right stage.
- Relationship gates: talk works at any relationship; gifts need 10+; shared acts need 25+; studio needs 40+ (and Awakened lust, §5); the final event per character needs 75+ and Insatiable.
- Relationship never falls from a refused act — a refusal costs nothing, so the player can try without fear. It falls only if the player ignores a character for 3+ days (−2/day).

### Schedules per character (shape — content OWED)
Each schedule is a table, e.g. Adri: Village home (night) → Village square (morning) → Café (midday) → Lake (afternoon) → Village home (evening). The exact times per character are OWED — they are written when each character's idle clip lands, because a schedule is only real when she can actually be seen walking it. The map (§2) reads the same table, so map dots and real positions can never disagree.

---

## 7. Studio mode spec

Built on our own code, on top of the staged Studio/Maker panel and the Three.js world. Same character, same world — Studio is a mode, not a separate app.

- **Entry:** Studio button (bottom nav) or the Studio interaction (§5). The character stays in view while you work; tools sit at the edge, never over her (staged `studio-panel` rule).
- **Free camera:** drag to orbit, pinch/scroll to zoom, two-finger drag to pan. Camera limits: never inside the model, never below the floor. Presets: Front, Side (profile), Close-up (face), Full body. One tap per preset.
- **Lighting control:** three sliders, plain words: Brightness, Warm/Cool, and one movable light (drag the light dot around her). Default is bright, well-lit, plain background (standing rule: no dark/moody lighting unless Jay asks for that specific shot). A "dark" preset exists but is off by default and labelled as a choice, not the look.
- **Posing:** pose picker with poses from OUR clips and authored poses only. List shows the pose name + which catalog entry it uses (e.g. "Hip sway — B4 TRACKED"). A pose whose entry is OWED is not listed. Poses never use another game's pose data.
- **Face:** face picker using the catalog entries she can actually drive (her mapping row: FULL models get the full list; Jessy gets the morph-safe subset; Conduit/Chun-li get only verified controls). Sliders are 0–1 with the catalog intensity envelope (attack/hold/decay, §5) — a face is set as a pose with a hold time, not a snapped value.
- **Maker (body/outfit/hair):** Body sliders drive her own morphs (Adri Body Shape system first; other models only where a morph system is verified — OWED elsewhere). Outfit picker lists outfits owned from the clothing shop (§2). Hair/accessories only from her own file's included parts (own-rig rule: everything the file brings is preserved and wired; nothing from another character substituted).
- **Photo:** "Take photo" saves a PNG still; "Save 5 seconds" uses the staged video saver (mime-type probe vp9→vp8→webm→mp4→default, frames-zip fallback — see `VIDEO-CAPTURE-FIX.md`). A capture that shows a loading screen is labelled a loading-screen clip, never gameplay.
- **Exit:** one tap returns to the world with her exactly where she was, in her idle clip. Studio never strands the player.

---

## 8. Progression / unlock curve

### How many interactions per stage (numbers)

Lust points per interaction (§5): talk +1/+2, gift +1/+3, act +2/+6, studio +2. Stage widths: Unaware 20 points (0–19), Curious 20 (20–39), Awakened 20 (40–59), Frenzy 25 (60–84), Insatiable 15 (85–100). Minimum realistic counts, assuming a mix (not all max-value acts — max-value acts are not available at every stage):

| Step | Points needed | Cheapest honest path (example) | In-game days, minimum |
|---|---|---|---|
| Unaware → Curious | 20 | ~10 talks (first-of-day +2s help) + 2 gifts | 3 days |
| Curious → Awakened | 20 | ~6 talks + 4 shared acts | 3 days |
| Awakened → Frenzy | 20 | ~6 acts + 2 studio sessions | 3 days |
| Frenzy → Insatiable | 25 | ~7 acts + final event | 4 days |
| **One character, start → Insatiable** | **85** | **~35–45 interactions** | **~13 days minimum** |

These are minimums. A player who only talks will take far longer (talk caps at +2 and acts are where the big gains are, and acts are stage-gated). Adri's costs are ~20% lower (warm personality); Kiriko's ~20% higher (slow burn); the table above is the middle (Qhala) — per-character costs are in §3.

### What the player sees change at each stage (summary — detail per character in §3)

- **Curious:** she greets the player by name; her idle gets a little warmer (smile comes quicker, gaze holds); one hint line appears (§4).
- **Awakened:** stage name appears on her card; hip sway enters her idle; she starts some talks herself; new acts unlock; studio opens.
- **Frenzy:** meter bar appears; map dot changes colour; she seeks the player out on her schedule; K1 builds and G4 half-lidded holds appear; her idle speed rises.
- **Insatiable:** full number appears; she initiates acts; K2/K4 tails play after acts; her final event unlocks (OWED — not written yet); she is the end state, and the game says so plainly on her card ("Insatiable — she always wants more").

### First unlock chain, end to end (Adri — the tutorial route)

1. **Meet:** Day 1, Village square, morning. Adri is standing there in her idle clip. Player walks up (walk, not run — running past her does not trigger a meet). Tap her → talk panel opens → first talk (+2, first of the day). She smiles (F19 TRACKED). Nothing about lust is shown.
2. **First interactions:** Day 1–2, talk twice more (+1 each) and buy a small gift at the General store (+1). Total 4 points. She starts greeting the player by name (relationship 10+ reached — gift gate passed).
3. **First stage change:** Day 3, one more talk (+2, first of the day) and one more gift (+1) → 20 points → **Curious**. The player sees: the hint line "She seems restless lately" appears in her talk panel, her smile comes quicker, and her gaze holds a beat longer (G1 AUTHORABLE). No number, no meter, no stage name yet. The game does NOT announce "stage up" with a banner — the change is visible in her, and the hint line is the only text.
4. **After that:** the map gains her dot in colour (she is now "known"), the Café talk counts double, and the Curious → Awakened path opens (§5). The player repeats the loop with acts added in — and discovers, one character at a time, that everyone on the island has the same secret.

---

## 9. Technical constraints

- **No commercial assets, code, or dialogue copied.** Honey Select 2, Monster Girl Island, The Sims, and Lyra are pattern sources only. No game file, art, model, animation, audio, line of dialogue, or verbatim code from any of them goes into Physique Lab — privately or otherwise. Our characters only: Adri, original Kiriko, Qhala, Pond, Daldri, Conduit, Melanie Hazelton, Jessy, Kasumi, Chun-li Summer, from their own files under their creators' licences, private non-commercial use only. Open-licensed material (Godot/Jolt/Ren'Py/CMU/Quaternius patterns) is used with its licence noted.
- **GLB load cost — stagger character loading, one at a time, Qhala first.** Measured: an 81 MB / 727-joint GLB (Adri) stalls the browser — the staged capture showed a 30 MB Qhala GLB taking over 120 s to parse in headless Chromium (100% downloaded, no errors). Rule: load ONE character GLB at a time, never in parallel; Qhala first (29.5 MB, proven file); Adri and Kiriko only after their side-by-side Blender proof lands; every other character only after her idle clip exists. The character-select carousel swaps between LOADED characters only — an unloaded character shows her honest OWED state, never a spinner pretending she is coming.
- **What is playable right now (from `roster-data.js`):** Qhala (proven), Adri + Kiriko (provisional, proof owed). NOT playable: Daldri, Conduit, Melanie Hazelton, Jessy, Kasumi, Chun-li Summer (0 clips, or rejected T-pose, or unverified action — §3 per character). Pond: rebuilt boots file exists, phone GLB not in the staged build — OWED.
- **Staged only, nothing landed until Jay plays it.** This doc is a design, not a build. Nothing in it goes to the live site until Jay has played the staged version and said so. Staged vs landed is reported honestly on every item.
- **Face/motion honesty rules (from the catalogs):** TRACKED = real channel data in a library CSV; AUTHORABLE = a model control exists but no tracked source yet; OWED = neither. Nothing authored is ever written into a CSV as if tracked. A visible action in video frames is NOT tracked data until a channel measures it. Tongue has no column in any CSV; cheekPuff, noseSneer, and cheekSquint read 0.0 in every video checked — the four OWED face entries (F1 cheek suck, F2 cheek puff, F16 nose wrinkle, F17 cheek raise) share that one root cause, and the mesh cheek/nose measurement build is the single highest-leverage fix for all of them.
- **Own-rig rule:** every model is rigged from her own rig, never another character's rig or a generic fit claimed as her own. Everything her file brings (textures, shape keys, hair, eyes, accessories, clothing, props, actions) is preserved and wired; removals are recorded by name; originals untouched.
- **Bright by default:** no dark/moody lighting in renders or video unless Jay asks for that specific shot. Bright, well-lit, plain background.
- **Phone first:** tap to select/interact, drag to orbit, pinch to zoom, D-pad + run button. No interaction may need a keyboard.

---

## Open questions / gaps (could not be decided from the sources)

1. **Liked-gift list per character** — OWED. No source lists what any character likes. Until written, all gifts give +1.
2. **Final event per character (Insatiable unlock)** — OWED. The event that completes each route is not written; the Frenzy → Insatiable row needs it before it can be built.
3. **Schedule tables (times per character)** — OWED. Shape is defined (§6); exact times are unwritten and depend on idle clips landing first.
4. **Conduit + Chun-li Summer face mappings** — OWED. No mapping numbers in the catalogs; their face tells are gated until measured.
5. **Melanie's `LBF RIGAction`** — OWED. Content unverified; identification + idle clip needed before she can appear at all.
6. **Pond phone GLB** — OWED. Rebuilt boots file exists; no phone GLB in the staged build to load from.
7. **Two-person acts (P1–P5) and solo acts (S1–S3)** — OWED (12 OWED motions total in the acts catalog). The progression curve is deliberately completable without them; they extend it, they do not gate it.
8. **Cheek/nose mesh measurement** — OWED. Blocks F1/F2/F16/F17, G5, O1–O3 cheek parts, O6, O7. Highest-leverage fix in the catalogs.
9. **Tempo-shift segments** — OWED in every context. Tempo is authored (labelled) until a real tempo-shift segment is tracked.
10. **K2 decay order (blink recovers first, jaw closes last)** — starting hypothesis from the catalog, not a measured constant. Verify against a real peak clip before tuning.
11. **Kiriko joint-count conflict** — 624 joints in the phone GLB vs 123/253 in the earlier audit. Re-verify against the original blend before landing.
12. **Adri + Kiriko side-by-side Blender proof** — OWED before landing either as more than provisional.
