"""KIMIKO V151 — ANUS REBUILD (build step).

Replaces the rejected authored spread morphs with real anatomy, from
Kimiko's OWN original mesh (v151-kiriko-v2jsc.blend, cloth caches
embedded). Saves v151-kiriko-v3an.blend. Does NOT render.

What it builds (all numbers in metres, her mesh is life-size 1.797 m):
  1. RETIRES the spread mechanism: the 7 keys keyed by the SPREAD action
     (APR_ButtSpread01 L/R, APR_AnusSpread01 L/R, APR_AnusSpread05,
     AP_Shape_AnusWiden, Anus Gape) are set to 0 and the SPREAD action is
     unlinked + renamed RETIRED_v151_SPREAD (kept in file as a record).
     Dependent 'x'-driver keys are checked and zeroed if they stay live.
  2. CUTS a real opening: the central faces of her own AP_Anus-1 material
     patch (46 faces, centroid measured from the mesh) are deleted, leaving
     a ~10 mm verge opening with the remaining patch faces as the verge.
     (Faces only — no verts removed, so all 415 shape keys stay valid and
     the Surface Deform bindings stay bound.)
  3. CANAL TUBE + RECTAL AMPULLA: a lofted tube along the measured canal
     axis (verge -> pelvis-head direction, 12 deg forward tilt), 4.0 cm
     canal + ampulla bulb above the anorectal junction. Two measured
     states as shape keys: REST (collapsed slit, X 6 mm x Y 2.4 mm at the
     verge) and ANUS_OPEN (circular, 23 mm lumen — HIFU 23-mm reference).
     Ampulla is patent in both states.
  4. SPHINCTER RINGS: IAS ring (smooth muscle, 2.5 mm wall, s 12-37 mm,
     upper canal) + EAS ring (skeletal muscle, 5 mm wall, s 2-22 mm,
     lower end 10 mm below the IAS lower end), each with REST/OPEN shape
     keys. Both get Collision modifiers so the pelvis_rear cloth is
     pushed radially as they dilate.
  5. PELVIC BONE FRAME: empties at sacrum tip, coccyx tip, ischial
     tuberosities L/R, pubic symphysis, perineal body — positions measured
     from her own mesh (Torso-6 / Gen-1 extents), bone-parented to the
     pelvis bone so they ride the pose rigidly. Coccyx gets a 3 mm
     rearward deflection keyed from the relax signal (ADAPTED from the
     2.5 cm obstetric mobility, scaled down — labelled as adapted).
  6. RELAX DRIVER: rig["anus_relax"] keyframed from the tracked hip
     sway (hip-bone world Y, 9-frame smoothed, normalised 0..1 over the
     160-frame clip). The ring/tube ANUS_OPEN keys are DRIVEN by it —
     the mechanism is radial dilation, not a sway morph.

Writes build_anus.json next to this script. Run with:
  blender -t 2 --background <v2jsc.blend> --python build_anus.py
"""
import bpy, json, math, os
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v2jsc.blend"
DST = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_anus.json")
rep = {"source": SRC, "dest": DST}

body = bpy.data.objects["Kiriko Mesh"]
me = body.data
mw = body.matrix_world
rig = bpy.data.objects["Kiriko"]
scene = bpy.context.scene

# ---------------------------------------------------------------- 0. state
panty = bpy.data.objects.get("PS Panty Mesh")
rep["panty_hide_render"] = panty.hide_render if panty else None
rep["panty_hide_viewport"] = panty.hide_viewport if panty else None

# ---------------------------------------------------------------- 1. retire spread
SPREAD_KEYS = ["APR_ButtSpread01_Left", "APR_ButtSpread01_Right",
               "APR_AnusSpread01_Left", "APR_AnusSpread01_Right",
               "APR_AnusSpread05", "AP_Shape_AnusWiden", "Anus Gape"]
