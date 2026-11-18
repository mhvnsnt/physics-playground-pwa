#!/usr/bin/env python3
"""Generate docs/build-a-bitch/body-physics/wiring/<model>.json from the
SquishyFX presets. Deterministic: re-running it on unchanged presets gives
identical files. Gaps are RECORDED, never silently filled.
Zone-source rules (from the presets themselves + the SquishyFX lane):
- glutes with no butt bone -> pelvis/thigh region mask (Adri/Kiriko/v25/Megami).
- belly with no dedicated bone anywhere -> abdomen region mask.
"""
import json, os

INV = os.path.expanduser("~/workspace/_owner-fixes-20261117/stream-d/inventory")
OUT = os.path.expanduser("~/workspace/_owner-fixes-20261117/stream-d/payload/docs/build-a-bitch/body-physics/wiring")
MODELS = ["adri", "kiriko", "megami-served", "megami-v25", "vielra", "mae-okyra", "daree"]

# zones the unified layer expects per model (soft-tissue coverage); a missing
# one is a GAP in the wiring file, not an invented zone.
EXPECTED = {
    "adri": ["breasts_L", "breasts_R", "thighs", "belly", "glutes", "face_cheek_R"],
    "kiriko": ["breasts", "belly", "glutes", "thighs", "face_cheek_R"],
    "megami-served": ["breasts", "belly", "glutes", "thighs"],
    "megami-v25": ["breasts", "chest", "glutes", "thighs", "belly"],
    "vielra": ["breasts_L", "breasts_R", "thighs", "glutes", "belly", "face_cheek_R"],
    "mae-okyra": ["glutes", "belly", "face_cheek_R", "breasts", "thighs"],
    "daree": ["breasts_L", "breasts_R", "thighs", "glutes", "belly", "face_cheek_R"],
}

for m in MODELS:
    d = json.load(open(f"{INV}/preset-{m}.json"))
    zones = d.get("zones", [])
    zone_names = [z.get("zone") for z in zones]
    coll = d.get("collision", {})
    tongue = d.get("tongue", {})
    gaps = []
    for want in EXPECTED[m]:
        if want not in zone_names:
            gaps.append({
                "zone": want,
                "gap": "no zone in preset — layer does not invent one; "
                       "SquishyFX lane to add from bone weights / region mask",
                "rule_if_added": ("pelvis/thigh region mask (no butt bone on this model)"
                                  if want == "glutes" else
                                  "abdomenLower/Upper region mask (belly has no dedicated bone anywhere)"
                                  if want == "belly" else
                                  "bone weights of the zone's own bones"),
            })
    if "fsmp" not in d:
        gaps.append({"subsystem": "fsmp",
                     "gap": "no fsmp block in preset — FSMP bone chains not configured; "
                            "bone chains run on JiggleEngine alone until a per-model FSMP XML + assets exist"})
    if "bone" not in d:
        gaps.append({"subsystem": "jiggle-bone-tuning",
                     "gap": "no bone block in preset — JiggleEngine runs on defaults "
                            "(stiffness 60, damping 1.4); per-model tuning not yet measured"})
    if (tongue.get("status", "") or "").startswith("BLOCKED"):
        gaps.append({"subsystem": "tongue",
                     "gap": "tongue BLOCKED in preset: " + tongue.get("status", "")[:160]})
    wiring = {
        "schema": "body-physics-wiring/v1",
        "model": m,
        "generated_from": f"docs/build-a-bitch/squishyfx/presets/{m}.json",
        "generated_by": "stream-d gen_wiring.py (deterministic; re-run on preset change)",
        "layer": "lab/core/body-physics.js (BodyPhysics.attach)",
        "subsystems": {
            "squishyfx": {"status": "attached", "zones": zone_names,
                          "zone_detail": [{k: z.get(k) for k in
                                           ("zone", "source", "preset", "stiffness", "damping",
                                            "mass", "maxDispMm", "slapAmp") if k in z} for z in zones]},
            "jiggle": {"status": "attached-via-squishyfx",
                       "tuning": ("preset" if "bone" in d else "defaults"),
                       "bone_block": d.get("bone")},
            "fsmp": {"status": ("configured" if "fsmp" in d else "not-configured"),
                     "xml": (d.get("fsmp", {}) or {}).get("xml"),
                     "licence": "GPL-3.0 (w10/LICENSE) where configured"},
            "xpbd": {"status": "attached-via-adapter",
                     "module": coll.get("module"),
                     "core": coll.get("core"),
                     "preset_status": (coll.get("status") or "")[:200],
                     "capsules": len(coll.get("capsules", {}) or {}),
                     "filter_pairs": len(coll.get("filter_pairs", []) or []),
                     "self_collision": (coll.get("xpbd") or {}).get("self_collision"),
                     "known_gaps": coll.get("known_gaps")},
            "tongue": {"status": (tongue.get("status") or "")[:200],
                       "solver": (tongue.get("solver") or "")[:120] if isinstance(tongue.get("solver"), str) else tongue.get("solver")},
            "containment": {"status": "pending-stream-b",
                            "note": "Adri cleft pip-out defect #1: layer exposes the pin mechanism "
                                    "(opts.containment); Stream B supplies the measured region. "
                                    "No region is configured until B measures it."},
        },
        "gaps": gaps,
        "licence_notes": {
            "fsmp": "GPL-3.0 with LICENSE carried in docs/build-a-bitch/ceiling/w10/",
            "preset": (d.get("licence") or d.get("note") or "")[:200],
        },
    }
    with open(f"{OUT}/{m}.json", "w") as f:
        json.dump(wiring, f, indent=1, sort_keys=False)
        f.write("\n")
    print(m, "zones:", len(zone_names), "gaps:", len(gaps))
print("wrote", OUT)
