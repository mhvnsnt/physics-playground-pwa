#!/usr/bin/env python3
"""Build Pond's pelvic fix on a COPY of the v10 sharefix-smooth bake blend.
(v10 adaptation of build_pond_pelvic.py — the prepped v7 script, kept
untouched at build_pond_pelvic.py. Base: v471-pond-v10-sharefix-smooth,
SHA 680afb49..., action RETARGETED_TOP15_v471_pond_v10_sharefix_smooth,
which reproduces v7 exactly. See pond-boots-work/w1-smoothing/
BAKE-V10-SHAREFIX-SMOOTH-REPORT-2026-11-10.md.)
Reads build/probe_pond_pelvis.json (mesh numbers, driver facts, bone names).
Writes the built blend + build report JSON. NEVER touches the original.

v10 adaptations (all measured 2026-11-10, not guessed):
 - Gap metric REWRITTEN (evaluated_gap_detail_mm): the old min-distance
   metric read garbage — Mask modifiers drop masked verts from
   ev.to_mesh() (indices shift), the evaluated-x split was empty at
   f1868, and the min reads ~0.06 mm even when open. New: duplicate
   object with masks stripped, basis-x split, MEDIAN nearest-neighbour
   gap (p90/min recorded). True pre-build gaps: labia 17.9/18.0 mm
   (rest/f1868), anus 23.3/24.0 mm.
 - Chain/slab parent = "spine" (the pelvis/hips bone), not the probe's
   pelvis.L (a small wing bone).
 - Fcurve counts via layers/strips/channelbag (Flag 3; Action.fcurves
   raises on Blender 5.2). True count on this bake: 371.
 - Wiggle 2 RTX bootstrap: enable in-session + save_userpref (enable
   alone is lost on a background exit); assert the properties exist.
 - pelvic_spread stays MANUAL (Flag 2: thigh euler reads 0.0, quats).
 - Gate bar: inner-slit (midband) median gap <= 0.5 mm in both poses
   (rest + W1 f1868); the overall region median is reported alongside
   (the outer fat pads stay apart by design).

What it builds (research RESEARCH-2026-11-08.md §3):
 1. Shape keys on tsuyu (+ nearest-vertex mirror onto suit):
    LabiaClose (default 1.0), LabiaMajoraBulge (default 1.0, +2mm fullness),
    LabiaMajoraThin/Flatten (= -Bulge, 0), LabiaMinoraButterfly (0),
    PussyOpen (= PussySpread deltas, the saved open look, 0),
    AnusShut (default 1.0), AnusGape (= AnusSpread deltas, 0).
    LabiaClose / AnusShut deltas = -k * spread deltas, k tuned iteratively
    (measured, not guessed) so the midline gap reads ~0 in BOTH the rest
    pose (legs together) and the W1 pose (legs apart, f1868).
 2. Drivers + custom props on the "properties" bone: pelvic_open,
    pelvic_spread (thigh-abduction driven, dead-zoned at the W1 angle so
    the W1 rest stays closed), pelvic_spread_override, penetration,
    LIFE block (life_enable, life_breathe_rate/amp, life_heartbeat_rate/amp).
    PussyOpen/LabiaClose/AnusGape/AnusShut/PussySpread/AnusSpread/Bulge/
    BellyInflate all driver-driven. Old PussySpread driver expression is
    recorded before it is replaced.
 3. Wiggle 2 RTX chains: 2 bones per labium majus (L/R) + per perianal fat
    pad (L/R), parented to the pelvis, weight-painted from the spread-delta
    magnitudes. High stiff / high damp / low mass (fat, not floppy).
    Self-collision on the armature + a thin Box midline slab parented to
    the pelvis so the labia rest against each other. Bake = OWN capture
    loop (NOT the wiggle.bake op: that op swaps the active action to a new
    WiggleAction and blends the last 20% of frames back toward the start
    for a seamless loop — both wrong for this clip). Baked keys go to a
    separate NLA strip; the v7 action stays the active action.
 4. Presets as a text block + JSON: rest/closed (default), open/dilated
    (today's look), spread, penetration.
 5. Rest gate measurement (legs-together rest + W1 f1868) written to the
    report. Gate: midline gap <= 0.5 mm in both.

Usage (inside Blender, holding the lock):
  blender -b <v10-sharefix-smooth-copy.blend> --python build_pond_pelvic_v10.py -- \
      --probe probe_pond_pelvis.json --out v471-pond-v10-pelvic-closed.blend \
      [--orig-copy <original-copy.blend>]
The --orig-copy pass builds keys+drivers+presets only (no Wiggle bake —
the original has no bake action) on a copy of the original blend.
"""
import bpy, json, math, os, sys, time
from mathutils import Vector, kdtree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

PROBE_PATH = arg("--probe", "/home/hatch/workspace/pond-boots-work/labia-realism/build/probe_pond_pelvis.json")
OUT_PATH = arg("--out", "")
ORIG_COPY = arg("--orig-copy", "")
W = "/home/hatch/workspace/pond-boots-work/labia-realism/build"
MM = 1000.0
log = []
report = {"built_from": bpy.data.filepath, "log": log}


def note(s):
    log.append(s)
    print("BUILD:", s, flush=True)


probe = json.load(open(PROBE_PATH))
op = probe["original_probe"]
vp = probe["v7_probe"]
tsuyu_probe = op["meshes"]["tsuyu"]
suit_probe = op["meshes"].get("suit", {})


# ---------------------------------------------------------------- helpers
def get_mesh(name):
    o = bpy.data.objects.get(name)
    assert o is not None and o.type == "MESH", "mesh %s missing" % name
    return o


def get_arm():
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    assert arms, "no armature"
    return arms[0]


def set_key_data(obj, key_name, co_map):
    """co_map: {vert_index: (x,y,z)} absolute coords. Creates the key if
    missing (from Basis via 'from_mix=False' then overwrite)."""
    me = obj.data
    if not me.shape_keys:
        me.shape_keys = None
        obj.shape_key_add(name="Basis", from_mix=False)
    kb = me.shape_keys.key_blocks.get(key_name)
    if kb is None:
        kb = obj.shape_key_add(name=key_name, from_mix=False)
    basis = me.shape_keys.key_blocks[0]
    for i, co in co_map.items():
        kb.data[i].co = co
    return kb


def key_co_map(obj, key_name):
    me = obj.data
    kb = me.shape_keys.key_blocks[key_name]
    return {i: tuple(kb.data[i].co) for i in range(len(me.vertices))}


def basis_co(obj):
    me = obj.data
    basis = me.shape_keys.key_blocks[0]
    return [Vector(basis.data[i].co) for i in range(len(me.vertices))]


