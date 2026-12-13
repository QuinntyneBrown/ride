/** Replace named embedded images while retaining material, mesh, and accessor indices. */
export function repackGlbWithWebp(originalBuf, replacements) {
  if (
    originalBuf.toString('ascii', 0, 4) !== 'glTF' ||
    originalBuf.readUInt32LE(4) !== 2 ||
    originalBuf.readUInt32LE(8) !== originalBuf.length ||
    originalBuf.toString('ascii', 16, 20) !== 'JSON'
  )
    throw new Error('Expected a binary glTF 2.0 model');
  const jsonLen = originalBuf.readUInt32LE(12);
  const gltf = JSON.parse(originalBuf.subarray(20, 20 + jsonLen).toString('utf8'));
  const oldBin = originalBuf.subarray(28 + jsonLen);

  if (
    gltf.buffers.length !== 1 ||
    gltf.buffers[0].uri ||
    originalBuf.readUInt32LE(24 + jsonLen) !== 0x004e4942 ||
    originalBuf.readUInt32LE(20 + jsonLen) !== oldBin.length ||
    gltf.bufferViews.some((v) => v.buffer !== 0 || v.extensions?.EXT_meshopt_compression)
  )
    throw new Error('Expected one embedded BIN chunk without meshopt byte offsets');
  const images = new Map();
  const imageBvIndices = new Set();
  for (const [name, bytes] of Object.entries(replacements)) {
    const index = gltf.images.findIndex((image) => image.name === name);
    const image = gltf.images[index];
    if (
      !image ||
      image.bufferView === undefined ||
      gltf.images.some(
        (other) =>
          other !== image && (other.name === name || other.bufferView === image.bufferView),
      )
    )
      throw new Error('Expected a unique embedded image named ' + name);
    if (bytes.toString('ascii', 0, 4) !== 'RIFF' || bytes.toString('ascii', 8, 12) !== 'WEBP')
      throw new Error('Invalid WebP for ' + name);
    images.set(index, bytes);
    imageBvIndices.add(image.bufferView);
  }
  if (!images.size) throw new Error('No GLB images specified');
  const newBinParts = [];
  let offset = 0;

  const appendAligned = (chunk) => {
    const pad = (4 - (offset % 4)) % 4;
    if (pad) {
      newBinParts.push(Buffer.alloc(pad));
      offset += pad;
    }
    const start = offset;
    newBinParts.push(chunk);
    offset += chunk.length;
    return { byteOffset: start, byteLength: chunk.length };
  };

  for (let i = 0; i < gltf.bufferViews.length; i++) {
    if (imageBvIndices.has(i)) continue;
    const bv = gltf.bufferViews[i];
    const start = bv.byteOffset || 0;
    const slice = oldBin.subarray(start, start + bv.byteLength);
    if (slice.length !== bv.byteLength) throw new Error('Truncated buffer view ' + i);
    const placed = appendAligned(slice);
    bv.byteOffset = placed.byteOffset;
    bv.byteLength = placed.byteLength;
  }

  for (const [i, bytes] of images) {
    const im = gltf.images[i];
    const placed = appendAligned(bytes);
    const bv = gltf.bufferViews[im.bufferView];
    bv.byteOffset = placed.byteOffset;
    bv.byteLength = placed.byteLength;
    im.mimeType = 'image/webp';
  }

  // Pad final BIN chunk to 4-byte boundary.
  const binPad = (4 - (offset % 4)) % 4;
  if (binPad) {
    newBinParts.push(Buffer.alloc(binPad));
    offset += binPad;
  }
  const newBin = Buffer.concat(newBinParts);
  gltf.buffers[0].byteLength = newBin.length;

  // Only the textures with replacement data require WebP.
  gltf.extensionsUsed = Array.from(new Set([...(gltf.extensionsUsed || []), 'EXT_texture_webp']));
  gltf.extensionsRequired = Array.from(
    new Set([...(gltf.extensionsRequired || []), 'EXT_texture_webp']),
  );
  for (const tex of gltf.textures) {
    const src = tex.extensions?.EXT_texture_webp?.source ?? tex.source;
    if (!images.has(src)) continue;
    delete tex.source;
    tex.extensions = {
      ...(tex.extensions || {}),
      EXT_texture_webp: { source: src },
    };
  }

  let jsonBuf = Buffer.from(JSON.stringify(gltf), 'utf8');
  const jsonPad = (4 - (jsonBuf.length % 4)) % 4;
  if (jsonPad) jsonBuf = Buffer.concat([jsonBuf, Buffer.alloc(jsonPad, 0x20)]);

  const totalLen = 12 + 8 + jsonBuf.length + 8 + newBin.length;
  const header = Buffer.alloc(12);
  header.write('glTF', 0, 4, 'ascii');
  header.writeUInt32LE(2, 4);
  header.writeUInt32LE(totalLen, 8);

  const jsonHeader = Buffer.alloc(8);
  jsonHeader.writeUInt32LE(jsonBuf.length, 0);
  jsonHeader.writeUInt32LE(0x4e4f534a, 4); // JSON

  const binHeader = Buffer.alloc(8);
  binHeader.writeUInt32LE(newBin.length, 0);
  binHeader.writeUInt32LE(0x004e4942, 4); // BIN\0

  return Buffer.concat([header, jsonHeader, jsonBuf, binHeader, newBin]);
}
