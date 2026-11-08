import bpy
src="/home/hatch/workspace/browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend"
bpy.ops.wm.open_mainfile(filepath=src)
new=bpy.data.images.new("Jessy_FlatNormal_FIXED",512,512)
new.generated_color=(0.502,0.502,1.0,1.0)
swapped=0
for mat in bpy.data.materials:
    if mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and 'seamless-human-skin-normal-map' in (n.image.filepath or ''):
                n.image=new; swapped+=1; print("SWAPPED",mat.name,n.name)
print("swapped",swapped)
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/mesh-fix-2026-11-03/jessy_FIXED.blend")
