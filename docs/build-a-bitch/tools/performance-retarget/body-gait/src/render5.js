// Node software renderer for the Adri waddle proof video.
// Same scene/pose/ camera as www/index.html (Chromium is unusable in this
// cell: SIGTRAP at startup), rendered with a typed-array rasterizer:
// GLB skinning -> perspective projection -> z-buffered textured triangles
// with the page's light rig approximated as hemisphere + 2 directional
// lambert terms. Frames stream to ffmpeg (libx264) via stdin.
'use strict';
const fs=require('fs'), path=require('path'), {spawn, execFileSync}=require('child_process');
const M=require('./math3.js');
const {loadGLB}=require('./glb.js');
const {createPose5}=require('./pose5.js');
const WORK='/home/hatch/workspace/_adri-waddle-v5-20261109';
const W=720, H=1280, NF=process.argv[2]?+process.argv[2]:188;
const OUTNAME=process.argv[3]||'out.mp4';
const STILLS=new Set([20,55,110,165]);

const G=loadGLB(path.join(WORK,'src','Adri_small.glb'));
if(process.env.PRIMCOLOR){ G.materials.forEach((m,i)=>{ m.tex=null; const r=((i*97)%255)/255, g=((i*57+80)%255)/255, b=((i*181+30)%255)/255; m.factor=[r,g,b,1]; }); }
const anim=JSON.parse(fs.readFileSync(path.join(WORK,'anim5.json'),'utf8'));
const pose=createPose5(G, anim);
console.log('segLen', JSON.stringify(pose.segLen));

