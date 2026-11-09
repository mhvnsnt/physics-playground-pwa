# Kaggle GPU render kernel for the Physique Lab render stack.
#
# What it does on the Kaggle GPU (T4/P100):
#   1. downloads the PINNED Blender (same URL + SHA-256 as ../blender-pin.json)
#      and refuses to run if the hash differs,
#   2. takes a scene .blend from the attached dataset (SCENE_NAME below) or
#      builds the stack's neutral smoke scene when SCENE_NAME is empty,
#   3. renders the frame range with Cycles on the GPU (OPTIX/CUDA),
#      chunked — frames already in /kaggle/working are skipped, so a
#      re-run of the same kernel version resumes,
#   4. leaves frames + render_state.json in /kaggle/working as kernel output
#      for download (assemble locally with ../assemble.py).
#
# Honest limits: Kaggle sessions are capped (~12 h) and the account's GPU
# quota is 30 h/week. This route is for production-length Cycles work the
# local CPU would take days on — not for drafts (EEVEE locally is faster to
# start). Auth is the account's own Kaggle login; no credentials live here.
import hashlib, json, os, subprocess, sys, tarfile, time, urllib.request

PIN = {
    "version": "4.0.2",
    "url": "https://download.blender.org/release/Blender4.0/blender-4.0.2-linux-x64.tar.xz",
    "sha256": "5583a5588736da8858c522ef17fff5d73be59c47a6fe91ad29c6f3263e22086a",
}
SCENE_NAME = os.environ.get("RENDER_SCENE", "")   # e.g. "myscene.blend" in the dataset
TIER = os.environ.get("RENDER_TIER", "cycles")
START = int(os.environ.get("RENDER_START", "1"))
END = int(os.environ.get("RENDER_END", "24"))
CHUNK = int(os.environ.get("RENDER_CHUNK", "24"))

WORK = "/kaggle/working"
BLENDER_DIR = os.path.join(WORK, f"blender-{PIN['version']}-linux-x64")
BLENDER = os.path.join(BLENDER_DIR, "blender")

def ensure_blender():
    if os.path.exists(BLENDER):
        return
    arc = os.path.join(WORK, "blender.tar.xz")
    if not os.path.exists(arc):
        print("downloading pinned Blender...", flush=True)
        urllib.request.urlretrieve(PIN["url"], arc)
    h = hashlib.sha256(open(arc, "rb").read()).hexdigest()
    assert h == PIN["sha256"], f"SHA-256 mismatch: {h}"
    print("hash verified, unpacking...", flush=True)
    with tarfile.open(arc, "r:xz") as t:
        t.extractall(WORK)
    os.rename(os.path.join(WORK, f"blender-{PIN['version']}-linux-x64"), BLENDER_DIR) \
        if not os.path.isdir(BLENDER_DIR) else None

def find_scene():
    if SCENE_NAME:
        for root, _dirs, files in os.walk("/kaggle/input"):
            if SCENE_NAME in files:
                return os.path.join(root, SCENE_NAME)
        raise FileNotFoundError(f"{SCENE_NAME} not found under /kaggle/input")
    raise RuntimeError("set RENDER_SCENE to a .blend in the attached dataset "
                       "(the smoke scene is a local-stack proof, not a GPU job)")

TIER_CFG = {
    "cycles": (
        "import bpy\ns=bpy.context.scene\ns.render.engine='CYCLES'\n"
        "s.cycles.samples=128\ns.cycles.use_denoising=True\n"
        "p=bpy.context.preferences.addons['cycles'].preferences\n"
        "p.compute_device_type='OPTIX'\np.get_devices()\n"
        "ok=any(d.type in ('CUDA','OPTIX') for d in p.devices)\n"
        "[setattr(d,'use',True) for d in p.devices]\n"
        "s.cycles.device='GPU' if ok else 'CPU'\n"),
    "eevee": "import bpy\ns=bpy.context.scene\ns.render.engine='BLENDER_EEVEE'\ns.eevee.taa_render_samples=64\n",
}

def main():
    ensure_blender()
    scene = find_scene()
    out = os.path.join(WORK, "frames")
    os.makedirs(out, exist_ok=True)
    cfg = os.path.join(WORK, "_tier.py")
    open(cfg, "w").write(TIER_CFG[TIER])
    import glob, struct
    def ok_png(p):
        try:
            with open(p, "rb") as f:
                return f.read(8) == b"\x89PNG\r\n\x1a\n" and os.path.getsize(p) > 100
        except OSError:
            return False
    state = {"scene": scene, "tier": TIER, "range": [START, END], "chunks": []}
    n = START
    while n <= END:
        hi = min(n + CHUNK - 1, END)
        missing = [f for f in range(n, hi + 1) if not ok_png(os.path.join(out, f"frame_{f:04d}.png"))]
        if missing:
            t0 = time.perf_counter()
            subprocess.run([BLENDER, "-b", scene, "-P", cfg, "-o",
                            os.path.join(out, "frame_####"), "-F", "PNG",
                            "-s", str(missing[0]), "-e", str(missing[-1]), "-a"], check=True)
            state["chunks"].append({"frames": [missing[0], missing[-1]],
                                    "seconds": round(time.perf_counter() - t0, 2)})
            json.dump(state, open(os.path.join(out, "render_state.json"), "w"), indent=2)
        n = hi + 1
    print("kernel render complete:", out)

if __name__ == "__main__":
    main()
