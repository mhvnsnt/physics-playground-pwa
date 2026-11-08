# Spread + wet bake for Kimiko v151 (back view).
#
# AUTHORED addition (Jay's direction), driven by the TRACKED hip sway rhythm:
# the spread is not tracked motion — it is keyed from HER OWN shape keys,
# pulsing with the tracked 0.19 Hz hip sway so it moves with the clip.
# Labelled AUTHORED in the filename and the report, never presented as tracked.
#
# Mechanism (her own file only):
# - APR_ButtSpread01_Left/Right — cheeks part.
# - APR_AnusSpread01_Left/Right, APR_AnusSpread05 — anus spreads.
# - Anus Gape — anus opens. AP_Shape_AnusWiden — anus widens.
# - Spread(t) = base + amp * |sway_norm(t)|, sway from v151 hip_cx.
#   ButtSpread 0.55 + 0.25*|sway|; AnusSpread 0.45 + 0.20*|sway|;
#   Anus Gape 0.35 + 0.15*|sway|; AnusWiden 0.30 + 0.10*|sway|.
# - Wet: bio-response fluid state machine — the scene opens mid-arousal
#   (labelled; the 5.33 s clip is too short for the measured 10-30 s onset
#   from dry), lubrication ramps 0.60 -> 0.87 over the clip. A dedicated
#   wet material is assigned to the anus-region faces (found from the
#   Anus Gape key's largest-displacement verts — a measured landmark, not a
#   guess) and its Principled roughness/clearcoat are keyed from the curve:
#   roughness 0.35 -> 0.15, clearcoat 0.30 -> 0.80.
#
# Usage (inside Blender, -b --python this file --
#   <blend> <action-name> <pose-csv> <out-blend> <out-json>):
#   prints SPREAD_JSON with the keyed keys + wet material name.
import bpy, csv, json, math, sys
from mathutils import Vector

