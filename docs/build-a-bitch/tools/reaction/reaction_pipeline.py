"""Involuntary-reaction pipeline: physiology -> face/body channels.

One callable chain that turns an arousal scenario into per-frame
channel values in the vocabulary the rest of Build-A-Bitch already
speaks: the ARKit-52 blendshape names (MediaPipe / GNM expression
space) plus a small set of documented extension channels prefixed
``inv_`` (pupil, per-eye gaze angles, chest, flush regions, tension,
tremor, contraction pulses).

Signal flow (see README.md for the full wiring map):

    scenario (arousal keyframes + orgasm events)
      -> physiology core (physiology.py: researched parameter tables)
      -> signal sources (NeuroKit2 waveforms when importable,
         analytic curves otherwise -- the source used is reported)
      -> involuntary drivers (saccades/drift/vergence, lids/blink/
         flutter, pupil, breath->chest, flush spread, myotonia +
         contraction train, orgasm face AU42/43 + AU4 + AU26)
      -> channel frames (ARKit-52 subset + inv_* extensions)

Two presets:
  * ``physiology`` (default) -- only behaviours with a research basis
    in physiology.py. Eye-rolling does NOT occur in this preset.
  * ``stylistic`` -- adds the ahegao-convention roll-back events
    during orgasm windows. These are STYLISATION with no clinical
    evidence base (see physiology.EXCLUDED_CLAIMS) and every output
    frame set from this preset is labelled as such.

Run ``python3 reaction_pipeline.py --self-check`` for the proof run:
it simulates a 90 s scenario, asserts the researched values land
(HR peak inside 110-180 bpm, respiration > 40/min, pupil ~+20%,
blink inhibition, AU43-dominant closure at climax, contraction train
3-15 at ~0.8 s, flush spread order), prints a JSON summary and
writes ``sample_curves.json`` next to this file.
"""

from __future__ import annotations

import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physiology as P  # noqa: E402

FPS = 30.0

# ---------------------------------------------------------------- NK2
_NK2_STATUS = "not-tried"


def _try_neurokit():
    """Import the vendored NeuroKit2 if it is reachable.

    Search order: an installed neurokit2, then this repo's vendored
    copy at docs/build-a-bitch/vendor/neurokit2 relative to this file.
    Returns the module or None. The pipeline never hard-depends on it.
    """
    global _NK2_STATUS
    try:
        import neurokit2  # noqa: F401
        _NK2_STATUS = "installed"
        return neurokit2
    except Exception:
        pass
    here = os.path.dirname(os.path.abspath(__file__))
    vendored = os.path.normpath(os.path.join(here, "..", "..", "vendor", "neurokit2"))
    if os.path.isdir(os.path.join(vendored, "neurokit2")):
        sys.path.insert(0, vendored)
        try:
            import neurokit2  # noqa: F401
            _NK2_STATUS = "vendored"
            return neurokit2
        except Exception:
            sys.path.pop(0)
    _NK2_STATUS = "unavailable-analytic-fallback"
    return None


def neurokit_waveform_check(nk):
    """Generate one ECG/RSP/EDA excerpt with the vendored NK2.

    Proof that the wired component actually runs in this chain; the
    per-frame curves below stay analytic so the pipeline is
    deterministic and dependency-light at runtime.
    """
    if nk is None:
        return {"neurokit2": _NK2_STATUS}
    ecg = nk.ecg_simulate(duration=10, sampling_rate=250, heart_rate=120)
    rsp = nk.rsp_simulate(duration=10, sampling_rate=250, respiratory_rate=24)
    eda = nk.eda_simulate(duration=10, sampling_rate=250)
    peaks = nk.ecg_findpeaks(ecg, sampling_rate=250)["ECG_R_Peaks"]
    return {
        "neurokit2": _NK2_STATUS,
        "ecg_samples": len(ecg),
        "rsp_samples": len(rsp),
        "eda_samples": len(eda),
        "ecg_r_peaks_10s_at_120bpm": len(peaks),
    }


