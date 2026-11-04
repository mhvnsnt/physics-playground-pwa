#!/usr/bin/env python3
"""proofs.py - annotated proof media from video-study pipeline outputs.

For each video builds one annotated proof PNG (source frames + the data the
stack extracted from them, drawn/burned in: pose skeleton, OCR boxes, face
parameters, transcript lines, CLIP tags, scene ranges) and, for the flip
video, a full skeleton-overlay MP4 (H.264). Output filenames are unique
per run date; nothing is overwritten silently - existing files get a
numeric suffix.

Usage: proofs.py --data ../../data/video-study --videos <dir with mp4s by id>
                 --out ~/workspace/agent-ops/proofs/video-study --date 20261102
Video mp4s are located via each folder's meta.json source_basename matched
against --videos files, or pass --map v5=/path/to.mp4 entries.
"""
import argparse, json, math, os, subprocess, sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

POSE_CONNECTIONS = [(0, 1), (1, 2), (2, 3), (3, 7), (0, 4), (4, 5), (5, 6), (6, 8),
                    (9, 10), (11, 12), (11, 13), (13, 15), (15, 17), (15, 19),
                    (15, 21), (17, 19), (12, 14), (14, 16), (16, 18), (16, 20),
                    (16, 22), (18, 20), (11, 23), (12, 24), (23, 24), (23, 25),
                    (24, 26), (25, 27), (26, 28), (27, 29), (28, 30), (29, 31),
                    (30, 32), (27, 31), (28, 32)]
BG = (13, 17, 23)
FG = (230, 237, 243)
DIM = (139, 148, 158)
ACC = (63, 185, 80)
ACC2 = (88, 166, 255)


def load_json(p):
    try:
        with open(p) as fh:
            return json.load(fh)
    except Exception:
        return None


def font(sz):
    for name in ("DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def grab_frame(path, t_s):
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_MSEC, t_s * 1000)
    ok, fr = cap.read()
    cap.release()
    if not ok:
        return None
    return Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))


def draw_pose(img, pts):
    d = ImageDraw.Draw(img)
    W, H = img.size
    for a, b in POSE_CONNECTIONS:
        if a < len(pts) and b < len(pts) and pts[a] and pts[b]:
            d.line([pts[a][0] * W, pts[a][1] * H, pts[b][0] * W, pts[b][1] * H],
                   fill=ACC, width=3)
    for p in pts:
        if p:
            d.ellipse([p[0] * W - 3, p[1] * H - 3, p[0] * W + 3, p[1] * H + 3], fill=ACC2)
    return img


def draw_ocr_boxes(img, lines):
    d = ImageDraw.Draw(img)
    for ln in lines or []:
        b = ln.get("box")
        if b:
            xs = [p[0] for p in b]
            ys = [p[1] for p in b]
            d.rectangle([min(xs), min(ys), max(xs), max(ys)], outline=ACC2, width=2)
    return img


def panel(width, title, body_lines, title_color=ACC2):
    f_t, f_b = font(26), font(21)
    tmp = Image.new("RGB", (width, 10), BG)
    d = ImageDraw.Draw(tmp)
    lines = []
    for bl in body_lines:
        lines.extend(wrap(d, bl, f_b, width - 24) if bl else [""])
    h = 44 + max(1, len(lines)) * 27 + 12
    img = Image.new("RGB", (width, h), BG)
    d = ImageDraw.Draw(img)
    d.text((12, 8), title, font=f_t, fill=title_color)
    y = 44
    for ln in lines:
        d.text((12, y), ln, font=f_b, fill=FG)
        y += 27
    return img


def vstack(images, gap=6):
    w = max(i.size[0] for i in images)
    h = sum(i.size[1] for i in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (w, h), BG)
    y = 0
    for i in images:
        out.paste(i, (0, y))
        y += i.size[1] + gap
    return out


def hstack(images, gap=6):
    h = max(i.size[1] for i in images)
    w = sum(i.size[0] for i in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (w, h), BG)
    x = 0
    for i in images:
        out.paste(i, (x, 0))
        x += i.size[0] + gap
    return out


def uniq(path):
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    n = 2
    while os.path.exists(f"{base}-{n}{ext}"):
        n += 1
    return f"{base}-{n}{ext}"


def scene_at(scenes, t):
    for s in scenes or []:
        if s["start_s"] <= t < s["end_s"]:
            return s
    return (scenes or [{}])[-1] if scenes else {}


