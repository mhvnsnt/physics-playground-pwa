#!/usr/bin/env python3
"""Build index-twohand.html from the v2 harness (Lane 4, 2026-11-17).

Reads ~/workspace/_honeybebou-face-20261117/render/hook-www/index.html
(v2, PR #254 — RIGHT-ARM ONLY) and applies asserted string replacements
to produce the two-hand harness. Every replacement asserts its expected
match count; the script fails loudly instead of silently producing a
half-patched harness.

Changes:
  1. Fetches clip-twohand.json (not clip.json); label TWO-HAND.
  2. ARM_BONES_L / FINGER_BONES_L (DEF-...L), mirrored pole (+x).
  3. poseArm(arm, side): side-parameterised v3 two-bone IK; L palm frame
     (handLocalPalmInvL/ZL) built at init from the L skeleton; same local
     curl axis/sign for L (L local axes are mirrored in the skeleton).
     L hand rotation = R-hand rotation mirrored by CONJUGATION across
     the GEOMETRIC head sagittal plane (R' = M.R.M); clip armL.palm is
     a straight copy of arm.palm.
  3b. Center-lip parting: mouthLowerDown/UpperUp drivers also move
     lipLowerMiddle/lipUpperMiddle (0.004/side) — without this the
     lip-parting coupling moves only the lip sides and the center gap
     never opens.
  4. FSMP_CHEEK_L / CORNER_DRIVE_L sets; applyCorr skips lattice-only
     bones on both sides; nasolabialLowerL added to CORR_BONES.
  5. pokeSide(i, corr, side): per-side FSMP poke — R bone
     fsmp_cheek_R_r0_c2 dir (-1,0,0.3), L bone fsmp_cheek_L_r0_c2 dir
     (+1,0,0.3); force from that side's own lipCorner corr magnitude.
  6. __measure: idxTipL, wristWL, tipCornerRmm/tipCornerLmm (world
     fingertip-to-corner distance per side — the hook-engagement proof),
     hookMagHeadMmL/hookMagMmL, fingertipDragMmL/pokeForceNL.
  7. Diagnostics: window.__leftArmFound, window.__leftPalm.
  8. Tongue: UNCHANGED (kinematic v3 drivers; Lane 3 owns biology).
     Adri's tongue stays PINK — no color/material edit anywhere.
"""
import io

SRC = '/home/hatch/workspace/_honeybebou-face-20261117/render/hook-www/index.html'
OUT = '/home/hatch/workspace/_honeybebou-newmodel-20261117/hook/index-twohand.html'

s = open(SRC).read()
orig_len = len(s)

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, 'REPLACEMENT FAILED (found %d, expected %d): %r' % (n, count, old[:90])
    s = s.replace(old, new)

def span(start_marker, end_marker, new_text):
    global s
    a = s.index(start_marker)
    b = s.index(end_marker, a)
    s = s[:a] + new_text + s[b:]

# 1. title + label + clip fetch
rep('<title>Honeybebou — Adri face performance (Honeybebou reel mocap + FSMP)</title>',
    '<title>Honeybebou — Adri TWO-HAND hook (Honeybebou reel mocap + FSMP)</title>')
rep("'HONEYBEBOW — Adri  |  ' + (i<HOOK_BEAT[0]?'pre-hook':(i<HOOK_BEAT[1]?'hook-beat':'retract')) +",
    "'HONEYBEBOW — Adri TWO-HAND  |  ' + (i<HOOK_BEAT[0]?'pre-hook':(i<HOOK_BEAT[1]?'hook-beat':'retract')) +")
rep("clip = await (await fetch('clip.json')).json();",
    "clip = await (await fetch('clip-twohand.json')).json();")

