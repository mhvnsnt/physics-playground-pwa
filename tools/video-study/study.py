#!/usr/bin/env python3
"""study.py - Physique Lab video-study pipeline.

Turns reference videos into structured, reusable data for the Physique Lab
labs (Face / Softbody / Funnel / Mocap / Jiggle / viewport modes).

Stages (each writes outputs + a <stage>.status.json into the video's data dir):
  probe       ffprobe metadata + sha256                -> meta.json
  scenes      PySceneDetect shot segmentation          -> scenes.json
  transcribe  faster-whisper speech-to-text            -> transcript.json/.txt
  ocr         EasyOCR on scene/key frames              -> ocr.json
  tags        open_clip zero-shot capability tags      -> tags.json
  pose        MediaPipe Pose landmarks (all frames)    -> landmarks.csv.gz, landmarks.json, pose.json
  dwpose      DWPose (ONNX) whole-body keypoints (V5)  -> keypoints_dwpose.json
  face        MediaPipe FaceMesh -> Live2D-style params-> face_params.csv.gz, face_params.json, face_landmarks_key.json
  flow        OpenCV Farneback motion stats per scene  -> flow.json
  bvh         MediaPipe world landmarks -> BVH         -> <vid>.bvh
  overlay     skeleton overlay preview stills (OpenCV) -> preview_overlay_*.png
  index       build INDEX.sqlite + index.json (run once, no --video needed)

Usage:
  python3 study.py --video PATH --id v5 --stage pose
  python3 study.py --video PATH --id v5 --stage all
  python3 study.py --stage index

Data dir default: <repo>/data/video-study (resolved relative to this file).
Work dir (frames, wav, overlay renders): --work or VIDEO_STUDY_WORK env,
default ~/workspace/video-study-build/work. Nothing large goes in the repo.
"""
import argparse, csv, gzip, hashlib, json, os, subprocess, sys, time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.normpath(os.path.join(HERE, "..", "..", "data", "video-study"))
DEFAULT_WORK = os.path.expanduser("~/workspace/video-study-build/work")

VIDEO_CATALOG = {
    "v1": {"capability": "Live2D/VTuber showcase: webcam face tracking driving Live2D parameters; blend-shape (shape key) authoring on a character model",
           "feeds": "Face lab (Live2D-style parameter panel)", "creator": "@rize2o (TikTok, via owner upload)"},
    "v2": {"capability": "Planar anatomy blockout sculpt turntable - simplified planar forms of a humanoid figure",
           "feeds": "Viewport clay/planar mode; model blockout reference", "creator": "@rosas.obj (TikTok, via owner upload)"},
    "v3": {"capability": "Blender tutorial: making a creature model's neck plates deform 'jigglier' - edit-mode deform, parenting, physics + collision setup",
           "feeds": "Softbody lab; Funnel lab; Blender 5 pipeline (tools/blender5)", "creator": "@professorcabbie (TikTok, via owner upload)"},
    "v4": {"capability": "Unreal Engine 5 realistic character animation screen-capture (fight/walk cycles in-engine)",
           "feeds": "Lighting/render target; Moveset lab reference", "creator": "@bilalfilms1 (TikTok, via owner upload)"},
    "v5": {"capability": "Real human aerial flip outdoors - full-body ballistic motion with landing impact; THE mocap subject",
           "feeds": "Mocap lab; Jiggle lab (spring-fit); Ragdoll lab", "creator": "@_lifewithlexx_0 (TikTok, via owner upload)"},
    "v6": {"capability": "Live2D Cubism editor close-up: eye blend-shape (shape key) mesh editing, lash/iris deformer work",
           "feeds": "Face lab (blend-shape authoring reference)", "creator": "@rize2o (TikTok, via owner upload)"},
}

CLIP_VOCAB = [
    "a person performing a flip or cartwheel in the air",
    "a person standing outdoors",
    "a 3d computer graphics software interface",
    "the blender 3d software interface",
    "an anime style character face",
    "face tracking or motion capture visualization",
    "a 3d model of a creature or monster",
    "a video game scene with realistic graphics",
    "two characters fighting in a video game",
    "a clay render of a human body sculpture",
    "a rotating 3d model turntable",
    "a close-up drawing of a human eye",
    "text or captions on a screen",
    "a software menu or parameter list",
    "a person talking to the camera",
    "a dark room with a computer monitor",
]

# ---------------------------------------------------------------- utilities

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1)

def status(vdir, stage, tool, state, **kw):
    s = {"stage": stage, "tool": tool, "status": state, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
    s.update(kw)
    write_json(os.path.join(vdir, f"{stage}.status.json"), s)
    log(f"{stage}: {state} {kw if kw else ''}")
    return s

def tool_version(modname):
    try:
        m = __import__(modname)
        return getattr(m, "__version__", "unknown")
    except Exception:
        return None

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def ffprobe(video):
    r = run(["ffprobe", "-v", "error", "-print_format", "json",
             "-show_format", "-show_streams", video])
    return json.loads(r.stdout)

def extract_frame(video, t, out, width=None):
    vf = f"scale={width}:-1" if width else "null"
    r = run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", video,
             "-frames:v", "1", "-vf", vf, out])
    return os.path.exists(out) and os.path.getsize(out) > 0

