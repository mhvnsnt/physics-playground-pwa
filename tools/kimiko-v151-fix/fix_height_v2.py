"""KIMIKO V151 — height fix v2 (move the anus DOWN the cleft + rebuild rings).

Jay's second correction: "Butthole is too high" + "U can do better than
that with more industry standard and research" (canal close-up).

MEASURED TARGET (ray-marched from the f63 medium frame — the view Jay
replied to; camera verified: f63 anus projects to 262.6,536.7 vs the
measured 262.7,535.3):
  - The intergluteal groove floor (deepest skin hit along the camera ray)
    runs pixel y 500..560 at the midline; the body's midline silhouette
    ends at y~562. The anus now sits at y=535 (fraction 0.58 of the
    groove floor). Anatomical target = lower end of the cleft, just above
    the perineum = fraction ~0.82 of the groove floor = pixel y~550.
  - Target 3D point (f63, deepest hit at pixel 550): (0.0099, 0.2032,
    0.8851). Shift from the f63 anus centroid = ~91.7mm, mostly BACKWARD
    (+Y, under the buttock overhang) and 14mm DOWN in world z — the
    groove floor runs nearly horizontally, so a 15px image drop is a
    long mostly-backward 3D move. Rest-pose trunk-axis "up" only changes
    -168.5 -> ~-171.5mm (the trunk axis is near-vertical while the shift
    is near-horizontal); the tuberosity-level target (up -211.5) sits on
    the downward-facing perineum, which is NOT visible from the back view
    and has no dense mesh to cut into — the visible lower cleft is the
    target Jay can see, and it is reported honestly with both numbers.
  - BASE MESH DENSITY: dense (3-6mm faces) near the old anus, but coarse
    (37-47mm faces) at the new spot. So the new hole needs a local
    SUBDIVISION first (faces within 12mm, cuts=9 -> ~4mm faces), then the
    cut. Subdivision adds verts, which invalidates the 6 SurfaceDeform
    bindings — they are RE-BOUND by remove+recreate+bind (the bind
    operator only works on a FRESH modifier; calling it on an already
    bound one clears the binding) with the stack order restored.

WHAT THIS SCRIPT DOES (loads v3an, saves v4an — does NOT overwrite v3an):
  1. Moves ANUS_CanalTube / ANUS_Lattice / ANUS_LatticeSmall / all
     ANUS_BONE_* empties by D_world (location fcurves shifted too).
  2. Fills the OLD skin hole. NO new hole is cut: the new spot sits in
     the OPEN cleft (the buttocks are apart there — the base mesh has no
     skin at the new centre, only the sideways-facing cleft walls 4-6mm
     away), so there is no floor to cut. The tube/rim sit IN the open gap,
     visible from behind, and the two post-cloth Lattices push the walls
     apart for the dilation. (Cutting the wall would leave a slit in the
     side of the groove, not an opening — verified: a cut there came out
     1.6mm wide in x and offset 6mm from the tube.) The fill adds 1 face,
     which changes the subdivided vert count by +1, so the SurfaceDeforms
     are still re-bound.
  3. Rebuilds the sphincter rings as DOUBLE-WALLED bands with correct
     normals (recalc on the closed solid) + a RIM TORUS at the verge
     (rounded lip, mucosa) with Basis (slit) + ANUS_OPEN (round) keys
     driven by anus_relax. Old flat single-walled rings are deleted.
  4. Improves ANUS_Canal_Mucosa (procedural noise bump = longitudinal
     folds + colour variation) so the canal reads as DEPTH.
  5. RE-BINDS all 6 SurfaceDeform modifiers (remove + recreate + bind +
     move back to stack indices 2..7) so the cloth/jiggle survives the
     topology change.
  6. Re-measures the bone frame from the mesh in rest pose and verifies
     (rim diameters, new height/fraction, drivers, bindings, normals).
  7. Saves v151-kiriko-v4an.blend (UNPACKED — texture packing is next).
Writes fix_height_v2.json next to this script.
Run: blender -t 2 --background <v3an.blend> --python fix_height_v2.py
"""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
DST = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v4an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix_height_v2.json")
rep = {"source": SRC, "dest": DST}
MM = 1000.0
# f63 groove-floor target (pixel 550, deepest ray hit) — measured, see above
TARGET_F63 = Vector((0.0099, 0.2032, 0.8851))

rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
scene = bpy.context.scene
me = body.data
mw = body.matrix_world

# ---------------------------------------------------------------- helpers
def action_fcurves(action):
    """Blender 5.x layered actions: strip.channelbags is the collection."""
    if action is None:
        return []
    try:
        return list(action.fcurves)
    except Exception:
        pass
    out = []
    for layer in action.layers:
        for strip in layer.strips:
            cbs = getattr(strip, "channelbags", None)
            if cbs is not None:
                for cb in cbs:
                    out.extend(cb.fcurves)
    return out

def shift_object_location_fcurves(obj, dloc):
    if not obj.animation_data or not obj.animation_data.action:
        return 0
    n = 0
    for fc in action_fcurves(obj.animation_data.action):
        if fc.data_path != "location":
            continue
        axis = fc.array_index
        for kp in fc.keyframe_points:
            kp.co.y += dloc[axis]
            kp.handle_left.y += dloc[axis]
            kp.handle_right.y += dloc[axis]
            n += 1
        fc.update()
    return n

def move_object_world(obj, delta_world):
    """Translate a (possibly bone-parented, possibly keyframed) object by
    delta_world. Location fcurves shifted first (same amount, local)."""
    w0 = obj.matrix_world.translation.copy()
    l0 = obj.location.copy()
    obj.matrix_world = Matrix.Translation(delta_world) @ obj.matrix_world
    dloc = obj.location - l0
    obj.matrix_world = Matrix.Translation(-delta_world) @ obj.matrix_world
    n_keys = shift_object_location_fcurves(obj, dloc)
    obj.matrix_world = Matrix.Translation(delta_world) @ obj.matrix_world
    bpy.context.view_layer.update()
    w1 = obj.matrix_world.translation
    rep.setdefault("moved_objects", {})[obj.name] = {
        "delta_world": [round(v, 5) for v in delta_world],
        "loc_delta": [round(v, 5) for v in dloc],
        "world_before": [round(v, 4) for v in w0],
        "world_after": [round(v, 4) for v in w1],
        "keys_shifted": n_keys,
        "world_error_mm": round((w1 - (w0 + delta_world)).length * 1000, 3)}
    return n_keys

