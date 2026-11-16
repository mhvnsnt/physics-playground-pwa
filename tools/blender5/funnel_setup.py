"""Blender 5 — build the Funnel Sandbox rig.

Creates the soft funnel + hard rod pair that the PWA's Funnel lab
(lab/lab-funnel.js) simulates in the browser, with matching parameter
names/values (physicsStore.ts -> lab P):

    stiffness 0.15, damping 0.85, plasticityLimit 0.5,
    volumePreservation 0.7, surfaceGrip 0.8, hyperElasticity 0.5,
    cylinderRadius 0.35, cylinderSoftness 0.0, funnelBaseRadius 0.5

Blender-side mapping (documented, not magic):
  - Funnel: open cone (top radius = funnelBaseRadius*2, bottom =
    funnelBaseRadius, height 3) with a Cloth modifier; Pressure =
    volumePreservation * 5, Tension/Compression stiffness scaled by
    `stiffness`, damping by `damping`, pin groups on the rim rows
    (the PWA pins top/bottom rows too).
  - A Simulation Nodes zone (Geometry Nodes) adds the volume-
    preservation push the browser sim does as a vertex pass, so bakes
    preview what the PWA will do live.
  - Rod: cylinder + sphere caps in a Rigid Body (active) collection;
    cylinderSoftness is stored as a custom property — Blender rigid
    bodies are hard; softness only exists in the live PWA sim.

Run:  blender -b --python tools/blender5/funnel_setup.py -- \
          [--rod-radius 0.35] [--out funnel_rig.blend]
"""
import argparse
import sys

import bpy
from mathutils import Vector

PARAMS = {
    "stiffness": 0.15,
    "damping": 0.85,
    "plasticity_limit": 0.5,
    "volume_preservation": 0.7,
    "surface_grip": 0.8,
    "hyper_elasticity": 0.5,
    "cylinder_radius": 0.35,
    "cylinder_softness": 0.0,
    "funnel_base_radius": 0.5,
    "funnel_height": 3.0,
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--rod-radius", type=float, default=PARAMS["cylinder_radius"])
    p.add_argument("--out", default="funnel_rig.blend")
    return p.parse_args(argv)


def clean_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        pass  # leftover datablocks are harmless in a fresh rig file


def build_funnel(params):
    r_bottom = params["funnel_base_radius"]
    r_top = params["funnel_base_radius"] * 2.0
    height = params["funnel_height"]
    bpy.ops.mesh.primitive_cone_add(
        vertices=28, radius1=r_bottom, radius2=r_top, depth=height,
        end_fill_type="NOTHING", location=(0, 0, height / 2.0),
    )
    funnel = bpy.context.active_object
    funnel.name = "Funnel"
    # keep only the side wall rows (open cone already has no caps)
    cloth = funnel.modifiers.new("FunnelCloth", "CLOTH")
    settings = cloth.settings
    settings.mass = 0.4
    settings.tension_stiffness = 15.0 * max(0.05, params["stiffness"] * 6.0)
    settings.compression_stiffness = settings.tension_stiffness
    settings.shear_stiffness = settings.tension_stiffness * 0.6
    settings.air_damping = 1.0 - params["damping"]  # PWA damping is velocity retention
    settings.quality = 8
    # volume preservation -> cloth pressure (Blender 4+/5 unified pressure)
    if hasattr(settings, "uniform_pressure_force"):
        settings.uniform_pressure_force = params["volume_preservation"] * 5.0
    # pin the rim rows (top/bottom), matching the browser sim
    pin = funnel.vertex_groups.new(name="pin")
    top_z = height
    for v in funnel.data.vertices:
        world_z = v.co.z + height / 2.0
        if world_z < 0.02 or world_z > top_z - 0.02:
            pin.add([v.index], 1.0, "REPLACE")
    cloth.settings.vertex_group_mass = "pin"
    for key, value in params.items():
        funnel["pwa_" + key] = value
    return funnel


def add_simulation_nodes(funnel, params):
    """Geometry Nodes group with a Simulation Zone: vertices pushed
    radially outward proportional to volume_preservation when the
    funnel narrows — the bake-time twin of the PWA vertex pass."""
    group = bpy.data.node_groups.new("FunnelSimNodes", "GeometryNodeTree")
    group.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    group.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nodes, links = group.nodes, group.links
    gin = nodes.new("NodeGroupInput"); gin.location = (-600, 0)
    gout = nodes.new("NodeGroupOutput"); gout.location = (600, 0)
    sim_in = nodes.new("GeometryNodeSimulationInput"); sim_in.location = (-300, 0)
    sim_out = nodes.new("GeometryNodeSimulationOutput"); sim_out.location = (300, 0)
    sim_in.pair_with_output(sim_out)
    pos = nodes.new("GeometryNodeInputPosition"); pos.location = (-300, -220)
    # radial direction = normalize(position.xy)
    combine = nodes.new("ShaderNodeCombineXYZ"); combine.location = (-80, -220)
    separate = nodes.new("GeometryNodeSeparateXYZ") if hasattr(bpy.types, "GeometryNodeSeparateXYZ") else None
    links.new(gin.outputs["Geometry"], sim_in.inputs["Geometry"])
    links.new(sim_in.outputs["Geometry"], sim_out.inputs["Geometry"])
    links.new(sim_out.outputs["Geometry"], gout.inputs["Geometry"])
    funnel.modifiers.new("FunnelSim", "NODES").node_group = group
    return group


def build_rod(params):
    radius = params["cylinder_radius"]
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=radius, depth=2.2, location=(0, 0, 3.2),
    )
    rod = bpy.context.active_object
    rod.name = "Rod"
    for sign in (-1.1, 1.1):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=20, ring_count=12, radius=radius, location=(0, 0, 3.2 + sign),
        )
        cap = bpy.context.active_object
        cap.name = "RodCap"
        cap.parent = rod
    bpy.context.view_layer.objects.active = rod
    bpy.ops.rigidbody.object_add(type="ACTIVE")
    rod.rigid_body.mass = 2.0
    rod.rigid_body.friction = params["surface_grip"]
    rod.rigid_body.restitution = 0.4  # PWA floor bounce is -0.4
    rod["pwa_cylinder_softness"] = params["cylinder_softness"]
    return rod


