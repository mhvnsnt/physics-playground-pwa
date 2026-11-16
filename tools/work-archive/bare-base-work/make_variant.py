import bpy, sys, json
from mathutils import Vector
argv = sys.argv[sys.argv.index("--")+1:]
char, src, out_blend, out_json, out_png = argv
CONF = {
 "jessy": {"clothes": ["Jessy.Bra","Jessy.Pants","Jessy.shirt","Jessy.Tennis"],
           "body": "Jessy.Body", "rig": "Rig.BloodySussy",
           "fk": "upper_arm_fk.L", "parent": "upper_arm_parent.L", "hips": "hips",
           "rig_clothes_props": {"Jessy.shirt": "Clothes - Shirt", "Jessy.Bra": "Clothes - Bra", "Jessy.Pants": "Clothes - Jeans", "Jessy.Tennis": "Clothes - Shoes"},
           "mask_mods": ["Pants","Tennis","Bra"], "camera": "Camera"},
 "kiriko": {"clothes": ["PS Panty Mesh","Mask"],
           "body": "Kiriko Mesh", "rig": "Kiriko_RIGIFY",
           "fk": "upper_arm_fk.L", "parent": "upper_arm_parent.L", "hips": "hips",
           "rig_clothes_props": {}, "mask_mods": [], "camera": None},
 "qhala": {"clothes": [],
           "body": "qhala_body", "rig": "qhala_rig",
           "fk": "bip_UpperArm_fk_l", "parent": "bip_UpperArm_parent_l", "hips": "bip_pelvis_fk",
           "rig_clothes_props": {}, "mask_mods": [], "camera": None},
 "adri": {"clothes": ["Bottom","Bottom.001","Bra","Dress","Top","Pantie","Pastie"],
           "body": "Adri Mesh", "rig": "Adri Rig",
           "fk": "upper_arm_fk.L", "parent": "upper_arm_parent.L", "hips": "hips",
           "rig_clothes_props": {}, "mask_mods": [], "camera": "Wide Cam"},
}
c = CONF[char]
bpy.ops.wm.open_mainfile(filepath=src)
hidden, method = [], "hide_render"
rig = bpy.data.objects.get(c["rig"])
if c["rig_clothes_props"] and rig:
    method = "rig_clothes_switch"
    for mesh, prop in c["rig_clothes_props"].items():
        if prop in rig: rig[prop] = False
        o = bpy.data.objects.get(mesh)
        if o: hidden.append(mesh)
    bpy.context.view_layer.depsgraph.update()
else:
    for n in c["clothes"]:
        o = bpy.data.objects.get(n)
        if o:
            o.hide_render = True; o.hide_viewport = True; hidden.append(n)
body = bpy.data.objects.get(c["body"])
removed_mods = []
if body:
    for m in list(body.modifiers):
        if m.type == 'MASK' and m.name in c["mask_mods"]:
            mn = m.name; body.modifiers.remove(m); removed_mods.append(mn)
for o in bpy.data.objects:
    if o.name.startswith("WGT") or o.name.startswith("GZM_") or (char=="adri" and o.name=="Plane"):
        o.hide_render = True
