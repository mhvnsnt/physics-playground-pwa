"""Inspection ONLY on the v1 work blend (no image work, no saves).
Prints: image inventory (name, size, packed?, filepath), prop modifiers +
dims, per-sim pin stats, Surface Deform bind status, cloth settings,
scene/render settings. Run in a quiet window, -t 1, env -u LD_LIBRARY_PATH."""
import bpy, os

W = "/home/hatch/workspace/adri-deform-work"
V1 = os.path.join(W, "adri_deform_work.blend")
TEXDIR = os.path.join(W, "tex")

bpy.ops.wm.open_mainfile(filepath=V1)
print("V1 images:", len(bpy.data.images))
n_packed_big = n_file_big = n_tex_ok = n_tex_missing = 0
for img in list(bpy.data.images):
    try:
        packed = img.packed_file is not None
        big = max(img.size[0], img.size[1]) > 1024
        if packed and big:
            n_packed_big += 1
        if (not packed) and big:
            n_file_big += 1
            src = bpy.path.abspath(img.filepath) if img.filepath else ""
            base = os.path.basename(src)
            dst = os.path.join(TEXDIR, base)
            if os.path.exists(dst):
                n_tex_ok += 1
            else:
                n_tex_missing += 1
                print("TEXCOPY_MISSING", repr(img.name), img.size[:], repr(src)[:100])
        print("V1_IMG", repr(img.name), img.size[:],
              "packed" if packed else "file", repr(img.filepath)[:90])
    except Exception as e:
        print("V1_IMG_FAIL", img.name, repr(e))
print("IMG_SUMMARY packed_big", n_packed_big, "file_big", n_file_big,
      "file_big_tex_ok", n_tex_ok, "file_big_tex_missing", n_tex_missing)
body = bpy.data.objects.get("Adri Mesh")
rig = bpy.data.objects.get("Adri Rig")
prop = bpy.data.objects.get("Prop_DoubleEnder")
print("PROP", prop.name if prop else None,
      "mods", [(m.type, m.name) for m in prop.modifiers] if prop else None,
      "dims", [round(v, 4) for v in prop.dimensions] if prop else None)
for o in bpy.data.objects:
    if o.name.endswith("_sim"):
        for m in o.modifiers:
            if m.type == "CLOTH":
                s = m.settings
                vg = o.vertex_groups.get("pin")
                ws = []
                if vg:
                    for v in o.data.vertices:
                        try:
                            ws.append(vg.weight(v.index))
                        except Exception:
                            ws.append(0.0)
                print("SIM", o.name, "verts", len(o.data.vertices),
                      "vg_mass", s.vertex_group_mass, "quality", s.quality,
                      "mass", s.mass, "baked", m.point_cache.is_baked,
                      "pin n1", sum(1 for w in ws if w >= 0.99),
                      "pin n0", sum(1 for w in ws if w <= 0.01),
                      "pin mean", round(sum(ws)/len(ws), 3) if ws else None)
if body:
    for m in body.modifiers:
        if m.type == "SURFACE_DEFORM":
            print("SD", m.name, "target", m.target.name if m.target else None,
                  "vg", m.vertex_group, "falloff", m.falloff,
                  "strength", m.strength, "is_bound", m.is_bound)
scene = bpy.context.scene
print("SCENE frames", scene.frame_start, scene.frame_end, "fps", scene.render.fps,
      "engine", scene.render.engine, "samples", scene.cycles.samples,
      "denoise", scene.cycles.use_denoising,
      "use_compositing", scene.render.use_compositing,
      "res", scene.render.resolution_x, scene.render.resolution_y,
      "camera", scene.camera.name if scene.camera else None)
print("INSPECT_DONE")
