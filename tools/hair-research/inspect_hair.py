"""Read-only inspection of the Kiriko hair mesh.
Usage (background mode, no save):
  blender --background <blend> --python inspect_hair.py -- --out /path/report.json
Dumps: hair objects, mesh stats, face aspect ratios (cards vs tubes),
modifiers, vertex groups, materials + texture nodes, armature, bbox.
"""
import bpy
import json
import sys
import math

argv = sys.argv[sys.argv.index("--") + 1:]
out_path = "/tmp/hair_inspect.json"
for i, a in enumerate(argv):
    if a == "--out" and i + 1 < len(argv):
        out_path = argv[i + 1]

report = {"blend": bpy.data.filepath, "hair_objects": [], "armatures": []}

def face_aspect_ratio(poly, mesh):
    # longest edge / shortest edge of the polygon (cards are long thin quads)
    vs = [mesh.vertices[i].co for i in poly.vertices]
    edges = []
    n = len(vs)
    for i in range(n):
        edges.append((vs[i] - vs[(i + 1) % n]).length)
    if not edges or min(edges) == 0:
        return 0.0
    return max(edges) / min(edges)

for obj in bpy.data.objects:
    if "hair" in obj.name.lower():
        d = {"name": obj.name, "type": obj.type}
        d["parent"] = obj.parent.name if obj.parent else None
        d["parent_type"] = obj.parent_type if obj.parent else None
        d["parent_bone"] = obj.parent_bone if obj.parent else None
        d["location"] = list(obj.location)
        d["dimensions"] = list(obj.dimensions)
        d["hide_render"] = obj.hide_render
        if obj.type == "MESH":
            me = obj.data
            d["verts"] = len(me.vertices)
            d["edges"] = len(me.edges)
            d["polys"] = len(me.polygons)
            d["loops"] = len(me.loops)
            d["has_uv"] = len(me.uv_layers) > 0
            d["uv_layers"] = [u.name for u in me.uv_layers]
            d["uv_active"] = me.uv_layers.active.name if me.uv_layers.active else None
            d["has_vertex_colors"] = len(me.color_attributes) > 0
            d["color_attributes"] = [c.name for c in me.color_attributes]
            # shape keys
            d["shape_keys"] = []
            if me.shape_keys:
                d["shape_keys"] = [kb.name for kb in me.shape_keys.key_blocks]
            # face type counts + aspect ratio sample
            ntri = sum(1 for p in me.polygons if len(p.vertices) == 3)
            nquad = sum(1 for p in me.polygons if len(p.vertices) == 4)
            nngon = sum(1 for p in me.polygons if len(p.vertices) > 4)
            d["tris"] = ntri
            d["quads"] = nquad
            d["ngons"] = nngon
            # aspect ratios over all faces (cards: long thin quads, ratio >> 1)
            ratios = [face_aspect_ratio(p, me) for p in me.polygons]
            ratios.sort()
            n = len(ratios)
            d["aspect_ratio_median"] = ratios[n // 2] if n else 0.0
            d["aspect_ratio_p90"] = ratios[int(n * 0.9)] if n else 0.0
            d["aspect_ratio_max"] = ratios[-1] if n else 0.0
            d["aspect_ratio_gt5"] = sum(1 for r in ratios if r > 5)
            d["aspect_ratio_gt10"] = sum(1 for r in ratios if r > 10)
            # face area stats
            areas = sorted(p.area for p in me.polygons)
            d["area_median"] = areas[n // 2] if n else 0.0
            d["area_total"] = sum(areas)
            # loose edges (cards are often non-manifold open strips)
            d["loose_edges"] = sum(1 for e in me.edges if e.is_loose)
            # material slots
            d["material_slots"] = []
            for slot in obj.material_slots:
                m = slot.material
                if m is None:
                    d["material_slots"].append({"name": None})
                    continue
                md = {"name": m.name, "use_nodes": m.use_nodes,
                      "blend_method": str(getattr(m, "blend_method", None)),
                      "surface_render_method": str(getattr(m, "surface_render_method", None))}
                # node tree: image textures + principled settings
                imgs = []
                if m.use_nodes and m.node_tree:
                    for node in m.node_tree.nodes:
                        if node.type == "TEX_IMAGE":
                            im = node.image
                            imgs.append({"node": node.name,
                                         "image": im.name if im else None,
                                         "size": list(im.size) if im else None,
                                         "filepath": im.filepath if im else None,
                                         "packed": bool(im.packed_file) if im else False})
                        if node.type == "BSDF_PRINCIPLED":
                            md["principled"] = {
                                "base_color": list(node.inputs["Base Color"].default_value) if "Base Color" in node.inputs else None,
                                "roughness": node.inputs["Roughness"].default_value if "Roughness" in node.inputs else None,
                                "alpha": node.inputs["Alpha"].default_value if "Alpha" in node.inputs else None,
                            }
                md["images"] = imgs
                d["material_slots"].append(md)
            # face -> material assignment counts
            mat_counts = {}
            for p in me.polygons:
                mat_counts[p.material_index] = mat_counts.get(p.material_index, 0) + 1
            d["faces_per_material_index"] = mat_counts
            # modifiers
            d["modifiers"] = []
            for mod in obj.modifiers:
                md = {"name": mod.name, "type": mod.type}
                if mod.type == "ARMATURE":
                    md["object"] = mod.object.name if mod.object else None
                    md["vertex_group"] = mod.vertex_group
                    md["use_vertex_groups"] = mod.use_vertex_groups
                d["modifiers"].append(md)
            # vertex groups
            d["vertex_groups"] = []
            for vg in obj.vertex_groups:
                # weight range: sample via mesh vertex groups
                d["vertex_groups"].append({"name": vg.name, "index": vg.index})
            # which bones actually have weight on this mesh
            vg_weights = {}
            for v in me.vertices:
                for g in v.groups:
                    vg = obj.vertex_groups[g.group]
                    vg_weights[vg.name] = vg_weights.get(vg.name, 0) + 1
            d["verts_per_vertex_group"] = vg_weights
            # bounding box (world)
            import mathutils
            bb = [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]
            xs = [c.x for c in bb]; ys = [c.y for c in bb]; zs = [c.z for c in bb]
            d["bbox_world"] = {"x": [min(xs), max(xs)], "y": [min(ys), max(ys)], "z": [min(zs), max(zs)]}
            d["bbox_size"] = [max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)]
        report["hair_objects"].append(d)

for obj in bpy.data.objects:
    if obj.type == "ARMATURE":
        d = {"name": obj.name, "bones": len(obj.data.bones)}
        d["bone_names"] = [b.name for b in obj.data.bones]
        report["armatures"].append(d)

# also list ALL objects containing 'Kiriko' for context
report["kiriko_objects"] = [o.name for o in bpy.data.objects if "kiriko" in o.name.lower()]

with open(out_path, "w") as f:
    json.dump(report, f, indent=1)
print("HAIR_INSPECT_DONE ->", out_path)
