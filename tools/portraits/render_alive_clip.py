"""Render mid-clip portrait + alive MP4 from a real character GLB.
Blender 5.2 LTS. Does NOT overwrite source GLBs.

Usage:
  blender -b --python render_alive_clip.py -- \
    <glb> <clipNameOrAuto> <slug> <outdir> [seconds] [camera=bust|fullbody] [fps]

Blender 5 layered Actions require matching action_slot (OB<armature>).
When UAL keys live on a metarig but meshes skin a Rigify deform rig,
COPY_TRANSFORMS constraints bridge metarig -> DEF-* on the skin rig.
"""
import bpy, math, os, sys, shutil, subprocess, re
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, CLIP, SLUG, OUTDIR = argv[:4]
SECONDS = float(argv[4]) if len(argv) > 4 else 3.0
CAMERA = (argv[5] if len(argv) > 5 else "fullbody").lower()
FPS = int(argv[6]) if len(argv) > 6 else 12
os.makedirs(OUTDIR, exist_ok=True)
FRAMES = os.path.join(OUTDIR, f"_frames_{SLUG}")
# Allow resume: only wipe if FORCE_WIPE=1 or no existing frames
if os.environ.get("FORCE_WIPE", "1") == "1":
    shutil.rmtree(FRAMES, ignore_errors=True)
