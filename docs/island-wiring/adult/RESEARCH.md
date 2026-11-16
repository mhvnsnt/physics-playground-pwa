# Adult systems — research note (island game, Group 2)

Staged only. System-level language only (timing, posture, rhythm, progression,
consent, memory). No graphic sexual detail in this or any doc in this folder.
Best-in-class references are studied for HOW they work, then rebuilt in our
own code. No commercial game files/code/art/dialogue copied in.

## 1. Best-in-class reference per system

### 1a. Act / interaction system — Honey Select 2 (Libido DX)
**How it works (observed, public descriptions):** HS2's H-scenes are built
from *situations*: pick a map, pick a position/act, and the scene runs as a
loop the player steers — camera angle, speed/tempo, and which act, all
changeable live. The act list is a menu of named positions/situations, not a
scripted cutscene: the player chooses, the characters perform the loop, and
the player changes tempo or act mid-scene. Characters react with face + voice
+ body together (the K1/K2 combo shape in our catalog: brow/eye/jaw channels
rising together on a build, then a decay tail). What we rebuild: our own act
menu driven by OUR catalog (`acts.json` — the 40 ACTS-CATALOG entries, same
ids G/K/S/P/O, same TRACKED/AUTHORABLE/OWED status words), tempo as a
player-controlled cycle rate, and face+body pairing per act. What we never
copy: HS2 positions, code, dialogue, art, or characters.

### 1b. Stage progression — The Sims 4 (relationship bars) + Monster Girl Island (red options)
**How The Sims 4 works (measured):** two separate bars per pair,
Friendship and Romance, each −100 to +100. Interactions add or subtract
points; higher bars unlock more interactions ("Ask about day" at low
friendship, "kiss"/"embrace" only at high romance); without interaction the
score drifts back toward a baseline of zero. Thresholds are visible in the
labels: Acquaintance −9..9, Friend 10..39, Good Friend 40..69, Best Friend
70..100; Romance: Spark 1..19, Interested 20..39, Flirty 40..69, In Love
70..100. Emotions multiply gains (flirty Sims gain romance faster).
**How MGI Prologue works (observed in scene guides):** scenes unlock through
story beats + a *red conversation option* — the player must keep talking to a
girl until the red (bold/romantic) option appears, pick it, and do the event;
some scenes are time-locked (Renge's bridge scene only the night her sister
is found; the Mystery Girl route requires NO red options with anyone before
she appears). Unlocking is per-girl, gated by story state, and missing the
window loses the scene.
**What we rebuild:** one hidden meter per character (0–100, direction doc)
with five stages; Sims-style point gains per act + unlock gating per stage
(Sims pattern), MGI-style per-girl unlock chains with story/consent gates and
time windows (MGI pattern). Our thresholds/gains are PROPOSED only — the
direction doc explicitly leaves thresholds, gains, decay, and reversibility
unconfirmed for the design doc. Our engine defaults: no decay, stages never
regress, daily cap +15 (slow, earned escalation).

### 1c. Studio / photo mode — HS2 Studio
**How it works (observed, public descriptions):** HS2 Studio is a separate
mode: load a character, pick a map, pose her (FK/IK pose editing), set
lighting — HDRI base first, then a directional fill light and a spot key
light, shadow resolution up to 16k with PCSS soft shadows and shadow-bias
sliders — then frame with a free-form camera (FOV slider matched to head
size) and capture. Community plugins add a solid-shading preview (fast
posing, full render only for the final check) and in-place mesh sculpting.
**What we rebuild:** camera state (FOV 20–70°, distance 0.4–12 m, orbit,
tilt), three-point light rig (key/fill/rim) + colour temperature
2700–7500 K + shadow resolution, five framing presets (portrait / full-body /
close-up / three-quarter / wide scene), and a save/load scene format
(`studio_mode.mjs`). HDRI slot exists in the format but no HDRI file is
staged yet — OWED, see WIRED.md. No HS2 code or assets.

## 2. What drives lust to extremes — published research (not guesswork)

Order 2026-11-04 ~23:47 (Jay) asked for deep research on what drives women
to insatiable extremes, slowly or quickly, plus D/s, kink/fetish, narrative
unfolding, and player freedom. Order 2026-11-04 ~23:49 added rough/fast,
CNC, and dominance types. Findings, with sources:

- **Basson responsive desire (Basson et al., J Sex Med 2005;2:291–300).**
  The circular model: desire often does NOT come first. A woman may start
  from willingness/intimacy motives, become aroused by a competent stimulus,
  and desire follows arousal — the two then compound. Crucially, *a stimulus
  that once led to a rewarding experience acquires positive sexual meaning*,
  especially if the reward included orgasm. Design consequence (labelled
  design extrapolation, not research fact): a first-time act that lands well
  should permanently raise that character's responsiveness to that act
  family — our "unforgettable-moment memory flag" (fast-track first gain
  +20, repeat gain ×1.5 to that family). The slow path (many small gains)
  and the fast track (one big first-time gain) both follow from the same
  model: intimacy + competent stimulus + rewarding outcome.
