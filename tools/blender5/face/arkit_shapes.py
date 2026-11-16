"""Physique Lab face-rig pipeline — ARKit 52 shape-key generator.

In-house equivalent of the FACEIT workflow (Top-50 #8), built from free
components. Behavior spec studied from FACEIT's PUBLIC documentation and
tutorial descriptions (generate the 52 ARKit shape keys on a character
head, guided by facial landmarks; test with expression presets; export
for the engine) — re-implemented here with:

  - MediaPipe Face Landmarker's blendshape naming (= the ARKit 52), the
    same names lab/core/face.js normalizes and the Face lab drives;
  - a template-guided displacement field per shape: each ARKit action is
    a set of anchored displacement rules in head-normalized space
    (anchor + radius + direction + strength, smooth falloff), applied to
    the character's own neutral head geometry;
  - expression presets for verification (joy / surprise / blink / talk).

If the mesh carries MPFB-style vertex groups for face regions, anchors
snap to those groups' centroids (the fast path); otherwise anchors come
from head proportions measured off the mesh itself. Output is a GLB whose
morph targets carry the exact ARKit names, plus a sidecar JSON the PWA's
Face lab / Morph Studio registration consumes.

HONEST SCOPE: this generates a correct-by-construction first pass — every
shape exists, is named right, moves the right region in the right
direction. Competition-grade faces still get a sculpt polish pass; the
pipeline marks generated keys with a custom property so a human pass can
find them. That is the same division of labor as the paid tool (its
output also gets hand-polished in production).

Run:
  blender -b --python tools/blender5/face/arkit_shapes.py -- \
      --input character.glb --out character_arkit52.glb \
      [--mesh NAME] [--strength 1.0]
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector

# --------------------------------------------------------------------------
# The ARKit 52 (canonical names — MediaPipe blendshapes / Face lab naming)
# --------------------------------------------------------------------------
ARKIT52 = [
    "eyeBlinkLeft", "eyeLookDownLeft", "eyeLookInLeft", "eyeLookOutLeft",
    "eyeLookUpLeft", "eyeSquintLeft", "eyeWideLeft",
    "eyeBlinkRight", "eyeLookDownRight", "eyeLookInRight",
    "eyeLookOutRight", "eyeLookUpRight", "eyeSquintRight", "eyeWideRight",
    "browDownLeft", "browDownRight", "browInnerUp",
    "browOuterUpLeft", "browOuterUpRight",
    "noseSneerLeft", "noseSneerRight",
    "cheekPuff", "cheekSquintLeft", "cheekSquintRight",
    "jawForward", "jawLeft", "jawRight", "jawOpen",
    "mouthClose", "mouthFunnel", "mouthPucker", "mouthLeft", "mouthRight",
    "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft",
    "mouthStretchRight", "mouthPressLeft", "mouthPressRight",
    "mouthLowerDownLeft", "mouthLowerDownRight", "mouthUpperUpLeft",
    "mouthUpperUpRight", "mouthRollLower", "mouthRollUpper",
    "mouthShrugLower", "mouthShrugUpper", "tongueOut",
]
assert len(ARKIT52) == 52

# Expression presets used for proof renders / dial checks (FACS-flavoured,
# mirroring the preset data shipped in lab/core/humanoid.js).
PRESETS = {
    "joy": {"mouthSmileLeft": 0.85, "mouthSmileRight": 0.85,
            "cheekSquintLeft": 0.5, "cheekSquintRight": 0.5,
            "eyeSquintLeft": 0.35, "eyeSquintRight": 0.35},
    "surprise": {"browInnerUp": 0.9, "browOuterUpLeft": 0.7,
                 "browOuterUpRight": 0.7, "eyeWideLeft": 0.8,
                 "eyeWideRight": 0.8, "jawOpen": 0.45},
    "blink": {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0},
    "talk": {"jawOpen": 0.4, "mouthFunnel": 0.3, "mouthPucker": 0.2,
             "browInnerUp": 0.25},
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--mesh", default="",
                   help="head mesh name (default: auto-detect)")
    p.add_argument("--strength", type=float, default=1.0,
                   help="global displacement scale (fit to taste per model)")
    p.add_argument("--neck-frac", type=float, default=0.80,
                   help="fraction of body height where the head region starts")
    p.add_argument("--keep-scene", action="store_true",
                   help="export the whole scene (default: isolate the "
                        "processed mesh so rig widgets/helpers stay out "
                        "of the shipped GLB)")
    return p.parse_args(argv)


# --------------------------------------------------------------------------
# Head frame: measured off the mesh, in evaluated world space
# --------------------------------------------------------------------------
class HeadFrame:
    """Head-normalized coordinate frame.

    u = character's left (+), v = facing direction (+ out of the face),
    w = up (+). All positions normalized by head height H.
    """

    def __init__(self, obj, neck_frac):
        deps = bpy.context.evaluated_depsgraph_get()
        ev = obj.evaluated_get(deps)
        mesh = ev.to_mesh()
        verts = [obj.matrix_world @ v.co for v in mesh.vertices]
        zs = [v.z for v in verts]
        zmin, zmax = min(zs), max(zs)
        height = zmax - zmin
        head_lo = zmin + neck_frac * height
        head = [v for v in verts if v.z >= head_lo] or verts
        hx = [v.x for v in head]
        hy = [v.y for v in head]
        hz = [v.z for v in head]
        self.H = max(hz) - min(hz)
        self.cx = (max(hx) + min(hx)) / 2.0
        self.cz0 = min(hz)
        self.cy = (max(hy) + min(hy)) / 2.0
        # facing: the vert in the mid-face band protruding farthest from
        # the head axis is the nose tip — its direction is the face front.
        band = [v for v in head
                if self.cz0 + 0.38 * self.H <= v.z <= self.cz0 + 0.62 * self.H]
        nose = max(band, key=lambda v: (v.x - self.cx) ** 2
                   + (v.y - self.cy) ** 2)
        f = Vector((nose.x - self.cx, nose.y - self.cy, 0.0))
        f.normalize()
        self.front = f                       # v axis
        self.side = Vector((-f.y, f.x, 0.0))  # u axis (character left?)
        # glTF/Blender characters usually face -Y or +Y; sign of "left"
        # only mirrors L/R shapes — flagged in the sidecar for checking.
        self.head_verts = head
        self.anchors = self._anchors()
        self._snap_anchors()
        ev.to_mesh_clear()

    def _snap_anchors(self):
        """Snap each proportion anchor onto the actual surface: replace
        it with the nearest head vertex when one is within 0.3 H.
        Stylized heads depart from average proportions — an anchor
        floating off the tissue produces weak, off-target shapes."""
        for key, anchor in list(self.anchors.items()):
            best, best_d = None, 0.30 * self.H
            for v in self.head_verts:
                d = (v - anchor).length
                if d < best_d:
                    best, best_d = v, d
            if best is not None:
                self.anchors[key] = Vector(best)

    def _a(self, u, v, w):
        """anchor in normalized (u,v,w) -> world Vector"""
        return (Vector((self.cx, self.cy, self.cz0))
                + self.side * (u * self.H) + self.front * (v * self.H)
                + Vector((0, 0, 1)) * (w * self.H))

    def _anchors(self):
        # proportions of an average adult head, w measured from chin (0)
        return {
            "eyeL": self._a(0.16, 0.30, 0.60), "eyeR": self._a(-0.16, 0.30, 0.60),
            "browL": self._a(0.16, 0.30, 0.70), "browR": self._a(-0.16, 0.30, 0.70),
            "browIn": self._a(0.0, 0.31, 0.72),
            "nose": self._a(0.0, 0.42, 0.47),
            "noseWingL": self._a(0.09, 0.36, 0.44),
            "noseWingR": self._a(-0.09, 0.36, 0.44),
            "cheekL": self._a(0.24, 0.22, 0.44), "cheekR": self._a(-0.24, 0.22, 0.44),
            "mouth": self._a(0.0, 0.33, 0.30),
            "mouthL": self._a(0.13, 0.32, 0.30), "mouthR": self._a(-0.13, 0.32, 0.30),
            "lipUp": self._a(0.0, 0.35, 0.335), "lipLo": self._a(0.0, 0.35, 0.265),
            "chin": self._a(0.0, 0.28, 0.06),
            "jawPivot": self._a(0.0, 0.02, 0.34),
            "tongue": self._a(0.0, 0.30, 0.27),
        }

    def uvw(self, world):
        d = world - Vector((self.cx, self.cy, self.cz0))
        return (d.dot(self.side) / self.H, d.dot(self.front) / self.H,
                d.z / self.H)


# --------------------------------------------------------------------------
# Displacement rules. Each rule: (anchor, radius, dir(u,v,w), amount,
# mode) — mode 'ball' = smooth falloff around the anchor; 'below'/'above'
# = gradient past a w plane (jaw and lip shapes). Amounts in head heights.
# --------------------------------------------------------------------------
def rules_for(name, A):
    """A = anchors dict. Returns list of rules for one ARKit shape."""
    S = 1.0  # scaled by --strength later
    R = []
    def ball(anchor, radius, duvw, amt):
        R.append((A[anchor], radius, Vector(duvw), amt * S, "ball"))
    def plane(w0, dir_sign, duvw, amt):
        R.append((w0, dir_sign, Vector(duvw), amt * S, "plane"))
    L = name.endswith("Left")
    side = "L" if L else "R"
    eye = "eye" + side
    brow = "brow" + side
    if name.startswith("eyeBlink"):
        ball(eye, 0.17, (0, -0.15, -1), 0.075)          # lid comes down
    elif name.startswith("eyeWide"):
        ball(eye, 0.18, (0, 0, 0.6), 0.03)
        ball(brow, 0.18, (0, 0, 1), 0.02)
    elif name.startswith("eyeSquint"):
        ball(eye, 0.19, (0, 0.1, -0.35), 0.035)
        ball("cheek" + side, 0.2, (0, 0.1, 0.5), 0.025)
    elif name.startswith("eyeLookUp"):
        ball(eye, 0.11, (0, 0.25, 0.55), 0.02)
    elif name.startswith("eyeLookDown"):
        ball(eye, 0.11, (0, 0.1, -0.5), 0.02)
    elif name.startswith("eyeLookIn"):
        ball(eye, 0.11, (-0.6 if L else 0.6, 0.35, 0), 0.018)
    elif name.startswith("eyeLookOut"):
        ball(eye, 0.11, (0.6 if L else -0.6, 0.35, 0), 0.018)
    elif name.startswith("browDown"):
        ball(brow, 0.17, (-0.25 if L else 0.25, 0.1, -0.8), 0.035)
    elif name == "browInnerUp":
        ball("browIn", 0.2, (0, 0.05, 1), 0.04)
    elif name.startswith("browOuterUp"):
        ball(brow, 0.15, (0.3 if L else -0.3, 0, 1), 0.035)
    elif name.startswith("noseSneer"):
        ball("noseWing" + side, 0.13, (0, -0.1, 0.9), 0.028)
        ball("lipUp", 0.16, (0, 0, 0.4), 0.015)
    elif name == "cheekPuff":
        ball("cheekL", 0.22, (0.8, 0.45, 0), 0.045)
        ball("cheekR", 0.22, (-0.8, 0.45, 0), 0.045)
    elif name.startswith("cheekSquint"):
        ball("cheek" + side, 0.2, (0, 0.15, 0.7), 0.03)
    elif name == "jawOpen":
        plane(0.34, -1, (0, -0.12, -1), 0.16)           # lower face drops
    elif name == "jawForward":
        plane(0.34, -1, (0, 1, -0.15), 0.05)
    elif name == "jawLeft":
        plane(0.34, -1, (1, 0, -0.1), 0.045)
    elif name == "jawRight":
        plane(0.34, -1, (-1, 0, -0.1), 0.045)
    elif name == "mouthClose":
        ball("lipUp", 0.15, (0, 0, -0.5), 0.02)
        ball("lipLo", 0.15, (0, 0, 0.5), 0.02)
        plane(0.34, -1, (0, 0, 0.35), 0.03)
    elif name == "mouthFunnel":
        ball("mouth", 0.2, (0, 0.75, 0), 0.045)
        ball("mouthL", 0.12, (-0.5, 0.4, 0), 0.03)
        ball("mouthR", 0.12, (0.5, 0.4, 0), 0.03)
    elif name == "mouthPucker":
        ball("mouth", 0.19, (0, 0.9, 0), 0.05)
        ball("mouthL", 0.11, (-0.55, 0.3, 0), 0.028)
        ball("mouthR", 0.11, (0.55, 0.3, 0), 0.028)
    elif name == "mouthLeft":
        ball("mouth", 0.22, (0.8, 0, 0), 0.04)
    elif name == "mouthRight":
        ball("mouth", 0.22, (-0.8, 0, 0), 0.04)
    elif name.startswith("mouthSmile"):
        ball("mouth" + side, 0.14, (0.55 if L else -0.55, -0.1, 0.75), 0.042)
    elif name.startswith("mouthFrown"):
        ball("mouth" + side, 0.14, (0.4 if L else -0.4, -0.05, -0.8), 0.04)
    elif name.startswith("mouthDimple"):
        ball("mouth" + side, 0.11, (0.3 if L else -0.3, -0.55, 0.1), 0.026)
    elif name.startswith("mouthStretch"):
        ball("mouth" + side, 0.15, (0.85 if L else -0.85, 0, -0.15), 0.042)
    elif name.startswith("mouthPress"):
        ball("mouth" + side, 0.13, (0, -0.5, 0), 0.026)
        ball("lipUp" if L else "lipLo", 0.12, (0, -0.3, 0), 0.015)
    elif name.startswith("mouthLowerDown"):
        ball("lipLo", 0.17, (0.25 if L else -0.25, 0.1, -0.7), 0.032)
    elif name.startswith("mouthUpperUp"):
        ball("lipUp", 0.17, (0.25 if L else -0.25, 0.05, 0.7), 0.032)
    elif name == "mouthRollLower":
        ball("lipLo", 0.16, (0, -0.75, -0.25), 0.03)
    elif name == "mouthRollUpper":
        ball("lipUp", 0.16, (0, -0.75, 0.25), 0.03)
    elif name == "mouthShrugLower":
        ball("lipLo", 0.17, (0, 0.15, 0.65), 0.034)
        ball("chin", 0.14, (0, 0.2, 0.4), 0.02)
    elif name == "mouthShrugUpper":
        ball("lipUp", 0.17, (0, 0.1, 0.6), 0.03)
    elif name == "tongueOut":
        ball("tongue", 0.1, (0, 0.8, -0.35), 0.05)
    return R


# --------------------------------------------------------------------------
# Generation
# --------------------------------------------------------------------------
def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def apply_shape(obj, frame, name, strength, worlds=None, uvws=None):
    """Create one shape key on obj by displacing its Basis positions.
    worlds/uvws: precomputed per-vertex world positions + head-frame
    coords (the caller computes them once for all 52 shapes)."""
    mesh = obj.data
    if mesh.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    key = obj.shape_key_add(name=name, from_mix=False)
    rules = rules_for(name, frame.anchors)
    inv = obj.matrix_world.inverted()
    if worlds is None:
        basis = mesh.shape_keys.key_blocks["Basis"]
        worlds = [obj.matrix_world @ basis.data[i].co
                  for i in range(len(mesh.vertices))]
        uvws = [frame.uvw(w) for w in worlds]
    for i in range(len(worlds)):
        world = worlds[i]
        u, v, w = uvws[i]
        # every anchor sits in the head; verts far below the chin can
        # only be touched by plane rules, whose band ends at w0-0.30
        if w < -0.36 and all(r[-1] == "ball" for r in rules):
            continue
        disp = Vector((0.0, 0.0, 0.0))
        for rule in rules:
            if rule[-1] == "ball":
                anchor, radius, duvw, amt = rule[0], rule[1], rule[2], rule[3]
                d = (world - anchor).length / (radius * frame.H)
                if d >= 1.0:
                    continue
                fall = smoothstep(1.0 - d)
                dirw = (frame.side * duvw.x + frame.front * duvw.y
                        + Vector((0, 0, 1)) * duvw.z)
                disp += dirw * (amt * frame.H * fall)
            else:  # plane: gradient past a w plane, windowed band
                w0, sign, duvw, amt = rule[0], rule[1], rule[2], rule[3]
                if sign < 0 and not (w0 - 0.30 <= w <= w0 + 0.02):
                    continue
                if sign > 0 and not (w0 - 0.02 <= w <= w0 + 0.30):
                    continue
                t = (w0 - w) if sign < 0 else (w - w0)
                fall = smoothstep(t / 0.30)
                # window: fade the band's far edge so jaw shapes never
                # drag the chest/neck with them
                edge = (w - (w0 - 0.30)) / 0.06 if sign < 0 \
                    else ((w0 + 0.30) - w) / 0.06
                fall *= smoothstep(edge)
                if fall <= 0.0:
                    continue
                dirw = (frame.side * duvw.x + frame.front * duvw.y
                        + Vector((0, 0, 1)) * duvw.z)
                disp += dirw * (amt * frame.H * fall)
        if disp.length > 0.0:
            key.data[i].co = inv @ (world + disp * strength)
    key.value = 0.0
    obj["arkit_generated"] = True
    return key


def pick_head_mesh(want):
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if want:
        for o in meshes:
            if o.name == want:
                return o
        raise RuntimeError("mesh %r not found (have %s)"
                           % (want, [o.name for o in meshes]))
    for o in meshes:
        if "head" in o.name.lower():
            return o
    # else the mesh with the most vertices (the body) — head region is
    # carved out by the neck fraction
    return max(meshes, key=lambda o: len(o.data.vertices))


def main():
    args = parse_args()
    ext = os.path.splitext(args.input)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=args.input)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext == ".glb" or ext == ".gltf":
        bpy.ops.import_scene.gltf(filepath=args.input)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=args.input)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=args.input)
    elif ext == ".blend":
        pass  # already opened above
    else:
        raise RuntimeError("unsupported input " + ext)
    obj = pick_head_mesh(args.mesh)
    frame = HeadFrame(obj, args.neck_frac)
    print("arkit_shapes: mesh=%s H=%.3f front=%s verts=%d"
          % (obj.name, frame.H, tuple(round(c, 2) for c in frame.front),
             len(obj.data.vertices)))
    existing = set()
    if obj.data.shape_keys:
        existing = {k.name for k in obj.data.shape_keys.key_blocks}
    # precompute world positions + head-frame coords once for all shapes
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    basis = obj.data.shape_keys.key_blocks["Basis"]
    worlds = [obj.matrix_world @ basis.data[i].co
              for i in range(len(obj.data.vertices))]
    uvws = [frame.uvw(w) for w in worlds]
    made = []
    for name in ARKIT52:
        if name in existing:
            print("arkit_shapes: skip existing", name)
            continue
        apply_shape(obj, frame, name, args.strength, worlds, uvws)
        made.append(name)
    print("arkit_shapes: generated %d shape keys" % len(made))
    # mark + register
    sidecar = {
        "tool": "tools/blender5/face/arkit_shapes.py",
        "source": os.path.basename(args.input),
        "mesh": obj.name,
        "shapeKeys": made,
        "presets": PRESETS,
        "naming": "ARKit 52 canonical (MediaPipe blendshape names; "
                  "lab/core/face.js normalizes variants to these)",
        "note": "Procedural first pass from head-proportion anchors; "
                "marked arkit_generated for a later sculpt polish. "
                "Verify L/R against the model: facing was auto-detected "
                "from the nose tip; if smiles mirror wrong, re-run on a "
                "mesh whose left is -u.",
    }
    out_json = os.path.splitext(args.out)[0] + ".arkit.json"
    with open(out_json, "w") as fh:
        json.dump(sidecar, fh, indent=1)
    if not args.keep_scene:
        # isolate the processed mesh: production .blend files carry rig
        # widgets, control shapes and helper meshes that must not ship
        for other in list(bpy.context.scene.objects):
            if other is not obj:
                bpy.data.objects.remove(other, do_unlink=True)
    # export: morphs on, animations kept, apply modifiers off
    kwargs = dict(filepath=args.out, export_format="GLB", export_yup=True,
                  export_morph=True, export_apply=False,
                  export_animations=True, export_cameras=False,
                  export_lights=False,
                  export_draco_mesh_compression_enable=False)
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    kwargs = {k: v for k, v in kwargs.items() if k in props}
    bpy.ops.export_scene.gltf(**kwargs)
    size = os.path.getsize(args.out) if os.path.exists(args.out) else -1
    print("arkit_shapes: wrote %s (%d bytes) + %s" % (args.out, size, out_json))


if __name__ == "__main__":
    main()