# 2. header comment: two-hand adaptation note
rep(""" *  Residual: tongue may clip teeth/lips as in v3 (worst -12.26 mm @ hook
 *  f228); own-eyes gate checks it on this clip.""",
    """ *  Residual: tongue may clip teeth/lips as in v3 (worst -12.26 mm @ hook
 *  f228); own-eyes gate checks it on this clip.
 *
 * TWO-HAND ADAPTATION (Lane 4, 2026-11-17 — this copy only):
 *  clip = clip-twohand.json (216f): jawOpen := jawOpen_mp (true MediaPipe
 *  jaw, gain 1.0 — the v2 composite jawOpen was a gape proxy, not jaw);
 *  the gape is the STRETCH channels at full gain, pulled by the fingers.
 *  Right fingertip plant-corrected onto the R corner from the v2 achieved
 *  geometry (median 34.6 mm gap closed loop); left arm/corr = mirror of
 *  the corrected right (palms out of frame in the source, hands tracked
 *  only 9/216f — the left hand is a stated MIRROR, not re-tracked).
 *  Both wrists drop on release; final smile f180-215 closes the lips
 *  (mouthClose ramp + smile floor). Tongue UNCHANGED (kinematic v3;
 *  Lane 3 owns tongue biology). Adri's tongue stays PINK.
 *  Contact: per-frame fingertip-to-corner distance per side in __measure
 *  (tipCornerRmm/tipCornerLmm) + own-eyes check; the collision contract
 *  itself stays Lane 5's deliverable (this lane does not fork it).""")

# 3. left hook bone + per-side poke vars
rep("const HOOK_BONE = 'fsmp_cheek_R_r0_c2';",
    "const HOOK_BONE = 'fsmp_cheek_R_r0_c2';\nconst HOOK_BONE_L = 'fsmp_cheek_L_r0_c2';")
rep("let lastDragMm = 0, lastForceN = 0, patchMaxDragMm = 0, patchMeanDragMm = 0;",
    "let lastDragMm = 0, lastForceN = 0, lastDragMmL = 0, lastForceNL = 0, patchMaxDragMm = 0, patchMeanDragMm = 0;")

# 4. left arm / finger bone tables
rep("""const ARM_BONES=['DEF-upper_armR','DEF-forearmR','DEF-handR',
  'DEF-f_index01R','DEF-f_index02R','DEF-f_index03R',
  'DEF-f_middle01R','DEF-f_middle02R','DEF-f_middle03R',
  'DEF-f_ring01R','DEF-f_ring02R','DEF-f_ring03R',
  'DEF-f_pinky01R','DEF-f_pinky02R','DEF-f_pinky03R',
  'DEF-thumb01R','DEF-thumb02R','DEF-thumb03R'];""",
    """const ARM_BONES=['DEF-upper_armR','DEF-forearmR','DEF-handR',
  'DEF-f_index01R','DEF-f_index02R','DEF-f_index03R',
  'DEF-f_middle01R','DEF-f_middle02R','DEF-f_middle03R',
  'DEF-f_ring01R','DEF-f_ring02R','DEF-f_ring03R',
  'DEF-f_pinky01R','DEF-f_pinky02R','DEF-f_pinky03R',
  'DEF-thumb01R','DEF-thumb02R','DEF-thumb03R'];
const ARM_BONES_L=['DEF-upper_armL','DEF-forearmL','DEF-handL',
  'DEF-f_index01L','DEF-f_index02L','DEF-f_index03L',
  'DEF-f_middle01L','DEF-f_middle02L','DEF-f_middle03L',
  'DEF-f_ring01L','DEF-f_ring02L','DEF-f_ring03L',
  'DEF-f_pinky01L','DEF-f_pinky02L','DEF-f_pinky03L',
  'DEF-thumb01L','DEF-thumb02L','DEF-thumb03L'];""")
rep("""  thumb:['DEF-thumb01R','DEF-thumb02R','DEF-thumb03R']};""",
    """  thumb:['DEF-thumb01R','DEF-thumb02R','DEF-thumb03R']};
const FINGER_BONES_L={index:['DEF-f_index01L','DEF-f_index02L','DEF-f_index03L'],
  middle:['DEF-f_middle01L','DEF-f_middle02L','DEF-f_middle03L'],
  ring:['DEF-f_ring01L','DEF-f_ring02L','DEF-f_ring03L'],
  pinky:['DEF-f_pinky01L','DEF-f_pinky02L','DEF-f_pinky03L'],
  thumb:['DEF-thumb01L','DEF-thumb02L','DEF-thumb03L']};""")

