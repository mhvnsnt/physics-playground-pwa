"""Adri deformation build — own Blender 5.2 code, working copy ONLY.
Inputs (argv after --): landmarks.json out.blend
landmarks.json fields (all MEASURED by measure_adri.py, never guessed):
  front_axis: "+y" or "-y" (direction the face points)
  front_sign: +1/-1 (sign of the front coordinate)
  areas: [{name, centre:[x,y,z], radius}]
  jaw_keys: {open, pucker} shape-key names, tongue keys optional
  bones: {lowerJaw, spine, head, neck} names present in the rig
Steps: open original -> save-as working copy -> cap textures <=1024 (working
copy only) -> import verified DoubleEnder GLB, join, scale to Adri-relative
large size -> per area: clean triangulated sim mesh, pin group, body VG
falloff, Surface Deform (falloff 4.0, strength 1.0), Bind -> Collision on prop
-> keyframed in/hold/withdraw/settle per segment with a cut at the segment
boundary -> face keys (jaw open, pucker, brow, authored blinks) -> bake cloth
-> measure displacement per area -> save working copy + MEASURE.json.
Prop never passes through the mesh: contact stops at the surface and the
cloth dents/bulges; the throat segment's jaw opens so the tip enters the
open mouth, and the front-neck patch bulges around it.
"""
import bpy, json, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
LM_PATH, OUT = argv[0], argv[1]
lm = json.load(open(LM_PATH))
SRC = "/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend"
PROP = "/home/hatch/workspace/gap-fill-work/stage/blender-exports/DoubleEnder_phone.glb"

bpy.ops.wm.open_mainfile(filepath=SRC)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
body = bpy.data.objects["Adri Mesh"]
rig = bpy.data.objects["Adri Rig"]
mw = body.matrix_world
world = [mw @ v.co for v in body.data.vertices]
local = [v.co.copy() for v in body.data.vertices]
fsign = lm["front_sign"]

# texture cap, working copy only: downscale COPIES into tex/ and repoint the
# blend at them. Original texture files are never written. (img.scale() alone
# does not persist for file-based images — the blend reloads the full-res
# file, which OOM-killed the first render at image-load time.)
TEXDIR = os.path.join(os.path.dirname(OUT), "tex")
os.makedirs(TEXDIR, exist_ok=True)
for img in bpy.data.images:
    try:
        if img.size[0] <= 1024 and img.size[1] <= 1024:
            continue
        src = bpy.path.abspath(img.filepath) if img.filepath else ""
        base = os.path.basename(src) or (img.name.replace(" ", "_") + ".png")
        dst = os.path.join(TEXDIR, base)
        if not os.path.exists(dst):
            # preserve aspect: scale by the LONG side only (v2 bug: scale()
            # with (1024,1024) squashed non-square images)
            f = min(1.0, 1024.0 / max(img.size[0], img.size[1]))
            nw = max(1, int(img.size[0] * f)); nh = max(1, int(img.size[1] * f))
            img.scale(nw, nh)
            img.save_render(dst)
            img.reload()
        img.filepath = dst
        print("TEXCAP", img.name, img.size[:], "->", dst)
    except Exception as e:
        print("TEXCAP_SKIP", img.name, repr(e))

# --- prop import: verified DoubleEnder phone GLB, joined, scaled Adri-relative
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.import_scene.gltf(filepath=PROP)
imported = [o for o in bpy.context.selected_objects]
meshes = [o for o in imported if o.type == "MESH"]
print("PROP_IMPORTED meshes:", [(o.name, len(o.data.vertices)) for o in meshes])
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.join()
prop = bpy.context.view_layer.objects.active
prop.name = "Prop_DoubleEnder"
# drop any imported armature/empties from the prop
for o in list(imported):
    if o is not prop and o.type in ("ARMATURE", "EMPTY"):
        bpy.data.objects.remove(o, do_unlink=True)
# v1 lesson: the phone GLB brings an Armature modifier that survives the
# join and points at the deleted armature — a broken modifier that broke
# collision (rear contact measured 0.0011). Strip ALL modifiers, then add
# Collision alone, so the collider is the prop mesh itself.
for m in list(prop.modifiers):
    prop.modifiers.remove(m)
print("PROP_MODIFIERS_STRIPPED", [m.type for m in prop.modifiers])
bpy.ops.object.select_all(action="DESELECT")
prop.select_set(True)
bpy.context.view_layer.objects.active = prop
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
# measure prop bbox, then scale so length ~0.34 and diameter ~0.07 (Adri-relative)
dims = prop.dimensions
long_axis = max(range(3), key=lambda i: dims[i])
scale = 0.34 / dims[long_axis]
prop.scale = (scale, scale, scale)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="MEDIAN")
# radial thickening: the verified prop is long and slim (0.022 diameter at
# 0.34 length); Jay ordered LARGE, so widen the radial axes only (same prop,
# same length, Adri-relative diameter 0.055) — never a different prop.
prop.scale = (1.0, 2.5, 2.5)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
print("PROP dims after scale:", [round(v, 4) for v in prop.dimensions],
      "long_axis", long_axis, "scale", round(scale, 4))