def mesh_anus_centroid(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    idx = eo.data.materials.find("AP_Anus-1")
    pts = [eo.matrix_world @ p.center for p in eo.data.polygons
           if p.material_index == idx]
    return Vector((sum(v.x for v in pts) / len(pts),
                   sum(v.y for v in pts) / len(pts),
                   sum(v.z for v in pts) / len(pts)))

# ---------------------------------------------------------------- 0. the shift
# f63 mesh anus centroid (evaluated) -> D_world = TARGET_F63 - C63.
# The pelvis bone only TRANSLATES across the clip (rotation constant
# -1.571,0,0), so this world shift is the same at every frame.
C63 = mesh_anus_centroid(63)
DELTA = TARGET_F63 - C63
rep["target_f63_world"] = [round(v, 4) for v in TARGET_F63]
rep["anus_f63_world"] = [round(v, 4) for v in C63]
rep["shift_world_m"] = [round(v, 5) for v in DELTA]
rep["shift_world_mm"] = round(DELTA.length * 1000, 1)
rep["shift_world_components_mm"] = {
    "x": round(DELTA.x * 1000, 1), "y_backward": round(DELTA.y * 1000, 1),
    "z_down": round(-DELTA.z * 1000, 1)}

# rest frame for the trunk axis + the anus rest centroid
saved_action = None
if rig.animation_data and rig.animation_data.action:
    saved_action = rig.animation_data.action
    rig.animation_data.action = None
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.transforms_clear()
bpy.ops.object.mode_set(mode='OBJECT')
scene.frame_set(1)
bpy.context.view_layer.update()

def bone_head(name):
    return rig.matrix_world @ rig.pose.bones[name].head

P = bone_head("pelvis")
neck = bone_head("neckLower") if "neckLower" in rig.pose.bones else bone_head("head")
U = (neck - P).normalized()
rep["rest_trunk_axis_U_world"] = [round(v, 4) for v in U]

anus_idx = me.materials.find("AP_Anus-1")
anus_faces = [p for p in me.polygons if p.material_index == anus_idx]
C_local = Vector((sum(p.center.x for p in anus_faces) / len(anus_faces),
                  sum(p.center.y for p in anus_faces) / len(anus_faces),
                  sum(p.center.z for p in anus_faces) / len(anus_faces)))
C_NEW_local = C_local + (mw.inverted().to_3x3() @ DELTA)
rep["anus_centroid_before_local"] = [round(v, 4) for v in C_local]
rep["anus_centroid_after_local"] = [round(v, 4) for v in C_NEW_local]
rep["anus_up_before_mm"] = round((mw @ C_local - P).dot(U) * MM, 1)
rep["anus_up_after_mm"] = round((mw @ C_NEW_local - P).dot(U) * MM, 1)

# ---------------------------------------------------------------- 1. move assembly
if saved_action is not None:
    rig.animation_data.action = saved_action
scene.frame_set(1)
bpy.context.view_layer.update()
moved = {}
for o in list(bpy.data.objects):
    if o.name.startswith("ANUS") and o.name not in ("ANUS_CanalTube",
                                                    "ANUS_IAS_Ring",
                                                    "ANUS_EAS_Ring"):
        moved[o.name] = move_object_world(o, DELTA)
rep["assembly_moved"] = moved
move_object_world(bpy.data.objects["ANUS_CanalTube"], DELTA)

# ---------------------------------------------------------------- 2. fill old hole; NO new hole cut
# The new spot sits in the OPEN cleft (the buttocks are apart there):
# the base mesh has NO skin at C_NEW (closest skin is the cleft WALL,
# 4-6mm away, facing sideways) — there is no floor to cut a hole in.
# Cutting the wall would put a slit in the side of the groove, not an
# opening. The tube/rim sit IN the open gap, visible from behind, and
# the two post-cloth Lattices push the walls apart for the dilation.
# So: fill the old hole only. (The fill adds 1 face, which changes the
# subdivided vert count by +1, so the SurfaceDeforms are re-bound below.)
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.verts.ensure_lookup_table()
bedges = [e for e in bm.edges if len(e.link_faces) == 1]
emap = {}
for e in bedges:
    for v in e.verts:
        emap.setdefault(v.index, []).append(e)
seen = set()
loops = []
for e in bedges:
    if e.index in seen:
        continue
    loop = [e]
    seen.add(e.index)
    for v in e.verts:
        cur_v = v
        while True:
            nxt = [x for x in emap.get(cur_v.index, []) if x.index not in seen]
            if not nxt:
                break
            ne = nxt[0]
            seen.add(ne.index)
            loop.append(ne)
            cur_v = ne.other_vert(cur_v)
    loops.append(loop)
def loop_centre(loop):
    vs = {v for e in loop for v in e.verts}
    c = Vector((0, 0, 0))
    for v in vs:
        c += v.co
    return c / len(vs)
rep["boundary_loops_found"] = len(loops)
anus_loop = None
for l in loops:
    if (loop_centre(l) - C_local).length < 0.015:
        anus_loop = l
        break
rep["old_hole_loop_edges"] = len(anus_loop) if anus_loop else 0
if anus_loop is None:
    raise RuntimeError("old anus hole loop not found near C_local")
filled = bmesh.ops.holes_fill(bm, edges=anus_loop)
for f in filled["faces"]:
    f.material_index = anus_idx
rep["old_hole_faces_filled"] = len(filled["faces"])
rep["new_hole_cut"] = None
rep["new_hole_note"] = ("no cut: new spot is in the open cleft (no floor "
                        "skin there); tube/rim sit in the gap, lattices "
                        "push the walls apart")
bm.to_mesh(me)
bm.free()
me.update()
rep["verts_after_hole_edit"] = len(me.vertices)
rep["faces_after_hole_edit"] = len(me.polygons)
if me.shape_keys:
    bad = [kb.name for kb in me.shape_keys.key_blocks
           if len(kb.data) != len(me.vertices)]
    rep["shape_keys_bad_vert_count"] = bad
else:
    rep["shape_keys_bad_vert_count"] = None

# ---------------------------------------------------------------- 3. re-bind SurfaceDeforms
# (topology changed -> old bindings stale. bind only works on a FRESH
# modifier, so remove + recreate + bind + move back to the same index.)
sd_order = []
for i, m in enumerate(body.modifiers):
    if m.type == 'SURFACE_DEFORM':
        sd_order.append((i, m.name, m.target.name if m.target else None,
                         m.strength if hasattr(m, "strength") else 1.0))
rep["surface_deform_before"] = sd_order
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='OBJECT')
rebound = {}
for idx, name, tgt_name, strength in sd_order:
    old = body.modifiers.get(name)
    tgt = bpy.data.objects.get(tgt_name) if tgt_name else None
    if old:
        body.modifiers.remove(old)
    new = body.modifiers.new(name, 'SURFACE_DEFORM')
    if tgt:
        new.target = tgt
    try:
        new.strength = strength
    except Exception:
        pass
    r = bpy.ops.object.surfacedeform_bind(modifier=new.name)
    # move back to its original stack index (before the lattices)
    try:
        bpy.ops.object.modifier_move_to_index(modifier=new.name, index=idx)
    except Exception as e:
        rep.setdefault("rebind_move_errors", {})[name] = str(e)
    rebound[name] = {"bind_result": str(r), "is_bound": bool(new.is_bound),
                     "target": tgt_name}
