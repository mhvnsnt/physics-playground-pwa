"""Step A: regenerate aspect-preserved tex/ copies from the ORIGINAL Adri
blend (force overwrite — the current tex/ copies are suspected squashed
1024x1024 from the v1 build's img.scale(min(1024,w), min(1024,h))), then
inspect the v1 work blend (no saves anywhere).

Prints: per original image (name, size, packed?, filepath), TEXREGEN lines,
then per v1 image (name, size, packed?, filepath), prop modifiers, per-sim
pin stats, Surface Deform bind status, cloth settings, render settings.
Run in a quiet window, -t 1, env -u LD_LIBRARY_PATH. No save."""
import bpy, json, os
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
SRC = "/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend"
V1 = os.path.join(W, "adri_deform_work.blend")
TEXDIR = os.path.join(W, "tex")
os.makedirs(TEXDIR, exist_ok=True)

# --- part 1: original blend: inventory + regenerate tex copies
bpy.ops.wm.open_mainfile(filepath=SRC)
print("ORIGINAL images:", len(bpy.data.images))
n_regen = n_skip = n_fail = 0
for img in list(bpy.data.images):
    try:
        packed = img.packed_file is not None
        print("ORIG_IMG", repr(img.name), img.size[:], "packed" if packed else "file",
              repr(img.filepath)[:80])
        if max(img.size[0], img.size[1]) <= 1024:
            n_skip += 1
            continue
        src = bpy.path.abspath(img.filepath) if img.filepath else ""
        base = os.path.basename(src) or (img.name.replace(" ", "_") + ".png")
        dst = os.path.join(TEXDIR, base)
        f = 1024.0 / max(img.size[0], img.size[1])
        nw = max(1, int(img.size[0] * f)); nh = max(1, int(img.size[1] * f))
        img.scale(nw, nh)
        if os.path.exists(dst):
            os.remove(dst)
        img.save_render(dst)
        img.reload()
        n_regen += 1
        print("TEXREGEN", img.name, "->", dst, (nw, nh))
    except Exception as e:
        n_fail += 1
        print("TEXREGEN_FAIL", img.name, repr(e))
print("TEXREGEN_SUMMARY regen", n_regen, "skip", n_skip, "fail", n_fail)

# --- part 2: v1 work blend inspection (no save)
bpy.ops.wm.open_mainfile(filepath=V1)
print("V1 images:", len(bpy.data.images))
for img in list(bpy.data.images):
    try:
        packed = img.packed_file is not None
        print("V1_IMG", repr(img.name), img.size[:], "packed" if packed else "file",
              repr(img.filepath)[:90])
    except Exception as e:
        print("V1_IMG_FAIL", img.name, repr(e))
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