# 5. corr bones + FSMP cheek sets (both sides)
rep("  'nasolabialLowerR','cheekUpperL','cheekUpperR','cheekLowerL','cheekLowerR',",
    "  'nasolabialLowerR','nasolabialLowerL','cheekUpperL','cheekUpperR','cheekLowerL','cheekLowerR',")
rep("""const FSMP_CHEEK=new Set(['lipcornerr','nasolabialmouthcornerr','nasolabiallowerr','cheekupperr','cheeklowerr']);
// ...of which these 3 get the corner drive (the clip's OWN corr on each):
const CORNER_DRIVE=new Set(['lipcornerr','nasolabialmouthcornerr','cheeklowerr']);""",
    """const FSMP_CHEEK=new Set(['lipcornerr','nasolabialmouthcornerr','nasolabiallowerr','cheekupperr','cheeklowerr']);
// ...of which these 3 get the corner drive (the clip's OWN corr on each):
const CORNER_DRIVE=new Set(['lipcornerr','nasolabialmouthcornerr','cheeklowerr']);
// LEFT mirror (Lane 4): same 5 / same 3, sanitized L names:
const FSMP_CHEEK_L=new Set(['lipcornerl','nasolabialmouthcornerl','nasolabiallowerl','cheekupperl','cheeklowerl']);
const CORNER_DRIVE_L=new Set(['lipcornerl','nasolabialmouthcornerl','cheeklowerl']);""")
rep("    if(FSMP_CHEEK.has(sn) && !CORNER_DRIVE.has(sn)) continue; // lattice only",
    "    if((FSMP_CHEEK.has(sn) && !CORNER_DRIVE.has(sn)) || (FSMP_CHEEK_L.has(sn) && !CORNER_DRIVE_L.has(sn))) continue; // lattice only")

# 6. L palm-frame vars
rep("let headAxesRest=null, handLocalPalm=null, handLocalPalmInv=null, handLocalPalmZ=null;",
    "let headAxesRest=null, handLocalPalm=null, handLocalPalmInv=null, handLocalPalmZ=null;\nlet handLocalPalmL=null, handLocalPalmInvL=null, handLocalPalmZL=null;")

