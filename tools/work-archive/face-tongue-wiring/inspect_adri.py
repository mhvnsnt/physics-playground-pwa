"""Adri face proof — inspection ONLY (read-only, never saves the source).
Run: blender -b <src> --python inspect_adri.py -- inspect
Prints: objects, armatures, Adri Mesh shape-key names matching facs_*,
blink/jaw/pucker/brow/smile/tongue/eye-look key slider ranges, driver
presence on those keys, mesh vert counts, head world bbox, camera/lights.
"""
import bpy, sys, json

def main():
    print("OBJECTS:")
    for ob in bpy.data.objects:
        print(f"  {ob.type:12s} {ob.name}")
    print("ARMATURES:")
    for ob in bpy.data.objects:
        if ob.type == 'ARMATURE':
            print(f"  {ob.name} bones={len(ob.data.bones)}")
            for b in ('lowerJaw', 'eye.L', 'eye.R', 'tongue01'):
                if b in ob.data.bones:
                    print(f"    bone {b} head={tuple(round(c,4) for c in ob.data.bones[b].head_local)} tail={tuple(round(c,4) for c in ob.data.bones[b].tail_local)}")
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.data.shape_keys:
            sk = ob.data.shape_keys
            print(f"MESH {ob.name} verts={len(ob.data.vertices)} keys={len(sk.key_blocks)}")
            want = ('Blink', 'JawOpen', 'MouthPucker', 'BrowInnerUp', 'BrowOuterUp',
                    'MouthSmile', 'TongueOut', 'EyeLook', 'EyesWide', 'MouthClose')
            for k in sk.key_blocks:
                if any(w in k.name for w in want):
                    print(f"  KEY {k.name} value={k.value} slider=({k.slider_min},{k.slider_max})")
            drv = set()
            if sk.animation_data and sk.animation_data.drivers:
                for d in sk.animation_data.drivers:
                    drv.add(d.data_path)
            print(f"  drivers: {len(drv)} total; blink/jaw/tongue driven:",
                  [p for p in sorted(drv) if any(w in p for w in ('Blink', 'JawOpen', 'TongueOut', 'Smile', 'Pucker', 'Brow'))][:20])
    for ob in bpy.data.objects:
        if ob.type == 'CAMERA':
            print(f"CAMERA {ob.name} loc={tuple(round(c,3) for c in ob.location)} lens={ob.data.lens}")
        if ob.type == 'LIGHT':
            print(f"LIGHT {ob.name} type={ob.data.type} energy={ob.data.energy}")
    print("WORLD:", bpy.data.worlds[0].name if bpy.data.worlds else None)
    print("SCENE fps:", bpy.context.scene.render.fps, "engine:", bpy.context.scene.render.engine)

main()
