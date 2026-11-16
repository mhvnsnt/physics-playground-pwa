"""Read-only inspection of work3: for each sim object, print the Cloth
modifier's pin-group name + whether pinning is enabled, the pin group's
weight stats, and Surface Deform binds. Writes to inspect_work3.txt with
explicit flush, so a SIGKILL still leaves a trail.
Usage: blender -b -t 1 -noaudio --python inspect_work3.py"""
import bpy, os

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "inspect_work3.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

log("START inspect_work3")
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "adri_deform_work3.blend"),
                         load_ui=False)
log("OPENED")
for o in bpy.data.objects:
    if o.name.endswith("_sim"):
        for m in o.modifiers:
            if m.type == "CLOTH":
                s = m.settings
                log("CLOTH", o.name, "pin_group=", repr(s.vertex_group_mass),
                    "pin_enabled=", getattr(s, "use_pin", "n/a"),
                    "mass=", s.mass,
                    "collision=", getattr(m, "collision_settings", None) is not None)
        vg = o.vertex_groups.get("pin")
        if vg:
            ws = []
            for v in o.data.vertices:
                try:
                    ws.append(vg.weight(v.index))
                except Exception:
                    ws.append(0.0)
            log("PIN_GROUP", o.name, "n", len(ws),
                "n1", sum(1 for w in ws if w >= 0.99),
                "n0", sum(1 for w in ws if w <= 0.01),
                "mean", round(sum(ws) / len(ws), 4) if ws else 0)
        else:
            log("PIN_GROUP", o.name, "MISSING")
        log("GROUPS", o.name, [g.name for g in o.vertex_groups])
body = bpy.data.objects.get("Adri Mesh")
if body:
    for m in body.modifiers:
        if m.type == "SURFACE_DEFORM":
            log("SD", m.name, "group=", m.vertex_group,
                "is_bound", m.is_bound, "target=", m.target.name if m.target else None)
prop = bpy.data.objects.get("Prop_DoubleEnder")
if prop:
    log("PROP_MODS", [(m.type, m.name) for m in prop.modifiers])
    for m in prop.modifiers:
        if m.type == "COLLISION":
            log("PROP_COLLISION", "thickness_outer=", m.settings.thickness_outer)
log("INSPECT_DONE")
PROG.close()