col = prop.modifiers.new("Collision", "COLLISION")
col.settings.thickness_outer = 0.02
prop.hide_render = False

# --- per-area sim mesh + Surface Deform bind (Kiriko pipeline, triangulated)
def build_area(a):
    c = Vector(a["centre"]); rad = a["radius"]; side = a["side"]
    sel = set()
    for i, co in enumerate(world):
        d = (co - c).length
        if d > rad:
            continue
        if side == "front" and fsign * co.y < 0.01:
            continue
        if side == "rear" and fsign * co.y > -0.01:
            continue
        sel.add(i)
    faces = [list(p.vertices) for p in body.data.polygons
             if all(i in sel for i in p.vertices)]
    remap = {old: new for new, old in enumerate(sorted(sel))}
    mesh = bpy.data.meshes.new(f"Adri Mesh.{a['name']}_sim_mesh")
    mesh.from_pydata([local[o] for o in sorted(sel)], [],
                     [[remap[i] for i in f] for f in faces])
    mesh.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(mesh); bm.free()
    sim = bpy.data.objects.new(f"Adri Mesh.{a['name']}_sim", mesh)
    sim.matrix_world = mw
    bpy.context.collection.objects.link(sim)
    pin = sim.vertex_groups.new(name="pin")
    # v1 lesson: the old ramp (0 below 0.6r, 1 only AT r) left only 3 fully
    # pinned verts on the throat patch — the whole patch free-fell 49 m under
    # gravity. Pin a real ring: 0 inside 0.5r, ramp 0.5-0.75r, 1.0 outside.
    npin = 0
    for new, old in enumerate(sorted(sel)):
        d = (world[old] - c).length
        if d < 0.5 * rad:
            w = 0.0
        elif d < 0.75 * rad:
            w = (d - 0.5 * rad) / (0.25 * rad)
        else:
            w = 1.0
        if w >= 0.99:
            npin += 1
        pin.add([new], w, "REPLACE")
    print("PINRING", a["name"], "fully_pinned", npin, "of", len(sel))
    assert npin >= 20, f"pin ring too small for {a['name']}: {npin}"
    vg = body.vertex_groups.new(name=a["name"])
    for i in sel:
        d = (world[i] - c).length
        vg.add([i], max(0.0, 1.0 - (d / rad) ** 2), "REPLACE")
    bpy.context.view_layer.objects.active = body
    sd = body.modifiers.new(f"SurfaceDeform_{a['name']}", "SURFACE_DEFORM")
    sd.target = sim; sd.vertex_group = a["name"]
    sd.falloff = 4.0; sd.strength = 1.0
    bpy.ops.object.surfacedeform_bind(modifier=sd.name)
    bound = bool(sd.is_bound)
    print("BIND", a["name"], "verts", len(sel), "faces", len(faces), "bound", bound)
    bpy.context.view_layer.objects.active = sim
    mod = sim.modifiers.new("Cloth", "CLOTH"); s = mod.settings
    s.quality = 8; s.mass = 0.30
    s.tension_stiffness = 5.0; s.compression_stiffness = 5.0
    s.shear_stiffness = 2.0; s.bending_stiffness = 0.5
    s.tension_damping = 5.0; s.compression_damping = 5.0
    s.shear_damping = 5.0; s.bending_damping = 0.5; s.air_damping = 1.0
    s.vertex_group_mass = "pin"
    sim.hide_render = True
    return bound, sim

binds = {}
sims = {}
for a in lm["areas"]:
    b, sim = build_area(a)
    binds[a["name"]] = b
    sims[a["name"]] = sim
    assert b, f"AREA {a['name']} FAILED TO BIND — stopping, never rendering unbound"

# --- animation: two segments, cut at frame 121
# Segment 1 (throat): frames 1-120, prop along front axis into the mouth.
# Segment 2 (rear): frames 121-240, prop along rear axis at the pelvis.
scene = bpy.context.scene
scene.frame_start = 1; scene.frame_end = 240
scene.render.fps = 24
throat = lm["areas"][0]; rear = lm["areas"][1]
tc = Vector(throat["centre"]); rc = Vector(rear["centre"])
# prop rest orientation: long axis -> world axis of travel. We animate location
# only; rotation set once per segment so the long axis points at the body.
def key_prop(frame, loc, rot):
    prop.location = Vector(loc); prop.rotation_euler = rot
    prop.keyframe_insert(data_path="location", frame=frame)
    prop.keyframe_insert(data_path="rotation_euler", frame=frame)

