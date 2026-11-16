# Island Game — Skyrocket Lust Design (Mechanics)

**Status:** DESIGN ONLY. No code built, nothing landed. A wiring subagent follows this doc.
**Date:** 2026-11-04.
**Sources:** `LUST-RESEARCH.md` and the four research files in `research/`. No new web research was done.
**Language rule:** system-level throughout, plain words first. No graphic sexual detail, no erotica. Acts are named only as system categories from the acts catalog.
**Numbers rule:** every number in this doc is labelled **[PROPOSED]** unless it is carried over from DESIGN.md (marked **[DESIGN.md]**). Proposed numbers are tuning starting points for the wiring pass and for playtesting — they are not research findings. Where the research says a number does not exist (e.g. optimal toy size), this doc does not invent one.

---

## §0. The decided thresholds (binding for the whole game)

**Stages: Unaware 0–19, Curious 20–39, Awakened 40–59, Frenzy 60–84, Insatiable 85–100.** **[DESIGN.md, decided — see `LUST-RESEARCH.md` §8 for why]**

The staged code (`~/workspace/island-wiring/systems/shared/stages.mjs`) currently uses 25/50/75/95 with per-stage caps Unaware 3, Curious 5, Awakened 8, Frenzy 10. **The wiring subagent must update it to match this doc:** thresholds `{ Unaware: 0, Curious: 20, Awakened: 40, Frenzy: 60, Insatiable: 85 }` and caps `{ Unaware: 3, Curious: 5, Awakened: 6, Frenzy: 6, Insatiable: 6 }`. The +6 hard cap per interaction **[DESIGN.md]** is the ceiling nothing may exceed in a single act — skyrockets move lust by stacking a capped interaction gain with a one-time memory bonus (see §2), never by breaking the per-interaction cap in one act.

**Progressive reveal (unchanged from DESIGN.md):** Unaware — nothing shown. Curious — one plain hint line. Awakened — stage name. Frenzy — meter bar, map-dot colour change. Insatiable — full number. Never a "stage up" banner; the change shows in her first.

---

## §1. The slow path (the road every character walks)

The slow path is the game. Skyrockets are the exception; this is the rule.

### 1.1 Per-interaction gains **[DESIGN.md, with proposed caps]**
- Talk: +1 to +2 (first talk of the day +2, later talks +1). **[DESIGN.md]**
- Gift: +1 (small) to +3 (a gift she likes; liked-gift list per character is OWED — until written, every gift gives +1). **[DESIGN.md]**
- Act: +2 to +6, by act and by stage. **[DESIGN.md]**
- Studio: +2 per session, only from Awakened up; +0 before Awakened. **[DESIGN.md]**
- **Per-stage effective caps [PROPOSED, reconciled — see §0]:** Unaware 3, Curious 5, Awakened 6, Frenzy 6, Insatiable 6. An act whose base gain exceeds the cap for her current stage pays the cap, not the base.
- **Needs gate [DESIGN.md]:** if Energy or Mood is low, lust gains are halved. For D/s, low needs *block* new negotiation outright (see §7).
- **Refusal costs nothing [DESIGN.md]:** an act she is not ready for is refused gently, gives +0, and costs no relationship. A refused act is never a failed check the player retries immediately — the same request cannot be made again until the next in-game day **[PROPOSED]**.

### 1.2 Per-day bonuses **[DESIGN.md]**
- First talk of the day +2; later talks +1. Café talk counts double for the first talk of the day.
- **Daily talk usefulness [PROPOSED]:** after the first talk, each further talk the same day gives +1, up to a proposed daily talk total of +5 per character per day from talk alone — talk cannot carry a stage on its own.

### 1.3 Multi-day minimum per stage **[DESIGN.md]**
- A stage change always needs repeated contact over more than one in-game day. Minimums (middle character, Qhala): Unaware → Curious 3 days, Curious → Awakened 3 days, Awakened → Frenzy 3 days, Frenzy → Insatiable 4 days — **~13 days minimum start-to-Insatiable, ~35–45 interactions**. Adri ~20% cheaper, Kiriko ~20% dearer. **[DESIGN.md]**
- **Skyrockets do not remove the multi-day minimum [PROPOSED]:** a skyrocket can shorten the *points* inside a stage, never the *days*. A stage still needs at least 2 in-game days of contact before it can change, even with a skyrocket banked. This is what keeps a skyrocket from compressing a slow burn into an evening.

### 1.4 Decay that cools but never drops a stage **[DESIGN.md]**
- Lust falls −1 per in-game day with no interaction, never below the bottom of her current stage. A stage, once earned, is kept — she does not forget, she just cools down inside the stage.
- Relationship falls only if the player ignores a character for 3+ days (−2/day). **[DESIGN.md]**
- **Memory does not decay [PROPOSED]:** decay touches the number only. Memory tokens and flags (see §6) never decay; recent tokens fade from *conversation* over time, but stay in the record.

### 1.5 Needs gate
- Low Energy or Mood halves lust gains **[DESIGN.md]**; for D/s, low needs block new negotiation outright **[PROPOSED, from `ds-bdsm.md` §1.3/§7 rule 6]**.
- The gate must be visible in her first (she looks tired, she says she is tired) before it is visible as a number, and a state check should produce a different scene, not just a blocked button — a tired character who still wants to spend time with the player is a better story than a greyed-out menu.

