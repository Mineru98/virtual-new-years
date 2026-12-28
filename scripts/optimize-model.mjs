// 정점 정보를 압축해서 웹용 GLB로 저장한다. 사용법: node scripts/optimize-model.mjs <입력.glb> <출력 이름>
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions';
import { dedup, meshopt, prune } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';

const [input, name] = process.argv.slice(2);
const out = path.join(import.meta.dirname, '../public/models');
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const document = await io.read(input);
document.createExtension(EXTMeshoptCompression).setRequired(true);
await document.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true, keepExtras: true }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8 }));
const file = path.join(out, `${name}.glb`);
await io.write(file, document);
const manifest = {};
for (const entry of fs.readdirSync(out)) if (entry !== 'manifest.json') manifest[entry] = fs.statSync(path.join(out, entry)).size;
fs.writeFileSync(path.join(out, 'manifest.json'), JSON.stringify(manifest));
console.log(name, `${Math.round(fs.statSync(file).size / 1024)} KB`);
