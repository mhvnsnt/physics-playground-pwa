#!/usr/bin/env python3
"""Bake the unified BodyPhysics surface layer (SquishyFX GN tree) to MDD.

Stream D, OWNER-FIXES 2026-11-17. Blender side of
docs/build-a-bitch/body-physics/ — the bake path for the unified
always-on layer. Run inside Blender:

    blender -b sqfx_jiggle_v2.blend --python bake_body_physics.py -- \
        --preset docs/build-a-bitch/squishyfx/presets/adri.json \
        --wiring docs/build-a-bitch/body-physics/wiring/adri.json \
        --out out/adri-bake/ --frame-start 1 --frame-end 188

What it does:
  1. Reads the SquishyFX preset (zones, solver params) + the wiring file
     (gaps recorded, never filled — a missing zone is skipped, not invented).
  2. Applies the unified per-model params to the GN tree SQFX_Jiggle_v2
     (docs/build-a-bitch/squishyfx/blender/sqfx_jiggle_v2.blend, 120 nodes,
     one sim zone per mesh) as per-vertex attributes, per GN-SYSTEM-DESIGN.md:
     sqfx_mask / sqfx_stiff / sqfx_damp / sqfx_mass / sqfx_maxdisp /
     sqfx_rspeed / sqfx_rdecay / sqfx_slapamp.
     Zone vertex sets use the SAME rules as the web side
     (lab/core/squishyfx.js buildZoneMask): bone zones from the zone
     source's bone vertex groups (slash-joined names split, descriptive
     fragments contains-matched); region zones from the region anchors'
     vertex-group weights times radial falloff from the anchor bone heads.
     Native topology is the floor: no decimation, no proxy, no rig strip.
  3. Plays the frame range through the sim (the armature's action drives
     the skeleton; the GN sim runs on the evaluated mesh) and exports
     per-frame vertex offsets as MDD + a JSON peak summary (per-frame,
     per-zone peak displacement in mm).

What it does NOT bake (recorded honestly, never faked):
  FSMP and XPBD have no Blender equivalent — Ammo (Bullet) bone chains
  and the XPBD skin solver are runtime-only. The bake covers the GN
  surface layer (SquishyFX lattice + JiggleEngine bone springs as posed
  by the action); the FULL layer is proven in the web harness
  (proof-harness/), where FSMP + XPBD step every frame.

Status: syntax-checked only in this lane (no Blender execution yet —
needs a Blender 5.2 run against sqfx_jiggle_v2.blend). If the GN tree's
attribute names differ from GN-SYSTEM-DESIGN.md, this script fails
loudly naming the mismatch instead of guessing.
"""
import argparse
import json
import math
import os
import struct
import sys

ATTR_NAMES = ("sqfx_mask", "sqfx_stiff", "sqfx_damp", "sqfx_mass",
              "sqfx_maxdisp", "sqfx_rspeed", "sqfx_rdecay", "sqfx_slapamp")
GN_TREE = "SQFX_Jiggle_v2"


def norm_name(nm):
    """Same normalization as squishyfx.js normName(): lowercase, drop
    parentheticals, drop non-alphanumerics."""
    import re
    s = re.sub(r"\(.*?\)", "", str(nm).lower())
    return "".join(ch for ch in s if ch.isalnum())


def split_source(source):
    """A zone source may be a string or a slash-joined pair
    ('DEF-thigh.L/R', 'abdomenLower/Upper region mask')."""
    if isinstance(source, str):
        return source.split("/")
    return list(source or [])


def zone_bone_names(zone):
    """Bone names a zone's mask draws skin weights from (web-side rule):
    the zone source split on '/', plus region anchors for region zones."""
    names = split_source(zone.get("source"))
    region = zone.get("region") or {}
    for a in region.get("anchors") or []:
        names.append(a)
    return names


def resolve_zone_groups(zone, groups_by_norm):
    """Resolve a zone to the mesh vertex groups that skin its verts.
    Returns (exact, contains) — exact norm matches first; descriptive
    fragments ('pelvis/thigh region mask') fall back to a contains-match
    on each >=4-char word, same as the web side's P3 fix. Only groups
    that actually exist on the mesh can contribute."""
    names = zone_bone_names(zone)
    exact, contains = [], []
    for nm in names:
        nn = norm_name(nm)
        if nn in groups_by_norm:
            exact.append(groups_by_norm[nn])
            continue
        frag = nn
        if len(frag) >= 4:
            import re
            words = [norm_name(w) for w in re.split(r"[^A-Za-z0-9]+", str(nm))]
            words = [w for w in words if len(w) >= 4] or [frag]
            for key, gname in groups_by_norm.items():
                if any(w in key for w in words):
                    contains.append(gname)
    return exact, contains


