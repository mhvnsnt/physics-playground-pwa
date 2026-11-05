"""Render a person GLB + toy/prop GLB in one scene (interaction / situation proxy).
Uses existing Idle/Step/Interact clips only — no commercial rips.
Usage:
  blender -b --python render_person_toy.py -- \
    <person.glb> <toy.glb> <slug> <outdir> [seconds] [fps]
"""
import bpy, os, sys, shutil, subprocess, re
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
PERSON, TOY, SLUG, OUTDIR = argv[:4]
SECONDS = float(argv[4]) if len(argv) > 4 else 3.0
FPS = int(argv[5]) if len(argv) > 5 else 12
os.makedirs(OUTDIR, exist_ok=True)
FRAMES = os.path.join(OUTDIR, f"_frames_{SLUG}")
shutil.rmtree(FRAMES, ignore_errors=True)
os.makedirs(FRAMES, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)

def slot_id(s):
    return getattr(s, "identifier", None) or str(s)

def assign_action(rig, action):
    if not action or not rig:
        return False
    if not rig.animation_data:
        rig.animation_data_create()
    ad = rig.animation_data
    ad.action = action
    want = "OB" + rig.name
    slot = next((s for s in action.slots if slot_id(s) == want), None)
    if slot is None and action.slots:
        try:
            suit = list(ad.action_suitable_slots)
            slot = suit[0] if suit else action.slots[0]
        except Exception:
            slot = action.slots[0]
    if slot is not None:
        try:
            ad.action_slot = slot
        except Exception as e:
            print("SLOT_FAIL", e); return False
    print("ASSIGN", rig.name, action.name, slot_id(slot) if slot else None)
    return True

def import_glb(path, prefix):
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=path)
    added = [bpy.data.objects[n] for n in bpy.data.objects.keys() if n not in before]
    # namespace lightly
    for o in added:
        if not o.name.startswith(prefix):
            o.name = f"{prefix}{o.name}"
    return added

print("IMPORT person", PERSON)
p_objs = import_glb(PERSON, "P_")
print("IMPORT toy", TOY)
t_objs = import_glb(TOY, "T_")

# Hide helpers
for o in bpy.data.objects:
    if o.name.startswith("WGT") or "icosphere" in o.name.lower() or o.name in ("P_Cube", "T_Cube", "Cube"):
        o.hide_render = True
        o.hide_viewport = True

p_arms = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.startswith("P_")]
p_arms.sort(key=lambda a: len(a.pose.bones), reverse=True)
print("P_ARMS", [(a.name, len(a.pose.bones)) for a in p_arms])
# Actions created on import keep original names
acts = list(bpy.data.actions)
print("ACTIONS", [a.name for a in acts])
# Prefer Interact, else Idle, else Step, else first
pick = None
for key in ("interact", "idle", "step", "life", "walk"):
    for a in acts:
        if key in a.name.lower():
            pick = a; break
    if pick: break
if not pick and acts:
    pick = acts[0]
print("CHOSEN", pick.name if pick else None)

# Assign to person arms that match slots; bridge if needed
skin_map = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("P_"):
        continue
    for m in o.modifiers:
        if m.type == "ARMATURE" and m.object:
            skin_map.setdefault(m.object.name, []).append(o)

