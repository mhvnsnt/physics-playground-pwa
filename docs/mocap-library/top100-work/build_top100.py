"""Build TOP100.md + TOP100.json from ranked.json (single source, so the
two files can never disagree)."""
import json
from pathlib import Path

BASE = Path.home() / "workspace"
rk = json.load(open(BASE / "top100-work" / "ranked.json"))
top = rk["top100"]
face_strong = rk["face_strong_top20"]

def angles_md(a):
    return " | ".join([
        f"pose: {a['pose']}", f"face: {a['face']}", f"eyes: {a['eyes']}",
        f"lips: {a['lips']}", f"hands: {a['hands']}",
        f"body: {a['body_params']}", f"silhouette: {a['silhouette']}",
        f"rhythm: {a['rhythm']}", f"jiggle: {a['jiggle_proxy']}",
        f"segments: {a['segments']}"])

lines = []
lines.append("# Top 100 all-round mocap clips — ranked from disk")
lines.append("")
lines.append("**Method (standing, Jay 2026-11-04 ~23:21):** see [METHOD.md](METHOD.md). "
             "Score = mean(pose, face, hands detected rates, measured from CSVs) + gap bonus "
             "(+0.02 per distinct rare/authorable catalog entry covered, max +0.06). "
             "Cap 4 per recorded creator (8 for owner-unrecorded, flagged). "
             "Face-only clips (pose < 0.20 and face >= 0.50) go to a specialists list — "
             "that list is EMPTY in this library (only 3 clips have pose < 0.20 at all, none with "
             "face >= 0.50, because MediaPipe pose still detects head/shoulders on cropped face clips). "
             "A face-strong list (face >= 0.90) is given instead, labelled as face-strong, not face-only.")
lines.append("")
lines.append(f"**Library at ranking time:** MASTER-INDEX.json, 376 entries — 241 tracked, 135 failed "
             f"(after the 361–375 reconciliation). **Scanned:** all 241 tracked, all with measured "
             f"pose+face+hands rates from disk (104 motion-notes + CSV, 82 face-mocap sampled summaries, "
             f"40 CSV counts, 15 motion-notes only; 0 index-only, 0 unverified). "
             f"**Top 100 creators:** {len(set((r['owner'] or '').strip() or '(owner unrecorded)' for r in top))} recorded owners. "
             f"**Excluded by the cap:** PRTY DEPT. 36, Miss Anjela 39, owner-unrecorded 30, Calypsodreamsss 2 — "
             f"all still ranked, just capped out of the top 100; see ranked.json for their uncapped scores.")
lines.append("")
lines.append("**Standing limits (never softened):** rates are MediaPipe 2D detection rates, not 3D "
             "capture; widths are pixel/normalised estimates, never tape measurements; jiggle values are "
             "mask-width proxies, never tissue movement; tongue is visible-only, never tracked (no tongue "
             "column); not-visible is recorded as not-visible. Rhythm is NOT computed in this pass.")
lines.append("")
lines.append("## Top 15 (the retarget set — see METHOD.md for the models order)")
lines.append("")
for r in top[:15]:
    lines.append(f"### {r['rank']}. Video {r['video']} — score {r['score']:.3f} (mean {r['mean']:.3f}, gap +{r['gap_bonus']:.2f})")
    lines.append(f"- Creator (as recorded): {r['owner'] or '(owner unrecorded)'} | Frames: {r['frames']} | "
                 f"pose {r['pose_rate']} | face {r['face_rate']} | hands {r['hands_rate']} | "
                 f"motion: {(r['motion_label'] or r['motion_type'] or '—')[:120]}")
    lines.append(f"- Catalog covered: {'; '.join(r['catalog']) if r['catalog'] else 'none of the mapped entries'}")
    lines.append(f"- Retarget: {r['retarget']}")
    lines.append(f"- Angles: {angles_md(r['angles'])}")
    lines.append("")
lines.append("## Top 100 — full list")
lines.append("")
lines.append("| Rank | Video | Score | Mean | Pose | Face | Hands | Frames | Creator (as recorded) | Motion |")
lines.append("|---|---|---|---|---|---|---|---|---|---|")
for r in top:
    lines.append(f"| {r['rank']} | {r['video']} | {r['score']:.3f} | {r['mean']:.3f} | {r['pose_rate']} | {r['face_rate']} | {r['hands_rate']} | {r['frames']} | {(r['owner'] or '(owner unrecorded)')} | {(r['motion_label'] or r['motion_type'] or '—')[:60]} |")
lines.append("")
lines.append("## Per-clip detail, ranks 16–100")
lines.append("")
for r in top[15:]:
    lines.append(f"### {r['rank']}. Video {r['video']} — score {r['score']:.3f} (mean {r['mean']:.3f}, gap +{r['gap_bonus']:.2f})")
    lines.append(f"- Creator (as recorded): {r['owner'] or '(owner unrecorded)'} | Frames: {r['frames']} | "
                 f"pose {r['pose_rate']} | face {r['face_rate']} | hands {r['hands_rate']} | "
                 f"motion: {(r['motion_label'] or r['motion_type'] or '—')[:120]}")
    lines.append(f"- Catalog covered: {'; '.join(r['catalog']) if r['catalog'] else 'none of the mapped entries'}")
    lines.append(f"- Retarget: {r['retarget']}")
    lines.append(f"- Angles: {angles_md(r['angles'])}")
    lines.append("")
