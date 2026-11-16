# Island Game — Narrative & Immersion Design

**Status:** DESIGN ONLY. No code built, nothing landed. A wiring subagent follows this doc.
**Date:** 2026-11-04.
**Sources:** `narrative-immersion.md` (research), `LUST-RESEARCH.md`, `SKYROCKET-DESIGN.md`. No new web research was done. Pattern sources (Persona 5, Stardew Valley, Mass Effect, Baldur's Gate 3, Summertime Saga / Harem Hotel, Honey Select 2, Koikatsu, The Sims) are studied and rebuilt in the game's own code — never copied dialogue, art, code, characters, or assets.
**Language rule:** system-level throughout, plain words first. No graphic sexual detail, no erotica. Acts are named only as system categories (talk, gift, shared act, studio session).
**Numbers rule:** numbers carried from DESIGN.md are marked **[DESIGN.md]**; new numbers are **[PROPOSED]** tuning starting points.

---

## §0. The decided thresholds (binding)

**Stages: Unaware 0–19, Curious 20–39, Awakened 40–59, Frenzy 60–84, Insatiable 85–100.** **[DESIGN.md, decided — see `LUST-RESEARCH.md` §8]**
The wiring subagent must update `stages.mjs` to match (thresholds 20/40/60/85; caps Unaware 3, Curious 5, Awakened 6, Frenzy 6, Insatiable 6; +6 hard cap per interaction).

---

## §1. Hybrid model — authored arcs carry the lust story; emergent life carries the world

Neither a fixed arc nor a pure sandbox works alone, and the research says so plainly:

- **Authored arcs alone (Persona 5 Confidants):** every character gets a complete, paced arc with a clear turning point — but the arc is the same on every playthrough, and the player cannot invent a new step in the middle of it.
- **Emergent sandbox alone (The Sims):** infinite replayability and genuine surprise — but the numbers have almost no memory of *why* they moved, so nothing is guaranteed to feel like a story.

**The division of labour for the island:**
- **Authored stage arcs carry the lust story.** Five stages as five ranks, one final event per character, a player-initiated switch before deeper acts (see §2). Each character's awakening is *her* story, with a beginning, a turn, and an end state.
- **Emergent life-sim carries the world around it.** Schedules, needs, routines, NPCs moving on their own, NPCs seeking the player out at higher stages. The world does not wait for the player; the lust arc does not happen by accident.
- **The two layers talk to each other.** Unlike Honey Select 2, where story mode and Free Play barely talk, the island's layers feed each other: a Studio session at Awakened+ pays +2 and can set a memory token; a memory token changes her idle and her greeting; a schedule change at a new stage is visible from across the map. Free play deepens the story instead of sitting beside it.

---

## §2. Five stages as five ranks, with a player-initiated switch and a signposted final event

### 2.1 Five stages, five ranks
Each character's arc is five ranks — Unaware, Curious, Awakened, Frenzy, Insatiable — the way Persona 5's Confidants are ten ranks. The player should always know what the next rank looks like: the next rank's behaviour is visible in her (see §4) before its name is shown.

### 2.2 The player-initiated switch (Stardew-bouquet-style)
Before deeper acts unlock, the player must make an explicit, player-initiated gesture that says "I want more" — modelled on Stardew Valley's bouquet: marriage candidates are hard-capped at 8 hearts until the player gives a bouquet, and only then do hearts 9–10 open.

- **The switch [PROPOSED]:** at Awakened, when Relationship reaches 40+, the player can give a character a **keepsake gift** (bought at the General store, one per character, proposed cost: a big gift — the most expensive small-shop item tier). Giving it sets the permanent flag `bouquet_given` (see `SKYROCKET-DESIGN.md` §6.1) and unlocks the deeper acts and the Studio path for her. Before the keepsake, deeper acts are refused gently (+0) — not because she doesn't like the player, but because the player hasn't said, in the fiction, that this is what they want.
- **Why it must be player-initiated:** the bouquet is the model for an explicit "I am interested" token. It keeps the player from drifting into a deeper route by accident (Mass Effect 2's failure mode — invisible flags tripped without realising it) and it makes the turn *hers to accept*: she can accept the keepsake warmly, or accept it and stay slow — the switch opens the door, it does not push her through it.
- **The switch is per character.** Giving Adri a keepsake says nothing about Kiriko. Each character gets her own switch, her own flag, her own moment.

### 2.3 The signposted final event (Persona-Rank-9-style)
Each character's final event — the scene that completes her route and unlocks Insatiable — is modelled on Persona 5's Rank 9 romance choice: the game warns the player to "choose words carefully" and offers a romantic or a platonic branch; Rank 10 then plays out differently depending on that choice, but Rank 10 is reachable either way.

- **The final event [PROPOSED, content OWED per character — DESIGN.md open question 2]:** offered at Frenzy, when Relationship is 75+ and lust is at the top of Frenzy. The game says plainly, before the player chooses, that this is the end of her route ("Insatiable — she always wants more") and that there is no stage after it. The player chooses knowingly — the Persona way, never the Mass Effect 2 Jack-fling way (a single early choice that permanently closes a romance with no warning).
- **The final event is a deed, not a points purchase.** Modelled on Mass Effect's loyalty missions and Baldur's Gate 3's approval: the event is something the player *does for her* (her personal quest — a shared act tied to her story, her place, her problem), not a gift bought with points. Doing it is what proves the player invested in her.
- **No invisible flags.** When the final event is offered, the offer is visible (she seeks the player out, or an exclamation-style prompt appears when she is ready — the BG3 camp-exclamation-mark pattern, but with the island's progressive-reveal rule: the prompt appears only when the stage already shows her readiness in behaviour). A player must never be locked out of, or drifted into, a final event without knowing why.

---

## §3. Milestone events as punctuation

Milestone events are the punctuation marks of the arc — Stardew's heart events, Persona's Rank 9 choice, Mass Effect's loyalty mission, BG3's camp exclamation mark are all the same device: a discrete, authored scene that fires when a threshold is crossed, and that the player can point to afterwards as "the moment it changed."

- **The island's milestones:** the stage change itself, plus the keepsake switch (§2.2), plus the final event (§2.3). The stage change is the most frequent milestone and the most important to get right.
- **Milestones are visible in her first, labelled second [DESIGN.md]:** no "stage up" banner; the change shows in her idle and in one hint line. The keepsake switch is the one exception — it *should* be explicit, because it is the player saying "I want more", not the game saying "you have unlocked more".
- **One milestone per stage change, no more.** A stage change gets one visible behaviour change and one hint line — not a cutscene, not a banner, not a report. The gap between milestones is where the story lives: the lingering look, the longer walk home, the hour she is nowhere to be found.

---

## §4. Pacing rules — time gates + points gates, no banner

### 4.1 Three gates, each blocking a different shortcut
The slow burn is enforced by time, not just by points — Stardew's daily talk cap and weekly gift cap, Summertime Saga's "next day" steps, Persona's calendar, BG3's story gating all do the same job three ways. The island keeps all three **[DESIGN.md]**:
- **Per-interaction caps:** no single interaction moves lust more than +6 (per-stage caps: Unaware 3, Curious 5, Awakened 6, Frenzy 6, Insatiable 6 — see §0). Blocks grinding one act.
- **Per-day bonuses:** first talk of the day +2, later talks +1; Café talk counts double for the first talk. Blocks buying a stage in an afternoon.
- **Multi-day minimum per stage:** ~3 days per stage, ~13 days minimum start-to-Insatiable for the middle character. Blocks rushing. Points alone can be ground; days cannot.

### 4.2 What too fast breaks (and how this design avoids it)
Three failures from the research, each with its guardrail:
1. **Dissonance — her behaviour stops matching the player's history with her.** A hesitant character declaring deep feelings before the first journey together is finished. *Guardrail:* the time gate as well as the points gate (§4.1), and the per-character warm-up speeds (Adri fast, Kiriko slow — both research-plausible, different characters not different rules).
2. **Tension resolved by report rather than earned in a scene.** A line like "she realises she has feelings for you" reads like progress and is actually the end of the story. *Guardrail:* **never tell the player what she feels; show what she does.** No stage-up banner, no feeling-report line, ever. The change shows in her idle, her route, her gaze — and only later in a stage name, a bar, and finally a number.
3. **The player punished for a choice they did not know was a choice.** Mass Effect 2's Jack fling: an option that looks like progress turns out to be a lockout. *Guardrail:* before a lock-in or a lock-out, the game pauses and makes the choice explicit — "choose words carefully" (Persona) or "go and talk to your partner first" (BG3). For the island, the equivalent moments are the first deeper act at Awakened and the final event at Insatiable: both are offered as a clear choice, not sprung as a consequence of a points total.

### 4.3 The Summertime Saga pacing shape — protect it
Long build-up per character, then a run of payoffs in quick succession, with several characters' payoffs often landing around the same time. That shape — scarcity, then abundance — is what makes the late game feel rewarding rather than grindy, and it is a natural consequence of the island's design (several characters progressing in parallel on the same day clock, each hitting Frenzy/Insatiable a few days apart). **Do not flatten the curve** by making every stage cost the same, and do not let the player finish one character completely before ever meeting the next. The per-character cost differences (Adri ~20% cheaper, Kiriko ~20% dearer) and the staggered stage minimums are what produce the shape; keep them.

### 4.4 The visible meter must not break the fiction
A visible affection number turns a person into a lock: once the player knows that being agreeable adds points, the honest option (disagreeing, walking away) becomes a mechanical mistake. The island's progressive reveal already answers this — no number at Unaware or Curious, a stage name at Awakened, a bar at Frenzy, the number only at Insatiable — and the hint line at Curious ("She seems restless lately") does more work than the number ever will, because it is a sentence about *her*, not a score about the player. Keep that order absolute.

---

## §5. Points of no return — signposted, never sprung

- **The final event is a point of no return in the forward direction** — once Insatiable is reached, there is no stage after it. Signpost it the Persona way: when the final event is offered, the game says plainly that this is the end of her route, so the player chooses it knowingly (§2.3).
- **The island avoids the worst case by design:** a stage, once earned, is kept (decay never drops a stage); a refusal costs nothing; a stopped scene costs nothing. There is no Mass-Effect-Jack-style accidental lockout anywhere in the system — no single early choice closes a route for a whole playthrough with no warning and no in-fiction repair.
- **The keepsake switch is reversible in effect, not in flag:** giving the keepsake opens deeper acts; it does not force them. If the player never uses the deeper acts, she stays where she is — warm, not pushed. The flag stays set (it is a fact about what happened), but nothing about her behaviour forces the player onward.

---

## §6. Dramatic irony — the double information gap

Dramatic irony is the audience knowing something the characters do not. The island's version is a **double gap**: the player is told the secret up front (the premise — everyone on the island shares it); each character does not know it about herself (Unaware) or does not know the player knows (Curious/Awakened); and no character knows it about any other character.

Three techniques make the gap productive:

1. **Show the player the secret before the characters admit it.** The progressive reveal does this per character: the player sees her idle change (hip sway at Awakened, seeking the player out at Frenzy) before she ever says anything about it. The player is always one step ahead of her self-knowledge — and that is why the player keeps playing: to close the gap.
2. **Let the player see two characters' secrets at once, and let the characters not see each other's.** The island's version of Stardew's Group Ten-Heart Event (dating all candidates triggers a shared scene in which they discover the player's infidelity) is not a punishment scene — it is a **recognition scene**: two islanders in the same place, both at a late stage, both behaving differently around the player and carefully normally around each other. The player sees the secret is shared; the characters do not say it. That single scene does more to sell "everyone knows but nobody says it" than any amount of intro text. **[PROPOSED: one recognition scene, triggered when the player is with two Frenzy+ characters in the same area; it fires once per pair, as a hint-line exchange, never as a lust gain.]**
3. **Do not resolve the irony too early.** If a character announces her feelings in a line of dialogue at Curious, the gap closes and the rest of the arc has nothing to build on. The island's rule — show it in behaviour, name it only at Awakened, number it only at Insatiable — is the correct pacing for the irony. The player should be *sure* before the character is.

---

## §7. Environmental storytelling — the island tells the secret without dialogue

The most powerful stories are told without a single word — a burned-down cabin, a skeleton clutching a diary, blood trails leading into a cave. Dark Souls is the cited master: architecture, item descriptions, and enemy placement tell a story for those curious enough to piece it together, with no expository cutscene. For the island, the secret should be *in the place*, not just in the characters.

### 7.1 Private spaces that show a private life
A character's home should contain the evidence of her secret in ordinary objects — what she keeps, where she keeps it, and what is worn or moved or hidden tells the player what she does when nobody is watching. Each home ground (Adri/Village, Qhala/Lake, Pond/Forest, Kiriko/Beach, Daldri/Hills) should have **one or two small, readable details** that only make sense once the player knows the secret. **[PROPOSED: one detail per character's home, authored with her route — OWED until written per character.]** The Sims' version of this is Build Mode: the room a Sim lives in is a readable record of their life.

### 7.2 Timed places
A sunset dock, a beach fire in the evening, a lookout at sunrise — the design already lists these as event spots. A place that is only meaningful at a certain time of day is a story the player has to *be there* to read. The world has a schedule, and the schedule is the story.

### 7.3 What is missing, not just what is present
The island's premise implies absences: no one talks about the secret, so there should be **no public language for it** — no notice-board post, no shop sign, no song. The absence is itself a clue, and the player noticing the absence ("nobody ever mentions this, even though everyone is acting like it") is the moment the premise clicks. Do not add public language for the secret anywhere — not in a shop description, not in a notice-board job, not in a song.

---

## §8. Routines with gaps + stage-visible schedule changes + one small repeatable habit per character

### 8.1 A routine with a gap in it
A character who is always somewhere at a certain time, **except for one hour when she is nowhere the map can find her** — Conduit is already designed this way ("she is often not where the map says — her schedule is the puzzle"). A gap in a routine is a question the player asks themselves, and the answer is the secret. The gap should be consistent (same time, same day) so the player can learn it, not random. **[PROPOSED: every character gets one consistent one-hour gap per day in her schedule; the gap's location is never shown on the map.]**

### 8.2 A routine that changes with stage, in a way the player can observe
At Unaware she follows her schedule exactly. At Curious she lingers a little longer where the player is. At Awakened she changes her route to pass the player. At Frenzy she seeks the player out on her schedule. At Insatiable she initiates. **[DESIGN.md §3/§8]** This is the single most effective immersion technique available, because it is visible from across the map — the player sees her dot move differently — without a single line of dialogue.

### 8.3 One small, repeatable, slightly-too-long habit per character
The most-cited example in the research is not from a romance game at all: in GTA V, a small terrier walks to a cemetery every day at about 11 AM, sits beside an unmarked headstone for hours, and leaves in the evening — a daily routine so specific and so unexplained that players spent years discussing it. The island needs **one behaviour of that shape per character [PROPOSED]**: a small daily habit that is *slightly* off (she goes to the Lake alone at night; she takes the long way home past the player's house; she stays at the beach fire after everyone else has left) and that only makes sense once the player knows the secret. The habit must be visible, repeatable, and **never explained by the game**. **[PROPOSED: one habit per character, authored with her route — OWED until written per character.]**

---

## §9. Gossip as witnessed-only transmission

- Sims 2 pattern, scoped tightly: a character who *sees* the player with another character at a late stage can mention it — once, lightly, as a hint line — and that mention is itself a memory token on the witnessing character (see `SKYROCKET-DESIGN.md` §6.3).
- **Scoped to co-present characters only.** Only between characters who were actually in the same area at the same time. The island must not simulate island-wide rumour, and must not pretend gossip travels instantly.
- **Gossip never grants lust, never unlocks an act, never reveals a stage number.** It is a hint line, nothing more — and it is what makes the island feel like one place instead of ten separate routes.

---

## §10. Public-vs-private behaviour switch

The Sims 3's model is useful here: a persistent long-term score (what she really feels) plus a transient short-term context (how she is acting right now, in this company). The island's version:

- A character at Awakened+ behaves **differently when the player is alone with her than when another islander is present**. The switch itself — her glancing at the other islander, then back at the player, and changing the subject — is the "nobody says it" made visible.
- **The player should be able to *cause* the switch** by bringing two characters together, which makes it a toy, not just a cutscene. **[PROPOSED: the switch fires when a second islander enters the area while the player is in a talk/act with a character at Awakened+; her greeting, idle, and talk options shift to the public set for as long as the other islander is present, then shift back when they leave.]**
- The public set is not a punishment — she is warm, polite, normal. The *difference* between the two sets is the story.

---

## §11. The Friday bonfire as the shared ritual

Stardew's festivals, the Sims' parties, and the island's own Friday bonfire (already in the staged life-sim code as `festival-friday`, 19:00, Village) are the model: a regular event where everyone is in one place, behaving normally, and the player — who knows the secret — reads every glance differently.

- **The bonfire does not need to be *about* the secret; it needs to be the place where the secret is most visible by its absence.** One bonfire scene in which every late-stage character is present, and each one behaves a little differently around the player than around each other, is worth more than ten lines of dialogue explaining the premise.
- **Bonfire rules [PROPOSED]:** every Friday, 19:00, Village square. All islanders attend unless their needs are low (a low-needs character stays home — and her absence is itself readable). At the bonfire, each character uses her public behaviour set (§10); the player can talk to each one once for a small bonus (proposed: first talk at the bonfire counts as the first talk of the day, +2, even if the player already talked to her that day — the bonfire is the one exception to the daily talk cap, because it is the shared ritual). No lust-gaining acts happen at the bonfire — it is a talk-and-watch event, not a scene. Gossip tokens can be *formed* at the bonfire (a character sees the player talking warmly with another character) but never *spread* beyond the characters present.
- **The bonfire is also the recognition-scene stage (§6.2):** if two Frenzy+ characters are both present, the recognition exchange can fire here instead of in the wild — the bonfire is the natural place for it.

---

## Open questions / gaps (could not be decided from the research)
- Liked-gift list per character, final event per character, exact schedule times — all already marked OWED in DESIGN.md.
- One home detail (§7.1) and one repeatable habit (§8.3) per character — OWED until authored per character.
- The keepsake gift's exact shop tier and cost — PROPOSED as the most expensive small-shop tier; confirm against the shop economy when it is built.
- Monster Girl Island specifics and Honey Select 2 story-mode numbers were not verified from primary sources in the narrative research — treat MGI/HS2-derived mechanics as pattern-level until a primary source is checked.
- The Sims 4 Lovestruck NPC-initiated romance trigger conditions were not verified — cite the feature's existence, not its trigger rules, until checked.