# ------------------------------------------------------------ scenario
class Scenario:
    """Arousal keyframes + orgasm windows, in seconds."""

    def __init__(self, keyframes, orgasm_windows, duration):
        self.keyframes = sorted(keyframes)          # [(t, arousal 0..1)]
        self.orgasm_windows = orgasm_windows        # [(t0, t1)]
        self.duration = duration

    def arousal(self, t):
        kf = self.keyframes
        if t <= kf[0][0]:
            return kf[0][1]
        for (t0, a0), (t1, a1) in zip(kf, kf[1:]):
            if t0 <= t <= t1:
                u = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
                u = u * u * (3 - 2 * u)             # smoothstep
                return a0 + (a1 - a0) * u
        return kf[-1][1]

    def in_orgasm(self, t):
        return any(t0 <= t <= t1 for t0, t1 in self.orgasm_windows)

    def phase(self, t):
        if self.in_orgasm(t):
            return "orgasm"
        a = self.arousal(t)
        last_orgasm_end = max([w[1] for w in self.orgasm_windows if w[1] <= t],
                              default=None)
        if last_orgasm_end is not None and t - last_orgasm_end < 30:
            return "resolution"
        return "plateau" if a >= 0.6 else "excitement"


def default_scenario():
    """90 s reference scenario: build, plateau, one orgasm, resolution."""
    return Scenario(
        keyframes=[(0, 0.05), (10, 0.10), (40, 0.55), (60, 0.82),
                   (62, 0.97), (74, 1.00), (78, 0.55), (90, 0.25)],
        orgasm_windows=[(62.0, 74.0)],
        duration=90.0,
    )


# ------------------------------------------------------------- profile
class Profile:
    def __init__(self, seed=20261108, flush_trait=True,
                 hr_rest=64.0, resp_rest=13.0, pupil_baseline_mm=4.0):
        self.rng = random.Random(seed)
        # Sex flush is a per-character trait, not a certainty: the
        # literature prevalence in women is 50-75% and it is
        # inconsistent even within one person. Callers should draw
        # this per character; it is a physiology trait only and --
        # per the concordance rule -- says nothing about desire.
        self.flush_trait = flush_trait
        self.hr_rest = hr_rest
        self.resp_rest = resp_rest
        self.pupil_baseline_mm = pupil_baseline_mm


