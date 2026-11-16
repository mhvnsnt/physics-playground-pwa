# ---------------------------------------------------------------- 8. RE-PIVOT assessment
# Shoulders pinned to the source-mapped step-top trajectory, pelvis on the
# chord-solved target, planted feet on the floor (TRUE sole from the mesh,
# not ankle-minus-rest-height), all vs the source CSV.
K_MAP, X0_MAP, Z0_MAP = 5.10, -4.261, 3.258
FLOOR_Z, STEP_TOP_Z = -0.2009, 0.640
TOPS = [1895, 1945, 1998, 2046]
BOTS = [1870, 1925, 1976, 2027, 2078]
def src_mid(f, pre_l, pre_r, comp):
    r = rows[f]
    return (float(r["%s_%s" % (pre_l, comp)]) + float(r["%s_%s" % (pre_r, comp)])) / 2.0
def med3_list(vals):
    out = []
    for i in range(len(vals)):
        out.append(float(np.median(vals[max(0, i - 1):min(len(vals), i + 2)])))
    return out
sh_x = med3_list([src_mid(f, "l_shoulder", "r_shoulder", "x") for f in CLIP])
sh_y = med3_list([src_mid(f, "l_shoulder", "r_shoulder", "y") for f in CLIP])
hip_x = med3_list([src_mid(f, "l_hip", "r_hip", "x") for f in CLIP])
hip_y = med3_list([src_mid(f, "l_hip", "r_hip", "y") for f in CLIP])
S_star = [(X0_MAP + K_MAP * sh_x[i], Z0_MAP - K_MAP * sh_y[i]) for i in range(len(CLIP))]
# source hip world Z (for the pelvis travel comparison)
hip_z_src = [Z0_MAP - K_MAP * hip_y[i] for i in range(len(CLIP))]
sh_z_src = [Z0_MAP - K_MAP * sh_y[i] for i in range(len(CLIP))]
arm.animation_data.action = bpy.data.actions.get(ACTIVE_ACTION)
arm.data.pose_position = "POSE"
repivot = {"shoulder_err": [], "pelvis_err": [], "shoulder": [], "pelvis": []}
for i, f in enumerate(CLIP):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pb = ae.pose.bones
    def mid3(bn):
        h = Vector(pb[bn].head)
        return Vector((h.x, 0.0, h.z))
    S = (mid3("shoulder.L") + mid3("shoulder.R")) / 2
    P = (mid3("pelvis.L") + mid3("pelvis.R")) / 2
    Sx, Sz = S_star[i]
    dx, dz = sh_x[i] - hip_x[i], -(sh_y[i] - hip_y[i])
    Ll = math.hypot(dx, dz)
    u = (dx / Ll, dz / Ll)
    chord = (S - P).length
    Px, Pz = Sx - chord * u[0], Sz - chord * u[1]
    repivot["shoulder_err"].append((S - Vector((Sx, 0, Sz))).length)
    repivot["pelvis_err"].append((P - Vector((Px, 0, Pz))).length)
    repivot["shoulder"].append((S.x, S.z))
    repivot["pelvis"].append((P.x, P.z))
S_arr = np.array(repivot["shoulder"]); P_arr = np.array(repivot["pelvis"])
sh_err = np.array(repivot["shoulder_err"]); pe_err = np.array(repivot["pelvis_err"])
def tops_bots(vals, idxs):
    return float(np.median([vals[CLIP.index(f)] for f in idxs]))
sh_z_top = tops_bots(S_arr[:, 1], TOPS); sh_z_bot = tops_bots(S_arr[:, 1], BOTS)
pe_z_top = tops_bots(P_arr[:, 1], TOPS); pe_z_bot = tops_bots(P_arr[:, 1], BOTS)
sh_z_src_top = tops_bots(np.array(sh_z_src), TOPS); sh_z_src_bot = tops_bots(np.array(sh_z_src), BOTS)
hip_z_top = tops_bots(np.array(hip_z_src), TOPS); hip_z_bot = tops_bots(np.array(hip_z_src), BOTS)
log("REPIVOT shoulder err vs S*: max %.4f median %.4f (bar ~0) | pelvis err vs P*: max %.4f median %.4f" % (
    sh_err.max(), float(np.median(sh_err)), pe_err.max(), float(np.median(pe_err))))
log("REPIVOT shoulder Z: range %.3f (src %.3f) tops %.3f (src %.3f) bottoms %.3f (src %.3f) | X range %.3f" % (
    S_arr[:, 1].max() - S_arr[:, 1].min(), max(sh_z_src) - min(sh_z_src),
    sh_z_top, sh_z_src_top, sh_z_bot, sh_z_src_bot, S_arr[:, 0].max() - S_arr[:, 0].min()))
log("REPIVOT pelvis Z: range %.3f (src hip %.3f) tops %.3f (src hip %.3f) bottoms %.3f (src hip %.3f) | X range %.3f" % (
    P_arr[:, 1].max() - P_arr[:, 1].min(), max(hip_z_src) - min(hip_z_src),
    pe_z_top, hip_z_top, pe_z_bot, hip_z_bot, P_arr[:, 0].max() - P_arr[:, 0].min()))
