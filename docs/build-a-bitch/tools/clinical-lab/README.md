# Clinical Lab — anorectal physiology instrument

**What it is:** a self-contained HTML/JS instrument (`index.html`, no build
step, works from `file://` or any static host) that displays the rectal
mechanics of the landed biology engine as **clinical measurements**: balloon
distension, the RAIR reflex, and the balloon expulsion test (BET). It exists
to prove those systems the way clinicians actually measure them — schematic
cross-section, pressure traces, compliance curve — with a per-character
profile switcher (Adri / Megami) so the divergence between two women's
physiology is visible on the same instrument.

**Presentation standard (binding):** schematic / instrument / telemetry only.
No body display, no nudity, no insertion scene. This is the display form the
scenario-translation rule (SYSTEMS-AND-DISPLAYS.md §6) assigns to rectal
mechanics.

## What it validates

1. **Distension panel (A)** — the engine's pressure model reproduces the
   measured compliance behaviour: P(V) = resting + V / 11.5, with her
   sensation markers falling inside the measured population bands
   (first sensation 12–60 mL, urge 35–170 mL, max tolerated 100–320 mL).
2. **RAIR panel (B)** — the reflex the engine fires as `rair-start` /
   `rair-end`: threshold 20 mL, IAS relaxation ~95% of its ~85% share of
   resting tone, 22–26 s duration. The two profiles dip by different depths
   (Adri −38.8 mmHg from resting 48; Megami −53.3 mmHg from resting 66)
   because the dip is a fraction of *her* resting tone.
3. **BET panel (C)** — push/relaxation coordination and expulsion timing
   against the clinical ~60 s normal criterion, with the dyssynergic
   (paradoxical contraction) reference pattern drawn for contrast.

## Data — sources and provenance

| Input | Source | Label |
|---|---|---|
| Her anal resting pressure (Adri 48 / Megami 66 mmHg), class, percentile | `docs/build-a-bitch/biology-profiles/<name>-biology-profile-v1.json` → `profile.anal_sphincter_tone_class` (Chaliha 2007 scale: mean 59, 95% range 29–90) | MEASURED scale; profile value = design-seed draw |
| Compliance 11.5 ± 4.6 mL/mmHg; RAIR threshold 20 mL; relaxation 0.95; IAS share 0.85; RAIR duration 22–26 s | `docs/build-a-bitch/biology-runtime/organ-reactivity.mjs`, `RECTAL_CONSTANTS` (Rao; RAIR series) — **the instrument mirrors the engine's constants exactly** | MEASURED |
| Sensation bands (first / urge / max tolerated) | `PRACTICE-STUDY.md` + `ORGAN-REACTIVITY-SCIENCE.md` population ranges | MEASURED |
| Her nominal sensation markers (Adri 20/60/180 mL; Megami 30/100/260 mL) | Picks inside the measured bands, placed by her tone/transit draws | CONVENTION (in MEASURED bands) |
| Pressure-model stiffening tail above 60% of max tolerated | Shape added for display; the engine model has the same two-part form ("stiffening tail near capacity") | DERIVED |
| BET push amplitude (52 mmHg display), expulsion times (Adri 24 s / Megami 41 s), 60 s pass criterion | Push = display amplitude; times derived from the tone ordering of the two landed profiles; criterion = standard clinical BET interpretation | CONVENTION / DERIVED / CONVENTION |

## Mapping to engine fields and events

| Instrument element | Engine counterpart |
|---|---|
| Resting pressure, per profile | profile field `anal_sphincter_tone_class` — the same field `body-state.mjs` cites as `source_field` on `bowel_urge` (urgency) |
| Pressure curve P(V) | `organ-reactivity.mjs` rectal state: `restingMmHg + volumeMl / compliance`, stiffening tail near capacity |
| RAIR dip + recovery | organ-layer events `rair-start` / `rair-end`; state fields `rairActive`, `rairClockS` |
| Sensation markers | state progression behind `bowel_urge` levels (perception → urgency) in `body-state.mjs` |
| Fatigue / no-permanent-change rule | `sphincter_fatigue_limit` event; the organ layer carries **no permanent-loosening accumulator** (test-asserted in the engine) |
| BET coordination | Display-level synthesis of the same tone values; the engine does not (yet) emit a BET event — this panel is an instrument view, not an engine claim |

## Verification performed (2026-11-09, wiring lane)

- Opened in headless Chromium (Playwright headless-shell), full-page
  screenshots for both profiles, eyeballed: panels render, switcher works,
  zero page errors.
- Hand-checks, computed independently from the profile JSONs and the engine
  constants, matched the instrument's own readouts exactly:
  - P(100 mL): Adri **56.7 mmHg** (48 + 100/11.5); Megami **74.7 mmHg** (66 + 100/11.5)
  - RAIR dip depth: Adri **38.8 mmHg** (0.95 × 0.85 × 48); Megami **53.3 mmHg** (0.95 × 0.85 × 66)
  - Pressure at her max tolerated: Adri **81.7 mmHg**; Megami **106.6 mmHg** (model incl. tail)
- The page exposes `window.__lab` (profiles, constants, model functions) so
  any future lane can re-run these checks mechanically.