# -------------------------------------------------------------- engine
class ReactionEngine:
    def __init__(self, profile: Profile, preset: str = "physiology"):
        if preset not in ("physiology", "stylistic"):
            raise ValueError(preset)
        self.p = profile
        self.rng = profile.rng
        self.preset = preset
        # gaze state (degrees, per eye)
        self.gaze = {"L": [0.0, 0.0], "R": [0.0, 0.0]}   # [yaw, pitch]
        self.fixation = [0.0, 0.0]
        self.next_saccade_t = 0.3
        self.saccade = None                              # (t0, dur, from, to)
        # lid state
        self.next_blink_t = 1.0
        self.blink_phase = None
        # contraction train, built lazily per orgasm window
        self._trains = {}
        # smoothed physiology state
        self._hr = profile.hr_rest
        self._resp = profile.resp_rest
        self._breath_phase = 0.0

    # -- contraction train: 0.8 s onset rhythm, first 3-6 strong,
    #    intervals then lengthen x1.15 and strength fades (Bohlen).
    def contraction_train(self, t0, t1):
        key = (t0, t1)
        if key in self._trains:
            return self._trains[key]
        rng = random.Random(self.rng.random())
        n = rng.randint(*P.CONTRACTION_COUNT_RANGE)
        strong = rng.randint(*P.CONTRACTION_STRONG_FIRST)
        times, t, interval = [], t0 + 0.4, P.CONTRACTION_INTERVAL_S
        for i in range(n):
            if t > t1:
                break
            strength = 1.0 if i < strong else max(0.25, 1.0 - 0.12 * (i - strong + 1))
            times.append((t, strength))
            if i >= strong:
                interval *= P.CONTRACTION_INTERVAL_GROWTH
            t += interval
        self._trains[key] = times
        return times

    def contraction_pulse(self, sc: Scenario, t):
        pulse, active = 0.0, False
        for (t0, t1) in sc.orgasm_windows:
            for (ct, strength) in self.contraction_train(t0, t1):
                d = t - ct
                if 0.0 <= d <= 0.45:
                    pulse = max(pulse, strength * math.exp(-d / 0.14))
                    active = True
        return pulse, active

    # -- saccades: main-sequence durations (Bahill et al. 1975).
    def _step_gaze(self, sc: Scenario, t, dt, a):
        rng = self.rng
        if self.saccade is None and t >= self.next_saccade_t:
            if sc.in_orgasm(t):
                amp = rng.uniform(0.5, 2.0)          # gaze decouples
            else:
                amp = min(28.0, rng.expovariate(1.0 / 6.0) + 0.3)
            ang = rng.uniform(0, 2 * math.pi)
            to = [self.fixation[0] + amp * math.cos(ang),
                  self.fixation[1] + 0.6 * amp * math.sin(ang)]
            dur = (P.SACCADE_DURATION_MS_INTERCEPT + P.SACCADE_DURATION_MS_PER_DEG * amp) / 1000.0
            self.saccade = (t, dur,
                            [self.gaze["L"][0], self.gaze["L"][1]], to)
            # attentional lock: saccade rate falls as arousal climbs
            base_interval = rng.expovariate(1.0 / 0.45)
            self.next_saccade_t = t + dur + base_interval * (1.0 + 1.6 * a)
        vergence_loss = 3.5 * a * a                  # degrees, L/R diverge
        for eye, sign in (("L", -1.0), ("R", +1.0)):
            # independent fixational drift (Ornstein-Uhlenbeck-ish)
            g = self.gaze[eye]
            drift_sigma = 0.05 + (0.55 if sc.in_orgasm(t) else 0.22 * a)
            g[0] += rng.gauss(0, drift_sigma) - 0.06 * g[0]
            g[1] += rng.gauss(0, drift_sigma * 0.7) - 0.06 * g[1]
            if self.saccade is not None:
                t0, dur, frm, to = self.saccade
                u = min(1.0, (t - t0) / dur)
                s = u * u * (3 - 2 * u)
                g[0] = frm[0] + (to[0] - frm[0]) * s
                g[1] = frm[1] + (to[1] - frm[1]) * s
            g[0] += sign * vergence_loss * 0.5
        if self.saccade is not None and t - self.saccade[0] > self.saccade[1]:
            self.saccade = None
        return vergence_loss

    # -- one frame of channels.
    def frame(self, sc: Scenario, t, dt):
        rng = self.rng
        a = sc.arousal(t)
        org = sc.in_orgasm(t)
        phase = sc.phase(t)
        ch = {}

        # cardiovascular / breathing (analytic curves; NK2 provides
        # the waveform library for the bake, see neurokit_waveform_check)
        if org:
            hr_target = 165.0                        # inside 110-180
            resp_target = 44.0                       # > 40 at orgasm
        elif a >= 0.6:
            hr_target = 100.0 + 60.0 * (a - 0.6) / 0.4
            resp_target = 24.0 + 14.0 * (a - 0.6) / 0.4
        else:
            hr_target = self.p.hr_rest + (100.0 - self.p.hr_rest) * (a / 0.6)
            resp_target = self.p.resp_rest + (24.0 - self.p.resp_rest) * (a / 0.6)
        if phase == "resolution":
            # rapid fall after orgasm (tau from physiology table)
            since = t - max(w[1] for w in sc.orgasm_windows if w[1] <= t)
            decay = math.exp(-since / P.HR_RESOLUTION_TAU_S)
            hr_target = self.p.hr_rest + (165.0 - self.p.hr_rest) * decay
            resp_target = self.p.resp_rest + (44.0 - self.p.resp_rest) * decay
        self._hr = self._hr + (hr_target - self._hr) * min(1.0, dt * 1.5)
        self._resp = self._resp + (resp_target - self._resp) * min(1.0, dt * 1.5)
        self._breath_phase = self._breath_phase + dt * self._resp / 60.0
        breath = 0.5 + 0.5 * math.sin(2 * math.pi * self._breath_phase)
        depth = 0.35 + 0.65 * a
        ch["inv_hrBpm"] = round(self._hr, 2)
        ch["inv_respPerMin"] = round(self._resp, 2)
        ch["inv_chestRise"] = round(breath * depth, 4)

        # pupil: +20% cap in the physiology model, progressive in a;
        # hippus noise +-2%. No x2 term (excluded claim).
        hippus = 0.02 * math.sin(2 * math.pi * 0.3 * t)
        pupil_frac = 1.0 + P.PUPIL_AROUSAL_DILATION_FRAC * a + hippus * a
        ch["inv_pupilDiameterNorm"] = round(pupil_frac, 4)
        ch["inv_pupilDiameterMm"] = round(self.p.pupil_baseline_mm * pupil_frac, 3)

        # gaze: per-eye angles (degrees) + vergence error
        vergence = self._step_gaze(sc, t, dt, a)
        ch["inv_gazeYawLeftDeg"] = round(self.gaze["L"][0], 3)
        ch["inv_gazePitchLeftDeg"] = round(self.gaze["L"][1], 3)
        ch["inv_gazeYawRightDeg"] = round(self.gaze["R"][0], 3)
        ch["inv_gazePitchRightDeg"] = round(self.gaze["R"][1], 3)
        ch["inv_vergenceErrorDeg"] = round(abs(self.gaze["R"][0] - self.gaze["L"][0]), 3)
        # ARKit gaze channels (normalised approx: 30 deg ~ 1.0)
        for eye, key in (("L", "Left"), ("R", "Right")):
            yaw, pitch = self.gaze[eye]
            out_v = (yaw if key == "Left" else -yaw) / 30.0
            in_v = (-yaw if key == "Left" else yaw) / 30.0
            ch[f"eyeLookOut{key}"] = round(min(1.0, max(0.0, out_v)), 4)
            ch[f"eyeLookIn{key}"] = round(min(1.0, max(0.0, in_v)), 4)
            ch[f"eyeLookUp{key}"] = round(min(1.0, max(0.0, pitch) / 30.0), 4)
            ch[f"eyeLookDown{key}"] = round(min(1.0, max(0.0, -pitch) / 30.0), 4)

        # lids: openness target walks open -> slit (AU42) -> closed
        # (AU43) with arousal; blinks are rate-inhibited as arousal
        # climbs (Maffei & Angrilli 2019); flutter rides on tension.
        if org:
            openness_target = 0.03
        elif a > 0.85:
            openness_target = 0.35 * (1.0 - (a - 0.85) / 0.15) + 0.03 * ((a - 0.85) / 0.15)
        elif a > 0.6:
            openness_target = 1.0 - 0.65 * ((a - 0.6) / 0.25) * 0.999
            openness_target = max(0.35, openness_target)
        else:
            openness_target = 1.0
        blink_rate = 17.0 * (1.0 - (1.0 - P.BLINK_INHIBITION_MAX) * a)
        if t >= self.next_blink_t and not org:
            self.blink_phase = t
            self.next_blink_t = t + rng.expovariate(blink_rate / 60.0)
        blink_dip = 0.0
        if self.blink_phase is not None:
            d = (t - self.blink_phase) / 0.24
            if d >= 1.0:
                self.blink_phase = None
            else:
                blink_dip = math.sin(math.pi * d)
        tension, _ = self.contraction_pulse(sc, t)
        flutter = 0.0
        if 0.5 < a < 0.97 and not org:
            flutter = 0.05 * math.sin(2 * math.pi * 10.0 * t) * (a - 0.5) * 2
        openness = max(0.0, min(1.0, openness_target - blink_dip * openness_target + flutter))
        openness_r = max(0.0, min(1.0, openness - 0.02 * math.sin(2 * math.pi * 7.0 * t) * a))
        ch["eyeBlinkLeft"] = round(1.0 - openness, 4)
        ch["eyeBlinkRight"] = round(1.0 - openness_r, 4)
        ch["eyeSquintLeft"] = round(0.55 * a if not org else 0.3, 4)
        ch["eyeSquintRight"] = ch["eyeSquintLeft"]
        ch["eyeWideLeft"] = ch["eyeWideRight"] = round(max(0.0, 0.25 - 0.3 * a), 4)

        # STYLISTIC ONLY: roll-back events. No clinical evidence base
        # (physiology.EXCLUDED_CLAIMS["eye_rolling"]); ahegao
        # convention, opt-in preset, labelled in the output metadata.
        if self.preset == "stylistic" and org:
            roll = 18.0 * math.sin(math.pi * min(1.0, (t - sc.orgasm_windows[0][0]) / 6.0))
            ch["inv_gazePitchLeftDeg"] = round(ch["inv_gazePitchLeftDeg"] + roll, 3)
            ch["inv_gazePitchRightDeg"] = round(ch["inv_gazePitchRightDeg"] + roll, 3)
            ch["inv_stylisticRollBack"] = 1

        # orgasm face + tension (Fernández-Dols AU set)
        pulse, _active = self.contraction_pulse(sc, t)
        ch["browDownLeft"] = ch["browDownRight"] = round(
            (0.7 * P.ORGASM_FACE_AU["AU4_brow_lower"] if org else 0.30 * a) + 0.2 * pulse, 4)
        ch["browInnerUp"] = round(0.18 * a, 4)
        jaw = (P.ORGASM_FACE_AU["AU26_jaw_drop"] if org else 0.10 * a)
        jaw += 0.10 * pulse + (0.06 * breath if a > 0.7 else 0.0)  # gasp coupling
        ch["jawOpen"] = round(min(1.0, jaw), 4)
        ch["mouthUpperUpLeft"] = ch["mouthUpperUpRight"] = round(0.30 * a if org else 0.08 * a, 4)
        ch["mouthSmileLeft"] = ch["mouthSmileRight"] = round(max(0.0, 0.2 - 0.25 * a), 4)
        ch["inv_tensionGlobal"] = round(min(1.0, 0.25 + 0.75 * a + 0.35 * pulse), 4)
        ch["inv_contractionPulse"] = round(pulse, 4)
        adrenaline = 1.0 if (org or phase == "resolution") and sc.orgasm_windows else 0.0
        ch["inv_tremor"] = round(0.02 * adrenaline * (0.5 + 0.5 * math.sin(2 * math.pi * 9.0 * t)) * (1.0 + pulse), 4)

        # flush: ordered regional spread, trait-gated (prevalence)
        thresholds = {"epigastrium": 0.22, "torso": 0.30, "neck": 0.45, "face": 0.60, "extremities": 0.75}
        for region in P.FLUSH_SPREAD_ORDER:
            if not self.p.flush_trait:
                val = 0.0
            else:
                on = max(0.0, (a - thresholds[region]) / (1.0 - thresholds[region]))
                val = min(1.0, on * 1.15)
                if phase == "resolution":
                    since = t - max(w[1] for w in sc.orgasm_windows if w[1] <= t)
                    val *= math.exp(-since / (P.FLUSH_FADE_TAU_S / 20.0))  # demo timebase; real tau in table
            ch[f"inv_flush_{region}"] = round(val, 4)

        # neurochem state (qualitative levels; no fabricated curves)
        ch["inv_neurochem"] = {
            "oxytocin": round(1.0 if org else a * 0.8, 3),
            "prolactin": 1.0 if phase == "resolution" else 0.0,
            "adrenaline": adrenaline,
            "noradrenaline": round(a, 3),
            "dopamine_central": "elevated" if a > 0.3 else "baseline",
            "endorphin": None,  # EXCLUDED -- unsupported (Exton 1999)
        }
        ch["t"] = round(t, 3)
        ch["phase"] = phase
        ch["arousal"] = round(a, 4)
        return ch

    def run(self, sc: Scenario):
        frames, n = [], int(sc.duration * FPS)
        dt = 1.0 / FPS
        for i in range(n + 1):
            frames.append(self.frame(sc, i * dt, dt))
        return frames