- **Incentive motivation (Laan & Both 2008; Both, Laan & Schultz 2010).**
  Desire emerges as conditions are met (intact response system, effective
  stimulus, circumstances allowing it) — it is not a fixed drive. Design
  consequence: gates (stage, trust, consent, privacy of place) are not
  decoration; they ARE the conditions that let desire emerge. A fast-track
  act offered at Unaware contradicts the model, so the engine locks
  fast-track acts below Awakened.
- **CNC / forced-sex fantasy prevalence (Lehmiller, Tell Me What You Want,
  2018 — survey of 4,175 Americans; Bivona & Critelli, J Sex Res 2009).**
  61% of women surveyed had fantasized about being forced to have sex;
  54% of men, 68% of non-binary people. 9–17% of women call it a frequent
  or favourite fantasy; 30–60% report it at least once (range varies by
  study wording — underreporting on taboo topics is a known bias). The
  fantasy-vs-behaviour gap is the point: having the fantasy does NOT
  predict any desire for real coercion (Bivona & Critelli 2009), and in
  fantasy the person is in complete control of who and how it unfolds.
  **Jay's experience ("most seem into it secretly") is anecdote, checked
  against this data: the published numbers support "common, often
  unspoken" but NOT "most" as a universal fact, and never as a default
  about any individual.**
- **Dominance types (design taxonomy, labelled extrapolation).** The
  literature and community practice distinguish, at minimum: gentle/
  protective dominance (control expressed as care + direction), commanding
  dominance (orders, pace-setting), primal/rough dominance (fast, forceful
  tempo, hair-pulling/grip as negotiated acts), and service/worship
  dominance (the submissive serves, the dominant receives). No taxonomy is
  a research fact about any real person; in-game each type is a *discovered
  leaning*, never an assumed one.
- **The discovery rule (design rule, from the 23:49 order).** A character's
  hidden leaning (rough/fast, CNC, a dominance type, or none of them) is
  DISCOVERED through play — her reactions to small, low-stakes moments
  reveal it — and is never assumed. Some characters are not into rough/CNC/
  dominance at all, and they get an equally complete lust path (slow,
  tender, fast-track acts of a different kind). The engine records leanings
  as per-character flags set by play, not as defaults in the data.

## 3. Consent, D/s, and aftercare (design, system-level)

- Every fast-track act requires an explicit in-scene consent step (player
  asks, character agrees); the consent flag is recorded and revocable
  (`giveConsent` / `revokeConsent` in the engine). CNC is negotiated
  fantasy/roleplay only: pre-negotiated, limits set, stop always works,
  never a default mode, never assumed from a stage.
- D/s is a consent-gated *mode*, not a stage: unlocks at Awakened+ with
  its own consent step, has its own aftercare, never overrides stage or
  consent. (`enableDsMode`.)
- Aftercare is mandatory after a first-time fast-track act: a short calm
  interaction must complete before the next fast-track act is offered
  (`aftercarePending` flag). Skipping it blocks the next fast-track.
- Free-play scene builder: once a scene's characters have consented
  in-fiction, the player composes who/where/what freely in studio mode
  (`freePlay` flag on the scene). Free play never bypasses stage gates or
  consent — it composes within what is unlocked.

## 4. Top-10 tools / patterns for THIS system

| # | Tool / pattern | What it does here | Licence | Cost |
|---|---|---|---|---|
| 1 | The Sims 4 relationship-bar pattern (two bars, −100..100, threshold unlocks, decay to baseline) | Model for our meter + stage gating | Pattern only — no code copied | Free (pattern) |
| 2 | MGI Prologue red-option unlock pattern (per-girl chains, time windows, mutually exclusive routes) | Model for our per-girl unlock chains | Pattern only | Free (pattern) |
| 3 | HS2 Studio camera/lighting pattern (free camera, HDRI + 3-point lights, FOV framing) | Model for `studio_mode.mjs` | Pattern only | Free (pattern) |
| 4 | Ren'Py (visual-novel engine, Python) | Reference for scene/choice scripting if the quest layer ever needs full VN scripting | MIT | Free |
| 5 | ink / inkjs (inkle) — knot/stitch/choice narrative language, JS runtime | Reference for branching act-scene scripts (our quest format mirrors its node/choice shape) | MIT | Free |
| 6 | Yarn Spinner (dialogue trees, Unity) | Reference for dialogue-node format (used by Night in the Woods, A Short Hike) | MIT | Free |
| 7 | Twine (Harlowe/SugarCube, HTML export) | Reference for prototyping unlock chains as a passage graph before wiring them | GPL-3.0 | Free |
| 8 | Basson responsive-desire model + incentive-motivation literature | Research basis for slow-vs-fast-track design (cited §2) | Published research (cite, don't copy) | Free (papers) |
| 9 | Lehmiller fantasy survey data (Tell Me What You Want, 2018; n=4,175) | Prevalence grounding for CNC/rough leanings (§2) | Published research (cite) | Free (summary data) |
| 10 | Three.js `OrbitControls` (MIT) + three.js camera | The standard free-camera control our PWA studio mode will drive (already the lab's renderer) | MIT | Free |

Nothing paid. No tool above was bought. Items 4–7 are reference patterns for
formats we mirror in our own JSON — none of their code is vendored in.
