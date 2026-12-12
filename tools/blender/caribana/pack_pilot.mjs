/**
 * Reproducible asset packer for the Caribana Parade Google Nano Banana pilot (#2651).
 *
 * Reads the checked-in Nano Banana source sheets in `tools/blender/caribana/pilot-sources/`
 * and the existing Caribana GLB mesh/UV layout, composites compressed WebP textures:
 *   1. `frontend/projects/ride/public/riders/jersey-weave.webp` (256x256 seamless micro-mesh)
 *   2. `frontend/projects/ride/public/riders/bike-carbon.webp`  (256x256 seamless 3K carbon)
 *   3. `frontend/projects/ride/public/worlds/caribana/caribana-tablet.glb`
 *      - `parade-atlas` (2048x2048 WebP with alpha via EXT_texture_webp)
 *      - `road`         (864x2400 WebP via EXT_texture_webp, seamless asphalt + cleaned shadows)
 *
 * Usage (from repo root):
 *   node tools/blender/caribana/pack_pilot.mjs
 */
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');
const sourcesDir = resolve(__dirname, 'pilot-sources');
const ridersOutDir = resolve(repoRoot, 'frontend/projects/ride/public/riders');
const glbPath = resolve(repoRoot, 'frontend/projects/ride/public/worlds/caribana/caribana-tablet.glb');

const require = createRequire(resolve(repoRoot, 'frontend/package.json'));
const { chromium } = require('playwright');

function toDataUrl(buf, mime) {
  return `data:${mime};base64,${buf.toString('base64')}`;
}

function fromDataUrl(dataUrl) {
  const idx = dataUrl.indexOf(',');
  return Buffer.from(dataUrl.slice(idx + 1), 'base64');
}

