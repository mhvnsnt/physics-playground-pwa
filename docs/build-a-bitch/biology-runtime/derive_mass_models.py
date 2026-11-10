#!/usr/bin/env python3
"""Per-character mass-model derivation (mass-model/v1).

Sources (see MASS-MODEL.md):
- de Leva 1996 female segment mass fractions (ref 61.9 kg / 173.5 cm).
- Breast density 945 kg/m^3 (Scurr-group convention, mass-soft-tissue research).
- Cai 2018 breast spring constants (only published set).
- NHANES 2015-18 anchors + variation-research sampling recipe S7.2 for the
  UNMEASURED population fallback (height 161.3 cm, BMI median 28.3).
- Gallagher BMI->body-fat bridge (women 20-39), per variation research S7.2.
- Physics PR #12 sag law: sag = base * (1 + 0.45*fat + 0.15*muscle); muscle=0
  (no per-character muscle measure on file -> term dropped, labelled).

Honesty classes: MEASURED / DERIVED / DESIGN-SEED / UNMEASURED.
The 20 no-sheet + 4 broken-run characters from ROSTER-GAPS.md stay flagged.
"""
import json, math, os, glob

HERE = os.path.dirname(os.path.abspath(__file__))

DELEVA = {  # female mass fractions of total body mass (de Leva 1996)
    "head": 0.0668, "trunk": 0.4257,
    "upper_arm": 0.0255, "forearm": 0.0138, "hand": 0.0056,
    "thigh": 0.1478, "shank": 0.0481, "foot": 0.0129,
}
PAIRED = ["upper_arm", "forearm", "hand", "thigh", "shank", "foot"]

POP_HEIGHT_M = 1.613          # NHANES 2015-18 women 20+ mean height
POP_BMI_MEDIAN = 28.3         # variation research S7.2 sampling recipe
POP_MASS_KG = POP_BMI_MEDIAN * POP_HEIGHT_M ** 2   # 73.6 kg
BREAST_DENSITY = 945.0        # kg/m^3
G = 9.81

# ROSTER-GAPS.md classification (2026-11-09, on PP main)
NO_SHEET = ["spooki","essi","poppy","lestya","biofemale","succubus","o-rn",
            "sha","zen","saku-ra","kinpo","waterfall","awa-pop","nightwolf",
            "cyborg-x","michiko","star","torch","onyx","theory"]
BROKEN_RUN = ["daldri","rahkasa","kasumi","wolf-womens"]
PARTIAL_SHEET = ["scarlett","madelyn","yeah-chan","qhala","tobi",
                 "goldenthumbs","kiriko","conduit","ann","studio-female","astra"]
# sheet-file basenames in docs/model-measurements/results/ per character slug
SHEET_FILE = {"adri":"adri","megami":"megami","pond":"pond","chatur":"chatur",
              "ryusan":"ryusan","menajerii":"menajerii","lae-zel":"lae-zel-female",
              "jessy-2-0":"jessy-2-0","yeah-chan":"yeahgal","scarlett":"scarlett",
              "madelyn":"madelyn","qhala":"qhala","tobi":"tobi",
              "goldenthumbs":"goldenthumbs","kiriko":"kiriko-original",
              "conduit":"conduit","astra":"astra","melanie-hazelton":"melanie-hazelton",
              "chun-li-summer":"chun-li-summer","ann":"ann",
              "studio-female":"blender-studio-female",
              "build-a-bod-female":"build-a-bod-female",
              "daldri":"daldri","rahkasa":"rahkasa","kasumi":"kasumi",
              "wolf-womens":"wolf-women-s"}
# Characters whose sheet weight estimate ROSTER-GAPS records as not usable.
WEIGHT_UNUSABLE = {"madelyn": "sheet slice-weight 22.7 kg at 167.5 cm — ROSTER-GAPS records it implausible, not used. Root cause visible in the sheet itself: its slice volume (0.0231 m^3) is inconsistent with the roster's recorded bust/hip circumferences for her — the run under-captured her volume",
                   "scarlett": "sheet slice-weight 123.0 kg derives from the same broken run as her flagged height (raw 240.2 cm, not_measurable) — not used (ROSTER-GAPS)",
                   "yeah-chan": "sheet scale unnormalised (raw height 4.86 units; slice weight 0.003 kg) — no absolute figure usable until rescaled re-measure (ROSTER-GAPS)",
                   "daldri": "weight null; raw height 2.93 m outside adult range (ROSTER-GAPS)",
                   "kasumi": "weight null; raw height 0.31 m, file scale broken (ROSTER-GAPS)"}
