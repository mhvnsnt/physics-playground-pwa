"""Rebuild the house face basis WITH A CHIN (basis_v2).

Run ONLY while holding the Blender lock (HOLDER.txt says basis-v2).
Runs the whole Blender portion in order, then the numpy/MediaPipe steps.
Stops LOUDLY on the first failure (never silently continues with a
missing head). Releases the lock at the end (trap-equivalent: finally).
Usage: python3 run_basis_v2.py   (from ~/workspace/likeness-pilot1/basis_v2)
Logs: run_basis_v2.log + per-step logs under logs/.
"""
import json, os, subprocess, sys, time

BASE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(BASE, "scripts")
RAW = os.path.join(BASE, "raw_heads")
WRAPPED = os.path.join(BASE, "wrapped")
LOGS = os.path.join(BASE, "logs")
os.makedirs(LOGS, exist_ok=True)
BLENDER = "/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender"
VENV_PY = "/home/hatch/workspace/video-mocap/venv/bin/python"
LOCK = "/home/hatch/workspace/BLENDER-LOCK/HOLDER.txt"
LOGF = open(os.path.join(BASE, "run_basis_v2.log"), "a", buffering=1)

def log(msg):
    print(msg, flush=True)
    LOGF.write(msg + "\n")

def run(cmd, name, env=None):
    """Run a command, streaming output to logs/<name>.log. No timeout
    (Blender steps take minutes); fail loudly on nonzero exit."""
    lf = open(os.path.join(LOGS, name + ".log"), "w", buffering=1)
    log(f"[{time.strftime('%H:%M:%S')}] START {name}: {' '.join(cmd)}")
    e = dict(os.environ)
    if env:
        e.update(env)
    p = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, env=e)
    lf.close()
    if p.returncode != 0:
        raise RuntimeError(f"{name} FAILED (exit {p.returncode}) — see logs/{name}.log")
    log(f"[{time.strftime('%H:%M:%S')}] DONE {name}")

def need(path, what):
    if not os.path.exists(path):
        raise RuntimeError(f"MISSING {what}: {path}")
    return path

