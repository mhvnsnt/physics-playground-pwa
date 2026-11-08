#!/usr/bin/env python3
"""First-second lock-on check (BODY-CHANNELS-SPEC quality rule).

For a video dir, compare pose + face detection in frames 0-29 against the clip
average. Expected opening = clip detection rate x 30. Drop = expected - actual.
A drop of MORE THAN 3 frames in the opening = FLAG: the opening must be
re-tracked (see retrack_opening.py). A drop <= 3 = PASS.

Never fills in frames where the subject genuinely is not visible — the re-track
only replaces rows where the stateless re-detection actually finds the subject;
rows it does not find stay not-detected.

Usage:
  python3 lockon_check.py --video-dir ~/workspace/video-mocap/video454
  python3 lockon_check.py --video-dir DIR --json out.json
"""
import argparse, csv, json, os

def det_count(path, n=30):
    if not os.path.exists(path):
        return None, None, 0
    rows = list(csv.DictReader(open(path)))
    if not rows:
        return None, None, 0
    det = lambda r: str(r.get("detected", "")).strip() == "1"
    total = sum(1 for r in rows if det(r))
    opening = sum(1 for r in rows[:n] if det(r))
    return opening, total, len(rows)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", required=True)
    ap.add_argument("--json", default=None)
    ap.add_argument("--window", type=int, default=30)
    args = ap.parse_args()
    base = args.video_dir
    tag = os.path.basename(os.path.normpath(base)).replace("video", "")
    result = {"video": tag, "window": args.window, "channels": {}}
    # If a lock-on re-track already ran, report its outcome instead of
    # re-flagging the same opening forever.
    lockon_report = os.path.join(base, f"v{tag}_lockon_report.json")
    prior = None
    if os.path.exists(lockon_report):
        try:
            prior = json.load(open(lockon_report))
        except Exception:
            prior = None
    for channel, fname in (("pose", f"v{tag}_pose.csv"),
                           ("face", f"v{tag}_face_mesh.csv")):
        opening, total, n = det_count(os.path.join(base, fname), args.window)
        if opening is None:
            result["channels"][channel] = {"status": "NO_CSV"}
            continue
        expected = (total / n * args.window) if n else 0
        drop = expected - opening
        verdict = "FLAG" if drop > 3 else "PASS"
        entry = {
            "opening_detected": opening, "clip_detected": total, "frames": n,
            "expected_opening": round(expected, 2), "drop_frames": round(drop, 2),
            "verdict": verdict,
        }
        if verdict == "FLAG" and prior is not None:
            # A re-track already ran on this opening. IMAGE-mode detection is
            # deterministic, so running it again would find the same thing.
            # Terminal state: FLAG-RETRACKED with the outcome recorded.
            before = prior.get("pose_before" if channel == "pose" else "face_before")
            after = prior.get("pose_after" if channel == "pose" else "face_after")
            entry["prior_retrack"] = {
                "first_stable_frame": prior.get("first_stable_frame"),
                "retracked_frames": prior.get("retracked_frames"),
                "before": before, "after": after,
                "outcome": ("IMPROVED — re-track recovered frames"
                            if after is not None and before is not None and after > before
                            else "NO_IMPROVEMENT — genuinely not visible, recorded, do not re-track"),
            }
            entry["verdict"] = "FLAG-RETRACKED"
        result["channels"][channel] = entry
    result["flagged"] = any(
        c.get("verdict") == "FLAG" for c in result["channels"].values())
    result["action"] = ("RETRACK_OPENING with warm start (retrack_opening.py)"
                        if result["flagged"] else "none")
    print(json.dumps(result, indent=1))
    if args.json:
        json.dump(result, open(args.json, "w"), indent=1)

if __name__ == "__main__":
    main()