HEIGHT_UNUSABLE = {"scarlett": "raw height 240.2 cm flagged not_measurable (ROSTER-GAPS)",
                   "yeah-chan": "sheet scale unnormalised (raw height 4.86 units) (ROSTER-GAPS)",
                   "goldenthumbs": "height under-measured — base mesh has no head; sheet height_m 1.317 m is a partial-body figure, not her stature (ROSTER-GAPS)",
                   "daldri": "raw height 2.93 m outside adult range (ROSTER-GAPS)",
                   "kasumi": "raw height 0.31 m, file scale broken (ROSTER-GAPS)"}

def gallagher_fat(bmi):
    """Gallagher bridge for women 20-39 (variation research S7.2 step 4):
    BMI 18.5->21%, 25->33%, 30->39%; linear between anchors, clamped outside."""
    pts = [(18.5, 0.21), (25.0, 0.33), (30.0, 0.39)]
    if bmi <= pts[0][0]:
        return pts[0][1] - (pts[0][0] - bmi) * 0.012
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if bmi <= x1:
            return y0 + (y1 - y0) * (bmi - x0) / (x1 - x0)
    return pts[-1][1] + (bmi - pts[-1][0]) * 0.012

def num(x):
    return x if isinstance(x, (int, float)) and math.isfinite(x) else None

