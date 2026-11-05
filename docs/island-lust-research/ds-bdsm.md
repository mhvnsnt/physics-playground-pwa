# D/s and BDSM Systems — Research for the Island Game

**Status:** Research only. Not a design doc, not a build. All characters are adults; private adult project.
**Date:** 2026-11-04.
**How this fits the game:** Lyra base + Honey Select 2 + Monster Girl Island + Sims mix. Each island character has a hidden lust meter (0–100) and stages Unaware → Curious → Awakened → Frenzy → Insatiable. D/s is a system that can accelerate or gate stage progression — it is never a shortcut past consent or trust.

**Fit note — read first:** the staged design and the staged code disagree on stage thresholds, and the design doc must pick one before this system is built. `~/workspace/island-game-design/DESIGN.md` §4 uses Unaware 0–19, Curious 20–39, Awakened 40–59, Frenzy 60–84, Insatiable 85–100. `~/workspace/island-wiring/systems/shared/stages.mjs` uses 0 / 25 / 50 / 75 / 95. This research uses the DESIGN.md stage names and the DESIGN.md caps (no single interaction moves lust more than +6; a stage change always needs repeated contact over more than one in-game day; lust decays −1 per ignored day, never below the bottom of the current stage; low energy/mood halves lust gains). It does not resolve the threshold conflict — that is for the design doc.

**Evidence labels used throughout:**
- **[Research]** — peer-reviewed study or systematic review, named where the source names it.
- **[Community consensus]** — a rule or practice repeated across multiple independent kink-education / community sources, with no single study behind it.
- **[Anecdote / practitioner report]** — what practitioners report feeling; useful for game feel, not proof of a mechanism.
- **[Unverified]** — claimed by a source but not checked against a primary source in this pass.

**Language rule for this file:** system-level only. No graphic sexual detail, no erotica, no how-to for any restricted act (see §6). Where a source gives explicit example phrases, this file summarises the *kind* of language (affirming vs. demeaning, negotiated in advance) instead of quoting it.

---

## 1. Consent frameworks: SSC, RACK, PRICK

BDSM is an umbrella term for Bondage/Discipline, Dominance/Submission, and Sadism/Masochism — overlapping practices built on power exchange, sensation, and psychological intensity, not a single activity [Community consensus — BDSM Authority; KinkTest].

### 1.1 What each framework actually requires

| Framework | Stands for | What it requires | Where it came from |
|---|---|---|---|
| **SSC** | Safe, Sane, Consensual | (1) **Safe:** minimise risk of real, permanent physical or psychological harm; (2) **Sane:** everyone is sober, of sound mind, and able to make sound decisions; (3) **Consensual:** every action has the explicit, informed, ongoing agreement of everyone involved. | Coined in the 1980s by David Stein; the foundational framework, and the common entry point for newcomers and for low-to-moderate-risk play [Community consensus — BDSM Authority; Sergio Rebelo Therapy; SYNR]. |
| **RACK** | Risk-Aware Consensual Kink | Participants explicitly research, acknowledge, and accept the **inherent** risks of an activity — not just theoretical risks, but the specific risks of this activity, with this partner, in this context — and then make an informed, voluntary decision to proceed. It does **not** promise the activity is safe. | Developed in the 1990s as a response to SSC, because some activities can never be made 100% safe [Community consensus — Sergio Rebelo Therapy; SYNR; BDSM Authority]. |
| **PRICK** | Personal Responsibility, Informed Consensual Kink | Everything RACK requires, **plus** explicit individual accountability: each person owns their own education and preparation before play. It directly challenges two assumptions — that a dominant is omniscient/infallible, and that a submissive is a passive recipient with no agency. The submissive is responsible for communicating limits and tracking their own state; the dominant is responsible for their skill level and emotional regulation. | Builds on RACK; the newest of the three [Community consensus — Sergio Rebelo Therapy; SYNR]. One source expands PRICK as "Personal Responsibility, Informed Consent, Communication, Kindness" — that variant wording is **[Unverified]** against the other sources, which give "Personal Responsibility, Informed Consensual Kink" [KinkTest vs. Sergio Rebelo Therapy / SYNR]. |

### 1.2 How they differ — and what that means for the game

- **SSC vs. RACK is a difference of honesty about risk, not a disagreement about consent.** SSC frames play as "kept as safe as reasonably possible"; RACK says "safe" is never absolute for some activities and focuses on consenting to *known* risks with eyes open. "Both put consent at the center, so most people borrow from both" [Community consensus — BDSM Authority]. A caning scene, for example, is never completely safe — its risk can be managed but not eliminated [Community consensus — SYNR].
- **PRICK adds who is responsible.** SSC and RACK describe the *activity*; PRICK describes the *people* — each side must do the homework first. That is the framework that most directly maps to a game: the player cannot be treated as automatically competent, and the character cannot be treated as automatically passive.
- **No framework is presented as superior.** "No safety model is inherently superior to another" in kink education / psychosexual practice [Community consensus — Sergio Rebelo Therapy]. The practical direction all three point in is the same: know what you are doing, be honest about risk, and only proceed with genuine consent [Community consensus — SYNR].

### 1.3 What translates into game mechanics

| Real-world requirement | Game translation (for the design doc) |
|---|---|
| Explicit, informed, ongoing agreement | A **negotiation step before any D/s scene**: the player picks what is on the table (activities, intensity, duration) and the character shows/agrees her limits. No D/s act is available before this step has happened for that character. |
| Consent can be withdrawn at any time | **Revocable consent, always:** the Stop control already required in DESIGN.md §4 ("a visible Stop button that ends the scene at once… No scene continues past a stop") is the in-game safeword. It must work mid-scene, mid-animation, with no penalty, no guilt text, and no lust loss for using it. |
| Sober / sound state of mind (SSC "Sane") | Gate D/s scenes on the Sims-side needs: DESIGN.md already halves lust gains when energy/mood are low. Extend that — a character who is tired, upset, or otherwise low does not negotiate new D/s content at all; she declines, plainly. |
| Risk-aware (RACK) | The game shows a **risk/intensity label** per act before the player confirms it (e.g. "light / moderate / intense"), and higher-intensity acts stay locked until trust + stage + prior negotiation are all met. The game never presents a high-intensity act as "safe" or consequence-free. |
| Personal responsibility (PRICK) | Both sides have visible state: the player sees what *they* have unlocked/learned (a simple "you have done this before with her" record), and the character has her own limits record that the player can view. The character can also say no to something she previously allowed — consent is per-scene, not a permanent unlock. |