os.makedirs(FRAMES, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

for o in bpy.data.objects:
    if o.name.startswith("WGT") or o.name.lower().startswith("icosphere"):
        o.hide_render = True
        o.hide_viewport = True
    if "cube" in o.name.lower() and o.type == "MESH":
        # helper cubes from some exports
        if o.name in ("Cube", "Cube.001", "Cube.002"):
            o.hide_render = True
            o.hide_viewport = True

arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
arms.sort(key=lambda a: len(a.pose.bones), reverse=True)
print("ARMS", [(a.name, len(a.pose.bones)) for a in arms])
print("ACTIONS", [a.name for a in bpy.data.actions])

def slot_id(s):
    return getattr(s, "identifier", None) or str(s)

def find_action(want):
    acts = list(bpy.data.actions)
    if not acts:
        return None
    if want and want != "auto":
        for a in acts:
            if a.name == want:
                return a
        for a in acts:
            if want.lower() in a.name.lower() or a.name.lower() in want.lower():
                return a
    for a in acts:
        n = a.name.lower()
        if "idle" in n or "life" in n or "step" in n or "authored" in n:
            return a
    return acts[0]

def assign_action(rig, action):
    if not action:
        return False
    if not rig.animation_data:
        rig.animation_data_create()
    ad = rig.animation_data
    ad.action = action
    want = "OB" + rig.name
    slot = None
    for s in action.slots:
        if slot_id(s) == want:
            slot = s
            break
    if slot is None:
        try:
            suit = list(ad.action_suitable_slots)
            if suit:
                slot = suit[0]
        except Exception:
            pass
    if slot is None and len(action.slots):
        slot = action.slots[0]
    if slot is not None:
        try:
            ad.action_slot = slot
        except Exception as e:
            print("SLOT_FAIL", rig.name, e)
            return False
    print("ASSIGN", rig.name, action.name, "slot", slot_id(slot) if slot else None)
    return True

def skin_targets():
    """Map armature name -> list of mesh objects skinned to it."""
    m = {}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        for mod in o.modifiers:
            if mod.type == "ARMATURE" and mod.object:
                m.setdefault(mod.object.name, []).append(o.name)
    return m

def bridge_metarig_to_skin(action):
    """If action keys a non-skin armature but meshes skin another, bridge with COPY_TRANSFORMS."""
    skins = skin_targets()
    if not skins or not action:
        return None, None
    # Which slots does the action have?
    slot_arms = []
    for s in action.slots:
        sid = slot_id(s)
        if sid and sid.startswith("OB"):
            slot_arms.append(sid[2:])
    skin_arm_names = set(skins.keys())
    # Prefer a slot arm that is NOT a skin target (metarig) + a skin arm
    meta = None
    skin_rig = None
    for name in slot_arms:
        obj = bpy.data.objects.get(name)
        if not obj or obj.type != "ARMATURE":
            continue
        if name not in skin_arm_names and meta is None:
            meta = obj
        if name in skin_arm_names and skin_rig is None:
            skin_rig = obj
    # If only one arm total and it's skinned, no bridge needed
    if skin_rig is None:
        # pick largest skinned arm
        for a in arms:
            if a.name in skin_arm_names:
                skin_rig = a
                break
    if meta is None or skin_rig is None or meta == skin_rig:
        return None, skin_rig
    # Count fcurves per slot — only bridge if meta has the bulk of keys
    counts = {}
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    counts[slot_id(cb.slot)] = len(cb.fcurves)
    except Exception as e:
        print("CB_COUNT_ERR", e)
    print("SLOT_FCURVES", counts)
    meta_n = counts.get("OB" + meta.name, 0)
    skin_n = counts.get("OB" + skin_rig.name, 0)
    if meta_n < 20 or meta_n <= skin_n:
        print("BRIDGE_SKIP meta keys not dominant", meta_n, skin_n)
        return None, skin_rig
    print("BRIDGE", meta.name, "->", skin_rig.name, "meta_fc", meta_n, "skin_fc", skin_n)
    meta_names = {b.name for b in meta.pose.bones}
    n = 0
    for qb in skin_rig.pose.bones:
        cands = []
        n0 = qb.name
        if n0.startswith("DEF-"):
            cands.append(n0[4:])
        if n0.startswith("ORG-"):
            cands.append(n0[4:])
        if n0.startswith("MCH-"):
            cands.append(n0[4:])
        cands.append(n0)
        src = None
        for c in cands:
            if c in meta_names:
                src = c
                break
        if not src:
            continue
        # Only constrain DEF deform bones (and a few ORG) to avoid fighting IK
        if not (qb.name.startswith("DEF-") or qb.name.startswith("ORG-")):
            continue
        while qb.constraints:
            qb.constraints.remove(qb.constraints[0])
        c = qb.constraints.new("COPY_TRANSFORMS")
        c.target = meta
        c.subtarget = src
        c.mix_mode = "REPLACE"
        c.target_space = "WORLD"
        c.owner_space = "WORLD"
        n += 1
    print("BRIDGE_CONSTRAINTS", n)
    return meta, skin_rig

action = find_action(CLIP)
print("CHOSEN_ACTION", action.name if action else None, "requested", CLIP)

# Assign action to every armature that has a matching slot
assigned = []
if action:
    for a in arms:
        want = "OB" + a.name
        if any(slot_id(s) == want for s in action.slots) or not action.slots:
            if assign_action(a, action):
                assigned.append(a.name)

meta, skin_rig = bridge_metarig_to_skin(action) if action else (None, None)
rig = skin_rig or (arms[0] if arms else None)
if meta and action:
    assign_action(meta, action)
if skin_rig and action and "OB" + skin_rig.name in [slot_id(s) for s in action.slots]:
    # Keep skin slot too if present (collar etc.) but bridge overrides DEF
    assign_action(skin_rig, action)

# Verify living pose (hand span) after assign+bridge
def hand_span(arm):
    if not arm:
        return None
    locs = []
    for b in arm.pose.bones:
        ln = b.name.lower()
        if "hand" in ln and ("def-" in ln or ln.endswith("_l") or ln.endswith("_r") or "ik" in ln):
            if "tweak" in ln or "mch" in ln:
                continue
            locs.append((arm.matrix_world @ b.matrix).to_translation())
    if len(locs) < 2:
        return None
    xs = [p.x for p in locs]
    return round(max(xs) - min(xs), 3)

sc = bpy.context.scene
sc.render.fps = FPS
if action:
    f0, f1 = int(action.frame_range[0]), int(action.frame_range[1])
    if f1 <= f0:
        f1 = f0 + int(FPS * SECONDS)
    span = max(1, f1 - f0)
    # Prefer mid-clip window of SECONDS; if clip shorter, use full clip (may be < SECONDS)
    need = max(1, int(round(FPS * SECONDS)) - 1)
    if span <= need:
        render_start, render_end = f0, f1
    else:
        mid = f0 + span // 2
        render_start = max(f0, mid - need // 2)
        render_end = min(f1, render_start + need)
        if render_end - render_start < need:
            render_start = max(f0, render_end - need)
    sc.frame_start = render_start
    sc.frame_end = render_end
    mid_frame = (render_start + render_end) // 2
else:
    sc.frame_start = 1
    sc.frame_end = int(FPS * SECONDS)
    mid_frame = (sc.frame_start + sc.frame_end) // 2
    print("NO_ACTION — rest pose honestly")

sc.frame_set(mid_frame)
bpy.context.view_layer.update()
span_meta = hand_span(meta) if meta else None
span_skin = hand_span(skin_rig or rig)
print("HAND_SPAN meta", span_meta, "skin", span_skin, "FRAMES", sc.frame_start, sc.frame_end, "mid", mid_frame)

def add_light(type_, name, loc, energy, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, type_)
    data.energy = energy
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    return obj

add_light("AREA", "Key", (2.2, -2.5, 3.2), 400, (1.0, 0.97, 0.92))
add_light("AREA", "Fill", (-2.8, -1.2, 2.0), 160, (0.75, 0.82, 1.0))
add_light("AREA", "Rim", (0.2, 3.0, 2.4), 200, (1.0, 0.8, 0.9))
add_light("SUN", "Sun", (0, 0, 5), 2.5, (1.0, 0.98, 0.95))
world = bpy.data.worlds.new("AliveWorld")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.08, 0.07, 0.12, 1)
    bg.inputs[1].default_value = 0.6
sc.world = world

cam_data = bpy.data.cameras.new("AliveCam")
cam = bpy.data.objects.new("AliveCam", cam_data)
bpy.context.collection.objects.link(cam)
sc.camera = cam
cam_data.lens = 50 if CAMERA == "fullbody" else 70
cam_data.clip_start = 0.01
cam_data.clip_end = 200

def _is_body_mesh(o):
    """Prefer skinned character meshes; skip helpers / tiny deco that ruin framing."""
    if o.type != "MESH" or o.hide_render:
        return False
    ln = o.name.lower()
    if ln.startswith("icosphere") or o.name.startswith("Cube"):
        return False
    if "tiny" in ln or "helper" in ln or "collider" in ln:
        return False
    # Prefer meshes bound to an armature (character skin)
    has_arm = any(m.type == "ARMATURE" for m in o.modifiers)
    if has_arm:
        return True
    # Fallback: known body name tokens when no armature mod yet
    return any(tok in ln for tok in ("body", "head", "mesh", "skin", "tongue", "hair", "cloth", "outfit"))

def eval_bbox():
    deps = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    found = False
    used = []
    for o in bpy.data.objects:
        if not _is_body_mesh(o):
            continue
        try:
            eo = o.evaluated_get(deps)
            mesh = eo.to_mesh()
            if not len(mesh.vertices):
                eo.to_mesh_clear()
                continue
            # Reject microscopic meshes (eyes/decals) that pull the camera in
            # Measure local extent first
            local = [v.co for v in mesh.vertices]
            lx = max(v.x for v in local) - min(v.x for v in local)
            ly = max(v.y for v in local) - min(v.y for v in local)
            lz = max(v.z for v in local) - min(v.z for v in local)
            if max(lx, ly, lz) < 0.02:
                eo.to_mesh_clear()
                continue
            for v in mesh.vertices:
                w = eo.matrix_world @ v.co
                mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
                maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
            eo.to_mesh_clear()
            found = True
            used.append(o.name)
        except Exception as e:
            print("BBOX_SKIP", o.name, e)
    print("BBOX_MESHES", used)
    return mins, maxs, found

def add_ground(z0):
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, z0))
    ground = bpy.context.active_object
    ground.name = "AliveGround"
    mat = bpy.data.materials.new("AliveGroundMat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.18, 0.18, 0.22, 1)
        bsdf.inputs["Roughness"].default_value = 0.85
    ground.data.materials.append(mat)
    return ground

def place_feet_on_ground():
    """Feet on Z=0 at frame_start, then per-frame Z so lowest mesh stays grounded."""
    sc.frame_set(sc.frame_start)
    bpy.context.view_layer.update()
    mins, maxs, found = eval_bbox()
    if not found:
        return 0.0
    dz0 = -mins.z
    roots = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.parent is None]
    for o in roots:
        o.location.z += dz0
    bpy.context.view_layer.update()
    print("PLACE_GROUND dz", round(dz0, 4))
    for o in roots:
        o.keyframe_insert(data_path="location", index=2, frame=sc.frame_start)
    for fr in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        mins, maxs, found = eval_bbox()
        if not found:
            continue
        dz = -mins.z
        for o in roots:
            if abs(dz) >= 1e-5:
                o.location.z += dz
            o.keyframe_insert(data_path="location", index=2, frame=fr)
        bpy.context.view_layer.update()
    sc.frame_set(sc.frame_start)
    bpy.context.view_layer.update()
    print("PLACE_GROUND per-frame plant", sc.frame_start, "-", sc.frame_end)
    return 0.0