// ---- world matrices for all nodes, one DFS per frame ----
const worldMats=new Map();
function updateWorld(n, parentM){
  const lm=M.mcompose(n.p,n.q,n.s);
  const wm=parentM?M.mmul(parentM,lm):lm;
  worldMats.set(n, wm);
  for(const c of n.children) updateWorld(c, wm);
}
// ---- skinning ----
const skinMats=G.joints.map(()=>new Float32Array(16));
function computeSkin(){
  updateWorld(G.wrap, null);
  for(let j=0;j<G.joints.length;j++){
    skinMats[j].set(M.mmul(worldMats.get(G.joints[j]), G.invBind[j]));
  }
}
// skinned vertex cache per prim
const primCache=G.prims.map(pr=>{
  const n=pr.pos.length/3;
  return {sp:new Float32Array(n*3), sn:new Float32Array(n*3)};
});
function skinPrim(pi){
  const pr=G.prims[pi], C=primCache[pi];
  const {pos,nor,uv,joints,wgt,idx}=pr;
  const jIs16=joints.BYTES_PER_ELEMENT===2;
  for(let v=0;v<pos.length/3;v++){
    let px=0,py=0,pz=0,nx=0,ny=0,nz=0;
    const x=pos[v*3],y=pos[v*3+1],z=pos[v*3+2];
    const ox=nor[v*3],oy=nor[v*3+1],oz=nor[v*3+2];
    for(let k=0;k<4;k++){
      const w=wgt[v*4+k]; if(w===0) continue;
      const m=skinMats[joints[v*4+k]];
      px+=w*(m[0]*x+m[4]*y+m[8]*z+m[12]); py+=w*(m[1]*x+m[5]*y+m[9]*z+m[13]); pz+=w*(m[2]*x+m[6]*y+m[10]*z+m[14]);
      nx+=w*(m[0]*ox+m[4]*oy+m[8]*oz); ny+=w*(m[1]*ox+m[5]*oy+m[9]*oz); nz+=w*(m[2]*ox+m[6]*oy+m[10]*oz);
    }
    C.sp[v*3]=px; C.sp[v*3+1]=py; C.sp[v*3+2]=pz;
    const il=1/(Math.hypot(nx,ny,nz)||1);
    C.sn[v*3]=nx*il; C.sn[v*3+1]=ny*il; C.sn[v*3+2]=nz*il;
  }
}
// ---- ground discs (page: floor circle r7 lambert #1b1b1f at y=-0.001, disc r1.15 basic #2e2e34 at y=0) ----
function discGeo(r,y,seg){
  const verts=[[0,y,0]], nors=[[0,1,0]], tris=[];
  for(let i=0;i<=seg;i++){ const a=i/seg*Math.PI*2; verts.push([Math.cos(a)*r,y,Math.sin(a)*r]); nors.push([0,1,0]); }
  for(let i=1;i<=seg;i++) tris.push([0,i,i+1]);
  return {verts,nors,tris};
}
const FLOOR=discGeo(7,-0.001,48), DISC=discGeo(1.15,0,40);
// ---- sRGB LUTs ----
const s2l=new Float32Array(256), l2s=new Uint8Array(4096);
for(let i=0;i<256;i++){ const c=i/255; s2l[i]=c<=0.04045?c/12.92:Math.pow((c+0.055)/1.055,2.4); }
for(let i=0;i<4096;i++){ const c=i/4095; const s=c<=0.0031308?c*12.92:1.055*Math.pow(c,1/2.4)-0.055; l2s[i]=Math.max(0,Math.min(255,Math.round(s*255))); }
const EXPOSURE=1.2;
// ---- lights (page rig) ----
const L1=M.vnorm([2.5,3.5,2.0]), L2=M.vnorm([-2.0,1.5,-2.5]);
const RIM=[0.867,0.894,1.0];
function shade(n, texL, factor, out, o){
  const hy=n[1]*0.5+0.5;
  // hemisphere: sky #ffffff, ground #444455 in LINEAR (0.058,0.058,0.091), intensity 0.9
  let r=(0.058+(1-0.058)*hy)*0.9, g=(0.058+(1-0.058)*hy)*0.9, b=(0.091+(1-0.091)*hy)*0.9;
  const d1=Math.max(0, n[0]*L1[0]+n[1]*L1[1]+n[2]*L1[2])*1.1;
  const d2=Math.max(0, n[0]*L2[0]+n[1]*L2[1]+n[2]*L2[2])*0.55;
  r=(r+d1+d2*RIM[0])/Math.PI; g=(g+d1+d2*RIM[1])/Math.PI; b=(b+d1+d2*RIM[2])/Math.PI; // three.js BRDF_Lambert 1/pi
  out[o]  =l2s[Math.max(0,Math.min(4095, Math.round(texL[0]*factor[0]*r*EXPOSURE*4095)))];
  out[o+1]=l2s[Math.max(0,Math.min(4095, Math.round(texL[1]*factor[1]*g*EXPOSURE*4095)))];
  out[o+2]=l2s[Math.max(0,Math.min(4095, Math.round(texL[2]*factor[2]*b*EXPOSURE*4095)))];
}
// ---- frame buffers ----
const fb=new Uint8Array(W*H*3), zb=new Float32Array(W*H);
function renderFrame(cam){
  const dbg={trisIn:0, trisArea:0, pixPass:0, projNull:0}; renderFrame.dbg=dbg;
  fb.fill(0x24); // bg #242428 per channel approx (36)
  for(let i=0;i<fb.length;i+=3){ fb[i]=0x24; fb[i+1]=0x24; fb[i+2]=0x28; }
  zb.fill(-Infinity);
  const eye=cam.pos, tgt=cam.tgt;
  const za=M.vnorm(M.vsub(eye,tgt)), xa=M.vnorm(M.vcross([0,1,0],za)), ya=M.vcross(za,xa);
  const f=1/Math.tan(40*Math.PI/360), aspect=W/H, near=0.05, far=60;
  const cz=(far+near)/(near-far), cw=2*far*near/(near-far);
  function project(p){ // world -> [sx, sy, viewZ, q]
    const dx=p[0]-eye[0], dy=p[1]-eye[1], dz=p[2]-eye[2];
    const vx=dx*xa[0]+dy*xa[1]+dz*xa[2], vy=dx*ya[0]+dy*ya[1]+dz*ya[2], vz=dx*za[0]+dy*za[1]+dz*za[2];
    const w=-vz; if(w<1e-6) return null;
    const nx=(f/aspect)*vx/w, ny=f*vy/w;
    return [(nx*0.5+0.5)*W, (0.5-ny*0.5)*H, vz, 1/w];
  }
  function tri(P, Nr, UV, mat){
    // P: 3 projected verts [sx,sy,vz,q]; Nr: 3 world normals; UV: 3 [u,v] or null
    let [A,B,Cc]=P; let [nA,nB,nC]=Nr; let uvA=UV?UV[0]:null, uvB=UV?UV[1]:null, uvC=UV?UV[2]:null;
    dbg.trisIn++;
    let area=(B[0]-A[0])*(Cc[1]-A[1])-(B[1]-A[1])*(Cc[0]-A[0]);
    if(Math.abs(area)<1e-9) return;
    dbg.trisArea++;
    if(area<0){ const tp=B;B=Cc;Cc=tp; const tn=nB;nB=nC;nC=tn; const tu=uvB;uvB=uvC;uvC=tu; area=-area; }
    const x0=Math.max(0,Math.floor(Math.min(A[0],B[0],Cc[0]))), x1=Math.min(W-1,Math.ceil(Math.max(A[0],B[0],Cc[0])));
    const y0=Math.max(0,Math.floor(Math.min(A[1],B[1],Cc[1]))), y1=Math.min(H-1,Math.ceil(Math.max(A[1],B[1],Cc[1])));
    const tex=mat.tex, fac=mat.factor;
    const tw=tex?tex.w:0, th=tex?tex.h:0, td=tex?tex.data:null;
    const wrapS=mat.wrapS, wrapT=mat.wrapT;
    for(let y=y0;y<=y1;y++){
      const cx=x0+0.5, cy=y+0.5;
      // edge functions E(p) = (next-vert - vert) x (p - vert) for edges BC, CA, AB (opposite A, B, C)
      let eA=((Cc[0]-B[0])*(cy-B[1])-(Cc[1]-B[1])*(cx-B[0]));
      let eB=((A[0]-Cc[0])*(cy-Cc[1])-(A[1]-Cc[1])*(cx-Cc[0]));
      let eC=((B[0]-A[0])*(cy-A[1])-(B[1]-A[1])*(cx-A[0]));
      const dAe_dx=-(Cc[1]-B[1]);
      const dBe_dx=-(A[1]-Cc[1]);
      const dCe_dx=-(B[1]-A[1]);
      for(let x=x0;x<=x1;x++){
        if(eA>=0&&eB>=0&&eC>=0){
          const la=eA/area, lb=eB/area, lc=eC/area;
          const den=la*A[3]+lb*B[3]+lc*Cc[3];
          const vz=(la*A[3]*A[2]+lb*B[3]*B[2]+lc*Cc[3]*Cc[2])/den;
          const pi=y*W+x;
          if(vz>zb[pi]){ dbg.pixPass++;
            const wa=la*A[3]/den, wb=lb*B[3]/den, wc=lc*Cc[3]/den;
            let nx=wa*nA[0]+wb*nB[0]+wc*nC[0], ny=wa*nA[1]+wb*nB[1]+wc*nC[1], nz=wa*nA[2]+wb*nB[2]+wc*nC[2];
            const il=1/(Math.hypot(nx,ny,nz)||1); nx*=il; ny*=il; nz*=il;
            let tl=[1,1,1];
            if(tex){
              let u=wa*uvA[0]+wb*uvB[0]+wc*uvC[0], v=wa*uvA[1]+wb*uvB[1]+wc*uvC[1];
              u=wrapS===10497?u-Math.floor(u):Math.max(0,Math.min(1,u));
              v=wrapT===10497?v-Math.floor(v):Math.max(0,Math.min(1,v));
              // bilinear
              const fx=u*tw-0.5, fy=v*th-0.5;
              let ix=Math.floor(fx), iy=Math.floor(fy);
              const ax=fx-ix, ay=fy-iy;
              const widx=(i,ww)=>wrapS===10497?((i%ww)+ww)%ww:Math.max(0,Math.min(ww-1,i));
              const ix0=widx(ix,tw), ix1=widx(ix+1,tw);
              const iy0=Math.max(0,Math.min(th-1,iy)), iy1=Math.max(0,Math.min(th-1,iy+1));
              const o00=(iy0*tw+ix0)*4, o01=(iy0*tw+ix1)*4, o10=(iy1*tw+ix0)*4, o11=(iy1*tw+ix1)*4;
              tl=[0,0,0];
              for(let ch=0;ch<3;ch++){
                const top=td[o00+ch]*(1-ax)+td[o01+ch]*ax, bot=td[o10+ch]*(1-ax)+td[o11+ch]*ax;
                tl[ch]=s2l[Math.round(top*(1-ay)+bot*ay)];
              }
            }
            zb[pi]=vz;
            shade([nx,ny,nz], tl, fac, fb, pi*3);
          }
        }
        eA+=dAe_dx; eB+=dBe_dx; eC+=dCe_dx;
      }
    }
  }
  // floor + disc (unlit-basic for disc handled by factor-only path with flat normal and fixed color in sRGB)
  function flatTri(geo, ti, colorLin, basic){
    const [i0,i1,i2]=geo.tris[ti];
    const P=[project(geo.verts[i0]), project(geo.verts[i1]), project(geo.verts[i2])];
    if(P.some(p=>!p)) return;
    const Nr=[geo.nors[i0],geo.nors[i1],geo.nors[i2]];
    if(basic){
      // emulate MeshBasicMaterial: write color directly (still z-tested) via special mat
      triBasic(P, colorLin); return;
    }
    tri(P, Nr, null, {tex:null, factor:colorLin, wrapS:10497, wrapT:10497});
  }
  function triBasic(P, srgb){
    let [A,B,Cc]=P;
    let area=(B[0]-A[0])*(Cc[1]-A[1])-(B[1]-A[1])*(Cc[0]-A[0]);
    if(Math.abs(area)<1e-9) return;
    if(area<0){ const tp=B;B=Cc;Cc=tp; area=-area; }
    const x0=Math.max(0,Math.floor(Math.min(A[0],B[0],Cc[0]))), x1=Math.min(W-1,Math.ceil(Math.max(A[0],B[0],Cc[0])));
    const y0=Math.max(0,Math.floor(Math.min(A[1],B[1],Cc[1]))), y1=Math.min(H-1,Math.ceil(Math.max(A[1],B[1],Cc[1])));
    for(let y=y0;y<=y1;y++){
      const cx=x0+0.5, cy=y+0.5;
      let eA=((Cc[0]-B[0])*(cy-B[1])-(Cc[1]-B[1])*(cx-B[0]));
      let eB=((A[0]-Cc[0])*(cy-Cc[1])-(A[1]-Cc[1])*(cx-Cc[0]));
      let eC=((B[0]-A[0])*(cy-A[1])-(B[1]-A[1])*(cx-A[0]));
      for(let x=x0;x<=x1;x++){
        if(eA>=0&&eB>=0&&eC>=0){
          const la=eA/area, lb=eB/area, lc=eC/area;
          const den=la*A[3]+lb*B[3]+lc*Cc[3];
          const vz=(la*A[3]*A[2]+lb*B[3]*B[2]+lc*Cc[3]*Cc[2])/den;
          const pi=y*W+x;
          if(vz>zb[pi]){ zb[pi]=vz; fb[pi*3]=srgb[0]; fb[pi*3+1]=srgb[1]; fb[pi*3+2]=srgb[2]; }
        }
        eA+=-(Cc[1]-B[1]); eB+=-(A[1]-Cc[1]); eC+=-(B[1]-A[1]);
      }
    }
  }
  for(let t=0;t<FLOOR.tris.length;t++) flatTri(FLOOR,t,[0.106,0.106,0.122],false);
  for(let t=0;t<DISC.tris.length;t++) flatTri(DISC,t,[0x2e,0x2e,0x34],true);
  // body prims
  for(let pi2=0;pi2<G.prims.length;pi2++){
    const pr=G.prims[pi2], C=primCache[pi2], mat=G.materials[pr.material];
    const proj=new Array(pr.pos.length/3);
    for(let v=0;v<proj.length;v++) proj[v]=project([C.sp[v*3],C.sp[v*3+1],C.sp[v*3+2]]);
    for(let t=0;t<pr.idx.length;t+=3){
      const i0=pr.idx[t], i1=pr.idx[t+1], i2=pr.idx[t+2];
      const P=[proj[i0],proj[i1],proj[i2]];
      if(P.some(p=>!p)) continue;
      const Nr=[[C.sn[i0*3],C.sn[i0*3+1],C.sn[i0*3+2]],[C.sn[i1*3],C.sn[i1*3+1],C.sn[i1*3+2]],[C.sn[i2*3],C.sn[i2*3+1],C.sn[i2*3+2]]];
      const UV=[[pr.uv[i0*2],pr.uv[i0*2+1]],[pr.uv[i1*2],pr.uv[i1*2+1]],[pr.uv[i2*2],pr.uv[i2*2+1]]];
      tri(P, Nr, UV, mat);
    }
  }
  return fb;
}
// ---- stats helpers ----
function pct(arr, p){ const s=arr.slice().sort((a,b)=>a-b); return s[Math.min(s.length-1, Math.max(0, Math.floor(p/100*s.length)))]; }
function p2p(arr){ return pct(arr,95)-pct(arr,5); }
module.exports={renderFrame, pose, G, computeSkin, skinPrim, primCache, fb, W, H};
// ---- main ----
function writeRetry(file, data){
  for(let a=0;a<60;a++){ try{ fs.writeFileSync(file, data); return; }
    catch(e){ if(a===59) throw e; Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,Math.min(3000,250*(a+1))); } }
}
if(require.main===module){
const STILLS=process.env.STILLS?new Set(process.env.STILLS.split(',').map(Number)):null;
const outDir=path.join(WORK,'frames_adri5'); fs.mkdirSync(outDir,{recursive:true});
const ff=STILLS?null:spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',W+'x'+H,'-r','30','-i','pipe:0',
  '-start_number','0',path.join(outDir,'f%04d.png')], {stdio:['pipe','pipe','inherit']});