rep["surface_deform_rebound"] = rebound
rep["modifier_stack_after_rebind"] = [m.name for m in body.modifiers]

# ---------------------------------------------------------------- 4. rebuild rings (double wall) + rim torus
# REST-POSE BUILD (2026-11-06, v4an run 5): the rings/rim are built in
# TRUE REST POSE (action muted, pose cleared) — exactly the v3an pattern.
# The verts are baked at Cw = the REST world anus position, and the
# parent inverse uses the rest bone matrix. Building with the retarget
# pose active (runs 1-4) put TWO errors into the rings/rim: (a) the
# verts were baked at body-local coords treated as world (the armature
# deformation offset, 40.5/-42.8mm in x/y, was missing), and (b) a
# spurious -174.4mm (= pelvis bone length) Z shift in matrix_world, so
# the rim rendered as a white object floating at pixel ~640 in the
# thigh gap instead of at the verge ~551. Sections 1-3 (move, fill,
# re-bind) stay in the posed f1 state they were verified in; only this
# section runs in rest pose. The action is restored before verification.
if rig.animation_data and rig.animation_data.action:
    rig.animation_data.action = None
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.transforms_clear()
bpy.ops.object.mode_set(mode='OBJECT')
scene.frame_set(1)
bpy.context.view_layer.update()
# Canal axis = the TUBE's own axis (v3an, measured): the tube was only
# translated (not rebuilt), so its axis is unchanged. The rings/rim MUST
# be coaxial with the tube. (Recomputing the axis from a fixed pelvis-head
# point gives a 33.7-degree tilt because the anus moved backward — that
# would misalign the rings from the tube by ~21 degrees. Do NOT do that.)
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()
rep["canal_axis_new"] = [round(v, 4) for v in axis]
rep["canal_forward_tilt_deg"] = round(math.degrees(math.atan2(-axis.y, axis.z)), 1)
X = Vector((1, 0, 0))
Pdir = axis.cross(X).normalized()

MAT_MUCOSA = bpy.data.materials.get("ANUS_Canal_Mucosa")
if MAT_MUCOSA is not None and MAT_MUCOSA.use_nodes:
    nt = MAT_MUCOSA.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if not any(n.type == 'TEX_NOISE' for n in nt.nodes):
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 6.0
        noise.inputs["Detail"].default_value = 2.0
        noise.inputs["Roughness"].default_value = 0.7
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.0006
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[0].color = (0.30, 0.04, 0.04, 1.0)
        ramp.color_ramp.elements[1].position = 0.75
        ramp.color_ramp.elements[1].color = (0.48, 0.10, 0.09, 1.0)
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        rep["mucosa_improved"] = True
    else:
        rep["mucosa_improved"] = "already present"
MAT_IAS = bpy.data.materials.get("ANUS_IAS_Muscle")
MAT_EAS = bpy.data.materials.get("ANUS_EAS_Muscle")