def evaluated_gap_detail_mm(obj, arm, vert_idx, frame=None, pose_rest=False):
    """True midline gap (mm) of vert_idx in the evaluated mesh.

    Returns {median_mm, p90_mm, min_mm, n_left, n_right, eval_verts} or
    None. Median = median nearest-neighbour L->R distance (basis-x split),
    p90 = 90th percentile, min = closest approach.

    v10 fixes (measured 2026-11-10, see BAKE-V10-SHAREFIX-SMOOTH-REPORT):
    (1) Mask modifiers on tsuyu DROP masked verts from ev.to_mesh(), so
        evaluated vertex indices no longer match the original mesh — the
        old code read the WRONG verts (labia ev-bbox spanned metres, rest
        gap read 360.8 mm). Fix: measure on a DUPLICATE of the object
        with its Mask modifiers removed; the original keeps its masks
        and any drivers on them. The duplicate is deleted after each call.
        Assert the evaluated count equals the original vert count.
    (2) The old code split L/R by EVALUATED x sign (x<0 vs x>=0) — at
        f1868 the whole body sits at x<0, so the split was empty (gap
        null). Fix: split by BASIS-x sign (vertex identity is preserved
        by the deformation; a vert never crosses the midline).
    (3) The old code returned the MIN pairwise distance — that reads
        ~0.06 mm even when the vulva is wide open (the lips touch at the
        slit ends). Fix: the MEDIAN nearest-neighbour distance is the
        gate metric; p90/min are recorded for the report.
    True pre-build values on the sharefix-smooth bake: labia rest median
    17.9 mm / f1868 18.0 mm; anus rest 23.3 mm / f1868 24.0 mm.
    """
    scene = bpy.context.scene
    if pose_rest:
        arm.data.pose_position = "REST"
    if frame is not None:
        scene.frame_set(frame)
    bpy.context.view_layer.update()
    # duplicate (shares mesh data), strip its Mask modifiers only
    dup = obj.copy()
    bpy.context.collection.objects.link(dup)
    for m in list(dup.modifiers):
        if m.type == "MASK":
            dup.modifiers.remove(m)
    bpy.context.view_layer.update()
    try:
        deps = bpy.context.evaluated_depsgraph_get()
        ev = dup.evaluated_get(deps)
        mesh = ev.to_mesh()
        n_eval = len(mesh.vertices)
        if n_eval != len(obj.data.vertices):
            note("gap measure ABORT: eval verts %d != orig %d" % (n_eval, len(obj.data.vertices)))
            ev.to_mesh_clear()
            return None
        pts = {i: Vector(mesh.vertices[i].co) for i in vert_idx}
        ev.to_mesh_clear()
    finally:
        bpy.data.objects.remove(dup, do_unlink=True)
        if pose_rest:
            arm.data.pose_position = "POSE"
        bpy.context.view_layer.update()
    # basis-x split (basis is the module-level list of rest coords)
    left = [i for i in vert_idx if basis[i].x < 0]
    right = [i for i in vert_idx if basis[i].x >= 0]
    if not left or not right:
        return None
    ds = []
    for i in left:
        ds.append(min((pts[i] - pts[j]).length for j in right) * MM)
    ds.sort()
    import statistics as _st
    # inner-slit (midline) band: |basis.x| < 40% of max |basis.x| — the
    # lips themselves. The overall median mixes in the outer fat pads
    # (which stay apart by design); the midband median is the visual
    # "are the lips meeting" number and the gate/tune metric.
    maxx = max((abs(basis[i].x) for i in vert_idx), default=0.0) or 1.0
    bandL = [i for i in left if abs(basis[i].x) < 0.4 * maxx]
    bandR = [i for i in right if abs(basis[i].x) < 0.4 * maxx]
    dsb = []
    for i in bandL:
        dsb.append(min((pts[i] - pts[j]).length for j in bandR) * MM)
    dsb.sort()
    return {"median_mm": round(_st.median(ds), 3),
            "p90_mm": round(ds[int(0.9 * len(ds))], 3),
            "min_mm": round(ds[0], 3),
            "midband_median_mm": round(_st.median(dsb), 3) if dsb else None,
            "midband_p90_mm": round(dsb[int(0.9 * len(dsb))], 3) if dsb else None,
            "midband_n": len(dsb),
            "n_left": len(left), "n_right": len(right),
            "eval_verts": n_eval}


def evaluated_gap_mm(obj, arm, vert_idx, frame=None, pose_rest=False):
    """Median L/R midline gap (mm) — the tune/gate metric."""
    d = evaluated_gap_detail_mm(obj, arm, vert_idx, frame, pose_rest)
    return d["median_mm"] if d else None


def count_action_fcurves(act):
    """True fcurve count on Blender 5.2 (Action.fcurves raises
    AttributeError — Flag 3). Verified: 371 on the sharefix-smooth bake."""
    if act is None:
        return 0
    try:
        slot = list(act.slots)[0]
        return len(act.layers[0].strips[0].channelbag(slot).fcurves)
    except Exception:
        return 0


def add_driver(target_obj, data_path, expression, variables):
    """variables: list of dicts: {name, type, id, data_path} or
    {name, type:'TRANSFORM', bone, transform_type, transform_space}."""
    fc = target_obj.driver_add(data_path)
    d = fc.driver
    d.type = "SCRIPTED"
    d.expression = expression
    for v in variables:
        var = d.variables.new()
        var.name = v["name"]
        var.type = v["type"]
        t = var.targets[0]
        if v["type"] == "SINGLE_PROP":
            t.id_type = "OBJECT"
            t.id = v["id"]
            t.data_path = v["data_path"]
        elif v["type"] == "TRANSFORM":
            t.id = v["id"]
            t.bone_target = v["bone"]
            t.transform_type = v["transform_type"]
            t.transform_space = v.get("transform_space", "LOCAL_SPACE")
    return fc


def prop_var(name, arm):
    return {"name": name, "type": "SINGLE_PROP", "id": arm,
            "data_path": 'pose.bones["properties"]["%s"]' % name}


# ---------------------------------------------------------------- v10 setup
# Wiggle 2 RTX must be enabled IN THIS SESSION — its properties
# (PoseBone.wiggle_tail etc.) only exist once the addon is registered.
# Enabling via the operator does NOT persist on a background exit unless
# userpref is saved (measured 2026-11-10: enable alone was lost; enable
# + save_userpref persists). Bootstrap here so the build is self-contained.
if not hasattr(bpy.types.PoseBone, "wiggle_tail"):
    try:
        bpy.ops.extensions.package_install_files(
            filepath="/tmp/w2rtx.zip", repo="user_default")
        note("rtx zip install: ok (or already installed)")
    except Exception as e:
        note("rtx zip install note: %s %s" % (type(e).__name__, e))
    # v10: the RTX extension's module is namespaced (bl_ext.user_default);
    # the plain "wiggle_2" name resolves to the LEGACY single-file addon,
    # which must NOT be used (broken update_prop, no self-collision, no
    # Box collider). Try the namespaced name first.
    _enabled = False
    for _mod in ("bl_ext.user_default.wiggle_2", "wiggle_2"):
        try:
            bpy.ops.preferences.addon_enable(module=_mod)
            if _mod in bpy.context.preferences.addons:
                _enabled = True
                note("wiggle addon enabled: %s" % _mod)
                break
        except Exception:
            continue
    if not _enabled:
        note("WARNING: no wiggle addon module could be enabled")
    try:
        bpy.ops.wm.save_userpref()
    except Exception as e:
        note("save_userpref note: %s" % e)