meta = skin = None
if pick:
    for a in p_arms:
        want = "OB" + a.name
        # glTF slots use original names before rename — try both
        # After rename, object is P_Rig but slot may still be OBRig
        orig = a.name[2:] if a.name.startswith("P_") else a.name
        has = any(slot_id(s) in ("OB" + a.name, "OB" + orig) for s in pick.slots) or not pick.slots
        if has:
            # temporarily match slot by trying both names via action_suitable
            assign_action(a, pick)
    # Bridge: find metarig (not in skin_map) vs skin
    for a in p_arms:
        orig = a.name[2:] if a.name.startswith("P_") else a.name
        skinned = a.name in skin_map or any(k.endswith(orig) or k == a.name for k in skin_map)
        # skin_map keys are current object names
        if a.name in skin_map:
            skin = a
        else:
            # check if any mesh points here
            pass
    for a in p_arms:
        if a.name in skin_map:
            skin = a
        elif meta is None:
            meta = a
    # Recount: prefer arm with most bones that has meshes
    if skin is None:
        for a in p_arms:
            if a.name in skin_map:
                skin = a; break
    if meta and skin and meta != skin and pick:
        # fcurve dominance
        counts = {}
        try:
            for layer in pick.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        counts[slot_id(cb.slot)] = len(cb.fcurves)
        except Exception:
            pass
        print("SLOT_FC", counts)
        # Bridge using original bone names on meta
        meta_names = {b.name for b in meta.pose.bones}
        n = 0
        for qb in skin.pose.bones:
            if not (qb.name.startswith("DEF-") or qb.name.startswith("ORG-")):
                continue
            cands = [qb.name[4:] if qb.name.startswith(("DEF-", "ORG-", "MCH-")[:4]) or qb.name.startswith("DEF-") or qb.name.startswith("ORG-") else qb.name]
            # fix cands
            cands = []
            n0 = qb.name
            if n0.startswith("DEF-"): cands.append(n0[4:])
            if n0.startswith("ORG-"): cands.append(n0[4:])
            cands.append(n0)
            src = next((c for c in cands if c in meta_names), None)
            if not src: continue
            while qb.constraints: qb.constraints.remove(qb.constraints[0])
            c = qb.constraints.new("COPY_TRANSFORMS")
            c.target = meta; c.subtarget = src
            c.mix_mode = "REPLACE"; c.target_space = "WORLD"; c.owner_space = "WORLD"
            n += 1
        print("BRIDGED", n, meta.name, "->", skin.name)
        assign_action(meta, pick)

# Place toy near person pelvis / hand
def bbox_of(prefix):
    deps = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9,)*3); maxs = Vector((-1e9,)*3); ok=False
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or not o.name.startswith(prefix):
            continue
        try:
            eo = o.evaluated_get(deps); mesh = eo.to_mesh()
            for v in mesh.vertices:
                w = eo.matrix_world @ v.co
                for i in range(3):
                    mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
            eo.to_mesh_clear(); ok=True
        except Exception:
            pass
    return (mins, maxs, ok)

sc = bpy.context.scene
sc.frame_set(1)
bpy.context.view_layer.update()
pmins, pmaxs, pok = bbox_of("P_")
# Parent all toy root objects — move toy empties/meshes
toy_roots = [o for o in bpy.data.objects if o.name.startswith("T_") and o.parent is None]
# Target: in front of pelvis
if pok:
    pelvis = Vector(((pmins.x+pmaxs.x)/2, (pmins.y+pmaxs.y)/2 - 0.15, pmins.z + (pmaxs.z-pmins.z)*0.45))
else:
    pelvis = Vector((0, -0.3, 0.9))
# Get toy bbox
tmins, tmaxs, tok = bbox_of("T_")
if tok:
    tcentre = (tmins+tmaxs)*0.5
    offset = pelvis - tcentre
    # scale toy if huge
    tsize = (tmaxs-tmins).length
    psize = (pmaxs-pmins).length if pok else 2.0
    scale = 1.0
    if tsize > psize * 0.6:
        scale = (psize * 0.35) / max(tsize, 1e-3)
    for o in toy_roots:
        o.location = o.location + offset
        o.scale = o.scale * scale
    print("TOY_PLACE offset", tuple(round(x,3) for x in offset), "scale", round(scale,3), "roots", len(toy_roots))
else:
    for o in toy_roots:
        o.location = pelvis
    print("TOY_PLACE fallback", tuple(round(x,3) for x in pelvis))

# Frame range from action
sc.render.fps = FPS
if pick:
    f0, f1 = int(pick.frame_range[0]), int(pick.frame_range[1])
    span = max(1, f1 - f0)
    need = max(1, int(round(FPS * SECONDS)) - 1)
    if span <= need:
        sc.frame_start, sc.frame_end = f0, f1
    else:
        mid = f0 + span // 2
        sc.frame_start = max(f0, mid - need // 2)
        sc.frame_end = min(f1, sc.frame_start + need)
    mid_frame = (sc.frame_start + sc.frame_end) // 2
else:
    sc.frame_start, sc.frame_end = 1, int(FPS * SECONDS)
    mid_frame = (sc.frame_start + sc.frame_end) // 2

# Lights + camera fullbody covering both
def add_light(type_, name, loc, energy, color=(1,1,1)):
    data = bpy.data.lights.new(name, type_)
    data.energy = energy; data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj); obj.location = loc