rep["repivot"] = {
    "shoulder_err_max": round(float(sh_err.max()), 4), "shoulder_err_median": round(float(np.median(sh_err)), 4),
    "pelvis_err_max": round(float(pe_err.max()), 4), "pelvis_err_median": round(float(np.median(pe_err)), 4),
    "shoulder_z_range": round(float(S_arr[:, 1].max() - S_arr[:, 1].min()), 3),
    "shoulder_z_range_src": round(float(max(sh_z_src) - min(sh_z_src)), 3),
    "shoulder_z_tops": round(float(sh_z_top), 3), "shoulder_z_tops_src": round(float(sh_z_src_top), 3),
    "shoulder_z_bottoms": round(float(sh_z_bot), 3), "shoulder_z_bottoms_src": round(float(sh_z_src_bot), 3),
    "shoulder_x_range": round(float(S_arr[:, 0].max() - S_arr[:, 0].min()), 3),
    "shoulder_z_median": round(float(np.median(S_arr[:, 1])), 3), "step_top_z": STEP_TOP_Z, "delta": 0.269,
    "pelvis_z_range": round(float(P_arr[:, 1].max() - P_arr[:, 1].min()), 3),
    "pelvis_z_range_src_hip": round(float(max(hip_z_src) - min(hip_z_src)), 3),
    "pelvis_z_tops": round(float(pe_z_top), 3), "pelvis_z_tops_src_hip": round(float(hip_z_top), 3),
    "pelvis_z_bottoms": round(float(pe_z_bot), 3), "pelvis_z_bottoms_src_hip": round(float(hip_z_bot), 3),
    "pelvis_x_range": round(float(P_arr[:, 0].max() - P_arr[:, 0].min()), 3),
    "scale_K": K_MAP, "X0": X0_MAP, "Z0": Z0_MAP, "floor_z": FLOOR_Z}

# ---- true sole contact (mesh-based): min Z of the foot verts at planted frames
foot_groups = {"L": [], "R": []}
for side, gname in (("L", "foot.L"), ("R", "foot.R")):
    grp = tsuyu.vertex_groups.get(gname)
    if grp is not None:
        foot_groups[side] = [v.index for v in tsuyu.data.vertices
                             if any(g.group == grp.index and g.weight > 0.3 for g in v.groups)]
    log("SOLE foot group %s: %d verts" % (side, len(foot_groups[side])))
# fallback: rest-position box around the foot (if the groups are empty)
if not foot_groups["L"] or not foot_groups["R"]:
    rest_co = np.array([v.co for v in tsuyu.data.vertices])
    for side, xc in (("L", 0.24), ("R", 0.24)):
        foot_groups[side] = [i for i, c in enumerate(rest_co)
                             if abs(c[0] - xc) < 0.35 and c[2] < 0.6]
        log("SOLE fallback box %s: %d verts" % (side, len(foot_groups[side])))
HEEL_SEGS = {"L": [(1868, 1882), (1926, 1985), (2028, 2089)],
             "R": [(1868, 1935), (1981, 2034), (2081, 2103)]}
sole = {"L": [], "R": []}
sc_wig2, arm_wig2 = scene.wiggle_enable, arm.wiggle_enable
scene.wiggle_enable = False
arm.wiggle_enable = False
for side in ("L", "R"):
    idx = foot_groups[side]
    for (s0, s1) in HEEL_SEGS[side]:
        for f in range(s0, s1 + 1, 7):   # sample every 7th planted frame
            scene.frame_set(f)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            obj_eval = dup.evaluated_get(dg)
            co = np.array([v.co for v in obj_eval.data.vertices])
            sole[side].append(float(co[idx, 2].min()) - FLOOR_Z)
    log("SOLE %s planted: min Z above floor %.3f max %.3f median %.3f (n=%d, bar: within ~0.05)" % (
        side, min(sole[side]), max(sole[side]), float(np.median(sole[side])), len(sole[side])))
scene.wiggle_enable, arm_wig2 = sc_wig2, arm_wig2
bpy.context.view_layer.update()
rep["sole_contact"] = {s: {"min_above_floor": round(min(sole[s]), 3),
                           "max_above_floor": round(max(sole[s]), 3),
                           "median_above_floor": round(float(np.median(sole[s])), 3),
                           "n_sampled": len(sole[s]), "floor_z": FLOOR_Z} for s in ("L", "R")}

# ---------------------------------------------------------------- 9. breast / hair jiggle (rest-strip method)
# The jiggle is a RELATIVE rotation (strip ON vs a rest strip). Muting is NOT
# a valid baseline (an undriven bone evaluates to identity, not rest), so a
# temp REPLACE strip keying the bones at their rest local rotation is the
# baseline, exactly as the life verification did.
JIG_BONES = ["Breast4.L", "Breast4.R", "backhair_2", "sidehair_L", "sidehair_R"]
def rest_local_quat(bn):
    b = arm.data.bones[bn]
    par = b.parent
    Rw = b.matrix_local.to_3x3()
    if par is None:
        return Rw.to_quaternion()
    return (par.matrix_local.to_3x3().inverted() @ Rw).to_quaternion()