---

## 2. Power-exchange roles: dominant / submissive / switch

### 2.1 The roles, as the community describes them

- **Dominant (Dom / Top):** takes charge, sets boundaries, initiates activities, guides the scene — providing structure, direction, and a sense of security. Dominance is described as an active role requiring creativity, responsibility, and close attention to the submissive's limits and desires; it is not only stern commands — it can be gentle guidance or quiet presence [Community consensus — CraveU; BeMoreKinky].
- **Submissive (sub / Bottom):** surrenders control, follows directions, and focuses on the sensations and experiences provided. Sources stress this is an **active choice** — "a powerful act of trust and vulnerability", not weakness — and that "the submissive holds immense power through their consent and the use of safewords" [Community consensus — CraveU].
- **Switch:** someone who enjoys **both** roles, depending on mood, partner, energy level, or the specific scene. Switching is "not indecision, inconsistency, or a lack of clarity" — it is a legitimate identity in its own right [Community consensus — LoveRays; FemDomFindom]. Switches often have a general leaning (e.g. "70% Dominant") or decide by the energy of the moment; either is valid as long as it is communicated [Community consensus — LoveRays]. A switch may have **different limits in each role** — for example enjoying impact play as a submissive but not wanting to deliver it as a dominant — and those differences must be identified before play [Community consensus — LoveRays].
- **Top/bottom vs. Dom/sub:** the sources use "Top/Bottom" for who does / receives an act in a scene and "Dom/sub" for who holds the power in the dynamic. They overlap but are not identical; the game should not collapse them into one slider. **[Unverified]** as a formal distinction in the peer-reviewed literature — this is community vocabulary.

### 2.2 How roles are discovered and negotiated, not assigned

- **Roles emerge through exploration, not assignment.** "Many people discover their switch tendencies only after exploring the dynamics for a while" [Community consensus — LoveRays]; a person still exploring whether they are dominant, submissive, or both is *exploring* — a switch is someone who has discovered, through that exploration, that both genuinely fit [Community consensus — FemDomFindom]. Educator Midori is quoted in the sources as saying roles in BDSM are like "masks" that let people enact parts of themselves that would otherwise stay hidden [Anecdote / practitioner report, via BeMoreKinky].
- **Negotiation is per-scene and per-role.** Because a switch's limits, triggers, and aftercare needs can differ by role, negotiation has to cover *which role this scene* and *what that role needs afterwards* [Community consensus — LoveRays]. Aftercare and post-scene check-ins are described as essential for switches, who benefit from processing both sides of a scene [Community consensus — LoveRays].
- **Trying both roles builds empathy for each role.** Switches report that experiencing both sides heightens empathy and competence in each — "being a submissive makes me better as a dominant… and being a dominant makes me a more subservient submissive" [Anecdote / practitioner report — BeMoreKinky]. The community framing is that a switch "knows, from the inside, what it is to hold authority and what it is to surrender it" [Community consensus — FemDomFindom].
- **Research gap:** "Research specifically on switches is limited, with most BDSM research treating dominant and submissive as categories without focusing specifically on those who occupy both" [Community consensus — FemDomFindom]. The game should therefore treat switch-leaning as a *discovered* trait (see below), not as a researched, fixed category.

### 2.3 Game translation — leaning emerges over time

- **No character starts with a fixed D/s label shown to the player.** At Unaware/Curious, the player sees personality (shy/forward, teasing/serious — already in DESIGN.md §3), not a role. A leaning becomes visible only after repeated negotiated scenes: e.g. a character who repeatedly asks the player to take charge, or who repeatedly takes charge herself, builds a visible leaning value.
- **Leaning is two numbers, not one slider:** `lean_dom` and `lean_sub` (each 0–100), plus a `switch_flex` value that rises when the character has enjoyed both roles. A high value on both = switch-leaning. This matches the sources: a switch is not "halfway between" Dom and sub, she genuinely holds both.
- **Role is chosen per scene, in negotiation.** Before a D/s scene, the player and character agree who leads *this* scene. The character can propose a role ("she asks to lead this time") once her leaning is high enough — that proposal is itself a stage/relationship-gated event, not a menu the player forces.
- **Limits are per-role.** A character's hard/soft limits list (see §3) can differ by role; the negotiation screen shows the limits for the role being negotiated, not a single global list.

---

## 3. Scene structure: negotiation → scene → aftercare

A scene is "the full experience: from the first conversation about limits to the final moment of aftercare" [Community consensus — KinksterHub]. Its arc is consistently described in three phases, with setup/warm-up/build/peak/release inside the middle phase [Community consensus — KinksterHub; SexSkills BDSM skill].

### 3.1 Phase 1 — Negotiation (before anything happens)

Negotiation is "the conversation that happens before any scene begins… the thing that makes the scene actually work" [Community consensus — KinkChecklist]. It is described as **non-negotiable — negotiation is part of consent** [Community consensus — KinksterHub]. Minimum contents, across sources:

| Negotiation item | What it covers |
|---|---|
| **Hard limits** | Absolute no-gos. "Never crossed, never pressured, never 'forgotten'" [Community consensus — SexSkills]. Examples in sources are given at category level (e.g. no blood, no permanent marks, no specific body parts, no specific psychological triggers) [Community consensus — Yvex]. |
| **Soft limits** | Things that might be negotiable given the right conditions, or that the person is unsure about. Distinct from hard limits; a soft limit is a "maybe, with conditions", never a yes [Community consensus — KinkChecklist]. |
| **Desired activities + intensity + duration** | What will happen, roughly how intense (sources describe a 1–10 intensity scale), and roughly how long; knowing a scene has an end point reduces anxiety for both partners [Community consensus — KinkChecklist; Yvex]. |
| **Safewords + non-verbal backup** | Which word/signal means pause, which means stop; a non-verbal backup (dropping a held object, a tap pattern, a hand squeeze) is required whenever the submissive may be unable to speak [Community consensus — KinkChecklist; SexSkills]. The traffic-light system is standard: **Green** = keep going / more; **Yellow** = slow down, check in, approaching a limit; **Red** = stop immediately, scene over, aftercare begins [Community consensus — SexSkills; KinkChecklist]. |
| **Roles** | Dom/sub (or Top/bottom) for this scene, and who sets the pace [Community consensus — KinksterHub]. |
| **Health / emotional state / triggers** | Physical health concerns, emotional states, and triggers that are relevant today [Community consensus — KinksterHub]. |
| **What's off the table *today*** | Activities that may be fine in general but are not right for this specific scene, day, or headspace [Community consensus — KinkChecklist]. Consent is per-scene. |
| **Aftercare plan** | What each partner needs when the scene ends — negotiated *beforehand*, so nobody has to figure it out while in an altered emotional state [Community consensus — KinkChecklist]. |

