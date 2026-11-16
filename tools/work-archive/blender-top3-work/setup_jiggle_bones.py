"""
Setup jiggle-bone (spring) physics on the selected bone chains.

Run inside Blender: open in the Text Editor, Pose Mode, select the bones of
one chain (root -> tip, e.g. tail_01..tail_05, hair strand, hanging chain),
then Run Script.

Requires the Wiggle 2 addon (addons/wiggle_2_ultimate.py) installed + enabled.

What it does (the stiff-base -> loose-tip recipe):
  - Enables Wiggle on the scene and on the armature object.
  - Enables wiggle on each selected bone's TAIL.
  - Ramps stiffness DOWN root->tip (base barely moves, tip swings wide).
  - Ramps damping DOWN root->tip (tip keeps oscillating longer).
  - Bone 0 (the attachment/base bone) is locked stiff so it can't swing
    the whole chain — this was the exact bug in the first Pantera tail video.

Tune STIFF_BASE / STIFF_TIP / DAMP_BASE / DAMP_TIP below for the feel you want.
"""
import bpy

# ---- tuning: higher stiffness = less movement ----
STIFF_BASE = 800.0   # attachment bone: nearly locked
STIFF_TIP  = 60.0    # tip bone: maximum swing
DAMP_BASE  = 3.0
DAMP_TIP   = 0.4
GRAVITY    = 1.0
MASS       = 1.0


def chain_root_to_tip(bones):
    """Order selected pose bones from chain root to tip via parenting."""
    bones = list(bones)
    # find roots: selected bones whose parent is not in the selection
    sel = set(bones)
    roots = [b for b in bones if b.parent not in sel]
    ordered = []
    for root in roots:
        cur = root
        while cur in sel:
            ordered.append(cur)
            sel.discard(cur)
            # next: the selected child (first one found)
            nxt = None
            for b in list(sel):
                if b.parent == cur:
                    nxt = b
                    break
            cur = nxt
            if cur is None:
                break
    # any leftovers (disconnected picks) appended as-is
    ordered.extend(b for b in bones if b not in ordered)
    return ordered


def main():
    obj = bpy.context.object
    if obj is None or obj.type != 'ARMATURE':
        raise RuntimeError("Select the armature object first (Pose Mode).")
    sel = bpy.context.selected_pose_bones
    if not sel:
        raise RuntimeError("Pose Mode: select the bone chain first.")

    # Wiggle must be live on the scene + the armature object
    bpy.context.scene.wiggle_enable = True
    obj.wiggle_enable = True

    bones = chain_root_to_tip(sel)
    n = len(bones)
    for i, pb in enumerate(bones):
        t = i / max(n - 1, 1)  # 0 at base, 1 at tip
        pb.wiggle_enable = True
        pb.wiggle_tail = True
        pb.wiggle_head = False
        # power curve: stiffness falls off faster near the tip
        stiff = STIFF_BASE + (STIFF_TIP - STIFF_BASE) * (t ** 1.3)
        damp = DAMP_BASE + (DAMP_TIP - DAMP_BASE) * t
        pb.wiggle_stiff = stiff
        pb.wiggle_damp = damp
        pb.wiggle_mass = MASS
        pb.wiggle_gravity = GRAVITY
        pb.wiggle_chain = True
        print(f"  {pb.name}: stiff={stiff:.1f} damp={damp:.2f}")

    print(f"Jiggle configured on {n} bones: " +
          ", ".join(b.name for b in bones))
    print("Scrub the timeline — base should hold, tip should swing.")


if __name__ == "__main__":
    main()
