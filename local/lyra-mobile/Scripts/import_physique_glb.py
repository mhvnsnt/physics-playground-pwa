"""Unreal Editor Python (UE 5.8, Python Editor Script Plugin on): import Physique Lab GLBs that came out of
official Blender 5.2 (tools/blender5/bake_and_export.py) into /Game/PhysiqueLab/Characters/<Name>.
Run from the Editor: File > Execute Python Script, or
  UnrealEditor PhysiqueLabMobile.uproject -run=pythonscript -script="Scripts/import_physique_glb.py <glb> [<glb>...]"
Uses UE's stock Interchange glTF importer via AssetImportTask. Keeps each character on its own skeleton
(no forced Manny skeleton); IK retargeting to Manny/Quinn is a separate IK Rig/IK Retargeter step
(docs/ik-retarget-map.json). NOT run yet: no Unreal Editor is available on the Linux box (see docs/UNREAL-LYRA-LANE.md)."""
import os, sys, unreal
def run(paths):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    tasks = []
    for p in paths:
        name = os.path.splitext(os.path.basename(p))[0]
        t = unreal.AssetImportTask()
        t.filename = os.path.abspath(p)
        t.destination_path = f"/Game/PhysiqueLab/Characters/{name}"
        t.automated = True; t.replace_existing = True; t.save = True
        tasks.append(t)
    tools.import_asset_tasks(tasks)
    for t in tasks:
        unreal.log(f"PHYSIQUE_IMPORT {t.filename} -> {list(t.imported_object_paths)}")
if __name__ == "__main__":
    run(sys.argv[1:])