---

## §2. Fast-track skyrocket acts — rare by design

**What a skyrocket is.** A single, genuinely new, intense, shared experience that jumps lust much faster than routine contact — the research-supported novelty effect (Aron et al. 2000; Muise et al. 2019) applied by extrapolation. The research says the effect is real but *moderate*, and that novelty does not override brakes (resentment, unsafety). So the design rule is: **skyrockets are rare, costly, gated, and never repeatable as a grind.** Each skyrocket act can fire **once per character, ever** (its first time is the point — a second time is routine, and pays routine gains). **[PROPOSED]**

**How a skyrocket pays, without breaking the +6 cap.** A skyrocket is not one act paying +20. It is a capped interaction gain (max +6, per the stage cap) **plus a one-time memory bonus** paid when the act completes well: the memory bonus is what jumps the meter, and it is paid *because* the act set a permanent memory token (see §6), not because the act itself was worth more points. **[PROPOSED]** Memory bonus values below are proposed starting points.

**Failure states (all skyrockets).** Wrong timing, wrong zone, or low trust never forces the act. The act is refused gently (+0, no relationship loss) if a hard gate is unmet, and if the player pushes ahead with a soft gate unmet (e.g. right stage, wrong zone, low trust), the scene ends cleanly: **stage stalls** (no gain that day from that act) or, if trust was already low, **lust drops within the current stage** (never below the stage floor) and trust falls. **[PROPOSED]** A skyrocket failure never locks the character out — she can be approached again the next day — but the *first-time* flag for that skyrocket is spent only on success; a failed attempt does not consume it.

**Cooldown / aftermath (all skyrockets).** After any skyrocket: she needs rest and closeness, not another act. No further lust-gaining act with her that in-game day **[PROPOSED]**; the aftercare/closing beat is mandatory (see §7); the next day she greets the player differently (memory token visible in behaviour, §6). A skyrocket that ends badly (stop used, or a wrong-zone attempt) has a one-day cooldown before the same act can be attempted again **[PROPOSED]**.

### 2(a). First-interaction fisting — the slowest, most-earned act
**Research basis:** practitioner/clinical-guide consensus, not experimental research (`female-response.md` §4). Gradual by definition, multi-session, communication *is* the procedure, trust is the reason it reads as a milestone. A claim that it causes a permanent desire increase has no research support — the design's permanent effect is a *memory* effect (see below), not a researched desire effect.

- **Trigger conditions (ALL required):**
  - Stage ≥ Curious — in practice this means Frenzy in almost every case, because the trust gate below is the binding one **[PROPOSED: minimum stage Curious, effective gate Frenzy via trust]**.
  - Relationship 75+ **[PROPOSED]** (the final-event trust level in DESIGN.md).
  - Explicit consent: a dedicated negotiation step *beforehand, while clothed and unhurried* — which body area, pace, a slow stop signal and an immediate stop signal, aftercare, what stays off limits. Consent to one area does not include another. **[Practitioner consensus]**
  - A "first time" memory flag: this is her first time for this act, and the game knows it. The flag is set by the negotiation, not by the act.
  - Built over multiple sessions: the act is modelled as a **multi-step chain, never a one-tap unlock** — conversation → gradual build over more than one session → the act itself. **[Practitioner consensus]** Proposed chain: negotiation session (Day 1) → first gradual session, partial only (Day 2+) → the full act (Day 3+), each step gated on the previous step ending well. **[PROPOSED]**
- **Lust jump [PROPOSED]:** capped interaction gain (max +6) + one-time memory bonus **+10**, paid only on a completed act with a good ending. Total one-day movement from this skyrocket: at most +16, and the stage still needs its multi-day minimum (§1.3) — it can finish a stage, never jump two stages in a day.
- **Stage-jump rules:** may complete the current stage (cross its threshold) but never jumps over a whole stage. If she is at the bottom of Frenzy, it cannot take her to Insatiable in one day. **[PROPOSED]**
- **Cooldown / aftermath:** no further lust-gaining act with her that day; mandatory aftercare beat + next-day check-in (see §7); sets the permanent memory token `first_fisting` (see §6), which permanently raises her baseline warmth in greeting/idle by a small visible amount and is mentioned by her later.
- **Failure states:** if trust is below 75, or negotiation is skipped, or arousal is low (needs gate), the act is refused gently (+0). If attempted at low arousal anyway (player insists through a soft gate), the scene ends cleanly with a stop, lust stalls within the stage, trust falls by a proposed −5, and the chain resets to the negotiation step — the player must re-earn it, not retry it immediately. Stop conditions from the practitioner guides (sharp/burning/increasing pain, bleeding, numbness, loss of control) are represented in-game only as her calling a stop and the scene ending at once — no graphic detail, no how-to. **[PROPOSED]**

### 2(b). Giant toy hitting the right spot — matching, not size
**Research basis:** Herbenick et al. 2018 variation data; zone/angle findings (`female-response.md` §5). No optimal size exists; the "right spot" is a zone + angle + pressure + rhythm combination, not a point on a map. A large toy is high *intensity*: bigger peak when it matches, discomfort when it doesn't.

