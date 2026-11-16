#!/usr/bin/env python3
"""Dump mesh data for sculpt prototyping (no Blender needed after this).
Writes /tmp/sculpt_data.json: basis coords, labia/anus vert sets,
edge adjacency. Run inside Blender, read-only, saves nothing.
"""
import bpy, json
W = "/home/hatch/workspace/pond-boots-work/labia-realism/build"
probe = json.load(open(W + "/probe_pond_pelvis.json"))
tsuyu_probe = probe["original_probe"]["meshes"]["tsuyu"]
tsuyu = bpy.data.objects.get("tsuyu")
me = tsuyu.data
basis = [[v.co.x, v.co.y, v.co.z] for v in me.shape_keys.key_blocks[0].data]
labia_idx = [v["i"] for v in tsuyu_probe["PussySpread_deltas"]["verts"]]
anus_idx = [v["i"] for v in tsuyu_probe["AnusSpread_deltas"]["verts"]]
edges = [[e.vertices[0], e.vertices[1]] for e in me.edges]
print("DUMP: verts=%d edges=%d labia=%d anus=%d" % (len(basis), len(edges), len(labia_idx), len(anus_idx)))
json.dump({"basis": basis, "labia_idx": labia_idx, "anus_idx": anus_idx,
           "edges": edges}, open("/tmp/sculpt_data.json", "w"))
print("DUMP_DONE")
