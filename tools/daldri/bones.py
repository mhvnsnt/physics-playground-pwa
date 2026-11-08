import bpy, json
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend")
rig=bpy.data.objects['Daldri Rig']
names=[b.name for b in rig.data.bones]
def filt(*keys):
    return [n for n in names if any(k.lower() in n.lower() for k in keys)]
for label,keys in [("breast",("breast",)),("ass/butt",("ass","butt","cheek")),("thigh",("thigh",)),("belly",("belly","abdomen","stomach")),("nipple",("nip",)),("spine/pelvis",("spine","pelvis","hips","hip")),("arm FK",("upper_arm","forearm","hand")),("leg FK",("thigh","shin","foot","toe")),("head",("head","neck"))]:
    print(label, filt(*keys)[:60], "count", len(filt(*keys)))
# control bones (non-DEF) sample for posing: look for names without DEF-, MCH-, ORG-, VIS_
ctrl=[n for n in names if not n.startswith(("DEF-","MCH-","ORG-","VIS_"))]
print("CTRL count", len(ctrl), ctrl[:120])
# body mesh vertex group weights for breast/ass groups: max weight vertices?
body=bpy.data.objects['Daldri Body']
for gname in ["DEF-breast.L","DEF-breast.L.001","AssMain.L","Asscheek.L","DEF-thigh.L"]:
    g=body.vertex_groups.get(gname)
    if g:
        ws=[]
        for v in body.data.vertices:
            for grp in v.groups:
                if grp.group==g.index: ws.append(grp.weight)
        print(gname, "verts", len(ws), "max", max(ws) if ws else 0)
# hidden / visible
vis=[o.name for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
print("visible meshes", len(vis))
print("all mesh names count", len([o for o in bpy.data.objects if o.type=='MESH']))
