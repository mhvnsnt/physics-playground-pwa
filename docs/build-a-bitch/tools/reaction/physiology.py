"""Physiological parameter tables for the involuntary-reaction pipeline.

Every value here comes from the project's physiology research report
(``docs/build-a-bitch/research/`` annex + deep-research run
``involuntary-arousal-physiology-20261109-0453``), which itself cites the
primary literature. Each constant carries its source and an evidence
grade. Values the literature does NOT support are excluded on purpose
and listed in :data:`EXCLUDED_CLAIMS` so nobody re-adds them as fact.

DESIGN RULE (non-negotiable, from the same report): in women, genital /
physical arousal signs correlate only weakly with felt arousal
(meta-analytic concordance r ~= 0.26, Chivers et al.). These parameters
model PHYSIOLOGY ONLY. Nothing in this package may be read, in-fiction
or in code, as a character's desire or consent.
"""

# ---------------------------------------------------------------- phases
# Masters & Johnson response cycle (1966), with Kaplan/Basson critiques
# noted in the report. The pipeline drives everything off a scalar
# arousal trajectory a(t) in [0, 1] plus discrete orgasm events; phases
# are reporting labels for ranges of that trajectory.
PHASES = ("excitement", "plateau", "orgasm", "resolution")

# ------------------------------------------------------- cardiovascular
# Report section 4 / phase matrix (Meston et al., Women's Orgasm table;
# M&J 1966): HR plateau 100-160 bpm, orgasm 110-180 bpm; resolution
# falls rapidly (Littler et al. continuous recordings: to/below baseline
# within 20-120 s; small n, flagged in the report).
HR_REST_BPM = (55.0, 75.0)          # typical resting range, per character
HR_PLATEAU_BPM = (100.0, 160.0)     # [Solid]
HR_ORGASM_BPM = (110.0, 180.0)      # [Solid]
BP_SYSTOLIC_RISE_ORGASM_MMHG = (30.0, 80.0)    # women, at orgasm [Solid]
BP_DIASTOLIC_RISE_ORGASM_MMHG = (20.0, 40.0)   # women, at orgasm [Solid]
HR_RESOLUTION_TAU_S = 25.0          # fast fall; ~2 min to baseline [Thin]

# ------------------------------------------------------------ breathing
# Report section 4: respiration > 40/min at orgasm (hyperventilation).
RESP_REST_PER_MIN = (12.0, 16.0)
RESP_ORGASM_MIN_PER_MIN = 40.0      # peak exceeds this [Solid]

# ----------------------------------------------------------------- eyes
# Pupil: ~+20% diameter to erotic stimuli (Hess & Polt 1960, via Laeng,
# Sirois & Gredebäck 2012 review: "approximated the maximal dilation
# (~20%) that can be elicited by psychologically relevant stimuli").
# [Moderate] The pipeline caps physiology-preset dilation at +20%.
PUPIL_AROUSAL_DILATION_FRAC = 0.20
# EXCLUDED: "~x2 pupil diameter at orgasm" traces to a single small
# selected-sample study (Whipple et al. 1992, imagery orgasm) via
# secondary summaries. Not used as a norm anywhere in this package.

# Blink: rate FALLS (inhibition) during erotic viewing, reflecting
# attentional allocation (Maffei & Angrilli 2019, Physiol Behav;
# total rate during erotic clips correlated r < -0.40 with interest).
# No blink data exist at orgasm itself; FACS evidence says the eyes are
# mostly closed then. [Moderate]
BLINK_REST_PER_MIN = (15.0, 20.0)
BLINK_INHIBITION_MAX = 0.55         # rate multiplier at high arousal

# Orgasm face, FACS-coded from 100 volunteers' self-recorded videos
# (Fernández-Dols, Carrera & Crivelli 2011, J Nonverbal Behav):
# prevalent AUs at climax = AU42 (slit eyes), AU43 (eyes closed),
# AU4 (brow lowering), AU26 (jaw drop) -- a pain/effort-like face,
# NOT the wide-eyed "O" of mental representations (Chen et al. 2018,
# PNAS, which measured representations, not actual orgasm faces).
ORGASM_FACE_AU = {
    "AU42_slit_eyes": 0.65,         # lid aperture target -> slit
    "AU43_eyes_closed": 1.00,       # dominant at peak
    "AU4_brow_lower": 0.70,
    "AU26_jaw_drop": 0.55,
}                                   # [Moderate]

# Saccade main sequence (Bahill, Clark & Stark 1975): the standard
# amplitude/duration/peak-velocity relations used by oculomotor
# engineering models. Duration(ms) ~= 21 + 2.2 * amplitude(deg);
# peak velocity saturates ~500-600 deg/s for large saccades.
SACCADE_DURATION_MS_INTERCEPT = 21.0
SACCADE_DURATION_MS_PER_DEG = 2.2
SACCADE_PEAK_VEL_SAT_DEG_S = 550.0
MICROSACCADE_RATE_HZ = (1.0, 2.0)   # fixational, rest

