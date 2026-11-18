#!/usr/bin/env python3
"""Blender 4.0.2 headless: build Honeybebou aesthetic assets (no DAZ base needed).
  1. honeybebou_hair.glb — procedural curly brown bob + 3 flower clips
     (Megami afro v2 REFIT-FINAL pattern: clustered curl blobs; built
     procedurally here instead of reshaping the 1M-vert afro sculpt)
  2. honeybebou_collar.glb — procedural radial-pleat ruff (white / pink lining)
  3. honeybebou_braces.glb — metal brackets upper+lower front teeth + wire
Scale: G8F metres from NECK-JAW.json / UV-ANCHORS.json.
  head center (0, 0.0175, 1.6333); crown r p95 0.1076; neckLower z 1.5557
  r 0.0601; mouth width 0.0595; upper teeth front z~1.6244-1.631 y~-0.08.
Colors: MEASURED-COLORS.json canonical palette.
Out: /tmp/honey-assets/*.glb
"""
import bpy, bmesh, json, math, os, random
from mathutils import Matrix, Vector

OUT = "/tmp/honey-assets"
os.makedirs(OUT, exist_ok=True)
random.seed(2375345066557785)

PAL = json.load(open(os.path.expanduser(
    "~/workspace/_honeybebou-newmodel-20261117/model/MEASURED-COLORS.json")))["canonical_palette"]

def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) + (1.0,)

def mat(name, color, rough=0.85, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = color
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    return m


def add_icosphere(bm, radius, matrix, mat_idx=None):
    """create_icosphere returns only verts in 4.0; find the new faces by set difference."""
    before = set(bm.faces)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius, matrix=matrix)
    if mat_idx is not None:
        for f in set(bm.faces) - before:
            f.material_index = mat_idx

