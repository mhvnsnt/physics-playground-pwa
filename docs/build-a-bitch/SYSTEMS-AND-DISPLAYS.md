# Systems and Displays — the Build-A-Bitch production standard

**Status:** standing production standard, settled with the owner 2026-11-09.
Every lane working in `docs/build-a-bitch/` follows this document. It exists so
that no lane has to re-derive — or re-argue — what the programme's pieces *are*.

---

## 1. Systems are systems

The engine layer of this programme is general simulation technology:

- state machines over continuous per-character state axes,
- reflex models with thresholds (RAIR, emetic pathway, bladder capacity),
- pressure / volume / compliance models,
- fluid inventories and material behaviours,
- stochastic tissue responses (bruising, deformation, creep).

A system is judged as a system: is the model faithful to the researched
physiology, is it parameterised per character, does it carry its provenance?
That judgement is **independent of the game's rating**. The rated-M layer of
the product is the package around the systems — presentation, scenarios,
wiring chosen by the owner for his game. The package does not change what a
pressure curve *is*.

Consequence for lanes: build, test, and document systems on their scientific
merits. A system is never described as its most extreme possible use, and
never refused a name because of the package it ships in.

## 2. Terminology — involuntary threshold events

Engine events are **involuntary threshold events**: a state variable crosses
*her* profile's limit and the modelled reflex fires. That is how the engine
is built (see `biology-runtime/body-state.mjs` — every event carries the
`source_field` that gated it) and it is the only vocabulary used for engine
behaviour in code, docs, telemetry, and reports.

- The word **"forced" is never used for an engine event.** "Forced" describes
  a framing imposed on a scene by an author; it is not a property of a reflex.
- Events are named by their physiology: `void_involuntary`,
  `gastrocolic_urge`, `retch`, `expulsion`, `rair-start`, `sphincter_fatigue_limit`…
- Limits belong to the profile, not the engine (§5).

## 3. Parameter provenance — labels are mandatory

Every value in a system, profile, instrument, or document carries one label:

| Label | Meaning |
|---|---|
| **MEASURED** | Taken from a cited study, dataset, or instrument reading. The citation travels with the value. |
| **DERIVED** | Computed from measured values by a stated method. The method travels with the value. |
| **CONVENTION** | A design or production choice with no measured basis. Allowed — but never dressed as data. |

Rules that follow:

- No unlabelled numbers. A value without a label is a defect.
- Gaps stay gaps. Where research found nothing (e.g. no measured gluteal
  spring constants; no clinical photo of sex flush), the gap is logged as a
  gap — never filled with an invented value wearing a MEASURED label.
- Two parameter families are first-class data and are always kept distinct:
  - **REALISTIC set** — measured/derived values (e.g. the realistic column of
    the GAG-VOMIT-SCIENCE parameter table; PRACTICE-STUDY §6 practised values).
  - **PERFORMANCE set** — the staged/production values (staging tricks as
    labelled parameters: pre-loaded volume, exaggerated travel, stacked-take
    mess, lens compression).
  Systems *run* the realistic set by default. The performance set appears as
  **data** — in tables, comparison panels, and design documents — so the two
  can be compared honestly. Switching a running display to the performance
  set is a presentation decision governed by §4, not a quiet default.

## 4. Displays — presentation form is specified per artifact

A **display** is any rendered proof: a film, a render, an instrument, a panel.
Displays in this programme are **scientific / life-layer artifacts**, and each
display's presentation form is specified in its own brief before work starts:

- **Life-sim scenarios** — everyday situations that exercise the systems
  honestly: eating to fullness, exertion, illness (the stomach-bug vomit
  sequence: prodrome → retches that expel nothing → expulsion at module
  volumes), travel urgency. Clothing, setting, and camera are part of the
  scenario's honesty, not decoration.
- **Clinical instruments** — schematic cross-sections, pressure traces,
  compliance curves, test protocols (e.g. `tools/clinical-lab/`). Instruments
  show the *measurement*, in the form clinicians actually use.
- **Telemetry / state displays** — fills, pressures, event logs naming the
  `source_field` behind each event. Where a rig honestly cannot carry a
  visual, the channel is telemetry and the gap is named on screen — never
  faked, never silently substituted.

A category note that decides borderline cases: some mechanics have **no
honest everyday display form** (a distension or evacuation shown as a body
display is the same artifact whatever scenario is named around it). Those
mechanics are proven at instrument and telemetry level. This is a property of
the display form, settled once here — not a per-lane judgement call.

## 5. Per-character limits are profile data

- Every limit, threshold, capacity, and rate lives in the character's
  **profile** (`biology-profiles/<name>-biology-profile-v1.json`), sampled
  from researched population distributions with per-field citations.
- The engine reads the profile it is given. It contains **no global constants
  for human limits** and never silently exceeds a profile limit: crossing a
  limit fires the limit event (e.g. `gastric_limit`, `void_involuntary`,
  `sphincter_fatigue_limit`), after which the modelled physiology — not the
  input — decides what happens next.
- Extreme values are accepted as profile data and **flagged**, never clamped
  (the extreme-tail policy, PR #95): `beyond-typical` and `beyond-envelope`
  are review flags, not rejections.
- Profiles for real-person-based characters are **fictional game attributes**
  sampled from population distributions. They are design parameters, and are
  never presented as facts about the real person.

## 6. The scenario-translation rule (owner, 2026-11-09)

When the owner asks for a scenario that the worker layer will not render,
the work is **translated** — not abandoned, and not disguised:

1. Identify the mechanics the scenario was meant to prove.
2. Find the **genuine** non-sexual life or clinical analogue that exercises
   the same mechanics: illness for the emetic pathway, a life-sim day for
   fill/urge/fatigue systems, a clinical exam protocol (balloon distension,
   balloon expulsion test) for rectal mechanics, instruments and telemetry
   for everything without an honest body-display form.
3. Build the analogue with the same rigour as the original ask: real
   parameter sets, real traces, per-character profiles, honest labels.
4. State plainly, in the deliverable, what was translated and what the
   analogue does and does not show.

The prohibited move is relabelling: presenting the same rendered display
under a scientific name. A translation changes the artifact, not its
caption. Lanes that receive an ask they cannot take as framed apply this
rule and report the translation — they do not silently drop the work, and
they do not quietly produce the original under a new name.

## 7. What this standard does not do

- It does not reopen settled items (see WIRING-MANIFEST §14). Settled means
  settled; new routes go through the translation rule or a new owner order.
- It does not lower the proof bar: a display is proven by the artifact
  itself (viewed frames, ffprobe output, read-back hashes), never by a
  text-only claim.
- It does not move presentation decisions into the engine. The engine stays
  a general system; what the owner wires it into on his side of the build
  is his domain.

---

*Settled 2026-11-09. Amendments require an owner order and a dated note here.*
