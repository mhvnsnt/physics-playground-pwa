# P3 proof harness v2: re-render B1 proofs to the professional bar.
# Base: B1 scripts/proof_model.py (same slap keys f18-21, same zone aim,
# same metrics) + 1280x720, Workbench TEXTURE (EEVEE renders BLACK headless
# — settled by dead-lane test, do not re-test), three-point SUN light,
# mid-grey world (no black void), TWO passes per model (full-figure bbox
# camera + zone close-up camera as v1), garment-hide where clothes cover
# the zone (owner obstruction rule 2026-11-16).
# Usage: blender -b --factory-startup --python proof_model_v2.py -- <tag>
# Output: <P3>/blender/proof-v2/<tag>/{full,zone}/seq_*.png + metrics.txt
import bpy, sys, os, math, shutil
from mathutils import Vector
import numpy as np

TAG = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "adri"
WD = "/home/hatch/workspace/_squishyfx-native-20261116/blender"
P3 = "/home/hatch/workspace/_proof-quality-upgrade-20261116/p3-squishyfx"
OUTDIR = os.path.join(P3, "blender", "proof-v2", TAG)
os.makedirs(os.path.join(OUTDIR, "full"), exist_ok=True)
os.makedirs(os.path.join(OUTDIR, "zone"), exist_ok=True)

# Garment meshes hiding the proven zone (render-hide only; the sim still
# runs on them where they carry the SQFX modifier).
GARMENTS = {
    "megami-v25": {"Top", "Bottom"},  # Top covers breasts (slap zone); Bottom covers hips/glutes
    "megami-3b": {"Belt", "Body Suit", "Bottom", "Pantie", "Pantie 3", "Bra", "Bra (2)", "Top"},
}

def setup_scene():
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 96
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'TEXTURE'
    scene.display.shading.show_cavity = False
    # three-point light (same energies as the settled texture test)
    for name, energy, rot in (("P3_Key", 2.5, (40, 0, 30)),
                              ("P3_Fill", 1.0, (20, 0, -140)),
                              ("P3_Rim", 1.2, (60, 0, 180))):
        ld = bpy.data.lights.new(name, 'SUN'); ld.energy = energy
        lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo)
        lo.rotation_euler = (math.radians(rot[0]), 0, math.radians(rot[1]))
    scene.world = bpy.data.worlds.new("P3_World"); scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.4, 0.42, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    return scene

def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(WD, "blends", f"{TAG}.blend"))
    scene = setup_scene()
    for name in GARMENTS.get(TAG, set()):
        o = scene.objects.get(name)
        if o is not None:
            o.hide_render = True
            print(f"V2 {TAG}: garment-hidden {name!r}")
    if TAG == "megami-3b":
        # The 3b accessories ('Full', 'Hair', 'Hair.001', gloves, heels,
        # etc.) store geometry in a normalized +/-1 space — measured
        # diag_3b_bboxes.py — and render as a 2 m cloud that swallows the
        # body from ANY camera (diag A: belt+chain visible even with the
        # 'Belt' object render-hidden — the belt lives in 'Full' too).
        # Render-hide them all; the Parvati Mesh alone is a clean,
        # textured, head-to-feet body (diag B). Render-hide only — the
        # sim (SQFX on Parvati) is untouched.
        for o in scene.objects:
            if o.type == 'MESH' and o.name != "Parvati Mesh":
                o.hide_render = True
        print(f"V2 {TAG}: render Parvati Mesh only (accessory cloud hidden)")
    return scene

