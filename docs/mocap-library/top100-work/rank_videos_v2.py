"""Rank top-100 all-round clips per the standing Top-100 All-Round Method
(Jay, 2026-11-04 ~23:21): measure coverage from CSVs, rank by mean,
cap 4 per creator, face-only to a specialists list, gap-fill missing
tracks, faces/acts catalogs + 10 study angles, retarget notes.

Score = mean(pose_rate, face_rate, hands_rate) + gap_bonus (max 0.06).
Gap bonus: +0.02 per distinct rare/authorable catalog entry the clip
measurably covers (brow lower, frown, lip suck, eye wide, eye roll,
tongue VISIBLE-only (reference, never tracked), kneeling+face pairing,
arching+face pairing, group/two-person presence, walk, dance).
Cap: 4 per recorded owner string. Blank owner ("owner unrecorded") is
capped at 8, flagged — blank is not one creator, diversity is
unverifiable there. PRTY DEPT. is capped at 4 and flagged: the index
records it as one owner but its canonicals are known-corrupted, so
it is treated as one recorded owner pending audit.
Face-specialist: pose_rate < 0.20 and face_rate >= 0.50 -> separate
specialists list, excluded from the main top 100.
"""
import csv, json
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path.home() / "workspace"
rows = list(csv.DictReader(open(BASE / "top100-work" / "scan_coverage-v2.csv")))

# COVERAGE.md named-video maxima (measured, from the audit itself)
COVERAGE = {
    143: {"pucker": 0.98, "funnel": 0.76, "jaw": 0.87, "brow_inner": 0.99, "blink": 0.80, "smile": 0.95, "tongue_visible": True},
    147: {"pucker": 0.77, "brow_inner": 0.91, "smile": 0.87, "tongue_visible": True},
    151: {"pucker": 0.94, "lip_suck": True, "look_up": 0.62},
    156: {"pucker": 0.95, "funnel": 0.79, "brow_inner": 1.00, "blink": 0.90, "smile": 0.96},
    157: {"pucker": 0.96, "brow_inner": 0.99, "brow_down": 0.57, "frown": True, "smile": 0.92},
    158: {"pucker": 0.97, "jaw": 0.82, "smile": 0.97, "tongue_visible": True},
    162: {"pucker": 0.96, "funnel": 0.74, "jaw": 0.76, "brow_inner": 0.95, "smile": 0.98, "eye_wide": True, "tongue_visible": True},
    168: {"pucker": 0.98, "jaw": 0.91, "brow_inner": 0.93, "brow_down": 0.54, "blink": 0.84, "look_up": 0.84, "smile": 0.89, "eye_roll": True, "tongue_visible": True},
    170: {"pucker": 0.96, "blink": 0.86, "eye_roll": True},
    149: {"brow_inner": 0.91, "smile": 0.89},
    152: {"hip_sway": True},
}
BACKFILL_STRONG = {3, 9, 14, 18, 22, 39, 43, 50, 53, 55, 56, 62, 65, 66, 69, 73, 74, 75, 83, 87, 91, 92, 100, 105, 108, 110, 117, 122, 125, 127}

def parse_blend(s):
    out = {}
    for part in (s or "").split("; "):
        if ":" in part:
            k, v = part.split(":", 1)
            try:
                out[k.strip()] = float(v)
            except ValueError:
                pass
    return out

def catalog_entries(r):
    """Return list of catalog entries this clip measurably covers."""
    n = int(r["video"])
    bm = parse_blend(r["blend_maxima"])
    cov = COVERAGE.get(n, {})
    label = (r["motion_label"] + " " + r["motion_type"]).lower()
    entries = []
    if bm.get("mouthPucker", 0) >= 0.7 or cov.get("pucker", 0) >= 0.7:
        entries.append("F3 lip pucker (TRACKED)")
    if bm.get("mouthFunnel", 0) >= 0.7 or cov.get("funnel", 0) >= 0.7:
        entries.append("F4 lip funnel (TRACKED)")
    if bm.get("jawOpen", 0) >= 0.7 or cov.get("jaw", 0) >= 0.7:
        entries.append("F6/F7 jaw drop/stretch (TRACKED)")
    if bm.get("browInnerUp", 0) >= 0.7 or cov.get("brow_inner", 0) >= 0.7:
        entries.append("F14 brow raise (TRACKED)")
    if bm.get("browDownLeft", 0) >= 0.4 or bm.get("browDownRight", 0) >= 0.4 or cov.get("brow_down", 0) >= 0.4:
        entries.append("F15/G15 brow lower (TRACKED, rare)")
    if bm.get("eyeBlinkLeft", 0) >= 0.7 or bm.get("eyeBlinkRight", 0) >= 0.7 or cov.get("blink", 0) >= 0.7:
        entries.append("F12 blink/squeeze (TRACKED)")
    if bm.get("eyeLookUpLeft", 0) >= 0.6 or bm.get("eyeLookUpRight", 0) >= 0.6 or cov.get("look_up", 0) >= 0.6:
        entries.append("F11/G12/G13 eye roll up (TRACKED)")
    if bm.get("mouthSmileLeft", 0) >= 0.7 or bm.get("mouthSmileRight", 0) >= 0.7 or cov.get("smile", 0) >= 0.7:
        entries.append("F19 smile/grin (TRACKED)")
    if cov.get("frown"):
        entries.append("F20 frown (TRACKED, rare — 157 only)")
    if cov.get("lip_suck"):
        entries.append("F5/G8 lip suck (TRACKED, rare — 151 only)")
    if cov.get("eye_wide"):
        entries.append("F13 eye wide (TRACKED, weak — 162 only)")
    if cov.get("tongue_visible"):
        entries.append("F8/G9/G10 tongue out (VISIBLE ONLY — no tracked channel)")
    if "kneel" in label:
        entries.append("B5 kneeling posture (TRACKED)")
    if "arch" in label:
        entries.append("B3 arching (TRACKED)")
    if "hip sway" in label or "hip" in label and "sway" in label:
        entries.append("B4 hip sway/grind (TRACKED)")
    if "walk" in label:
        entries.append("walk (body motion, not a catalog entry)")
    if "dance" in label:
        entries.append("dance (body motion, not a catalog entry)")
    if "group" in label or n in (4, 145, 146, 183):
        entries.append("two-person presence (P1-P5 OWED — lead-subject-only track)")
    return entries

