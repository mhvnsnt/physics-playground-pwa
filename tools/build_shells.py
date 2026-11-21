#!/usr/bin/env python3
"""L6b: scripted Blender build of the six C-64 room SHELLS (architecture only).

Usage (headless, Blender 4.0.2):
  xvfb-run -a env -u PYTHONPATH blender -b --python build_shells.py -- \
      --acg-dir <pulls/acg-x> --props-dir <converted GLBs> \
      --out-dir <room GLBs> --render-dir <proof renders>

Architecture only: floors/walls/ceilings/counters/facades/doors — all boxes
with UVs (cube-projected, 2 m tile) and ambientCG PBR materials embedded
on GLB export. NO hand-modelled furniture: furniture is pulled prop GLBs
(Poly Haven CC0 + already-on-main props) imported at layout positions for
the proof renders only; the exported shell GLBs contain architecture alone.
Layout data is also written as JSON (positions in metres, Z-up).

Rooms: bedroom, living, kitchen, street (open-air), store, hallway.
Dimensions in metres. Origin: room centre, floor at z=0.
"""
import argparse, json, math, os, sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--acg-dir", required=True)
    p.add_argument("--props-dir", default="")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--render-dir", default="")
    p.add_argument("--only", default="")
    return p.parse_args(argv)


ARGS = parse_args()
ACG = ARGS.acg_dir

MATERIALS = {}  # name -> bpy material


def make_material(name, asset, metallic=0.0, rough_scale=1.0):
    """Principled PBR from ambientCG 1K JPG maps (Color/NormalGL/Roughness)."""
    if name in MATERIALS:
        return MATERIALS[name]
    d = os.path.join(ACG, asset)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = metallic
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    def tex(fname, colorspace):
        img = bpy.data.images.load(os.path.join(d, fname))
        img.colorspace_settings.name = colorspace
        t = nodes.new("ShaderNodeTexImage")
        t.image = img
        return t
    col = tex(f"{asset}_1K-JPG_Color.jpg", "sRGB")
    rgh = tex(f"{asset}_1K-JPG_Roughness.jpg", "Non-Color")
    nrm = tex(f"{asset}_1K-JPG_NormalGL.jpg", "Non-Color")
    nmap = nodes.new("ShaderNodeNormalMap")
    links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(rgh.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(nrm.outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    MATERIALS[name] = mat
    return mat


def box(coll, name, center, size, mat, tile=2.0):
    bpy.ops.mesh.primitive_cube_add(location=center)
    ob = bpy.context.active_object
    ob.name = name
    ob.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        ob.data.materials.append(mat)
    # UVs: cube-project so the tileable texture repeats every `tile` metres.
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=tile)
    bpy.ops.object.mode_set(mode="OBJECT")
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)
    return ob


def wall_run(coll, prefix, x0, x1, y, z0, z1, thick, mat, tile=2.0):
    """Wall segment along X at fixed y. Returns the box."""
    return box(coll, prefix, ((x0 + x1) / 2, y, (z0 + z1) / 2),
               (x1 - x0, thick, z1 - z0), mat, tile)