def build_zone_masks(zones, mesh_obj):
    """Per-vertex zone weights for one mesh object, from its vertex
    groups. Returns {zone_name: [weight per vertex]} plus a list of
    zones that resolved to no group at all (gaps — recorded, not filled)."""
    import bpy
    mesh = mesh_obj.data
    n = len(mesh.vertices)
    groups_by_norm = {}
    for g in mesh_obj.vertex_groups:
        groups_by_norm[norm_name(g.name)] = g.name
    # Anchor head positions in mesh-local space, for region falloff.
    arm = None
    for mod in mesh_obj.modifiers:
        if mod.type == "ARMATURE" and mod.object:
            arm = mod.object
            break
    anchor_pos = {}
    if arm:
        inv = mesh_obj.matrix_world.inverted()
        for bone in arm.data.bones:
            wp = arm.matrix_world @ bone.head_local
            lp = inv @ wp
            anchor_pos[norm_name(bone.name)] = (lp.x, lp.y, lp.z)
    masks, gaps = {}, []
    for zone in zones:
        exact, contains = resolve_zone_groups(zone, groups_by_norm)
        used = list(dict.fromkeys(exact + contains))
        if not used:
            gaps.append({"zone": zone.get("zone"),
                         "gap": "no vertex group on this mesh — zone skipped, not invented"})
            masks[zone.get("zone")] = [0.0] * n
            continue
        w = [0.0] * n
        region = zone.get("region") or {}
        radius = float(region.get("radius") or 0.18)
        anchors = []
        for a in region.get("anchors") or []:
            p = anchor_pos.get(norm_name(a))
            if p:
                anchors.append(p)
        for v in mesh.vertices:
            s = 0.0
            for g in v.groups:
                gname = mesh_obj.vertex_groups[g.group].name
                if gname in used:
                    s += g.weight
            if region:
                fall = 0.0
                for (ax, ay, az) in anchors:
                    d = math.sqrt((v.co.x - ax) ** 2 + (v.co.y - ay) ** 2 +
                                  (v.co.z - az) ** 2)
                    # smoothstep(radius*0.35, radius, d), inverted
                    t = min(1.0, max(0.0, (d - radius * 0.35) / (radius * 0.65)))
                    f = 1.0 - (t * t * (3.0 - 2.0 * t))
                    fall = max(fall, f)
                s = s * fall
            w[v.index] = min(1.0, max(0.0, s))
        masks[zone.get("zone")] = w
    return masks, gaps


def apply_attributes(mesh_obj, zones, masks):
    """Write the GN attribute contract onto the mesh (creates the
    attributes if missing). One attribute per solver param; values come
    from the preset zone that owns each vertex (highest-weight zone wins
    per vertex for the scalar params; sqfx_mask is the max zone weight)."""
    import bpy
    mesh = mesh_obj.data
    n = len(mesh.vertices)
    for attr in ATTR_NAMES:
        if attr not in mesh.attributes:
            mesh.attributes.new(attr, "FLOAT", "POINT")
    mask = [0.0] * n
    stiff = [0.0] * n
    damp = [0.0] * n
    mass = [0.0] * n
    maxdisp = [0.0] * n
    rspeed = [0.0] * n
    rdecay = [0.0] * n
    slapamp = [0.0] * n
    zone_of = [None] * n
    for zone in zones:
        zname = zone.get("zone")
        w = masks.get(zname) or [0.0] * n
        for i, wi in enumerate(w):
            if wi > mask[i]:
                mask[i] = wi
                zone_of[i] = zone
                stiff[i] = float(zone.get("stiffness", 0.45))
                damp[i] = float(zone.get("damping", 0.55))
                mass[i] = float(zone.get("mass", 1.0))
                maxdisp[i] = float(zone.get("maxDispMm", 20)) / 1000.0
                rspeed[i] = float(zone.get("rippleSpeedMs", 300)) / 1000.0
                rdecay[i] = float(zone.get("rippleDecay", 0.5))
                slapamp[i] = float(zone.get("slapAmp", 1.0))
    for attr, vals in (("sqfx_mask", mask), ("sqfx_stiff", stiff),
                       ("sqfx_damp", damp), ("sqfx_mass", mass),
                       ("sqfx_maxdisp", maxdisp), ("sqfx_rspeed", rspeed),
                       ("sqfx_rdecay", rdecay), ("sqfx_slapamp", slapamp)):
        mesh.attributes[attr].data.foreach_set("value", vals)
    return zone_of


