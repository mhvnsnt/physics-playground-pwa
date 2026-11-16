# Rough / Fast / CNC / Dominance — Research for the Island Game

**Status:** RESEARCH ONLY. Not a design, not a build. Feeds the island design doc.
**Date:** 2026-11-04. **Game fit:** `~/workspace/island-game-design/DESIGN.md` — Lyra base + Honey Select 2 + Monster Girl Island + Sims mix. Each island character has a hidden lust meter (0–100) and stages Unaware → Curious → Awakened → Frenzy → Insatiable. Preferences are **per-character, discovered in play, never assumed**. The game's standing rules apply throughout: a visible Stop button on every act/interaction screen that ends the scene at once; a refused act costs nothing; no single interaction moves lust more than +6; no stage is jumped by one act alone.

**Language rule for this file:** system-level only. No graphic sexual detail, no erotica, no how-to for any act. Where a practice carries real physical risk (notably choking/neck pressure), that risk is stated plainly and the game must never present it as risk-free.

**How to read the numbers:** "fantasy %" means people who have *imagined* it; "practice %" means people who have *done* it. Those two numbers are very different for every topic in this file, and confusing them is the single most common error in this area — including in Jay's starting claim (see §5).

---

## 1. Rough / fast preferences — what "rough" covers, and how common it is

### What "rough" means in the research

There is no single agreed definition. The most recent nationally representative study defines the umbrella by listing the behaviours it measured: hair pulling, biting, face slapping, genital slapping, light spanking, hard spanking, choking (neck compression), punching, name-calling, and smothering (Herbenick et al., 2025, *Archives of Sexual Behavior*, N = 9,029 U.S. adults ages 18–94, 2022 National Survey of Sexual Health and Behavior). Earlier work is the same: Herbenick et al. (2017, 2015 Sexual Exploration in America Survey, N = 2,021) asked about "rough sex" **without defining the term for participants** — so its 42% figure (below) is a measure of appeal of a word, not of any specific act. The Italian survey (2024, N = 4,618) likewise treats rough sex as a spectrum — spanking, choking, slapping, name-calling — with "frequency and intensity varied across individuals and contexts" and "not a monolithic phenomenon."

For design purposes, "rough" therefore has to be broken into separate dials, not one switch:

- **Pace** (slow ↔ fast) — tempo of an act.
- **Intensity / force** (gentle ↔ firm grip, harder movement).
- **Impact / sensation** (spanking, biting, hair-pulling — light to hard).
- **Language** (dirty talk, name-calling/degradation).
- **Control** (being held, directed, restrained — overlaps with dominance, §3).

**"Fast" specifically: NOT verified as a separate variable.** No published study found in this pass isolates "fast pace" as its own preference distinct from intensity or roughness. Any in-game "pace sweet spot" per character is therefore a **design extrapolation**, not a research finding. The DESIGN.md tempo rule already treats tempo as authored until a real tempo-shift segment is tracked — that caution applies here too.

### Prevalence — appeal, fantasy, and behaviour are three different numbers

| Measure (women) | Figure | Source |
|---|---|---|
| Find "rough sex" (undefined term) somewhat/very appealing | **42%** (men 40%) | Herbenick et al. 2017, SEAS, nationally representative, N = 2,021 |
| Ever had a partner do ≥1 of 10 rough behaviours to them **with consent** | **53.8%** | Herbenick et al. 2025, NSSHB, N = 9,029 |
| Ever done ≥1 of the 10 to a partner | **47.8%** | Herbenick et al. 2025 |
| Ever had ≥1 done to them **without consent** | **19.6%** | Herbenick et al. 2025 — see ethical note below |
| Ever been spanked (receiving) | **66%**; ever spanked a partner 54% | Herbenick et al. 2020, NSPRSS, ages 18–60 |
| Ever been choked (receiving) | **21%**; ever choked a partner 12% | Herbenick et al. 2020 |
| Ever been choked, most recent consensual encounter, women 18–24 | **35%**; women 25–29, 11% | Herbenick et al. 2023a, National Survey of Sexual Wellbeing, N = 2,525 |
| Spanked or been spanked (either role) | **32%** of all adults | Herbenick et al. 2017 |
| Playfully whipped / been whipped | **15%** of all adults | Herbenick et al. 2017 |
| Called degrading names by a partner during sex | **26%** of women (men 14% receiving; women 12% doing it) | Herbenick et al. 2020 |

Reading: rough *appeal* is a large minority (~4 in 10 women), not a majority. Consensual *experience* of at least one mild rough behaviour (most often light spanking) is a majority of women — but that is driven by the mildest items on the list; the harder items (choking, hard spanking, punching) are much rarer, and the studies report them as more common in younger cohorts. **No study found supports "most women prefer rough sex" as a standing preference.** The most appealing sexual behaviour in the same 2017 survey was cuddling and kissing, not rough sex.

### Intensity as arousal amplifier vs. preference — trust and context decide

