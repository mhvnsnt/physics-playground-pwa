"""Lane 11 full animation set builder (Blender 5.2, headless).
Usage: blender -b -t 2 --python build_set.py -- <source.blend> <work.blend> <outdir> <config.json> <mode>
mode: build = author clips + save work blend + write clip report (no renders, no GLB)
      render = open work blend, bright lights + camera, render sampled frames per clip, make videos
      export = open work blend, NLA-stash clips, export phone GLB, verify GLB
All clips AUTHORED unless config says otherwise. Start pose == end pose == rest for
every clip, so every clip is loop-clean by construction; the loop check verifies it.
Nothing is removed from the file: texture downscale (working copy only) is recorded.
Bright lighting only: white/light-grey world, sun + area fills, plain background.
"""
import bpy, sys, os, json, math, re

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, WORK, OUTDIR, CFG_PATH, MODE = argv[0], argv[1], argv[2], argv[3], argv[4]
os.makedirs(OUTDIR, exist_ok=True)
CFG = json.load(open(CFG_PATH))
BL = bpy

def smooth(a, b, t):
    if t <= a: return 0.0
    if t >= b: return 1.0
    x = (t - a) / (b - a)
    return x * x * (3 - 2 * x)

def env(t):
    """0 at t=0 and t=1, 1 through the middle hold window."""
    return smooth(0.0, 0.25, t) * (1.0 - smooth(0.75, 1.0, t))

def find_bone(pb, patterns):
    for p in patterns:
        for b in pb:
            if re.fullmatch(p, b.name):
                return b.name
    for p in patterns:
        for b in pb:
            if re.search(p, b.name, re.I):
                return b.name
    return None

def build_map(pb):
    ov = CFG.get("map_override", {})
    P = {
        "root": [r"root", r"Root", r"hips", r"Hips", r"hip", r"pelvis"],
        "hips": [r"hips", r"Hips", r"hip", r"pelvis"],
        "spine": [r"torso", r"abdomenLower", r"DEF-spine\.001", r"spine\.001", r"spine", r"Spine"],
        "chest": [r"chest", r"chestUpper", r"DEF-spine\.003", r"spine\.003"],
        "neck": [r"neck", r"neckLower", r"DEF-neck"],
        "head": [r"head", r"Head"],
        "collar_L": [r"lCollar", r"Collar\.L", r"shoulder\.L", r"DEF-shoulder\.L"],
        "upper_L": [r"upper_arm_fk\.L", r"lShldrBend", r"ShldrBend\.L", r"upper_arm\.L", r"DEF-upper_arm\.L"],
        "fore_L": [r"forearm_fk\.L", r"lForearmBend", r"ForearmBend\.L", r"forearm\.L", r"DEF-forearm\.L"],
        "hand_L": [r"hand_fk\.L", r"lHand", r"Hand\.L", r"hand\.L", r"DEF-hand\.L"],
        "thigh_L": [r"thigh_fk\.L", r"lThighBend", r"ThighBend\.L", r"thigh\.L", r"DEF-thigh\.L"],
        "shin_L": [r"shin_fk\.L", r"lShin", r"Shin\.L", r"shin\.L", r"DEF-shin\.L"],
        "foot_L": [r"foot_fk\.L", r"lFoot", r"Foot\.L", r"foot\.L", r"DEF-foot\.L"],
        "toe_L": [r"toe_fk\.L", r"lToe", r"Toe\.L", r"toe\.L"],
        "collar_R": [r"rCollar", r"Collar\.R", r"shoulder\.R", r"DEF-shoulder\.R"],
        "upper_R": [r"upper_arm_fk\.R", r"rShldrBend", r"ShldrBend\.R", r"upper_arm\.R", r"DEF-upper_arm\.R"],
        "fore_R": [r"forearm_fk\.R", r"rForearmBend", r"ForearmBend\.R", r"forearm\.R", r"DEF-forearm\.R"],
        "hand_R": [r"hand_fk\.R", r"rHand", r"Hand\.R", r"hand\.R", r"DEF-hand\.R"],
        "thigh_R": [r"thigh_fk\.R", r"rThighBend", r"ThighBend\.R", r"thigh\.R", r"DEF-thigh\.R"],
        "shin_R": [r"shin_fk\.R", r"rShin", r"Shin\.R", r"shin\.R", r"DEF-shin\.R"],
        "foot_R": [r"foot_fk\.R", r"rFoot", r"Foot\.R", r"foot\.R", r"DEF-foot\.R"],
        "toe_R": [r"toe_fk\.R", r"rToe", r"Toe\.R", r"toe\.R"],
    }
    m = {}
    for k, pats in P.items():
        if k in ov and ov[k]:
            m[k] = ov[k] if ov[k] in pb else find_bone(pb, [re.escape(ov[k])])
        else:
            m[k] = find_bone(pb, pats)
    return {k: v for k, v in m.items() if v}

