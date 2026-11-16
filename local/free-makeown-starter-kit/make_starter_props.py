"""Script-made placeholder props for Jay's private physics sandbox.
NOT finished game props, NOT physics-tested, NOT made in Blender.
Blender is not installed on this VM (checked 2026-11-02), so these are
generated here with plain Python + numpy, exported as OBJ, so Jay can
open them in Blender later and rebuild them properly.
Shapes are generic, non-explicit practice shapes only."""
import numpy as np, os
OUT = os.path.expanduser("~/workspace/free-makeown-starter-kit")
def lathe(profile, segments=32):
    # profile: list of (radius, y)
    verts, faces = [], []
    for r, y in profile:
        for i in range(segments):
            a = 2*np.pi*i/segments
            verts.append((r*np.cos(a), y, r*np.sin(a)))
    for j in range(len(profile)-1):
        for i in range(segments):
            a=j*segments+i; b=j*segments+(i+1)%segments
            c=(j+1)*segments+i; d=(j+1)*segments+(i+1)%segments
            faces.append((a+1,c+1,b+1)); faces.append((b+1,c+1,d+1))
    return verts, faces
def write_obj(name, verts, faces):
    p=os.path.join(OUT,name)
    with open(p,"w") as f:
        f.write(f"# {name} - script-made placeholder, NOT a finished game prop, NOT physics-tested\n")
        for v in verts: f.write(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
        for fc in faces: f.write(f"f {fc[0]} {fc[1]} {fc[2]}\n")
    return p, len(verts), len(faces)
# 1. Simple hand-held rounded shape: lathe capsule profile
prof=[(0.0,-1.0),(0.28,-0.95),(0.35,-0.7),(0.35,0.7),(0.28,0.95),(0.0,1.0)]
print(write_obj("starter-prop-1-rounded-handle.obj", *lathe(prof)))
# 2. Bat shape: tapered, thick end + handle + knob
prof2=[(0.0,-1.0),(0.12,-1.0),(0.12,-0.3),(0.30,0.4),(0.32,0.85),(0.20,1.0),(0.0,1.0)]
print(write_obj("starter-prop-2-bat-shape.obj", *lathe(prof2)))
# 3. Wand shape: thin handle + round head
prof3=[(0.0,-1.0),(0.08,-1.0),(0.08,0.3),(0.22,0.5),(0.26,0.7),(0.20,0.9),(0.0,1.0)]
print(write_obj("starter-prop-3-wand-shape.obj", *lathe(prof3)))
