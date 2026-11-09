// Minimal vec3/quat/mat4 with three.js-compatible semantics (column-major mat4,
// quaternion multiply a*b applies b first). Written for the Node port of the
// waddle render page (www/index.html) after Chromium became unusable in this cell.
'use strict';
// ---- vec3 as [x,y,z] ----
const v3=(x=0,y=0,z=0)=>[x,y,z];
const vadd=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
const vsub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const vscale=(a,s)=>[a[0]*s,a[1]*s,a[2]*s];
const vdot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const vcross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const vlen=a=>Math.hypot(a[0],a[1],a[2]);
const vnorm=a=>{const l=vlen(a)||1;return [a[0]/l,a[1]/l,a[2]/l];};
const vlerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t];
// ---- quaternion as [x,y,z,w] ----
const qident=()=>[0,0,0,1];
function qmul(a,b){ // three.js Quaternion.multiplyQuaternions(a,b): a*b
  const [ax,ay,az,aw]=a,[bx,by,bz,bw]=b;
  return [ax*bw+aw*bx+ay*bz-az*by,
          ay*bw+aw*by+az*bx-ax*bz,
          az*bw+aw*bz+ax*by-ay*bx,
          aw*bw-ax*bx-ay*by-az*bz];
}
const qconj=q=>[-q[0],-q[1],-q[2],q[3]];
const qinv=q=>{const n=q[0]*q[0]+q[1]*q[1]+q[2]*q[2]+q[3]*q[3];const c=qconj(q);return [c[0]/n,c[1]/n,c[2]/n,c[3]/n];};
function qaxis(ax,ang){const s=Math.sin(ang/2);return [ax[0]*s,ax[1]*s,ax[2]*s,Math.cos(ang/2)];}
function qrot(q,v){ // v' = q * (v,0) * q^-1
  const [qx,qy,qz,qw]=q;
  const ix= qw*v[0]+qy*v[2]-qz*v[1], iy= qw*v[1]+qz*v[0]-qx*v[2], iz= qw*v[2]+qx*v[1]-qy*v[0], iw=-qx*v[0]-qy*v[1]-qz*v[2];
  return [ix*qw+iw*-qx+iy*-qz-iz*-qy, iy*qw+iw*-qy+iz*-qx-ix*-qz, iz*qw+iw*-qz+ix*-qy-iy*-qx];
}
function qFromUnitVectors(a,b){ // both normalized (three.js setFromUnitVectors)
  let r=vdot(a,b)+1;
  let x,y,z,w;
  if(r<1e-8){ r=0;
    if(Math.abs(a[0])>Math.abs(a[2])){ x=-a[1]; y=a[0]; z=0; } else { x=0; y=-a[2]; z=a[1]; }
    w=r;
  } else { const c=vcross(a,b); x=c[0]; y=c[1]; z=c[2]; w=r; }
  const l=Math.hypot(x,y,z,w)||1; return [x/l,y/l,z/l,w/l];
}
function qslerp(a,b,t){ // three.js Quaternion.slerp
  if(t===0) return a.slice(); if(t===1) return b.slice();
  const [ax,ay,az]=a; let [bx,by,bz,bw]=b; let aw=a[3];
  let cos=ax*bx+ay*by+az*bz+aw*bw;
  if(cos<0){ bx=-bx;by=-by;bz=-bz;bw=-bw; cos=-cos; }
  if(cos>=1) return a.slice();
  const sin=Math.sqrt(1-cos*cos);
  if(Math.abs(sin)<1e-3) return [ax*0.5+bx*0.5, ay*0.5+by*0.5, az*0.5+bz*0.5, aw*0.5+bw*0.5].map((v,i,arr)=>{const l=Math.hypot(...arr);return v/l;});
  const ang=Math.atan2(sin,cos), invSin=1/sin;
  const c0=Math.sin((1-t)*ang)*invSin, c1=Math.sin(t*ang)*invSin;
  return [ax*c0+bx*c1, ay*c0+by*c1, az*c0+bz*c1, aw*c0+bw*c1];
}
function qFromMat3(m){ // m: mat4 column-major; R(row,col) = m[col*4+row]
  const [m00,m01,m02,m10,m11,m12,m20,m21,m22]=[m[0],m[4],m[8],m[1],m[5],m[9],m[2],m[6],m[10]];
  const trace=m00+m11+m22; let x,y,z,w;
  if(trace>0){ const s=0.5/Math.sqrt(trace+1); w=0.25/s; x=(m21-m12)*s; y=(m02-m20)*s; z=(m10-m01)*s; }
  else if(m00>m11&&m00>m22){ const s=2*Math.sqrt(1+m00-m11-m22); w=(m21-m12)/s; x=0.25*s; y=(m01+m10)/s; z=(m02+m20)/s; }
  else if(m11>m22){ const s=2*Math.sqrt(1+m11-m00-m22); w=(m02-m20)/s; x=(m01+m10)/s; y=0.25*s; z=(m12+m21)/s; }
  else { const s=2*Math.sqrt(1+m22-m00-m11); w=(m10-m01)/s; x=(m02+m20)/s; y=(m12+m21)/s; z=0.25*s; }
  return [x,y,z,w];
}
// ---- mat4: Float32Array(16) column-major ----
const mident=()=>{const m=new Float32Array(16);m[0]=m[5]=m[10]=m[15]=1;return m;};
function mcompose(p,q,s){
  const [x,y,z,w]=q;
  const x2=x+x,y2=y+y,z2=z+z, xx=x*x2,xy=x*y2,xz=x*z2, yy=y*y2,yz=y*z2,zz=z*z2, wx=w*x2,wy=w*y2,wz=w*z2;
  const [sx,sy,sz]=s; const m=new Float32Array(16);
  m[0]=(1-(yy+zz))*sx; m[1]=(xy+wz)*sx; m[2]=(xz-wy)*sx; m[3]=0;
  m[4]=(xy-wz)*sy; m[5]=(1-(xx+zz))*sy; m[6]=(yz+wx)*sy; m[7]=0;
  m[8]=(xz+wy)*sz; m[9]=(yz-wx)*sz; m[10]=(1-(xx+yy))*sz; m[11]=0;
  m[12]=p[0]; m[13]=p[1]; m[14]=p[2]; m[15]=1;
  return m;
}
function mmul(a,b){ // a*b (apply b first)
  const o=new Float32Array(16);
  for(let c=0;c<4;c++) for(let r=0;r<4;r++){
    o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];
  }
  return o;
}
function mpoint(m,v){ const [x,y,z]=v; const w=m[3]*x+m[7]*y+m[11]*z+m[15];
  return [(m[0]*x+m[4]*y+m[8]*z+m[12])/w,(m[1]*x+m[5]*y+m[9]*z+m[13])/w,(m[2]*x+m[6]*y+m[10]*z+m[14])/w];
}
function mdir(m,v){ const [x,y,z]=v; return [m[0]*x+m[4]*y+m[8]*z, m[1]*x+m[5]*y+m[9]*z, m[2]*x+m[6]*y+m[10]*z]; }
function minv(m){ // general 4x4 inverse via Gauss-Jordan with partial pivoting
  // work row-major internally: A[row][col] = m[col*4+row]
  const A=[]; for(let r=0;r<4;r++){ A.push([m[r],m[4+r],m[8+r],m[12+r], r===0?1:0, r===1?1:0, r===2?1:0, r===3?1:0]); }
  for(let col=0;col<4;col++){
    let piv=col; for(let r=col+1;r<4;r++) if(Math.abs(A[r][col])>Math.abs(A[piv][col])) piv=r;
    if(Math.abs(A[piv][col])<1e-12) return mident();
    if(piv!==col){ const t=A[piv]; A[piv]=A[col]; A[col]=t; }
    const d=A[col][col]; for(let j=0;j<8;j++) A[col][j]/=d;
    for(let r=0;r<4;r++){ if(r===col) continue; const f=A[r][col]; if(f===0) continue;
      for(let j=0;j<8;j++) A[r][j]-=f*A[col][j]; }
  }
  const o=new Float32Array(16);
  for(let r=0;r<4;r++) for(let c=0;c<4;c++) o[c*4+r]=A[r][4+c];
  return o;
}
function mdecompose(m){ // three.js decompose: position, quaternion, scale
  const p=[m[12],m[13],m[14]];
  let sx=Math.hypot(m[0],m[1],m[2]), sy=Math.hypot(m[4],m[5],m[6]), sz=Math.hypot(m[8],m[9],m[10]);
  const det=m[0]*(m[5]*m[10]-m[6]*m[9])-m[4]*(m[1]*m[10]-m[2]*m[9])+m[8]*(m[1]*m[6]-m[2]*m[5]);
  if(det<0) sx=-sx;
  const r=new Float32Array(16);
  const ix=1/sx, iy=1/sy, iz=1/sz;
  r[0]=m[0]*ix; r[1]=m[1]*ix; r[2]=m[2]*ix;
  r[4]=m[4]*iy; r[5]=m[5]*iy; r[6]=m[6]*iy;
  r[8]=m[8]*iz; r[9]=m[9]*iz; r[10]=m[10]*iz;
  return {p, q:qFromMat3(r), s:[sx,sy,sz]};
}
module.exports={v3,vadd,vsub,vscale,vdot,vcross,vlen,vnorm,vlerp,qident,qmul,qconj,qinv,qaxis,qrot,qFromUnitVectors,qslerp,mident,mcompose,mmul,mpoint,mdir,minv,mdecompose};