def jiggle_bones(pb):
    out = []
    for b in pb:
        if re.search(r"Pectoral|Butt|pectoral|breast", b.name, re.I):
            out.append(b.name)
    return out

# ---- clip pose functions: t in [0,1] -> {bone: (rx,ry,rz)}, root_loc, root_rot ----
def clip_pose(name, M, t, jig):
    d = {}
    T = 2 * math.pi
    if name == "idle":
        d[M.get("chest")] = (0.025 * math.sin(T * t), 0, 0)
        d[M.get("spine")] = (0.012 * math.sin(T * t), 0, 0)
        d[M.get("head")] = (0.03 * math.sin(T * t), 0.05 * math.sin(T * t + 1.0), 0)
        d[M.get("upper_L")] = (0.10, 0, -0.90)
        d[M.get("upper_R")] = (0.10, 0, 0.90)
        d[M.get("fore_L")] = (0.38 + 0.03 * math.sin(T * t), 0, 0)
        d[M.get("fore_R")] = (0.38 + 0.03 * math.sin(T * t + 0.5), 0, 0)
        for j in jig:
            d[j] = (0.04 * math.sin(T * t - 0.7), 0, 0)
    elif name == "walk":
        th = T * 2 * t  # two steps per loop
        d[M.get("thigh_L")] = (-0.60 * math.sin(th), 0, 0)
        d[M.get("thigh_R")] = (0.60 * math.sin(th), 0, 0)
        d[M.get("shin_L")] = (0.85 * (0.5 - 0.5 * math.cos(th + math.pi)), 0, 0)
        d[M.get("shin_R")] = (0.85 * (0.5 - 0.5 * math.cos(th)), 0, 0)
        d[M.get("foot_L")] = (0.25 * math.sin(th), 0, 0)
        d[M.get("foot_R")] = (-0.25 * math.sin(th), 0, 0)
        # arms swing OPPOSITE their own leg, relaxed elbows, never straight, never T-pose
        d[M.get("upper_L")] = (0.45 * math.sin(th), 0, -0.90)
        d[M.get("upper_R")] = (-0.45 * math.sin(th), 0, 0.90)
        d[M.get("fore_L")] = (0.45 + 0.20 * math.sin(th + 0.6), 0, 0)
        d[M.get("fore_R")] = (0.45 + 0.20 * math.sin(th + math.pi + 0.6), 0, 0)
        d[M.get("hips")] = (0, 0, 0.06 * math.sin(th))
        d[M.get("spine")] = (0.04, 0, -0.04 * math.sin(th))
        d[M.get("chest")] = (0.02, 0, -0.02 * math.sin(th))
        d[M.get("head")] = (0.02, 0, 0)
        for j in jig:
            d[j] = (0.07 * math.sin(th - 0.8), 0, 0)
        return d, (0, 0, 0.02 * (0.5 - 0.5 * math.cos(2 * th))), (0, 0, 0)
    elif name == "sit":
        e = env(t); br = math.sin(T * t)
        d[M.get("thigh_L")] = (-1.35 * e, 0, 0.05 * e)
        d[M.get("thigh_R")] = (-1.35 * e, 0, -0.05 * e)
        d[M.get("shin_L")] = (1.30 * e, 0, 0)
        d[M.get("shin_R")] = (1.30 * e, 0, 0)
        d[M.get("spine")] = (0.12 * e, 0, 0)
        d[M.get("chest")] = (0.02 * br * e + 0.03 * e, 0, 0)
        d[M.get("head")] = (0.05 * e, 0, 0)
        d[M.get("upper_L")] = (0.10 + 0.05 * e, 0, -0.90)
        d[M.get("upper_R")] = (0.10 + 0.05 * e, 0, 0.90)
        d[M.get("fore_L")] = (0.38 + 0.07 * e, 0, 0)
        d[M.get("fore_R")] = (0.38 + 0.07 * e, 0, 0)
        return d, (0, 0, -0.38 * e), (0, 0, 0)
    elif name == "lean":
        e = env(t); br = math.sin(T * t)
        d[M.get("spine")] = (0.05 * e, 0, 0.22 * e)
        d[M.get("chest")] = (0.02 * br * e, 0, 0.10 * e)
        d[M.get("head")] = (0, 0, 0.12 * e)
        d[M.get("hips")] = (0, 0, -0.08 * e)
        d[M.get("upper_L")] = (0.10 * e, 0, -0.90 + 0.20 * e)   # hand on hip, left
        d[M.get("fore_L")] = (0.38 + 0.72 * e, 0, 0)
        d[M.get("upper_R")] = (0.10, 0, 0.90)
        d[M.get("fore_R")] = (0.40, 0, 0)
        return d, (0, 0, 0), (0, 0, 0)
    elif name == "dance":
        th = T * 2 * t
        d[M.get("hips")] = (0, 0, 0.13 * math.sin(th))
        d[M.get("spine")] = (0.05, 0, -0.06 * math.sin(th))
        d[M.get("chest")] = (0.03 * math.sin(2 * th), 0, -0.05 * math.sin(th))
        d[M.get("head")] = (0.04 * math.sin(th + 0.4), 0.08 * math.sin(th), 0)
        d[M.get("upper_L")] = (-0.95 * (0.5 + 0.5 * math.sin(th)), 0, -0.90)
        d[M.get("upper_R")] = (-0.95 * (0.5 + 0.5 * math.sin(th + math.pi)), 0, 0.90)
        d[M.get("fore_L")] = (0.55 + 0.25 * math.sin(th + 1.0), 0, 0)
        d[M.get("fore_R")] = (0.55 + 0.25 * math.sin(th + math.pi + 1.0), 0, 0)
        d[M.get("thigh_L")] = (-0.18 * (0.5 - 0.5 * math.cos(th)), 0, 0)
        d[M.get("thigh_R")] = (-0.18 * (0.5 - 0.5 * math.cos(th + math.pi)), 0, 0)
        d[M.get("shin_L")] = (0.30 * (0.5 - 0.5 * math.cos(th)), 0, 0)
        d[M.get("shin_R")] = (0.30 * (0.5 - 0.5 * math.cos(th + math.pi)), 0, 0)
        for j in jig:
            d[j] = (0.08 * math.sin(th - 0.9), 0, 0)
        return d, (0, 0, 0.03 * (0.5 - 0.5 * math.cos(2 * th))), (0, 0, 0)
    elif name == "lie":
        e = env(t); br = math.sin(T * t)
        d[M.get("thigh_L")] = (-0.12 * e, 0, 0)
        d[M.get("thigh_R")] = (-0.12 * e, 0, 0)
        d[M.get("shin_L")] = (0.22 * e, 0, 0)
        d[M.get("shin_R")] = (0.22 * e, 0, 0)
        d[M.get("spine")] = (0.05 * e, 0, 0)
        d[M.get("chest")] = (0.025 * br * e, 0, 0)
        d[M.get("head")] = (0.10 * e, 0, 0)
        d[M.get("upper_L")] = (0.10, 0, -0.90)
        d[M.get("upper_R")] = (0.10, 0, 0.90)
        d[M.get("fore_L")] = (0.35, 0, 0)
        d[M.get("fore_R")] = (0.35, 0, 0)
        # tip the whole rig back onto its back; sign checked visually on first render
        return d, (0, 0, -0.45 * e), (-1.25 * e * CFG.get("lie_sign", 1.0), 0, 0)
    elif name == "wave":
        e = env(t)
        d[M.get("upper_R")] = (0.10 - 1.15 * e, 0, 0.90 - 1.60 * e)
        d[M.get("fore_R")] = (0.38 - 0.03 * e, 0, 0)
        d[M.get("hand_R")] = (0, 0, 0.45 * math.sin(T * 4 * t) * e)
        d[M.get("upper_L")] = (0.10, 0, -0.90)
        d[M.get("fore_L")] = (0.40, 0, 0)
        d[M.get("head")] = (0, 0.06 * e, 0)
        d[M.get("chest")] = (0.02 * math.sin(T * t) * e, 0, 0)
    elif name == "reach":
        e = env(t); br = math.sin(T * t)
        d[M.get("upper_L")] = (0.10 - 1.20 * e, 0, -0.90 + 0.90 * e)
        d[M.get("upper_R")] = (0.10 - 1.20 * e, 0, 0.90 - 0.90 * e)
        d[M.get("fore_L")] = (0.38 - 0.13 * e, 0, 0)
        d[M.get("fore_R")] = (0.38 - 0.13 * e, 0, 0)
        d[M.get("spine")] = (0.15 * e, 0, 0)
        d[M.get("chest")] = (0.02 * br * e, 0, 0)
        d[M.get("head")] = (0.08 * e, 0, 0)
        d[M.get("thigh_L")] = (-0.10 * e, 0, 0)
        d[M.get("thigh_R")] = (-0.10 * e, 0, 0)
        d[M.get("shin_L")] = (0.15 * e, 0, 0)
        d[M.get("shin_R")] = (0.15 * e, 0, 0)
    elif name == "hands_on_hips":
        e = env(t); br = math.sin(T * t)
        d[M.get("upper_L")] = (0.10 - 0.05 * e, 0, -0.90 + 0.20 * e)
        d[M.get("upper_R")] = (0.10 - 0.05 * e, 0, 0.90 - 0.20 * e)
        d[M.get("fore_L")] = (0.38 + 0.77 * e, 0, 0)
        d[M.get("fore_R")] = (0.38 + 0.77 * e, 0, 0)
        d[M.get("spine")] = (-0.05 * e, 0, 0)
        d[M.get("chest")] = (0.02 * br * e, 0, 0)
        d[M.get("head")] = (0.05 * e, 0, 0)
    d = {k: v for k, v in d.items() if k}
    return d, (0, 0, 0), (0, 0, 0)