The 2025 Herbenick paper states the mechanism plainly: "people's decision to participate in sexual practices sometimes described as 'rough' or 'kinky' may reflect trust and vulnerability between partners and can enhance sexual pleasure" (citing Herbenick et al. 2022b, 2022c, 2023a; Sprott et al. 2021a; Sprott & Williams 2019). That is the published position: intensity works **inside trust**, as an amplifier of arousal that is already there — not as a preference that exists independent of who is doing it and whether it was agreed.

Two further findings support the trust/context reading:

- A 2025 German study (von Andrian-Werburg et al., *Journal of Sex Research*, N = 571 women) found the **consensual** story produced greater psychological arousal overall than the non-consensual story, for the large majority of participants; women did not find aggressive material more stimulating than a standard romantic encounter. Prior exposure to violent sexual media raised arousal to the assault narrative, and higher sex drive raised arousal to both — i.e. response depends on the person and their history, not on roughness alone.
- Suschinsky & Lalumière (2011, *Psychological Science*) found women's genital arousal responded similarly to consensual and non-consensual sexual narratives — a non-specific protective response — which is why **genital response must never be read as enjoyment or consent**. The design consequence: a character's visible arousal signals in-game must never be treated by the game as consent to escalate; consent is a separate, explicit gate.

**Ethical note the designer must carry:** 19.6% of women in the 2025 nationally representative sample reported having a rough behaviour done to them **without consent** (men 15.9%). Roughness without agreement is not a preference — it is a common real-world harm. That is exactly why the game's Stop button, refusal-with-no-penalty, and explicit-negotiation gates are non-negotiable, and why CNC (below) must be fenced off from ordinary rough play.

