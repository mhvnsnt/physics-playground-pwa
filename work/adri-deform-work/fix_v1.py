"""Surgical fix pass on the v1 work blend (avoids reloading the 355 MB
original + re-running TEXCAP scaling, both of which OOM-killed three times).
Opens adri_deform_work.blend, then:
 1. repoints images >1024 px at the already-downscaled tex/ copies (no
    scaling, no saving — originals untouched);
 2. strips the broken Armature modifier from Prop_DoubleEnder (it pointed at
    the deleted import armature and broke collision — rear contact was 0.0011);
 3. rebuilds both pin groups as a real ring (0 inside 0.5r, ramp to 1 at
    0.75r) — v1's ramp left only 3 fully-pinned throat verts and the patch
    free-fell 49 m;
 4. sets 720x405 + persistent data;
 5. re-bakes cloth, re-measures vs stored rest, asserts contact range;
 6. saves adri_deform_work3.blend.
Usage: blender -b --python fix_v1.py (no args; paths fixed below)."""
import bpy, json, os
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
SRC = os.path.join(W, "adri_deform_work.blend")
OUT = os.path.join(W, "adri_deform_work3.blend")
TEXDIR = os.path.join(W, "tex")
lm = json.load(open(os.path.join(W, "landmarks.json")))

bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects["Adri Mesh"]
rig = bpy.data.objects["Adri Rig"]
scene = bpy.context.scene

# 1. texture repoint (tex copies already exist)
n_rep = 0
for img in bpy.data.images:
    if img.size[0] <= 1024 and img.size[1] <= 1024:
        continue
    src = bpy.path.abspath(img.filepath) if img.filepath else ""
    base = os.path.basename(src) or (img.name.replace(" ", "_") + ".png")
    dst = os.path.join(TEXDIR, base)
    if os.path.exists(dst):
        img.filepath = dst
        # v3 lesson: img.reload() forces every 4096^2 packed image into RAM
        # at once (~64 MB each x 74) and OOM-killed the fix pass. Never reload
        # here — instead drop the packed pixels so the render loads the tex
        # copy lazily from the file on demand.
        try:
            img.unpack(method="REMOVE")
            print("UNPACKED", img.name)
        except Exception as e:
            print("UNPACK_SKIP", img.name, repr(e))
        print("REPOINT", img.name, img.size[:], "->", dst)
        n_rep += 1
    else:
        print("TEXCOPY_MISSING", img.name, base)
print("REPOINTED", n_rep)

# 2. prop: strip Armature modifier, keep Collision
prop = bpy.data.objects.get("Prop_DoubleEnder")
print("PROP_MODS_BEFORE", [(m.type, m.name) for m in prop.modifiers])
for m in list(prop.modifiers):
    if m.type == "ARMATURE":
        prop.modifiers.remove(m)
print("PROP_MODS_AFTER", [(m.type, m.name) for m in prop.modifiers])
assert any(m.type == "COLLISION" for m in prop.modifiers), "prop lost Collision"

# 3. pin rings
mw = body.matrix_world
for a in lm["areas"]:
    sim = bpy.data.objects.get(f"Adri Mesh.{a['name']}_sim")
    c = Vector(a["centre"]); rad = a["radius"]
    world = [mw @ v.co for v in sim.data.vertices]
    pin = sim.vertex_groups.get("pin")
    if pin is None:
        pin = sim.vertex_groups.new(name="pin")
    npin = 0
    for i, co in enumerate(world):
        d = (co - c).length
        if d < 0.5 * rad:
            w = 0.0
        elif d < 0.75 * rad:
            w = (d - 0.5 * rad) / (0.25 * rad)
        else:
            w = 1.0
        if w >= 0.99:
            npin += 1
        pin.add([i], w, "REPLACE")
    print("PINRING", a["name"], "fully_pinned", npin, "of", len(world))
    assert npin >= 20, f"pin ring too small for {a['name']}: {npin}"

# 4. render settings
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
scene.render.resolution_x = 720; scene.render.resolution_y = 405
scene.render.resolution_percentage = 100

# 5. re-bake + measure vs stored rest
# v4 lesson: bake_all silently skips already-baked caches (fix pass 1 showed
# zero "bake: frame" lines and byte-identical displacement). Free first, set
# the frame range per cache like Kiriko v4, then bake.
print("REBAKING cloth ...")
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == "CLOTH":
            _m.point_cache.frame_start = 1
            _m.point_cache.frame_end = 240
bpy.ops.ptcache.free_bake_all()
bpy.ops.ptcache.bake_all(bake=True)
print("BAKE_DONE")
meas = {"areas": {}}
for a in lm["areas"]:
    sim = bpy.data.objects.get(f"Adri Mesh.{a['name']}_sim")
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
    cmax = meas["areas"][a["name"]]["contact"]["max_m"]
    assert 0.005 <= cmax <= 0.5, \
        f"area {a['name']} contact max {cmax} m out of range"
json.dump(meas, open(os.path.join(W, "MEASURE3.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("FIX_DONE", OUT, json.dumps(meas))