# travel axes: front axis is Y (sign fsign); up is Z.
# throat: approach from front, tip enters mouth: prop centre travels from
# front-outside to just inside the mouth plane, then holds, withdraws.
f = fsign
throat_in = (tc.x, tc.y + f * 0.10, tc.z)   # tip near surface (centre offset)
throat_out = (tc.x, tc.y + f * 0.55, tc.z)  # clear of the body
# prop long axis is its local X after import (DoubleEnder long axis = X in GLB);
# rotate so local X points along -front (into the body): rotZ = 90deg if f=+1
rot_throat = (0, 0, math.radians(90) if f > 0 else math.radians(-90))
key_prop(1, throat_out, rot_throat)
key_prop(48, throat_in, rot_throat)     # in
key_prop(84, throat_in, rot_throat)     # hold
key_prop(120, throat_out, rot_throat)   # withdraw/settle
rear_in = (rc.x, rc.y - f * 0.14, rc.z)  # tip 0.03 past rear surface -> contact
rear_out = (rc.x, rc.y - f * 0.55, rc.z)
rot_rear = (0, 0, math.radians(-90) if f > 0 else math.radians(90))
key_prop(121, rear_out, rot_rear)       # CUT: new segment, new angle
key_prop(168, rear_in, rot_rear)
key_prop(204, rear_in, rot_rear)
key_prop(240, rear_out, rot_rear)
# ease the in/out: set interpolation to BEZIER (default) — keep, plus hold flats
# are already duplicate keys.

# --- face: jaw open + pucker during throat segment, brow, authored blinks
sk = body.data.shape_keys
def key_shape(name, frame, value):
    if not sk or name not in sk.key_blocks:
        print("SHAPE_MISSING", name); return
    kb = sk.key_blocks[name]
    kb.value = value
    kb.keyframe_insert(data_path="value", frame=frame)
jaw = lm.get("jaw_open_key", "facs_cbs_JawOpen_div2")
pucker = lm.get("pucker_key", "facs_bs_MouthPucker_div2")
browL = lm.get("brow_key", "facs_bs_BrowInnerUpLeft_div2")
browR = lm.get("brow_key_r", "facs_bs_BrowInnerUpRight_div2")
blinkL = lm.get("blink_key_l", "facs_cbs_EyeBlinkLeft_div2")
blinkR = lm.get("blink_key_r", "facs_cbs_EyeBlinkRight_div2")
for k in (jaw, pucker, browL, browR, blinkL, blinkR):
    key_shape(k, 1, 0.0)
# throat: jaw ramps open as prop arrives, holds through contact, closes after
for fr, v in ((1, 0.0), (36, 1.8), (84, 1.8), (108, 0.0), (120, 0.0)):
    key_shape(jaw, fr, v)
for fr, v in ((1, 0.0), (36, 1.0), (84, 1.0), (108, 0.0), (120, 0.0)):
    key_shape(pucker, fr, v)
    key_shape(browL, fr, v * 0.6)
    key_shape(browR, fr, v * 0.6)
# rear segment: smaller jaw/brow reaction, no pucker
for fr, v in ((121, 0.0), (168, 0.9), (204, 0.9), (240, 0.0)):
    key_shape(jaw, fr, v)
    key_shape(browL, fr, v * 0.5)
    key_shape(browR, fr, v * 0.5)
# authored blinks (labelled authored, not tracked timing): frames 30, 150, 210
for bf in (30, 150, 210):
    for fr, v in ((bf, 0.0), (bf + 2, 1.6), (bf + 4, 0.0)):
        key_shape(blinkL, fr, v); key_shape(blinkR, fr, v)
# lowerJaw bone follows the jaw morph (probe rule: bone + morph = real open)
pb = rig.pose.bones.get(lm.get("lowerjaw_bone", "lowerJaw"))
print("JAW_POSE_BONE", "lowerJaw" if pb else "MISSING")
if pb:
    for fr, v in ((1, 0.0), (36, 0.35), (84, 0.35), (108, 0.0), (120, 0.0),
                  (121, 0.0), (168, 0.18), (204, 0.18), (240, 0.0)):
        pb.rotation_euler.x = v
        pb.keyframe_insert(data_path="rotation_euler", frame=fr)
# breathing: gentle spine/chest rotation, whole clip (first existing control)
spine = None
for cand in ("spine.002", "spine.001", "spine", "chest", "torso"):
    if cand in rig.pose.bones:
        spine = rig.pose.bones[cand]
        print("BREATH_BONE", cand)
        break