- **Trigger conditions (ALL required):**
  - Stage ≥ Awakened **[PROPOSED]**.
  - Correct zone: the toy's target zone matches her discovered zone preference (entry / mid-anterior / deep — per-character, discovered through play; see §4). The player must have discovered her zone first (at least one prior act that hit it, recorded as a memory token). **[PROPOSED]**
  - Size class matched to her: the toy's size class matches her discovered size-class preference. Size classes are **small / medium / large** as game categories, with no real-world measurement attached — the research found no optimal size, so the game never states one. **Bigger is NOT better; matching is.** A large toy on a character whose preference is small/medium is a wrong guess, not a stronger act. **[PROPOSED]**
  - Rhythm from the acts catalog: the act uses a catalog rhythm (slow → fast shifts as escalation inside one act), and once a working rhythm is found it is *maintained* — changing technique as arousal builds is a failure condition, per the rhythm finding. **[Research-adjacent: Ro.co / Intimacy.school summaries]**
  - A "spot found" flag: set the first time the player hits her zone with the right rhythm. The skyrocket requires the flag to already exist — the skyrocket is the *payoff* of having found the spot, not the discovery itself. **[PROPOSED]**
  - The toy must be owned (shop/craft) — owning it is a gate item, not a power item; owning it does not unlock the act. **[PROPOSED, from `ds-bdsm.md` §4 notes]**
- **Lust jump [PROPOSED]:** capped interaction gain (max +6) + one-time memory bonus **+8** on a completed act with a good ending. May complete the current stage, never jumps two stages in a day.
- **Stage-jump rules:** as 2(a) — completes a stage at most, never skips one. **[PROPOSED]**
- **Cooldown / aftermath:** no further lust-gaining act with her that day; sets the permanent memory token `spot_found` (see §6); future acts with the matched toy/zone pay a small permanent bonus (+1) because she remembers it works — the bonus is for *matching*, not for the toy. **[PROPOSED]**
- **Failure states:** wrong zone → she flinches / pulls back, scene ends cleanly, +0, trust −3 **[PROPOSED]**; wrong size class (too large for her) → discomfort, scene ends, +0, trust −5 **[PROPOSED]**; low arousal + deep zone → refused gently, +0 (deep pressure without tenting hurts — research-supported). A failed attempt does not consume the one-time skyrocket; it costs trust, and the player must re-discover the right combination.

### 2(c). Belly-bulge moment — the unforgettable feeling
**Research basis:** pressure/fullness is supported (Komisaruk et al. 2004, vagus pathway; tenting, Masters & Johnson 1966); **a visible belly bulge as a sensation is NOT studied** — the visible bulge is a visual/game shorthand for the supported pressure/fullness experience, labelled as such (`female-response.md` §3). The memory effect is extrapolation from peak-end + amygdala encoding, not a sex-specific finding.

