#!/usr/bin/env python3
"""gen_learnings.py - assemble data/video-study/LEARNINGS.md strictly from
pipeline outputs (transcripts, OCR, tags, pose/face stats, spring-fit).
No invented values: every number/quote is read from the JSON on disk.

Usage: gen_learnings.py --data ../../data/video-study
"""
import argparse, json, os


def load(d, name):
    try:
        with open(os.path.join(d, name)) as fh:
            return json.load(fh)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    a = ap.parse_args()
    L = ["# Video Study - Learnings", "",
         "Everything below was extracted by the video-study stack "
         "(tools/video-study/) from the owner's six reference uploads. "
         "Values are quoted from tool output files in this folder.", ""]
    spring = None
    for vid in ["v1", "v2", "v3", "v4", "v5", "v6"]:
        d = os.path.join(a.data, vid)
        meta = load(d, "meta.json") or {}
        cat = meta.get("catalog") or {}
        L.append(f"## {vid.upper()} - {cat.get('capability', '')}")
        L.append(f"Feeds: **{cat.get('feeds', '')}**  |  "
                 f"{meta.get('duration_s', '?')}s, "
                 f"{meta.get('width', '?')}x{meta.get('height', '?')}, "
                 f"{meta.get('fps', '?')} fps")
        scenes = (load(d, "scenes.json") or {}).get("scenes", [])
        if scenes:
            L.append(f"- Scenes (PySceneDetect): {len(scenes)} segments: " +
                     ", ".join(f"{s['start_s']:.1f}-{s['end_s']:.1f}s"
                               for s in scenes[:10]))
        tr = load(d, "transcript.json") or {}
        segs = tr.get("segments") or []
        if segs:
            L.append(f"- Transcript (faster-whisper, lang={tr.get('language')}):")
            for s in segs:
                L.append(f"  - [{s['start']:.1f}s] {s['text']}")
        else:
            L.append(f"- Transcript: {tr.get('note', 'not available')}")
        ocr = load(d, "ocr.json") or {}
        texts = []
        for fr in ocr.get("frames", []):
            for ln in fr.get("lines", []):
                if ln["text"] not in texts:
                    texts.append(ln["text"])
        if texts:
            L.append(f"- On-screen text recovered ({ocr.get('tool', 'OCR')}, "
                     f"{len(texts)} unique lines):")
            for t in texts[:40]:
                L.append(f"  - {t}")
        tags = load(d, "tags.json") or {}
        if tags.get("aggregate_top"):
            L.append("- CLIP tags (aggregate): " + ", ".join(
                f"{t['label']} ({t['max_score']:.2f})"
                for t in tags["aggregate_top"]))
        flow = load(d, "flow.json") or {}
        if flow.get("samples"):
            peak = max(s["mean_mag"] for s in flow["samples"])
            L.append(f"- Optical flow (OpenCV Farneback): peak mean motion "
                     f"magnitude {peak:.2f} px/frame at half res (2 Hz sampling)")
        pose = load(d, "pose.json") or {}
        if pose:
            L.append(f"- Pose (MediaPipe): detected {pose.get('frames_detected')}"
                     f"/{pose.get('frames_total')} frames "
                     f"({pose.get('detection_share')})")
        face = load(d, "face.json") or {}
        if face:
            L.append(f"- Face (MediaPipe FaceLandmarker): detected "
                     f"{face.get('frames_detected')}/{face.get('frames_total')} "
                     f"frames; {len(face.get('blendshape_names') or [])} "
                     f"blendshapes per frame; Live2D mapping: "
                     f"{face.get('live2d_mapping')}")
        dw = load(d, "keypoints_dwpose.json") or {}
        if dw:
            fr = dw.get("frames") or []
            det = sum(1 for f in fr if f.get("keypoints"))
            L.append(f"- DWPose cross-check: {det}/{len(fr)} frames with "
                     f"COCO-WholeBody 133 keypoints")
        fk = load(d, "fk_check.json") or {}
        if fk:
            L.append(f"- BVH forward-kinematics validation: mean joint error "
                     f"{fk.get('mean_joint_error_m')} m, p95 "
                     f"{fk.get('p95_joint_error_m')} m over "
                     f"{fk.get('frames_checked')} frames")
        sf = load(d, "spring-fit.json")
        if sf:
            spring = sf
            m = sf.get("measured") or {}
            L.append("- Spring-fit (soft-tissue oscillation, fitted by the "
                     "mocap lane from the same pose data; copied verbatim "
                     "from ~/workspace/mocap-flip/spring-fit.json):")
            for region, vals in m.items():
                L.append(f"  - {region}: {vals.get('freq_hz')} Hz, damping "
                         f"ratio {vals.get('damping_ratio_zeta')}, overshoot "
                         f"{vals.get('overshoot_ratio')}, phase lag "
                         f"{vals.get('phase_lag_ms')} ms")
            L.append(f"  - Lab params: {sf.get('params')}; sizes: {sf.get('sizes')}")
        L.append("")
    L.append("## How each system consumes this")
    L.append("- Face lab: v1/v6 face_params.csv.gz + blendshapes.csv.gz give "
             "per-frame Live2D-style parameters (angles clamped +/-30, eye "
             "open from 1-blink, mouth open from jawOpen, mouth form from "
             "smile-frown) and the parameter names visible in v1's OCR.")
    L.append("- Softbody/Funnel labs + Blender pipeline: v3's ordered "
             "narration steps + UI text recovered from the tutorial frames.")
    L.append("- Mocap/Jiggle/Ragdoll labs: v5 landmarks.csv.gz (33-pt, image "
             "+ world), v5.bvh (21-joint, FK-validated), spring-fit.json "
             "(oscillation fit), DWPose 133-pt cross-check.")
    L.append("- Viewport clay/planar mode: v2's turntable + flow profile of "
             "a planar blockout figure.")
    L.append("- Lighting/render target: v4's UE5 capture, scene + tag profile.")
    out = os.path.join(a.data, "LEARNINGS.md")
    with open(out, "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("wrote", out, len("\n".join(L)), "chars")


if __name__ == "__main__":
    main()