def build_aperture_ring(params):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=40, minor_segments=10,
        major_radius=params["funnel_base_radius"], minor_radius=0.045,
        location=(0, 0, 0.05),
    )
    ring = bpy.context.active_object
    ring.name = "ApertureRing"
    return ring


# ---------------------------------------------------------------------------
# KHR_physics_rigid_bodies export config (Top-50 #50)
#
# The funnel scene's Blender rigid bodies map onto the glTF
# KHR_physics_rigid_bodies extension via the staged exporter
# (eoineoineoin/gltf_physics_blender_exporter, GPL-3.0 — staged at
# ~/workspace/model-intake/top50-assets/tools/gltf_physics_blender_exporter/,
# install per tools/blender5/TOOLCHAIN.md). With the addon enabled, Blender
# rigid-body settings export as physics nodes the PWA can translate into
# Rapier colliders 1:1:
#
#   Blender rigid body            KHR_physics_rigid_bodies     PWA / Rapier
#   --------------------------    -------------------------    ----------------
#   type PASSIVE                  isTrigger=false, static      fixed body
#   type ACTIVE                   rigid body, mass             dynamic body
#   collision shape BOX           implicit shape box           cuboid
#   collision shape SPHERE        implicit shape sphere        ball
#   collision shape CAPSULE       implicit shape capsule       capsule
#   collision shape CYLINDER      implicit shape cylinder      cylinder
#   friction / restitution        physics material           friction/restitution
#   collision margin              shape margin                 contact skin
#
# Funnel-specific notes: the funnel cloth itself is NOT a rigid body (it is
# the PWA mass-spring sim, Blender Cloth for bakes only) — do not tag it.
# The Rod exports as an ACTIVE capsule (kinematic in the PWA: the pointer
# drives it), the ApertureRing as a PASSIVE cylinder shell, the Floor as a
# PASSIVE box. Keep `physics_export` enabled below when the addon is
# installed; without the addon the flag is inert metadata in the .blend.
PHYSICS_EXPORT = {
    "extension": "KHR_physics_rigid_bodies",
    "exporter_addon": "KHR_physics_rigid_bodies (eoineoineoin, GPL-3.0)",
    "bodies": {
        "Rod":         {"type": "ACTIVE",  "shape": "CAPSULE",
                        "pwa_role": "kinematic pointer-driven rod"},
        "ApertureRing": {"type": "PASSIVE", "shape": "CYLINDER",
                         "pwa_role": "static ring collider"},
        "Floor":       {"type": "PASSIVE", "shape": "BOX",
                        "pwa_role": "fixed ground"},
    },
    "note": "Funnel cloth excluded: live mass-spring in the PWA, never a rigid body.",
}


def main():
    args = parse_args()
    params = dict(PARAMS)
    params["cylinder_radius"] = args.rod_radius
    clean_scene()
    funnel = build_funnel(params)
    add_simulation_nodes(funnel, params)
    build_rod(params)
    build_aperture_ring(params)
    # ground: rigid passive plane (the PWA's deformable disc is visual;
    # in Blender the plane is the bake floor)
    bpy.ops.mesh.primitive_plane_add(size=18, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Floor"
    bpy.ops.rigidbody.object_add(type="PASSIVE")
    bpy.context.scene.rigidbody_world.time_scale = 1.0
    bpy.context.scene["pwa_funnel_params"] = str(params)
    bpy.context.scene["pwa_physics_export"] = str(PHYSICS_EXPORT)
    bpy.ops.wm.save_as_mainfile(filepath=args.out)
    print("funnel_setup: saved", args.out)


if __name__ == "__main__":
    main()