A practical community tool is the **Yes / No / Maybe checklist** (also called a kink checklist): a long list of activities each partner marks as yes, no, or maybe, used as the starting point for negotiation rather than as a verdict [Community consensus — Sex Gets Real checklist; High Protocol]. The game can use exactly this shape: a per-character checklist the player fills in *with* her over time.

**Consent is revocable at every point.** "Consent can be withdrawn at any point — before, during, or after a scene" [Community consensus — KinkChecklist]. In the stricter consensual-non-consent framing, the safeword is the *only* word that stops things and hard limits are never crossed even in that frame [Community consensus — SexSkills CNC reference]. **Design note:** the island game should not implement a CNC frame in which the character's "no" is treated as script — that would break the game's own Stop rule. If CNC-like roleplay is ever considered, it needs its own design pass and is out of scope for this research.

### 3.2 Phase 2 — The scene (the play itself)

Structure inside the scene, as described across sources [Community consensus — SexSkills; KinksterHub]:

1. **Setup** — the space is prepared; implements/restraints within reach, safety tools at hand. The preparation is part of the ritual.
2. **Warm-up** — touch, caress, light sensation. "Never rush this."
3. **Build** — sensation and control escalate **in waves, not a straight line**: push, pull back, let intensity settle, then push again.
4. **Peak** — the most intense portion of the scene.
5. **Release** — intensity falls; the scene winds down deliberately, it does not just stop.

During the scene, the dominant is expected to check in — including **non-verbal check-ins** (thumbs up/down, a squeeze, a held object) that do not break the scene's frame [Community consensus — SexSkills CNC reference]. The submissive retains the power to stop the experience at any moment; "the power to stop is the power that makes the surrender safe" [Community consensus — SexSkills CNC reference].

**Game translation:** a D/s scene in the game is a short sequence with visible beats (warm-up → waves → peak → release), a check-in prompt at each wave ("she looks at you — continue / ease off / stop"), and the Stop button always visible. Intensity is a number the player can see rising and falling in waves, not a single climb.

### 3.3 Phase 3 — Aftercare (required closing step, not optional)

**What aftercare is:** "the period of care, comfort and reconnection that follows a BDSM scene… the final and essential component of every ethical BDSM encounter" [Community consensus — Kink Academy]. It is "the intentional, agreed-upon care partners give each other after a BDSM scene to manage physical comfort, emotional recovery, and the neurochemical comedown ('drop')" [Community consensus — CuffPlay]. It covers **both** partners, not only the submissive [Community consensus — KinkChecklist].

**What it contains** (contents vary by person and are negotiated beforehand):

| Aftercare element | Examples from sources |
|---|---|
| Physical care | Hydration (water/electrolyte drink), food/snack, blanket/warmth, tending to any marks or sore spots, massage, cuddling/holding [Community consensus — KinkChecklist; Kink Academy; BeMoreKinky]. |
| Emotional care / reassurance | Verbal reassurance, being present and comforting, reaffirming that everything was consensual, helping the partner return to everyday roles ("bring each other back to reality and readopt their day-to-day roles, resetting their equilibrium") [Community consensus — BeMoreKinky; SexSkills CNC reference]. |
| Debrief | A brief, low-pressure conversation about what felt good and what did not — "usually best done 24 hours later, not immediately" for the fuller version [Community consensus — KinkChecklist]. In the CNC framing, "debrief follows — what worked, what felt off, what changes" [Community consensus — SexSkills CNC reference]. |
| Follow-up over time | For intense play, aftercare "can extend over the following one to three days" [Community consensus — CuffPlay]. |

**Why it is treated as required — the "drop" mechanism:**