**Physical-risk note:** choking/neck pressure carries documented risks including headache, loss of consciousness, stroke, seizure, and death (Bichard et al. 2022; Herbenick et al. 2022a–c; Wright et al. 2022; Yardley 2021, as summarised in the 2025 paper's literature review). The game must never depict it as safe, routine, or consequence-free, and it must never be a default or early-stage act.

---

## 2. CNC (consensual non-consent) — a negotiated fantasy/roleplay framework

### What it is

CNC is a negotiated scene in which partners agree **in advance and in detail** to act out resistance or force. Inside the scene, "no" or "stop" may be part of the script; outside it, consent is total, given beforehand, and revocable. The Sexual Health Alliance guide (2025) defines it as "a kink that includes a negotiated sexual scenario in which participants agree to simulate non-consensual activity," and notes it is also called rape play / ravishment play in the literature. Educator sources classify it as **edge play** — the most intense tier of consensual activity, not a beginner or default activity.

### How practitioners distinguish it from non-consent

The distinction is structural, not a matter of feeling. Every practitioner-facing source in this pass lists the same non-negotiable parts:

1. **Pre-scene negotiation, sober and unhurried** — what the scene includes and excludes, hard limits (absolute, final, not a starting offer) and soft limits (maybes, only under stated conditions), the words and acts wanted and unwanted, and what happens after.
2. **A safeword / stop signal that is not "no" or "stop"** — because those words are inside the scene. Community standard is the traffic-light system: green = continue, yellow = slow down / check in, red = stop everything immediately. A non-verbal stop signal is agreed for any moment speech is restricted. A safeword honoured only when convenient is not a safeword.
3. **Revocability** — consent can be withdrawn at any time, by any participant; the scene ends on first use, with no argument and no penalty.
4. **Aftercare** — physical and emotional care after the scene, negotiated in advance, easing the return from an intense headspace; needs vary per person.
5. **Frameworks** — SSC (Safe, Sane, Consensual, 1980s), RACK (Risk-Aware Consensual Kink — accepts some risk cannot be eliminated), and PRICK (Personal Responsibility, Informed Consensual Kink — each person owns informing themselves). All three centre informed, ongoing, revocable consent; they differ on how risk is talked about, not on whether consent is required.

**Important nuance found in this pass:** some CNC arrangements deliberately remove the usual safeword as part of the fantasy, replacing it with another agreed retraction method (Sexual Health Alliance, 2025). The game must **not** copy that variant: in-game, the stop must always work, always be visible, and always end the scene at once — that is already the DESIGN.md standing rule, and it is the only version of CNC the game can show.

### Prevalence — fantasy vs. practice, again far apart

| Measure | Figure | Source |
|---|---|---|
| Women who have ever had a forced/overpowered fantasy | **62%** (median ~4×/year; 14% at least weekly) | Bivona & Critelli 2009, *J. Sex Research*, N = 355 female undergraduates |
| Of those, fantasy entirely erotic / both erotic and aversive / entirely aversive | **45% / 46% / 9%** | Bivona & Critelli 2009 |
| Women with forced-sex fantasy (Lehmiller sample) | **61%** (men 54%, non-binary 68%) | Lehmiller 2018, *Tell Me What You Want*, N = 4,175 |
| Students who have ever **engaged in** CNC | **10.0%**, no significant gender difference | Herbenick et al. 2025, *J. Sex & Marital Therapy*, U.S. campus probability survey |
| People interested in CNC fantasies (large kink survey) | **36%** (women 39%, men 34%); of those, 77% rate interest as strong | Aella's Big Kink Survey, ~1M responses, as reported by BeMoreKinky (secondary — treat as indicative, not population-representative) |

So the shape is: forced/overpowered **fantasy** is common (roughly 6 in 10 women have had it at least once); **practice** of CNC is a minority behaviour (~1 in 10 students in the one probability-sample study that measured it). The fantasy is also not one thing: nearly half of the women who have it experience it as *both* erotic and aversive, and 9% as entirely aversive — it is not a simple "want."

### What predicts the fantasy (and what does not)

Bivona, Critelli & Clark (2012) tested the three standard explanations. The guilt-avoidance explanation ("fantasising about force so she doesn't have to feel guilty for wanting sex") was **not supported**. What was supported: **openness to sexual experience** (curiosity, imaginative engagement, enjoyment of sex) as the strongest predictor, and **sexual desirability** (the fantasy of being so wanted the partner loses control). Women who had these fantasies most often had higher self-esteem, were more comfortable with sex, and had more consensual fantasies too. The fantasy is also not a wish for real assault: the most erotic versions in the data involve little actual violence and a great deal of being wanted, usually by a partner or former partner, not a stranger.

**Correlate to flag honestly:** in the Herbenick et al. (2025) campus study, both CNC and choking were associated with alcohol use and with a history of partner violence in the past 12 months. That is a correlation in one campus sample, not a causal claim — but it is a reason the game must keep CNC fenced behind trust and explicit negotiation rather than presenting it as a casual early option.

### In-game framing (for the designer, not a how-to)

- CNC is a **scene type, not a default**. It is gated behind the highest trust + explicit in-game negotiation + a stop that always works. It is never assumed, never the first rough option, and never available before Frenzy at the earliest — and only for characters whose discovered profile includes it.
- The in-game negotiation is itself the gameplay: the character states limits, the player agrees them, the stop is shown. If the player breaks a stated limit, trust falls and the scene ends.
- Aftercare is a game beat, not an afterthought: a post-scene check-in interaction (talk, comfort) that restores mood/comfort and confirms the character is well. Skipping it costs trust.
- A character who is not into CNC has an equally complete lust path without it (see §4). CNC adds a scene type; it never gates Insatiable.

---

## 3. Types of dominance — a taxonomy

**Sourcing warning up front:** the research literature does not publish a clean, per-style prevalence table. What is well sourced is the umbrella structure (BDSM = bondage/discipline + dominance/submission + sadism/masochism; roles dominant / submissive / switch) and the psychological-vs-physical split. The style-by-style mapping to "what it does to a desire/arousal curve" and "which personality leans which way" in the table below is therefore marked per row: **sourced** where a study supports it, **design extrapolation** where it is a gameplay hypothesis the designer is inventing. Do not present extrapolated rows as findings.

Background that is sourced: De Neef et al. (2019) and Paarnio et al. (2023), as summarised in the evolutionary-psychology review (Springer, 2024), divide practitioners by preferred role — dominant, submissive, switch — and note BDSM involves "physical, psychological, and sexual role-play involving power exchange," with pain "much less central… more so used as a tool to achieve power dynamics in an erotic context" (Cross & Matheson 2006; Gebhard 1969). A Chinese cross-sectional study (N = 3,310, ages 18–30, 1,856 practitioners; *PMC*, 2024) found domination/submission identities "more inclined to psychological activities," while sadism/masochism are "more inclined to physical" — the one clean sourced split in this section. The same study found 60.5% of female practitioners took a submissive role, and that secure and avoidant attachment styles were associated with dominance while submissiveness recorded the highest separation-anxiety scores — but it did **not** support the hypothesis that attachment drives BDSM identity, so attachment must not be used as a design rule for assigning a character a style. A 2025 study (Selič & Jug, *Behav. Sci.*, N = 318) likewise found women higher in submissiveness and men higher in dominance on average, with insecure attachment positively associated with involvement — again correlational, not a prescription.

| Dominance style | What it is (system-level) | What it does to a desire/arousal curve | Who leans which way | Source status |
|---|---|---|---|---|
| **Physical** — grip, holding, pinning, restraint, pace-setting | Control through the body: who moves whom, how fast, how firmly | Fastest visible rise; steep attack, high peak, fast decay if not sustained. Reads most clearly in body tells (posture, breathing, grip) | Characters who are physical/doers first (cf. DESIGN.md Daldri: "likes doing things over talking") | **Design extrapolation** for the curve shape; the physical category itself is sourced (BDSM umbrella; sadism/masochism = physical-leaning, 2024 Chinese study) |
| **Psychological** — teasing, denial, anticipation, being known/seen | Control through attention and expectation: withholding, promising, noticing | Slowest attack, longest build; desire rises between scenes, not only during them. Sustained plateau rather than spike | Characters who are watchers, slow burns, or hard to read (cf. Kiriko, Conduit) | **Design extrapolation** for the curve; the psychological category is sourced (domination/submission = psychological-leaning, 2024 Chinese study) |
| **Verbal / command** — orders, praise, degrading or affirming language | Control through words: instructions, naming, tone | Step-like rise: each command/answer is a small step up; a wrong tone drops it fast. Highly sensitive to wording — the same line lands differently per character | Characters who respond to talk first (cf. Adri, Qhala — talk-led routes) | **Design extrapolation**. Name-calling prevalence is sourced (26% of women have been called degrading names, Herbenick et al. 2020) but no study maps verbal style to an arousal curve |
| **Service-oriented** — caretaking, devotion, acts of service as the exchange | Control given through care: the submissive serves, the dominant receives and directs care; or the dominant serves/protects as devotion | Slow, steady rise tied to the relationship meter, not the lust meter; gains are small per act but decay-resistant | Characters whose route is already acts-and-reliability-led (cf. Pond: "trusts actions more than words") | **Design extrapolation**. No prevalence study for this style as a distinct category was found in this pass |
| **Sadistic / sensation** — intensity of sensation as the point (sting, bite, pressure) | Control through sensation: calibrated intensity, not force for its own sake | Sharp spikes on each sensation beat, with a refractory dip; needs explicit intensity calibration per character — overshoot drops trust hard | Only characters whose discovered profile includes sensation-seeking; never a default | **Design extrapolation** for the curve. Sourced: pain is a tool for power dynamics, not the centre (Cross & Matheson 2006); masochistic interest estimates ~2–5% depending on definition (secondary summaries — treat as rough) |
| **Protective / possessive** — guarding, claiming, jealousy, "mine" framing | Control through territory: keeping others away, claiming, sheltering | Rises on threat/rivalry beats and on reunion beats; flat otherwise. Jealousy-driven spikes are the riskiest to design — they must never reward possessive behaviour toward the player by other characters | Characters with strong loyalty/territory traits; high risk of reading as controlling outside a scene — keep it inside negotiated scenes only | **Design extrapolation**. No study in this pass measures protective/possessive dominance as a distinct style; evolutionary-psychology literature discusses jealousy and mate-guarding, but no prevalence figure was verified |
| **Financial** (category only) | Control through money/gifts as the exchange | — | — | **Category only, system-level.** No prevalence or arousal-curve claim is made. The game already has a gift economy (shops, §2 of DESIGN.md); if financial dominance is ever used it must be that existing gift system with explicit agreement, never a separate paid mechanic, and never a purchase with real money. **Not verified** — no study on this style was found in this pass |

**Cross-cutting sourced points for the whole table:**

- **Switch exists and is common as a role**: many practitioners alternate dominant/submissive by partner, mood, or activity (De Neef et al. 2019; Paarnio et al. 2023). A character's style should therefore be a *leaning*, not a locked identity — and the player-side role is also a choice, not fixed.
- **Dominance and submission are not the same as sadism and masochism.** Conflating them is the most common design error: a character can want to be told what to do and want no pain at all, or want intense sensation and no orders. The game must track them as separate dials.
- **BDSM practitioners are, on standard clinical measures, as psychologically healthy as — on some measures healthier than — the general population** (Wismeijer & Van Assen 2013, and repeated replications summarised in the 2024 review). Interest in dominance/submission is not a symptom and must not be written as one. The DSM-5 counts an unusual sexual interest as a disorder only when it causes real distress/impairment or involves non-consenting people.

---

## 4. The "secretly into it" pattern — the fantasy-vs-behaviour gap

### Why fantasies are not disclosed or acted on

Three mechanisms are documented, and all three point the same way — published rates are **floors**, but floors for *fantasy*, not evidence of hidden *practice*:

1. **Social desirability bias.** A review of sexual-behaviour surveys (Rigon, via Abertay University) finds misreporting "pervasive and often extreme," correlated with how socially desirable the answer is: people over-report culturally desired behaviours and under-report undesired ones, and significant correlations with social-desirability scores persist **even with anonymous responding**. Sex researchers "generally lack a gold standard" to check self-reports against, so they rely on anonymity — which helps but does not remove the bias.
2. **Shame and anticipated partner reaction.** Hynell & Gustafsson (2024, N = 230 adults) found shame predicts lower sexual and relationship satisfaction *through* a worse anticipated partner reaction, and that negative emotions and fear of a partner's reaction "often prevent people from sharing" erotic fantasies (citing Anderson 2012; Cado & Leitenberg 1990; Kimberley et al. 2024). Guilt/shame about fantasies is linked to more sexual problems and lower satisfaction (Cado & Leitenberg 1990; Leitenberg & Henning 1995).
3. **Stigma, including from professionals.** A synthesis of 60+ studies (Brown et al. 2020, *Journal of Sex Research*, via the Den of Dragon 2025 research roundup) reports 86% of the general population holds stigmatising beliefs about BDSM; 33% of practitioners do not disclose to mental-health providers, and 49% reported discrimination from mental-health professionals (NCSF survey, n = 3,058). Stigma is stronger in conservative contexts and in non-anonymous survey modes (telephone vs. online), so published prevalence is likely an underestimate — of *reported* interest.

### What the large fantasy surveys actually show

- **Lehmiller (2018), *Tell Me What You Want*** — N = 4,175 Americans, ages 18–87, all 50 states, 369 questions, recruited largely through social media and advertised as a fantasy survey (i.e. a **convenience sample**, not a probability sample — it over-represents people comfortable talking about sex). 97% of adults have had a sexual fantasy. The seven themes, in order: (1) multi-partner sex, (2) power, control, and rough sex, (3) novelty/adventure/variety, (4) taboo/forbidden, (5) partner-sharing/non-monogamy, (6) passion/romance, (7) same-sex/gender-bending. Power/control/rough sex is #2 — but multi-partner sex is #1, and romance is also on the list. Within the power/control theme: >75% had fantasised about bondage, >50% about discipline (giving/following orders), ~75% about inflicting or receiving pain (mostly biting and spanking), and 61% of women / 54% of men about forced sex (see §2). **Only 4% of women and 7% of men had acted on a BDSM fantasy** — the clearest single fantasy-vs-behaviour gap in the book.
- **The disclosure gap inside Lehmiller's own data:** 77% of respondents wanted to incorporate their fantasies into their actual sex lives, but **fewer than 20% had ever broached the topic with a partner** (as summarised from Lehmiller's data by Maude, 2018). Wanting, telling, and doing are three separate steps, and most people stall at step two.
- **Bivona & Critelli (2009)** — see §2: 62% forced-fantasy prevalence is from female undergraduates (N = 355), a narrow sample; Critelli & Bivona's (2008) review put the range at 31–57% of women, with only **9–17%** for whom such fantasies are frequent or among their preferred fantasies. "Has had the fantasy once" and "this is what she prefers" are different populations.
- **Overall BDSM fantasy range:** systematic reviews put BDSM-related fantasies at **40–70% of adults** (Brown et al. 2020; De Neef et al. 2019), against **20–47% having tried** power exchange and far fewer practising regularly. The Australian general-population anchor for *practice* is much lower: 1.4% of women and 2% of men had engaged in BDSM in the last 12 months (Richters et al. 2003; repeated in Richters et al. 2008 as 14% of men / 11% of women having had at least one sadomasochistic experience *ever*).