kb = me.shape_keys.key_blocks
retired = {}
for name in SPREAD_KEYS:
    k = kb.get(name)
    if k is not None:
        retired[name] = {"before": round(k.value, 4)}
        k.value = 0.0
        retired[name]["after"] = 0.0
rep["spread_keys_zeroed"] = retired
# unlink the SPREAD action from the shape keys (it lives on the mesh's
# shape-key animation data, not on the rig)
sk_anim = me.shape_keys.animation_data
spread_action = None
if sk_anim is not None and sk_anim.action is not None:
    spread_action = sk_anim.action
    rep["shape_key_action_before"] = spread_action.name
    sk_anim.action = None
    spread_action.name = "RETIRED_v151_SPREAD"
    spread_action.use_fake_user = True
rep["spread_action_retired"] = spread_action.name if spread_action else None
# dependent 'x'-driver keys: evaluate at f1/f80/f160, zero any that stay live
DEP_KEYS = ["APR_AnusSpread02_Left", "APR_AnusSpread02_Right",
            "APR_AnusSpread03_Left", "APR_AnusSpread03_Right",
            "APR_AnusSpread04_Left", "APR_AnusSpread04_Right",
            "APR_PussySpread01_Left", "APR_PussySpread01_Right",
            "APR_PussySpread02_Left", "APR_PussySpread02_Right",
            "APR_PussySpread03_Left", "APR_PussySpread03_Right",
            "APR_PussySpread04_Left", "APR_PussySpread04_Right",
            "APR_PussySpread05_Left", "APR_PussySpread05_Right",
            "APR_PussySpread06", "AP_Shape_AnusShut01", "AP_Shape_AnusShut02",
            "AP_Shape_AnusShut03", "AP_Shape_AnusShut04",
            "AP_Shape_AnusBulge_Lv4", "AP_Shape_AnusWidenH",
            "AP_Shape_AnusWidenV", "ZExpansion Vag Gape Assist",
            "ZExpansion Gape Width"]
