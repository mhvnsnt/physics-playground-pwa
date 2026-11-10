#!/usr/bin/env python3
"""drive_diag.py — time-domain verification of the v3/v4 tissue drive.

WHY THIS EXISTS (the v4 audit's central finding): every prior verdict
in this pipeline was computed on transfer functions or on telemetry
summaries. This script closes the loop in the TIME domain: it drives
the EXACT tissue3.js FatPair integrator with sinusoid anchor motion
whose amplitude equals the VERTICAL ANCHOR DISPLACEMENT implied by the
measured anchor accelerations (a/(2 pi f)^2 at the fitted phasor amps),
and reads back the surface offsets. Run on the v3 parameters it
reproduces the v3 render's starved cheeks from pure drive numbers —
the integrator is exonerated, the drive level is convicted:

  v3 cheek sim @0.94 Hz (anchor amp 1.16 cm = acc 0.405/(2pi f)^2):
    surface offset amp 0.29 cm, surface p2p ~0.6 cm,
    vs the study's vertical surface target 2.5-3.5 cm p2p.
  v3 sim @1.88: offset 0.77 cm (Z/Y 0.86 x anchor 0.32 cm... see log).

The v4 correction is then stated as a DRIVE requirement, not a spring
change: the anchor vertical displacement at 0.94 Hz must reach the
per-side hip vertical amplitude the study measured (L 18.7 px /
R 24.1 px p2p = 3.5 / 4.5 cm at 1.88 mm/px, whole-clip active window),
which solve4's roll+giration injection + DRIVE_GAIN fit delivers.
This script re-runs after the v4 render (delta4.py reports the same
quantities from the actual render log).
"""
import json, subprocess, sys
FPS = 29.97
JS = r"""
const M=require('/home/hatch/workspace/_adri-waddle-v3-20261109/src/math3.js');
const {FatPair}=require('/home/hatch/workspace/_adri-waddle-v3-20261109/src/tissue3.js');
const FPS=29.97;
function fitPhasor(series,t0,f){const w=2*Math.PI*f;let cc=0,ss=0,cs=0,c1=0,s1=0,xc=0,xs=0,x1=0,n=0;
 for(let i=t0;i<series.length;i++){const t=i/FPS,c=Math.cos(w*t),s=Math.sin(w*t),x=series[i];
 cc+=c*c;ss+=s*s;cs+=c*s;c1+=c;s1+=s;xc+=x*c;xs+=x*s;x1+=x;n++;}
 const A=[[cc,cs,c1],[cs,ss,s1],[c1,s1,n]],bv=[xc,xs,x1];
 const det=A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1])-A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])+A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0]);
 const rep=(col)=>{const Mx=A.map((row,r)=>row.map((v,c)=>c===col?bv[r]:v));
  return (Mx[0][0]*(Mx[1][1]*Mx[2][2]-Mx[1][2]*Mx[2][1])-Mx[0][1]*(Mx[1][0]*Mx[2][2]-Mx[1][2]*Mx[2][0])+Mx[0][2]*(Mx[1][0]*Mx[2][1]-Mx[1][1]*Mx[2][0]))/det;};
 const a=rep(0),b=rep(1); return {amp:Math.hypot(a,b),phi:Math.atan2(b,a)};}
function simY(params, f, anchorAmp, seconds=14){
 const pair=new FatPair([-0.1295,-0.0245,-0.1194],[0.1295,-0.0245,-0.1194],params,M,[0,1,0]);
 const steps=Math.floor(seconds*FPS), off=[], surf=[];
 for(let i=0;i<steps;i++){const t=i/FPS,y=anchorAmp*Math.sin(2*Math.PI*f*t);
  const frame={origin:[0,0.889+y,0],basis:[[1,0,0],[0,1,0],[0,0,1]]};
  const o=pair.step(1/FPS,frame,null); off.push(o.L[1]); surf.push(y+o.L[1]);}
 const t0=Math.floor(8*FPS);
 const po=fitPhasor(off,t0,f), ps=fitPhasor(surf,t0,f);
 return {offAmp:po.amp, surfAmp:ps.amp, surfLagMs:0};}
const T3=require('/home/hatch/workspace/_adri-waddle-v3-20261109/src/tissue3.json');
const T4=JSON.parse(require('fs').readFileSync('/home/hatch/workspace/_adri-waddle-v4-20261109/params/tissue4.json','utf8'));
function P(j){return {m:j.m_kg_per_side,k:j.k_N_m,c:j.c_Ns_m,gravityScale:j.gravityScale,maxOffset:j.maxOffset_m,
 contactK:j.contactK_N_m,contactC:j.contactC_Ns_m,contactGap:j.contactGap_m,contactAxisLocal:j.contactAxisLocal};}
const out={};
for(const [name,prm] of [['cheek_v3',P(T3.cheek)],['breast_v3',P(T3.breast)],['cheek_v4',P(T4.cheek)],['breast_v4',P(T4.breast)]]){
 out[name]={};
 for(const [f,acc] of [[0.94,0.405],[1.88,0.449]]){
  const A=acc/Math.pow(2*Math.PI*f,2);
  const r=simY(prm,f,A); out[name][f]={anchorAmp_cm:A*100, offAmp_cm:r.offAmp*100, surfAmp_cm:r.surfAmp*100};
 }}
console.log(JSON.stringify(out,null,1));
"""
r = subprocess.run(["node", "-e", JS], capture_output=True, text=True)
print(r.stdout or r.stderr[-2000:])
if r.returncode == 0:
    json.dump(json.loads(r.stdout), open("/home/hatch/workspace/_adri-waddle-v4-20261109/drive_diag.json", "w"), indent=1)
    print("wrote drive_diag.json")