add_light("AREA", "Key", (2.5, -3.0, 3.0), 300, (1,0.95,0.9))
add_light("AREA", "Fill", (-3.0, -1.5, 2.0), 100, (0.7,0.8,1))
add_light("AREA", "Rim", (0.5, 3.0, 2.5), 160, (1,0.75,0.9))
world = bpy.data.worlds.new("W"); world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.06,0.05,0.1,1); bg.inputs[1].default_value = 0.5
sc.world = world

cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam); sc.camera = cam; cam_data.lens = 45

def fit():
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9,)*3); maxs = Vector((-1e9,)*3); ok=False
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render: continue
        if "cube" in o.name.lower(): continue
        try:
            eo=o.evaluated_get(deps); mesh=eo.to_mesh()
            for v in mesh.vertices:
                w=eo.matrix_world@v.co
                for i in range(3):
                    mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
            eo.to_mesh_clear(); ok=True
        except Exception: pass
    if not ok: return
    centre=(mins+maxs)*0.5; size=maxs-mins
    dim=max(size.x, size.z, 0.5)*0.7
    dist=dim*2.8
    cam.location=(centre.x+dist*0.1, centre.y-dist, centre.z+dist*0.05)
    cam.rotation_euler=(centre-cam.location).to_track_quat("-Z","Y").to_euler()
    print("CAM", tuple(round(v,3) for v in cam.location), "size", tuple(round(v,3) for v in size))

sc.frame_set(mid_frame); fit()
try: sc.render.engine="BLENDER_EEVEE_NEXT"
except Exception:
    try: sc.render.engine="BLENDER_EEVEE"
    except Exception: sc.render.engine="CYCLES"
if sc.render.engine.startswith("BLENDER_EEVEE"):
    try: sc.eevee.taa_render_samples=8
    except Exception: pass
sc.render.resolution_x=512; sc.render.resolution_y=512
sc.render.image_settings.file_format="PNG"

portrait=os.path.join(OUTDIR, f"{SLUG}_midclip.png")
sc.render.filepath=portrait
bpy.ops.render.render(write_still=True)
print("PORTRAIT", portrait, os.path.getsize(portrait) if os.path.exists(portrait) else 0)

sc.render.filepath=os.path.join(FRAMES, "f_")
bpy.ops.render.render(animation=True)
nframes=len([f for f in os.listdir(FRAMES) if f.endswith(".png")])
print("RENDERED_FRAMES", nframes)

mp4=os.path.join(OUTDIR, f"{SLUG}-alive.mp4")
pngs=sorted(f for f in os.listdir(FRAMES) if f.endswith(".png"))
if pngs:
    m=re.search(r"(\d+)\.png$", pngs[0]); digits=len(m.group(1)); start_n=int(m.group(1))
    prefix=pngs[0][:m.start(1)]
    pattern=os.path.join(FRAMES, f"{prefix}%0{digits}d.png")
    cmd=["ffmpeg","-y","-framerate",str(FPS),"-start_number",str(start_n),"-i",pattern,
         "-c:v","libx264","-pix_fmt","yuv420p","-crf","20", mp4]
    r=subprocess.run(cmd, capture_output=True, text=True)
    print("FFMPEG_RC", r.returncode, "MP4", os.path.getsize(mp4) if os.path.exists(mp4) else 0)
else:
    print("NO_FRAMES")

with open(os.path.join(OUTDIR, f"{SLUG}-meta.txt"), "w") as f:
    f.write(f"person={PERSON}\ntoy={TOY}\nclip={pick.name if pick else None}\n")
    f.write(f"frames={sc.frame_start}-{sc.frame_end}\nfps={FPS}\n")
    f.write(f"note=person+toy situation from OUR files; not two-character mocap\n")
print("DONE", SLUG)
