// GLB parser + texture decoding (via ffmpeg to raw RGBA) for the Node renderer.
'use strict';
const fs=require('fs'), path=require('path'), {execFileSync}=require('child_process');
const M=require('./math3.js');
const WORK='/home/hatch/workspace/_adri-waddle-20261108';
const COMP={5120:Int8Array,5121:Uint8Array,5122:Int16Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array};
const NCOMP={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};

function loadGLB(file){
  const buf=fs.readFileSync(file);
  if(buf.readUInt32LE(0)!==0x46546C67) throw new Error('not glb');
  const jlen=buf.readUInt32LE(12);
  const gltf=JSON.parse(buf.toString('utf8',20,20+jlen));
  let bin=null, off=20+jlen;
  while(off<buf.length){ const l=buf.readUInt32LE(off), t=buf.readUInt32LE(off+4);
    if(t===0x004E4942){ bin=buf.subarray(off+8, off+8+l); break; } off+=8+l; }
  if(!bin) throw new Error('no BIN chunk');
  function accessor(ai){
    const a=gltf.accessors[ai], bv=gltf.bufferViews[a.bufferView];
    const CT=COMP[a.componentType], n=NCOMP[a.type];
    const stride=bv.byteStride||CT.BYTES_PER_ELEMENT*n;
    const base=(bv.byteOffset||0)+(a.byteOffset||0);
    const out=new CT(a.count*n);
    if(stride===CT.BYTES_PER_ELEMENT*n){
      new Uint8Array(out.buffer).set(new Uint8Array(bin.buffer, bin.byteOffset+base, a.count*n*CT.BYTES_PER_ELEMENT));
    } else {
      const el=CT.BYTES_PER_ELEMENT*n;
      for(let i=0;i<a.count;i++) new Uint8Array(out.buffer, i*el, el).set(new Uint8Array(bin.buffer, bin.byteOffset+base+i*stride, el));
    }
    return {array:out, itemSize:n, count:a.count, componentType:a.componentType, normalized:!!a.normalized};
  }
  function asFloat(acc){ // to plain Float32Array honoring normalization
    const {array,itemSize,count,componentType,normalized}=acc;
    if(componentType===5126) return array;
    const out=new Float32Array(array.length);
    const div=componentType===5121?255:componentType===5123?65535:1;
    for(let i=0;i<array.length;i++) out[i]=normalized?array[i]/div:array[i];
    return out;
  }
  // nodes
  const nodes=gltf.nodes.map((gn,i)=>{
    let p=[0,0,0], q=[0,0,0,1], s=[1,1,1];
    if(gn.matrix){ const m=new Float32Array(16); const acc=gn.matrix;
      for(let k=0;k<16;k++) m[k]=acc[k];
      const d=M.mdecompose(m); p=d.p; q=d.q; s=d.s; }
    else { if(gn.translation) p=gn.translation.slice(); if(gn.rotation) q=gn.rotation.slice(); if(gn.scale) s=gn.scale.slice(); }
    return {idx:i, name:gn.name||'', p, q, s, children:[], parent:null, mesh:gn.mesh, skin:gn.skin};
  });
  gltf.nodes.forEach((gn,i)=>{ (gn.children||[]).forEach(c=>{ nodes[i].children.push(nodes[c]); nodes[c].parent=nodes[i]; }); });
  const wrap={idx:-1, name:'__wrap__', p:[0,0,0], q:[0,0,0,1], s:[1,1,1], children:[], parent:null};
  (gltf.scenes[gltf.scene||0].nodes).forEach(r=>{ wrap.children.push(nodes[r]); nodes[r].parent=wrap; });
  // name map with three.js traverse overwrite order (DFS pre-order)
  const byName={};
  (function dfs(n){ if(n.name) byName[n.name]=n; n.children.forEach(dfs); })(wrap);
  // skin
  const skin0=gltf.skins[0];
  const ibmAcc=accessor(skin0.inverseBindMatrices);
  const invBind=[]; for(let i=0;i<skin0.joints.length;i++) invBind.push(new Float32Array(ibmAcc.array.buffer, ibmAcc.array.byteOffset+i*64, 16).slice());
  const joints=skin0.joints.map(j=>nodes[j]);
  // meshes
  const prims=[];
  gltf.meshes.forEach(m=>{ m.primitives.forEach(pr=>{
    const pos=accessor(pr.attributes.POSITION);
    const nor=accessor(pr.attributes.NORMAL);
    const uv=accessor(pr.attributes.TEXCOORD_0);
    const jnt=accessor(pr.attributes.JOINTS_0);
    const wgt=accessor(pr.attributes.WEIGHTS_0);
    let idx=null;
    if(pr.indices!=null){ const ia=accessor(pr.indices); idx=ia.array; }
    else { idx=new Uint32Array(pos.count); for(let i=0;i<pos.count;i++) idx[i]=i; }
    prims.push({pos:pos.array, nor:nor.array, uv:uv.array, joints:jnt.array, jointsCT:jnt.componentType,
      wgt:asFloat(wgt), idx, material:pr.material});
  }); });
  // materials + textures
  // Texture decode is fully in-memory: the cell's file writes are flakily
  // blocked (EPERM bursts), so image bytes go to ffmpeg via stdin and the
  // RGBA pixels come back via stdout. Dimensions are parsed from headers.
  function imageDims(b, mime){
    if(mime==='image/png') return {w:b.readUInt32BE(16), h:b.readUInt32BE(20)};
    // JPEG: scan for SOF0/SOF2
    let i=2;
    while(i<b.length-9){ if(b[i]!==0xFF){ i++; continue; }
      const mk=b[i+1];
      if(mk===0xC0||mk===0xC2) return {h:b.readUInt16BE(i+5), w:b.readUInt16BE(i+7)};
      if(mk===0xD8||mk===0x01||(mk>=0xD0&&mk<=0xD9)){ i+=2; continue; }
      i+=2+b.readUInt16BE(i+2);
    }
    throw new Error('jpeg dims not found');
  }
  const imgCache={};
  function decodeImage(ii){
    if(imgCache[ii]) return imgCache[ii];
    const im=gltf.images[ii], bv=gltf.bufferViews[im.bufferView];
    const bytes=Buffer.from(bin.buffer, bin.byteOffset+(bv.byteOffset||0), bv.byteLength);
    const {w,h}=imageDims(bytes, im.mimeType);
    const data=execFileSync('ffmpeg',['-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','rgba','pipe:1'],
      {input:bytes, maxBuffer:1024*1024*1024});
    if(data.length!==w*h*4) throw new Error('img '+ii+' decoded size '+data.length+' != '+w*h*4);
    imgCache[ii]={w,h,data}; return imgCache[ii];
  }
  const materials=(gltf.materials||[]).map(mt=>{
    const pbr=mt.pbrMetallicRoughness||{};
    const out={factor:pbr.baseColorFactor||[1,1,1,1], tex:null, wrapS:10497, wrapT:10497};
    if(pbr.baseColorTexture){ const t=gltf.textures[pbr.baseColorTexture.index];
      out.tex=decodeImage(t.source);
      if(t.sampler!=null){ const s=gltf.samplers[t.sampler]; if(s.wrapS) out.wrapS=s.wrapS; if(s.wrapT) out.wrapT=s.wrapT; }
    }
    return out;
  });
  return {gltf, nodes, wrap, byName, joints, invBind, prims, materials};
}
module.exports={loadGLB};
