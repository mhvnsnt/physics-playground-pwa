# NPC AI / Behavior — Research Note (Group 1, 2026-11-04)

## Best-in-class references (three, because NPC AI has three layers)

### 1. Behaviour trees — the industry default decision core
Observed (vectree.io NPC schematic; arXiv 2026 life-sim NPC survey; Godot docs):
- Most games drive NPC decisions with one of three architectures. **FSMs** (Idle /
  Patrol / Chase / Flee with explicit transitions) are cheap and readable but explode
  combinatorially. **Behaviour trees** (Selector / Sequence / Decorator nodes ticked
  top-down every frame) are the industry default: priority is node order, behaviours
  compose modularly. **GOAP** (F.E.A.R., 2005) plans backwards from goals. Modern
  games add believability on top: reaction delays, imperfect aim, barks that announce
  intent. LLM-driven agents are an experimental fourth layer that sits ON TOP of the
  classic tree — the tree guarantees the NPC never walks off a cliff mid-sentence.
- Our brain is a Selector-ordered tick (needs → schedule → player → idle) with an
  FSM body, so it runs in node and in the browser with no engine dependency. A full
  visual tree editor (LimboAI/Beehave) is the engine-side upgrade, listed in WIRED.md.

### 2. Daily schedules — Stardew Valley / The Sims
Observed: Stardew villagers follow hourly schedules (home → work → shop → bar →
home), with rain/season variants; Sims pick activities from need-driven utility.
Our `tickBrain` follows the life-sim schedule first (sleep at night, work/swim/trade
by hour), seeks the player when lonely (social < 30), and otherwise idles with
personality-weighted picks. Idle life reuses the integrated-rebuild measured blink
driver pattern (300 tracked closures, median 0.167 s) — blink timing is measured,
never invented.

### 3. Dialogue trees + approval — Fallout / BioWare / HS2 mentality
Observed: classic branching trees — NPC speech nodes, player response edges, gated
by quest flags, skill checks, reputation, items. BioWare's dialogue wheel trades
verbatim text for tone; Bethesda quest stages and Larian flag graphs keep NPCs
stateful across dozens of hours. Companions get a private approval meter; dialogue
choices and actions nudge it and unlock romance arcs and personal quests. HS2's
Mentality shifts during play based on your actions. Our format copies the STRUCTURE
(nodes, choices, requires {minAffection, minStage, flag, notFlag}, effects
{affection, lust, flag}) with 100% our own lines — nothing copied from any game.

## Lust progression — research base (labelled: research vs design)
- **Slow path (default): Basson responsive desire (2000, J. Sex & Marital Therapy).**
  Desire often FOLLOWS closeness/arousal/context rather than preceding it: a woman
  starts neutral but open to closeness, touch and context build arousal, and desire
  arrives during the experience. A 2024 study found relationship satisfaction
  moderates whether arousal becomes felt desire. So our slow path grows lust from
  shared time + touch + good context, with per-act caps by stage (an Unaware
  character cannot jump to Frenzy from one chat). This is the research-backed
  default; the stage caps are our design.
- **Fast-track acts (Jay 2026-11-04 ~23:47):** a first act done very well, a toy
  hitting just the right spot, an unforgettable physical moment can SKYROCKET lust
  (+25–30 in one act vs +1–4 slow). Gated on trust (affection ≥40–60), minimum
  stage, and explicit consent; the moment is stored as a persistent memory flag and
  repeats fade (×0.4). The skyrocket sizes are DESIGN, not research claims.
- **Rough / fast / CNC / dominance types (Jay 2026-11-04 ~23:49):**
  - Fantasy is common, behaviour is rarer (the fantasy–behaviour gap):
    Bivona & Critelli 2009 (355 women, J. Sex Research): 62% had a
    force/overpowered fantasy; Lehmiller 2018 (4,000+ US adults, "Tell Me What You
    Want"): 61% of women fantasised about being forced; de Neef et al. 2019: 69%
    had BDSM fantasies, 47% had engaged at least once; NCSF 2024 (US): 30%
    spanking, 22% roleplay, 20% bondage. Representative past-year BDSM behaviour
    is far lower (Richters et al. 2003, Australia: 2% men / 1% women past year).
    Only ~1 in 5 feel comfortable telling a partner about kink (Bowling et al.
    2024) — underreporting is real.
  - Jay's "most are into it secretly" is ANECDOTE from his experience: it matches
    the published FANTASY numbers (~60%), NOT the behaviour numbers. Labelled as
    such in code and here; never presented as universal fact.
  - CNC is a negotiated scene: agreed in advance, in detail, with a safeword that
    stops everything (the "no" can be scripted; the real consent is total and
    given beforehand). Our rules: CNC is never default, needs discovered curiosity
    + consent + limits + safeword, and the safeword ALWAYS works instantly.
  - DESIGN RULE (hard): a character's hidden leaning is DISCOVERED through play,
    never assumed. Leaning starts 'undiscovered'; only in-play evidence sets it.
    Some characters are not into rough/CNC at all, and their gentle path is
    equally complete — the slow path + non-rough fast-track acts reach Insatiable
    too. The deep D/s + kink research, act catalogue, and free-play scene builder
    belong to Group 2 (adult systems); this module wires the progression hooks,
    consent/aftercare gates, and leaning discovery so Group 2 has something honest
    to attach to.

## Sources
- vectree.io NPC schematic; arXiv 2605.23652 (life-sim NPC personalisation survey).
- Godot Asset Library / store (Beehave, LimboAI, Dialogue Manager, Dialogic — MIT).
- Basson 2000/2002; embracesexualwellness.com + welltory.com summaries (responsive
  desire); 2024 arousal/desire moderator study (cited therein).
- Bivona & Critelli 2009 (J. Sex Research); Bivona, Critelli & Clark 2012 (Arch.
  Sex. Behav.); Lehmiller 2018; de Neef et al. 2019; NCSF 2024; Richters et al.
  2003; Bowling et al. 2024 — via thelustcodex.com, naturalcycles.com,
  societyforpsychotherapy.org summaries (checked against the cited papers' names).