### Design consequence — discovery, not assumption

The gap is real, and it is exactly what makes a discovery mechanic honest **if** it is built the right way:

- A character's hidden leaning must be **discovered through play** — trust, conversation, her reactions to small escalations, what she says when she feels safe — never read off her appearance, her species, her outfit, or "most women."
- The discovery mechanic must have **false leads and real negatives**: a character who jokes about rough play may not want it; a quiet, proper character may; a character may enjoy fast pace and hate impact; another may enjoy being told what to do and want no pain. The game signals leanings only through her own reactions, in small steps, with the player able to be wrong.
- **Wrong guesses cost trust.** That is the mechanic that makes the gap playable and ethical at the same time: guessing "she's secretly into it" and escalating without evidence is a failed read, and the game says so (trust/relationship falls, she pulls back, the scene ends cleanly). The player learns to *listen* rather than to *assume*.
- **The population split is mandatory, not decorative.** Some islanders are not into rough, CNC, or dominance at all — and their lust path (Unaware → Insatiable) must be equally complete, equally long, and equally rewarding, driven by the game's other systems (talk, gifts, shared acts, studio, romance, novelty). A non-rough path must never feel like a failed or lesser route. The numbers in §5 are the reason: any preference in this file is a minority preference when measured as *practice* or as *standing preference*, so a cast in which everyone secretly wants the same thing would be false to the data and boring as a game.