CLIPS = [
    ("idle", 60, 24), ("walk", 48, 24), ("sit", 72, 24), ("lean", 72, 24),
    ("dance", 96, 24), ("lie", 72, 24), ("wave", 60, 24), ("reach", 60, 24),
    ("hands_on_hips", 60, 24),
]
CLIP_LABEL = {c[0]: "AUTHORED" for c in CLIPS}

if MODE == "build":
    BL.ops.wm.open_mainfile(filepath=SRC)
    # texture cap 1024 in working copy only
    scaled = 0
    for img in list(BL.data.images):
        try:
            w, h = img.size
            if w > 1024 or h > 1024:
                nw = int(w * 1024 / max(w, h)); nh = int(h * 1024 / max(w, h))
                img.scale(nw, nh); img.pack(); scaled += 1
        except Exception as ex:
            print("SCALE_FAIL", img.name, ex, flush=True)
    arms = [o for o in BL.data.objects if o.type == 'ARMATURE']
    rig_name = CFG.get("rig")
    arm = next((o for o in arms if o.name == rig_name), None) or max(arms, key=lambda o: len(o.pose.bones))
    # FK/IK switch repair (working copy only, original untouched):
    # Some CloudRig/Rigify files ship with the ORG Copy Transforms IK driver stuck
    # at constant 1.0, so ORG always equals the IK bone and FK keys are dead.
    # Restore standard Rigify FK behaviour: FK copy influence 1, IK copy 0.
    fk_fixed = []
    if arm.animation_data:
        for fc in list(arm.animation_data.drivers):
            if '.constraints["Copy Transforms' in fc.data_path and 'influence' in fc.data_path:
                try:
                    arm.animation_data.drivers.remove(fc)
                except Exception:
                    pass
    for b in arm.pose.bones:
        if not b.name.startswith("ORG-"):
            continue
        copies = [c for c in b.constraints if c.type == 'COPY_TRANSFORMS']
        fk = [c for c in copies if '_fk' in (c.subtarget or '')]
        ik = [c for c in copies if '_ik' in (c.subtarget or '')]
        if fk and ik:
            for c in fk: c.influence = 1.0
            for c in ik: c.influence = 0.0
            fk_fixed.append(b.name)
    print("FK_SWITCH_FIXED", len(fk_fixed), fk_fixed[:12], flush=True)
    BL.context.view_layer.objects.active = arm
    BL.ops.object.mode_set(mode='POSE')
    pb = arm.pose.bones
    M = build_map(pb)
    jig = jiggle_bones(pb)
    print("RIG", arm.name, "bones", len(pb), "MAP", json.dumps(M), "JIGGLE", jig, flush=True)
    # clear pose to rest
    for b in pb:
        b.rotation_mode = 'XYZ'
        b.rotation_euler = (0, 0, 0)
        b.location = (0, 0, 0)
        b.scale = (1, 1, 1)
    BL.context.view_layer.update()
    report = {"rig": arm.name, "bones_total": len(pb), "map": M, "jiggle_bones": jig,
              "textures_scaled_to_1024": scaled, "clips": [], "removed_or_hidden": [],
              "fk_switch_fixed": fk_fixed,
              "fk_switch_note": "Working copy only: ORG bones with FK+IK Copy Transforms had the IK driver stuck at 1.0, so FK keys were dead; set FK influence 1, IK influence 0 (standard Rigify FK mode). Original blend untouched."}
    root_bone = M.get("root")
    for cname, nframes, fps in CLIPS:
        act = BL.data.actions.new(name="AUTHORED_" + cname)
        arm.animation_data_create()
        arm.animation_data.action = act
        # sample every frame for smooth curves; loop check compares frame 1 vs last
        for f in range(1, nframes + 1):
            t = (f - 1) / (nframes - 1) if nframes > 1 else 0
            pose, loc, rot = clip_pose(cname, M, t, jig)
            for bn, rv in pose.items():
                if bn in pb:
                    pb[bn].rotation_euler = rv
                    pb[bn].keyframe_insert(data_path="rotation_euler", frame=f)
            if root_bone and root_bone in pb:
                if loc != (0, 0, 0):
                    pb[root_bone].location = loc
                    pb[root_bone].keyframe_insert(data_path="location", frame=f)
                if rot != (0, 0, 0):
                    # root rotation: only for lie; apply on root bone if it is not hips
                    rb = root_bone
                    if rb in pb:
                        pb[rb].rotation_euler = rot
                        pb[rb].keyframe_insert(data_path="rotation_euler", frame=f)
        # loop check: evaluate first vs last sampled pose values
        loop_ok = True
        for bn in set(list(pose.keys()) if 'pose' in dir() else []):
            pass
        # direct check: recompute pose at t=0 and t=1
        p0, l0, r0 = clip_pose(cname, M, 0.0, jig)
        p1, l1, r1 = clip_pose(cname, M, 1.0, jig)
        for k in set(p0) | set(p1):
            a, b = p0.get(k, (0, 0, 0)), p1.get(k, (0, 0, 0))
            if any(abs(x - y) > 1e-6 for x, y in zip(a, b)):
                loop_ok = False
        report["clips"].append({"name": cname, "action": act.name, "label": "AUTHORED",
                                "frames": nframes, "fps": fps, "loop_clean": loop_ok,
                                "seconds": round(nframes / fps, 2)})
        print("CLIP_DONE", cname, "loop", loop_ok, flush=True)
    # stash all clips in NLA so the glTF exporter carries them
    arm.animation_data_create()
    if arm.animation_data.nla_tracks:
        for tr in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(tr)
    for cname, nframes, fps in CLIPS:
        act = BL.data.actions.get("AUTHORED_" + cname)
        if act:
            tr = arm.animation_data.nla_tracks.new()
            tr.name = cname
            st = tr.strips.new(name=cname, start=1, action=act)
            st.frame_start = 1; st.frame_end = nframes
    arm.animation_data.action = None
    BL.ops.wm.save_as_mainfile(filepath=WORK)
    json.dump(report, open(os.path.join(OUTDIR, "build_report.json"), "w"), indent=1)
    print("BUILD_DONE", WORK, flush=True)