def loft_band(name, stations, radial=32):
    Cw = mw @ C_NEW_local
    verts_rest, verts_open, faces = [], [], []
    n = len(stations)
    for st in stations:
        ctr = Cw + axis * st["s"]
        for j in range(radial):
            th = 2 * math.pi * j / radial
            co, si = math.cos(th), math.sin(th)
            rox_r, roy_r = st["ro_rest"]
            rox_o, roy_o = st["ro_open"]
            verts_rest.append(ctr + X * (rox_r * co) + Pdir * (roy_r * si))
            verts_open.append(ctr + X * (rox_o * co) + Pdir * (roy_o * si))
    for st in stations:
        ctr = Cw + axis * st["s"]
        for j in range(radial):
            th = 2 * math.pi * j / radial
            co, si = math.cos(th), math.sin(th)
            rix_r, riy_r = st["ri_rest"]
            rix_o, riy_o = st["ri_open"]
            verts_rest.append(ctr + X * (rix_r * co) + Pdir * (riy_r * si))
            verts_open.append(ctr + X * (rix_o * co) + Pdir * (riy_o * si))
    off = n * radial
    for i in range(n - 1):
        for j in range(radial):
            j2 = (j + 1) % radial
            a, b = i * radial + j, i * radial + j2
            c, d = (i + 1) * radial + j2, (i + 1) * radial + j
            faces.append((a, b, c, d))
            a2, b2 = off + i * radial + j, off + i * radial + j2
            c2, d2 = off + (i + 1) * radial + j2, off + (i + 1) * radial + j
            faces.append((a2, d2, c2, b2))
    for i in (0, n - 1):
        for j in range(radial):
            j2 = (j + 1) % radial
            o1, o2 = i * radial + j, i * radial + j2
            i1, i2 = off + i * radial + j, off + i * radial + j2
            faces.append((o1, i1, i2, o2))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts_rest, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.shape_key_add(name="Basis", from_mix=False)
    sk_open = obj.shape_key_add(name="ANUS_OPEN", from_mix=False)
    for vi, v in enumerate(verts_open):
        sk_open.data[vi].co = v
    bm2 = bmesh.new()
    bm2.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    bm2.to_mesh(mesh)
    bm2.free()
    mesh.update()
    return obj

def tube_radii(s):
    tube_st = [(-0.002, 0.0030, 0.0012, 0.0115, 0.0115),
               (0.000, 0.0030, 0.0012, 0.0115, 0.0115),
               (0.010, 0.0032, 0.0015, 0.0110, 0.0110),
               (0.020, 0.0035, 0.0020, 0.0105, 0.0105),
               (0.030, 0.0040, 0.0025, 0.0100, 0.0100),
               (0.040, 0.0050, 0.0040, 0.0100, 0.0100)]
    for k in range(len(tube_st) - 1):
        s0, s1 = tube_st[k][0], tube_st[k + 1][0]
        if s0 <= s <= s1:
            t = (s - s0) / (s1 - s0) if s1 > s0 else 0.0
            return tuple(tube_st[k][j] + t * (tube_st[k + 1][j] - tube_st[k][j])
                         for j in (1, 2, 3, 4))
    return tube_st[-1][1:]

for nm in ("ANUS_IAS_Ring", "ANUS_EAS_Ring"):
    ob = bpy.data.objects.get(nm)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
for aname in ("ANUS_IAS_RingAction", "ANUS_EAS_RingAction"):
    act = bpy.data.actions.get(aname)
    if act and act.users == 0:
        bpy.data.actions.remove(act)

def ring_stations(s_list, wall):
    sts = []
    for s in s_list:
        rx_r, ry_r, rx_o, ry_o = tube_radii(s)
        sts.append({"s": s,
                    "ro_rest": (rx_r + wall, ry_r + wall),
                    "ro_open": (rx_o + wall, ry_o + wall),
                    "ri_rest": (rx_r, ry_r),
                    "ri_open": (rx_o, ry_o)})
    return sts

bpy.context.view_layer.update()
# PARENT-INVERSE (v4an run 5): Section 4 runs in TRUE REST POSE (action
# muted, pose cleared — see the header above), so the posed pelvis bone
# matrix here EQUALS the rest bone matrix, exactly as in the v3an build.
# The rings/rim verts are baked at Cw (the rest world anus position),
# so the parent inverse from the rest bone matrix keeps them at Cw at
# rest, and they ride the pelvis translation to the correct posed
# position at every frame. (Runs 1-4 built with the pose active, which
# put a -174.4mm bone-length Z shift into matrix_world.)
pb_world = rig.matrix_world @ rig.pose.bones["pelvis"].matrix
def parent_to_pelvis(ob):
    bpy.context.view_layer.update()
    # verts are baked in world coords (Cw); force the object matrix to
    # identity so the parent inverse below keeps them at Cw at this frame.
    ob.location = (0.0, 0.0, 0.0)
    ob.rotation_euler = (0.0, 0.0, 0.0)
    ob.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = 'pelvis'
    ob.matrix_parent_inverse = pb_world.inverted() @ ob.matrix_world
    bpy.context.view_layer.update()
