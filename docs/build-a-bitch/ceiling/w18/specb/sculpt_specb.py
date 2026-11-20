"""L4c Spec B — anatomical sculpt displacement fields (original code).

Clean-room: every delta below is computed from the model's OWN measured
joint data — the W17 fans JSONs (joint centre, hinge axis, limb direction,
transition-zone axial/radial extents, rest-vs-bent cross-section areas) plus
measurements taken live from the mesh at capture time (rest cross-section
radius vs posed cross-section radius per vertex). No paid-product deltas,
no copied shapes, no ZBrush source: the five Spec B categories and the
staged/keyed driver *ideas* are public behaviour of the paid reference
(Ultimate Natural Bend Morphs, $29.95, DAZ store — methods reference only).

Method, per hinge joint (knee/elbow, and by extension thigh/neck/scapula):
linear-blend skinning collapses or balloons the joint cross-section when
the limb bends. The sculpt restores the section toward its REST radius —
outward where the armature-only bend collapsed it, inward where it
ballooned — then adds the anatomical read for that joint: an anterior
bulge (patella / forearm flexor mass / thigh quadriceps) that grows with
the stage, and a posterior crease (popliteal / antecubital fold) that
deepens with the stage. All magnitudes are capped and fall off smoothly
over the measured transition zone, so nothing outside the joint moves.

Units: Blender meters in mesh object space. Public parameters are mm.
A sculpt callable has the toolkit signature: sculpt(target, ctx) -> target,
where target is the posed (armature-deformed) vertex list and ctx carries
mesh_obj / arm_obj / joint_bone / axis / stage_angle_deg.
"""

import math

from mathutils import Vector

MM = 0.001


def smoothstep(a, b, x):
    """0 below a, 1 above b, smooth in between."""
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    t = (x - a) / (b - a)
    return t * t * (3.0 - 2.0 * t)


def axial_window_weight(a, amin, amax):
    """1.0 in the central 60% of [amin, amax], smooth taper to 0 at edges."""
    span = amax - amin
    if span <= 0.0:
        return 0.0
    edge = 0.2 * span
    return smoothstep(amin, amin + edge, a) * (1.0 - smoothstep(amax - edge, amax, a))


def hinge_restore_sculpt(basis, centre, limb_dir, bulge_dir, crease_dir,
                         axial_min_mm, axial_max_mm, radial_max_mm,
                         stage_deg, full_deg, bulge_mm, crease_mm,
                         cap_mm=12.0, pull_in_mm=6.0):
    """Volume-restoration hinge sculpt (B-2 knee, B-3 elbow, B-1 thigh base).

    basis: rest vertex positions (mesh space, list of Vector).
    centre: joint centre (mesh space). limb_dir: unit, parent->child.
    bulge_dir / crease_dir: unit mesh-space directions; the bulge is added
    where the radial direction aligns with bulge_dir, the crease where it
    aligns with crease_dir. Pass bulge_dir=None for a symmetric sculpt.
    axial_min/max_mm, radial_max_mm: measured transition zone (fans).
    stage_deg / full_deg: this key's stage over the joint's full bend —
    the anatomical read scales with stage fraction.
    bulge_mm / crease_mm: anatomical read at FULL bend (scaled by stage).
    cap_mm: max outward restoration; pull_in_mm: max inward restoration.
    """
    centre = Vector(centre)
    limb_dir = Vector(limb_dir).normalized()
    bulge_dir = Vector(bulge_dir).normalized() if bulge_dir is not None else None
    crease_dir = Vector(crease_dir).normalized() if crease_dir is not None else None
    amin = axial_min_mm * MM
    amax = axial_max_mm * MM
    rmax = radial_max_mm * MM
    stage_f = max(0.0, min(1.0, stage_deg / full_deg)) if full_deg else 0.0
    bulge = bulge_mm * MM * stage_f
    crease = crease_mm * MM * stage_f
    cap = cap_mm * MM
    pull = pull_in_mm * MM

    def sculpt(target, ctx):
        out = list(target)
        for i, p in enumerate(target):
            b = basis[i]
            d = p - centre
            a = d.dot(limb_dir)
            w = axial_window_weight(a, amin, amax)
            if w <= 0.0:
                continue
            rvec = d - limb_dir * a
            rho = rvec.length
            if rho < 1e-6 or rho > rmax:
                continue
            u = rvec / rho
            db = b - centre
            ab = db.dot(limb_dir)
            r0vec = db - limb_dir * ab
            rho0 = r0vec.length
            # restore the section toward its rest radius
            restore = (rho0 - rho) * w
            if restore > cap:
                restore = cap
            elif restore < -pull:
                restore = -pull
            delta = restore
            if bulge_dir is not None:
                f = u.dot(bulge_dir)
                if f > 0.0:
                    delta += bulge * f * f * w
            if crease_dir is not None:
                g = u.dot(crease_dir)
                if g > 0.0:
                    delta -= crease * g * g * w
            if abs(delta) > 1e-7:
                out[i] = p + u * delta
        return out

    sculpt.__name__ = "specb_hinge_restore_s%g" % stage_deg
    return sculpt