def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- hair
def build_hair():
    clean_scene()
    browns = [mat("HairBrown", hx(PAL["hair_brown"]), 0.9),
              mat("HairBrownLight", (0.30, 0.16, 0.11, 1.0), 0.9),  # v3 fix: 0.42 was washing to pale pink under the Sun
              mat("HairBrownDark", (0.24, 0.12, 0.10, 1.0), 0.9)]
    # v5: cap center = TRUE geometric head center (crown 1.7488 + chin
    # 1.5171)/2 = 1.633 — NOT the head bone (1.5789, at the skull base).
    # v4 used the head bone and left the crown bald. R_xy 0.12 keeps the
    # shell just inside the head (true crown p95 0.1272); curls sit outside.
    C = Vector((-0.0034, 0.0069, 1.633))
    R = Vector((0.12, 0.12, 0.135))
    bm = bmesh.new()
    # cap: ellipsoid shell, face opening cut (front-lower quadrant removed)
    cap = bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=28, radius=1.0)
    for v in cap["verts"]:
        v.co = Vector((v.co.x * R.x + C.x, v.co.y * R.y + C.y, v.co.z * R.z + C.z))
    kill = [f for f in bm.faces
            if f.calc_center_median().y < -0.01 and f.calc_center_median().z < 1.66]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    # curl clusters on the shell (fibonacci directions, upper + sides + back)
    n_cl = 170
    golden = math.pi * (3.0 - math.sqrt(5.0))
    placed = 0
    for i in range(n_cl):
        y = 1.0 - (i / (n_cl - 1.0)) * 1.85  # 1.0 .. -0.85 (top to below equator)
        r_xy = math.sqrt(max(0.0, 1.0 - y * y))
        th = golden * i
        d = Vector((math.cos(th) * r_xy, math.sin(th) * r_xy, y))
        # skip deep-front (face opening) except a bang fringe row
        front = d.y < -0.55
        if front and d.z < 0.45:
            continue
        p = Vector((C.x + d.x * R.x, C.y + d.y * R.y, C.z + d.z * R.z))
        # back of head hangs lower (bob to z~1.47): push back clusters down
        if d.y > 0.55 and p.z > 1.50:
            p.z -= 0.03
        n = d.normalized()
        t = Vector((-n.y, n.x, 0)).normalized() if abs(n.z) < 0.9 else Vector((1, 0, 0))
        mi = random.randrange(3)
        # v5: smaller curls + tighter offsets — v4's outer surface sat
        # ~3 cm beyond the head (afro-big); a bob is ~1.5 cm of volume.
        for k, (off, rr) in enumerate(((n * 0.004, 0.013), (n * 0.009 + t * 0.006, 0.0095),
                                       (n * 0.003 - t * 0.007, 0.0085))):
            add_icosphere(bm, rr, Matrix.Translation(p + off), mi)
        placed += 1
    # bang fringe: curls along the front hairline (true brows z~1.64)
    for k in range(14):
        t = -0.75 + k * (1.5 / 13.0)
        x = t * 0.095
        z = 1.66 - 0.012 * (x / 0.095) ** 2
        p = Vector((x, -0.095, z))
        mi = random.randrange(3)
        add_icosphere(bm, 0.013, Matrix.Translation(p), mi)
    # extra crown clusters: fibonacci thins near the pole — fill the top.
    # v6: 42 -> 80 clusters, spread 0.045 -> 0.06 — v5 left a bare patch
    # at the crown/front-top where the head skin showed through.
    for i in range(80):
        a = i * 2.39996
        rr = 0.06 * math.sqrt(random.random())
        x, y = math.cos(a) * rr, math.sin(a) * rr
        z = math.sqrt(max(0.0, 1.0 - (x * x + y * y) / 1.0))
        d = Vector((x, y, 0.55 + 0.45 * z))
        p = Vector((C.x + d.x * R.x, C.y + d.y * R.y, C.z + d.z * R.z))
        n = d.normalized()
        t = Vector((-n.y, n.x, 0)).normalized() if abs(n.z) < 0.9 else Vector((1, 0, 0))
        mi = random.randrange(3)
        for off, rrr in ((n * 0.004, 0.013), (n * 0.009 + t * 0.006, 0.0095)):
            add_icosphere(bm, rrr, Matrix.Translation(p + off), mi)
    print("hair clusters placed:", placed)
    me = bpy.data.meshes.new("HoneybebouHair")
    bm.to_mesh(me)
    bm.free()
    # smooth shading: curls must read as soft curls, not crystals
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new("HoneybebouHair", me)
    bpy.context.scene.collection.objects.link(ob)
    for m in browns:
        me.materials.append(m)
    # flower clips: 5-petal flowers (pink L front, orange R front, yellow top)
    flowers = [("FlowerPink", hx(PAL["flower_clip_pink"]), Vector((-0.105, -0.095, 1.645)), 0.016),
               ("FlowerOrange", (0.91, 0.53, 0.44, 1.0), Vector((0.105, -0.095, 1.645)), 0.015),
               ("FlowerYellow", (0.91, 0.78, 0.29, 1.0), Vector((-0.055, -0.10, 1.675)), 0.013)]
    for name, color, pos, pr in flowers:
        fm = mat(name, color, 0.6)
        fbm = bmesh.new()
        for k in range(5):
            a = k * 2 * math.pi / 5.0
            off = Vector((math.cos(a) * pr, math.sin(a) * pr * 0.55, 0))
            rot = Matrix.Rotation(a, 4, 'Z')
            sc = Matrix.Diagonal(Vector((pr * 0.62, pr * 0.34, pr * 0.22, 1.0)))
            mtx = Matrix.Translation(pos + off) @ rot @ sc
            add_icosphere(fbm, 1.0, mtx)
        add_icosphere(fbm, pr * 0.32, Matrix.Translation(pos + Vector((0, 0, pr * 0.1))))
        fme = bpy.data.meshes.new(name)
        fbm.to_mesh(fme)
        fbm.free()
        fob = bpy.data.objects.new(name, fme)
        bpy.context.scene.collection.objects.link(fob)
        fme.materials.append(fm)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "honeybebou_hair.glb"),
                              export_format='GLB')
    print("HAIR exported; verts:", len(me.vertices))

