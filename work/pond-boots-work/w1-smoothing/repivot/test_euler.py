import bpy, math
from mathutils import Euler, Matrix, Vector

# What does Blender ZYX euler (0, tip, 90deg) actually do?
tip = math.radians(-66.3)
E = Euler((0.0, tip, math.pi/2), "ZYX")
R = E.to_matrix()
print("R applied to +Z (0,0,1):", tuple(round(v,3) for v in R @ Vector((0,0,1))))
print("R applied to +Y (0,1,0):", tuple(round(v,3) for v in R @ Vector((0,1,0))))
print("R applied to +X (1,0,0):", tuple(round(v,3) for v in R @ Vector((1,0,0))))
# chord local (0, 0.069, 0.998)
print("R applied to chord local (0,0.069,0.998):", tuple(round(v,3) for v in R @ Vector((0,0.069,0.998))))
# Now: R_new = Ry_world(Delta) @ R ; convert back to ZYX euler
for Delta_deg in (-2.4, 8.4, 15.7):
    D = math.radians(Delta_deg)
    Ry = Matrix.Rotation(D, 3, Vector((0,1,0)))
    Rn = Ry @ R
    e = Rn.to_euler("ZYX")
    print("Delta %5.1f -> euler ZYX (deg): x=%7.2f y=%7.2f z=%7.2f | recompose err %.2e" % (
        Delta_deg, math.degrees(e.x), math.degrees(e.y), math.degrees(e.z),
        (e.to_matrix() - Rn).to_3x3().max() if hasattr((e.to_matrix()-Rn),'max') else float((e.to_matrix()-Rn).to_3x3()[:][:] and 0)))
    # check chord after R_new
    print("   chord after R_new:", tuple(round(v,3) for v in Rn @ Vector((0,0.069,0.998))))