dep_vals = {}
for f in (1, 80, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    for name in DEP_KEYS:
        k = kb.get(name)
        if k is not None:
            dep_vals.setdefault(name, {})[str(f)] = round(k.value, 4)
rep["dependent_key_values_after_retire"] = dep_vals
live = {n: v for n, v in dep_vals.items() if any(abs(x) > 1e-4 for x in v.values())}
rep["dependent_keys_still_live"] = live
# remove drivers on any still-live dependent key and zero it
removed_drivers = []
sk_ad = me.shape_keys.animation_data
if sk_ad:
    for name in list(live):
        dp = 'key_blocks["%s"].value' % name
        for fc in list(sk_ad.drivers):
            if fc.data_path == dp:
                sk_ad.drivers.remove(fc)
                removed_drivers.append(name)
        kb[name].value = 0.0
rep["drivers_removed_for_live_dependents"] = removed_drivers

# ---------------------------------------------------------------- 2. cut the opening
anus_idx = me.materials.find("AP_Anus-1")
anus_faces = [p for p in me.polygons if p.material_index == anus_idx]
centres = [mw @ p.center for p in anus_faces]
C = Vector((sum(v.x for v in centres) / len(centres),
            sum(v.y for v in centres) / len(centres),
            sum(v.z for v in centres) / len(centres)))
rep["anus_centroid_world"] = [round(v, 4) for v in C]
rep["anus_patch_faces"] = len(anus_faces)
# delete faces whose centre is within 5 mm of the centroid (the canal mouth)
cut = [p for p in anus_faces if (mw @ p.center - C).length < 0.005]
import bmesh
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
# map polygon index -> bmesh face (same order as mesh polygons)
cut_idx = {p.index for p in cut}
for f in bm.faces:
    if f.index in cut_idx:
        bm.faces.remove(f)
bm.to_mesh(me)
bm.free()
me.update()
rep["faces_cut"] = len(cut)
rep["verge_faces_remaining"] = len(anus_faces) - len(cut)
# boundary loop extent after the cut
world_verts = [mw @ v.co for v in me.vertices]
hole_verts = [w for w in world_verts
              if abs(w.x - C.x) < 0.012 and abs(w.y - C.y) < 0.012
              and abs(w.z - C.z) < 0.012]
if hole_verts:
    xs = [w.x for w in hole_verts]; ys = [w.y for w in hole_verts]; zs = [w.z for w in hole_verts]
    rep["opening_loop_extent_m"] = {"x": [round(min(xs), 4), round(max(xs), 4)],
                                    "y": [round(min(ys), 4), round(max(ys), 4)],
                                    "z": [round(min(zs), 4), round(max(zs), 4)]}

# ---------------------------------------------------------------- 3-4. canal axis + loft builder
# canal axis: verge -> pelvis bone head (armature local == world here)
pelvis_head = Vector((0.0, -0.0055, 1.1158))
axis = (pelvis_head - C).normalized()
rep["canal_axis"] = [round(v, 4) for v in axis]
rep["canal_forward_tilt_deg"] = round(math.degrees(math.atan2(-axis.y, axis.z)), 1)
X = Vector((1, 0, 0))
P = axis.cross(X).normalized()  # in-plane radial direction (0, +0.977, +0.213)
rep["radial_dir_inplane"] = [round(v, 4) for v in P]


def loft(name, stations, radial=16, cap_top=None, cap_bottom=None):
    """stations: list of dicts {s, rx_rest, ry_rest, rx_open, ry_open,
    y_shift}. Builds a tube along the canal axis with Basis (rest) and
    ANUS_OPEN shape keys. Faces point INWARD (visible from inside the
    canal). cap_top / cap_bottom: None (open) or
    (irx_rest, iry_rest, irx_open, iry_open) — an annulus from the outer
    radius to the inner ellipse; (0, 0, 0, 0) makes a flat disc cap.
    Returns the object."""
    mesh = bpy.data.meshes.new(name)
    verts_rest, verts_open, faces = [], [], []
    n = len(stations)
    for st in stations:
        ctr = C + axis * st["s"] + Vector((0, st.get("y_shift", 0.0), 0))
        for j in range(radial):
            th = 2 * math.pi * j / radial
            co, si = math.cos(th), math.sin(th)
            verts_rest.append(ctr + X * (st["rx_rest"] * co) + P * (st["ry_rest"] * si))
            verts_open.append(ctr + X * (st["rx_open"] * co) + P * (st["ry_open"] * si))
    for i in range(n - 1):
        for j in range(radial):
            j2 = (j + 1) % radial
            a, b = i * radial + j, i * radial + j2
            c, d = (i + 1) * radial + j2, (i + 1) * radial + j
            faces.append((a, d, c, b))  # reversed winding -> normals inward
    # end caps
    for i, cap in ((n - 1, cap_top), (0, cap_bottom)):
        if cap is None:
            continue
        irx_rest, iry_rest, irx_open, iry_open = cap
        st = stations[i]
        ctr = C + axis * st["s"] + Vector((0, st.get("y_shift", 0.0), 0))
        if irx_rest <= 0 and iry_rest <= 0 and irx_open <= 0 and iry_open <= 0:
            # flat disc: single centre vert + triangle fan
            ci = len(verts_rest)
            verts_rest.append(ctr)
            verts_open.append(ctr)
            for j in range(radial):
                j2 = (j + 1) % radial
                o1, o2 = i * radial + j, i * radial + j2
                faces.append((o1, o2, ci))
        else:
            base = len(verts_rest)
            for j in range(radial):
                th = 2 * math.pi * j / radial
                co, si = math.cos(th), math.sin(th)
                verts_rest.append(ctr + X * (irx_rest * co) + P * (iry_rest * si))
                verts_open.append(ctr + X * (irx_open * co) + P * (iry_open * si))
            for j in range(radial):
                j2 = (j + 1) % radial
                o1, o2 = i * radial + j, i * radial + j2
                i1, i2 = base + j, base + j2
                faces.append((o1, o2, i2, i1))
    mesh.from_pydata(verts_rest, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.shape_key_add(name="Basis", from_mix=False)
    sk_open = obj.shape_key_add(name="ANUS_OPEN", from_mix=False)
    for vi, v in enumerate(verts_open):
        sk_open.data[vi].co = v
    return obj


def get_or_make_material(name, color, roughness, subsurface=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        if subsurface > 0:
            if "Subsurface Weight" in bsdf.inputs:
                bsdf.inputs["Subsurface Weight"].default_value = subsurface
            if "Subsurface Color" in bsdf.inputs:
                bsdf.inputs["Subsurface Color"].default_value = (0.45, 0.05, 0.05, 1.0)
    return m


MAT_MUCOSA = get_or_make_material("ANUS_Canal_Mucosa", (0.38, 0.07, 0.07), 0.25, 0.35)
MAT_IAS = get_or_make_material("ANUS_IAS_Muscle", (0.55, 0.30, 0.24), 0.5, 0.15)
MAT_EAS = get_or_make_material("ANUS_EAS_Muscle", (0.45, 0.10, 0.08), 0.55, 0.1)

# --- canal tube + ampulla: stations (s in m from the verge)
# rest = collapsed slit (X 6 mm x Y 2.4 mm at verge); open = 23 mm circle.
# ampulla (s >= 0.05) is patent in both states.
tube_stations = [
    {"s": -0.002, "rx_rest": 0.0030, "ry_rest": 0.0012, "rx_open": 0.0115, "ry_open": 0.0115},
    {"s": 0.000, "rx_rest": 0.0030, "ry_rest": 0.0012, "rx_open": 0.0115, "ry_open": 0.0115},
    {"s": 0.010, "rx_rest": 0.0032, "ry_rest": 0.0015, "rx_open": 0.0110, "ry_open": 0.0110},
    {"s": 0.020, "rx_rest": 0.0035, "ry_rest": 0.0020, "rx_open": 0.0105, "ry_open": 0.0105},
    {"s": 0.030, "rx_rest": 0.0040, "ry_rest": 0.0025, "rx_open": 0.0100, "ry_open": 0.0100},
    {"s": 0.040, "rx_rest": 0.0050, "ry_rest": 0.0040, "rx_open": 0.0100, "ry_open": 0.0100},
    {"s": 0.050, "rx_rest": 0.0130, "ry_rest": 0.0130, "rx_open": 0.0130, "ry_open": 0.0130, "y_shift": 0.004},
    {"s": 0.060, "rx_rest": 0.0150, "ry_rest": 0.0150, "rx_open": 0.0150, "ry_open": 0.0150, "y_shift": 0.010},
    {"s": 0.070, "rx_rest": 0.0120, "ry_rest": 0.0120, "rx_open": 0.0120, "ry_open": 0.0120, "y_shift": 0.016},
]
tube = loft("ANUS_CanalTube", tube_stations, radial=16, cap_top=(0.0, 0.0, 0.0, 0.0))
tube.data.materials.append(MAT_MUCOSA)
rep["tube"] = {"stations": len(tube_stations), "verts": len(tube.data.vertices),
               "canal_length_m": 0.04, "open_lumen_diameter_m": 0.023,
               "rest_slit_m": [0.006, 0.0024]}

# --- IAS ring: s 0.012-0.037, 2.5 mm wall, follows the tube wall
ias_stations = []
for s, rx_r, ry_r, rx_o, ry_o in [
        (0.012, 0.0032, 0.0016, 0.0110, 0.0110),
        (0.020, 0.0035, 0.0020, 0.0105, 0.0105),
        (0.030, 0.0040, 0.0025, 0.0100, 0.0100),
        (0.037, 0.0047, 0.0036, 0.0100, 0.0100)]:
    ias_stations.append({"s": s, "rx_rest": rx_r + 0.0025, "ry_rest": ry_r + 0.0025,
                         "rx_open": rx_o + 0.0025, "ry_open": ry_o + 0.0025})
# cap annuli close each end of the band down to the tube wall at that
# station (rest ellipse, open circle) — the ring's bore hugs the tube.
ias = loft("ANUS_IAS_Ring", ias_stations, radial=16,
           cap_top=(0.0047, 0.0036, 0.0100, 0.0100),
           cap_bottom=(0.0032, 0.0016, 0.0110, 0.0110))
ias.data.materials.append(MAT_IAS)
rep["ias_ring"] = {"length_m": 0.025, "wall_m": 0.0025, "s_range": [0.012, 0.037]}

# --- EAS ring: s 0.002-0.022, 5 mm wall, lower end 10 mm below IAS lower end
eas_stations = []
for s, rx_r, ry_r, rx_o, ry_o in [
        (0.002, 0.0030, 0.0013, 0.0114, 0.0114),
        (0.010, 0.0032, 0.0015, 0.0110, 0.0110),
        (0.016, 0.0034, 0.0018, 0.0108, 0.0108),
        (0.022, 0.0036, 0.0021, 0.0106, 0.0106)]:
    eas_stations.append({"s": s, "rx_rest": rx_r + 0.005, "ry_rest": ry_r + 0.005,
                         "rx_open": rx_o + 0.005, "ry_open": ry_o + 0.005})
eas = loft("ANUS_EAS_Ring", eas_stations, radial=16,
           cap_top=(0.0036, 0.0021, 0.0106, 0.0106),
           cap_bottom=(0.0030, 0.0013, 0.0114, 0.0114))
eas.data.materials.append(MAT_EAS)
rep["eas_ring"] = {"length_m": 0.020, "wall_m": 0.005, "s_range": [0.002, 0.022],
                   "lower_end_below_ias_m": 0.010}

# collision on the rings + tube so the pelvis_rear cloth is pushed radially
for ob in (eas, ias, tube):
    mod = ob.modifiers.new("ANUS_Collision", 'COLLISION')
    mod.settings.thickness_outer = 0.002
    mod.settings.thickness_inner = 0.001
rep["collision_added"] = ["ANUS_EAS_Ring", "ANUS_IAS_Ring", "ANUS_CanalTube"]

# bone-parent the new geometry to the pelvis bone (rides the pose rigidly)
pb_mat = rig.matrix_world @ rig.pose.bones['pelvis'].matrix
for ob in (tube, ias, eas):
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = 'pelvis'
    ob.matrix_parent_inverse = pb_mat.inverted() @ ob.matrix_world
rep["parented_to_pelvis_bone"] = ["ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring"]

# ---------------------------------------------------------------- 5. bone frame
# measured from her own mesh (Torso-6 rear / Gen-1 front)
torso6_idx = me.materials.find("Torso-6")
gen1_idx = me.materials.find("Gen-1")
t6 = [mw @ p.center for p in me.polygons if p.material_index == torso6_idx]
g1 = [mw @ p.center for p in me.polygons if p.material_index == gen1_idx]
# sacrum tip: rearmost Torso-6 face in the z 0.97-1.01 band, stepped 8 mm in
band = [v for v in t6 if 0.97 < v.z < 1.01]
sac = max(band, key=lambda v: v.y)
sacrum_tip = Vector((0.0, sac.y - 0.008, sac.z))
coccyx_tip = sacrum_tip + Vector((0.0, 0.008, -0.030))
# ischial tuberosities: lowest Torso-6 face centre per side in the
# |x| 0.03-0.09 band — the palpable sitting point of the pelvis
# (measured from her mesh; the Torso-6 strip there is sparse, 6 faces/side)
isch = {}
for side, sgn in (("L", 1), ("R", -1)):
    cand = [v for v in t6 if 0.03 < abs(v.x) < 0.09 and (v.x > 0) == (sgn > 0)]
    low = min(cand, key=lambda v: v.z)
    isch[side] = Vector((low.x, low.y, low.z))
# pubic symphysis: front-most Gen-1 face near midline, stepped 5 mm back
front = [v for v in g1 if abs(v.x) < 0.01 and 0.95 < v.z < 0.99]
pub = min(front, key=lambda v: v.y)
pubic = Vector((0.0, pub.y + 0.005, pub.z))
perineal = Vector((0.0, 0.005, 0.938))
frame_pts = {"ANUS_BONE_SacrumTip": sacrum_tip, "ANUS_BONE_CoccyxTip": coccyx_tip,
             "ANUS_BONE_Isch_L": isch["L"], "ANUS_BONE_Isch_R": isch["R"],
             "ANUS_BONE_PubicSymph": pubic, "ANUS_BONE_PerinealBody": perineal}
rep["bone_frame_measured_from_mesh"] = {k: [round(v, 4) for v in p]
                                        for k, p in frame_pts.items()}
empties = {}
for name, pos in frame_pts.items():
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'SPHERE'
    e.empty_display_size = 0.008
    e.hide_render = True
    bpy.context.collection.objects.link(e)
    e.location = pos
    e.parent = rig
    e.parent_type = 'BONE'
    e.parent_bone = 'pelvis'
    e.matrix_parent_inverse = pb_mat.inverted() @ e.matrix_world
    empties[name] = e
rep["bone_frame_empties"] = list(frame_pts)

# ---------------------------------------------------------------- 6. relax driver
# sample hip-bone world Y over all 160 frames, smooth 9f, normalise 0..1
rig.animation_data.action = bpy.data.actions.get("RETARGETED_TOP15_v151_kiriko_v2")
hip_y = []
for f in range(1, 161):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    w = rig.matrix_world @ rig.pose.bones["hip"].head
    hip_y.append(w.y)
k = 4  # 9-frame centred moving average
sm = []
for i in range(160):
    lo, hi = max(0, i - k), min(160, i + k + 1)
    sm.append(sum(hip_y[lo:hi]) / (hi - lo))
lo_v, hi_v = min(sm), max(sm)
relax = [(v - lo_v) / (hi_v - lo_v) for v in sm]
rep["relax_signal"] = {"hip_y_min": round(min(hip_y), 4), "hip_y_max": round(max(hip_y), 4),
                       "smoothed_min": round(lo_v, 4), "smoothed_max": round(hi_v, 4),
                       "peak_frame": int(relax.index(max(relax)) + 1),
                       "rest_frames": [1, 160]}
# keyframe rig["anus_relax"] every 5th frame + the exact peak frame
if "anus_relax" not in rig:
    rig["anus_relax"] = 0.0
rig.id_properties_ui("anus_relax").update(min=0.0, max=1.0)
key_frames = sorted(set(list(range(1, 161, 5)) + [relax.index(max(relax)) + 1, 160]))
for f in key_frames:
    rig["anus_relax"] = relax[f - 1]
    rig.keyframe_insert(data_path='["anus_relax"]', frame=f)
rep["relax_keyframes"] = len(key_frames)
# coccyx deflection: 3 mm rearward at peak relax (ADAPTED, see docstring).
# Rearward in the pelvis bone's local space: world +Y expressed through
# the bone's inverse matrix (direction, not position).
coc = empties["ANUS_BONE_CoccyxTip"]
base_loc = coc.location.copy()
rear_local = (pb_mat.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
for f in range(1, 161, 10):
    coc.location = base_loc + rear_local * (0.003 * relax[f - 1])
    coc.keyframe_insert(data_path="location", frame=f)
coc.location = base_loc
rep["coccyx_deflection_m"] = 0.003
rep["coccyx_deflection_note"] = ("ADAPTED from the 2.5 cm obstetric coccyx "
                                 "mobility (Coccygeal movement, HIFU-RAL 2025 "
                                 "sources in ANATOMY-RESEARCH.md), scaled down "
                                 "to 3 mm for a non-birth load — not measured.")

# drivers: ANUS_OPEN on tube + both rings <- rig["anus_relax"]
for ob in (tube, ias, eas):
    sk = ob.data.shape_keys.key_blocks["ANUS_OPEN"]
    drv = sk.driver_add("value").driver
    drv.type = 'SCRIPTED'
    var = drv.variables.new()
    var.name = "var"
    var.type = 'SINGLE_PROP'
    var.targets[0].id = rig
    var.targets[0].data_path = '["anus_relax"]'
    drv.expression = "var"
rep["drivers_added"] = ["ANUS_CanalTube ANUS_OPEN", "ANUS_IAS_Ring ANUS_OPEN",
                        "ANUS_EAS_Ring ANUS_OPEN"]

# ---------------------------------------------------------------- 7. verification
def measure_ring(ob, frame):
    """X extent of the verge-rim station (first 16 verts) — the lumen
    diameter at the verge, not the ampulla width."""
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices[:16]]
    xs = [v.x for v in vs]
    return round(max(xs) - min(xs), 4)

peak_f = relax.index(max(relax)) + 1
rep["verify"] = {}
rep["verify"]["eas_ring_diameter_m"] = {
    "f1_rest": measure_ring(eas, 1),
    "peak_frame_%d" % peak_f: measure_ring(eas, peak_f),
    "f160_rest": measure_ring(eas, 160)}
rep["verify"]["ias_ring_diameter_m"] = {
    "f1_rest": measure_ring(ias, 1),
    "peak_frame_%d" % peak_f: measure_ring(ias, peak_f)}
rep["verify"]["tube_rim_diameter_m"] = {
    "f1_rest": measure_ring(tube, 1),
    "peak_frame_%d" % peak_f: measure_ring(tube, peak_f)}
# spread keys stay 0 at rest / peak / end
spread_check = {}
for f in (1, peak_f, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    spread_check[str(f)] = {n: round(kb[n].value, 4) for n in SPREAD_KEYS if n in kb}
rep["verify"]["spread_keys_at_frames"] = spread_check
# ring drivers evaluate to the relax signal
drv_check = {}
for f in (1, peak_f, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    drv_check[str(f)] = {
        "anus_relax": round(rig["anus_relax"], 4),
        "tube_open": round(tube.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4),
        "ias_open": round(ias.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4),
        "eas_open": round(eas.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4)}
rep["verify"]["driver_eval"] = drv_check
# bone frame rigidity: locator offset from pelvis bone head, f1 vs peak vs f160
frame_check = {}
for f in (1, peak_f, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    ph = rig.matrix_world @ rig.pose.bones["pelvis"].head
    frame_check[str(f)] = {n: [round(v, 4) for v in (e.matrix_world.translation - ph)]
                           for n, e in empties.items()}
rep["verify"]["bone_frame_offsets_from_pelvis_m"] = frame_check
# surface deform bindings still bound after the face cut
rep["verify"]["surface_deform_bound"] = {
    m.name: (m.is_bound if m.type == 'SURFACE_DEFORM' else None)
    for m in body.modifiers if m.type == 'SURFACE_DEFORM'}

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=DST)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("BUILD DONE ->", DST)
print("faces cut:", rep["faces_cut"], "| verge faces left:", rep["verge_faces_remaining"])
print("EAS diameter rest/peak:", rep["verify"]["eas_ring_diameter_m"])
print("driver eval:", drv_check)
print("spread at peak:", spread_check.get(str(peak_f)))