def main():
    # --- lock check ---
    holder = open(LOCK).read() if os.path.exists(LOCK) else ""
    if "basis-v2" not in holder:
        raise RuntimeError("NOT holding the Blender lock for basis-v2 (HOLDER.txt: %r)" % holder)
    log("lock held for basis-v2: %r" % holder.strip())

    inv = json.load(open(os.path.join(BASE, "head_inventory.json")))["models"]
    auto = ["Daldri", "Adri", "Kimiko", "Jessy", "Laezel", "Astra",
            "Scarlett", "BuildABod", "Conduit", "Chunli", "Melanie", "Kasumi"]
    env = {"CUT_MARGIN": "0.10", "AXIS_BELOW": "1.5",
           "FALLBACK_FRAC": "0.16", "FALLBACK_RADIUS": "0.12"}

    # --- 1. re-extract the 12 automatic heads (z-cut + Melanie fallback) ---
    for m in auto:
        src = inv[m]["source"]
        if not os.path.exists(src):
            raise RuntimeError(f"source missing for {m}: {src}")
        run([BLENDER, "-b", "--factory-startup", "-noaudio", "--python",
             os.path.join(SCRIPTS, "probe_head.py"), "--", src, m, RAW],
            "probe_" + m, env=env)
        need(os.path.join(RAW, m + "_head.npz"), m + " head NPZ")

    # --- 2. Pond: bone probe -> computed box -> box cut ---
    pond_src = inv["Pond"]["source"]
    run([BLENDER, "-b", "--factory-startup", "-noaudio", "--python",
         os.path.join(SCRIPTS, "pond_bone_probe.py"), "--", pond_src, RAW],
        "pond_bone_probe")
    box = json.load(open(os.path.join(RAW, "pond_box_v2.json")))["v2_box"]
    log("Pond v2 box: %s" % box)
    run([BLENDER, "-b", "--factory-startup", "-noaudio", "--python",
         os.path.join(SCRIPTS, "probe_head2.py"), "--", pond_src, "Pond", RAW,
         "box", "tsuyu"],
        "probe_Pond", env={"BOX": ",".join(str(x) for x in box)})
    need(os.path.join(RAW, "Pond_head.npz"), "Pond head NPZ")

    # --- 3. Megami: box cut from GLB Mesh_19, extended 7 cm below v1 ---
    meg_src = inv["Megami"]["source"]
    run([BLENDER, "-b", "--factory-startup", "-noaudio", "--python",
         os.path.join(SCRIPTS, "probe_head2.py"), "--", meg_src, "Megami", RAW,
         "box", "Mesh_19"],
        "probe_Megami", env={"BOX": "-0.09,0.09,-0.11,0.10,1.49,1.75"})
    need(os.path.join(RAW, "Megami_head.npz"), "Megami head NPZ")

    # --- 4. v1-vs-v2 comparison (verts + bottom extent) ---
    import numpy as np
    v1raw = "/home/hatch/workspace/likeness-pilot1/basis/raw_heads"
    log("--- v1 vs v2 heads ---")
    for m in auto + ["Pond", "Megami"]:
        a = np.load(os.path.join(v1raw, m + "_head.npz"))["verts"]
        b = np.load(os.path.join(RAW, m + "_head.npz"))["verts"]
        log(f"{m}: v1 {len(a)} verts zmin {a[:,2].min():.4f} | "
            f"v2 {len(b)} verts zmin {b[:,2].min():.4f} "
            f"(delta zmin {b[:,2].min()-a[:,2].min():+.4f})")

    # --- 5. wrap onto the v2 Kimiko template ---
    models = ",".join(["Daldri", "Adri", "Kimiko", "Pond", "Jessy", "Laezel",
                       "Megami", "Astra", "Scarlett", "BuildABod", "Conduit",
                       "Chunli", "Melanie", "Kasumi"])
    run([BLENDER, "-b", "--factory-startup", "-noaudio", "--python",
         os.path.join(SCRIPTS, "wrap.py"), "--",
         os.path.join(RAW, "Kimiko_head.npz"), RAW, WRAPPED, models,
         os.path.join(BASE, "facing_v1.json")],
        "wrap")
    need(os.path.join(WRAPPED, "wrap_stats.json"), "wrap stats")
    stats = json.load(open(os.path.join(WRAPPED, "wrap_stats.json")))
    for m, s in stats.items():
        log(f"wrap {m}: median disp {s['disp_median']} p95 {s['disp_p95']} "
            f"max {s['disp_max']} flipped={s['flipped_180']} scale={s['scale']}")

    # --- 6. PCA + labels (numpy, no Blender) ---
    run([VENV_PY, os.path.join(SCRIPTS, "pca.py")], "pca")
    need(os.path.join(BASE, "basis.npz"), "basis.npz")
    run([VENV_PY, os.path.join(SCRIPTS, "label_pcs.py")], "label_pcs")
    need(os.path.join(BASE, "pca_labels.json"), "pca_labels.json")

    # --- 7. template render (Blender) ---
    run([BLENDER, "-b", "--factory-startup", "-noaudio", "--python",
         os.path.join(SCRIPTS, "render_template.py"), "--",
         os.path.join(WRAPPED, "template.npz"),
         os.path.join(BASE, "template_front.png"),
         os.path.join(BASE, "template_cam.json")],
        "render_template")
    need(os.path.join(BASE, "template_front.png"), "template render")

    # --- 8. landmark map (MediaPipe) ---
    mpenv = {"LD_LIBRARY_PATH": "/home/hatch/workspace/video-mocap/lib"}
    run([VENV_PY, os.path.join(SCRIPTS, "map_landmarks.py")], "map_landmarks",
        env=mpenv)
    need(os.path.join(BASE, "landmark_map.json"), "landmark_map.json")
    lm = json.load(open(os.path.join(BASE, "landmark_map.json")))
    log(f"landmark map: median {lm['median_pixel_dist']}px p95 "
        f"{lm['p95_pixel_dist']}px max {lm['max_pixel_dist']}px "
        f"coverage {lm['coverage']}")

    log("BASIS_V2 BUILD COMPLETE")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log("FATAL: %s" % e)
        raise
    finally:
        # release the lock (only if we still hold it)
        try:
            holder = open(LOCK).read() if os.path.exists(LOCK) else ""
            if "basis-v2" in holder:
                os.remove(LOCK)
                log("lock released")
        except Exception as e:
            log("lock release failed: %s" % e)