function repackGlbWithWebp(originalBuf, paradeAtlasWebp, roadWebp) {
  const jsonLen = originalBuf.readUInt32LE(12);
  const gltf = JSON.parse(originalBuf.subarray(20, 20 + jsonLen).toString('utf8'));
  const oldBin = originalBuf.subarray(28 + jsonLen);

  // Identify bufferViews used by the two embedded images so we can drop the old image bytes
  // and rebuild a clean, compact BIN chunk with 4-byte alignment for every bufferView.
  const imageBvIndices = new Set(gltf.images.map((im) => im.bufferView));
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
    const placed = appendAligned(slice);
    bv.byteOffset = placed.byteOffset;
    bv.byteLength = placed.byteLength;
  }

  const newImages = [paradeAtlasWebp, roadWebp];
  for (let i = 0; i < gltf.images.length; i++) {
    const im = gltf.images[i];
    const placed = appendAligned(newImages[i]);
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

  // Declare EXT_texture_webp and attach it to both textures (keep `source` omitted per spec
  // or keep `extensions.EXT_texture_webp.source` which Three.js GLTFLoader reads directly).
  gltf.extensionsUsed = Array.from(new Set([...(gltf.extensionsUsed || []), 'EXT_texture_webp']));
  gltf.extensionsRequired = Array.from(
    new Set([...(gltf.extensionsRequired || []), 'EXT_texture_webp']),
  );
  for (const tex of gltf.textures) {
    const src = tex.extensions?.EXT_texture_webp?.source ?? tex.source;
    delete tex.source;
    tex.extensions = { ...(tex.extensions || {}), EXT_texture_webp: { source: src } };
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

async function main() {
  const [
    jerseyRaw,
    carbonRaw,
    asphaltRaw,
    masRaw,
    crowdRaw,
    treesRaw,
    roadOrig,
    glbOrig,
  ] = await Promise.all([
    readFile(resolve(sourcesDir, 'jersey-fabric-raw.jpg')),
    readFile(resolve(sourcesDir, 'carbon-weave-raw.jpg')),
    readFile(resolve(sourcesDir, 'asphalt-tile-raw.jpg')),
    readFile(resolve(sourcesDir, 'masqueraders-sheet-raw.jpg')),
    readFile(resolve(sourcesDir, 'crowd-strip-raw.jpg')),
    readFile(resolve(sourcesDir, 'trees-sheet-raw.jpg')),
    readFile(resolve(sourcesDir, 'road-orig.jpg')),
    readFile(glbPath),
  ]);

  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage();
    const outputs = await page.evaluate(
      async (inputs) => {
        const loadImage = (src) =>
          new Promise((res, rej) => {
            const img = new Image();
            img.onload = () => res(img);
            img.onerror = rej;
            img.src = src;
          });

        const makeCanvas = (w, h) => {
          const c = document.createElement('canvas');
          c.width = w;
          c.height = h;
          return c;
        };

        /**
         * Creates a seamless periodic square tile of size `outSize` by cropping a clean interior
         * region and cross-fading a half-offset copy across the seam band.
         */
        function makeSeamlessTile(img, outSize, cropFrac = 0.62, normalizeMean = null) {
          const srcSize = Math.min(img.width, img.height);
          const crop = Math.round(srcSize * cropFrac);
          const ox = Math.round((img.width - crop) * 0.25);
          const oy = Math.round((img.height - crop) * 0.25);

          const base = makeCanvas(outSize, outSize);
          const bctx = base.getContext('2d');
          bctx.drawImage(img, ox, oy, crop, crop, 0, 0, outSize, outSize);
          const src = bctx.getImageData(0, 0, outSize, outSize).data;

          const out = bctx.createImageData(outSize, outSize);
          const dst = out.data;
          const half = outSize >> 1;

          // Diamond weight: 1 at center, 0 at edges -> seamless toroidal blend.
          for (let y = 0; y < outSize; y++) {
            const wy = 1 - Math.abs((y + 0.5) / half - 1);
            for (let x = 0; x < outSize; x++) {
              const wx = 1 - Math.abs((x + 0.5) / half - 1);
              const w1 = wx * wy;
              const sx = (x + half) % outSize;
              const sy = (y + half) % outSize;
              const wx2 = 1 - Math.abs((sx + 0.5) / half - 1);
              const wy2 = 1 - Math.abs((sy + 0.5) / half - 1);
              const w2 = wx2 * wy2;
              const sum = w1 + w2 || 1;
              const a = w1 / sum;
              const b = w2 / sum;
              const i1 = (y * outSize + x) * 4;
              const i2 = (sy * outSize + sx) * 4;
              dst[i1] = Math.round(src[i1] * a + src[i2] * b);
              dst[i1 + 1] = Math.round(src[i1 + 1] * a + src[i2 + 1] * b);
              dst[i1 + 2] = Math.round(src[i1 + 2] * a + src[i2 + 2] * b);
              dst[i1 + 3] = 255;
            }
          }

          if (normalizeMean !== null) {
            let total = 0;
            for (let i = 0; i < dst.length; i += 4) {
              total += 0.299 * dst[i] + 0.587 * dst[i + 1] + 0.114 * dst[i + 2];
            }
            const mean = total / (outSize * outSize);
            const scale = (normalizeMean * 255) / (mean || 1);
            for (let i = 0; i < dst.length; i += 4) {
              // Gentle contrast around normalized mean so jersey colour stays vibrant.
              for (let c = 0; c < 3; c++) {
                const v = dst[i + c] * scale;
                dst[i + c] = Math.max(0, Math.min(255, Math.round(v)));
              }
            }
          }

          bctx.putImageData(out, 0, 0);
          return base;
        }

        /**
         * Keys out pure/near-white background via border flood-fill (preserving interior white
         * details like sneakers, shirts and flag stripes), plus optional interior sky keying for trees.
         */
        function keyWhiteBackground(img, { keyInteriorWhite = false } = {}) {
          const w = img.width;
          const h = img.height;
          const c = makeCanvas(w, h);
          const ctx = c.getContext('2d');
          ctx.drawImage(img, 0, 0);
          const id = ctx.getImageData(0, 0, w, h);
          const d = id.data;
          const bg = new Uint8Array(w * h);

          const isNearWhite = (idx, lumThresh, satThresh) => {
            const r = d[idx];
            const g = d[idx + 1];
            const b = d[idx + 2];
            const min = Math.min(r, g, b);
            const max = Math.max(r, g, b);
            return min >= lumThresh && max - min <= satThresh;
          };

          const queue = new Int32Array(w * h);
          let head = 0;
          let tail = 0;
          const push = (x, y) => {
            const p = y * w + x;
            if (bg[p]) return;
            if (isNearWhite(p * 4, 224, 26)) {
              bg[p] = 1;
              queue[tail++] = p;
            }
          };

          for (let x = 0; x < w; x++) {
            push(x, 0);
            push(x, h - 1);
          }
          for (let y = 0; y < h; y++) {
            push(0, y);
            push(w - 1, y);
          }

          while (head < tail) {
            const p = queue[head++];
            const x = p % w;
            const y = (p - x) / w;
            if (x > 0) push(x - 1, y);
            if (x < w - 1) push(x + 1, y);
            if (y > 0) push(x, y - 1);
            if (y < h - 1) push(x, y + 1);
          }

          if (keyInteriorWhite) {
            for (let p = 0; p < w * h; p++) {
              if (!bg[p] && isNearWhite(p * 4, 232, 22)) bg[p] = 1;
            }
          } else {
            // Key pure-flat enclosed background pockets (gaps between legs/arms/feathers)
            // while keeping shaded white clothing/shoes/flag stripes intact.
            for (let p = 0; p < w * h; p++) {
              if (!bg[p] && isNearWhite(p * 4, 247, 6)) bg[p] = 1;
            }
          }

          // Clear background and defringe 1-px border against white halo.
          for (let p = 0; p < w * h; p++) {
            if (bg[p]) {
              d[p * 4 + 3] = 0;
            }
          }
          for (let y = 1; y < h - 1; y++) {
            for (let x = 1; x < w - 1; x++) {
              const p = y * w + x;
              if (bg[p]) continue;
              const touchesBg = bg[p - 1] || bg[p + 1] || bg[p - w] || bg[p + w];
              if (!touchesBg) continue;
              const i = p * 4;
              const min = Math.min(d[i], d[i + 1], d[i + 2]);
              const max = Math.max(d[i], d[i + 1], d[i + 2]);
              if (min > 205 && max - min < 32) {
                const alpha = Math.max(0, Math.min(255, Math.round(((245 - min) / 40) * 255)));
                d[i + 3] = alpha;
              }
            }
          }

          ctx.putImageData(id, 0, 0);
          return c;
        }

        function tightBounds(canvas, x0, x1) {
          const ctx = canvas.getContext('2d');
          const w = x1 - x0;
          const h = canvas.height;
          const d = ctx.getImageData(x0, 0, w, h).data;
          let minX = w;
          let maxX = -1;
          let minY = h;
          let maxY = -1;
          for (let y = 0; y < h; y++) {
            for (let x = 0; x < w; x++) {
              if (d[(y * w + x) * 4 + 3] > 20) {
                if (x < minX) minX = x;
                if (x > maxX) maxX = x;
                if (y < minY) minY = y;
                if (y > maxY) maxY = y;
              }
            }
          }
          return { x: x0 + minX, y: minY, w: Math.max(1, maxX - minX + 1), h: Math.max(1, maxY - minY + 1) };
        }

        function drawFitBottom(dstCtx, srcCanvas, sb, dx, dy, dw, dh, pad = 2) {
          const aw = dw - pad * 2;
          const ah = dh - pad * 2;
          const scale = Math.min(aw / sb.w, ah / sb.h);
          const rw = Math.round(sb.w * scale);
          const rh = Math.round(sb.h * scale);
          const rx = dx + Math.round((dw - rw) / 2);
          const ry = dy + dh - pad - rh;
          dstCtx.drawImage(srcCanvas, sb.x, sb.y, sb.w, sb.h, rx, ry, rw, rh);
        }

        const [jerseyImg, carbonImg, asphaltImg, masImg, crowdImg, treesImg, roadOrigImg] =
          await Promise.all([
            loadImage(inputs.jerseyRaw),
            loadImage(inputs.carbonRaw),
            loadImage(inputs.asphaltRaw),
            loadImage(inputs.masRaw),
            loadImage(inputs.crowdRaw),
            loadImage(inputs.treesRaw),
            loadImage(inputs.roadOrig),
          ]);

        // 1 & 2. Rider seamless textures (256x256 WebP).
        const jerseyCanvas = makeSeamlessTile(jerseyImg, 256, 0.55, 0.91);
        const carbonCanvas = makeSeamlessTile(carbonImg, 256, 0.65, null);

        // 3. Parade cutout atlas (2048x2048 WebP with alpha) preserving exact GLB UV rectangles.
        const atlas = makeCanvas(2048, 2048);
        const actx = atlas.getContext('2d');
        actx.imageSmoothingEnabled = true;
        actx.imageSmoothingQuality = 'high';

        /** Finds contiguous horizontal foreground bands separated by fully transparent columns. */
        function findHorizontalBands(canvas, expected) {
          const ctx = canvas.getContext('2d');
          const { width: w, height: h } = canvas;
          const d = ctx.getImageData(0, 0, w, h).data;
          const hasFg = new Uint8Array(w);
          for (let x = 0; x < w; x++) {
            for (let y = 0; y < h; y++) {
              if (d[(y * w + x) * 4 + 3] > 24) {
                hasFg[x] = 1;
                break;
              }
            }
          }
          const bands = [];
          let start = -1;
          for (let x = 0; x <= w; x++) {
            if (x < w && hasFg[x]) {
              if (start < 0) start = x;
            } else if (start >= 0) {
              if (x - start > 40) bands.push([start, x]);
              start = -1;
            }
          }
          if (bands.length === expected) return bands;
          const step = w / expected;
          return Array.from({ length: expected }, (_, i) => [
            Math.round(i * step),
            Math.round((i + 1) * step),
          ]);
        }

        const treesKeyed = keyWhiteBackground(treesImg, { keyInteriorWhite: true });
        const treeBands = findHorizontalBands(treesKeyed, 2);
        drawFitBottom(
          actx,
          treesKeyed,
          tightBounds(treesKeyed, treeBands[0][0], treeBands[0][1]),
          4,
          4,
          1000,
          827,
          4,
        );
        drawFitBottom(
          actx,
          treesKeyed,
          tightBounds(treesKeyed, treeBands[1][0], treeBands[1][1]),
          1028,
          4,
          744,
          862,
          4,
        );

        const masKeyed = keyWhiteBackground(masImg, { keyInteriorWhite: false });
        const masBands = findHorizontalBands(masKeyed, 4);
        const masCells = [
          [4, 1028, 463, 633],
          [516, 1028, 410, 633],
          [1028, 1028, 440, 633],
          [1540, 1028, 471, 633],
        ];
        for (let i = 0; i < 4; i++) {
          const sb = tightBounds(masKeyed, masBands[i][0], masBands[i][1]);
          const [dx, dy, dw, dh] = masCells[i];
          drawFitBottom(actx, masKeyed, sb, dx, dy, dw, dh, 2);
        }

        const crowdKeyed = keyWhiteBackground(crowdImg, { keyInteriorWhite: false });
        const crowdBounds = tightBounds(crowdKeyed, 0, crowdImg.width);
        // Stretch gently to fill the full crowd width while keeping proportions natural.
        drawFitBottom(actx, crowdKeyed, crowdBounds, 4, 1667, 1149, 377, 2);

        // 4. Lake Shore Boulevard 3-strip road texture (864x2400 WebP).
        //    Blend crisp seamless Nano Banana asphalt with spike-filtered baked tree shadows and
        //    painted lane markings from the original bake so every 3D tree shadow stays aligned.
        const rw = 864;
        const rh = 2400;
        const road = makeCanvas(rw, rh);
        const rctx = road.getContext('2d');

        // Seamless asphalt tile (288x240 repeats cleanly 10x vertically per strip -> 0 seam).
        const aspTile = makeSeamlessTile(asphaltImg, 288, 0.72, null);
        for (let strip = 0; strip < 3; strip++) {
          for (let y = 0; y < rh; y += 240) {
            rctx.drawImage(aspTile, 0, 0, 288, 288, strip * 288, y, 288, 240);
          }
        }
        const aspData = rctx.getImageData(0, 0, rw, rh);

        // Draw original road bake and a gently blurred copy to suppress radial shadow spikes.
        const origC = makeCanvas(rw, rh);
        const octx = origC.getContext('2d');
        octx.drawImage(roadOrigImg, 0, 0, rw, rh);
        const origPx = octx.getImageData(0, 0, rw, rh).data;

        const blurC = makeCanvas(rw, rh);
        const blctx = blurC.getContext('2d');
        blctx.filter = 'blur(3.5px)';
        blctx.drawImage(roadOrigImg, 0, 0, rw, rh);
        const blurPx = blctx.getImageData(0, 0, rw, rh).data;

        const outPx = aspData.data;
        for (let i = 0; i < outPx.length; i += 4) {
          const or = origPx[i];
          const og = origPx[i + 1];
          const ob = origPx[i + 2];
          const br = blurPx[i];
          const bg = blurPx[i + 1];
          const bb = blurPx[i + 2];

          // Detect yellow double-center paint or bright white edge paint in the original bake.
          const isYellowPaint = or > 145 && og > 130 && ob < 110 && or - ob > 40;
          const isWhitePaint = or > 175 && og > 175 && ob > 170;

          if (isYellowPaint || isWhitePaint) {
            // Keep road paint crisp while letting subtle asphalt aggregate grain show through.
            outPx[i] = Math.round(or * 0.85 + outPx[i] * 0.15);
            outPx[i + 1] = Math.round(og * 0.85 + outPx[i + 1] * 0.15);
            outPx[i + 2] = Math.round(ob * 0.85 + outPx[i + 2] * 0.15);
          } else {
            // Smooth shadow factor from blurred bake (lit asphalt in original is ~112 luma).
            const lum = 0.299 * br + 0.587 * bg + 0.114 * bb;
            const shade = Math.max(0.48, Math.min(1.12, lum / 108));
            // Subtle cool-blue tint in tree shadows, warm August sun on lit tarmac.
            const shadowAmt = Math.max(0, 1 - shade);
            const rMul = shade * (1 - shadowAmt * 0.06) * 1.04;
            const gMul = shade * (1 - shadowAmt * 0.02) * 1.03;
            const bMul = shade * (1 + shadowAmt * 0.08) * 1.02;
            outPx[i] = Math.max(0, Math.min(255, Math.round(outPx[i] * rMul)));
            outPx[i + 1] = Math.max(0, Math.min(255, Math.round(outPx[i + 1] * gMul)));
            outPx[i + 2] = Math.max(0, Math.min(255, Math.round(outPx[i + 2] * bMul)));
          }
        }
        rctx.putImageData(aspData, 0, 0);

        return {
          jerseyWebp: jerseyCanvas.toDataURL('image/webp', 0.84),
          carbonWebp: carbonCanvas.toDataURL('image/webp', 0.84),
          paradeAtlasWebp: atlas.toDataURL('image/webp', 0.84),
          roadWebp: road.toDataURL('image/webp', 0.84),
        };
      },
      {
        jerseyRaw: toDataUrl(jerseyRaw, 'image/jpeg'),
        carbonRaw: toDataUrl(carbonRaw, 'image/jpeg'),
        asphaltRaw: toDataUrl(asphaltRaw, 'image/jpeg'),
        masRaw: toDataUrl(masRaw, 'image/jpeg'),
        crowdRaw: toDataUrl(crowdRaw, 'image/jpeg'),
        treesRaw: toDataUrl(treesRaw, 'image/jpeg'),
        roadOrig: toDataUrl(roadOrig, 'image/jpeg'),
      },
    );

    const jerseyBuf = fromDataUrl(outputs.jerseyWebp);
    const carbonBuf = fromDataUrl(outputs.carbonWebp);
    const atlasBuf = fromDataUrl(outputs.paradeAtlasWebp);
    const roadBuf = fromDataUrl(outputs.roadWebp);

    await mkdir(ridersOutDir, { recursive: true });
    await Promise.all([
      writeFile(resolve(ridersOutDir, 'jersey-weave.webp'), jerseyBuf),
      writeFile(resolve(ridersOutDir, 'bike-carbon.webp'), carbonBuf),
    ]);

    const repacked = repackGlbWithWebp(glbOrig, atlasBuf, roadBuf);
    await writeFile(glbPath, repacked);

    console.log(
      JSON.stringify(
        {
          jerseyWeaveBytes: jerseyBuf.length,
          bikeCarbonBytes: carbonBuf.length,
          paradeAtlasWebpBytes: atlasBuf.length,
          roadWebpBytes: roadBuf.length,
          originalGlbBytes: glbOrig.length,
          repackedGlbBytes: repacked.length,
          glbSavingsPercent: Number(((1 - repacked.length / glbOrig.length) * 100).toFixed(1)),
        },
        null,
        2,
      ),
    );
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