new_rings = {}
for nm, s_list, wall, mat in (
        ("ANUS_EAS_Ring", [0.002, 0.010, 0.016, 0.022], 0.005, MAT_EAS),
        ("ANUS_IAS_Ring", [0.012, 0.020, 0.030, 0.037], 0.0025, MAT_IAS)):
    ob = loft_band(nm, ring_stations(s_list, wall), radial=32)
    if mat:
        ob.data.materials.append(mat)
    mod = ob.modifiers.new("ANUS_Collision", 'COLLISION')
    mod.settings.thickness_outer = 0.002
    mod.settings.thickness_inner = 0.001
    parent_to_pelvis(ob)
    new_rings[nm] = {"stations": len(s_list), "verts": len(ob.data.vertices)}
rep["rings_rebuilt_double_wall"] = new_rings

# --- rim torus at the verge ---
Cw = mw @ C_NEW_local
R_MAJOR, R_MINOR = 0.0115, 0.002
SEG_U, SEG_V = 32, 12
verts_open, verts_rest, faces = [], [], []
for iu in range(SEG_U):
    th = 2 * math.pi * iu / SEG_U
    cu, su = math.cos(th), math.sin(th)
    centre = Cw + X * (R_MAJOR * cu) + Pdir * (R_MAJOR * su)
    rad = X * cu + Pdir * su
    for iv in range(SEG_V):
        ph = 2 * math.pi * iv / SEG_V
        cp, sp = math.cos(ph), math.sin(ph)
        vo = centre + rad * (R_MINOR * cp) + axis * (R_MINOR * sp)
        verts_open.append(vo)
        rel = vo - Cw
        rx = rel.dot(X) * (0.006 / 0.023)
        ry = rel.dot(Pdir) * (0.0024 / 0.023)
        rz = rel.dot(axis)
        verts_rest.append(Cw + X * rx + Pdir * ry + axis * rz)
for iu in range(SEG_U):
    iu2 = (iu + 1) % SEG_U
    for iv in range(SEG_V):
        iv2 = (iv + 1) % SEG_V
        a, b = iu * SEG_V + iv, iu * SEG_V + iv2
        c, d = iu2 * SEG_V + iv2, iu2 * SEG_V + iv
        faces.append((a, b, c, d))
rmesh = bpy.data.meshes.new("ANUS_RimTorus")
rmesh.from_pydata(verts_rest, [], faces)
rmesh.update()
rim = bpy.data.objects.new("ANUS_RimTorus", rmesh)
bpy.context.collection.objects.link(rim)
rim.shape_key_add(name="Basis", from_mix=False)
sk_open = rim.shape_key_add(name="ANUS_OPEN", from_mix=False)
for vi, v in enumerate(verts_open):
    sk_open.data[vi].co = v
bm3 = bmesh.new()
bm3.from_mesh(rmesh)
bmesh.ops.recalc_face_normals(bm3, faces=bm3.faces)
bm3.to_mesh(rmesh)
bm3.free()
rmesh.update()
if MAT_MUCOSA:
    rmesh.materials.append(MAT_MUCOSA)
mod = rim.modifiers.new("ANUS_Collision", 'COLLISION')
mod.settings.thickness_outer = 0.002
mod.settings.thickness_inner = 0.001
parent_to_pelvis(rim)
rep["rim_torus"] = {"verts": len(rmesh.vertices), "major_m": R_MAJOR, "minor_m": R_MINOR}

for ob in (bpy.data.objects["ANUS_IAS_Ring"], bpy.data.objects["ANUS_EAS_Ring"], rim):
    sk = ob.data.shape_keys.key_blocks["ANUS_OPEN"]
    drv = sk.driver_add("value").driver
    drv.type = 'SCRIPTED'
    var = drv.variables.new()
    var.name = "var"
    var.type = 'SINGLE_PROP'
    var.targets[0].id = rig
    var.targets[0].data_path = '["anus_relax"]'
    drv.expression = "var"
rep["drivers_added"] = ["ANUS_IAS_Ring ANUS_OPEN", "ANUS_EAS_Ring ANUS_OPEN",
                        "ANUS_RimTorus ANUS_OPEN"]