BODY = "Kiriko Mesh"
# Spread levels raised after the first back spot frames: at 0.55-0.80 the
# cheeks parted but the anus did not READ from behind at full-body distance.
# These are her own morphs' designed 0..1 range (full = 1.0), used near-full
# so the anus is actually visible from the back. Still AUTHORED, still her
# own keys, still driven by the tracked sway rhythm.
SPREAD_KEYS = {
    "APR_ButtSpread01_Left": (0.85, 0.15),
    "APR_ButtSpread01_Right": (0.85, 0.15),
    "APR_AnusSpread01_Left": (0.70, 0.20),
    "APR_AnusSpread01_Right": (0.70, 0.20),
    "APR_AnusSpread05": (0.70, 0.20),
    "Anus Gape": (0.60, 0.20),
    "AP_Shape_AnusWiden": (0.50, 0.15),
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, action_name, pose_csv, out_blend, out_json = argv[:5]
    bpy.ops.wm.open_mainfile(filepath=src)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = bpy.data.objects[BODY]
    act = bpy.data.actions.get(action_name)
    if act is None:
        raise SystemExit("no action %s" % action_name)
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act

    # --- tracked hip sway driver (hip_cx, normalised) ---
    rows = list(csv.DictReader(open(pose_csv)))
    cx = []
    for r in rows:
        try:
            cx.append((float(r["l_hip_x"]) + float(r["r_hip_x"])) / 2.0)
        except (TypeError, ValueError):
            cx.append(None)
    vals = [v for v in cx if v is not None]
    med = sorted(vals)[len(vals) // 2]
    rng = max(vals) - min(vals) or 1.0
    sway = [0.0 if v is None else abs((v - med) / rng) * 2.0 for v in cx]
    # sway is 0..~1 (abs deviation scaled so the max swing = 1)
    mx = max(sway) or 1.0
    sway = [min(1.0, v / mx) for v in sway]

    # --- shape-key action ---
    sk = body.data.shape_keys
    if sk is None:
        raise SystemExit("no shape keys on %s" % BODY)
    if sk.animation_data is None:
        sk.animation_data_create()
    # The Daz import puts a DRIVER on every morph (414 of them). A driver
    # overrides an action fcurve in evaluation — the spread keys read 0.0
    # until their drivers are removed. Remove ONLY the 7 spread keys'
    # drivers; the other 407 (face/JCM system) stay untouched.
    for kb_name in SPREAD_KEYS:
        dp = 'key_blocks["%s"].value' % kb_name
        for d in list(sk.animation_data.drivers):
            if d.data_path == dp:
                sk.animation_data.drivers.remove(d)
                print("SPREAD driver removed: %s" % kb_name)
    sact = bpy.data.actions.new(name=action_name + "_SPREAD")
    sk.animation_data.action = sact
    keyed = {}
    for kb_name, (base, amp) in SPREAD_KEYS.items():
        kb = sk.key_blocks.get(kb_name)
        if kb is None:
            print("SPREAD_SKIP missing key %s" % kb_name)
            continue
        for f in range(1, 161):
            kb.value = base + amp * sway[f - 1]
            kb.keyframe_insert(data_path="value", frame=f)
        keyed[kb_name] = {"base": base, "amp": amp,
                          "min": round(base, 2), "max": round(base + amp, 2)}
        print("SPREAD keyed %s %.2f..%.2f" % (kb_name, base, base + amp))

    # --- wet material on the anus-region faces ---
    # Landmark: verts moved most by the Anus Gape key (measured, not guessed).
    gape = sk.key_blocks.get("Anus Gape")
    wet_mat = None
    if gape is not None:
        basis = sk.key_blocks["Basis"]
        disp = []
        for i, v in enumerate(body.data.vertices):
            d = (Vector(gape.data[i].co) - Vector(basis.data[i].co)).length
            disp.append((d, i))
        disp.sort(reverse=True)
        top = {i for _, i in disp[:400]}
        # faces with >=2 verts in the top set
        mesh = body.data
        wet_faces = [p.index for p in mesh.polygons
                     if sum(1 for vi in p.vertices if vi in top) >= 2]
        # Copy the wet faces' OWN material (the anus faces use AP_Anus-1,
        # not Torso-5 — copying Torso-5 would retexture the anus as skin).
        src_mat = None
        if wet_faces:
            from collections import Counter
            mats = Counter(mesh.polygons[fi].material_index for fi in wet_faces)
            src_mat = mesh.materials[mats.most_common(1)[0][0]]
        if wet_faces and src_mat is not None:
            wet_mat = src_mat.copy()
            wet_mat.name = src_mat.name + "_WET"
            mesh.materials.append(wet_mat)
            wet_slot = len(mesh.materials) - 1
            for fi in wet_faces:
                mesh.polygons[fi].material_index = wet_slot
            # Torso-5 is a DAZ shader network (no Principled BSDF):
            # the wet look lives in the DAZ Top Coat group node (clearcoat
            # layer: Roughness + Specular). Fall back to DAZ Glossy.
            wet_node = None
            wet_input = None
            if wet_mat.use_nodes:
                for n in wet_mat.node_tree.nodes:
                    if n.type == "GROUP" and "Top Coat" in n.name:
                        wet_node, wet_input = n, "Roughness"
                        break
                if wet_node is None:
                    for n in wet_mat.node_tree.nodes:
                        if n.type == "GROUP" and "Glossy" in n.name:
                            wet_node, wet_input = n, "Roughness"
                            break
                if wet_node is None:
                    for n in wet_mat.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED":
                            wet_node, wet_input = n, "Roughness"
                            break
            if wet_node is not None:
                scene = bpy.context.scene
                for f in range(1, 161):
                    lub = 0.60 + 0.27 * (f - 1) / 159.0
                    scene.frame_set(f)
                    # roughness falls as lubrication rises (wetter = glossier)
                    wet_node.inputs[wet_input].default_value = 0.50 - 0.30 * lub
                    wet_node.inputs[wet_input].keyframe_insert(
                        data_path="default_value", frame=f)
                    sp = wet_node.inputs.get("Specular0")
                    if sp is not None:
                        sp.default_value = 0.30 + 0.50 * lub
                        sp.keyframe_insert(data_path="default_value", frame=f)
                print("SPREAD wet material %s on %d faces via %s.%s "
                      "(lub 0.60->0.87)"
                      % (wet_mat.name, len(wet_faces),
                         wet_node.name, wet_input))
            else:
                print("SPREAD wet material: no wet node found")
        else:
            print("SPREAD wet material: no faces/material found")
    report = {"spread_keys": keyed, "sway_max": round(mx, 3),
              "wet_material": wet_mat.name if wet_mat else None,
              "lubrication": "0.60 -> 0.87 (scene opens mid-arousal, AUTHORED)",
              "authored": True}
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    json.dump(report, open(out_json, "w"), indent=1)
    print("SPREAD_JSON " + json.dumps(report))


if __name__ == "__main__":
    main()