def fit_camera():
    """Fit ONCE on upright rest/start frame. World-Z up locked — never track a spinning bbox."""
    bpy.context.view_layer.update()
    mins, maxs, found = eval_bbox()
    if not found:
        print("NO_BBOX"); return
    size = maxs - mins
    # Character standing on Z=0 ground: aim at mid-height
    centre = Vector(((mins.x + maxs.x) * 0.5, (mins.y + maxs.y) * 0.5, max(0.0, mins.z) + size.z * 0.45))
    if CAMERA == "fullbody":
        dim = max(size.x * 0.5, size.z * 0.55, 0.5)
        dist = dim * 3.6
        cam.location = (centre.x, centre.y - dist, centre.z + size.z * 0.08)
        cam_data.lens = 50
    else:
        centre.z = max(0.0, mins.z) + size.z * 0.78
        dim = max(size.x * 0.5, size.z * 0.25, 0.25)
        dist = dim * 3.0
        cam.location = (centre.x, centre.y - dist, centre.z)
        cam_data.lens = 70
    # Lock roll: track -Z look, +Z world up (Blender)
    direction = centre - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    # Force zero roll relative to world up
    cam.rotation_euler.y = 0.0
    print("CAM", CAMERA, tuple(round(v, 3) for v in cam.location), "size", tuple(round(v, 3) for v in size),
          "height_z", round(size.z, 3))

try:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
except Exception:
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except Exception:
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = 12
if sc.render.engine.startswith("BLENDER_EEVEE"):
    try:
        sc.eevee.taa_render_samples = int(os.environ.get("ALIVE_TAA", "8"))
    except Exception:
        pass
# t61: phone portrait 720×1280 (or ALIVE_RES_PCT scale)
sc.render.resolution_x = int(os.environ.get("ALIVE_RES_X", "720"))
sc.render.resolution_y = int(os.environ.get("ALIVE_RES_Y", "1280" if CAMERA == "fullbody" else "720"))
sc.render.resolution_percentage = int(os.environ.get("ALIVE_RES_PCT", "100"))
sc.render.image_settings.file_format = "PNG"
sc.render.film_transparent = False

# t61: place feet, ground, fit camera ONCE on frame_start (upright) — never re-fit mid tumbling
sc.frame_set(sc.frame_start)
place_feet_on_ground()
add_ground(0.0)
fit_camera()
# Midclip still from mid_frame but SAME locked camera (no re-fit)
sc.frame_set(mid_frame)
portrait = os.path.join(OUTDIR, f"{SLUG}_midclip.png")
sc.render.filepath = portrait
bpy.ops.render.render(write_still=True)
print("PORTRAIT", portrait, os.path.getsize(portrait) if os.path.exists(portrait) else 0)
# Keep locked fullbody cam for the whole animation

sc.render.filepath = os.path.join(FRAMES, "f_")
bpy.ops.render.render(animation=True)
nframes = len([f for f in os.listdir(FRAMES) if f.endswith(".png")])
print("RENDERED_FRAMES", nframes)

mp4 = os.path.join(OUTDIR, f"{SLUG}-alive.mp4")
pngs = sorted(f for f in os.listdir(FRAMES) if f.endswith(".png"))
if pngs:
    sample = pngs[0]
    m = re.search(r"(\d+)\.png$", sample)
    digits = len(m.group(1))
    start_n = int(m.group(1))
    prefix = sample[: m.start(1)]
    pattern = os.path.join(FRAMES, f"{prefix}%0{digits}d.png")
    cmd = [
        "ffmpeg", "-y", "-framerate", str(FPS),
        "-start_number", str(start_n),
        "-i", pattern,
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        mp4,
    ]
    print("FFMPEG", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("FFMPEG_RC", r.returncode)
    if r.returncode != 0:
        print(r.stderr[-800:])
    else:
        print("MP4", mp4, os.path.getsize(mp4))
else:
    print("NO_FRAMES")

meta_path = os.path.join(OUTDIR, f"{SLUG}-meta.txt")
with open(meta_path, "w") as f:
    f.write(f"glb={GLB}\nclip_requested={CLIP}\nclip_used={action.name if action else 'NONE'}\n")
    f.write(f"camera={CAMERA}\nfps={FPS}\nseconds_requested={SECONDS}\n")
    f.write(f"mid_frame={mid_frame}\nframes={sc.frame_start}-{sc.frame_end}\n")
    f.write(f"assigned_arms={assigned}\nbridge_meta={meta.name if meta else None}\nskin_rig={skin_rig.name if skin_rig else None}\n")
    f.write(f"hand_span_meta={span_meta}\nhand_span_skin={span_skin}\n")
    f.write(f"portrait={portrait}\nmp4={mp4 if os.path.exists(mp4) else 'FAILED'}\n")
print("DONE", SLUG)