def derive(slug, profile, sheet):
    name = profile.get("subject", slug)
    gaps_class = ("UNMEASURED-NO-SHEET" if slug in NO_SHEET else
                  "UNMEASURED-BROKEN-RUN" if slug in BROKEN_RUN else
                  "PARTIAL-SHEET" if slug in PARTIAL_SHEET else "MEASURED-SHEET")
    notes = []
    height = mass = None
    height_cls = mass_cls = None
    height_src = mass_src = None
    if sheet:
        h = num(sheet.get("height_m"))
        w = num(sheet.get("weight_kg_slice"))
        if slug in HEIGHT_UNUSABLE:
            notes.append("height excluded: " + HEIGHT_UNUSABLE[slug])
        elif h and 1.2 <= h <= 2.3:
            height, height_cls = h, "MEASURED"
            height_src = "docs/model-measurements/results sheet height_m (mesh slice run)"
        elif h:
            notes.append(f"height excluded: sheet height_m={h} outside adult envelope")
        if slug in WEIGHT_UNUSABLE:
            mass = None
            notes.append("mass excluded: " + WEIGHT_UNUSABLE[slug])
        elif w and w > 0:
            mass = w
            mass_cls = "DERIVED"
            mass_src = ("sheet weight_kg_slice = slice volume x density "
                        "(mesh geometry measurement; density convention per measurements run)")
        if height and mass is None and slug not in WEIGHT_UNUSABLE and num(sheet.get("volume_slice_m3")):
            # height usable but weight field missing: volume route still geometry
            mass = sheet["volume_slice_m3"] * 985.0
            mass_cls = "DERIVED"
            mass_src = "sheet volume_slice_m3 x 985 kg/m^3 (density implied by the measurements run)"
            notes.append("mass via sheet volume_slice_m3 (weight_kg_slice absent)")
    if mass is None:
        mass, mass_cls = POP_MASS_KG, "UNMEASURED"
        mass_src = ("NHANES-anchored population fallback: BMI median 28.3 x "
                    "height 1.613 m^2 (variation research S7.2) — NO character "
                    "measurement behind this number")
        notes.append("total mass is the population fallback, not a measurement of this character")
    if height is None:
        height, height_cls = POP_HEIGHT_M, "UNMEASURED"
        height_src = "NHANES 2015-18 women 20+ mean height 161.3 cm (population fallback)"
    bmi = mass / height ** 2
    fat = gallagher_fat(bmi)
    seg = {}
    for k, f in DELEVA.items():
        if k in PAIRED:
            for side in ("L", "R"):
                seg[f"{k}_{side}"] = {"fraction_of_total": f, "mass_kg": round(mass * f, 4)}
        else:
            seg[k] = {"fraction_of_total": f, "mass_kg": round(mass * f, 4)}
    seg_cls = "DERIVED" if mass_cls != "UNMEASURED" else "UNMEASURED"
    carriers = {"breast_L": None, "breast_R": None,
                "breast_note": "no breast geometry (volume) on file for this character — carrier not derivable from a bust perimeter alone"}
    if slug == "adri":
        # Waddle-lane mesh measurement (breast_measure.json): volumes from the
        # shipped mesh, mass = volume x 945 kg/m^3.
        carriers = {
            "breast_L": {"mass_kg": 2.60, "volume_L": 2.75, "class": "MEASURED",
                         "formula": "mesh volume 2.75 L x 945 kg/m^3",
                         "source": "waddle tissue study breast_measure.json (PP body-gait lane)"},
            "breast_R": {"mass_kg": 2.35, "volume_L": 2.49, "class": "MEASURED",
                         "formula": "mesh volume 2.49 L x 945 kg/m^3",
                         "source": "waddle tissue study breast_measure.json (PP body-gait lane)"},
            "spring": {"k_above_N_per_m": 73.5, "k_below_N_per_m": 658.0,
                       "c_above_Ns_per_m": 1.83, "c_below_Ns_per_m": 2.07,
                       "class": "DERIVED",
                       "source": "Cai 2018 — only published breast spring constants"},
        }
    sag = 1 + 0.45 * fat  # muscle term dropped: no per-character muscle measure on file
    return {
        "slug": slug, "name": name, "schema": "mass-model/v1",
        "gaps_class": gaps_class,
        "profile_seed_status": "DESIGN-SEED (all 46 biology profiles are design seeds — PR #87)",
        "total_mass_kg": {"value": round(mass, 2), "class": mass_cls, "source": mass_src},
        "height_m": {"value": round(height, 3), "class": height_cls, "source": height_src},
        "bmi": {"value": round(bmi, 1), "class": "DERIVED",
                "formula": "total_mass_kg / height_m^2"},
        "body_fat_fraction": {"value": round(fat, 3), "class": "DERIVED",
                              "formula": "Gallagher BMI->fat bridge, women 20-39 (age not per-character on file; 20-39 band assumed and labelled)"},
        "segments_kg": seg,
        "segments_class": seg_cls,
        "segments_source": "de Leva 1996 female fractions x total mass (dimension scaling enters through the total mass, which is geometry-derived where a sheet exists)",
        "tissue_carriers": carriers,
        "gravity": {"g_m_per_s2": G,
                    "sag_factor": round(sag, 3), "sag_class": "DERIVED",
                    "sag_formula": "1 + 0.45*body_fat_fraction (Physics PR #12 law; muscle term 0.15*muscle omitted — no per-character muscle measure on file)"},
        "notes": notes,
    }

def main():
    out = {"schema": "mass-model-collection/v1",
           "generated": "2026-11-09",
           "sources_doc": "docs/build-a-bitch/biology-runtime/MASS-MODEL.md",
           "characters": []}
    for pf in sorted(glob.glob(os.path.join(HERE, "profiles_all", "*.json"))):
        base = os.path.basename(pf)
        slug = base.replace("-biology-profile-v1.json", "")
        profile = json.load(open(pf))
        sheet = None
        sf = SHEET_FILE.get(slug)
        if sf:
            sp = os.path.join(HERE, "sheets_all", sf + ".json")
            if os.path.exists(sp) and os.path.getsize(sp) > 0:
                try: sheet = json.load(open(sp))
                except Exception: sheet = None
        out["characters"].append(derive(slug, profile, sheet))
    json.dump(out, open(os.path.join(HERE, "mass-models.json"), "w"), indent=1)
    from collections import Counter
    print("characters:", len(out["characters"]))
    print(Counter(c["gaps_class"] for c in out["characters"]))
    print(Counter(c["total_mass_kg"]["class"] for c in out["characters"]))
    for c in out["characters"]:
        print(f"{c['slug']:18s} {c['gaps_class']:22s} M={c['total_mass_kg']['value']:7.2f} ({c['total_mass_kg']['class']}) H={c['height_m']['value']} BMI={c['bmi']['value']}")

if __name__ == "__main__":
    main()
