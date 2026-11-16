# Test: can the packed UDIM tiles be unpacked to disk so the glTF exporter can read them?
# Original file, read-only intent except unpack writes (local disk only, never a repo).
# Only unpacks images used by the KEPT meshes' materials (body + eye moisture), not all 119.
import bpy, os
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend")
KEEP = {"BG3 Female", "BG3 Eye Moisture"}
used = set()
for ob in bpy.data.objects:
    if ob.name in KEEP and ob.type == 'MESH':
        for m in ob.data.materials:
            if not m or not m.node_tree: continue
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image is not None:
                    used.add(n.image.name)
print("USED_IMAGES", len(used), sorted(used), flush=True)
for name in sorted(used):
    im = bpy.data.images.get(name)
    if im is None: continue
    print("UNPACK_TEST", repr(name), "source", im.source, "has_packed_file", bool(im.packed_file), flush=True)
    if im.packed_file is not None:
        try:
            print("  packed_data_bytes", len(im.packed_file.data), "filepath", im.filepath, flush=True)
        except Exception as e:
            print("  packed_data_err", repr(e), flush=True)
    print("  has_unpack_method", hasattr(im, 'unpack'), flush=True)
    if hasattr(im, 'unpack'):
        try:
            im.unpack(method='USE_LOCAL')
            print("  UNPACK_OK", flush=True)
        except Exception as e:
            print("  UNPACK_FAIL", repr(e), flush=True)
print("UNPACK_TEST_DONE", flush=True)