if spine is None:
    print("BREATH_BONE none found — breathing via cloth/face motion only")
else:
    for fr in range(1, 241, 12):
        spine.rotation_euler.x = 0.012 * math.sin(2 * math.pi * fr / 96.0)
        spine.keyframe_insert(data_path="rotation_euler", frame=fr)

# --- cameras (3/4 angles, never pure 90deg side): front-3/4 for seg1, rear-3/4 seg2
def make_cam(name, loc, target):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.view_layer.objects.active
    cam.name = name
    cam.data.lens = 50
    con = cam.constraints.new("TRACK_TO")
    tgt = bpy.data.objects.new(name + "_target", None)
    tgt.location = Vector(target)
    bpy.context.collection.objects.link(tgt)
    con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    return cam
cam1 = make_cam("Cam_Throat", (tc.x + 0.55, tc.y + f * 0.85, tc.z + 0.35),
                (tc.x, tc.y, tc.z))
cam2 = make_cam("Cam_Rear", (rc.x - 0.55, rc.y - f * 0.85, rc.z + 0.30),
                (rc.x, rc.y, rc.z))
scene.camera = cam1
# camera cut via timeline markers
for fr, cam in ((1, cam1), (121, cam2)):
    m = scene.timeline_markers.new(name=f"cam_{fr}", frame=fr)
    m.camera = cam

# --- bright world + lights (no dark/moody lighting)
if bpy.data.worlds:
    world_obj = bpy.data.worlds[0]
else:
    world_obj = bpy.data.worlds.new("World")
scene.world = world_obj
world_obj.use_nodes = True
bg = None
for n in world_obj.node_tree.nodes:
    if n.type == "BACKGROUND":
        bg = n
        break
if bg is None:
    bg = world_obj.node_tree.nodes.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.92, 0.93, 0.95, 1.0)
bg.inputs["Strength"].default_value = 1.0
def light(name, energy, loc):
    bpy.ops.object.light_add(type="SUN", location=loc)
    l = bpy.context.view_layer.objects.active; l.name = name
    l.data.energy = energy
    return l
light("Key", 3.0, (2, -2, 4))
light("Fill", 1.5, (-2, 2, 3))
light("Rim", 1.0, (0, 3, 2))

# --- render settings (Cycles, denoise ON, 32 samples, bright plain bg)
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
# 720x405: same 16:9 framing as the v1 plan, Qhala-proven pixel count —
# the 960x540 + full-res textures OOM-killed the first render at image load.
scene.render.resolution_x = 720; scene.render.resolution_y = 405
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(os.path.dirname(OUT), "frames", "f")
os.makedirs(os.path.join(os.path.dirname(OUT), "frames"), exist_ok=True)
# hide sim meshes from render (already), keep body + prop visible
for sim in sims.values():
    sim.hide_render = True
body.hide_render = False; prop.hide_render = False

# --- bake cloth, then measure displacement per area
print("BAKING cloth 1-240 ...")
bpy.ops.ptcache.bake_all(bake=True)
meas = {"binds": binds, "areas": {}}
# rest = the STORED sim mesh (never evaluated frame 1, which can already
# carry cache drift). v1 measured against evaluated frame 1 and still caught
# the fall; stored-rest is the honest baseline.
for a in lm["areas"]:
    sim = sims[a["name"]]
    rest = [Vector(v.co) for v in sim.data.vertices]
    def positions(frame):
        scene.frame_set(frame)
        dg2 = bpy.context.evaluated_depsgraph_get()
        eo = dg2.objects.get(sim.name)
        m = eo.to_mesh() if eo else sim.data
        pos = [Vector(v.co) for v in m.vertices]
        if eo:
            eo.to_mesh_clear()
        return pos
    for label, fr in (("contact", 84 if a["name"] == "throat" else 204),
                      ("hold", 60 if a["name"] == "throat" else 186)):
        cur = positions(fr)
        ds = [(cur[i] - rest[i]).length for i in range(min(len(rest), len(cur)))]
        meas["areas"].setdefault(a["name"], {})[label] = {
            "frame": fr, "max_m": round(max(ds), 4) if ds else 0,
            "mean_m": round(sum(ds) / len(ds), 4) if ds else 0,
            "n_verts": len(ds)}
        print("DISP", a["name"], label, fr, meas["areas"][a["name"]][label])
    # gates: real contact must move the patch, and it must not explode.
    cmax = meas["areas"][a["name"]]["contact"]["max_m"]
    assert 0.005 <= cmax <= 0.5, \
        f"area {a['name']} contact max {cmax} m out of range — no contact or explosion"
json.dump(meas, open(os.path.join(os.path.dirname(OUT), "MEASURE.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT, json.dumps(meas))