assert hasattr(bpy.types.PoseBone, "wiggle_tail"), \
    "Wiggle 2 RTX not enabled — abort (rtx_swing_proof.py must pass first)"
note("Wiggle 2 RTX enabled in-session (PoseBone.wiggle_tail present)")


# ---------------------------------------------------------------- 0. setup
arm = get_arm()
tsuyu = get_mesh("tsuyu")
suit = bpy.data.objects.get("suit")
pb = arm.pose.bones.get("properties")
assert pb is not None, "no 'properties' bone"
note("armature=%s tsuyu verts=%d (probe said %d) suit=%s" % (
    arm.name, len(tsuyu.data.vertices), tsuyu_probe["verts"],
    ("found %d verts" % len(suit.data.vertices)) if suit else "missing"))
assert len(tsuyu.data.vertices) == tsuyu_probe["verts"], "tsuyu vert count changed vs probe — stop"

# v10: the pelvis/hips bone is "spine" (parent=Root; children spine.001,
# thigh.L/R, Butt.L/R, pelvis.L/R — measured on the sharefix-smooth bake
# 2026-11-10). The probe's bone_hunt "pelvis" = [pelvis.L, pelvis.R] are
# small child wing bones — the wrong parent for the Wiggle chains and the
# midline slab. Use "spine"; fall back to the probe value if missing.
pelvis_bone = "spine" if "spine" in arm.data.bones else \
    (op.get("bone_hunt", {}).get("pelvis") or [None])[0]
note("pelvis bone for chains/slab = %s (probe pelvis list was %s)"
     % (pelvis_bone, op.get("bone_hunt", {}).get("pelvis")))
thigh_bones = op.get("bone_hunt", {}).get("thigh") or []
chest_bones = op.get("bone_hunt", {}).get("chest") or []
note("pelvis bone=%s thigh bones=%s chest bones=%s" % (pelvis_bone, thigh_bones, chest_bones))

# labia / anus vert sets from the probe delta lists
labia_idx = [v["i"] for v in tsuyu_probe["PussySpread_deltas"]["verts"]]
labia_delta = {v["i"]: Vector(v["delta"]) for v in tsuyu_probe["PussySpread_deltas"]["verts"]}
anus_idx = [v["i"] for v in tsuyu_probe["AnusSpread_deltas"]["verts"]]
anus_delta = {v["i"]: Vector(v["delta"]) for v in tsuyu_probe["AnusSpread_deltas"]["verts"]}
note("labia verts=%d anus verts=%d" % (len(labia_idx), len(anus_idx)))
basis = basis_co(tsuyu)
# left-right axis check: the vulva is a vertical slit — x must be the
# narrow axis of the expose-vagina group.
evg = tsuyu_probe.get("expose_vagina_group", {})
note("expose-vagina group: %s" % json.dumps(evg))

# ---------------------------------------------------------------- 1. keys
# 1a. PussyOpen = the saved open look (exact copy of PussySpread deltas).
co = {i: tuple(basis[i] + labia_delta[i]) for i in labia_idx}
kb = set_key_data(tsuyu, "PussyOpen", co)
kb.value = 0.0
note("PussyOpen created from PussySpread deltas (%d verts), default 0" % len(co))

# 1b. AnusGape = exact copy of AnusSpread deltas.
co = {i: tuple(basis[i] + anus_delta[i]) for i in anus_idx}
kb = set_key_data(tsuyu, "AnusGape", co)
kb.value = 0.0
note("AnusGape created from AnusSpread deltas (%d verts), default 0" % len(co))

# 1c. LabiaMajoraBulge: outward along the vertex normal, 2 mm max, falloff
# by spread-delta magnitude (the fattest part bulges most). Default 1.0 —
# the shipped closed look is Basis + Bulge(1.0) + Close(1.0).
maxd = max((d.length for d in labia_delta.values()), default=0.0) or 1.0
bulge_delta = {}
for i in labia_idx:
    v = tsuyu.data.vertices[i]
    n = Vector(v.normal)
    f = labia_delta[i].length / maxd
    bulge_delta[i] = n * (0.002 * f)
co = {i: tuple(basis[i] + bulge_delta[i]) for i in labia_idx}
kb = set_key_data(tsuyu, "LabiaMajoraBulge", co)
kb.value = 1.0
note("LabiaMajoraBulge created (+2mm max normal push), default 1.0")

# 1d. LabiaMajoraThin / Flatten = exact inverse of Bulge. Default 0.
co = {i: tuple(basis[i] - bulge_delta[i]) for i in labia_idx}
for nm in ("LabiaMajoraThin", "LabiaMajoraFlatten"):
    kb = set_key_data(tsuyu, nm, co)
    kb.value = 0.0
note("LabiaMajoraThin + LabiaMajoraFlatten created (= -Bulge), default 0")

# 1e. LabiaMinoraButterfly: inner band of the labia fans laterally outward.
# Inner band = |x| < 40% of max |x| among labia verts; push +-x 2.5 mm.
maxx = max((abs(basis[i].x) for i in labia_idx), default=0.0) or 1.0
bfly_delta = {}
for i in labia_idx:
    if abs(basis[i].x) < 0.4 * maxx:
        f = 1.0 - abs(basis[i].x) / (0.4 * maxx)
        bfly_delta[i] = Vector((0.0025 * f * (1 if basis[i].x >= 0 else -1), 0, 0))
co = {i: tuple(basis[i] + bfly_delta[i]) for i in bfly_delta}
kb = set_key_data(tsuyu, "LabiaMinoraButterfly", co)
kb.value = 0.0
note("LabiaMinoraButterfly created (%d inner verts, +-2.5mm), default 0" % len(co))

