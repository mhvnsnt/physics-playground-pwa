// Decode an EXT_meshopt_compression + KHR_mesh_quantization GLB to plain float buffers so
// Blender's glTF importer can read it (Blender 5.2's importer has no meshopt decoder lib on this box).
// Skinned per-mesh frames stay in the inverse-bind matrices (K = JW x IBM), which Blender honours.
// Usage: npm i @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer
//        node tools/glb_meshopt_decode.mjs in.glb out.glb
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dequantize } from '@gltf-transform/functions';
import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(process.argv[2]);
for (const e of doc.getRoot().listExtensionsUsed()) if (e.extensionName === 'EXT_meshopt_compression') e.dispose();
await doc.transform(dequantize());
for (const e of doc.getRoot().listExtensionsUsed()) if (e.extensionName === 'KHR_mesh_quantization') e.dispose();
await io.write(process.argv[3], doc);
console.log('ok', doc.getRoot().listMeshes().length, 'meshes', doc.getRoot().listSkins().length, 'skins');