def scene_mid_frames(vdir, work, video, max_frames=24):
    """Return list of (t, frame_path) at scene midpoints (falls back to even sampling)."""
    scenes = []
    sj = os.path.join(vdir, "scenes.json")
    dur = None
    mj = os.path.join(vdir, "meta.json")
    if os.path.exists(mj):
        dur = json.load(open(mj))["duration_s"]
    if os.path.exists(sj):
        scenes = json.load(open(sj)).get("scenes", [])
    times = []
    if scenes:
        times = [ (s["start_s"] + s["end_s"]) / 2 for s in scenes ]
    if not times and dur:
        n = min(max_frames, max(1, int(dur // 3)))
        times = [ (i + 0.5) * dur / n for i in range(n) ]
    times = times[:max_frames]
    fdir = os.path.join(work, "frames")
    os.makedirs(fdir, exist_ok=True)
    out = []
    for t in times:
        p = os.path.join(fdir, f"t{t:07.2f}.jpg")
        if extract_frame(video, t, p):
            out.append((t, p))
    return out

# ---------------------------------------------------------------- stages

def stage_probe(a):
    info = ffprobe(a.video)
    fmt = info.get("format", {})
    vs = next((s for s in info["streams"] if s.get("codec_type") == "video"), {})
    aus = next((s for s in info["streams"] if s.get("codec_type") == "audio"), None)
    num, den = (vs.get("avg_frame_rate", "0/1").split("/") + ["1"])[:2]
    fps = float(num) / float(den) if float(den) else 0.0
    h = hashlib.sha256()
    with open(a.video, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    meta = {
        "id": a.id,
        "source": "owner upload (media_library) - not committed to repo",
        "sha256": h.hexdigest(),
        "bytes": os.path.getsize(a.video),
        "duration_s": round(float(fmt.get("duration", 0)), 3),
        "width": vs.get("width"), "height": vs.get("height"),
        "fps": round(fps, 3),
        "video_codec": vs.get("codec_name"),
        "audio_codec": aus.get("codec_name") if aus else None,
        "ffprobe": "ffmpeg/ffprobe (distro)",
        "catalog": VIDEO_CATALOG.get(a.id, {}),
    }
    write_json(os.path.join(a.vdir, "meta.json"), meta)
    return status(a.vdir, "probe", "ffprobe", "ok", duration_s=meta["duration_s"], fps=meta["fps"])

def stage_scenes(a):
    try:
        from scenedetect import detect, ContentDetector
    except Exception as e:
        return status(a.vdir, "scenes", "PySceneDetect", "blocked", error=f"import failed: {e}")
    pairs = detect(a.video, ContentDetector(threshold=27.0), show_progress=False)
    scenes = []
    for i, (s, e) in enumerate(pairs):
        scenes.append({"index": i, "start_s": round(s.get_seconds(), 3),
                       "end_s": round(e.get_seconds(), 3)})
    if not scenes:
        meta = json.load(open(os.path.join(a.vdir, "meta.json")))
        scenes = [{"index": 0, "start_s": 0.0, "end_s": meta["duration_s"]}]
    write_json(os.path.join(a.vdir, "scenes.json"),
               {"tool": "PySceneDetect ContentDetector(threshold=27)",
                "version": tool_version("scenedetect"), "scenes": scenes})
    return status(a.vdir, "scenes", "PySceneDetect", "ok", n_scenes=len(scenes))

def stage_transcribe(a):
    wav = os.path.join(a.work, "audio16k.wav")
    r = run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-vn", "-ac", "1", "-ar", "16000", wav])
    if not os.path.exists(wav):
        return status(a.vdir, "transcribe", "faster-whisper", "blocked", error="ffmpeg wav extract failed")
    try:
        from faster_whisper import WhisperModel
    except Exception as e:
        return status(a.vdir, "transcribe", "faster-whisper", "blocked", error=f"import failed: {e}")
    model_name = os.environ.get("WHISPER_MODEL", "base")
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    # Feed a numpy array, not the path: faster-whisper 1.2.1 decodes paths
    # via PyAV's av.open(..., metadata_errors=...) which PyAV >= 14 removed
    # (venv has av 19) - every path-based transcribe died on that kwarg.
    import wave as _wave
    import numpy as _np
    with _wave.open(wav, "rb") as _wf:
        _pcm = _np.frombuffer(_wf.readframes(_wf.getnframes()),
                              dtype=_np.int16).astype(_np.float32) / 32768.0
    segments, info = model.transcribe(_pcm, vad_filter=True)
    segs = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
            for s in segments if s.text.strip()]
    text = "\n".join(s["text"] for s in segs)
    write_json(os.path.join(a.vdir, "transcript.json"),
               {"tool": "faster-whisper", "version": tool_version("faster_whisper"),
                "model": model_name, "language": info.language,
                "language_probability": round(info.language_probability, 3),
                "segments": segs})
    with open(os.path.join(a.vdir, "transcript.txt"), "w") as f:
        f.write(text + ("\n" if text else ""))
    state = "ok" if segs else "no_speech"
    return status(a.vdir, "transcribe", "faster-whisper", state,
                  language=info.language, n_segments=len(segs))

def stage_ocr(a):
    engine_name, reader = None, None
    try:
        import easyocr
        reader = easyocr.Reader(["en"], gpu=False, verbose=False)
        engine_name = "EasyOCR"
    except Exception:
        try:
            from rapidocr_onnxruntime import RapidOCR
            reader = RapidOCR()
            engine_name = ("RapidOCR (ONNX substitute - EasyOCR/torch "
                           "unavailable on this VM)")
        except Exception as e:
            return status(a.vdir, "ocr", "EasyOCR", "blocked",
                          error=f"no OCR engine importable: {e}")
    frames = scene_mid_frames(a.vdir, a.work, a.video, max_frames=28)
    if a.id in ("v1", "v6"):  # parameter lists change often: denser sampling
        meta = json.load(open(os.path.join(a.vdir, "meta.json")))
        extra = []
        t = 1.0
        while t < meta["duration_s"] and len(extra) < 14:
            p = os.path.join(a.work, "frames", f"dense{t:07.2f}.jpg")
            if extract_frame(a.video, t, p):
                extra.append((t, p))
            t += 4.0
        frames = sorted(frames + extra)
    results = []
    for t, path in frames:
        lines = []
        if engine_name == "EasyOCR":
            raw = reader.readtext(path)
        else:
            out, _elapse = reader(path)
            raw = [(item[0], item[1], item[2]) for item in (out or [])]
        for box, text, conf in raw:
            if conf < 0.25 or not text.strip():
                continue
            lines.append({"text": text.strip(), "conf": round(float(conf), 3),
                          "box": [[round(float(x), 1), round(float(y), 1)] for x, y in box]})
        if lines:
            results.append({"t_s": round(t, 2), "lines": lines})
    write_json(os.path.join(a.vdir, "ocr.json"),
               {"tool": engine_name,
                "version": tool_version("easyocr" if engine_name == "EasyOCR"
                                        else "rapidocr_onnxruntime"),
                "frames": results})
    n = sum(len(r["lines"]) for r in results)
    return status(a.vdir, "ocr", engine_name, "ok" if results else "no_text",
                  frames_with_text=len(results), lines=n)

def _tags_onnx(a):
    """Zero-shot tagging with ONNX exports of CLIP ViT-B/32 (Xenova) -
    fallback when open_clip/torch are unavailable on this VM."""
    import re
    import onnxruntime as ort
    # a.work is the PER-VIDEO work dir (<work>/<id>); the shared model
    # store lives at its parent. Check both (this path bug kept the tags
    # stage "blocked" through three runs while the models sat on disk).
    need = ["text_model.onnx", "vision_model.onnx", "vocab.json", "merges.txt"]
    model_dir = None
    for cand in (os.path.join(a.work, "clip_onnx"),
                 os.path.join(os.path.dirname(a.work), "clip_onnx")):
        if all(os.path.exists(os.path.join(cand, f)) for f in need):
            model_dir = cand
            break
    if model_dir is None:
        return status(a.vdir, "tags", "open_clip", "blocked",
                      error="open_clip unavailable and ONNX CLIP models missing")
    frames = scene_mid_frames(a.vdir, a.work, a.video, max_frames=24)
    if not frames:
        return status(a.vdir, "tags", "open_clip", "blocked", error="no frames")
    vocab = json.load(open(os.path.join(model_dir, "vocab.json")))
    merges = [tuple(l.split()) for l in
              open(os.path.join(model_dir, "merges.txt")).read().splitlines()[1:]
              if l.strip()]
    ranks = {p: i for i, p in enumerate(merges)}
    byte_encoder = {}
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    byte_encoder = {b: chr(c) for b, c in zip(bs, cs)}

    def bpe(token):
        word = tuple("".join(byte_encoder[b] for b in token.encode("utf-8")))
        word = word[:-1] + (word[-1] + "</w>",)
        while len(word) > 1:
            pairs = {(word[i], word[i + 1]) for i in range(len(word) - 1)}
            bigram = min(pairs, key=lambda p: ranks.get(p, float("inf")))
            if bigram not in ranks:
                break
            first, second = bigram
            new_word, i = [], 0
            while i < len(word):
                try:
                    j = word.index(first, i)
                except ValueError:
                    new_word.extend(word[i:])
                    break
                new_word.extend(word[i:j])
                if word[j] == first and j < len(word) - 1 and word[j + 1] == second:
                    new_word.append(first + second)
                    i = j + 2
                else:
                    new_word.append(word[j])
                    i = j + 1
            word = tuple(new_word)
        return [vocab[w] for w in word if w in vocab]

    def encode_text(text):
        ids = [49406]
        for tok in re.findall(r"[a-z0-9]+|[^\sa-z0-9]+", text.lower()):
            ids.extend(bpe(tok))
        ids = ids[:76] + [49407]
        return ids + [0] * (77 - len(ids))

    from PIL import Image
    mean = np.array([0.48145466, 0.4578275, 0.40821073], np.float32)
    std = np.array([0.26862954, 0.26130258, 0.27577711], np.float32)

    def preprocess(path):
        img = Image.open(path).convert("RGB")
        w, h = img.size
        s = 224 / min(w, h)
        img = img.resize((round(w * s), round(h * s)), Image.BICUBIC)
        w, h = img.size
        x, y = (w - 224) // 2, (h - 224) // 2
        img = img.crop((x, y, x + 224, y + 224))
        arr = np.asarray(img, np.float32) / 255.0
        arr = (arr - mean) / std
        return arr.transpose(2, 0, 1)[None]

    tsess = ort.InferenceSession(os.path.join(model_dir, "text_model.onnx"),
                                 providers=["CPUExecutionProvider"])
    vsess = ort.InferenceSession(os.path.join(model_dir, "vision_model.onnx"),
                                 providers=["CPUExecutionProvider"])
    tin = tsess.get_inputs()[0].name
    vin = vsess.get_inputs()[0].name

    def embed(sess, inp, arr):
        out = sess.run(None, {inp: arr})[0]
        out = np.asarray(out, np.float32)
        if out.ndim == 3:
            out = out[:, 0, :]
        return out / (np.linalg.norm(out, axis=-1, keepdims=True) + 1e-9)

    text_ids = np.array([encode_text(t) for t in CLIP_VOCAB], np.int64)
    tf = embed(tsess, tin, text_ids)
    per_frame, agg = [], {}
    for t, path in frames:
        imf = embed(vsess, vin, preprocess(path))
        sims = (imf @ tf.T)[0]
        probs = np.exp(100.0 * sims - (100.0 * sims).max())
        probs = probs / probs.sum()
        top = sorted(zip(CLIP_VOCAB, probs.tolist()), key=lambda kv: -kv[1])[:5]
        per_frame.append({"t_s": round(t, 2),
                          "tags": [{"label": l, "score": round(s, 4)} for l, s in top]})
        for l, s in top:
            agg[l] = max(agg.get(l, 0.0), s)
    ranked = sorted(agg.items(), key=lambda kv: -kv[1])
    write_json(os.path.join(a.vdir, "tags.json"),
               {"tool": "CLIP ViT-B-32 via ONNX (Xenova exports of clip-vit-base-patch32; substitute "
                        "for open_clip - torch unavailable on this VM)",
                "vocab": CLIP_VOCAB,
                "aggregate_top": [{"label": l, "max_score": round(s, 4)}
                                  for l, s in ranked[:8]],
                "per_frame": per_frame})
    return status(a.vdir, "tags", "open_clip(onnx-substitute)", "ok",
                  frames=len(frames),
                  top_label=ranked[0][0] if ranked else None)


def stage_tags(a):
    try:
        import open_clip, torch
        from PIL import Image
    except Exception:
        return _tags_onnx(a)
    frames = scene_mid_frames(a.vdir, a.work, a.video, max_frames=24)
    if not frames:
        return status(a.vdir, "tags", "open_clip", "blocked", error="no frames")
    model, _, preprocess = open_clip.create_model_and_transforms(
        "ViT-B-32", pretrained="laion2b_s34b_b79k")
    tokenizer = open_clip.get_tokenizer("ViT-B-32")
    model.eval()
    text = tokenizer(CLIP_VOCAB)
    with torch.no_grad():
        tf = model.encode_text(text); tf /= tf.norm(dim=-1, keepdim=True)
    per_frame, agg = [], {}
    for t, path in frames:
        img = preprocess(Image.open(path)).unsqueeze(0)
        with torch.no_grad():
            imf = model.encode_image(img); imf /= imf.norm(dim=-1, keepdim=True)
            probs = (100.0 * imf @ tf.T).softmax(dim=-1)[0]
        top = sorted(zip(CLIP_VOCAB, probs.tolist()), key=lambda kv: -kv[1])[:5]
        per_frame.append({"t_s": round(t, 2),
                          "tags": [{"label": l, "score": round(s, 4)} for l, s in top]})
        for l, s in top:
            agg[l] = max(agg.get(l, 0.0), s)
    ranked = sorted(agg.items(), key=lambda kv: -kv[1])
    write_json(os.path.join(a.vdir, "tags.json"),
               {"tool": "open_clip ViT-B-32 (laion2b_s34b_b79k)",
                "version": tool_version("open_clip"),
                "vocab": CLIP_VOCAB,
                "aggregate_top": [{"label": l, "max_score": round(s, 4)} for l, s in ranked[:8]],
                "per_frame": per_frame})
    return status(a.vdir, "tags", "open_clip", "ok", frames=len(frames),
                  top_label=ranked[0][0] if ranked else None)

# ------------------------------------------------------- landmark helpers

POSE_CONNECTIONS = [(0, 1), (1, 2), (2, 3), (3, 7), (0, 4), (4, 5), (5, 6), (6, 8),
                    (9, 10), (11, 12), (11, 13), (13, 15), (15, 17), (15, 19),
                    (15, 21), (17, 19), (12, 14), (14, 16), (16, 18), (16, 20),
                    (16, 22), (18, 20), (11, 23), (12, 24), (23, 24), (23, 25),
                    (24, 26), (25, 27), (26, 28), (27, 29), (28, 30), (29, 31),
                    (30, 32), (27, 31), (28, 32)]

POSE_LANDMARK_NAMES = [
    "nose", "left_eye_inner", "left_eye", "left_eye_outer", "right_eye_inner",
    "right_eye", "right_eye_outer", "left_ear", "right_ear", "mouth_left",
    "mouth_right", "left_shoulder", "right_shoulder", "left_elbow",
    "right_elbow", "left_wrist", "right_wrist", "left_pinky", "right_pinky",
    "left_index", "right_index", "left_thumb", "right_thumb", "left_hip",
    "right_hip", "left_knee", "right_knee", "left_ankle", "right_ankle",
    "left_heel", "right_heel", "left_foot_index", "right_foot_index",
]

def stage_flow(a):
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    scenes = (load_json(os.path.join(a.vdir, "scenes.json")) or {}).get("scenes", [])
    step = max(1, int(round(fps / 2)))  # sample motion at 2 Hz
    prev, samples, fi = None, [], -1
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        fi += 1
        if fi % step:
            continue
        h, w = frame.shape[:2]
        small = cv2.resize(frame, (w // 2, h // 2))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        if prev is not None:
            flow = cv2.calcOpticalFlowFarneback(prev, gray, None, 0.5, 3, 15,
                                                3, 5, 1.2, 0)
            mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            samples.append({"frame": fi, "t": round(fi / fps, 3),
                            "mean_mag": round(float(mag.mean()), 3),
                            "p95_mag": round(float(np.percentile(mag, 95)), 3)})
        prev = gray
    cap.release()
    for s in scenes:
        seg = [x for x in samples if s["start_s"] <= x["t"] < s["end_s"]]
        if seg:
            s["flow_mean_mag"] = round(float(np.mean([x["mean_mag"] for x in seg])), 3)
            s["flow_peak_mag"] = round(float(np.max([x["mean_mag"] for x in seg])), 3)
    write_json(os.path.join(a.vdir, "flow.json"),
               {"tool": "OpenCV Farneback (2 Hz, half-res)", "samples": samples,
                "scenes": scenes})
    peak = max((x["mean_mag"] for x in samples), default=0.0)
    return status(a.vdir, "flow", "OpenCV", "ok", samples=len(samples),
                  peak_mean_mag=peak)


def _model_path(name):
    """Locate a MediaPipe .task model: env dir, ./models next to study.py,
    or this lane's build dir."""
    cands = []
    if os.environ.get("VIDEO_STUDY_MODEL_DIR"):
        cands.append(os.path.join(os.environ["VIDEO_STUDY_MODEL_DIR"], name))
    cands.append(os.path.join(HERE, "models", name))
    cands.append(os.path.expanduser(
        os.path.join("~", "workspace", "video-study-build", "models", name)))
    for c in cands:
        if os.path.exists(c):
            return c
    raise FileNotFoundError(f"MediaPipe model {name} not found in {cands}")


def stage_pose(a):
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    model = (_model_path("pose_landmarker_full.task")
             if os.path.exists(os.path.join(os.path.dirname(
                 _model_path("pose_landmarker_lite.task")),
                 "pose_landmarker_full.task"))
             else _model_path("pose_landmarker_lite.task"))
    opts = mp_vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model),
        running_mode=mp_vision.RunningMode.VIDEO)
    landmarker = mp_vision.PoseLandmarker.create_from_options(opts)
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    csv_path = os.path.join(a.vdir, "landmarks.csv.gz")
    viewer_frames, detected = [], 0
    with gzip.open(csv_path, "wt", newline="") as gz:
        w = csv.writer(gz)
        w.writerow(["frame", "t", "lm", "name", "x", "y", "z", "vis",
                    "wx", "wy", "wz"])
        fi = -1
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            fi += 1
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            res = landmarker.detect_for_video(img, int(round(fi * 1000.0 / fps)))
            if res.pose_landmarks:
                detected += 1
                lms = res.pose_landmarks[0]
                wlms = res.pose_world_landmarks[0]
                viewer_frames.append([[round(p.x, 4), round(p.y, 4)] for p in lms])
                for i, (p, wp) in enumerate(zip(lms, wlms)):
                    w.writerow([fi, round(fi / fps, 3), i,
                                POSE_LANDMARK_NAMES[i],
                                round(p.x, 5), round(p.y, 5), round(p.z, 5),
                                round(p.visibility or 0.0, 4),
                                round(wp.x, 5), round(wp.y, 5), round(wp.z, 5)])
            else:
                viewer_frames.append(None)
    cap.release()
    landmarker.close()
    share = (detected / total) if total else 0.0
    write_json(os.path.join(a.vdir, "landmarks.json"),
               {"fps": fps, "model": os.path.basename(model),
                "frames": viewer_frames})
    write_json(os.path.join(a.vdir, "pose.json"),
               {"tool": f"MediaPipe Tasks PoseLandmarker "
                        f"({os.path.basename(model)}), mediapipe VIDEO mode",
                "frames_total": total, "frames_detected": detected,
                "detection_share": round(share, 4)})
    status = "ok" if share > 0.5 else ("sparse" if detected else "no_detection")
    return status, {"detected": detected, "total": total,
                    "share": round(share, 3)}


def load_json(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception:
        return None


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def dist(pts, i, j):
    import numpy as np
    return float(np.linalg.norm(np.array(pts[i]) - np.array(pts[j])))


# ---------------------------------------------------------------- dwpose

def _get_dwpose_models(work):
    from huggingface_hub import hf_hub_download
    mdir = os.path.join(work, "dwpose_models")
    os.makedirs(mdir, exist_ok=True)
    out = {}
    for name, fname in (("det", "yolox_l.onnx"), ("pose", "dw-ll_ucoco_384.onnx")):
        p = os.path.join(mdir, fname)
        if not os.path.exists(p):
            hf_hub_download("yzd-v/DWPose", fname, local_dir=mdir)
        out[name] = p
    return out


def _yolox_detect(sess, frame):
    """YOLOX raw-head decode: the yzd-v export emits undecoded grid
    predictions [8400, 85] = (dx, dy, log_w, log_h, objectness, 80 class
    scores) over strides 8/16/32. Decode: centre = (d + grid) * stride,
    size = exp(log) * stride."""
    import numpy as np
    h, w = frame.shape[:2]
    scale = 640 / max(h, w)
    nh, nw = int(h * scale), int(w * scale)
    canvas = np.full((640, 640, 3), 114, np.uint8)
    canvas[:nh, :nw] = cv2.resize(frame, (nw, nh))
    blob = canvas.transpose(2, 0, 1)[None].astype(np.float32)
    out = sess.run(None, {sess.get_inputs()[0].name: blob})[0][0]
    if out.ndim != 2 or out.shape[1] < 85:
        return None
    boxes, scores = [], []
    idx = 0
    for s in (8, 16, 32):
        g = 640 // s
        grid = out[idx:idx + g * g].reshape(g, g, 85)
        idx += g * g
        gy, gx = np.mgrid[0:g, 0:g]
        cx = (grid[..., 0] + gx) * s
        cy = (grid[..., 1] + gy) * s
        bw = np.exp(np.clip(grid[..., 2], -6, 6)) * s
        bh = np.exp(np.clip(grid[..., 3], -6, 6)) * s
        sc = grid[..., 4] * grid[..., 5:].max(axis=-1)
        cls = grid[..., 5:].argmax(axis=-1)
        m = (sc > 0.35) & (cls == 0)
        if m.any():
            boxes.append(np.stack([cx[m] - bw[m] / 2, cy[m] - bh[m] / 2,
                                   cx[m] + bw[m] / 2, cy[m] + bh[m] / 2], axis=1))
            scores.append(sc[m])
    if not boxes:
        return None
    boxes = np.concatenate(boxes) / scale
    scores = np.concatenate(scores)
    return boxes[int(np.argmax(scores))].tolist()


def _dwpose_frame(sess, frame, bbox):
    import numpy as np
    h_img, w_img = frame.shape[:2]
    x1, y1, x2, y2 = bbox
    bw, bh = x2 - x1, y2 - y1
    cx, cy = x1 + bw / 2, y1 + bh / 2
    bw = max(bw, bh * 0.75) * 1.25
    bh = bw / 0.75
    x1, y1 = cx - bw / 2, cy - bh / 2
    x2, y2 = cx + bw / 2, cy + bh / 2
    crop = cv2.resize(frame[int(max(0, y1)):int(min(h_img, y2)),
                            int(max(0, x1)):int(min(w_img, x2))], (288, 384))
    blob = crop.transpose(2, 0, 1)[None].astype(np.float32)
    blob = (blob - np.array([123.675, 116.28, 103.53], np.float32).reshape(1, 3, 1, 1)) / \
           np.array([58.395, 57.12, 57.375], np.float32).reshape(1, 3, 1, 1)
    simcc_x, simcc_y = sess.run(None, {sess.get_inputs()[0].name: blob})
    xs = simcc_x[0].argmax(axis=1) / 2.0
    ys = simcc_y[0].argmax(axis=1) / 2.0
    cs = np.minimum(simcc_x[0].max(axis=1), simcc_y[0].max(axis=1))
    px = x1 + xs / 288.0 * bw
    py = y1 + ys / 384.0 * bh
    return [[round(float(a), 1), round(float(b), 1), round(float(c), 3)]
            for a, b, c in zip(px, py, cs)]


# ---------------------------------------------------------------- bvh math

BVH_JOINTS = {
    "Hips": (23, 24), "Spine": ("L", 11, 12, 23, 24, 0.33), "Chest": ("L", 11, 12, 23, 24, 0.66),
    "Neck": ("L", 11, 12, 23, 24, 0.92), "Head": 0,
    "LeftShoulder": 11, "LeftArm": 13, "LeftForeArm": 15, "LeftHand": 19,
    "RightShoulder": 12, "RightArm": 14, "RightForeArm": 16, "RightHand": 20,
    "LeftUpLeg": 23, "LeftLeg": 25, "LeftFoot": 27, "LeftToeBase": 31,
    "RightUpLeg": 24, "RightLeg": 26, "RightFoot": 28, "RightToeBase": 32,
}
BVH_PARENT = {
    "Hips": None, "Spine": "Hips", "Chest": "Spine", "Neck": "Chest",
    "Head": "Neck", "LeftShoulder": "Chest", "LeftArm": "LeftShoulder",
    "LeftForeArm": "LeftArm", "LeftHand": "LeftForeArm",
    "RightShoulder": "Chest", "RightArm": "RightShoulder",
    "RightForeArm": "RightArm", "RightHand": "RightForeArm",
    "LeftUpLeg": "Hips", "LeftLeg": "LeftUpLeg", "LeftFoot": "LeftLeg",
    "LeftToeBase": "LeftFoot", "RightUpLeg": "Hips", "RightLeg": "RightUpLeg",
    "RightFoot": "RightLeg", "RightToeBase": "RightFoot",
}
BVH_CHILD = {}
for _n, _p in BVH_PARENT.items():
    if _p:
        BVH_CHILD.setdefault(_p, []).append(_n)
BVH_BASIS = {"Hips", "Chest"}


def _joint_positions(wld, img, W, H):
    import numpy as np
    lh, rh = wld[23], wld[24]
    hip_mid = (lh + rh) / 2
    ls, rs = wld[11], wld[12]
    sho_mid = (ls + rs) / 2
    J = {}
    for name, spec in BVH_JOINTS.items():
        if isinstance(spec, tuple) and spec and spec[0] == "L":
            _, a, b, c, d, t = spec
            J[name] = ((wld[a] + wld[b]) / 2) * t + hip_mid * (1 - t) + \
                      (sho_mid - hip_mid) * 0  # lerp hip->shoulder line
            base = hip_mid + (sho_mid - hip_mid) * t
            J[name] = base
        elif isinstance(spec, tuple):
            J[name] = (wld[spec[0]] + wld[spec[1]]) / 2
        else:
            J[name] = wld[spec].copy()
    # root translation estimate: hip image position scaled by world torso
    torso_w = float(np.linalg.norm(sho_mid - hip_mid)) or 0.5
    hip_img = ((img[23][0] + img[24][0]) / 2, (img[23][1] + img[24][1]) / 2)
    cx = (hip_img[0] - 0.5) * W / H * torso_w * 1.6
    cy = -(hip_img[1] - 0.5) * torso_w * 1.6
    root = np.array([cx, cy + torso_w * 2.2, 0.0])
    return J, root


def _q_norm(q):
    import numpy as np
    return q / (np.linalg.norm(q) + 1e-12)


def _q_from_to(a, b):
    import numpy as np
    a = a / (np.linalg.norm(a) + 1e-12)
    b = b / (np.linalg.norm(b) + 1e-12)
    d = float(np.dot(a, b))
    if d < -0.9999:
        axis = np.cross([1.0, 0, 0], a)
        if np.linalg.norm(axis) < 1e-6:
            axis = np.cross([0, 1.0, 0], a)
        axis /= np.linalg.norm(axis)
        return np.array([0.0, *axis])
    axis = np.cross(a, b)
    return _q_norm(np.array([1.0 + d, *axis]))


def _q_mul(p, q):
    import numpy as np
    pw, px, py, pz = p
    qw, qx, qy, qz = q
    return np.array([pw * qw - px * qx - py * qy - pz * qz,
                     pw * qx + px * qw + py * qz - pz * qy,
                     pw * qy - px * qz + py * qw + pz * qx,
                     pw * qz + px * qy - py * qx + pz * qw])


def _q_inv(q):
    return np.array([q[0], -q[1], -q[2], -q[3]])


def _q_to_mat(q):
    import numpy as np
    w, x, y, z = _q_norm(q)
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _mat_to_euler_zxy(R):
    import numpy as np
    sx = np.clip(-R[1, 2], -1, 1)
    x = np.degrees(np.arcsin(sx))
    y = np.degrees(np.arctan2(R[0, 2], R[2, 2]))
    z = np.degrees(np.arctan2(R[1, 0], R[1, 1]))
    return x, y, z


def _basis_mat(x_dir, y_dir):
    import numpy as np
    x = x_dir / (np.linalg.norm(x_dir) + 1e-9)
    y0 = y_dir / (np.linalg.norm(y_dir) + 1e-9)
    z = np.cross(x, y0); z /= (np.linalg.norm(z) + 1e-9)
    y = np.cross(z, x)
    return np.column_stack([x, y, z])


def _mat_to_quat(M):
    import numpy as np
    tr = np.trace(M)
    if tr > 0:
        s = np.sqrt(tr + 1.0) * 2
        q = np.array([0.25 * s, (M[2, 1] - M[1, 2]) / s,
                      (M[0, 2] - M[2, 0]) / s, (M[1, 1] - M[0, 1]) / s])
    elif M[0, 0] > M[1, 1] and M[0, 0] > M[2, 2]:
        s = np.sqrt(1.0 + M[0, 0] - M[1, 1] - M[2, 2]) * 2
        q = np.array([(M[2, 1] - M[1, 2]) / s, 0.25 * s,
                      (M[0, 1] + M[1, 0]) / s, (M[0, 2] + M[2, 0]) / s])
    elif M[1, 1] > M[2, 2]:
        s = np.sqrt(1.0 + M[1, 1] - M[0, 0] - M[2, 2]) * 2
        q = np.array([(M[0, 2] - M[2, 0]) / s, (M[0, 1] + M[1, 0]) / s,
                      0.25 * s, (M[1, 2] + M[2, 1]) / s])
    else:
        s = np.sqrt(1.0 + M[2, 2] - M[0, 0] - M[1, 1]) * 2
        q = np.array([(M[1, 0] - M[0, 1]) / s, (M[0, 2] + M[2, 0]) / s,
                      (M[1, 2] + M[2, 1]) / s, 0.25 * s])
    return _q_norm(q)


def stage_dwpose(a):
    if a.id != "v5":
        return status(a.vdir, "dwpose", "DWPose (ONNX)", "not_applicable",
                      note="DWPose pass is scoped to the V5 mocap subject")
    try:
        import cv2, onnxruntime as ort
    except Exception as e:
        return status(a.vdir, "dwpose", "DWPose (ONNX)", "blocked", error=f"import failed: {e}")
    try:
        models = _get_dwpose_models(a.work)
    except Exception as e:
        return status(a.vdir, "dwpose", "DWPose (ONNX)", "blocked", error=f"model download failed: {e}")
    det = ort.InferenceSession(models["det"], providers=["CPUExecutionProvider"])
    pose = ort.InferenceSession(models["pose"], providers=["CPUExecutionProvider"])
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frames_out = []; total = 0; detected = 0; bbox = None
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if total % 15 == 0 or bbox is None:
            nb = _yolox_detect(det, frame)
            if nb:
                bbox = nb
        kps = _dwpose_frame(pose, frame, bbox) if bbox else None
        if kps:
            detected += 1
        frames_out.append({"frame": total, "t_s": round(total / fps, 3), "keypoints": kps})
        total += 1
    cap.release()
    write_json(os.path.join(a.vdir, "keypoints_dwpose.json"),
               {"tool": "DWPose dw-ll_ucoco_384 + YOLOX-l (ONNX, onnxruntime)",
                "version": tool_version("onnxruntime"),
                "format": "COCO-WholeBody 133 keypoints [x_px, y_px, conf]",
                "fps": fps, "frames": frames_out})
    return status(a.vdir, "dwpose", "DWPose (ONNX)",
                  "ok" if detected > total * 0.5 else "sparse",
                  frames=total, detected=detected)

# ---------------------------------------------------------------- face

FACEMESH_LEFT_EYE = [33, 160, 158, 133, 153, 144]
FACEMESH_RIGHT_EYE = [362, 385, 387, 263, 373, 380]


def _ear(pts, idx):
    import numpy as np
    p = [np.array(pts[i]) for i in idx]
    return float((np.linalg.norm(p[1] - p[5]) + np.linalg.norm(p[2] - p[4])) /
                 (2.0 * np.linalg.norm(p[0] - p[3]) + 1e-9))


def _matrix_euler_deg(M):
    """Pitch/yaw/roll (deg) from a 4x4 facial transformation matrix,
    R = Ry(yaw) @ Rx(pitch) @ Rz(roll) convention."""
    import numpy as np
    R = np.asarray(M, dtype=float)[:3, :3]
    pitch = np.degrees(np.arctan2(-R[1, 2], np.hypot(R[1, 0], R[1, 1])))
    yaw = np.degrees(np.arctan2(R[0, 2], R[2, 2]))
    roll = np.degrees(np.arctan2(R[1, 0], R[1, 1]))
    return float(pitch), float(yaw), float(roll)


def stage_face(a):
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    model = _model_path("face_landmarker.task")
    opts = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model),
        running_mode=mp_vision.RunningMode.VIDEO,
        output_face_blendshapes=True,
        output_facial_transformation_matrixes=True,
        num_faces=1)
    landmarker = mp_vision.FaceLandmarker.create_from_options(opts)
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    scenes = load_json(os.path.join(a.vdir, "scenes.json")) or {"scenes": []}
    key_times = [(s["start_s"] + s["end_s"]) / 2 for s in scenes.get("scenes", [])]
    key_frames = {int(round(t * fps)) for t in key_times}
    viewer, key_landmarks, detected = [], {}, 0
    bs_names = None
    with gzip.open(os.path.join(a.vdir, "face_params.csv.gz"), "wt", newline="") as gz,             gzip.open(os.path.join(a.vdir, "blendshapes.csv.gz"), "wt", newline="") as bgz:
        w = csv.writer(gz)
        w.writerow(["frame", "t", "ear_l", "ear_r", "mouth_open", "mouth_width",
                    "brow_inner_up", "angle_x", "angle_y", "angle_z",
                    "l2d_angle_x", "l2d_angle_y", "l2d_angle_z", "l2d_eye_open_l",
                    "l2d_eye_open_r", "l2d_mouth_open", "l2d_mouth_form",
                    "l2d_brow_y"])
        bw = None
        fi = -1
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            fi += 1
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            res = landmarker.detect_for_video(img, int(round(fi * 1000.0 / fps)))
            if not res.face_landmarks:
                viewer.append(None)
                continue
            detected += 1
            lms = res.face_landmarks[0]
            pts = [(p.x * W, p.y * H) for p in lms]
            ear_l, ear_r = _ear(pts, FACEMESH_LEFT_EYE), _ear(pts, FACEMESH_RIGHT_EYE)
            mouth_open = dist(pts, 13, 14) / max(dist(pts, 61, 291), 1e-6)
            mouth_width = dist(pts, 61, 291) / max(dist(pts, 33, 263), 1e-6)
            bs = {}
            if res.face_blendshapes:
                cats = res.face_blendshapes[0]
                bs = {c.category_name: round(float(c.score), 4) for c in cats}
                if bw is None:
                    bs_names = sorted(bs.keys())
                    bw = csv.writer(bgz)
                    bw.writerow(["frame", "t"] + bs_names)
                bw.writerow([fi, round(fi / fps, 3)] + [bs.get(n, 0.0) for n in bs_names])
            pitch = yaw = roll = 0.0
            if res.facial_transformation_matrixes is not None and                     len(res.facial_transformation_matrixes):
                pitch, yaw, roll = _matrix_euler_deg(
                    res.facial_transformation_matrixes[0])
            brow = bs.get("browInnerUp", 0.0)
            row = {"frame": fi, "t": round(fi / fps, 3),
                   "ear_l": round(ear_l, 4), "ear_r": round(ear_r, 4),
                   "mouth_open": round(mouth_open, 4),
                   "mouth_width": round(mouth_width, 4),
                   "brow_inner_up": round(brow, 4),
                   "angle_x": round(pitch, 2), "angle_y": round(yaw, 2),
                   "angle_z": round(roll, 2),
                   "l2d_angle_x": round(clamp(pitch, -30, 30), 2),
                   "l2d_angle_y": round(clamp(yaw, -30, 30), 2),
                   "l2d_angle_z": round(clamp(roll, -30, 30), 2),
                   "l2d_eye_open_l": round(1.0 - bs.get("eyeBlinkLeft", 0.0), 3),
                   "l2d_eye_open_r": round(1.0 - bs.get("eyeBlinkRight", 0.0), 3),
                   "l2d_mouth_open": round(bs.get("jawOpen", 0.0), 3),
                   "l2d_mouth_form": round(clamp(
                       (bs.get("mouthSmileLeft", 0.0) + bs.get("mouthSmileRight", 0.0)) / 2
                       - (bs.get("mouthFrownLeft", 0.0) + bs.get("mouthFrownRight", 0.0)) / 2,
                       -1, 1), 3),
                   "l2d_brow_y": round(clamp(brow * 2 - 0.5, -1, 1), 3),
                   "bs_eyeBlinkLeft": bs.get("eyeBlinkLeft"),
                   "bs_jawOpen": bs.get("jawOpen"),
                   "bs_mouthSmileLeft": bs.get("mouthSmileLeft")}
            w.writerow([row[k] for k in ["frame", "t", "ear_l", "ear_r",
                                         "mouth_open", "mouth_width",
                                         "brow_inner_up", "angle_x", "angle_y",
                                         "angle_z", "l2d_angle_x",
                                         "l2d_angle_y", "l2d_angle_z",
                                         "l2d_eye_open_l", "l2d_eye_open_r",
                                         "l2d_mouth_open", "l2d_mouth_form",
                                         "l2d_brow_y"]])
            viewer.append(row)
            if fi in key_frames:
                key_landmarks[str(fi)] = [[round(p.x, 4), round(p.y, 4)]
                                          for p in lms]
    cap.release()
    landmarker.close()
    write_json(os.path.join(a.vdir, "face_params.json"),
               {"fps": fps, "frames": viewer})
    write_json(os.path.join(a.vdir, "face_landmarks_key.json"), key_landmarks)
    share = (detected / total) if total else 0.0
    write_json(os.path.join(a.vdir, "face.json"),
               {"tool": "MediaPipe Tasks FaceLandmarker (478 landmarks, "
                        "52 ARKit blendshapes, transformation matrix)",
                "frames_total": total, "frames_detected": detected,
                "detection_share": round(share, 4),
                "blendshape_names": bs_names,
                "live2d_mapping": {
                    "ParamAngleX/Y/Z": "head pitch/yaw/roll clamped to +/-30",
                    "ParamEyeLOpen/ROpen": "1 - eyeBlinkLeft/Right blendshape",
                    "ParamMouthOpenY": "jawOpen blendshape",
                    "ParamMouthForm": "mean(mouthSmile) - mean(mouthFrown), -1..1",
                    "ParamBrowY": "browInnerUp remapped"}})
    status = "ok" if share > 0.3 else ("sparse" if detected else "no_detection")
    return status, {"detected": detected, "total": total,
                    "share": round(share, 3),
                    "blendshapes": len(bs_names or [])}


def stage_hands(a):
    """Sampled HandLandmarker pass (every 15th frame): where are hands,
    which handedness. DWPose carries the dense hand keypoints for v5."""
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    model = _model_path("hand_landmarker.task")
    opts = mp_vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model),
        running_mode=mp_vision.RunningMode.VIDEO, num_hands=2,
        min_hand_detection_confidence=0.4)
    landmarker = mp_vision.HandLandmarker.create_from_options(opts)
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    samples, with_hands = [], 0
    fi = -1
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        fi += 1
        if fi % 15:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        res = landmarker.detect_for_video(img, int(round(fi * 1000.0 / fps)))
        hands = []
        if res.hand_landmarks:
            with_hands += 1
            for hi, lms in enumerate(res.hand_landmarks):
                hn = res.handedness[hi][0] if res.handedness else None
                hands.append({
                    "handedness": hn.category_name if hn else None,
                    "score": round(float(hn.score), 3) if hn else None,
                    "landmarks": [[round(p.x, 3), round(p.y, 3)] for p in lms]})
        samples.append({"frame": fi, "t": round(fi / fps, 3), "hands": hands})
    cap.release()
    landmarker.close()
    write_json(os.path.join(a.vdir, "hands.json"),
               {"tool": "MediaPipe Tasks HandLandmarker (sampled 1/15 frames)",
                "frames_sampled": len(samples), "frames_with_hands": with_hands,
                "samples": samples})
    return ("ok" if with_hands else "no_detection"), {
        "sampled": len(samples), "with_hands": with_hands}


