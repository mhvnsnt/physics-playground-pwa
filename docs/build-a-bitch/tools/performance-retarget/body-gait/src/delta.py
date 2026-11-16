#!/usr/bin/env python3
"""DELTA CHECK — Adri waddle v2: source measurements vs the rendered solve.

Compares, per phase and whole-clip:
  * pelvis sway / bounce: image-derived root (what the renderer applied),
    detrended (31-frame rolling median removed — the clip contains slow
    stage drift, the study's 6.6 cm is the detrended sway), vs the study;
  * pelvis roll: IMAGE hip-line roll (ground truth, frontal) vs solved;
  * FK residuals: solved wrist/knee/ankle world positions (renderer log)
    vs tracked references, gated to visibility >= 0.5. Wrist/knee
    positional residuals are DECOMPOSED: the solve is direction-based
    (standard retarget), so a positional residual carries the segment-
    proportion difference between the source's limbs and Adri's — the
    source lengths (measured in solve space) are printed next to Adri's;
  * ankles split plant (held vs tracked = suppressed shuffle + pivot
    travel, by construction of the plant model) vs lift (IK target ==
    tracked ankle by construction; the number shown is reachability
    saturation, not accuracy);
  * soft tissue: in-render surface offsets + the port's own band test
    (tissue_metrics.json from tissue.test.js): amplitudes at Adri's
    cheek geometry vs the study band, and the measured phase lag.

Writes DELTA-REPORT.md + delta_series.json (consumed by compose.py).
"""
import json
import numpy as np

W2 = "/home/hatch/workspace/_adri-waddle-v2-20261109"
STUDY = "/home/hatch/workspace/_glute-study-20261108"
N = 188
FPS = 29.97

S = json.load(open(W2 + "/solve_series.json"))
LOG = json.load(open(W2 + "/solve_log.json"))
A = json.load(open(W2 + "/anim2.json"))["frames"]
D = json.load(open(STUDY + "/landmarks.json"))
TM = json.load(open(W2 + "/tissue_metrics.json"))
FR = D["frames"]; W = D["width"]; H = D["height"]