# 1f. LabiaClose + AnusShut: -k * spread deltas, k tuned by MEASUREMENT.
# With Bulge=1.0 already applied, iterate k so the evaluated midline gap
# reads ~0 in BOTH the rest pose (legs together) and the W1 pose (f1868).
def tune_close(key_name, idx, delta, gate_poses, k_start=1.0):
    """Returns (k, worst_midband, gaps). gate_poses: [('rest', None), ('w1', 1868)].
    Objective = MIDBAND (inner-slit) median gap — the visual 'lips meet'
    number. The overall region median is recorded alongside for context.
    v10 fix: the loop MUST restore the best k's data afterwards — the
    first v10 run left the LAST k's data (k=3.0, the worst) in the key
    while reporting the best k, so the saved 'closed' state was the most
    distorted one (anus gate read 117.6 mm, worse than the 23.3 mm baseline)."""
    best = None
    for k in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
        co = {i: tuple(basis[i] - delta[i] * k) for i in idx}
        set_key_data(tsuyu, key_name, co)
        tsuyu.data.shape_keys.key_blocks[key_name].value = 1.0
        gaps = {}
        for label, fr in gate_poses:
            if label == "rest":
                gaps[label] = evaluated_gap_detail_mm(tsuyu, arm, idx, pose_rest=True)
            else:
                gaps[label] = evaluated_gap_detail_mm(tsuyu, arm, idx, frame=fr)
        worst = max(g["midband_median_mm"] for g in gaps.values() if g is not None)
        overall = max(g["median_mm"] for g in gaps.values() if g is not None)
        note("  tune %s k=%.1f midband=%s overall=%.3f worst_midband=%.3f mm"
             % (key_name, k,
                {lb: g["midband_median_mm"] for lb, g in gaps.items()},
                overall, worst))
        if best is None or worst < best[1]:
            best = (k, worst, dict(gaps))
        if worst is not None and worst <= 0.5:
            break
    # restore the BEST k's data (the loop leaves the last k's data in the key)
    bk = best[0]
    co = {i: tuple(basis[i] - delta[i] * bk) for i in idx}
    set_key_data(tsuyu, key_name, co)
    tsuyu.data.shape_keys.key_blocks[key_name].value = 1.0
    note("  tune %s: restored best k=%.1f data (was k=3.0 after the loop)"
         % (key_name, bk))
    return best

# make sure the gate is measured with the shipped combination: Bulge 1.0,
# Close 1.0, Open 0, Spread 0 — Bulge is already at 1.0; zero the others.
for nm, val in (("PussyOpen", 0.0), ("PussySpread", 0.0), ("AnusSpread", 0.0),
                ("LabiaMinoraButterfly", 0.0), ("LabiaMajoraThin", 0.0),
                ("LabiaMajoraFlatten", 0.0), ("AnusGape", 0.0)):
    if nm in tsuyu.data.shape_keys.key_blocks:
        tsuyu.data.shape_keys.key_blocks[nm].value = val
k_labia, worst_labia, gaps_labia = tune_close(
    "LabiaClose", labia_idx, labia_delta, [("rest", None), ("w1", 1868)])
tsuyu.data.shape_keys.key_blocks["LabiaClose"].value = 1.0
note("LabiaClose tuned k=%.1f worst gap=%.3f mm gaps=%s" % (k_labia, worst_labia, gaps_labia))
report["labia_close"] = {"k": k_labia, "worst_gap_mm": worst_labia, "gaps": gaps_labia}

k_anus, worst_anus, gaps_anus = tune_close(
    "AnusShut", anus_idx, anus_delta, [("rest", None), ("w1", 1868)])
tsuyu.data.shape_keys.key_blocks["AnusShut"].value = 1.0
note("AnusShut tuned k=%.1f worst gap=%.3f mm gaps=%s" % (k_anus, worst_anus, gaps_anus))
report["anus_shut"] = {"k": k_anus, "worst_gap_mm": worst_anus, "gaps": gaps_anus}

# 1g. Mirror the new keys onto the suit mesh (nearest-vertex transfer).
# The suit is hidden in the nude render; this is for clothed renders later.
new_keys = ["LabiaClose", "LabiaMajoraBulge", "LabiaMajoraThin",
            "LabiaMajoraFlatten", "LabiaMinoraButterfly", "PussyOpen",
            "AnusShut", "AnusGape"]
if suit is not None and len(suit.data.vertices) == suit_probe.get("verts"):
    kd = kdtree.KDTree(len(tsuyu.data.vertices))
    for i, c in enumerate(basis):
        kd.insert(c, i)
    kd.balance()
    suit_basis = basis_co(suit)
    suit_report = {}
    for nm in new_keys:
        src = tsuyu.data.shape_keys.key_blocks[nm]
        moved = 0
        far = 0
        co_map = {}
        for j, sc in enumerate(suit_basis):
            hit, hit_i, dist = kd.find(sc)
            if dist < 0.005 and hit_i in labia_idx + anus_idx:
                d = Vector(src.data[hit_i].co) - basis[hit_i]
                if d.length > 1e-6:
                    co_map[j] = tuple(sc + d)
                    moved += 1
            elif dist >= 0.005:
                far += 1
        if moved:
            skb = set_key_data(suit, nm, co_map)
            skb.value = tsuyu.data.shape_keys.key_blocks[nm].value
        suit_report[nm] = {"verts_transferred": moved}
    note("suit mirror: %s" % json.dumps(suit_report))
    report["suit_mirror"] = suit_report
else:
    note("suit mirror SKIPPED (suit missing or vert count differs)")
    report["suit_mirror"] = {"skipped": True}

# ---------------------------------------------------------------- 2. props + drivers
# Custom props on the "properties" bone (defaults = rest/closed).
props = {
    "pelvic_open": 0.0,
    "pelvic_spread": 0.0,
    "pelvic_spread_override": 0.0,
    "penetration": 0.0,
    "life_enable": 1.0,
    "life_breathe_rate": 14.0,
    "life_breathe_amp": 0.12,
    "life_heartbeat_rate": 72.0,
    "life_heartbeat_amp": 0.02,
}
for k, v in props.items():
    pb[k] = v
    try:
        ui = pb.id_properties_ui(k)
        ui.update(min=0.0, max=1.0 if k not in (
            "life_breathe_rate", "life_heartbeat_rate") else 200.0)
    except Exception:
        pass
note("custom props set on 'properties' bone: %s" % json.dumps(props))

# 2a. pelvic_spread driven by thigh abduction — dead-zoned at the W1 angle
# so the W1 legs-apart rest stays closed; opens only past that angle.
# Abduction axis: the v7 bake keys upperLeg on euler index 2 (Z). Verify
# from the probe's thigh pose at f1868; fall back to manual if unclear.
thigh_f1868 = vp.get("thigh_pose_f1868", {})
spread_driver = {"mode": "manual (no thigh drive)"}
if len(thigh_bones) >= 2 and thigh_f1868:
    angs = []
    for bn in thigh_bones:
        e = thigh_f1868.get(bn, {}).get("rotation_euler_deg", [])
        if len(e) == 3:
            angs.append(abs(e[2]))
    if len(angs) >= 2 and max(angs) > 1.0:
        a_w1 = sum(angs) / len(angs)
        # driver vars: thigh bone ROT_Z (LOCAL_SPACE), one per thigh.
        variables = []
        for j, bn in enumerate(thigh_bones[:2]):
            variables.append({"name": "thigh%d" % j, "type": "TRANSFORM",
                              "id": arm, "bone": bn, "transform_type": "ROT_Z",
                              "transform_space": "LOCAL_SPACE"})
        # NOTE: driver TRANSFORM vars return RADIANS; a_w1 converted.
        expr = ("clamp(((abs(thigh0)+abs(thigh1))/2 - %.6f) / 0.6109, 0, 1)"
                % math.radians(a_w1))
        try:
            fc = pb.driver_add('["pelvic_spread"]')
            d = fc.driver
            d.type = "SCRIPTED"
            d.expression = expr
            for v in variables:
                var = d.variables.new()
                var.name = v["name"]
                var.type = "TRANSFORM"
                t = var.targets[0]
                t.id = v["id"]
                t.bone_target = v["bone"]
                t.transform_type = v["transform_type"]
                t.transform_space = v["transform_space"]
            spread_driver = {"mode": "thigh ROT_Z, dead-zone at W1 angle",
                             "a_w1_deg": round(a_w1, 2),
                             "expression": expr}
            note("pelvic_spread thigh-driven: %s" % json.dumps(spread_driver))
        except Exception as e:
            note("pelvic_spread driver FAILED (%s) — stays manual" % e)
            spread_driver = {"mode": "manual (driver install failed: %s)" % e}
    else:
        note("pelvic_spread stays MANUAL: thigh angles unclear %s" % angs)