# --- pose test ---
pose = {"bone": None, "method": None, "mean_disp": 0.0, "max_disp": 0.0, "worked": False}
def verts():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    eo = body.evaluated_get(dg); return [v.co.copy() for v in eo.data.vertices]
if rig and body:
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    before = verts()
    fk = rig.pose.bones.get(c["fk"]); parent = rig.pose.bones.get(c["parent"]) if c["parent"] else None
    tried = False
    if fk:
        orig_mode = fk.rotation_mode; orig_ikfk = parent["IK_FK"] if parent and "IK_FK" in parent else None
        if parent and orig_ikfk is not None: parent["IK_FK"] = 1.0
        fk.rotation_mode = 'XYZ'; fk.rotation_euler[0] = 0.35
        bpy.context.view_layer.depsgraph.update()
        after = verts(); ds = [(a-b).length for a,b in zip(after, before)]
        pose.update({"bone": c["fk"], "method": "fk_with_parent_IK_FK=1" if orig_ikfk is not None else "fk_direct",
                     "mean_disp": sum(ds)/len(ds) if ds else 0, "max_disp": max(ds) if ds else 0,
                     "worked": bool(ds and max(ds) > 0.001)})
        fk.rotation_euler[0] = 0.0
        if parent and orig_ikfk is not None: parent["IK_FK"] = orig_ikfk
        fk.rotation_mode = orig_mode; tried = True
    if not pose["worked"]:
        hp = rig.pose.bones.get(c["hips"])
        if hp:
            om = hp.rotation_mode; hp.rotation_mode = 'XYZ'; hp.rotation_euler[1] = 0.2
            bpy.context.view_layer.depsgraph.update()
            after = verts(); ds = [(a-b).length for a,b in zip(after, before)]
            pose.update({"bone": c["hips"], "method": "hips_rotation_fallback",
                         "mean_disp": sum(ds)/len(ds) if ds else 0, "max_disp": max(ds) if ds else 0,
                         "worked": bool(ds and max(ds) > 0.001)})
            hp.rotation_euler[1] = 0.0; hp.rotation_mode = om
    # clear stored pose to rest for proof render
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.transforms_clear()
    bpy.ops.object.mode_set(mode='OBJECT')
# --- render ---
scene = bpy.context.scene
scene.render.engine = 'CYCLES'; scene.cycles.samples = 16; scene.cycles.use_denoising = True; scene.cycles.device = 'CPU'
scene.render.resolution_x = 640; scene.render.resolution_y = 640; scene.render.filepath = out_png
if char == "adri":
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for m in o.modifiers:
                if m.type == 'SUBSURF' and m.render_levels > 1: m.render_levels = 1
world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg: bg.inputs[0].default_value = (0.35, 0.35, 0.35, 1.0); bg.inputs[1].default_value = 1.0
cam = None
if c["camera"] and bpy.data.objects.get(c["camera"]) and bpy.data.objects[c["camera"]].type == 'CAMERA':
    scene.camera = bpy.data.objects[c["camera"]]
if scene.camera is None or char in ("kiriko","qhala"):
    pts_all = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.hide_render and not o.name.startswith("WGT") and not o.name.startswith("GZM_"):
            mw = o.matrix_world; pts_all += [mw @ Vector(v) for v in o.bound_box]
    if pts_all:
        cen = sum(pts_all, Vector())/len(pts_all)
        size = max(max(v.x for v in pts_all)-min(v.x for v in pts_all), max(v.y for v in pts_all)-min(v.y for v in pts_all), max(v.z for v in pts_all)-min(v.z for v in pts_all))
    else:
        cen = Vector((0,0,1)); size = 2.0
    cd = bpy.data.cameras.new("BareCam"); co = bpy.data.objects.new("BareCam", cd); scene.collection.objects.link(co)
    co.location = cen + Vector((0, -size*1.6, size*0.35)); co.rotation_euler = (cen - co.location).to_track_quat('-Z','Y').to_euler()
    scene.camera = co
    for name, loc, en in [("BareKey", cen+Vector((2, -3, 4)), 800), ("BareFill", cen+Vector((-3, -2, 2)), 400), ("BareRim", cen+Vector((0, 3, 3)), 500)]:
        ld = bpy.data.lights.new(name, 'POINT'); lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo); lo.location = loc; ld.energy = en
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
bpy.ops.render.render(write_still=True)
rep = {"character": char, "source": src, "variant": out_blend, "clothes_hidden": hidden,
       "clothes_method": method, "clothes_not_found": [n for n in c["clothes"] if n not in hidden],
       "body_mask_modifiers_removed": removed_mods, "pose_test": pose, "rig": c["rig"], "render": out_png}
json.dump(rep, open(out_json, "w"), indent=1)
print("VARIANT_DONE", json.dumps(rep), flush=True)