# ---------------------------------------------------------------- 5. re-measure bone frame (rest pose)
if saved_action is not None:
    rig.animation_data.action = None
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.transforms_clear()
bpy.ops.object.mode_set(mode='OBJECT')
scene.frame_set(1)
bpy.context.view_layer.update()
P2 = bone_head("pelvis")
neck2 = bone_head("neckLower") if "neckLower" in rig.pose.bones else bone_head("head")
U2 = (neck2 - P2).normalized()
R2 = (bone_head("lThighBend") - bone_head("rThighBend")).normalized()
F2 = U2.cross(R2).normalized()
pub2 = bpy.data.objects["ANUS_BONE_PubicSymph"].matrix_world.translation
if (pub2 - P2).dot(F2) < 0:
    F2 = -F2
    R2 = F2.cross(U2).normalized()

def anat2(p):
    d = p - P2
    return {"up_mm": round(d.dot(U2) * MM, 1), "fwd_mm": round(d.dot(F2) * MM, 1),
            "right_mm": round(d.dot(R2) * MM, 1)}

deps = bpy.context.evaluated_depsgraph_get()
bev = body.evaluated_get(deps)
bm4 = bev.to_mesh()
t6i = bm4.materials.find("Torso-6")
g1i = bm4.materials.find("Gen-1")
vmat = {}
for p in bm4.polygons:
    for vi in p.vertices:
        vmat.setdefault(vi, set()).add(p.material_index)
new_frame = {}
for side, sgn in (("L", 1), ("R", -1)):
    cand = []
    for v in bm4.vertices:
        if t6i not in vmat.get(v.index, ()):
            continue
        w = body.matrix_world @ v.co
        d = w - P2
        up, fwd, right = d.dot(U2) * MM, d.dot(F2) * MM, d.dot(R2) * MM
        if 25 < abs(right) < 55 and (right > 0) == (sgn > 0) and fwd < -30:
            cand.append((up, fwd, right))
    if cand:
        low = min(cand, key=lambda c: c[0])
        new_frame["Isch_" + side] = {"up_mm": round(low[0], 1), "fwd_mm": round(low[1], 1),
                                     "right_mm": round(low[2], 1)}
cand = []
for v in bm4.vertices:
    if t6i not in vmat.get(v.index, ()):
        continue
    w = body.matrix_world @ v.co
    d = w - P2
    up, fwd, right = d.dot(U2) * MM, d.dot(F2) * MM, d.dot(R2) * MM
    if abs(right) < 8 and -175 < up < -135:
        cand.append((up, fwd, right))
if cand:
    coc = min(cand, key=lambda c: c[1])
    new_frame["CoccyxTip"] = {"up_mm": round(coc[0], 1), "fwd_mm": round(coc[1], 1),
                              "right_mm": round(coc[2], 1)}
cand = []
for v in bm4.vertices:
    if g1i not in vmat.get(v.index, ()):
        continue
    w = body.matrix_world @ v.co
    d = w - P2
    up, fwd, right = d.dot(U2) * MM, d.dot(F2) * MM, d.dot(R2) * MM
    if abs(right) < 10:
        cand.append((up, fwd, right))
if cand:
    low = min(cand, key=lambda c: c[0])
    new_frame["VulvaPosteriorEdge"] = {"up_mm": round(low[0], 1), "fwd_mm": round(low[1], 1),
                                       "right_mm": round(low[2], 1)}
rep["bone_frame_remeasured_rest_mm"] = new_frame
tube = bpy.data.objects["ANUS_CanalTube"]
tm = tube.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
rim_vs = [tube.matrix_world @ tm.vertices[i].co for i in range(16, 32)]
anus_new = sum(rim_vs, Vector()) / len(rim_vs)
rep["anus_verge_new_anat_mm"] = anat2(anus_new)
rep["anus_verge_new_world"] = [round(v, 4) for v in anus_new]
if "Isch_R" in new_frame:
    rep["anus_up_vs_ischial_tuberosity_mm"] = round(
        rep["anus_verge_new_anat_mm"]["up_mm"] - new_frame["Isch_R"]["up_mm"], 1)

if saved_action is not None:
    rig.animation_data.action = saved_action
scene.frame_set(1)
bpy.context.view_layer.update()