# 7. poseArm -> side-parameterised (span replace incl. its header comment)
span('/* v3 poseArm, with ONE change:', '/* corr application (v3) with the FSMP replacement:',
"""/* TWO-HAND poseArm (Lane 4): the v3 two-bone IK, side-parameterised.
 * The palm frame maps through the SOLVE-cam basis (solveCamM, from clip
 * cfg), not the render camera — the render camera is a free choice per
 * ?cam= and must never move the arm. L uses the DEF-...L bones, the
 * mirrored pole (+x), the L palm frame (handLocalPalmInvL/ZL, built at
 * init from the L skeleton), and the mirrored finger map. Curl axis/sign
 * are the same local values as R: the L bones' local axes are mirrored
 * in the skeleton, so the same local rotation curls the same anatomical
 * way (verified own-eyes on the wide-cam smoke frames; if a finger
 * hyperextends, flip the sign for that side).
 * L PALM (iteration 2, 2026-11-17): the L hand rotation is the R hand
 * rotation mirrored by CONJUGATION across the head sagittal plane
 * (R' = M.R.M, M = reflection across the GEOMETRIC head sagittal plane,
 * built from headAxesRest rotated by the head delta — the headBone quat
 * is tilted a few degrees off the geometric axes and the first version
 * used it, leaving up to ~40 mm of finger-direction error at f0). A
 * reflected palm basis has det -1 and cannot be a quaternion; the
 * 180-deg-about-cam-Y palm mirror in harness v1 was proved wrong by
 * the f0 smoke (L fingertip 74.8 mm from the corner, pointing at the
 * camera). The clip's armL.palm is a straight copy of arm.palm; the
 * conjugation below does the mirroring. L therefore uses the R palmInv. */
const ARM_SIDE={
  R:{upper:'DEF-upper_armR',fore:'DEF-forearmR',hand:'DEF-handR',fingers:FINGER_BONES,
     pole:[-0.30,-0.42,-0.28],palmInv:()=>handLocalPalmInv,palmZ:()=>handLocalPalmZ},
  L:{upper:'DEF-upper_armL',fore:'DEF-forearmL',hand:'DEF-handL',fingers:FINGER_BONES_L,
     pole:[0.30,-0.42,-0.28],palmInv:()=>handLocalPalmInv,palmZ:()=>handLocalPalmZ}
};
function poseArm(arm, side){
  if(!arm) return;
  side = side || 'R';
  const S = ARM_SIDE[side];
  const cfg=window.__cfg;
  const dq=headDelta();
  const eyeMidNow=wPos(bones['eyeL']).add(wPos(bones['eyeR'])).multiplyScalar(0.5);
  const wOff=new THREE.Vector3();
  for(let k=0;k<3;k++) wOff.addScaledVector(headAxesRest[k].clone().applyQuaternion(dq), arm.wrist[k]*window.__adriIOD);
  const wristW=eyeMidNow.add(wOff);
  const S0=wPos(bones[S.upper]);
  const L1=S0.distanceTo(wPos(bones[S.fore])), L2=wPos(bones[S.fore]).distanceTo(wPos(bones[S.hand]));
  const Sp=wPos(bones[S.upper]);
  const target=wristW.clone();
  const toW=target.clone().sub(Sp); let d=toW.length();
  const maxD=(L1+L2)*0.999; if(d>maxD){ toW.multiplyScalar(maxD/d); d=maxD; target.copy(Sp).add(toW); }
  const dir=toW.clone().normalize();
  const a=(L1*L1 - L2*L2 + d*d)/(2*d);
  const hh=Math.sqrt(Math.max(L1*L1 - a*a, 0));
  const poleW=Sp.clone().add(new THREE.Vector3(S.pole[0],S.pole[1],S.pole[2]));
  let poleDir=poleW.sub(Sp); poleDir.add(dir.clone().multiplyScalar(-poleDir.dot(dir))).normalize();
  const E=Sp.clone().add(dir.clone().multiplyScalar(a)).add(poleDir.multiplyScalar(hh));
  aimBone(bones[S.upper], bones[S.fore], E.clone().sub(Sp));
  aimBone(bones[S.fore], bones[S.hand], target.clone().sub(E));
  scene.updateMatrixWorld(true);
  // palm frame: clip axes are in SOLVE-camera space (x right, y DOWN, z
  // toward viewer); solveCamM columns are that camera's world basis.
  const cR=new THREE.Vector3().setFromMatrixColumn(solveCamM,0);
  const cU=new THREE.Vector3().setFromMatrixColumn(solveCamM,1);
  const cB=new THREE.Vector3().setFromMatrixColumn(solveCamM,2);
  const toWorld=(v)=>cR.clone().multiplyScalar(v[0]).add(cU.clone().multiplyScalar(v[1])).add(cB.clone().multiplyScalar(v[2])).normalize();
  const B=new THREE.Matrix4().makeBasis(toWorld(arm.palm.x), toWorld(arm.palm.y), toWorld(arm.palm.z));
  let qw=new THREE.Quaternion().setFromRotationMatrix(B.clone().multiply(S.palmInv()));
  if(side==='L'){
    // Mirror the hand rotation across the GEOMETRIC head sagittal plane
    // (Lane 4 iteration 2): R' = M.R.M, M = R_head.diag(-1,1,1).R_head^-1
    // with R_head built from headAxesRest rotated by the head delta.
    // (First version conjugated with the headBone quat; the bone's axes
    // sit a few degrees off the geometric axes, leaving up to ~40 mm of
    // finger-direction error at f0.)
    const Rh=new THREE.Matrix4().makeBasis(
      headAxesRest[0].clone().applyQuaternion(dq),
      headAxesRest[1].clone().applyQuaternion(dq),
      headAxesRest[2].clone().applyQuaternion(dq));
    const Mm=new THREE.Matrix4().multiplyMatrices(Rh, new THREE.Matrix4().makeScale(-1,1,1)).multiply(Rh.clone().transpose());
    const rR=new THREE.Matrix4().makeRotationFromQuaternion(qw);
    const rL=new THREE.Matrix4().multiplyMatrices(Mm,rR).multiply(Mm);
    qw=new THREE.Quaternion().setFromRotationMatrix(rL);
  }
  setWorldQuat(bones[S.hand], qw);
  const ax=new THREE.Vector3(cfg.curlAxis[0],cfg.curlAxis[1],cfg.curlAxis[2]);
  const tax=new THREE.Vector3(cfg.thumbAxis[0],cfg.thumbAxis[1],cfg.thumbAxis[2]);
  for(const fname in S.fingers){
    const curls=(arm.curls&&arm.curls[fname])||[0,0,0];
    const isThumb=fname==='thumb';
    S.fingers[fname].forEach((bn,j)=>{
      const b=bones[bn]; if(!b) return;
      const q=new THREE.Quaternion().setFromAxisAngle(isThumb?tax:ax, (isThumb?cfg.thumbSign:cfg.curlSign)*(curls[j]||0));
      b.quaternion.copy(rest[bn].q).multiply(q);
    });
  }
  if(side==='L') window.__lastWristWL=[+wristW.x.toFixed(4),+wristW.y.toFixed(4),+wristW.z.toFixed(4)];
  else window.__lastWristW=[+wristW.x.toFixed(4),+wristW.y.toFixed(4),+wristW.z.toFixed(4)];
}

""")