def build_proof(vid, vdir, mp4, outdir, date):
    meta = load_json(os.path.join(vdir, "meta.json")) or {}
    scenes = (load_json(os.path.join(vdir, "scenes.json")) or {}).get("scenes", [])
    transcript = load_json(os.path.join(vdir, "transcript.json")) or {}
    ocr = load_json(os.path.join(vdir, "ocr.json")) or {}
    tags = load_json(os.path.join(vdir, "tags.json")) or {}
    landmarks = load_json(os.path.join(vdir, "landmarks.json"))
    face = load_json(os.path.join(vdir, "face_params.json"))
    dur = meta.get("duration_s", 10)
    times = sorted(set([round(dur * f, 2) for f in (0.18, 0.5, 0.82)]))
    thumbs = []
    for t in times:
        fr = grab_frame(mp4, t)
        if fr is None:
            continue
        sc = scene_at(scenes, t)
        if landmarks:
            fi = min(len(landmarks["frames"]) - 1, int(round(t * landmarks["fps"])))
            pts = landmarks["frames"][fi]
            if pts:
                fr = draw_pose(fr, pts)
        near = min(ocr.get("frames", []), key=lambda x: abs(x["t_s"] - t), default=None)
        if near and abs(near["t_s"] - t) < 3.0:
            fr = draw_ocr_boxes(fr, near["lines"])
        cap = panel(fr.size[0], f"t={t:.1f}s  scene #{sc.get('index', '?')}",
                    [f"{sc.get('start_s', 0):.1f}-{sc.get('end_s', 0):.1f}s"], ACC)
        thumbs.append(vstack([fr, cap], 0))
    if not thumbs:
        return None
    body = []
    cap = (meta.get("catalog") or {})
    body.append(f"{vid.upper()} - {cap.get('capability', '')}")
    body.append(f"Feeds: {cap.get('feeds', '')}")
    segs = transcript.get("segments") or []
    if segs:
        body.append("Transcript: " + " / ".join(s["text"] for s in segs[:3])[:420])
    else:
        body.append(f"Transcript: {transcript.get('note', 'none')}")
    ocr_lines = []
    for fr in ocr.get("frames", []):
        for ln in fr.get("lines", []):
            if ln["text"] not in ocr_lines:
                ocr_lines.append(ln["text"])
    if ocr_lines:
        body.append("OCR: " + " | ".join(ocr_lines[:10])[:420])
    if tags.get("aggregate_top"):
        body.append("Top tags: " + ", ".join(
            f"{x['label']} {x['max_score']:.2f}" for x in tags["aggregate_top"][:6]))
    if face and face.get("frames"):
        rows = [r for r in face["frames"] if r]
        if rows:
            r0 = rows[len(rows) // 2]
            body.append("Face (mid): " + ", ".join(
                f"{k}={r0[k]}" for k in r0 if k.startswith("l2d_")))
    head = panel(thumbs[0].size[0] * len(thumbs) + 6 * (len(thumbs) - 1),
                 f"PHYSIQUE LAB VIDEO STUDY - {vid.upper()} PROOF", body, ACC)
    img = vstack([head, hstack(thumbs)], 6)
    name = {"v1": "live2d-face-tracking", "v2": "planar-anatomy-turntable",
            "v3": "blender-softbody-jiggle-tutorial", "v4": "ue5-realistic-animation",
            "v5": "aerial-flip-mocap", "v6": "live2d-eye-blendshape"}.get(vid, "study")
    out = uniq(os.path.join(outdir, f"{vid}-proof-{name}-{date}.png"))
    img.save(out)
    return out


def overlay_video(vdir, mp4, outdir, date):
    landmarks = load_json(os.path.join(vdir, "landmarks.json"))
    if not landmarks:
        return None
    cap = cv2.VideoCapture(mp4)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    raw = os.path.join(outdir, f"v5-overlay-raw-{date}.mp4")
    out = uniq(os.path.join(outdir, f"v5-proof-flip-overlay-{date}.mp4"))
    vw = cv2.VideoWriter(raw, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    fi = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        li = min(len(landmarks["frames"]) - 1, int(round(fi * landmarks["fps"] / fps)))
        pts = landmarks["frames"][li] if li >= 0 else None
        if pts:
            for a, b in POSE_CONNECTIONS:
                if pts[a] and pts[b]:
                    cv2.line(fr, (int(pts[a][0] * W), int(pts[a][1] * H)),
                             (int(pts[b][0] * W), int(pts[b][1] * H)), (80, 185, 63), 2)
            for p in pts:
                if p:
                    cv2.circle(fr, (int(p[0] * W), int(p[1] * H)), 3, (255, 166, 88), -1)
        cv2.putText(fr, f"MediaPipe Pose overlay  f={fi}", (12, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        vw.write(fr)
        fi += 1
    cap.release(); vw.release()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    out], check=True)
    os.remove(raw)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--date", default="20261102")
    ap.add_argument("--map", nargs="*", default=[], help="v5=/path/to.mp4 entries")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    mp4s = dict(kv.split("=", 1) for kv in a.map)
    made = []
    for vid in ["v1", "v2", "v3", "v4", "v5", "v6"]:
        vdir = os.path.join(a.data, vid)
        mp4 = mp4s.get(vid)
        if not mp4 or not os.path.exists(mp4):
            print(f"{vid}: mp4 not provided, skipped")
            continue
        p = build_proof(vid, vdir, mp4, a.out, a.date)
        if p:
            made.append(p); print("proof:", p)
        if vid == "v5":
            v = overlay_video(vdir, mp4, a.out, a.date)
            if v:
                made.append(v); print("video proof:", v)
    print(json.dumps({"proofs": made}, indent=1))


if __name__ == "__main__":
    main()
