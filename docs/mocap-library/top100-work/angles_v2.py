"""10 study angles + retarget notes for the top 100, from disk only.
Angles: pose, face, eyes, lips, hands, body params, silhouette, rhythm,
jiggle proxy, segment structure. Rhythm is NOT computed in this pass
(frame-to-frame cadence needs a dedicated pass) — recorded as
not-computed, never guessed. Jiggle proxy is recorded only where a
motion-notes / summary file actually carries jiggle values.
"""
import csv, glob, json
from pathlib import Path

BASE = Path.home() / "workspace"
VM = BASE / "video-mocap"
rk = json.load(open(BASE / "top100-work" / "ranked-v2.json"))
scan = {r["video"]: r for r in csv.DictReader(open(BASE / "top100-work" / "scan_coverage-v2.csv"))}

def folder(n):
    for cand in (VM / f"video{n}", VM / f"video{n:03d}"):
        if cand.is_dir():
            return cand
    return VM / f"video{n}"

def angles(n):
    s = scan[str(n)]
    f = folder(n)
    mn = None
    if f.is_dir():
        for p in f.glob("*motion_notes.json"):
            try:
                mn = json.load(open(p)); break
            except Exception:
                pass
    fm = None
    for p in (VM / "face-mocap").glob(f"v{n:03d}_*_summary.json"):
        try:
            fm = json.load(open(p)); break
        except Exception:
            pass
    has = lambda *names: any((f / nm).exists() for nm in names) if f.is_dir() else False
    tc = (mn or {}).get("track_counts") or {}
    # eyes / lips
    eyes = "measured" if (mn and "eyes_lips_median" in mn) or fm and fm.get("mean_blink_L") is not None or has("veyes_lips.csv") else "not measurable (no eyes/lips track)"
    lips = "measured" if (mn and "blendshape_maxima" in mn) or fm else "not measurable"
    body = "measured" if tc.get("body_rows") or s.get("body_rows") or fm else "not measurable"
    sil = "measured" if tc.get("seg_detected") or (fm and fm.get("seg_detect_rate") is not None) else "not measurable"
    jig = "not measured in this pass"
    if mn and mn.get("jiggle_proxy"):
        jig = f"proxy present: {str(mn['jiggle_proxy'])[:120]}"
    elif fm and fm.get("jiggle_proxies"):
        jp = fm["jiggle_proxies"]
        jig = "proxy present (sampled): " + ", ".join(f"{k} rms {v.get('rms')}" for k, v in jp.items() if isinstance(v, dict))
    segs = s.get("segments") or ""
    if not segs and mn:
        sc = mn.get("scene_cuts_frames")
        segs = f"scene cuts {sc}" if sc is not None else "single take (no cuts recorded)"
    if n == 370:
        segs = "MONTAGE — 10 shots, cuts 36/64/82/108/134/157/180/230/260 (SHOTS.md)"
    return {
        "pose": f"measured {float(s['pose_rate']):.2f} ({s['pose']}/{s['frames']})",
        "face": f"measured {float(s['face_rate']):.2f} ({s['face']}/{s['frames']})",
        "eyes": eyes,
        "lips": lips,
        "hands": f"measured {float(s['hands_rate']):.2f} ({s['hands']}/{s['frames']})",
        "body_params": body,
        "silhouette": sil,
        "rhythm": "not computed in this pass",
        "jiggle_proxy": jig,
        "segments": segs or "not recorded",
    }

def retarget_note(r):
    pr, fr = float(r["pose_rate"] or 0), float(r["face_rate"] or 0)
    label = (r["motion_label"] + " " + r["motion_type"]).lower()
    blockers = []
    if "group" in label:
        blockers.append("group — lead-subject-only track")
    if "montage" in label or int(r["video"]) in (370, 363):
        blockers.append("montage — retarget per segment/shot, never across cuts")
    if "non-person" in label:
        blockers.append("contains non-person cutaway — exclude that segment")
    if "compilation" in label:
        blockers.append("compilation — do not average, per-clip only")
    if fr < 0.1:
        blockers.append("face-away / face 0 — body retarget only, face must come from another clip")
    if pr < 0.5:
        blockers.append("pose <0.5 — body retarget partial, face-first")
    fit = "Adri first (full body+face)" if pr >= 0.5 and fr >= 0.3 else (
        "Adri first (face-first, body partial)" if fr >= 0.5 else "Adri first (body-only, face from another clip)")
    if int(r["video"]) in (143, 151, 156, 162, 168):
        fit += "; face layer is a catalog best-source"
    return fit + ("; blockers: " + "; ".join(blockers) if blockers else "; no blocker found in the record")

for r in rk["top100"]:
    r["angles"] = angles(int(r["video"]))
    r["retarget"] = retarget_note(r)

# face-strong list (face_rate >= 0.90, sorted by face then mean) — the
# specialists reference. Strict face-only (pose<0.20 & face>=0.50) is
# empty in this library: only 3 clips have pose<0.20 at all, none with
# face>=0.50, because MediaPipe pose still detects head/shoulders on
# cropped face clips.
face_strong = sorted(
    [r for r in scan.values() if float(r["face_rate"] or 0) >= 0.90],
    key=lambda r: (float(r["face_rate"]), (float(r["pose_rate"]) + float(r["face_rate"]) + float(r["hands_rate"])) / 3),
    reverse=True)[:20]
for r in face_strong:
    r["angles"] = angles(int(r["video"]))
    r["retarget"] = retarget_note(r)
rk["face_strong_top20"] = face_strong
rk["face_only_specialists"] = []  # strict definition, empty — see note above
json.dump(rk, open(BASE / "top100-work" / "ranked-v2.json", "w"), indent=1, default=str)
print("top100 angles done; face-strong:", [r["video"] for r in face_strong])
print("face-strong count >=0.90:", len([r for r in scan.values() if float(r['face_rate'] or 0) >= 0.90]))