const t0=Date.now();
(async()=>{
  pose.warmUp();
  for(let i=0;i<NF;i++){
    const cam=pose.poseFrame(i);
    if(STILLS && !STILLS.has(i)) continue;
    computeSkin();
    for(let pi2=0;pi2<G.prims.length;pi2++) skinPrim(pi2);
    const frame=renderFrame(cam);
    if(STILLS){
      const png=path.join(outDir,'f'+String(i).padStart(4,'0')+'.png');
      const {execFileSync}=require('child_process');
      execFileSync('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',W+'x'+H,'-i','pipe:0','-frames:v','1',png],{input:Buffer.from(frame.buffer, frame.byteOffset, frame.byteLength)});
      console.log('still', i, png);
    } else {
      if(!ff.stdin.write(Buffer.from(frame.buffer, frame.byteOffset, frame.byteLength)))
        await new Promise(res=>ff.stdin.once('drain', res));
    }
    if(i%30===0) console.log('frame', i, ((Date.now()-t0)/1000).toFixed(1)+'s');
  }
  if(ff){ ff.stdin.end(); await new Promise(res=>ff.on('close', res)); }
  writeRetry(path.join(WORK,'solve_log5.json'), JSON.stringify(pose.log));
  console.log('rendered', NF, 'frames in', ((Date.now()-t0)/1000).toFixed(1), 's');
})();
}
