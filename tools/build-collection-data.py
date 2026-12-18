#!/usr/bin/env python3
"""Build the PWA collection data files from an intake batch manifest.

The wiring contract (model-intake SETUP.md): read batch2-manifest.json,
never hardcode the item list. This script is the generator behind
content/props.json, content/scenes.json and their precached -data.js
twins (window.PROPS_DATA / window.SCENES_DATA, same convention as
content/models-data.js).

Usage:
  python3 tools/build-collection-data.py <batch2-manifest.json> <repo-root>

Only manifest entries with status "downloaded" are emitted. Physics
classes follow SETUP.md's spawn groups; solver profiles live here (one
place) so the Lab and the data can never drift apart. Scene -> piece
pairings are stage dressing choices and also live here.
"""
import json
import pathlib
import sys

SOLVER_PROFILES = {
    "rigid": {
        "solver": "Rapier dynamic rigid body, box collider from bounding box",
        "profile": {"density": 600, "friction": 0.7, "restitution": 0.08,
                    "linearDamping": 0.05, "angularDamping": 0.4},
    },
    "soft": {
        "solver": "Rapier dynamic body with soft solver profile (low density, "
                  "high damping, springy restitution). Deformable XPBD proxy "
                  "is a follow-up; pillows double as cloth-like drape tests.",
        "profile": {"density": 220, "friction": 0.9, "restitution": 0.32,
                    "linearDamping": 1.1, "angularDamping": 1.6},
    },
    "container": {
        "solver": "Rapier rigid shell + fluid-fill proxy point (pairs with "
                  "the Funnel lab's fluid matrix)",
        "profile": {"density": 380, "friction": 0.5, "restitution": 0.15,
                    "linearDamping": 0.1, "angularDamping": 0.6, "fluidProxy": True},
    },
    "fracture": {
        "solver": "Rapier rigid until impact force passes breakImpulse, then "
                  "fracture swap to shards. The two ceramics are a matched "
                  "threshold-comparison pair.",
        "profile": {"density": 520, "friction": 0.6, "restitution": 0.05,
                    "linearDamping": 0.05, "angularDamping": 0.4},
    },
}
GROUP_LABELS = {"rigid": "Rigid", "soft": "Soft", "container": "Container", "fracture": "Fracture"}
BREAK_IMPULSE = {"ceramic_vase_01": 6, "antique_ceramic_vase_01": 9}
LABELS = {
    "dining_table": "Dining Table", "dining_chair_02": "Dining Chair 02",
    "barrel_03": "Barrel 03", "Rockingchair_01": "Rocking Chair 01",
    "brass_vase_01": "Brass Vase 01", "Sofa_01": "Sofa 01",
    "ArmChair_01": "Armchair 01", "GothicBed_01": "Gothic Bed 01",
    "throw_pillows_01": "Throw Pillows 01", "bleach_bottle": "Bleach Bottle",
    "ceramic_vase_01": "Ceramic Vase 01",
    "antique_ceramic_vase_01": "Antique Ceramic Vase 01",
    "outdoor_table_chair_set_01": "Outdoor Table + Chair Set",
    "large_castle_door": "Large Castle Door",
    "modular_chainlink_fence": "Modular Chainlink Fence",
    "brown_photostudio_02": "Brown Photo Studio",
    "blue_photo_studio": "Blue Photo Studio",
    "abandoned_games_room_01": "Abandoned Games Room",
    "art_studio": "Art Studio", "ballroom": "Ballroom",
    "autumn_park": "Autumn Park", "alps_field": "Alps Field",
    # W19 (CEILING) — rooms/props lane, 2026-11-16
    "painted_wooden_nightstand": "Painted Wooden Nightstand",
    "modern_coffee_table_01": "Modern Coffee Table 01",
    "side_table_01": "Side Table 01", "ornate_mirror_01": "Ornate Mirror 01",
    "potted_plant_01": "Potted Plant 01",
    "wooden_bookshelf_worn": "Wooden Bookshelf (Worn)",
    "dishware_mug_a01": "Mug (GSO scan)", "dishware_bowl_a01": "Bowl (GSO scan)",
    "dishware_cup_tea_a01": "Tea Cup (GSO scan)",
    "dishware_glass_8oz_a01": "Glass 8oz (GSO scan)",
    "dishware_plastic_smallPlate_a01": "Small Plate (GSO scan)",
    "food_beverage_beerBottle_a01": "Beer Bottle (GSO scan)",
    # L6c (CEILING) — rooms beyond 5, 2026-11-17
    "drawer_cabinet": "Drawer Cabinet",
    "modern_ceiling_lamp_01": "Modern Ceiling Lamp 01",
    "potted_plant_04": "Potted Plant 04",
    "sofa_02": "Sofa 02",
    "coffee_table_round_01": "Coffee Table (Round) 01",
    "modern_wooden_cabinet": "Modern Wooden Cabinet",
    "painted_wooden_cabinet_02": "Painted Wooden Cabinet 02",
    "street_lamp_01": "Street Lamp 01",
    "modular_street_seating": "Modular Street Seating",
    "rollershutter_door": "Rollershutter Door",
    "Shelf_01": "Shelf 01",
    "GothicCabinet_01": "Gothic Cabinet 01",
    "Barrel_01": "Barrel 01",
    "hanging_industrial_lamp": "Hanging Industrial Lamp",
}
SPARES = {"Rockingchair_01", "brass_vase_01"}
SCENE_ORDER = ["brown_photostudio_02", "blue_photo_studio", "art_studio",
               "abandoned_games_room_01", "ballroom", "autumn_park", "alps_field"]