# ----------------------------------------------------------------- skin
# Sex flush (vasocongestion): prevalence ~50-75% of women, inconsistent
# within the same woman, more likely in warm conditions (M&J 1966 via
# Meston et al.). Female spread order: epigastrium / under breasts ->
# breasts + torso -> neck + face -> hands, back, buttocks, thighs,
# soles. Fades ~5 min after orgasm. Sweat film in ~33% post-orgasm.
FLUSH_PREVALENCE_WOMEN = (0.50, 0.75)   # per-character trait coin flip
FLUSH_SPREAD_ORDER = ("epigastrium", "torso", "neck", "face", "extremities")
FLUSH_FADE_TAU_S = 300.0
SWEAT_FILM_PREVALENCE = 0.33

# -------------------------------------------------------------- muscles
# Orgasmic contractions: ~0.8 s intervals at onset; first 3-6 strong,
# later intervals lengthen and strength fades; total 3-15 (M&J 1966;
# Bohlen et al. 1982 typologies: regular trains are the onset pattern,
# a perfectly regular full-length train is wrong). [Solid for onset]
CONTRACTION_INTERVAL_S = 0.8
CONTRACTION_COUNT_RANGE = (3, 15)
CONTRACTION_STRONG_FIRST = (3, 6)
CONTRACTION_INTERVAL_GROWTH = 1.15  # per-interval lengthening after the strong set
ORGASM_DURATION_MEAN_S = 20.0       # measured mean, wide variance

# ---------------------------------------------------------- neurochem
# Timeline model (report section 8). Plasma-measured patterns are
# [Solid for pattern]; central dopamine/serotonin roles are inferred
# from pharmacology/imaging and are modelled qualitatively only --
# NO plasma dopamine curve is fabricated anywhere in this package.
NEUROCHEM = {
    # Rises progressively through arousal, PEAKS AT ORGASM
    # (Carmichael et al. 1987); still above baseline ~5 min after.
    "oxytocin": {"peak": "orgasm", "decay_min_min": 5.0},
    # Orgasm-DEPENDENT: no rise from arousal without orgasm; rise
    # immediately post-orgasm, STILL ELEVATED AT 60 MIN (Exton et al.
    # 1999). Modelled as the post-orgasm satiation/drowsiness gain.
    "prolactin": {"requires_orgasm": True, "elevated_min_min": 60.0},
    # Elevated BY ORGASM, not by arousal alone (Exton 2000: film
    # arousal without orgasm left adrenaline unchanged). Drives the
    # peak tremor/tension term -- and only when an orgasm occurred.
    "adrenaline": {"requires_orgasm": True},
    # Central only; facilitatory (Meston & Frohlich 2000). Qualitative.
    "dopamine_central": {"plasma_curve": None},
    # Central, predominantly inhibitory; SSRI anorgasmia is the
    # clinical proof-of-mechanism. Post-orgasm contributor to
    # satiation. Qualitative only.
    "serotonin_central": {"plasma_curve": None},
}

EXCLUDED_CLAIMS = {
    # Exton et al. 1999 measured plasma beta-endorphin; the popular
    # "endorphin flood at orgasm" is not supported by that data.
    "endorphin_flood": "unsupported (Exton et al. 1999) -- no endorphin term is modelled",
    # No clinical or survey prevalence study exists for eyes rolling
    # back during orgasm. It is an anime/ahegao stylisation. The
    # pipeline implements it ONLY in the opt-in stylistic preset,
    # labelled as stylisation, never as physiology.
    "eye_rolling": "no clinical evidence base -- stylistic device only",
    # Reflex tearing at orgasm: no evidence found in the report.
    "reflex_tearing": "no evidence -- not modelled",
    # Chen et al. 2018 measured mental REPRESENTATIONS of orgasm
    # faces (wide eyes + open mouth in Western raters), not faces
    # during orgasm. The measured face is AU42/43 + AU4 + AU26.
    "wide_eyed_o_face": "representation study, not physiology -- not the default face",
}

# Lubrication onset 10-30 s after stimulus (context parameter for the
# wider biology system; no channel in this package consumes it).
LUBRICATION_ONSET_S = (10.0, 30.0)

# Concordance guard, restated for implementers:
# genital/subjective arousal concordance in women r ~= 0.26
# (Chivers et al. meta-analysis). Physical-sign channels produced by
# this pipeline must never be wired to desire/consent semantics.
AROUSAL_CONCORDANCE_R_WOMEN = 0.26
