#!/usr/bin/env python3
"""Diagnostic for the pelvic follow-up (sculpted close key + jiggle).
READ-ONLY: opens the pelvic-closed blend, prints measurements, saves nothing.
Usage inside Blender:
  blender -b <pelvic-closed.blend> --python diag_pelvic_followup.py
"""
import bpy, json, math, statistics as st
from mathutils import Vector

W = "/home/hatch/workspace/pond-boots-work/labia-realism/build"
MM = 1000.0
probe = json.load(open(W + "/probe_pond_pelvis.json"))
op = probe["original_probe"]
tsuyu_probe = op["meshes"]["tsuyu"]

arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
tsuyu = bpy.data.objects.get("tsuyu")
suit = bpy.data.objects.get("suit")
print("DIAG: arm=%s tsuyu verts=%d suit=%s" % (arm.name, len(tsuyu.data.vertices),
      ("found %d" % len(suit.data.vertices)) if suit else "missing"))
print("DIAG: shape keys on tsuyu:", list(tsuyu.data.shape_keys.key_blocks.keys()))
print("DIAG: shape keys on suit:", list(suit.data.shape_keys.key_blocks.keys()) if suit and suit.data.shape_keys else None)
pb = arm.pose.bones.get("properties")
print("DIAG: properties props:", {k: pb[k] for k in pb.keys()} if pb else None)
print("DIAG: actions:", [a.name for a in bpy.data.actions])
print("DIAG: arm active action:", arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None)
print("DIAG: NLA tracks:", [(t.name, [(s.name, s.action.name if s.action else None) for s in t.strips]) for t in arm.animation_data.nla_tracks] if arm.animation_data else None)
for bname in ("WIG_Labium_L_01", "WIG_Labium_L_02", "WIG_Perianal_L_01", "WIG_Perianal_L_02"):
    b = arm.pose.bones.get(bname)
    if b:
        print("DIAG: bone %s rot_mode=%s parent=%s" % (bname, b.rotation_mode, b.parent.name if b.parent else None))
wa = bpy.data.actions.get("WiggleAction_PondPelvic")
if wa:
    try:
        slot = list(wa.slots)[0]
        fcs = wa.layers[0].strips[0].channelbag(slot).fcurves
        print("DIAG: WiggleAction fcurves=%d" % len(fcs))
        for fc in fcs:
            print("DIAG:   fc %s [%d keys] range %.1f..%.1f" % (fc.data_path, len(fc.keyframe_points), fc.keyframe_points[0].co.x, fc.keyframe_points[-1].co.x))
    except Exception as e:
        print("DIAG: WiggleAction fc count failed:", e)

# ---- spread delta component analysis (from probe JSON) ----
labia_idx = [v["i"] for v in tsuyu_probe["PussySpread_deltas"]["verts"]]
labia_delta = {v["i"]: Vector(v["delta"]) for v in tsuyu_probe["PussySpread_deltas"]["verts"]}
anus_idx = [v["i"] for v in tsuyu_probe["AnusSpread_deltas"]["verts"]]
anus_delta = {v["i"]: Vector(v["delta"]) for v in tsuyu_probe["AnusSpread_deltas"]["verts"]}
basis = [Vector(tsuyu.data.shape_keys.key_blocks[0].data[i].co) for i in range(len(tsuyu.data.vertices))]

def delta_stats(name, idx, delta):
    comps = {"x": [], "y": [], "z": [], "len": []}
    for i in idx:
        d = delta[i]
        comps["x"].append(abs(d.x)); comps["y"].append(abs(d.y)); comps["z"].append(abs(d.z)); comps["len"].append(d.length)
    print("DIAG: %s deltas n=%d | |dx| med=%.4f p90=%.4f | |dy| med=%.4f p90=%.4f | |dz| med=%.4f p90=%.4f | len med=%.4f p90=%.4f (m)"
          % (name, len(idx), st.median(comps["x"]), sorted(comps["x"])[int(0.9*len(idx))],
             st.median(comps["y"]), sorted(comps["y"])[int(0.9*len(idx))],
             st.median(comps["z"]), sorted(comps["z"])[int(0.9*len(idx))],
             st.median(comps["len"]), sorted(comps["len"])[int(0.9*len(idx))]))
    # sign agreement: does delta.x point away from the midline (outward)?
    agree = sum(1 for i in idx if (delta[i].x >= 0) == (basis[i].x >= 0))
    print("DIAG: %s delta.x outward-sign agreement: %d/%d" % (name, agree, len(idx)))
delta_stats("labia", labia_idx, labia_delta)
delta_stats("anus", anus_idx, anus_delta)

# ---- basis gap profile: nearest-neighbour L->R, with direction ----
def gap_profile(name, idx):
    left = [i for i in idx if basis[i].x < 0]
    right = [i for i in idx if basis[i].x >= 0]
    maxx = max((abs(basis[i].x) for i in idx), default=0.0) or 1.0
    bandL = [i for i in left if abs(basis[i].x) < 0.4 * maxx]
    bandR = [i for i in right if abs(basis[i].x) < 0.4 * maxx]
    ds, dxs, dys, dzs = [], [], [], []
    for i in bandL:
        best = None
        for j in bandR:
            v = basis[j] - basis[i]
            l = v.length
            if best is None or l < best[0]:
                best = (l, v)
        ds.append(best[0] * MM); dxs.append(abs(best[1].x) * MM); dys.append(abs(best[1].y) * MM); dzs.append(abs(best[1].z) * MM)
    ds.sort()
    print("DIAG: %s BASIS midband gap: n=%d median=%.3f p90=%.3f min=%.3f mm | |dx| med=%.3f |dy| med=%.3f |dz| med=%.3f mm"
          % (name, len(ds), st.median(ds), ds[int(0.9*len(ds))], ds[0],
             st.median(dxs), st.median(dys), st.median(dzs)))
    print("DIAG: %s basis |x| range midband: L max=%.4f R max=%.4f (m); maxx=%.4f" % (
        name, max(abs(basis[i].x) for i in bandL), max(abs(basis[i].x) for i in bandR), maxx))
gap_profile("labia", labia_idx)
gap_profile("anus", anus_idx)

# ---- current close keys: value + data check ----
for nm in ("LabiaClose", "AnusShut", "LabiaMajoraBulge", "PussyOpen", "AnusGape"):
    kb = tsuyu.data.shape_keys.key_blocks.get(nm)
    if kb:
        print("DIAG: key %s value=%.3f" % (nm, kb.value))

# ---- thrust period from Root location Z (v7 action) ----
scene = bpy.context.scene
root = arm.pose.bones.get("Root")
if root:
    zs = []
    for fr in range(1868, 2104):
        scene.frame_set(fr)
        bpy.context.view_layer.update()
        zs.append((fr, root.location.z))
    peaks = [zs[i][0] for i in range(1, len(zs)-1) if zs[i][1] > zs[i-1][1] and zs[i][1] >= zs[i+1][1]]
    print("DIAG: Root loc Z peaks in W1:", peaks)
    if len(peaks) >= 2:
        diffs = [peaks[i+1]-peaks[i] for i in range(len(peaks)-1)]
        print("DIAG: thrust period frames: %s mean=%.1f" % (diffs, sum(diffs)/len(diffs)))
    print("DIAG: Root loc Z range: %.4f..%.4f" % (min(z for _, z in zs), max(z for _, z in zs)))
print("DIAG_DONE")