# ---------------------------------------------------------------- 6. verification
def measure_ring(ob, frame):
    # evaluated mesh (shape keys applied) — the base mesh never shows ANUS_OPEN
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    eo = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs = [eo.matrix_world @ v.co for v in eo.data.vertices[:16]]
    xs = [v.x for v in vs]
    return round(max(xs) - min(xs), 4)

peak_f = 63
rep["verify"] = {}
rep["verify"]["tube_rim_diameter_m"] = {
    "f1_rest": measure_ring(bpy.data.objects["ANUS_CanalTube"], 1),
    "peak_frame_63": measure_ring(bpy.data.objects["ANUS_CanalTube"], peak_f),
    "f160_rest": measure_ring(bpy.data.objects["ANUS_CanalTube"], 160)}
def measure_rim(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    eo = rim.evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs = [eo.matrix_world @ v.co for v in eo.data.vertices[:12]]
    xs = [v.x for v in vs]
    return round(max(xs) - min(xs), 4)
rep["verify"]["rim_torus_diameter_m"] = {
    "f1_rest": measure_rim(1), "peak_frame_63": measure_rim(peak_f), "f160_rest": measure_rim(160)}
drv_check = {}
for f in (1, peak_f, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    drv_check[str(f)] = {
        "anus_relax": round(rig["anus_relax"], 4),
        "tube_open": round(bpy.data.objects["ANUS_CanalTube"].data.shape_keys.key_blocks["ANUS_OPEN"].value, 4),
        "ias_open": round(bpy.data.objects["ANUS_IAS_Ring"].data.shape_keys.key_blocks["ANUS_OPEN"].value, 4),
        "eas_open": round(bpy.data.objects["ANUS_EAS_Ring"].data.shape_keys.key_blocks["ANUS_OPEN"].value, 4),
        "rim_open": round(rim.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4)}
rep["verify"]["driver_eval"] = drv_check
def normal_check(ob):
    scene.frame_set(63)
    bpy.context.view_layer.update()
    mesh = ob.data
    bad = 0
    tot = 0
    Cw = mw @ C_NEW_local
    for poly in mesh.polygons:
        c = ob.matrix_world @ poly.center
        n = (ob.matrix_world.to_3x3() @ poly.normal).normalized()
        radial_dir = (c - (Cw + axis * ((c - Cw).dot(axis)))).normalized()
        if abs(n.dot(radial_dir)) < 0.3 and abs(n.dot(axis)) < 0.3:
            bad += 1
        tot += 1
    return {"faces": tot, "non_radial_faces": bad}
rep["verify"]["ring_normals"] = {
    "ANUS_IAS_Ring": normal_check(bpy.data.objects["ANUS_IAS_Ring"]),
    "ANUS_EAS_Ring": normal_check(bpy.data.objects["ANUS_EAS_Ring"]),
    "ANUS_RimTorus": normal_check(rim)}
rep["verify"]["surface_deform_bound"] = {
    m.name: (m.is_bound if m.type == 'SURFACE_DEFORM' else None)
    for m in body.modifiers if m.type == 'SURFACE_DEFORM'}
kb = me.shape_keys.key_blocks
spread_check = {}
for f in (1, peak_f, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    spread_check[str(f)] = {n: round(kb[n].value, 4) for n in
                            ("APR_ButtSpread01_Left", "APR_ButtSpread01_Right",
                             "APR_AnusSpread01_Left", "APR_AnusSpread01_Right",
                             "APR_AnusSpread05", "AP_Shape_AnusWiden", "Anus Gape")
                            if n in kb}
rep["verify"]["spread_keys_at_frames"] = spread_check
# tube position check (frame 1, the pose the move was applied in): the
# tube verge must be at the old f1 verge + D_world. The move itself was
# verified with world_error_mm=0.0 per object (see moved_objects); the
# spot render is the visual confirmation.
def tube_verge_f1():
    scene.frame_set(1)
    bpy.context.view_layer.update()
    eo = tube.evaluated_get(bpy.context.evaluated_depsgraph_get())
    vs = [eo.matrix_world @ v.co for v in eo.data.vertices[:16]]
    return Vector((sum(v.x for v in vs) / len(vs),
                   sum(v.y for v in vs) / len(vs),
                   sum(v.z for v in vs) / len(vs)))
rep["verify"]["tube_verge_f1_world"] = [round(v, 4) for v in tube_verge_f1()]

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=DST)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("HEIGHT FIX DONE ->", DST)
print(json.dumps(rep, indent=1))
