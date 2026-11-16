#!/usr/bin/env python3
"""Build the retargeted-clips animation library (videos 1-129) from:
- retarget/retarget_log.json (video, model, frames, size, GLB path)
- retarget/parse_log.json (joints, materials, animations per GLB) if present
- loop_log.json (loopability per video, from filtered pose CSVs)
- motion-notes.json (source video owner/share/canonical)
Writes docs/animation-library.json + .md into a staging dir (default
~/workspace/video-59-129-push/docs/). GLB/demo paths are LOCAL/DEVICE-ONLY
references, never pushed. Clip kind is RETARGETED (derived from real video
tracking via the 2D proxy) — NOT "REAL" (a clip embedded in the source model
file) and NOT "AUTHORED" (hand-made). Arms are NOT driven (no elbow/wrist
columns in the pose CSVs); jiggle is hip-centre oscillation only, not mm.
Usage: python3 build_library.py [staging_dir]
"""
import json, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
STAGE = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/workspace/video-59-129-push/docs")
os.makedirs(STAGE, exist_ok=True)
MODEL_INFO = {"kiriko": ("Kiriko", 246), "laezel": ("Lae'zel", 418), "adri": ("Adri", 727)}

def load(p, default):
    try: return json.load(open(p))
    except Exception: return default

retarget = load(os.path.join(BASE, "retarget", "retarget_log.json"), [])
parse_log = load(os.path.join(BASE, "retarget", "parse_log.json"), {})
loop_log = load(os.path.join(BASE, "loop_log.json"), {})
notes = load(os.path.join(BASE, "motion-notes.json"), {"videos": []})
note_by_n = {v["n"]: v for v in notes["videos"]}
# parse_log may be keyed by GLB basename or full path; normalise to basename
parse_by_base = {}
if isinstance(parse_log, dict):
    for k, v in parse_log.items():
        parse_by_base[os.path.basename(k)] = v
elif isinstance(parse_log, list):
    for v in parse_log:
        key = v.get("file") or v.get("out") or ""
        parse_by_base[os.path.basename(key)] = v

clips = []
for e in sorted(retarget, key=lambda x: (x["video"], x["model"])):
    vid, model = e["video"], e["model"]
    name, joints_default = MODEL_INFO.get(model, (model, None))
    glb_base = os.path.basename(e.get("out", ""))
    parsed = parse_by_base.get(glb_base, {}) or {}
    src = note_by_n.get(vid, {})
    loop = loop_log.get(str(vid)) or loop_log.get(vid) or {}
    clips.append({
        "clip": f"RETARGETED_v{vid:02d}_{model}",
        "clip_kind": "RETARGETED",
        "character": name,
        "source_video": vid,
        "source_owner": src.get("owner"),
        "source_share": src.get("share"),
        "source_canonical": src.get("canonical"),
        "frames": e.get("frames_keyed"),
        "fps": 15,
        "duration_s": round(e["frames_keyed"] / 15, 2) if e.get("frames_keyed") else None,
        "bones_joints": parsed.get("joints", joints_default),
        "materials": parsed.get("materials"),
        "animations_in_glb": parsed.get("animations"),
        "loopable": loop.get("loopable") if isinstance(loop, dict) else None,
        "loop_check": {k: loop.get(k) for k in ("first_last_hip_dist", "first_last_sh_hip_dy_diff",
                                                 "first_last_hip_width_diff", "velocity_match_x",
                                                 "velocity_match_y", "pose_match", "velocity_match")} if isinstance(loop, dict) else None,
        "glb_local_device_only": e.get("out"),
        "glb_size_bytes": e.get("size_bytes"),
        "demo_local_device_only": (os.path.join(BASE, "demos", glb_base.replace("-retarget.glb", "") + "-demo.mp4") if glb_base else None),
        "arms_driven": False,
        "jiggle_note": "Hip-centre oscillation only; NOT soft-tissue displacement in mm.",
    })
loopable_yes = sum(1 for c in clips if c["loopable"] is True)
loopable_no = sum(1 for c in clips if c["loopable"] is False)
loopable_unknown = len(clips) - loopable_yes - loopable_no
lib = {"schema": "physique-lab.animation-library/1",
       "title": "Retargeted clips library (videos 1-129)",
       "note": "Every clip here is RETARGETED: baked from real video tracking through the 21-job 2D-proxy map (rotations for spine/chest/neck/head/legs, location only for hips/root), labelled RETARGETED. NOT a REAL embedded source clip and NOT an AUTHORED hand-made clip. Arms are NOT driven (pose CSVs have no elbow/wrist columns). GLB and demo files are local/device-only; this JSON/MD is the browser data for Physique Lab / Unreal retarget use.",
       "counts": {"clips_total": len(clips), "loopable_yes": loopable_yes,
                  "loopable_no": loopable_no, "loopable_unknown": loopable_unknown},
       "clips": clips}
json.dump(lib, open(os.path.join(STAGE, "animation-library.json"), "w"), indent=1)
lines = ["# Retargeted clips library (videos 1-129)",
         "",
         "Every clip here is **RETARGETED**: baked from real video tracking through the 21-job 2D-proxy map, labelled `RETARGETED`. Not a REAL embedded source clip, not an AUTHORED hand-made clip.",
         "Arms are NOT driven (pose CSVs have no elbow/wrist columns). Jiggle is hip-centre oscillation only, not soft-tissue displacement in mm.",
         "GLB and demo files are local/device-only; this file + the JSON are the browser data for Physique Lab / Unreal retarget use.",
         "",
         f"Totals: {len(clips)} clips — loopable yes {loopable_yes}, no {loopable_no}, unknown {loopable_unknown}.",
         "",
         "| Clip | Character | Source video | Frames @15fps | Joints | Loopable |",
         "|---|---|---|---|---|---|"]
for c in clips:
    lines.append(f"| `{c['clip']}` | {c['character']} | v{c['source_video']:02d} ({c['source_owner'] or '?'}) | {c['frames']} | {c['bones_joints']} | {c['loopable']} |")
open(os.path.join(STAGE, "animation-library.md"), "w").write("\n".join(lines) + "\n")
print(f"library: {len(clips)} clips (loopable yes {loopable_yes}, no {loopable_no}, unknown {loopable_unknown}) -> {STAGE}")