rest_act = bpy.data.actions.new("RestStripTemp")
slot = rest_act.slots.new(id_type="OBJECT", name="tsuyu rig")
ch = rest_act.layers.new("Layer").strips.new(type="KEYFRAME").channelbags.new(slot)
for bn in JIG_BONES:
    q = rest_local_quat(bn)
    for i in range(4):
        fc = ch.fcurves.new(data_path='pose.bones["%s"].rotation_quaternion' % bn, index=i)
        fc.keyframe_points.insert(1902, q[i], options={"FAST"})
        fc.keyframe_points.insert(1903, q[i], options={"FAST"})
        fc.update()
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
tr = arm.animation_data.nla_tracks.new()
tr.name = "RestStripTemp"
st = tr.strips.new("RestStripTemp_Strip", 1868, rest_act)
st.frame_start = 1868
st.frame_end = 2103
st.blend_type = "REPLACE"
st.extrapolation = "NOTHING"
st.influence = 1.0
def tip_positions(fr):
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    return {bn: Vector(ae.pose.bones[bn].tail) for bn in JIG_BONES}
# rest strip ON (baseline) then muted (jiggle strip applies)
tips_rest = tip_positions(1902)
st.influence = 0.0
bpy.context.view_layer.update()
tips_jig = tip_positions(1902)
st.influence = 1.0
bpy.context.view_layer.update()
jig = {}
for bn in JIG_BONES:
    jig[bn] = round((tips_jig[bn] - tips_rest[bn]).length * 1000.0, 3)
log("BREAST/HAIR jiggle at f1902 (strip ON vs rest strip): %s (life: breast 2.492/2.510, hair 3.000/2.999/2.999)" % jig)
arm.animation_data.nla_tracks.remove(tr)
bpy.data.actions.remove(rest_act)
rep["breast_hair_jiggle_mm"] = jig
# breathing / heartbeat strip influences (life agent fixed them to 1.00)
inf = {}
for t in arm.animation_data.nla_tracks:
    for s in t.strips:
        inf[t.name] = round(s.influence, 2)
log("NLA strip influences: %s (LifeBreath + LifeHeartbeat must be 1.0)" % inf)
rep["nla_strip_influences"] = inf

# ---------------------------------------------------------------- 10. glute cloth assessment (DIAGNOSTIC ONLY)
# Do the glutes come near a surface after the re-pivot? Measure the min Z of
# the buttock-region mesh verts (rest box: hip height, back side) across the
# clip, vs the step top (0.640) and the floor (-0.2009).
rest_co = np.array([v.co for v in tsuyu.data.vertices])
glute_idx = [i for i, c in enumerate(rest_co)
             if 1.8 < c[2] < 2.4 and c[1] < -0.15 and abs(c[0]) < 0.4]
log("GLUTE region verts: %d" % len(glute_idx))
scene.wiggle_enable = False
arm.wiggle_enable = False
glute_min = []
for f in range(1868, 2104, 6):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    obj_eval = dup.evaluated_get(dg)
    co = np.array([v.co for v in obj_eval.data.vertices])
    glute_min.append((f, float(co[glute_idx, 2].min())))
scene.wiggle_enable, arm.wiggle_enable = sc_wig2, arm_wig2
bpy.context.view_layer.update()
gz = [g[1] for g in glute_min]
log("GLUTE min Z across clip: min %.3f max %.3f median %.3f | clearance above floor: min %.3f | below step top: %.3f (step top %.3f)" % (
    min(gz), max(gz), float(np.median(gz)), min(gz) - FLOOR_Z, STEP_TOP_Z - max(gz), STEP_TOP_Z))
rep["glute_cloth_assessment"] = {
    "glute_verts": len(glute_idx), "min_z": round(min(gz), 3), "max_z": round(max(gz), 3),
    "median_z": round(float(np.median(gz)), 3),
    "clearance_above_floor_min": round(min(gz) - FLOOR_Z, 3),
    "clearance_below_step_top": round(STEP_TOP_Z - max(gz), 3),
    "step_top_z": STEP_TOP_Z, "floor_z": FLOOR_Z,
    "sampled": [[f, round(z, 3)] for f, z in glute_min],
    "note": ("Diagnostic only. Known dead ends stand (Surface Deform bind >8 min, "
             "ptcache.bake fails in -b mode, Mask-modifier sim mesh 5,730 verts).")}

json.dump(rep, open(OUT_JSON, "w"), indent=1)
bpy.data.objects.remove(dup, do_unlink=True)
log("REPORT %s" % OUT_JSON)
print("VERIFY_REPIVOT DONE")