def stage_bvh(a):
    import numpy as np
    src_csv = os.path.join(a.vdir, "landmarks.csv.gz")
    if not os.path.exists(src_csv):
        return status(a.vdir, "bvh", "study.py BVH writer", "blocked",
                      error="landmarks.csv.gz missing - run pose stage (or mocap lane) first")
    meta = json.load(open(os.path.join(a.vdir, "meta.json")))
    W, H, fps = meta["width"], meta["height"], meta["fps"] or 30.0
    frames = {}
    with gzip.open(src_csv, "rt") as gz:
        for row in csv.DictReader(gz):
            f = int(row["frame"])
            frames.setdefault(f, {"img": {}, "wld": {}})
            frames[f]["img"][int(row["lm"])] = (float(row["x"]), float(row["y"]), float(row["z"]))
            frames[f]["wld"][int(row["lm"])] = (float(row["wx"]), float(row["wy"]), float(row["wz"]))
    fidx = sorted(frames)
    if len(fidx) < 10:
        return status(a.vdir, "bvh", "study.py BVH writer", "blocked",
                      error=f"only {len(fidx)} detected frames")
    def arrays(f):
        img = np.array([frames[f]["img"][i] for i in range(33)])
        raw = np.array([frames[f]["wld"][i] for i in range(33)])
        # MediaPipe world landmarks: x image-right, y image-DOWN, z depth.
        # Convert to right-handed Y-up for BVH: (x, -y, z) - validated by
        # fk_check.py (FK error is the arbiter; see data/v5/fk_check.json).
        wld = np.stack([raw[:, 0], -raw[:, 1], raw[:, 2]], axis=1)
        return wld, img
    # rest pose = median joint positions over first 15 detected frames
    rest_J = {}
    roots = {}
    Js = {}
    for f in fidx:
        wld, img = arrays(f)
        J, root = _joint_positions(wld, img, W, H)
        Js[f] = J; roots[f] = root
    names = list(BVH_JOINTS.keys())
    rest = {n: np.median([Js[f][n] for f in fidx[:15]], axis=0) for n in names}
    offsets = {}
    for n in names:
        p = BVH_PARENT[n]
        offsets[n] = (rest[n] - rest[p]) if p else np.zeros(3)
    # per-frame world quaternions
    def world_quats(J):
        qw = {}
        for n in names:
            kids = BVH_CHILD.get(n, [])
            if n in BVH_BASIS:
                if n == "Hips":
                    x = J["RightUpLeg"] - J["LeftUpLeg"]; y = J["Chest"] - J["Hips"]
                    xr = rest["RightUpLeg"] - rest["LeftUpLeg"]; yr = rest["Chest"] - rest["Hips"]
                else:
                    x = (J["RightShoulder"] - J["LeftShoulder"])
                    y = J["Neck"] - J["Chest"]
                    xr = rest["RightShoulder"] - rest["LeftShoulder"]; yr = rest["Neck"] - rest["Chest"]
                # world DELTA orientation: current basis relative to rest basis
                qw[n] = _mat_to_quat(_basis_mat(x, y) @ _basis_mat(xr, yr).T)
            elif kids:
                c = kids[0]
                d0 = rest[c] - rest[n]; d1 = J[c] - J[n]
                qw[n] = _q_from_to(d0, d1)
            else:
                qw[n] = qw[BVH_PARENT[n]].copy() if BVH_PARENT[n] else np.array([1.0, 0, 0, 0])
        return qw
    rest_qw = world_quats(rest)
    lines = ["HIERARCHY"]
    def emit(name, depth):
        pad = "\t" * depth
        kw = "ROOT" if BVH_PARENT[name] is None else "JOINT"
        lines.append(f"{pad}{kw} {name}")
        lines.append(f"{pad}{{")
        off = offsets[name] * 100.0  # BVH in centimetres
        lines.append(f"{pad}\tOFFSET {off[0]:.3f} {off[1]:.3f} {off[2]:.3f}")
        if BVH_PARENT[name] is None:
            lines.append(f"{pad}\tCHANNELS 6 Xposition Yposition Zposition Zrotation Yrotation Xrotation")
        else:
            lines.append(f"{pad}\tCHANNELS 3 Zrotation Yrotation Xrotation")
        kids = BVH_CHILD.get(name, [])
        if not kids:
            lines.append(f"{pad}\tEnd Site")
            lines.append(f"{pad}\t{{")
            lines.append(f"{pad}\t\tOFFSET 0.000 8.000 0.000")
            lines.append(f"{pad}\t}}")
        for k in kids:
            emit(k, depth + 1)
        lines.append(f"{pad}}}")
    emit("Hips", 0)
    nframes = len(fidx)
    lines.append("MOTION")
    lines.append(f"Frames: {nframes}")
    lines.append(f"Frame Time: {1.0 / fps:.6f}")
    fk_err = []
    for f in fidx:
        qw = world_quats(Js[f])
        row = []
        root_cm = roots[f] * 100.0
        row += [f"{root_cm[0]:.3f}", f"{root_cm[1]:.3f}", f"{root_cm[2]:.3f}"]
        for n in names:
            p = BVH_PARENT[n]
            # qw[] are world DELTA orientations (identity at rest), so
            # local = inv(parent world delta) * world delta; root local = its delta.
            q_local = qw[n] if p is None else _q_mul(_q_inv(qw[p]), qw[n])
            e = _mat_to_euler_zxy(_q_to_mat(q_local))
            row += [f"{e[2]:.3f}", f"{e[1]:.3f}", f"{e[0]:.3f}"]  # Z, Y, X channel order
        lines.append(" ".join(row))
    bvh_path = os.path.join(a.vdir, f"{a.id}.bvh")
    with open(bvh_path, "w") as fo:
        fo.write("\n".join(lines) + "\n")
    write_json(os.path.join(a.vdir, "bvh.json"),
               {"tool": "study.py landmark->BVH (swing+bases rotations, ZXY channels, cm)",
                "frames": nframes, "fps": fps,
                "note": "Rotations are swing-only (no twist) except Hips/Chest which use full bases; root translation is estimated from image landmarks scaled by world torso length. Validate with blender_proof.py / fk_check."})
    return status(a.vdir, "bvh", "study.py BVH writer", "ok", frames=nframes)

