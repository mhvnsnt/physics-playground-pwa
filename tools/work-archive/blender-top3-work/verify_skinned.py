import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/blender-top3-work/golden-thumbs-skinned.blend")
char = bpy.data.objects.get("Character")
print("PARENT", char.parent.name if char.parent else None)
print("VGROUPS", len(char.vertex_groups))
nonempty = 0
for g in char.vertex_groups:
    n = sum(1 for v in char.data.vertices for el in v.groups if el.group == g.index and el.weight > 0)
    if n > 0:
        nonempty += 1
weighted = sum(1 for v in char.data.vertices if len(v.groups) > 0)
print("NONEMPTY_GROUPS", nonempty)
print("WEIGHTED_VERTS", weighted, "OF", len(char.data.vertices))
# top groups by vert count
tops = []
for g in char.vertex_groups:
    n = sum(1 for v in char.data.vertices for el in v.groups if el.group == g.index and el.weight > 0)
    tops.append((n, g.name))
tops.sort(reverse=True)
print("TOP_GROUPS", tops[:10])
