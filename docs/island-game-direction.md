# Island Game — Direction (v0.1)

**Status: direction locked, details follow the design doc.**
**Source:** the recorded order in MEMORY.md, "Island game direction 2026-11-04 ~23:44".
**Design doc:** `~/workspace/island-game-design/DESIGN.md` — did **not** exist when this doc was written (checked 2026-11-04 ~23:46 CST; the folder `~/workspace/island-game-design/` exists but is empty). This doc is written from the MEMORY order alone. When DESIGN.md lands, this doc gets updated to match it, and anything that disagrees with DESIGN.md loses.

**Rule for this doc:** nothing here invents design details the order does not state. Anything that is my own elaboration is marked **PROPOSED**. No dialogue, text, characters, code, art, audio, or logos are copied from any of the games below — not even for private use. We study how they work and rebuild the ideas in our own code, with our own characters.

**Plain language:** this doc is written in everyday words first. Tech names only where they are product names Jay already knows.

---

## 1. The mix — what each game gives us

Four ingredients, one game. Lyra is the base everything sits on. The other three each add one clear thing.

| Ingredient | What it gives us | What we rebuild in our own code | What we never copy |
|---|---|---|---|
| **Lyra (base)** | The base flow: how you start the game, move through menus, get into the world, and play moment to moment. The starter-game shape everything else plugs into. | Our own menus, flow, and game shell, built on the Lyra starter-game pattern, fitted to our island and our characters. | No Lyra code files copied in as-is, no Lyra art or characters. The pattern, not the files. |
| **Honey Select 2 Libido DX** | The maker (build a character your way), personalities (each girl acts and talks differently), situations (set up a scene: who, where, what happens), and studio/camera (place the camera, frame the shot, watch the scene). | Our own character maker, our own personality system, our own situation/scene setup, and our own camera/studio tools — all written by us, for our characters. | No HS2 code, models, art, dialogue, characters, or logos. No HS2 files of any kind, even privately. |
| **Monster Girl Island: Prologue** | The open-world island adventure: a map you walk around, different areas to visit, shops to buy things in, events that happen as you explore, and a story that opens up as you adventure. | Our own island map, our own areas, shops, and events, and our own adventure/unlock flow — built by us, in our own code. | No MGI code, models, art, dialogue, characters, or logos. No MGI files of any kind, even privately. |
| **Sims (life-sim)** | Life-sim: daily routines (what each girl does through the day), needs (hunger, rest, fun, comfort — things she wants looked after), and relationships (how she feels about the player and about each other, growing over time). | Our own routine system, our own needs system, and our own relationship system — simple, visible in how the girls act, written by us. | No Sims code, art, dialogue, characters, or logos. No Sims files of any kind, even privately. |

In one line: **Lyra flow + HS2 maker/personalities/situations/studio + MGI open-world island adventure/map/shops/events + Sims life-sim (routines, needs, relationships).**

---

## 2. The story hook

An island. A small village, a lake, a forest — a place where people live their normal daily lives.

Here is the secret: **everyone on the island is secretly frustrated — wound up, wanting more, and nobody knows it about anybody else.** Each girl is holding it in. On the outside, life looks normal. On the inside, she is waiting for something to change.

The player arrives and slowly adventures around the island. By spending time with each girl, doing things with her, talking, helping, playing — the player slowly unlocks what is underneath. Nobody opens up all at once. Trust and closeness build little by little, and as they do, each girl's hidden side wakes up, step by step, until it cannot be held back any more.

That is the whole story: **a normal-looking island, a secret everyone shares and nobody talks about, and a player who slowly brings it out into the open — one girl, one step at a time.**

---

## 3. The hidden-lust stage system

Every character has a **hidden frustration meter, 0–100**. It is called "hidden" because the player does not see the number at first. It grows slowly, only through acts and interactions the player actually does with that girl — spending time together, doing things she likes, getting closer. It never jumps. It is earned.

The meter maps to five stages. Every girl starts at the first stage.

| Stage | What it means (plain words) |
|---|---|
| **1. Unaware** | She does not know it herself yet. She acts normal. Nothing shows. This is where everyone starts. |
| **2. Curious** | Something stirs. She starts noticing, wondering, lingering a little longer. Small changes only. |
| **3. Awakened** | She knows what she wants now. She shows it — in how she moves, how she looks at the player, how she acts. |
| **4. Frenzy** | She wants it a lot, and it shows plainly. She seeks the player out. Holding back gets hard. |
| **5. Insatiable** | She cannot get enough. This is the end state, reached only after a long slow build — never the start. |

