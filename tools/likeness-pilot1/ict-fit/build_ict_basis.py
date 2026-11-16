"""Build the ICT-FaceKit Light basis NPZ from the cloned repo OBJs.
Reads generic_neutral_mesh.obj (mean) + identity000..099.obj (deltas =
identity - mean, 1-sigma units: sample coefficients are ~N(0,1)) and the
triangle faces from the neutral OBJ. Writes ict_basis.npz
(mean, components [100,26719,3], std=ones(100), faces, models).
Pure numpy — no Blender, no openmesh, no lock needed.
Source: https://github.com/USC-ICT/ICT-FaceKit commit
da5f95a607f5e6b37755b38d3385d7f2853732e5 (Light model, MIT).
"""
import numpy as np, os, json, sys

REPO = os.path.expanduser("~/workspace/likeness-pilot1/ict-facekit")
OUT = os.path.dirname(os.path.abspath(__file__))

def load_obj(path, want_faces=False):
    v, f = [], []
    with open(path) as fh:
        for line in fh:
            if line.startswith("v "):
                v.append([float(x) for x in line.split()[1:4]])
            elif want_faces and line.startswith("f "):
                idx = [int(p.split("/")[0]) - 1 for p in line.split()[1:]]
                for i in range(1, len(idx) - 1):
                    f.append([idx[0], idx[i], idx[i + 1]])
    if want_faces:
        return np.array(v, dtype=np.float64), np.array(f, dtype=np.int32)
    return np.array(v, dtype=np.float64)

mean, faces = load_obj(os.path.join(REPO, "FaceXModel/generic_neutral_mesh.obj"),
                       want_faces=True)
print("mean verts:", mean.shape, "faces:", faces.shape)
print("mean bbox min", np.round(mean.min(0), 3), "max", np.round(mean.max(0), 3))
comps = []
for k in range(100):
    p = os.path.join(REPO, "FaceXModel/identity%03d.obj" % k)
    v = load_obj(p)
    assert v.shape == mean.shape, (k, v.shape, mean.shape)
    comps.append(v - mean)
comps = np.stack(comps)
print("components:", comps.shape, " (delta magnitudes: mean %.4f cm, max %.4f cm)"
      % (float(np.abs(comps).mean()), float(np.abs(comps).max())))
# per-mode RMS (cm) — the effective 1-sigma size of each mode
rms = np.sqrt((comps ** 2).sum(axis=2).mean(axis=1))
print("mode RMS (cm): min %.3f median %.3f max %.3f" %
      (float(rms.min()), float(np.median(rms)), float(rms.max())))
np.savez_compressed(os.path.join(OUT, "ict_basis.npz"),
                    mean=mean.astype(np.float32),
                    components=comps.astype(np.float32),
                    std=np.ones(100, dtype=np.float32),
                    faces=faces,
                    models=np.array(["ICT-FaceKit-Light"]))
with open(os.path.join(OUT, "ict_basis_info.json"), "w") as fh:
    json.dump({"repo": "https://github.com/USC-ICT/ICT-FaceKit",
               "commit": "da5f95a607f5e6b37755b38d3385d7f2853732e5",
               "commit_date": "2020-12-01",
               "licence": "MIT (Copyright 2020 USC Institute for Creative Technologies)",
               "model": "ICT Face Model Light",
               "n_verts": int(len(mean)), "n_faces": int(len(faces)),
               "n_identity_modes": 100,
               "units": "cm (native OBJ units; head ~24.8 wide, ~33.8 tall incl. neck)",
               "axes": "X left-right, Y up, Z forward (nose toward +Z)",
               "chin": "present: lip lowest y -3.873 cm, chin y -10.701 cm (lip->chin 6.83 cm); neck stub to y -19.31 cm",
               "mode_rms_cm": {"min": round(float(rms.min()), 4),
                               "median": round(float(np.median(rms)), 4),
                               "max": round(float(rms.max()), 4)}},
              fh, indent=1)
print("wrote ict_basis.npz + ict_basis_info.json")