# 8. __applyFrame: pose both arms
rep("  if(d.arm) poseArm(d.arm);",
    "  if(d.arm) poseArm(d.arm,'R');\n  if(d.armL) poseArm(d.armL,'L');")

# 9. poke: replace whole FSMP-poke section (comment + anchor + function)
span('/* FSMP poke from the cleaned fingertip.', '/* Cheek mesh follows the lattice by CPU skinning',
"""/* FSMP poke from the cleaned fingertip — TWO-HAND (Lane 4).
 * Same W10 pattern per side: force follows the clip's OWN corner-corr
 * magnitude (the measured drag), direction = head-carried outward+forward
 * ((-1,0,0.3) for R, (+1,0,0.3) for L). Force = clamp(|corr|/30mm,0,1)*0.6 N.
 * Poke only inside the hook beat. L lattice bone fsmp_cheek_L_r0_c2
 * (grid has 19 L + 19 R virtual bones; weights cover both cheeks).
 * Per-side diagnostics: lastDragMm/lastForceN (R), lastDragMmL/lastForceNL (L).
 * Contact (Lane 5 owns the contract): this lane reports the per-frame
 * fingertip-to-corner distance in __measure (tipCornerRmm/tipCornerLmm)
 * + own-eyes interpenetration check; it does not fork Lane 5's solver. */
let hookAnchorHead = null; // fingertip in head-local coords at f0 (diagnostic)
let hookAnchorHeadL = null;
function pokeSide(i, corr, side){
  const isL = side === 'L';
  const tipBone = bones[isL ? 'DEF-f_index03L' : 'DEF-f_index03R'];
  const hookBone = isL ? HOOK_BONE_L : HOOK_BONE;
  const corrKey = isL ? 'lipCornerL' : 'lipCornerR';
  const dirH = new THREE.Vector3(isL ? 1 : -1, 0, 0.3).normalize();
  if(i < HOOK_BEAT[0] || i >= HOOK_BEAT[1]) return;
  if(tipBone){
    const tip = wPos(tipBone);
    const hQ = wQuat(headBone), hP = wPos(headBone);
    const tipHead = tip.clone().sub(hP).applyQuaternion(hQ.clone().invert());
    if(i === PLANT_ANCHOR_FRAME){
      if(isL) hookAnchorHeadL = tipHead.clone(); else hookAnchorHead = tipHead.clone();
    } else {
      const anchor = isL ? hookAnchorHeadL : hookAnchorHead;
      if(anchor){
        const drag = Math.max(0, tipHead.clone().sub(anchor).dot(dirH) * 1000);
        if(isL) lastDragMmL = +drag.toFixed(2); else lastDragMm = +drag.toFixed(2);
      }
    }
  }
  const c = corr && corr[corrKey];
  if(!c) return;
  const corrMagMm = Math.hypot(c[0], c[1], c[2]) * 1000;
  if(corrMagMm < 0.5) return;
  const forceN = Math.min(corrMagMm, 30) / 30 * 0.6;
  if(isL) lastForceNL = +forceN.toFixed(3); else lastForceN = +forceN.toFixed(3);
  const dq = headDelta();
  const dirW = new THREE.Vector3(isL ? 1 : -1, 0, 0.3).applyQuaternion(dq).normalize();
  try{ fsmpHandle.poke(hookBone, [dirW.x, dirW.y, dirW.z], forceN); }
  catch(e){ window.__err='poke: '+e.message; }
}
function pokeFromFingertip(i, corr){
  lastDragMm = 0; lastForceN = 0; lastDragMmL = 0; lastForceNL = 0;
  pokeSide(i, corr, 'R');
  pokeSide(i, corr, 'L');
}

""")

