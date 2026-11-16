'use strict';
/**
 * glb-inspect.js — read a .glb and report what is inside it.
 * Pure Node, no downloads, no Blender, no Unreal needed.
 * Usage: node glb-inspect.js <file.glb>
 * This is a structural read (header + JSON chunk + triangle estimate).
 * It is NOT the Khronos validator — for that, run gltf-transform validate
 * or the gltf-validator library (see tools-wiring.md).
 */
const fs = require('fs');

function inspectGlb(path) {
  const buf = fs.readFileSync(path);
  if (buf.length < 20) throw new Error('File too small to be a GLB');
  const magic = buf.toString('ascii', 0, 4);
  if (magic !== 'glTF') throw new Error(`Not a GLB (magic is ${JSON.stringify(magic)})`);
  const version = buf.readUInt32LE(4);
  const length = buf.readUInt32LE(8);
  if (version !== 2) throw new Error(`Unsupported glTF version ${version} (expected 2)`);
  const jsonLen = buf.readUInt32LE(12);
  const jsonType = buf.readUInt32LE(16);
  if (jsonType !== 0x4E4F534A) throw new Error('First chunk is not JSON');
  const json = JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
  let triangles = 0;
  const accessors = json.accessors || [];
  for (const mesh of json.meshes || []) {
    for (const prim of mesh.primitives || []) {
      if (prim.indices !== undefined && accessors[prim.indices]) {
        triangles += Math.floor(accessors[prim.indices].count / 3);
      } else if (prim.attributes && prim.attributes.POSITION !== undefined) {
        triangles += Math.floor(accessors[prim.attributes.POSITION].count / 3);
      }
    }
  }
  return {
    file: path, bytes: buf.length, headerLength: length, matchesFileSize: length === buf.length,
    assetVersion: json.asset && json.asset.version, generator: json.asset && json.asset.generator,
    scenes: (json.scenes || []).length, nodes: (json.nodes || []).length,
    meshes: (json.meshes || []).length, skins: (json.skins || []).length,
    animations: (json.animations || []).length, materials: (json.materials || []).length,
    textures: (json.textures || []).length, estimatedTriangles: triangles,
    extensionsUsed: json.extensionsUsed || [], extensionsRequired: json.extensionsRequired || [],
  };
}

if (require.main === module) {
  const file = process.argv[2];
  if (!file) { console.error('Usage: node glb-inspect.js <file.glb>'); process.exit(2); }
  console.log(JSON.stringify(inspectGlb(file), null, 1));
}
module.exports = { inspectGlb };