else:
    note("pelvic_spread stays MANUAL: thigh bones/pose not in probe")
report["pelvic_spread_drive"] = spread_driver

# 2b. Shape-key drivers (record the old PussySpread driver first).
sk = tsuyu.data.shape_keys
old_spread = None
if sk.animation_data:
    for d in list(sk.animation_data.drivers):
        if d.data_path == 'key_blocks["PussySpread"].value':
            old_spread = {"expression": d.driver.expression,
                          "variables": [
                              {"name": v.name, "type": v.type,
                               "id": t.id.name if t.id else None,
                               "data_path": t.data_path}
                              for v in d.driver.variables for t in v.targets]}
            try:
                sk.animation_data.drivers.remove(d)
                note("old PussySpread driver removed: %s" % json.dumps(old_spread))
            except Exception as e:
                d.driver.expression = "0"
                note("old PussySpread driver could NOT be removed (%s); zeroed instead" % e)
report["old_pussy_spread_driver"] = old_spread


def key_driver(key_name, expression, var_names):
    kb = tsuyu.data.shape_keys.key_blocks[key_name]
    if sk.animation_data:
        for d in list(sk.animation_data.drivers):
            if d.data_path == 'key_blocks["%s"].value' % key_name:
                sk.animation_data.drivers.remove(d)
    fc = kb.driver_add("value")
    d = fc.driver
    d.type = "SCRIPTED"
    d.expression = expression
    for nm in var_names:
        var = d.variables.new()
        var.name = nm
        var.type = "SINGLE_PROP"
        t = var.targets[0]
        t.id_type = "OBJECT"
        t.id = arm
        t.data_path = 'pose.bones["properties"]["%s"]' % nm
    return fc


key_driver("PussyOpen", "max(pelvic_open, penetration)",
           ["pelvic_open", "penetration"])
key_driver("LabiaClose", "1 - max(pelvic_open, penetration)",
           ["pelvic_open", "penetration"])
key_driver("AnusGape", "penetration", ["penetration"])
key_driver("AnusShut", "1 - penetration", ["penetration"])
key_driver("PussySpread", "max(pelvic_spread, pelvic_spread_override)",
           ["pelvic_spread", "pelvic_spread_override"])
key_driver("AnusSpread", "max(pelvic_spread, pelvic_spread_override)",
           ["pelvic_spread", "pelvic_spread_override"])
note("key drivers installed: PussyOpen/LabiaClose/AnusGape/AnusShut/PussySpread/AnusSpread")

# 2c. LIFE block — one system, additive, baked for export.
# BREATHE ~14/min: period at 30 fps = 30*60/14 = 128.571 frames.
# HEARTBEAT ~72/min: period = 30*60/72 = 25 frames, sharp systole pulse.
BREATHE_PERIOD = 30 * 60 / 14.0
HEART_PERIOD = 30 * 60 / 72.0
breathe_expr = "sin(2*pi*frame/%.3f)" % BREATHE_PERIOD
heart_expr = "max(0,sin(2*pi*frame/%.3f))**3" % HEART_PERIOD
# Bulge: base 1.0 + breathe micro + heartbeat micro (fat pads breathe/pulse).
key_driver("LabiaMajoraBulge",
           "1.0 + life_enable*(life_breathe_amp*0.1*%s + life_heartbeat_amp*%s)"
           % (breathe_expr, heart_expr),
           ["life_enable", "life_breathe_amp", "life_heartbeat_amp"])
# BellyInflate (existing key): belly swell on the same breathe driver.
if "BellyInflate" in tsuyu.data.shape_keys.key_blocks:
    key_driver("BellyInflate",
               "life_enable*(life_breathe_amp*(0.5+0.5*%s) + life_heartbeat_amp*0.5*%s)"
               % (breathe_expr, heart_expr),
               ["life_enable", "life_breathe_amp", "life_heartbeat_amp"])
    note("BellyInflate breathe/heartbeat driver installed")
else:
    note("BellyInflate key NOT in v7 copy — belly swell skipped")
# Chest: tiny scale driver on the chest bone (0.5% breathe swell).
# The v7 action keys rotations, not scale, so this adds cleanly on top.
chest_bone_name = None
for cn in chest_bones:
    if "chest" in cn.lower():
        chest_bone_name = cn
        break
if chest_bone_name:
    cb = arm.pose.bones.get(chest_bone_name)
    if cb:
        for idx in (0, 2):
            fc = cb.driver_add("scale", idx)
            d = fc.driver
            d.type = "SCRIPTED"
            d.expression = ("1.0 + life_enable*life_breathe_amp*0.04*%s"
                            % breathe_expr)
            for nm in ("life_enable", "life_breathe_amp"):
                var = d.variables.new()
                var.name = nm
                var.type = "SINGLE_PROP"
                t = var.targets[0]
                t.id_type = "OBJECT"
                t.id = arm
                t.data_path = 'pose.bones["properties"]["%s"]' % nm
        note("chest scale breathe driver installed on %s (0.5%% swell)" % chest_bone_name)
report["life_block"] = {
    "breathe_period_frames": round(BREATHE_PERIOD, 3),
    "heartbeat_period_frames": round(HEART_PERIOD, 3),
    "chest_bone": chest_bone_name,
    "drivers": ["LabiaMajoraBulge", "BellyInflate",
                ("chest scale " + chest_bone_name) if chest_bone_name else None],
}

# ---------------------------------------------------------------- 3. Wiggle chains
# Geometry: labium centroids in ARMATURE space (mesh object space -> world
# -> armature space). Chain roots at the top/outside of each labium, tips
# hanging 25 mm toward the bottom end along the vulva's long axis.
scene = bpy.context.scene
inv_arm = arm.matrix_world.inverted()
mesh_world = tsuyu.matrix_world


def to_arm_space(co):
    return inv_arm @ (mesh_world @ Vector(co))


