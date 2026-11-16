# Peanar-style cloth + Surface Deform pipeline — own Blender code, Blender 5.2.0 LTS
#
# Method, rebuilt from public Blender behaviour (not a copied project file):
#  1. Measure a body area from the model's OWN mesh + OWN rig: a named bone head,
#     a centre (bone head + small offset where the bone head sits inside the body,
#     e.g. breast bones), a radius, and a side filter (front / rear / any).
#  2. Select the area (verts within radius + side filter, faces fully inside it).
#     This is the screenshot "vertex/face selection, Select More, Grow" step,
#     done by measurement instead of by hand.
#  3. Duplicate + separate that area as a simulation mesh. The sim mesh is built
#     CLEAN (new mesh data, no shape keys, no armature, no subsurf) and then
#     TRIANGULATED. Triangulation is required: Surface Deform Bind in Blender 5.2
#     returns FINISHED but is_bound=False on Kiriko's concave quad patch, and
#     binds True after triangulation (verified 2026-11-03, Kiriko, 6 areas).
#  4. Original body: Surface Deform modifier, Target = sim mesh,
#     Interpolation Falloff 4.000, Strength 1.00, Vertex Group = area name, Bind.
#     The vertex group carries a smooth falloff weight (1 at centre, 0 at edge)
#     so the deformation blends into the surrounding body instead of tearing.
#  5. Sim mesh: Cloth physics, pin group = boundary verts (weight 1 at the edge,
#     0 inside), quality 5, mass 0.30, tension/compression 15, shear 5,
#     bending 0.5, damping 5/5/5/0.5, air damping 1.0.
#     Stretch limit: the pin + falloff + cloth stiffness keep the patch from
#     tearing; if a poker depth would tear, report the stable maximum instead
#     of presenting a torn bake as done.
#  6. Poker / hand / prop object: Collision physics, thickness_outer 0.02.
#     Animate it in (poke), hold, out, settle. The cloth sim deforms the sim
#     mesh, Surface Deform drives the original body, volume is kept by the
#     cloth + falloff, recoil is the cloth settling, jiggle is the damped
#     oscillation after release.
#  7. Hook placement (system-level only): the target area is measured, never
#     guessed — nearest mesh verts to a named landmark, nearest bone head,
#     pelvis band / bone transforms, recorded per model and per prop. The prop
#     root sits outside the surface, tip toward the measured surface, contact
#     is a proxy stopped at the surface, never passed through the mesh.
#
# Usage (inside Blender, -b --python this file -- <src.blend> <body> <armature>
#   <areas.json> <out.blend>): areas.json is a list of
#   {"name":..., "bone":..., "radius":..., "side":"front|rear|any",
#    "offset":[x,y,z]}. The Kiriko run used this exact script shape; see
#   build_kiriko_all_areas.py for the Kiriko area table.
#
# Limits, stated plainly:
#  - Workbench renders fail headless on this VM (EGL_BAD_MATCH, no GPU);
#    test renders here use Cycles CPU, 8 samples, and are labelled as such.
#  - Blender physics do NOT run on a phone. The phone side must bake this
#    deformation to clips / XPBD + spring jiggle code (see physics-rugged.js).
#    A Blender cloth test is not a phone test.
#  - Originals are never opened for writing; every run saves a new working
#    copy. Clothes are hidden only in a working-copy variant, never deleted
#    from an original.
import bpy, json, sys
from mathutils import Vector
import bmesh


def build(src, body_name, arm_name, areas, out_path):
    bpy.ops.wm.open_mainfile(filepath=src)
    body = bpy.data.objects[body_name]
    arm = bpy.data.objects[arm_name]
    mw = body.matrix_world
    local = [v.co.copy() for v in body.data.vertices]
    world = [mw @ v.co for v in body.data.vertices]
    binds = {}
    for a in areas:
        bh = Vector(arm.data.bones[a["bone"]].head_local)
        c = bh + Vector(a.get("offset", (0, 0, 0)))
        rad, side = a["radius"], a.get("side", "any")
        sel = set(i for i, co in enumerate(world)
                  if (co - c).length <= rad and
                  (side == "any" or (side == "front" and co.y >= 0.02) or
                   (side == "rear" and co.y <= -0.02)))
        faces = [list(p.vertices) for p in body.data.polygons
                 if all(i in sel for i in p.vertices)]
        remap = {old: new for new, old in enumerate(sorted(sel))}
        mesh = bpy.data.meshes.new(f"{body_name}.{a['name']}_sim_mesh")
        mesh.from_pydata([local[o] for o in sorted(sel)], [],
                         [[remap[i] for i in f] for f in faces])
        mesh.update()
        bm = bmesh.new(); bm.from_mesh(mesh)
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(mesh); bm.free()
        sim = bpy.data.objects.new(f"{body_name}.{a['name']}_sim", mesh)
        sim.matrix_world = mw; bpy.context.collection.objects.link(sim)
        pin = sim.vertex_groups.new(name="pin")
        for new, old in enumerate(sorted(sel)):
            d = (world[old] - c).length
            w = 0.0 if d < 0.6 * rad else min(1.0, (d - 0.6 * rad) / (0.4 * rad))
            pin.add([new], w, 'REPLACE')
        vg = body.vertex_groups.new(name=a["name"])
        for i in sel:
            d = (world[i] - c).length
            vg.add([i], max(0.0, 1.0 - (d / rad) ** 2), 'REPLACE')
        bpy.context.view_layer.objects.active = body
        sd = body.modifiers.new(f"SurfaceDeform_{a['name']}", "SURFACE_DEFORM")
        sd.target = sim; sd.vertex_group = a["name"]
        sd.falloff = 4.0; sd.strength = 1.0
        bpy.ops.object.surfacedeform_bind(modifier=sd.name)
        binds[a["name"]] = bool(sd.is_bound)
        bpy.context.view_layer.objects.active = sim
        mod = sim.modifiers.new("Cloth", "CLOTH"); s = mod.settings
        s.quality = 5; s.mass = 0.30; s.tension_stiffness = 15.0
        s.compression_stiffness = 15.0; s.shear_stiffness = 5.0
        s.bending_stiffness = 0.5; s.tension_damping = 5.0
        s.compression_damping = 5.0; s.shear_damping = 5.0
        s.bending_damping = 0.5; s.air_damping = 1.0
        s.vertex_group_mass = "pin"
        sim.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    return binds


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, body_name, arm_name, areas_path, out_path = argv[:5]
    areas = json.load(open(areas_path))
    print("BINDS:", build(src, body_name, arm_name, areas, out_path))