# 10. L palm frame at init (after the R palm-frame construction)
rep("""  handLocalPalmZ=lz.clone();""",
    """  handLocalPalmZ=lz.clone();
  // LEFT palm frame, same construction from the L skeleton.
  {
    const OL=wPos(bones['DEF-handL']);
    const kWL=wPos(bones['DEF-f_index01L']).sub(wPos(bones['DEF-f_pinky01L']));
    const fWL=wPos(bones['DEF-f_middle01L']).sub(OL);
    let zWL=new THREE.Vector3().crossVectors(fWL,kWL).normalize();
    let xWL=kWL.clone().addScaledVector(zWL,-kWL.dot(zWL)).normalize();
    let yWL=new THREE.Vector3().crossVectors(zWL,xWL);
    const hqInvL=wQuat(bones['DEF-handL']).invert();
    const lxL=xWL.clone().applyQuaternion(hqInvL), lyL=yWL.clone().applyQuaternion(hqInvL), lzL=zWL.clone().applyQuaternion(hqInvL);
    handLocalPalmL=new THREE.Matrix4().makeBasis(lxL,lyL,lzL);
    handLocalPalmInvL=handLocalPalmL.clone().invert();
    handLocalPalmZL=lzL.clone();
  }""")

# 11. driven set: L arm bones
rep("  for(const nm of ARM_BONES) driven.add(nm);",
    "  for(const nm of ARM_BONES) driven.add(nm);\n  for(const nm of ARM_BONES_L) driven.add(nm);")

# 12. diagnostics at init
rep("  window.__cornerBones = CORNER_DRIVE.size;",
    "  window.__cornerBones = CORNER_DRIVE.size;\n  window.__leftArmFound = !!(bones['DEF-upper_armL'] && bones['DEF-handL'] && bones['DEF-f_index03L']);\n  window.__leftPalm = !!handLocalPalmL;")

# 13. __measure: L hook mag (after the R hook-mag if-block)
rep("""  // corner drag, head-motion-compensated. The head rotates about the""",
    """  const hookL = sys.bones.get(HOOK_BONE_L.toLowerCase());
  let hookMagMmL = null, hookMagHeadMmL = null;
  if (hookL) {
    const p = hookL.rig.getWorldTransform().getOrigin();
    const r = restPos[HOOK_BONE_L.toLowerCase()];
    hookMagMmL = +((Math.hypot(p.x()-r[0], p.y()-r[1], p.z()-r[2]))*1000).toFixed(2);
    const hf = dispHeadFrame(HOOK_BONE_L);
    if(hf) hookMagHeadMmL = +Math.hypot(hf[0], hf[1], hf[2]).toFixed(2);
  }
  // corner drag, head-motion-compensated. The head rotates about the""")

# 14. __measure: tip-corner distances (before the return object)
rep("""  const patchTotal = measurePatchTotal();""",
    """  const patchTotal = measurePatchTotal();
  const tipRw = bones['DEF-f_index03R'] ? wPos(bones['DEF-f_index03R']) : null;
  const tipLw = bones['DEF-f_index03L'] ? wPos(bones['DEF-f_index03L']) : null;
  const cLb = bones['lipCornerL'];
  const tipCornerRmm = (tipRw && cRb) ? +(tipRw.distanceTo(wPos(cRb))*1000).toFixed(2) : null;
  const tipCornerLmm = (tipLw && cLb) ? +(tipLw.distanceTo(wPos(cLb))*1000).toFixed(2) : null;""")