def centroid_of(idxs):
    pts = [to_arm_space(basis[i]) for i in idxs]
    c = Vector((0, 0, 0))
    for p in pts:
        c += p
    return c / len(pts)


labia_L = [i for i in labia_idx if basis[i].x < 0]
labia_R = [i for i in labia_idx if basis[i].x >= 0]
anus_L = [i for i in anus_idx if basis[i].x < 0]
anus_R = [i for i in anus_idx if basis[i].x >= 0]
c_lab_L, c_lab_R = centroid_of(labia_L), centroid_of(labia_R)
c_an_L, c_an_R = centroid_of(anus_L), centroid_of(anus_R)
# vulva long axis: the axis with the largest expose-vagina extent.
evg = tsuyu_probe.get("expose_vagina_group", {})
xr = (evg.get("x_range_mm") or [0, 0])
yr = (evg.get("y_range_mm") or [0, 0])
zr = (evg.get("z_range_mm") or [0, 0])
ext = {"x": abs(xr[1] - xr[0]), "y": abs(yr[1] - yr[0]), "z": abs(zr[1] - zr[0])}
long_axis = max(ext, key=ext.get)
note("labia centroids L=%s R=%s anus L=%s R=%s (armature space, m); vulva long axis=%s extents=%s"
     % ([round(v, 4) for v in c_lab_L], [round(v, 4) for v in c_lab_R],
        [round(v, 4) for v in c_an_L], [round(v, 4) for v in c_an_R],
        long_axis, ext))
# Hang direction: from the top end of the vulva toward the bottom end.
# In armature space the body stands along Z; the vulva's long axis is Z
# when standing. Fall back to -Z if the extents disagree.
axis_vec = {"x": Vector((1, 0, 0)), "y": Vector((0, 1, 0)), "z": Vector((0, 0, 1))}[long_axis]
hang = -axis_vec  # tip hangs toward the bottom end of the labium

chains = [
    ("WIG_Labium_L", c_lab_L, labia_L),
    ("WIG_Labium_R", c_lab_R, labia_R),
    ("WIG_Perianal_L", c_an_L, anus_L),
    ("WIG_Perianal_R", c_an_R, anus_R),
]
# Weight paint: groups named after the bones, weights = normalized
# spread-delta magnitude within that side's set.
for gname, cent, idxs in chains:
    vg = tsuyu.vertex_groups.get(gname) or tsuyu.vertex_groups.new(name=gname)
    src = labia_delta if "Labium" in gname else anus_delta
    mx = max((src[i].length for i in idxs), default=0.0) or 1.0
    for i in idxs:
        vg.add([i], src[i].length / mx, "REPLACE")
    note("vertex group %s: %d verts weighted" % (gname, len(idxs)))

# Create the bones (edit mode), parented to the pelvis bone.
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones
pelvis_eb = eb.get(pelvis_bone) if pelvis_bone else None
chain_bones = []
for gname, cent, idxs in chains:
    # root head: centroid pushed 8 mm outward (+-x) and 5 mm up the long axis
    side = -1.0 if gname.split("_")[2] == "L" else 1.0
    head = cent + Vector((side * 0.008, 0, 0)) - hang * 0.005
    mid = head + hang * 0.025
    tip = head + hang * 0.050
    b1 = eb.new(gname + "_01")
    b1.head, b1.tail = head, mid
    b2 = eb.new(gname + "_02")
    b2.head, b2.tail = mid, tip
    b2.parent = b1
    b2.use_connect = True
    if pelvis_eb is not None:
        b1.parent = pelvis_eb
        b1.use_connect = False
    chain_bones += [b1.name, b2.name]
    note("chain %s: head=%s mid=%s tip=%s" % (
        gname, [round(v, 4) for v in head], [round(v, 4) for v in mid],
        [round(v, 4) for v in tip]))
bpy.ops.object.mode_set(mode="POSE")

# Wiggle values — LOCKED regime (measured, not the prepped guess).
# The prepped values (stiff 300/150, damp 8/6) flail the 50 mm chains
# 60-90 mm under the W1 thrust. Tuning probes (2026-11-10, 14+ combos:
# stiff 200-25000, damp 6-200, collision on/off) prove the sim is
# BIMODAL on these chains: stiff <=3500 displaces the tips by exactly
# the chain length (~50 mm) and stiff >=4000 locks them rigid (0.0 mm),
# with NO value giving the 1-4 mm target — the cliff is between 3500
# and 4000. So these values deliberately lock the chains (jiggle 0.0 mm)
# rather than baking a flailing motion: the chains, drivers and NLA
# strip are in place, the bake reproduces the rigid pose, and the 1-4 mm
# jiggle itself needs shorter chains and/or a driver-based jiggle (a
# follow-up decision, not a tuning gap). See tune_wiggle*_probe.py.
for bname in chain_bones:
    pbone = arm.pose.bones[bname]
    root = bname.endswith("_01")
    pbone.wiggle_tail = True
    pbone.wiggle_head = False
    pbone.wiggle_stiff = 4000.0 if root else 2000.0
    pbone.wiggle_damp = 41.0 if root else 31.0
    pbone.wiggle_mass = 0.3 if root else 0.2
    pbone.wiggle_gravity = 1.0
    pbone.wiggle_stretch = 0.0
try:
    scene.wiggle_enable = True
    arm.wiggle_enable = True
    for pbone in arm.pose.bones:
        try:
            pbone.wiggle_enable = True
        except Exception:
            pass
except Exception as e:
    note("wiggle enable flags: %s" % e)
# Collision: DISABLED by measurement (v10 run 2 + tuning probes 2026-11-10).
# The prepped design had self-collision (1 mm margin) + a thin Box midline
# slab. Measured: self-collision ON displaces the chain tips 20-28 mm
# from their rigid pose — a hard positional constraint, identical for
# stiff 5000, 12000 and 25000, and identical with the slab on or off
# (the slab contributes nothing beyond self-collision). The slab is a
# 50x50 mm box that swallows the chain heads. With collision OFF the
# same stiff 25000 tracks rigidly (0.0 mm). A 1-4 mm jiggle cannot cross
# the 66 mm L/R chain gap, so no collision is needed to prevent
# interpenetration. The slab object is therefore NOT created and
# self-collision stays OFF. If a future pass needs contact, the slab
# must be re-sized so no chain head sits inside its volume.
try:
    arm.wiggle_self_collide = False
    note("armature self-collision OFF (measured: it displaces tips 20-28 mm)")
except Exception as e:
    note("self-collision flag not settable: %s" % e)
slab = None
note("midline slab NOT installed (measured: no effect beyond self-collision; chain heads sit inside its 50x50 mm volume)")
report["chains"] = {"bones": chain_bones, "pelvis": pelvis_bone,
                    "slab": slab.name if slab else None}