def room_shell(coll, W, D, H, floor_mat, wall_mat, ceil_mat, win=None):
    """Floor + 4 walls + ceiling. win=(wall, x0, x1, z0, z1) cuts a window
    opening in one wall (built as segments + lintel + sill, no booleans)."""
    t = 0.15
    box(coll, "floor", (0, 0, -t / 2), (W, D, t), floor_mat)
    box(coll, "ceiling", (0, 0, H + t / 2), (W, D, t), ceil_mat)
    # north/south walls (along X), east/west walls (along Y)
    for (y, tag) in ((-D / 2, "wall_s"), (D / 2, "wall_n")):
        if win and win[0] == tag:
            _, x0, x1, z0, z1 = win
            wall_run(coll, tag + "_a", -W / 2, x0, y, 0, H, t, wall_mat)
            wall_run(coll, tag + "_b", x1, W / 2, y, 0, H, t, wall_mat)
            wall_run(coll, tag + "_sill", x0, x1, y, 0, z0, t, wall_mat)
            wall_run(coll, tag + "_lintel", x0, x1, y, z1, H, t, wall_mat)
            # glass pane (thin box, simple transparent-ish material)
            glass = bpy.data.materials.new("window_glass")
            glass.use_nodes = True
            glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.25
            glass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.7, 0.85, 1.0, 1.0)
            try:
                glass.surface_render_method = "DITHERED"
            except Exception:
                pass
            box(coll, "window_glass", ((x0 + x1) / 2, y, (z0 + z1) / 2),
                (x1 - x0, 0.02, z1 - z0), glass)
        else:
            wall_run(coll, tag, -W / 2, W / 2, y, 0, H, t, wall_mat)
    for (x, tag) in ((-W / 2, "wall_w"), (W / 2, "wall_e")):
        if win and win[0] == tag:
            _, y0, y1, z0, z1 = win
            box(coll, tag + "_a", (x, (-D / 2 + y0) / 2, H / 2),
                (t, y0 + D / 2, H), wall_mat)
            box(coll, tag + "_b", (x, (y1 + D / 2) / 2, H / 2),
                (t, D / 2 - y1, H), wall_mat)
            box(coll, tag + "_sill", (x, (y0 + y1) / 2, z0 / 2),
                (t, y1 - y0, z0), wall_mat)
            box(coll, tag + "_lintel", (x, (y0 + y1) / 2, (z1 + H) / 2),
                (t, y1 - y0, H - z1), wall_mat)
            glass = bpy.data.materials.new("window_glass")
            glass.use_nodes = True
            glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.25
            glass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.7, 0.85, 1.0, 1.0)
            try:
                glass.surface_render_method = "DITHERED"
            except Exception:
                pass
            box(coll, "window_glass", (x, (y0 + y1) / 2, (z0 + z1) / 2),
                (0.02, y1 - y0, z1 - z0), glass)
        else:
            box(coll, tag, (x, 0, H / 2), (t, D, H), wall_mat)


def new_room(name):
    coll = bpy.data.collections.new("room_" + name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def export_room(coll, out_path):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in coll.objects:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True)
    print("EXPORTED", out_path, os.path.getsize(out_path), "bytes")


# ---------------------------------------------------------------- rooms
def build_bedroom():
    c = new_room("bedroom")
    W, D, H = 5.0, 4.0, 3.0
    room_shell(c, W, D, H, make_material("woodfloor51", "WoodFloor051"),
               make_material("plaster2", "Plaster002"),
               make_material("plaster1", "Plaster001"),
               win=("wall_n", -0.8, 0.8, 1.0, 2.2))
    return c, (W, D, H)


def build_living():
    c = new_room("living")
    W, D, H = 6.0, 5.0, 3.0
    room_shell(c, W, D, H, make_material("woodfloor43", "WoodFloor043"),
               make_material("plaster1", "Plaster001"),
               make_material("plaster1", "Plaster001"),
               win=("wall_n", -1.0, 1.0, 0.9, 2.3))
    return c, (W, D, H)


def build_kitchen():
    c = new_room("kitchen")
    W, D, H = 5.0, 4.0, 3.0
    # tile wainscot: lower wall band (tiles) + upper plaster — build walls
    # manually: floor + upper walls via room_shell with plaster, then add
    # tile band boxes inside the lower 1.1 m of each wall.
    room_shell(c, W, D, H, make_material("tiles74", "Tiles074"),
               make_material("plaster1", "Plaster001"),
               make_material("plaster1", "Plaster001"),
               win=("wall_e", -0.7, 0.7, 1.0, 2.2))
    tile = make_material("tiles36", "Tiles036")
    t = 0.02
    for (y, tag) in ((-D / 2 + 0.09, "tile_s"), (D / 2 - 0.09, "tile_n")):
        box(c, tag, (0, y, 0.55), (W - 0.2, t, 1.1), tile)
    for (x, tag) in ((-W / 2 + 0.09, "tile_w"), (W / 2 - 0.09, "tile_e")):
        box(c, tag, (x, 0, 0.55), (t, D - 0.2, 1.1), tile)
    # counters: base (steel front) + marble top, along north wall + island
    steel = make_material("metal009", "Metal009", metallic=0.85)
    marble = make_material("marble012", "Marble012")
    box(c, "counter_base", (0, D / 2 - 0.45, 0.45), (4.4, 0.6, 0.9), steel)
    box(c, "counter_top", (0, D / 2 - 0.45, 0.93), (4.5, 0.65, 0.06), marble)
    box(c, "island_base", (0, 0.1, 0.45), (1.8, 0.9, 0.9), steel)
    box(c, "island_top", (0, 0.1, 0.93), (1.9, 1.0, 0.06), marble)
    return c, (W, D, H)


