#!/usr/bin/env python3
"""Blender 4.0.2 headless: STAND-IN assembly render (NOT the likeness).
Kiriko.glb mesh is used ONLY as a G8F UV/scale stand-in to prove the
aesthetic assets seat correctly: paint composite on the face material,
Honeybebou hair (bob+flowers), collar, braces. Her own hair mesh hidden.
Framing matches the reel (head + shoulders, portrait).
Out: /tmp/honey-render/*.png
"""
import bpy, math, os
from mathutils import Matrix, Vector

OUT = "/tmp/honey-render"
os.makedirs(OUT, exist_ok=True)
WORK = os.path.expanduser("~/workspace/_honeybebou-newmodel-20261117/model")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/tmp/kiriko-demesh.glb")
# TRIM (memory is tight on this VM — other lanes are running heavy jobs):
# delete Kiriko's own hair mesh outright (217k verts; Honeybebou bob replaces it)
for nm in [o.name for o in bpy.context.scene.objects]:
    if ('Hair' in nm and 'Honeybebou' not in nm) or nm == 'Icosphere':
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)
            print("DELETED:", nm)
# crop the Kiriko mesh below the neck (keep head + neck + collar zone only)
import bmesh as _bmesh
km = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name == 'Kiriko Mesh'][0]
_bm = _bmesh.new()
_bm.from_mesh(km.data)
kill = [v for v in _bm.verts if (km.matrix_world @ v.co).z < 1.50]
_bmesh.ops.delete(_bm, geom=kill, context='VERTS')
_bm.to_mesh(km.data)
_bm.free()
print("TRIMMED Kiriko mesh verts:", len(km.data.vertices))
for f in ("honeybebou_hair.glb", "honeybebou_collar.glb", "honeybebou_braces.glb"):
    bpy.ops.import_scene.gltf(filepath=os.path.join("/tmp/honey-assets", f))

# paint composite onto the Face material's image texture node
comp = bpy.data.images.load(os.path.join(WORK, "honeybebou_paint_on_face.png"))
for m in bpy.data.materials:
    if m.name == "PHONE_Face-3":
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                n.image = comp
                print("PAINT applied to", m.name, "via", n.name)
# lips material also samples face_D -> same composite (lips zone included)
for m in bpy.data.materials:
    if m.name == "PHONE_Lips-3":
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                n.image = comp
                print("PAINT applied to", m.name, "via", n.name)

# camera + Cycles CPU (Workbench needs libEGL.so.1, which does NOT exist on
# this VM — no system libEGL, apt broken; Cycles CPU needs no GL)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 32
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
# lights (Cycles has no studio lights): key + fill + rim
def light(name, kind, energy, loc, rot):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = rot
    return lo
light("SunKey", 'SUN', 0.9, (0.5, -1.0, 2.0), (math.radians(50), 0, math.radians(-30)))  # v4: 1.2 washed the top curls pale
light("AreaFill", 'AREA', 60.0, (-0.6, -0.8, 1.7), (math.radians(80), 0, math.radians(30)))
light("AreaRim", 'AREA', 40.0, (0.3, 0.8, 1.9), (math.radians(110), 0, math.radians(160)))
sc.render.resolution_x = 540
sc.render.resolution_y = 720
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam

def look_at(cam, target, loc, lens=50):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    # up='Y' (camera local up). up='Z' is DEGENERATE for a camera (-Z and
    # +Z are the same axis) — it rolled the 3/4 + side shots 90 deg in v3.
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens

def shot(name, target, loc, lens=50):
    look_at(cam, target, loc, lens)
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)

# v4 targets: TRUE (pose/evaluated) positions (NECK-JAW-v2) — face center
# z~1.58, mouth z~1.544, eyes z~1.61. v1-v3 targets were ~7 cm too high.
shot("standin_front.png", (0, 0, 1.58), (0, -0.55, 1.62), 55)
shot("standin_threequarter.png", (0, 0, 1.58), (0.38, -0.42, 1.66), 55)
shot("standin_side_hair.png", (0, 0, 1.56), (0.55, -0.08, 1.62), 55)

print("RENDERS DONE")