# ---------------------------------------------------------------- overlay

def stage_overlay(a):
    try:
        import cv2
    except Exception as e:
        return status(a.vdir, "overlay", "OpenCV", "blocked", error=f"import failed: {e}")
    lj = os.path.join(a.vdir, "landmarks.json")
    if not os.path.exists(lj):
        return status(a.vdir, "overlay", "OpenCV", "blocked", error="landmarks.json missing")
    data = json.load(open(lj))
    frames, fps = data["frames"], data["fps"]
    meta = json.load(open(os.path.join(a.vdir, "meta.json")))
    try:
        conns = POSE_CONNECTIONS
    except Exception:
        conns = []
    times = [0.15, 0.4, 0.65, 0.9]
    made = []
    cap = cv2.VideoCapture(a.video)
    for i, frac in enumerate(times):
        fi = int(frac * (len(frames) - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, img = cap.read()
        if not ok:
            continue
        pts = frames[fi]
        if pts:
            Hh, Ww = img.shape[:2]
            for c in conns:
                p1, p2 = pts[c[0]], pts[c[1]]
                cv2.line(img, (int(p1[0] * Ww), int(p1[1] * Hh)),
                         (int(p2[0] * Ww), int(p2[1] * Hh)), (0, 255, 120), 2)
            for p in pts:
                cv2.circle(img, (int(p[0] * Ww), int(p[1] * Hh)), 3, (0, 200, 255), -1)
        out = os.path.join(a.vdir, f"preview_overlay_{i + 1}.png")
        cv2.imwrite(out, img)
        made.append(os.path.basename(out))
    cap.release()
    return status(a.vdir, "overlay", "OpenCV", "ok" if made else "no_frames", files=made)

# ---------------------------------------------------------------- index

def stage_index(a):
    import sqlite3
    root = a.data
    idx = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S"), "videos": []}
    db_path = os.path.join(root, "INDEX.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    db = sqlite3.connect(db_path)
    db.executescript("""
    CREATE TABLE videos (id TEXT PRIMARY KEY, capability TEXT, feeds TEXT, creator TEXT,
                         duration_s REAL, fps REAL, width INT, height INT, sha256 TEXT);
    CREATE TABLE scenes (video_id TEXT, idx INT, start_s REAL, end_s REAL,
                         top_tag TEXT, top_tag_score REAL, mean_flow REAL);
    CREATE TABLE transcript_segments (video_id TEXT, start_s REAL, end_s REAL, text TEXT);
    CREATE TABLE ocr_lines (video_id TEXT, t_s REAL, text TEXT, conf REAL);
    """)
    for vid in sorted(VIDEO_CATALOG):
        vdir = os.path.join(root, vid)
        if not os.path.isdir(vdir):
            continue
        def load(name):
            p = os.path.join(vdir, name)
            return json.load(open(p)) if os.path.exists(p) else None
        meta = load("meta.json") or {}
        scenes = (load("scenes.json") or {}).get("scenes", [])
        tags = load("tags.json") or {}
        flow = load("flow.json") or {}
        trans = load("transcript.json") or {}
        ocr = load("ocr.json") or {}
        pose = load("pose.json") or {}
        face_status = load("face.status.json") or {}
        tag_by_scene = {}
        for pf in tags.get("per_frame", []):
            if pf["tags"]:
                tag_by_scene[pf["t_s"]] = pf["tags"][0]
        flow_by_scene = {s["index"]: s for s in flow.get("per_scene", [])}
        scene_rows = []
        for s in scenes:
            mid = (s["start_s"] + s["end_s"]) / 2
            best_t, best = None, {"label": None, "score": None}
            for t, tg in tag_by_scene.items():
                if best_t is None or abs(t - mid) < abs(best_t - mid):
                    best_t, best = t, tg
            fl = flow_by_scene.get(s["index"], {})
            scene_rows.append({**s, "top_tag": best["label"], "top_tag_score": best["score"],
                               "mean_flow": fl.get("mean_flow")})
            db.execute("INSERT INTO scenes VALUES (?,?,?,?,?,?,?)",
                       (vid, s["index"], s["start_s"], s["end_s"],
                        best["label"], best["score"], fl.get("mean_flow")))
        for seg in trans.get("segments", []):
            db.execute("INSERT INTO transcript_segments VALUES (?,?,?,?)",
                       (vid, seg["start"], seg["end"], seg["text"]))
        for fr in ocr.get("frames", []):
            for ln in fr["lines"]:
                db.execute("INSERT INTO ocr_lines VALUES (?,?,?,?)",
                           (vid, fr["t_s"], ln["text"], ln["conf"]))
        cat = VIDEO_CATALOG[vid]
        db.execute("INSERT INTO videos VALUES (?,?,?,?,?,?,?,?,?)",
                   (vid, cat["capability"], cat["feeds"], cat.get("creator"),
                    meta.get("duration_s"), meta.get("fps"), meta.get("width"),
                    meta.get("height"), meta.get("sha256")))
        stages = {}
        for st in ["probe", "scenes", "transcribe", "ocr", "tags", "pose", "dwpose",
                   "face", "flow", "bvh", "overlay"]:
            s = load(f"{st}.status.json")
            if s:
                stages[st] = s["status"]
        idx["videos"].append({
            "id": vid, **cat, "meta": {k: meta.get(k) for k in
            ("duration_s", "fps", "width", "height", "sha256", "bytes")},
            "stages": stages, "scenes": scene_rows,
            "transcript_segments": len(trans.get("segments", [])),
            "ocr_lines": sum(len(f["lines"]) for f in ocr.get("frames", [])),
            "pose_coverage": pose.get("coverage"),
            "face_status": face_status.get("status"),
            "aggregate_tags": tags.get("aggregate_top", []),
        })
    db.commit(); db.close()
    write_json(os.path.join(root, "index.json"), idx)
    return status(root, "index", "sqlite3+json", "ok", videos=len(idx["videos"]))

# ---------------------------------------------------------------- main

STAGES = {"probe": stage_probe, "scenes": stage_scenes,
          "transcribe": stage_transcribe, "ocr": stage_ocr, "tags": stage_tags,
          "pose": stage_pose, "dwpose": stage_dwpose, "face": stage_face,
    "hands": stage_hands,
          "flow": stage_flow, "bvh": stage_bvh, "overlay": stage_overlay}
ALL_ORDER = ["probe", "scenes", "transcribe", "ocr", "tags", "flow",
             "pose", "face", "dwpose", "bvh", "overlay"]

def main():
    ap = argparse.ArgumentParser(description="Physique Lab video-study pipeline")
    ap.add_argument("--video", help="path to the mp4")
    ap.add_argument("--id", help="video id (v1..v6)")
    ap.add_argument("--stage", required=True,
                    help="one of: " + ", ".join(list(STAGES) + ["all", "index"]))
    ap.add_argument("--data", default=DEFAULT_DATA, help="data root dir")
    ap.add_argument("--work", default=DEFAULT_WORK, help="scratch work root")
    a = ap.parse_args()
    a.data = os.path.abspath(a.data)
    if a.stage == "index":
        stage_index(a)
        return
    if not a.video or not a.id:
        ap.error("--video and --id are required for per-video stages")
    a.vdir = os.path.join(a.data, a.id)
    a.work = os.path.join(os.path.abspath(a.work), a.id)
    os.makedirs(a.vdir, exist_ok=True)
    os.makedirs(a.work, exist_ok=True)
    stages = ALL_ORDER if a.stage == "all" else [a.stage]
    for st in stages:
        try:
            STAGES[st](a)
        except Exception as e:
            import traceback; traceback.print_exc()
            status(a.vdir, st, "study.py", "error", error=str(e))

if __name__ == "__main__":
    main()