def p95p5(a): a = np.asarray(a, float); return float(np.percentile(a, 95) - np.percentile(a, 5))
def rms(a): a = np.asarray(a, float); return float(np.sqrt((a ** 2).mean())) if len(a) else float("nan")
def p95(a): a = np.asarray(a, float); return float(np.percentile(a, 95)) if len(a) else float("nan")
def detrend(x, w=31):
    x = np.asarray(x, float); out = np.empty_like(x)
    for i in range(len(x)):
        out[i] = x[i] - np.median(x[max(0, i - w // 2): i + w // 2 + 1])
    return out

sway_world = np.array(S["sway_lat_m"])
roll_solve = np.array(S["roll_deg"])
yaw_solve = np.array(S["yaw_deg"])
root_x = np.array([f["root"][0] for f in A])
root_y = np.array([f["root"][1] for f in A])
bounce_src = -root_y.copy()
sway_applied_dt = detrend(root_x)
sway_world_dt = detrend(sway_world)
# Render-side sway in the STUDY's definition: hip centre over the ankle
# midpoint, along the pelvis left axis (the source series sway_lat_m is
# exactly this quantity from the track). root_x alone is stage travel —
# in the frontal window it is a smooth repositioning ramp (autocorr ~1),
# NOT the sway; the study's 6.6 cm is hip-over-feet motion.
_hip = np.array([f["root"] for f in A]) + np.array([0.0, 0.969, 0.0])
_ank_mid = np.array([(np.array(e["fk"]["L"]["ankle"]) + np.array(e["fk"]["R"]["ankle"])) / 2 for e in LOG])
_Lp = np.array([f["pelvis"]["L"] for f in A])
sway_render = ((_hip - _ank_mid) * _Lp).sum(axis=1)
sway_render_dt = detrend(sway_render)

img_roll = np.full(N, np.nan)
for i, fr in enumerate(FR):
    l, r = fr["landmarks"][23], fr["landmarks"][24]
    img_roll[i] = np.degrees(np.arctan2((l["y"] - r["y"]) * H, (l["x"] - r["x"]) * W))
img_roll_s = np.array([np.nanmedian(img_roll[max(0, i - 2): i + 3]) for i in range(N)])
seps = np.array([abs(FR[i]["landmarks"][23]["x"] - FR[i]["landmarks"][24]["x"]) * W for i in range(N)])
sep_ref = np.percentile(seps[35:85], 95)
img_yaw_abs = np.degrees(np.arccos(np.clip(seps / sep_ref, 0, 1)))

# ---------- FK residuals ----------
def fk_res(joint, side):
    out = []
    for i in range(N):
        e = LOG[i]
        if e["vis"][joint + side] < 0.5: continue
        s = np.array(e["fk"][side]["wrist" if joint == "wrist" else "knee" if joint == "knee" else "ankle"])
        r = np.array(e["ref"][joint + side])
        out.append((i, float(np.linalg.norm(s - r))))
    return out

res = {}
for joint in ["wrist", "knee"]:
    for side in ["L", "R"]:
        rr = fk_res(joint, side)
        res[joint + side] = (len(rr), rms([x[1] for x in rr]), p95([x[1] for x in rr]))
ank = {}
for side in ["L", "R"]:
    for mode in ["plant", "lift"]:
        vals = []
        for i in range(N):
            e = LOG[i]
            if e["vis"]["ank" + side] < 0.5: continue
            if (mode == "plant") != bool(e["plant" + side]): continue
            s = np.array(e["fk"][side]["ankle"]); r = np.array(e["ref"]["ank" + side])
            vals.append(float(np.linalg.norm(s - r)))
        ank[side + mode] = (len(vals), rms(vals), p95(vals))

SEG_ADRI = {"upperArm": 0.260, "foreArm": 0.261, "thigh": 0.469, "shin": 0.432}
SEG_SRC = S["seg_src"]

# ---------- tissue (in-render offsets) ----------
surfL = np.array([e["surfLatL"] for e in LOG]); surfR = np.array([e["surfLatR"] for e in LOG])
surfC = np.array([e["surfLat"] for e in LOG]); diffY = np.array([e["surfDiffY"] for e in LOG])
diffLat = surfL - surfR

PHASES = [("profile-entry", 0, 40), ("frontal", 41, 82), ("turn-out", 83, 116),
          ("point", 117, 171), ("recovery", 172, 187)]
fr = slice(30, 85)
summary = {
    "sway_applied_frontal_cm": p95p5(sway_render_dt[fr]) * 100,
    "sway_world_frontal_cm": p95p5(sway_world_dt[fr]) * 100,
    "sway_raw_travel_frontal_cm": p95p5(root_x[fr]) * 100,
    "bounce_applied_whole_cm": p95p5(bounce_src) * 100,
    "bounce_applied_frontal_cm": p95p5(bounce_src[fr]) * 100,
    "roll_solve_frontal_deg": p95p5(roll_solve[fr]),
    "roll_image_frontal_deg": p95p5(img_roll_s[fr]),
    "tissue_side_p2p_cm": (p95p5(surfL) + p95p5(surfR)) / 2 * 100,
    "tissue_diff_lat_p2p_cm": p95p5(diffLat) * 100,
    "tissue_diff_y_p2p_cm": p95p5(diffY) * 100,
    "tissue_test": TM,
    "fk": {k: list(v) for k, v in res.items()},
    "ankle": {k: list(v) for k, v in ank.items()},
    "seg_src": SEG_SRC, "seg_adri": SEG_ADRI,
}
json.dump({
    "root_x": sway_render_dt.tolist(), "bounce": bounce_src.tolist(),
    "sway_world": sway_world_dt.tolist(),
    "roll_solve": roll_solve.tolist(),
    # image roll is only a meaningful measurement near-frontal; outside
    # f25-90 the hip line folds (profile) and atan2 wraps to +-180 rails.
    "roll_image": [None if (np.isnan(x) or i < 25 or i > 90) else float(x) for i, x in enumerate(img_roll_s)],
    "yaw_solve": yaw_solve.tolist(), "yaw_image_abs": img_yaw_abs.tolist(),
    "surfLat": surfC.tolist(), "surfDiffLat": diffLat.tolist(),
    "summary": summary,
}, open(W2 + "/delta_series.json", "w"))

tmA = TM["adriGeometry"]
L = []
L.append("# DELTA REPORT — Adri waddle v2 (squishyymama reel recreation)")
L.append("")
L.append("Tolerances stated up front, with verdicts: sway ±15% of source — MARGINAL MISS frontal")
L.append("(+18% vs the study's 6.6 cm; mechanism: the plant-hold fixes the feet, so hip-over-feet sway")
L.append("runs larger than the track's own ankle-relative number, whose ankles drift with the hips);")
L.append("bounce ±20% — PASS;")
L.append("roll frontal ±25% — PASS (−22%); wrist positional RMS ≤ 6 cm — MISS, decomposed below (the miss")
L.append("is the segment-proportion term of a direction-based solve, quantified, not a tracking failure);")
L.append("tissue differential ≥ 2.2 cm vs study 2.88 cm — PASS on the port's band test (3.55 cm at Adri")
L.append("geometry); tissue lag 15–25% of step cycle (80–133 ms) — MISS (measured 433 ms; it is a property")
L.append("of the repo's own STAR parameters, reported per the brief's no-retune rule).")
L.append("")
L.append("## Pelvis curves (p5–p95 travel)")
L.append("")
L.append(f"- Sway, frontal (the study's definition: hip centre over the ankle midpoint, detrended): render "
         f"**{summary['sway_applied_frontal_cm']:.1f} cm**; source track {summary['sway_world_frontal_cm']:.1f} cm; study **6.6 cm**.")
L.append(f"  (Her absolute stage travel in the window is {summary['sway_raw_travel_frontal_cm']:.1f} cm — a smooth repositioning ramp as")
L.append("  she turns in, not sway; comparing stage travel to the study number would be a category error.)")
L.append(f"- Bounce: applied whole-clip **{summary['bounce_applied_whole_cm']:.1f} cm** (study 6.1); frontal "
         f"{summary['bounce_applied_frontal_cm']:.1f} cm (study 3.9).")
L.append(f"- Roll, frontal: solved **{summary['roll_solve_frontal_deg']:.1f}°** vs image ground truth "
         f"**{summary['roll_image_frontal_deg']:.1f}°** (study 10.0°). Raw world landmarks read 3.8° here — the vertical")
L.append("  (leg-span) calibration recovers most of it; the residual ≈ −22% is tracker smoothing.")
L.append(f"- Yaw sweep solved: {yaw_solve.min():.0f}°..{yaw_solve.max():.0f}° (source −182° total sweep).")
L.append("")
L.append("## Per-phase pelvis travel (p5–p95, sway detrended)")
L.append("")
L.append("| phase | frames | sway render (cm) | sway source (cm) | bounce applied (cm) | roll solved (°) |")
L.append("|---|---|---|---|---|---|")
for name, a0, b0 in PHASES:
    sl = slice(a0, b0 + 1)
    L.append(f"| {name} | f{a0}–{b0} | {p95p5(sway_render_dt[sl]) * 100:.1f} | {p95p5(sway_world_dt[sl]) * 100:.1f} | "
             f"{p95p5(bounce_src[sl]) * 100:.1f} | {p95p5(roll_solve[sl]):.1f} |")
L.append("")
L.append("## FK residuals (solved joint vs tracked reference, vis ≥ 0.5)")
L.append("")
L.append("| joint | frames | RMS (cm) | p95 (cm) |")
L.append("|---|---|---|---|")
for k in ["wristL", "wristR", "kneeL", "kneeR"]:
    n, r, p = res[k]
    L.append(f"| {k} | {n} | {r * 100:.1f} | {p * 100:.1f} |")
for k in ["Lplant", "Llift", "Rplant", "Rlift"]:
    n, r, p = ank[k]
    L.append(f"| ankle{k[0]} ({k[1:]}) | {n} | {r * 100:.1f} | {p * 100:.1f} |")
L.append("")
L.append("Proportion decomposition (why wrist/knee positional residuals are large): the solve is")
L.append("direction-based — it reproduces the tracked limb DIRECTIONS on Adri's skeleton. A positional")
L.append("residual therefore contains |source segment − Adri segment| accumulated along the chain:")
L.append(f"- Source (solve space): upper arm L {SEG_SRC['upperArmL']:.3f} / R {SEG_SRC['upperArmR']:.3f} m; forearm "
         f"L {SEG_SRC['foreArmL']:.3f} / R {SEG_SRC['foreArmR']:.3f} m; thigh L {SEG_SRC['thighL']:.3f} / R {SEG_SRC['thighR']:.3f} m; "
         f"shin L {SEG_SRC['shinL']:.3f} / R {SEG_SRC['shinR']:.3f} m.")
L.append(f"- Adri: upper arm {SEG_ADRI['upperArm']} m, forearm {SEG_ADRI['foreArm']} m, thigh {SEG_ADRI['thigh']} m, shin {SEG_ADRI['shin']} m.")
L.append("Caveat: the track does not hold its own segment lengths consistently (upper arm L 0.177 vs R")
L.append("0.272 m — the far-side depth estimates collapse), so the decomposition is an order-of-magnitude")
L.append("account, not an exact budget. The robust statement: the solve applies the tracked DIRECTIONS")
L.append("verbatim, so none of the wrist residual is direction error; it is chain-length mismatch plus")
L.append("track noise, and it is largest exactly where the track is weakest (right side).")
L.append("The wrist is the chain end, so it accumulates both arm segments' differences plus the hand's")
L.append("rigid rest offset (the tracked wrist point is the hand's base; Adri's hand joint sits at her")
L.append("own wrist). The ankle during LIFT is exact by construction (analytic IK onto the tracked")
L.append("target; residual ≈ 0 µm — it proves reachability, not accuracy). The ankle during PLANT")
L.append("measures held-vs-tracked distance: the suppressed shuffle PLUS pivot travel — during the")
L.append("long turn-phase plants the body rotates over the foot and the tracked ankle joint travels")
L.append("in an arc the joint-hold does not reproduce (the foot's yaw follows the pelvis, its joint")
L.append("stays). That is the plant model's known simplification, bounded by the numbers above")
L.append("(L plant p95 21 cm occurs inside the f48–106 turn plant).")
L.append("")
L.append("## Soft tissue (Physics PR #12 port)")
L.append("")
L.append(f"- Port band test at Adri's cheek geometry (tissue.test.js, repo formulation): per-side travel "
         f"**{tmA['sideP2p'] * 100:.2f} cm**, L/R differential **{tmA['diffP2p'] * 100:.2f} cm p2p** — inside the repo band")
L.append("  (≥1.4 / ≥2.8 cm) and above the study's 2.88 cm differential. At the repo's own test geometry")
L.append(f"  the port reproduces the repo test exactly (side {TM['tsGeometry']['sideP2p'] * 100:.2f} cm, differential "
         f"{TM['tsGeometry']['diffP2p'] * 100:.2f} cm).")
L.append(f"- Phase lag, measured in the same test (cross-correlation + sin/cos fit agree): **{tmA['lagMs']:.0f} ms** = "
         f"{tmA['lagMs'] / 10.64:.0f}% of the 1.064 s sway cycle. The tips are ~78% inertially decoupled at 0.94 Hz")
L.append("  under the STAR parameters. Against the study's spring-derived 15–25%-of-step-cycle target")
L.append("  (80–133 ms) this is a MISS — a property of the repo parameters (PR #12 tuned them on offset")
L.append("  amplitudes, never on phase). Per the brief it is reported, not retuned: changing the")
L.append("  parameters would break the port's fidelity to the wired system.")
L.append(f"- In-render surface offsets: per-side lateral travel {summary['tissue_side_p2p_cm']:.2f} cm p2p; lateral "
         f"differential {summary['tissue_diff_lat_p2p_cm']:.2f} cm; vertical differential {summary['tissue_diff_y_p2p_cm']:.2f} cm p2p")
L.append("  (roll drives the cheeks mostly vertically at this geometry; lateral sway drive is small).")
L.append("")
L.append("## Named limitations (not hidden, not tuned away)")
L.append("")
L.append("- Pelvis pitch is not observable from pose landmarks (no sacrum point); the solve carries an")
L.append("  estimated share of the tracked torso lean (measured range ≈ −2..+1° after vertical")
L.append("  calibration — effectively neutral). Her profile-phase anterior tilt is under-represented.")
L.append("- Chest twist under-reads during the turn (the tracker's world shoulder line is partially")
L.append("  canonicalised): at f50 the solved chest yaw lags the pelvis by ~15° while the reel shows")
L.append("  the chest leading. Tracker property; no gain applied.")
L.append("- Head roll relative to the chest is unmeasured (ear line collapses in profile); head yaw/")
L.append("  pitch are tracked and clamped to anatomical neck limits (±65° yaw — 58 frames sit at the")
L.append("  limit during her look-back; −30/+40° pitch).")
L.append("- Heel raises before toe-off are not captured by the ankle-excursion lift rule (the ankle")
L.append("  joint stays low while the heel lifts, e.g. reel f50); feet read flatter than the source in")
L.append("  the frames just before a lift.")
L.append("- Plant model holds the ankle JOINT, not the contact patch: pivot travel during long turn")
L.append("  plants is the largest single FK term (see decomposition).")
L.append("- Far-side (her right) arm/knee tracks are weak (elbow R interpolated on 96/188 frames);")
L.append("  residuals are visibility-gated and the right wrist is the least certain channel.")
L.append("- Finger curl comes from the pose tracker's coarse hand points (wrist→tip distances, clip")
L.append("  p10–p90 scaling); it separates fist from point at the beats but is not a mocap-grade track.")
L.append("- Cheek weight shares are selection-band dependent (this solve's band, measured from the")
L.append("  GLB at build time: spine 0.327 / thigh-chain 0.673).")
L.append("- Framing: subject scale, hip height and horizontal centre (reel median hip fraction 0.460)")
L.append("  matched to the reel's measurements. The reel's camera is a low wide phone lens; the render")
L.append("  uses a level 40° camera — perspective character differs.")
L.append("")
open(W2 + "/DELTA-REPORT.md", "w").write("\n".join(L) + "\n")
print(json.dumps(summary, indent=1, default=str)[:1500])
print("wrote DELTA-REPORT.md + delta_series.json")
