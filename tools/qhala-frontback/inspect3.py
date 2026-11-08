import bpy, re
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_v03.blend")
rig = bpy.data.objects['qhala_rig']
names = [b.name for b in rig.pose.bones]
# hand finger bones: print all bones containing hand or single-digit segments near hand
for n in names:
    if re.search(r'hand', n, re.I) and ('fk' in n or 'ik' in n or 'tweak' in n):
        print("HAND", n)
# find bones parented under bip_hand_fk_l
hand = rig.pose.bones.get('bip_hand_fk_l')
def kids(pb, d=0):
    for c in pb.children:
        print("  "*d + "CHILD", c.name)
        if d < 3: kids(c, d+1)
if hand: kids(hand)
for a in bpy.data.actions:
    print("ACTION", a.name)
    try:
        for layer in a.layers:
            for strip in layer.strips:
                ch = strip.channelbag
                print("  strip", strip.type, "fcurves", len(ch.fcurves) if ch else 0)
                paths = set()
                for fc in ch.fcurves:
                    m = re.search(r'"([^"]+)"', fc.data_path)
                    paths.add(m.group(1) if m else fc.data_path)
                print("  keyed:", sorted(paths))
    except Exception as e:
        print("  action read err", e)
sc = bpy.context.scene
print("FRAMES:", sc.frame_start, sc.frame_end, sc.render.fps, "ENGINE:", sc.render.engine, "RES:", sc.render.resolution_x, sc.render.resolution_y)
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        print("SK_OBJ", o.name, [k.name for k in o.data.shape_keys.key_blocks])
    if o.type=='MESH':
        print("MESH", o.name, "dims", tuple(round(v,3) for v in o.dimensions))