---

## 5. Anecdote vs. data — Jay's claim, checked

**Jay's claim (2026-11-04, his words in substance):** "Some women like it rough or fast or are into consent CNC or different types of dominance too, and a lot seem to be into that secretly from my experience and what they tell me — not all but most."

This section labels each part **ANECDOTE** (Jay's experience, not verified here) or **DATA** (published, cited), and says where they agree, disagree, or where there is no answer.

| Part of the claim | Verdict | What the data says |
|---|---|---|
| "Some women like it rough" | **AGREES — with a correction on scale** | DATA: 42% of women find "rough sex" appealing (Herbenick 2017); 53.8% have had at least one mild rough behaviour done to them with consent (Herbenick 2025). "Some" is right; "most prefer it" would be wrong. Appeal is a large minority, and the most appealing behaviour overall was cuddling/kissing. |
| "…or fast…" | **NO ANSWER in the published data found** | No study in this pass isolates "fast pace" as a separate preference. Pace is bundled inside "rough" or inside act tempo. Jay's observation about pace is ANECDOTE only. In-game pace preference per character is design extrapolation (§1). |
| "…or are into consent CNC…" | **AGREES on fantasy, DISAGREES on scale for practice** | DATA: forced/overpowered fantasy is common — 61–62% of women have had it (Lehmiller 2018; Bivona & Critelli 2009). But *practice* of CNC is ~10% (Herbenick et al. 2025, campus probability survey). "Into CNC" as a fantasy: common. As something done: a minority. The claim needs that split every time it is used. |
| "…or different types of dominance…" | **AGREES that types differ; NO DATA on which type is most common** | DATA: the dominance/submission vs. sadism/masochism split is real, and roles include dominant, submissive, and switch (De Neef et al. 2019). No published study in this pass ranks the seven styles in §3 by prevalence. Any ranking in the game is design choice, not data. |
| "A lot seem to be into that secretly" | **PARTLY AGREES — the secrecy is real, the size is not established** | DATA: the fantasy-vs-behaviour and fantasy-vs-disclosure gaps are real and documented (§4): 77% want to act on fantasies, <20% have told a partner; shame and anticipated partner reaction suppress disclosure; stigma suppresses survey reporting. So "secretly" describes a real mechanism. But it does not license inflating the numbers: the secrecy evidence explains why *fantasy* rates may be under-reported, not that *practice* rates are secretly a majority. |
| "Not all but most" | **DISAGREES as a general claim** | DATA: no measure in this file reaches "most" for a standing preference or a practice. Rough appeal: 42%. BDSM fantasy acted on: 4% of women. CNC practice: ~10%. Even the broadest fantasy measure (any BDSM-related fantasy, 40–70%) tops out below or around half, and "has fantasised about it" is not "prefers it" — only 9–17% of women report forced fantasies as frequent or preferred (Critelli & Bivona 2008 review). "Most" is not supported for any single preference in this file. The honest wording is: **"a large minority fantasise about it, a smaller minority practise it, and a substantial minority want neither."** |
| "From my experience and what they tell me" | **ANECDOTE — and a predictable sampling effect** | Jay's experience is real evidence about the women who talk to Jay — which is a self-selected group (people comfortable telling him these things, in a context where he is asking). That is exactly the sampling pattern that inflates estimates in sex research: convenience samples recruited through sex-positive channels over-represent the interested. His experience is a good reason to *include* these preferences in the game; it is not a basis for setting the population split. The game's cast split should follow the published numbers (§6), not the anecdote. |

**Bottom line for the designer:** Jay's instinct is directionally right — these preferences are real, common enough to be a major part of the game, and often undisclosed — and wrong on the quantifier. "Most" must never appear in the design doc or in any character's profile as a default. Every character's profile starts at "unknown" and is discovered; the cast as a whole must contain the full range, including characters who want none of it.

---

## 6. Fantasy-vs-behaviour prevalence table (women, where studies report both)

| Preference / behaviour | Fantasy / appeal % | Practice / behaviour % | Gap | Source |
|---|---|---|---|---|
| Rough sex (appeal vs. any consensual rough behaviour ever) | 42% find it appealing | 53.8% ever had ≥1 of 10 behaviours done to them with consent | — (different measures; mild items drive the practice figure) | Herbenick et al. 2017; Herbenick et al. 2025 |
| BDSM / power, control, rough sex (theme) | ~83% of women report a power/dominance/submission fantasy (Lehmiller theme figure, via secondary summaries); >75% bondage fantasy | **4%** of women have acted on a BDSM fantasy | ~20:1 | Lehmiller 2018 |
| Forced sex / CNC fantasy vs. CNC practice | 61% (Lehmiller) / 62% (Bivona & Critelli) have had the fantasy | **10.0%** ever engaged in CNC (campus probability survey, all genders, no gender difference) | ~6:1 | Lehmiller 2018; Bivona & Critelli 2009; Herbenick et al. 2025 |
| Forced fantasy: frequent / preferred | 9–17% frequent or preferred | — (no matching practice figure) | — | Critelli & Bivona 2008 review |
| Any BDSM fantasy vs. BDSM in last 12 months | 40–70% (systematic reviews) | 1.4% of women (Australia, last 12 months) | ~30–50:1 | Brown et al. 2020; De Neef et al. 2019; Richters et al. 2003 |
| Spanking (receiving) | — (not asked as fantasy) | 66% ever been spanked | — | Herbenick et al. 2020 |
| Choking (receiving) | — | 21% ever been choked | — | Herbenick et al. 2020 |
| Telling a partner about a fantasy (any fantasy) | 77% want to incorporate fantasies into sex life | <20% have broached the topic with a partner | ~4:1 want vs. tell | Lehmiller 2018, via Maude 2018 summary |
| Rough behaviour done **without** consent | — | 19.6% of women ever | — | Herbenick et al. 2025 |

**Caveats on the table:** samples differ (national probability samples vs. convenience/fantasy-survey samples vs. undergraduates vs. one campus), "rough" was undefined in the 2017 appeal question, and Lehmiller's sample was recruited as a fantasy survey. Do not average the rows. The table's point is the *pattern* — fantasy is always much larger than practice — not any single blended number.

---

## 7. Design-ready takeaways (plain language, for the designer)

1. **Every character has her own pace-and-intensity sweet spot — discovered, never assumed.** Pace (slow/fast), firmness, impact, language, and control are separate dials per character. The player finds her spot by watching her reactions to small steps, not by picking "rough" from a menu. A wrong guess costs trust; a right one moves lust faster. No character's dials are set from her looks, her species, or "most women."
2. **Rough is a large minority taste, not the default.** About 4 in 10 women find rough sex appealing; about half have tried at least one mild rough behaviour with consent; the harder items are much rarer. So the game's *default* act at any stage is gentle/warm, and rough options unlock only as a discovered preference. A character who likes it rough still starts gentle — trust first, intensity later.
3. **CNC is a top-tier gated scene type, never a default.** It needs the highest trust, an explicit in-game negotiation (limits stated, stop agreed, aftercare agreed), and a stop that always works instantly. It sits at Frenzy at the earliest, only for characters whose discovered profile includes it. The game shows the *negotiation* as gameplay — that is what makes it CNC and not coercion. Breaking a stated limit ends the scene and costs trust.
4. **Secret leanings are a discovery mechanic, not a guessing game with a right answer.** Because real fantasies are often undisclosed (§4), the game hides each character's leanings and reveals them through trust, conversation, and her reactions. But the mechanic must include real negatives and false leads: some characters joke about rough play and don't want it; some quiet ones do; some want pace but not impact; some want orders but no pain. The player must be able to be wrong, and being wrong must cost something, or the discovery is meaningless.
5. **The cast must hold a real population split — and the non-rough paths must be equally complete.** Some islanders want none of rough/CNC/dominance, and their route to Insatiable is just as long, just as rewarding, and just as fully built (talk, gifts, shared acts, studio, romance, novelty). A non-rough route is never a failed route, a shorter route, or a "she just hasn't opened up yet" route. The numbers demand it: no preference in this file is a majority preference.
6. **Dominance is several different things — track them as separate dials.** Physical, psychological, verbal/command, service, sensation, protective/possessive, and financial are different systems that rise and fall differently (see §3 table). A character can want to be told what to do and want no pain, or want intense sensation and no orders. The game must never collapse them into one "dominant" switch, and must never assign a style from a personality stereotype without the player discovering it.
7. **Intensity amplifies arousal inside trust; it does not create consent.** The published mechanism is trust + vulnerability → intensity enhances pleasure. In game terms: lust gains from intense acts are multiplied by relationship/trust and by the needs gate (DESIGN.md §4 — low energy/mood halves gains), and are zero or negative if trust is low or the act was not agreed. And a visible arousal signal is never consent to escalate — consent is its own explicit gate, every time, with the Stop button always on top.

---

## Sources

- Herbenick, D., et al. (2025). Prevalence and Demographic Correlates of "Rough Sex" Behaviors: Findings from a U.S. Nationally Representative Survey of Adults Ages 18–94 Years. *Archives of Sexual Behavior*, 54(9), 3435–3469. doi:10.1007/s10508-025-03245-9. N = 9,029 (2022 National Survey of Sexual Health and Behavior). PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC12675731/
- Herbenick, D., et al. (2017). Sexual Exploration in America Survey (SEAS). N = 2,021 U.S. adults ages 18–91. Rough-sex appeal 42% women / 40% men; spanking 32%; whipping 15%. (As reported in Herbenick et al. 2025.)
- Herbenick, D., et al. (2020). National Survey of Pornography, Relationships, and Sexual Socialization (NSPRSS). N = U.S. adults ages 18–60. Spanking/choking/name-calling by role. (As reported in Herbenick et al. 2025.)
- Herbenick, D., et al. (2023a). National Survey of Sexual Wellbeing. N = 2,525 U.S. adults ages 18–88. Choking at most recent encounter by age. (As reported in Herbenick et al. 2025.)
- Herbenick, D., Fu, T.-c., Carver, D. N., Brandenburg, D., Balle, M., & Eastman-Mueller, H. (2025). Prevalence and correlates of sexual choking and Consensual Non-Consent (CNC) among college students: Findings from a campus-representative survey. *Journal of Sex & Marital Therapy*, 51(2), 224–242. doi:10.1080/0092623X.2025.2458173. PMID: 39885760. CNC practice 10.0%.
- Lehmiller, J. (2018). *Tell Me What You Want: The Science of Sexual Desire and How It Can Help You Improve Your Sex Life.* Da Capo Press. N = 4,175 Americans, 369 questions. Seven fantasy themes; power/control/rough sex #2; BDSM fantasy acted on 4% women / 7% men; forced-sex fantasy 61% women / 54% men.
- Bivona, J., & Critelli, J. (2009). The nature of women's rape fantasies: An analysis of prevalence, frequency, and contents. *Journal of Sex Research*, 46(1), 33–45. doi:10.1080/00224490802624406. PMID: 19085605. N = 355 female undergraduates; 62% ever; 45% entirely erotic / 46% both / 9% entirely aversive.
- Bivona, J., Critelli, J., & Clark, M. (2012). Women's rape fantasies: An empirical evaluation of the major explanations. *Journal of Sex Research*. Openness to sexual experience strongest predictor; guilt-avoidance explanation not supported. (As reported in secondary summaries of the study.)
- Critelli, J., & Bivona, J. (2008). Women's erotic rape fantasies: An evaluation of theory and research. *Journal of Sex Research*. Review range 31–57% of women; 9–17% frequent/preferred. (As reported in later literature.)
- Brown, A., et al. (2020). Systematic scoping review of BDSM prevalence (60 studies, PRISMA), *Journal of Sex Research*. BDSM fantasies 40–70% of adults. (As reported in the Den of Dragon 2025 research roundup.)
- De Neef, N., et al. (2019); Paarnio, et al. (2023). BDSM role structure (dominant/submissive/switch) and prevalence variation by definition/sample. (As summarised in the evolutionary-psychology review, *Archives of Sexual Behavior*, Springer, 2024.)
- Richters, J., et al. (2003). Australian general-population survey (N ≈ 19,000). BDSM in last 12 months: 2% men, 1.4% women. (As reported in later reviews.)
- Richters, J., et al. (2008). Sadomasochistic experience ever: 14% men, 11% women. (As reported in Lehmiller 2019 / Open Oregon textbook.)
- Wismeijer, A. A. J., & Van Assen, M. A. L. M. (2013). Psychological characteristics of BDSM practitioners. Practitioners as healthy as, on some measures healthier than, general population. (As cited in the 2024 review.)
- Cross, P. A., & Matheson, K. (2006); Gebhard, P. (1969). Pain as a tool for power dynamics, not the centre of BDSM. (As cited in the 2024 review.)
- Selič, M., & Jug, V. (2025). Childhood Sexual Abuse, Adult Attachment Styles, and Involvement in BDSM Practices in Adult Intimate Relationships. *Behavioral Sciences*, 15(6), 813. N = 318. Women higher in submissiveness, men higher in dominance, on average.
- The Psychology of Kink: A Cross-Sectional Survey Investigating the Association Between Adult Attachment Style and BDSM-Related Identity Choice in China (2024). *PMC*. N = 3,310 (1,856 practitioners). Domination/submission = psychological-leaning; sadism/masochism = physical-leaning; 60.5% of female practitioners submissive; attachment hypothesis not supported.
- Suschinsky, K. D., & Lalumière, M. L. (2011). Prepared for anything? An investigation of female genital arousal in response to rape cues. *Psychological Science*, 22(2), 159–165. Genital arousal non-specific in women; must not be read as enjoyment or consent.
- von Andrian-Werburg, M. T. P., et al. (2025). Psychological factors predict women's interest in violent erotica. *Journal of Sex Research*. N = 571 German women. Consensual story more arousing overall than non-consensual story.
- Rigon, M. The Influence of Social Desirability on Sexual Behavior Surveys: A Review. Misreporting pervasive; persists under anonymity. (Via Abertay University library.)
- Hynell, A., & Gustafsson, J. (2024). Does Anticipated Partner Reaction of Erotic Fantasy Disclosure Correlate with Relationship and Sexual Satisfaction? University of Gothenburg. N = 230. Shame → worse anticipated partner reaction → lower satisfaction.
- Sexual Health Alliance (2025). A Beginner's Guide to Understanding Consensual Non-Consent. CNC definition, negotiation, safewords, SSC/RACK/PRICK, limited research base. https://sexualhealthalliance.com/nymphomedia-blog/consensual-non-consent
- Daminato, et al. (2024). How Italians Transgress: A Survey on Rough Sexual Behaviors in a Sample of Italians. *Sexes*, 5, 58–70. N = 4,618. Rough sex as a spectrum, not monolithic.
- Aella's Big Kink Survey (~1M responses). CNC interest 36% (women 39%, men 34%). Secondary reporting via BeMoreKinky — indicative, not population-representative; use with that caveat.
- Maude (2018). The Most Common Sexual Fantasies. Summary of Lehmiller (2018): 77% want to incorporate fantasies; <20% have broached the topic with a partner. Secondary summary — the underlying figures are Lehmiller's.

## What could NOT be verified

- **"Fast" as a standalone preference.** No published study found isolates pace/speed from intensity or roughness. In-game pace preference is design extrapolation.
- **Per-style prevalence for the seven dominance styles in §3.** No study ranks physical vs. psychological vs. verbal vs. service vs. sensation vs. protective vs. financial dominance by prevalence. The §3 curve shapes and personality leanings are design extrapolation, labelled per row.
- **Financial dominance.** No prevalence or arousal-curve source was found; included as a category only, with no claim attached.
- **Service-oriented and protective/possessive dominance as distinct measured styles.** No prevalence study for either as a separate category was found; both are design extrapolations.
- **Any arousal-curve shape per style.** No study measures a desire/arousal curve per dominance style. The §3 "what it does to a curve" column is a gameplay hypothesis, not a finding.
- **CNC practice prevalence in a general adult population sample.** The only probability-sample practice figure found is the 10.0% campus figure (Herbenick et al. 2025, students). No nationally representative adult CNC-practice figure was found.
- **Whether Jay's "most" reflects his sample or the population.** His experience is anecdotal and self-selected (people who tell him these things). It cannot be checked against a population figure beyond the published numbers above, which do not support "most" for any single preference.
- **The "women orgasm faster during rough sex" claim** seen in secondary web summaries was not traced to a peer-reviewed source in this pass and is **not** used as a finding here.