# ---------------------------------------------------------------- collar
def build_collar():
    clean_scene()
    white = mat("CollarWhite", (1.0, 1.0, 1.0, 1.0), 0.9)
    pink = mat("CollarPinkLining", hx(PAL["collar_pink_lining"]), 0.9)
    bm = bmesh.new()
    N = 28
    z0 = 1.5028           # TRUE neckLower height (pose bone, NECK-JAW-v2)
    r_in = 0.085           # TRUE neckLower radius median 0.0781 + margin
    r_out = 0.145          # reel: ruff spans ~1.6x face width, not 3.5x
    z_out = 1.47           # outer edge drops just below the neck
    cx, cy = 0.0, 0.0336   # TRUE neck axis (neckLower x,y)
    for i in range(N):
        a0 = i * 2 * math.pi / N
        a1 = (i + 1) * 2 * math.pi / N
        fold = 0.022 if i % 2 == 0 else -0.022  # alternating pleat tilt
        # top surface (white): inner ring -> outer edge, outer z zigzags
        p = []
        p.append(Vector((cx + r_in * math.cos(a0), cy + r_in * math.sin(a0), z0)))
        p.append(Vector((cx + r_in * math.cos(a1), cy + r_in * math.sin(a1), z0)))
        p.append(Vector((cx + r_out * math.cos(a1), cy + r_out * math.sin(a1), z_out + fold)))
        p.append(Vector((cx + r_out * math.cos(a0), cy + r_out * math.sin(a0), z_out - fold)))
        vs = [bm.verts.new(v) for v in p]
        f = bm.faces.new(vs)
        f.material_index = 0
        # bottom surface (pink lining), offset down, reversed winding
        q = [v + Vector((0, 0, -0.0016)) for v in p]
        vs2 = [bm.verts.new(v) for v in q]
        f2 = bm.faces.new((vs2[3], vs2[2], vs2[1], vs2[0]))
        f2.material_index = 1
    me = bpy.data.meshes.new("HoneybebouCollar")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("HoneybebouCollar", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(white)
    me.materials.append(pink)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "honeybebou_collar.glb"),
                              export_format='GLB')
    print("COLLAR exported; verts:", len(me.vertices), "faces:", len(me.polygons))

# ---------------------------------------------------------------- braces
def build_braces():
    clean_scene()
    metal = mat("BracesMetal", hx(PAL["braces_metal"]), 0.35, 0.9)
    wire_m = mat("BracesWire", (0.75, 0.75, 0.78, 1.0), 0.25, 1.0)
    xs = [-0.0225, -0.0135, -0.0045, 0.0045, 0.0135, 0.0225]
    # UPPER and LOWER are separate meshes so the lower can follow the jaw
    # when the mouth opens. v4: TRUE (pose) positions — LipUpperMiddle
    # z=1.545, LipLowerMiddle z=1.5321, jaw pivot (-0.0047,-0.0147,1.5875)
    # (NECK-JAW-v2). v1-v3 braces sat ~8 cm too high (at the nose).
    up_bm, lo_bm = bmesh.new(), bmesh.new()
    centers_u, centers_l = [], []
    for x in xs:
        # upper row: front teeth z~1.540, front face y~-0.088, arc curves back
        y = -0.088 + 0.006 * (x / 0.0275) ** 2
        centers_u.append(Vector((x, y - 0.0012, 1.540)))
        bmesh.ops.create_cube(up_bm, size=1.0,
                              matrix=Matrix.Translation((x, y, 1.540)) @
                              Matrix.Diagonal(Vector((0.0075, 0.0025, 0.0045, 1.0))))
        # lower row
        yl = -0.082 + 0.006 * (x / 0.0275) ** 2
        centers_l.append(Vector((x, yl - 0.0012, 1.528)))
        bmesh.ops.create_cube(lo_bm, size=1.0,
                              matrix=Matrix.Translation((x, yl, 1.528)) @
                              Matrix.Diagonal(Vector((0.007, 0.0025, 0.004, 1.0))))
    for bm, name in ((up_bm, "HoneybebouBracesUpper"), (lo_bm, "HoneybebouBracesLower")):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(metal)
    print("BRACES brackets upper+lower verts:", 96)
    # wires: thin tubes through the bracket centers
    for name, centers in (("BraceWireUpper", centers_u), ("BraceWireLower", centers_l)):
        cu = bpy.data.curves.new(name, 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = 0.0006
        cu.bevel_resolution = 3
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(len(centers) - 1)
        for bp, c in zip(sp.bezier_points, centers):
            bp.co = c
            bp.handle_left_type = 'AUTO'
            bp.handle_right_type = 'AUTO'
        wob = bpy.data.objects.new(name, cu)
        bpy.context.scene.collection.objects.link(wob)
        cu.materials.append(wire_m)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "honeybebou_braces.glb"),
                              export_format='GLB')
    print("BRACES exported (upper+lower bracket meshes + 2 wires)")

build_hair()
build_collar()
build_braces()
print("ALL ASSETS DONE")
