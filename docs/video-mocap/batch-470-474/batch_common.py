"""Shared stats for batch 470-474. Fixes the two known bugs from batch 465-468:
- blendshape maxima use TRUE frame numbers (the blend CSV 'frame' column),
  NOT the detected-row index.
- scene cuts use pts_time x fps (true source frames), NOT the showinfo n: counter.
"""
import csv, json, math, os, re, subprocess

def run(cmd, timeout=600, cwd=None, env=None):
    e = dict(os.environ)
    if env: e.update(env)
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd, env=e)

def csv_counts(folder, num):
    def rows(name):
        p = os.path.join(folder, name)
        if not os.path.exists(p): return []
        with open(p, newline="") as f: return list(csv.DictReader(f))
    pose = rows(f"v{num}_pose.csv"); face = rows(f"v{num}_face_mesh.csv"); blend = rows(f"v{num}_face_blendshapes.csv")
    eyes = rows(f"v{num}_eyes_lips.csv"); hands = rows(f"v{num}_hands.csv"); body = rows(f"v{num}_body_params.csv")
    def det(rs): return sum(1 for r in rs if str(r.get("detected", "0")) == "1")
    hand_frames = sum(1 for r in hands if str(r.get("detected", "0")) == "1")
    hand_two = sum(1 for r in hands if str(r.get("n_hands", "0")) == "2")
    hand_one = hand_frames - hand_two
    seg = sum(1 for r in body if str(r.get("seg_detected", "0")) == "1")
    stats = {"frames": len(pose), "pose": det(pose), "face_mesh": det(face), "blendshapes": det(blend),
             "eyes_lips": det(eyes), "hands": hand_frames, "hands_one": hand_one, "hands_two": hand_two,
             "body_rows": len(body), "seg_detected": seg}
    keys = ["mouthPucker", "mouthFunnel", "jawOpen", "browInnerUp", "browDownLeft", "browDownRight",
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookUpLeft", "eyeLookUpRight", "mouthSmileLeft", "mouthSmileRight",
            "mouthFrownLeft", "mouthFrownRight", "cheekPuff", "noseSneerLeft", "noseSneerRight"]
    maxima = {}
    for k in keys:
        pairs = []
        for r in blend:
            try:
                if r.get(k) not in (None, ""):
                    pairs.append((int(r["frame"]), float(r[k])))
            except Exception:
                pass
        if pairs:
            fmax, mx = max(pairs, key=lambda p: p[1])
            vals = sorted(v for _, v in pairs)
            maxima[k] = {"max": round(mx, 4), "frame": fmax, "median": round(vals[len(vals)//2], 4)}
    jiggle = {}
    for col in ["hip_width_mask_norm", "shoulder_width_mask_norm", "waist_width_mask_norm", "chest_width_mask_norm"]:
        vals = []
        for r in body:
            try:
                if r.get(col) not in (None, ""): vals.append(float(r[col]))
            except Exception: pass
        if len(vals) >= 30:
            s = sorted(vals); med = s[len(s)//2]
            iqr = s[int(len(s)*0.75)] - s[int(len(s)*0.25)]
            mean = sum(vals)/len(vals)
            var = sum((x-mean)**2 for x in vals)/len(vals)
            jiggle[col] = {"n": len(vals), "median": round(med, 4), "iqr": round(iqr, 4),
                           "std": round(math.sqrt(var), 4),
                           "iqr_pct_of_median": round(100*iqr/med, 2) if med else None}
    return stats, maxima, jiggle

def scene_cuts_true(src, folder, fps=30.0):
    """True cut frames from ffmpeg scene detection: pts_time x fps."""
    try:
        p = run(["ffmpeg", "-i", src, "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"], timeout=600, cwd=folder)
        logtxt = (p.stderr or "") + (p.stdout or "")
        frames = []
        for line in logtxt.splitlines():
            if "showinfo" in line:
                m = re.search(r"pts_time:([0-9.]+)", line)
                if m:
                    f = int(round(float(m.group(1)) * fps))
                    if not frames or f != frames[-1]:
                        frames.append(f)
        return frames[1:] if frames else []  # first showinfo line is frame 0
    except Exception:
        return []

def extract_frames(src, folder, nframes):
    frames_dir = os.path.join(folder, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    fracs = [0.0, 0.25, 0.5, 0.75, 0.99] if nframes >= 5 else [0.0]
    out = []
    for fr in fracs:
        t = max(0, int(fr * max(0, nframes - 1)))
        dst = os.path.join(frames_dir, f"check_{t}.jpg")
        run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"select='eq(n\\,{t})'", "-vframes", "1", dst], timeout=120, cwd=folder)
        if os.path.exists(dst): out.append((t, dst))
    try:
        from PIL import Image
        imgs = []
        for t, dst in out:
            im = Image.open(dst).convert("RGB"); im.thumbnail((320, 320)); imgs.append(im)
        if imgs:
            W = sum(im.width for im in imgs); H = max(im.height for im in imgs)
            sheet = Image.new("RGB", (W, H), (0, 0, 0))
            x = 0
            for im in imgs:
                sheet.paste(im, (x, 0)); x += im.width
            sheet.save(os.path.join(folder, "contact_sheet.jpg"), quality=85)
    except Exception as e:
        print("contact sheet failed:", e)
    return out

def extract_frame(src, folder, frame_no, name):
    dst = os.path.join(folder, "frames", name)
    os.makedirs(os.path.join(folder, "frames"), exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"select='eq(n\\,{frame_no})'", "-vframes", "1", dst], timeout=120, cwd=folder)
    return dst if os.path.exists(dst) else None