SCENE_PIECES = {
    "art_studio": ["outdoor_table_chair_set_01"],
    "ballroom": ["large_castle_door"],
    "autumn_park": ["outdoor_table_chair_set_01", "modular_chainlink_fence"],
    "alps_field": ["modular_chainlink_fence"],
}


def norm_class(raw):
    raw = (raw or "").lower()
    if "fracture" in raw:
        return "fracture"
    if "container" in raw:
        return "container"
    if "soft" in raw or "cloth" in raw:
        return "soft"
    return "rigid"


def base_entry(it):
    return {
        "name": it["name"],
        "label": LABELS.get(it["name"], it["name"]),
        "author": it.get("author", ""),
        "license": (it.get("license") or "") + " (Poly Haven)" if it.get("source") == "Poly Haven" else it.get("license", ""),
        "source_url": it.get("source_url", ""),
        "intended_test": it.get("intended_test", ""),
    }


def main():
    manifest_path, root = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    items = json.loads(manifest_path.read_text())["items"]
    props, scenes, pieces = [], [], []
    for it in items:
        if it.get("status") != "downloaded":
            continue
        cat = it.get("category")
        if cat == "prop":
            e = base_entry(it)
            e["file"] = f"content/props/{it['name']}.glb"
            e["physics_class"] = norm_class(it.get("physics_class"))
            if "cloth" in (it.get("physics_class") or ""):
                e["tags"] = ["cloth-like"]
            if it["name"] in SPARES:
                e["spare"] = True
            if it["name"] in BREAK_IMPULSE:
                e["breakImpulse"] = BREAK_IMPULSE[it["name"]]
            props.append(e)
        elif cat == "other" and it.get("physics_class") == "environment":
            e = base_entry(it)
            hdr = next(f["file"] for f in it["files"] if f["file"].endswith(".hdr"))
            e["hdr"] = "content/environments/" + pathlib.Path(hdr).name
            e["pieces"] = SCENE_PIECES.get(it["name"], [])
            scenes.append(e)
        elif cat == "other":
            e = base_entry(it)
            e["file"] = f"content/scenes/pieces/{it['name']}.glb"
            pieces.append(e)
    class_rank = {"rigid": 0, "soft": 1, "container": 2, "fracture": 3}
    props.sort(key=lambda e: class_rank[e["physics_class"]])  # stable: keeps manifest order within a class
    scenes.sort(key=lambda e: SCENE_ORDER.index(e["name"]) if e["name"] in SCENE_ORDER else 99)
    groups = [{"class": c, "label": GROUP_LABELS[c], **SOLVER_PROFILES[c]}
              for c in ("rigid", "soft", "container", "fracture")]
    gen = "batch2-manifest.json (model-intake) via tools/build-collection-data.py — do not hand-edit"
    props_doc = {"generated_from": gen, "groups": groups, "props": props}
    scenes_doc = {"generated_from": gen, "scenes": scenes, "pieces": pieces}
    out = root / "content"
    (out / "props.json").write_text(json.dumps(props_doc, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    (out / "scenes.json").write_text(json.dumps(scenes_doc, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    (out / "props-data.js").write_text(
        "/* generated from content/props.json — do not hand-edit. */\nwindow.PROPS_DATA = "
        + json.dumps(props_doc, indent=2, ensure_ascii=False) + ";\n")
    (out / "scenes-data.js").write_text(
        "/* generated from content/scenes.json — do not hand-edit. */\nwindow.SCENES_DATA = "
        + json.dumps(scenes_doc, indent=2, ensure_ascii=False) + ";\n")
    print(f"props={len(props)} scenes={len(scenes)} pieces={len(pieces)}")


if __name__ == "__main__":
    main()