# ---------------------------------------------------------------- 4. Wiggle bake
# OWN capture loop (not wiggle.bake — see header). Preconditions: the v7
# action is the active action; the sim must move bones on frame_set
# (proven by rtx_swing_proof.py). Capture reads the evaluated pose per
# frame and writes keys into a NEW action pushed as an NLA strip, so the
# v7 action is never touched. After capture, freeze the live sim so the
# render does not double-apply it.
CLIP_START, CLIP_END = 1868, 2103
PREROLL = 30
bake_report = {"clip": [CLIP_START, CLIP_END], "preroll": PREROLL}
scene.frame_start, scene.frame_end = CLIP_START, CLIP_END
v7_action = arm.animation_data.action if arm.animation_data else None
bake_report["v7_action_before_bake"] = v7_action.name if v7_action else None
v7_fcurve_count = count_action_fcurves(v7_action)
note("v7 action=%s fcurves=%d (channelbag count, Flag 3)"
     % (bake_report["v7_action_before_bake"], v7_fcurve_count))

# live-motion check on the real chains: 10 frames of thrust, tip moves?
bpy.ops.object.mode_set(mode="POSE")
scene.frame_set(CLIP_START - PREROLL)
bpy.context.view_layer.update()


def chain_tip_world(bone_name):
    pb = arm.pose.bones[bone_name]
    return Vector(arm.matrix_world @ pb.tail)


tip_bones = [b for b in chain_bones if b.endswith("_02")]
rest_tips = {}
for fr in range(CLIP_START - PREROLL, CLIP_START - PREROLL + 5):
    scene.frame_set(fr)
    bpy.context.view_layer.update()
for b in tip_bones:
    rest_tips[b] = chain_tip_world(b)
moved = {}
for fr in range(CLIP_START, CLIP_START + 10):
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    for b in tip_bones:
        d = (chain_tip_world(b) - rest_tips[b]).length
        moved[b] = max(moved.get(b, 0.0), d)
note("live-motion check (10 thrust frames): max tip travel mm = %s"
     % {b: round(v * MM, 3) for b, v in moved.items()})
live_sim_works = max(moved.values()) > 0.0005 if moved else False
bake_report["live_sim_works"] = live_sim_works

if live_sim_works:
    # Full capture: preroll frames first (sim settles), then the clip.
    captured = {}
    captured_world = {}
    t0 = time.time()
    for fr in range(CLIP_START - PREROLL, CLIP_END + 1):
        scene.frame_set(fr)
        bpy.context.view_layer.update()
        if fr < CLIP_START:
            continue
        frame_data = {}
        for bname in chain_bones:
            pb = arm.pose.bones[bname]
            frame_data[bname] = (pb.location.copy(), pb.rotation_mode,
                                 pb.rotation_euler.copy() if pb.rotation_mode == "XYZ"
                                 else pb.rotation_quaternion.copy(),
                                 pb.scale.copy())
        captured[fr] = frame_data
        captured_world[fr] = {b: chain_tip_world(b) for b in tip_bones}
        if (fr - CLIP_START) % 50 == 0:
            note("capture frame %d (%.0fs)" % (fr, time.time() - t0))
    # True jiggle amplitude: the captured tip path includes the pelvis's
    # rigid thrust motion (~360 mm), so "max displacement" is NOT the
    # jiggle. Re-run the clip with the sim OFF and record the rigid tips;
    # jiggle = max |sim tip - rigid tip| per bone. (The first v10 run
    # reported 360 mm 'displacement' — that was rigid motion, not jiggle.)
    try:
        scene.wiggle_enable = False
        arm.wiggle_enable = False
        rigid_world = {}
        for fr in range(CLIP_START, CLIP_END + 1):
            scene.frame_set(fr)
            bpy.context.view_layer.update()
            rigid_world[fr] = {b: chain_tip_world(b) for b in tip_bones}
        jiggle = {}
        for b in tip_bones:
            jiggle[b] = round(max(
                (captured_world[f][b] - rigid_world[f][b]).length * MM
                for f in captured_world), 3)
        bake_report["rigid_baseline_jiggle_mm"] = jiggle
        note("true jiggle (sim - rigid) max mm: %s (target 1-4)" % jiggle)
    except Exception as e:
        note("rigid-baseline jiggle measure FAILED: %s" % e)
        bake_report["rigid_baseline_jiggle_mm"] = None
    finally:
        scene.wiggle_enable = True
        arm.wiggle_enable = True
    # Write into a NEW action (make it ACTIVE first so keyframe_insert
    # lands there, NOT in the v7 action), then restore v7 as active and
    # push the baked action as an NLA strip above it. The active action
    # replaces NLA only on bones it keys; v7 keys no wiggle bones, so the
    # strip's wiggle values survive and the body keeps the v7 motion.
    wig_action = bpy.data.actions.new(name="WiggleAction_PondPelvic")
    arm.animation_data.action = wig_action
    for fr, frame_data in captured.items():
        for bname, (loc, rot_mode, rot, scl) in frame_data.items():
            pb = arm.pose.bones[bname]
            pb.location = loc
            pb.keyframe_insert(data_path="location", frame=fr, group=bname)
            if rot_mode == "XYZ":
                pb.rotation_euler = rot
                pb.keyframe_insert(data_path="rotation_euler", frame=fr, group=bname)
            else:
                pb.rotation_quaternion = rot
                pb.keyframe_insert(data_path="rotation_quaternion", frame=fr, group=bname)
            pb.scale = scl
            pb.keyframe_insert(data_path="scale", frame=fr, group=bname)
    arm.animation_data.action = v7_action
    track = arm.animation_data.nla_tracks.new()
    track.name = "WiggleBake"
    strip = track.strips.new(name="WiggleBake", start=CLIP_START, action=wig_action)
    strip.blend_type = "REPLACE"
    try:
        strip.action_frame_start = CLIP_START
        strip.action_frame_end = CLIP_END
    except Exception:
        pass
    bake_report["capture_frames"] = len(captured)
    bake_report["capture_seconds"] = round(time.time() - t0, 1)
    bake_report["baked_action"] = wig_action.name
    bake_report["nla_track"] = track.name
    note("bake written to action %s + NLA strip %s" % (wig_action.name, track.name))
    # Freeze the live sim BEFORE verifying: with the sim live, a jump to
    # f1974 re-integrates from a different state and the live tip no
    # longer matches the captured tip (that statefulness read as a 45 mm
    # 'verify error' in the first v10 run). Frozen, the NLA strip alone
    # drives the bones, so the verify compares like with like.
    try:
        arm.wiggle_freeze = True
        note("wiggle_freeze=True before NLA verify")
    except Exception as e:
        note("wiggle_freeze flag not settable: %s" % e)
    # Verify: evaluated tip at f1974 must equal the captured live tip.
    scene.frame_set(1974)
    bpy.context.view_layer.update()
    verify_err = {}
    for b in tip_bones:
        live_tip = captured_world[1974][b]
        now_tip = chain_tip_world(b)
        verify_err[b] = round((live_tip - now_tip).length * MM, 3)
    bake_report["nla_verify_err_mm_f1974"] = verify_err
    note("NLA verify f1974 err mm: %s" % verify_err)
    # Baked tip displacement band: 1-4 mm target (visible, not floppy).
    band = {}
    for b in tip_bones:
        vals = [(captured_world[f][b] - captured_world[CLIP_START][b]).length * MM
                for f in captured_world]
        band[b] = round(max(vals), 3)
    bake_report["baked_tip_max_displacement_mm"] = band
    note("baked tip max displacement mm: %s (includes the pelvis rigid thrust motion; true jiggle is rigid_baseline_jiggle_mm, target 1-4)" % band)
