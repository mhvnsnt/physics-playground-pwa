# Island Game — Lust Research, Consolidated

**Status:** DESIGN INPUT, consolidated from research. Not a build. All characters are adults; private adult project.
**Date:** 2026-11-04.
**Sources:** the four finished research files in `research/` — `female-response.md`, `ds-bdsm.md`, `narrative-immersion.md`, `rough-fast-cnc-dominance.md`. No new web research was done for this file; where a claim had no source in those files, it is listed as unresolved below.
**Language rule:** system-level throughout, plain words first. No graphic sexual detail, no erotica.
**Game fit:** Lyra base + Honey Select 2 + Monster Girl Island + Sims mix. One hidden lust meter per character, 0–100, five stages. The staged design (`~/workspace/island-game-design/DESIGN.md`) and staged code (`~/workspace/island-wiring/systems/shared/stages.mjs`) disagreed on stage thresholds; the design decision is recorded in §8 and in `SKYROCKET-DESIGN.md`.

---

## The 7 biggest learnings

### 1. Desire usually follows, not leads — so the early game is about willingness, not wanting
**Source:** `female-response.md` §1 (Basson 2001, peer-reviewed; Nagoski / Dual Control Model).

Many women do not start out wanting it. They start out willing — open to closeness and touch — get aroused, and *then* want more. Desire follows arousal; it does not always come first. That is why the early game must be about small warm moments (talks, gifts, being near her), not about her already wanting it at Unaware. It is also why the two desire styles in the research — spontaneous (desire first) and responsive (desire after arousal) — are both normal, and why different characters can legitimately warm up at different speeds: Adri fast, Kiriko slow. They are different characters, not different rules.

**Design consequence:** Unaware is talk-only; Curious is where the first hint appears; nothing at the start assumes she wants anything.

### 2. Trust is the accelerator; pressure is the brake
**Source:** `female-response.md` §1, §6 (Basson 2001; Dual Control Model); `ds-bdsm.md` §5; `rough-fast-cnc-dominance.md` §1.

Feeling safe, wanted, unhurried, and emotionally connected is what lets arousal happen. Feeling rushed, judged, stressed, or unsafe shuts it down — and the research says removing a brake often matters more than adding stimulation. The same mechanism runs through the rough-play research: intensity works *inside* trust, as an amplifier of arousal that is already there, not as a preference that exists on its own. And it runs through D/s: surrender only works inside a container of safety and trust built by negotiation.

**Design consequence:** talks and gifts first, acts later; a refused act costs nothing; low Energy/Mood halves lust gains; low needs block new D/s negotiation outright; a wrong guess about what she likes costs trust. Pressure is never a mechanic that pays.

### 3. What makes a moment unforgettable: new + intense + trusted + a good ending
**Source:** `female-response.md` §2, §6 (Aron et al. 2000; Muise et al. 2019; Kahneman peak-end rule; amygdala / flashbulb-memory encoding).

A moment is remembered by its highest-intensity peak and by how it ends — not by how long it lasted. New, shared, arousing experiences measurably raise relationship quality (Aron et al. 2000), and a 21-day programme of new shared experiences raised desire. High emotion tags a memory strongly in the brain (amygdala/stress-hormone consolidation; Brown & Kulik 1977 flashbulb memories) — but vividness is not accuracy, and the peak-end rule has **not** been tested on a first sexual experience specifically. So "new + intense + trusted + ends well = unforgettable" is a research-supported *mechanism* applied to the game by extrapolation, not a sex-specific finding. The same applies to the claim that a standout first experience raises future desire for that partner: plausible from the mechanism, untested as a sex-specific claim.

**Design consequence:** this is the recipe for the rare skyrocket acts in `SKYROCKET-DESIGN.md` — new, intense, high trust, good ending — and the reason skyrockets must stay rare. If every act is a peak, no act is one.

### 4. Every character has her own "right spot" — and her own speed. Matching beats size.
**Source:** `female-response.md` §3, §5 (Herbenick et al. 2018, n=1,055; Whipple 2015; Komisaruk et al. 2004; Masters & Johnson 1966).

