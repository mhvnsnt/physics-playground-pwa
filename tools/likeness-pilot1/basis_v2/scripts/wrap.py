"""Wrap every roster head onto the template (Kimiko) via Shrinkwrap.
Run inside Blender (holds the lock):
blender -b --factory-startup -noaudio --python wrap.py -- <template_npz> <heads_dir> <out_dir> <model1,model2,...>
For each target: rigid-align (bbox centre + height scale + facing fix) to the
template, shrinkwrap a template copy (NEAREST_SURFACEPOINT), export the wrapped
head NPZ + displacement stats JSON.
"""
import sys, os, json
import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
TEMPLATE_NPZ, HEADS_DIR, OUT_DIR, MODELS = argv[0], argv[1], argv[2], argv[3].split(",")
# optional 5th arg: facing JSON {model: flipped_180} measured in v1.
# v2 REQUIRES it: no height-band formula returns the correct facing for
# all 14 heads on the taller v2 geometry (the skull back is as far back
# as the nose is forward, so every band picks the wrong side on 4-7
# heads — tested 2026-11-08). Facing is a property of the source mesh
# and does not change when the cut is lowered.
FACING = json.load(open(argv[4])) if len(argv) > 4 else None
os.makedirs(OUT_DIR, exist_ok=True)

tz = np.load(TEMPLATE_NPZ)
t_verts, t_faces = tz["verts"].astype(np.float64), tz["faces"]
t_bb_min, t_bb_max = t_verts.min(0), t_verts.max(0)
t_centre = (t_bb_min + t_bb_max) / 2
t_height = t_bb_max[2] - t_bb_min[2]

def nose_sign(v):
    """DIAGNOSTIC ONLY in v2 (do not use for the flip decision — it is
    wrong on 4-7 heads with the taller geometry). v1 lower-face band."""
    c = (v.min(0) + v.max(0)) / 2
    h = v.max(0)[2] - v.min(0)[2]
    band = v[(v[:, 2] > c[2] - 0.28 * h) & (v[:, 2] < c[2] + 0.02 * h)]
    i = np.argmax(np.abs(band[:, 1] - c[1]))
    return 1 if band[i, 1] > c[1] else -1

def nose_tip(verts):
    """The template's nose tip: most forward midline vertex in the band
    from just below the mouth line up to the crown. The nose is more
    forward than the forehead and the chin, so it wins on the midline."""
    c = (verts.min(0) + verts.max(0)) / 2
    h = verts.max(0)[2] - verts.min(0)[2]
    m = ((verts[:, 2] > c[2] - 0.15 * h)
         & (np.abs(verts[:, 0] - c[0]) < 0.02))
    return verts[m][np.argmin(verts[m][:, 1])]

t_nose = nose_sign(t_verts)
print("template nose sign (diagnostic):", t_nose)
T_NOSE_TIP = nose_tip(t_verts)
print("template nose tip:", np.round(T_NOSE_TIP, 4))

def mesh_from_npz(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces.tolist())
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

results = {}
for model in MODELS:
    z = np.load(os.path.join(HEADS_DIR, model + "_head.npz"))
    v = z["verts"].astype(np.float64)
    f = z["faces"]
    # --- rigid align to template ---
    bb_min, bb_max = v.min(0), v.max(0)
    centre = (bb_min + bb_max) / 2
    height = bb_max[2] - bb_min[2]
    scale = t_height / height
    v = (v - centre) * scale + t_centre
    # --- facing: use the MEASURED v1 facing (see header). The band-based
    # nose_sign is logged as a diagnostic only — it is unreliable on the
    # taller v2 geometry and must never decide the flip.
    diag_sign = nose_sign(v)
    if FACING is not None:
        flipped = bool(FACING[model])
    else:
        flipped = (diag_sign != t_nose)
    if flipped:
        # face the other way: rotate 180 deg about Z through template centre
        v = v.copy()
        v[:, 0] = 2 * t_centre[0] - v[:, 0]
        v[:, 1] = 2 * t_centre[1] - v[:, 1]
    print(f"  {model}: facing flipped={flipped} (band diagnostic sign {diag_sign}, template {t_nose})")
    # --- shrinkwrap template copy onto aligned target ---
    tgt = mesh_from_npz(model + "_target", v, f)
    tpl = mesh_from_npz(model + "_wrapped", t_verts, t_faces)
    mod = tpl.modifiers.new("wrap", 'SHRINKWRAP')
    mod.target = tgt
    mod.wrap_method = 'NEAREST_SURFACEPOINT'
    mod.offset = 0.0
    bpy.context.view_layer.objects.active = tpl
    bpy.ops.object.modifier_apply(modifier=mod.name)
    # read back wrapped verts
    w = np.empty(len(tpl.data.vertices) * 3, dtype=np.float64)
    tpl.data.vertices.foreach_get("co", w)
    w = w.reshape(-1, 3)
    # displacement stats (template -> wrapped)
    d = np.linalg.norm(w - t_verts, axis=1)
    # nose protrusion check (band-free in v2): the wrapped vertex nearest
    # the template's nose tip, its Y-distance from the centre over height.
    # v1 used a height-band tip (0.529 template); the definition differs
    # slightly, so compare as a sanity range, not an exact match.
    def nose_protrusion(verts):
        c = (verts.min(0) + verts.max(0)) / 2
        h = verts.max(0)[2] - verts.min(0)[2]
        d = np.linalg.norm(verts - T_NOSE_TIP, axis=1)
        tip = verts[np.argmin(d)]
        return float(abs(tip[1] - c[1]) / h)
    np.savez_compressed(os.path.join(OUT_DIR, model + "_wrapped.npz"),
                        verts=w.astype(np.float32), faces=t_faces.astype(np.int32))
    worst = np.argsort(-d)[:10]
    results[model] = {
        "flipped_180": flipped,
        "scale": round(float(scale), 4),
        "disp_mean": round(float(d.mean()), 5),
        "disp_median": round(float(np.median(d)), 5),
        "disp_p95": round(float(np.percentile(d, 95)), 5),
        "disp_max": round(float(d.max()), 5),
        "disp_max_rel_head_height": round(float(d.max() / t_height), 3),
        "worst_verts": [int(i) for i in worst],
        "worst_disp": [round(float(d[i]), 5) for i in worst],
        "nose_protrusion_template": nose_protrusion(t_verts),
        "nose_protrusion_wrapped": nose_protrusion(w),
        "verts": int(len(w)),
    }
    print("WRAP", model, json.dumps(results[model]))
    bpy.data.objects.remove(tgt, do_unlink=True)
    bpy.data.objects.remove(tpl, do_unlink=True)

with open(os.path.join(OUT_DIR, "wrap_stats.json"), "w") as fh:
    json.dump(results, fh, indent=1)
# template copy for the record
np.savez_compressed(os.path.join(OUT_DIR, "template.npz"),
                    verts=t_verts.astype(np.float32), faces=t_faces.astype(np.int32))
print("WRAPS DONE", len(results))