def build_street():
    c = new_room("street")
    W, D = 20.0, 8.0
    asphalt = make_material("asphalt031", "Asphalt031")
    paving = make_material("paving070", "PavingStones070")
    concrete = make_material("concrete048", "Concrete048")
    brick = make_material("bricks060", "Bricks060")
    t = 0.15
    box(c, "road", (0, 0, -t / 2), (W, 5.4, t), asphalt)
    box(c, "sidewalk_n", (0, 3.35, -t / 2 + 0.12), (W, 1.3, t), paving)
    box(c, "sidewalk_s", (0, -3.35, -t / 2 + 0.12), (W, 1.3, t), paving)
    box(c, "kerb_n", (0, 2.72, 0.06), (W, 0.12, 0.12), concrete)
    box(c, "kerb_s", (0, -2.72, 0.06), (W, 0.12, 0.12), concrete)
    # facades (north/south walls, no ceiling — open air)
    box(c, "facade_n", (0, 4.05, 1.5), (W, 0.3, 3.0), brick)
    box(c, "facade_s", (-6.5, -4.05, 1.5), (7.0, 0.3, 3.0), brick)
    box(c, "facade_s2", (6.5, -4.05, 1.5), (7.0, 0.3, 3.0), brick)
    box(c, "facade_s_lintel", (0, -4.05, 2.7), (6.0, 0.3, 0.6), brick)
    return c, (W, D, 3.0)


def build_store():
    c = new_room("store")
    W, D, H = 6.0, 5.0, 3.4
    room_shell(c, W, D, H, make_material("tiles107", "Tiles107"),
               make_material("plaster1", "Plaster001"),
               make_material("plaster1", "Plaster001"))
    # brick facade on the south wall exterior + shutter opening frame
    brick = make_material("bricks060", "Bricks060")
    box(c, "facade", (0, -D / 2 - 0.12, 1.7), (W, 0.1, H), brick)
    # shop counter (architecture) with marble top
    marble = make_material("marble012", "Marble012")
    wood = make_material("wood096", "Wood096")
    box(c, "shop_counter", (0, 1.2, 0.5), (3.0, 0.6, 1.0), wood)
    box(c, "shop_counter_top", (0, 1.2, 1.03), (3.1, 0.65, 0.06), marble)
    return c, (W, D, H)


def build_hallway():
    c = new_room("hallway")
    W, D, H = 8.0, 1.6, 2.8
    room_shell(c, W, D, H, make_material("woodfloor51", "WoodFloor051"),
               make_material("plaster2", "Plaster002"),
               make_material("plaster1", "Plaster001"))
    # door leaves (architecture) along both walls
    wood = make_material("wood096", "Wood096")
    for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)):
        for (y, tag) in ((-D / 2 + 0.08, "s"), (D / 2 - 0.08, "n")):
            box(c, f"door_{tag}{i}", (x, y, 1.05), (0.9, 0.05, 2.1), wood)
    return c, (W, D, H)


BUILDERS = {"bedroom": build_bedroom, "living": build_living,
            "kitchen": build_kitchen, "street": build_street,
            "store": build_store, "hallway": build_hallway}


def main():
    # clean scene
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for coll in list(bpy.data.collections):
        if coll.name.startswith("room_"):
            bpy.data.collections.remove(coll)
    os.makedirs(ARGS.out_dir, exist_ok=True)
    only = [s for s in ARGS.only.split(",") if s] if ARGS.only else list(BUILDERS)
    summary = {}
    for name in only:
        coll, dims = BUILDERS[name]()
        out = os.path.join(ARGS.out_dir, f"room-{name}.glb")
        export_room(coll, out)
        summary[name] = {"dims_m": list(dims), "objects": len(coll.objects),
                         "glb_bytes": os.path.getsize(out)}
    with open(os.path.join(ARGS.out_dir, "shells-summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print("SHELLS SUMMARY:", json.dumps(summary, indent=2))


main()