Variation is the strongest finding in this area, not a tuning problem. Only 18.4% of women in Herbenick et al. (2018) said intercourse alone was sufficient for orgasm; 36.6% said clitoral stimulation during intercourse was necessary; 36.0% said it helped. Preferred location, pressure, shape, and pattern of touch vary widely. The internal zones (entry/lower-third anterior wall, mid anterior wall / CUV complex, deep anterior wall + fornices) respond differently: the deep zone is slowest, needs high arousal first (vaginal tenting — the body literally makes more room during arousal), and can hurt if arousal is low. No published study identifies an optimal toy or partner size, and none shows larger size reliably increases pleasure.

**Design consequence:** each character gets her own zone / rhythm / size-class preferences, discoverable through play — never one universal "best toy" or "best angle". A large toy is a big peak *only* when it matches her zone and rhythm; otherwise it is uncomfortable. Bigger is not better; matching is better. Deep acts attempted before she is fully warmed up are refused or feel wrong, never rewarded.

### 5. D/s is a structure, not a mood — negotiation, scene, aftercare, in that order
**Source:** `ds-bdsm.md` §1–§3, §5, §7 (SSC / RACK / PRICK community consensus; Sagarin et al. 2009; Wuyts & Morrens 2021 review; Wismeijer & van Assen 2013).

D/s runs on a three-phase structure that is the same across every source: **negotiation first** (activities, intensity, duration, safeword, aftercare plan, what is off the table today), then the **scene** (warm-up → waves of build/hold/release → peak → release, with check-ins), then **aftercare** (physical care, reassurance, brief check-in; a next-day follow-up after big scenes). Consent is per-scene and revocable; hard limits are absolute and visible; the Stop control always works, mid-scene, with no penalty. Roles (lead / follow / both) are discovered per scene, not assigned — leaning is two numbers (`lean_dom`, `lean_sub`), not one slider, and a high value on both means switch-leaning. Aftercare is what *banks* a scene's trust gain: a scene without it does not bank, and skipping it costs trust. The "drop" after an intense scene (the hormonal comedown) is community-described, not a clinical diagnosis — the design must not present it as a medical fact.

**Design consequence:** D/s accelerates stage progression only after trust is earned, through completed negotiation → scene → aftercare loops. It never skips a stage. The full system, with its 10 must-enforce consent rules, is specified in `SKYROCKET-DESIGN.md`.

### 6. Rough, fast, and CNC are real, common as fantasy, minority as behaviour — and "most" is not supported
**Source:** `rough-fast-cnc-dominance.md` §1, §2, §5, §6; `female-response.md` §7.

This is the verdict the design must carry, because it corrects the starting claim:

- **Rough appeal** is a large minority: 42% of women find "rough sex" appealing (Herbenick et al. 2017, nationally representative, n=2,021). The most appealing behaviour in that survey was cuddling and kissing, not rough sex.
- **Rough behaviour ever, with consent:** 53.8% of women had at least one of ten listed behaviours done to them with consent (Herbenick et al. 2025, n=9,029) — driven by the mildest items (light spanking most of all; 66% ever been spanked). Harder items are much rarer. 19.6% of women reported at least one rough behaviour done to them **without** consent — a real-world harm, and the reason the game's Stop button and no-penalty refusal are non-negotiable.
- **CNC fantasy vs practice:** 61–62% of women have had a forced/overpowered fantasy (Lehmiller 2018, n=4,175; Bivona & Critelli 2009, n=355); only ~10% of students had ever *engaged in* CNC (Herbenick et al. 2025, campus probability survey). Only 4% of women had acted on a BDSM fantasy at all (Lehmiller 2018). Fantasy is roughly 6–20× practice, depending on the measure.
- **"Fast" as a standalone preference:** no published study isolates fast tempo as a distinct variable with a prevalence figure. Pace is a design extrapolation, bundled under rhythm variation.
- **Jay's "most" claim — verdict:** Jay's report (women tell him privately that they like it rough/fast/CNC/dominance, "not all but most") is labelled **anecdote** in the research. It is directionally consistent with the fantasy data (fantasies are common and often undisclosed — 77% want to act on fantasies, under 20% have ever told a partner), and it is a good reason to *include* these preferences in the game. It is **not supported as a behaviour claim**: no measure in the research reaches "most" for any single preference as a standing preference or a practice. The honest wording is: *"a large minority fantasise about it, a smaller minority practise it, and a substantial minority want neither."* "Most" must never appear in the design doc or in any character's profile as a default.
- **Underreporting is real but unquantified:** surveys undercount stigmatised interests, so published behaviour figures are likely floors — but no single correction factor exists, so the design must not inflate them to "most" on that basis either.

