# Body ↔ mind ↔ psychology ↔ arousal drive loop

Game numbers only. Not medical advice. Not therapy or hypnosis treatment.
Adults only. Consent + Stop gate anything done to another person. No graphic UI dumps.

Loop already wired:
`perception → mind (memory/reflect/plan) → drives (seeking, bonding, craving, inhibition, headspace) → body (LIFE heat/heart/breath/S, jiggle, stretch/viscosity) → reaction/bond/spiral → memory`.

## Outside sources actually fetched (this turn)

| Topic | Source | URL / DOI | Game mapping |
| --- | --- | --- | --- |
| Dual control (excitation vs inhibition) | Bancroft & Janssen; Janssen, Bancroft et al. SIS/SES | https://kinseyinstitute.org/research/dual-control-model.html ; https://doi.org/10.1080/00224490209552130 ; Kinsey PDF overview https://kinseyinstitute.org/pdf/Janssen_Bancroft_2006.pdf ; scoping review https://doi.org/10.1080/00224499.2023.2219247 | `drives.excitation` (SES-like 0–100), `drives.inhibition` (SIS-like 0–100). Net gain = excitation − inhibition. |
| Wanting vs liking | Berridge & Robinson incentive salience | https://pmc.ncbi.nlm.nih.gov/articles/PMC5171207/ ; https://doi.org/10.1073/pnas.1101920108 | `drives.craving` = wanting; `drives.satisfaction` = liking. Craving amplifies body I; liking does not. |
| Desire → arousal → plateau stages | Abstracted as stage **parameters** (not clinical copy of Masters & Johnson text) | Stage ids only: `idle → desire → arousal → plateau → resolution` | `drives.stage`, `drives.stageT` |
| Pair-bond / care abstracts | Literature-inspired **abstract** drives only — no real-world dose/drug instructions | Sagarin et al. 2009 cortisol + closeness after consensual SM: https://pubmed.ncbi.nlm.nih.gov/18563549/ | `drives.bonding`, `drives.soothing`, `drives.seeking` feed `relate()` / spiral |
| Consensual BDSM absorption / “subspace” cousin | Ambler et al. 2017 role-specific ASC (top≈flow, bottom≈autotelic absorption); Wuyts et al. 2020 cortisol + endocannabinoids in submissives; Biology of BDSM review | https://www.researchgate.net/publication/308575318_Consensual_BDSM_Facilitates_Role-Specific_Altered_States_of_Consciousness_A_Preliminary_Study ; https://doi.org/10.1016/j.jsxm.2020.01.001 (Wuyts 2020 J Sex Med); https://doi.org/10.1016/j.jsxm.2021.11.002 | Consented `drives.headspace` + `drives.absorption`. Raises craving/exploration weights. **Not** therapy/hypnosis. Stop clears. |
| Flow | Csikszentmihalyi flow / autotelic absorption | https://doi.org/10.1093/oxfordhb/9780190666453.013.10 ; scoping https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.815665/full | Non-clinical cousin of spaced feeling → same `headspace`/`absorption` meters |
| Interoception | A. D. Craig 2002 *Nat Rev Neurosci* | https://doi.org/10.1038/nrn894 ; https://pubmed.ncbi.nlm.nih.gov/12154366/ | Body S/heat/heart/breath/stretch/jiggle → mind weights; mind plan/mood → body I |
| Skin strain (tissue) | Ni Annaidh et al. JMBBM 2012; Jacquemoud et al. J Biomech 2007 | Prior t29 cites — mean failure strain ~54±17%; dynamic forehead ~24–75% | Tissue stretch limits / tear 2.5 (Funnel) |

**Never invented citations.** If a paper was not opened this turn, it is not listed as “fetched.”

## His repos actually read (NOT BioMechania)

Skipped entirely: `https://github.com/mhvnsnt/BioMechania`.

Used / skimmed under `/tmp/jay-physics/Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-/` + Physics-sandbox:

| File | Numbers / hooks landed |
| --- | --- |
| `src/hooks/useAutonomicSystem.ts` | saturation lerp up `delta*0.5` / down `delta*0.05`; heat `37 + sat*1.5 + strain*1`; breath `12 + sat*30 + pain*15` /min; amp `0.3 + sat*0.2`; HR `60 + sat*100 + pain*40` |
| `src/store/hypothalamicController.ts` | `hormonalCyclePhase` 0–1; resolution / muscular / ocular reset events |
| `src/utils/neurologicalRouter.ts` | nerve-queue latency `(Distance/Speed)*1000` ms |
| `src/services/AutonomicFACSController.ts` | strain overload twitch; arousalOverload `pleasure > 0.8` jaw/eye/tongue FACS |
| `src/components/BiologicalControllers.tsx` | respFreq `1 + (heat-37)*2 + strain*3`; respAmp `0.05 + strain*0.1`; postureSlouch `strain*0.15`; skin gloss from hypothalamic arousal |
| `src/utils/fleshShader.ts` | uniforms: skinFlush, pallor, glossRoughness, hydration, goosebumps, cyanosis, perspiration, systemSaturation, bpm, bulgeCenters[3], ripples |
| SoftFunnel / physicsStore / useVolumetricBulge (t29) | stiffness 0.15, damp 0.85, plasticityLimit 0.5, tear 2.5, yield 0.05 |
| Physics-sandbox XPBDSolver / SimulationMesh | substeps 5, damp 0.01, compliance dist 0.001 bend 0.05 vol 0.001, maxParticles 350 |

## Code that landed the numbers

| Module | Role |
| --- | --- |
| `lab/lab-drive-loop.js` | Dual-control, wanting/liking, stages, headspace/absorption, seduction, interoception APIs |
| `lab/lab-body-loop.js` | LIFE S/heat/heart/breath/jiggle; calls `mindInfluencesBodyInput` then `bodyInfluencesMind`; Stop → `clearHeadspace` |
| `lab/lab-tissue-lattice.js` | XPBD + Funnel stretch/viscosity/bulge (t29) |
| `lab/lab-menus-v6-world.js` | `ensureLife` drives; `pickReaction` weight mods; `interactWith` `noteEncounter` → mind memory; `adultStop` clears headspace; `drivesFor` / `driveChipsFor` |
| `lab/lab-living-mind.js` | memory/reflect/plan/spiral (unchanged API; receives observe() from drive note) |

### Key game numbers (defaults)

- excitation 45, inhibition 40, craving 10, satisfaction 30, seeking 35, bonding 40, soothing 25, headspace 0, absorption 0, seduction 0
- Headspace rise only if `adult.consentOn && !stopped && intensity > 25`
- Mind→body gain: `clamp(0.55 + exc*0.55 − inh*0.45 + head*0.25, 0.15, 1.6) * (1 + craving/200)`
- Stop: intensity 0, consent off, headspace 0, absorption 0, craving *= 0.6

## Player-facing

Live body + small mood/drive chips (`S`, `jiggle`, `want`, `like`, `space`, `bond`, `seduce`, `stage`). No essay HUD. No graphic dumps.

## Tests

`lab/menus-v6.test.mjs`: body S raises craving/excitation; high craving amplifies I; Stop clears intensity + headspace + absorption.

## Gaps / owed

- Full AutonomicFACS bone morph + fleshShader GLSL not ported to Three.js runtime (uniforms documented; chip path only).
- Base character blend textures still MASTER-OWED.
- Kiriko / Pond / Chunli alive MP4s may still be rendering.
- Qhala authored clip remains weak vs UAL Idle; prefer `Idle_Loop__retarget_ual` for portraits.
- No Cloudflare production `--branch main`; preview only when secrets present.