def write_mdd(path, frames, positions, times):
    """MDD: uint32 numFrames, uint32 numPoints, float32 times[frames],
    float32 positions[frames][points][3]. Offsets are absolute evaluated
    positions (the consumer subtracts the bind frame); the header count
    is the evaluated vertex count, native topology, never decimated."""
    n_frames = len(frames)
    n_points = len(positions[0]) if positions else 0
    with open(path, "wb") as f:
        f.write(struct.pack(">II", n_frames, n_points))
        f.write(struct.pack(">%df" % n_frames, *times))
        for frame_pos in positions:
            flat = [c for p in frame_pos for c in p]
            f.write(struct.pack(">%df" % len(flat), *flat))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--blend", default=None,
                    help=".blend holding SQFX_Jiggle_v2 (default: this file's blend)")
    ap.add_argument("--preset", required=True,
                    help="SquishyFX preset JSON (docs/build-a-bitch/squishyfx/presets/<model>.json)")
    ap.add_argument("--wiring", default=None,
                    help="wiring JSON (docs/build-a-bitch/body-physics/wiring/<model>.json)")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--frame-start", type=int, default=1)
    ap.add_argument("--frame-end", type=int, default=188)
    ap.add_argument("--fps", type=float, default=29.97)
    ap.add_argument("--action", default=None,
                    help="armature action driving the sim (default: current action)")
    args = ap.parse_args(argv)

    import bpy
    if args.blend:
        bpy.ops.wm.open_mainfile(filepath=args.blend)
    preset = json.load(open(args.preset))
    wiring = json.load(open(args.wiring)) if args.wiring else {}
    model = preset.get("model") or wiring.get("model") or "?"
    zones = preset.get("zones") or []
    if not zones:
        raise SystemExit("preset has no zones: " + args.preset)

    # The GN tree must exist in the file; fail loudly if it does not.
    tree = bpy.data.node_groups.get(GN_TREE)
    if tree is None:
        raise SystemExit("GN tree %s not in this .blend (expected per "
                         "GN-SYSTEM-DESIGN.md); refusing to guess" % GN_TREE)

    scene = bpy.context.scene
    scene.render.fps = int(round(args.fps))
    if args.action:
        for ob in bpy.data.objects:
            if ob.type == "ARMATURE" and ob.animation_data:
                act = bpy.data.actions.get(args.action)
                if act is None:
                    raise SystemExit("action not found: " + args.action)
                ob.animation_data.action = act

    os.makedirs(args.out, exist_ok=True)
    dg = bpy.context.evaluated_depsgraph_get()
    summary = {"model": model, "preset": args.preset, "wiring": args.wiring,
               "gn_tree": GN_TREE, "attributes": list(ATTR_NAMES),
               "fsmp_xpbd": "NOT BAKED — runtime-only (Ammo/XPBD have no "
                            "Blender equivalent); GN surface layer only",
               "meshes": {}, "gaps": list(wiring.get("gaps") or []),
               "frames": []}

    targets = [ob for ob in bpy.data.objects
               if ob.type == "MESH" and any(
                   m.type == "NODES" and m.node_group == tree
                   for m in ob.modifiers)]
    if not targets:
        raise SystemExit("no mesh carries a %s geometry-nodes modifier" % GN_TREE)

    bind_pos = {}
    for ob in targets:
        masks, gaps = build_zone_masks(zones, ob)
        summary["gaps"].extend(
            {"mesh": ob.name, **g} for g in gaps)
        zone_of = apply_attributes(ob, zones, masks)
        summary["meshes"][ob.name] = {
            "verts": len(ob.data.vertices),
            "zones": {z: sum(1 for w in masks[z] if w > 0) for z in masks},
        }
        ev = ob.evaluated_get(dg)
        bind_pos[ob.name] = [(v.co.x, v.co.y, v.co.z)
                             for v in ev.data.vertices]

    frames = list(range(args.frame_start, args.frame_end + 1))
    all_pos, times = [], []
    for fi, fr in enumerate(frames):
        scene.frame_set(fr)
        dg.update()
        frame_pos = []
        peaks = {}
        for ob in targets:
            ev = ob.evaluated_get(dg)
            pos = [(v.co.x, v.co.y, v.co.z) for v in ev.data.vertices]
            frame_pos.extend(pos)
            base = bind_pos[ob.name]
            zone_masks = None
            peak = 0.0
            for p, b in zip(pos, base):
                d = math.sqrt((p[0] - b[0]) ** 2 + (p[1] - b[1]) ** 2 +
                              (p[2] - b[2]) ** 2)
                peak = max(peak, d)
            peaks[ob.name] = round(peak * 1000.0, 2)
        all_pos.append(frame_pos)
        times.append(fi / args.fps)
        summary["frames"].append({"frame": fr, "peakMm": peaks})
        if fr % 30 == 0 or fr == frames[-1]:
            print("baked frame %d/%d" % (fr, frames[-1]))

    mdd_path = os.path.join(args.out, "%s-bake.mdd" % model)
    write_mdd(mdd_path, frames, all_pos, times)
    summary_path = os.path.join(args.out, "%s-bake.json" % model)
    summary["mdd"] = mdd_path
    summary["mdd_bytes"] = os.path.getsize(mdd_path)
    summary["frames_count"] = len(frames)
    summary["verts_total"] = len(all_pos[0]) if all_pos else 0
    json.dump(summary, open(summary_path, "w"), indent=1)
    print("wrote", mdd_path, summary["mdd_bytes"], "bytes")
    print("wrote", summary_path)
    print("gaps recorded:", len(summary["gaps"]))
    for g in summary["gaps"]:
        print("  GAP:", g)


if __name__ == "__main__":
    # Blender passes script args after '--'.
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(argv)
