// Run from frontend with npm run assets:size. Only read the JSON chunk of each GLB.
import { closeSync, openSync, readdirSync, readSync, statSync } from 'node:fs';
import { join, relative, resolve, sep } from 'node:path';

const root = resolve(process.argv[2] ?? 'projects/ride/public');
const sizes = new Map();
let models = 0;
let modelBytes = 0;
let webp = 0;
let candidates = 0;

function manifest(file, size) {
  const fd = openSync(file, 'r');
  try {
    const header = Buffer.alloc(20);
    if (
      readSync(fd, header) !== header.length ||
      header.toString('ascii', 0, 4) !== 'glTF' ||
      header.readUInt32LE(4) !== 2 ||
      header.readUInt32LE(8) !== size ||
      header.toString('ascii', 16, 20) !== 'JSON' ||
      header.readUInt32LE(12) > size - header.length
    )
      throw new Error('Invalid GLB header: ' + file);
    const chunk = Buffer.alloc(header.readUInt32LE(12));
    if (readSync(fd, chunk) !== chunk.length) throw new Error('Incomplete GLB manifest: ' + file);
    return JSON.parse(chunk.toString());
  } finally {
    closeSync(fd);
  }
}

for (const entry of readdirSync(root, { recursive: true, withFileTypes: true })) {
  if (!entry.isFile()) continue;
  const path = join(entry.parentPath, entry.name);
  const file = relative(root, path);
  const group = file.split(sep)[0];
  const size = statSync(path).size;
  if (['courses', 'worlds', 'riders', 'maps'].includes(group))
    sizes.set(group, (sizes.get(group) ?? 0) + size);
  if (!file.toLowerCase().endsWith('.glb')) continue;
  models++;
  modelBytes += size;
  const gltf = manifest(path, size);
  for (const [index, image] of (gltf.images ?? []).entries()) {
    const inline = image.uri?.startsWith('data:');
    if (!inline && image.bufferView === undefined) continue;
    const mime = image.mimeType ?? image.uri?.slice(5, image.uri.indexOf(';'));
    const length = inline
      ? Buffer.from(image.uri.slice(image.uri.indexOf(',') + 1), 'base64').length
      : gltf.bufferViews[image.bufferView].byteLength;
    const label = file + ' / ' + (image.name ?? index) + ' (' + length + ' bytes)';
    if (mime === 'image/webp') {
      webp++;
      if (
        !gltf.extensionsUsed?.includes('EXT_texture_webp') ||
        !gltf.textures?.some((t) => t.extensions?.EXT_texture_webp?.source === index)
      ) {
        throw new Error('Missing EXT_texture_webp reference: ' + label);
      }
    } else if (mime === 'image/png' || mime === 'image/jpeg') {
      candidates++;
      console.log('Review for WebP: ' + label);
      if (mime === 'image/png' && length >= 2_000_000) {
        console.warn('::warning::Large embedded PNG in ' + label);
      }
    }
  }
}
if (!models) throw new Error('No shipping GLBs found in ' + root);
for (const [name, bytes] of [...sizes].sort()) console.log(name, bytes, 'bytes');
console.log(
  'Course assets including maps and riders:',
  [...sizes.values()].reduce((a, b) => a + b, 0),
  'bytes',
);
console.log(
  models,
  'GLBs,',
  modelBytes,
  'bytes,',
  webp,
  'embedded WebP,',
  candidates,
  'embedded PNG/JPEG',
);
