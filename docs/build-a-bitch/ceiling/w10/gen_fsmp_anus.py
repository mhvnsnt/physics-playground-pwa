# gen_fsmp_anus.py — generate physics/adri-fsmp-anus.xml from physics/anus-grid.json.
# Mirrors docs/build-a-bitch/ceiling/w10/adri-fsmp.xml (W10, main branch):
#   bone entry: every field explicit (W10 rule — no Bullet defaults invented)
#   cheek lattice generic-constraint: linear +/-0.01 m, angular +/-0.2 rad,
#     linearStiffness 20, linearDamping 2, angular stiffness/damping 0
#   tongue chain generic-constraint: linear 0/0 (locked), swing +/-0.6 rad,
#     angularStiffness 10, linearDamping 2
#   stiff-spring (all chains): min/maxDistanceFactor 0.9/1.1, stiffness 50,
#     damping 2, equilibrium 0.5
# NOTE: the shipped adri-fsmp.xml leaves <constraint-group> UNCLOSED (the file
# ends </system> with no </constraint-group>). This extension file closes it
# properly; the parent's merge takes the bone + constraint ENTRIES, not the wrapper.
import json

WORK = '/home/hatch/workspace/_adri-organ-id-20261117/physics'
grid = json.load(open(f'{WORK}/anus-grid.json'))
vbones = [b['name'] for b in grid['virtualBones']]
assert vbones == [f'fsmp_sphincter_r{k}' for k in range(8)], vbones
def_head = grid['anchorsWorld']['DEF-spine']
print('DEF-spine head GLB:', def_head)
print('virtual bones:', vbones)

STD = '<linearDamping>0.65</linearDamping><angularDamping>0.65</angularDamping><friction>0.2</friction><restitution>0</restitution>'
MARGIN = '<margin-multiplier>0.2</margin-multiplier>'

def bone(name, mass, inertia, grav):
    return (f'  <bone name="{name}"><mass>{mass}</mass>'
            f'<inertia x="{inertia}" y="{inertia}" z="{inertia}"/>{STD}'
            f'<gravity-factor>{grav}</gravity-factor>{MARGIN}</bone>')

def generic(a, b, lin_lo, lin_hi, ang_lo, ang_hi, lin_stiff, ang_stiff, lin_damp):
    return (f'  <generic-constraint bodyA="{a}" bodyB="{b}">'
            f'<frameInB><basis x="0" y="0" z="0" w="1"/><origin x="0" y="0" z="0"/></frameInB>'
            f'<useLinearReferenceFrameA>false</useLinearReferenceFrameA>'
            f'<linearLowerLimit x="{lin_lo}" y="{lin_lo}" z="{lin_lo}"/>'
            f'<linearUpperLimit x="{lin_hi}" y="{lin_hi}" z="{lin_hi}"/>'
            f'<angularLowerLimit x="{ang_lo}" y="{ang_lo}" z="{ang_lo}"/>'
            f'<angularUpperLimit x="{ang_hi}" y="{ang_hi}" z="{ang_hi}"/>'
            f'<linearStiffness x="{lin_stiff}" y="{lin_stiff}" z="{lin_stiff}"/>'
            f'<angularStiffness x="{ang_stiff}" y="{ang_stiff}" z="{ang_stiff}"/>'
            f'<linearDamping x="{lin_damp}" y="{lin_damp}" z="{lin_damp}"/>'
            f'<angularDamping x="0" y="0" z="0"/>'
            f'<linearEquilibrium x="0" y="0" z="0"/>'
            f'<angularEquilibrium x="0" y="0" z="0"/></generic-constraint>')

def spring(a, b):
    return (f'  <stiffspring-constraint bodyA="{a}" bodyB="{b}">'
            f'<minDistanceFactor>0.9</minDistanceFactor><maxDistanceFactor>1.1</maxDistanceFactor>'
            f'<stiffness>50</stiffness><damping>2</damping><equilibrium>0.5</equilibrium>'
            f'</stiffspring-constraint>')

