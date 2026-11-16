import struct, json, os, sys

HOLD = "/home/hatch/workspace/hold-none-work"
fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail else ""))
    if not cond:
        fails.append(name)

# phone GLB JSON checks
for label, expect_tris_max in (("scarlett", 50000), ("madelyn", 50000)):
    path = os.path.join(HOLD, "phone-glbs", label + "_phone.glb")
    data = open(path, "rb").read()
    clen, ctype = struct.unpack("<II", data[12:20])
    j = json.loads(data[20:20+clen])
    ext = j.get("extensionsUsed", [])
    check(f"{label} phone exists + Meshopt, no Draco",
          os.path.getsize(path) > 0 and "EXT_meshopt_compression" in ext
          and "KHR_draco_mesh_compression" not in ext,
          f"{os.path.getsize(path)} bytes, ext={ext}")
    check(f"{label} phone single action Action.001",
          [a.get("name") for a in j.get("animations", [])] == ["Action.001"],
          str([a.get("name") for a in j.get("animations", [])]))
    check(f"{label} phone has skin", len(j.get("skins", [])) >= 1)

# decoded re-measure (from verify.json)
v = json.load(open(os.path.join(HOLD, "phone-glbs", "verify.json")))
for label, expect_bones in (("scarlett", 1111), ("madelyn", 522)):
    d = v[label]
    check(f"{label} decoded tris < 50k", d["total_tris"] < 50000, str(d["total_tris"]))
    check(f"{label} decoded bones", d["total_bones"] == expect_bones, str(d["total_bones"]))
    check(f"{label} decoded single action 1-72",
          len(d["actions"]) == 1 and d["actions"][0]["frames"] > 70,
          str(d["actions"]))
    check(f"{label} phone_bytes match file",
          d["phone_bytes"] == os.path.getsize(os.path.join(HOLD, "phone-glbs", label + "_phone.glb")),
          str(d["phone_bytes"]))

# profiles
for label in ("scarlett", "madelyn"):
    p = json.load(open(os.path.join(HOLD, "content", "profiles", label + ".json")))
    check(f"{label} profile jiggle defaults",
          p["jiggle"]["stiffness"] == 60 and p["jiggle"]["damping"] == 1.4
          and p["jiggle"]["gravity"] == -9.8,
          str({k: p["jiggle"][k] for k in ("stiffness", "damping", "gravity")}))
    check(f"{label} profile softbody defaults",
          p["softbody"] == {"damping": 0.12, "pressure": 0.8, "stiffness": 12},
          str(p["softbody"]))
    check(f"{label} profile status defaults-only",
          "NOT auto-applied" in p["jiggle"]["status"])
    check(f"{label} profile animation labelled REAL RETARGETED",
          p["animation"]["label"].startswith("REAL RETARGETED"))
    check(f"{label} profile clay fallback stated", "CLAY FALLBACK" in p["skin"])

# menu entries
m = json.load(open(os.path.join(HOLD, "menu", "scarlett-madelyn-entries.json")))
check("menu entries count 2", len(m["entries"]) == 2)
for e in m["entries"]:
    check(f"menu entry {e['name']} deviceOnly, no repo path",
          e.get("deviceOnly") is True and e.get("source") == "device-only"
          and e.get("local") is True and "base" not in e,
          e["file"])
    check(f"menu entry {e['name']} phone file exists",
          os.path.exists(os.path.join(HOLD, "phone-glbs", e["file"])))
    check(f"menu entry {e['name']} profile set", e.get("profile") in ("scarlett", "madelyn"))

# templates
t = json.load(open(os.path.join(HOLD, "templates", "scarlett-madelyn-templates.json")))
check("templates count 3", len(t["templates"]) == 3, str([x["id"] for x in t["templates"]]))
check("templates original note present", "ORIGINAL" in t["notes"])
md = open(os.path.join(HOLD, "templates", "scarlett-madelyn-templates.md")).read()
check("templates MD present + loop structure", "Loop:" in md and "Template 3" in md)

print("RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAILURES: {fails}")
sys.exit(1 if fails else 0)
