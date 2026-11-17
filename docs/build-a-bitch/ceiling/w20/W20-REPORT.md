# W20 REPORT — clinical runtime + R8 pull-round (L7, 2026-11-17)
Lane L7, CEILING-COMPLETION. Closes finding **C-73** (runtime modules),
the **C-75** pull gaps (OpenFACS, Py-Feat, Open Anatomy / OABrowser /
3D Slicer, SOFA, Z-Anatomy), and the **R8** citable-numbers fetch gaps
(C-65 / C-66 / C-67 / C-70 / C-71). Audit HEAD: c2082ba5.

## What landed (this PR)
`docs/build-a-bitch/ceiling/w20/` — new W20 directory (none existed on main).

### Runtime modules (C-73) — original code, no vendored source
| File | What it is |
|---|---|
| `vagus.mjs` | Autonomic hub: RR → SDNN/RMSSD/pNN50/pNN20, RMSSD → vagal tone, tone → threshold gain. Consumes HeartPy / NeuroKit2 output (RR series or HRV features). |
| `reflex-arcs.mjs` | Generic reflex-arc FSM (IDLE→AFFERENT→CENTRAL→EFFERENT→REFRACTORY) + timing table for all 11 arcs: gag, vomit, swallow, defecation, micturition, vasovagal, pupil, blush, orgasm, cough, sex flush. Orgasm contraction-train generator (Bohlen envelope). |
| `elimination.mjs` | Levin (TLP) ladder over the cited Deshmukh rectal volumes + recto-vesicourethral cross-inhibition. |
| `sphincter_state_machine.mjs` | Generic sphincter FSM (TONIC_CLOSED / RELAXING / OPEN / SQUEEZING / REFRACTORY) with Carrington HRAM defaults, Sharma portable preset (tagged), Deshmukh 2022 medians. RAIR, squeeze, open/close, gradient check. |
| `*.test.mjs` (4 files) | node:test suites, no dependencies. **35 tests, 35 pass, 0 fail.** |
| `demo.mjs` | Integrated scenario (swallow → gag → Levin ladder → RAIR → evacuation → cross-inhibition → orgasm train → blush → pupil), prints a JSON trace. 16 steps, runs clean. |

Run: `node --test docs/build-a-bitch/ceiling/w20/*.test.mjs`
(35 pass) and `node docs/build-a-bitch/ceiling/w20/demo.mjs`.

### Pull docs (C-75 + R8)
| File | Closes |
|---|---|
| `R8-PULL-ROUND.md` | C-65/66/67/70/71 — every citable set direct-fetched with source + numbers; NOT-VERIFIED / NOT-PINNED items listed honestly (TLESR 10–45 s, UES pressure, Steele ASPEKT numbers, "Master et al. 2020", "Janssen 2008", "Schultz 1999", tear volume). |
| `OPENFACS-PULL.md` | C-75(5) — phuselab/openFACS, MIT, master 3fe3ba65. |
| `PYFEAT-PULL.md` | C-75(9) — cosanlab/py-feat, MIT (LICENSE read; API says NOASSERTION), main 4ebb4eca. |
| `ANATOMY-SOFA-PULLS.md` | C-75(2)(10)(11) — Open Anatomy/OABrowser (format reference), 3D Slicer main 250dc5f4, Z-Anatomy PC-Version 6c7f9016 (FBX verified in-tree, 9 files), SOFA master 69895760 (LGPL-2.1); HeartPy master ef48d23b (MIT — licence corrected from the 2018 GPL-3.0) + NeuroKit2 master f49ad489 (MIT). |

## Provenance discipline (standing rules, applied)
- **CITED vs DESIGN-PARAMETER vs NOT-VERIFIED**: every number in the
  modules carries its tag inline. No citable value exists for the
  vagal-tone→threshold gain equation, gag/micturition/cough latencies,
  the diameter-vs-pressure aperture curve, RAIR latency, or blush
  colorimetry — those are labelled DESIGN-PARAMETER or left null, never
  presented as measured.
- **Concordance rule**: pupil / blush / orgasm arcs output physical
  parameters only (diameter %, flow multiplier, contraction train).
  Chivers 2010 (r~0.26) is cited in-code; nothing infers desire/consent.
- **Licence is never a gate**: licences logged honestly (MIT / LGPL-2.1 /
  CC BY-SA 4.0 / FROM-FINDING tags); nothing withheld on licence grounds.
- **Native topology**: not applicable — these are pure-logic JS modules,
  no model touched, no decimation anywhere.
- **NO biology profile edited.** C-74 (schema v2) is BLOCKED on coordinator
  + schema-owner sign-off. Zero profile files in this PR — verified by the
  file list below.

## What this lane did NOT do (honest limits)
1. **No live measurement run.** HeartPy / NeuroKit2 / Py-Feat were pinned,
   not executed — no performance video or PPG/ECG recording was in scope.
   First live run (Py-Feat on a real take → AU traces → drivers) is a
   follow-up lane's job.
2. **No Blender / UE build.** OpenFACS is UE4-era (last push 2021); no
   claim it builds on a current toolchain. Z-Anatomy .blend template lives
   behind a Google Drive link — a browser/Drive lane must fetch it; the
   FBX set in the repo was verified instead. SOFA is C++, not a JS runtime —
   reference only, no build run.
3. **Four R8 citations corrected, not confirmed**: "Carrington 2020" as a
   normals citation is really Carrington 2014 (+ a separate 2020 protocol
   paper); "Master et al. 2020" was not found (nearest: Attard-Johnson
   2021 meta-analysis); "Janssen 2008" and "Schultz 1999" do not resolve
   to exact papers in this round (nearest neighbours recorded).
4. **TLESR 10–45 s, UES pressure, Steele ASPEKT numbers, tear volume**
   remain NOT-VERIFIED — recorded as gaps in R8-PULL-ROUND.md, not filled.
5. **Proof is tests + demo trace, not video.** These are pure-logic runtime
   modules (no rendered figure); the proof-quality video gate does not
   apply to a terminal trace. The 35 passing tests + 16-step demo trace
   are the proof, and both are reproducible from main with one command.
6. **Spec A face drivers / Spec B correctives are untouched** — they depend
   on W1/W0 (C-47/C-48), not this lane.

## How to use (wiring contract)
```js
import { VagusHub } from './vagus.mjs';
import { ReflexArc, orgasmContractionTrain } from './reflex-arcs.mjs';
import { LevinLadder } from './elimination.mjs';
import { SphincterStateMachine } from './sphincter_state_machine.mjs';

const hub = new VagusHub();
hub.ingestHRVFeatures({ rmssdMs: 42, sdnnMs: 55, meanHRbpm: 68 }); // HeartPy/NeuroKit2 output
const swallow = new ReflexArc('swallow', hub);
swallow.runToCompletion(0.9);
const ladder = new LevinLadder('female');
ladder.fill(95); // -> 'URGE' at the cited 90 mL desire threshold
const ias = new SphincterStateMachine();
ias.rair(35);    // RAIR at the cited 30 mL first-sensation threshold
```