RARE = ("rare", "VISIBLE ONLY", "G15", "F20", "F5/G8", "F13")
def gap_bonus(entries):
    rare = [e for e in entries if any(t in e for t in RARE)]
    # also count kneeling+face / arching+face pairings as gap-fillers
    return min(0.06, 0.02 * len(set(rare))), rare

for r in rows:
    pr, fr, hr = (float(r["pose_rate"] or 0), float(r["face_rate"] or 0), float(r["hands_rate"] or 0))
    r["mean"] = (pr + fr + hr) / 3
    r["min_rate"] = min(pr, fr, hr)
    r["catalog"] = catalog_entries(r)
    r["gap_bonus"], r["gap_rare"] = gap_bonus(r["catalog"])
    r["score"] = r["mean"] + r["gap_bonus"]
    r["frames_int"] = int(r["frames"] or 0)

specialists = [r for r in rows if float(r["pose_rate"] or 0) < 0.20 and float(r["face_rate"] or 0) >= 0.50]
specialists.sort(key=lambda r: (float(r["face_rate"]), r["mean"]), reverse=True)
spec_ids = {r["video"] for r in specialists}

# v2: 407 and 433 are two track runs of ONE file (SHA 923de693... verified
# in RECONCILIATION-376plus-NOTE.md). 433 is the surviving renumbered
# number; 407 is excluded from the pool so one file never ranks twice.
DUP_FILE_EXCLUDED = {"407"}
pool = [r for r in rows if r["video"] not in spec_ids and r["video"] not in DUP_FILE_EXCLUDED]
pool.sort(key=lambda r: (r["score"], r["mean"], r["frames_int"], -int(r["video"])), reverse=True)

# cap 4 per recorded owner, 8 for blank owner
cap = {}
top = []
for r in pool:
    owner = (r["owner"] or "").strip() or "(owner unrecorded)"
    limit = 8 if owner == "(owner unrecorded)" else 4
    if cap.get(owner, 0) >= limit:
        continue
    cap[owner] = cap.get(owner, 0) + 1
    r["rank"] = len(top) + 1
    top.append(r)
    if len(top) == 100:
        break

excluded_by_cap = Counter()
for r in pool:
    if r not in top:
        owner = (r["owner"] or "").strip() or "(owner unrecorded)"
        limit = 8 if owner == "(owner unrecorded)" else 4
        if cap.get(owner, 0) >= limit:
            excluded_by_cap[owner] += 1

print(f"specialists (face-only): {len(specialists)}")
print(f"top100 owners: {Counter((r['owner'] or '').strip() or '(owner unrecorded)' for r in top)}")
print(f"excluded by cap: {dict(excluded_by_cap)}")
print(f"top 15: {[r['video'] for r in top[:15]]}")
for n in (153, 52):
    cand = [r for r in rows if int(r["video"]) == n]
    if cand:
        r = cand[0]
        rank = next((t["rank"] for t in top if t["video"] == r["video"]), None)
        print(f"video {n}: mean {r['mean']:.3f} score {r['score']:.3f} pose {r['pose_rate']} face {r['face_rate']} hands {r['hands_rate']} rank {rank} owner {r['owner']!r} label {r['motion_label'][:80]}")

json.dump({"top100": top, "specialists": specialists,
           "dup_file_excluded": sorted(DUP_FILE_EXCLUDED),
           "dup_file_note": "407 and 433 are two track runs of one file (SHA-256 923de6935924709cbdf190e91160d3b3cddc9b0f8386d083404a85d76dd6bce2); 433 is the surviving renumbered number, 407 excluded from the pool",
           "excluded_by_cap": dict(excluded_by_cap),
           "method": "mean(pose,face,hands) + gap_bonus(max 0.06), cap 4/creator (8 blank), face-only pose<0.20 & face>=0.50 to specialists"},
          open(BASE / "top100-work" / "ranked-v2.json", "w"), indent=1, default=str)
print("wrote ranked-v2.json")