**Design consequence:** gentle is the default at every stage; rough/fast/CNC/dominance are per-character leanings discovered through play, never assumed; some characters are not into any of it and get an equally complete path to Insatiable; CNC is a top-tier gated scene type (Frenzy at earliest, highest trust, explicit negotiation, stop always works, aftercare as a game beat).

### 7. Story and sandbox need each other — authored arcs carry the lust story, emergent life carries the world
**Source:** `narrative-immersion.md` §1–§5 (Persona 5, Stardew Valley, Mass Effect 2/3, Baldur's Gate 3, Summertime Saga / Harem Hotel, Honey Select 2, The Sims 2/3/4, Koikatsu CharaStudio).

Neither a fixed arc nor a pure sandbox works alone. Persona 5's 10-rank Confidant arcs and Stardew's heart events show authored arcs give each character a complete, paced story with a clear turning point (Persona Rank 9 choice; Stardew bouquet at 8 hearts unlocking hearts 9–10). The Sims shows emergent meters and utility AI make a world feel alive — but a meter with no memory of *why* it moved cannot produce a "she won't forget" moment. The pattern that fits the island is a hybrid with a clear division of labour: **authored stage arcs carry the lust story** (five stages as five ranks, a player-initiated switch before deeper acts, a signposted final event), and **emergent life-sim carries the world around it** (schedules, needs, NPCs seeking the player out at higher stages). Pacing is enforced by time as well as points — Stardew's daily talk cap and weekly gift cap, Summertime Saga's "next day" steps, Persona's calendar — because points alone can be ground in an afternoon. And the fiction is shown, never told: no stage-up banner, no line reporting what she feels; the change shows in her idle, her route, her gaze, and only later in a stage name, a bar, and finally a number.

**Design consequence:** the hybrid model, memory tokens, free-play coherence rules, and immersion techniques are specified in `NARRATIVE-IMMERSION.md`.

---

## Research-supported vs game-design extrapolation

| Game idea | Status | Basis |
|---|---|---|
| Trust/context gates arousal; low Energy/Mood halves lust gains | **Research-supported** | Basson 2001; Dual Control Model (brakes) |
| Slow escalation over days; no single interaction +6; stage change needs repeated contact over more than one day | **Research-supported in principle** | Responsive desire builds over repeated positive contact (Basson); no study sets +6 — the number is a design choice |
| Per-character warm-up speed (Adri fast, Kiriko slow) | **Research-supported** | Spontaneous vs responsive desire are both normal variants; brake/accelerator sensitivity differs per person |
| Per-character zone/rhythm/size preferences ("her right spot") | **Research-supported** | Herbenick 2018 variation data; CUV-complex anatomy |
| Novel + intense + trusted first act = memorable, raises future desire | **Extrapolation** | Peak-end (Kahneman) + amygdala encoding + Aron novelty — none tested on first sexual experiences |
| Rare "skyrocket" fast-track act | **Extrapolation, plausible** | Aron 2000 novelty effect is real but moderate; a skyrocket that jumps a whole stage in one act contradicts the slow-burn evidence — keep it rare and costly |
| Deep-zone acts need high arousal first or they hurt / are refused | **Research-supported** | Tenting (Masters & Johnson; MRI); low arousal → pain on deep pressure |
| Fisting as top-ladder milestone, multi-step, highest trust | **Practitioner consensus** | Clinical/practitioner guides agree on gradual + communication + trust; no experimental research |
| Large toy = bigger peak when it matches her zone, discomfort when it doesn't | **Extrapolation** | Consistent with variation + zone/angle findings; no size study found |
| Belly-bulge visual as a pleasure signal | **Unverified** | Pressure/fullness supported (Komisaruk et al. 2004, vagus pathway); visible bulge not studied — visual shorthand only, labelled as such |
| Lust decay −1/day, stage floor kept | **Design choice, no research basis** | No study on desire-decay rates; plausible as a game rule, not a finding |
| "Insatiable" as a stable end state (always wants more) | **Design choice** | No research describes a permanent insatiable state; responsive desire still depends on context/brakes |
| Rough/CNC/dominance as a default for most characters | **Not supported** | Behaviour is minority (Herbenick 2025; Joyal 2016); fantasy is common — keep fantasy and behaviour separate |
| CNC as a negotiated scene with limits, safeword, aftercare, stop always works | **Research / clinical consensus** | Dunkley & Brotto 2020; SSC/RACK/PRICK frameworks |
| Hidden kink leaning discovered through play; non-kink characters get an equally complete path | **Design rule** | Jay's order, consistent with variation data (Herbenick 2018; Joyal 2016) |
| D/s accelerates stage progression after trust, never skips a stage | **Design translation** | No game-specific source exists for D/s-as-lust-accelerator; the trust-gate + wave-shape + aftercare-banks-gain mapping is invented by the design doc from the research |
| Memory tokens (Sims 2 pattern) + gossip scoped to co-present characters | **Pattern-supported** | Sims 2 memory/gossip as studied in the narrative research; applied to this game by design |
| Five stages as five ranks + player-initiated switch + signposted final event | **Pattern-supported** | Persona 5 Rank 9; Stardew bouquet at 8 hearts — patterns, not findings about this game |
| Breath play / choking and other edge acts are absent, not locked | **Design decision** | Highest-risk category in the sources (SYNR; High Protocol); no how-to given in the research; the game closes the door explicitly |
| A visible arousal signal is never consent to escalate | **Research-supported** | Suschinsky & Lalumière 2011 — genital arousal is non-specific in women and must never be read as enjoyment or consent |
| Dominance-style arousal curves (fast rise for physical, slow build for psychological, etc.) | **Extrapolation** | The style categories are sourced (2024 Chinese study: D/s = psychological-leaning, S/M = physical-leaning); every curve shape and personality leaning in the taxonomy table is a gameplay hypothesis, labelled per row in the research |

---

## Unresolved claims the research could not answer (carried forward)

These are the claims the design had to work around. None of them is treated as fact anywhere in the design docs.

- **Belly bulge as a sensation is NOT studied.** Pressure/fullness during deep penetration is supported (Komisaruk et al. 2004; tenting, Masters & Johnson 1966). No published study was found on a *visible* belly bulge as a sensation or pleasure mechanism. Any visible-bulge system in the game is a visual shorthand for the supported pressure/fullness experience, labelled as such.
- **No optimal toy size.** No study identifies an optimal toy/partner size, or shows larger size reliably increases pleasure or orgasm. Any "ideal size" number in the game is invented — the design uses per-character size *classes* matched to her, never a universal correct size.
- **No experimental fisting research.** No RCTs, no prevalence/effect studies. The sources are practitioner/clinical guides and injury-case literature. Fisting's "milestone/trust" status is practitioner consensus, not tested research; a claim that it *causes* a permanent desire increase has no research support.
- **No desire-decay / insatiable-state research.** No study on desire-decay rates, and none describing a permanent insatiable state. Decay −1/day, the stage floor, and Insatiable as an end state are all design choices.
- **No fast-tempo preference figure.** No study isolates a preference for fast tempo as a distinct trait with a prevalence figure. Fast tempo is treated as a rhythm/tempo preference under individual variation, not as its own researched category.
- **No peak-end test on first sexual experiences; no study that a standout first experience causes lasting higher desire for that partner.** The memory mechanism is supported in general (Kahneman; McGaugh 2003); the sex-specific application is extrapolation.
- **No study comparing memory strength of deep/cervical sensation vs other sensation.** The vagus pathway makes deep sensation plausibly more emotionally salient; the comparative claim is unverified.
- **"Sexual communication is the single strongest predictor of orgasm consistency" — unverified as worded.** Found only as a secondary citation; the primary *Journal of Sex Research* paper was not re-verified. The general link between communication and satisfaction is well supported; the superlative is not.
- **Exact arousal-to-orgasm timing figures (e.g. 15–30 min for women) are rough popular-summary ranges**, not constants from a single verified study.
- **No single underreporting correction factor** for stigmatised sexual interests. Underreporting is a known survey bias, but how much it inflates the true rate is not quantified — it does not license inflating behaviour figures to "most".
- **Per-style dominance prevalence:** no study ranks the seven dominance styles (physical, psychological, verbal/command, service-oriented, sadistic/sensation, protective/possessive, financial) by prevalence. Any ranking in the game is design choice, not data. Financial dominance has no prevalence or arousal-curve source at all — category only.
- **CNC practice prevalence in a general adult population sample:** the only probability-sample practice figure found is the 10.0% campus figure (Herbenick et al. 2025, students). No nationally representative adult CNC-practice figure was found.
- **Sub drop / dom drop as clinical entities:** not established as clinical diagnoses. The closest documented analogue is post-coital dysphoria (46% of women / 41% of men have experienced it at least once — Schweitzer et al. 2015; Maczkowiack & Schweitzer 2019), which is not the same condition. "Drop" is the community's reason for mandatory aftercare, labelled as community-informed, not medical fact.
- **Ambler et al. flow / transient hypofrontality citation:** cited without a full reference in the secondary source; verify before quoting it as a finding.
- **PRICK variant wording:** one source expands PRICK as "Personal Responsibility, Informed Consent, Communication, Kindness"; the majority give "Personal Responsibility, Informed Consensual Kink". The design uses the majority wording.

---

## §8. Threshold decision (recorded here for the wiring subagent)

**Decision: the whole game uses the DESIGN.md thresholds — Unaware 0–19, Curious 20–39, Awakened 40–59, Frenzy 60–84, Insatiable 85–100.**

Why this set, not the `stages.mjs` set (25/50/75/95):

1. **It is the set every research file used.** All four research files were written against the DESIGN.md stages, caps, and progression numbers. Changing the thresholds now would invalidate the research's stage-gating (e.g. CNC "Frenzy at earliest", D/s gates at Awakened+, skyrocket gates at Curious+).
2. **It is the set the progression curve was costed on.** DESIGN.md §8's ~13-day minimum start-to-Insatiable, the 20/20/20/25/15 stage widths, and the per-character unlock counts (Adri ~20% cheaper, Kiriko ~20% dearer) all assume 20/40/60/85. The 25/50/75/95 set makes Insatiable only 5 points wide (95–100) — a near-unreachable sliver as an end state — and stretches the early stages so the tutorial character (Adri, first stage change ~Day 3) no longer lands on Day 3.
3. **DESIGN.md is the design authority; `stages.mjs` is staged wiring.** The code file is the one that gets updated to match, not the other way round.

**The per-stage gain caps also conflict and are resolved here.** DESIGN.md caps every interaction at **+6**; `stages.mjs` caps at Unaware 3, Curious 5, Awakened 8, Frenzy 10 — the last two exceed the +6 hard cap. The adopted rule keeps the *shape* of the code caps (lower early, higher later) inside the +6 ceiling: **Unaware 3, Curious 5, Awakened 6, Frenzy 6, Insatiable 6** (Insatiable is maintenance at +1/+2 anyway). The wiring subagent must update `stages.mjs` to thresholds `{ Unaware: 0, Curious: 20, Awakened: 40, Frenzy: 60, Insatiable: 85 }` and caps `{ Unaware: 3, Curious: 5, Awakened: 6, Frenzy: 6, Insatiable: 6 }`, and keep the +6 hard cap as the ceiling no act or skyrocket may exceed *per interaction* — skyrockets move lust by stacking the interaction gain with a one-time memory bonus (see `SKYROCKET-DESIGN.md` §2), never by breaking the per-interaction cap in a single act.

---

## Sources (as cited in the four research files)

Basson (2001); Nagoski (2015/2021); Aron et al. (2000); Muise et al. (2019); Kahneman (1999); Kahneman & Fredrickson (1993); Brown & Kulik (1977); Talarico & Rubin (2003); McGaugh (2003); Herbenick et al. (2018); Frederick et al. (2018); Whipple (2015); Komisaruk et al. (2004); Masters & Johnson (1966); Herbenick et al. (2017, 2020, 2023a, 2025); Lehmiller (2018); Bivona & Critelli (2009); Bivona, Critelli & Clark (2012); Critelli & Bivona (2008); Joyal et al. (2016); Richters et al. (2003, 2008); Brown et al. (2020); De Neef et al. (2019); Paarnio et al. (2023); Li et al. (2024); Wismeijer & van Assen (2013); Sagarin et al. (2009); Wuyts & Morrens (2021); Schweitzer, O'Brien & Burri (2015); Dunkley & Brotto (2020); Suschinsky & Lalumière (2011); von Andrian-Werburg et al. (2025). Full citations, URLs, and per-claim evidence labels live in the four research files in `research/`; this file does not re-cite them in full.