L = []
L.append('<?xml version="1.0" encoding="utf-8"?>')
L.append('<!-- Adri FSMP physics — ANUS extension (sphincter_ring zone + Rectum/Colon chain).')
L.append('     EXTENSION to docs/build-a-bitch/ceiling/w10/adri-fsmp.xml (W10, GPL-3.0).')
L.append('     Merge rule (parent PR): append these <bone> entries to the main XML\'s bone')
L.append('     list and these constraints to its <constraint-group>; do NOT duplicate the')
L.append('     <bone-default> block (the main file already carries it).')
L.append('     Units: metres, three.js Y-up. All bone fields explicit (W10 rule: no Bullet')
L.append('     defaults are invented). Values copied verbatim from the W10 cheek lattice /')
L.append('     tongue chain unless labelled DERIVED below.')
L.append('     Source geometry: build/adri-anus-orifice.glb sha256 b694ea40ef1e48283b034cdb400ec4ffd7194f21d502a646fb6e7dffff376b92.')
L.append('     Virtual-bone rest poses: physics/anus-grid.json (DEF-spine-local, translation-only,')
L.append('     mirroring cheek-grid.json headLocal = world - anchor).')
L.append('     Control: txAnusOpen (0..1) drives the 4 sphincter rim bones radially outward via')
L.append('     positional drive() (lab/core/fsmp.js) — see physics/CONTROL-txAnusOpen.md. A 6DoF')
L.append('     with linear limits 0 eats a central force: the Rectum/Colon chain is moved by')
L.append('     drive(), never by poke(), and the open angle is ADDED to the rim bones\' rest pose')
L.append('     (the W10 jaw pattern — never overwrite the rest rotation).')
L.append('     Containment (spec section 4g): the cleft/rectum sliding pass mirrors fsmp-tongue.mjs —')
L.append('     Rectum/Colon + lattice spheres against the cleft SDF (physics/adri-cleft-sdf-probes.json),')
L.append('     REST-BASELINE rule mandatory (only penetration BEYOND the rest contact is corrected:')
L.append('     the tube-axis probes read s0 +4.6 mm at the opening down to s100 -30.6 mm deep — the')
L.append('     tube rests INSIDE the shell per raycast parity, and an absolute contact would shove it')
L.append('     off at rest). Tangential loss at most mu*vnRemoved, mu = 0.3 (the tongue value).')
L.append('     WARNING (measured, spec 4g-3): do NOT reuse the existing `hips` capsule')
L.append('     (DEF-spine->DEF-spine.001, radius 45.8 mm) as the containment volume — it swallows')
L.append('     the cleft and the tube. Fit dedicated cheek spheres from three-mesh-bvh depth.')
L.append('     The merged GLB adds a 35-vert occluder cap at the tube back (s=100 mm); the cap is')
L.append('     static occluder geometry, NOT simulated — the tet covers the tube only.')
L.append('     NOT included (follow-up, not silently dropped): the spec\'s "+4 virtual bones along')
L.append('     the tube" — this lane\'s brief specifies 8 ring bones; the tube is carried by the')
L.append('     Rectum/Colon dynamic bones + the XPBD tet (physics/xpbd-rectum.mjs). -->')
L.append('<system>')
L.append('  <bone-default><mass>0.5</mass><inertia x="20" y="20" z="20"/><linearDamping>0.65</linearDamping><angularDamping>0.65</angularDamping><friction>0.2</friction><restitution>0</restitution><gravity-factor>1</gravity-factor><margin-multiplier>0.2</margin-multiplier></bone-default>')
L.append('  <!-- Kinematic anchors (mass 0): the real skeleton drives them. -->')
L.append(bone('DEF-spine', 0, 20, 1))
for rim in ['sphincterTop', 'sphincterBottom', 'sphincterLeft', 'sphincterRight']:
    L.append(bone(rim, 0, 20, 1))
L.append('  <!-- Rectum/Colon chain (real bones, DERIVED-AND-LABELLED). -->')
L.append('  <!-- Mass 0.05 kg each (spec section 4e: the rectum is heavier than the 0.015 kg')
L.append('       tongue bones). Inertia 1, same as the tongue chain (same small-internal-bone')
L.append('       class; the chain is translation-locked so inertia only affects swing response,')
L.append('       which angularStiffness 10 holds). gravity-factor 1 (the rectum genuinely hangs).')
L.append('       Chain: DEF-spine (kinematic, mass 0) -> Rectum -> Colon. -->')
L.append(bone('Rectum', 0.05, 1, 1))
L.append(bone('Colon', 0.05, 1, 1))
L.append('  <!-- Sphincter ring lattice (virtual bones, DERIVED mass/inertia: 0.1 kg / 5 — the')
L.append('       cheek lattice values verbatim). 8 bones around the rim at 45 deg sectors,')
L.append('       parented to DEF-spine (the pelvis anchor, mirroring the cheek lattice\'s head')
L.append(f'       parent). DEF-spine head (GLB): {def_head}. Rest poses in anus-grid.json. -->')
for vb in vbones:
    L.append(bone(vb, 0.1, 5, 0))
L.append('  <constraint-group>')
L.append('  <!-- Sphincter ring: each virtual bone -> DEF-spine (cheek lattice numbers verbatim:');
L.append('       linear +/-10 mm, angular +/-0.2 rad, linearStiffness 20, linearDamping 2). -->')
for vb in vbones:
    L.append(generic(vb, 'DEF-spine', '-0.01', '0.01', '-0.2', '0.2', 20, 0, 2))
L.append('  <!-- Rectum/Colon chain (tongue chain numbers verbatim: translation LOCKED,');
L.append('       swing +/-0.6 rad, angularStiffness 10, linearDamping 2). -->')
L.append(generic('DEF-spine', 'Rectum', 0, 0, '-0.6', '0.6', 0, 10, 2))
L.append(generic('Rectum', 'Colon', 0, 0, '-0.6', '0.6', 0, 10, 2))
L.append('  <!-- Sphincter ring stiff springs: adjacent pairs + next-nearest pairs (the diagonal')
L.append('       analog of the cheek grid\'s diagonal springs — a ring has no rows, so the')
L.append('       second-neighbour springs carry the shear). Cheek numbers verbatim. -->')
for k in range(8):
    L.append(spring(f'fsmp_sphincter_r{k}', f'fsmp_sphincter_r{(k + 1) % 8}'))
for k in range(8):
    L.append(spring(f'fsmp_sphincter_r{k}', f'fsmp_sphincter_r{(k + 2) % 8}'))
L.append('  <!-- Rectum/Colon chain springs (consecutive links, tongue pattern). -->')
L.append(spring('DEF-spine', 'Rectum'))
L.append(spring('Rectum', 'Colon'))
L.append('  </constraint-group>')
L.append('</system>')
xml = '\n'.join(L) + '\n'
with open(f'{WORK}/adri-fsmp-anus.xml', 'w') as f:
    f.write(xml)
print(f"WROTE adri-fsmp-anus.xml {len(xml)} bytes")
print(f"bones: 15 (1 DEF-spine + 4 rim kinematic + 2 Rectum/Colon + 8 virtual)")
print(f"constraints: 28 (10 generic + 18 stiff-spring)")
