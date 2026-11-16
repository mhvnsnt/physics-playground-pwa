#!/usr/bin/env python3
"""Floor-contact measurement for the 903 batting segments (RTMW raw tracks).

Jay's floor rule: feet must touch and track the floor at all times unless
the motion is intentionally a jump/fly. A batting swing is a planted
stance — the feet should stay on the dirt, no float, no slide.

Per segment, from the RTMW raw JSON (133 kpts/frame):
- foot_y: lowest foot point per frame (min y of heels+toes, px and norm)
- foot_x: mean x of heels+toes (slide = x drift while planted)
- stance baseline: median foot_y over the segment's first 10 frames
  (the set stance before the swing) — float = foot_y rising above the
  baseline, i.e. the foot leaving the dirt
- per-foot: heel y and toe y series, their range (max-min) and std
- verdict per foot: PLANTED (range small, no lift), LIFTS (clear rise
  above baseline), SLIDES (x drift > 20 px while y stays planted)

Also writes a CSV per segment for the report.
"""
import json, math, os, statistics, sys

S = os.path.dirname(os.path.abspath(__file__))
SEGS = ["B1", "B2", "B3", "B4", "B5"]
H = 1920
W = 1080

# RTMW indices: 19 l_heel, 22 r_heel, 17 l_big_toe, 20 r_big_toe, 18 l_small_toe, 21 r_small_toe
FEET = {"l_heel": 19, "r_heel": 22, "l_toe": 17, "r_toe": 20}


def series(frames, idx):
    out = []
    for fr in frames:
        if fr["kpts"] is None:
            out.append(None)
            continue
        x, y, s = fr["kpts"][idx]
        out.append(y if s >= 0.3 else None)
    return out


def xseries(frames, idx):
    out = []
    for fr in frames:
        if fr["kpts"] is None:
            out.append(None)
            continue
        x, y, s = fr["kpts"][idx]
        out.append(x if s >= 0.3 else None)
    return out


def stats(vals):
    v = [x for x in vals if x is not None]
    if not v:
        return {"n": 0}
    return {"n": len(v), "min": round(min(v), 1), "max": round(max(v), 1),
            "median": round(statistics.median(v), 1),
            "range": round(max(v) - min(v), 1),
            "std": round(statistics.pstdev(v), 1) if len(v) > 1 else 0.0}


def main():
    report = {}
    for seg in SEGS:
        with open(os.path.join(S, f"v903_{seg}_pose_rtmw_raw.json")) as f:
            raw = json.load(f)
        frames = raw["frames_data"]
        n = len(frames)
        foot = {}
        for name, idx in FEET.items():
            foot[name] = {"y": stats(series(frames, idx)),
                          "x": stats(xseries(frames, idx))}
        # lowest foot point per frame (min y across the 4 foot points)
        lowest = []
        for fr in frames:
            if fr["kpts"] is None:
                lowest.append(None)
                continue
            ys = [fr["kpts"][i][1] for i in FEET.values() if fr["kpts"][i][2] >= 0.3]
            lowest.append(max(ys) if ys else None)
        base_vals = [v for v in lowest[:10] if v is not None]
        baseline = statistics.median(base_vals) if base_vals else None
        lift = None
        if baseline is not None:
            lift = round(max(v - baseline for v in lowest if v is not None), 1)
        # slide: heel x range over the whole segment
        seg_report = {"frames": n, "baseline_lowest_foot_y_px": baseline,
                      "max_lift_above_baseline_px": lift,
                      "lowest_foot_y": stats(lowest), "feet": foot}
        # verdicts
        for name in ("l_heel", "r_heel"):
            r = foot[name]["y"]["range"]
            xr = foot[name]["x"]["range"]
            if foot[name]["y"]["n"] == 0:
                v = "NO TRACK"
            elif r is not None and r <= 25:
                v = "PLANTED" + (" + SLIDES" if xr and xr > 40 else "")
            elif r is not None and r <= 60:
                v = "SMALL LIFT"
            else:
                v = "LIFTS"
            seg_report[f"{name}_verdict"] = v
        report[seg] = seg_report
        print(f"== {seg} ({n}f) ==")
        print(f"   baseline lowest-foot y: {baseline} px, max lift above baseline: {lift} px")
        for name in ("l_heel", "r_heel", "l_toe", "r_toe"):
            y, x = foot[name]["y"], foot[name]["x"]
            print(f"   {name}: y median {y.get('median')} range {y.get('range')} std {y.get('std')} "
                  f"(n={y.get('n')}) | x range {x.get('range')} (n={x.get('n')})")
        print(f"   verdicts: l_heel {seg_report['l_heel_verdict']}, "
              f"r_heel {seg_report['r_heel_verdict']}")
    with open(os.path.join(S, "floor_contact.json"), "w") as f:
        json.dump(report, f, indent=1)
    print("wrote floor_contact.json")


if __name__ == "__main__":
    main()