# 15. __measure return: L fields
rep("    fingertipDragMm: lastDragMm, pokeForceN: lastForceN,",
    "    fingertipDragMm: lastDragMm, pokeForceN: lastForceN,\n    fingertipDragMmL: lastDragMmL, pokeForceNL: lastForceNL,\n    hookMagHeadMmL, hookMagMmL, tipCornerRmm, tipCornerLmm,")
rep("    idxTip:P('DEF-f_index03R'), elbowP, shoulderP,",
    "    idxTip:P('DEF-f_index03R'), idxTipL:P('DEF-f_index03L'), elbowP, shoulderP,\n    wristWL: window.__lastWristWL || null,")

# 16. Center-lip parting + LOWER-LIP DIRECTION FIX (Lane 4 iteration 2):
# mouthLowerDown/UpperUp move only the inner/outer lip bones, NOT the
# center lip bones (lipLowerMiddle/lipUpperMiddle) — so the lip-parting
# coupling in the clip changed the mouth SIDES but the center gap
# (lipUp-lipLow in measures) stayed 20.4 mm at f0. Each side also moves
# the center lip by 0.004 (symmetric drive totals 0.008 at the center,
# matching the 0.008 the sides get). The center lip is shared, so
# per-side 0.004.
# DIRECTION BUG (v3 latent, measured 2026-11-17): the lower lip's parent
# (lowerFaceRig) is rotated ~67 deg about X, so parent -y in head space
# is (0,+0.388,-0.922) — UP and BACK. The v3 offset (0,-0.008,0) pushes
# the lower lip INTO the mouth instead of down (measured: lipLow delta
# [+1,+2,-6.4] mm for a commanded down-move; GLB hierarchy confirms).
# The parent-space unit vector for TRUE head-down is (0,+0.388,+0.922):
# sides get 0.008/unit along it, center 0.004/side along it. The upper
# lip is unaffected (its parent -y IS head-down; transfer measured ~100%).
rep("  D['mouthLowerDownLeft']=(a,w)=>{ for(const n of mapping.mapping['mouthLowerDownLeft'].targets) a.T(san(n),0,-0.008*w,0); };",
    "  D['mouthLowerDownLeft']=(a,w)=>{ for(const n of mapping.mapping['mouthLowerDownLeft'].targets) a.T(san(n),0,0.0031*w,0.0074*w); a.T('lipLowerMiddle',0,0.0016*w,0.0037*w); };")
rep("  D['mouthLowerDownRight']=(a,w)=>{ for(const n of mapping.mapping['mouthLowerDownRight'].targets) a.T(san(n),0,-0.008*w,0); };",
    "  D['mouthLowerDownRight']=(a,w)=>{ for(const n of mapping.mapping['mouthLowerDownRight'].targets) a.T(san(n),0,0.0031*w,0.0074*w); a.T('lipLowerMiddle',0,0.0016*w,0.0037*w); };")
rep("  D['mouthUpperUpLeft']=(a,w)=>{ for(const n of mapping.mapping['mouthUpperUpLeft'].targets) a.T(san(n),0,0.008*w,0); };",
    "  D['mouthUpperUpLeft']=(a,w)=>{ for(const n of mapping.mapping['mouthUpperUpLeft'].targets) a.T(san(n),0,0.008*w,0); a.T('lipUpperMiddle',0,0.004*w,0); };")
rep("  D['mouthUpperUpRight']=(a,w)=>{ for(const n of mapping.mapping['mouthUpperUpRight'].targets) a.T(san(n),0,0.008*w,0); };",
    "  D['mouthUpperUpRight']=(a,w)=>{ for(const n of mapping.mapping['mouthUpperUpRight'].targets) a.T(san(n),0,0.008*w,0); a.T('lipUpperMiddle',0,0.004*w,0); };")

open(OUT, 'w').write(s)
print('wrote', OUT, len(s), 'bytes (v2 was', orig_len, ')')
# sanity: no leftover v2-only references that should have changed
assert "fetch('clip-twohand.json')" in s
assert 'ARM_BONES_L' in s and 'FINGER_BONES_L' in s
assert 'pokeSide' in s and 'HOOK_BONE_L' in s
assert 'tipCornerLmm' in s
assert s.count("poseArm(d.arm,'R')") == 1 and s.count("poseArm(d.armL,'L')") == 1
print('sanity checks passed')