- During an intense scene the body releases a surge of adrenaline, cortisol, endorphins, dopamine, oxytocin, and endocannabinoids, producing an altered state practitioners call **subspace** (submissive) or a flow-like state (dominant, sometimes called "topspace") [Community consensus — BeMoreKinky; Kink Academy; BiologyInsights].
- When the scene ends, those levels can fall sharply. Practitioners call the crash **subdrop** (submissive) or **dom drop / top drop** (dominant): sadness, clinginess, body aches, dissociation, or, for the dominant, self-doubt, second-guessing, emotional flatness — appearing minutes to hours, sometimes a day or two later [Community consensus — CuffPlay; BeMoreKinky; Kink Academy].
- **Evidence status — label this carefully in the design doc:**
  - **[Research]** Sagarin et al. (2009) measured cortisol and other hormonal shifts in couples during consensual sadomasochistic activity and found measurable post-scene changes in physiological and closeness measures [cited in CuffPlay; BiologyInsights]. A systematic review (Wuyts & Morrens, 2021, doi:10.1016/j.jsxm.2021.11.002) found cortisol rises significantly in submissives during scenes, with endocannabinoid levels spiking alongside; when couples reported a positive scene, cortisol dropped back down afterwards alongside increased relationship closeness [cited in BeMoreKinky].
  - **[Research, adjacent]** Post-coital dysphoria ("post-sex blues") is documented in mainstream sex research: a 2015 study (Schweitzer, O'Brien & Burri, *Sexual Medicine*, 230 women) found 46% had experienced it at least once, ~5% more than occasionally; a 2019 follow-up found broadly similar prevalence in men (41%) [cited in CuffPlay; BeMoreKinky]. The mechanism — sharp post-arousal hormonal fall — overlaps with what kink communities describe as drop, **but it is not the same condition** [Community consensus — CuffPlay].
  - **[Unverified / not clinical]** "There is no strong clinical literature that maps directly onto either label [sub drop / dom drop]… What research does not show: that sub drop and dom drop are clinical diagnoses, that every scene follows the same timeline, or that aftercare is a proven medical intervention" [Community consensus — CuffPlay]. Aftercare is community-informed planning advice, labelled as practice-based rather than medical fact.
  - **[Research]** Wismeijer & van Assen (2013, *Journal of Sexual Medicine*, 902 BDSM practitioners vs. 432 controls) found practitioners on average less neurotic, more extraverted, more open to new experiences, more conscientious, less sensitive to rejection, and higher in subjective well-being — i.e. the population is not, on average, psychologically unwell [Research — cited in Medical Daily; FemDomFindom; Yvex]. The authors concluded BDSM "may be thought of as a recreational leisure, rather than the expression of psychopathological processes" [Research — Wismeijer & van Assen 2013, via Medical Daily].
- **Why skipping aftercare matters in the sources:** "Without it, even well-negotiated, physically safe scenes can leave participants feeling emotionally abandoned, vulnerable, confused or distressed" [Community consensus — Kink Academy]. "Failure to provide agreed-upon aftercare is a breach of the sexual contract and can result in severe emotional whiplash" [Community consensus — Yvex]. Aftercare is also where the dominant's drop is caught: dominants "can feel guilt… second-guessing decisions… shame about what you enjoyed", often delayed 24–48 hours [Community consensus — BeMoreKinky].

**Game translation:** aftercare is a **mandatory scene phase, not a skippable cutscene**. After any D/s scene, the game moves into a short aftercare beat (comfort choices: water, blanket, hold her, reassure her, talk briefly) and *then* a next-day follow-up check-in for intense scenes. Skipping aftercare — or choosing a cold/dismissive aftercare option — must have a visible cost: reduced trust/relationship, slower lust gain next time, and the character visibly withdrawing. Completing aftercare well is what *banks* the scene's trust gain. This is the single most design-load-bearing finding in this file.

---

## 4. Kink / fetish taxonomy for a game system

**Definitions first:** "Kink" is a broad, informal term for an erotic interest, practice, or dynamic outside conventional sex. "Fetish" usually means a strong erotic focus on a specific object, material, body part, or situation. "BDSM" is the umbrella for bondage/discipline, dominance/submission, and sadism/masochism; it is not a synonym for every fetish [Community consensus — BlushCast]. Categories below overlap in real play — sources stress they are "not rigid boxes, but reference points that help people communicate, prepare, and choose deliberately" [Community consensus — High Protocol].

**Trust gate key (game terms, mapped to DESIGN.md):** Relationship is 0–100, visible as hearts from the start; gifts need 10+, shared acts 25+, studio 40+ (and Awakened lust), final event 75+ and Insatiable. Lust stages are Unaware → Curious → Awakened → Frenzy → Insatiable. The "Trust gate" column below uses those existing gates plus a per-system minimum, so the design doc can implement it without inventing a second currency. "Prop" means an in-world item (shop-bought or found), not a real-world purchase guide.

| System | What it is (system level) | Requires | Player-visible feedback | Trust gate |
|---|---|---|---|---|
| **Bondage / restraint** | Limiting movement (rope, cuffs, scarves, positional restriction) so agency shifts: the restrained partner experiences vulnerability and the restraining partner holds responsibility. "By limiting movement, restraint shifts agency. It can feel calming, exposing, erotic, or deeply vulnerable" [Community consensus — High Protocol]. Restraint is also described as translating psychological trust into a tangible boundary [Anecdote — Gothic Bite Magazine]. | Explicit negotiation; agreed body areas and duration; a release method and a non-verbal stop signal (the restrained partner may not be able to speak); the restraining partner stays attentive and present [Community consensus — High Protocol; BlushCast]. | Idle/movement changes: restricted poses, slower movement, held stillness; the character's face shows focus/trust (gaze hold, relaxed brow) or distress (tension, looking away) if intensity is too high; a visible "restraint on/off" state. | Awakened+; Relationship 25+; negotiated for that character. Light restraint (scarves/hands) is the entry form; heavier forms need Frenzy+ and prior light-restraint scenes. |
| **Impact play (spanking / flogging / paddling)** | Consensual striking with hand or a purpose-made implement on agreed body areas, in rhythm. Sources describe it as "about rhythm, anticipation, endurance, and control as much as sensation" and note it can be erotic, grounding, cathartic, or emotionally regulating [Community consensus — High Protocol; BlushCast]. Spanking is the lightest, most common entry form (open hand, often for sensation, sound, roleplay, or power) [Community consensus — BlushCast]. | Agreed body areas and intensity (never assumed); warm-up first; intensity in waves, not a straight climb; check-ins; aftercare. Body area and intensity "must be agreed rather than assumed" [Community consensus — BlushCast]. | Rhythmic animation + sound beat; the character's face/body response scales with intensity (flinch → relax into rhythm → peak response); a visible intensity meter (1–10 scale, per Yvex) the player sets in negotiation and can lower mid-scene with Yellow. | Awakened+; Relationship 25+; light (hand, low intensity) first. Higher intensity / implements need Frenzy+ and a history of light impact scenes with that character. |
| **Sensation play** | Controlled sensation through touch, texture, temperature (warm/cool), tickling, scratching, light pressure, or sensory deprivation (e.g. blindfold). "Often slow and intimate, even when intense" [Community consensus — High Protocol]. Includes the Sensualist archetype: flooding or gently teasing the senses (silk, fur, feathers, ice, warm stones, blindfold then sudden gentle touch) to build heightened awareness and erotic charge [Community consensus — Medium / Perfect Couple]. | Negotiation of which sensations are welcome; agreement on areas; for deprivation, a non-verbal stop signal (the partner cannot see/hear the check-in) [Community consensus — High Protocol; BlushCast]. | Slow, visible sensory reactions: shiver, gooseflesh proxy (skin shader/texture cue), breath/idle-speed change, eyes closing, leaning into or away from the touch; blindfold = a visible prop state + heightened reaction to the next touch. | Curious+ (lightest forms: feather/light touch, blindfold); Relationship 10+. Stronger temperature/pressure forms need Awakened+. |
| **Roleplay** | Agreed scenarios and roles (e.g. teacher/student, boss/secretary, maid/servant, uniforms — the common community examples) that give the power exchange a story frame [Community consensus — Sex Gets Real checklist; BlushCast]. Roleplay is also the frame that lets people "enact parts of ourselves that otherwise would stay hidden" [Community consensus — Easton & Hardy, via BeMoreKinky]. | Both partners agree the scenario, the roles, and what is in/out of the scene; the scenario ends when the scene ends (roles do not leak into the rest of the game unless the player and character agree a longer dynamic). | Costume/prop change, a different greeting and posture set for the scene, scenario-specific dialogue written fresh for this game; the character returns to her normal presentation in aftercare. | Curious+ for light roleplay (no D/s content); Awakened+ when the roleplay carries a power-exchange frame. Relationship 25+ for the power-exchange version. |
| **Service** | Tasks, rituals, posture, presentation, and behavioural rules performed as an act of devotion/Submission — e.g. bringing something, kneeling, following a small protocol. "It often looks subtle from the outside, but can be deeply intense from the inside" [Community consensus — High Protocol]. Includes chores, fetching, and "permission play" (asking before acting) in community checklists [Community consensus — Sex Gets Real checklist]. | Clear, agreed tasks and rules; the dominant gives clear instructions; the submissive can stop the service frame at any time; service is never a substitute for negotiation [Community consensus — High Protocol]. | The character performs the task visibly (walks over, kneels, presents an item); a small protocol cue (posture change, waiting pose); approval feedback from the player (praise — see below) raises her visible warmth. | Awakened+; Relationship 40+ (it reads as devotion, so it needs the trust that studio also needs). |
| **Teasing / denial (incl. edging)** | Arousal is built while a desired touch or release is delayed under agreed rules. "Consent to teasing is not consent to indefinite frustration" [Community consensus — BlushCast]. Edging = bringing someone close to release, then stopping or slowing, sometimes repeatedly; denial games include permission-based play and timed teasing [Community consensus — Medium / Perfect Couple]. Teasing "requires clear consent and negotiation upfront, especially around orgasm denial limits" [Community consensus — Medium]. | Explicit agreement on what is delayed, for how long, and what ends the delay; a clear release condition; the submissive can end the denial at any time (Yellow/Red still apply) [Community consensus — BlushCast; Medium]. | The clearest visible feedback in the whole table: the character's arousal curve becomes *visible* — building (K1 pleasure-build in DESIGN.md terms), held at a plateau, pulled back, then released. Idle speed, breathing proxy, face (lip part, half-lidded hold) all track the build/hold/release waves. | Awakened+ for light teasing; Frenzy+ for sustained denial/edging (it is the most anticipation-driven system, so it needs the highest trust before it is used for long). |
| **Praise / degradation (verbal play)** | Consensual roleplay language that shapes the submissive's emotional state with words. Praise and degradation "run on the same engine, a trusted partner deliberately shaping your emotional state with words, but they point it in opposite directions: demeaning language versus affirming language" [Community consensus — FetishAura; Second Banana]. Degradation = consensual erotic humiliation inside a negotiated frame: "the harsh words are a role, not a sincere judgment" and "not on real cruelty or genuine disrespect" [Community consensus — FetishAura]. Praise = affirming language ("you are doing so well") [Community consensus — FetishAura]. Both share the same requirements: trust, negotiated limits, safewords, aftercare [Community consensus — FetishAura]. | The strictest verbal negotiation in the table: **which words/themes are welcome, which words are banned, how intense, where it starts and stops** — agreed while calm, sober, and not aroused [Community consensus — FetishAura]. Consent to one kind of verbal play is not consent to the other, and consent to bondage is not consent to degrading language [Community consensus — SpeakMyDesires]. Banned-word lists are per-character (a word that is hot for one character can hit a real trigger for another) [Community consensus — BeMoreKinky SPH guide]. | Praise: visible lift — brighter expression, smile, posture straightening, faster warm response to the next interaction. Degradation (only inside a negotiated scene): flushed/embarrassed read (gaze down, lip bite, blush proxy where the mesh supports it — cf. DESIGN.md: flushed-cheek tells are OWED on most models, so do not fake them with a smile), followed by reassurance in aftercare. The *contrast* between scene language and aftercare language is itself the feedback. | Praise: Curious+; Relationship 10+ (it is the lowest-risk verbal system). Degradation: Awakened+ minimum, Relationship 40+, **and** a per-character banned-word list agreed in negotiation; the player picks from a short menu of pre-approved tones, never free text. Degradation is never the default verbal mode and never appears before praise has been used successfully with that character. |
| **Breath play / choking** | **CATEGORY ONLY — NOT IMPLEMENTED.** See §6. | — | — | **Never unlocked.** |
| **Other edge play (knife, needle, blood, fear, extreme humiliation, medical)** | **CATEGORY ONLY — NOT IMPLEMENTED.** Named here so the design doc can close the door explicitly. High Protocol lists these as "edge play… activities that carry higher levels of risk" [Community consensus — High Protocol]. | — | — | **Never unlocked.** |

**Notes on the table:**
- "Player-visible feedback" is deliberately written in DESIGN.md's own tell language (face codes, idle speed, gaze, posture) so the design doc can map each row to existing tells (F/G/K/B codes) instead of inventing new ones.
- Every row's trust gate is a *minimum*. A character's personality (DESIGN.md §3: e.g. Kiriko is slow-burn, Adri warms fast) can raise the gate for her; nothing in this research lowers a gate.
- Props: restraint and impact rows need a prop (rope/cuffs/scarf, implement) that the player obtains in-world (shop/craft). The prop is a *gate item*, not a power item — owning it does not unlock the act; negotiation + trust does.

---

## 5. How D/s changes an arousal / desire curve

### 5.1 What the research and community sources agree on

**Trust-gated escalation.** The consistent claim across sources is that surrender only works inside a container of safety and trust: "The negotiation process itself… establishes a container of safety and trust that allows for the exploration of intense scenarios" [Community consensus — Yvex]. In game terms, trust is not flavour — it is the *mechanic* that determines how steep the arousal curve can get. A low-trust character's curve is flat and slow (talk/gift-driven, DESIGN.md §5); a high-trust character's curve can rise faster *because* the player has banked negotiated scenes + good aftercare. That maps directly onto DESIGN.md's existing rule that acts give +2 to +6 by act and by stage, with acts the character is not ready for refused gently (+0, never forced).

**Surrender as an accelerator.** The mechanism most often described is "escape from self": handing decision-making to a trusted partner quiets self-monitoring, self-evaluation, and planning, which practitioners report as release and relief [Community consensus — NeuroLaunch]. Surrender is described as "by surrendering, you become free" — letting go of everyday decision burden [Anecdote — BeMoreKinky bondage psychology]. The submissive role is associated in one study with **transient hypofrontality** (temporary quieting of the prefrontal cortex — planning, self-monitoring, critical judgment), while the dominant role is associated with a **flow** state (deep, focused absorption) [Research — Ambler et al., cited in BiologyInsights]. Submissives also showed some features of flow on top of hypofrontality. **Game translation:** surrender is a *multiplier*, not a separate meter. A negotiated D/s scene in which the character surrenders (her choice, her safeword intact) gives a larger lust gain per interaction than a non-D/s act of the same stage — but only if trust, negotiation, and aftercare are all present. If any of those three is missing, the multiplier is 0 (the scene does not happen, or it ends early with no gain).

**Anticipation and structure are the engine, not just intensity.** Multiple sources stress that anticipation is doing the work: "The loss of control creates anticipation, which can heighten arousal" [Anecdote — BeMoreKinky]; when restrained, "being unaware of what could happen next becomes part of the appeal, and the anticipation can become more intense" [Community consensus — Gothic Bite Magazine]; dopamine "spik[es] as a scene builds and peak[s] with resolution" [Community consensus — NeuroLaunch]. Impact play is described as "about rhythm, anticipation, endurance, and control as much as sensation" [Community consensus — High Protocol], and teasing works by "stretch[ing] anticipation over minutes or even hours" [Community consensus — Medium]. **Game translation:** the arousal curve in a D/s scene should be *wavy* (build → hold → release → build again), with the hold/plateau phases visibly telegraphed ("she waits", "she holds still") — a straight climb to peak is both less accurate to the sources and less interesting as a game loop. Teasing/denial (§4) is the system that most directly implements this.

**Neurochemistry — what is actually measured vs. what is inferred:**
- **[Research]** Sagarin et al. (2009): cortisol and endocannabinoid shifts during consensual sadomasochistic activity, differing by role — submissives showed increases in both cortisol and endocannabinoids; dominants showed elevated endocannabinoids only when the scene involved a power-exchange element rather than purely physical stimulation [cited in BiologyInsights; CuffPlay]. That role-difference is the strongest evidence in this pass that *power exchange itself*, not just sensation, changes the body's response.
- **[Research, review]** A systematic review of BDSM biology (Wuyts & Morrens, 2021) concluded BDSM interactions trigger measurable changes in the stress system (cortisol) and in the reward system (endocannabinoids) [cited in BiologyInsights; BeMoreKinky].
- **[Community consensus / inferred]** Dopamine (anticipation/reward), oxytocin (bonding/closeness after vulnerable scenes), adrenaline and endorphins (the "high") are routinely named as the cocktail — but the sources that name them are secondary summaries, not the primary measurements. Treat the *names* as community framing and the *cortisol/endocannabinoid* findings as the measured core.
- **[Anecdote]** "Subspace" (trance-like euphoria, floating, mind quieting) and "topspace"/flow (heightened focus, sense of mastery) are practitioner terms for the altered states; the Ambler et al. hypofrontality/flow findings are the research analogue, but they do not prove that every scene produces those states.

### 5.2 What this means for the lust curve (design-ready summary)

1. **Base curve (no D/s):** slow, linear-ish, talk/gift/act-driven — already in DESIGN.md §5.
2. **D/s curve:** same stages, but with (a) a **trust gate** that must be passed before the steeper part of the curve is available, (b) a **wave shape** inside scenes (build/hold/release) rather than a straight climb, and (c) a **multiplier on lust gain** that is earned by completing the full negotiation → scene → aftercare loop, not by the act alone.
3. **Aftercare banks the gain.** A scene without aftercare does not bank its trust gain (see §3.3). In curve terms: the peak is not the end of the curve — the *descent through aftercare* is what converts a spike into lasting stage progress. A scene that ends in Red/stop banks nothing and costs nothing (no punishment for stopping).
4. **Surrender is character-led.** The accelerator only fires when the *character* surrenders (her leaning, her choice in negotiation). A player-forced "submit" option is not surrender and must not exist as a mechanic.

---

## 6. Safety boundary — categories that are NOT implemented

**Hard rule for this file and for the game:** no how-to for breath play, choking, or any act that restricts breathing, and no how-to for any high-risk act. The entries below are category-only, as instructed.

- **Breath play / choking (any act that restricts breathing):** category only. It is **not implemented as a playable act** in the island game, in any form, at any stage, at any trust level. Safety framing: it is described in the sources as "the highest-risk category in BDSM and the most common cause of BDSM-related deaths" [Community consensus — SYNR]. It is also listed by community sources as an "edge play" activity carrying higher levels of risk, alongside knife play, needle play, blood play, fear play, and medical play [Community consensus — High Protocol]. No technique, timing, pressure, duration, or "safer way" is given here — deliberately.
- **Other high-risk / edge acts (knife, needle, blood, fear play, extreme humiliation, medical play, suspension):** category only. **Not implemented as playable acts.** Safety framing: these are the activities for which even RACK — the framework that is honest about irreducible risk — is the *minimum* framing, and for which the sources require specialist knowledge, specialist equipment, and explicit risk acceptance that a game cannot simulate or verify. Naming them here closes the door; no instructions follow.
- **What the game does instead:** the taxonomy in §4 covers the full D/s progression (bondage, impact, sensation, roleplay, service, teasing/denial, praise/degradation) without any restricted category. If a player asks for a restricted act in-game (e.g. through a dialogue choice), the correct in-game response is a plain refusal from the character ("not that — never that"), not a locked menu item that implies it could be unlocked later.

---

## 7. Consent mechanics — what the game must enforce

This section is the normative core of this research: the rules the design doc must carry as **must**, not as flavour. Each rule names its source.

1. **Negotiation before every D/s scene — no exceptions.** A scene cannot start without the negotiation step (activities, intensity, duration, safeword, aftercare plan, what's off the table today) [Community consensus — KinksterHub; KinkChecklist]. First time with a character, negotiation is a full screen; with an established dynamic, it can be a short confirmation — but it is never skipped, and introducing *anything new* re-opens full negotiation [Community consensus — SexSkills].
2. **A stop that always works.** A visible Stop button on every act/interaction screen, ending the scene at once and returning to the world — already required in DESIGN.md §4. Add: it must work mid-animation, mid-scene, with no penalty, no lust loss, and no guilt/shame text. The traffic-light model (Green/Yellow/Red) is the community standard for the in-scene controls [Community consensus — SexSkills; KinkChecklist]; Yellow = slow down / check in, Red = stop immediately, aftercare begins.
3. **Hard limits are absolute and visible.** Each character has a hard-limits list the player can view. A hard limit is never crossed, never pressured, never "forgotten", and never offered as a choice in a scene menu [Community consensus — SexSkills; Yvex]. Soft limits are shown as "maybe, with conditions" and require a fresh negotiation to move.
4. **Consent is per-scene and revocable.** Consent given for one scene, one act, or one role does not carry to the next scene, a different act, or the other role [Community consensus — KinkChecklist; LoveRays]. A character can say no to something she previously allowed. The game must not treat a past yes as a permanent unlock.
5. **Aftercare is mandatory, not skippable.** Every D/s scene ends in an aftercare beat (physical care + reassurance + brief check-in), and intense scenes get a next-day follow-up [Community consensus — Kink Academy; CuffPlay]. Skipping or mishandling aftercare costs trust/relationship and slows future lust gain; completing it well banks the scene's trust gain (§3.3).
6. **Needs-gate D/s.** A character who is tired, unhappy, or otherwise low (Sims needs, DESIGN.md §6) does not negotiate new D/s content. Low needs already halve lust gains in DESIGN.md; for D/s, low needs *block* new negotiation outright, with a plain decline.
7. **No scene without the character's visible willingness.** Acts the character is not ready for are "refused gently and [give] +0 — never forced" (DESIGN.md §5). That rule extends to D/s: a refused negotiation is a gentle refusal, not a failed check the player can retry immediately. A cooldown (next in-game day) applies before the same request can be made again.
8. **Degradation has its own gate.** Degrading language requires its own negotiation (welcome words, banned words, intensity, start/stop), separate from consent to any physical act [Community consensus — FetishAura; SpeakMyDesires]. The player selects from pre-approved tones, never free text; banned words are per-character and never appear as options.
9. **Restricted categories are absent, not locked.** Breath play/choking and other edge acts (§6) do not appear as locked/greyed-out menu items. Their absence is a design fact, not a progression teaser.
10. **The submissive holds the stop power — in the fiction and in the UI.** "The submissive holds immense power through their consent and the use of safewords" [Community consensus — CraveU]; "the power to stop is the power that makes the surrender safe" [Community consensus — SexSkills]. In the game, that means the Stop control belongs to the *character's* agency as well: the character can end a scene herself (she calls Yellow/Red, the scene ends, aftercare begins), and the player sees her do it. The player is never the only one who can stop a scene.

---

## 8. Design-ready takeaways (plain language)

1. **Consent is a step in the game, not a line of text.** Before any D/s scene, the player and the character agree what will happen, how hard, how long, what the stop word is, and what comfort comes after. No agreement, no scene. That agreement screen is a real game screen, not a popup to click past.
2. **Stop always works, and it costs nothing.** One button, always on screen, ends any scene at once and takes the player back to the world. Using it never loses points, never makes the character angry, and never locks anything. The character can stop a scene too.
3. **Trust opens the door; lust walks through it.** D/s does not skip stages. It makes the climb faster *after* trust is earned — through talks, gifts, shared acts, and good aftercare. A character who does not trust the player yet simply says no, gently, and nothing is forced.
4. **Aftercare is part of the scene, not the credits.** Every D/s scene ends with comfort — water, warmth, holding her, kind words, a short talk about how it felt — and a check-in the next day after a big scene. Skipping it hurts trust. Doing it well is what makes the scene count towards the next stage.
5. **Roles are discovered, not assigned.** Nobody starts with a label. Over time, by what she asks for and what she enjoys, a character shows whether she likes leading, following, or both. The player can agree to lead a scene, follow in one, or take turns — and the choice is made fresh each scene.
6. **Wanting builds in waves, not a straight line.** In a D/s scene the feeling rises, holds, eases off, then rises again. The game should show that wave — her breathing, her face, her stillness while she waits — because the waiting and the trust in it are what make it strong, not just the peak.
7. **Some things are never in the game.** Anything that restricts breathing, and the other highest-risk acts, are not playable at any stage and do not appear as locked options. The game says no to those plainly, and the rest of the D/s system is complete without them.

---

## Sources

All URLs copied verbatim from search results returned 2026-11-04. Page contents were read via search-result text; no page was opened in a live browser. Where a source cites a study, the study is named in the text and the citing source is given — the primary paper itself was not re-read in this pass (see "Could not verify").

**Consent frameworks (SSC / RACK / PRICK):**
- BDSM Authority — "BDSM Safety & Consent: SSC vs RACK, Safewords, Limits" — https://bdsmauthority.com/blogs/bdsm-safety/bdsm-safety-consent
- Sergio Rebelo Therapy — "Kink/BDSM" — https://www.sergiorebelotherapy.com/kinkbdsm-1
- SYNR — "BDSM Safety: SSC, RACK, Safe Words & Risk" — https://bdsmtestsynr.com/blog/bdsm-safety-guide
- KinkTest — "BDSM Explained: Core Concepts Beyond Stereotypes" — https://kinktest.net/blog/bdsm-explained-core-concepts-beyond-stereotypes
- FemDomFindom — "SSC, RACK, and PRICK: Principles in BDSM" — https://femdomfindom.com/2024/03/28/ssc-rack-and-prick-principles-in-bdsm/

**Scene structure, negotiation, safewords, aftercare:**
- SexSkills (GitHub) — BDSM skill, negotiation/safewords/scene structure — https://github.com/cpuboundeng/sexskills/blob/HEAD/.agents/skills/BDSM/SKILL.md
- SexSkills (GitHub) — Consensual Non-Consent reference — https://github.com/cpuboundeng/sexskills/blob/HEAD/.agents/skills/BDSM/references/cnc.md
- KinkChecklist — "BDSM Safety Guide for Couples" — https://kinkchecklist.com/safety
- KinksterHub — "What Is a 'Scene' in BDSM? From Setup to Aftercare" — https://kinksterhub.com/what-is-a-scene-in-bdsm-from-setup-to-aftercare/
- Yvex — "Explicit negotiation guarantees safer intense sexual outcomes" — https://in.yvex.de/exploration/explicit-negotiation-guarantees-safer-intense-sexual-outcomes/
- BeMoreKinky — "Aftercare: The Complete Guide to Post-BDSM Care and Recovery" — https://www.bemorekinky.com/blog/bdsm-fundamentals/boundaries-and-consent/bdsm-aftercare-guide
- Kink Academy — "BDSM Aftercare Guide: Why It Matters" — https://thekinkacademy.com/bdsm-aftercare/
- CuffPlay — "BDSM Aftercare Meaning: What It Is and How to Do It" — https://cuffplay.com/guides/safety/bdsm-aftercare
- BrandonTheDom — "Aftercare Isn't Just Cuddles" — https://www.brandonthedom.com/advice/aftercare

**Roles (dominant / submissive / switch):**
- LoveRays — "What is a Switch in BDSM?" — https://loverays.com/what-switch-bdsm/
- CraveU — "Unleash Your Kinky Switch: A Deep Dive" — https://craveu.ai/tags/switch-kinky
- FemDomFindom — "Switch Identity: The Versatility of Wanting Both" — https://femdomfindom.com/2026/05/28/switch-identity-the-versatility-of-wanting-both/
- BeMoreKinky — "What Is a Switch? Complete Guide to Versatile BDSM Roles" — https://www.bemorekinky.com/blog/roles/submission/what-is-switch-bdsm-versatile-roles-guide

**Taxonomy:**
- BlushCast — "Fetish List: Kinks, Meanings and Consent" — https://blushcast.com/blog/list-of-kinks-and-fetishes
- Femitex — "Beginner's Guide to Kinks" — https://femitex.co.uk/beginners-guide-to-kinks-safe-sexy-surprisingly-common/
- Sex Gets Real — Kinky Checklist (PDF, via mirror) — https://pengen.diewe.workers.dev/empiree/will-https-sexgetsreal.com/wp-content/uploads/Kinky-Checklist-1.pdf
- High Protocol — "Reading Room 04: Understanding Play" — https://highprotocol.substack.com/p/reading-room-04-understanding-play
- Medium / The Perfect Couple — "Archetypes of BDSM" — https://medium.com/@theperfetcouple/archetypes-of-bdsm-016310f6f9dc

**Praise / degradation:**
- FetishAura — "What Is a Degradation Kink? Meaning, Safety & Limits" — https://fetishaura.com/blogs/what-is-degradation-kink
- SpeakMyDesires — "Top 50 Dirty Talk for BDSM Scenes" — https://speakmydesires.com/dirty-talk/examples/dirty-talk-for-bdsm-scenes-scripts-styles-and-safety/
- Second Banana — "Degradation and Praise Kink: Two Sides of the Same Erotic Charge" — https://secondbanana.app/blog/fantasy-degradation-praise-kink-guide
- Atomique — "Degradation" (Fetish Index) — https://www.atomique.club/fetish-index/degradation

**Arousal / desire curve, psychology, research:**
- NeuroLaunch — "Understanding the Psychology of Submissive Desires" — https://neurolaunch.com/psychology-behind-wanting-to-be-dominated/
- BiologyInsights — "Why Do People Like BDSM? The Psychology Explained" — https://biologyinsights.com/why-do-people-like-bdsm-the-psychology-explained/
- BeMoreKinky — "Bondage Psychology: Power Dynamics and Connection" — https://www.bemorekinky.com/blog/practices/bondage/bondage-psychology-why-you-feel-so-good
- Gothic Bite Magazine — "Merinthophilia: Exploring the Paraphilia of Restraint, Desire, and Power Dynamics" — https://gothicbitemagazine.rip/2025/06/19/merinthophilia-exploring-the-paraphilia-of-restraint-desire-and-power-dynamics/
- Medical Daily — "Bondage And Sadomasochism Enthusiasts Are Happier And Less Neurotic Than You" (Wismeijer & van Assen 2013) — https://www.medicaldaily.com/bondage-and-sadomasochism-enthusiasts-are-happier-and-less-neurotic-you-246395
- Yvex — "Psychological aspects of BDSM" — https://in.yvex.de/term/psychological-aspects-of-bdsm/
- FemDomFindom — "BDSM as Healing Practice" — https://femdomfindom.com/2025/11/14/bdsm-as-healing-practice-psychology-trauma-therapy-and-the-transformative-power-of-consensual-transgression/

**Studies named in the sources (not re-read as primary papers in this pass):** Wismeijer & van Assen (2013, *Journal of Sexual Medicine*, doi:10.1111/jsm.12192, n=902 practitioners vs. 432 controls); Sagarin et al. (2009, hormonal shifts during consensual sadomasochistic activity); Wuyts & Morrens (2021, systematic review of BDSM biology, doi:10.1016/j.jsxm.2021.11.002); Schweitzer, O'Brien & Burri (2015, post-coital dysphoria, *Sexual Medicine*); Maczkowiack & Schweitzer (2019, post-coital dysphoria in men); Ambler et al. (flow / transient hypofrontality study, as cited in BiologyInsights — full citation not given by that source); Newmahr (2010/2011, ethnographic work on BDSM communication and identity, as cited in secondary sources).

---

## What I could NOT verify

1. **Primary papers not re-read.** Wismeijer & van Assen (2013), Sagarin et al. (2009), Wuyts & Morrens (2021), and the post-coital dysphoria studies are cited here *through* the secondary sources above. Effect sizes, sample details, and exact wording were not checked against the papers themselves. The design doc should not quote numbers from them beyond what is stated here (902 vs. 432; 46% of women / 41% of men for post-coital dysphoria at least once).
2. **PRICK variant wording.** One source expands PRICK as "Personal Responsibility, Informed Consent, Communication, Kindness"; the others give "Personal Responsibility, Informed Consensual Kink". The design doc should use the latter (majority) and not rely on the variant.
3. **Top/bottom vs. Dom/sub distinction.** Community vocabulary, not a peer-reviewed distinction — flagged **[Unverified]** in §2.1.
4. **Sub drop / dom drop as clinical entities.** Explicitly *not* established as clinical diagnoses; the closest documented analogue is post-coital dysphoria, which is not the same condition. The design doc must not present "drop" as a medical fact — only as the community's reason for mandatory aftercare, with the hormonal-comedown framing labelled as community-informed.
5. **Ambler et al. flow/hypofrontality citation.** BiologyInsights cites it without a full reference (no journal/year/DOI in the excerpt returned). The finding is reported here as **[Research]** on the strength of that secondary citation only; verify before quoting it in the design doc.
6. **Stage-threshold conflict in the staged game files.** DESIGN.md (§4: 20/40/60/85) and `stages.mjs` (25/50/75/95) disagree. This research uses DESIGN.md's numbers and flags the conflict; it does not resolve it.
7. **No game-specific source exists for D/s-as-lust-accelerator.** The mapping of D/s onto the island's lust stages (trust gates, multipliers, wave-shaped scenes) is a *design translation* of the research above, not something any source states about games. The design doc owns those numbers.
8. **No live-browser check was done.** All sources were read via search-result text in this pass; no site was visited in a live browser and no paywalled paper was accessed.
