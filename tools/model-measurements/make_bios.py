import json, os, re, math, glob
RES="~/workspace/model-measurements-work/results"
OUTJ=os.path.expanduser("~/workspace/model-measurements-work/staging/content/profiles")
OUTM=os.path.expanduser("~/workspace/model-measurements-work/staging/docs/bios")
os.makedirs(OUTJ, exist_ok=True); os.makedirs(OUTM, exist_ok=True)
IN=39.3701; KG2LB=2.20462
def ftin(m):
    total=m*IN; ft=int(total//12); inch=total-ft*12; return f"{ft} ft {inch:.1f} in", total
def inches(m): return m*IN
def lbs(kg): return kg*KG2LB
def ok_range(v, lo, hi): return v is not None and lo <= v <= hi
def circ(d, key, lo=0.6, hi=2.0):
    c=d.get(key)
    if not c or not isinstance(c, dict): return None
    p=c.get("perimeter_m")
    if not ok_range(p, lo, hi): return None
    if c.get("width_m") and c["width_m"]>0.75: return None
    return p
def build(label, d, source, note=""):
    h=d.get("height_m"); height_ok=ok_range(h,1.2,2.2)
    bust=circ(d,"bust",0.55,1.45)
    # extra width checks: bust/waist/hip must be torso-only widths
    def width_ok(key, maxw):
        c=d.get(key)
        return c and isinstance(c,dict) and c.get("width_m") and c["width_m"]<=maxw
    if bust and not width_ok("bust",0.55): bust=None
    waist=circ(d,"waist",0.45,1.30)
    if waist and not width_ok("waist",0.50): waist=None
    hip=circ(d,"hip",0.55,1.70)
    if hip and not width_ok("hip",0.70): hip=None
    neck=circ(d,"neck",0.25,0.50)
    if neck and not width_ok("neck",0.25): neck=None
    # waist must be plausible vs bust/hip: if waist > bust+0.25 or waist > hip+0.25, reject waist (landmark wrong)
    if waist and bust and waist >= bust: waist=None
    if waist and hip and waist >= hip: waist=None
    if bust and hip and bust > hip+0.6: pass
    th=d.get("thigh_mid"); thigh=None
    if th and isinstance(th, dict) and ok_range(th.get("perimeter_m"),0.35,0.95): thigh=th["perimeter_m"]
    sh=d.get("shoulder_width_m"); shoulder=sh if ok_range(sh,0.20,0.70) else None
    _ins=d.get("inseam_m"); inseam=_ins if (ok_range(_ins,0.3,1.15) and (not height_ok or _ins<h)) else None
    vol=d.get("volume_slice_m3"); weight=None
    if not height_ok: vol=None
    if ok_range(vol,0.02,0.25):
        central=vol*985.0; lo=vol*950.0; hi=vol*1050.0
        weight={"kg_central":round(central,1),"kg_range":[round(lo,1),round(hi,1)],"lb_central":round(lbs(central)),"lb_range":[round(lbs(lo)),round(lbs(hi))],"volume_m3":round(vol,4)}
    ratios={}
    if bust and waist: ratios["bust_waist"]=round(bust/waist,2)
    if waist and hip: ratios["waist_hip"]=round(waist/hip,2)
    not_meas=[]
    if not height_ok: not_meas.append({"measurement":"height","reason":f"File height {h:.2f} m is outside the 1.2-2.2 m adult range, so the file scale or pose is not a clean standing scale. Raw bounding height is reported, not used as a standing height. Next step: check the file scale and rest pose, then re-measure." if h else "No height in the measurement file."})
    if bust is None: not_meas.append({"measurement":"bust circumference","reason":"Bust slice did not give a clean torso-only loop in this mesh (arms, clothing, or a multi-layer body mesh got in the way). Not guessed."})
    if waist is None: not_meas.append({"measurement":"waist circumference","reason":"Waist slice did not give a clean torso-only loop, or the waist value was larger than bust/hip by more than expected, which points to a wrong landmark. Not guessed."})
    if hip is None: not_meas.append({"measurement":"hip circumference","reason":"Hip slice did not give a clean torso-only loop in this mesh. Not guessed."})
    if neck is None: not_meas.append({"measurement":"neck circumference","reason":"Neck slice did not give a clean loop in this mesh. Not guessed."})
    if thigh is None: not_meas.append({"measurement":"thigh circumference","reason":"Mid-thigh slice did not give a clean per-leg loop in this mesh (leg groups are merged with the pelvis in this file). Not guessed."})
    if shoulder is None: not_meas.append({"measurement":"shoulder width","reason":"Shoulder bone heads in this file sit near the spine, so bone distance is not shoulder width, and the shoulder slice merges with the arms. Not guessed."})
    if inseam is None: not_meas.append({"measurement":"inseam","reason":"Hip-to-ankle bone distance was outside the plausible range or the ankle bone was not found. Not guessed."})
    if weight is None:
        if not height_ok: not_meas.append({"measurement":"weight estimate","reason":"Height scale in this file is not reliable (outside 1.2-2.2 m), so volume and weight from that same scale would not be honest either. Weight is owed after the scale/pose is fixed and the file is re-measured."})
        elif vol == 0.0: not_meas.append({"measurement":"weight estimate","reason":"Volume integration was skipped in the fast measurement run for this large blend to keep the run inside the time limit. Weight is owed in a follow-up volume-only run. Not guessed."})
        else: not_meas.append({"measurement":"weight estimate","reason":"Body volume from mesh slices was outside the 0.02-0.25 m3 range, so a weight estimate from it would not be honest. Not guessed."})
    meas={}
    if height_ok:
        f,tot=ftin(h); meas["height"]={"feet_inches":f,"inches":round(tot,1),"cm":round(h*100,1),"method":"Body mesh bounding height in the file, feet to top of head, in a standing rest pose."}
    if bust: meas["bust_circumference_inches"]=round(inches(bust),1)
    if waist: meas["waist_circumference_inches"]=round(inches(waist),1)
    if hip: meas["hip_circumference_inches"]=round(inches(hip),1)
    if neck: meas["neck_circumference_inches"]=round(inches(neck),1)
    if thigh: meas["thigh_circumference_inches"]=round(inches(thigh),1)
    if shoulder: meas["shoulder_width_inches"]=round(inches(shoulder),1)
    if inseam: meas["hip_to_ankle_inches"]=round(inches(inseam),1)
    profile={
        "name": label,
        "character_note": "Fictional character. These are model-geometry estimates for simulation realism, not real-person medical data and not a weighed scale reading.",
        "measurement_source": source,
        "measurement_source_note": note,
        "scale_note": d.get("scale_note",""),
        "mesh_objects_used": d.get("mesh_objects_used",[]),
        "measurements": meas,
        "ratios": ratios,
        "ratio_formulas": {"bust_waist": "bust circumference divided by waist circumference", "waist_hip": "waist circumference divided by hip circumference"},
        "weight_estimate": weight,
        "weight_method": "Body volume measured from mesh cross-section slices, multiplied by a standard human body density range of 950 to 1050 kilograms per cubic metre (central value 985). This is an estimate from the mesh, not a scale reading. Allow about plus or minus 20 percent for the mesh method on top of the density range, because stylised meshes, multi-layer body meshes, and arms excluded from some slices all shift the volume.",
        "not_measurable": not_meas,
        "raw": {"height_m": h, "bust_m": d.get("bust",{}).get("perimeter_m") if isinstance(d.get("bust"),dict) else None, "waist_m": d.get("waist",{}).get("perimeter_m") if isinstance(d.get("waist"),dict) else None, "hip_m": d.get("hip",{}).get("perimeter_m") if isinstance(d.get("hip"),dict) else None, "volume_slice_m3": vol}
    }
    return profile
def md_text(label, p):
    L=[]
    L.append(f"# {label} — measurements from the model itself")
    L.append("")
    L.append("Plain note: this character is fictional. These numbers are measured from the 3D model's own geometry, for simulation realism in Physique Lab. They are not real-person medical data, and the weight is an estimate from mesh volume, not a weighed scale reading.")
    L.append("")
    L.append(f"Measured from: `{p['measurement_source']}`")
    if p['measurement_source_note']: L.append(p['measurement_source_note'])
    if p['measurement_source'].lower().endswith('.glb'): L.append("Note: the source measured here is a phone GLB copy, not the original blend, so the mesh is sparser and volume/weight may read low. The original blend, where one exists, should be re-measured for a fuller weight estimate.")
    if p['raw'].get("height_m") and p['raw']["height_m"] < 0.5: L.append(f"Note: this file stores the mesh at only {p['raw']['height_m']:.3f} metres as imported, about 1/37 of a normal adult height, so its scale factor is missing or wrong. No measurement from this file is used as-is; a re-measure from the original file at correct scale is owed.")
    if label == "Lae'zel FUTA": L.append("Note: the body mesh list for this run includes the high footwear mesh, so the height above includes boot height. Barefoot height would be a little less.")
    if label == "Daldri": L.append("Note: the original file stores Daldri lying flat (head-to-toe along local Y, not Z-up). A working copy was rotated to Z-up on 2026-11-03 (original untouched, parents cleared, rotated 90 degrees about X, head verified at the top at Z 2.80 m), and re-measured with world-space bone landmarks. The rotated copy still measures 2.93 metres tall as stored, with bust 2.14 m and waist 2.31 m slices that merge with the arms in this A-pose file, so no circumference, height, or weight is published from it: the file's stored scale is not verified, and no scale factor is invented here. Next step: find the intended scale from the creator's page or file notes (or a verified reference height for this character) and re-measure at that scale, with arms separated from the torso slices. No number is guessed in the meantime.")
    if label in ("Pond","Ryusan","Tobi","Megami","Chatur"): L.append("Note: measured from a gltfpack-decoded copy of the original GLB, because the original uses Meshopt compression that this Blender build cannot load directly (missing libmeshoptimizer.so). The geometry is the same mesh; gltfpack warned that repacking quantized geometry may add a small quantization error, so treat these numbers as close, not exact to the millimetre.")
    if label == "GoldenThumbs": L.append("Note: this base mesh has no head in the file, so the height above is feet to neck, under-measured, and volume/weight are underestimates. A headed version is owed for a true height.")
    acc=[n for n in p['mesh_objects_used'] if any(a in n.lower() for a in ["necklace","pantie","pastie","bra","pants","suit","harness","swimsuit","costume","jeans","warmers","afro"])]
    if acc: L.append(f"Note: the body mesh list for this run also included small accessory meshes ({', '.join(acc)}). They may add a small amount to bust/hip, so treat those two numbers as upper estimates.")
    L.append(f"Scale note: {p['scale_note']}")
    L.append(f"Body mesh used: {', '.join(p['mesh_objects_used']) if p['mesh_objects_used'] else 'none found'}")
    L.append("")
    L.append("## Measurements (American units first)")
    L.append("")
    m=p['measurements']
    if "height" in m:
        L.append(f"- Height: {m['height']['feet_inches']} ({m['height']['cm']:.1f} cm for reference only)")
        if m['height']['cm'] < 145: L.append("  - Note: this file stores the character at a short scale (under 4 ft 9 in). The numbers above are at that stored scale, so they read small in absolute terms, but the proportions and ratios are scale-free.")
        if m['height']['cm'] > 200: L.append("  - Note: this file stores the character at a tall scale (over 6 ft 7 in). The numbers above are at that stored scale.")
    else: L.append("- Height: not measurable from this mesh (see below)")
    for key, txt in [("bust_circumference_inches","Bust"),("waist_circumference_inches","Waist"),("hip_circumference_inches","Hip"),("neck_circumference_inches","Neck"),("thigh_circumference_inches","Thigh"),("shoulder_width_inches","Shoulder width"),("hip_to_ankle_inches","Hip to ankle length (rig distance, not a tape inseam)")]:
        if key in m: L.append(f"- {txt}: {m[key]:.1f} inches")
    L.append("")
    L.append("## Ratios")
    L.append("")
    if p['ratios']:
        if "bust_waist" in p['ratios']: L.append(f"- Bust-waist ratio: {p['ratios']['bust_waist']:.2f} (bust divided by waist)")
        if "waist_hip" in p['ratios']: L.append(f"- Waist-hip ratio: {p['ratios']['waist_hip']:.2f} (waist divided by hip)")
    else: L.append("- No ratio could be worked out honestly from the measurements above.")
    L.append("")
    L.append("## Weight estimate")
    L.append("")
    if p['weight_estimate']:
        w=p['weight_estimate']; L.append(f"- About {w['lb_central']} pounds ({w['kg_central']:.1f} kg). Density range gives {w['lb_range'][0]}-{w['lb_range'][1]} pounds ({w['kg_range'][0]:.1f}-{w['kg_range'][1]:.1f} kg).")
        L.append("- Method: body volume measured from mesh cross-section slices, times a standard human body density range of 950 to 1050 kilograms per cubic metre (central value 985). Allow about plus or minus 20 percent on top of that for the mesh method itself, because stylised meshes, multi-layer body meshes, and arms in some slices all shift the volume. This is not a scale reading.")
        L.append(f"- Mesh volume used: {w['volume_m3']} cubic metres.")
    else: L.append("- Weight estimate: not measurable from this mesh (see below).")
    L.append("")
    L.append("## Not measurable from this mesh")
    L.append("")
    if p['not_measurable']:
        for n in p['not_measurable']: L.append(f"- {n['measurement']}: {n['reason']}")
    else: L.append("- None — every measurement above was measured from this mesh.")
    L.append("")
    L.append("## How these numbers were measured, in plain language")
    L.append("")
    L.append("- Bust: the widest cross-section around the chest, at the chest bone height, measured as a loop around the body mesh only, arms left out.")
    L.append("- Waist: the narrowest cross-section between the chest and the hips, found by checking slices across that whole band and taking the smallest clean loop.")
    L.append("- Hip: the widest cross-section around the hips and buttocks, found by checking slices across the hip band and taking the largest clean loop.")
    L.append("- Height: feet to top of head on the body mesh, in a standing rest pose.")
    L.append("- Hip to ankle length: hip bone height minus ankle bone height, from the model's own rig. This is a rig distance, not a fashion tape inseam (which starts at the crotch, below the hip bone), so it reads longer than a tape inseam.")
    L.append("- Research basis, summarised: standard body measurement points (bust at the fullest chest point, waist at the natural waistline, hip at the widest buttock point) as used in standard anthropometry guides; waist-hip ratio is waist divided by hip, with lower ratios generally in the commonly cited healthy range for women (around 0.85 or below in World Health Organization guidance) — that range is a general health reference for real people, not a target for a fictional model; body volume and density estimation follows the standard approach of volume times density, with human body density near that of water (about 985 kilograms per cubic metre on average, ranging roughly 950 to 1050 depending on body fat and muscle). Sources named, not copied at length: World Health Organization waist circumference and waist-hip ratio guidance, standard anthropometry measurement practice, and standard body density references.")
    L.append("")
    return "\n".join(L)
sources=json.load(open(os.path.expanduser("~/workspace/model-measurements-work/sources.json")))
by_label={e["label"]:e for e in sources}
count=0
for fp in sorted(glob.glob(os.path.expanduser(RES+"/*.json"))):
    d=json.load(open(fp))
    if "error" in d:
        label=d["label"]; slug=re.sub(r'[^a-z0-9]+','-',label.lower()).strip('-')
        src=by_label.get(label,{}).get("source",d.get("source","")); note=by_label.get(label,{}).get("note","")
        prof={"name":label,"character_note":"Fictional character. These are model-geometry estimates for simulation realism, not real-person medical data and not a weighed scale reading.","measurement_source":src,"measurement_source_note":note,"measurements":{},"ratios":{},"weight_estimate":None,"not_measurable":[{"measurement":"all measurements","reason":f"Measurement run found no body mesh to measure ({d['error']}). Next step: get a clean body mesh for this character (for Wolf women's, a proper fresh Rigify fit is owed — the werewolf-rig reuse was rejected and the phone copy is skinless/partial), then re-run the measurement script. No number is guessed in the meantime."}]}
        json.dump(prof, open(os.path.join(OUTJ,slug+".json"),"w"), indent=2)
        open(os.path.join(OUTM,slug+".md"),"w").write(f"# {label} — measurements from the model itself\n\nPlain note: this character is fictional. These numbers are measured from the 3D model's own geometry, for simulation realism in Physique Lab. They are not real-person medical data, and the weight is an estimate from mesh volume, not a weighed scale reading.\n\nMeasured from: `{src}`\n{note}\n\n## Status: not measurable from this file\n\nMeasurement run found no body mesh to measure ({d['error']}). Next step: get a clean body mesh for this character, then re-run the measurement script. No number is guessed in the meantime.\n")
        print("PLACEHOLDER", label, d["error"]); continue
    label=d["label"]; src=by_label.get(label,{}).get("source",d.get("source","")); note=by_label.get(label,{}).get("note","")
    p=build(label,d,src,note)
    slug=re.sub(r'[^a-z0-9]+','-',label.lower()).strip('-')
    json.dump(p, open(os.path.join(OUTJ,slug+".json"),"w"), indent=2)
    open(os.path.join(OUTM,slug+".md"),"w").write(md_text(label,p))
    print(label, "->", slug, "height", p["measurements"].get("height"), "bust/waist/hip", p["measurements"].get("bust_circumference_inches"), p["measurements"].get("waist_circumference_inches"), p["measurements"].get("hip_circumference_inches"), "ratios", p["ratios"], "weight_lb", p["weight_estimate"]["lb_central"] if p["weight_estimate"] else None, "not_meas", len(p["not_measurable"]))
    count+=1
print("bios",count)