def aim(scene):
    """Same aim as B1 proof_model.py: SQFX mesh, top-decile mask cluster."""
    mesh = next(o for o in scene.objects if o.type == 'MESH' and any(m.name == 'SQFX' for m in o.modifiers))
    if TAG == "megami-3b":
        mesh = next(o for o in scene.objects if o.name == "Parvati Mesh")
    col = [o for o in scene.objects if o.name == 'SQFX_Collider'][0]
    dg = bpy.context.evaluated_depsgraph_get()
    scene.frame_set(1); dg.update()
    ev0 = mesh.evaluated_get(dg); m0 = ev0.to_mesh()
    base = np.empty(len(m0.vertices) * 3, dtype=float)
    m0.vertices.foreach_get("co", base); base = base.reshape(-1, 3)
    ev0.to_mesh_clear()
    bname = None
    for cand in ("sqfx_breasts_L", "sqfx_adri_breasts", "sqfx_kiriko_breasts"):
        if mesh.vertex_groups.get(cand):
            bname = cand; break
    if bname is None:
        bname = "sqfx_megami_glutes"
    vg = mesh.vertex_groups[bname]
    bi = np.array([v.index for v in mesh.data.vertices
                   for g in v.groups if g.group == vg.index and g.weight > 0.001], dtype=int)
    w = np.array([next(g.weight for g in mesh.data.vertices[i].groups if g.group == vg.index) for i in bi])
    k = max(20, len(bi) // 10)
    top = bi[np.argsort(w)[-k:]]
    bc_local = base[top].mean(axis=0)
    center_local = base.mean(axis=0)
    bc = mesh.matrix_world @ Vector(bc_local)
    out = Vector(bc_local - center_local); out.z = 0.0; out.normalize()
    print(f"V2 {TAG}: mesh={mesh.name!r} mask={bname} {len(bi)} verts surf={tuple(round(c,3) for c in bc)} out={tuple(round(c,2) for c in out)}")
    return mesh, col, base, bi, bname, bc, out

def key_collider(col, surf, out):
    def key(loc, f):
        col.location = loc; col.keyframe_insert(data_path="location", frame=f)
    start = surf + out * 0.7
    key(start, 1); key(surf + out * 0.35, 18); key(surf - out * 0.06, 20)
    key(surf - out * 0.06, 21); key(surf + out * 0.5, 24); key(surf + out * 0.5, 96)

def full_figure_box(scene, mesh=None, base=None):
    """Union bbox over all render-visible meshes (excl. collider).
    megami-3b EXCEPTION: every accessory mesh in that blend stores its
    geometry in a normalized +/-1 space (measured per-mesh evaluated
    bboxes, diag_3b_bboxes.py) — the union is a 2 m cube and the camera
    lands in the accessory cloud. The Parvati Mesh is the only sane body
    (x[-0.44,0.44] y[-0.13,0.18] z[-0.31,1.00]); frame on its evaluated
    bbox (base = f1 evaluated verts, local)."""
    if TAG == "megami-3b" and mesh is not None and base is not None:
        mw = mesh.matrix_world
        pts = [mw @ Vector(c) for c in base[:: max(1, len(base) // 2000)]]
        mn = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
        mx = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
        return mn, mx, (mn + mx) / 2
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in scene.objects:
        if o.type != 'MESH' or o.name in ('SQFX_Collider', 'Icosphere') or o.hide_render:
            continue
        for c in o.bound_box:
            v = o.matrix_world @ Vector(c)
            mn = Vector((min(mn.x, v.x), min(mn.y, v.y), min(mn.z, v.z)))
            mx = Vector((max(mx.x, v.x), max(mx.y, v.y), max(mx.z, v.z)))
    return mn, mx, (mn + mx) / 2

def add_camera(scene, name, loc, target_loc, lens=35):
    cam_data = bpy.data.cameras.new(name); cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data); scene.collection.objects.link(cam)
    cam.location = loc
    tgt = bpy.data.objects.new(name + "_Tgt", None); scene.collection.objects.link(tgt)
    tgt.location = target_loc
    con = cam.constraints.new('TRACK_TO'); con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    scene.camera = cam
    return cam

def run_pass(pass_name, cam_setup, metrics=False):
    scene = load()
    mesh, col, base, bi, bname, surf, out = aim(scene)
    key_collider(col, surf, out)
    mn, mx, center = full_figure_box(scene, mesh, base)
    # Camera facing: the aim out-vector is degenerate for megami-3b
    # (raw xy length 0.06 — glute mask cluster sits ~on the body axis,
    # measured diag_3b.py). Fall back to behind for glute zones,
    # front for breast zones.
    fdir = out
    if out.xy.length < 0.2:
        fdir = Vector((0, 1, 0)) if bname == "sqfx_megami_glutes" else Vector((0, -1, 0))
        print(f"V2 {TAG}: out degenerate (xy {out.xy.length:.3f}) — facing fallback {tuple(fdir)}")
    h = (mx - mn).z
    print(f"V2 {TAG} {pass_name}: full bbox h={h:.2f} center={tuple(round(c,2) for c in center)}")
    cam_setup(scene, surf, out, center, h, fdir)
    dg = bpy.context.evaluated_depsgraph_get()
    mlist = []
    for f in range(1, 97):
        scene.frame_set(f); dg.update()
        if metrics:
            ev = mesh.evaluated_get(dg); m = ev.to_mesh()
            pos = np.empty(len(m.vertices) * 3, dtype=float)
            m.vertices.foreach_get("co", pos); pos = pos.reshape(-1, 3)
            d = np.linalg.norm(pos[bi] - base[bi], axis=1) * 1000
            mlist.append((f, float(d.max()), float(d.mean())))
            ev.to_mesh_clear()
        scene.render.filepath = os.path.join(OUTDIR, pass_name, f"seq_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
    if metrics:
        peak = max(mlist, key=lambda r: r[1])
        thr = 0.10 * peak[1]; settle = None
        for fr, mxv, _mn in mlist:
            if fr > peak[0] and all(m2 < thr for g2, m2, _ in mlist if g2 >= fr):
                settle = fr; break
        print(f"V2 {TAG}: PEAK {peak[1]:.2f}mm @f{peak[0]} settle f{settle} f96 max {mlist[-1][1]:.2f}mm")
        with open(os.path.join(OUTDIR, "metrics.txt"), "w") as fh:
            fh.write(f"tag={TAG} mask={bname} verts={len(bi)}\n")
            fh.write(f"peak_mm={peak[1]:.2f} peak_frame={peak[0]} settle_frame={settle} f96_max_mm={mlist[-1][1]:.2f} f96_mean_mm={mlist[-1][2]:.2f}\n")
            for f, mxv, mnv in mlist:
                fh.write(f"{f} {mxv:.2f} {mnv:.2f}\n")
        shutil.copy(os.path.join(OUTDIR, "zone", f"seq_{peak[0]:03d}.png"), os.path.join(OUTDIR, "zone_peak.png"))
        shutil.copy(os.path.join(OUTDIR, "zone", "seq_001.png"), os.path.join(OUTDIR, "zone_rest.png"))
        return peak
    return None

def full_cam(scene, surf, out, center, h, fdir):
    # dist fits full height with 12% margin, lens 35 (v-fov ~37.8 deg).
    # sensor_fit MUST be VERTICAL: the default AUTO fits the 36mm sensor
    # width, giving only ~16.1 deg vertical half-angle for 16:9, so the
    # frame covered ~15% less height than the formula assumed — Scarlett
    # (tallest bbox, 2.32 m) lost her feet + hair tips, and megami-v25's
    # hair/boots grazed the edges. VERTICAL makes the vertical fov exactly
    # 2*atan(12/35) = 37.8 deg, matching the formula.
    dist = (h / 2) / math.tan(math.radians(18.9)) * 1.12
    loc = Vector((center.x + fdir.x * dist, center.y + fdir.y * dist, center.z))
    cam = add_camera(scene, "P3_FullCam", loc, center, lens=35)
    cam.data.sensor_fit = 'VERTICAL'
    print(f"V2 {TAG} full cam at {tuple(round(c,2) for c in loc)} dist={dist:.2f} sensor_fit=VERTICAL")

def zone_cam(scene, surf, out, center, h, fdir):
    if TAG == "megami-3b":
        loc = surf + Vector((0, 1.75, 0.9))
    else:
        loc = surf + out * 0.85 + Vector((0, 0, 0.22))
    add_camera(scene, "P3_ZoneCam", loc, surf, lens=50)
    print(f"V2 {TAG} zone cam at {tuple(round(c,2) for c in loc)}")

PASS = os.environ.get("P3_PASS", "both")
if PASS in ("both", "full"):
    run_pass("full", full_cam, metrics=False)
if PASS in ("both", "zone"):
    peak = run_pass("zone", zone_cam, metrics=True)
    # full-pass peak still = same frame number as the zone peak (same sim);
    # full frames may come from an earlier per-pass process — copy if present.
    if peak:
        _fp = os.path.join(OUTDIR, "full", f"seq_{peak[0]:03d}.png")
        if os.path.exists(_fp):
            shutil.copy(_fp, os.path.join(OUTDIR, "full_peak.png"))
        _fr = os.path.join(OUTDIR, "full", "seq_001.png")
        if os.path.exists(_fr):
            shutil.copy(_fr, os.path.join(OUTDIR, "full_rest.png"))
print(f"V2 {TAG} DONE pass={PASS}")
