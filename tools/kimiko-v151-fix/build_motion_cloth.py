# Motion cloth for Kimiko v151 — the JELLY pass.
#
# Adapts the proven Peanar pipeline (deformation-work/pipeline_build_area.py)
# from a STATIC poke to a MOVING clip. The difference: the sim mesh carries
# the body's own armature weights + an Armature modifier BELOW the Cloth
# modifier, so the sim follows the retargeted body and the cloth adds
# secondary motion on top. The original body gets a Surface Deform AFTER
# its Armature modifier (armature first, cloth delta second). Pin group =
# boundary verts, so the patch edge follows the skinned body exactly.
#
# Areas (from deformation-work/kiriko/areas.json): belly, breast_L,
# breast_R, pelvis_rear (buttocks), thigh_L, thigh_R. All 6, same centres
# and radii as the proven poke build.
#
# Cloth settings: the poke build (tension/compression 15, bending 0.5)
# softened slightly for jelly (tension/compression 10, bending 0.3, mass
# 0.30, damping 5/5/5/0.5, air 1.0, quality 5). If the render shows the
# patches flopping or tearing, stiffen back toward the poke values.
#
# Usage (inside Blender, -b --python this file --
#   <blend> <areas.json> <out-blend>):
#   binds at frame 1, bakes all cloth caches 1..160, saves.
#   Prints CLOTH_BINDS + CLOTH_BAKE_DONE.
import bpy, json, sys
from mathutils import Vector
import bmesh

BODY = "Kiriko Mesh"
ARM = "Kiriko"


def build(src, areas_path, out_path):
    bpy.ops.wm.open_mainfile(filepath=src)
    body = bpy.data.objects[BODY]
    arm = bpy.data.objects[ARM]
    scene = bpy.context.scene
    scene.frame_set(1)
    scene.frame_start = 1
    scene.frame_end = 160
    mw = body.matrix_world
    local = [v.co.copy() for v in body.data.vertices]
    world = [mw @ v.co for v in body.data.vertices]
    raw = json.load(open(areas_path))
    # areas.json is a dict {name: {bone, centre, radius, side}}; convert to
    # the pipeline's list form. "centre" is used directly (it already is
    # bone_head + offset in the recorded file).
    if isinstance(raw, dict) and "areas" in raw:
        # FRAME FIX: areas.json is in the deform blend's frame (rear = -Y);
        # this bake faces the other way (rear = +Y). Mirror centre Y only;
        # the side LABEL keeps its meaning (rear = buttocks) and the
        # coordinate test below is written for this frame's signs.
        areas = [{"name": k, "bone": v["bone"],
                  "centre": [v["centre"][0], -v["centre"][1], v["centre"][2]],
                  "radius": v["radius"],
                  "side": v.get("side", "any")}
                 for k, v in raw["areas"].items()]
    else:
        areas = raw
    binds = {}
    for a in areas:
        if "centre" in a:
            c = Vector(a["centre"])
        else:
            bh = Vector(arm.data.bones[a["bone"]].head_local)
            c = bh + Vector(a.get("offset", (0, 0, 0)))
        rad, side = a["radius"], a.get("side", "any")
        # NOTE: in this bake's frame front is y<0 and rear is y>0
        # (mirrored vs the deform blend). Side labels keep their meaning.
        sel = set(i for i, co in enumerate(world)
                  if (co - c).length <= rad and
                  (side == "any" or (side == "front" and co.y <= -0.02) or
                   (side == "rear" and co.y >= 0.02)))
        faces = [list(p.vertices) for p in body.data.polygons
                 if all(i in sel for i in p.vertices)]
        remap = {old: new for new, old in enumerate(sorted(sel))}
        mesh = bpy.data.meshes.new(f"{BODY}.{a['name']}_sim_mesh")
        mesh.from_pydata([local[o] for o in sorted(sel)], [],
                         [[remap[i] for i in f] for f in faces])
        mesh.update()
        bm = bmesh.new(); bm.from_mesh(mesh)
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(mesh); bm.free()
        sim = bpy.data.objects.new(f"{BODY}.{a['name']}_sim", mesh)
        sim.matrix_world = mw
        bpy.context.collection.objects.link(sim)
        # copy the body's armature weights for the selected verts
        for vg in body.vertex_groups:
            weights = []
            for old in sorted(sel):
                try:
                    weights.append((remap[old], vg.weight(old)))
                except RuntimeError:
                    pass
            if weights:
                g = sim.vertex_groups.new(name=vg.name)
                for new_i, w in weights:
                    g.add([new_i], w, "REPLACE")
        # Armature FIRST (follows the body), Cloth on top (secondary).
        amod = sim.modifiers.new("Armature", "ARMATURE")
        amod.object = arm
        pin = sim.vertex_groups.new(name="pin")
        for new, old in enumerate(sorted(sel)):
            d = (world[old] - c).length
            w = 0.0 if d < 0.6 * rad else min(1.0, (d - 0.6 * rad) / (0.4 * rad))
            pin.add([new], w, "REPLACE")
        vg = body.vertex_groups.new(name=a["name"])
        for i in sel:
            d = (world[i] - c).length
            vg.add([i], max(0.0, 1.0 - (d / rad) ** 2), "REPLACE")
        bpy.context.view_layer.objects.active = body
        sd = body.modifiers.new(f"SurfaceDeform_{a['name']}", "SURFACE_DEFORM")
        sd.target = sim; sd.vertex_group = a["name"]
        sd.falloff = 4.0; sd.strength = 1.0
        bpy.ops.object.surfacedeform_bind(modifier=sd.name)
        binds[a["name"]] = bool(sd.is_bound)
        bpy.context.view_layer.objects.active = sim
        mod = sim.modifiers.new("Cloth", "CLOTH"); s = mod.settings
        s.quality = 5; s.mass = 0.30; s.tension_stiffness = 10.0
        s.compression_stiffness = 10.0; s.shear_stiffness = 5.0
        s.bending_stiffness = 0.3; s.tension_damping = 5.0
        s.compression_damping = 5.0; s.shear_damping = 5.0
        s.bending_damping = 0.5; s.air_damping = 1.0
        s.vertex_group_mass = "pin"
        sim.hide_render = True
        print("CLOTH area %s verts %d bound %s" % (a["name"], len(sel),
                                                    binds[a["name"]]))
    print("CLOTH_BINDS " + json.dumps(binds))
    # bake all cloth point caches over the clip
    bpy.ops.ptcache.bake_all(bake=True)
    print("CLOTH_BAKE_DONE")
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    return binds


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    build(argv[0], argv[1], argv[2])