lines.append("## Face-strong list (face rate >= 0.90, top 20) — specialists reference, NOT face-only")
lines.append("")
lines.append("Strict face-only (pose < 0.20 and face >= 0.50) is empty in this library — see the note at the top. "
             "This list is face-strong clips, ranked by face rate then mean. Use them for face work; "
             "their body layer is whatever their pose rate says, never more.")
lines.append("")
lines.append("| # | Video | Face | Pose | Hands | Mean | Creator (as recorded) |")
lines.append("|---|---|---|---|---|---|---|")
for i, r in enumerate(face_strong, 1):
    lines.append(f"| {i} | {r['video']} | {r['face_rate']} | {r['pose_rate']} | {r['hands_rate']} | {(float(r['pose_rate']) + float(r['face_rate']) + float(r['hands_rate'])) / 3:.3f} | {(r['owner'] or '(owner unrecorded)')} |")
lines.append("")
lines.append("## Biggest catalog gaps the top 100 still does not fill")
lines.append("")
lines.append("From the faces catalog (CATALOG.md) and acts catalog (ACTS-CATALOG.md), measured 2026-11-04:")
lines.append("")
lines.append("- **Dead channels — no clip in the library can fill these by tracking:** cheek suck (F1), "
             "cheek puff (F2), cheek raise (F17 / G5), nose wrinkle (F16), straw suck (O6). "
             "cheekPuff / noseSneer / cheekSquint read 0.0 in every video checked. These need authored "
             "controls or a new capture method, not more of the same clips.")
lines.append("- **Visible-only, never tracked:** tongue in any form (F8/F9, G9/G10/G11, O8). Best visible "
             "references in the top 100: 213, 332, 168, 162, 143, 147, 158 — tongue is reference only in all of them.")
lines.append("- **Rare single-source tracked entries:** brow lower (F15/G15 — 168/157 only), frown (F20 — 157 only), "
             "lip suck (F5/G8 — 151 only), eye wide (F13 — 162 only). The top 100 covers each of these through "
             "exactly one clip; losing that clip loses the entry.")
lines.append("- **Authorable, no isolated segment:** lip bite (F10/G7), gaze to the side/down/crossed (G1/G2/G3), "
             "half-lidded/dazed hold (C5/G4), brow relaxed/slack (G16), head tilt back (B2/S5), "
             "pleasure-build / peak+decay / teasing / dazed-after combos (K1–K4). No top-100 clip isolates one.")
lines.append("- **Two-person entries (P1–P5) — all OWED:** group clips exist in the library (e.g. 4, 145, 146, 183) "
             "but the tracker follows the lead subject only, so no two-person timing exists. Retargeting a group "
             "clip gives one person's motion, never a pair.")
lines.append("- **Solo acts (S1–S3) and breathing rhythm (S6) — OWED as dedicated clips.** No top-100 clip is a "
             "dedicated solo-act or breathing-rhythm source.")
lines.append("- **Kneeling + face pairing and arching + face pairing — OWED as pairings.** Body and face exist "
             "separately (kneeling 169/142 body-only, face 0; arching 135), never together in one clip in this audit.")
lines.append("")
lines.append("## Qhala note (from Jay's 23:25 order, recorded in MEMORY.md)")
lines.append("")
lines.append("- Qhala gets 5 NEW clips of her own, not among the top 15, not previously retargeted for her, "
             "nude full body, picked from this pool. Named first picks: **153** (rank 40 here, mean 0.785, "
             "pose 0.99, face 0.69, hands 0.67, DreamThru Sinz, standing dance/posing to camera) and **052** "
             "(uncapped rank 53, mean 0.756, pose 0.95, face 0.59, hands 0.73 — excluded from this top 100 ONLY "
             "by the PRTY DEPT. cap of 4, not by score; Jay named it explicitly, so it stays a Qhala candidate). "
             "Variety owed: posing+hip sway, dance, walk/turn, talking+sway, one face-strong clip, different creators where possible.")
lines.append("")
lines.append("## Sources and reproducibility")
lines.append("")
lines.append("- MASTER-INDEX.json (376 entries, 241 tracked, 135 failed), scan_coverage.csv (per-video measured "
             "rates + source tag), ranked.json (same ranking, machine-readable), scan_coverage.py, rank_videos.py, "
             "angles.py — all in ~/workspace/top100-work/.")
lines.append("- Score formula and cap are in METHOD.md. Re-running the three scripts on the same index and the "
             "same video folders reproduces this ranking; if the index changes, re-run before quoting ranks.")

Path(BASE / "top100-work" / "TOP100.md").write_text("\n".join(lines))
out = {"top100": top, "face_strong_top20": face_strong, "face_only_specialists": [],
       "method": rk["method"], "library": {"entries": 376, "tracked": 241, "failed": 135},
       "gaps": ["F1 cheek suck", "F2 cheek puff", "F17 cheek raise", "F16 nose wrinkle", "O6 straw suck",
                "F8/F9 tongue (visible only)", "F10 lip bite", "G1/G2/G3 gaze", "C5/G4 half-lid",
                "B2 head tilt back", "K1-K4 combos", "P1-P5 two-person", "S1-S3 solo acts", "S6 breathing rhythm"]}
json.dump(out, open(BASE / "top100-work" / "TOP100.json", "w"), indent=1, default=str)
print("wrote TOP100.md + TOP100.json")
print("top100 count:", len(top), "face_strong:", len(face_strong))