- **Trigger conditions (ALL required):**
  - Stage ≥ Frenzy **[PROPOSED]**.
  - Deep insertion: a deep-zone act (deep anterior wall / fornices zone) attempted only when she is fully warmed up — high arousal, tenting present. Attempted at low arousal it is refused, never rewarded. **[Research-supported]**
  - A measured belly-displacement event: the act feeds from the **deformation system** — the belly mesh displacement measured during the deep act crosses a per-character threshold **[PROPOSED: displacement value set by the deformation pass, not by this doc — the wiring subagent must take the threshold from the deformation system's measured output, never invent a centimetre figure]**. The event is a *measured* deformation, not a scripted animation.
  - Her reaction: she reacts visibly (face combo + idle change from the catalog tells) in the moment — the reaction is part of the trigger, not decoration. If she does not react (low arousal, wrong zone), the event does not fire. **[PROPOSED]**
- **Lust jump [PROPOSED]:** capped interaction gain (max +6) + one-time memory bonus **+12** — the largest single memory bonus in the game, because this is the designed "unforgettable feeling" moment. May complete the current stage, never jumps two stages in a day.
- **Stage-jump rules:** as 2(a). **[PROPOSED]**
- **Cooldown / aftermath:** no further lust-gaining act with her that day; mandatory aftercare beat + next-day check-in; sets the permanent memory token `belly_bulge` (see §6).
- **The persistent "unforgettable feeling" memory [PROPOSED]:** `belly_bulge` is the game's strongest memory token. Once set, it **permanently raises her baseline** — her idle warmth, greeting, and willingness to be near the player sit one notch higher forever, and future deep-zone acts pay +1 extra because she remembers the feeling. It also **changes future interactions**: she mentions it later (recent-token dialogue), seeks the player out sooner at Frenzy, and her deep-zone acts use a different face/idle set (the "remembered" set) from then on. It never decays and is never overwritten. This is a game-design extrapolation from the peak-end / amygdala-encoding mechanism — label it as such in any player-facing text that references it (the game itself never explains the mechanism; it shows the behaviour change).
- **Failure states:** low arousal → refused gently, +0. Wrong zone → +0, no trust loss (a miss, not a mistake). Attempted deep act at low trust → refused, trust −3 **[PROPOSED]**. The displacement event firing without her reaction does not count — the trigger needs all three parts.

### Skyrocket rarity budget [PROPOSED]
- At most **one skyrocket per character per stage** (so a maximum of three across a full route: one in Awakened, one in Frenzy, one in the Frenzy → Insatiable push — and only if all gates are met). **[PROPOSED]**
- At most **one skyrocket per in-game day, island-wide** — the player cannot chain skyrockets across characters on the same day. **[PROPOSED]**
- A skyrocket is never required for Insatiable. Every route is completable on the slow path alone. Skyrockets shorten the *points*, never the *days*, and never the *story*.

---

## §3. Rough / fast as a per-character preference axis

**Research basis:** `rough-fast-cnc-dominance.md` §1, §7; `female-response.md` §7. Rough appeal is a large minority (~42%), not a majority; "fast" has no prevalence figure and is treated as rhythm variation. Intensity amplifies arousal inside trust; it does not create consent.

### 3.1 Five separate dials, never one "rough" switch
Each character has five independent preference dials, each discovered separately **[PROPOSED values are per-character data, set by the character's profile — the ranges below are the scale, not a character's values]**:
- **Pace** (slow ↔ fast) — tempo of an act. Scale 0–100, her sweet spot a narrow band (proposed width ±15 around her value).
- **Firmness** (gentle ↔ firm grip, harder movement). Scale 0–100.
- **Impact** (none ↔ light ↔ hard spanking, biting, hair-pulling). Tiered: none / light / hard, unlocked in order.
- **Language** (warm ↔ dirty talk / name-calling). Tiered; degradation has its own gate (see §7).
- **Control** (free ↔ held / directed / restrained). Tiered; overlaps with dominance (§5).

A character can want fast pace and hate impact; want to be told what to do and want no pain; want firmness and no language change. The dials are independent by design — collapsing them into one "rough" switch is the most common design error in the research, and this doc forbids it.

### 3.2 Discovery, never assumption
- No character starts with any dial visible or known. Gentle is the **default** at every stage; rough options unlock only as a discovered preference. A character who likes it rough still starts gentle — trust first, intensity later.
- Her sweet spot is discovered through small steps: the player tries a slightly firmer / faster / harder variant, watches her reaction (face combo, idle speed, gaze — the catalog tells), and the game records the reaction as a memory token. A right guess moves lust faster (proposed: +1 bonus on a matched act); a wrong guess costs trust (proposed: −3 for a mild miss, −5 for a hard miss such as impact when she wants none). **[PROPOSED]**
- **False leads are mandatory [PROPOSED]:** a character who jokes about rough play may not want it; a quiet, proper character may. The game signals leanings only through her own reactions, in small steps, and the player must be able to be wrong.
- **Some characters are NOT into rough at all.** Their route to Insatiable is equally complete, equally long, and equally rewarding, driven by talk, gifts, shared acts, studio, romance, and novelty. A non-rough path is never a failed route, a shorter route, or a "she just hasn't opened up yet" route. The cast must hold a real population split (see `LUST-RESEARCH.md` §6 for the numbers).

### 3.3 Stage gates for rough acts **[PROPOSED, from `female-response.md` §7 and `ds-bdsm.md` §4]**
- Light rough play (light spanking, hair-pulling, faster tempo): **Awakened+**, with trust (Relationship 25+).
- Harder impact / firm control: **Frenzy+**, with a history of light rough scenes with that character.
- Rough acts are never available at Unaware/Curious. The player cannot "open" with rough.

---

## §4. CNC as a top-tier gated scene type

**Research basis:** `rough-fast-cnc-dominance.md` §2; `female-response.md` §7; `ds-bdsm.md` §3.1, §6, §7. Fantasy is common (61–62%); practice is ~10%; CNC is by definition negotiated. The game implements **only** the version in which the stop always works — it must not copy the variant in which the safeword is removed.

- **Gate (ALL required):** stage **Frenzy at earliest**; Relationship 75+ **[PROPOSED]**; her hidden leaning discovered through play and recorded (a character whose profile does not include CNC never offers it, at any trust level); explicit in-game negotiation completed for *this* scene.
- **The negotiation is the gameplay.** Before the scene, the character states limits, the player agrees them, the stop is shown, aftercare is agreed. The negotiation screen is a real game screen, not a popup to click past. Contents: what the scene includes/excludes, hard limits (absolute, final), soft limits (maybes, only under stated conditions), the stop signal (traffic-light: Green = continue, Yellow = slow down / check in, Red = stop everything immediately — plus a non-verbal backup), and the aftercare plan. **[Community consensus]**
- **Inside the scene:** "no" or "stop" may be part of the script — but the **Stop button always works, always ends the scene at once, with no penalty, no lust loss, and no guilt text**. The character can also end the scene herself (she calls Yellow/Red). If the player breaks a stated limit, trust falls and the scene ends. **[PROPOSED]**
- **Aftercare is a game beat, not an afterthought:** a post-scene check-in interaction (talk, comfort) that restores mood/comfort and confirms she is well, plus a next-day check-in after a big scene. Skipping it costs trust (see §7).
- **CNC is never default, never assumed, never the first rough option.** It adds a scene type; it never gates Insatiable. A character who is not into CNC has an equally complete lust path without it.
- **CNC never skips a stage.** It is a scene type inside a stage, not a way past one.

---

## §5. Dominance types as per-character leanings

**Research basis:** `rough-fast-cnc-dominance.md` §3; `ds-bdsm.md` §2. The umbrella structure (dominant / submissive / switch; D/s = psychological-leaning, S/M = physical-leaning) is sourced. **Every curve shape and personality leaning below is design extrapolation, labelled per row in the research — do not present them as findings.**

Seven styles, each a separate leaning that unlocks different scene options **[PROPOSED]**:

| Style | What it is (system-level) | Curve shape [PROPOSED, extrapolation] | Scene options it unlocks |
|---|---|---|---|
| **Physical** — grip, holding, pinning, restraint, pace-setting | Control through the body | Fastest visible rise; steep attack, high peak, fast decay if not sustained | Restraint scenes, pace-led acts, held positions |
| **Psychological** — teasing, denial, anticipation, being known/seen | Control through attention and expectation | Slowest attack, longest build; desire rises *between* scenes, not only during them; sustained plateau | Teasing/denial scenes, anticipation beats, "she waits" holds |
| **Verbal / command** — orders, praise, degrading or affirming language | Control through words | Step-like rise: each command/answer is a small step up; a wrong tone drops it fast | Command scenes, praise scenes, degradation scenes (own gate, §7) |
| **Service-oriented** — caretaking, devotion, acts of service as the exchange | Control given through care | Slow, steady rise tied to the relationship meter, not the lust meter; small gains per act but decay-resistant | Service tasks, rituals, protocol scenes |
| **Sadistic / sensation** — intensity of sensation as the point | Control through sensation | Sharp spikes on each sensation beat, with a dip after; needs explicit intensity calibration per character — overshoot drops trust hard | Sensation scenes, calibrated impact scenes |
| **Protective / possessive** — guarding, claiming, "mine" framing | Control through territory | Rises on reunion beats; flat otherwise. Jealousy-driven spikes are the riskiest to design — they must never reward possessive behaviour toward the player by other characters | Claiming/reunion scenes, kept inside negotiated scenes only |
| **Financial** — control through money/gifts as the exchange | Category only | — (no curve claim) | Uses the existing gift system with explicit agreement only; never a separate paid mechanic, never a purchase with real money. No prevalence or arousal-curve claim is made. |

**Rules:**
- A character's style is a **leaning, not a locked identity** — and the player-side role is also a choice, not fixed. Many practitioners alternate by partner, mood, or activity (switch). A character can hold more than one leaning; most blend two or three.
- **Dominance and submission are not the same as sadism and masochism.** A character can want to be told what to do and want no pain at all, or want intense sensation and no orders. Track them as separate dials.
- **Never assign a style from a personality stereotype** without the player discovering it. A style becomes visible only after repeated negotiated scenes in which she shows it.
- **Attachment must not be used as a design rule** for assigning a character a style — the research tested that hypothesis and did not support it.
- Interest in dominance/submission is not a symptom and must not be written as one (Wismeijer & van Assen 2013).

---

## §6. MEMORY system — she remembers, not just the meter

**Research basis:** `narrative-immersion.md` §2 (Sims 2 memory tokens, Sims 3 LTR/STC, Sims 4 Sentiments, Stardew permanent tokens, Persona romance flag). A kept stage is a kept *number*; a "she won't forget" moment needs a kept *reason*.

### 6.1 Permanent flags (firsts and turning points) — one flag per milestone, never re-earned
Each flag is a single boolean per character, set once, surviving save/reload. The flags that exist **[PROPOSED list]**:
- `first_stage_change`, `first_shared_act`, `first_gift_liked`
- `first_fisting` (skyrocket §2a), `spot_found` (skyrocket §2b), `belly_bulge` (skyrocket §2c — the "unforgettable feeling" memory, §2c)
- `first_surrender` (first completed D/s scene, §7), `first_rough` (first rough act she enjoyed), `first_cnc` (first completed CNC scene, §4)
- `bouquet_given` (the player-initiated switch — see `NARRATIVE-IMMERSION.md`), `final_event_done`
- A flag is unambiguous in a bug report ("flag X is set" vs "the meter is 61") — that is part of why flags exist.

### 6.2 Memory tokens (Sims-2-style, capped list)
- Per character, a small capped list — **proposed cap: last 5 notable moments** — each token says *what happened* and whether it was good or bad for her (e.g. "first gift she liked", "the walk in the Forest", "the time the player stopped a scene when she asked"). **[PROPOSED]**
- **Recent tokens are conversation topics:** she mentions the recent ones in talk; older ones fade from dialogue but stay in the record. Recent memories weaken as conversation topics over time; the memory itself stays.
- **A token can be a callback and a modifier:** a token can change a later line, and can modify future gains (e.g. `spot_found` gives +1 on matched acts; `belly_bulge` gives +1 on deep-zone acts and a permanent baseline lift — §2c).
- **Decay split:** the *number* cools (decay −1/day, stage floor kept); the *tokens* stay. The Sims 2 split, applied here.

### 6.3 Gossip / secondhand memory (scoped)
- Sims 2 pattern, scoped tightly: **only between characters who were actually in the same area at the same time**, only as a hint line, never as a lust gain. If the player is seen with one character at a late stage, another character's greeting can shift once, lightly ("I saw you at the Lake with her"). That mention is itself a memory token on the witnessing character.
- The island must not pretend gossip travels island-wide instantly — even Sims 2 gossip only runs among Sims co-present on a loaded lot.
- Gossip never grants lust, never unlocks an act, and never reveals a stage number. It is a hint line, nothing more.

### 6.4 Behaviour change as the visible memory
- A memory token should be able to change idle behaviour for a while — e.g. after a liked gift she greets the player by name and lingers; after a refused act she is polite but keeps her distance for a day. Behaviour is the memory the player *sees* without opening a menu.
- Stage-visible behaviour already exists (hip sway at Awakened, seeking the player out at Frenzy, initiating at Insatiable — DESIGN.md §3); memory tokens layer on top of it: a token changes *how* she does the stage behaviour, not just whether she does it.
- When a flag changes what is available, the game shows the change in her behaviour, not by hiding it in a variable (no invisible romance flags — Mass Effect 2's failure mode).

---

## §7. D/s SYSTEM

**Research basis:** `ds-bdsm.md` in full. The 10 must-enforce consent rules below are carried verbatim in substance from `ds-bdsm.md` §7.

### 7.1 Roles discovered per scene
- No character starts with a fixed D/s label shown to the player. At Unaware/Curious the player sees personality (shy/forward, teasing/serious), not a role.
- **Leaning is two numbers, not one slider [PROPOSED]:** `lean_dom` and `lean_sub` (each 0–100), plus a `switch_flex` value that rises when she has enjoyed both roles. A high value on both = switch-leaning. A switch is not "halfway between" Dom and sub — she genuinely holds both.
- **Role is chosen per scene, in negotiation.** Before a D/s scene, the player and character agree who leads *this* scene. The character can propose a role ("she asks to lead this time") once her leaning is high enough — that proposal is itself a stage/relationship-gated event, not a menu the player forces.
- **Limits are per-role.** A character's hard/soft limits list can differ by role; the negotiation screen shows the limits for the role being negotiated, not a single global list.
- **Top/bottom vs Dom/sub are not collapsed into one slider** (community vocabulary; flagged unverified as a formal distinction in the research).

### 7.2 Consent / negotiation step (before every D/s scene)
Minimum contents, from the research — a full screen the first time with a character, a short confirmation with an established dynamic, **never skipped**, and anything *new* re-opens full negotiation:
- Hard limits (absolute no-gos — never crossed, never pressured, never "forgotten").
- Soft limits ("maybe, with conditions" — never a yes).
- Desired activities + intensity (1–10 scale) + duration (knowing a scene has an end point reduces anxiety).
- Safewords + non-verbal backup: traffic-light system — **Green** = keep going / more; **Yellow** = slow down, check in, approaching a limit; **Red** = stop immediately, scene over, aftercare begins. A non-verbal backup (dropping a held object, a tap pattern) is required whenever she may be unable to speak.
- Roles for this scene, and who sets the pace.
- Health / emotional state / triggers relevant today.
- What's off the table *today* (consent is per-scene).
- Aftercare plan, agreed *beforehand*.
- A practical tool shape for the game: a per-character **Yes / No / Maybe checklist** the player fills in *with* her over time — a starting point for negotiation, not a verdict.

### 7.3 Dominance / submission meters
- `lean_dom` / `lean_sub` / `switch_flex` (see §7.1) **[PROPOSED]**.
- **D/s is a multiplier, not a separate meter [PROPOSED]:** a negotiated D/s scene in which she surrenders (her choice, her safeword intact) gives a larger lust gain per interaction than a non-D/s act of the same stage — proposed multiplier **×1.5 on the interaction gain, capped at +6** — but only if trust, negotiation, and aftercare are all present. If any of those three is missing, the multiplier is 0 (the scene does not happen, or it ends early with no gain).
- **Surrender is character-led:** the accelerator only fires when the *character* surrenders (her leaning, her choice in negotiation). A player-forced "submit" option is not surrender and must not exist as a mechanic.

### 7.4 Scene types
From the taxonomy in `ds-bdsm.md` §4 (trust gates are minimums; a character's personality can raise the gate, never lower it):
- **Bondage / restraint** — Awakened+, Relationship 25+, negotiated for that character. Light restraint (scarves/hands) first; heavier forms need Frenzy+ and prior light-restraint scenes. Needs a prop (rope/cuffs/scarf) as a gate item, plus a release method and a non-verbal stop signal.
- **Impact play** — Awakened+, Relationship 25+, light (hand, low intensity) first. Higher intensity / implements need Frenzy+ and a history of light impact scenes. Intensity in waves, not a straight climb; visible intensity meter (1–10) set in negotiation, lowerable mid-scene with Yellow.
- **Sensation play** — Curious+ for lightest forms (feather/light touch, blindfold), Relationship 10+. Stronger temperature/pressure forms need Awakened+.
- **Roleplay** — Curious+ for light roleplay (no D/s content); Awakened+ when the roleplay carries a power-exchange frame, Relationship 25+. Roles end when the scene ends unless a longer dynamic is agreed.
- **Service** — Awakened+, Relationship 40+. Tasks, rituals, posture, presentation as devotion.
- **Teasing / denial (incl. edging)** — Awakened+ for light teasing; Frenzy+ for sustained denial/edging. Explicit agreement on what is delayed, for how long, and what ends the delay; she can end the denial at any time.
- **Praise / degradation (verbal play)** — Praise: Curious+, Relationship 10+ (lowest-risk verbal system). Degradation: Awakened+ minimum, Relationship 40+, **and** a per-character banned-word list agreed in negotiation; the player picks from a short menu of pre-approved tones, never free text. Degradation is never the default verbal mode and never appears before praise has been used successfully with that character. Consent to one kind of verbal play is not consent to the other.
- **Breath play / choking and other edge acts (knife, needle, blood, fear, extreme humiliation, medical, suspension): CATEGORY ONLY — NOT IMPLEMENTED.** Never unlocked, at any stage, at any trust level. They do not appear as locked/greyed-out menu items. If a player asks for a restricted act in-game, the character refuses plainly ("not that — never that"), not as a locked item that implies it could be unlocked later.

### 7.5 Scene structure (inside the scene)
Setup → warm-up ("never rush this") → build in **waves, not a straight line** (push, pull back, let intensity settle, push again) → peak → release (deliberate wind-down, not a sudden stop). A check-in prompt at each wave ("she looks at you — continue / ease off / stop"), the Stop button always visible, intensity shown rising and falling in waves. Non-verbal check-ins (thumbs up/down, a squeeze, a held object) that do not break the scene's frame.

### 7.6 Traffic-light safewords
Green = keep going / more. Yellow = slow down, check in, approaching a limit. Red = stop immediately, scene over, aftercare begins. The Stop button is the in-game safeword: it must work mid-scene, mid-animation, with no penalty, no guilt text, and no lust loss for using it.

### 7.7 Aftercare — a required closing step, with next-day check-in
- **Mandatory, not skippable.** After any D/s scene, the game moves into a short aftercare beat (comfort choices: water, blanket, hold her, reassure her, talk briefly) and *then* a next-day follow-up check-in for intense scenes. Aftercare covers both partners, not only her.
- **Aftercare banks the gain.** A scene without aftercare does not bank its trust gain. The peak is not the end of the curve — the *descent through aftercare* is what converts a spike into lasting stage progress. A scene that ends in Red/stop banks nothing and costs nothing (no punishment for stopping).
- **Skipping or mishandling aftercare has a visible cost:** reduced trust/relationship, slower lust gain next time, and the character visibly withdrawing. Completing it well is what makes the scene count towards the next stage.
- **"Drop" framing:** the community describes a post-scene comedown ("sub drop" / "dom drop") as the reason aftercare is required. The design must **not** present drop as a medical fact — it is community-informed planning advice (the closest documented analogue, post-coital dysphoria, is not the same condition). In-game, drop is shown only as behaviour (she is quiet, clingy, or tired after a big scene; the dominant side can feel second-guessing a day later) and is answered by the aftercare beat and the next-day check-in.

### 7.8 How D/s accelerates or gates stage progression
- **D/s never skips a stage.** Same stages, but with (a) a trust gate before the steeper part of the curve is available, (b) a wave shape inside scenes, and (c) a multiplier on lust gain earned by completing the full negotiation → scene → aftercare loop, not by the act alone (§7.3).
- **D/s gates:** no D/s act is available before negotiation has happened for that character; new D/s content is blocked outright when her needs are low; a refused negotiation is a gentle refusal with a cooldown (next in-game day) before the same request can be made again.
- **Base curve (no D/s):** slow, linear-ish, talk/gift/act-driven. **D/s curve:** same stages, steeper only after trust is banked through negotiated scenes + good aftercare.

### 7.9 The 10 must-enforce consent rules (from `ds-bdsm.md` §7 — MUST, not flavour)
1. **Negotiation before every D/s scene — no exceptions.** Full screen first time; short confirmation with an established dynamic; never skipped; anything new re-opens full negotiation.
2. **A stop that always works.** Visible Stop button on every act/interaction screen, ending the scene at once, mid-animation, with no penalty, no lust loss, no guilt/shame text. Traffic-light controls (Green/Yellow/Red) are the in-scene standard.
3. **Hard limits are absolute and visible.** Each character has a hard-limits list the player can view. A hard limit is never crossed, never pressured, never "forgotten", and never offered as a choice in a scene menu. Soft limits are "maybe, with conditions" and need a fresh negotiation to move.
4. **Consent is per-scene and revocable.** Consent for one scene, act, or role does not carry to the next scene, a different act, or the other role. A character can say no to something she previously allowed. A past yes is never a permanent unlock.
5. **Aftercare is mandatory, not skippable.** Every D/s scene ends in an aftercare beat; intense scenes get a next-day follow-up. Skipping or mishandling aftercare costs trust/relationship and slows future lust gain; completing it well banks the scene's trust gain.
6. **Needs-gate D/s.** A character who is tired, unhappy, or otherwise low does not negotiate new D/s content. She declines, plainly.
7. **No scene without the character's visible willingness.** Acts she is not ready for are refused gently and give +0 — never forced. A refused negotiation is a gentle refusal, not a failed check the player can retry immediately; a cooldown (next in-game day) applies.
8. **Degradation has its own gate.** Its own negotiation (welcome words, banned words, intensity, start/stop), separate from consent to any physical act. Pre-approved tones from a menu, never free text; banned words are per-character and never appear as options.
9. **Restricted categories are absent, not locked.** Breath play/choking and other edge acts do not appear as locked/greyed-out menu items. Their absence is a design fact, not a progression teaser.
10. **The submissive holds the stop power — in the fiction and in the UI.** The character can end a scene herself (she calls Yellow/Red, the scene ends, aftercare begins), and the player sees her do it. The player is never the only one who can stop a scene.

---

## §8. FREE-CREATIVE PLAY — sandbox scene builder

**Research basis:** `narrative-immersion.md` §3 (Honey Select 2 Studio, Koikatsu CharaStudio, The Sims Build Mode / utility AI).

### 8.1 What the sandbox combines
Four ingredients, always the same: **who** (which character, at which stage, in which mood) + **where** (which place, at which time of day) + **what** (which act/pose, from the catalogue) + **how it looks** (face, lighting, camera). Koikatsu's CharaStudio is the clearest statement of it; the island's version adds one ingredient the other games do not have: **stage**. A combination is only valid if the stage allows it, and the game says so plainly when it does not.

### 8.2 Validity rules
- **Stage gates:** acts are stage-gated (early acts at Curious, deeper acts at Awakened and up). Studio gives +0 before Awakened (she is not comfortable posing yet — she declines politely). An act she is not ready for is refused gently for +0, never forced.
- **Mood / needs checks:** a character who is tired, hungry, or unhappy will not do what the player asks, or will do it badly (Sims model). The gate is visible in her first; a state check produces a different scene, not just a blocked button.
- **Character-consistency record:** a free-play scene must never let the player make a character act against her own record (DESIGN.md §3: one personality record per character — reaction weights for shy/forward, teasing/serious, how fast she warms up). If Kiriko is cool and slow to warm up, the Studio pose picker must not offer her a forward pose at Unaware — or, if it does, she declines it in character. Consistency is the difference between "I am directing her" and "I am dressing a doll".
- **Consent checks:** the character can say no, and the no is real. A refusal is **in character and specific** ("not here", "not yet", "not like that"), not a generic "she refuses" — so the player learns what *would* work instead of just learning that something did not. A refused act costs nothing; every scene has a visible Stop button that ends it at once.
- **Unlocks grow the toy box:** the sandbox starts with what the player has earned (unlocked acts + owned toys + unlocked stages + discovered leanings) and grows as stages are earned. It never starts full.

### 8.3 Studio as the earned free-play mode
- Studio is the free-play reward for stages already earned (already the design: Studio gives +0 before Awakened). It is a **mode, not a cheat** — same character, same world, tools at the edge, one tap to return with her exactly where she was.
- **Start from presets, one layer at a time [PROPOSED]:** the player starts from a preset pose/animation from the acts catalogue (with its face combo listed), then changes one layer at a time — pose, then face, then light, then camera. A free-play tool that starts from a blank T-pose invites the player to build something broken; a tool that starts from a working scene invites them to make it theirs.
- **Constrain the fiction, free the camera:** she is only in one place at a time, following her schedule; she only has the moods her needs allow; she only has the acts her stage allows. The camera, lighting, and framing are free.
- **Studio and story deepen each other [PROPOSED]:** unlike HS2, where the two modes barely talk, a Studio session with a character at Awakened+ pays +2 (DESIGN.md) and can set a memory token ("a photo she liked"), so free play feeds the story instead of sitting beside it.

---

## §9. The secret-leaning discovery mechanic

**Research basis:** `rough-fast-cnc-dominance.md` §4; `female-response.md` §7; `narrative-immersion.md` §3.4. Real fantasies are often undisclosed (77% want to act on fantasies, under 20% have told a partner — Lehmiller 2018), which is what makes a discovery mechanic honest *if* it is built the right way.

- **Hidden preference, revealed gradually.** Each character has a hidden leaning profile (rough dials §3, dominance styles §5, CNC yes/no §4). It is revealed gradually through **trust + reactions + memory tokens**: talks, hints, her responses to gentler acts first, what she asks for when she feels safe. No leaning is visible at Unaware/Curious; hints appear from Awakened on.
- **False leads are possible [PROPOSED]:** a character who jokes about rough play may not want it; a quiet, proper character may; a character may enjoy fast pace and hate impact. The game signals leanings only through her own reactions, in small steps, and the player must be able to be wrong.
- **Wrong guesses cost trust [PROPOSED]:** guessing "she's secretly into it" and escalating without evidence is a failed read — trust/relationship falls (proposed −3 mild, −5 hard), she pulls back, the scene ends cleanly. The player learns to *listen* rather than to *assume*. That cost is what makes the discovery meaningful and ethical at the same time.
- **Discovery is never from appearance.** No leaning is read off her looks, her species, her outfit, or "most women". Only her own reactions count.
- **Absence is a complete answer.** A character with no rough/CNC/dominance leaning is not a puzzle to solve or a door that hasn't opened yet — her leaning profile is "none", discovered the same way, and her route is equally complete (see §3.2).

---

## Open questions for the wiring subagent (do not guess — flag if blocked)
- The belly-bulge displacement threshold must come from the deformation system's measured output, not from this doc.
- Per-character zone / rhythm / size-class preferences, liked-gift lists, and leaning profiles are per-character data — OWED until authored per character (DESIGN.md open questions 1, 4).
- Final events per character are OWED (DESIGN.md open question 2) — skyrockets and D/s never substitute for a final event.
- `stages.mjs` must be updated to the §0 thresholds and caps (see `LUST-RESEARCH.md` §8).