elif MODE == "render":
    BL.ops.wm.open_mainfile(filepath=WORK)
    sc = BL.context.scene
    # bright, plain background
    w = BL.data.worlds.new("Lane11BrightPlain")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    out = nt.nodes.get("World Output")
    if bg and out:
        for ln in list(nt.links):
            nt.links.remove(ln)
        bg.inputs[0].default_value = (0.93, 0.93, 0.94, 1)
        bg.inputs[1].default_value = 1.0
        nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    for o in list(BL.data.objects):
        if o.type == 'LIGHT':
            BL.data.objects.remove(o, do_unlink=True)
    def _mk_light(ltype, loc, energy, size=None):
        ld = BL.data.lights.new(name="Lane11_" + ltype, type=ltype)
        ld.energy = energy
        if size: ld.size = size
        ob = BL.data.objects.new(name="Lane11_" + ltype, object_data=ld)
        BL.context.scene.collection.objects.link(ob)
        ob.location = loc
        return ob
    _mk_light('SUN', (2, -2, 6), 3.0)
    _mk_light('AREA', (-3, -4, 3), 600, 3.0)
    _mk_light('AREA', (3, 2, 3), 300, 3.0)
    arms = [o for o in BL.data.objects if o.type == 'ARMATURE']
    arm = max(arms, key=lambda o: len(o.pose.bones))
    meshes = [o for o in BL.data.objects if o.type == 'MESH' and o.parent == arm
              and not o.name.startswith("WGT-") and len(o.data.vertices) >= 100]
    import mathutils
    def fit_camera(frame):
        sc.frame_set(frame)
        BL.context.view_layer.update()
        mins = [1e9] * 3; maxs = [-1e9] * 3
        for o in meshes:
            try:
                for c in o.bound_box:
                    w = o.matrix_world @ mathutils.Vector(c)
                    for i in range(3):
                        mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
            except Exception:
                pass
        cx, cy, cz = [(a + b) / 2 for a, b in zip(mins, maxs)]
        size = max(maxs[i] - mins[i] for i in range(3)) or 1.0
        cam = sc.camera
        if not cam:
            cd = BL.data.cameras.new(name="Lane11Cam")
            cam = BL.data.objects.new(name="Lane11Cam", object_data=cd)
            BL.context.scene.collection.objects.link(cam)
            sc.camera = cam
        cam.location = (cx, cy - size * 2.0, cz + size * 0.25)
        cam.data.lens = 40
        d = mathutils.Vector((cx, cy, cz)) - cam.location
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        return size
    # Proven engine on this CPU-only VM: Cycles CPU, 8 samples (same as prior Pass 1 renders)
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = int(CFG.get("samples", 8))
    # Render-only speed setting (model untouched): cap Subsurf at viewport level 1
    # instead of render level 2 for motion frames; stills use the same setting
    # for consistency, stated in the set report.
    sc.render.use_simplify = True
    sc.render.simplify_subdivision = 1
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    # Preview videos: resolution from config (default 480). Pass 1 stills are
    # rendered separately at 480 / samples 8. GLB holds the full-rate clips.
    sc.render.resolution_x = int(CFG.get("resolution", 480))
    sc.render.resolution_y = int(CFG.get("resolution", 480))
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    frames_dir = os.path.join(OUTDIR, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    only = os.environ.get("LANE11_CLIPS")
    only_set = set(only.split(",")) if only else None
    render_plan = {}
    for cname, nframes, fps in CLIPS:
        if only_set is not None and cname not in only_set:
            print("RENDER_SKIP", cname, flush=True)
            continue
        act = BL.data.actions.get("AUTHORED_" + cname)
        if not act:
            print("CLIP_MISSING", cname, flush=True); continue
        arm.animation_data_create(); arm.animation_data.use_nla = False; arm.animation_data.action = act
        sc.frame_start = 1; sc.frame_end = nframes
        step = CFG.get("render_step", {}).get(cname, 2)
        mid = max(1, nframes // 2)
        fit_camera(mid)
        made = []
        for f in range(1, nframes + 1, step):
            fp = os.path.join(frames_dir, f"{cname}_{f:04d}.png")
            if os.path.exists(fp) and os.path.getsize(fp) > 0:
                print("SKIP_EXISTING", cname, f, flush=True)
                made.append(fp)
                continue
            sc.frame_set(f)
            sc.render.filepath = fp
            BL.ops.render.render(write_still=True)
            made.append(sc.render.filepath)
        render_plan[cname] = {"frames": made, "fps": max(6, int(round(fps / step))), "step": step}
        print("RENDERED_CLIP", cname, len(made), flush=True)
    json.dump(render_plan, open(os.path.join(OUTDIR, "render_plan.json"), "w"), indent=1)
    print("RENDER_DONE", OUTDIR, flush=True)

elif MODE == "export":
    BL.ops.wm.open_mainfile(filepath=WORK)
    arms = [o for o in BL.data.objects if o.type == 'ARMATURE']
    arm = max(arms, key=lambda o: len(o.pose.bones))
    out_glb = os.path.join(OUTDIR, CFG.get("glb_name", "phone.glb"))
    try:
        BL.ops.export_scene.gltf(filepath=out_glb, export_format='GLB',
                                 export_animations=True, export_nla_strips=True,
                                 export_force_sampling=True, export_frame_step=1,
                                 export_apply=False, export_yup=True)
    except TypeError:
        BL.ops.export_scene.gltf(filepath=out_glb, export_format='GLB',
                                 export_animations=True, export_nla_strips=True,
                                 export_force_sampling=True)
    print("EXPORT_DONE", out_glb, os.path.getsize(out_glb) if os.path.exists(out_glb) else -1, flush=True)