def twist_read_sculpt(basis, centre, long_dir, ref_dir, axial_min_mm,
                      axial_max_mm, radial_max_mm, stage_deg, full_deg,
                      shear_mm=2.5):
    """Twist read (B-3 carpal, B-4 neck twist, B-5 scapula twist, B-1 hip twist).

    Axial shear that varies with the angle around the long axis: vertices
    on one side of the limb slide one way along the axis, the other side
    the opposite way — the visible spiral read of a twisted limb segment.
    shear_mm is the peak axial displacement at full twist.
    """
    centre = Vector(centre)
    long_dir = Vector(long_dir).normalized()
    ref_dir = Vector(ref_dir).normalized()
    amin = axial_min_mm * MM
    amax = axial_max_mm * MM
    rmax = radial_max_mm * MM
    stage_f = max(0.0, min(1.0, stage_deg / full_deg)) if full_deg else 0.0
    shear = shear_mm * MM * stage_f

    def sculpt(target, ctx):
        out = list(target)
        side = (long_dir.cross(ref_dir)).normalized()
        for i, p in enumerate(target):
            d = p - centre
            a = d.dot(long_dir)
            w = axial_window_weight(a, amin, amax)
            if w <= 0.0:
                continue
            rvec = d - long_dir * a
            rho = rvec.length
            if rho < 1e-6 or rho > rmax:
                continue
            u = rvec / rho
            c = u.dot(ref_dir)  # -1..1 around the axis
            delta = shear * c * w
            if abs(delta) > 1e-7:
                out[i] = p + long_dir * delta
        return out

    sculpt.__name__ = "specb_twist_read_s%g" % stage_deg
    return sculpt


def static_field_key(mesh_obj, key_name, field_fn):
    """Create a non-driven (manual/helper) shape key from a displacement field.

    field_fn(i, basis_pos, basis_normal) -> Vector displacement (meters).
    Returns (key_name, max_disp_mm, n_moved).
    """
    basis = [Vector(v.co) for v in mesh_obj.data.vertices]
    normals = [Vector(v.normal) for v in mesh_obj.data.vertices]
    if mesh_obj.data.shape_keys is None:
        mesh_obj.shape_key_add(name="Basis", from_mix=False)
    kb = mesh_obj.shape_key_add(name=key_name, from_mix=False)
    kb.slider_min = 0.0
    kb.slider_max = 1.0
    kb.value = 0.0
    new_pos = []
    max_disp = 0.0
    n_moved = 0
    for i, b in enumerate(basis):
        d = field_fn(i, b, normals[i])
        if d.length > 1e-7:
            n_moved += 1
            if d.length > max_disp:
                max_disp = d.length
        new_pos.append(b + d)
    flat = [0.0] * (3 * len(new_pos))
    for i, v in enumerate(new_pos):
        flat[3 * i] = v.x
        flat[3 * i + 1] = v.y
        flat[3 * i + 2] = v.z
    kb.data.foreach_set("co", flat)
    return key_name, round(max_disp * 1000.0, 3), n_moved
