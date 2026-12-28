// GLB 안의 KTX2 텍스처를 PNG로 푼다. 사용법: node scripts/decode-ktx2.mjs <glb> <출력 폴더>
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import sharp from 'sharp';

const [glb, out] = process.argv.slice(2);
const require = createRequire(import.meta.url);
const folder = path.join(path.dirname(require.resolve('three')), '../examples/jsm/libs/basis');
const source = fs.readFileSync(path.join(folder, 'basis_transcoder.js'), 'utf8');
const BASIS = new Function('require', '__dirname', '__filename', `${source}; return BASIS;`)(require, folder, path.join(folder, 'basis_transcoder.js'));
const basis = await new Promise((resolve) => {
  const module = { wasmBinary: fs.readFileSync(path.join(folder, 'basis_transcoder.wasm')), onRuntimeInitialized: () => resolve(module) };
  BASIS(module);
});
basis.initializeBasis();

const bytes = fs.readFileSync(glb);
const jsonLength = bytes.readUInt32LE(12);
const json = JSON.parse(bytes.subarray(20, 20 + jsonLength));
const bin = bytes.subarray(20 + jsonLength + 8);
fs.mkdirSync(out, { recursive: true });
for (const image of json.images) {
  const view = json.bufferViews[image.bufferView];
  const file = new basis.KTX2File(new Uint8Array(bin.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength)));
  file.startTranscoding();
  const width = file.getWidth();
  const height = file.getHeight();
  const RGBA32 = 13;
  const pixels = new Uint8Array(file.getImageTranscodedSizeInBytes(0, 0, 0, RGBA32));
  file.transcodeImage(pixels, 0, 0, 0, RGBA32, 0, -1, -1);
  await sharp(pixels, { raw: { width, height, channels: 4 } }).png().toFile(path.join(out, `${image.name}.png`));
  console.log(image.name, width, height);
  file.close();
}