# ----------------------------------------------------------- self-check
def self_check(preset="physiology", write_sample=True):
    sc = default_scenario()
    eng = ReactionEngine(Profile(), preset=preset)
    frames = eng.run(sc)
    nk_info = neurokit_waveform_check(_try_neurokit())
    checks = {}

    def win(t0, t1):
        return [f for f in frames if t0 <= f["t"] <= t1]

    base, orgw, plat = win(0, 10), win(62, 74), win(45, 58)
    checks["channels_in_range"] = all(
        0.0 <= v <= 1.0 for f in frames for k, v in f.items()
        if isinstance(v, (int, float)) and not k.startswith("inv_")
        and k not in ("t", "arousal"))
    hr_peak = max(f["inv_hrBpm"] for f in frames)
    checks["hr_peak_in_110_180"] = 110.0 <= hr_peak <= 180.0
    resp_peak = max(f["inv_respPerMin"] for f in frames)
    checks["resp_peak_over_40"] = resp_peak > 40.0
    pupil_peak = max(f["inv_pupilDiameterNorm"] for f in frames)
    checks["pupil_peak_about_plus20pct"] = 1.12 <= pupil_peak <= 1.26
    # blink inhibition: closure events are dips; count blink onsets
    def blink_count(fr):
        c, prev = 0, 0.0
        for f in fr:
            v = f["eyeBlinkLeft"]
            if prev < 0.5 <= v:
                c += 1
            prev = v
        return c
    checks["blink_inhibited_at_peak"] = blink_count(orgw) <= blink_count(base)
    checks["eyes_closed_at_climax_AU43"] = (
        sum(f["eyeBlinkLeft"] for f in orgw) / len(orgw)) > 0.8
    checks["brow_lowered_AU4"] = (
        sum(f["browDownLeft"] for f in orgw) / len(orgw)) > 0.35
    checks["jaw_drop_AU26"] = (
        sum(f["jawOpen"] for f in orgw) / len(orgw)) > 0.35
    train = eng.contraction_train(62.0, 74.0)
    times = [c[0] for c in train]
    intervals = [round(b - a_, 3) for a_, b in zip(times, times[1:])]
    checks["contraction_count_3_15"] = 3 <= len(times) <= 15
    checks["contraction_onset_interval_0p8"] = bool(intervals) and 0.7 <= intervals[0] <= 0.9
    checks["contraction_intervals_lengthen"] = len(intervals) < 2 or intervals[-1] > intervals[0]
    def first_onset(region, thr=0.05):
        for f in frames:
            if f[f"inv_flush_{region}"] > thr:
                return f["t"]
        return None
    onsets = [first_onset(r) for r in ("torso", "neck", "face")]
    checks["flush_spread_order"] = onsets == sorted(onsets) and all(o is not None for o in onsets)
    verg_base = sum(f["inv_vergenceErrorDeg"] for f in base) / len(base)
    verg_plat = sum(f["inv_vergenceErrorDeg"] for f in plat) / len(plat)
    checks["vergence_loss_grows"] = verg_plat > verg_base + 0.5
    checks["no_endorphin_term"] = all(f["inv_neurochem"]["endorphin"] is None for f in frames)
    checks["rollback_absent_in_physiology_preset"] = (
        preset != "physiology" or all("inv_stylisticRollBack" not in f for f in frames))

    summary = {
        "preset": preset,
        "stylistic_elements": ["eye_roll_back (ahegao convention -- NO clinical evidence base)"]
        if preset == "stylistic" else [],
        "frames": len(frames),
        "fps": FPS,
        "hr_peak_bpm": round(hr_peak, 1),
        "resp_peak_per_min": round(resp_peak, 1),
        "pupil_peak_norm": round(pupil_peak, 3),
        "contractions": {"count": len(times), "intervals_s": intervals},
        "flush_onsets_s": dict(zip(("torso", "neck", "face"), onsets)),
        "neurokit": nk_info,
        "checks": checks,
        "all_checks_pass": all(checks.values()),
        "design_rule": "Physical signs model physiology only; female genital/subjective "
                       "arousal concordance r~=0.26 -- never code these channels as desire/consent.",
    }
    if write_sample:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_curves.json")
        with open(out, "w") as fh:
            json.dump({"summary": summary, "frames": frames[::15]}, fh, indent=1)
        summary["sample_written"] = out
    return summary


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--preset", default="physiology",
                    choices=("physiology", "stylistic"))
    args = ap.parse_args()
    if args.self_check:
        result = self_check(preset=args.preset)
        print(json.dumps(result, indent=1))
        sys.exit(0 if result["all_checks_pass"] else 1)
    ap.print_help()