Three rules that are part of the direction, not decoration:

1. **Slow, earned escalation.** Stages change only through real acts and interactions, built up over time. No shortcuts, no instant jumps.
2. **Stage changes are visible in motion and face, not just a number.** When a girl moves to a new stage, the player sees it: how she walks, how she stands, her expressions, her eyes, how she reacts to touch and closeness. A number going up is not enough — her body and face have to show it.
3. **The meter is revealed progressively.** Hidden at first; the player learns more about where each girl stands as they get closer to her. **(PROPOSED detail: exactly what the player sees at each stage — for example a hint, then a feeling, then a clear read — is for the design doc to set. The order only says "hidden at first, revealed progressively".)**

**Unconfirmed / for the design doc:** the exact meter numbers where each stage starts (the order does not give thresholds), which acts and interactions move the meter and by how much, whether the meter can ever go down, and whether stages can go backwards. None of that is set here.

---

## 4. The island areas

The island is built on the MGI pattern: a map you walk around, with different areas for different things, plus shops and events.

| Area | What it is for |
|---|---|
| **Village** | Home base. Where the girls live their daily routines, where you meet them, talk, and spend time. Shops live here — places to buy things, gifts, and useful items. **(PROPOSED: which shops, and what they sell, is for the design doc.)** |
| **Lake** | A quiet place away from the village. For calm moments, swimming, sitting together — the kind of place where a girl lets her guard down. **(PROPOSED: exact events and activities at the lake are for the design doc.)** |
| **Forest** | The adventure side. Exploring, finding things, events that happen while you are out in the wild — the "adventure" half of the island. **(PROPOSED: exact events, finds, and dangers in the forest are for the design doc.)** |

**For the design doc:** the full map layout, how areas connect, where each shop sits, which events happen where and when, and any areas beyond village / lake / forest. The order names only these three areas.

---

## 5. The character roster

In Jay's favorites order. All start at **Unaware** unless the design doc says otherwise.

| # | Character | Who she is | Starting stage |
|---|---|---|---|
| 1 | **Adri** | Creator + model source: to be confirmed in design doc. | Unaware |
| 2 | **Original Kiriko** | Creator + model source: to be confirmed in design doc. | Unaware |
| 3 | **Qhala** | Creator + model source: to be confirmed in design doc. | Unaware |
| 4 | **Daldri** | Creator + model source: to be confirmed in design doc. | Unaware |
| 5 | **Conduit** | Creator + model source: to be confirmed in design doc. | Unaware |
| 6 | **Melanie Hazelton** | Creator + model source: to be confirmed in design doc. | Unaware |
| 7 | **Jessy** | Creator + model source: to be confirmed in design doc. | Unaware |
| 8 | **Kasumi** | Creator + model source: to be confirmed in design doc. | Unaware |
| 9 | **Chun-li Summer** | Creator + model source: to be confirmed in design doc. | Unaware |
| + | **Pond (Tsuyu Asui)** | The anthro / island-fit character. Creator + model source: to be confirmed in design doc. | Unaware |

Why the creators are listed as "to be confirmed": the order gives the names and the favorites order, but no creator or model source per name, and no workspace file I could check in this pass confirms them per character. The memory record does name creators for several of these characters, but this doc does not repeat memory claims it could not verify against a workspace file in this pass — the design doc is the place to lock each one down with its source.

**For the design doc:** each character's creator, model source, personality, daily routine, needs, starting relationships, and her own unlock chain.

---

## 6. Build order

1. **Slice 1 — playable end to end:** the island (village, lake, forest, at least in first form) + 3 characters (**Adri, original Kiriko, Qhala**) + the first unlock chain, playable from start to finish. One full loop: arrive, meet them, spend time, unlock the first steps, see stage changes in motion and face. If slice 1 is not playable end to end, it is not done.
2. **Then, in order:** more areas filled out, more characters added in favorites order (Daldri, Conduit, Melanie Hazelton, Jessy, Kasumi, Chun-li Summer, then Pond), and more systems (maker, personalities, situations, studio/camera, shops, events, routines, needs, relationships) wired in — each one landed only when it is actually working and watchable.

**What this doc is not:** it is not the design doc and not a playable slice. A separate coordinator owns those. This doc only locks the direction so the design doc and the build both start from the same place.

---

*Staged for landing at `~/workspace/island-wiring/stage/docs/island-game-direction.md`. Not landed in the repo by this task.*