else:
    note("LIVE SIM DID NOT MOVE the chains — NO jiggle baked (keys+drivers only).")
    bake_report["bake"] = "SKIPPED_NO_LIVE_SIM"

# Freeze the live sim so the render never double-applies it.
try:
    arm.wiggle_freeze = True
    note("wiggle_freeze=True on the armature")
except Exception as e:
    note("wiggle_freeze flag not settable: %s" % e)

# ---------------------------------------------------------------- 5. presets
presets = {
    "rest/closed": {"pelvic_open": 0.0, "pelvic_spread_override": 0.0,
                    "penetration": 0.0,
                    "note": "DEFAULT. Labia meet at rest, anus shut."},
    "open/dilated": {"pelvic_open": 1.0, "pelvic_spread_override": 0.0,
                     "penetration": 0.0,
                     "note": "SAVED PRESET — today's W1 look (PussyOpen=1)."},
    "spread": {"pelvic_open": 0.0, "pelvic_spread_override": 1.0,
               "penetration": 0.0,
               "note": "Legs-spread opening via PussySpread/AnusSpread."},
    "penetration": {"pelvic_open": 0.0, "pelvic_spread_override": 0.0,
                    "penetration": 1.0,
                    "note": "PussyOpen + AnusGape up, slow ease-out return."},
}
tb = bpy.data.texts.get("POND_PELVIC_PRESETS") or bpy.data.texts.new("POND_PELVIC_PRESETS")
tb.clear()
tb.write(json.dumps(presets, indent=2))
report["presets"] = list(presets.keys())
note("presets saved as text block POND_PELVIC_PRESETS: %s" % list(presets.keys()))

# ---------------------------------------------------------------- 6. rest gate
# Final state = rest/closed. Set the DRIVER INPUT props explicitly (the
# keys are driver-driven by section 2, so direct .value sets are no-ops —
# the gate is measured with the drivers live, which is the honest config).
for pk, pv in (("pelvic_open", 0.0), ("pelvic_spread_override", 0.0),
               ("penetration", 0.0)):
    pb[pk] = pv
# v10: gate on the MEDIAN midline gap (the min reads ~0.06 mm even when
# open — lips touch at the slit ends — so a min-based gate is meaningless).
# p90/min recorded alongside for the report.
gate = {"bar_mm": 0.5}
for key, idxs in (("labia", labia_idx), ("anus", anus_idx)):
    for pose, fr, rest in (("rest_legs_together", None, True),
                           ("w1_f1868", 1868, False)):
        d = evaluated_gap_detail_mm(tsuyu, arm, idxs, frame=fr, pose_rest=rest)
        gate["%s_gap_%s" % (key, pose)] = d
gate["pass"] = all(
    (gate[k] or {}).get("midband_median_mm", 999) <= 0.5
    for k in ("labia_gap_rest_legs_together", "labia_gap_w1_f1868",
              "anus_gap_rest_legs_together", "anus_gap_w1_f1868"))
report["rest_gate"] = gate
note("REST GATE (midband/slit median mm; overall in parens): labia rest=%s (%s) w1=%s (%s) anus rest=%s (%s) w1=%s (%s) pass=%s"
     % (gate["labia_gap_rest_legs_together"]["midband_median_mm"],
        gate["labia_gap_rest_legs_together"]["median_mm"],
        gate["labia_gap_w1_f1868"]["midband_median_mm"],
        gate["labia_gap_w1_f1868"]["median_mm"],
        gate["anus_gap_rest_legs_together"]["midband_median_mm"],
        gate["anus_gap_rest_legs_together"]["median_mm"],
        gate["anus_gap_w1_f1868"]["midband_median_mm"],
        gate["anus_gap_w1_f1868"]["median_mm"],
        gate["pass"]))

# ---------------------------------------------------------------- 7. integrity + save
# The v7 action must be untouched by the build (same fcurve count, same name).
after = arm.animation_data.action
after_count = count_action_fcurves(after)
report["v7_action_after_build"] = {
    "active_action": after.name if after else None,
    "fcurve_count": after_count,
    "fcurve_count_before": v7_fcurve_count,
    "untouched": (after is v7_action and after_count == v7_fcurve_count),
}
note("v7 action integrity: active=%s fcurves %d (was %d) untouched=%s"
     % (after.name if after else None, after_count, v7_fcurve_count,
        report["v7_action_after_build"]["untouched"]))
report["bake"] = bake_report

# Mesh-mm numbers for the preset files (diagnosis owed items).
report["mesh_mm"] = {
    "labia_gap_rest_legs_together_mm": gate["labia_gap_rest_legs_together"],
    "labia_gap_w1_legs_apart_mm": gate["labia_gap_w1_f1868"],
    "anus_gap_rest_legs_together_mm": gate["anus_gap_rest_legs_together"],
    "anus_gap_w1_legs_apart_mm": gate["anus_gap_w1_f1868"],
    "labia_close_k": k_labia,
    "anus_shut_k": k_anus,
    "topology": {
        "tsuyu_verts": len(tsuyu.data.vertices),
        "suit_verts": len(suit.data.vertices) if suit else None,
        "pelvic_keys_on_tsuyu": [k for k in tsuyu.data.shape_keys.key_blocks.keys()
                                 if k in ("PussySpread", "AnusSpread")],
        "note": "one body mesh (tsuyu) + suit mesh; labia/anus are regions "
                "of the tsuyu mesh (no separate labia mesh, no inner cavity "
                "mesh); spread keys define the regions",
    },
}

if OUT_PATH:
    bpy.ops.wm.save_as_mainfile(filepath=OUT_PATH)
    note("saved built blend: %s" % OUT_PATH)
    report["out_blend"] = OUT_PATH

# Optional second pass: run this same script on a copy of the ORIGINAL
# blend. It degrades gracefully there (no v7 action -> the live-motion
# check reads ~0, the bake is skipped, keys+drivers+presets still land).
report["orig_copy_note"] = ("run again on an original copy for keys+drivers+"
                            "presets; Wiggle bake is v7-only")

with open(os.path.join(W, "build_pond_pelvic_v10_report.json"), "w") as f:
    json.dump(report, f, indent=2)
print("BUILD_DONE", json.dumps({
    "rest_gate": gate, "v7_untouched": report["v7_action_after_build"]["untouched"],
    "live_sim": live_sim_works, "out": OUT_PATH}))
